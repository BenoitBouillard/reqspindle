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
if (process.argv[6]) roots.set("closure", resolve(process.argv[6]));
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
  if (process.env.RSP_MERMAID) {
    // RSP-TST-319: the shared Markdown path also renders a federated source body.
    await page.locator(".mermaid-diagram").scrollIntoViewIfNeeded();
    await page.locator(".diagram-drawing svg").waitFor();
    assert.match(await page.locator(".diagram-source code").textContent(), /first/);
  }
  await page.getByRole("link", {name: /SECOND-REQ-001/}).first().click();
  if (process.env.RSP_MERMAID) {
    await page.locator(".mermaid-diagram").scrollIntoViewIfNeeded();
    await page.locator(".diagram-drawing svg").waitFor();
    assert.match(await page.locator(".diagram-source code").textContent(), /second/);
  }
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
  if (roots.has("closure")) {
    const closure = url + "/closure";
    const panel = page.locator("#interactive");
    const textOf = () => panel.innerText();
    const idsOf = () => panel.locator("[data-artifact-id]").evaluateAll(rows => rows.map(row => row.dataset.artifactId));

    await page.goto(closure + "/index.html");
    await page.getByText("Complete collection", {exact: false}).first().waitFor();
    assert.match(await page.locator("main").innerText(), /2 of 4 approved requirements/);
    await page.getByRole("link", {name: "View sources", exact: true}).click();
    const sources = await page.locator("main").innerText();
    assert.match(sources, /first → second/);
    assert.match(sources, /second → first/);
    assert.match(sources, /third → first/);

    await page.goto(closure + "/catalogue/requirement/index.html");
    await panel.getByRole("status").waitFor();
    await panel.getByText("Filters", {exact: true}).first().click();
    await panel.getByRole("listbox", {name: "Source", exact: true}).selectOption("first");
    await panel.getByLabel("Search", {exact: true}).fill("SYS-REQ-001");
    assert.deepEqual(await idsOf(), ["SYS-REQ-001"]);
    await panel.getByRole("link", {name: "SYS-REQ-001", exact: true}).first().click();
    assert.equal(new URL(page.url()).pathname.split("/").at(-1), artifact("SYS-REQ-001").split("/").at(-1));
    await page.getByRole("link", {name: /SRV-CMP-001/}).first().click();
    assert.equal(new URL(page.url()).pathname.split("/").at(-1), artifact("SRV-CMP-001").split("/").at(-1));
    await page.goBack();
    assert.equal(new URL(page.url()).pathname.split("/").at(-1), artifact("SYS-REQ-001").split("/").at(-1));

    for (const graph of ["graph", "decomposition"]) {
      await page.goto(closure + "/" + graph + "/index.html?root=SYS-REQ-001");
      await panel.locator(".graph-root-picker summary").click();
      await panel.getByRole("combobox", {name: /^Focus source/}).selectOption("second");
      assert.equal(await panel.locator(".graph-root-results").getByText(/SYS-REQ-/).count(), 0);
      if (graph === "graph") {
        await panel.locator(".graph-root-results").getByText(/SRV-CMP-001/).waitFor();
      }
      await panel.locator(".graph-filters summary").click();
      const ownerGroup = panel.getByRole("group", {name: "Source population"});
      await ownerGroup.getByRole("checkbox", {name: "first", exact: true}).focus();
      await page.keyboard.press("Space");
      assert.equal(await ownerGroup.getByRole("checkbox", {name: "first", exact: true}).isChecked(), true);
      await panel.getByText("Exact directed edges", {exact: true}).click();
      const edges = panel.getByRole("region", {name: "Exact directed edges table"});
      await edges.getByText("Boundary target", {exact: false}).first().waitFor();
      assert.match(await textOf(), /SYS-REQ-001/);
    }

    await page.goto(closure + "/diagnostics/index.html");
    const choose = () => panel.getByRole("combobox", {name: /^Source/});
    await choose().selectOption("third");
    await panel.locator("tbody").getByText("FW-REQ-001", {exact: false}).first().waitFor();
    assert.doesNotMatch(await panel.locator("tbody").innerText(), /SYS-REQ-002/);
    await choose().selectOption("first");
    assert.doesNotMatch(await panel.locator("tbody").innerText(), /FW-REQ-001/);

    await page.goto(closure + "/rules/index.html");
    await choose().selectOption("first");
    const rule = panel.getByRole("row").filter({hasText: "REQUIREMENT_WITHOUT_TEST_COVERAGE"});
    assert.match(await rule.innerText(), /error/);
    await choose().selectOption("second");
    assert.match(await rule.innerText(), /off/);
    await page.goto(closure + "/waivers/index.html");
    await choose().selectOption("first");
    await panel.locator("tbody").getByText(/SYS-REQ-002/).first().waitFor();
    await choose().selectOption("second");
    assert.doesNotMatch(await textOf(), /SYS-REQ-002/);

    await page.goto(closure + "/traceability/index.html?source=first");
    await panel.getByText(/Global coverage 2\/4.*Scoped coverage 1\/2/).waitFor();
    assert.match(await textOf(), /SRV-TST-001/);
    await page.goto(closure + "/traceability/index.html?source=first&matrix=source-verification");
    await panel.getByRole("cell", {name: "second", exact: true}).waitFor();
    assert.equal(await panel.getByRole("cell", {name: "first", exact: true}).count(), 1);
    await page.goto(closure + "/index.html");
    assert.match(await page.locator("main").innerText(), /2 of 4 approved requirements/);
  }
  assert.deepEqual(requests, []);
  assert.deepEqual(errors, []);
  console.log("Chrome passed full, source-local and diagnostic consultation and CLI JSON parity");
} finally {
  await browser.close();
  await new Promise(done => server.close(done));
}
