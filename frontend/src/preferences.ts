/**
 * Local presentation preferences (RSP-REQ-355).
 *
 * Only the navigation and Documents modes and the optional columns of each table are stored in browser-local
 * storage, under keys scoped to the hosted portal location so that portals under different paths
 * of one origin stay independent and a regenerated portal at the same location keeps them.
 * Storage failures fall back to memory for the current page; invalid values are ignored.
 */

const VERSION = "reqspindle.v1";
const memory = new Map<string, string>();

function storage(): Storage | null {
  try {
    return window.localStorage;
  } catch {
    return null;
  }
}

/** The path of the hosted portal root, from the root link every page carries. */
export function portalLocation(): string {
  const root = document.documentElement.dataset.portalRoot ?? "index.html";
  try {
    return new URL(root, location.href).pathname.replace(/[^/]*$/u, "");
  } catch {
    return location.pathname.replace(/[^/]*$/u, "");
  }
}

function key(name: string): string {
  return `${VERSION}|${portalLocation()}|${name}`;
}

function read(name: string): string | null {
  const id = key(name);
  try {
    const value = storage()?.getItem(id);
    if (typeof value === "string") return value;
  } catch {
    // Unavailable storage: use the page memory below.
  }
  return memory.get(id) ?? null;
}

function write(name: string, value: string | null): void {
  const id = key(name);
  if (value === null) memory.delete(id);
  else memory.set(id, value);
  try {
    const store = storage();
    if (value === null) store?.removeItem(id);
    else store?.setItem(id, value);
  } catch {
    // Full or denied storage: the preference applies to the current page only.
  }
}

export type NavigationMode = "expanded" | "compact";

export function navigationMode(): NavigationMode {
  return read("navigation") === "compact" ? "compact" : "expanded";
}

/** Expanded is the default, so it is stored as the absence of a value. */
export function setNavigationMode(mode: NavigationMode): void {
  write("navigation", mode === "compact" ? "compact" : null);
}

export type DocumentsMode = "list" | "tree";

export function documentsMode(): DocumentsMode {
  return read("documents") === "tree" ? "tree" : "list";
}

export function setDocumentsMode(mode: DocumentsMode): void {
  write("documents", mode);
}

/** The stored optional columns of a table, restricted to its current optional columns, or null. */
export function storedColumns(table: string, optional: readonly string[]): Set<string> | null {
  const raw = read("columns:" + table);
  if (raw === null) return null;
  let value: unknown;
  try {
    value = JSON.parse(raw);
  } catch {
    return null;
  }
  if (!Array.isArray(value)) return null;
  const allowed = new Set(optional);
  const kept = value.filter((item): item is string => typeof item === "string" && allowed.has(item));
  // A selection whose every name is obsolete or invalid is ignored as a whole; an empty one is kept.
  return value.length && !kept.length ? null : new Set(kept);
}

export function storeColumns(table: string, optional: readonly string[], selected: ReadonlySet<string>): void {
  write("columns:" + table, JSON.stringify(optional.filter(name => selected.has(name))));
}

export function forgetColumns(table: string): void {
  write("columns:" + table, null);
}
