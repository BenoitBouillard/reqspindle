/** RSP-TST-043 and RSP-TST-141 directed reachability and traversal budgets. */
import assert from "node:assert/strict";
import { test } from "node:test";

import { decompose, DEPTH_LIMIT, explore, OCCURRENCE_LIMIT } from "../src/graph.ts";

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

test("hierarchy occurrence omissions are explicit and use only authoritative tuples", () => {
  const edges = [];
  let previous = ["root"];
  for (let depth = 1; depth <= DEPTH_LIMIT; depth++) {
    const current = Array.from({length: 4}, (_, position) => `${depth}-${position}`);
    for (const child of current) for (const alternate of previous) edges.push(parent(child, alternate));
    previous = current;
  }
  const graph = explore(edges, ["root"], "incoming", DEPTH_LIMIT, "derives_from", new Set());
  assert.equal(graph.partial, false);
  const expanded = decompose(graph, ["root"], "incoming", DEPTH_LIMIT, false, new Set());
  assert.equal(expanded.partial, true);
  let count = 0;
  const ids = new Set(), tuples = new Set();
  function visit(rows, target) {
    for (const row of rows) {
      count++;
      ids.add(row.id);
      if (target) tuples.add(`${row.id} derives_from ${target}`);
      visit(row.children ?? [], row.id);
    }
  }
  visit(expanded.tree);
  assert.equal(count, OCCURRENCE_LIMIT);
  assert.deepEqual(new Set(expanded.nodes), ids);
  assert.deepEqual(new Set(expanded.edges.map(edge => `${edge.source} ${edge.type} ${edge.target}`)), tuples);
  const closed = decompose(graph, ["root"], "incoming", DEPTH_LIMIT, true, new Set());
  assert.deepEqual(closed.nodes, ["root"]);
  assert.deepEqual(closed.edges, []);
});

test("frontier expansion is local and stays inside the absolute depth limit", () => {
  const view = (extended = [], closed = []) =>
    explore(diamond, ["A"], "incoming", 1, "derives_from", new Set(closed), undefined, new Set(extended));
  assert.deepEqual([...view().extendable], ["B", "C"]);
  assert.deepEqual(view(["B"]).edges, [diamond[0], diamond[1], diamond[2]]);
  assert.deepEqual([...view(["B"]).extendable], ["C"]);
  assert.deepEqual(view(["B", "C"], ["B"]).edges, [diamond[0], diamond[1], diamond[3]]);
  const chain = Array.from({length: DEPTH_LIMIT + 1}, (_, i) => parent(String(i), String(i + 1)));
  const extended = new Set(chain.map(edge => edge.source));
  const result = explore(chain, ["0"], "outgoing", 0, "", new Set(), undefined, extended);
  assert.equal(result.edges.length, DEPTH_LIMIT);
  assert.equal(result.extendable.size, 0);
  assert(result.partial);
});

test("depth truncation depends on final edge coverage, regardless of traversal order", () => {
  const edges = [parent("root", "left"), parent("root", "right"), parent("left", "right")];
  const omitted = parent("left", "outside");
  for (const ordered of [edges, [...edges].reverse()]) {
    const view = (input, extended) => explore(input, ["root"], "both", 1, "", new Set(),
      undefined, new Set(extended));
    const complete = view(ordered, ["right"]);
    assert.deepEqual(new Set(complete.edges), new Set(edges));
    assert.equal(complete.partial, false);
    assert.equal(view(ordered, []).partial, true);
    assert.equal(view([...ordered, omitted], ["right"]).partial, true);
  }
});
