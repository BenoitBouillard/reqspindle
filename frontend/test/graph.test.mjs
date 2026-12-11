/** RSP-TST-043 directed reachability and traversal budgets. */
import assert from "node:assert/strict";
import { test } from "node:test";

import { explore } from "../src/graph.ts";

const parent = (source, target) => ({source, type: "derives_from", target});
const diamond = [parent("B", "A"), parent("C", "A"), parent("D", "B"), parent("D", "C"),
  parent("F", "E"), {source: "D", type: "allocated_to", target: "G"}];

test("directed diamond, shared descendants, filter and disjoint roots", () => {
  const view = (roots, direction, depth, closed = [], type = "derives_from") =>
    explore(diamond, roots, direction, depth, type, new Set(closed));
  assert.deepEqual(view(["A"], "incoming", 1).nodes, ["A", "B", "C"]);
  assert.deepEqual(view(["A"], "incoming", 2).edges, diamond.slice(0, 4));
  assert.deepEqual(view(["A"], "incoming", 3, ["B"]).edges, [diamond[0], diamond[1], diamond[3]]);
  assert.deepEqual(view(["A", "E"], "incoming", 2).nodes, ["A", "E", "B", "C", "F", "D"]);
  assert.deepEqual(view(["D"], "outgoing", 1, [], "allocated_to").edges, [diamond[5]]);
  assert.equal(view(["A"], "both", 2).partial, false);
});

test("node, edge and examination limits report partial results", () => {
  const wide = Array.from({length: 701}, (_, index) => parent(String(index), "root"));
  const nodes = explore(wide, ["root"], "incoming", 1, "", new Set());
  assert.equal(nodes.nodes.length, 200);
  assert(nodes.partial);
  const dense = Array.from({length: 800}, (_, index) => parent(String(index % 70), "root"));
  const edges = explore(dense, ["root"], "incoming", 1, "", new Set());
  assert.equal(edges.edges.length, 500);
  assert(edges.partial);
  const remote = Array.from({length: 50_001}, (_, index) => parent(String(index), "unrelated"));
  assert(explore(remote, ["isolated"], "incoming", 1, "", new Set()).partial);
});
