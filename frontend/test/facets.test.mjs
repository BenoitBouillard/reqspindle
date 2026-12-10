import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import { catalogueState, diagnosticOutcome, existsInScope, facetAnd, facetNot, facetOr } from "../src/facets.ts";

test("the approved five-state truth tables cover every ordered pair", () => {
  const fixtures = new URL("../../docs/planning/m3-implementation/fixtures/facet-vectors.json", import.meta.url);
  const vectors = JSON.parse(readFileSync(fixtures, "utf8"));
  for (const [i, left] of vectors.order.entries()) {
    assert.equal(facetNot(left), vectors.not[i]);
    for (const [j, right] of vectors.order.entries()) {
      assert.equal(facetOr([left, right]), vectors.or[i][j]);
      assert.equal(facetAnd([left, right]), vectors.and[i][j]);
    }
  }
  assert.equal(catalogueState(undefined, [[], []]), "M");
  assert.equal(catalogueState("M", [["N", "M"], ["A"]]), "A");
});

test("scoped diagnostics preserve uncertainty and outcome applicability", () => {
  assert.equal(existsInScope(["M"], "partial"), "M");
  assert.equal(existsInScope([], "complete"), "N");
  assert.equal(existsInScope(["N"], "partial"), "U");
  assert.equal(existsInScope(["N"], "unavailable"), "X");
  assert.equal(existsInScope(["A"], "complete"), "A");
  const absent = { kind: "known", value: undefined };
  assert.equal(diagnosticOutcome("no_outcome", absent), "M");
  assert.equal(diagnosticOutcome("violated", absent), "A");
  assert.equal(diagnosticOutcome("waived", { kind: "unknown" }), "U");
});
