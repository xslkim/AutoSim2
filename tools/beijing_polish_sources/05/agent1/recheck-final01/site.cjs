const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path'),assert=require('assert/strict');
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try{
 const p=await b.newPage({viewport:{width:1490,height:850}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
 let total=await p.evaluate(async()=>{let n=0
 for(const [c,v] of Object.entries(data))for(const w of v.rows){
    history.replaceState(null,'','#'+c+'/'+w.k);render();
    const imgs=Array.from(document.querySelectorAll('img'));await Promise.all(imgs.map(f=>f.decode()))
    if(imgs.some(f=>!f.naturalWidth)||document.querySelectorAll('#grid img').length!==(w.photo?3:2))throw Error(w.k);
    n++;
 }return n});
 assert.equal(total,51);await p.locator('#locations button').nth(2).click();await p.waitForURL(/F01/);
 await p.locator('#zoom').click();assert.equal(await p.locator('#zoom').textContent(),'还原大小');
 for(let width of [1300,390]){await p.setViewportSize({width,height:800});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),width+'px overflow')}
 assert.equal(errs.length,0);console.log('OK: 51 rows, decoding, zoom, desktop and mobile widths')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
