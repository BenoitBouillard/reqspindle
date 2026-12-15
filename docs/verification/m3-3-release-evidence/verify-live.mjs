import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
const {chromium}=await import(pathToFileURL(resolve('frontend/node_modules/@playwright/test/index.mjs')).href);
const base='https://benoitbouillard.github.io/reqspindle/', manifest=JSON.parse(await readFile('build/release-v0.5.1/portal/manifest.json','utf8'));
const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
try {
 const context=await browser.newContext(), page=await context.newPage(), errors=[], external=[];
 page.on('pageerror',error=>errors.push(error.message));
 await context.route(url=>url.origin!==new URL(base).origin,route=>{external.push(route.request().url());return route.abort();});
 await page.goto(base);
 assert.equal(await page.locator('html').getAttribute('data-tool-version'),'0.5.1');
 assert.equal(await page.locator('html').getAttribute('data-generation'),manifest.generation_id);
 const asset=new URL(await page.locator('html').getAttribute('data-mermaid-asset'),page.url()).href;
 const head=await page.request.head(asset);assert.ok(head.ok());assert.match(head.headers()['content-type'],/javascript/);
 await page.goto(base+'catalogue/index.html?q=Mermaid%20Markdown%20diagrams');
 await page.locator('#interactive [data-artifact-id="RSP-REQ-338"]').waitFor();
 const id='RSP-REQ-338',hash=createHash('sha256').update(id).digest('hex');
 await page.goto(base+'artifacts/'+hash+'.html');
 assert.equal(JSON.parse(await page.locator('#normalized + pre').textContent()).id,id);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log(JSON.stringify({url:base,browser:browser.version(),version:'0.5.1',generation:manifest.generation_id,searchAndDetail:true,mermaidMime:head.headers()['content-type'],errors,external},null,2));
} finally {await browser.close();}
