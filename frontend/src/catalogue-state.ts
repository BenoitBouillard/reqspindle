export type CatalogueState = {
  query: string;
  facets: Map<string, string[]>;
  sort: {key: string; direction: "asc" | "desc"} | null;
  page: number;
  ids: Set<string> | undefined;
};

export const lifecycleStatuses = ["draft", "in_review", "approved", "obsolete"];

export function emptyCatalogueState(): CatalogueState {
  return {query: "", facets: new Map(), sort: null, page: 1, ids: undefined};
}

export function readCatalogueState(url: URL, sortKeys: ReadonlySet<string>,
    choices: ReadonlyMap<string, readonly string[]>) {
  const state = emptyCatalogueState();
  const invalid = new Set<string>();
  const parameters = url.searchParams;
  function one(name: string) {
    const values = parameters.getAll(name);
    if (values.length > 1) invalid.add(name);
    return values.length === 1 ? values[0] : undefined;
  }

  const query = one("q");
  if (query && query.length > 4096) invalid.add("q");
  else state.query = query ?? "";

  const sort = one("sort"), direction = one("dir");
  if (sort || direction || parameters.has("sort") || parameters.has("dir")) {
    if (sort && sortKeys.has(sort) && (direction === "asc" || direction === "desc")) {
      state.sort = {key: sort, direction};
    } else invalid.add("sort");
  }
  const page = one("page");
  if (page !== undefined) {
    if (/^[1-9][0-9]*$/.test(page) && Number.isSafeInteger(Number(page))) state.page = Number(page);
    else invalid.add("page");
  }

  const ids = one("ids");
  if (ids !== undefined) {
    try {
      if (ids.length > 65536) throw new RangeError();
      const values: unknown = JSON.parse(ids);
      if (!Array.isArray(values) || !values.every(value => typeof value === "string" && value.length)) {
        throw new TypeError();
      }
      state.ids = new Set(values);
    } catch { invalid.add("ids"); }
  }

  parameters.forEach((value, parameter) => {
    if (!parameter.startsWith("f.")) return;
    const name = parameter.slice(2);
    const options = choices.get(name);
    if (!options || !value || value.length > 4096) {
      invalid.add("filters");
      return;
    }
    const selected = state.facets.get(name) ?? [];
    if (!selected.includes(value)) selected.push(value);
    state.facets.set(name, selected);
  });
  const legacyStatus = one("status");
  if (legacyStatus !== undefined) {
    if (!lifecycleStatuses.includes(legacyStatus) || state.facets.has("status")) invalid.add("status");
    else state.facets.set("status", [legacyStatus]);
  }
  return {state, invalid};
}

export function catalogueUrl(current: URL, state: CatalogueState) {
  const url = new URL(current.href);
  url.search = "";
  url.hash = "";
  const parameters = url.searchParams;
  if (state.query) parameters.set("q", state.query);
  if (state.ids) parameters.set("ids", JSON.stringify([...state.ids]));
  for (const [name, values] of state.facets) {
    for (const value of values) parameters.append("f." + name, value);
  }
  if (state.sort) {
    parameters.set("sort", state.sort.key);
    parameters.set("dir", state.sort.direction);
  }
  if (state.page !== 1) parameters.set("page", String(state.page));
  return url;
}
