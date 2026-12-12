import { casefold } from "./casefold.ts";

function normalized(value: string) {
  return [...value.normalize("NFKC")].map(character => casefold[character] ?? character).join("");
}
export function order(a: string, b: string) {
  const aa = [...a], bb = [...b];
  for (let i = 0; i < Math.min(aa.length, bb.length); i++) {
    const left = aa[i]?.codePointAt(0) ?? 0, right = bb[i]?.codePointAt(0) ?? 0;
    if (left !== right) return left - right;
  }
  return aa.length - bb.length;
}
type SearchRow = {id: string; fields: string[]; facets: Record<string, string[]>};
type Indexed<T> = {row: T; id: string; fields: string[]};
type Match<T> = {row: T; rank: number; exact: boolean};

export function indexRows<T extends SearchRow>(rows: readonly T[]): Indexed<T>[] {
  return rows.map(row => ({row, id: normalized(row.id), fields: row.fields.map(normalized)}));
}

export function matchRows<T extends SearchRow>(indexed: readonly Indexed<T>[], query: string,
    filters: Iterable<readonly [string, readonly string[]]>, ids?: ReadonlySet<string>): Match<T>[] {
  const value = normalized(query.trim());
  const terms = value ? value.split(/\s+/u) : [];
  const selected = [...filters].filter(([, values]) => values.length);
  const matches: Match<T>[] = [];
  for (const item of indexed) {
    const row = item.row;
    if (ids && !ids.has(row.id)) continue;
    if (selected.some(([key, options]) => !options.some(option => row.facets[key]?.includes(option)))) continue;
    let rank = 0;
    for (const term of terms) {
      rank += item.fields.reduce((best, field, i) => field.includes(term)
        ? Math.max(best, [8, 4, 2][i] ?? 1) : best, 0);
    }
    if (terms.some(term => !item.fields.some(field => field.includes(term)))) continue;
    matches.push({row, rank, exact: Boolean(value && item.id === value)});
  }
  return matches;
}

export function relevance<T extends SearchRow>(a: Match<T>, b: Match<T>) {
  return Number(b.exact) - Number(a.exact) || b.rank - a.rank || order(a.row.id, b.row.id);
}
