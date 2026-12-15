/** RSP-TST-321: wheel/pinch zoom and the accessible diagram actions disclosure. */
import assert from "node:assert/strict";

export async function checkDiagramControls(page, load) {
  let block = await load();
  const menu = () => block.locator(".diagram-actions"), toggle = () => menu().locator("summary");
  const viewport = () => block.locator(".diagram-viewport");
  const zoom = () => block.locator(".diagram-drawing").evaluate(node => new DOMMatrix(getComputedStyle(node).transform).a);
  await toggle().click();
  assert.equal(await menu().evaluate(node => node.open), false);
  assert.equal(await block.getByRole("button", {name:"Copy source",exact:true}).count(), 0);
  assert.deepEqual(await block.locator(".diagram-controls > button").allTextContents(), ["Enlarge diagram", "Zoom in", "Zoom out", "Reset diagram"]);
  await toggle().focus(); await page.keyboard.press("Enter");
  assert.equal(await menu().evaluate(node => node.open), true);
  await page.keyboard.press("Tab");
  assert.match(await page.locator(":focus").textContent(), /Copy source/);
  await page.keyboard.press("Enter");
  assert.equal(await menu().evaluate(node => node.open), false);
  assert.equal(await page.evaluate(() => window.copied), await block.locator(".diagram-source code").textContent());
  assert.equal(await toggle().evaluate(node => node === document.activeElement), true);
  await page.keyboard.press("Space");
  assert.equal(await menu().evaluate(node => node.open), true);
  await page.keyboard.press("Escape");
  assert.equal(await menu().evaluate(node => node.open), false);
  assert.equal(await toggle().evaluate(node => node === document.activeElement), true);
  await toggle().click(); await viewport().click({position:{x:10,y:10}});
  assert.equal(await menu().evaluate(node => node.open), false);

  await page.evaluate(() => document.addEventListener("wheel", event => {
    window.lastDiagramWheel = {ctrl:event.ctrlKey, trusted:event.isTrusted, prevented:event.defaultPrevented};
  }, {passive:true}));
  const node = block.locator(".diagram-drawing .node").first();
  const before = await node.boundingBox(), anchor = {x:before.x+before.width/2,y:before.y+before.height/2};
  const scroll = await page.evaluate(() => scrollY);
  await page.mouse.move(anchor.x,anchor.y); await page.mouse.wheel(0,-120);
  await page.waitForFunction(() => new DOMMatrix(getComputedStyle(document.querySelector(".diagram-drawing")).transform).a > 1);
  const after = await node.boundingBox();
  assert.ok(Math.abs(after.x+after.width/2-anchor.x)<1 && Math.abs(after.y+after.height/2-anchor.y)<1, "Zoom must retain the point under the cursor");
  assert.equal(await page.evaluate(() => scrollY), scroll);
  assert.deepEqual(await page.evaluate(() => window.lastDiagramWheel), {ctrl:false,trusted:true,prevented:true});
  const ordinaryZoom = await zoom();
  const browserScale = await page.evaluate(() => ({width:innerWidth,scale:visualViewport.scale}));
  await page.keyboard.down("Control"); await page.mouse.wheel(0,-60); await page.keyboard.up("Control");
  await page.waitForFunction(expected => new DOMMatrix(getComputedStyle(document.querySelector(".diagram-drawing")).transform).a > expected, ordinaryZoom);
  assert.deepEqual(await page.evaluate(() => window.lastDiagramWheel), {ctrl:true,trusted:true,prevented:true});
  assert.deepEqual(await page.evaluate(() => ({width:innerWidth,scale:visualViewport.scale})), browserScale);
  for (const [mode,delta] of [[1,-2],[2,-.25],[0,0]]) {
    const previous=await zoom();
    await viewport().dispatchEvent("wheel",{deltaY:delta,deltaMode:mode,clientX:anchor.x,clientY:anchor.y,bubbles:true,cancelable:true});
    assert.ok(delta===0 ? await zoom()===previous : await zoom()>previous);
  }
  for (const delta of [-1e9,1e9]) {
    for (let i=0;i<4;i++) await viewport().dispatchEvent("wheel",{deltaY:delta,clientX:anchor.x,clientY:anchor.y,bubbles:true,cancelable:true});
    assert.ok(Math.abs(await zoom()-(delta<0?8:.1))<.00001);
  }
  await block.getByRole("button",{name:"Reset diagram",exact:true}).click();
  assert.equal(await zoom(),1);
  await page.evaluate(() => scrollTo(0,0)); await page.mouse.move(600,20); await page.mouse.wheel(0,120);
  await page.waitForFunction(() => scrollY>0);
  assert.equal(await zoom(),1);
  assert.equal(await page.evaluate(() => window.lastDiagramWheel.prevented),false);

  for (const theme of ["light","dark"]) {
    await page.setViewportSize({width:theme==="dark"?360:1100,height:850});
    block=await load();
    await page.evaluate(theme => {document.documentElement.dataset.theme=theme;},theme);
    await page.waitForFunction(() => !document.querySelector('.mermaid-diagram button[disabled]'));
    const buttons=block.locator(".diagram-controls > button");
    const narrow=theme === "dark";
    for (const button of await buttons.all()) {
      assert.equal(await button.getAttribute("title"),await button.getAttribute("aria-label"));
      assert.equal(await button.locator(".diagram-button-label").evaluate(node=>getComputedStyle(node).display === "none"),narrow);
      assert.equal(await button.locator(".portal-icon").isVisible(),true);
    }
    if (narrow) {
      const rows=await buttons.evaluateAll(nodes=>nodes.map(node=>node.getBoundingClientRect().y));
      assert.ok(rows.every(y=>Math.abs(y-rows[0])<1),"Narrow toolbar icons fit on one row");
    }
    await toggle().click();
    const bounds=await block.locator(".diagram-actions-panel").boundingBox();
    assert.ok(bounds.x>=0 && bounds.x+bounds.width<=await page.evaluate(() => innerWidth));
    assert.equal(await block.getByRole("button",{name:/Export (SVG|PNG)/}).count(),2);
    if (process.env.RSP_CONTROL_SCREENSHOTS) await block.screenshot({path:process.env.RSP_CONTROL_SCREENSHOTS+`/actions-${theme}.png`});
    await page.keyboard.press("Escape");
  }
  await block.getByRole("button",{name:"Enlarge diagram",exact:true}).click();
  const bounds=await viewport().boundingBox(); await page.mouse.move(bounds.x+bounds.width/2,bounds.y+bounds.height/2);
  const beforeFull=await zoom();await page.mouse.wheel(0,-80);
  await page.waitForFunction(expected => new DOMMatrix(getComputedStyle(document.querySelector(".diagram-drawing")).transform).a > expected,beforeFull);
  await toggle().click(); await page.keyboard.press("Escape");
  assert.equal(await page.getByRole("dialog").count(),1,"Escape closes the actions menu before the full-screen dialog");
  await page.keyboard.press("Escape");assert.equal(await page.getByRole("dialog").count(),0);
  await page.setViewportSize({width:1100,height:850});
  return ["actions disclosure: keyboard, source copy, Escape and outside dismissal", "trusted wheel/Ctrl-wheel zoom anchored at pointer; bounds, delta modes and page scrolling", "actions menu in both themes, narrow icon-only toolbar with accessible names/tooltips, and full-screen consultation"];
}
