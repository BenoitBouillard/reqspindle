import assert from "node:assert/strict";
import {createServer} from "node:http";
import {readFile} from "node:fs/promises";
import {resolve} from "node:path";
import {chromium} from "playwright";

const directory = resolve(process.argv[2]);
const prefix = "/nested/";
const server = createServer(async (req, res) => {
  const path = new URL(req.url, "http://localhost").pathname;
  try {
    assert.ok(path.startsWith(prefix));
    const file = resolve(directory, path.slice(prefix.length));
    assert.ok(file.startsWith(directory + "/"));
    res.setHeader("Content-Type", file.endsWith(".js") ? "text/javascript" :
      file.endsWith(".css") ? "text/css" : file.endsWith(".json") ? "application/json" : "text/html");
    res.end(await readFile(file));
  } catch {
    res.statusCode = 404;
    res.end();
  }
});
await new Promise(ready => server.listen(0, "127.0.0.1", ready));
const origin = "http://127.0.0.1:" + server.address().port;
const browser = await chromium.launch({executablePath: "/usr/bin/chromium"});
try {
  const page = await browser.newPage({viewport: {width: 390, height: 800}});
  const external = [];
  page.on("request", req => { if (!req.url().startsWith(origin + "/")) external.push(req.url()); });
  if (process.argv[3] === "self") {
    const start = Date.now();
    await page.goto(origin + prefix + "catalogue/index.html");
    const panel = page.locator("#interactive");
    await panel.getByLabel("Search").fill("RSP-REQ-074");
    const search_ms = Date.now() - start;
    assert.equal(await panel.locator("ol > li").count(), 1);
    const graph = Date.now();
    await page.goto(origin + prefix + "graph/index.html");
    await panel.getByLabel("Roots").selectOption("RSP-REQ-074");
    console.log(JSON.stringify({browser: browser.version(), search_ms, graph_ms: Date.now() - graph,
      graph: await panel.getByRole("status").textContent(), external}));
  } else {
    await page.goto(origin + prefix + "decomposition/index.html");
    const panel = page.locator("#interactive");
    await panel.getByLabel("Roots").selectOption("ALL-REQ-001");
    const tree = panel.locator("section > ul").first();
    const snapshot = async () => ({status: await panel.getByRole("status").textContent(),
      visible: [...new Set(await tree.locator("a").allTextContents())].sort(),
      occurrencesOfSharedLeaf: await tree.getByRole("link", {name: "ALL-REQ-004", exact: true}).count(),
      listedEdges: await panel.locator("section > ul").last().locator("li").count(),
      jumpIds: JSON.parse(new URL(await panel.getByRole("link", {
        name: "Open the visible related artifacts in the catalogue"
      }).getAttribute("href")).searchParams.get("ids")).sort()});
    const close = async id => {
      // Click the toggle immediately following the unique parent link.
      await tree.getByRole("link", {name: id, exact: true}).locator("xpath=following-sibling::button[1]").click();
    };
    const before = await snapshot();
    await close("ALL-REQ-002");
    const one = await snapshot();
    await close("ALL-REQ-003");
    const both = await snapshot();
    assert.equal(before.occurrencesOfSharedLeaf, 2);
    assert.equal(one.occurrencesOfSharedLeaf, 1);
    assert.equal(both.occurrencesOfSharedLeaf, 0);
    assert.deepEqual(both.visible, ["ALL-REQ-001", "ALL-REQ-002", "ALL-REQ-003"]);
    assert.ok(both.jumpIds.includes("ALL-REQ-004"));
    console.log(JSON.stringify({browser: browser.version(), before, one, both, external}, null, 2));
  }
} finally {
  await browser.close();
  server.close();
}
