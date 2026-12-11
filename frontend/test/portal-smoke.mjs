/** Installed portal workflows for RSP-TST-036/038/039/042/045/053/057/060/120. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { createServer } from "node:http";
import { readFile, readdir, stat } from "node:fs/promises";
import { extname, resolve, sep } from "node:path";
import { chromium, webkit } from "@playwright/test";

const project = resolve(process.argv[2]);
const id = process.argv[3] ?? "ALL-EXE-001";
const term = process.argv[4] ?? "illustrative readiness run";
const assetTypes = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json" };
const archive = async () => {
  const manifest = JSON.parse(await readFile(resolve(project, "manifest.json"), "utf8"));
  for (const {path, size, sha256} of manifest.inventory) {
    const bytes = await readFile(resolve(project, path));
    assert.equal(bytes.length, size);
    assert.equal(createHash("sha256").update(bytes).digest("hex"), sha256);
  }
  return manifest.inventory.length;
};
const files = await archive();
const server = createServer(async (request, response) => {
  try {
    let path = resolve(project, "." + decodeURIComponent(new URL(request.url, "http://localhost").pathname)
      .replace(/^\/review\/m3(?=\/)/, ""));
    if (path !== project && !path.startsWith(project + sep)) throw new Error("Outside generated tree");
    if ((await stat(path)).isDirectory()) path = resolve(path, "index.html");
    response.writeHead(200, {"Content-Type": assetTypes[extname(path)] ?? "application/octet-stream"});
    response.end(await readFile(path));
  } catch { response.writeHead(404).end(); }
});
await new Promise(ready => server.listen(0, "127.0.0.1", ready));
const origin = `http://127.0.0.1:${server.address().port}`;
const external = [], errors = [], timings = [];
const engine = process.env.RSP_BROWSER === "webkit" ? webkit : chromium;
let browser;
try {
  browser = await engine.launch(process.env.RSP_BROWSER_EXECUTABLE ?
    {executablePath: process.env.RSP_BROWSER_EXECUTABLE} : {});
  for (const prefix of ["", "/review/m3"]) {
    for (const javaScriptEnabled of [false, true]) {
      const context = await browser.newContext({javaScriptEnabled, viewport: {width: 800, height: 900}});
      try {
        await context.route("**/*", route => {
          if (new URL(route.request().url()).origin === origin) return route.continue();
          external.push(route.request().url());
          return route.abort();
        });
        const page = await context.newPage();
        page.on("pageerror", error => errors.push(error.message));
        const start = performance.now();
        await page.goto(origin + prefix + "/index.html");
        await page.keyboard.press("Tab");
        assert.equal(await page.locator(":focus").textContent(), "Skip to content");
        await page.getByRole("navigation", {name: "Portal"}).getByRole("link", {name: "Catalogue"}).click();
        await page.getByRole("heading", {name: "Catalogue", exact: true}).first().waitFor();
        const digest = createHash("sha256").update(id).digest("hex");
        const artifact = `${origin}${prefix}/artifacts/${digest}.html`;
        const controls = page.locator("#interactive");
        if (javaScriptEnabled) {
          const search = controls.getByLabel("Search");
          await search.fill(term);
          await controls.getByRole("link", {name: new RegExp(id)}).waitFor();
          await search.fill("no-results-rehearsal-35ff");
          assert.match(await controls.getByRole("status").textContent(), /^0 matches/);
          await controls.getByRole("button", {name: "Reset"}).click();
          assert.equal(await search.inputValue(), "");
        }
        const detail = await page.goto(artifact);
        assert.equal(detail.status(), 200);
        assert.match(await page.locator("#normalized + pre").textContent(), new RegExp(id));
        if (javaScriptEnabled) {
          await controls.getByRole("heading", {name: "Exact directed edges"}).waitFor();
          const jump = controls.getByRole("link", {name: "Open the visible related artifacts in the catalogue"});
          await jump.click();
          await page.locator("#interactive").getByRole("status").waitFor();
          await page.goto(origin + prefix + "/diagnostics/index.html");
          const diagnostics = page.locator("#interactive");
          await diagnostics.getByRole("button", {name: "Export selected diagnostics"}).waitFor();
          const first = diagnostics.getByLabel("Select", {exact: true}).first();
          if (await first.count()) {
            await first.check();
            const [download] = await Promise.all([page.waitForEvent("download"),
              diagnostics.getByRole("button", {name: "Export selected diagnostics"}).click()]);
            const exported = JSON.parse(await readFile(await download.path(), "utf8"));
            assert.deepEqual(Object.keys(exported).sort(), ["completeness", "diagnostics", "scope"]);
            assert.equal(exported.diagnostics.length, 1);
          }
        }
        timings.push({prefix, javaScriptEnabled, elapsed_ms: Math.round(performance.now() - start)});
      } finally { await context.close(); }
    }
  }
  assert.deepEqual(external, []);
  assert.deepEqual(errors, []);
  assert.equal(await archive(), files);
  console.log(JSON.stringify({browser: browser.version(), engine: engine.name(), files, timings, external}));
} finally {
  if (browser) await browser.close();
  await new Promise(done => server.close(done));
}
