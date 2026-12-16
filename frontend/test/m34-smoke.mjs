/**
 * M3.4 browser smoke (RSP-TST-123, 273, 279, 327-331).
 * Usage: node m34-smoke.mjs <standalone> [<federated> <cli-first.json> <cli-first.csv>]
 * The standalone bytes are served both at the server root and under a nested path.
 */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFile} from "node:fs/promises";
import {createServer} from "node:http";
import {extname, resolve, sep} from "node:path";
import {chromium} from "@playwright/test";
import {assertOnlyPreferences} from "./preferences-check.mjs";

const roots = new Map([["standalone", resolve(process.argv[2])]]);
if (process.argv[3]) roots.set("federated", resolve(process.argv[3]));
const types = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".svg": "image/svg+xml", ".json": "application/json", ".png": "image/png"};
const base = "/test/nested/m34";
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
const expectedJson = process.argv[4] ? JSON.parse(await readFile(process.argv[4], "utf8")) : undefined;
const expectedCsv = process.argv[5] ? await readFile(process.argv[5]) : undefined;
const hash = value => createHash("sha256").update(value).digest("hex");
const artifact = id => `artifacts/${hash(id)}.html`;
const documentRoute = (source, path) => `documents/${hash(JSON.stringify([source, path]))}.html`;
const browser = await chromium.launch({executablePath: process.env.CHROME_BIN, args: ["--no-sandbox"]});
const checks = [];
try {
  const context = await browser.newContext({viewport: {width: 1100, height: 900}, acceptDownloads: true});
  const requests = [], errors = [];
  await context.route(target => target.origin !== origin, route => {
    requests.push(route.request().url());
    return route.abort();
  });
  await context.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {value: {writeText: async value => { window.copied = value; }}});
  });
  const page = await context.newPage();
  page.on("pageerror", error => errors.push(error.message));
  const results = () => page.locator(".search-results li").evaluateAll(rows => rows.map(row => row.textContent.trim()));
  const download = async link => {
    const pending = page.waitForEvent("download");
    await link.click();
    return readFile(await (await pending).path());
  };
  for (const url of mounts) {
  const where = url === origin ? "root" : "nested";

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
  checks.push(`${where}: ` + "header search (overview, detail, URL-sensitive query)");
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
  checks.push(`${where}: ` + "global results: exact ID/path, filters, reset, unselected term, navigation");

  // N2: the artifact catalogue remains separate and unchanged.
  await page.goto(refine.replace(/^.*\/catalogue\//u, `${url}/catalogue/`));
  await page.locator("[data-artifact-id]").first().waitFor();
  assert.equal(await page.locator("#global-query").inputValue(), "");
  checks.push(`${where}: ` + "artifact catalogue refinement link");

  // RSP-TST-327 / 328 / 330: document page navigation, keyboard focus, rendering.
  await page.goto(`${url}/${documentRoute("minimal", "docs/guide.md")}`);
  // M3.6: the leading title heading is the page title, so the first Contents entry is the first section.
  const toc = page.locator(".document-contents a").first();
  await toc.focus();
  assert.equal(await toc.evaluate(node => node === document.activeElement && node.matches(":focus-visible")), true);
  await page.keyboard.press("Enter");
  assert.equal(new URL(page.url()).hash, "#u-" + hash("café").slice(0, 24));
  await page.locator(".document-markdown .mermaid-diagram").first().scrollIntoViewIfNeeded();
  await page.locator(".document-markdown .diagram-drawing svg").first().waitFor();
  // RSP-TST-330 / REQ-353: the shared Mermaid controls and exports operate on document pages.
  const diagram = page.locator(".mermaid-diagram").filter({hasText: "A --> B"});  // stable while moved into the dialog
  const drawing = diagram.locator(".diagram-drawing");
  await diagram.getByRole("button", {name: "Zoom in", exact: true}).click();
  assert.match(await drawing.getAttribute("style"), /scale\(1\.25\)/u);
  await diagram.getByRole("button", {name: "Reset diagram", exact: true}).click();
  assert.match(await drawing.getAttribute("style"), /scale\(1\)/u);
  await diagram.getByRole("region", {name: /^Diagram\. .*Arrow keys pan/u}).focus();
  await page.keyboard.press("+");
  assert.match(await drawing.getAttribute("style"), /scale\(1\.25\)/u);
  await page.keyboard.press("0");
  await diagram.getByRole("button", {name: "Enlarge diagram", exact: true}).click();
  await page.getByRole("dialog").waitFor();
  await page.keyboard.press("Escape");
  assert.equal(await page.getByRole("dialog").count(), 0);
  for (const format of ["SVG", "PNG"]) {
    // Copy source and the exports are grouped in the shared Diagram actions disclosure.
    const actions = diagram.locator(".diagram-actions");
    if (!await actions.evaluate(node => node.open)) await actions.locator("summary").click();
    await diagram.getByRole("button", {name: `Export ${format}`, exact: true}).click();
    const bytes = await download(diagram.getByRole("link", {name: `Download ${format}`, exact: true}));
    if (format === "SVG") {
      const text = bytes.toString("utf8");
      assert.match(text, /^<svg[\s\S]*>A<[\s\S]*>B</u);
      assert.doesNotMatch(text, /<image|<feImage|<img|<script|onerror=|foreignObject/u);
    } else assert.deepEqual([...bytes.subarray(0, 8)], [137, 80, 78, 71, 13, 10, 26, 10]);
  }
  checks.push(`${where}: ` + "document Mermaid controls, keyboard zoom, enlarge, SVG and PNG exports");
  // Integration impact (RSP-TST-330 with the integrated Mermaid controls): on a document page that also
  // contains an invalid diagram, the valid diagram keeps the actions disclosure, pointer-anchored wheel zoom
  // and the narrow icon-only toolbar.
  {
    const menu = diagram.locator(".diagram-actions"), toggle = menu.locator("summary");
    const isOpen = () => menu.evaluate(node => node.open);
    const zoom = () => drawing.evaluate(node => new DOMMatrix(getComputedStyle(node).transform).a);
    await page.goto(`${url}/${documentRoute("minimal", "docs/guide.md")}`);
    await diagram.scrollIntoViewIfNeeded();
    await drawing.locator("svg").waitFor();
    assert.equal(await isOpen(), false);
    assert.equal(await diagram.getByRole("button", {name: "Copy source", exact: true}).count(), 0);
    assert.deepEqual(await diagram.locator(".diagram-controls > button").evaluateAll(nodes => nodes.map(node => node.getAttribute("aria-label"))),
      ["Enlarge diagram", "Zoom in", "Zoom out", "Reset diagram"]);
    await toggle.focus();
    await page.keyboard.press("Enter");
    assert.equal(await isOpen(), true);
    await page.keyboard.press("Tab");
    assert.match(await page.locator(":focus").textContent(), /Copy source/u);
    await page.keyboard.press("Enter");
    assert.equal(await isOpen(), false);
    assert.equal(await page.evaluate(() => window.copied), await diagram.locator(".diagram-source code").textContent());
    assert.equal(await toggle.evaluate(node => node === document.activeElement), true);
    await page.keyboard.press("Space");
    assert.equal(await isOpen(), true);
    await page.keyboard.press("Escape");
    assert.equal(await isOpen(), false);
    const node = drawing.locator(".node").first();
    const before = await node.boundingBox(), anchor = {x: before.x + before.width / 2, y: before.y + before.height / 2};
    const scroll = await page.evaluate(() => scrollY);
    await page.mouse.move(anchor.x, anchor.y);
    await page.mouse.wheel(0, -120);
    await drawing.evaluate(node => new Promise(done => {
      const check = () => new DOMMatrix(getComputedStyle(node).transform).a > 1 ? done() : requestAnimationFrame(check);
      check();
    }));
    const after = await node.boundingBox();
    assert.ok(Math.abs(after.x + after.width / 2 - anchor.x) < 1 && Math.abs(after.y + after.height / 2 - anchor.y) < 1);
    assert.equal(await page.evaluate(() => scrollY), scroll);
    await diagram.getByRole("button", {name: "Reset diagram", exact: true}).click();
    assert.equal(await zoom(), 1);
    await page.setViewportSize({width: 360, height: 850});
    await diagram.scrollIntoViewIfNeeded();
    for (const button of await diagram.locator(".diagram-controls > button").all()) {
      assert.equal(await button.getAttribute("title"), await button.getAttribute("aria-label"));
      assert.equal(await button.locator(".diagram-button-label").evaluate(node => getComputedStyle(node).display), "none");
      assert.equal(await button.locator(".portal-icon").isVisible(), true);
    }
    await toggle.click();
    const panel = await diagram.locator(".diagram-actions-panel").boundingBox();
    assert.ok(panel.x >= 0 && panel.x + panel.width <= 360);
    assert.equal(await diagram.getByRole("button", {name: /Export (SVG|PNG)/u}).count(), 2);
    await page.keyboard.press("Escape");
    await page.setViewportSize({width: 1100, height: 900});
    checks.push(`${where}: ` + "document Mermaid actions disclosure, source copy, wheel zoom at pointer, narrow icon toolbar");
  }
  const invalid = page.locator(".document-markdown .mermaid-diagram").nth(1);
  await invalid.scrollIntoViewIfNeeded();
  await invalid.getByText(/^Diagram unavailable/u).waitFor();
  assert.equal(await invalid.locator("details.diagram-source").evaluate(node => node.open), true);
  assert.match(await page.locator(".document-markdown pre code").filter({hasText: "print"}).textContent(), /print/u);
  await page.getByRole("button", {name: "Enlarge image: authorized"}).click();
  await page.getByRole("dialog").waitFor();
  await page.keyboard.press("Escape");
  assert.equal(await page.locator(".unavailable-link").count(), 2);
  await page.goto(`${url}/${documentRoute("minimal", "docs/guide.md")}#h-setup-1`);
  assert.equal(await page.locator("#h-setup-1").textContent(), "Setup");
  checks.push(`${where}: ` + "document page: TOC keyboard, direct section URL, valid and invalid Mermaid, image enlarge, unavailable links");

  await page.goto(`${url}/documents/tree.html`);
  const summary = page.locator(".document-tree summary").first();
  await summary.focus();
  await page.keyboard.press("Enter");
  assert.equal(await page.locator(".document-tree details").first().evaluate(node => node.open), false);
  await page.keyboard.press("Enter");
  await page.getByRole("link", {name: "notes.md"}).focus();
  await page.keyboard.press("Enter");
  await page.waitForURL(new RegExp(documentRoute("minimal", "docs/notes.md") + "$", "u"));
  checks.push(`${where}: ` + "tree view keyboard disclosure and navigation");

  // Review finding F1: a missing-section declaration keeps a working backlink without a section anchor.
  await page.goto(`${url}/${documentRoute("minimal", "docs/section-only.md")}`);
  // M3.6 (RSP-REQ-327): declaring items sit in a disclosure that is closed by default.
  await page.locator("summary:has(#referring)").click();
  const backlink = page.locator('section[aria-labelledby="referring"] li');
  assert.match(await backlink.innerText(), /DEMO-UC-001 Check the service · Section unavailable: #absent \(section missing\)/u);
  assert.equal(await backlink.getByRole("link").count(), 1);
  await backlink.getByRole("link").click();
  await page.waitForURL(new RegExp(artifact("DEMO-UC-001") + "$", "u"));
  checks.push(`${where}: ` + "missing-section backlink");

  await page.setViewportSize({width: 390, height: 900});
  for (const route of [documentRoute("minimal", "docs/guide.md"), "documents/index.html", "documents/tree.html",
                       "search/index.html?q=caf%C3%A9", artifact("DEMO-UC-001")]) {
    await page.goto(`${url}/${route}`);
    assert(await page.locator("html").evaluate(html => html.scrollWidth <= html.clientWidth), route);
  }
  await page.setViewportSize({width: 1100, height: 900});
  checks.push(`${where}: ` + "narrow viewport without page-level horizontal overflow");
  }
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

    // RSP-TST-273 / REQ-284: source controls on portal data 0.5.
    await page.goto(`${federated}/sources/index.html`);
    const sourcesText = await page.locator("main").innerText();
    assert.match(sourcesText, /first/u);
    assert.match(sourcesText, /second/u);
    await page.goto(`${federated}/catalogue/index.html`);
    const list = page.locator("#interactive");
    await list.getByRole("status").waitFor();
    await list.getByText("Filters", {exact: true}).first().click();
    await list.getByRole("listbox", {name: "Source", exact: true}).selectOption("second");
    assert.deepEqual(await list.locator("[data-artifact-id]").evaluateAll(rows => rows.map(row => row.dataset.artifactId)),
      ["SECOND-REQ-001"]);
    await page.goto(`${federated}/rules/index.html`);
    await page.locator("#interactive").getByRole("combobox", {name: /^Source/u}).selectOption("second");
    await page.locator("#interactive").getByRole("table").first().waitFor();
    checks.push("federated portal data 0.5: sources page, catalogue source filter, rules source selection");

    // RSP-TST-279 / REQ-290: federated traceability scope and exports on portal data 0.5.
    await page.goto(`${federated}/traceability/index.html?source=first`);
    await page.getByText("1 visible requirements", {exact: false}).first().waitFor();
    await page.getByRole("button", {name: "Prepare JSON"}).click();
    const json = JSON.parse((await download(page.getByRole("link", {name: "Download JSON"}))).toString("utf8"));
    assert.equal(json.requirements[0].source, "first");
    if (expectedJson) assert.deepEqual(json, expectedJson);
    await page.getByRole("button", {name: "Prepare CSV"}).click();
    const csv = await download(page.getByRole("link", {name: "Download CSV"}));
    if (expectedCsv) assert.ok(csv.equals(expectedCsv), "CSV differs from the CLI");
    checks.push(`federated traceability source scope with JSON${expectedJson ? " and CSV CLI parity" : ""}`);
  }
  assert.deepEqual(requests, []);
  assert.deepEqual(errors, []);
  await assertOnlyPreferences(page);
  checks.push("no external requests or page errors; browser storage limited to permitted preferences");
  console.log(JSON.stringify({passed: checks}, null, 1));
} finally {
  await browser.close();
  server.close();
}
