import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import test from "node:test";

import { canonicalJson, readJson } from "../src/canonical.ts";

function fixture(name) {
  const parent = "../../docs/planning/m3-implementation/fixtures/";
  return readJson(readFileSync(new URL(parent + name, import.meta.url)));
}

function digest(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}

test("CT-06 and DET-02 literal preimages and digests", () => {
  for (const row of fixture("canonical-vectors.json")) {
    const actual = row.raw_utf8 === undefined ? canonicalJson(row.value) : Buffer.from(row.raw_utf8);
    assert.equal(Buffer.from(actual).toString("utf8"), row.canonical_utf8 ?? row.raw_utf8, row.name);
    assert.equal(digest(actual), row.expected_sha256, row.name);
  }
  assert.deepEqual(canonicalJson(readJson(Buffer.from('{"z":0,"a":1}'))),
                   canonicalJson(readJson(Buffer.from('{"a":1,"z":0}'))));
});

test("strict UTF-8 and exact canonical number tokens", () => {
  const rows = fixture("canonical-lexemes.json");
  for (const row of rows) {
    const raw = Buffer.from(row.input_hex, "hex");
    if (row.expected === null) {
      assert.throws(() => readJson(raw), row.id);
    } else {
      const encoded = canonicalJson(readJson(raw));
      assert.equal(Buffer.from(encoded).toString("utf8"), row.expected, row.id);
      assert.equal(digest(encoded), row.sha256, row.id);
    }
  }
});

test("decoded values are owned, immutable, and keep every JSON key", () => {
  const record = readJson(Buffer.from('{"a":[1],"__proto__":{"b":2}}'));
  assert.throws(() => record.a.push(null), TypeError);
  assert.throws(() => { record.__proto__.b = null; }, TypeError);
  assert.equal(Buffer.from(canonicalJson(record)).toString(), '{"__proto__":{"b":2},"a":[1]}\n');
});

test("assembled strings remain readable above the regexp stack limit", () => {
  const body = "\u0001".repeat(3 * 1024 * 1024);
  const bytes = Buffer.from(JSON.stringify({body}) + "\n");
  assert.ok(bytes.length > 16 * 1024 * 1024);
  const result = readJson(bytes);
  assert.equal(result.body, body);
  assert.deepEqual(Buffer.from(canonicalJson(result)), bytes);
});
