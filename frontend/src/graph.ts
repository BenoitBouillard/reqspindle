/** Bounded exploration of exact directed engineering tuples. */

export interface Edge { source: string; type: string; target: string }
export type Direction = "outgoing" | "incoming" | "both";
export const DEPTH_LIMIT = 8;
const NODE_LIMIT = 200, EDGE_LIMIT = 500, WORK_LIMIT = 50_000;

export function explore(edges: readonly Edge[], roots: readonly string[], direction: Direction,
                        depth: number, kind: string, collapsed: ReadonlySet<string>,
                        permitsEdge: (edge: Edge) => boolean = () => true) {
  const adjacency = new Map<string, { edge: Edge; next: string }[]>();
  function add(id: string, edge: Edge, next: string) {
    const group = adjacency.get(id) ?? [];
    group.push({ edge, next });
    adjacency.set(id, group);
  }
  let work = 0, partial = roots.length > NODE_LIMIT;
  for (const edge of edges) {
    if (work === WORK_LIMIT) { partial = true; break; }
    work++;
    if ((kind && edge.type !== kind) || !permitsEdge(edge)) continue;
    if (direction !== "incoming") add(edge.source, edge, edge.target);
    if (direction !== "outgoing") add(edge.target, edge, edge.source);
  }
  const nodes = new Set(roots.slice(0, NODE_LIMIT));
  const queue = [...nodes].map(id => ({ id, level: 0 }));
  const shown = new Set<Edge>();
  outer: for (const { id, level } of queue) {
    if (collapsed.has(id)) continue;
    const adjacent = adjacency.get(id) ?? [];
    for (const { edge, next } of adjacent) {
      if (work === WORK_LIMIT) { partial = true; break outer; }
      work++;
      if (level >= depth) {
        partial ||= !shown.has(edge);
        continue;
      }
      if (!shown.has(edge) && shown.size >= EDGE_LIMIT) { partial = true; continue; }
      if (!nodes.has(next)) {
        if (nodes.size >= NODE_LIMIT) { partial = true; continue; }
        nodes.add(next);
        queue.push({ id: next, level: level + 1 });
      }
      shown.add(edge);
    }
  }
  return { nodes: [...nodes], edges: [...shown], partial };
}
