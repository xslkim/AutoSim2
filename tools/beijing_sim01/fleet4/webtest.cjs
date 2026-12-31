const path=require('path'),fs=require('fs'),{pathToFileURL,fileURLToPath}=require('url')
const {chromium}=require(process.env.PLAYWRIGHT_ROOT || path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'))
const out=path.resolve(__dirname,'../../../outputs/beijing_sim/01/lab/fleet4')
;(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true})
 try{
 const p=await b.newPage({viewport:{width:1440,height:965}})
 const errors=[],tested=[];p.on('pageerror',e=>errors.push(String(e)))
 await p.goto(pathToFileURL(path.join(out,'index.html')).href)
 for(const width of [1440,390]){
  await p.setViewportSize({width,height:965})
  for(let j=0;j<3;j++){
   await p.locator('#car button').nth(j).click()
   for(let k=0;k<5;k++){
    await p.locator('#scene button').nth(k).click()
    const links=await p.evaluate(async()=>{
     await Promise.all([...document.images].map(e=>e.decode()))
     if(document.images.length!==3 || [...document.images].some(e=>e.naturalWidth<300))throw Error('image')
     if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow')
     return [...document.links].map(e=>e.href)
    })
    for(const l of links)if(!fs.existsSync(fileURLToPath(l)))errors.push(l)
    if(j===0&&k===0&&width===1440)await p.screenshot({path:path.join(out,'layout.png')})
   }
  }
 }
 for(const c of ['H03','F01'])for(const f of ['select','stock','tad','meshy']){
  await p.selectOption('#place',c);await p.selectOption('#family',f)
  let r=await p.locator('video').evaluate(async v=>{v.muted=true;await v.play();await new Promise(r=>v.requestVideoFrameCallback(r));v.pause();return [v.videoWidth,v.videoHeight,v.duration,v.currentSrc.split('/').pop()]})
  tested.push(r)
  if(String(r)!=='1920,1080,15,'+f+'-'+c+'.mp4')errors.push(r)
 }
 fs.writeFileSync(path.join(out,'webtest.json'),JSON.stringify({tested,views:15,widths:[1440,390],errors},null,1))
 if(errors.length)throw Error(errors)
 console.log('15 views / desktop + mobile / eight 1080p vehicle clips passed')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
