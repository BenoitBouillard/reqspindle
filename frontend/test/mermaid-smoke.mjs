/** RSP-TST-319–324, NB-01–06 and M3.3 final-review obligations. Installed portal only. */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {createServer} from "node:http";
import {readFile, writeFile} from "node:fs/promises";
import {resolve, extname, sep} from "node:path";
import {chromium} from "@playwright/test";
import {checkDiagramControls} from "./mermaid-controls-smoke.mjs";

const root = resolve(process.argv[2]), cases = JSON.parse(await readFile(process.argv[3], "utf8"));
const exported = new Map(), retrieved = [], unexpected = [], blocked = [], results = [];
const types = {".html":"text/html", ".js":"text/javascript", ".json":"application/json", ".svg":"image/svg+xml", ".png":"image/png", ".css":"text/css", ".txt":"text/plain"};
const server = createServer(async (req, res) => {
  try {
    let path = decodeURIComponent(new URL(req.url, "http://local").pathname).replace(/^\/nested\/portal/, "");
    if (path === "/authored.svg") { retrieved.push(path); res.setHeader("Content-Type", "image/svg+xml"); res.end('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><rect width="16" height="16" fill="red"/></svg>'); return; }
    if (path === "/authored.png") { retrieved.push(path); res.setHeader("Content-Type", "image/png"); res.end(Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScLttAAAAABJRU5ErkJggg==", "base64")); return; }
    if (exported.has(path)) { res.setHeader("Content-Type", types[extname(path)]); res.end(exported.get(path)); return; }
    if (path.endsWith("/")) path += "index.html";
    const file = resolve(root, "." + path);
    if (!file.startsWith(root + sep)) throw new Error("Traversal");
    res.setHeader("Content-Type", types[extname(file)] ?? "application/octet-stream");
    res.end(await readFile(file));
  } catch { res.statusCode = 404; res.end("Missing"); }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
const origin = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({executablePath: process.env.RSP_BROWSER_EXECUTABLE ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
const context = await browser.newContext({viewport:{width:1100,height:850}});
await context.route("**/*", route => {
  const url = new URL(route.request().url());
  if (["blob:", "data:"].includes(url.protocol) || url.origin === origin) return route.continue();
  if (route.request().isNavigationRequest() && url.href === "https://example.invalid/allowed") return route.fulfill({contentType:"text/html", body:"Allowed navigation"});
  unexpected.push(url.href); return route.abort();
});
await context.addInitScript(() => {
  window.ownedUrls = new Set(); window.csp = []; window.copied = "";
  const create = URL.createObjectURL, revoke = URL.revokeObjectURL;
  URL.createObjectURL = blob => { const url = create(blob); window.ownedUrls.add(url); return url; };
  URL.revokeObjectURL = url => { window.ownedUrls.delete(url); revoke(url); };
  Object.defineProperty(navigator, "clipboard", {value: {writeText: async value => { window.copied = value; }}});
  document.addEventListener("securitypolicyviolation", event => window.csp.push({directive:event.effectiveDirective, blocked:event.blockedURI}));
});
const page = await context.newPage();
page.setDefaultTimeout(20000);
const path = id => "/artifacts/" + createHash("sha256").update(id).digest("hex") + ".html";
const route = (name, prefix = "") => origin + prefix + path(cases[name].id);
async function showActions(block) {
  const menu = block.locator(".diagram-actions");
  if (!await menu.evaluate(node => node.open)) await menu.locator("summary").click();
}
async function diagramAction(block, label) {
  await showActions(block);
  await block.getByRole("button", {name:label,exact:true}).click();
}
async function loaded(name, prefix = "", success = true) {
  await page.goto(route(name, prefix));
  const block = page.locator(".mermaid-diagram").first();
  await block.scrollIntoViewIfNeeded();
  await page.waitForFunction(() => {
    const status = document.querySelector(".mermaid-diagram [role=status]");
    return document.querySelector(".mermaid-diagram .diagram-drawing svg") || status?.textContent.startsWith("Diagram unavailable:");
  });
  await showActions(block);
  if (success) {
    assert.equal(await block.getByRole("button", {name:"Export SVG",exact:true}).isEnabled(), true, `${name}: ${await block.getByRole("status").textContent()}`);
    assert.equal(await block.locator(".diagram-source code").textContent(), cases[name].source);
  }
  return block;
}
try {
  // Manifest, actual bundles, inventory and repeat generation are checked against installed output.
  const manifest = JSON.parse(await readFile(resolve(root, "manifest.json"), "utf8"));
  for (const item of manifest.inventory) {
    const bytes = await readFile(resolve(root, item.path));
    assert.equal(bytes.length, item.size); assert.equal(createHash("sha256").update(bytes).digest("hex"), item.sha256);
  }
  const proof = JSON.parse(await readFile(resolve(root, "generation.json"), "utf8"));
  const typesSeen = new Set();
  for (const entry of proof.input.graph.artifacts) {
    const record = entry.record;
    if (typesSeen.has(record.type)) continue;
    typesSeen.add(record.type);
    await page.goto(origin + path(record.id));
    await page.locator(".mermaid-diagram").first().scrollIntoViewIfNeeded();
    await page.locator(".diagram-drawing svg").first().waitFor();
    assert.match(await page.locator(".artifact-markdown").textContent(), /Ordinary Markdown/);
    assert.equal(await page.locator(".artifact-markdown strong").textContent(), "Retained");
    assert.equal(await page.locator(".diagram-drawing a").count(), 0);
  }
  assert.equal(typesSeen.size, 10);
  results.push("all ten artifact kinds; ordinary Markdown/code preserved; ID labels remain documentary");
  for (const prefix of ["", "/nested/portal"]) {
    let engineRequests = 0;
    // Asset names are content-addressed, so use the page's actual descriptor.
    await page.goto(origin + prefix + "/index.html");
    const asset = new URL(await page.locator("html").getAttribute("data-mermaid-asset"), page.url()).href;
    const listener = request => { if (request.url() === asset) engineRequests++; };
    page.on("request", listener);
    await page.goto(origin + prefix + "/index.html");
    assert.equal(engineRequests, 0);
    await page.goto(route("offscreen", prefix));
    await page.waitForTimeout(100);
    assert.equal(engineRequests, 0);
    await page.locator(".mermaid-diagram").scrollIntoViewIfNeeded();
    await page.locator(".diagram-drawing svg").waitFor();
    assert.equal(engineRequests, 1);
    page.off("request", listener);
    await loaded("flowchart", prefix);
    results.push(`lazy/root-nested ${prefix || "/"}`);
  }
  const negative = new Set(["multi", "invalid", "image-png", "image-svg", "image-external", "edges", "raw-over", "utf16-over", "offscreen"]);
  for (const name of Object.keys(cases).filter(name => !negative.has(name))) {
    try { await loaded(name); assert.equal(await page.evaluate(() => window.rspM33Executed), undefined);
      assert.notEqual(await page.locator("body").evaluate(node => getComputedStyle(node).display), "none");
      assert.equal(await page.locator('.diagram-drawing script').count(), 0);
      if (['html', 'config', 'css'].includes(name)) assert.equal(await page.locator('.diagram-drawing foreignObject').count(), 0, name);
      const block = page.locator(".mermaid-diagram").first();
      await diagramAction(block, "Export PNG");
      await page.waitForFunction(() => {
        const text = document.querySelector('.mermaid-diagram [role=status]').textContent;
        return text === "Download ready." || text.includes("export failed");
      });
      assert.equal(await block.getByRole("link", {name:"Download PNG",exact:true}).count(), 1, `${name}: PNG export`);
      results.push(`render/PNG ${name}`); }
    catch (error) { console.error(error.message); throw error; }
  }
  for (const name of ["invalid", "image-png", "image-svg", "image-external", "edges", "raw-over", "utf16-over"]) {
    const requested = [];
    const capture = request => requested.push(request.url());
    page.on("request", capture);
    const block = await loaded(name, "", false);
    page.off("request", capture);
    if (name === "raw-over" || name === "utf16-over") {
      const address = new URL(await page.locator("html").getAttribute("data-mermaid-asset"), page.url()).href;
      assert.equal(requested.filter(url => url === address).length, 0, "Oversize source must not load/invoke engine");
    }
    assert.match(await block.getByRole("status").textContent(), /unavailable|failed/i, name);
    assert.equal(await block.locator(".diagram-drawing svg").count(), 0);
    assert.equal(await block.locator(".diagram-source").evaluate(node => node.open), true);
    assert.equal(await block.locator(".diagram-viewport").evaluate(node => {
      const event = new WheelEvent("wheel", {deltaY:-100,bubbles:true,cancelable:true});
      node.dispatchEvent(event); return event.defaultPrevented;
    }), false, "Unavailable diagrams must not intercept page scrolling");
    assert.equal(await block.getByRole("button", {name:"Export SVG",exact:true}).isDisabled(), true);
    assert.equal(await block.getByRole("button", {name:"Export PNG",exact:true}).isDisabled(), true);
    await diagramAction(block, "Copy source");
    assert.equal(await page.evaluate(() => window.copied), cases[name].source);
    if (name === "image-external") {
      const violations = await page.evaluate(() => window.csp.filter(item => item.directive === "img-src" && item.blocked === "https://example.invalid/image.png"));
      assert.ok(violations.length > 0);
      blocked.push(...violations);
    }
    results.push(`rejected ${name}`);
  }
  assert.ok(retrieved.includes("/authored.svg") && retrieved.includes("/authored.png"));
  await loaded("multi", "", false);
  for (const block of await page.locator(".mermaid-diagram").all()) await block.scrollIntoViewIfNeeded();
  await page.waitForFunction(() => document.querySelectorAll(".diagram-drawing svg").length === 2);
  results.push("multiple diagrams recover after failure");
  let block = await loaded("links");
  const permitted = block.locator('a').filter({hasText: 'Permitted'});
  assert.equal(await permitted.count(), 1);
  assert.equal(await block.locator('a').evaluateAll(nodes => nodes.filter(node => [...node.attributes].some(attr => /href$/.test(attr.name) && attr.value.startsWith('javascript:'))).length), 0);
  // Observe permitted activation without contacting its external destination.
  const navigation = context.waitForEvent("request", {predicate: request =>
    request.isNavigationRequest() && request.url() === "https://example.invalid/allowed"});
  await permitted.click();
  assert.equal((await navigation).url(), "https://example.invalid/allowed");
  if (page.url().startsWith("https:")) assert.match(await page.textContent("body"), /Allowed navigation/);
  results.push("permitted HTTPS activation and prohibited javascript link");
  for (const theme of ["light", "dark"]) {
    block = await loaded("flowchart");
    await page.evaluate(theme => { document.documentElement.dataset.theme = theme; }, theme);
    await page.waitForFunction(() => !document.querySelector('.mermaid-diagram button[disabled]'));
    await diagramAction(block, "Copy source");
    assert.equal(await page.evaluate(() => window.copied), cases.flowchart.source);
    await block.getByRole("button", {name:"Enlarge diagram",exact:true}).click();
    assert.equal(await page.getByRole("dialog").count(), 1);
    const viewport = block.locator(".diagram-viewport");
    await viewport.focus(); await page.keyboard.press("+"); await page.keyboard.press("ArrowRight");
    assert.match(await block.locator(".diagram-drawing").getAttribute("style"), /scale\(1.25\)/);
    const bounds = await viewport.boundingBox();
    const beforePan = await block.locator(".diagram-drawing").getAttribute("style");
    await page.mouse.move(bounds.x + bounds.width / 2, bounds.y + bounds.height / 2);
    await page.mouse.down(); await page.mouse.move(bounds.x + bounds.width / 2 + 30, bounds.y + bounds.height / 2 + 20); await page.mouse.up();
    assert.notEqual(await block.locator(".diagram-drawing").getAttribute("style"), beforePan);
    await page.keyboard.press("Escape");
    assert.equal(await page.getByRole("dialog").count(), 0);
    for (const format of ["SVG", "PNG"]) {
      await diagramAction(block, `Export ${format}`);
      const download = block.getByRole("link", {name:`Download ${format}`,exact:true}); await download.waitFor();
      const pending = page.waitForEvent("download");
      await download.click();
      const saved = await pending;
      const bytes = [...await readFile(await saved.path())];
      const name = `/standalone/${theme}.${format.toLowerCase()}`;
      exported.set(name, Buffer.from(bytes));
      await writeFile(resolve(root, `../${theme}.${format.toLowerCase()}`), Buffer.from(bytes));
      if (format === "SVG") {
        const text = Buffer.from(bytes).toString();
        assert.match(text, /ALL-REQ-001/); assert.match(text, /Tests/);
        assert.doesNotMatch(text, /<image|<feImage|<img|<script|onerror=|foreignObject/);
      } else assert.deepEqual(bytes.slice(0, 8), [137,80,78,71,13,10,26,10]);
      const standalone = await context.newPage(), requests = [];
      standalone.on("request", request => requests.push(request.url()));
      await standalone.goto(origin + name);
      assert.ok(requests.every(url => url === origin + name), "Standalone export must have no automatic dependencies");
      if (format === "SVG") assert.match(await standalone.textContent("svg"), /ALL-REQ-001/);
      else assert.ok(await standalone.locator("img").evaluate(image => image.naturalWidth > 100 && image.naturalHeight > 10));
      await standalone.close();
    }
    await page.evaluate(theme => { document.documentElement.dataset.theme = theme === "dark" ? "light" : "dark"; }, theme);
    await page.waitForFunction(() => window.ownedUrls.size === 0);
    assert.equal(await block.locator(".diagram-controls a").count(), 0);
    results.push(`controls/full independent exports/theme invalidation ${theme}`);
  }
  results.push(...await checkDiagramControls(page, () => loaded("flowchart")));
  block = await loaded("large");
  const diagramBounds = await block.locator(".diagram-drawing svg").evaluate(svg => ({height:svg.viewBox.baseVal.height, viewport:svg.closest('.diagram-viewport').clientHeight}));
  assert.ok(diagramBounds.height > diagramBounds.viewport);
  await block.getByRole("button", {name:"Zoom in",exact:true}).click();
  await diagramAction(block, "Export PNG");
  const largeLink = block.getByRole("link", {name:"Download PNG",exact:true}); await largeLink.waitFor();
  const pendingLarge = page.waitForEvent("download"); await largeLink.click();
  const largeBytes = await readFile(await (await pendingLarge).path());
  assert.equal(largeBytes.readUInt32BE(20), Math.ceil(diagramBounds.height));
  results.push("large diagram PNG retains full viewBox height independently of viewport zoom");
  block = await loaded("sequence");
  await page.evaluate(() => { Image.prototype.decode = async () => { throw new Error("Injected decode failure"); }; });
  await diagramAction(block, "Export PNG");
  await page.waitForFunction(() => document.querySelector('.mermaid-diagram [role=status]').textContent.includes("export failed"));
  assert.equal(await page.evaluate(() => window.ownedUrls.size), 0);
  assert.equal(await block.locator(".diagram-controls a").count(), 0);
  results.push("failed export releases owned Blob URLs and references");
  await page.setViewportSize({width:360,height:800});
  await loaded("sequence");
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  // Native 13.0.0 rejects over-limit text; 12.x resolved a replacement error SVG. The application rejects both.
  block = await loaded("flowchart");
  const assetUrl = new URL(await page.locator("html").getAttribute("data-mermaid-asset"), page.url()).href;
  const atEdgeLimit = await page.evaluate(async asset => {
    const engine = await import(asset);
    const source = "flowchart LR\n" + Array.from({length:500}, (_, i) => `A${i}-->A${i+1}`).join("\n");
    const svg = await engine.renderDiagram("edge-boundary", source, false);
    let rejected = false;
    try { await engine.renderDiagram("edge-override", '---\nconfig:\n maxEdges: 9999\n---\n' + source + "\nA500-->A501", false); }
    catch { rejected = true; }
    return {lastNode:svg.includes("A500"), rejected};
  }, assetUrl);
  assert.deepEqual(atEdgeLimit, {lastNode:true, rejected:true});
  results.push("native 500-edge boundary and protected override rejection at 501");
  if (process.argv[4]) {
    const guide = await readFile(process.argv[4], "utf8");
    const examples = [...guide.matchAll(/```mermaid\n([\s\S]*?)\n```/g)].map(match => match[1]);
    assert.equal(examples.length, 2);
    const outputs = await page.evaluate(async ({asset, examples}) => {
      const engine = await import(asset), output = [];
      for (let i=0; i<examples.length; i++) output.push(await engine.renderDiagram(`guide-example-${i}`, examples[i], false));
      return output;
    }, {asset:assetUrl, examples});
    assert.match(outputs[0], /Requirement/); assert.match(outputs[1], /Owner/);
    results.push("both exact installed Engineering Guide examples render with the bundled application configuration");
  }
  const nativeRejection = await page.evaluate(async asset => {
    const engine = await import(asset);
    try { await engine.renderDiagram("native-limit-probe", "flowchart LR\n A[" + "x".repeat(50001) + "]", false); return null; }
    catch (error) { return String(error.message); }
  }, assetUrl);
  assert.match(nativeRejection ?? "", /over the limit of 50000/);
  const nativeError = '<svg xmlns="http://www.w3.org/2000/svg"><g class="node"><text>Maximum text size in diagram exceeded</text></g></svg>';
  const validSvg = await block.locator(".diagram-drawing").innerHTML();
  await page.route(assetUrl, route => route.fulfill({contentType:"text/javascript", body:
    `let count=0; export async function renderDiagram(){return ++count === 1 ? ${JSON.stringify(validSvg)} : ${JSON.stringify(nativeError)}}`}));
  block = await loaded("flowchart");
  await diagramAction(block, "Export SVG");
  await block.getByRole("link", {name:"Download SVG",exact:true}).waitFor();
  await page.evaluate(() => { document.documentElement.dataset.theme = "dark"; });
  await page.waitForFunction(() => document.querySelector('.mermaid-diagram [role=status]').textContent.includes("native limit violation"));
  assert.equal(await block.locator(".diagram-drawing svg").count(), 0);
  assert.equal(await block.locator(".diagram-controls a").count(), 0);
  await showActions(block);
  assert.equal(await block.getByRole("button", {name:"Export SVG",exact:true}).isDisabled(), true);
  assert.equal(await page.evaluate(() => window.ownedUrls.size), 0);
  await page.unroute(assetUrl);
  results.push("native over-limit rejection observed; replacement SVG rejected; stale success and downloads invalidated after failure");
  block = await loaded("flowchart");
  await page.evaluate(() => {
    Image.prototype.decode = function() { window.pendingImage = this; return new Promise(resolve => { window.finishDecode = resolve; }); };
  });
  await diagramAction(block, "Export PNG");
  await page.waitForFunction(() => window.ownedUrls.size === 1);
  await page.evaluate(() => { document.documentElement.dataset.theme = "dark"; });
  await page.waitForFunction(() => window.ownedUrls.size === 0 && window.pendingImage.getAttribute("src") === "");
  await page.evaluate(() => window.finishDecode());
  assert.equal(await block.locator(".diagram-controls a").count(), 0);
  results.push("pending PNG invalidated on theme change; URL and temporary image reference released");
  await page.waitForFunction(() => !document.querySelector('.mermaid-diagram button[disabled]'));
  await diagramAction(block, "Export SVG");
  await block.getByRole("link", {name:"Download SVG",exact:true}).waitFor();
  await page.evaluate(() => dispatchEvent(new PageTransitionEvent("pagehide")));
  assert.equal(await page.evaluate(() => window.ownedUrls.size), 0);
  results.push("pagehide revokes owned download URLs");
  assert.deepEqual(unexpected, []);
  console.log(JSON.stringify({browser:browser.version(), inventory:manifest.inventory.length, results, sameOriginRetrieval:retrieved, blocked, unexpected}, null, 2));
} finally { await context.close(); await browser.close(); await new Promise(resolve => server.close(resolve)); }
