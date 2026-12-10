/** Five-state predicate algebra for independently scoped catalogue facets. */

export type FacetState = "M" | "N" | "U" | "X" | "A";
export type Population = "complete" | "partial" | "unavailable";

const OR_ORDER = ["M", "X", "U", "N", "A"] as const;
const AND_ORDER = ["N", "X", "U", "A", "M"] as const;

function select(operands: readonly FacetState[], order: readonly FacetState[]): FacetState {
  const result = order.find(state => operands.includes(state));
  if (result === undefined) throw new TypeError("Facet evaluation needs a selected operand");
  return result;
}

export const facetOr = (operands: readonly FacetState[]): FacetState => select(operands, OR_ORDER);
export const facetAnd = (operands: readonly FacetState[]): FacetState => select(operands, AND_ORDER);
export const facetNot = (value: FacetState): FacetState => value === "M" ? "N" : value === "N" ? "M" : value;

export function catalogueState(query: FacetState | undefined,
                               facets: readonly (readonly FacetState[])[]): FacetState {
  const operands = facets.filter(selected => selected.length !== 0).map(facetOr);
  if (query !== undefined) operands.push(query);
  return operands.length ? facetAnd(operands) : "M";
}

export function existsInScope(records: readonly FacetState[], scope: Population): FacetState {
  if (records.includes("M")) return "M";
  if (scope === "unavailable" || records.includes("X")) return "X";
  if (scope === "partial" || records.includes("U")) return "U";
  if (records.length !== 0 && records.every(record => record === "A")) return "A";
  return "N";
}

type Outcome = "violated" | "waived";
type OutcomeState = { readonly kind: "known"; readonly value: Outcome | undefined }
                  | { readonly kind: "unknown" }
                  | { readonly kind: "unavailable" };

export function diagnosticOutcome(selected: Outcome | "no_outcome", actual: OutcomeState): FacetState {
  if (actual.kind === "unknown") return "U";
  if (actual.kind === "unavailable") return "X";
  if (selected === "no_outcome") return actual.value === undefined ? "M" : "N";
  if (actual.value === undefined) return "A";
  return actual.value === selected ? "M" : "N";
}
