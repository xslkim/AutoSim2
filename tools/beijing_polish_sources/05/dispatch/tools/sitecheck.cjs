const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const path=require('path'),{pathToFileURL}=require('url'),fs=require('fs'),assert=require('assert').strict;
(async()=>{
const folder=path.resolve(__dirname,'..'),file=pathToFileURL(path.join(folder,'start.html')).href,plan=JSON.parse(fs.readFileSync(path.join(folder,'plan.json'),'utf8'));
const b=await chromium.launch({channel:'msedge',headless:true});try{
const p=await b.newPage({viewport:{width:1410,height:1100}});
let errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('requestfailed',r=>errors.push(r.url()));
await p.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async v=>window.__testSelection=v}}));
await p.goto(file);
const check=async()=>{await p.evaluate(()=>Promise.all(Array.from(document.images,i=>i.decode())));assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));};
await check();await p.screenshot({path:path.join(folder,'qa','preview.png')});
for(let i=1;i<=7;i++){await p.locator('#agents button').nth(i-1).click();assert.equal(await p.locator('#tasks li').count(),8);await p.click('#copy');assert.equal(await p.evaluate(()=>window.__testSelection),plan.prompts[i]);await p.click('#more summary');await check()}
console.log('7 prompts, 56 groups');
for(let i=0;i<6;i++){await p.locator('#sites button').nth(i).click();for(let j=0;j<4;j++){await p.locator('#picks button').nth(j).click();await check()}}
console.log('24 paired views, 12 approach references');
await p.setViewportSize({width:390,height:844});await p.reload();await check();await p.locator('#agents button').nth(5).click();await p.click('#more summary');await check();await p.click('#links a:last-child');await check();
assert.equal(await p.evaluate(()=>location.hash),'#H03');assert.equal(errors.length,0,errors.join(' '));console.log('mobile and hash navigation OK')
} finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
