import { catalogueUrl, emptyCatalogueState, readCatalogueState } from "./catalogue-state.ts";
import { action, disclosure, element, labeled, link, status, withIcon, selectionChips } from "./controls.ts";
import { indexRows, matchRows, order, relevance } from "./search.ts";
import { compactPagination, compactTable } from "./table.ts";
import { forgetColumns, storeColumns, storedColumns } from "./preferences.ts";

export type HealthRow = {
  id: string;
  anchor: string;
  title: string;
  fields: string[];
  facets: Record<string, string[]>;
  details: () => HTMLElement;
  cells: Record<string, () => Node | string>;
  values?: Record<string, string | number>;
};

export function healthTable(parent: HTMLElement, label: string, rows: HealthRow[], pageSize: number,
    columns: readonly string[], optional: readonly string[], facets: Map<string, string[]>,
    context: HTMLElement, exportRows?: (ids: ReadonlySet<string>) => void) {
  const selected = new Set<string>(), indexed = indexRows(rows);
  const sortKeys = new Set([...facets.keys(), ...columns, ...optional]);
  const groups = exportRows ? [...facets.keys()] : [];
  const section = element("section");
  section.className = "catalogue-interactive health-explorer";
  section.setAttribute("aria-label", label);
  const form = element("form");
  form.className = "catalogue-toolbar";
  const query = element("input");
  query.type = "search";
  query.maxLength = 4096;
  const filters = element("details"), fieldset = element("fieldset");
  const printScope = element("p");
  printScope.className = "print-scope";
  const chips = element("div");
  chips.className = "filter-chips";
  chips.setAttribute("role", "group");
  chips.setAttribute("aria-label", "Selected filters");
  fieldset.className = "catalogue-filters";
  const filterToggle = withIcon(element("summary", "Filters"), "list-filter");
  filters.append(filterToggle, fieldset);
  const sort = element("select"), grouping = element("select");
  function option(select: HTMLSelectElement, value: string, title: string) {
    select.add(new Option(title, value));
  }
  option(sort, "", "Relevance");
  for (const key of sortKeys) {
    option(sort, key + ":ascending", key + " ascending");
    option(sort, key + ":descending", key + " descending");
  }
  option(grouping, "", "No grouping");
  for (const key of groups) option(grouping, key, key);
  const reset = action("Reset", "rotate-ccw");
  form.append(labeled(query, "Search"), filters, labeled(sort, "Sort by"));
  if (groups.length) form.append(labeled(grouping, "Group by"));
  // Optional column selection is a presentation preference per table (RSP-REQ-355).
  const preference = "health:" + label;
  const visible = new Set<string>(optional.length ? storedColumns(preference, optional) ?? [] : []);
  const columnInputs: HTMLInputElement[] = [];
  if (optional.length) {
    const menu = element("details"), controls = element("div");
    controls.className = "catalogue-columns";
    menu.append(withIcon(element("summary", "Columns"), "columns-3"), controls);
    for (const name of optional) {
      const field = element("input"), caption = element("label");
      field.type = "checkbox";
      field.checked = visible.has(name);
      columnInputs.push(field);
      caption.append(field, name);
      controls.append(caption);
      field.addEventListener("change", () => {
        if (field.checked) visible.add(name);
        else visible.delete(name);
        storeColumns(preference, optional, visible);
        draw();
      });
    }
    form.append(menu);
  }
  const download = action("Export selected diagnostics", "download");
  if (exportRows) {
    download.disabled = true;
    download.addEventListener("click", () => exportRows(selected));
    form.append(download);
  }
  form.append(reset);
  const notice = element("p"), results = status(), summary = element("div");
  notice.className = "catalogue-scope";
  results.className = "catalogue-count";
  summary.className = "catalogue-summary";
  const {scroll, headers, body} = compactTable(label);
  const {pagination, update} = compactPagination(label, step => {
    state.page += step;
    apply();
  });
  summary.append(results, pagination);

  let state = emptyCatalogueState(), invalid = new Set<string>(), group = "";
  let anchor = "", missingAnchor = false;
  const opened = new Set<string>();
  function restore() {
    const url = new URL(location.href);
    ({state, invalid} = readCatalogueState(url, sortKeys, facets));
    url.searchParams.forEach((_value, key) => {
      if (!key.startsWith("f.") && !["q", "sort", "dir", "page", "group"].includes(key)) invalid.add(key);
    });
    state.ids = undefined;
    const values = url.searchParams.getAll("group");
    group = values.length === 1 && groups.includes(values[0]!) ? values[0]! : "";
    if (values.length && !group) invalid.add("group");
    anchor = url.hash.slice(1);
    missingAnchor = !!anchor && !rows.some(row => row.anchor === anchor);
    if (anchor && !missingAnchor) opened.add(anchor);
    query.value = state.query;
    grouping.value = group;
    restoreFilters();
  }

  function restoreFilters() {
    fieldset.replaceChildren(element("legend", "Combine filters"));
    for (const [name, options] of facets) {
      const active = state.facets.get(name) ?? [];
      if (!options.length && !active.length) continue;
      const field = element("select");
      field.multiple = true;
      field.size = Math.min(4, Math.max(2, options.length));
      for (const value of new Set([...options, ...active])) {
        option(field, value, options.includes(value) ? value : value + " (unavailable)");
        field.options[field.options.length - 1]!.selected = active.includes(value);
      }
      field.addEventListener("change", () => {
        const values = Array.from(field.selectedOptions, item => item.value);
        if (values.length) state.facets.set(name, values);
        else state.facets.delete(name);
        state.page = 1;
        apply();
      });
      fieldset.append(labeled(field, name));
    }
  }

  function value(row: HealthRow, key: string) {
    return row.values?.[key] ?? row.facets[key]?.[0] ?? "";
  }

  function compare(a: HealthRow, b: HealthRow, key: string, descending = false) {
    const left = value(a, key), right = value(b, key);
    return Number(left === "") - Number(right === "") ||
      (descending ? -1 : 1) * (typeof left === "number" && typeof right === "number" ?
        left - right : order(String(left), String(right)));
  }

  function draw() {
    const columnsShown = [...columns, ...optional.filter(key => visible.has(key))];
    const matches = matchRows(indexed, state.query, state.facets);
    const sorting = state.sort;
    sort.value = sorting ? sorting.key + (sorting.direction === "asc" ? ":ascending" : ":descending") : "";
    matches.sort((a, b) => (group ? compare(a.row, b.row, group) : 0) ||
      (sorting ? compare(a.row, b.row, sorting.key, sorting.direction === "desc") || order(a.row.id, b.row.id) :
        relevance(a, b)));
    const pages = Math.max(1, Math.ceil(matches.length / pageSize));
    const hit = anchor ? matches.findIndex(({row}) => row.anchor === anchor) : -1;
    const outsidePage = state.page > pages;
    state.page = hit >= 0 ? Math.floor(hit / pageSize) + 1 : Math.min(state.page, pages);
    const focused = document.activeElement instanceof HTMLElement ? document.activeElement.dataset.healthFocus : undefined;
    headers.replaceChildren();
    if (exportRows) {
      const select = element("th", "Select");
      select.scope = "col";
      headers.append(select);
    }
    for (const key of columnsShown) {
      const th = element("th"), button = action(key, "arrow-up-down");
      th.scope = "col";
      if (sorting?.key === key) th.setAttribute("aria-sort", sorting.direction === "asc" ? "ascending" : "descending");
      button.dataset.healthFocus = "sort-" + key;
      button.addEventListener("click", () => {
        state.sort = sorting?.key !== key ? {key, direction: "asc"} :
          sorting.direction === "asc" ? {key, direction: "desc"} : null;
        state.page = 1;
        apply();
      });
      th.append(button);
      headers.append(th);
    }
    const detailHeader = element("th", "Details");
    detailHeader.scope = "col";
    headers.append(detailHeader);
    body.replaceChildren();
    const counts = new Map<string, number>();
    if (group) for (const {row} of matches) {
      const key = row.facets[group]?.[0] || "";
      counts.set(key, (counts.get(key) ?? 0) + 1);
    }
    let previous: string | undefined;
    for (const {row} of matches.slice((state.page - 1) * pageSize, state.page * pageSize)) {
      if (group) {
        const key = row.facets[group]?.[0] || "";
        if (previous !== key) {
          const heading = element("th", `${key || "Unavailable"} (${counts.get(key)})`);
          heading.className = "health-group";
          heading.colSpan = headers.cells.length;
          body.insertRow().append(heading);
          previous = key;
        }
      }
      const item = body.insertRow();
      item.dataset.record = row.anchor;
      if (!document.getElementById(row.anchor)) item.id = row.anchor;
      if (exportRows) {
        const checkbox = element("input");
        checkbox.type = "checkbox";
        checkbox.setAttribute("aria-label", "Select");
        checkbox.checked = selected.has(row.id);
        checkbox.addEventListener("change", () => {
          if (checkbox.checked) selected.add(row.id);
          else selected.delete(row.id);
          download.disabled = !selected.size;
          download.title = `${selected.size} selected across pages and filters`;
        });
        item.insertCell().append(checkbox);
      }
      for (const key of columnsShown) {
        const cell = item.insertCell();
        cell.dataset.column = key;
        cell.append(row.cells[key]?.() ?? "Unavailable");
      }
      const detailRow = body.insertRow(), detailCell = detailRow.insertCell();
      detailRow.className = "health-detail-row";
      detailCell.colSpan = headers.cells.length;
      const toggle = action("Details", "chevron-right"), detail = element("div");
      toggle.setAttribute("aria-label", "Details for " + row.title);
      detail.id = "context-" + row.anchor;
      toggle.setAttribute("aria-controls", detail.id);
      function show() {
        const open = opened.has(row.anchor);
        detailRow.hidden = !open;
        toggle.setAttribute("aria-expanded", String(open));
        if (open && !detail.hasChildNodes()) detail.append(row.details());
      }
      toggle.addEventListener("click", () => {
        if (opened.has(row.anchor)) opened.delete(row.anchor);
        else opened.add(row.anchor);
        show();
      });
      detailCell.append(detail);
      item.insertCell().append(toggle);
      show();
    }
    if (!matches.length) {
      const empty = body.insertRow().insertCell();
      empty.colSpan = headers.cells.length;
      empty.textContent = "No matching records.";
    }
    results.textContent = `${matches.length} matches · ${rows.length} available · Page ${state.page} of ${pages}`;
    update(state.page, pages);
    filterToggle.setAttribute("aria-label", state.facets.size ? `Filters (${state.facets.size} active)` : "Filters");
    printScope.textContent = state.query ? `Search: ${state.query}` : "";
    selectionChips(chips, state.facets, name => name, (name, item) => Boolean(facets.get(name)?.includes(item)), (name, item) => {
      const rest = (state.facets.get(name) ?? []).filter(value => value !== item);
      if (rest.length) state.facets.set(name, rest);
      else state.facets.delete(name);
      state.page = 1;
      restoreFilters();
      apply();
    }, filterToggle);
    notice.textContent = [
      invalid.size || outsidePage ? "Some URL criteria could not be applied exactly." : "",
      missingAnchor || (anchor && hit < 0) ? "The linked record is unavailable in this selection." : "",
      [...state.facets].some(([name, values]) => values.some(value => !facets.get(name)?.includes(value))) ?
        "Some filter values have no available records." : "",
    ].filter(Boolean).join(" ");
    notice.hidden = !notice.textContent;
    if (focused) Array.from(headers.querySelectorAll("button")).find(button => button.dataset.healthFocus === focused)?.focus();
  }

  function apply(replace = false) {
    invalid.clear();
    anchor = "";
    missingAnchor = false;
    draw();
    const url = catalogueUrl(new URL(location.href), state);
    if (group) url.searchParams.set("group", group);
    if (url.href !== location.href) {
      if (replace) history.replaceState(null, "", url);
      else history.pushState(null, "", url);
    }
  }
  query.addEventListener("input", () => { state.query = query.value; state.page = 1; apply(true); });
  form.addEventListener("submit", event => { event.preventDefault(); apply(); });
  sort.addEventListener("change", () => {
    const key = sort.value.slice(0, sort.value.lastIndexOf(":"));
    state.sort = key ? {key, direction: sort.value.endsWith(":descending") ? "desc" : "asc"} : null;
    state.page = 1;
    apply();
  });
  grouping.addEventListener("change", () => { group = grouping.value; state.page = 1; apply(); });
  reset.addEventListener("click", () => {
    state = emptyCatalogueState();
    group = grouping.value = query.value = "";
    visible.clear();
    opened.clear();
    selected.clear();
    download.disabled = true;
    for (const field of columnInputs) field.checked = false;
    if (optional.length) forgetColumns(preference);
    restoreFilters();
    apply();
  });
  // Back/forward cache restoration: reread the stored column selection (M3.6 F-01).
  window.addEventListener("pageshow", event => {
    if (!event.persisted || !optional.length) return;
    visible.clear();
    for (const name of storedColumns(preference, optional) ?? []) visible.add(name);
    columnInputs.forEach((field, index) => { field.checked = visible.has(optional[index] ?? ""); });
    draw();
  });
  section.append(context, form, chips, printScope, notice, summary, scroll);
  parent.replaceChildren(section);
  restore();
  draw();
  function revealAnchor() {
    if (!anchor || missingAnchor) return;
    const hit = Array.from(body.rows).find(row => row.dataset.record === anchor);
    hit?.querySelector("button")?.focus();
    hit?.scrollIntoView({block: "nearest"});
  }
  revealAnchor();
  window.addEventListener("popstate", () => { restore(); draw(); revealAnchor(); });
}

export function counter(label: string, value: string, icon: string, href: string) {
  const content = withIcon(link(label, href), icon);
  content.append(element("strong", value));
  const item = element("li");
  item.append(content);
  return item;
}

export function exactDetails(value: string) {
  const details = element("details");
  details.append(disclosure("Exact record"), element("pre", value));
  return details;
}
