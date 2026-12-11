/** Optional read-only interaction for verified, same-generation portal data. */

import { sha256 } from "@noble/hashes/sha2.js";
import { bytesToHex } from "@noble/hashes/utils.js";
import { openPortalData } from "./bootstrap.ts";
import type { ShardReference } from "./bootstrap.ts";
import { canonicalJson, JsonNumber } from "./canonical.ts";
import type { JsonObject, JsonValue } from "./canonical.ts";
import { action, copyText, disclosure, element, labeled, link, status, withIcon } from "./controls.ts";
import { indexRows, matchRows, order, relevance } from "./search.ts";
import { catalogue } from "./catalogue.ts";
import { graphView } from "./explorer.ts";

const encoder = new TextEncoder();
const decoder = new TextDecoder();
const LIMIT = 64 * 1024 * 1024;
const page = new URL(location.href);
const root = document.documentElement.dataset;
const panel = document.querySelector<HTMLElement>("#interactive");
type View = { id: string; scope?: JsonValue; title: string; sortTitle?: string; subtitle?: string; icon?: string; record: JsonObject; fields: string[]; facets: Record<string, string[]>; url?: string; related?: [string, string][] };
type Data = Awaited<ReturnType<typeof openPortalData>>;
const severityIcons = new Map([
  ["error", "circle-x"], ["warning", "triangle-exclamation-point"], ["info", "info"],
]);

function object(value: JsonValue | undefined): JsonObject {
  if (!value || typeof value !== "object" || Array.isArray(value) || value instanceof JsonNumber) {
    throw new TypeError("Expected a portal record");
  }
  return value as JsonObject;
}
function list(value: JsonValue | undefined): readonly JsonValue[] { return Array.isArray(value) ? value : []; }
function text(value: JsonValue | undefined): string { return typeof value === "string" ? value : ""; }
function exact(value: JsonValue): string { return decoder.decode(canonicalJson(value)); }
function strings(value: JsonValue | undefined): string[] {
  if (typeof value === "string") return [value];
  if (!value || typeof value !== "object" || value instanceof JsonNumber) return [];
  return Object.values(value).flatMap(strings);
}
function save(value: JsonValue) {
  const blob = new Blob([exact(value)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const anchor = link("Download", url);
  anchor.download = "reqspindle-diagnostics.json";
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function records(view: string, rows: View[], parent: HTMLElement, diagnostics: JsonValue | undefined,
                 incomplete: boolean) {
  const batchSize = 50;
  const region = element("section");
  region.className = "record-explorer";
  region.append(element("h2", {diagnostics: "Find diagnostics", rules: "Find rules and policies", waivers: "Find waivers"}[view] ?? "Search"));
  const query = element("input"); query.type = "search"; query.maxLength = 4096;
  const sort = element("select");
  for (const [value, name] of [["relevance", "Relevance"], ["id", "Identifier"], ["title", "Title"]]) {
    const option = element("option", name); option.value = value ?? ""; sort.append(option);
  }
  const form = element("form");
  form.append(labeled(query, "Search"));
  form.append(labeled(sort, "Sort by"));
  const facetNames = new Set(rows.flatMap(row => Object.keys(row.facets)));
  const facets = [...facetNames].sort(order);
  const group = element("select");
  if (diagnostics !== undefined) {
    group.append(element("option", "No grouping"));
    group.options[0]!.value = "";
    for (const facet of facets) {
      const groupOption = element("option", facet); groupOption.value = facet; group.append(groupOption);
      for (const direction of ["ascending", "descending"]) {
        const option = element("option", facet + " " + direction);
        option.value = facet + ":" + direction;
        sort.append(option);
      }
    }
    form.append(labeled(group, "Group by"));
  }
  const controls = new Map<string, HTMLSelectElement>();
  for (const facet of facets) {
    const values = [...new Set(rows.flatMap(row => row.facets[facet] ?? []))].filter(Boolean).sort(order);
    if (!values.length) continue;
    const select = element("select"); select.multiple = true; select.size = Math.min(3, values.length);
    for (const value of values) {
      const option = element("option", value);
      option.value = value;
      select.append(option);
    }
    controls.set(facet, select);
    form.append(labeled(select, facet));
  }
  if (diagnostics !== undefined) {
    const download = action("Export selected diagnostics", "download");
    download.addEventListener("click", () => save({
      diagnostics: rows.filter(row => checked.has(row.id)).map(row => row.record),
      scope: {population: "selected_released_diagnostics", records: rows.filter(row => checked.has(row.id))
        .map(row => row.scope ?? null)}, completeness: diagnostics,
    }));
    form.append(download);
  }
  const reset = action("Reset", "rotate-ccw");
  form.append(reset);
  const announcement = status(), output = element("ol"), more = action("Show more", "plus");
  output.className = "search-results";
  const checked = new Set<string>();
  let count = batchSize;
  const indexed = indexRows(rows);

  function draw() {
    const selected = [...controls].map(([key, control]) =>
      [key, Array.from(control.selectedOptions, row => row.value)] as const);
    const matches = matchRows(indexed, query.value, selected);
    const [dimension, direction] = sort.value.split(":");
    const facetValue = (row: View, facet: string) => row.facets[facet]?.[0] || "";
    const byFacet = (a: View, b: View, facet: string, descending = false) => {
      const left = facetValue(a, facet), right = facetValue(b, facet);
      return Number(!left) - Number(!right) || (descending ? -1 : 1) * order(left, right);
    };
    matches.sort((a, b) => (group.value ? byFacet(a.row, b.row, group.value) : 0) ||
      (dimension && direction ? byFacet(a.row, b.row, dimension, direction === "descending") || order(a.row.id, b.row.id)
      : sort.value === "title" ? order(a.row.sortTitle ?? a.row.title, b.row.sortTitle ?? b.row.title) || order(a.row.id, b.row.id)
      : sort.value === "id" ? order(a.row.id, b.row.id)
      : relevance(a, b)));
    output.replaceChildren();
    let previous: string | undefined;
    let activeList = output;
    const counts = new Map<string, number>();
    if (group.value) for (const {row} of matches) {
      const key = facetValue(row, group.value);
      counts.set(key, (counts.get(key) ?? 0) + 1);
    }
    for (const {row} of matches.slice(0, count)) {
      if (group.value) {
        const key = facetValue(row, group.value);
        if (key !== previous) {
          const label = element("li");
          activeList = element("ol");
          label.append(element("h3", `${key || "Unavailable"} (${counts.get(key)})`), activeList);
          output.append(label);
          previous = key;
        }
      }
      const item = element("li");
      item.append(row.url ? link(row.title, row.url) : element("strong", row.title));
      if (row.subtitle) {
        const subtitle = element("p", row.subtitle);
        subtitle.className = "metadata";
        if (row.icon) withIcon(subtitle, row.icon);
        item.append(subtitle);
      }
      if (row.related?.length) {
        const related = element("p");
        for (const [label, url] of row.related) related.append(link(label, url), " ");
        item.append(related);
      }
      if (diagnostics !== undefined) {
        const checkbox = element("input"); checkbox.type = "checkbox"; checkbox.checked = checked.has(row.id);
        checkbox.addEventListener("change", () => checkbox.checked ? checked.add(row.id) : checked.delete(row.id));
        item.append(labeled(checkbox, "Select"));
      }
      const details = element("details");
      details.append(disclosure("Exact record"), element("pre", exact(row.record)));
      item.append(details);
      activeList.append(item);
    }
    announcement.textContent = `${matches.length} matches${incomplete ? " in the partial interactive view. Use the static pages to browse all available records." : "."}`;
    withIcon(announcement, incomplete ? "triangle-exclamation-point" : "info");
    more.hidden = matches.length <= count;
  }

  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("input", () => { count = batchSize; draw(); });
  reset.addEventListener("click", () => { form.reset(); count = batchSize; draw(); });
  more.addEventListener("click", () => { count += batchSize; draw(); });
  region.append(form, announcement, output, more);
  parent.append(region);
  draw();
}

async function load(data: Data, kinds: ReadonlySet<string>) {
  const documents: JsonObject[] = [], seen = new Set<string>();
  let used = 0, incomplete = false;
  async function visit(refs: readonly ShardReference[]) {
    for (const reference of refs) {
      if (seen.has(reference.path)) throw new TypeError("Duplicate portal descriptor");
      seen.add(reference.path);
      if (!kinds.has(reference.kind) && reference.kind !== "directory" && reference.kind !== "assembly") continue;
      if (used + reference.size > LIMIT) { incomplete = true; continue; }
      used += reference.size;
      const shard = await data.shard(reference);
      if (reference.kind === "directory") { await visit(data.children(shard)); continue; }
      if (reference.kind === "assembly") {
        if (!kinds.has(text(shard.row_kind))) continue;
        const size = shard.row_size instanceof JsonNumber ? Number(shard.row_size.token) : LIMIT + 1;
        if (used + size > LIMIT) { incomplete = true; continue; }
        used += size;
        documents.push(await data.assemble(reference));
      } else documents.push(shard);
    }
  }
  await visit(data.directory);
  return { documents, incomplete };
}

async function main(parent: HTMLElement) {
  const {bootstrap, bootstrapSize, bootstrapSha256, generation, view, graphAsset} = root;
  if (!bootstrap || !bootstrapSize || !bootstrapSha256 || !generation || !view) return;
  const address = new URL(bootstrap, page);
  const artifact = (id: string) => new URL(`artifacts/${bytesToHex(sha256(encoder.encode(id)))}.html`, address).href;
  const data = await openPortalData(page, { path: bootstrap, size: Number(bootstrapSize), sha256: bootstrapSha256, generation });
  if (data.bootstrap.mode === "diagnostic_only" && !["diagnostics", "rules", "waivers"].includes(view)) return;
  const graph = ["graph", "decomposition"].includes(view);
  const kinds = new Set(graph ? ["artifact", "adjacency"] : view === "diagnostics" ? ["diagnostic", "rule", "artifact"] :
    view === "rules" ? ["rule"] : view === "waivers" ? ["waiver", "artifact", "diagnostic", "rule"] :
    ["artifact", "adjacency", "diagnostic"]);
  const { documents, incomplete } = await load(data, kinds);
  const artifacts = documents.filter(row => row.kind === "artifact").flatMap(row => list(row.records).map(item => object(object(item).record)));
  const availableArtifacts = new Map(artifacts.map(row => [text(row.id), row]));
  const availableIds = new Set(availableArtifacts.keys());
  const definitions = documents.find(row => row.kind === "rule");
  const edges = documents.filter(row => row.kind === "adjacency").flatMap(row => list(row.tuples).map(item => {
    const edge = object(item);
    return {source: text(edge.source), type: text(edge.type), target: text(edge.target)};
  }));
  if (graph) {
    const visibleEdges = view === "decomposition" ? edges.filter(edge => edge.type === "derives_from") : edges;
    const nodes = artifacts.map(row => ({
      id: text(row.id), title: text(row.title), type: text(row.type), lifecycle: text(row.status),
    }));
    const renderer: typeof import("./graph-canvas.ts") | null = view === "graph" && graphAsset
      ? await import(new URL(graphAsset, page).href).catch(() => null) : null;
    graphView(parent, { edges: visibleEdges, nodes, page, hierarchy: view === "decomposition",
      artifact, catalogue: new URL("catalogue/index.html", address), incomplete,
      ...(renderer && { renderGraph: renderer.graphCanvas }) });
    return;
  }
  const pageSize = Number(root.pageSize);
  function recordLink(directory: string, anchor: string, ordinal: number) {
    const route = ordinal < pageSize ? "index.html" : `p/${Math.floor(ordinal / pageSize) + 1}.html`;
    return new URL(`${directory}/${route}#${anchor}-${ordinal}`, address).href;
  }
  const ruleLinks = new Map(list(definitions?.catalogue).map((value, i) => [
    text(object(value).code), recordLink("rules", "rule", i),
  ]));
  const diagnosticRows = documents.filter(row => row.kind === "diagnostic").flatMap(row => list(row.records).map(object));
  function diagnosticLink(entry: JsonObject) {
    const i = entry.ordinal instanceof JsonNumber ? Number(entry.ordinal.token) : 0;
    return recordLink("diagnostics", "diagnostic", i);
  }
  let rows: View[];
  if (view === "diagnostics") {
    const categories = new Map(list(definitions?.catalogue).map(value => object(value)).map(row => [text(row.code), text(row.category)]));
    rows = diagnosticRows.map(entry => {
      const diagnostic = object(entry.record), code = text(diagnostic.code);
      const location = diagnostic.location ? object(diagnostic.location) : {};
      const id = text(diagnostic.artifact_id);
      const severity = text(diagnostic.severity);
      const subtitle = [severity, code, text(diagnostic.outcome) || "No outcome"];
      if (!availableIds.has(id)) subtitle.push(id || "No artifact");
      return {
        id: entry.ordinal instanceof JsonNumber ? entry.ordinal.token.padStart(12, "0") : "",
        title: text(diagnostic.message), sortTitle: code, subtitle: subtitle.join(" · "),
        icon: severityIcons.get(severity) ?? "info",
        record: diagnostic, scope: entry.scope ?? null, fields: [code, text(diagnostic.message), id, ...strings(diagnostic)],
        facets: { Code: [code], Category: [categories.get(code) ?? ""], Severity: [text(diagnostic.severity)],
          Outcome: [text(diagnostic.outcome)], Artifact: [id], Source: [text(location.source)], Path: [text(location.path)],
          Location: [location.source && location.path ? text(location.source) + "/" + text(location.path) : ""] },
        url: diagnosticLink(entry),
        related: availableIds.has(id) ? [[`Artifact ${id}`, artifact(id)]] : [],
      };
    });
  } else if (view === "rules") {
    const settings = new Map(list(definitions?.settings).map(value => object(value)).map(row => [text(row.rule), row]));
    const outcomes = new Map(list(definitions?.results).map(value => object(value)).map(row => [text(row.rule), row]));
    rows = list(definitions?.catalogue).map(value => {
      const row = object(value), id = text(row.code);
      return { id, title: id, fields: [id, ...strings(row)], facets: { Category: [text(row.category)] },
        record: { definition: row, effective_settings: settings.get(id) ?? null, evaluation: outcomes.get(id) ?? null } };
    });
  } else if (view === "waivers") {
    const waivers = documents.find(row => row.kind === "waiver");
    const key = (row: JsonObject) => exact([row.rule ?? null, row.artifact ?? null, row.relationship ?? null]);
    const usage = new Map(list(waivers?.usage).map(value => object(value)).map(row => [key(object(row.key)), text(row.usage)]));
    rows = list(waivers?.declarations).map(value => {
      const row = object(value), id = text(row.artifact), state = usage.get(key(row)) ?? "unknown";
      const related: [string, string][] = [];
      const rule = ruleLinks.get(text(row.rule));
      if (rule) related.push(["Rule", rule]);
      if (availableIds.has(id)) related.push(["Target", artifact(id)]);
      for (const entry of diagnosticRows) {
        const diagnostic = object(entry.record);
        if (!diagnostic.identity) continue;
        const identity = object(diagnostic.identity);
        if (diagnostic.code === row.rule && diagnostic.outcome === "waived" && key(identity) === key(row)) {
          related.push(["Matching diagnostic", diagnosticLink(entry)]);
        }
        if (diagnostic.code === "WAIVER_UNUSED" && key({...identity, rule: identity.waiver_rule ?? null}) === key(row)) {
          related.push(["Waiver hygiene diagnostic", diagnosticLink(entry)]);
        }
      }
      return { id: key(row), title: `${text(row.rule)} · ${id}`, fields: [id, ...strings(row), state],
        facets: { Usage: [state], Rule: [text(row.rule)] }, record: { declaration: row, usage: state },
        related };
    });
  } else {
    const relatedFacets = new Map<string, Record<string, string[]>>();
    function facet(id: string, key: string, value: string) {
      if (!id || !value) return;
      const facets = relatedFacets.get(id) ?? {};
      (facets[key] ??= []).push(value);
      relatedFacets.set(id, facets);
    }
    for (const {source, target, type} of edges) {
      facet(source, "Outgoing relationship", type + " · " + target);
      facet(target, "Incoming relationship", type + " · " + source);
    }
    for (const entry of diagnosticRows) {
      const diagnostic = object(entry.record), id = text(diagnostic.artifact_id);
      facet(id, "Diagnostic code", text(diagnostic.code));
      facet(id, "Diagnostic severity", text(diagnostic.severity));
      facet(id, "Diagnostic outcome", text(diagnostic.outcome));
    }
    const catalogueRows = artifacts.filter(row => !root.artifactType || row.type === root.artifactType).map(row => {
      const id = text(row.id), title = text(row.title);
      const authored = Object.entries(row).filter(([key]) => !["id", "title", "tags", "relationships"].includes(key));
      const facets = Object.fromEntries(authored.filter(([key, value]) => typeof value === "string" &&
        !["description", "body"].includes(key)).map(([key, value]) => [key, [text(value)]]));
      facets.Tags = strings(row.tags);
      Object.assign(facets, relatedFacets.get(id));
      return {id, title, record: row, url: artifact(id), facets,
        fields: [id, title, strings(row.tags).join(" "), ...authored.flatMap(([, value]) => strings(value))]};
    });
    const validation = object(object(data.bootstrap.facts).validation);
    const restitution = object(validation.restitution);
    catalogue(parent, catalogueRows, availableArtifacts, edges, incomplete,
              restitution.diagnostics_complete === true, pageSize, artifact);
    return;
  }
  const facts = object(data.bootstrap.facts);
  records(view, rows, parent, view === "diagnostics" ? object(facts.validation).restitution : undefined, incomplete);
  if (!incomplete) {
    document.querySelector(".listing-fallback")?.setAttribute("data-enhanced", "");
  }
}

if (root.view === "artifact") {
  const feedback = document.querySelector<HTMLElement>("#copy-status");
  const values = {
    id: root.artifactId ?? "",
    link: location.href.split(/[?#]/, 1)[0] ?? location.href,
    record: document.querySelector("#normalized + pre")?.textContent ?? "",
  };
  document.querySelectorAll<HTMLButtonElement>("[data-copy]").forEach(button => {
    button.addEventListener("click", async () => {
      const key = button.dataset.copy;
      if (!feedback || (key !== "id" && key !== "link" && key !== "record")) return;
      await copyText(values[key], feedback);
    });
  });
  document.querySelectorAll<HTMLImageElement>(".artifact-markdown img").forEach(image => {
    const enlarge = action("Enlarge image", "zoom-in");
    if (image.alt) enlarge.setAttribute("aria-label", "Enlarge image: " + image.alt);
    (image.closest("a") ?? image).after(enlarge);
    enlarge.addEventListener("click", () => {
      const dialog = element("dialog");
      dialog.className = "detail-image-dialog";
      dialog.setAttribute("aria-label", image.alt || "Enlarged image");
      const copy = element("img");
      copy.src = image.src;
      copy.alt = image.alt;
      const close = element("button", "Close image");
      close.type = "button";
      close.addEventListener("click", () => dialog.close());
      dialog.addEventListener("close", () => { dialog.remove(); enlarge.focus(); }, {once: true});
      dialog.append(close, copy);
      document.body.append(dialog);
      dialog.showModal();
    });
  });
}

if (panel) void main(panel).catch(() => {
  panel.replaceChildren();
  const notice = status();
  notice.textContent = root.view === "catalogue"
    ? "Catalogue data could not be loaded. Search, filters and sorting are unavailable."
    : root.view === "graph" || root.view === "decomposition"
      ? "Exploration is unavailable. Portal data could not be loaded."
      : "Interactive data is unavailable. The static portal remains available.";
  panel.append(withIcon(notice, "triangle-exclamation-point"));
});
