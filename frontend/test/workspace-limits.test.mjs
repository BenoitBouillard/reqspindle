import assert from "node:assert/strict";
import test from "node:test";

import { readJson } from "../src/canonical.ts";
import { PACKAGE_LIMITS, WORKSPACE_LIMITS } from "../src/workspace/limits.ts";

const bytes = value => Buffer.from(JSON.stringify(value));

test("QA-05 admits exactly 400,000 lexical tokens and rejects the adjacent case", () => {
  const values = Array.from({ length: 40_000 }, () => [0, 0, 0, 0]);
  assert.throws(() => readJson(bytes(values), PACKAGE_LIMITS), /token budget/u);
  values[0] = [0];
  values[1][0] = {};
  assert.equal(readJson(bytes({ x: values }), PACKAGE_LIMITS).x.length, 40_000);
});

test("personal JSON checks depth, UTF-8 bytes and prototype keys before admission", () => {
  const nested = depth => Buffer.from("[".repeat(depth) + "0" + "]".repeat(depth));
  assert.doesNotThrow(() => readJson(nested(48), PACKAGE_LIMITS));
  assert.throws(() => readJson(nested(49), PACKAGE_LIMITS), /depth budget/u);
  assert.throws(() => readJson(nested(48), WORKSPACE_LIMITS), /depth budget/u);
  assert.doesNotThrow(() => readJson(bytes("é".repeat(32_768)), PACKAGE_LIMITS));
  assert.throws(() => readJson(bytes("é".repeat(32_769)), PACKAGE_LIMITS), /string budget/u);
  assert.throws(() => readJson(Buffer.from('{"__pr\\u006fto__":0}'), PACKAGE_LIMITS), /Unsafe/u);
});
