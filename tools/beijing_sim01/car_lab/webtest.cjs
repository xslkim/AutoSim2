const path=require('path'),fs=require('fs'),{pathToFileURL,fileURLToPath}=require('url');
const {chromium}=require(process.env.PLAYWRIGHT_ROOT || path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
const out=path.resolve(__dirname,'../../../outputs/beijing_sim/01/lab/car-review');
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try{
 const p=await b.newPage({viewport:{width:1360,height:1040}});
 const errors=[];p.on('pageerror',e=>errors.push(String(e)))
 await p.goto(pathToFileURL(path.join(out,'index.html')).href)
 for(const width of [1360,390]){
  await p.setViewportSize({width,height:1040})
  for(let j=0;j<6;j++){
   await p.locator('button').nth(j).click()
   const links=await p.evaluate(async()=>{
    await Promise.all([...document.images].map(img=>img.decode()))
    if([...document.images].some(i=>i.naturalWidth!==620))throw Error('crop')
    if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow')
    return [...document.links].map(v=>v.href)
   })
   for(const l of links)if(!fs.existsSync(fileURLToPath(l)))errors.push(l)
   if(j===0&&width===1360)await p.screenshot({path:path.join(out,'layout.png')})
  }
 }
 for(const video of await p.locator('video').all()){
  let result=await video.evaluate(async v=>{v.muted=true;await v.play();await new Promise(r=>v.requestVideoFrameCallback(r));v.pause();return[v.videoWidth,v.videoHeight,v.duration]})
  console.log(result)
  if(String(result)!=='1920,1080,5')errors.push(String(result))
 }
 if(errors.length)throw Error(errors)
 console.log('6 views / 2 widths / 2 clips passed')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
