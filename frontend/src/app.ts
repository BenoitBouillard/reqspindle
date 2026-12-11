/** Optional read-only interaction for verified, same-generation portal data. */

import { sha256 } from "@noble/hashes/sha2.js";
import { bytesToHex } from "@noble/hashes/utils.js";
import { openPortalData } from "./bootstrap.ts";
import type { ShardReference } from "./bootstrap.ts";
import { canonicalJson, JsonNumber } from "./canonical.ts";
import type { JsonObject, JsonValue } from "./canonical.ts";
import { casefold } from "./casefold.ts";
import { DEPTH_LIMIT, explore } from "./graph.ts";
import type { Direction, Edge } from "./graph.ts";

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
const requirementStatuses = ["draft", "in_review", "approved", "obsolete"];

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
function normalized(value: string) {
  return [...value.normalize("NFKC")].map(character => casefold[character] ?? character).join("");
}
function order(a: string, b: string) {
  const aa = [...a], bb = [...b];
  for (let i = 0; i < Math.min(aa.length, bb.length); i++) {
    const left = aa[i]?.codePointAt(0) ?? 0, right = bb[i]?.codePointAt(0) ?? 0;
    if (left !== right) return left - right;
  }
  return aa.length - bb.length;
}
function element<K extends keyof HTMLElementTagNameMap>(tag: K, value?: string) {
  const node = document.createElement(tag);
  if (value !== undefined) node.textContent = value;
  return node;
}
function withIcon<T extends HTMLElement>(node: T, name: string) {
  if (!root.icons) return node;
  const namespace = "http://www.w3.org/2000/svg";
  const icon = document.createElementNS(namespace, "svg");
  icon.classList.add("portal-icon");
  icon.setAttribute("aria-hidden", "true");
  icon.setAttribute("focusable", "false");
  const use = document.createElementNS(namespace, "use");
  use.setAttribute("href", `${root.icons}#${name}`);
  icon.append(use);
  node.classList.add("icon-label");
  node.prepend(icon);
  return node;
}
function action(label: string, icon: string) {
  const control = element("button", label);
  control.type = "button";
  return withIcon(control, icon);
}
function disclosure(label: string) {
  const summary = element("summary", label);
  summary.classList.add("disclosure");
  return withIcon(summary, "chevron-right");
}
function labeled(control: HTMLElement, label: string) {
  const node = element("label", label + " ");
  control.setAttribute("aria-label", label);
  node.append(control);
  return node;
}
function link(label: string, href: string) {
  const anchor = element("a", label);
  anchor.href = href;
  return anchor;
}
function status() {
  const node = element("p");
  node.setAttribute("role", "status");
  return node;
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
                 incomplete: boolean, initial?: ReadonlySet<string>, initialQuery = "") {
  const catalogue = view === "catalogue";
  const requirementCatalogue = catalogue && root.artifactType === "requirement";
  const requestedStatus = requirementCatalogue ? page.searchParams.getAll("status") : [];
  const initialStatus = requestedStatus.length === 1 ? requestedStatus[0] : undefined;
  const batchSize = 50;
  const region = element("section");
  region.className = "record-explorer";
  region.append(element("h2", catalogue ? "Find artifacts" :
    ({diagnostics: "Find diagnostics", rules: "Find rules and policies", waivers: "Find waivers"}[view] ?? "Search")));
  const query = element("input"); query.type = "search"; query.maxLength = 4096;
  query.value = initialQuery;
  if (catalogue) query.placeholder = "ID, title or keyword";
  const sort = element("select");
  for (const [value, name] of [["relevance", "Relevance"], ["id", "Identifier"], ["title", "Title"]]) {
    const option = element("option", name); option.value = value ?? ""; sort.append(option);
  }
  const form = element("form");
  form.append(labeled(query, "Search"));
  form.append(labeled(sort, "Sort by"));
  const facetNames = new Set(rows.flatMap(row => Object.keys(row.facets)));
  if (requirementCatalogue) facetNames.add("status");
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
  const advanced = element("details");
  advanced.append(disclosure("More filters"));
  const advancedControls = element("div");
  advanced.append(advancedControls);
  for (const facet of facets) {
    const lifecycle = requirementCatalogue && facet === "status";
    const values = lifecycle ? requirementStatuses :
      [...new Set(rows.flatMap(row => row.facets[facet] ?? []))].filter(Boolean).sort(order);
    if (!values.length) continue;
    const select = element("select"); select.multiple = true; select.size = Math.min(3, values.length);
    for (const value of values) {
      const option = element("option", value);
      option.value = value;
      option.selected = lifecycle && value === initialStatus;
      select.append(option);
    }
    controls.set(facet, select);
    const common = catalogue && (facet === "type" || facet === "status");
    const label = common ? facet.charAt(0).toUpperCase() + facet.slice(1) : facet;
    (catalogue && !common ? advancedControls : form).append(labeled(select, label));
  }
  if (advancedControls.childElementCount) form.append(advanced);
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
  let count = batchSize, jump = initial;
  const indexed = rows.map(row => ({ row, id: normalized(row.id),
    fields: row.fields.map(normalized) }));

  function draw() {
    const value = normalized(query.value.trim());
    const terms = value ? value.split(/\s+/u) : [];
    const selected = [...controls].map(([key, control]) => [key, Array.from(control.selectedOptions, row => row.value)] as const);
    const matches = [];
    for (const item of indexed) {
      const row = item.row;
      if (jump && !jump.has(row.id)) continue;
      if (selected.some(([key, options]) => options.length && !options.some(option => row.facets[key]?.includes(option)))) continue;
      let rank = 0;
      for (const term of terms) {
        rank += item.fields.reduce((best, field, i) => field.includes(term)
          ? Math.max(best, [8, 4, 2][i] ?? 1) : best, 0);
      }
      if (terms.some(term => !item.fields.some(field => field.includes(term)))) continue;
      matches.push({ row, rank, exact: Boolean(value && item.id === value) });
    }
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
      : Number(b.exact) - Number(a.exact) || b.rank - a.rank || order(a.row.id, b.row.id)));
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
  reset.addEventListener("click", () => { form.reset(); count = batchSize; jump = undefined; draw(); });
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

function drawGraph(canvas: HTMLCanvasElement, nodes: string[], edges: Edge[], roots: string[]) {
  const rootIds = new Set(roots);
  const columns = [nodes.filter(id => rootIds.has(id)), nodes.filter(id => !rootIds.has(id))];
  const positions = new Map<string, {x: number; y: number}>();
  for (const [column, ids] of columns.entries()) {
    ids.forEach((id, row) => positions.set(id, {x: 120 + 380 * column, y: 25 + 36 * row}));
  }
  canvas.width = 620;
  canvas.height = Math.max(50, 20 + 36 * Math.max(...columns.map(ids => ids.length)));
  const context = canvas.getContext("2d");
  if (!context) return;
  context.strokeStyle = "#52617a";
  for (const edge of edges) {
    const source = positions.get(edge.source), target = positions.get(edge.target);
    if (!source || !target) continue;
    const dx = target.x - source.x, dy = target.y - source.y;
    const length = Math.hypot(dx, dy);
    if (!length) continue;
    const vx = dx / length, vy = dy / length;
    const offset = Math.min(87 / Math.max(Math.abs(vx), .01), 14 / Math.max(Math.abs(vy), .01));
    const x = target.x - vx * offset, y = target.y - vy * offset;
    context.beginPath();
    context.moveTo(source.x + vx * offset, source.y + vy * offset);
    context.lineTo(x, y);
    context.lineTo(x - 9 * vx + 4 * vy, y - 9 * vy - 4 * vx);
    context.moveTo(x, y);
    context.lineTo(x - 9 * vx - 4 * vy, y - 9 * vy + 4 * vx);
    context.stroke();
  }
  context.font = "14px system-ui";
  context.textAlign = "center";
  context.textBaseline = "middle";
  for (const [id, point] of positions) {
    context.fillStyle = rootIds.has(id) ? "#c7e6ff" : "#eef4fb";
    context.fillRect(point.x - 87, point.y - 14, 174, 28);
    context.strokeRect(point.x - 87, point.y - 14, 174, 28);
    context.fillStyle = "#192637";
    context.fillText(id, point.x, point.y, 164);
  }
}

function graphView(parent: HTMLElement, edges: Edge[], ids: string[], initial: string,
                   hierarchy: boolean, artifacts: JsonObject[], artifact: (id: string) => string, catalogue: URL, incomplete: boolean) {
  const box = element("section");
  box.append(element("h2", hierarchy ? "Explore decomposition" : "Explore relationships"));
  const roots = element("select");
  roots.multiple = true; roots.size = Math.min(5, ids.length || 1);
  for (const id of ids) {
    const option = element("option", id); option.value = id; option.selected = id === (initial || ids[0]);
    roots.append(option);
  }
  const direction = element("select");
  for (const label of ["both", "outgoing", "incoming"]) { const opt = element("option", label); opt.value = label; direction.append(opt); }
  if (hierarchy) direction.value = "incoming";
  const type = element("select");
  for (const label of ["", ...new Set(edges.map(edge => edge.type))]) {
    const opt = element("option", label || "All types"); opt.value = label; type.append(opt);
  }
  const depth = element("input"); depth.type = "number"; depth.min = "0"; depth.max = String(DEPTH_LIMIT); depth.value = initial ? "1" : "2";
  const sort = element("select");
  for (const [value, label] of [["source", "Source"], ["type", "Relationship type"], ["target", "Target"]]) {
    const option = element("option", label); option.value = value ?? ""; sort.append(option);
  }
  const metadata = new Map(artifacts.map(row => [text(row.id), row]));
  const artifactType = element("select");
  for (const value of ["", ...new Set(artifacts.map(row => text(row.type)))].sort(order)) {
    const option = element("option", value || "All artifact types"); option.value = value; artifactType.append(option);
  }
  const endpoint = element("input"); endpoint.type = "text";
  endpoint.placeholder = "Exact artifact ID";
  function detail(id: string) {
    const row = metadata.get(id);
    return row ? [row.title, row.type, row.status].map(text).join(" · ") : "Metadata unavailable";
  }
  const drawing = element("canvas");
  drawing.setAttribute("aria-label", "Directed graph of the visible artifacts");
  const diagram = element("div"); diagram.className = "diagram";
  diagram.append(drawing);
  const selection = element("div");
  selection.append(labeled(roots, "Roots"), labeled(direction, "Direction"), labeled(depth, "Depth"));
  if (!hierarchy) {
    selection.append(labeled(type, "Relationship type"), labeled(artifactType, "Artifact type"),
                     labeled(endpoint, "Edge endpoint"));
  }
  selection.append(labeled(sort, "Sort directed edges by"));
  const info = status(), shown = element("ul"), table = element("ul");
  const jump = withIcon(link("Open the visible related artifacts in the catalogue", catalogue.href), "arrow-right");
  const collapsed = new Set<string>(), closedOccurrences = new Set<string>();
  const rootIds = () => Array.from(roots.selectedOptions, option => option.value);
  const clamp = () => Math.min(DEPTH_LIMIT, Math.max(0, Number(depth.value) || 0));
  const compare = (a: Edge, b: Edge) => order(a.source, b.source) || order(a.type, b.type) || order(a.target, b.target);
  edges.sort(compare);

  function restoreFocus(key: string) {
    draw();
    for (const control of Array.from(shown.querySelectorAll<HTMLButtonElement>("button"))) {
      if (control.dataset.focusKey === key) { control.focus(); break; }
    }
  }

  function draw() {
    const activeRoots = rootIds();
    const selectedDirection = direction.value as Direction;
    const rootSet = new Set(activeRoots);
    const exactEndpoint = endpoint.value.trim();
    const acceptsArtifact = (id: string) => !artifactType.value || rootSet.has(id) ||
      metadata.get(id)?.type === artifactType.value;
    const result = explore(edges, activeRoots, selectedDirection, clamp(), type.value, collapsed, edge =>
      (!exactEndpoint || edge.source === exactEndpoint || edge.target === exactEndpoint) &&
      acceptsArtifact(edge.source) && acceptsArtifact(edge.target));
    shown.replaceChildren(); table.replaceChildren();
    const visibleNodes = new Set(hierarchy ? [] : result.nodes);
    const visibleEdges = new Set(hierarchy ? [] : result.edges);
    if (!hierarchy) drawGraph(drawing, result.nodes, result.edges, activeRoots);
    if (hierarchy) {
      const connected = new Map<string, { id: string; edge: Edge }[]>();
      for (const edge of result.edges) {
        for (const [from, to, allowed] of [[edge.target, edge.source, selectedDirection !== "outgoing"],
                                           [edge.source, edge.target, selectedDirection !== "incoming"]] as const) {
          if (!allowed) continue;
          const values = connected.get(from) ?? []; values.push({ id: to, edge }); connected.set(from, values);
        }
      }
      let occurrences = 0;
      function branch(parent: HTMLElement, id: string, path: string[], edge?: Edge) {
        if (occurrences++ >= 500) return;
        visibleNodes.add(id);
        if (edge) visibleEdges.add(edge);
        const nextPath = [...path, id];
        const occurrence = JSON.stringify(nextPath);
        const closed = closedOccurrences.has(occurrence);
        const row = element("li"), toggle = closed ? action("Expand", "plus") : action("Collapse", "minus");
        toggle.setAttribute("aria-expanded", String(!closed));
        toggle.dataset.focusKey = occurrence;
        toggle.addEventListener("click", () => {
          if (!closedOccurrences.delete(occurrence)) closedOccurrences.add(occurrence);
          restoreFocus(occurrence);
        });
        row.append(link(id, artifact(id)), toggle); parent.append(row);
        if (!closedOccurrences.has(occurrence) && path.length < clamp()) {
          const children = element("ul"); row.append(children);
          for (const child of connected.get(id) ?? []) {
            if (!nextPath.includes(child.id)) branch(children, child.id, nextPath, child.edge);
          }
        }
      }
      for (const id of result.nodes.slice(0, activeRoots.length)) branch(shown, id, []);
      if (occurrences > 500) result.partial = true;
    } else for (const id of result.nodes) {
      const closed = collapsed.has(id);
      const row = element("li"), collapse = closed ? action("Expand", "plus") : action("Collapse", "minus");
      collapse.setAttribute("aria-expanded", String(!closed));
      collapse.dataset.focusKey = id;
      collapse.addEventListener("click", () => {
        if (!collapsed.delete(id)) collapsed.add(id);
        restoreFocus(id);
      });
      const recenter = action("Recenter", "crosshair");
      recenter.addEventListener("click", () => {
        for (const opt of Array.from(roots.options)) opt.selected = opt.value === id;
        collapsed.clear(); restoreFocus(id);
      });
      row.append(link(id, artifact(id)), collapse, recenter); shown.append(row);
    }
    const related = new Set(visibleNodes);
    const key = sort.value as keyof Edge;
    for (const edge of [...visibleEdges].sort((a, b) => order(a[key], b[key]) || compare(a, b))) {
      const row = element("li");
      row.append(link(edge.source, artifact(edge.source)),
                 document.createTextNode(` (${detail(edge.source)}) · ${edge.type} · `),
                 link(edge.target, artifact(edge.target)),
                 document.createTextNode(` (${detail(edge.target)})`));
      table.append(row);
    }
    for (const id of activeRoots) related.delete(id);
    const next = new URL(catalogue); next.search = new URLSearchParams({ ids: JSON.stringify([...related]) }).toString();
    jump.href = next.href;
    info.textContent = `${visibleNodes.size} unique artifacts and ${visibleEdges.size} directed edges.${result.partial || incomplete ? " Some results are outside the current bounds." : ""}`;
    withIcon(info, result.partial || incomplete ? "triangle-exclamation-point" : "info");
  }
  selection.addEventListener("change", () => draw());
  box.append(selection, info);
  if (!hierarchy) box.append(diagram);
  box.append(shown, jump, element("h3", hierarchy ? "Visible directed edges" : "Exact directed edges"), table);
  parent.append(box);
  draw();
}

function parseSelection(raw: string): unknown {
  try { return JSON.parse(raw); } catch { return undefined; }
}

async function main(parent: HTMLElement) {
  const {bootstrap, bootstrapSize, bootstrapSha256, generation, view, artifactId} = root;
  if (!bootstrap || !bootstrapSize || !bootstrapSha256 || !generation || !view) return;
  if (view === "catalogue" && /\/p\/\d+\.html$/.test(page.pathname)) return;
  const address = new URL(bootstrap, page);
  const artifact = (id: string) => new URL(`artifacts/${bytesToHex(sha256(encoder.encode(id)))}.html`, address).href;
  const data = await openPortalData(page, { path: bootstrap, size: Number(bootstrapSize), sha256: bootstrapSha256, generation });
  if (data.bootstrap.mode === "diagnostic_only" && !["diagnostics", "rules", "waivers"].includes(view)) return;
  const graph = ["graph", "decomposition", "artifact"].includes(view);
  const kinds = new Set(graph ? ["artifact", "adjacency"] : view === "diagnostics" ? ["diagnostic", "rule", "artifact"] :
    view === "rules" ? ["rule"] : view === "waivers" ? ["waiver", "artifact", "diagnostic", "rule"] :
    ["artifact", "adjacency"]);
  const { documents, incomplete } = await load(data, kinds);
  const artifacts = documents.filter(row => row.kind === "artifact").flatMap(row => list(row.records).map(item => object(object(item).record)));
  const availableIds = new Set(artifacts.map(row => text(row.id)));
  const definitions = documents.find(row => row.kind === "rule");
  if (graph) {
    const edges = documents.filter(row => row.kind === "adjacency").flatMap(row => list(row.tuples).map(item => {
      const edge = object(item); return { source: text(edge.source), type: text(edge.type), target: text(edge.target) };
    })).filter(edge => view !== "decomposition" || edge.type === "derives_from");
    graphView(parent, edges, artifacts.map(row => text(row.id)).sort(order), artifactId ?? "",
              view === "decomposition", artifacts, artifact, new URL("catalogue/index.html", address), incomplete);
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
    const relations = new Map<string, Record<string, string[]>>();
    for (const document of documents.filter(row => row.kind === "adjacency")) {
      for (const item of list(document.tuples)) {
        const edge = object(item), source = text(edge.source), target = text(edge.target), kind = text(edge.type);
        for (const [id, label, value] of [[source, "Outgoing", target], [target, "Incoming", source]] as const) {
          const facets = relations.get(id) ?? {};
          (facets[label + " relationship"] ??= []).push(kind + " · " + value);
          relations.set(id, facets);
        }
      }
    }
    rows = artifacts.filter(row => !root.artifactType || row.type === root.artifactType).map(row => {
      const id = text(row.id), title = text(row.title);
      const authored = Object.entries(row).filter(([key]) => !["id", "title", "tags", "relationships"].includes(key));
      const facets = Object.fromEntries(authored.filter(([key, value]) => typeof value === "string" &&
        !["description", "body"].includes(key)).map(([key, value]) => [key, [text(value)]]));
      facets.Tags = strings(row.tags);
      Object.assign(facets, relations.get(id));
      const type = text(row.type).replaceAll("_", " ");
      const subtitle = [id, type.charAt(0).toUpperCase() + type.slice(1), text(row.status)].join(" · ");
      return { id, title, subtitle, record: row,
        fields: [id, title, strings(row.tags).join(" "), ...authored.flatMap(([, value]) => strings(value))],
        facets, url: artifact(id) };
    });
  }
  const facts = object(data.bootstrap.facts);
  const selection = page.searchParams.get("ids");
  let jump: ReadonlySet<string> | undefined;
  if (selection && view === "catalogue") {
    const ids: unknown = parseSelection(selection);
    if (Array.isArray(ids) && ids.every(id => typeof id === "string")) jump = new Set(ids as string[]);
  }
  const query = view === "catalogue" && !root.artifactType ? page.searchParams.get("q") ?? "" : "";
  records(view, rows, parent, view === "diagnostics" ? object(facts.validation).restitution : undefined,
          incomplete, jump, query.slice(0, 4096));
  if (!incomplete) {
    document.querySelector(".listing-fallback")?.setAttribute("data-enhanced", "");
  }
}

if (panel) void main(panel).catch(() => {
  panel.replaceChildren();
  const notice = status();
  notice.textContent = "Interactive data is unavailable. The static portal remains available.";
  panel.append(withIcon(notice, "triangle-exclamation-point"));
});
