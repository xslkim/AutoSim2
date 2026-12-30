const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{
 const br=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
  const p=await br.newPage({viewport:{width:1440,height:940}});
  const errors=[];
  p.on('pageerror',e=>errors.push(e.message));p.on('requestfailed',r=>{if(!r.url().endsWith('.mp4'))errors.push(r.url())});
  for(const page of ['index','test','sourcing']){
   await p.goto(pathToFileURL(path.resolve(page+'.html')).href);
   if(page==='index'){
    await p.waitForFunction(()=>document.querySelector('#stage').dataset.ready==='jing-taxi-0');
    console.log('UE',await p.locator('#ueglb').getAttribute('href'));
    await p.waitForTimeout(500);
    await p.screenshot({path:'qa/library.jpg',quality:94,fullPage:true});
    await p.locator('#tabs button').nth(3).click();await p.locator('[data-id="commuter"]').click();await p.waitForFunction(()=>document.querySelector('#stage').dataset.ready==='commuter-0');
   }
   if(page==='test'){
    await p.waitForFunction(()=>document.getElementById('film').currentTime>.03);
    await p.locator('#jumps button').nth(2).click();await p.waitForTimeout(200);console.log('Video',await p.locator('#film').evaluate(v=>[v.currentTime,v.duration,v.videoWidth]));
    for(const b of await p.locator('#sites button').all()){await b.click();console.log(await p.locator('#stats').innerText())}
    await p.locator('#sites button').first().click()
   }
   if(page==='sourcing'){
    await p.locator('#prompts button').nth(3).click();
    await p.setInputFiles('#local',path.resolve('portable/commuter/lod1.glb'));await p.waitForFunction(()=>document.querySelector('#localresult').textContent.includes('lod1.glb'));console.log('Local',await p.locator('#localresult').innerText());
   }
   await p.screenshot({path:'qa/'+page+'.jpg',quality:90,fullPage:true});
   await p.setViewportSize({width:390,height:820});await p.waitForTimeout(350);
   console.log(page,'mobile',await p.evaluate(()=>[document.body.scrollWidth,innerWidth]));
   await p.screenshot({path:'qa/'+page+'-mobile.jpg',fullPage:true});
   await p.setViewportSize({width:1440,height:940});
  }
  console.log('Errors',errors);if(errors.length)process.exitCode=1
 }finally{await br.close()}
})().catch(e=>{console.error(e);process.exit(1)})
