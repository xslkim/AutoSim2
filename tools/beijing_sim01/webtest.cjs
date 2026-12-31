// File-origin QA using local Edge. All requests must stay on disk.
const path=require('path'),fs=require('fs'),{pathToFileURL,fileURLToPath}=require('url');
const {chromium}=require(process.env.PLAYWRIGHT_ROOT || path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
const out=path.resolve(__dirname,'../../outputs/beijing_sim/01');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const page=await browser.newPage({viewport:{width:1500,height:980}});
 const errors=[],seen=new Set();
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('requestfailed',r=>{if(!r.url().endsWith('.mp4'))errors.push(r.url())});
 await page.route('**/*',route=>route.request().url().startsWith('file:')?route.continue():route.abort());
 async function check(){
  const result=await page.evaluate(async()=>{
   let imgs=[...document.querySelectorAll('figure img')];
   await Promise.all(imgs.map(i=>i.decode()))
   if(imgs.some(i=>i.naturalWidth<100))throw Error('empty image');
   let v=document.querySelector('video')
   if(v){await new Promise((resolve,reject)=>{
    if(v.readyState>=1)return resolve()
    v.onloadedmetadata=resolve
    v.onerror=()=>reject(Error('media error '+v.error.code))
    setTimeout(()=>reject(Error('media timeout')),9000)
   })
    if(!v.duration||v.videoWidth!==1920||v.videoHeight!==1080)throw Error('video dimensions')
   }
   if(document.documentElement.scrollWidth>innerWidth+1)throw Error('overflow')
   return [...document.querySelectorAll('a')].map(a=>a.href)
  })
  for(const href of result)if(!seen.has(href)){
   seen.add(href)
   if(!href.startsWith('file:') || !fs.existsSync(fileURLToPath(href)))errors.push(href)
  }
 }
 try{
  await page.goto(pathToFileURL(path.join(out,'index.html')).href);
  await check();
  await page.screenshot({path:path.join(out,'lab','browser.png')})
  await page.locator('figure img').first().click()
  await page.keyboard.press('Escape')
  await page.evaluate(()=>{window.go=(c,i,t)=>{code=c;site=i;tab=t;render()}})
  const data=await page.evaluate(()=>Object.fromEntries(keys.map(c=>[c,[db[c].views.length,Object.keys(db[c].samples)]])))
  for(const [c,[views,frames]] of Object.entries(data)){
   for(let i=0;i<views;i++){
    for(const d of ['busy','normal']){
     await page.evaluate(([c,i,d])=>{density=d;go(c,i,0)},[c,i,d]); await check()
    }
    let keys=await page.evaluate(([c,i])=>Object.keys({...db[c].views[i].pairs,...(!i?db[c].front:{})}),[c,i])
    for(const p of keys){await page.evaluate(([c,i,p])=>{pair=p;go(c,i,1)},[c,i,p]); await check()}
   }
   for(const m of [2,4]){await page.evaluate(([c,m])=>go(c,0,m),[c,m]); await check()}
   for(const frame of frames){await page.evaluate(([c,f])=>{sample=f;go(c,0,3)},[c,frame]);await check()}
   console.log(c,seen.size)
  }
  await page.setViewportSize({width:390,height:844})
  for(let m=0;m<5;m++){await page.evaluate(i=>go('H03',0,i),m);await check()}
  await page.goto(pathToFileURL(path.join(out,'blind.html')).href);
  await check()
  const test={links:seen.size,errors,seconds:await page.evaluate(()=>document.querySelector('video').duration)}
  fs.writeFileSync(path.join(out,'webtest.json'),JSON.stringify(test,null,2))
  console.log(test)
  if(errors.length || test.seconds!==62)process.exitCode=1
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
