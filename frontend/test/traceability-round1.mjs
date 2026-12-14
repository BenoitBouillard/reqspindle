/** Installed checks for the M4 traceability review findings. */
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdir, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { expect } from "@playwright/test";

const unicode = "équipe 旅行";
const bom = "\ufeff";
const surrounded = "\u00a0" + unicode + " ";
const vectors = [
  ["bom", [bom], ["DEMO-REQ-001"]],
  ["unicode", [unicode], ["DEMO-REQ-002"]],
  ["adjacent", [surrounded], ["DEMO-REQ-003"]],
  ["unmatched-adjacent", [" " + unicode], []],
  ["mixed", [surrounded, bom, unicode, bom], ["DEMO-REQ-001", "DEMO-REQ-002", "DEMO-REQ-003"]],
  ["empty", [""], null],
  ["whitespace", ["\t\u00a0\u2003 "], null],
  ["python-whitespace", ["\u001c\u001f"], null],
  ["mixed-invalid", [unicode, ""], null],
];

const multiline = "alpha\nbeta";
const escaped = '\r\n"quoted"\\🙂\u2028\u2029\t\r';
const formVectors = [
  ["unchanged", [bom, multiline], ["DEMO-REQ-001", "DEMO-REQ-004"]],
  ["added", [bom, multiline, escaped], ["DEMO-REQ-001", "DEMO-REQ-004", "DEMO-REQ-005"]],
  ["edited", [bom, surrounded, escaped], ["DEMO-REQ-001", "DEMO-REQ-003", "DEMO-REQ-005"]],
  ["removed", [surrounded, escaped], ["DEMO-REQ-003", "DEMO-REQ-005"]],
];

export async function makeRound1Fixture(root, cli, checkForm = false) {
  function git(...args) {
    return execFileSync("git", ["-C", root, ...args]);
  }
  await mkdir(resolve(root, "expected"));
  await writeFile(resolve(root, ".gitignore"), "/build/\n/expected/\n");
  await writeFile(resolve(root, "reqspindle.yaml"), JSON.stringify({
    config_version: "0.1", project: "Round 1 traceability",
    sources: [{key: "demo", path: ".", namespaces: ["DEMO"], include: ["artifacts.yaml"]}],
  }));
  const common = {status: "approved", description: "Round 1 fixture"};
  const tags = checkForm ? [bom, unicode, surrounded, multiline, escaped] : [bom, unicode, surrounded];
  const artifacts = tags.map((tag, index) => ({
    ...common, id: `DEMO-REQ-00${index + 1}`, type: "requirement", title: `Scope ${index + 1}`, tags: [tag],
  }));
  artifacts.push(...Array.from({length: 6}, (_, i) => ({
    ...common, id: `DEMO-TST-00${i + 1}`, type: "test_case", title: `Target ${i + 1}`, method: "manual",
    level: "acceptance", steps: ["Check"], expected: ["Pass"],
    relationships: [{type: "verifies", target: "DEMO-REQ-001"}],
  })));
  await writeFile(resolve(root, "artifacts.yaml"), JSON.stringify({schema_version: "0.2", artifacts}));
  git("init", "-q");
  git("add", ".");
  git("-c", "user.name=M4 Review", "-c", "user.email=review@example.invalid", "-c", "commit.gpgsign=false",
    "commit", "-qm", "Round 1 fixture");
  execFileSync(cli, ["build", "--project", root, "--format", "json"]);
  for (const [name, tags, ids] of checkForm ? formVectors : vectors) {
    for (const format of ["json", "csv"]) {
      const result = spawnSync(cli, ["traceability", "--project", root, "--format", format,
        ...tags.flatMap(tag => ["--tag", tag])]);
      assert.ifError(result.error);
      assert.equal(result.status, ids === null ? 2 : 0, result.stderr.toString());
      if (ids === null) {
        assert.equal(result.stdout.length, 0);
        assert.ok(result.stderr.length);
      } else {
        assert.equal(result.stderr.length, 0);
        if (format === "json") {
          const wire = JSON.parse(result.stdout);
          assert.deepEqual(wire.requirements.map(row => row.id), ids);
          assert.deepEqual(wire.scope.population.tag, [...new Set(tags)].sort());
        }
        await writeFile(resolve(root, "expected", `${name}.${format}`), result.stdout);
      }
    }
  }
}

export async function checkRound1(page, route, exported, expected, readFile) {
  for (const [name, tags, ids] of vectors) {
    const params = new URLSearchParams(tags.map(tag => ["tag", tag]));
    await page.goto(`${route}?${params}`);
    if (ids === null) {
      await expect(page.getByText("Invalid traceability scope or filters.")).toBeVisible();
      await expect(page.getByRole("button", {name: "Prepare JSON"})).toBeDisabled();
      await expect(page.getByRole("button", {name: "Prepare CSV"})).toBeDisabled();
    } else {
      await expect(page.getByText(`${ids.length} visible requirements`, {exact: false})).toBeVisible();
      assert.deepEqual((await page.locator("tbody th a").allTextContents()).map(text => text.split(" · ")[0]), ids);
      for (const format of ["json", "csv"]) {
        assert.deepEqual(await exported(format), await readFile(resolve(expected, `${name}.${format}`)));
      }
    }
  }

  await page.addInitScript(() => {
    const traceRequest = /\/trace\/[0-9a-f]{64}\.json$/u;
    const fetchTrace = window.fetch;
    const add = AbortSignal.prototype.addEventListener;
    const remove = AbortSignal.prototype.removeEventListener;
    const callbacks = new Set();
    const counts = window.round1 = {open: 0, removed: 0, aborted: 0};
    let scope;
    window.fetch = (url, options) => {
      if (!traceRequest.test(String(url))) return fetchTrace(url, options);
      scope ??= options.signal;
      return fetchTrace(url, options).catch(error => {
        if (options.signal !== scope && options.signal.aborted) counts.aborted++;
        throw error;
      });
    };
    AbortSignal.prototype.addEventListener = function (type, listener, options) {
      if (this === scope && type === "abort" && !callbacks.has(listener)) {
        callbacks.add(listener);
        counts.open++;
      }
      return add.call(this, type, listener, options);
    };
    AbortSignal.prototype.removeEventListener = function (type, listener, options) {
      if (this === scope && type === "abort" && callbacks.delete(listener)) counts.removed++;
      return remove.call(this, type, listener, options);
    };
  });
  await page.goto(route + "?id=DEMO-REQ-001");
  const open = page.getByRole("button", {name: "View all 6 targets"});
  const dialog = page.getByRole("dialog");
  for (let i = 1; i <= 3; i++) {
    await open.click();
    await expect(dialog.getByText("Targets 1–6 of 6")).toBeVisible();
    if (i === 2) await page.keyboard.press("Escape");
    else await dialog.getByRole("button", {name: "Close"}).click();
    await expect(dialog).toHaveCount(0);
    await expect.poll(() => page.evaluate(() => window.round1)).toEqual({open: i, removed: i, aborted: 0});
  }

  for (const scopeChange of [false, true]) {
    let entered, resume;
    const held = new Promise(resolve => { entered = resolve; });
    const released = new Promise(resolve => { resume = resolve; });
    await page.route(/\/trace\/[0-9a-f]{64}\.json$/u, async pending => {
      entered();
      await released;
      await pending.continue().catch(() => {});
    }, {times: 1});
    await open.click();
    try {
      await held;
      const detached = await dialog.elementHandle();
      if (scopeChange) {
        // Submit through the real scope handler while the modal keeps the form inert.
        await page.locator(".trace-filters").evaluate(form => form.requestSubmit());
      } else await dialog.getByRole("button", {name: "Close"}).click();
      await expect.poll(() => page.evaluate(() => window.round1)).toEqual(
        scopeChange ? {open: 5, removed: 5, aborted: 2} : {open: 4, removed: 4, aborted: 1});
      assert.equal(await detached.evaluate(node => node.isConnected), false);
      assert.equal(await detached.evaluate(node => node.querySelector("ul").childElementCount), 0);
      assert.equal(await detached.evaluate(node => node.querySelector("[role=status]").textContent),
        "Reading verified targets…");
    } finally { resume(); }
  }
  await open.click();
  await expect(dialog.getByText("Targets 1–6 of 6")).toBeVisible();
  await dialog.getByRole("button", {name: "Close"}).click();
  console.log("Round 1 passed: five exact scopes in JSON and CSV, four invalid scopes, three repeated closes, and both interrupted-load paths.");
}


export async function checkTagForm(page, route, exported, expected, readFile) {
  const params = new URLSearchParams(formVectors[0][1].map(tag => ["tag", tag]));
  await page.goto(`${route}?${params}`);
  const apply = page.getByRole("button", {name: "Apply scope"});
  const editor = page.getByRole("textbox", {name: "Tags (JSON array)"});
  const visibleIds = () => page.locator("tbody th a").allTextContents()
    .then(rows => rows.map(row => row.split(" · ")[0]));
  const order = tags => [...tags].sort();
  await expect(page.getByText("2 visible requirements", {exact: false})).toBeVisible();
  await page.getByText("Population, row and target filters", {exact: true}).click();
  const changes = [
    null, values => [...values, escaped],
    values => values.map(value => value === multiline ? surrounded : value),
    values => values.filter(value => value !== bom),
  ];
  for (const [index, [name, tags, ids]] of formVectors.entries()) {
    const current = JSON.parse(await editor.inputValue());
    const change = changes[index];
    if (change) await editor.fill(JSON.stringify(change(current)));
    assert.deepEqual(order(JSON.parse(await editor.inputValue())), order(tags));

    await apply.click();
    await expect.poll(visibleIds).toEqual(ids);
    assert.deepEqual(order(new URL(page.url()).searchParams.getAll("tag")), order(tags));
    for (const format of ["json", "csv"]) {
      assert.deepEqual(await exported(format), await readFile(resolve(expected, `${name}.${format}`)));
    }
  }

  for (const invalid of ["[", "{}", "[1]", '[""]', '["\\t\\r\\n"]', '["\\ud800"]']) {
    await editor.fill(invalid);
    await apply.click();
    await expect(page.getByText("Invalid traceability scope or filters.")).toBeVisible();
    await expect(page.getByRole("button", {name: "Prepare JSON"})).toBeDisabled();
    await expect(page.getByRole("button", {name: "Prepare CSV"})).toBeDisabled();
    await expect(page.getByRole("link", {name: "Download CSV"})).toHaveCount(0);
  }
  await page.goto(route + "?tag=");
  await expect(page.getByText("Invalid traceability scope or filters.")).toBeVisible();
  console.log("Exact tag form passed: unchanged, add, edit and remove; JSON/CSV parity and invalid-scope refusal.");
}
