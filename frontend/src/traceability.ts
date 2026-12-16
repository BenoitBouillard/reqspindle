import { object } from "./bootstrap.ts";
import { canonicalJson, JsonNumber } from "./canonical.ts";
import type { JsonObject, JsonValue } from "./canonical.ts";
import { action, element, status } from "./controls.ts";
import { indexRows, matchRows, order } from "./search.ts";
import { ordinal, text, TraceReader } from "./trace-reader.ts";
import type { PortalData } from "./trace-reader.ts";

const TEST = "requirement-to-test";
const ALLOCATION = "requirement-to-allocation";
const SOURCE = "source-verification";
const populationFields = ["namespace", "milestone", "tag", "allocated_to", "addresses"] as const;
const targetFields = ["status", "method", "level", "id", "type"] as const;
const statuses = ["draft", "in_review", "approved", "obsolete"];
const selectors = /^(?:[A-Z][A-Z0-9]*)-(?:ACT|UC|REQ|CMP|IFC|RSK|ADR|TST)-(?:00[1-9]|0[1-9][0-9]|[1-9][0-9]{2,})$/u;
const HEADER = ["record_kind", "metadata", "requirement_id", "requirement_title", "requirement_status",
  "assessed", "direct_covered", "descendant_covered", "descendant_assessed", "descendant_percent",
  "target_count", "target_visibility", "target_id", "target_title", "target_type", "target_status",
  "target_method", "target_level", "target_eligible"];
const FEDERATED_HEADER = ["traceability_version", "record", "scope", "outcome", "collection_complete",
  "projection", "coverage", "records", "requirement_id", "requirement_source", "target_id",
  "target_source", "relationship", "count", "details"];

const ordered = (values: string[]) => [...new Set(values)].sort(order);
const numeric = (value: number) => JsonNumber.fromToken(String(value));
const encoder = new TextEncoder();
const decoder = new TextDecoder();
const json = (value: JsonValue) => decoder.decode(canonicalJson(value)).slice(0, -1);

function parseScope(parameters: URLSearchParams, ownerKeys: readonly string[] = []) {
  function one(key: string) {
    const values = parameters.getAll(key);
    if (values.length > 1) throw new TypeError("Repeated single-valued scope option");
    return values[0] ?? null;
  }
  function facet(key: string, test: (item: string) => boolean) {
    const values = parameters.getAll(key);
    if (!values.every(test)) throw new TypeError("Invalid traceability filter");
    return ordered(values);
  }
  const matrix = one("matrix") ?? TEST;
  const id = one("id");
  const expansion = one("include_descendants");
  if (!(ownerKeys.length ? [TEST, ALLOCATION, SOURCE] : [TEST, ALLOCATION]).includes(matrix) ||
      id !== null && !selectors.test(id) ||
      expansion !== null && (expansion !== "true" || !id)) throw new TypeError("Invalid traceability scope");
  const population = {
    namespace: facet("namespace", value => /^[A-Z][A-Z0-9]*$/u.test(value)),
    milestone: facet("milestone", value => /^M[1-9][0-9]*$/u.test(value)),
    // Match Python str.strip() for admission. U+FEFF is a valid tag character.
    tag: facet("tag", value => /[^\p{White_Space}\u001c-\u001f]/u.test(value)),
    allocated_to: facet("allocated_to", value => selectors.test(value) && /-(CMP|IFC)-/u.test(value)),
    addresses: facet("addresses", value => selectors.test(value) && /-UC-/u.test(value)),
  };
  const rows = {
    status: facet("row.status", value => statuses.includes(value)),
    coverage: facet("row.coverage", value => ["covered", "uncovered"].includes(value)),
    search: one("q")?.trim() || null,
  };
  const targets = {
    status: facet("target.status", value => statuses.includes(value)),
    method: facet("target.method", value => ["manual", "automated"].includes(value)),
    level: facet("target.level", value => ["unit", "integration", "system", "acceptance", "production"].includes(value)),
    id: facet("target.id", value => selectors.test(value) && /-(CMP|IFC)-/u.test(value)),
    type: facet("target.type", value => ["component", "interface"].includes(value)),
  };
  if (matrix !== ALLOCATION ? targets.id.length || targets.type.length : targets.method.length || targets.level.length) {
    throw new TypeError("Target filter does not apply to this matrix");
  }
  const sources = facet("source", value => ownerKeys.includes(value));
  const filtered = Boolean(id || sources.length || rows.search || Object.values(population).some(items => items.length)
    || rows.status.length || rows.coverage.length || Object.values(targets).some(items => items.length));
  return {matrix, scope: {kind: filtered ? "filtered" : "complete", id,
    include_descendants: expansion === "true", population, rows, targets,
    ...(ownerKeys.length && {sources})}};
}

type Selection = ReturnType<typeof parseScope>;
type Row = {position: number; record: JsonObject; fact: JsonObject; mask: number};
type Target = {position: number; value: JsonObject};

function strings(value: JsonValue | undefined): string[] {
  if (typeof value === "string") return [value];
  if (!value || typeof value !== "object" || value instanceof JsonNumber) return [];
  return Object.values(value).flatMap(strings);
}

class Coverage {
  assessed = 0;
  covered = 0;
  excluded = {draft: 0, in_review: 0, obsolete: 0};
  missing = {no_test_links: 0, ineligible_only: 0};
  methods = {uncovered: 0, manual_only: 0, automated_only: 0, both: 0};

  count(row: Row) {
    if (row.record.status !== "approved") {
      const status = text(row.record.status);
      if (!Object.hasOwn(this.excluded, status)) throw new TypeError("Invalid requirement lifecycle");
      this.excluded[status as keyof typeof this.excluded]++;
      return;
    }
    this.assessed++;
    const method = (["uncovered", "manual_only", "automated_only", "both"] as const)[row.mask];
    if (!method) throw new TypeError("Invalid coverage method mask");
    this.methods[method]++;
    if (row.mask) this.covered++;
    else {
      const reason = text(row.fact.missing_reason);
      if (!Object.hasOwn(this.missing, reason)) throw new TypeError("Invalid missing coverage reason");
      this.missing[reason as keyof typeof this.missing]++;
    }
  }

  wire(): JsonObject {
    const counts = (values: Record<string, number>) =>
      Object.fromEntries(Object.entries(values).map(([key, value]) => [key, numeric(value)]));
    const basis = this.assessed ? Math.floor((20_000 * this.covered + this.assessed) / (this.assessed * 2)) : 0;
    return {
      state: this.assessed ? "applicable" : "not_applicable",
      assessed: numeric(this.assessed), covered: numeric(this.covered),
      percent: this.assessed ? `${Math.floor(basis / 100)}.${String(basis % 100).padStart(2, "0")}` : null,
      uncovered: numeric(this.assessed - this.covered),
      excluded: counts(this.excluded), missing: counts(this.missing), methods: counts(this.methods),
    };
  }
}

class Projection {
  private selected: Set<number> | undefined;
  constructor(private reader: TraceReader, private selection: Selection,
              private owners: ReadonlyMap<string, string> = new Map()) {}

  owner(id: string) { return this.owners.get(id.split("-")[0]!) ?? ""; }

  async open() {
    await this.reader.open();
    const scope = this.selection.scope;
    if (!scope.id) return;
    const root = await this.reader.find(scope.id);
    if (!root) throw new TypeError("Selected artifact was not found");
    const seeds = new Set<number>();
    for await (const row of this.reader.rows("scopes", root.position)) seeds.add(ordinal(row.seed));
    if (root.record.type === "actor") {
      for (const useCase of [...seeds]) {
        seeds.delete(useCase);
        for await (const row of this.reader.rows("scopes", useCase)) seeds.add(ordinal(row.seed));
      }
    }
    if (scope.include_descendants) {
      // Visiting the ordered inverse lane once per discovered parent uses O(IDs) reachability state.
      for (const parent of seeds) {
        for await (const row of this.reader.rows("descendants", parent)) seeds.add(ordinal(row.child));
      }
    }
    this.selected = seeds;
  }

  async *population(): AsyncGenerator<Row> {
    const facets = this.selection.scope.population;
    for await (const coverage of this.reader.rows("requirement")) {
      const position = ordinal(coverage.ordinal);
      if (this.selected && !this.selected.has(position)) continue;
      const record = await this.reader.artifact(position);
      if (record.type !== "requirement" || !/-REQ-/u.test(text(record.id))) {
        throw new TypeError("Requirement ordinal has an invalid artifact type");
      }
      const owner = this.owner(text(record.id));
      if (this.selection.scope.sources?.length && !this.selection.scope.sources.includes(owner)) continue;
      const edges = Array.isArray(record.relationships) ? record.relationships.map(object) : [];
      const links = (kind: string) => edges.filter(edge => edge.type === kind).map(edge => text(edge.target));
      const values = {
        namespace: [text(record.id).split("-")[0]!], milestone: strings(record.milestone),
        tag: strings(record.tags), allocated_to: links("allocated_to"), addresses: links("addresses"),
      };
      if (populationFields.some(key => facets[key].length && !facets[key].some(item => values[key].includes(item)))) continue;
      yield {position, record, fact: object(coverage.fact), mask: ordinal(coverage.method_mask)};
    }
  }

  show(row: Row) {
    const {status: states, coverage, search} = this.selection.scope.rows;
    if (states.length && !states.includes(text(row.record.status))) return false;
    if (coverage.length && !coverage.includes(row.fact.direct_covered ? "covered" : "uncovered")) return false;
    if (!search) return true;
    const id = text(row.record.id);
    const authored = Object.entries(row.record).filter(([key]) => !["id", "title", "tags", "relationships"].includes(key));
    const fields = [id, text(row.record.title), strings(row.record.tags).join(" "),
      ...authored.flatMap(([, value]) => strings(value))];
    return matchRows(indexRows([{id, fields, facets: {}}]), search, []).length > 0;
  }

  async *targets(position: number): AsyncGenerator<{target: Target; visible: boolean}> {
    const test = this.selection.matrix !== ALLOCATION;
    const lane = test ? "verifies" : "allocates";
    const filters = this.selection.scope.targets;
    let previous = "";
    for await (const link of this.reader.rows(lane, position)) {
      const targetPosition = ordinal(test ? link.test : link.target);
      const record = await this.reader.artifact(targetPosition);
      const type = text(record.type), id = text(record.id);
      if (id <= previous || (test ? type !== "test_case" : !["component", "interface"].includes(type))) {
        throw new TypeError("Invalid matrix target binding");
      }
      previous = id;
      if (test && link.eligible !== (record.status === "approved")) throw new TypeError("Invalid test eligibility");
      const value = {id, title: record.title!, type, status: record.status!,
        method: test ? record.method! : null, level: test ? record.level! : null,
        eligible: test ? link.eligible! : null, ...(this.owners.size && {source: this.owner(id)})};
      const visible = targetFields.every(key => !filters[key].length || filters[key].includes(text(value[key])));
      yield {target: {position: targetPosition, value}, visible};
    }
  }

  async countTargets(row: Row) {
    let count = 0;
    for await (const _ of this.reader.rows(this.selection.matrix === ALLOCATION ? "allocates" : "verifies", row.position)) count++;
    return count;
  }
}

function rowWire(row: Row, count: number): JsonObject {
  return {id: row.record.id!, title: row.record.title!, status: row.record.status!,
    assessed: row.fact.assessed!, direct_covered: row.fact.direct_covered!,
    descendant_coverage: row.fact.descendant_coverage!, target_count: numeric(count)};
}

function guard(value: string) {
  return /^['\p{Cc}]/u.test(value) || /^[\p{White_Space}\p{Cc}]*[=+@-]/u.test(value)
    ? "'" + value : value;
}
function csv(cells: readonly (JsonValue | undefined)[]) {
  return cells.map(value => '"' + (value == null ? "" : value instanceof JsonNumber ? value.token :
    String(value)).replaceAll('"', '""') + '"').join(",") + "\n";
}

async function makeBlob(projection: Projection, metadata: JsonObject, format: "csv" | "json",
                        signal: AbortSignal, expectedRows: number, expectedTargets: number) {
  const chunks: BlobPart[] = [];
  let pending = "";
  function emit(value: string) {
    signal.throwIfAborted();
    if (pending.length + value.length > 256 * 1024 && pending) {
      chunks.push(encoder.encode(pending));
      pending = "";
    }
    pending += value;
  }
  const fields = Object.keys(metadata).sort(order);
  if (format === "csv") emit(csv(HEADER) + csv(["metadata", json(metadata), ...Array<string>(17).fill("")]));
  else emit("{" + fields.filter(key => key < "requirements").map(key => json(key) + ":" + json(metadata[key]!)).join(",")
      + ',"requirements":[');
  let rows = 0, targets = 0;
  for await (const row of projection.population()) {
    if (!projection.show(row)) continue;
    const count = await projection.countTargets(row);
    const record = rowWire(row, count);
    const descendants = object(record.descendant_coverage);
    const prefix = ["relationship", "", record.id, guard(text(record.title)), record.status, record.assessed,
      record.direct_covered, descendants.covered, descendants.assessed, descendants.percent, record.target_count];
    const keys = Object.keys(record).sort(order);
    if (format === "json") emit((rows ? "," : "") + "{" + keys.filter(key => key < "targets")
      .map(key => json(key) + ":" + json(record[key]!)).join(",") + ',"targets":[');
    let shown = 0, actual = 0;
    for await (const {target, visible} of projection.targets(row.position)) {
      actual++;
      if (!visible) continue;
      const item = target.value;
      if (format === "csv") emit(csv([...prefix, "visible", item.id, guard(text(item.title)), item.type,
        item.status, item.method, item.level, item.eligible]));
      else emit((shown ? "," : "") + json(item));
      shown++;
    }
    if (format === "json") emit('],' + keys.filter(key => key > "targets")
      .map(key => json(key) + ":" + json(record[key]!)).join(",") + "}");
    else if (!shown) emit(csv([...prefix, count ? "hidden" : "absent", ...Array<string>(7).fill("")]));
    if (actual !== count) throw new TypeError("Incomplete target export");
    rows++;
    targets += shown;
  }
  if (rows !== expectedRows || targets !== expectedTargets) throw new TypeError("Incomplete matrix export");
  if (format === "json") emit("]," + fields.filter(key => key > "requirements")
    .map(key => json(key) + ":" + json(metadata[key]!)).join(",") + "}\n");
  if (pending) chunks.push(encoder.encode(pending));
  const result = new Blob(chunks, {type: format === "json" ? "application/json" : "text/csv;charset=utf-8"});
  chunks.length = 0;
  signal.throwIfAborted();
  return result;
}

function heading(value: JsonObject) {
  const percent = value.percent;
  return percent === null ? "Not applicable" : `${ordinal(value.covered)}/${ordinal(value.assessed)} (${text(percent)}%)`;
}

async function federationBlob(projection: Projection, metadata: JsonObject, format: "csv" | "json",
                              signal: AbortSignal, pairs: JsonObject[], expectedRows: number, expectedTargets: number) {
  const grouped = metadata.matrix === SOURCE;
  const requirements: JsonObject[] = [];
  let visibleTargets = 0;
  if (!grouped) {
    for await (const row of projection.population()) {
      signal.throwIfAborted();
      if (!projection.show(row)) continue;
      const count = await projection.countTargets(row);
      const targets: JsonObject[] = [];
      for await (const {target, visible} of projection.targets(row.position)) {
        if (visible) targets.push(target.value);
      }
      visibleTargets += targets.length;
      requirements.push({...rowWire(row, count), source: projection.owner(text(row.record.id)), targets});
    }
    if (requirements.length !== expectedRows || visibleTargets !== expectedTargets) {
      throw new TypeError("Incomplete matrix export");
    }
  }
  signal.throwIfAborted();
  if (format === "json") {
    return new Blob([encoder.encode(json({...metadata, source_pairs: grouped ? pairs : null,
      requirements: grouped ? null : requirements, observed_requirements: null}) + "\n")], {type: "application/json"});
  }
  const state = [metadata.context, "success", "true", "authoritative", "authoritative"];
  const total = grouped ? pairs.length : requirements.reduce((n, row) => n + Math.max((row.targets as JsonObject[]).length, 1), 0);
  const prefix = ["0.2", "metadata", ...state, numeric(total)];
  const parts: BlobPart[] = [csv(FEDERATED_HEADER), csv([...prefix, "", "", "", "", "", "", json(metadata)])];
  for (const pair of pairs) {
    parts.push(csv(["0.2", "source_pair", ...state, "", "", pair.requirement_source, "", pair.test_source,
      "verifies", pair.count, "{}"]));
  }
  for (const row of requirements) {
    const {targets, ...details} = row;
    const items = targets as JsonObject[];
    if (!items.length) parts.push(csv(["0.2", "requirement", ...state, "", row.id, row.source, "", "", "", "", json(details)]));
    for (const target of items) {
      parts.push(csv(["0.2", "relationship", ...state, "", row.id, row.source, target.id, target.source,
        metadata.matrix === TEST ? "verifies" : "allocated_to", "", json({requirement: details, target})]));
    }
  }
  parts.push(csv(["0.2", "end", ...state, numeric(total), "", "", "", "", "", "", ""]));
  return new Blob(parts, {type: "text/csv;charset=utf-8"});
}

function table(headers: string[]) {
  const framework = element("div");
  framework.className = "table-scroll";
  const table = element("table"), head = element("thead"), labels = element("tr"), body = element("tbody");
  for (const label of headers) {
    const th = element("th", label);
    th.scope = "col";
    labels.append(th);
  }
  head.append(labels);
  table.append(head, body);
  framework.append(table);
  return {framework, body};
}

function detailsForm(scope: Selection, current: URL, ownerKeys: readonly string[]) {
  const form = element("form");
  form.className = "trace-filters";
  const label = (name: string, control: HTMLElement) => {
    const group = element("label", name + " ");
    group.append(control);
    return group;
  };
  const matrix = element("select");
  for (const [value, name] of [[TEST, "Requirement to test"], [ALLOCATION, "Requirement to allocation"]]) {
    const option = element("option", name);
    option.value = value!;
    matrix.append(option);
  }
  if (ownerKeys.length) {
    const option = element("option", "Source verification"); option.value = SOURCE;
    matrix.append(option);
  }
  matrix.value = scope.matrix;
  const id = element("input"), expand = element("input"), query = element("input");
  id.value = scope.scope.id ?? "";
  expand.type = "checkbox"; expand.checked = scope.scope.include_descendants;
  query.type = "search"; query.value = scope.scope.rows.search ?? "";
  form.append(label("Matrix", matrix), label("Artifact ID", id), label("Include descendants", expand),
              label("Search requirements", query));
  const ownerSelect = element("select");
  if (ownerKeys.length) {
    ownerSelect.multiple = true;
    for (const key of ownerKeys) {
      const option = element("option", key);
      option.value = key;
      option.selected = scope.scope.sources?.includes(key) ?? false;
      ownerSelect.append(option);
    }
    form.append(label("Requirement sources", ownerSelect));
  }
  const more = element("details"), summary = element("summary", "Population, row and target filters");
  more.append(summary);
  const fields = new Map<string, HTMLTextAreaElement>();
  function add(name: string, field: string, values: string[]) {
    const control = element("textarea");
    control.rows = 2;
    control.value = values.join("\n");
    fields.set(field, control);
    more.append(label(name + " (one value per line)", control));
  }
  const tags = element("textarea");
  tags.rows = 3;
  tags.value = JSON.stringify(scope.scope.population.tag, null, 2);
  const tagHint = element("p", 'Enter quoted tags in a JSON array, for example ["alpha", "beta"]. Use \\n for a line break.');
  tagHint.id = "trace-tags-hint";
  tags.setAttribute("aria-describedby", tagHint.id);
  for (const field of populationFields) {
    if (field === "tag") more.append(label("Tags (JSON array)", tags), tagHint);
    else add(field.replaceAll("_", " "), field, scope.scope.population[field]);
  }
  add("Requirement lifecycle", "row.status", scope.scope.rows.status);
  add("Direct coverage", "row.coverage", scope.scope.rows.coverage);
  for (const field of targetFields) add("Target " + field, "target." + field, scope.scope.targets[field]);
  form.append(more);
  const submit = element("button", "Apply scope");
  submit.type = "submit";
  const reset = element("a", "Reset scope");
  reset.href = current.pathname;
  form.append(submit, reset);
  const parameters = () => {
    const result = new URLSearchParams();
    if (matrix.value !== TEST) result.set("matrix", matrix.value);
    for (const option of Array.from(ownerSelect.selectedOptions)) result.append("source", option.value);
    if (id.value) result.set("id", id.value);
    if (expand.checked) result.set("include_descendants", "true");
    if (query.value.trim()) result.set("q", query.value.trim());
    const tagValues: unknown = JSON.parse(tags.value);
    if (!Array.isArray(tagValues) ||
        !tagValues.every(tag => typeof tag === "string" && !/\p{Cs}/u.test(tag))) {
      throw new TypeError("Expected a JSON array of tags");
    }
    for (const tag of tagValues) result.append("tag", tag);
    for (const [field, control] of fields) {
      for (const value of control.value.split("\n")) if (value) result.append(field, value);
    }
    return result;
  };
  return {form, parameters};
}

export function traceabilityView(parent: HTMLElement, data: PortalData, current: URL,
                                 artifact: (id: string) => string, toolVersion: string, size: number) {
  const provenance = object(object(data.bootstrap.facts).provenance);
  const owners = new Map<string, string>();
  const ownerKeys: string[] = [];
  const federated = ["0.3", "0.5", "0.7"].includes(String(data.bootstrap.schema_version));
  if (federated && Array.isArray(provenance.sources)) {
    for (const source of provenance.sources.map(object)) {
      const key = text(source.key);
      ownerKeys.push(key);
      for (const namespace of strings(source.namespaces)) owners.set(namespace, key);
    }
  }
  const global = object(data.bootstrap.global_coverage);
  let initial: Selection;
  let invalid = false;
  try { initial = parseScope(current.searchParams, ownerKeys); }
  catch { initial = parseScope(new URLSearchParams(), ownerKeys); invalid = true; }
  const {form, parameters} = detailsForm(initial, current, ownerKeys);
  const message = status(), content = element("section");
  const downloads = element("div"), activity = status();
  const sorter = element("select");
  sorter.setAttribute("aria-label", "Row order");
  for (const name of ["Artifact ID", "Title", "Title descending"]) {
    const option = element("option", name);
    sorter.append(option);
  }
  const controls = element("div");
  controls.className = "trace-actions";
  const csvButton = action("Prepare CSV", "download"), jsonButton = action("Prepare JSON", "download");
  controls.append(sorter, csvButton, jsonButton, downloads, activity);
  parent.replaceChildren(form, message, controls, content);
  const pageSize = Math.min(100, size || 50);
  let request: AbortController | undefined;
  let download: string | undefined;
  function revoke() {
    if (download) URL.revokeObjectURL(download);
    download = undefined;
    downloads.replaceChildren();
  }
  function cancel() {
    request?.abort();
    revoke();
    csvButton.disabled = jsonButton.disabled = true;
    activity.textContent = "";
  }
  window.addEventListener("pagehide", cancel, {once: true});

  type PageRow = {row: Row; id: string; title: string; visible: number; count: number; targets: Target[]};
  const link = (id: string, label = id) => {
    const anchor = element("a", label);
    anchor.href = artifact(id);
    return anchor;
  };
  let selection = initial;
  type SortKey = Pick<PageRow, "id" | "title">;
  let cursors: SortKey[] = [];
  let cross = false;

  async function renderPage() {
    cancel();
    const controller = new AbortController();
    request = controller;
    const signal = controller.signal;
    content.replaceChildren();
    message.textContent = "Reading verified traceability data…";
    const orderedBy = (left: SortKey, right: SortKey) =>
      (sorter.value === "Artifact ID" ? 0 : order(left.title, right.title) *
        (sorter.value === "Title descending" ? -1 : 1)) || order(left.id, right.id);
    const after = cursors.at(-1);
    try {
      const projection = new Projection(new TraceReader(data, signal), selection, owners);
      await projection.open();
      const coverage = new Coverage();
      const rows: PageRow[] = [], crossRows: PageRow[] = [];
      const axes = new Map<number, Target>();
      const pairs = new Map<string, number>();
      let count = 0, seenAfter = 0, targetCount = 0, axesOverflow = false;
      for await (const row of projection.population()) {
        coverage.count(row);
        if (selection.matrix === SOURCE) {
          for await (const {target} of projection.targets(row.position)) {
            if (target.value.eligible) {
              const key = projection.owner(text(row.record.id)) + " " + text(target.value.source);
              pairs.set(key, (pairs.get(key) ?? 0) + 1);
            }
          }
          count++;
          continue;
        }
        if (!projection.show(row)) continue;
        count++;
        const entry: PageRow = {
          row: {...row, record: {id: row.record.id!, title: row.record.title!, status: row.record.status!}},
          id: text(row.record.id), title: text(row.record.title), visible: 0, count: 0, targets: [],
        };
        const meetsCursor = !after || orderedBy(entry, after) > 0;
        if (meetsCursor) seenAfter++;
        const keep = meetsCursor && (rows.length < pageSize || orderedBy(entry, rows.at(-1)!) < 0);
        const keepCross = count <= 100 && !axesOverflow;
        for await (const {target, visible} of projection.targets(row.position)) {
          entry.count++;
          if (!visible) continue;
          entry.visible++;
          targetCount++;
          if (!axesOverflow && !axes.has(target.position)) {
            if (axes.size === 50) axesOverflow = true;
            else axes.set(target.position, target);
          }
          if ((keep || keepCross) && entry.targets.length < 50) entry.targets.push(target);
        }
        if (keep) {
          rows.push(entry);
          rows.sort(orderedBy);
          if (rows.length > pageSize) rows.pop();
        }
        if (keepCross) crossRows.push(entry);
      }
      signal.throwIfAborted();
      const scoped = coverage.wire();
      message.textContent = `Global coverage ${heading(global)} · Scoped coverage ${heading(scoped)} · ${count} visible requirements`;
      const sourcePairs = [...pairs].sort(([a], [b]) => order(a, b)).map(([key, count]) => {
        const [requirement_source, test_source] = key.split(" ");
        return {requirement_source: requirement_source!, test_source: test_source!, count: numeric(count)};
      });
      const metadata: JsonObject = {traceability_version: federated ? "0.2" : "0.1", tool_version: toolVersion,
        project: provenance.project!, sources: provenance.sources!, matrix: selection.matrix,
        scope: selection.scope, global_coverage: global, scoped_coverage: scoped,
        ...(federated && {context: "federated-project", outcome: "success", reason: null,
          collection_complete: true, projection: "authoritative", coverage: "authoritative",
          requirement_owners: selection.scope.sources?.length ? selection.scope.sources : ownerKeys,
          target_owners: ownerKeys})};
      const showCross = action(cross ? "List view" : "Cross-matrix", "list-checks");
      showCross.disabled = !cross && (count > 100 || axesOverflow);
      showCross.addEventListener("click", () => { cross = !cross; void renderPage(); });
      if (selection.matrix !== SOURCE) content.append(showCross);
      if (selection.matrix !== SOURCE && (count > 100 || axesOverflow)) {
        content.append(element("p", "Cross-matrix is limited to 100 requirements and 50 visible targets. The list and exports remain available."));
      }

      function targetDialog(entry: PageRow) {
        const dialog = element("dialog"), close = action("Close", "x"), next = action("Next targets", "chevron-right"),
          previous = action("Previous targets", "chevron-left");
        const list = element("ul"), live = status();
        const loading = new AbortController();
        const reader = new TraceReader(data, loading.signal);
        const targets = new Projection(reader, selection, owners);
        let start = 0;
        async function renderTargets(initialize = false) {
          next.disabled = previous.disabled = true;
          live.textContent = "Reading verified targets…";
          try {
            if (initialize) await reader.open();
            let at = 0;
            const children: HTMLElement[] = [];
            for await (const {target, visible} of targets.targets(entry.row.position)) {
              if (!visible) continue;
              if (at++ < start) continue;
              const item = element("li");
              item.append(link(text(target.value.id), text(target.value.title)));
              children.push(item);
              if (children.length === 50) break;
            }
            if (!dialog.open || loading.signal.aborted) return;
            list.replaceChildren(...children);
            live.textContent = `Targets ${start + 1}–${start + children.length} of ${entry.visible}`;
          } catch {
            if (!dialog.open || loading.signal.aborted) return;
            list.replaceChildren();
            live.textContent = "Targets are unavailable.";
          } finally {
            if (dialog.open && !loading.signal.aborted) {
              next.disabled = start + 50 >= entry.visible;
              previous.disabled = !start;
            }
          }
        }
        function dispose() {
          signal.removeEventListener("abort", dismiss);
          loading.abort();
          dialog.remove();
        }
        function dismiss() {
          dialog.close();
          dispose();
        }
        next.addEventListener("click", () => { start += 50; void renderTargets(); });
        previous.addEventListener("click", () => { start -= 50; void renderTargets(); });
        close.addEventListener("click", dismiss);
        dialog.addEventListener("close", dispose, {once: true});
        signal.addEventListener("abort", dismiss, {once: true});
        dialog.setAttribute("aria-label", `Targets for ${entry.id}`);
        dialog.append(close, live, list, previous, next);
        document.body.append(dialog);
        dialog.showModal();
        void renderTargets(true);
      }

      if (selection.matrix === SOURCE) {
        const view = table(["Requirement source", "Test source", "Eligible direct links"]);
        for (const pair of sourcePairs) {
          const tr = element("tr");
          tr.append(element("td", pair.requirement_source), element("td", pair.test_source),
            element("td", pair.count.token));
          view.body.append(tr);
        }
        content.append(view.framework);
      } else if (cross && count <= 100 && !axesOverflow) {
        const targets = [...axes.values()].sort((a, b) => a.position - b.position);
        const view = table(["Requirement", ...targets.map(target => text(target.value.id))]);
        for (const entry of crossRows.sort(orderedBy)) {
          const tr = element("tr"), caption = element("th");
          caption.scope = "row";
          caption.append(link(entry.id));
          if (federated) caption.append(element("small", projection.owner(entry.id)));
          tr.append(caption);
          const linked = new Set(entry.targets.map(target => target.position));
          for (const target of targets) tr.append(element("td", linked.has(target.position) ? "Linked" : "—"));
          view.body.append(tr);
        }
        content.append(view.framework);
      } else {
        const view = table(["Requirement", "Lifecycle", "Direct coverage", "Descendant coverage", "Targets"]);
        for (const entry of rows) {
          const tr = element("tr"), caption = element("th"), cell = element("td");
          caption.scope = "row";
          caption.append(link(entry.id, `${entry.id} · ${entry.title}`));
          if (!entry.visible) cell.textContent = entry.count ? "All direct targets hidden" : "No direct targets";
          else {
            const list = element("ul");
            for (const {value} of entry.targets.slice(0, 5)) {
              const item = element("li");
              item.append(link(text(value.id)), ` · ${text(value.title)} · ${text(value.status)}`);
              if (value.method) item.append(` · ${text(value.method)} / ${text(value.level)} · ${value.eligible ? "eligible" : "ineligible"}`);
              if (value.source) item.append(" · " + text(value.source));
              list.append(item);
            }
            cell.append(list);
            if (entry.visible > 5) {
              const button = action(`View all ${entry.visible} targets`, "list-checks");
              button.addEventListener("click", () => targetDialog(entry));
              cell.append(button);
            }
          }
          tr.append(caption, element("td", text(entry.row.record.status)),
            element("td", entry.row.fact.direct_covered ? "Covered" : "Uncovered"),
            element("td", heading(object(entry.row.fact.descendant_coverage))), cell);
          view.body.append(tr);
        }
        content.append(view.framework);
        if (!count) content.append(element("p", "No requirements match this scope."));
        const previous = action("Previous page", "chevron-left"), next = action("Next page", "chevron-right");
        previous.disabled = !cursors.length;
        next.disabled = seenAfter <= pageSize;
        previous.addEventListener("click", () => { cursors.pop(); void renderPage(); });
        next.addEventListener("click", () => { const {id, title} = rows.at(-1)!; cursors.push({id, title}); void renderPage(); });
        content.append(previous, element("span", ` Page ${cursors.length + 1} `), next);
      }

      csvButton.disabled = jsonButton.disabled = false;
      async function prepare(format: "csv" | "json") {
        revoke();
        csvButton.disabled = jsonButton.disabled = true;
        activity.textContent = "Preparing complete download…";
        try {
          const exporter = new Projection(new TraceReader(data, signal), selection, owners);
          await exporter.open();
          const blob = federated
            ? await federationBlob(exporter, metadata, format, signal, sourcePairs, count, targetCount)
            : await makeBlob(exporter, metadata, format, signal, count, targetCount);
          signal.throwIfAborted();
          download = URL.createObjectURL(blob);
          const ready = element("a", `Download ${format.toUpperCase()}`);
          ready.href = download;
          ready.download = `traceability.${format}`;
          downloads.append(ready);
          activity.textContent = "Download ready.";
        } catch { if (!signal.aborted) activity.textContent = "Download is unavailable."; }
        finally { if (!signal.aborted) csvButton.disabled = jsonButton.disabled = false; }
      }
      csvButton.onclick = () => { void prepare("csv"); };
      jsonButton.onclick = () => { void prepare("json"); };
    } catch (error) {
      if (!signal.aborted) {
        content.replaceChildren();
        message.textContent = error instanceof Error && error.message === "Selected artifact was not found"
          ? error.message : "Traceability data is unavailable.";
      }
    }
  }

  form.addEventListener("submit", event => {
    event.preventDefault();
    try {
      const values = parameters();
      selection = parseScope(values, ownerKeys);
      history.replaceState(null, "", current.pathname + (values.size ? "?" + String(values) : ""));
      cursors = []; cross = false;
      void renderPage();
    } catch {
      cancel(); content.replaceChildren(); message.textContent = "Invalid traceability scope or filters.";
    }
  });
  sorter.addEventListener("change", () => { cursors = []; void renderPage(); });
  if (invalid) {
    cancel(); message.textContent = "Invalid traceability scope or filters.";
  } else void renderPage();
}
