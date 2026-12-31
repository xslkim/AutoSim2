const path=require('path'),fs=require('fs'),{pathToFileURL,fileURLToPath}=require('url')
const {chromium}=require(process.env.PLAYWRIGHT_ROOT || path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'))
const out=path.resolve(__dirname,'../../../outputs/beijing_sim/01/lab/city5')
;(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true})
 try{
 const p=await b.newPage({viewport:{width:1440,height:960}})
 const errors=[],links=new Set(),movies=new Set()
 p.on('pageerror',e=>errors.push(String(e)))
 const collect=async()=>{for(const x of await p.evaluate(()=>Array.from(document.querySelectorAll('a,img,video'),v=>v.href||v.src)))links.add(x)}
 const movie=async()=>{
  const v=await p.evaluate(async()=>{
   const m=document.querySelector('video');m.muted=true;await m.play()
   await new Promise(ok=>m.requestVideoFrameCallback(ok))
   m.pause();return [m.src,m.duration,m.videoWidth,m.videoHeight]
  })
  movies.add(v[0]);if(v[2]!==1920||v[3]!==1080)errors.push(v)
 }
 await p.goto(pathToFileURL(path.join(out,'index.html')).href)
 await movie();await p.screenshot({path:path.join(out,'desktop.png')})
 for(let i=0;i<6;i++){
  await p.locator('nav button').nth(i).click();await movie();await collect()
  if(i<2){
   await p.locator('#switch button').last().click();await movie();await collect()
   for(let j=0;j<3;j++){await p.locator('#toggle button').nth(j).click();await collect()}
  }
  const n=await p.locator('option').count()
  for(let j=0;j<n;j++){
   await p.selectOption('#view',String(j))
   for(let k=0;k<4;k++){await p.locator('#baseline button').nth(k).click();await collect()}
   for(let k=0;k<3;k++){await p.locator('#density button').nth(k).click();await collect()}
  }
 }
 for(let k=0;k<4;k++){await p.locator('#detail button').nth(k).click();await collect()}
 await p.setViewportSize({width:390,height:865})
 await p.locator('nav button').first().click();await p.evaluate(()=>window.scrollTo(0,0))
 await p.screenshot({path:path.join(out,'mobile.png')})
 if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))errors.push('mobile overflow')
 await p.goto(pathToFileURL(path.join(out,'sensors.html')).href);await collect()
 await p.goto(pathToFileURL(path.join(out,'blind.html')).href);await movie();await collect()
 for(const x of links)if(x.startsWith('file:')&&!fs.existsSync(fileURLToPath(x)))errors.push(x)
 const result={links:links.size,clips:movies.size,errors}
 console.log(result);fs.writeFileSync(path.join(out,'webtest.json'),JSON.stringify(result))
 if(errors.length||movies.size!==9)process.exitCode=1
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
