/**
 * M3.6 browser smoke (RSP-TST-124, 129, 135, 137, 327, 333; G3 review F-01 to F-03).
 * Usage: node m36-smoke.mjs <fixtures>   where <fixtures> is the output of scripts/m36_browser_fixture.py.
 * Mounts: /a/portal (types-1, then regenerated types-2), /b/portal (documents), /inc/portal (incomplete
 * diagnostics) and the documents portal again at the server root, all on one origin.
 */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {mkdtemp, readFile, readdir, rm} from "node:fs/promises";
import {createServer} from "node:http";
import {tmpdir} from "node:os";
import {extname, join, resolve, sep} from "node:path";
import {chromium} from "@playwright/test";
import {assertOnlyPreferences, browserState} from "./preferences-check.mjs";

const fixtures = resolve(process.argv[2]);
const dirs = Object.fromEntries(["types-1", "types-2", "documents", "incomplete"].map(name => [name, join(fixtures, name)]));
const mounts = new Map([["/a/portal/", dirs["types-1"]], ["/b/portal/", dirs.documents],
  ["/inc/portal/", dirs.incomplete], ["/", dirs.documents]]);
const types = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".svg": "image/svg+xml", ".json": "application/json", ".png": "image/png", ".txt": "text/plain"};
const methods = [], missing = [];
const server = createServer(async (req, res) => {
  methods.push(req.method);
  const path = new URL(req.url, "http://localhost").pathname;
  const [prefix, root] = [...mounts].find(([prefix]) => path.startsWith(prefix));
  const file = resolve(root, ...path.slice(prefix.length).split("/").map(decodeURIComponent));
  if (!file.startsWith(root + sep)) return res.writeHead(404).end();
  let bytes;
  try {
    bytes = await readFile(file);
  } catch {
    missing.push(path);
    return res.writeHead(404).end();
  }
  res.writeHead(200, {"Content-Type": types[extname(file)] ?? "application/octet-stream"}).end(bytes);
});
await new Promise(ready => server.listen(0, "127.0.0.1", ready));
const origin = "http://127.0.0.1:" + server.address().port;
const A = origin + "/a/portal/", B = origin + "/b/portal/", INC = origin + "/inc/portal/", ROOT = origin + "/";
const profile = await mkdtemp(join(tmpdir(), "m36-profile-"));
const checks = [], errors = [], external = [], requested = [];
const launch = () => chromium.launchPersistentContext(profile, {
  executablePath: process.env.CHROME_BIN, args: ["--no-sandbox"], viewport: {width: 1280, height: 900},
  // Playwright disables the back/forward cache by default; let Chrome decide (G3 F-01).
  ignoreDefaultArgs: ["--disable-back-forward-cache"],
});

async function instrument(context) {
  await context.route(target => target.origin !== origin, route => { external.push(route.request().url()); return route.abort(); });
  // Records whether the stored navigation mode is applied before the body exists (no flash).
  await context.addInitScript(() => {
    new MutationObserver((_, observer) => {
      if (!document.body) return;
      window.__navAtBody = document.documentElement.dataset.nav ?? null;
      observer.disconnect();
    }).observe(document, {childList: true, subtree: true});
  });
  context.on("request", request => requested.push(request.url()));
  context.on("page", page => page.on("pageerror", error => errors.push(error.message)));
}

// Words of the selected elements rendered on more than one line (split words), and the element count.
const splitWords = async (page, selector) => (await page.locator(selector).first().waitFor({state: "attached"}),
  page.locator(selector).evaluateAll(nodes => {
    const split = [];
    for (const node of nodes) {
      const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
      for (let text = walker.nextNode(); text; text = walker.nextNode()) {
        for (const match of text.data.matchAll(/\S+/gu)) {
          const range = document.createRange();
          range.setStart(text, match.index);
          range.setEnd(text, match.index + match[0].length);
          const tops = new Set([...range.getClientRects()].filter(rect => rect.width > 0).map(rect => Math.round(rect.bottom)));
          if (tops.size > 1) split.push(match[0]);
        }
      }
    }
    return {count: nodes.length, split};
  }));
const lines = async (page, selector) => (await page.locator(selector).first().waitFor({state: "attached"}),
  page.locator(selector).evaluateAll(nodes => nodes.map(node => {
    const tops = new Set(), walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
    for (let text = walker.nextNode(); text; text = walker.nextNode()) {
      const range = document.createRange();
      range.selectNodeContents(text);
      for (const rect of range.getClientRects()) if (rect.width > 0) tops.add(Math.round(rect.bottom));
    }
    return tops.size;
  })));
const overflow = page => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
const headers = async page => {
  await page.locator("#interactive table thead th").first().waitFor();
  return page.locator("#interactive table thead th").allInnerTexts();
};
async function catalogue(page, url) {
  await page.goto(url);
  await page.locator("[data-artifact-id], #interactive td").first().waitFor();
  return headers(page);
}
async function columns(page) {
  const menu = page.locator("#interactive summary", {hasText: "Columns"});
  if (!(await menu.evaluate(node => node.parentElement.open))) await menu.click();
  return page.locator("#interactive .catalogue-columns input");
}
async function flip(page, which) {
  const boxes = await columns(page);
  const states = await boxes.evaluateAll(nodes => nodes.map(node => node.checked));
  const index = states.indexOf(which === "check" ? false : true);
  assert(index >= 0, "no column to " + which);
  await boxes.nth(index).click();
  return headers(page);
}
const nav = page => page.evaluate(() => [document.documentElement.dataset.nav ?? null, window.__navAtBody,
  document.querySelector(".nav-toggle")?.getAttribute("aria-pressed")]);
const documentsEntry = page => page.locator(".desktop-sidebar").getByRole("link", {name: "Documents", exact: true});
const view = (page, name) => page.getByRole("navigation", {name: "Document views"}).getByRole("link", {name});
const documentsURL = (base, mode) => base + "documents/" + (mode === "Tree" ? "tree.html" : "index.html");
const documentsTarget = page => documentsEntry(page).evaluate(link => link.href);

async function selectDocuments(page, base, mode) {
  const link = view(page, mode);
  await link.focus();
  assert(await link.evaluate(node => node.matches(":focus-visible")));
  await page.keyboard.press("Enter");
  await page.waitForURL(documentsURL(base, mode));
  assert.equal(await view(page, mode).getAttribute("aria-current"), "page");
}

let context = await launch();
await instrument(context);
let page = context.pages()[0] ?? await context.newPage();
page.on("pageerror", error => errors.push(error.message));
try {
  // ---------- RSP-TST-333: defaults ----------
  await page.goto(A + "index.html");
  assert.deepEqual(await nav(page), [null, null, "false"]);
  assert.deepEqual((await browserState(page)).local, []);
  assert.equal(await documentsTarget(page), documentsURL(A, "List"));
  const defaults = {
    all: await catalogue(page, A + "catalogue/index.html"),
    requirement: await catalogue(page, A + "catalogue/requirement/index.html"),
  };
  await page.goto(A + "diagnostics/index.html");
  defaults.diagnostics = await headers(page);
  for (const set of Object.values(defaults)) assert(set.length >= 2);
  assert.deepEqual(defaults.all.slice(0, 2), ["ID", "Title"]);
  checks.push("333: defaults with empty storage (expanded navigation, default columns, Documents List)");

  // ---------- RSP-TST-333: change and restore ----------
  await page.locator(".nav-toggle").focus();
  await page.keyboard.press("Enter");
  assert.deepEqual((await nav(page)).filter((_, index) => index !== 1), ["compact", "true"]);
  const chosen = {};
  await catalogue(page, A + "catalogue/index.html");
  const before = page.url();
  await flip(page, "check");
  chosen.all = await flip(page, "uncheck");
  assert.equal(page.url(), before, "column selection must not change the URL");
  await catalogue(page, A + "catalogue/requirement/index.html");
  chosen.requirement = await flip(page, "check");
  await page.goto(A + "diagnostics/index.html");
  await headers(page);
  await (await columns(page)).first().click();
  chosen.diagnostics = await headers(page);
  assert.notDeepEqual(chosen.all, defaults.all);
  assert.notDeepEqual(chosen.requirement, defaults.requirement);
  assert.notDeepEqual(chosen.diagnostics, defaults.diagnostics);
  await documentsEntry(page).click();
  await page.waitForURL(documentsURL(A, "List"));
  await selectDocuments(page, A, "Tree");
  async function restored(where) {
    await page.goto(A + "graph/index.html");
    assert.deepEqual(await nav(page), ["compact", "compact", "true"], where);
    assert.deepEqual(await catalogue(page, A + "catalogue/index.html"), chosen.all, where);
    assert.deepEqual(await catalogue(page, A + "catalogue/requirement/index.html"), chosen.requirement, where);
    await page.reload();
    assert.deepEqual(await headers(page), chosen.requirement, where);
    await page.goto(A + "diagnostics/index.html");
    assert.deepEqual(await headers(page), chosen.diagnostics, where);
    // A catalogue without a stored selection keeps its own defaults.
    const risks = await catalogue(page, A + "catalogue/risk/index.html");
    assert.equal(risks[0], "ID");
    await documentsEntry(page).click();
    await page.waitForURL(documentsURL(A, "Tree"));
    await page.reload();
    assert.equal(await view(page, "Tree").getAttribute("aria-current"), "page", where);
  }
  await restored("navigation and reload");
  await context.close();
  context = await launch();
  await instrument(context);
  page = context.pages()[0] ?? await context.newPage();
  page.on("pageerror", error => errors.push(error.message));
  await restored("new browser session");
  checks.push("333: navigation mode and three table selections restored across navigation, reload and a new browser session, applied before the body is parsed");

  // ---------- RSP-TST-333: regeneration at the same location ----------
  const firstGeneration = await page.evaluate(() => document.documentElement.dataset.generation);
  mounts.set("/a/portal/", dirs["types-2"]);
  await restored("regenerated portal");
  assert.notEqual(await page.evaluate(() => document.documentElement.dataset.generation), firstGeneration);
  checks.push("333: preferences survive regeneration of the same hosted portal (different generation)");

  // Direct links and history preserve the URL even when it differs from shared navigation.
  await page.goto(documentsURL(A, "List"));
  assert.equal(await view(page, "List").getAttribute("aria-current"), "page");
  assert.equal(await documentsTarget(page), documentsURL(A, "Tree"));
  await page.goBack({waitUntil: "commit", timeout: 10000});
  assert.equal(page.url(), documentsURL(A, "Tree"));
  await page.goForward({waitUntil: "commit", timeout: 10000});
  await page.waitForFunction(() => document.readyState === "complete");
  assert.equal(page.url(), documentsURL(A, "List"));
  assert.equal(await documentsTarget(page), documentsURL(A, "Tree"));
  await page.goto(documentsURL(A, "Tree"));
  await selectDocuments(page, A, "List");
  await page.goto(documentsURL(A, "Tree"));
  assert.equal(await view(page, "Tree").getAttribute("aria-current"), "page");
  await page.goBack({waitUntil: "commit", timeout: 10000});
  assert.equal(page.url(), documentsURL(A, "List"));
  await page.goForward({waitUntil: "commit", timeout: 10000});
  await page.waitForFunction(() => document.readyState === "complete");
  assert.equal(page.url(), documentsURL(A, "Tree"));
  assert.equal(await documentsTarget(page), documentsURL(A, "List"));
  await page.goto(documentsURL(A, "List"));
  await selectDocuments(page, A, "Tree");
  checks.push("333: Documents mode survives navigation, reload, browser restart and regeneration; direct URLs and history do not write it");

  // ---------- RSP-TST-333: independent portals on one origin ----------
  for (const other of [B, ROOT]) {
    await page.goto(other + "index.html");
    assert.deepEqual(await nav(page), [null, null, "false"], other);
    assert.equal(await documentsTarget(page), documentsURL(other, "List"));
    await page.goto(documentsURL(other, "Tree"));
    await selectDocuments(page, other, "List");
    const own = await catalogue(page, other + "catalogue/index.html");
    const changed = await flip(page, "check");
    assert.notDeepEqual(changed, own);
    assert.deepEqual(await catalogue(page, A + "catalogue/index.html"), chosen.all);
    assert.deepEqual(await nav(page), ["compact", "compact", "true"]);
    assert.equal(await documentsTarget(page), documentsURL(A, "Tree"));
    assert.deepEqual(await catalogue(page, other + "catalogue/index.html"), changed);
    assert.deepEqual(await nav(page), [null, null, "false"]);
  }
  checks.push("333: portals under /a/portal/, /b/portal/ and / of one origin keep independent preferences");

  // ---------- RSP-TST-333: reset ----------
  const keys = async () => (await browserState(page)).local.map(([key]) => key).filter(key => key.includes("|/a/portal/|"));
  await catalogue(page, A + "catalogue/requirement/index.html");
  await page.locator("#interactive").getByRole("searchbox", {name: "Search", exact: true}).fill("token");
  const statusFilter = page.locator("#interactive").getByRole("listbox", {name: "Status"});
  if (!(await statusFilter.isVisible())) {
    await page.locator("#interactive summary", {hasText: "Filters"}).click();
  }
  await statusFilter.selectOption("draft");
  assert.match(page.url(), /q=token/u);
  await page.getByRole("button", {name: "Reset"}).click();
  assert.deepEqual(await headers(page), defaults.requirement);
  assert.equal(await page.locator("#interactive").getByRole("searchbox", {name: "Search", exact: true}).inputValue(), "");
  assert.doesNotMatch(page.url(), /q=|status=/u);
  let stored = await keys();
  assert(!stored.some(key => key.endsWith("columns:catalogue:requirement")));
  assert(stored.some(key => key.endsWith("columns:catalogue:all")) && stored.some(key => key.endsWith("columns:health:Diagnostics")));
  await page.goto(A + "diagnostics/index.html");
  await headers(page);
  await page.getByRole("button", {name: "Reset"}).click();
  assert.deepEqual(await headers(page), defaults.diagnostics);
  stored = await keys();
  assert(!stored.some(key => key.endsWith("columns:health:Diagnostics")) && stored.some(key => key.endsWith("columns:catalogue:all")));
  assert.deepEqual(await catalogue(page, A + "catalogue/index.html"), chosen.all);
  checks.push("333: reset restores defaults, forgets only that table's selection and still clears search and filters");

  // ---------- RSP-TST-333: invalid, obsolete and mandatory-column values ----------
  await page.evaluate(() => {
    const prefix = "reqspindle.v1|/a/portal/|";
    localStorage.setItem(prefix + "navigation", "sideways");
    localStorage.setItem(prefix + "documents", "grid");
    localStorage.setItem(prefix + "columns:catalogue:all", "not json");
    localStorage.setItem(prefix + "columns:catalogue:requirement", JSON.stringify(["obsolete_column", 7]));
    localStorage.setItem(prefix + "columns:catalogue:risk", JSON.stringify({id: true}));
    localStorage.setItem(prefix + "columns:catalogue:use_case", JSON.stringify([]));
    localStorage.setItem(prefix + "columns:catalogue:component", JSON.stringify(["id", "title"]));
    localStorage.setItem(prefix + "columns:health:Diagnostics", JSON.stringify(["Message / Rule", "Severity"]));
  });
  await page.goto(A + "index.html");
  assert.deepEqual(await nav(page), [null, null, "false"]);
  assert.equal(await documentsTarget(page), documentsURL(A, "List"));
  assert.deepEqual(await catalogue(page, A + "catalogue/index.html"), defaults.all);
  assert.deepEqual(await catalogue(page, A + "catalogue/requirement/index.html"), defaults.requirement);
  assert.deepEqual((await catalogue(page, A + "catalogue/risk/index.html")).slice(0, 2), ["ID", "Title"]);
  // An empty valid selection hides optional columns only; ID and title stay.
  assert.deepEqual(await catalogue(page, A + "catalogue/use_case/index.html"), ["ID", "Title"]);
  // Pinned names are not optional columns: such a selection is obsolete and the defaults apply.
  const component = await catalogue(page, A + "catalogue/component/index.html");
  assert(component.length > 2 && component[0] === "ID" && component[1] === "Title");
  await page.goto(A + "diagnostics/index.html");
  assert.deepEqual(await headers(page), defaults.diagnostics);
  checks.push("333: malformed, unknown and obsolete values ignored; stored values cannot hide ID, title or mandatory diagnostic columns");
  await page.evaluate(() => localStorage.clear());

  // ---------- RSP-TST-333: unavailable and failing storage ----------
  for (const [name, script] of [
    ["denied", () => Object.defineProperty(window, "localStorage", {get() { throw new DOMException("denied", "SecurityError"); }})],
    ["full", () => { Storage.prototype.setItem = () => { throw new DOMException("full", "QuotaExceededError"); }; }],
  ]) {
    const isolated = await (await chromium.launch({executablePath: process.env.CHROME_BIN, args: ["--no-sandbox"]})).newContext();
    await instrument(isolated);
    await isolated.addInitScript(script);
    const probe = await isolated.newPage();
    const failures = [];
    probe.on("pageerror", error => failures.push(error.message));
    await probe.goto(A + "index.html");
    await probe.locator(".nav-toggle").click();
    assert.equal(await probe.evaluate(() => document.documentElement.dataset.nav), "compact", name);
    const shown = await catalogue(probe, A + "catalogue/index.html");
    assert.deepEqual(shown, defaults.all, name);
    assert.notDeepEqual(await flip(probe, "check"), shown, name);
    await probe.goto(A + "documents/index.html");
    await selectDocuments(probe, A, "Tree");
    await selectDocuments(probe, A, "List");
    assert.deepEqual(failures, [], name);
    await isolated.browser().close();
  }
  checks.push("333: pages and controls work without script errors when storage is denied or writes fail");

  // ---------- RSP-TST-124: compact navigation ----------
  await page.goto(A + "catalogue/requirement/index.html");
  await page.locator(".nav-toggle").click();
  const sidebar = page.locator(".desktop-sidebar");
  const links = sidebar.locator(".domain-nav a");
  const total = await links.count();
  assert(total >= 18);
  for (let index = 0; index < total; index++) {
    const link = links.nth(index);
    const label = (await link.textContent()).trim();
    assert(label.length > 0);
    assert(await link.isVisible());
    assert((await link.boundingBox()).width < 64, label);
    assert.equal(await sidebar.getByRole("link", {name: label, exact: true}).count(), 1, label);
  }
  const current = sidebar.locator('.domain-nav [aria-current]');
  assert.equal((await current.textContent()).trim(), "Requirements");
  const icon = name => sidebar.getByRole("link", {name, exact: true}).locator("use").getAttribute("href");
  assert.notEqual((await icon("Traceability")).split("#")[1], (await icon("Requirements")).split("#")[1]);
  await sidebar.getByRole("link", {name: "Traceability", exact: true}).hover();
  const tip = await sidebar.getByRole("link", {name: "Traceability", exact: true}).locator("span").boundingBox();
  assert(tip.width > 40 && tip.x > (await sidebar.boundingBox()).width - 20, "tooltip on hover");
  await sidebar.getByRole("link", {name: "Decisions", exact: true}).focus();
  await page.keyboard.press("Tab");
  const focused = await page.evaluate(() => [document.activeElement.textContent.trim(), document.activeElement.matches(":focus-visible"),
    document.activeElement.querySelector("span").getBoundingClientRect().width]);
  assert.deepEqual(focused.slice(0, 2), ["Risks", true]);
  assert(focused[2] > 20, "tooltip on keyboard focus");
  await page.keyboard.press("Enter");
  await page.waitForURL(/catalogue\/risk\/index\.html$/u);
  assert.equal((await sidebar.locator('.domain-nav [aria-current]').textContent()).trim(), "Risks");
  await page.setViewportSize({width: 375, height: 800});
  assert.equal(await sidebar.isVisible(), false);
  await page.locator(".mobile-sidebar summary").click();
  const mobile = page.locator(".mobile-sidebar .domain-nav a").first();
  assert((await mobile.locator("span").boundingBox()).width > 30, "labels visible in the narrow menu");
  assert.equal(await overflow(page), 0);
  await page.setViewportSize({width: 1280, height: 900});
  await page.locator(".nav-toggle").click();
  assert.deepEqual((await nav(page)).filter((_, index) => index !== 1), [null, "false"]);
  checks.push("124: compact mode by pointer and keyboard, every destination reachable with its accessible name, tooltips, current section, distinct Traceability icon, unchanged narrow menu");

  // ---------- RSP-TST-135: artifact detail, all ten types ----------
  const artifacts = (await readdir(join(dirs["types-2"], "artifacts"))).filter(name => name.endsWith(".html"));
  const seen = new Set();
  let withDiagnostics = 0, withoutDiagnostics = 0;
  const normalize = value => String(value).toLowerCase().replaceAll("_", " ").replace(/\s+/gu, " ").trim();
  for (const name of artifacts) {
    await page.goto(A + "artifacts/" + name);
    const record = JSON.parse(await page.locator("#normalized + pre").textContent());
    seen.add(record.type);
    assert.equal(await page.locator("aside").count(), 0);
    assert.equal(await page.locator("details.detail-technical").evaluate(node => node.open), false);
    const visible = normalize(await page.locator("main").evaluate(node => {
      const clone = node.cloneNode(true);
      clone.querySelector(".detail-technical")?.remove();
      return clone.innerText;
    }));
    const leaves = (value, key) => value === null || typeof value !== "object" ? [[key, value]] :
      Object.entries(value).flatMap(([name, item]) => leaves(item, Array.isArray(value) ? key : name));
    for (const [key, value] of leaves(record, "")) {
      if (key === "body") continue;  // rendered Markdown, compared by the Markdown checks
      assert(visible.includes(normalize(value)), `${record.id}: ${key} = ${value}`);
    }
    for (const edge of record.relationships ?? []) {
      assert.match(await page.locator('section[aria-labelledby="relationships"]').innerText(), new RegExp(edge.target, "u"));
    }
    const order = await page.locator("main [id]").evaluateAll(nodes => nodes.map(node => node.id));
    assert(order.indexOf("diagnostics") < order.indexOf("authored") && order.indexOf("authored") < order.indexOf("relationships"));
    if (await page.locator(".detail-diagnostics li").count()) {
      withDiagnostics++;
      // Populated, complete population: the section, its link and a linked header summary remain.
      assert.equal(await page.locator("#overview a[href='#diagnostics']").count(), 1);
      assert.equal(await page.locator("section.detail-diagnostics-section h2#diagnostics").count(), 1);
      await page.getByRole("link", {name: "Explore artifact diagnostics"}).waitFor();
    } else {
      // RSP-REQ-167 / RSP-TST-135 (M3.7): complete and empty: no section, plain unlinked summary keeping the fragment.
      withoutDiagnostics++;
      assert.equal(await page.locator(".detail-diagnostics-section").count(), 0);
      assert.equal(await page.locator("a[href='#diagnostics']").count(), 0);
      assert.equal(await page.getByRole("link", {name: "Explore artifact diagnostics"}).count(), 0);
      assert.equal(await page.locator("#overview #diagnostics").evaluate(node => node.tagName + "|" + node.textContent), "SPAN|No selected diagnostics");
    }
  }
  assert.equal(seen.size, 10, [...seen].join());
  assert(withDiagnostics > 0 && withoutDiagnostics > 0);
  const sample = A + "artifacts/" + artifacts[0];
  for (const anchor of ["overview", "authored", "relationships", "diagnostics", "provenance", "availability", "normalized"]) {
    await page.goto("about:blank");
    await page.goto(sample + "#" + anchor);
    await page.locator("#" + anchor).waitFor();
    assert(await page.locator("#" + anchor).isVisible(), anchor);
    assert(await page.locator("#" + anchor).evaluate(node => node.getBoundingClientRect().top < innerHeight), anchor);
  }
  await page.goto(sample);
  await page.locator("summary", {hasText: "Source and technical details"}).focus();
  await page.keyboard.press("Enter");
  assert.equal(await page.locator("details.detail-technical").evaluate(node => node.open), true);
  await context.grantPermissions(["clipboard-read", "clipboard-write"], {origin});
  await page.getByRole("button", {name: "Copy normalized record"}).click();
  assert.equal(await page.evaluate(() => navigator.clipboard.readText()), await page.locator("#normalized + pre").textContent());
  await page.goto(INC + "artifacts/" + (await readdir(join(dirs.incomplete, "artifacts")))[0]);
  assert(await page.getByText("Diagnostic selection is incomplete.").isVisible());
  assert.match(await page.locator("#overview").innerText(), /Diagnostic selection incomplete/u);
  await page.getByRole("link", {name: "Explore artifact diagnostics"}).waitFor();
  await page.setViewportSize({width: 375, height: 800});
  await page.goto(sample);
  assert.equal(await overflow(page), 0);
  await page.setViewportSize({width: 1280, height: 900});
  checks.push(`135: ${artifacts.length} artifact pages of all ten types: single flow, authored values visible outside the collapsed technical section, retained anchors revealed, exact normalized copy, present/absent/incomplete diagnostics`);

  // ---------- RSP-TST-327: documents ----------
  const documentPage = async title => {
    await page.goto(B + "documents/index.html");
    await page.getByRole("link", {name: title}).first().click();
    await page.locator("article.document-markdown").waitFor();
    return page.url().split("#")[0];
  };
  const guide = await documentPage("The Guide Title");
  assert.equal(await page.locator("h1").innerText(), "The Guide Title");
  assert.equal(await page.locator("h1 a").innerText(), "Guide");
  assert.equal(await page.locator("h1 em").innerText(), "Title");
  const titleAnchor = await page.locator("h1").getAttribute("id");
  assert.deepEqual(await page.locator(".document-contents a").allInnerTexts(), ["Intro", "Deep", "Intro"]);
  assert.equal(await page.locator("article h1, article h2, article h3").filter({hasText: "Title"}).count(), 0);
  assert.equal(await page.locator(".document-contents li").first().evaluate(node => getComputedStyle(node).listStyleType), "none");
  await page.locator("summary:has(#contents)").focus();
  await page.keyboard.press("Enter");
  assert.equal(await page.locator("details:has(#contents)").evaluate(node => node.open), false);
  await page.keyboard.press("Enter");
  await page.locator("summary:has(#referring)").focus();
  await page.keyboard.press("Enter");
  const scoped = page.locator('section[aria-labelledby="referring"] a', {hasText: "Section: Intro"});
  await scoped.focus();
  assert.equal(await scoped.evaluate(node => node.matches(":focus-visible")), true);
  await page.keyboard.press("Enter");
  await page.waitForURL(/#h-intro-1$/u);
  assert(await page.locator("#h-intro-1").isVisible());
  for (const anchor of [titleAnchor, "h-deep", "markdown-source", "project-selection"]) {
    await page.goto("about:blank");
    const response = await page.goto(guide + "#" + anchor);
    assert.equal(response.status(), 200);
    if (anchor === "project-selection") continue;  // the documents fixture declares no project documents
    assert(await page.locator("#" + anchor).isVisible(), anchor);
  }
  await documentPage("Heading After");
  assert.equal(await page.locator("h1").getAttribute("id"), null);
  assert.deepEqual(await page.locator(".document-contents a").allInnerTexts(), ["Heading After", "Sub"]);
  assert.equal(await page.locator("article h2").first().innerText(), "Heading After");
  await documentPage("plain.md");
  assert.equal(await page.locator("h1").innerText(), "plain.md");
  checks.push("327: title once with link and formatting, title anchor, non-leading title kept, filename title, unnumbered Contents, keyboard disclosure and section links, anchors in closed sections");

  // ---------- RSP-TST-137 and RSP-TST-129: wrapping ----------
  const tables = await documentPage("Tables and identifiers");
  for (const width of [1280, 375]) {
    await page.setViewportSize({width, height: 900});
    for (const url of [tables, B + "artifacts/" + createHash("sha256").update("DEMO-UC-001").digest("hex") + ".html"]) {
      await page.goto(url);
      const words = await lines(page, ".markdown-table .cell-word");
      assert(words.length >= 20 && words.every(count => count === 1), `${width} ${url}: ${words}`);
      const cells = await splitWords(page, ".markdown-table :is(th, td)");
      assert(cells.split.every(word => word.length > 24), `${width} ${url}: ${cells.split}`);
      assert.equal(await overflow(page), 0, `${width} page overflow`);
    }
    await page.goto(tables);
    const wide = page.locator(".markdown-table").nth(1);
    const scroll = await wide.evaluate(node => node.scrollWidth > node.clientWidth);
    assert.equal(scroll, width === 375, `${width}: narrow columns scroll only within the table region`);
    assert.equal(await wide.getAttribute("tabindex"), "0");
    if (width === 1280) {
      // The indicator column is no wider than its own header label requires.
      const [column, label] = await page.locator(".markdown-table").first().locator("th:nth-child(2)").evaluate(node => {
        const range = document.createRange();
        range.selectNodeContents(node);
        const style = getComputedStyle(node);
        return [node.getBoundingClientRect().width, range.getBoundingClientRect().width +
          parseFloat(style.paddingLeft) + parseFloat(style.paddingRight) + 2];
      });
      assert(column <= label + 1, `compact indicator column ${column} > ${label}`);
      const prose = await lines(page, ".markdown-table td:nth-child(5)");
      assert(prose.some(count => count > 1), "long prose wraps");
    }
    await page.goto(A + "catalogue/requirement/index.html");
    await page.locator("[data-artifact-id]").first().waitFor();
    for (const selector of ["#interactive th button", "td.artifact-identity a", 'td[data-column="status"]']) {
      const {count, split} = await splitWords(page, selector);
      assert(count > 0 && split.length === 0, `${width} ${selector}: ${split}`);
    }
    const ids = await lines(page, "td.artifact-identity a");
    assert(ids.every(value => value === 1), `${width} identifiers on one line`);
    assert.equal(await overflow(page), 0, `${width} catalogue overflow`);
  }
  await page.setViewportSize({width: 1280, height: 900});
  checks.push("137/129: identifiers, headings and statuses unsplit; indicators compact; prose wraps; table-local scrolling only; no page overflow at 1280 and 375");

  // ---------- G3 F-01: a page restored from the back/forward cache applies current preferences ----------
  {
    const search = target => target.locator("#interactive").getByRole("searchbox", {name: "Search", exact: true});
    await page.goto(documentsURL(A, "List"));
    await selectDocuments(page, A, "Tree");
    await page.goto(A + "diagnostics/index.html");
    await headers(page);
    await page.evaluate(() => { window.__bfToken = "diagnostics"; });
    await catalogue(page, A + "catalogue/index.html?q=token");
    await page.evaluate(() => { window.__bfToken = "catalogue"; });
    assert.equal(await search(page).inputValue(), "token");
    assert.equal(await documentsTarget(page), documentsURL(A, "Tree"));
    const navBefore = (await nav(page))[0];
    await page.goto(A + "search/index.html");
    // Change every preference from another tab while both pages wait in the cache.
    const other = await context.newPage();
    await catalogue(other, A + "catalogue/index.html");
    const expectedAll = await flip(other, "check");
    await other.locator(".nav-toggle").click();
    const navAfter = (await nav(other))[0];
    assert.notEqual(navAfter, navBefore);
    await other.goto(A + "diagnostics/index.html");
    await headers(other);
    await (await columns(other)).first().click();
    const expectedDiagnostics = await headers(other);
    await other.goto(documentsURL(A, "Tree"));
    await selectDocuments(other, A, "List");
    await other.close();
    await page.goBack({waitUntil: "commit"});
    await page.waitForFunction(() => document.readyState === "complete");
    assert.equal(await page.evaluate(() => window.__bfToken), "catalogue", "catalogue restored from the back/forward cache");
    assert.deepEqual(await headers(page), expectedAll);
    assert.equal(await documentsTarget(page), documentsURL(A, "List"));
    assert.equal((await nav(page))[0], navAfter);
    assert.match(page.url(), /[?&]q=token/u);
    assert.equal(await search(page).inputValue(), "token");
    await page.goBack({waitUntil: "commit"});
    await page.waitForFunction(() => document.readyState === "complete");
    assert.equal(await page.evaluate(() => window.__bfToken), "diagnostics", "diagnostics restored from the back/forward cache");
    assert.deepEqual(await headers(page), expectedDiagnostics);
    assert.equal(await documentsTarget(page), documentsURL(A, "List"));
    assert.equal((await nav(page))[0], navAfter);
    assert.equal(await page.locator(".nav-toggle").getAttribute("aria-pressed"), String(navAfter === "compact"));
  }
  checks.push("F-01, 333: actual Chrome back/forward cache restoration applies current navigation, Documents mode and column preferences, keeping the URL query and search field");

  // ---------- G3 F-02: long identifiers outside tables and wide title images ----------
  {
    const longId = "DEMO-REQ-1" + "0".repeat(120);
    const artifactPage = id => B + "artifacts/" + createHash("sha256").update(id).digest("hex") + ".html";
    const fits = selector => page.locator(selector).evaluateAll(nodes => nodes.map(node => {
      const box = node.getBoundingClientRect(), parent = node.parentElement.getBoundingClientRect();
      return box.right <= Math.max(parent.right, document.documentElement.clientWidth) + 0.5;
    }));
    for (const width of [1280, 375]) {
      await page.setViewportSize({width, height: 900});
      for (const url of [artifactPage(longId), artifactPage("DEMO-UC-001")]) {
        await page.goto(url);
        await page.locator(".artifact-identity").first().waitFor();
        assert.equal(await overflow(page), 0, `${width} ${url} overflow`);
        assert((await fits(".artifact-identity:not(td)")).every(Boolean), `${width} identifiers within their line`);
        const short = await page.locator(".artifact-identity:not(td)").evaluateAll(nodes =>
          nodes.filter(node => node.textContent.trim().length < 20).map(node => node.getClientRects().length));
        assert(short.length > 0 && short.every(count => count === 1), `${width} short identifiers on one box`);
        const {split} = await splitWords(page, ".artifact-identity:not(td)");
        assert(split.every(word => word.length > 40), `${width} short identifiers unsplit: ${split}`);
      }
      await page.goto(artifactPage(longId));
      const longLines = await lines(page, `.detail-header .artifact-identity`);
      assert(width === 375 ? longLines[0] > 1 : longLines[0] >= 1, `${width} long identifier wraps only when needed`);
      await documentPage("Banner title");
      assert.equal(await overflow(page), 0, `${width} banner overflow`);
      await page.waitForFunction(() => document.querySelector("h1 img")?.complete && document.querySelector("h1 img").naturalWidth > 0);
      const image = await page.locator("h1 img").evaluate(node => [node.getBoundingClientRect().width,
        node.closest("h1").getBoundingClientRect().width, node.naturalWidth]);
      assert(image[2] === 2400 && image[0] <= image[1] + 0.5, `${width} title image within the heading: ${image}`);
    }
    await page.setViewportSize({width: 1280, height: 900});
  }
  checks.push("F-02: exceptionally long valid identifiers wrap within the line outside tables, short identifiers stay whole, a wide authorized title image stays within the heading; no page overflow at 1280 and 375");

  // ---------- G3 F-03: mixed heading structure ----------
  await documentPage("Alpha");
  assert.deepEqual(await page.locator("article :is(h2, h3, h4, h5, h6)").evaluateAll(nodes =>
    nodes.map(node => node.tagName + ":" + node.textContent)), ["H2:Beta", "H2:Gamma", "H3:Delta"]);
  assert.deepEqual(await page.locator(".document-contents a").allInnerTexts(), ["Beta", "Gamma", "Delta"]);
  checks.push("F-03: a leading H1 followed by an H2 and another H1 renders without a skipped level, matching Contents");

  // ---------- RSP-TST-333: runtime boundaries after exercising other views ----------
  await catalogue(page, A + "catalogue/index.html");
  await page.locator("#interactive").getByRole("searchbox", {name: "Search", exact: true}).fill("token");
  await page.locator("#interactive th button").nth(1).click();
  await page.goto(A + "graph/index.html");
  await page.locator(".graph-explorer").waitFor();
  await page.goto(A + "traceability/index.html");
  await page.locator("#interactive table").first().waitFor();
  await page.goto(A + "search/index.html?q=token");
  await page.locator(".search-results li").first().waitFor();
  const local = await assertOnlyPreferences(page);
  assert(local.every(([, value]) => !/token|ALL-/u.test(value)));
  assert(requested.every(url => url.startsWith(origin) && !/reqspindle\.v1|compact|columns/u.test(url)));
  assert(methods.every(method => method === "GET"));
  assert.deepEqual(external, []);
  assert.deepEqual(errors, []);
  checks.push("333: only permitted preferences stored, no cookies/session/IndexedDB, no request carries preferences, GET only, no external request or page error");
  console.log(JSON.stringify({passed: checks}, null, 1));
} finally {
  await context.close();
  server.close();
  await rm(profile, {recursive: true, force: true});
}
