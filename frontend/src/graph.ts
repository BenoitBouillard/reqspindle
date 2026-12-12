/** Bounded exploration of exact directed engineering tuples. */

export interface Edge { source: string; type: string; target: string }
export type Direction = "outgoing" | "incoming" | "both";
export const DEPTH_LIMIT = 8;
const NODE_LIMIT = 200, EDGE_LIMIT = 500, WORK_LIMIT = 50_000;

export function explore(edges: readonly Edge[], roots: readonly string[], direction: Direction,
                        depth: number, kind: string, collapsed: ReadonlySet<string>,
                        permitsEdge: (edge: Edge) => boolean = () => true,
                        extended: ReadonlySet<string> = new Set()) {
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
  const deferred = new Set<Edge>();
  const expandable = new Set<string>();
  const frontier: { id: string; edge: Edge; next: string }[] = [];
  outer: for (const { id, level } of queue) {
    const adjacent = adjacency.get(id) ?? [];
    const canTraverse = level < depth || (level < DEPTH_LIMIT && extended.has(id));
    if (canTraverse && adjacent.length) expandable.add(id);
    if (collapsed.has(id)) continue;
    for (const { edge, next } of adjacent) {
      if (work === WORK_LIMIT) { partial = true; break outer; }
      work++;
      if (!canTraverse) {
        deferred.add(edge);
        if (level < DEPTH_LIMIT) frontier.push({ id, edge, next });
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
  // An edge deferred at one endpoint may still be reached from the other.
  for (const edge of deferred) {
    if (!shown.has(edge)) { partial = true; break; }
  }
  const extendable = new Set<string>();
  if (work < WORK_LIMIT && shown.size < EDGE_LIMIT) {
    for (const { id, edge, next } of frontier) {
      if (!shown.has(edge) && (nodes.has(next) || nodes.size < NODE_LIMIT)) extendable.add(id);
    }
  }
  return { nodes: [...nodes], edges: [...shown], partial, expandable, extendable };
}

export const OCCURRENCE_LIMIT = 500;
export interface Occurrence {
  id: string;
  key: string;
  closed: boolean;
  depthLimited: boolean;
  children: Occurrence[] | null;
}

export function decompose(result: ReturnType<typeof explore>, roots: readonly string[], direction: Direction,
                          depth: number, closeByDefault: boolean, exceptions: ReadonlySet<string>) {
  const adjacency = new Map<string, { id: string; edge: Edge }[]>();
  function add(from: string, id: string, edge: Edge) {
    const children = adjacency.get(from) ?? [];
    children.push({ id, edge });
    adjacency.set(from, children);
  }
  for (const edge of result.edges) {
    if (direction !== "outgoing") add(edge.target, edge.source, edge);
    if (direction !== "incoming") add(edge.source, edge.target, edge);
  }

  const nodes = new Set<string>(), edges = new Set<Edge>();
  let occurrences = 0, partial = result.partial;
  function branch(rows: Occurrence[], id: string, path: string[], edge?: Edge) {
    if (occurrences === OCCURRENCE_LIMIT) { partial = true; return; }
    occurrences++;
    nodes.add(id);
    if (edge) edges.add(edge);
    const next = [...path, id];
    const key = JSON.stringify(next);
    const closed = closeByDefault !== exceptions.has(key);
    const candidates = (adjacency.get(id) ?? []).filter(child => !next.includes(child.id));
    const depthLimited = path.length === depth && candidates.length > 0;
    partial ||= depthLimited;
    const children = candidates.length && !depthLimited ? [] : null;
    rows.push({ id, key, closed, depthLimited, children });
    if (children && !closed) {
      for (const child of candidates) branch(children, child.id, next, child.edge);
    }
  }

  const tree: Occurrence[] = [];
  for (const id of result.nodes.slice(0, roots.length)) branch(tree, id, []);
  return { tree, nodes: [...nodes], edges: [...edges], partial };
}
