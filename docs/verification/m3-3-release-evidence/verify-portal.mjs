/** Release consultation check against the actual, paginated engineering collection. */
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {createServer} from "node:http";
import {readFile} from "node:fs/promises";
import {resolve,extname,sep} from "node:path";
import {pathToFileURL} from "node:url";
const {chromium} = await import(pathToFileURL(resolve("frontend/node_modules/@playwright/test/index.mjs")).href);
const root=resolve(process.argv[2]), proof=JSON.parse(await readFile(resolve(root,"generation.json"),"utf8"));
assert.equal(proof.input.generator_version,"0.5.1");
const entries=proof.input.graph.artifacts, records=entries.map(entry=>entry.record);
const external=[], errors=[], results=[];
const types={".html":"text/html",".js":"text/javascript",".css":"text/css",".json":"application/json",".svg":"image/svg+xml",".txt":"text/plain"};
const server=createServer(async(req,res)=>{
 try {
  let path=new URL(req.url,"http://local").pathname.replace(/^\/nested\/release/,"");if(path.endsWith("/"))path+="index.html";
  const file=resolve(root,"."+path);assert.ok(file.startsWith(root+sep));
  res.setHeader("Content-Type",types[extname(file)]??"application/octet-stream");res.end(await readFile(file));
 } catch {res.statusCode=404;res.end("Missing");}
});
await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
const origin=`http://127.0.0.1:${server.address().port}`;
const browser=await chromium.launch({executablePath:"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
try {
 for(const prefix of ["","/nested/release"]){
  const context=await browser.newContext({viewport:{width:prefix?390:1120,height:900},colorScheme:prefix?"dark":"light"});
  await context.route(url=>url.origin!==origin,route=>{external.push(route.request().url());return route.abort();});
  const page=await context.newPage();page.on("pageerror",error=>errors.push(error.message));
  const base=origin+prefix, controls=page.locator("#interactive");
  async function catalogue(path,expected){
   await page.goto(base+path);await controls.getByRole("status").waitFor();
   const ids=[];
   for(let i=0;i<100;i++){
    ids.push(...await controls.locator("tbody [data-artifact-id]").evaluateAll(rows=>rows.map(row=>row.dataset.artifactId)));
    const next=controls.locator(".catalogue-pagination button").last();
    if(await next.isDisabled())break;
    await next.click();
   }
   assert.deepEqual(ids.sort(),expected.map(record=>record.id).sort());
   assert.equal(new Set(ids).size,ids.length);
  }
  await page.goto(base+"/index.html");
  assert.match(await page.locator(".tool-version").textContent(),/^ReqSpindle 0\.5\.1/);
  assert.ok(await page.locator("html").evaluate(node=>node.scrollWidth<=node.clientWidth));
  for(const state of ["draft","in_review","approved","obsolete"]){
   const requirements=records.filter(record=>record.type==="requirement");
   assert.equal(await page.locator(`[data-lifecycle="${state}"] strong`).textContent(),String(requirements.filter(record=>record.status===state).length));
  }
  const notices=await page.getByRole("link",{name:"Third-party notices"}).getAttribute("href");
  const notice=await page.request.get(new URL(notices,page.url()).href);assert.ok(notice.ok());assert.match(await notice.text(),/mermaid 12\.4\.1/);
  await catalogue("/catalogue/index.html",records);
  for(const state of ["draft","in_review","approved","obsolete"])
   await catalogue("/catalogue/requirement/index.html?status="+state,records.filter(record=>record.type==="requirement"&&record.status===state));
  await page.goto(base+"/catalogue/index.html?q=Mermaid%20Markdown%20diagrams");await controls.getByRole("status").waitFor();
  await controls.locator('[data-artifact-id="RSP-REQ-338"]').waitFor();
  await controls.getByLabel("Search",{exact:true}).fill("no-results-release-051-canary");
  assert.match(await controls.getByRole("status").textContent(),/^0 matches/);
  const id="RSP-REQ-338", path="/artifacts/"+createHash("sha256").update(id).digest("hex")+".html";
  await page.goto(base+path);
  assert.deepEqual(JSON.parse(await page.locator("#normalized + pre").textContent()),records.find(record=>record.id===id));
  await page.getByRole("link",{name:"Explore relationships",exact:true}).click();
  await controls.getByText("Exact directed edges",{exact:true}).waitFor();
  results.push({prefix:prefix||"/",catalogueIds:records.length,lifecyclePopulations:"exact across all pages",sourceRecord:"exact",theme:prefix?"dark":"light"});
  await context.close();
 }
 assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
 console.log(JSON.stringify({browser:browser.version(),results,external,errors},null,2));
} finally {await browser.close();await new Promise(resolve=>server.close(resolve));}
