import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { fileURLToPath } from "node:url";
import { stripTypeScriptTypes } from "node:module";
import { chromium } from "@playwright/test";

const repo = fileURLToPath(new URL("../../", import.meta.url));
const modules = new Set(["/workspace/store.ts", "/workspace/limits.ts", "/canonical.ts"]);
const fixture = await readFile(repo + "/docs/planning/m3-implementation/fixtures/workspace-0.1.valid.json", "utf8");
const server = createServer(async (req, res) => {
  if (req.url === "/") {
    res.setHeader("Content-Type", "text/html");
    res.end("<!doctype html><title>Workspace transaction test</title>");
  } else if (modules.has(req.url)) {
    res.setHeader("Content-Type", "text/javascript");
    res.end(stripTypeScriptTypes(await readFile(repo + "/frontend/src" + req.url, "utf8")));
  } else {
    res.writeHead(404).end();
  }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
let browser;
try {
  const alternate = process.env.REQSPINDLE_EXPLORATORY_BROWSER;
  browser = await chromium.launch({ executablePath: alternate || chromium.executablePath() });
  if (!alternate) assert.equal(browser.version(), "145.0.7632.6");
  const ctx = await browser.newContext();
  const first = await ctx.newPage();
  const second = await ctx.newPage();
  const home = "http://127.0.0.1:" + server.address().port + "/";
  for (const page of [first, second]) {
    await page.goto(home);
    await page.evaluate(async (data) => {
      const { WorkspaceStore } = await import("/workspace/store.ts");
      window.proposal = JSON.parse(data);
      window.activate = (project) => WorkspaceStore.activate(project, () => {}, indexedDB, crypto);
    }, fixture);
  }
  assert.equal(await first.evaluate(async () => (await indexedDB.databases()).length), 0);
  for (const page of [first, second]) {
    await page.evaluate(async () => {
      window.store = await window.activate(window.proposal.project_id);
      window.initial = await window.store.read();
    });
  }
  assert.equal(await second.evaluate(() => window.initial), null);
  const next = await first.evaluate(() => window.store.confirm(null, window.proposal));
  assert.equal(next.state, "committed");
  const stale = await second.evaluate(() => window.store.confirm(null, window.proposal));
  assert.equal(stale.state, "stale");
  assert.equal(stale.current.revision, next.revision);
  const outsider = await second.evaluate(async () => {
    const other = await window.activate("12345678-0000-4000-8000-000000000099");
    return await other.read();
  });
  assert.equal(outsider, null);
  const erased = await first.evaluate(token => window.store.erase(token), next.revision);
  assert.deepEqual(erased, {state: "committed", revision: null});
  assert.equal(await second.evaluate(() => window.store.read()), null);
  process.stdout.write(JSON.stringify({
    browser: browser.version(),
    exploratory: Boolean(alternate),
    results: ["no database before activation", "initial partition empty", "committed replacement",
              "stale tab received current revision", "different project isolated",
              "explicit erase observed by second tab"]
  }) + "\n");
} finally {
  await browser?.close();
  await new Promise(resolve => server.close(resolve));
}
