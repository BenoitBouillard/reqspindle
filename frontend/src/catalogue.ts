import { JsonNumber } from "./canonical.ts";
import { compactPagination, compactTable } from "./table.ts";
import { action, disclosure, element, labeled, link, selectionChips, status, withIcon } from "./controls.ts";
import { catalogueUrl, emptyCatalogueState, lifecycleStatuses, readCatalogueState } from "./catalogue-state.ts";
import type { CatalogueState } from "./catalogue-state.ts";
import type { JsonObject } from "./canonical.ts";
import type { Edge } from "./graph.ts";
import { indexRows, matchRows, order, relevance } from "./search.ts";
import { forgetColumns, storeColumns, storedColumns } from "./preferences.ts";

export type CatalogueRow = {
  id: string;
  title: string;
  record: JsonObject;
  fields: string[];
  facets: Record<string, string[]>;
  url: string;
  diagnostics?: DiagnosticTally | undefined;
};
// Associated diagnostic records by active severity, waived outcome, or unavailable severity/outcome (M3.7 D01).
const facetLabel = (facet: string) => facetLabels[facet] ?? facet.charAt(0).toUpperCase() + facet.slice(1);
export type DiagnosticTally = {error: number; warning: number; info: number; waived: number; unknown: number};
const indicatorIcons = {error: "circle-x", warning: "triangle-exclamation-point", info: "info",
  waived: "shield-off", clear: "circle-check", unknown: "circle-question-mark"};

/**
 * The compact indicator beside an artifact ID. Absence of records is only a clear result for a complete
 * population; it is not an evaluation pass, verification evidence or a waiver.
 */
function diagnosticIndicator(tally: DiagnosticTally | undefined, complete: boolean) {
  const found = tally ?? {error: 0, warning: 0, info: 0, waived: 0, unknown: 0};
  const active = (["error", "warning", "info"] as const).find(severity => found[severity] > 0);
  const tone: keyof typeof indicatorIcons = active ?? (found.unknown || !complete ? "unknown" :
    found.waived ? "waived" : "clear");
  const headline = active ? `Highest active diagnostic severity: ${active}` :
    found.unknown ? "Diagnostic severity or outcome unavailable" :
    !complete ? "No known active diagnostics; the diagnostic population is incomplete" :
    found.waived ? "All associated diagnostics waived" : "No associated diagnostics in a complete population";
  const counts = [["error", "errors"], ["warning", "warnings"], ["info", "information"], ["waived", "waived"],
    ["unknown", "unavailable"]].filter(([key]) => found[key as keyof DiagnosticTally])
    .map(([key, name]) => `${found[key as keyof DiagnosticTally]} ${name}`);
  const label = [headline, counts.join(", "), active && !complete ? "Diagnostic population incomplete; counts cover available records only" : ""]
    .filter(Boolean).join(". ");
  const node = withIcon(element("span"), indicatorIcons[tone]);
  node.classList.add("diagnostic-indicator");
  node.dataset.diagnosticTone = tone;
  node.dataset.diagnosticIndicator = tone;
  // Printed beside the icon, where hover text is unavailable.
  node.dataset.printLabel = {error: "Error", warning: "Warning", info: "Info", waived: "Waived", clear: "None",
    unknown: "Unknown"}[tone];
  node.setAttribute("role", "img");
  node.setAttribute("aria-label", label);
  node.title = label;
  return node;
}
type Column = {
  key: string;
  label: string;
  default: boolean;
  types: string[];
  date?: boolean;
  relation?: {kind: string; type?: string; incoming?: boolean};
  unless?: {field: string; value: string};
};
type Cell = {values: string[]; state?: "Absent" | "Unavailable" | "Inapplicable"; links?: boolean};

const pinned = new Set(["id", "title"]);
const commonFacets = ["type", "status", "milestone", "outcome", "Tags"];
const facetLabels: Record<string, string> = {
  type: "Type", status: "Status", milestone: "Milestone", outcome: "Outcome",
  executed_at: "Execution date", product_version: "Version",
};

export function catalogue(parent: HTMLElement, rows: CatalogueRow[], artifacts: Map<string, JsonObject>,
    edges: Edge[], incomplete: boolean, diagnosticsComplete: boolean, pageSize: number,
    artifactUrl: (id: string) => string) {
  const specification = parent.closest("main")?.dataset.catalogueColumns;
  if (!specification || !Number.isSafeInteger(pageSize) || pageSize < 1) throw new TypeError("Invalid catalogue view");
  const columns = JSON.parse(specification) as Column[];
  const byKey = new Map(columns.map(column => [column.key, column]));
  const sortKeys = new Set(byKey.keys());
  const defaultColumns = columns.filter(column => column.default).map(column => column.key);
  // Column selection is a presentation preference per catalogue (RSP-REQ-355); ID and title stay pinned.
  const preference = "catalogue:" + (document.documentElement.dataset.artifactType || "all");
  const optionalColumns = columns.filter(column => !pinned.has(column.key)).map(column => column.key);
  const stored = storedColumns(preference, optionalColumns);
  let visible = stored ? new Set([...pinned, ...stored]) : new Set(defaultColumns);
  const knownIds = new Set(rows.map(row => row.id));
  const indexedRows = indexRows(rows);
  const incoming = new Map<string, Edge[]>();
  for (const edge of edges) {
    const list = incoming.get(edge.target) ?? [];
    list.push(edge);
    incoming.set(edge.target, list);
  }
  const choices = new Map<string, Set<string>>([["status", new Set(lifecycleStatuses)]]);
  if (byKey.has("direct_coverage")) {
    choices.set("Coverage", new Set(["Covered", "Uncovered", "No links", "Ineligible only"]));
  }
  for (const row of rows) {
    for (const [facet, values] of Object.entries(row.facets)) {
      const options = choices.get(facet) ?? new Set<string>();
      for (const value of values) if (value) options.add(value);
      choices.set(facet, options);
    }
  }
  const facetOrder = [...choices.keys()].sort((a, b) => {
    const first = commonFacets.indexOf(a), second = commonFacets.indexOf(b);
    return (first < 0 ? commonFacets.length : first) - (second < 0 ? commonFacets.length : second) || order(a, b);
  });
  const facets = new Map(facetOrder.map(key => [key, [...choices.get(key)!].sort(order)]));
  let {state, invalid} = readCatalogueState(new URL(location.href), sortKeys, facets);
  let pending: number | undefined;

  function cell(row: CatalogueRow, column: Column): Cell {
    const record = row.record;
    if ((column.types.length && !column.types.some(type => type === record.type)) ||
        (column.unless && record[column.unless.field] === column.unless.value)) {
      return {values: [], state: "Inapplicable"};
    }
    const relation = column.relation;
    if (relation) {
      // Outgoing edges belong to the authoritative record even if adjacency loading was bounded.
      const candidates = relation.incoming ? (incoming.get(row.id) ?? []).map(edge => [edge.source, edge.type]) :
        (Array.isArray(record.relationships) ? record.relationships : []).map(value => {
          const edge = value as JsonObject;
          return [edge.target, edge.type];
        });
      let unavailable = Boolean(relation.incoming && incomplete);
      const identities = new Set<string>();
      for (const [id, kind] of candidates) {
        if (typeof id !== "string" || kind !== relation.kind) continue;
        const target = artifacts.get(id);
        if (!target) unavailable = true;
        else if (!relation.type || relation.type === target.type) identities.add(id);
      }
      const values = [...identities].sort(order);
      if (unavailable) return {values, links: true, state: "Unavailable"};
      return values.length ? {values, links: true} : {values: [], state: "Absent"};
    }
    const value = record[column.key];
    const values = value instanceof JsonNumber ? [value.token] : typeof value === "string" ? [value] :
      Array.isArray(value) ? value.filter((item): item is string => typeof item === "string") : [];
    return values.length ? {values} : {values: [], state: "Absent"};
  }

  const section = element("section");
  section.className = "catalogue-interactive";
  section.tabIndex = -1;
  section.setAttribute("aria-label", "Find artifacts");
  const form = element("form");
  form.className = "catalogue-toolbar";
  const query = element("input");
  query.type = "search";
  query.maxLength = 4096;
  query.placeholder = "ID, title or keyword";
  const filters = element("details");
  const filterToggle = withIcon(element("summary", "Filters"), "list-filter");
  const activeFilters = element("span");
  activeFilters.hidden = true;
  filterToggle.append(activeFilters);
  const columnToggle = withIcon(element("summary", "Columns"), "columns-3");
  const fieldset = element("fieldset");
  fieldset.className = "catalogue-filters";
  fieldset.append(element("legend", "Combine filters"));
  filters.append(filterToggle, fieldset);
  const chips = element("div");
  chips.className = "filter-chips";
  chips.setAttribute("role", "group");
  chips.setAttribute("aria-label", "Selected filters");
  const columnMenu = element("details");
  const columnControls = element("div");
  columnControls.className = "catalogue-columns";
  columnMenu.append(columnToggle, columnControls);
  const columnInputs = new Map<string, HTMLInputElement>();
  for (const column of columns) {
    if (pinned.has(column.key)) continue;
    const input = element("input");
    input.type = "checkbox";
    input.checked = visible.has(column.key);
    columnInputs.set(column.key, input);
    const label = element("label");
    label.append(input, column.label);
    columnControls.append(label);
    input.addEventListener("change", () => {
      if (input.checked) visible.add(column.key);
      else visible.delete(column.key);
      storeColumns(preference, optionalColumns, visible);
      rebuildHeader();
      draw();
    });
  }
  const reset = action("Reset", "rotate-ccw");
  form.append(labeled(query, "Search"), filters, columnMenu, reset);

  function restoreControls() {
    query.value = state.query;
    fieldset.replaceChildren(element("legend", "Combine filters"));
    for (const [facet, options] of facets) {
      const active = state.facets.get(facet) ?? [];
      if (!options.length && !active.length) continue;
      const select = element("select");
      select.multiple = true;
      select.size = Math.min(4, Math.max(2, options.length));
      for (const value of new Set([...options, ...active])) {
        const option = element("option", options.includes(value) ? value : value + " (unavailable)");
        option.value = value;
        option.selected = active.includes(value);
        select.append(option);
      }
      select.addEventListener("change", () => {
        const selected = Array.from(select.selectedOptions, option => option.value);
        if (selected.length) state.facets.set(facet, selected);
        else state.facets.delete(facet);
        state.page = 1;
        apply();
      });
      fieldset.append(labeled(select, facetLabel(facet)));
    }
  }

  const results = status();
  results.className = "catalogue-count";
  // Shown only in print, where the toolbar is omitted: the current search text (M3.7 D03).
  const printScope = element("p");
  printScope.className = "print-scope";
  const warnings = element("p");
  warnings.className = "catalogue-scope";
  const {scroll, headers, body} = compactTable(
    parent.closest("main")?.querySelector("h1")?.textContent ?? "Artifacts");
  scroll.setAttribute("aria-label", "Artifact table");

  function rebuildHeader() {
    headers.replaceChildren();
    for (const column of columns) {
      if (!visible.has(column.key)) continue;
      const th = element("th");
      th.scope = "col";
      th.dataset.column = column.key;
      const button = action(column.label, "arrow-up-down");
      button.addEventListener("click", () => {
        const sort = state.sort;
        state.sort = sort?.key !== column.key ? {key: column.key, direction: "asc"} :
          sort.direction === "asc" ? {key: column.key, direction: "desc"} : null;
        state.page = 1;
        apply();
      });
      th.append(button);
      headers.append(th);
    }
  }

  const {pagination, update: updatePagination} = compactPagination("Catalogue", step => {
    state.page += step;
    apply();
  });

  function draw() {
    const matching = matchRows(indexedRows, state.query, state.facets, state.ids);
    const sort = state.sort;
    if (!sort) matching.sort(relevance);
    else {
      const column = byKey.get(sort.key)!;
      const keys = new Map(matching.map(match => [match.row.id, cell(match.row, column).values.join(" · ")]));
      matching.sort((a, b) => {
        const left = keys.get(a.row.id)!, right = keys.get(b.row.id)!;
        const dateOrder = column.date ? Date.parse(left) - Date.parse(right) : NaN;
        const comparison = column.key === "eligible_tests" && left && right ? Number(left) - Number(right) :
          Number.isFinite(dateOrder) ? dateOrder : order(left, right);
        return Number(!left) - Number(!right) ||
          (sort.direction === "asc" ? comparison : -comparison) || order(a.row.id, b.row.id);
      });
    }
    for (const th of Array.from(headers.querySelectorAll("th"))) {
      const direction = sort && sort.key === th.dataset.column ? sort.direction : null;
      if (direction) th.setAttribute("aria-sort", direction === "asc" ? "ascending" : "descending");
      else th.removeAttribute("aria-sort");
      const use = th.querySelector("use");
      if (use) {
        const sprite = use.getAttribute("href")?.split("#")[0];
        use.setAttribute("href", sprite + "#" + (direction === "asc" ? "arrow-up" :
          direction === "desc" ? "arrow-down" : "arrow-up-down"));
      }
    }

    const pages = Math.max(1, Math.ceil(matching.length / pageSize));
    if (state.page > pages) {
      invalid.add("page");
      state.page = pages;
    }
    const first = (state.page - 1) * pageSize;
    const onPage = matching.slice(first, first + pageSize);
    body.replaceChildren();
    for (const {row} of onPage) {
      const tr = element("tr");
      tr.dataset.artifactId = row.id;
      // The row tint repeats the lifecycle status; the Status column keeps its text.
      const lifecycle = row.record.status;
      if (typeof lifecycle === "string" && lifecycleStatuses.includes(lifecycle)) {
        tr.dataset.lifecycle = lifecycle;
        tr.classList.add(`lifecycle-${lifecycle}`);
      }
      for (const column of columns) {
        if (!visible.has(column.key)) continue;
        const td = element("td");
        td.dataset.column = column.key;
        const content = cell(row, column);
        if (column.key === "id" || content.links) td.classList.add("artifact-identity");
        if (column.key === "id") td.append(diagnosticIndicator(row.diagnostics, diagnosticsComplete && !incomplete), " ");
        for (const [index, value] of content.values.entries()) {
          if (index) td.append(", ");
          if (pinned.has(column.key)) td.append(link(value, row.url));
          else if (content.links) td.append(link(value, artifactUrl(value)));
          else td.append(value);
        }
        if (content.state) {
          if (content.values.length) td.append(" · ");
          const marker = element("span", content.state);
          marker.className = "catalogue-missing";
          td.append(marker);
        }
        tr.append(td);
      }
      body.append(tr);
    }
    if (!onPage.length) {
      const row = element("tr"), empty = element("td", "No matching artifacts.");
      empty.colSpan = visible.size;
      row.append(empty);
      body.append(row);
    }
    const sortMessage = sort ? " · " + byKey.get(sort.key)!.label + (sort.direction === "asc" ? " ↑" : " ↓") : "";
    results.textContent = `${matching.length} matches · ${rows.length} available${incomplete ? " in the partial view" : ""}${sortMessage}${pages === 1 ? " · Page 1 of 1" : ""}`;
    updatePagination(state.page, pages);
    selectionChips(chips, state.facets, facetLabel, (name, value) => Boolean(facets.get(name)?.includes(value)), (name, value) => {
      const rest = (state.facets.get(name) ?? []).filter(item => item !== value);
      if (rest.length) state.facets.set(name, rest);
      else state.facets.delete(name);
      state.page = 1;
      restoreControls();
      apply();
    }, filterToggle);
    printScope.textContent = state.query ? `Search: ${state.query}` : "";
    activeFilters.textContent = state.facets.size ? String(state.facets.size) : "";
    activeFilters.hidden = state.facets.size === 0;
    filterToggle.setAttribute("aria-label", state.facets.size ? `Filters (${state.facets.size} active)` : "Filters");
    warnings.replaceChildren();
    if (invalid.size) warnings.append("Some URL selections could not be applied exactly. ");
    if ((state.ids && [...state.ids].some(id => !knownIds.has(id))) ||
        [...state.facets].some(([name, values]) => values.some(value => !facets.get(name)?.includes(value)))) {
      warnings.append("Some selected values are unavailable in this catalogue. ");
    }
    if (!diagnosticsComplete && [...state.facets.keys()].some(name => name.startsWith("Diagnostic "))) {
      warnings.append("Diagnostic filters use the available selected diagnostics. The diagnostic population is incomplete. ");
    }
    if (incomplete) {
      warnings.append("The catalogue reached its loading limit. Counts and matches cover the available records only.");
    }
    warnings.hidden = !warnings.childNodes.length;
  }

  function writeUrl() {
    const url = catalogueUrl(new URL(location.href), state);
    if (url.href !== location.href) history.pushState(null, "", url);
  }

  function apply() {
    window.clearTimeout(pending);
    invalid.clear();
    draw();
    writeUrl();
  }

  query.addEventListener("input", () => {
    state.query = query.value.slice(0, 4096);
    state.page = 1;
    invalid.clear();
    draw();
    window.clearTimeout(pending);
    pending = window.setTimeout(writeUrl, 300);
  });
  form.addEventListener("submit", event => { event.preventDefault(); apply(); });
  reset.addEventListener("click", () => {
    state = emptyCatalogueState();
    visible = new Set(defaultColumns);
    forgetColumns(preference);
    for (const [key, input] of columnInputs) input.checked = visible.has(key);
    restoreControls();
    rebuildHeader();
    apply();
  });
  // A page restored from the back/forward cache shows the selection current at that time; reread it
  // so a change made on another page applies (M3.6 F-01). URL state and filters are untouched.
  window.addEventListener("pageshow", event => {
    if (!event.persisted) return;
    const current = storedColumns(preference, optionalColumns);
    visible = current ? new Set([...pinned, ...current]) : new Set(defaultColumns);
    for (const [key, input] of columnInputs) input.checked = visible.has(key);
    rebuildHeader();
    draw();
  });
  restoreControls();
  rebuildHeader();
  const summary = element("div");
  summary.className = "catalogue-summary";
  summary.append(results, pagination);
  section.append(form, chips, printScope, warnings, summary, scroll);
  draw();
  parent.replaceChildren(section);
  window.addEventListener("popstate", () => {
    window.clearTimeout(pending);
    ({state, invalid} = readCatalogueState(new URL(location.href), sortKeys, facets));
    restoreControls();
    draw();
  });
}
