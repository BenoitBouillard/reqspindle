/** Global search results page: artifacts and engineering documents (RSP-REQ-352). */

import { element, labeled, link, status, withIcon, action } from "./controls.ts";
import { indexRows, matchRows, order } from "./search.ts";

export type ResultKind = "artifact" | "document";
export type GlobalRow = {
  id: string; kind: ResultKind; title: string; source: string; url: string;
  fields: string[]; facets: Record<string, string[]>;
};
const TYPES = [["all", "All"], ["artifacts", "Artifacts"], ["documents", "Documents"]] as const;
type Filter = typeof TYPES[number][0];

function filterOf(value: string | null): Filter {
  return TYPES.some(([key]) => key === value) ? value as Filter : "all";
}

/** Same matching and weighting as the artifact catalogue; ties: identifier/path, artifacts first, source. */
export function searchRows(rows: readonly GlobalRow[], query: string, filter: Filter) {
  const wanted = rows.filter(row => filter === "all" || (filter === "artifacts") === (row.kind === "artifact"));
  return matchRows(indexRows(wanted), query, []).sort((a, b) =>
    Number(b.exact) - Number(a.exact) || b.rank - a.rank || order(a.row.id, b.row.id) ||
    Number(a.row.kind === "document") - Number(b.row.kind === "document") || order(a.row.source, b.row.source)
  ).map(match => match.row);
}

export function globalSearch(parent: HTMLElement, rows: readonly GlobalRow[], page: URL, catalogue: URL,
                             incomplete: boolean) {
  const form = element("form");
  form.setAttribute("role", "search");
  form.setAttribute("aria-label", "Global search");
  const input = element("input");
  input.type = "search";
  input.maxLength = 4096;
  input.autocomplete = "off";
  input.value = page.searchParams.get("q") ?? "";
  const group = element("fieldset");
  group.append(element("legend", "Result type"));
  const radios = TYPES.map(([key, label]) => {
    const radio = element("input");
    radio.type = "radio";
    radio.name = "type";
    radio.value = key;
    const wrapper = element("label");
    wrapper.append(radio, " " + label);
    group.append(wrapper);
    return radio;
  });
  const initial = filterOf(page.searchParams.get("type"));
  for (const radio of radios) radio.checked = radio.value === initial;
  const reset = action("Reset", "rotate-ccw");
  const submit = element("button", "Search");
  submit.type = "submit";
  form.append(labeled(input, "Search query"), group, submit, reset);
  const summary = status();
  const refine = link("Open in artifact catalogue", "");
  withIcon(refine, "list-filter");
  const results = element("ol");
  results.className = "records search-results";
  parent.replaceChildren(form, summary, refine, results);

  function selected(): Filter {
    return filterOf(radios.find(radio => radio.checked)?.value ?? "all");
  }
  function show(record: boolean) {
    const query = input.value, filter = selected();
    const address = new URL(page.href);
    address.search = "";
    if (query) address.searchParams.set("q", query);
    if (filter !== "all") address.searchParams.set("type", filter);
    if (record) history.replaceState(null, "", address.href);
    const target = new URL(catalogue.href);
    if (query) target.searchParams.set("q", query);
    refine.href = target.href;
    const found = query.trim() ? searchRows(rows, query, filter) : [];
    summary.textContent = !query.trim() ? "Enter a search query." :
      `${found.length} result${found.length === 1 ? "" : "s"}` + (incomplete ? " (portal data incomplete)." : ".");
    results.replaceChildren(...found.map(row => {
      const item = element("li");
      const heading = element("h3");
      heading.append(withIcon(link(row.title || row.id, row.url), row.kind === "document" ? "file-text" : "library-big"));
      const meta = element("p", `${row.kind === "document" ? "Document" : "Artifact"} · ${row.id} · Source ${row.source}`);
      item.append(heading, meta);
      return item;
    }));
  }
  form.addEventListener("submit", event => { event.preventDefault(); show(true); });
  for (const radio of radios) radio.addEventListener("change", () => show(true));
  reset.addEventListener("click", () => {
    input.value = "";
    for (const radio of radios) radio.checked = radio.value === "all";
    show(true);
    input.focus();
  });
  show(false);
}
