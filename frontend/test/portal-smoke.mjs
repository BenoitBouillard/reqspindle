/** Installed portal workflows for RSP-TST-036/037/038/039/040/042/045/053/057/060/120/122–132/143–146. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { extname, resolve, sep } from "node:path";
import { chromium } from "@playwright/test";
import { explorerAcceptance } from "./explorer-smoke.mjs";
import { assertOnlyPreferences } from "./preferences-check.mjs";

const project = resolve(process.argv[2]);
const id = process.argv[3] ?? "ALL-EXE-001";
const term = process.argv[4] ?? "illustrative readiness run";
const assetTypes = {
  ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json",
  ".svg": "image/svg+xml", ".txt": "text/plain", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp",
};
const archive = async () => {
  const manifest = JSON.parse(await readFile(resolve(project, "manifest.json"), "utf8"));
  for (const {path, size, sha256} of manifest.inventory) {
    const bytes = await readFile(resolve(project, path));
    assert.equal(bytes.length, size);
    assert.equal(createHash("sha256").update(bytes).digest("hex"), sha256);
  }
  return manifest.inventory.length;
};
function tableIds(scope) {
  return scope.locator("tbody [data-artifact-id]").evaluateAll(rows => rows.map(row => row.dataset.artifactId));
}

async function catalogueColumns(page, origin) {
  const expected = {
    "": ["Type", "Status"], actor: ["Status"], use_case: ["Status", "Actors"],
    requirement: ["Status", "Milestone", "Components", "Direct test coverage"], component: ["Status"], interface: ["Status"],
    decision: ["Status", "Disposition"], risk: ["Status", "Severity"], test_case: ["Status", "Level", "Method"],
    test_execution: ["Outcome", "Execution date", "Test case"], release: ["Kind", "Version", "Status"],
  };
  for (const [type, additional] of Object.entries(expected)) {
    await page.goto(origin + "/catalogue/" + (type ? type + "/" : "") + "index.html");
    const table = page.locator("#interactive .catalogue-table");
    await table.waitFor();
    assert.deepEqual(await table.locator("th").allTextContents(), ["ID", "Title", ...additional]);
    assert.equal(await page.getByRole("table").count(), 1);
    const first = table.locator("tbody tr").first();
    const identity = await first.getAttribute("data-artifact-id");
    const canonical = origin + "/artifacts/" + createHash("sha256").update(identity).digest("hex") + ".html";
    assert.deepEqual(await first.locator("td:nth-child(-n+2) a").evaluateAll(links => links.map(link => link.href)),
      [canonical, canonical]);
  }
  await page.goto(origin + "/catalogue/requirement/index.html");
  const table = page.locator("#interactive .catalogue-table");
  const first = table.locator('[data-artifact-id="ALL-REQ-001"]');
  assert.equal(await first.locator('[data-column="milestone"]').textContent(), "Absent");
  assert.deepEqual(await first.locator('[data-column="components"] a').allTextContents(), ["ALL-CMP-001"]);
  const menu = page.locator("#interactive .catalogue-toolbar");
  await menu.getByText("Columns", {exact: true}).click();
  await menu.getByRole("checkbox", {name: "Components", exact: true}).uncheck();
  await menu.getByRole("checkbox", {name: "Interfaces", exact: true}).check();
  await menu.getByRole("checkbox", {name: "Description", exact: true}).check();
  assert.equal(await menu.getByRole("checkbox", {name: "ID", exact: true}).count(), 0);
  assert.equal(await first.locator('[data-column="components"]').count(), 0);
  assert.deepEqual(await first.locator('[data-column="interfaces"] a').allTextContents(), ["ALL-IFC-001"]);
  assert.equal(await first.locator('[data-column="description"]').textContent(), "The project shall report service readiness.");
  // Amended RSP-TST-129 / RSP-REQ-355: the selection is retained; Reset restores the catalogue defaults.
  await page.reload();
  await table.getByRole("columnheader", {name: "Interfaces"}).waitFor();
  assert.equal(await table.getByRole("columnheader", {name: "Components"}).count(), 0);
  await menu.getByRole("button", {name: "Reset"}).click();
  await table.getByRole("columnheader", {name: "Components"}).waitFor();
  assert.equal(await table.getByRole("columnheader", {name: "Interfaces"}).count(), 0);
  await page.reload();
  await table.getByRole("columnheader", {name: "Components"}).waitFor();
  assert.equal(await table.getByRole("columnheader", {name: "Interfaces"}).count(), 0);
  await first.locator('[data-column="components"] a').click();
  await page.locator("#overview").waitFor();
  assert.match(await page.locator("#overview").textContent(), /^ALL-CMP-001/);
}

async function cataloguePages(page, base) {
  const route = base + "/catalogue/requirement/index.html";
  const parameters = new URLSearchParams([
    ["q", "Catalogue"], ["f.Tags", "i3-page"], ["f.status", "draft"], ["sort", "title"],
    ["dir", "asc"], ["page", "2"],
  ]);
  const url = route + "?" + parameters;
  await page.goto(url);
  const panel = page.locator("#interactive");
  const ascending = ["ALL-REQ-224", ...Array.from({length: 123}, (_, index) => `ALL-REQ-${index + 101}`)];
  await panel.getByRole("status").waitFor();
  assert.match(await panel.getByRole("status").textContent(), /^124 matches · 128 available/);
  assert.deepEqual(await tableIds(panel), ascending.slice(50, 100));
  assert.equal(await panel.locator('[data-column="title"][aria-sort="ascending"]').count(), 1);
  await panel.getByRole("button", {name: "Next"}).click();
  assert.equal(new URL(page.url()).searchParams.get("page"), "3");
  assert.deepEqual(await tableIds(panel), ascending.slice(100));
  const copy = await page.context().newPage();
  try {
    await copy.goto(page.url());
    const shared = copy.locator("#interactive");
    await shared.getByRole("status").waitFor();
    assert.deepEqual(await tableIds(shared), ascending.slice(100));
  } finally { await copy.close(); }
  await page.goBack();
  await page.waitForFunction(() => document.querySelector(".catalogue-pagination").textContent.includes("Page 2 of 3"));
  assert.deepEqual(await tableIds(panel), ascending.slice(50, 100));
  await page.goForward();
  await page.waitForFunction(() => document.querySelector(".catalogue-pagination").textContent.includes("Page 3 of 3"));
  assert.deepEqual(await tableIds(panel), ascending.slice(100));
  await panel.getByRole("button", {name: "Title", exact: true}).click();
  assert.equal(await panel.locator('[data-column="title"][aria-sort="descending"]').count(), 1);
  assert.deepEqual(await tableIds(panel), ascending.slice(1, 51));
  await panel.getByRole("button", {name: "Next"}).click();
  await panel.getByLabel("Search").fill("tied");
  await page.waitForURL(value => value.searchParams.get("q") === "tied");
  assert.equal(new URL(page.url()).searchParams.has("page"), false);
  assert.match(await panel.getByRole("status").textContent(), /^123 matches/);
  await panel.getByRole("button", {name: "Reset"}).click();
  assert.equal(new URL(page.url()).search, "");
  assert.match(await panel.getByRole("status").textContent(), /^128 matches/);
  await page.goto(route + "?page=0&sort=unknown&dir=asc&ids=%7B%7D");
  await panel.getByText(/Some URL selections could not be applied exactly/).waitFor();
  await page.goto(route + '?ids=["ALL-REQ-001"]');
  await panel.getByRole("status").waitFor();
  assert.deepEqual(await panel.locator('td[data-column="components"] a').allTextContents(), ["ALL-CMP-001", "ALL-CMP-002"]);
  await page.goto(base + "/catalogue/release/index.html");
  await panel.getByRole("status").waitFor();
  assert.equal(await panel.locator('[data-artifact-id="ALL-REL-002"] [data-column="product_version"]').textContent(),
    "Inapplicable");
  assert(await page.locator("html").evaluate(html => html.scrollWidth <= html.clientWidth));
  await assertOnlyPreferences(page);
  await page.goto(base + "/diagnostics/index.html");
  await panel.getByRole("link", {name: /Information [1-9]/}).click();
  await panel.getByRole("status").waitFor();
  const severities = panel.locator('[data-column="Severity"]');
  assert.equal(await severities.count(), 50);
  assert.deepEqual([...new Set(await severities.allTextContents())], ["info"]);
  await panel.getByRole("button", {name: "Next"}).click();
  assert.equal(new URL(page.url()).searchParams.get("page"), "2");
  await panel.getByRole("button", {name: "Previous"}).click();
  await panel.getByRole("button", {name: "Artifact", exact: true}).click();
  assert.equal(await panel.locator('th[aria-sort="ascending"]').textContent(), "Artifact");
  await panel.getByText("Filters", {exact: true}).click();
  await panel.getByRole("listbox", {name: "Artifact", exact: true}).selectOption(["ALL-REQ-101", "ALL-REQ-102"]);
  assert.match(await panel.getByRole("status").textContent(), /^2 matches/);
  assert.equal(await severities.count(), 2);
}

async function acceptance(page, origin, output) {
  const panel = page.locator("#interactive");
  const search = panel.getByLabel("Search");
  async function expectResults(term, expected) {
    await search.fill(term);
    assert.deepEqual(await diagnosticCodes(), expected);
  }
  async function results() {
    return panel.locator("tr[data-record]").evaluateAll(rows => rows.map(row =>
      ["Rule", "Target"].map(key => row.querySelector(`[data-column="${key}"]`).textContent
        .replace("Artifact ", "").replace(" (link unavailable)", "")).join(" · ")));
  }
  async function diagnosticCodes() {
    return panel.locator('[data-column="Message / Rule"] .health-message > :last-child').allTextContents();
  }
  async function artifactIds(scope = panel) {
    return tableIds(scope);
  }
  async function labels(terms, expected) {
    for (const [term, ids] of terms) {
      await search.fill(term);
      const identities = await artifactIds();
      assert.deepEqual(identities, ids, term);
    }
    await panel.getByRole("button", {name: "Reset"}).click();
    assert.match(await panel.getByRole("status").textContent(), new RegExp(`^${expected} matches`));
  }
  await page.goto(origin + "/catalogue/index.html");
  await panel.getByRole("status").waitFor();
  await labels([
    ["ＳＴＲＡＳＳＥ token", ["ALL-REQ-003", "ALL-REQ-004"]],
    ["orangedesc", ["ALL-REQ-003"]], ["bodymark", ["ALL-REQ-003"]],
    ["alphatag", ["ALL-REQ-003"]], ["2026-01-01t10:00:00z", ["ALL-EXE-001"]],
    ["ALL-REQ-001", ["ALL-REQ-001"]],
  ], 13);
  await panel.locator(".catalogue-toolbar summary").first().click();
  await panel.getByRole("listbox", {name: "Tags", exact: true}).selectOption(["facet-gold", "facet-blue"]);
  await panel.getByRole("listbox", {name: "Type", exact: true}).selectOption("requirement");
  await search.fill("orangedesc");
  assert.deepEqual(await artifactIds(), ["ALL-REQ-003"]);
  await search.fill("strasse");
  assert.deepEqual(await artifactIds(), ["ALL-REQ-003", "ALL-REQ-004"]);
  await panel.getByRole("listbox", {name: "Type", exact: true}).selectOption("actor");
  assert.deepEqual(await artifactIds(), []);
  await panel.getByRole("button", {name: "Reset"}).click();
  assert.match(await panel.getByRole("status").textContent(), /^13 matches/);
  await panel.getByLabel("Diagnostic code", {exact: true}).selectOption("ACTIVE_ARTIFACT_REFERENCES_OBSOLETE");
  await panel.getByLabel("Outgoing relationship", {exact: true}).selectOption("mitigates · ALL-RSK-001");
  assert.deepEqual(await artifactIds(), ["ALL-REQ-001"]);
  await catalogueColumns(page, origin);

  const route = id => `/artifacts/${createHash("sha256").update(id).digest("hex")}.html`;
  await page.goto(origin + route("ALL-REQ-003"));
  assert.equal(await page.locator("img, iframe").count(), 0);
  assert.match(await page.locator("#authored").locator("..").textContent(), /<script>literal payload<\/script>/);
  assert.match(await page.locator("#normalized + pre").textContent(), /SAMPLE-NOT-A-KEY/);
  assert(!((await page.locator("body").textContent()).includes(output)));
  await page.context().grantPermissions(["clipboard-read", "clipboard-write"], {origin});
  for (const [label, expected] of [
    ["Copy ID", "ALL-REQ-003"], ["Copy link", origin + route("ALL-REQ-003")],
    ["Copy normalized record", await page.locator("#normalized + pre").textContent()],
  ]) {
    if (label === "Copy normalized record") await page.getByText("Source and technical details", {exact: true}).click();
    await page.getByRole("button", {name: label, exact: true}).click();
    assert.equal(await page.evaluate(() => navigator.clipboard.readText()), expected);
  }
  await page.getByRole("link", {name: "Explore relationships", exact: true}).click();
  await panel.getByRole("button", {name: "Remove root ALL-REQ-003"}).waitFor();
  await page.goto(origin + route("ALL-REQ-003"));
  await page.getByLabel("Artifact actions").getByRole("link", {name: "Decomposition", exact: true}).click();
  await panel.getByRole("button", {name: "Remove root ALL-REQ-003"}).waitFor();
  await page.goto(origin + route("ALL-REQ-003"));
  assert.equal(await panel.count(), 0);

  await page.goto(origin + "/diagnostics/index.html");
  await panel.getByRole("status").waitFor();
  await expectResults("non-obsolete artifact", ["ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"]);
  await panel.getByRole("row").getByText(/non-obsolete artifact/i).first().waitFor();
  await panel.getByRole("link", {name: "Artifact ALL-REQ-001"}).waitFor();
  await expectResults("waiver_unused", ["WAIVER_UNUSED"]);
  await expectResults("nonexistent-message", []);
  await search.fill("");
  await panel.getByText("Filters", {exact: true}).click();
  await panel.getByRole("listbox", {name: "Outcome", exact: true}).selectOption("waived");
  assert.deepEqual(await diagnosticCodes(), ["ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"]);
  await panel.getByRole("button", {name: "Reset"}).click();
  const obsolete = "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE", unused = "WAIVER_UNUSED";
  const dimensions = [
    ["Code", [obsolete, unused], [unused, obsolete], [obsolete, unused]],
    ["Category", [obsolete, unused], [unused, obsolete], ["lifecycle", "waiver"]],
    ["Severity", [unused, obsolete], [unused, obsolete], ["warning"]],
    ["Outcome", [unused, obsolete], [obsolete, unused], ["violated", "waived"]],
    ["Artifact", [obsolete, unused], [unused, obsolete], ["ALL-REQ-001", "ALL-REQ-002"]],
    ["Location", [unused, obsolete], [unused, obsolete], ["all-types/artifacts/catalogue.yaml"]],
  ];
  for (const [dimension, ascending, descending, groups] of dimensions) {
    await panel.getByLabel("Sort by").selectOption(dimension + ":ascending");
    assert.deepEqual(await diagnosticCodes(), ascending, dimension);
    await panel.getByLabel("Sort by").selectOption(dimension + ":descending");
    assert.deepEqual(await diagnosticCodes(), descending, dimension);
    await panel.getByLabel("Group by").selectOption(dimension);
    assert.deepEqual(await panel.locator(".health-group").allTextContents(),
      groups.map(label => label + (groups.length === 1 ? " (2)" : " (1)")), dimension);
    assert.deepEqual((await diagnosticCodes()).sort(), [obsolete, unused]);
    await panel.getByLabel("Group by").selectOption("");
  }

  await panel.getByRole("link", {name: "Waived 1", exact: true}).click();
  await panel.getByRole("status").waitFor();
  assert.deepEqual(await diagnosticCodes(), [obsolete]);
  await panel.getByText("Columns", {exact: true}).click();
  await panel.getByRole("checkbox", {name: "Outcome"}).check();
  assert.equal(await panel.locator('[data-column="Outcome"]').textContent(), "waived");
  await panel.getByRole("button", {name: /Details for ACTIVE_ARTIFACT/}).focus();
  await page.keyboard.press("Enter");
  await panel.getByRole("link", {name: "Open waiver"}).click();
  await panel.getByRole("link", {name: "Matching diagnostic"}).waitFor();
  assert.match(await panel.locator(".health-fields").textContent(), /Browser acceptance fixture/);
  assert.match(await panel.locator(".health-fields").textContent(), /mitigates.*ALL-RSK-001/);
  await panel.getByRole("link", {name: "Rule", exact: true}).click();
  await panel.getByRole("link", {name: "Open rule"}).waitFor();
  assert.match(await panel.locator(".health-fields").textContent(), /passed\d+violated0waived1disabled\d+not_applicable\d+/);
  await panel.getByRole("link", {name: /Installed invariants/}).click();
  await panel.getByRole("status").waitFor();
  assert.equal(await panel.locator('[data-column="Violations"]').first().textContent(), "Inapplicable");
  await panel.getByRole("button", {name: "Reset"}).click();
  await search.fill("WAIVER_UNUSED");
  await panel.getByRole("button", {name: "Details for WAIVER_UNUSED"}).click();
  assert.match(await panel.locator(".health-fields").textContent(), /All · warning · global/);
  await panel.locator('[data-column="Violations"] a').click();
  await panel.getByRole("status").waitFor();
  assert.deepEqual(await diagnosticCodes(), [unused]);
  const shared = await page.context().newPage();
  await shared.goto(page.url());
  await shared.locator("#interactive").getByRole("status").waitFor();
  assert.deepEqual(await shared.locator('[data-column="Message / Rule"] .health-message > :last-child').allTextContents(), [unused]);
  await shared.goto(origin + "/diagnostics/index.html?group=unknown&page=invalid#diagnostic-99999");
  await shared.getByText(/Some URL criteria could not be applied exactly/).waitFor();
  await shared.getByText(/The linked record is unavailable/).waitFor();
  await shared.close();

  await page.goto(origin + "/waivers/index.html");
  await panel.getByRole("status").waitFor();
  await search.fill("all-req-001");
  assert.deepEqual(await results(), ["ACTIVE_ARTIFACT_REFERENCES_OBSOLETE · ALL-REQ-001"]);
  await panel.getByText("Filters", {exact: true}).click();
  await panel.getByLabel("Usage").selectOption("unused");
  assert.deepEqual(await results(), []);
  await search.fill("");
  assert.deepEqual(await results(), ["REQUIREMENT_WITHOUT_ALLOCATION · ALL-REQ-002"]);
  assert.equal(await panel.getByRole("link", {name: "Matching diagnostic"}).count(), 0);
  await panel.getByRole("button", {name: /Details for REQUIREMENT_WITHOUT_ALLOCATION/}).click();
  await panel.getByRole("link", {name: "Waiver hygiene diagnostic"}).waitFor();
  await panel.getByRole("link", {name: "Used 1", exact: true}).click();
  await panel.getByRole("button", {name: /Details for ACTIVE_ARTIFACT/}).click();
  const rule = panel.getByRole("link", {name: "Rule", exact: true});
  const target = panel.getByRole("link", {name: "Target", exact: true});
  const diagnostic = panel.getByRole("link", {name: "Matching diagnostic"});
  assert.match(await rule.getAttribute("href"), /rules\/index.html#rule-0$/);
  assert.match(await target.getAttribute("href"), new RegExp(route("ALL-REQ-001") + "$"));
  await diagnostic.click();
  const hit = new URL(page.url()).hash;
  await page.locator(hit).waitFor();
  assert.match(await page.locator(hit).textContent(), /ACTIVE_ARTIFACT_REFERENCES_OBSOLETE/);
  await page.locator(hit).getByRole("link", {name: "Artifact ALL-REQ-001"}).click();
  await page.getByRole("link", {name: "Explore artifact diagnostics"}).click();
  await panel.getByRole("status").waitFor();
  assert.deepEqual(await diagnosticCodes(), [obsolete]);
}

async function openNavigation(page) {
  const toggle = page.locator(".mobile-sidebar summary");
  if (await toggle.isVisible()) {
    assert.equal(await page.getByRole("navigation", {name: "Portal"}).count(), 0);
    await toggle.focus();
    await page.keyboard.press("Space");
  }
  const navigation = page.getByRole("navigation", {name: "Portal"});
  await navigation.waitFor();
  return navigation;
}

async function headerSearch(page, base, term) {
  // Amended RSP-REQ-152 / RSP-TST-123 (M3.4): the header opens the separate global search page;
  // the artifact results agree with the unchanged catalogue reached through its refinement link.
  const input = page.getByRole("searchbox", {name: "Search artifacts and documents"});
  await input.fill(term);
  await input.press("Enter");
  await page.waitForURL(url => url.pathname === new URL(base + "/search/index.html").pathname);
  assert.equal(new URL(page.url()).searchParams.get("q"), term);
  const panel = page.locator("#interactive");
  await panel.getByRole("status").waitFor();
  assert.equal(await panel.getByRole("radio", {name: "All"}).isChecked(), true);
  await panel.getByRole("radio", {name: "Artifacts"}).check();
  const found = await panel.locator(".search-results li p").evaluateAll(rows =>
    rows.map(row => row.textContent.split(" · ")[1]));
  await panel.getByRole("link", {name: "Open in artifact catalogue"}).click();
  await page.waitForURL(url => url.pathname === new URL(base + "/catalogue/index.html").pathname);
  assert.equal(new URL(page.url()).searchParams.get("q"), term);
  await page.locator("#interactive").getByRole("status").waitFor();
  const listed = await tableIds(page.locator("#interactive"));
  assert.deepEqual(listed, found.slice(0, listed.length));
}

async function checkIcon(label, symbol) {
  const icon = label.locator(".portal-icon");
  assert.equal(await icon.getAttribute("aria-hidden"), "true");
  assert.equal(await icon.getAttribute("focusable"), "false");
  assert.match(await icon.locator("use").getAttribute("href"), new RegExp(`assets/[a-f0-9]{64}\\.svg#${symbol}$`));
  // An empty bounding box would indicate that the local sprite failed to render.
  await icon.evaluate(async element => {
    for (let frame = 0; frame < 60; frame += 1) {
      if (element.getBBox().width > 0) return;
      await new Promise(resolve => requestAnimationFrame(resolve));
    }
    throw new Error("Missing SVG sprite geometry");
  });
}

async function dashboard(page, base, graph) {
  const overview = base + "/index.html";
  await page.goto(overview);
  assert.equal(await page.locator("main [type=search]").count(), 0);
  const records = graph?.artifacts.map(entry => entry.record);
  const routes = {
    actor: "catalogue/actor", use_case: "catalogue/use_case", requirement: "catalogue/requirement",
    component: "catalogue/component", interface: "catalogue/interface", decision: "catalogue/decision",
    risk: "catalogue/risk", test_case: "catalogue/test_case", test_execution: "catalogue/test_execution",
    release: "catalogue/release", relationships: "graph",
  };
  assert.equal(await page.locator("[data-indicator]").count(), Object.keys(routes).length);
  const edges = graph && new Set(records.flatMap(record => (record.relationships ?? []).map(
    edge => JSON.stringify([record.id, edge.type, edge.target])))).size;
  for (const [type, directory] of Object.entries(routes)) {
    const indicator = page.locator(`[data-indicator="${type}"]`);
    const total = graph ? (type === "relationships" ? edges : records.filter(record => record.type === type).length)
      : "Unavailable";
    assert.equal(await indicator.locator("strong").textContent(), String(total));
    const href = `${base}/${directory}/index.html`;
    assert.equal(new URL(await indicator.getAttribute("href"), overview).href, href);
    if (process.env.RSP_ACCEPTANCE || process.env.RSP_DASHBOARD) {
      await indicator.click();
      await page.waitForURL(href);
      if (type === "relationships" && graph) {
        await page.getByText("Exact directed edges", {exact: true}).waitFor();
      } else if (type !== "relationships" && graph) {
        const population = records.filter(record => record.type === type);
        const controls = page.locator("#interactive");
        await controls.getByRole("status").waitFor();
        assert.deepEqual((await tableIds(controls)).sort(), population.map(row => row.id).sort());
      }
      await page.goto(overview);
    }
  }
  const requirements = records?.filter(record => record.type === "requirement");
  const statuses = ["draft", "in_review", "approved", "obsolete"];
  const segments = page.locator(".lifecycle-bar rect");
  const counts = statuses.map(state => requirements?.filter(record => record.status === state).length);
  assert.deepEqual(await segments.evaluateAll(rects => rects.map(rect => Number(rect.getAttribute("width")))),
    counts.filter(count => count > 0));
  if (requirements?.length) {
    assert.equal(await page.locator(".lifecycle-bar").getAttribute("viewBox"), `0 0 ${requirements.length} 10`);
  }
  const controls = page.locator("#interactive");
  for (const [index, state] of statuses.entries()) {
    const selection = page.locator(`[data-lifecycle="${state}"]`);
    assert.equal(await selection.locator("strong").textContent(), String(counts[index] ?? "Unavailable"));
    await selection.click();
    await page.waitForURL(base + "/catalogue/requirement/index.html?status=" + state);
    if (graph) {
      await controls.getByRole("status").waitFor();
      const selected = requirements.filter(record => record.status === state).map(record => record.id).sort();
      const ids = await tableIds(controls);
      assert.deepEqual(ids.sort(), selected);
      assert.equal(await controls.getByRole("status").textContent(), `${selected.length} matches · ${requirements.length} available · Page 1 of 1`);
      await controls.locator(".catalogue-toolbar summary").first().click();
      assert.equal(await controls.getByRole("listbox", {name: "Status", exact: true}).inputValue(), state);
      await controls.getByRole("button", {name: "Reset"}).click();
      assert.equal(await controls.getByRole("status").textContent(), `${requirements.length} matches · ${requirements.length} available · Page 1 of 1`);
    }
    await page.goto(overview);
  }
  const details = page.locator(".portal-status");
  assert.equal(await details.getAttribute("open"), null);
  await details.locator("summary").focus();
  await page.keyboard.press("Space");
  await details.getByRole("link", {name: "Source provenance"}).waitFor();
  await details.locator("summary").click();
}

async function diagnosticOnly(page, base) {
  await dashboard(page, base, null);
  await page.getByText("The engineering graph is unavailable in this build.", {exact: false}).waitFor();
  await checkIcon(page.locator(".dashboard-health dd").first(), "circle-x");
  const navigation = await openNavigation(page);
  await navigation.getByRole("link", {name: "Requirements", exact: true}).click();
  await page.getByText("Engineering graph is unavailable.", {exact: true}).waitFor();
  await page.goto(base + "/index.html");
  await page.getByRole("link", {name: "View diagnostics"}).click();
  const panel = page.locator("#interactive");
  await panel.getByText(/1000 of 1004 available/).waitFor();
  await panel.getByText(/Diagnostic selection incomplete/).waitFor();
  const search = panel.getByLabel("Search");
  for (const [term, count] of [["ARTIFACT_TYPE_UNKNOWN", 1000], ["type is unknown", 1000], ["no-such-diagnostic", 0]]) {
    await search.fill(term);
    assert.match(await panel.getByRole("status").textContent(), new RegExp(`^${count} matches`));
  }
  await search.fill("");
  await checkIcon(panel.locator('[data-column="Severity"] .icon-label').first(), "circle-x");
  await panel.getByRole("button", {name: "Next"}).click();
  assert.match(await panel.getByRole("status").textContent(), /Page 2 of/);
  await page.reload();
  await panel.getByText(/Page 2 of/, {exact: false}).first().waitFor();
  await panel.getByRole("button", {name: "Previous"}).click();
  for (const dimension of ["Artifact", "Outcome"]) {
    await panel.getByLabel("Group by").selectOption(dimension);
    assert.deepEqual(await panel.locator(".health-group").allTextContents(), [dimension === "Artifact" ? "No artifact (1000)" : "No outcome (1000)"]);
  }
  await panel.getByLabel("Select", {exact: true}).first().check();
  const [download] = await Promise.all([page.waitForEvent("download"),
    panel.getByRole("button", {name: "Export selected diagnostics"}).click()]);
  const exported = JSON.parse(await readFile(await download.path(), "utf8"));
  assert.deepEqual(exported.completeness.diagnostic_counts, {detected: 1004, exported: 1000, omitted: 4});
  assert.equal(exported.completeness.diagnostics_complete, false);
  assert.equal(exported.diagnostics.length, 1);
  assert.equal(exported.diagnostics[0].code, "ARTIFACT_TYPE_UNKNOWN");
  assert.equal(exported.diagnostics[0].artifact_id, null);
  assert.equal(Object.hasOwn(exported.diagnostics[0], "outcome"), false);
  await page.goto(base + "/waivers/index.html");
  await panel.getByRole("link", {name: "Unknown 2", exact: true}).click();
  const results = panel.locator('[data-column="Rule"]');
  await results.first().waitFor();
  assert.deepEqual(await results.allTextContents(),
    ["ACTIVE_ARTIFACT_REFERENCES_OBSOLETE", "REQUIREMENT_WITHOUT_ALLOCATION"]);
  await panel.getByLabel("Search").fill("without_allocation");
  assert.deepEqual(await results.allTextContents(), ["REQUIREMENT_WITHOUT_ALLOCATION"]);
  assert.equal(await panel.getByRole("link", {name: "Matching diagnostic"}).count(), 0);
  await page.goto(base + "/rules/index.html");
  await panel.getByLabel("Search").fill("WAIVER_UNUSED");
  assert.equal(await panel.locator('[data-column="Violations"]').textContent(), "Unavailable");
  assert(await page.locator("html").evaluate(html => html.scrollWidth <= html.clientWidth));
  await assertOnlyPreferences(page);
}

const files = await archive();
const proof = JSON.parse(await readFile(resolve(project, "generation.json"), "utf8"));
const server = createServer(async (request, response) => {
  try {
    let path = resolve(project, "." + decodeURIComponent(new URL(request.url, "http://localhost").pathname)
      .replace(/^\/review\/m3(?=\/)/, ""));
    if (path !== project && !path.startsWith(project + sep)) throw new Error("Outside generated tree");
    if ((await stat(path)).isDirectory()) path = resolve(path, "index.html");
    response.writeHead(200, {"Content-Type": assetTypes[extname(path)] ?? "application/octet-stream"});
    response.end(await readFile(path));
  } catch { response.writeHead(404).end(); }
});
await new Promise(ready => server.listen(0, "127.0.0.1", ready));
const origin = `http://127.0.0.1:${server.address().port}`;
const external = [], errors = [], timings = [];
const engine = chromium;
let browser;
try {
  if (process.env.RSP_ACCEPTANCE) {
    const notices = await readFile(resolve(project, "third-party-notices.txt"), "utf8");
    assert.match(notices, /Cytoscape\.js 3\.33\.1[\s\S]*The Cytoscape Consortium/);
    assert.match(notices, /lucide-static/);
  }
  browser = await engine.launch(process.env.RSP_BROWSER_EXECUTABLE ?
    {executablePath: process.env.RSP_BROWSER_EXECUTABLE} : {});
  for (const prefix of ["", "/review/m3"]) {
    const context = await browser.newContext({
      colorScheme: prefix ? "dark" : "light", viewport: {width: prefix ? 390 : 1120, height: 900},
    });
    try {
      await context.route(target => target.origin !== origin, route => {
        external.push(route.request().url());
        return route.abort();
      });
      const page = await context.newPage();
      page.on("pageerror", error => errors.push(error.message));
      page.on("console", event => {
        if (event.type() === "error" && event.text().includes("Content Security Policy directive")) errors.push(event.text());
      });
      const start = performance.now();
      if (process.env.RSP_CATALOGUE_PAGES) {
        await cataloguePages(page, origin + prefix);
        timings.push({prefix, elapsed_ms: Math.round(performance.now() - start)});
        continue;
      }
      if (process.env.RSP_DIAGNOSTIC) {
        await diagnosticOnly(page, origin + prefix);
        timings.push({prefix, elapsed_ms: Math.round(performance.now() - start)});
        continue;
      }
      await page.goto(origin + prefix + "/index.html");
      await page.keyboard.press("Tab");
      assert.equal(await page.locator(":focus").textContent(), "Skip to content");
      assert(await page.locator("html").evaluate(html => html.scrollWidth <= html.clientWidth));
      await page.getByRole("heading", {name: "Project health", exact: true}).last().waitFor();
      assert.equal(await page.locator(".portal-status").getAttribute("open"), null);
      assert.equal(await page.locator(".brand").textContent(), await page.locator("h1").textContent());
      assert.match(await page.locator(".tool-version").textContent(), /^ReqSpindle \d+\.\d+\.\d+/);
      assert.equal(await page.locator(".portal-header a").count(), 1);
      const nav = await openNavigation(page);
      assert.deepEqual(await nav.getByRole("heading").allTextContents(),
        ["Project", "Engineering", "Verification", "Exploration", "Project management", "Project health"]);
      assert.equal(await nav.locator('[aria-current="page"]').textContent(), "Overview");
      await checkIcon(nav.getByRole("link", {name: "Overview", exact: true}), "layout-dashboard");
      await checkIcon(page.getByRole("button", {name: "Search", exact: true}), "search");
      await checkIcon(page.locator(".dashboard-health dd").first(), "circle-check");
      const notices = await page.getByRole("link", {name: "Third-party notices"}).getAttribute("href");
      const notice = await page.request.get(new URL(notices, page.url()).href);
      assert(notice.ok());
      assert.match(await notice.text(), /Lucide Icons and Contributors[\s\S]*Cole Bemis/);
      const base = origin + prefix;
      const controls = page.locator("#interactive");
      await dashboard(page, base, proof.input.graph);
      await headerSearch(page, base, term);
      await controls.locator(`[data-artifact-id="${id}"]`).waitFor();
      assert.equal(await controls.getByLabel("Search").inputValue(), term);
      await page.goto(base + "/index.html");
      await page.locator('[data-indicator="requirement"]').click();
      await controls.getByRole("status").waitFor();
      assert.equal(await page.getByRole("table").count(), 1);
      await controls.locator("tbody tr td:first-child a").first().click();
      await page.waitForURL(/\/artifacts\/[0-9a-f]{64}\.html$/);
      await page.locator("#overview").waitFor();
      if (process.env.RSP_ACCEPTANCE) {
        await page.getByRole("heading", {name: "Verified by"}).waitFor();
        await page.locator("#relationships-incoming-verifies + ul")
          .getByRole("link", {name: /ALL-TST-001/}).click();
        assert.match(await page.locator("#overview").textContent(), /ALL-TST-001/);
      }
      await (await openNavigation(page)).getByRole("link", {name: "All artifacts", exact: true}).click();
      await page.getByRole("heading", {name: "Artifacts", exact: true}).first().waitFor();
      const digest = createHash("sha256").update(id).digest("hex");
      const artifact = `${origin}${prefix}/artifacts/${digest}.html`;
      {
        const search = controls.getByLabel("Search");
        await search.fill(term);
        await controls.locator(`[data-artifact-id="${id}"]`).waitFor();
        await search.fill("no-results-rehearsal-35ff");
        assert.match(await controls.getByRole("status").textContent(), /^0 matches/);
        await controls.getByRole("button", {name: "Reset"}).click();
        assert.equal(await search.inputValue(), "");
      }
      const detail = await page.goto(artifact);
      assert.equal(detail.status(), 200);
      assert.match(await page.locator("#normalized + pre").textContent(), new RegExp(id));
      const breadcrumb = page.getByRole("navigation", {name: "Breadcrumb"});
      assert.equal(await breadcrumb.locator('[aria-current="page"]').textContent(), id);
      const parent = (await openNavigation(page)).locator('[aria-current="location"]');
      assert.equal(await parent.getAttribute("href"), await breadcrumb.getByRole("link").last().getAttribute("href"));
      for (const query of [id, "missing & + / # ? % é"]) {
        await page.goto(artifact);
        await headerSearch(page, base, query);
        {
          const search = controls.getByLabel("Search");
          await search.waitFor();
          assert.equal(await search.inputValue(), query);
          const results = await tableIds(controls);
          if (query === id) assert.equal(results[0], id);
          else assert.deepEqual(results, []);
          await search.fill("");
          await search.fill(query);
          assert.deepEqual(await tableIds(controls), results);
        }
      }
      await page.goto(artifact);
      {
        await page.getByRole("link", {name: "Explore relationships", exact: true}).click();
        await controls.getByText("Exact directed edges", {exact: true}).waitFor();
        const jump = controls.getByRole("link", {name: "Open the visible related artifacts in the catalogue"});
        await jump.click();
        await page.locator("#interactive").getByRole("status").waitFor();
        await page.goto(origin + prefix + "/diagnostics/index.html");
        const diagnostics = page.locator("#interactive");
        await diagnostics.getByRole("button", {name: "Export selected diagnostics"}).waitFor();
        await checkIcon(diagnostics.getByRole("button", {name: "Export selected diagnostics"}), "download");
        const first = diagnostics.getByLabel("Select", {exact: true}).first();
        if (await first.count()) {
          await first.check();
          const [download] = await Promise.all([page.waitForEvent("download"),
            diagnostics.getByRole("button", {name: "Export selected diagnostics"}).click()]);
          const exported = JSON.parse(await readFile(await download.path(), "utf8"));
          assert.deepEqual(Object.keys(exported).sort(), ["completeness", "diagnostics", "scope"]);
          assert.equal(exported.diagnostics.length, 1);
        }
        const blockBootstrap = route => route.abort();
        await page.route("**/portal.json", blockBootstrap);
        await page.goto(base + "/catalogue/index.html?q=unapplied");
        await controls.getByText(/Catalogue data could not be loaded/).waitFor();
        assert.equal(await page.getByRole("table").count(), 0);
        assert.equal(new URL(page.url()).searchParams.get("q"), "unapplied");
        await page.unroute("**/portal.json", blockBootstrap);
      }
      if (process.env.RSP_ACCEPTANCE) {
        if (!prefix) await acceptance(page, origin, project);
        await explorerAcceptance(page, base);
      }
      timings.push({prefix, elapsed_ms: Math.round(performance.now() - start)});
    } finally { await context.close(); }
  }
  assert.deepEqual(external, []);
  assert.deepEqual(errors, []);
  assert.equal(await archive(), files);
  console.log(JSON.stringify({browser: browser.version(), engine: engine.name(), files, timings, external}));
} finally {
  if (browser) await browser.close();
  await new Promise(done => server.close(done));
}
