/** M3.3 review F-01; RSP-TST-320/321/323: BFCache, lazy visibility and owned resources. */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {createServer} from "node:http";
import {readFile} from "node:fs/promises";
import {resolve, extname, sep} from "node:path";
import {chromium} from "@playwright/test";

const root = resolve(process.argv[2]), baseline = process.argv.includes("--expect-broken");
const route = "/artifacts/" + createHash("sha256").update("DEMO-REQ-001").digest("hex") + ".html";
const types = {".html":"text/html", ".js":"text/javascript", ".css":"text/css", ".json":"application/json", ".svg":"image/svg+xml", ".txt":"text/plain"};
const server = createServer(async (req, res) => {
  try {
    let path = new URL(req.url, "http://local").pathname;
    res.setHeader("Cache-Control", "public, max-age=60");
    if (path === "/away.html") { res.setHeader("Content-Type", "text/html"); res.end("<!doctype html><title>Away</title><p>Navigation destination</p>"); return; }
    const file = resolve(root, "." + path);
    if (!file.startsWith(root + sep)) throw new Error("Traversal");
    res.setHeader("Content-Type", types[extname(file)] ?? "application/octet-stream");
    res.end(await readFile(file));
  } catch { res.statusCode = 404; res.end("Missing"); }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
const origin = `http://127.0.0.1:${server.address().port}`;
// Playwright disables BFCache by default. Allow Chrome to decide actual eligibility.
const browser = await chromium.launch({
  executablePath: process.env.RSP_BROWSER_EXECUTABLE ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ignoreDefaultArgs: ["--disable-back-forward-cache"],
});
const evidence = {browser:browser.version(), baseline, actual:[], simulated:[]};
async function context() {
  const context = await browser.newContext({viewport:{width:1100,height:850}});
  await context.addInitScript(() => {
    window.documentToken = crypto.randomUUID(); window.lifecycle = [];
    window.ownedUrls = new Set(); window.revokedUrls = [];
    const create = URL.createObjectURL, revoke = URL.revokeObjectURL;
    URL.createObjectURL = blob => { const url = create(blob); window.ownedUrls.add(url); return url; };
    URL.revokeObjectURL = url => { window.ownedUrls.delete(url); window.revokedUrls.push(url); revoke(url); };
    for (const type of ["pageshow", "pagehide"]) addEventListener(type, event =>
      window.lifecycle.push({type, persisted:event.persisted, trusted:event.isTrusted}));
  });
  return context;
}
function block(page, index = 0) { return page.locator(".mermaid-diagram").nth(index); }
async function ready(page, index = 0) {
  await block(page,index).locator(".diagram-drawing svg").waitFor();
  await page.waitForFunction(index => {
    const node = document.querySelectorAll(".mermaid-diagram")[index];
    return [...node.querySelectorAll(".diagram-controls button")].every(button => !button.disabled);
  }, index);
}
async function showActions(block) {
  const menu = block.locator(".diagram-actions");
  if (await menu.count() && !await menu.evaluate(node => node.open)) await menu.locator("summary").click();
}
async function prepared(page, format = "SVG") {
  await showActions(block(page));
  await block(page).getByRole("button", {name:`Export ${format}`,exact:true}).click();
  const link = block(page).getByRole("link", {name:`Download ${format}`,exact:true}); await link.waitFor();
  return link.getAttribute("href");
}
async function cleared(page, oldUrl) {
  assert.equal(await page.locator(".diagram-controls a").count(), 0);
  assert.equal(await page.evaluate(() => window.ownedUrls.size), 0);
  if (oldUrl) assert.ok(await page.evaluate(url => window.revokedUrls.includes(url), oldUrl));
}
try {
  const actual = await context(); // No request interception: preserve natural BFCache eligibility.
  const page = await actual.newPage(); page.setDefaultTimeout(15000);
  await page.goto(origin + "/away.html");
  await page.goto(origin + route); await block(page).scrollIntoViewIfNeeded(); await ready(page);
  assert.equal(await block(page,1).locator(".diagram-drawing svg").count(), 0);
  const token = await page.evaluate(() => window.documentToken);
  for (let cycle=1; cycle<=3; cycle++) {
    const oldUrl = await prepared(page);
    if (cycle === 2) {
      await page.goBack({waitUntil:"commit"});
      await page.waitForFunction(() => window.lifecycle?.at(-1)?.type === "pageshow");
      await page.goForward({waitUntil:"commit"});
    } else {
      await page.goto(origin + "/away.html"); await page.goBack({waitUntil:"commit"});
    }
    await page.waitForFunction(() => window.lifecycle?.at(-1)?.type === "pageshow");
    const state = await page.evaluate(() => ({
      token:window.documentToken, events:window.lifecycle,
      reasons:performance.getEntriesByType("navigation")[0]?.notRestoredReasons?.toJSON?.() ?? null,
    }));
    const show = state.events.at(-1);
    const restored = state.token === token && show?.type === "pageshow" && show.persisted && show.trusted;
    evidence.actual.push({cycle, direction:cycle === 2 ? "forward" : "back", restored, ...state});
    if (!restored) break; // An eligibility failure is reported separately from simulated coverage.
    if (baseline) {
      await page.waitForTimeout(150);
      assert.equal(await block(page).locator(".diagram-drawing svg").count(), 0);
      await showActions(block(page));
      assert.equal(await block(page).getByRole("button", {name:"Export SVG",exact:true}).isDisabled(), true);
      await cleared(page, oldUrl);
      await block(page,1).scrollIntoViewIfNeeded(); await page.waitForTimeout(150);
      assert.equal(await block(page,1).locator(".diagram-drawing svg").count(), 0);
      evidence.actual.at(-1).reproduced = "Rendered diagram/export lost; deferred diagram remains unobserved";
      break;
    }
    await ready(page); await cleared(page, oldUrl);
    assert.equal(await block(page,1).locator(".diagram-drawing svg").count(), 0, "Previously unseen diagram stays lazy through restoration");
    const freshUrl = await prepared(page);
    assert.notEqual(freshUrl, oldUrl);
    await prepared(page,"PNG");
    evidence.actual.at(-1).checks = {rendered:true, svgAndPngAvailable:true, oldUrlRevoked:true, oldDownloadAbsent:true, deferredStillLazy:true};
    if (cycle === 3) { await block(page,1).scrollIntoViewIfNeeded(); await ready(page,1); evidence.actual.at(-1).checks.deferredRenderedOnScroll = true; }
  }
  await actual.close();
  if (!baseline) {
    const simulated = await context(), page = await simulated.newPage(); page.setDefaultTimeout(15000);
    await page.goto(origin + route); await block(page).scrollIntoViewIfNeeded(); await ready(page);
    for (let cycle=1; cycle<=3; cycle++) {
      const oldUrl = await prepared(page);
      await page.evaluate(() => {
        Image.prototype.decode = function() { window.pendingImage = this; return new Promise(resolve => { window.finishDecode = resolve; }); };
      });
      await block(page).getByRole("button", {name:"Export PNG",exact:true}).click();
      await page.waitForFunction(() => window.ownedUrls.size === 1 && window.pendingImage);
      await page.evaluate(() => dispatchEvent(new PageTransitionEvent("pagehide", {persisted:true})));
      await cleared(page, oldUrl);
      assert.equal(await page.locator(".diagram-drawing svg").count(), 0);
      assert.equal(await page.evaluate(() => window.pendingImage.getAttribute("src")), "");
      await page.evaluate(() => { window.finishDecode(); document.documentElement.dataset.theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark"; });
      await page.waitForTimeout(50);
      assert.equal(await page.locator(".diagram-drawing svg").count(), 0, "Hidden documents must not restart on theme changes");
      await page.evaluate(() => dispatchEvent(new PageTransitionEvent("pageshow", {persisted:true})));
      await ready(page); await cleared(page);
      assert.equal(await block(page,1).locator(".diagram-drawing svg").count(), 0);
      await prepared(page);
      evidence.simulated.push({cycle, events:await page.evaluate(() => window.lifecycle.slice(-2)), pendingPngCancelled:true, staleDownloadsAbsent:true});
    }
    await block(page,1).scrollIntoViewIfNeeded(); await ready(page,1);
    evidence.simulated.push({deferredVisibilityRestored:true});
    await simulated.close();

    // Hold a real native result across hide/show to verify the existing revision guard.
    const pending = await context();
    await pending.addInitScript(() => { window.holdRender = true; });
    const stale = await pending.newPage(); stale.setDefaultTimeout(15000);
    await stale.goto(origin + route);
    const asset = new URL(await stale.locator("html").getAttribute("data-mermaid-asset"), stale.url()).href;
    await stale.route(url => url.href === asset, route => route.fulfill({contentType:"text/javascript", body:
      `import {renderDiagram as native} from ${JSON.stringify(asset + "?native")};
       export async function renderDiagram(...args) { const result = await native(...args);
         if (window.holdRender) { window.renderHeld = true; await new Promise(resolve => {window.finishRender = resolve}); }
         return result; }`}));
    await stale.reload(); await stale.evaluate(() => { window.holdRender = true; });
    await block(stale).scrollIntoViewIfNeeded(); await stale.waitForFunction(() => window.renderHeld);
    await stale.evaluate(() => {
      dispatchEvent(new PageTransitionEvent("pagehide", {persisted:true}));
      dispatchEvent(new PageTransitionEvent("pageshow", {persisted:true}));
    });
    await stale.waitForTimeout(50);
    await showActions(block(stale));
    assert.equal(await block(stale).getByRole("button", {name:"Export SVG",exact:true}).isDisabled(), true);
    await stale.evaluate(() => { window.holdRender = false; window.finishRender(); }); await ready(stale);
    assert.match(await block(stale).locator(".diagram-drawing svg").getAttribute("id"), /-2$/);
    await cleared(stale); await prepared(stale);
    evidence.simulated.push({heldNativeResultDiscarded:true, freshResultExportable:true});
    await pending.close();
  }
  console.log(JSON.stringify(evidence,null,2));
} finally { await browser.close(); await new Promise(resolve => server.close(resolve)); }
