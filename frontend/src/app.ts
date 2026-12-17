/** Optional read-only interaction for verified, same-generation portal data. */

import { diagrams } from "./diagrams.ts";
import { sha256 } from "@noble/hashes/sha2.js";
import { bytesToHex } from "@noble/hashes/utils.js";
import { openPortalData } from "./bootstrap.ts";
import type { ShardReference } from "./bootstrap.ts";
import { JsonNumber } from "./canonical.ts";
import type { JsonObject, JsonValue } from "./canonical.ts";
import { action, copyText, element, status, withIcon } from "./controls.ts";
import { projectHealth } from "./health.ts";
import { catalogue } from "./catalogue.ts";
import type { DiagnosticTally } from "./catalogue.ts";
import { globalSearch } from "./global-search.ts";
import type { GlobalRow } from "./global-search.ts";
import { graphView } from "./explorer.ts";
import { TraceReader } from "./trace-reader.ts";
import { traceabilityView } from "./traceability.ts";

const encoder = new TextEncoder();
const LIMIT = 64 * 1024 * 1024;
const page = new URL(location.href);
const root = document.documentElement.dataset;
const panel = document.querySelector<HTMLElement>("#interactive");
type Data = Awaited<ReturnType<typeof openPortalData>>;
const federated = (data: Data) => ["0.3", "0.5", "0.7"].includes(String(data.bootstrap.schema_version));

function object(value: JsonValue | undefined): JsonObject {
  if (!value || typeof value !== "object" || Array.isArray(value) || value instanceof JsonNumber) {
    throw new TypeError("Expected a portal record");
  }
  return value as JsonObject;
}
function list(value: JsonValue | undefined): readonly JsonValue[] { return Array.isArray(value) ? value : []; }
function text(value: JsonValue | undefined): string { return typeof value === "string" ? value : ""; }
function strings(value: JsonValue | undefined): string[] {
  if (typeof value === "string") return [value];
  if (!value || typeof value !== "object" || value instanceof JsonNumber) return [];
  return Object.values(value).flatMap(strings);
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
  if (view === "traceability") {
    if (data.bootstrap.traceability_index) {
      traceabilityView(parent, data, page, artifact, root.toolVersion ?? "", Number(root.pageSize));
    }
    return;
  }
  const graph = ["graph", "decomposition"].includes(view);
  const kinds = new Set(graph ? ["artifact", "adjacency"] : view === "diagnostics" ? ["diagnostic", "rule", "artifact", "waiver"] :
    view === "rules" ? ["rule"] : view === "waivers" ? ["waiver", "artifact", "diagnostic", "rule"] :
    view === "search" ? ["artifact", "adjacency", "diagnostic", "document"] : ["artifact", "adjacency", "diagnostic"]);
  const { documents, incomplete } = await load(data, kinds);
  const entries = documents.filter(row => row.kind === "artifact").flatMap(row => list(row.records).map(object));
  const artifacts = entries.map(row => object(row.record));
  const owners = new Map(entries.map(row => [text(object(row.record).id), text(object(row.location).source)]));
  const availableArtifacts = new Map(artifacts.map(row => [text(row.id), row]));
  const availableIds = new Set(availableArtifacts.keys());
  const edges = documents.filter(row => row.kind === "adjacency").flatMap(row => list(row.tuples).map(item => {
    const edge = object(item);
    return {source: text(edge.source), type: text(edge.type), target: text(edge.target)};
  }));
  if (graph) {
    const visibleEdges = view === "decomposition" ? edges.filter(edge => edge.type === "derives_from") : edges;
    const nodes = artifacts.map(row => ({
      id: text(row.id), title: text(row.title), type: text(row.type), lifecycle: text(row.status),
      ...(federated(data) && {owner: owners.get(text(row.id)) ?? ""}),
    }));
    const renderer: typeof import("./graph-canvas.ts") | null = view === "graph" && graphAsset
      ? await import(new URL(graphAsset, page).href).catch(() => null) : null;
    graphView(parent, { edges: visibleEdges, nodes, page, hierarchy: view === "decomposition",
      artifact, catalogue: new URL("catalogue/index.html", address), incomplete,
      ...(renderer && { renderGraph: renderer.graphCanvas }) });
    return;
  }
  const pageSize = Number(root.pageSize);
  if (view === "diagnostics" || view === "rules" || view === "waivers") {
    const healthView = view;
    const facts = object(data.bootstrap.facts);
    if (federated(data)) {
      const sourceRows = list(object(facts.provenance).sources).map(object);
      const chooser = element("select");
      const all = element("option", "All sources"); all.value = ""; chooser.append(all);
      for (const source of sourceRows) {
        const key = text(source.key);
        const option = element("option", key); option.value = key; chooser.append(option);
      }
      const label = element("label", "Source "); label.append(chooser);
      const content = element("section");
      parent.replaceChildren(label, content);
      const wanted = page.searchParams.get("source") ?? "";
      if (sourceRows.some(source => source.key === wanted)) chooser.value = wanted;
      function show() {
        const scope = chooser.value;
        const selected = scope ? sourceRows.filter(source => source.key === scope) : sourceRows;
        const subject = selected.length === 1 ? selected[0] : undefined;
        const qualified: JsonObject[] = documents.filter(row => row.kind !== "waiver").map(row => {
          if (row.kind === "rule" && subject) {
            return {...row, settings: subject.effective_policies!, results: subject.policy_results!};
          }
          if (row.kind === "diagnostic" && scope) {
            return {...row, records: list(row.records).filter(value => {
              const record = object(object(value).record);
              const source = record.location ? text(object(record.location).source) : "";
              return !source || source === scope ||
                list(record.related_locations).some(place => object(place).source === scope);
            })};
          }
          return row;
        });
        qualified.push({kind: "waiver",
          declarations: selected.flatMap(source => list(source.waivers)),
          usage: selected.flatMap(source => list(source.waiver_usage))});
        content.replaceChildren();
        projectHealth(content, healthView, qualified, facts, address, pageSize, availableIds, artifact, incomplete);
      }
      chooser.addEventListener("change", show);
      show();
    } else {
      projectHealth(parent, view, documents, facts, address, pageSize, availableIds, artifact, incomplete);
    }
    return;
  }
  const diagnosticRows = documents.filter(row => row.kind === "diagnostic").flatMap(row => list(row.records).map(object));
  const relatedFacets = new Map<string, Record<string, string[]>>();
  function facet(id: string, key: string, value: string) {
    if (!id || !value) return;
    const facets = relatedFacets.get(id) ?? {};
    (facets[key] ??= []).push(value);
    relatedFacets.set(id, facets);
  }
  if (federated(data)) {
    for (const [id, source] of owners) facet(id, "Source", source);
  }
  for (const {source, target, type} of edges) {
    facet(source, "Outgoing relationship", type + " · " + target);
    facet(target, "Incoming relationship", type + " · " + source);
  }
  const tallies = new Map<string, DiagnosticTally>();
  for (const entry of diagnosticRows) {
    const diagnostic = object(entry.record), id = text(diagnostic.artifact_id);
    if (id) {
      const tally = tallies.get(id) ?? {error: 0, warning: 0, info: 0, waived: 0, unknown: 0};
      const severity = text(diagnostic.severity), outcome = text(diagnostic.outcome);
      // No outcome (a non-policy diagnostic) or "violated" is active; "waived" is a waiver; any other outcome is indeterminate.
      if (outcome === "waived") tally.waived++;
      else if (outcome && outcome !== "violated") tally.unknown++;
      else if (severity === "error" || severity === "warning" || severity === "info") tally[severity]++;
      else tally.unknown++;
      tallies.set(id, tally);
    }
    facet(id, "Diagnostic code", text(diagnostic.code));
    facet(id, "Diagnostic severity", text(diagnostic.severity));
    facet(id, "Diagnostic outcome", text(diagnostic.outcome));
  }
  const coverage = new Map<string, JsonObject>();
  if (view !== "search" && data.bootstrap.traceability_index &&
      (!root.artifactType || root.artifactType === "requirement")) {
    const controller = new AbortController();
    window.addEventListener("pagehide", () => controller.abort(), {once: true});
    const reader = new TraceReader(data, controller.signal);
    await reader.open();
    for await (const row of reader.rows("requirement")) {
      if (!(row.ordinal instanceof JsonNumber)) throw new TypeError("Invalid requirement ordinal");
      const record = await reader.artifact(Number(row.ordinal.token));
      const id = text(record.id);
      if (availableIds.has(id)) coverage.set(id, object(row.fact));
    }
  }
  const catalogueRows = artifacts.filter(row => !root.artifactType || row.type === root.artifactType).map(row => {
    const id = text(row.id), title = text(row.title);
    const authored = Object.entries(row).filter(([key]) => !["id", "title", "tags", "relationships"].includes(key));
    const facets = Object.fromEntries(authored.filter(([key, value]) => typeof value === "string" &&
      !["description", "body"].includes(key)).map(([key, value]) => [key, [text(value)]]));
    facets.Tags = strings(row.tags);
    Object.assign(facets, relatedFacets.get(id));
    const fact = coverage.get(id);
    const reason = fact && (fact.missing_reason === "no_test_links" ? "No links" :
      fact.missing_reason === "ineligible_only" ? "Ineligible only" : "");
    const direct = fact && (fact.direct_covered ? "Covered" : "Uncovered");
    if (direct) facets.Coverage = reason ? [direct, reason] : [direct];
    const record = fact ? {...row, direct_coverage: direct!, eligible_tests: fact.eligible_test_count!,
      missing_coverage: reason || (fact.assessed ? "None" : "Outside approved population")} : row;
    return {id, title, record, url: artifact(id), facets, diagnostics: tallies.get(id),
      fields: [id, title, owners.get(id) ?? "", strings(row.tags).join(" "),
        ...authored.flatMap(([, value]) => strings(value))]};
  });
  if (view === "search") {
    const documentRows: GlobalRow[] = documents.filter(row => row.kind === "document")
      .flatMap(row => list(row.documents).map(object)).map(row => {
        const source = text(row.source), path = text(row.path), title = text(row.title);
        const digest = bytesToHex(sha256(encoder.encode(JSON.stringify([source, path]))));
        return {id: path, kind: "document", title, source, facets: {},
          url: new URL(`documents/${digest}.html`, address).href, fields: [title, path, source, text(row.text)]};
      });
    const artifactRows: GlobalRow[] = catalogueRows.map(row => ({
      id: row.id, kind: "artifact", title: row.title, source: owners.get(row.id) ?? "", url: row.url,
      fields: row.fields, facets: row.facets,
    }));
    globalSearch(parent, [...artifactRows, ...documentRows], page, new URL("catalogue/index.html", address), incomplete);
    return;
  }
  const validation = object(object(data.bootstrap.facts).validation);
  const restitution = object(validation.restitution);
  catalogue(parent, catalogueRows, availableArtifacts, edges, incomplete,
            restitution.diagnostics_complete === true, pageSize, artifact);
}

if (root.view === "document") {
  enlargeImages(".document-markdown img");
}

function enlargeImages(selector: string) {
  document.querySelectorAll<HTMLImageElement>(selector).forEach(image => {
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
  enlargeImages(".artifact-markdown img");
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

diagrams();
