/** Installed M4 traceability smoke on a nested, local-only HTTP origin. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { createServer } from "node:http";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { extname, resolve, sep } from "node:path";
import { chromium } from "@playwright/test";

import { checkRound1, checkTagForm, makeRound1Fixture } from "./traceability-round1.mjs";

const tagForm = process.env.RSP_TAG_FORM;
const reviewCli = tagForm ?? process.env.RSP_ROUND1;
const fixture = reviewCli ? await mkdtemp(resolve(tmpdir(), "rsp-trace-tags-")) : undefined;
if (fixture) await makeRound1Fixture(fixture, resolve(reviewCli), Boolean(tagForm));
const project = fixture ? resolve(fixture, "build/portal") : resolve(process.argv[2]);
const expected = fixture ? resolve(fixture, "expected") : resolve(process.argv[3]);
const base = "/verification/m4";
const types = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".svg": "image/svg+xml", ".json": "application/json"};
const server = createServer(async (req, res) => {
  const relative = req.url.split("?")[0];
  const file = resolve(project, "." + relative.slice(base.length));
  if (!relative.startsWith(base + "/") || !file.startsWith(project + sep)) return res.writeHead(404).end();
  try { res.writeHead(200, {"Content-Type": types[extname(file)] ?? "application/octet-stream"})
    .end(await readFile(file)); }
  catch { if (!res.headersSent) res.writeHead(404); res.end(); }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
const url = `http://127.0.0.1:${server.address().port}${base}`;
const browser = await chromium.launch({executablePath: process.env.CHROME_BIN || "/usr/bin/chromium",
  args: ["--no-sandbox"]});
try {
  const context = await browser.newContext({acceptDownloads: true, viewport: {width: 760, height: 900}});
  await context.addInitScript(() => {
    const create = URL.createObjectURL, revoke = URL.revokeObjectURL;
    window.traceBlobs = {created: [], revoked: []};
    URL.createObjectURL = blob => {
      const url = create.call(URL, blob);
      window.traceBlobs.created.push({url, bytes: blob.size});
      return url;
    };
    URL.revokeObjectURL = url => { window.traceBlobs.revoked.push(url); revoke.call(URL, url); };
  });
  const page = await context.newPage();
  const leaks = [];
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  await context.route("**/*", route => {
    if (route.request().url().startsWith(url + "/")) return route.continue();
    leaks.push(route.request().url());
    return route.abort();
  });
  async function exported(format) {
    await page.getByRole("button", {name: "Prepare " + format.toUpperCase()}).click();
    const [download] = await Promise.all([page.waitForEvent("download"),
      page.getByRole("link", {name: "Download " + format.toUpperCase()}).click()]);
    assert.equal(download.suggestedFilename(), "traceability." + format);
    return readFile(await download.path());
  }
  if (fixture) {
    const check = tagForm ? checkTagForm : checkRound1;
    await check(page, url + "/traceability/index.html", exported, expected, readFile);
    assert.deepEqual(errors, []);
    assert.deepEqual(leaks, []);
  } else if (process.env.RSP_EMPTY) {
    await page.goto(url + "/traceability/index.html");
    await page.getByText("No requirements match this scope.").waitFor();
    assert.match(await page.getByRole("status").first().textContent(), /Global coverage Not applicable/u);
    const result = JSON.parse((await exported("json")).toString());
    assert.deepEqual(result.requirements, []);
    assert.deepEqual(result.scoped_coverage, result.global_coverage);
    assert.equal(result.scoped_coverage.percent, null);
    const emptyCsv = (await exported("csv")).toString();
    assert.equal(emptyCsv.split("\n").length, 3);
    assert.deepEqual(errors, []);
    assert.deepEqual(leaks, []);
    console.log("Empty portal: complete zero-row JSON and CSV downloads verified.");
  } else if (process.env.RSP_AXES) {
    const route = url + "/traceability/index.html";
    for (const [parameters, rows, available] of [
      ["", 101, false], ["?row.status=approved", 100, false],
      ["?target.level=unit", 101, false],
      ["?row.status=approved&target.level=unit", 100, true],
    ]) {
      await page.goto(route + parameters);
      await page.getByText(`${rows} visible requirements`, {exact: false}).waitFor();
      const cross = page.getByRole("button", {name: "Cross-matrix"});
      assert.equal(await cross.isEnabled(), available);
      if (available) {
        await cross.click();
        await page.getByRole("button", {name: "List view"}).waitFor();
        assert.equal(await page.locator("thead th").count(), 51);
        assert.equal(await page.locator("tbody tr").count(), 100);
      } else if (rows === 101) {
        for (let i = 0; i < 2; i++) {
          await page.getByRole("button", {name: "Next page"}).click();
          await page.getByText(`Page ${i + 2}`, {exact: true}).waitFor();
        }
        assert.match(await page.locator("tbody tr").last().textContent(), /X-REQ-101/u);
      }
    }
    assert.deepEqual(errors, []);
    assert.deepEqual(leaks, []);
    console.log("Cross-matrix vectors passed: 101×51, 101×50 and 100×51 unavailable; 100×50 complete.");
  } else if (process.env.RSP_ASSEMBLY) {
    const parts = [];
    page.on("response", response => {
      if (new URL(response.url()).pathname.includes("/parts/") && response.ok()) parts.push(response.url());
    });
    await page.goto(url + "/traceability/index.html");
    await page.getByText("Split assembly test", {exact: false}).waitFor({timeout: 120000});
    const result = JSON.parse((await exported("json")).toString());
    assert.equal(result.requirements[0].targets[0].id, "DEMO-TST-001");
    assert.equal(new Set(parts).size, 19);
    assert.deepEqual(errors, []);
    assert.deepEqual(leaks, []);
    console.log(JSON.stringify({browser: browser.version(), assembledParts: new Set(parts).size,
      artifact: "DEMO-TST-001", offline: true}));
  } else if (process.env.RSP_CAPACITY) {
    page.setDefaultTimeout(120000);
    const browserCdp = await browser.newBrowserCDPSession();
    const pageCdp = await context.newCDPSession(page);
    const rss = async () => {
      const {processInfo} = await browserCdp.send("SystemInfo.getProcessInfo");
      const values = await Promise.all(processInfo.filter(row => row.type === "renderer").map(async row => {
        const sample = await readFile(`/proc/${row.id}/status`, "utf8").catch(() => "");
        return Number(/VmRSS:\s+(\d+)/u.exec(sample)?.[1] ?? 0);
      }));
      return Math.max(...values);
    };
    const route = url + "/traceability/index.html";
    await page.goto(route);
    await page.getByText("100 visible requirements", {exact: false}).waitFor({timeout: 120000});
    assert.equal(await page.getByRole("button", {name: "Cross-matrix"}).isDisabled(), true);
    assert.equal(await page.locator("tbody tr").count(), 50);
    await page.getByRole("button", {name: "Next page"}).click();
    await page.getByText("Page 2", {exact: true}).waitFor({timeout: 120000});
    assert.match(await page.locator("tbody tr").last().textContent(), /X-REQ-100/u);
    const baseline = await rss();
    const heap = [];
    const resident = [];
    let measuring = true;
    const sampling = (async () => {
      while (measuring) {
        heap.push((await pageCdp.send("Runtime.getHeapUsage")).usedSize);
        resident.push(await rss());
        await new Promise(resolve => setTimeout(resolve, 175));
      }
    })();
    const started = performance.now();
    const hash = data => createHash("sha256").update(data).digest("hex");
    try {
      assert.equal(hash(await exported("json")), hash(await readFile(resolve(expected, "matrix.json"))));
    } finally { measuring = false; await sampling; }
    const blobs = await page.evaluate(() => window.traceBlobs);
    assert.equal(blobs.created.length, 1);
    assert.equal(blobs.revoked.length, 0);
    const exportMs = Math.round(performance.now() - started);
    await page.getByLabel("Search requirements").fill("missing requirement");
    await page.getByRole("button", {name: "Apply scope"}).click();
    await page.getByText("No requirements match this scope.").waitFor();
    assert.deepEqual(await page.evaluate(() => window.traceBlobs.revoked), [blobs.created[0].url]);
    assert.equal(await page.getByRole("link", {name: "Download JSON"}).count(), 0);
    const after = await rss();

    let stalled;
    const intercepted = new Promise(resolve => { stalled = resolve; });
    await page.route(/\/trace\/[0-9a-f]{64}\.json$/u, async pending => {
      stalled();
      await new Promise(resolve => setTimeout(resolve, 400));
      await pending.continue().catch(() => {});
    }, {times: 1});
    await page.getByLabel("Search requirements").fill("");
    await page.getByRole("button", {name: "Apply scope"}).click();
    await intercepted;
    await page.getByLabel("Search requirements").fill("missing requirement");
    await page.getByRole("button", {name: "Apply scope"}).click();
    await page.getByText("No requirements match this scope.").waitFor();
    assert.equal(await page.getByRole("link", {name: "Download JSON"}).count(), 0);

    const artifact = createHash("sha256").update("X-TST-001").digest("hex");
    await page.goto(url + "/artifacts/" + artifact + ".html");
    const path = page.getByRole("link", {name: "missing/a b#é.py", exact: true});
    assert.match(await path.getAttribute("href"), /^https:\/\/example\.invalid\/[0-9a-f]{40}\/missing\/a%20b%23%C3%A9\.py$/u);
    assert.equal(await page.getByText("<case>[one]", {exact: true}).count(), 1);
    await path.focus();
    assert.deepEqual(errors, []);
    assert.deepEqual(leaks, []);
    console.log(JSON.stringify({browser: browser.version(), rows: 100, targets: 51,
      completeExportBytes: blobs.created[0].bytes, exportMs, peakJsHeapBytes: Math.max(...heap),
      rendererBaselineKiB: baseline, rendererPeakKiB: Math.max(...resident), rendererAfterRevocationKiB: after,
      verified: ["ordinary locator", "large JSON parity", "pagination", "late cancellation", "Blob URL revocation", "source escaping", "no outbound fetch"]}));
  } else {
    for (const [matrix, command] of [["test", "requirement-to-test"], ["allocation", "requirement-to-allocation"]]) {
      const route = `${url}/traceability/index.html?matrix=${command}&id=DEMO-REQ-001&include_descendants=true`;
      await page.goto(route);
      await page.getByText("Global coverage 3/5 (60.00%)", {exact: false}).waitFor();
      assert.equal(await page.locator("tbody tr").count(), 6);
      await page.getByRole("button", {name: "Cross-matrix"}).click();
      await page.getByRole("button", {name: "List view"}).waitFor();
      await page.getByRole("button", {name: "List view"}).click();
      for (const format of ["json", "csv"]) {
        assert.deepEqual(await exported(format), await readFile(resolve(expected, matrix + "." + format)));
      }
      await page.getByLabel("Row order").selectOption("Title descending");
      assert.deepEqual(await exported("json"), await readFile(resolve(expected, matrix + ".json")));
    }
    await page.goto(url + "/traceability/index.html?id=DEMO-REQ-001&include_descendants=true&row.status=approved&target.method=automated");
    const filtered = JSON.parse((await exported("json")).toString());
    assert.equal(filtered.scoped_coverage.assessed, 3);
    assert.deepEqual(filtered.requirements.map(row => [row.id, row.target_count, row.targets.length]),
      [["DEMO-REQ-001", 0, 0], ["DEMO-REQ-002", 1, 0], ["DEMO-REQ-004", 2, 1]]);
    await page.goto(url + "/index.html");
    await page.getByRole("link", {name: "3 covered", exact: true}).focus();
    await page.keyboard.press("Enter");
    await page.locator("tbody tr").first().waitFor();
    assert.equal(await page.locator("tbody tr").count(), 3);
    const uncovered = page.getByRole("cell", {name: "Uncovered", exact: true});
    assert.equal(await uncovered.count(), 0);
    for (const [code, requirements] of [
      ["ACT-001", [2, 3]], ["UC-001", [2, 3]], ["REQ-001", [1]], ["CMP-001", [2]],
      ["IFC-001", [4]], ["TST-002", [3, 4, 6]], ["RSK-001", [6]], ["ADR-001", [3]],
    ]) {
      const id = "DEMO-" + code;
      const artifact = createHash("sha256").update(id).digest("hex");
      await page.goto(url + "/artifacts/" + artifact + ".html");
      await page.getByRole("link", {name: "View traceability scope"}).click();
      assert.equal(new URL(page.url()).searchParams.get("id"), id);
      await page.locator("tbody tr").first().waitFor();
      const identities = await page.locator("tbody th a").allTextContents();
      assert.deepEqual(identities.map(cell => cell.split(" · ")[0]),
        requirements.map(number => "DEMO-REQ-" + String(number).padStart(3, "0")));
    }
    assert.deepEqual(errors, []);
    assert.deepEqual(leaks, []);
    console.log("Traceability browser smoke passed: four byte-equivalent downloads, filtered scope, cross-matrix, keyboard drill-down and eight detail actions.");
  }
} finally {
  await browser.close();
  await new Promise(resolve => server.close(resolve));
  if (fixture) await rm(fixture, {recursive: true, force: true});
}
