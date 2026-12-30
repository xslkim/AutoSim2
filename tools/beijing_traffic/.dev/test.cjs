const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'),fs=require("fs"),{pathToFileURL}=require('url'),path=require('path');
(async()=>{
 const br=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader','--allow-file-access-from-files=false']});
 try{
 const p=await br.newPage({viewport:{width:1330,height:885}});
 p.on('pageerror',e=>console.log('err',e.message));p.on('console',m=>{if(!/ERR_FILE_NOT_FOUND|GPU stall/.test(m.text()))console.log(m.text().slice(0,170))});
 const base=pathToFileURL(path.resolve('index.html')).href;
 fs.mkdirSync('thumbs',{recursive:true});fs.mkdirSync('qa',{recursive:true});await p.goto(base);
 const items=JSON.parse(fs.readFileSync('library.json'));let total=0;
 const ready=async(i,n)=>{await p.waitForFunction(([id,l])=>document.getElementById('stage').dataset.ready===id+'-'+l,[i,n],{timeout:15000});await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok()))))};
 await ready('jing-taxi',0);await p.screenshot({path:'qa/first.jpg',quality:94});
 if(process.argv.includes('thumbs')){
 await p.addStyleTag({content:'.corner,#hint,#views{display:none!important}#stage{width:400px;height:278px}'});
 for(const i of items){
 await p.evaluate(id=>location.hash=id,i.id);await ready(i.id,0);await p.locator('#c').screenshot({path:'thumbs/'+i.id+'.jpg',quality:90});console.log('thumb',i.id);
 }
 }
 if(process.argv.includes('all')){
 await p.addStyleTag({content:'#stage{width:500px;height:340px}'});await p.locator('#toggle').click();
 for(let l=0;l<3;l++){
 await p.locator('#lod').selectOption(''+l);for(const i of items){await p.evaluate(id=>location.hash=id,i.id);await ready(i.id,l);total++;if(i.kind==='walk')await p.locator('#mode').selectOption('wave');console.log('3D',i.id,l,total)}
 }
 await p.goto(pathToFileURL(path.resolve('sourcing.html')).href);
 await p.setInputFiles('#local',path.resolve('portable/family-sedan/lod1.glb'));await p.waitForFunction(()=>document.getElementById('localresult').textContent.includes('lod1.glb'));console.log(await p.locator('#localresult').innerText());
 }
 }finally{await br.close()}
})().catch(e=>{console.error(e);process.exit(1)})
