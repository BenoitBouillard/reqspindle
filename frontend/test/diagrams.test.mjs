/** RSP-TST-323: the application guard counts raw UTF-16, before native trimming. */
import assert from "node:assert/strict";
import test from "node:test";
import {checkSource, SOURCE_LIMIT} from "../src/diagrams.ts";

test("raw limit includes comments and UTF-16 surrogate pairs", () => {
  assert.doesNotThrow(() => checkSource("x".repeat(SOURCE_LIMIT)));
  assert.throws(() => checkSource("x".repeat(SOURCE_LIMIT + 1)), /UTF-16/);
  assert.doesNotThrow(() => checkSource("😀".repeat(SOURCE_LIMIT / 2)));
  assert.throws(() => checkSource("😀".repeat(SOURCE_LIMIT / 2) + "x"), /UTF-16/);
  assert.throws(() => checkSource("flowchart LR\n%%" + "comment".repeat(8000)), /limit/);
});
