import { array, hexadecimal, integer, keys, object, reference } from "./bootstrap.ts";
import type { openPortalData, ShardReference } from "./bootstrap.ts";
import type { JsonObject, JsonValue } from "./canonical.ts";

export type PortalData = Awaited<ReturnType<typeof openPortalData>>;
const LANES = ["records", "requirement", "verifies", "allocates", "scopes", "descendants"] as const;
type Lane = (typeof LANES)[number];
const LIMIT = 100 * 1024 * 1024;
const CACHE_BYTES = 8 * 1024 * 1024;
type Key = [number, number];
type Range = {lane: Lane; first: Key; last: Key};
export const ordinal = (value: JsonValue | undefined) => integer(value, LIMIT, 0);
export const text = (value: JsonValue | undefined) => {
  if (typeof value !== "string") throw new TypeError("Expected text in traceability data");
  return value;
};
const compare = (a: Key, b: Key) => a[0] - b[0] || a[1] - b[1];

function pair(value: JsonValue | undefined): Key {
  const values = array(value);
  if (values.length !== 2) throw new TypeError("Invalid traceability key");
  return [ordinal(values[0]), ordinal(values[1])];
}

const ROW_KEYS: Record<Lane, [string, string?]> = {
  records: ["ordinal"], requirement: ["ordinal"], verifies: ["requirement", "test"],
  allocates: ["requirement", "target"], scopes: ["artifact", "seed"], descendants: ["parent", "child"],
};

function rowKey(lane: Lane, row: JsonObject): Key {
  const [first, second] = ROW_KEYS[lane];
  return [ordinal(row[first]), second ? ordinal(row[second]) : 0];
}

export class TraceReader {
  private cache = new Map<string, {size: number; document: JsonObject}>();
  private bytes = 0;
  private directory = new Map<string, ShardReference>();
  private artifactCache: {ref: ShardReference; document: JsonObject} | undefined;

  constructor(private data: PortalData, private signal: AbortSignal) {}

  async open() {
    const seen = new Set<string>();
    const visit = async (rows: readonly ShardReference[]) => {
      for (const ref of rows) {
        this.signal.throwIfAborted();
        if (seen.has(ref.path)) throw new TypeError("Repeated portal data directory item");
        seen.add(ref.path);
        if (ref.kind === "directory") await visit(this.data.children(await this.data.shard(ref, this.signal)));
        else if (ref.kind === "artifact" || ref.kind === "assembly") this.directory.set(ref.path, ref);
      }
    };
    await visit(this.data.directory);
  }

  private async shard(ref: JsonObject, kind: "traceability-index" | "traceability") {
    this.signal.throwIfAborted();
    const digest = hexadecimal(ref.sha256);
    const size = integer(ref.size, 16 * 1024 * 1024);
    if (ref.path !== `trace/${digest}.json`) throw new TypeError("Invalid traceability path");
    const key = `${kind}/${digest}/${size}`;
    const cached = this.cache.get(key);
    if (cached) {
      this.cache.delete(key);
      this.cache.set(key, cached);
      return cached.document;
    }
    while (this.cache.size && this.bytes + size > CACHE_BYTES) {
      const oldest = this.cache.keys().next().value!;
      this.bytes -= this.cache.get(oldest)!.size;
      this.cache.delete(oldest);
    }
    const document = await this.data.traceShard(ref, kind, this.signal);
    this.signal.throwIfAborted();
    if (size <= CACHE_BYTES) {
      this.cache.set(key, {size, document});
      this.bytes += size;
    }
    return document;
  }

  async *rows(lane: Lane, exact?: number): AsyncGenerator<JsonObject> {
    const reader = this;
    const visited = new Set<string>();
    async function* scan(ref: JsonObject, parent?: Range): AsyncGenerator<JsonObject> {
      const path = text(ref.path);
      if (visited.has(path)) throw new TypeError("Repeated traceability index");
      visited.add(path);
      const index = await reader.shard(ref, "traceability-index");
      const leaves = array(index.partitions), children = array(index.children);
      if (leaves.length && children.length) throw new TypeError("Mixed traceability index children");
      const entries = (leaves.length ? leaves : children).map(value => {
        const node = object(value);
        keys(node, ["path", "sha256", "size", "lane", "first", "last"]);
        const name = node.lane as Lane;
        const first = pair(node.first), last = pair(node.last);
        if (!LANES.includes(name) || compare(first, last) > 0) throw new TypeError("Invalid traceability range");
        return {node, lane: name, first, last};
      });
      if (parent && (!entries.length || entries.some(entry => entry.lane !== parent.lane) ||
          compare(entries[0]!.first, parent.first) || compare(entries.at(-1)!.last, parent.last))) {
        throw new TypeError("Traceability child range changed");
      }
      let prior: Range | undefined;
      for (const entry of entries) {
        if (prior && (LANES.indexOf(prior.lane) > LANES.indexOf(entry.lane) ||
            prior.lane === entry.lane && compare(prior.last, entry.first) >= 0)) {
          throw new TypeError("Unordered traceability ranges");
        }
        prior = entry;
      }
      for (const entry of entries) {
        if (entry.lane !== lane || (exact !== undefined && (exact < entry.first[0] || exact > entry.last[0]))) continue;
        if (children.length) {
          yield* scan(entry.node, entry);
          continue;
        }
        const leaf = await reader.shard(entry.node, "traceability");
        const rows = array(leaf.rows);
        if (leaf.lane !== lane || !rows.length || compare(rowKey(lane, object(rows[0])), entry.first) ||
            compare(rowKey(lane, object(rows.at(-1))), entry.last)) {
          throw new TypeError("Traceability leaf range changed");
        }
        let previous: Key | undefined;
        for (const item of rows) {
          reader.signal.throwIfAborted();
          const row = object(item), key = rowKey(lane, row);
          if (previous && compare(previous, key) >= 0) throw new TypeError("Unordered traceability leaf");
          previous = key;
          if (exact === undefined || key[0] === exact) yield row;
        }
      }
    }
    const root = object(this.data.bootstrap.traceability_index);
    keys(root, ["path", "size", "sha256"]);
    yield* scan(root);
  }

  async artifact(position: number): Promise<JsonObject> {
    let locator: JsonObject | undefined;
    for await (const row of this.rows("records", position)) locator = row;
    if (!locator) throw new TypeError("Artifact locator missing");
    return this.fromLocator(locator);
  }

  async fromLocator(locator: JsonObject): Promise<JsonObject> {
    this.signal.throwIfAborted();
    const ref = reference(object(locator.artifact));
    const authority = this.directory.get(ref.path);
    if (!authority || ref.kind !== authority.kind || ref.sha256 !== authority.sha256 || ref.size !== authority.size) {
      throw new TypeError("Artifact locator does not match the directory");
    }
    if (this.artifactCache?.ref !== authority) {
      this.artifactCache = undefined;
      const document = await (ref.kind === "assembly" ? this.data.assemble(ref, this.signal)
        : this.data.shard(ref, this.signal));
      this.signal.throwIfAborted();
      if (document.kind !== "artifact") throw new TypeError("Locator does not point to an artifact");
      this.artifactCache = {ref: authority, document};
    }
    const records = array(this.artifactCache.document.records);
    const slot = ordinal(locator.slot);
    if (ref.kind === "assembly" && (slot !== 0 || records.length !== 1)) {
      throw new TypeError("Invalid assembled artifact slot");
    }
    return object(object(records[slot]).record);
  }

  async find(id: string) {
    // IDs are canonically ordered, so a failed lookup can stop at the first larger ID.
    let previous = "";
    let position = 0;
    for await (const locator of this.rows("records")) {
      if (ordinal(locator.ordinal) !== position++) throw new TypeError("Noncontiguous artifact ordinals");
      const record = await this.fromLocator(locator);
      const identity = text(record.id);
      if (identity <= previous) throw new TypeError("Unordered artifact identity");
      previous = identity;
      if (identity === id) return {position: ordinal(locator.ordinal), record};
      if (identity > id) break;
    }
    return undefined;
  }
}
