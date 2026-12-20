/**
 * Browser-persisted state check shared by the smokes (RSP-REQ-355, RSP-TST-333): only the navigation and Documents modes
 * and optional column names may be stored, in local storage, under portal-scoped keys. Nothing else persists.
 */
import assert from "node:assert/strict";

const KEY = /^reqspindle\.v1\|\/[^|]*\|(navigation|documents|columns:(?:catalogue:[a-z_]+|health:[A-Za-z ]+))$/u;
const COLUMN = /^[A-Za-z_ ]{1,40}$/u;

export async function browserState(page) {
  return page.evaluate(async () => ({
    local: Object.entries(localStorage), session: sessionStorage.length,
    databases: (await indexedDB.databases()).length, cookies: document.cookie,
  }));
}

/** Assert the page's origin holds only permitted presentation preferences; returns the stored entries. */
export async function assertOnlyPreferences(page) {
  const state = await browserState(page);
  assert.equal(state.session, 0, "session storage");
  assert.equal(state.databases, 0, "IndexedDB");
  assert.equal(state.cookies, "", "cookies");
  for (const [key, value] of state.local) {
    const match = KEY.exec(key);
    assert(match, `unexpected storage key ${key}`);
    if (match[1] === "navigation") assert.equal(value, "compact");
    else if (match[1] === "documents") assert(["list", "tree"].includes(value), value);
    else {
      const columns = JSON.parse(value);
      assert(Array.isArray(columns) && columns.every(name => typeof name === "string" && COLUMN.test(name)), value);
    }
  }
  return state.local;
}
