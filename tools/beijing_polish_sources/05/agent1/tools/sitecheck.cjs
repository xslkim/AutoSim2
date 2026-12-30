const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'), path=require('path'), assert=require('assert/strict');
(async()=>{
const base=pathToFileURL(path.resolve(__dirname,'..')).href+'/';
const browser=await chromium.launch({channel:'msedge',headless:true});
try {
 const w=await browser.newPage({viewport:{width:1480,height:900}});
 let errors=[];
 w.on('pageerror',e=>errors.push(e.message));w.on('requestfailed',e=>{if(!e.failure().errorText.includes('ABORTED'))errors.push(e.url())});
 await w.goto(base+'index.html');
 const rows=await w.evaluate(()=>Object.entries(D.weak));
 async function inspect(n){let imgs=await w.locator('#board img').evaluateAll(async a=>await Promise.all(a.map(async b=>{await b.decode();return b.naturalWidth})));assert.equal(imgs.length,n);return imgs}
 for(const [c,k] of rows){
  await w.evaluate(([c,k])=>{location.hash=c+'/'+k;render()},[c,k]);
  for(let mode of ['cy','ue','layer','empty','cy']){
    await w.locator('#'+mode).click();
    let dims=await inspect(3);
    if(mode=='cy'||mode=='ue')assert.deepEqual(dims.slice(1),[1920,1920])
  }
  await w.locator('#pair').click();await inspect(2);await w.locator('#pair').click();
 }
 let total=await w.evaluate(()=>Object.values(D.rows).flat().length);
 assert.equal(total,264);
 await w.setViewportSize({width:395,height:840});await inspect(3);
 assert(await w.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'mobile overflow');
 await w.setViewportSize({width:1350,height:865});
 let groups=[];
 for(let group of 'ABCD'){
  await w.goto(base+'blind.html?g='+group);
  assert.equal(await w.locator('article').count(),0);
  await w.locator('#start').click();await w.locator('#frame').waitFor({state:'visible'});
  const data=await w.evaluate(()=>items.map(v=>[v.c,v.direction,v.rev]).sort());
  assert.equal(new Set(data.map(x=>x[0])).size,6);
  assert.equal(data.length,6);groups.push(data);
  if(group=='A'){
   const start=Date.now(); await w.locator('#guess').waitFor({state:'visible'});
   let dt=Date.now()-start; assert(dt>=2650&&dt<5000,dt);
   console.log('timer ms',dt);
  }
 }
 assert.deepEqual(groups[0].map(v=>v.slice(0,2)),groups[1].map(v=>v.slice(0,2)));
 assert.deepEqual(groups[2].map(v=>v.slice(0,2)),groups[3].map(v=>v.slice(0,2)));
 for(let i=0;i<6;i++)assert.equal(new Set(groups.map(g=>g[i].join('/'))).size,4);
 assert.deepEqual(errors,[]);console.log('verified',total,rows.length,'sites, both engines, layers, paired view, four blind cohorts, no submitted answers')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

