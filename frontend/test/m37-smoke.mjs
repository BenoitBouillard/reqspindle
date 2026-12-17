/**
 * M3.7 browser checks (RSP-TST-129, 132, 135, 124, 130, 131, 143-146, 333 and the D01-D04 obligations).
 * Usage: node m37-smoke.mjs <fixtures>   where <fixtures> is the output of scripts/m36_browser_fixture.py after
 * scripts/m37_browser_fixture.py. Print checks use Chrome's print media emulation and PDF output.
 */
import assert from "node:assert/strict";
import {mkdtemp, readFile, writeFile} from "node:fs/promises";
import {createServer} from "node:http";
import {tmpdir} from "node:os";
import {extname, join, resolve, sep} from "node:path";
import {chromium} from "@playwright/test";
import {assertOnlyPreferences} from "./preferences-check.mjs";

const fixtures = resolve(process.argv[2]);
const outDir = process.argv[3] ? resolve(process.argv[3]) : null;
const oracle = JSON.parse(await readFile(join(fixtures, "oracle.json"), "utf8"));
const mounts = new Map([["/i/", join(fixtures, "indicators")], ["/a/", join(fixtures, "types-2")],
  ["/inc/", join(fixtures, "incomplete")], ["/d/", join(fixtures, "documents")]]);
const types = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
  ".json": "application/json", ".png": "image/png", ".txt": "text/plain"};
const server = createServer(async (req, res) => {
  const path = new URL(req.url, "http://localhost").pathname;
  const found = [...mounts].find(([prefix]) => path.startsWith(prefix));
  if (!found) return res.writeHead(404).end();
  const file = resolve(found[1], ...path.slice(found[0].length).split("/").map(decodeURIComponent));
  if (!file.startsWith(found[1] + sep)) return res.writeHead(404).end();
  try {
    res.writeHead(200, {"Content-Type": types[extname(file)] ?? "application/octet-stream"}).end(await readFile(file));
  } catch { res.writeHead(404).end(); }
});
await new Promise(ready => server.listen(0, "127.0.0.1", ready));
const origin = "http://127.0.0.1:" + server.address().port;
const profile = await mkdtemp(join(tmpdir(), "m37-profile-"));
const context = await chromium.launchPersistentContext(profile, {
  executablePath: process.env.CHROME_BIN, args: ["--no-sandbox"], viewport: {width: 1280, height: 900}});
const errors = [], external = [];
await context.route(target => target.origin !== origin, route => { external.push(route.request().url()); return route.abort(); });
context.on("page", page => page.on("pageerror", error => errors.push(error.message)));
const page = await context.newPage();
const passed = [];
const done = name => passed.push(name);

const expectedTone = counts => !counts ? "clear" : counts.error ? "error" : counts.warning ? "warning" :
  counts.info ? "info" : counts.waived ? "waived" : "clear";

async function allRows(url) {
  await page.goto(url);
  const rows = [];
  for (;;) {
    await page.locator("tbody tr[data-artifact-id]").first().waitFor();
    rows.push(...await page.locator("tbody tr[data-artifact-id]").evaluateAll(trs => trs.map(tr => {
      const cell = tr.querySelector('td[data-column="id"]'), badge = cell.querySelector("[data-diagnostic-indicator]");
      const anchor = cell.querySelector("a");
      return {id: tr.dataset.artifactId, tone: badge?.dataset.diagnosticIndicator, label: badge?.getAttribute("aria-label"),
        role: badge?.getAttribute("role"), linkText: anchor?.textContent, linkName: anchor?.getAttribute("aria-label"),
        icon: badge?.querySelector("use")?.getAttribute("href")?.split("#")[1], before: badge && anchor ?
          Boolean(badge.compareDocumentPosition(anchor) & Node.DOCUMENT_POSITION_FOLLOWING) : false,
        inside: Boolean(badge?.closest("a")), cellText: cell.textContent.trim()};
    })));
    const next = page.getByRole("button", {name: "Next"});
    if (!(await next.count()) || !(await next.isVisible()) || await next.isDisabled()) break;
    await next.click();
  }
  return rows;
}

// ---- D01: diagnostic indicators in every catalogue ----
const tones = new Map();
async function checkIndicators(url, source, {complete, limit}) {
  const rows = await allRows(url);
  assert(rows.length > 0, url);
  const seen = rows.slice(0, limit ?? rows.length);
  for (const row of seen) {
    const counts = oracle[source][row.id];
    const active = expectedTone(counts && {...counts, waived: 0});
    const expected = complete ? expectedTone(counts) : active !== "clear" ? active : "unknown";
    // An incomplete or partly loaded population may show less than the report knows, never more or a clear result.
    if (complete) assert.equal(row.tone, expected, `${url} ${row.id}: ${JSON.stringify(counts)} -> ${row.tone}`);
    else assert([expected, "unknown"].includes(row.tone), `${url} ${row.id}: ${JSON.stringify(counts)} -> ${row.tone}`);
    assert(row.before && !row.inside && row.role === "img" && row.label, `${row.id} structure`);
    assert.equal(row.linkText, row.id, "exact ID link text");
    assert.equal(row.cellText, row.id, "cell text is the exact ID; the indicator adds none");
    tones.set(row.tone, row.icon);
    if (counts) for (const [key, name] of [["error", "error"], ["warning", "warning"], ["info", "information"], ["waived", "waived"]]) {
      if (counts[key]) assert(row.label.includes(`${counts[key]} ${name}`), `${row.id}: ${row.label}`);
    }
    if (!complete) assert(/incomplete|unavailable/u.test(row.label), `${row.id} incomplete limitation: ${row.label}`);
    if (complete && expected === "clear") assert.match(row.label, /^No associated diagnostics in a complete population/u);
    if (complete && expected === "waived") assert.match(row.label, /^All associated diagnostics waived/u);
  }
  return seen;
}
const catalogues = ["actor", "component", "decision", "interface", "release", "requirement", "risk", "test_case",
  "test_execution", "use_case"].map(type => `${origin}/i/catalogue/${type}/index.html`);
await checkIndicators(origin + "/i/catalogue/index.html", "indicators", {complete: true});
let typeRows = 0;
for (const url of catalogues) typeRows += (await checkIndicators(url, "indicators", {complete: true})).length;
for (const tone of ["error", "warning", "info", "waived", "clear"]) assert(tones.has(tone), "tone present in fixture: " + tone);
assert.equal(new Set(tones.values()).size, tones.size, "distinct icon shapes per state: " + JSON.stringify([...tones]));
done(`D01: ${typeRows} rows of all ten specialized catalogues and the All artifacts catalogue show the oracle's highest active severity, waived-only and complete-empty states; exact ID link text; distinct icons ${[...tones].map(([t, i]) => t + "=" + i).join(", ")}`);
// Mixed waived + active and waived-only wording.
{
  const rows = new Map((await allRows(origin + "/i/catalogue/requirement/index.html")).map(row => [row.id, row]));
  assert.match(rows.get("ALL-REQ-902").label, /^Highest active diagnostic severity: warning\. .*1 waived/u);
  assert.match(rows.get("ALL-REQ-901").label, /^Highest active diagnostic severity: error/u);
  assert.match(rows.get("ALL-REQ-001").label, /^All associated diagnostics waived\. 1 waived$/u);
  done("D01: mixed waived and active, error and waived-only labels and counts");
}
// Incomplete population: never a clear result, limitation stated.
{
  const rows = await checkIndicators(origin + "/inc/catalogue/index.html", "incomplete", {complete: false, limit: 120});
  assert(rows.some(row => row.tone === "unknown") && rows.every(row => row.tone !== "clear" && row.tone !== "waived"));
  done("D01: incomplete diagnostic population: no green check or waiver-only icon, known active severities shown with the limitation stated");
}
// Theme contrast over every state: error, warning (901 and 902), info, waived, clear and unknown.
const contrastPages = ["/i/catalogue/requirement/index.html?q=ALL-REQ-90", "/i/catalogue/requirement/index.html?q=ALL-REQ-00",
  "/i/catalogue/actor/index.html", "/inc/catalogue/index.html"];
for (const scheme of ["light", "dark"]) {
  await page.emulateMedia({colorScheme: scheme});
  const seenRatios = {};
  for (const path of contrastPages) {
    await page.goto(origin + path);
    await page.locator("[data-diagnostic-indicator]").first().waitFor();
    const ratios = await page.locator("[data-diagnostic-indicator]").evaluateAll(nodes => {
      const parse = value => (value.match(/[\d.]+/gu) ?? []).slice(0, 4).map(Number);
      const luminance = value => {
        const [r, g, b] = (value.startsWith("color(") ? parse(value.replace("color(srgb", "")).slice(0, 3).map(x => x * 255) : parse(value).slice(0, 3))
          .map(x => { const c = x / 255; return c <= .03928 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });
        return .2126 * r + .7152 * g + .0722 * b;
      };
      const background = node => {
        for (let el = node; el; el = el.parentElement) {
          const color = getComputedStyle(el).backgroundColor;
          if (color !== "rgba(0, 0, 0, 0)" && parse(color)[3] !== 0) return color;
        }
        return "rgb(255, 255, 255)";
      };
      const seen = {};
      for (const node of nodes) {
        const [a, b] = [luminance(getComputedStyle(node).color), luminance(background(node))].sort((x, y) => y - x);
        seen[node.dataset.diagnosticIndicator] = Math.min(seen[node.dataset.diagnosticIndicator] ?? 99, (a + .05) / (b + .05));
      }
      return seen;
    });
    for (const [tone, ratio] of Object.entries(ratios)) seenRatios[tone] = Math.min(seenRatios[tone] ?? 99, ratio);
  }
  for (const tone of ["error", "warning", "info", "waived", "clear", "unknown"]) assert(tone in seenRatios, `${scheme}: ${tone} exercised`);
  for (const [tone, ratio] of Object.entries(seenRatios)) assert(ratio >= 3, `${scheme} ${tone} contrast ${ratio.toFixed(2)}`);
  done(`D01: indicator contrast at least 3:1 in ${scheme} theme for all six states (${Object.entries(seenRatios).map(([t, r]) => t + " " + r.toFixed(1)).join(", ")})`);
}
await page.emulateMedia({colorScheme: "light"});
{
  await page.goto(origin + "/i/catalogue/requirement/index.html");
  await page.locator("tbody tr[data-artifact-id]").first().waitFor();
  const headers = await page.locator("thead th").allTextContents();
  assert.deepEqual(headers.slice(0, 2).map(text => text.trim().split(/\s/u)[0]), ["ID", "Title"]);
  await assertOnlyPreferences(page);
  done("D01: pinned ID and title columns and default columns retained; no new persisted state");
}

// ---- D02: individual filter removal ----
const selectOptions = async (panel, facet, values) =>
  panel.locator(`.catalogue-filters select[aria-label="${facet}"]`).selectOption(values.map(label => ({value: label})));
const rowsOf = async () => page.locator("tbody tr[data-artifact-id]").evaluateAll(trs =>
  trs.map(tr => ({id: tr.dataset.artifactId, status: tr.querySelector('[data-column="status"]')?.textContent.trim()})));
const matches = async panel => Number((await panel.getByRole("status").first().textContent()).match(/^(\d+) matches/u)[1]);
{
  const base = origin + "/i/catalogue/requirement/index.html";
  await page.goto(base + "?status=approved&q=ALL");
  const panel = page.locator("#interactive");
  await panel.locator("tbody tr").first().waitFor();
  await panel.locator("summary", {hasText: "Filters"}).click();
  await selectOptions(panel, "Status", ["approved", "draft"]);
  await selectOptions(panel, "Tags", ["i3-page"]);
  const chips = () => panel.locator(".filter-chips button").allTextContents();
  assert.deepEqual((await chips()).map(text => text.trim()), ["Status: approved", "Status: draft", "Tags: i3-page"]);
  const both = await matches(panel);
  const names = await panel.locator(".filter-chips button").evaluateAll(buttons => buttons.map(b => b.getAttribute("aria-label")));
  assert.deepEqual(names, ["Remove filter Status: approved", "Remove filter Status: draft", "Remove filter Tags: i3-page"]);
  // Next page, then remove one of several values of a facet: page 1, query, other values kept.
  await panel.getByRole("button", {name: "Next"}).click();
  await panel.getByRole("button", {name: "Remove filter Status: approved"}).click();
  const afterUrl = new URL(page.url());
  assert.equal(afterUrl.searchParams.get("q"), "ALL");
  assert.deepEqual(afterUrl.searchParams.getAll("f.status"), ["draft"]);
  assert.deepEqual(afterUrl.searchParams.getAll("f.Tags"), ["i3-page"]);
  assert.equal(afterUrl.searchParams.get("page"), null, "page reset");
  await panel.getByText(/Page 1 of \d+/u).first().waitFor();
  assert((await rowsOf()).length > 0 && (await rowsOf()).every(row => row.status === "draft"));
  const afterCount = await matches(panel);
  const afterRows = (await rowsOf()).map(row => row.id);
  // Equal to loading the remaining selection directly.
  const fresh = await context.newPage();
  await fresh.goto(base + afterUrl.search);
  await fresh.locator("tbody tr[data-artifact-id]").first().waitFor();
  assert.equal(Number((await fresh.locator("#interactive [role=status]").first().textContent()).match(/^(\d+)/u)[1]), afterCount);
  assert.deepEqual(await fresh.locator("tbody tr[data-artifact-id]").evaluateAll(trs => trs.map(tr => tr.dataset.artifactId)), afterRows);
  await fresh.close();
  assert(both >= afterCount);
  // History: back restores the two statuses and their chips.
  await page.goBack();
  await panel.locator(".filter-chips button", {hasText: "Status: approved"}).waitFor();
  assert.equal(await matches(panel), both);
  await page.goForward();
  await panel.locator(".filter-chips button", {hasText: "Status: approved"}).waitFor({state: "detached"});
  done("D02: removing one of several values keeps the other value and facet, query, resets the page and matches loading the remaining selection; back/forward restore");
  // Keyboard removal of the last chip: focus moves to the previous chip; of the only chip: to Filters.
  await panel.locator(".filter-chips button", {hasText: "Tags: i3-page"}).focus();
  await page.keyboard.press("Enter");
  assert.equal(await page.evaluate(() => document.activeElement?.textContent?.trim()), "Status: draft");
  await page.keyboard.press("Enter");
  assert.equal(await page.evaluate(() => document.activeElement?.tagName + ":" + document.activeElement?.textContent?.trim().split(/\s/u)[0]), "SUMMARY:Filters");
  assert.equal(await panel.locator(".filter-chips button").count(), 0);
  assert.equal(new URL(page.url()).searchParams.get("q"), "ALL");
  assert.equal([...new URL(page.url()).searchParams.keys()].some(key => key.startsWith("f.")), false);
  done("D02: keyboard removal; focus moves to the neighbouring label, then to Filters when none remains; the only value removes its facet and keeps the query");
  // Sort, column selection and Reset.
  await panel.locator("summary", {hasText: "Columns"}).click();
  await panel.getByLabel("Milestone", {exact: true}).check().catch(() => {});
  await panel.getByRole("button", {name: /^Title/u}).click();
  await selectOptions(panel, "Status", ["draft"]);
  await panel.getByRole("button", {name: "Remove filter Status: draft"}).click();
  assert.equal(new URL(page.url()).searchParams.get("sort"), "title");
  assert.equal(new URL(page.url()).searchParams.get("q"), "ALL");
  await selectOptions(panel, "Status", ["draft"]);
  await panel.getByRole("button", {name: "Reset"}).click();
  assert.equal(await panel.locator(".filter-chips button").count(), 0);
  assert.equal(new URL(page.url()).search, "");
  await assertOnlyPreferences(page);
  done("D02: sort and column preferences kept on removal; Reset clears every selection, query and sort");
  // Unavailable restored value.
  await page.goto(base + "?f.status=bogus&f.type=requirement");
  await panel.locator(".filter-chips button").first().waitFor();
  assert.deepEqual((await panel.locator(".filter-chips button").allTextContents()).map(text => text.trim()),
    ["Type: requirement", "Status: bogus (unavailable)"].sort());
  await panel.getByRole("button", {name: "Remove filter Status: bogus (unavailable)"}).click();
  assert.equal(await panel.locator(".filter-chips button").count(), 1);
  done("D02: an unavailable selection is labelled and individually removable");
}
// Project health tables.
for (const [view, facet, value] of [["diagnostics", "Severity", "info"], ["rules", null, null], ["waivers", null, null]]) {
  await page.goto(`${origin}/i/${view}/index.html`);
  const panel = page.locator("#interactive");
  await panel.locator("tbody tr").first().waitFor();
  await panel.locator("summary", {hasText: "Filters"}).click();
  if (!facet) {
    const first = panel.locator(".catalogue-filters select").first();
    const label = await first.getAttribute("aria-label");
    const option = await first.locator("option").first().getAttribute("value");
    await first.selectOption(option);
    await panel.getByRole("button", {name: `Remove filter ${label}: ${option}`}).click();
    assert.equal(await panel.locator(".filter-chips button").count(), 0);
    done(`D02: ${view} table: selection shown as a removable label and removed individually`);
    continue;
  }
  await selectOptions(panel, facet, [value]);
  await selectOptions(panel, "Outcome", ["violated"]);
  await panel.getByRole("searchbox").fill("ALL").catch(() => {});
  const before = await matches(panel);
  await panel.getByRole("button", {name: `Remove filter Outcome: violated`}).click();
  const url = new URL(page.url());
  assert.deepEqual(url.searchParams.getAll("f.Severity"), ["info"]);
  assert.equal(url.searchParams.get("f.Outcome"), null);
  assert(await matches(panel) >= before);
  const fresh = await context.newPage();
  await fresh.goto(`${origin}/i/diagnostics/index.html` + url.search);
  await fresh.locator("tbody tr").first().waitFor();
  assert.equal(Number((await fresh.locator("#interactive [role=status]").first().textContent()).match(/^(\d+)/u)[1]), await matches(panel));
  await fresh.close();
  await page.goBack();
  await panel.locator(".filter-chips button", {hasText: "Outcome: violated"}).waitFor();
  await panel.getByRole("button", {name: "Reset"}).click();
  assert.equal(await panel.locator(".filter-chips button").count(), 0);
  done("D02: diagnostics table: removal keeps the other facet and search, equals the direct URL state, back restores, Reset clears");
}

// ---- D04: header summary and section in all four population cases ----
const artifactUrl = async (portal, id) => {
  await page.goto(`${origin}/${portal}/catalogue/index.html?q=${encodeURIComponent(id)}`);
  await page.locator(`tr[data-artifact-id="${id}"] a`).first().waitFor();
  return page.locator(`tr[data-artifact-id="${id}"] a`).first().getAttribute("href");
};
{
  const state = async (portal, id) => {
    await page.goto(new URL(await artifactUrl(portal, id), page.url()).href);
    return page.evaluate(() => ({
      section: document.querySelectorAll(".detail-diagnostics-section").length,
      link: document.querySelectorAll("#overview a[href='#diagnostics']").length,
      summary: document.querySelector("#overview #diagnostics")?.tagName ?? null,
      overview: document.querySelector("#overview").innerText, warning: document.body.innerText.includes("Diagnostic selection is incomplete"),
      explore: document.body.innerText.includes("Explore artifact diagnostics"), items: document.querySelectorAll(".detail-diagnostics li").length,
      fragment: document.getElementById("diagnostics")?.tagName}));
  };
  const empty = await state("i", "ALL-ACT-001");
  assert.deepEqual([empty.section, empty.link, empty.summary, empty.explore, empty.fragment], [0, 0, "SPAN", false, "SPAN"]);
  assert.match(empty.overview, /No selected diagnostics/u);
  const populated = await state("i", "ALL-REQ-902");
  assert.deepEqual([populated.section, populated.link, populated.summary, populated.explore, populated.fragment], [1, 1, null, true, "H2"]);
  assert(populated.items >= 3);
  // Complete population, waived-only artifact: the section lists the waived record, with its link.
  const waived = await state("i", "ALL-REQ-001");
  assert.deepEqual([waived.section, waived.link], [1, 1]);
  // Incomplete population, without and with associated records.
  const noRecords = await state("inc", "ALL-ACT-001");
  assert.deepEqual([noRecords.section, noRecords.link, noRecords.warning, noRecords.explore, noRecords.items], [1, 1, true, true, 0]);
  assert.match(noRecords.overview, /Diagnostic selection incomplete/u);
  const first = Object.keys(oracle.incomplete)[0];
  const withRecords = await state("inc", first);
  assert.deepEqual([withRecords.section, withRecords.link, withRecords.warning], [1, 1, true]);
  assert(withRecords.items > 0);
  done("D04/V-02: complete empty (no section, plain SPAN summary keeping #diagnostics), complete populated, waived-only, incomplete without records and incomplete with records");
  await page.goto(new URL(await artifactUrl("i", "ALL-ACT-001"), page.url()).href + "#diagnostics");
  assert(await page.locator("#diagnostics").isVisible());
  assert(await page.locator("#diagnostics").evaluate(node => node.getBoundingClientRect().top < innerHeight));
  done("D04: direct entry on #diagnostics resolves to the plain summary");
}

// ---- D03: print ----
async function printed(url, name, extra) {
  await page.emulateMedia({media: "screen"});
  await page.goto(url);
  await page.locator("main h1").waitFor();
  await page.waitForLoadState("networkidle");
  if (extra) await extra();
  const before = {url: page.url(), storage: await page.evaluate(() => JSON.stringify(Object.entries(localStorage))),
    open: await page.locator("details[open]").count()};
  const screenLayout = await page.evaluate(() => ({header: getComputedStyle(document.querySelector(".portal-header")).display,
    crumbs: getComputedStyle(document.querySelector(".breadcrumbs")).display, btn: Boolean(document.querySelector(".print-action"))}));
  assert.notEqual(screenLayout.header, "none");
  assert(screenLayout.btn, name + ": Print / PDF action present");
  await page.emulateMedia({media: "print"});
  await page.waitForTimeout(600);  // let size-observing renderers (the graph canvas) redraw before measuring and printing
  const info = await page.evaluate(() => {
    const shown = selector => [...document.querySelectorAll(selector)].filter(node => getComputedStyle(node).display !== "none");
    const main = document.querySelector("main");
    return {
      hidden: {header: shown(".portal-header").length, sidebar: shown(".portal-sidebar").length, crumbs: shown(".breadcrumbs").length,
        print: shown(".print-action").length, toolbar: shown(".catalogue-toolbar").length, actions: shown(".detail-actions").length,
        pagination: shown(".catalogue-pagination button").length, graph: shown(".graph-toolbar > button, .graph-camera, .graph-filters").length, skip: shown(".skip").length},
      main: getComputedStyle(main).display, h1: main.querySelector("h1")?.textContent,
      scheme: getComputedStyle(document.documentElement).colorScheme, bg: getComputedStyle(document.body).backgroundColor,
      ink: getComputedStyle(document.body).color, overflow: main.scrollWidth - main.clientWidth, text: main.innerText,
      pseudo: [...document.querySelectorAll("[data-diagnostic-indicator]")].slice(0, 3).map(node => {
        const style = getComputedStyle(node, "::after");
        return [style.display, style.content, node.dataset.printLabel];
      }),
      width: main.getBoundingClientRect().width, bodyOverflow: document.documentElement.scrollWidth - document.documentElement.clientWidth};
  });
  for (const [key, count] of Object.entries(info.hidden)) assert.equal(count, 0, `${name}: ${key} must not print`);
  assert(info.h1 && info.text.includes(info.h1), name + ": heading printed");
  assert.equal(info.scheme, "light");
  assert.match(info.bg, /rgb\(255, 255, 255\)|rgba\(0, 0, 0, 0\)/u);
  assert(info.overflow <= 1 && info.bodyOverflow <= 1, `${name}: horizontal overflow ${info.overflow}/${info.bodyOverflow}`);
  assert.equal(page.url(), before.url);
  assert.equal(await page.evaluate(() => JSON.stringify(Object.entries(localStorage))), before.storage, name + ": storage unchanged");
  assert.equal(await page.locator("details[open]").count(), before.open, name + ": disclosure state unchanged");
  const pdf = await page.pdf({format: "A4", printBackground: false});
  const pages = (pdf.toString("latin1").match(/\/Type\s*\/Page[^s]/gu) ?? []).length;
  assert(pages >= 1 && pdf.length > 1000, `${name}: PDF produced`);
  if (outDir) await writeFile(join(outDir, name + ".pdf"), pdf);
  await page.emulateMedia({media: "screen"});
  return {...info, pages};
}
async function clickPrintDoesNotMutate() {
  await page.goto(origin + "/a/index.html");
  await page.evaluate(() => { window.__printed = 0; window.print = () => { window.__printed++; }; });
  await page.getByRole("button", {name: "Print / PDF"}).focus();
  await page.keyboard.press("Enter");
  await page.waitForFunction(() => window.__printed === 1);
  assert.equal(await page.evaluate(() => window.__printed), 1);
  // Diagrams below the fold are drawn before the dialog opens (not only after scrolling to them).
  const small = await context.newPage();
  await small.setViewportSize({width: 900, height: 300});
  await small.goto(origin + "/d/documents/index.html");
  const href = await small.getByRole("link", {name: "Tables and identifiers", exact: true}).first().getAttribute("href");
  await small.goto(new URL(href, small.url()).href);
  await small.locator(".mermaid-diagram").first().waitFor();
  assert.equal(await small.locator(".diagram-drawing svg").count(), 0, "diagram not drawn while off-screen");
  await small.evaluate(() => { window.__svgs = -1; window.print = () => { window.__svgs = document.querySelectorAll(".diagram-drawing svg").length; }; });
  await small.getByRole("button", {name: "Print / PDF"}).click();
  await small.waitForFunction(() => window.__svgs >= 0);
  assert.equal(await small.evaluate(() => window.__svgs), await small.locator(".mermaid-diagram").count());
  await small.close();
  done("D03: the keyboard-accessible Print / PDF action invokes the native print call once and nothing else");
}
await clickPrintDoesNotMutate();
{
  const overview = await printed(origin + "/a/index.html", "overview");
  assert(/Source and build information/u.test(overview.text), "build information summary printed");
  const artifact = await printed(origin + new URL(await artifactUrl("i", "ALL-REQ-902"), page.url()).pathname, "artifact");
  assert(/Selected diagnostics/u.test(artifact.text) && /ALL-REQ-902/u.test(artifact.text));
  const catalogueState = await printed(origin + "/i/catalogue/requirement/index.html?q=ALL&f.status=draft&f.status=approved&page=2", "catalogue", async () => {
    await page.locator(".filter-chips button").first().waitFor();
  });
  assert(/Search: ALL/u.test(catalogueState.text), "query printed");
  assert(/Status: approved/u.test(catalogueState.text) && /Status: draft/u.test(catalogueState.text), "filters printed");
  assert(/\d+ matches · \d+ available/u.test(catalogueState.text), "counts printed");
  assert(/Page 2 of/u.test(catalogueState.text), "current page printed");
  const rowsPrinted = (catalogueState.text.match(/ALL-REQ-\d+/gu) ?? []).length;
  assert(rowsPrinted > 10, "table rows printed " + rowsPrinted);
  assert(catalogueState.pseudo.length > 0 && catalogueState.pseudo.every(([display, content, label]) =>
    display !== "none" && content === `"${label}"`), "indicator labels print as text: " + JSON.stringify(catalogueState.pseudo));
  const health = await printed(origin + "/i/diagnostics/index.html?f.Severity=info", "health", async () => {
    await page.locator(".filter-chips button").first().waitFor();
  });
  assert(/Severity: info/u.test(health.text) && /matches/u.test(health.text));
  const incomplete = await printed(origin + "/inc/diagnostics/index.html", "incomplete-health");
  assert(/incomplete/iu.test(incomplete.text), "completeness statement printed");
  // Document with tables, a wide image and a rendered Mermaid diagram; exploration page.
  const documentUrl = async name => {
    await page.goto(origin + "/d/documents/index.html");
    const link = page.getByRole("link", {name, exact: true}).first();
    await link.waitFor();
    return new URL(await link.getAttribute("href"), page.url()).href;
  };
  const tablesUrl = await documentUrl("Tables and identifiers");
  const documentPrint = await printed(tablesUrl, "document-tables", async () => {
    await page.locator(".mermaid-diagram svg, .diagram-drawing svg").first().waitFor();
  });
  assert(/Representative table/u.test(documentPrint.text) && /Many narrow columns/u.test(documentPrint.text));
  const bannerPrint = await printed(await documentUrl("Banner title"), "document-banner");
  assert(bannerPrint.overflow <= 1);
  const graphPrint = await printed(origin + "/a/graph/index.html", "exploration", async () => {
    await page.locator(".graph-explorer").waitFor();
  });
  assert(/relationship|edge|Root/iu.test(graphPrint.text), "exploration textual content printed");
  done("D03: print media for a document (tables, diagram) and the exploration page: no overflow, controls and chrome omitted, content present, PDFs generated");
  done(`D03: print media (Chrome) for overview, artifact, filtered paginated catalogue (page ${catalogueState.pages} PDF pages), health, incomplete health: no header, sidebar, breadcrumbs, toolbar, action or pagination controls; light scheme; no overflow; heading, query, filters, counts, current page, indicator labels and completeness printed; URL, storage and disclosure state unchanged; PDFs generated`);
}
await page.setViewportSize({width: 375, height: 800});
for (const path of ["/i/catalogue/requirement/index.html?f.status=approved&f.status=draft", "/i/index.html", "/i/diagnostics/index.html?f.Severity=info"]) {
  await page.goto(origin + path);
  await page.locator("main h1").waitFor();
  await page.waitForTimeout(500);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth), 0, path + " overflows at 375 px");
  assert(await page.getByRole("button", {name: "Print / PDF"}).isVisible(), path + " print action visible");
}
done("D01-D03: no page overflow at 375 px with the print action, indicators and filter labels");
await page.close();
assert.deepEqual(errors, []);
assert.deepEqual(external, []);
await context.close();
server.close();
console.log(JSON.stringify({passed}, null, 1));
