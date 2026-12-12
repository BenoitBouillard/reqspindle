import { DEPTH_LIMIT } from "./graph.ts";
import type { Direction } from "./graph.ts";

export interface Criteria {
  roots: string[];
  direction: Direction;
  depth: number;
  types: string[];
  relations: string[];
  endpoint: string;
  closed: string[];
  extended: string[];
  closeByDefault: boolean;
}

export function readCriteria(page: URL, defaults: Criteria, hierarchy: boolean, roots: ReadonlySet<string>,
    ids: ReadonlySet<string>, types: ReadonlySet<string>, relations: ReadonlySet<string>,
    hierarchySteps: ReadonlySet<string>) {
  let invalid = page.searchParams.has("root") &&
    (page.searchParams.getAll("root").length !== 1 || !roots.has(page.searchParams.get("root") ?? ""));
  const hash = new URLSearchParams(page.hash.slice(1));
  if (!hash.has("view")) return { criteria: defaults, invalid, unavailableEndpoint: false };
  const allowedDirections = hierarchy ? ["outgoing", "incoming"] : ["outgoing", "incoming", "both"];
  try {
    const value = JSON.parse(hash.get("view") ?? "");
    if (value?.version !== 1 || hash.getAll("view").length !== 1) throw new TypeError("Invalid version");
    function selection(candidate: unknown, accept: (item: string) => boolean, fallback: string[]) {
      if (!Array.isArray(candidate)) { invalid = true; return fallback; }
      const accepted = candidate.filter((item): item is string => typeof item === "string" && accept(item));
      const unique = [...new Set(accepted)];
      invalid ||= candidate.length !== unique.length;
      return unique;
    }
    const selectedRoots = selection(value.roots, id => roots.has(id), defaults.roots);
    const validDirection = allowedDirections.includes(value.direction);
    const validDepth = Number.isInteger(value.depth) && value.depth >= 0 && value.depth <= DEPTH_LIMIT;
    const unavailableEndpoint = typeof value.endpoint === "string" &&
      value.endpoint !== "" && !hierarchy && !ids.has(value.endpoint);
    const validEndpoint = typeof value.endpoint === "string" &&
      (value.endpoint === "" || (!hierarchy && !unavailableEndpoint));
    const validMode = typeof value.closeByDefault === "boolean" && (hierarchy || !value.closeByDefault);
    invalid ||= !validDirection || !validDepth || !validEndpoint || !validMode;
    const direction = validDirection ? value.direction as Direction : defaults.direction;
    const depth = validDepth ? value.depth as number : defaults.depth;
    const closed = selection(value.closed, key => {
      if (!hierarchy) return ids.has(key);
      try {
        const path = JSON.parse(key);
        return Array.isArray(path) && path.length > 0 && path.length <= depth &&
          selectedRoots.includes(path[0]) && new Set(path).size === path.length &&
          path.every((id, i) => typeof id === "string" && roots.has(id) && (!i ||
            hierarchySteps.has(JSON.stringify(direction === "incoming" ? [id, path[i - 1]] : [path[i - 1], id])))) &&
          JSON.stringify(path) === key;
      } catch { return false; }
    }, []);
    return { criteria: {
      roots: selectedRoots, direction, depth,
      types: selection(value.types, type => !hierarchy && types.has(type), []),
      relations: selection(value.relations, kind => !hierarchy && relations.has(kind), []),
      endpoint: validEndpoint ? value.endpoint as string : "",
      closed, extended: selection(value.extended === undefined ? [] : value.extended,
        id => !hierarchy && ids.has(id), []),
      closeByDefault: validMode && value.closeByDefault,
    }, invalid, unavailableEndpoint };
  } catch {
    return { criteria: defaults, invalid: true, unavailableEndpoint: false };
  }
}

export function shareCriteria(page: URL, entryRoot: string | null, criteria: Criteria) {
  const url = new URL(page);
  url.search = entryRoot ? new URLSearchParams({ root: entryRoot }).toString() : "";
  url.hash = new URLSearchParams({ view: JSON.stringify({ version: 1, ...criteria }) }).toString();
  return url.href;
}
