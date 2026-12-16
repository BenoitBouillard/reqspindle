/** M3.4 browser smoke: header/global search, document pages and catalogue (RSP-TST-123, 327-330). */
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
const base = "/test/nested/m34";
const server = createServer(async (req, res) => {
  const path = new URL(req.url, "http://localhost").pathname;
  const [mode, ...segments] = path.slice(base.length + 1).split("/");
  const root = roots.get(mode);
  if (!path.startsWith(base + "/") || !root) return res.writeHead(404).end();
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
const url = origin + base + "/standalone";
const hash = value => createHash("sha256").update(value).digest("hex");
const artifact = id => `artifacts/${hash(id)}.html`;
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

  // RSP-TST-123 / 329: header search from overview and detail opens the separate results page.
  for (const [start, query] of [["index.html", "Café"], [artifact("DEMO-UC-001"), "DEMO-UC-001"],
                                ["index.html", "a&b=c#d?/%"]]) {
    await page.goto(`${url}/${start}`);
    await page.locator("#global-query").fill(query);
    await page.locator("#global-query").press("Enter");
    await page.waitForURL(/\/search\/index\.html\?/u);
    await page.locator("#interactive [role=status]").waitFor();
    assert.equal(new URL(page.url()).searchParams.get("q"), query);
    assert.equal(await page.getByRole("searchbox", {name: "Search query"}).inputValue(), query);
    assert.equal(await page.getByRole("radio", {name: "All"}).isChecked(), true);
  }
  checks.push("header search (overview, detail, URL-sensitive query)");
  await page.goto(`${url}/search/index.html?q=DEMO-UC-001`);
  await page.locator(".search-results li").first().waitFor();
  assert.match((await results())[0], /^Check the service\s*Artifact · DEMO-UC-001 · Source minimal/u);
  await page.goto(`${url}/search/index.html?q=docs%2Fguide.md`);
  await page.locator(".search-results li").first().waitFor();
  assert.match((await results())[0], /^Guide Title\s*Document · docs\/guide\.md · Source minimal/u);
  await page.goto(`${url}/search/index.html?q=caf%C3%A9`);
  await page.locator(".search-results li").first().waitFor();
  const mixed = await results();
  assert.ok(mixed.some(row => row.includes("Document · docs/guide.md")) && mixed.some(row => row.includes("Artifact ·")));
  await page.getByRole("radio", {name: "Documents"}).check();
  assert.ok((await results()).every(row => row.includes("Document ·")));
  assert.equal(new URL(page.url()).searchParams.get("type"), "documents");
  await page.getByRole("radio", {name: "Artifacts"}).check();
  assert.ok((await results()).every(row => row.includes("Artifact ·")));
  const refine = await page.getByRole("link", {name: "Open in artifact catalogue"}).getAttribute("href");
  assert.equal(new URL(refine).searchParams.get("q"), "café");
  await page.getByRole("button", {name: "Reset"}).click();
  assert.equal(await page.getByRole("searchbox", {name: "Search query"}).inputValue(), "");
  assert.equal(await page.getByRole("radio", {name: "All"}).isChecked(), true);
  assert.equal(new URL(page.url()).search, "");
  await page.goto(`${url}/search/index.html?q=uniqueunselectedterm`);
  await page.getByText("0 results.").waitFor();
  await page.goto(`${url}/search/index.html?q=Guide+Title`);
  await page.getByRole("link", {name: "Guide Title"}).first().click();
  await page.waitForURL(new RegExp(documentRoute("minimal", "docs/guide.md") + "$", "u"));
  checks.push("global results: exact ID/path, filters, reset, unselected term, navigation");

  // N2: the artifact catalogue remains separate and unchanged.
  await page.goto(refine.replace(/^.*\/catalogue\//u, `${url}/catalogue/`));
  await page.locator("[data-artifact-id]").first().waitFor();
  assert.equal(await page.locator("#global-query").inputValue(), "");
  checks.push("artifact catalogue refinement link");

  // RSP-TST-327 / 328 / 330: document page navigation, keyboard focus, rendering.
  await page.goto(`${url}/${documentRoute("minimal", "docs/guide.md")}`);
  const toc = page.locator(".document-contents a").nth(1);
  await toc.focus();
  assert.equal(await toc.evaluate(node => node === document.activeElement && node.matches(":focus-visible")), true);
  await page.keyboard.press("Enter");
  assert.equal(new URL(page.url()).hash, "#u-" + hash("café").slice(0, 24));
  await page.locator(".document-markdown .mermaid-diagram").first().scrollIntoViewIfNeeded();
  await page.locator(".document-markdown .diagram-drawing svg").first().waitFor();
  const invalid = page.locator(".document-markdown .mermaid-diagram").nth(1);
  await invalid.scrollIntoViewIfNeeded();
  await invalid.getByText(/^Diagram unavailable/u).waitFor();
  assert.equal(await invalid.locator("details").evaluate(node => node.open), true);
  assert.match(await page.locator(".document-markdown pre code").filter({hasText: "print"}).textContent(), /print/u);
  await page.getByRole("button", {name: "Enlarge image: authorized"}).click();
  await page.getByRole("dialog").waitFor();
  await page.keyboard.press("Escape");
  assert.equal(await page.locator(".unavailable-link").count(), 2);
  await page.goto(`${url}/${documentRoute("minimal", "docs/guide.md")}#h-setup-1`);
  assert.equal(await page.locator("#h-setup-1").textContent(), "Setup");
  checks.push("document page: TOC keyboard, direct section URL, valid and invalid Mermaid, image enlarge, unavailable links");

  await page.goto(`${url}/documents/tree.html`);
  const summary = page.locator(".document-tree summary").first();
  await summary.focus();
  await page.keyboard.press("Enter");
  assert.equal(await page.locator(".document-tree details").first().evaluate(node => node.open), false);
  await page.keyboard.press("Enter");
  await page.getByRole("link", {name: "notes.md"}).focus();
  await page.keyboard.press("Enter");
  await page.waitForURL(new RegExp(documentRoute("minimal", "docs/notes.md") + "$", "u"));
  checks.push("tree view keyboard disclosure and navigation");

  await page.setViewportSize({width: 390, height: 900});
  for (const route of [documentRoute("minimal", "docs/guide.md"), "documents/index.html", "documents/tree.html",
                       "search/index.html?q=caf%C3%A9", artifact("DEMO-UC-001")]) {
    await page.goto(`${url}/${route}`);
    assert(await page.locator("html").evaluate(html => html.scrollWidth <= html.clientWidth), route);
  }
  await page.setViewportSize({width: 1100, height: 900});
  checks.push("narrow viewport without page-level horizontal overflow");
  if (roots.has("federated")) {
    // Federated portal data 0.5: same logical path in two sources stays distinct; confinement holds.
    const federated = origin + base + "/federated";
    await page.goto(`${federated}/index.html`);
    await page.locator("#global-query").fill("federatedterm");
    await page.locator("#global-query").press("Enter");
    await page.locator(".search-results li").nth(1).waitFor();
    const rows = await results();
    assert.equal(rows.length, 2);
    assert.match(rows[0], /Document · docs\/guide\.md · Source first/u);
    assert.match(rows[1], /Document · docs\/guide\.md · Source second/u);
    await page.getByRole("link", {name: "Second guide"}).click();
    await page.waitForURL(new RegExp(documentRoute("second", "docs/guide.md") + "$", "u"));
    await page.goto(`${federated}/${artifact("FIRST-REQ-001")}`);
    assert.match(await page.locator("#documents").locator("xpath=..").innerText(), /outside source/u);
    checks.push("federated portal data 0.5: per-source documents, search and confinement");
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
