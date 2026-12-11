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
  await page.goto(origin + prefix + "decomposition/index.html");
  const panel = page.locator("#interactive");
  await panel.getByLabel("Roots").selectOption("ALL-REQ-001");
  const tree = panel.locator("section > ul").first();
  const edges = panel.locator("section > ul").last().locator("li");
  const jump = panel.getByRole("link", {name: "Open the visible related artifacts in the catalogue"});
  const suffix = id => Number(id.split("-").at(-1));
  const snapshot = async () => {
    const occurrences = (await tree.locator("a").allTextContents()).map(suffix);
    return {
      status: await panel.getByRole("status").textContent(),
      visible: [...new Set(occurrences)].sort(),
      occurrencesOfSharedLeaf: occurrences.filter(n => n === 4).length,
      tuples: await Promise.all((await edges.all()).map(async row => {
        assert.match(await row.textContent(), /· derives_from ·/u);
        return (await row.locator("a").allTextContents()).map(suffix).join(">");
      })).then(tuples => tuples.sort()),
      jumpIds: JSON.parse(new URL(await jump.getAttribute("href")).searchParams.get("ids")).map(suffix).sort(),
    };
  };
  async function observe(label, nodes, tuples, occurrences, related) {
    const current = await snapshot();
    console.log(JSON.stringify({ label, ...current }));
    assert.equal(current.status, `${nodes.length} unique artifacts and ${tuples.length} directed edges.`);
    assert.deepEqual(current.visible, nodes);
    assert.deepEqual(current.tuples, tuples);
    assert.equal(current.occurrencesOfSharedLeaf, occurrences);
    assert.deepEqual(current.jumpIds, related);
  }
  async function toggle(n) {
    await tree.getByRole("link", {name: "ALL-REQ-00" + n, exact: true})
      .locator("xpath=following-sibling::button[1]").click();
  }
  const both = ["2>1", "3>1", "4>2", "4>3"];
  await observe("expanded", [1,2,3,4], both, 2, [2,3,4]);
  await toggle(2);
  await observe("only 003 expanded", [1,2,3,4], ["2>1","3>1","4>3"], 1, [2,3,4]);
  await toggle(3);
  await observe("both collapsed", [1,2,3], ["2>1","3>1"], 0, [2,3]);
  const popup = await browser.newPage();
  await popup.goto(await jump.getAttribute("href"));
  await popup.locator("#interactive").getByRole("status").waitFor();
  const catalogueIds = (await popup.locator("#interactive ol > li > a").allTextContents())
    .map(row => suffix(row.split(" · ")[0])).sort();
  assert.deepEqual(catalogueIds, [2,3]);
  console.log(JSON.stringify({catalogueIds}));
  await popup.close();
  await toggle(2);
  await observe("only 002 expanded", [1,2,3,4], ["2>1","3>1","4>2"], 1, [2,3,4]);
  await toggle(3);
  await observe("expanded again", [1,2,3,4], both, 2, [2,3,4]);
  await panel.getByLabel("Direction").selectOption("outgoing");
  await panel.getByLabel("Roots").selectOption("ALL-REQ-004");
  await observe("outgoing from shared descendant", [1,2,3,4], both, 1, [1,2,3]);
  assert.deepEqual(external, []);
  console.log(JSON.stringify({browser: browser.version(), external}));
} finally {
  await browser.close();
  server.close();
}
