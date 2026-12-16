/** Same-origin, digest-bound admission for versioned portal data. */

import { sha256 } from "@noble/hashes/sha2.js";
import { bytesToHex } from "@noble/hashes/utils.js";

import { canonicalJson, JsonNumber, readJson } from "./canonical.ts";
import type { JsonObject, JsonValue } from "./canonical.ts";

const BOOTSTRAP_LIMIT = 8 * 1024 * 1024;
const SHARD_LIMIT = 16 * 1024 * 1024;
const ASSEMBLY_LIMIT = 64 * 1024 * 1024;
const PART_SIZE = 1024 * 1024;
const DIGEST = /^[0-9a-f]{64}(?![\s\S])/u;
const MEMBERS = {
  directory: ["children"],
  artifact: ["records"],
  search: ["fields"],
  adjacency: ["tuples"],
  diagnostic: ["records"],
  rule: ["catalogue", "settings", "results"],
  waiver: ["declarations", "usage"],
  document: ["documents"],
  assembly: ["record_key", "row_kind", "row_size", "row_sha256", "part_count", "parts"],
} as const;

export interface BootstrapAnchor {
  readonly path: string;
  readonly sha256: string;
  readonly size: number;
  readonly generation: string;
}

export interface ShardReference {
  readonly path: string;
  readonly sha256: string;
  readonly size: number;
  readonly kind: string;
}

export function object(value: JsonValue | undefined): JsonObject {
  if (value === undefined || value === null || typeof value !== "object" || Array.isArray(value) ||
      value instanceof JsonNumber) {
    throw new TypeError("Expected portal data object");
  }
  return value as JsonObject;
}

export function keys(value: JsonObject, expected: readonly string[]): void {
  if (Object.keys(value).length !== expected.length || expected.some(key => !Object.hasOwn(value, key))) {
    throw new TypeError("Unexpected portal data fields");
  }
}

export function array(value: JsonValue | undefined): readonly JsonValue[] {
  if (!Array.isArray(value)) throw new TypeError("Expected portal data array");
  return value;
}

export function hexadecimal(value: JsonValue | undefined): string {
  if (typeof value !== "string" || !DIGEST.test(value)) throw new TypeError("Invalid portal SHA-256");
  return value;
}

export function integer(value: JsonValue | undefined, max: number, min = 1): number {
  if (!(value instanceof JsonNumber) || !/^[0-9]+$/u.test(value.token)) {
    throw new TypeError("Expected integral portal size");
  }
  const number = Number(value.token);
  if (!Number.isSafeInteger(number) || number < min || number > max) {
    throw new RangeError("Portal size outside accepted bound");
  }
  return number;
}

export function reference(value: JsonValue): ShardReference {
  const descriptor = object(value);
  keys(descriptor, ["path", "size", "sha256", "kind"]);
  const digest = hexadecimal(descriptor.sha256);
  const kind = descriptor.kind;
  if (typeof kind !== "string" || !Object.hasOwn(MEMBERS, kind) ||
      descriptor.path !== `data/${digest}.json`) throw new TypeError("Invalid canonical data path");
  return Object.freeze({ path: descriptor.path, sha256: digest,
                         kind, size: integer(descriptor.size, SHARD_LIMIT) });
}

async function verifiedBytes(url: URL, size: number, expected: string, fetcher: typeof fetch,
                             signal?: AbortSignal): Promise<Uint8Array> {
  const options: RequestInit = { mode: "same-origin", credentials: "same-origin", redirect: "error" };
  if (signal) options.signal = signal;
  const response = await fetcher(url, options);
  if (response.status !== 200 || response.url !== url.href || response.redirected || !response.body) {
    throw new TypeError("Portal data response is unavailable or redirected");
  }
  const output = new Uint8Array(size);
  const hash = sha256.create();
  const stream = response.body.getReader();
  let offset = 0;
  try {
    for (;;) {
      const part = await stream.read();
      if (part.done) break;
      if (offset + part.value.length > size) throw new RangeError("Portal data exceeds bound");
      output.set(part.value, offset);
      offset += part.value.length;
      hash.update(part.value);
    }
    if (offset !== size || bytesToHex(hash.digest()) !== expected) {
      throw new TypeError("Portal data size or digest changed");
    }
    return output;
  } finally {
    await stream.cancel().catch(() => undefined);
    stream.releaseLock();
  }
}

function dataObject(raw: Uint8Array, generation: string, kind: string, members: readonly string[], version: string): JsonObject {
  const record = object(readJson(raw));
  keys(record, ["schema_version", "generation_id", "kind", ...members]);
  if (record.schema_version !== version || record.generation_id !== generation || record.kind !== kind) {
    throw new TypeError("Portal data belongs to another generation, version or kind");
  }
  const canonical = canonicalJson(record);
  if (canonical.length !== raw.length || canonical.some((byte, index) => byte !== raw[index])) {
    throw new TypeError("Portal data has noncanonical encoding");
  }
  return record;
}

export async function openPortalData(page: URL, anchor: BootstrapAnchor,
                                     fetcher: typeof fetch = fetch, signal?: AbortSignal) {
  hexadecimal(anchor.sha256);
  hexadecimal(anchor.generation);
  if (!Number.isSafeInteger(anchor.size) || anchor.size < 1 || anchor.size > BOOTSTRAP_LIMIT ||
      !/^(?:\.\.\/)*portal\.json(?![\s\S])/u.test(anchor.path)) {
    throw new TypeError("Invalid portal bootstrap anchor");
  }
  const url = new URL(anchor.path, page);
  if (!["http:", "https:"].includes(url.protocol) || page.origin !== url.origin) {
    throw new TypeError("Portal data requires its own HTTP origin");
  }
  const raw = await verifiedBytes(url, anchor.size, anchor.sha256, fetcher, signal);
  const declared = object(readJson(raw)).schema_version;
  if (typeof declared !== "string" || !["0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7"].includes(declared)) {
    throw new TypeError("Unsupported portal version");
  }
  const version: string = declared;
  const extra = version !== "0.1" ? ["traceability_index", "global_coverage"] : [];
  const bootstrap = dataObject(raw, anchor.generation, "bootstrap", ["mode", "facts", "directory", ...extra], version);
  if (bootstrap.mode !== "engineering" && bootstrap.mode !== "diagnostic_only") {
    throw new TypeError("Invalid portal mode");
  }
  object(bootstrap.facts);

  async function shard(row: ShardReference, abort?: AbortSignal): Promise<JsonObject> {
    hexadecimal(row.sha256);
    if (!Object.hasOwn(MEMBERS, row.kind) || row.path !== `data/${row.sha256}.json` ||
        !Number.isSafeInteger(row.size) || row.size < 1 || row.size > SHARD_LIMIT) {
      throw new TypeError("Invalid portal shard reference");
    }
    const rawShard = await verifiedBytes(new URL(row.path, url), row.size, row.sha256, fetcher, abort);
    return dataObject(rawShard, anchor.generation, row.kind, MEMBERS[row.kind as keyof typeof MEMBERS], version);
  }

  async function assemble(ref: ShardReference, abort?: AbortSignal): Promise<JsonObject> {
    if (ref.kind !== "assembly") throw new TypeError("Portal assembly unavailable");
    const descriptor = await shard(ref, abort);
    const kind = descriptor.row_kind;
    if (kind !== "artifact" && kind !== "search" && kind !== "adjacency" && kind !== "diagnostic" &&
        kind !== "rule" && kind !== "waiver" && kind !== "document") throw new TypeError("Invalid assembled shard kind");
    const size = integer(descriptor.row_size, ASSEMBLY_LIMIT, SHARD_LIMIT + 1);
    const digest = hexadecimal(descriptor.row_sha256);
    const parts = array(descriptor.parts);
    const count = integer(descriptor.part_count, ASSEMBLY_LIMIT / PART_SIZE, SHARD_LIMIT / PART_SIZE + 1);
    if (parts.length !== count || count !== Math.ceil(size / PART_SIZE)) {
      throw new TypeError("Invalid assembled shard part count");
    }
    const result = new Uint8Array(size);
    const hash = sha256.create();
    for (const [ordinal, part] of parts.entries()) {
      const entry = object(part);
      keys(entry, ["ordinal", "offset", "size", "path", "sha256"]);
      const offset = ordinal * PART_SIZE;
      const length = Math.min(PART_SIZE, size - offset);
      const path = `parts/${anchor.generation}/${digest}/${String(ordinal).padStart(2, "0")}.bin`;
      if (integer(entry.ordinal, count - 1, 0) !== ordinal ||
          integer(entry.offset, size - 1, 0) !== offset || integer(entry.size, PART_SIZE) !== length ||
          entry.path !== path) throw new TypeError("Invalid assembled shard part binding");
      const bytes = await verifiedBytes(new URL(path, url), length, hexadecimal(entry.sha256), fetcher, abort);
      result.set(bytes, offset);
      hash.update(bytes);
    }
    if (bytesToHex(hash.digest()) !== digest) throw new TypeError("Assembled portal shard digest changed");
    const document = dataObject(result, anchor.generation, kind, MEMBERS[kind], version);
    let key: string = kind === "waiver" ? "waivers" : kind;
    if (kind === "artifact" || kind === "diagnostic" || kind === "search" || kind === "adjacency" ||
        kind === "document") {
      const rows = array(document[MEMBERS[kind][0]]);
      if (rows.length !== 1) throw new TypeError("An assembled shard must hold one logical row");
      const row = object(rows[0]);
      const actual = kind === "artifact" ? object(row.record).id :
        kind === "diagnostic" ? String(integer(row.ordinal, 999, 0)) :
        kind === "search" ? row.id : kind === "document" ? `${String(row.source)}:${String(row.path)}` : row.source;
      if (typeof actual !== "string") throw new TypeError("Invalid assembled row identifier");
      key = actual;
    }
    if (descriptor.record_key !== key) throw new TypeError("Assembled row identifier changed");
    return document;

  }

  async function traceShard(row: JsonObject, kind: "traceability" | "traceability-index", abort: AbortSignal) {
    if (version === "0.1") throw new TypeError("Traceability is unavailable");
    const digest = hexadecimal(row.sha256);
    const path = `trace/${digest}.json`;
    if (row.path !== path) throw new TypeError("Invalid traceability path");
    const bytes = await verifiedBytes(new URL(path, url), integer(row.size, SHARD_LIMIT), digest, fetcher, abort);
    return dataObject(bytes, anchor.generation, kind,
      kind === "traceability" ? ["lane", "rows"] : ["partitions", "children"], version);
  }

  return Object.freeze({
    bootstrap, traceShard,
    directory: Object.freeze(array(bootstrap.directory).map(reference)),
    shard, assemble,
    children: (directory: JsonObject) => {
      if (directory.kind !== "directory" || directory.generation_id !== anchor.generation) {
        throw new TypeError("Invalid directory generation");
      }
      return Object.freeze(array(directory.children).map(reference));
    },
  });
}
