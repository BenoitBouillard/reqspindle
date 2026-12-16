/**
 * M3.5 browser smoke for project documents (RSP-TST-327, 328, 329, 330).
 * Usage: node m35-smoke.mjs <standalone> [<federated>]
 * Portals are the outputs of tests/m35 test_327_329_330_portal and test_325_327_331_federation.
 * The standalone bytes are served both at the server root and under a nested path.
 */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFile} from "node:fs/promises";
import {createServer} from "node:http";
import {extname, resolve, sep} from "node:path";
import {chromium} from "@playwright/test";

const roots = new Map([["standalone", resolve(process.argv[2])]]);
if (process.argv[3]) roots.set("federated", resolve(process.argv[3]));
const types = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".svg": "image/svg+xml", ".json": "application/json", ".png": "image/png"};
const base = "/test/nested/m35";
const server = createServer(async (req, res) => {
  const path = new URL(req.url, "http://localhost").pathname;
  const nested = path.startsWith(base + "/");
  const [mode, ...segments] = nested ? path.slice(base.length + 1).split("/") : ["standalone", ...path.slice(1).split("/")];
  const root = roots.get(mode);
  if (!root) return res.writeHead(404).end();
  const file = resolve(root, ...segments.map(decodeURIComponent));
  if (!file.startsWith(root + sep)) return res.writeHead(404).end();
  try {
    res.writeHead(200, {"Content-Type": types[extname(file)] ?? "application/octet-stream"}).end(await readFile(file));
  } catch {
    res.writeHead(404).end();
  }
});
await new Promise(ready => server.listen(0, "127.0.0.1", ready));
const origin = "http://127.0.0.1:" + server.address().port;
const mounts = [origin, origin + base + "/standalone"];
const hash = value => createHash("sha256").update(value).digest("hex");
const documentRoute = (source, path) => `documents/${hash(JSON.stringify([source, path]))}.html`;
const browser = await chromium.launch({executablePath: process.env.CHROME_BIN, args: ["--no-sandbox"]});
const checks = [];
try {
  const context = await browser.newContext({viewport: {width: 1100, height: 900}});
  const requests = [], errors = [];
  await context.route(target => target.origin !== origin, route => {
    requests.push(route.request().url());
    return route.abort();
  });
  const page = await context.newPage();
  page.on("pageerror", error => errors.push(error.message));
  const results = () => page.locator(".search-results li").evaluateAll(rows => rows.map(row => row.textContent.trim()));
  const section = () => page.locator("section.project-documents");
  for (const url of mounts) {
    const where = url === origin ? "root" : "nested";

    // RSP-TST-327: overview section, direct links, unavailable entries, keyboard and focus.
    await page.goto(`${url}/index.html`);
    await page.getByRole("heading", {name: "Project documents", level: 2}).waitFor();
    const links = section().getByRole("link");
    assert.deepEqual(await links.allInnerTexts(), ["Engineering process", "Shared guide", "System scope"]);
    assert.equal(await section().locator(".unavailable-document").count(), 6);
    assert.equal(await section().locator(".unavailable-document a").count(), 0);
    assert.match(await section().innerText(), /docs\/missing\.md \(unavailable: missing\)/u);
    assert.equal(await section().getByText("Item only").count(), 0);
    const first = links.first();
    await first.focus();
    assert.equal(await first.evaluate(node => node === document.activeElement && node.matches(":focus-visible")), true);
    await page.keyboard.press("Enter");
    await page.waitForURL(new RegExp(documentRoute("minimal", "docs/process.md") + "$", "u"));
    checks.push(`${where}: overview Project documents links, unavailable entries, keyboard and focus`);

    // RSP-TST-327 / 330: project-only and dual-selected document pages.
    assert.match(await page.locator(".metadata").first().innerText(), /Project document/u);
    await page.getByRole("heading", {name: "Project selection"}).waitFor();
    assert.match(await page.locator("aside.detail-context").innerText(), /No declaring items\./u);
    await page.locator(".mermaid-diagram svg").first().waitFor();
    assert.equal(await page.locator('img[alt="authorized"]').count(), 1);
    await page.getByRole("link", {name: "shared guide"}).click();
    await page.waitForURL(new RegExp(documentRoute("minimal", "docs/guide.md") + "#h-setup$", "u"));
    await page.getByRole("heading", {name: "Project selection"}).waitFor();
    const referring = await page.locator('section[aria-labelledby="referring"] li').allInnerTexts();
    assert.equal(referring.length, 2);
    assert.match(referring[0], /DEMO-UC-001 .*Section: Setup/u);
    assert.match(referring[1], /Section unavailable: #absent \(section missing\)/u);
    await page.goto(`${url}/${documentRoute("minimal", "docs/item-only.md")}`);
    assert.equal(await page.getByRole("heading", {name: "Project selection"}).count(), 0);
    checks.push(`${where}: project-only and dual-selected pages, backlinks, rendering`);

    // RSP-TST-327: common catalogue, once per identity.
    await page.goto(`${url}/documents/index.html`);
    const listed = await page.locator("ol.document-list a").allInnerTexts();
    assert.deepEqual([...listed].sort(), ["Engineering process", "Item only", "Shared guide", "System scope"]);
    checks.push(`${where}: catalogue lists each selected document once`);

    // RSP-TST-329: project documents through the same global search.
    await page.goto(`${url}/search/index.html?q=uniqueprocessterm`);
    await page.locator(".search-results li").first().waitFor();
    assert.deepEqual((await results()).map(row => row.replace(/\s+/gu, " ")),
      ["Engineering processDocument · docs/process.md · Source minimal"]);
    await page.goto(`${url}/search/index.html?q=uniquesharedterm`);
    await page.locator(".search-results li").first().waitFor();
    assert.equal((await results()).length, 1);
    await page.goto(`${url}/search/index.html?q=docs%2Fscope.md&type=documents`);
    await page.locator(".search-results li").first().waitFor();
    assert.match((await results())[0], /^System scope\s*Document · docs\/scope\.md/u);
    await page.goto(`${url}/search/index.html?q=uniqueunselectedterm`);
    await page.getByText("0 results.").waitFor();
    checks.push(`${where}: global search finds project and dual-selected documents once`);

    // RSP-TST-326: configuration warnings in diagnostics without an artifact.
    await page.goto(`${url}/diagnostics/index.html`);
    await page.getByText("DOCUMENT_REFERENCE_INVALID", {exact: false}).first().waitFor();
    const diagnostics = await page.locator("main").textContent();  // includes collapsed exact records
    assert.match(diagnostics, /Warning · DOCUMENT_REFERENCE_INVALID · No outcome · No artifact/u);
    assert.match(diagnostics, /"path":"reqspindle\.yaml"/u);
    assert.match(diagnostics, /"reference":"docs\/missing\.md"/u);
    checks.push(`${where}: configuration document warnings listed in diagnostics`);

    // RSP-TST-327: narrow viewport.
    await page.setViewportSize({width: 375, height: 812});
    for (const route of ["index.html", documentRoute("minimal", "docs/process.md")]) {
      await page.goto(`${url}/${route}`);
      assert(await page.locator("html").evaluate(html => html.scrollWidth <= html.clientWidth), route);
    }
    await page.setViewportSize({width: 1100, height: 900});
    checks.push(`${where}: narrow viewport without page-level horizontal overflow`);
  }
  if (roots.has("federated")) {
    const federated = origin + base + "/federated";
    await page.goto(`${federated}/index.html`);
    await page.getByRole("heading", {name: "Project documents", level: 2}).waitFor();
    assert.deepEqual(await section().getByRole("heading", {level: 3}).allInnerTexts(), ["first", "third"]);
    const firstList = section().getByRole("list", {name: "first"});
    assert.deepEqual(await firstList.getByRole("link").allInnerTexts(), ["First guide"]);
    assert.match(await firstList.innerText(), /docs\/absent\.md \(unavailable: missing\)/u);
    assert.deepEqual(await section().getByRole("list", {name: "third"}).getByRole("link").allInnerTexts(),
      ["Third shared", "Third guide"]);
    await section().getByRole("link", {name: "Third guide"}).click();
    await page.waitForURL(new RegExp(documentRoute("third", "docs/guide.md") + "$", "u"));
    assert.match(await page.locator("aside.detail-context").innerText(), /of source third/u);
    await page.goto(`${federated}/search/index.html?q=federatedtermsecond`);
    await page.locator(".search-results li").first().waitFor();
    assert.match((await results())[0], /Document · docs\/guide\.md · Source second/u);
    checks.push("federated portal data 0.7: source grouping, per-source identities, search");
  }
  assert.deepEqual(requests, []);
  assert.deepEqual(errors, []);
  assert.equal(await page.evaluate(() => localStorage.length + sessionStorage.length), 0);
  checks.push("no external requests, page errors or browser storage");
  console.log(JSON.stringify({passed: checks}, null, 1));
} finally {
  await browser.close();
  server.close();
}
