/** RSP-TST-130/131 catalogue matching and URL state. */
import assert from "node:assert/strict";
import test from "node:test";
import { catalogueUrl, readCatalogueState } from "../src/catalogue-state.ts";
import { indexRows, matchRows, relevance } from "../src/search.ts";

const columns = new Set(["id", "title"]);
const facets = new Map([
  ["status", ["draft", "approved", "in_review", "obsolete"]],
  ["Tags", ["a&b", "Étiquette"]],
]);

test("catalogue state round-trips exact facets, Unicode, related IDs, sorting and page", () => {
  const url = new URL("https://example.test/nested/catalogue/index.html");
  url.search = new URLSearchParams([
    ["q", "é & + # ?"], ["f.Tags", "a&b"], ["f.Tags", "Étiquette"], ["status", "approved"],
    ["ids", '["SYS-REQ-003","SYS-REQ-002"]'], ["sort", "title"], ["dir", "desc"], ["page", "2"],
  ]).toString();
  const {state, invalid} = readCatalogueState(url, columns, facets);
  assert.equal(invalid.size, 0);
  assert.deepEqual(state, {
    query: "é & + # ?", facets: new Map([["Tags", ["a&b", "Étiquette"]], ["status", ["approved"]]]),
    sort: {key: "title", direction: "desc"}, page: 2, ids: new Set(["SYS-REQ-003", "SYS-REQ-002"]),
  });
  const serialized = catalogueUrl(url, state);
  assert.equal(serialized.pathname, "/nested/catalogue/index.html");
  assert.deepEqual(readCatalogueState(serialized, columns, facets).state, state);
});

test("invalid selections are reported and absent choices remain exact constraints", () => {
  const url = new URL("https://example.test//nested/catalogue/index.html");
  url.search = "status=unknown&sort=bad&dir=asc&page=-1&ids=%7B%7D&f.Tags=missing&f.bad=a";
  const {state, invalid} = readCatalogueState(url, columns, facets);
  assert.deepEqual([...invalid].sort(), ["filters", "ids", "page", "sort", "status"]);
  assert.deepEqual(state.facets.get("Tags"), ["missing"]);
  assert.equal(catalogueUrl(url, state).origin, url.origin);
  assert.equal(readCatalogueState(new URL("?ids=[]", url), columns, facets).state.ids.size, 0);
});

test("catalogue search applies OR within facets and AND across facets and normalized terms", () => {
  const rows = [
    {id: "A", fields: ["A", "B", "facet", "Straße"], facets: {status: ["draft"], Tags: ["blue"]}},
    {id: "B", fields: ["B", "Straße", "facet"], facets: {status: ["approved"], Tags: ["gold"]}},
    {id: "C", fields: ["C", "Straße", "facet"], facets: {status: ["obsolete"], Tags: ["gold"]}},
  ];
  const index = indexRows(rows);
  const filter = new Map([["status", ["draft", "approved"]], ["Tags", ["blue", "gold"]]]);
  const members = (query, ids) => matchRows(index, query, filter, ids).sort(relevance).map(match => match.row.id);
  assert.deepEqual(members("ＳＴＲＡＳＳＥ facet"), ["B", "A"]);
  assert.deepEqual(members("b"), ["B", "A"]);
  assert.deepEqual(members("b", new Set()), []);
  assert.deepEqual(members("strasse", new Set(["A", "C"])), ["A"]);
});
