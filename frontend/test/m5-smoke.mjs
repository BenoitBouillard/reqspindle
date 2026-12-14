/** Verify installed federated, local and diagnostic portals over nested static URLs. */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFile} from "node:fs/promises";
import {createServer} from "node:http";
import {extname, resolve, sep} from "node:path";
import {chromium} from "@playwright/test";

const roots = new Map([
  ["full", resolve(process.argv[2])],
  ["local", resolve(process.argv[3])],
  ["diagnostic", resolve(process.argv[4])],
]);
const expected = process.argv[5] ? JSON.parse(await readFile(process.argv[5], "utf8")) : undefined;
const types = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".svg": "image/svg+xml", ".json": "application/json", ".png": "image/png"};
const base = "/test/nested/m5";
const server = createServer(async (req, res) => {
  const path = new URL(req.url, "http://localhost").pathname;
  const [mode, ...segments] = path.slice(base.length + 1).split("/");
  const root = roots.get(mode);
  if (!path.startsWith(base + "/") || !root) return res.writeHead(404).end();
  const file = resolve(root, ...segments.map(decodeURIComponent));
  if (!file.startsWith(root + sep)) return res.writeHead(404).end();
  try {
    const bytes = await readFile(file);
    res.writeHead(200, {"Content-Type": types[extname(file)] ?? "application/octet-stream"}).end(bytes);
  } catch {
    res.writeHead(404).end();
  }
});
await new Promise(ready => server.listen(0, "127.0.0.1", ready));
const origin = "http://127.0.0.1:" + server.address().port;
const url = origin + base;
const browser = await chromium.launch({executablePath: process.env.CHROME_BIN, args: ["--no-sandbox"]});
try {
  const context = await browser.newContext({acceptDownloads: true, viewport: {width: 760, height: 900}});
  const requests = [], errors = [];
  await context.route(target => target.origin !== origin, route => {
    const target = route.request().url();
    requests.push(target);
    return route.abort();
  });
  const page = await context.newPage();
  page.on("pageerror", error => errors.push(error.message));
  const artifact = identity => "artifacts/" + createHash("sha256").update(identity).digest("hex") + ".html";
  await page.goto(url + "/full/index.html");
  const menu = page.locator(".mobile-sidebar summary");
  if (await menu.isVisible()) {
    await menu.focus();
    await page.keyboard.press("Enter");
  }
  const sourceLink = page.getByRole("navigation").getByRole("link", {name: "Sources", exact: true}).first();
  await sourceLink.focus();
  await page.keyboard.press("Enter");
  await page.getByRole("heading", {name: "Sources", exact: true}).first().waitFor();
  assert.match(await page.locator("main").textContent(), /first → second/);

  await page.goto(url + "/full/catalogue/index.html");
  const list = page.locator("#interactive");
  await list.getByRole("status").waitFor();
  await list.getByText("Filters", {exact: true}).first().click();
  const owner = list.getByRole("listbox", {name: "Source", exact: true});
  await owner.selectOption("first");
  const ids = await list.locator("[data-artifact-id]").evaluateAll(rows => rows.map(row => row.dataset.artifactId));
  assert.deepEqual(ids, ["FIRST-REQ-001"]);
  await page.goto(url + "/full/" + artifact("FIRST-REQ-001"));
  await page.getByRole("link", {name: /SECOND-REQ-001/}).first().click();
  const committed = await page.getByRole("link", {name: "Committed source file"}).getAttribute("href");
  assert.match(committed, /^https:\/\/second\.example\.invalid\/[a-f0-9]{40}\/records\/%C3%A9tude%20fixture\.md$/u);

  await page.goto(url + "/full/rules/index.html");
  await page.locator("#interactive").getByRole("combobox", {name: /^Source/}).selectOption("second");
  await page.locator("#interactive").getByRole("table").first().waitFor();

  await page.goto(url + "/full/traceability/index.html?source=first");
  await page.getByText("1 visible requirements", {exact: false}).first().waitFor();
  await page.getByRole("button", {name: "Prepare JSON"}).click();
  const ready = page.getByRole("link", {name: "Download JSON"});
  const download = page.waitForEvent("download");
  await ready.click();
  const response = await download;
  const json = JSON.parse(await readFile(await response.path(), "utf8"));
  assert.equal(json.traceability_version, "0.2");
  assert.equal(json.requirements[0].source, "first");
  if (expected) assert.deepEqual(json, expected);

  await page.goto(url + "/local/" + artifact("FIRST-REQ-001"));
  await page.getByText("External to this source", {exact: false}).waitFor();
  assert.equal(await page.getByRole("link", {name: /SECOND-REQ-001/}).count(), 0);

  await page.goto(url + "/diagnostic/sources/index.html");
  await page.getByText(/unavailable · unknown/).first().waitFor();
  const bootstrap = JSON.parse(await readFile(resolve(roots.get("diagnostic"), "portal.json"), "utf8"));
  assert.equal(bootstrap.mode, "diagnostic_only");
  assert.equal(bootstrap.traceability_index, null);
  assert.deepEqual(requests, []);
  assert.deepEqual(errors, []);
  console.log("Chrome passed full, source-local and diagnostic consultation and CLI JSON parity");
} finally {
  await browser.close();
  await new Promise(done => server.close(done));
}
