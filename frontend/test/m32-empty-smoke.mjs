/** Installed Chrome acceptance for the complete, partial and unavailable views in RSP-TST-212. */
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, resolve, sep } from "node:path";
import { chromium } from "@playwright/test";

const fixtures = [["zero", process.argv[2]], ["nine", process.argv[3]],
  ["partial", process.argv[4]], ["diagnostic", process.argv[5]]];
assert(fixtures.every(([, path]) => path), "Provide zero, nine, partial, and diagnostic portals");
const contentTypes = {".html": "text/html", ".css": "text/css", ".js": "text/javascript",
  ".json": "application/json", ".svg": "image/svg+xml"};
const prefixes = ["", "/nested/project"];
const types = ["actor", "component", "decision", "interface", "release", "requirement",
  "risk", "test_case", "test_execution", "use_case"];
const rows = [];

for (const [fixture, directory] of fixtures) {
  const root = resolve(directory);
  const server = createServer(async (req, res) => {
    try {
      const url = new URL(req.url, "http://localhost");
      const relative = decodeURIComponent(url.pathname.replace(/^\/nested\/project\//, "/"));
      const path = resolve(root, "." + relative);
      if (!path.startsWith(root + sep)) return res.writeHead(404).end();
      const bytes = await readFile(path);
      res.setHeader("Content-Type", contentTypes[extname(path)] ?? "application/octet-stream");
      res.end(bytes);
    } catch {
      res.writeHead(404).end();
    }
  });
  await new Promise(resolveListening => server.listen(0, "127.0.0.1", resolveListening));
  const origin = "http://127.0.0.1:" + server.address().port;
  const browser = await chromium.launch({executablePath: process.env.RSP_BROWSER_EXECUTABLE});
  try {
    for (const prefix of prefixes) {
      const base = origin + prefix;
      const context = await browser.newContext({serviceWorkers: "block"});
      const requests = [], external = [], errors = [];
      await context.route("**/*", route => {
        const url = route.request().url();
        if (!url.startsWith(base + "/")) {
          external.push(url);
          return route.abort();
        }
        requests.push(url);
        return route.continue();
      });
      const page = await context.newPage();
      page.on("pageerror", error => errors.push(String(error)));
      const go = async route => assert.equal((await page.goto(base + route)).status(), 200);
      await go("/index.html");
      await page.keyboard.press("Tab");
      assert.equal(await page.evaluate(() => document.activeElement.textContent), "Skip to content");
      await page.keyboard.press("Enter");
      assert.equal(await page.evaluate(() => document.activeElement.id), "main");
      const indicators = await page.locator(".indicator-count").allTextContents();
      const diagnostic = fixture === "diagnostic";
      const empty = fixture === "zero" || fixture === "nine";
      if (diagnostic) {
        assert(indicators.every(value => value === "Unavailable"));
        await page.getByText("The engineering graph is unavailable in this build.").waitFor();
      } else if (empty) {
        assert(indicators.length >= 10 && indicators.every(value => value === "0"));
        await page.getByText("No engineering artifacts have been declared.").waitFor();
        assert.equal(await page.locator("svg.lifecycle-bar").count(), 0);
      } else {
        assert.equal(await page.locator('[data-indicator="actor"] .indicator-count').textContent(), "1");
      }

      for (const type of ["", ...types]) {
        await go("/catalogue/" + (type ? type + "/" : "") + "index.html");
        if (diagnostic) {
          await page.getByText("Engineering graph is unavailable.", {exact: true}).waitFor();
          assert.equal(await page.getByRole("table").count(), 0);
        } else if (empty) {
          await page.getByText("No matching artifacts.", {exact: true}).waitFor();
          assert.equal(await page.locator("tbody [data-artifact-id]").count(), 0);
        } else if (type === "" || type === "actor") {
          await page.locator('tbody [data-artifact-id="DEMO-ACT-001"]').waitFor();
        }
      }

      for (const route of ["/graph/index.html", "/decomposition/index.html"]) {
        await go(route);
        if (diagnostic) {
          await page.getByText("Engineering graph is unavailable.", {exact: true}).waitFor();
        } else {
          const count = fixture === "partial" && route === "/graph/index.html" ? 1 : 0;
          await page.getByText(new RegExp(`^${count} unique artifacts and 0 directed edges`)).waitFor();
          if (empty) await page.getByText(/No artifacts are available to explore\./).waitFor();
        }
        assert.doesNotMatch(await page.locator("main").textContent(), /NaN|Infinity|coverage\s*\d|percent complete/i);
      }
      assert.equal(await page.getByRole("progressbar").count(), 0);
      assert.deepEqual(external, []);
      assert.deepEqual(errors, []);
      assert(requests.length > 10);
      rows.push({fixture, prefix: prefix || "/", local_requests: requests.length});
      await context.close();
    }
  } finally {
    await browser.close();
    await new Promise(resolveClosed => server.close(resolveClosed));
  }
}
console.log(JSON.stringify(rows));
