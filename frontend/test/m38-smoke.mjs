/** RSP-TST-335. Run with CHROME_BIN and REQSPINDLE_BIN pointing to the installed executables. */
import assert from "node:assert/strict";
import {execFileSync, spawn} from "node:child_process";
import {createHash} from "node:crypto";
import {once} from "node:events";
import {cp, mkdtemp, readFile, realpath, rm, unlink, writeFile} from "node:fs/promises";
import {createServer} from "node:http";
import {tmpdir} from "node:os";
import {extname, join} from "node:path";
import {setTimeout} from "node:timers/promises";
import {fileURLToPath} from "node:url";
import {chromium, expect} from "@playwright/test";
import {assertOnlyPreferences} from "./preferences-check.mjs";

const cli = process.env.REQSPINDLE_BIN;
const scratch = await realpath(await mkdtemp(join(tmpdir(), "reqspindle-m38-smoke-")));
const project = join(scratch, "project");
const output = join(scratch, "static");
const artifact = join(project, "artifacts/health-check.md");
const related = join(project, "artifacts/use-cases.yaml");
const config = join(project, "reqspindle.yaml");
const route = "/artifacts/" + createHash("sha256").update("DEMO-REQ-001").digest("hex") + ".html";
const types = {".html": "text/html", ".json": "application/json", ".js": "text/javascript",
  ".css": "text/css", ".svg": "image/svg+xml"};

async function listen(server) {
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  return server.address().port;
}

await cp(fileURLToPath(new URL("../../examples/minimal", import.meta.url)), project, {recursive: true});
const git = (...args) => execFileSync("git", ["-C", project, ...args]);
git("init", "-q");
git("add", ".");
git("-c", "user.name=ReqSpindle Tests", "-c", "user.email=tests@example.invalid",
  "-c", "commit.gpgsign=false", "commit", "-qm", "Preview fixture");
const reservation = createServer();
const port = await listen(reservation);
await new Promise(resolve => reservation.close(resolve));
const origin = `http://127.0.0.1:${port}`;
const child = spawn(cli, ["serve", "--project", project, "--port", String(port)]);
const exited = once(child, "exit");
let cliErrors = "";
child.stderr.on("data", data => { cliErrors += data; });
child.stdout.resume();
const staticServer = createServer(async (req, res) => {
  const {pathname} = new URL(req.url, "http://127.0.0.1");
  if (!/^\/offline\/[a-z0-9._/-]+$/u.test(pathname) || pathname.split("/").includes("..")) {
    return res.writeHead(404).end();
  }
  try {
    const body = await readFile(join(output, pathname.slice("/offline/".length)));
    res.writeHead(200, {"Content-Type": types[extname(pathname)] ?? "application/octet-stream"}).end(body);
  } catch {
    res.writeHead(404).end();
  }
});
let browser;
try {
  const deadline = Date.now() + 12000;
  for (;;) {
    assert(Date.now() < deadline && child.exitCode === null, cliErrors || "Preview failed to start");
    try {
      if ((await fetch(origin + "/manifest.json")).ok) break;
    } catch { /* Wait for the loopback socket. */ }
    await setTimeout(100);
  }
  browser = await chromium.launch({executablePath: process.env.CHROME_BIN, args: ["--no-sandbox"]});
  const context = await browser.newContext();
  const external = [];
  const localOrigins = new Set([origin]);
  await context.route(url => !localOrigins.has(url.origin), route => {
    external.push(route.request().url());
    return route.abort();
  });
  const page = await context.newPage();
  await page.goto(origin + "/documents/index.html");
  await expect(page.getByText("No documents are selected.")).toBeVisible();
  await page.getByRole("navigation", {name: "Document views"}).getByRole("link", {name: "Tree"}).click();
  await page.waitForURL(origin + "/documents/tree.html");
  const url = origin + route + "?review=1#authored";
  await page.goto(url);
  await expect(page.getByRole("heading", {name: "Respond to a health request"})).toBeVisible();
  await page.locator(".nav-toggle").click();
  const saved = await assertOnlyPreferences(page);
  assert.deepEqual(new Map(saved), new Map([
    ["reqspindle.v1|/|documents", "tree"], ["reqspindle.v1|/|navigation", "compact"],
  ]));

  const edited = (await readFile(artifact, "utf8")).replace("Respond to a health request", "Report service health");
  await writeFile(artifact, edited);
  await writeFile(related, (await readFile(related, "utf8")).replace(/title: .+/u, "title: Inspect service health"));
  await expect(page.getByRole("heading", {name: "Report service health"})).toBeVisible({timeout: 12000});
  assert.equal(page.url(), url);
  assert.deepEqual(await assertOnlyPreferences(page), saved);
  const documents = page.locator(".desktop-sidebar").getByRole("link", {name: "Documents", exact: true});
  await expect(documents).toHaveAttribute("href", /\/documents\/tree\.html$/u);

  const originalConfig = await readFile(config);
  await writeFile(config, "[bad");
  await expect(page.getByRole("status").filter({hasText: "Stale preview:"})).toBeVisible({timeout: 12000});
  await expect(page.getByRole("heading", {name: "Report service health"})).toBeVisible();
  await writeFile(config, originalConfig);
  await expect(page.getByRole("status").filter({hasText: "Stale preview:"})).toHaveCount(0, {timeout: 12000});

  await unlink(artifact);
  const link = page.getByRole("link", {name: "Open the current portal"});
  await expect(link).toBeVisible({timeout: 12000});
  assert.equal(page.url(), url);
  const landing = await context.newPage();
  const landingResponse = await landing.goto(origin + await link.getAttribute("href"));
  assert(landingResponse.ok());
  await landing.close();
  await writeFile(artifact, edited);
  await expect(page.getByRole("heading", {name: "Report service health"})).toBeVisible({timeout: 12000});
  assert.equal(page.url(), url);
  assert.deepEqual(await assertOnlyPreferences(page), saved);

  const catalogue = await context.newPage();
  await catalogue.route("**/portal.json", route => route.fulfill({body: "{}"}), {times: 1});
  await catalogue.goto(origin + "/catalogue/index.html");
  await expect(catalogue.getByText("Catalogue data could not be loaded.", {exact: false})).toBeVisible();
  await writeFile(artifact, edited.replace("Report service health", "Check service health"));
  await expect(catalogue.getByRole("link", {name: "Check service health"})).toBeVisible({timeout: 12000});

  execFileSync(cli, ["build", "--project", project, "--output-dir", output]);
  const staticOrigin = "http://127.0.0.1:" + await listen(staticServer);
  localOrigins.add(staticOrigin);
  const offline = await context.newPage();
  const requests = [];
  offline.on("request", request => requests.push(request.url()));
  await offline.goto(staticOrigin + "/offline/catalogue/index.html");
  await offline.getByRole("link", {name: "Check service health"}).click();
  await expect(offline.getByRole("heading", {name: "Check service health"})).toBeVisible();
  await offline.locator(".nav-toggle").click();
  await offline.reload();
  assert.deepEqual(await assertOnlyPreferences(offline), [["reqspindle.v1|/offline/|navigation", "compact"]]);
  assert(!requests.some(url => url.includes("/__reqspindle/")));
  assert.deepEqual(external, []);
  console.log("RSP-TST-335 passed: refresh, stale/recovery, removals, bootstrap failure, preferences and static hosting");
} finally {
  await browser?.close();
  if (staticServer.listening) await new Promise(resolve => staticServer.close(resolve));
  if (child.exitCode === null) child.kill("SIGINT");
  const [code] = await exited;
  await rm(scratch, {recursive: true, force: true});
  assert.equal(code, 0, cliErrors);
}
