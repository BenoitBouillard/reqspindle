/** Chrome acceptance procedures for RSP-TST-139–142, including the RSP-TST-043 diamond. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { assertOnlyPreferences } from "./preferences-check.mjs";

export async function explorerAcceptance(page, base) {
  const panel = page.locator("#interactive");
  const count = panel.locator(".graph-count");
  const jump = panel.getByRole("link", {name: "Open the visible related artifacts in the catalogue"});
  const [root, left, right, leaf] = [1, 2, 3, 4].map(number => `ALL-REQ-00${number}`);
  const rootEdges = [[left, root], [right, root]];
  const leftEdge = [leaf, left], rightEdge = [leaf, right];
  const derives = ends => ends.map(([source, target]) => [source, "derives_from", target]);
  const detail = id => `${base}/artifacts/${createHash("sha256").update(id).digest("hex")}.html`;
  const graphUrl = base + "/graph/index.html";
  const treeUrl = base + "/decomposition/index.html";
  const selectedRoots = () => panel.locator(".graph-root-chips button").allTextContents();
  const edgeRows = () => panel.locator(".graph-edge-table tbody tr").evaluateAll(rows => rows.map(
    row => [row.cells[0].querySelector("a").textContent, row.cells[1].textContent, row.cells[2].querySelector("a").textContent]));
  const showEdges = () => panel.getByText("Exact directed edges", {exact: true}).click();
  const tree = panel.getByRole("list", {name: "Decomposition tree"});
  const toggle = id => tree.getByRole("button", {name: new RegExp(`^(Collapse|Expand) ${id}$`)});
  const select = id => panel.getByRole("button", {name: `Select ${id}`, exact: true});
  const context = panel.getByRole("complementary", {name: "Selected artifact"});
  const canvas = panel.locator(".graph-canvas");
  const depth = panel.getByLabel("Depth", {exact: true});
  const direction = panel.getByLabel("Direction", {exact: true});
  const share = panel.getByRole("button", {name: "Share view"});
  const reset = panel.getByRole("button", {name: "Reset"});
  const filters = panel.locator(".graph-filters summary");
  const kind = value => panel.getByRole("group", {name: "Relationship types"}).getByRole("checkbox", {name: value, exact: true});
  const type = value => panel.getByRole("group", {name: "Artifact types"}).getByRole("checkbox", {name: value, exact: true});
  const rootMenu = panel.locator(".graph-root-picker summary");
  const rootSearch = panel.getByRole("searchbox", {name: "Search roots"});
  async function chooseRoot(query, id) {
    await rootSearch.fill(query);
    await panel.getByRole("checkbox", {name: new RegExp(`^${id} ·`)}).check();
  }
  async function setDepth(value) {
    await depth.fill(String(value));
    await depth.press("Tab");
  }
  async function related() { return JSON.parse(new URL(await jump.getAttribute("href")).searchParams.get("ids")).sort(); }
  async function copyView() {
    await share.click();
    return page.evaluate(() => navigator.clipboard.readText());
  }
  async function fresh(url, examine) {
    const tab = await page.context().newPage();
    try {
      await tab.goto(url);
      await tab.locator(".graph-count").waitFor();
      await examine(tab);
    } finally { await tab.close(); }
  }

  await page.context().grantPermissions(["clipboard-read", "clipboard-write"], {origin: new URL(base).origin});
  await page.goto(graphUrl + "?root=" + root);
  await count.waitFor();
  assert.deepEqual(await selectedRoots(), [root]);
  assert.equal(await depth.inputValue(), "1");
  await showEdges();
  const authored = await edgeRows();
  assert(authored.some(([from, kind, to]) => from === left && kind === "derives_from" && to === root));
  assert(authored.some(([from, kind, to]) => from === root && kind === "allocated_to" && to === "ALL-CMP-001"));

  // Read back the pinned renderer's node labels and authored edge bindings, then use real pointer events.
  const rendered = await canvas.evaluate(container => {
    const cy = container._cyreg.cy;
    return {
      nodes: cy.nodes().map(node => [node.id(), node.style("label"), node.hasClass("root"), node.data("type")]),
      edges: cy.edges().map(edge => [edge.source().id(), edge.style("label"), edge.target().id(), edge.style("target-arrow-shape")]),
    };
  });
  assert(rendered.nodes.some(([id, label, isRoot, type]) =>
    id === root && label === `${root}\nReport readiness` && isRoot && type === "requirement"));
  assert(rendered.nodes.some(([id, label, isRoot, type]) =>
    id === "ALL-CMP-001" && label.endsWith("Service") && !isRoot && type === "component"));
  assert(rendered.edges.every(edge => edge[3] === "triangle"));
  assert.deepEqual(rendered.edges.map(edge => edge.slice(0, 3)).sort(), authored.toSorted());
  const camera = () => canvas.evaluate(container => {
    const cy = container._cyreg.cy;
    return {zoom: cy.zoom(), pan: cy.pan()};
  });
  const point = id => canvas.evaluate((container, id) => container._cyreg.cy.getElementById(id).renderedPosition(), id);
  const positions = () => canvas.evaluate(container => Object.fromEntries(
    container._cyreg.cy.nodes().map(node => [node.id(), {...node.position()}])));


  await panel.getByRole("button", {name: "Fit graph"}).click();
  const fitted = await camera();
  await panel.getByRole("button", {name: "Zoom in"}).click();
  assert((await camera()).zoom > fitted.zoom);
  const viewport = panel.getByRole("region", {name: /^Relationship graph/});
  await viewport.press("ArrowRight");
  assert.notDeepEqual((await camera()).pan, fitted.pan);
  const bounds = await canvas.boundingBox();
  await page.mouse.move(bounds.x + 12, bounds.y + 12);
  await page.mouse.down();
  const beforeDrag = await camera();
  await page.mouse.move(bounds.x + 55, bounds.y + 55, {steps: 4});
  await page.mouse.up();
  assert.notDeepEqual((await camera()).pan, beforeDrag.pan);
  await panel.getByRole("button", {name: "Fit graph"}).click();
  assert.deepEqual(await edgeRows(), authored);
  const beforeDragNodes = await positions();
  const grab = await point(root), canvasBounds = await canvas.boundingBox();
  await page.mouse.move(canvasBounds.x + grab.x, canvasBounds.y + grab.y);
  await page.mouse.down();
  await page.mouse.move(canvasBounds.x + grab.x + 22, canvasBounds.y + grab.y + 18, {steps: 4});
  await page.mouse.up();
  const draggedNodes = await positions();
  assert.notDeepEqual(draggedNodes[root], beforeDragNodes[root]);
  for (const id of Object.keys(beforeDragNodes).filter(id => id !== root)) {
    assert.deepEqual(draggedNodes[id], beforeDragNodes[id]);
  }
  const beforeSelection = await camera();
  const beforeSize = await canvas.boundingBox();
  await canvas.click({position: await point(root)});
  await context.getByRole("heading", {name: root}).waitFor();
  assert.match(await context.textContent(), /Report readiness.*requirement.*draft/);
  assert.equal(await context.getByRole("link", {name: root, exact: true}).getAttribute("href"), detail(root));
  assert.deepEqual(await camera(), beforeSelection);
  assert.deepEqual(await canvas.boundingBox(), beforeSize);
  assert.equal(await page.locator(".portal-status").count(), 0);
  const fullscreen = panel.getByRole("button", {name: "Fullscreen", exact: true});
  await fullscreen.click();
  const fullscreenPlot = page.locator(".graph-plot:is(:fullscreen, [data-fullscreen])");
  await fullscreenPlot.waitFor({timeout: 5000});
  assert.equal(await fullscreenPlot.getByRole("link", {name: root, exact: true}).count(), 1);
  const fullBounds = await canvas.boundingBox(), contextBounds = await context.boundingBox();
  assert(contextBounds.x >= fullBounds.x && contextBounds.x + contextBounds.width <= fullBounds.x + fullBounds.width);
  await context.getByRole("button", {name: "Close selected artifact"}).click();
  await fullscreen.click();
  await fullscreenPlot.waitFor({state: "detached", timeout: 5000});
  await panel.getByRole("button", {name: "Fit graph"}).click();
  await canvas.dblclick({position: await point(right)});
  await page.waitForURL(graphUrl + "?root=" + right);
  await panel.getByRole("button", {name: "Remove root " + right}).waitFor();
  assert.equal(await depth.inputValue(), "1");
  await panel.getByText("Visible artifacts", {exact: true}).click();
  await select(right).press("Enter");
  await context.getByRole("heading", {name: right}).waitFor();
  assert.equal(await page.locator(":focus").textContent(), right);
  await context.getByRole("link", {name: right, exact: true}).press("Enter");
  await page.waitForURL(detail(right));
  await page.goto(graphUrl + "?root=" + root);
  await panel.getByText("Visible artifacts", {exact: true}).click();
  await select(right).press("Enter");
  await context.getByRole("button", {name: "Set as root"}).press("Enter");
  assert.deepEqual(await selectedRoots(), [right]);

  await reset.click();
  assert.deepEqual(await selectedRoots(), [root]);
  await rootMenu.click();
  await chooseRoot("rival", leaf);
  await rootMenu.click();
  assert.deepEqual(await selectedRoots(), [root, leaf]);
  await setDepth(2);
  await filters.click();
  await type("requirement").check();
  await type("component").check();
  await kind("derives_from").check();
  await kind("allocated_to").check();
  await filters.click();
  assert.deepEqual(await edgeRows(), [
    [root, "allocated_to", "ALL-CMP-001"], ...derives([...rootEdges, leftEdge, rightEdge]),
  ]);
  assert.deepEqual(await related(), ["ALL-CMP-001", left, right]);
  await direction.selectOption("outgoing");
  const unfilteredEdges = await panel.locator(".graph-edge-table tbody tr").allTextContents();
  await filters.click();
  await panel.getByLabel("Edge endpoint").fill(left);
  await panel.getByLabel("Edge endpoint").press("Tab");
  await filters.click();
  assert.deepEqual(await edgeRows(), derives([leftEdge, [left, root]]).reverse());
  const sharedGraph = await copyView();
  await fresh(sharedGraph, async tab => {
    assert.equal(await tab.locator(".graph-count").textContent(), await count.textContent());
    assert.match(await tab.locator(".graph-result-note").last().textContent(), /requirement.*derives_from.*ALL-REQ-002/);
    assert.deepEqual(await tab.locator(".graph-edge-table tbody tr").allTextContents(),
      await panel.locator(".graph-edge-table tbody tr").allTextContents());
  });
  const unavailableEndpoint = new URL(sharedGraph);
  const fragment = new URLSearchParams(unavailableEndpoint.hash.slice(1));
  const sharedState = JSON.parse(fragment.get("view"));
  fragment.set("view", JSON.stringify({...sharedState, endpoint: "ALL-REQ-999"}));
  unavailableEndpoint.hash = fragment.toString();
  await fresh(unavailableEndpoint.href, async tab => {
    await tab.getByText(/shared edge endpoint is unavailable and was cleared/).waitFor();
    assert.equal(await tab.getByLabel("Edge endpoint").inputValue(), "");
    assert.equal(await tab.getByLabel("Direction").inputValue(), "outgoing");
    assert.deepEqual(await tab.locator(".graph-root-chips button").evaluateAll(
      buttons => buttons.map(button => button.textContent)), [root, leaf]);
    assert.deepEqual(await tab.locator(".graph-edge-table tbody tr").allTextContents(), unfilteredEdges);
  });
  await reset.click();
  assert.deepEqual(await selectedRoots(), [root]);
  assert.equal(await direction.inputValue(), "both");
  assert.equal(await depth.inputValue(), "1");
  await direction.selectOption("incoming");
  await filters.click();
  await kind("derives_from").check();
  await filters.click();
  await viewport.press("ArrowRight");
  await panel.getByRole("button", {name: "Zoom in"}).click();
  const branchCamera = await camera(), branchPositions = await positions();
  await select(left).click();
  await context.getByRole("button", {name: "Expand", exact: true}).click();
  const expandedPositions = await positions();
  assert.deepEqual(await camera(), branchCamera);
  for (const [id, position] of Object.entries(branchPositions)) assert.deepEqual(expandedPositions[id], position);
  const added = expandedPositions[leaf], anchor = branchPositions[left];
  assert(Math.hypot(added.x - anchor.x, added.y - anchor.y) < 400);
  for (const position of Object.values(branchPositions)) {
    assert(Math.abs(added.x - position.x) >= 230 || Math.abs(added.y - position.y) >= 85);
  }
  assert.equal(await depth.inputValue(), "1");
  assert.deepEqual(await edgeRows(), derives([...rootEdges, leftEdge]));
  await fresh(await copyView(), async tab => {
    assert.equal(await tab.locator(".graph-count").textContent(), await count.textContent());
    assert.equal(await tab.getByLabel("Depth", {exact: true}).inputValue(), "1");
    assert.deepEqual(await tab.locator(".graph-edge-table tbody tr").allTextContents(),
      await panel.locator(".graph-edge-table tbody tr").allTextContents());
  });
  await context.getByRole("button", {name: "Collapse", exact: true}).click();
  assert.deepEqual(await edgeRows(), derives(rootEdges));
  assert.deepEqual(await positions(), branchPositions);
  assert.deepEqual(await camera(), branchCamera);
  await context.getByRole("button", {name: "Expand", exact: true}).click();
  assert.deepEqual(await edgeRows(), derives([...rootEdges, leftEdge]));
  const beforeRelayout = await positions();
  await panel.getByRole("button", {name: "Re-layout", exact: true}).click();
  assert.notDeepEqual(await positions(), beforeRelayout);
  assert.deepEqual(await edgeRows(), derives([...rootEdges, leftEdge]));
  await setDepth(2);
  await select(left).click();
  await context.getByRole("button", {name: "Collapse", exact: true}).click();
  assert.deepEqual(await edgeRows(), derives([...rootEdges, rightEdge]));
  assert.deepEqual(await related(), [left, right, leaf]);
  await select(right).click();
  await context.getByRole("button", {name: "Collapse", exact: true}).click();
  assert.deepEqual(await edgeRows(), derives(rootEdges));
  assert.deepEqual(await related(), [left, right]);
  await fresh(await copyView(), async tab => {
    assert.equal(await tab.locator(".graph-count").textContent(), await count.textContent());
  });
  await context.getByRole("button", {name: "Expand", exact: true}).click();
  assert.deepEqual(await edgeRows(), derives([...rootEdges, rightEdge]));

  for (const [url, pattern] of [
    [graphUrl + "?root=missing", /criteria were invalid or unavailable/],
    [treeUrl + "#view=%7B", /criteria were invalid or unavailable/],
    [graphUrl + "#view=" + encodeURIComponent(JSON.stringify({version: 1, roots: [root, "missing"],
      direction: "sideways", depth: 99, types: ["missing"], relations: [], endpoint: "", closed: [], closeByDefault: false})),
    /criteria were invalid or unavailable/],
  ]) {
    await fresh(url, async tab => tab.getByText(pattern).waitFor());
  }

  await page.goto(treeUrl + "?root=" + root);
  await setDepth(2);
  await showEdges();
  async function checkDiamond(extraEdges, leafCount) {
    const visible = leafCount ? [root, left, right, leaf] : [root, left, right];
    assert.deepEqual([...new Set(await tree.locator("a").allTextContents())].sort(), visible);
    assert.equal(await tree.getByRole("link", {name: leaf, exact: true}).count(), leafCount);
    const expectedEdges = [...rootEdges, ...extraEdges];
    assert.deepEqual(await edgeRows(), derives(expectedEdges));
    assert.equal(await count.textContent(), `${visible.length} unique artifacts and ${expectedEdges.length} directed edges.`);
    assert.deepEqual(await related(), visible.slice(1));
  }
  await checkDiamond([leftEdge, rightEdge], 2);
  await toggle(left).click();
  await checkDiamond([rightEdge], 1);
  await toggle(right).click();
  await checkDiamond([], 0);
  await fresh(await copyView(), async tab => {
    assert.equal(await tab.locator(".graph-count").textContent(), await count.textContent());
    assert.equal(await tab.getByRole("button", {name: `Expand ${left}`}).count(), 1);
    assert.equal(await tab.getByRole("button", {name: `Expand ${right}`}).count(), 1);
  });
  const catalogue = await page.context().newPage();
  try {
    await catalogue.goto(await jump.getAttribute("href"));
    await catalogue.locator(".catalogue-table").waitFor();
    assert.deepEqual(await catalogue.locator(".catalogue-table tbody tr").evaluateAll(rows =>
      rows.map(row => row.dataset.artifactId).sort()), [left, right]);
  } finally { await catalogue.close(); }

  await toggle(left).press("Enter");
  await checkDiamond([leftEdge], 1);
  await toggle(right).press("Enter");
  await checkDiamond([leftEdge, rightEdge], 2);
  const header = panel.getByRole("button", {name: "Source", exact: true});
  await header.click();
  assert.deepEqual(await edgeRows(), derives([leftEdge, rightEdge, [right, root], [left, root]]));
  await header.click();
  await panel.getByRole("button", {name: "Collapse all", exact: true}).click();
  assert.equal(await count.textContent(), "1 unique artifacts and 0 directed edges.");
  await panel.getByRole("button", {name: "Expand all", exact: true}).click();
  await checkDiamond([leftEdge, rightEdge], 2);
  await setDepth(1);
  assert.match(await count.textContent(), /3 unique artifacts and 2 directed edges.*outside the current bounds/);

  await rootMenu.click();
  await chooseRoot(leaf, leaf);
  await rootMenu.click();
  await panel.getByRole("button", {name: `Remove root ${root}`}).click();
  await direction.selectOption("outgoing");
  await setDepth(2);
  assert.equal(await tree.getByRole("link", {name: root, exact: true}).count(), 2);
  await toggle(left).click();
  assert.equal(await tree.getByRole("link", {name: root, exact: true}).count(), 1);
  await toggle(right).click();
  assert.equal(await tree.getByRole("link", {name: root, exact: true}).count(), 0);
  assert.deepEqual(await edgeRows(), derives([leftEdge, rightEdge]));
  await rootMenu.click();
  await chooseRoot("report readiness", root);
  await rootMenu.click();
  assert.deepEqual(await selectedRoots(), [leaf, root]);
  assert.deepEqual(await related(), [left, right]);
  await panel.getByRole("button", {name: "Collapse all", exact: true}).click();
  await fresh(await copyView(), async tab => {
    assert.equal(await tab.locator(".graph-count").textContent(), "2 unique artifacts and 0 directed edges.");
  });
  assert(await page.locator("html").evaluate(html => html.scrollWidth <= html.clientWidth));
  await assertOnlyPreferences(page);
}
