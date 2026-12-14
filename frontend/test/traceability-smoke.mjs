/** Installed M4 traceability smoke on a nested, local-only HTTP origin. */
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, resolve, sep } from "node:path";
import { chromium } from "@playwright/test";

const project = resolve(process.argv[2]);
const expected = resolve(process.argv[3]);
const base = "/verification/m4";
const types = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".svg": "image/svg+xml", ".json": "application/json"};
const server = createServer(async (req, res) => {
  const relative = req.url.split("?")[0];
  const file = resolve(project, "." + relative.slice(base.length));
  if (!relative.startsWith(base + "/") || !file.startsWith(project + sep)) return res.writeHead(404).end();
  try { res.writeHead(200, {"Content-Type": types[extname(file)] ?? "application/octet-stream"})
    .end(await readFile(file)); }
  catch { if (!res.headersSent) res.writeHead(404); res.end(); }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
const url = `http://127.0.0.1:${server.address().port}${base}`;
const browser = await chromium.launch({executablePath: process.env.CHROME_BIN || "/usr/bin/chromium",
  args: ["--no-sandbox"]});
try {
  const context = await browser.newContext({acceptDownloads: true, viewport: {width: 760, height: 900}});
  const page = await context.newPage();
  const leaks = [];
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  await context.route("**/*", route => {
    if (route.request().url().startsWith(url + "/")) return route.continue();
    leaks.push(route.request().url());
    return route.abort();
  });
  async function exported(format) {
    await page.getByRole("button", {name: "Prepare " + format.toUpperCase()}).click();
    const [download] = await Promise.all([page.waitForEvent("download"),
      page.getByRole("link", {name: "Download " + format.toUpperCase()}).click()]);
    assert.equal(download.suggestedFilename(), "traceability." + format);
    return readFile(await download.path());
  }
  for (const [matrix, command] of [["test", "requirement-to-test"], ["allocation", "requirement-to-allocation"]]) {
    const route = `${url}/traceability/index.html?matrix=${command}&id=DEMO-REQ-001&include_descendants=true`;
    await page.goto(route);
    await page.getByText("Global coverage 3/5 (60.00%)", {exact: false}).waitFor();
    assert.equal(await page.locator("tbody tr").count(), 6);
    await page.getByRole("button", {name: "Cross-matrix"}).click();
    await page.getByRole("button", {name: "List view"}).waitFor();
    await page.getByRole("button", {name: "List view"}).click();
    for (const format of ["json", "csv"]) {
      assert.deepEqual(await exported(format), await readFile(resolve(expected, matrix + "." + format)));
    }
    await page.getByLabel("Row order").selectOption("Title descending");
    assert.deepEqual(await exported("json"), await readFile(resolve(expected, matrix + ".json")));
  }
  await page.goto(url + "/traceability/index.html?id=DEMO-REQ-001&include_descendants=true&row.status=approved&target.method=automated");
  const filtered = JSON.parse((await exported("json")).toString());
  assert.equal(filtered.scoped_coverage.assessed, 3);
  assert.deepEqual(filtered.requirements.map(row => [row.id, row.target_count, row.targets.length]),
    [["DEMO-REQ-001", 0, 0], ["DEMO-REQ-002", 1, 0], ["DEMO-REQ-004", 2, 1]]);
  await page.goto(url + "/index.html");
  await page.getByRole("link", {name: "3 covered", exact: true}).focus();
  await page.keyboard.press("Enter");
  await page.locator("tbody tr").first().waitFor();
  assert.equal(await page.locator("tbody tr").count(), 3);
  const uncovered = page.getByRole("cell", {name: "Uncovered", exact: true});
  assert.equal(await uncovered.count(), 0);
  assert.deepEqual(errors, []);
  assert.deepEqual(leaks, []);
  console.log("Traceability browser smoke passed: four byte-equivalent downloads, filtered scope, cross-matrix and keyboard drill-down.");
} finally {
  await browser.close();
  await new Promise(resolve => server.close(resolve));
}
