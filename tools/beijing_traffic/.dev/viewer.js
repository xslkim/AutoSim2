import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const $=id=>document.getElementById(id),V=T.Vector3,items=window.library||[];
let camera,scene,renderer,orbit,ground,key,shade,grid,model,mixer,mode,clock=new T.Clock(),wheels=[],cranks=[],elapsed=0,playing=true,level=0,item,focusId,req=0,dist=0,filter='全部',clip=[],hasLocal=!items.length;
const safeManager=new T.LoadingManager();safeManager.setURLModifier(url=>{if(!url.startsWith('blob:')&&!url.startsWith('data:'))throw Error('不载入外部文件');return url});const loader=new GLTFLoader(safeManager),pending=new Map();
window.receive=(file,b64)=>{let fn=pending.get(file);if(!fn)return;pending.delete(file);try{const bytes=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));loader.parse(bytes.buffer,'',fn.ok,fn.bad)}catch(e){fn.bad(e)}};
const fromDisk=file=>new Promise((ok,bad)=>{if(pending.has(file))pending.get(file).bad(Error('请求已被替换'));const s=document.createElement('script');pending.set(file,{ok,bad});s.onload=()=>s.remove();s.onerror=()=>{s.remove();bad(Error('未找到 '+file))};s.src='web/'+file+'.js';document.body.appendChild(s)});
function init(){
 scene=new T.Scene();scene.background=new T.Color(0xdce6e7);scene.fog=new T.FogExp2(0xdce6e7,.024);
 camera=new T.PerspectiveCamera(32,1,.02,200);
 renderer=new T.WebGLRenderer({canvas:$('c'),antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 renderer.setPixelRatio(Math.min(1.6,window.devicePixelRatio));renderer.setSize(600,450,false);
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 const pm=new T.PMREMGenerator(renderer),env=new RoomEnvironment();scene.environment=pm.fromScene(env,.04).texture;scene.environmentIntensity=.84;env.dispose();pm.dispose();
 orbit=new OrbitControls(camera,$('c'));orbit.enableDamping=true;orbit.dampingFactor=.13;orbit.minDistance=.3;orbit.maxDistance=40;orbit.maxPolarAngle=Math.PI*.496;orbit.autoRotateSpeed=1.8;
 key=new T.DirectionalLight(0xfff7e7,2.05);key.position.set(5,9,4);key.castShadow=true;key.shadow.mapSize.set(1536,1536);key.shadow.normalBias=.009;key.shadow.bias=-.00018;scene.add(key);
 const rim=new T.DirectionalLight(0xc7e5ff,1.1);rim.position.set(-4,3,-5);scene.add(rim);
 ground=new T.Mesh(new T.PlaneGeometry(500,500),new T.MeshStandardMaterial({color:0xaebdbc,roughness:.91,metalness:.01}));ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;scene.add(ground);
 grid=new T.GridHelper(100,100,0x56757b,0x56757b);grid.material.transparent=true;grid.material.opacity=.16;grid.material.depthWrite=false;grid.position.y=.001;scene.add(grid);
 const mask=document.createElement('canvas');mask.width=mask.height=128;const ctx=mask.getContext('2d'),g=ctx.createRadialGradient(64,64,1,64,64,64);g.addColorStop(0,'#000b');g.addColorStop(.54,'#0008');g.addColorStop(1,'#0000');ctx.fillStyle=g;ctx.fillRect(0,0,128,128);
 shade=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(mask),transparent:true,depthWrite:false}));shade.rotation.x=-Math.PI/2;shade.position.y=.003;scene.add(shade);shade.visible=false;
 const resize=()=>{const el=$('stage'),w=el.clientWidth,h=el.clientHeight;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false);if(item)view('home')};new ResizeObserver(resize).observe($('stage'));resize();
 for(const btn of document.querySelectorAll('#views button'))btn.onclick=()=>view(btn.value);
 $('toggle').onclick=()=>{playing=!playing;$('toggle').textContent=playing?'暂停':'播放'};
 $('rotate').onclick=()=>{$('rotate').classList.toggle('on',orbit.autoRotate=!orbit.autoRotate)};
 $('mode').onchange=animateMode;
 frame();
}
function resetScene(){
 if(!model)return;
 mixer?.stopAllAction();scene.remove(model);model.traverse(o=>{if(!o.isMesh)return;o.geometry.dispose();for(const m of [o.material].flat()){for(const t of Object.values(m))if(t?.isTexture){t.dispose();t.source.data?.close?.()}m.dispose()}});model=null;mixer=null;
}
function view(key){
 if(!item)return;
 const [l,w,h]=item.dim,person=item.kind==='walk',v={front:[0,.18,1],side:[1,.20,0],back:[0,.19,-1],home:person?[.57,.18,1]:[1,.43,.84]}[key];
 const az=new V(...v).normalize(),span=Math.abs(az.z)*w+Math.abs(az.x)*l,depth=Math.abs(az.x)*w+Math.abs(az.z)*l;
 const d=Math.max((span/.81)/camera.aspect,h*1.27+depth*az.y*.72)*.5/Math.tan(camera.fov*Math.PI/360)+depth*.32;
 orbit.target.set(0,h*.47,0);camera.position.copy(orbit.target).addScaledVector(az,d);orbit.maxDistance=Math.max(20,d*3);orbit.update();
}
function animateMode(){
 mode=$('mode').value;elapsed=0;dist=0;
 if(mixer){mixer.stopAllAction();const action=clip.find(a=>a.name===mode);if(action)mixer.clipAction(action).reset().play();mixer.update(0)}
}
function fit(g){
 resetScene();model=g.scene;scene.add(model);model.updateMatrixWorld(true);
 wheels=[];cranks=[];clip=g.animations;
 model.traverse(o=>{
  if(o.isMesh){o.castShadow=true;o.receiveShadow=true;for(const m of [o.material].flat()){if(m.transmission>.25){m.transmission=0;m.transparent=true;m.opacity=.52;m.metalness=.3;m.roughness=.16;m.depthWrite=false;m.side=T.FrontSide;m.color.setHex(0x243c48)}}}
  if(/^wheel_[FR][LR]?$/.test(o.name)||/^(cranks|pedal_[LR])$/.test(o.name)){
   const r=o.getWorldPosition(new V()).y,axis=new V(1,0,0).applyQuaternion(o.getWorldQuaternion(new T.Quaternion())).x;
   if(o.name.startsWith('wheel_')&&r>.05)wheels.push([o,o.quaternion.clone(),r,Math.sign(axis)]);
   else if(!o.name.startsWith('wheel_'))cranks.push([o,o.quaternion.clone(),o.name==='cranks'?1:-1]);
  }
 });
 const [l,w,h]=item.dim,s=Math.max(1.6,l*.69,w*.75);shade.visible=true;shade.scale.set(w*1.58, l*1.45,1);if(item.kind==='walk')shade.scale.set(.86,.98,1);
 key.position.set(s*1.3,s*2.5,s*1.8);Object.assign(key.shadow.camera,{top:s,bottom:-s,left:-s,right:s,near:.1,far:10*s});key.shadow.camera.updateProjectionMatrix();
 const opts=clip.length?clip.map(a=>[a.name,({pedal:'骑行',walk:'步行',idle:'站立',wave:'挥手',look_around:'环顾'})[a.name]||a.name]):wheels.length?[['wheel','轮组 · '+item.speed+' m/s'],['stop','静止']]:[['stop','静止']];
 if(clip.length)mixer=new T.AnimationMixer(model);
 $('mode').replaceChildren(...opts.map(([k,v])=>new Option(v,k)));$('mode').value=opts.some(p=>p[0]==='walk')?'walk':opts[0][0];
 animateMode();view('home');
}
function frame(){
 requestAnimationFrame(frame);const dt=Math.min(.09,clock.getDelta())*Number($('speed').value)*(playing?1:0);
 if(model&&item){
  elapsed+=dt;
  if(mixer)mixer.update(dt*(mode==='walk'?item.speed/1.26:mode==='pedal'?item.speed*clip[0].duration/(.351*4*Math.PI):1));
  const advancing=mode==='wheel'||mode==='walk'||mode==='pedal';dist=advancing?elapsed*item.speed:0;
  grid.position.z=dist%1;
  for(const [o,q,r,sign]of wheels){o.quaternion.copy(q);o.rotateX(sign*dist/r)}
  for(const [o,q,sign]of cranks){o.quaternion.copy(q);o.rotateX(sign*dist/(.351*2))}
  if(item.kind==='walk'&&!hasLocal&&dt){const b=new T.Box3().setFromObject(model,true);model.position.y+=.002-b.min.y}
 }
 orbit.update();renderer.render(scene,camera);
}
function list(){
 const f=$('query').value.trim().toLowerCase();const sub=items.filter(i=>(filter==='全部'||filter===i.cat)&&[i.name,i.id,i.kind,i.info,i.status,i.cat].join(' ').toLowerCase().includes(f));
 $('list').replaceChildren(...sub.map(i=>{
  const b=document.createElement('button');b.dataset.id=i.id;b.classList.toggle('chosen',focusId===i.id);b.innerHTML='<img alt="" src="thumbs/'+i.id+'.jpg"><span><b>'+i.name+'</b><small>'+i.status+' · '+i.kind+'</small></span>';b.onclick=()=>{location.hash=i.id};return b
 }));
 if(!sub.length)$('list').textContent='没有找到匹配的模型';
}
async function show(){
 const r=++req;const next=items.find(i=>i.id===location.hash.slice(1))||items[0];focusId=next.id;
 const q=next.lods[level];list();$('load').textContent='加载模型中…';$('stage').dataset.ready='';
 try{
  const g=await fromDisk(next.id+'/lod'+level+'.glb');if(r!==req)return;
  item=next;fit(g);
  for(const [id,value]of Object.entries({name:item.name,tag:item.status,id:item.id+'  /  LOD '+level,dimension:item.kind==='walk'?'步行外廓 · 长 × 宽 × 高':'车身含镜 · 长 × 宽 × 高',size:item.dim.map(n=>n.toFixed(2)).join(' × ')+' m',tri:q.tris.toLocaleString('en-US')+' / '+(q.bytes/1048576).toFixed(1)+' MB',parts:item.id==='commuter'?'前后轮 · 曲柄 · 骑手':q.bones?q.bones+' 骨骼 · '+clip.length+' 动作':wheels.length+' 组车轮 · '+q.wheels[0][1].toFixed(3)+' m 半径',info:item.info}))$(id).textContent=value;
  $('tag').classList.toggle('warn',item.status!=='轨迹候选');$('ueglb').href=q.file.replace('portable/','ue-ready/');$('ueglb').download=item.id+'-ue-lod'+level+'.glb';$('origin').href=item.url;$('download').href=q.file;$('download').download=item.id+'-lod'+level+'.glb';
  $('load').textContent='';$('stage').dataset.ready=item.id+'-'+level;
 }catch(e){$('load').textContent='加载失败 · '+e.message;console.error(e)}
}
function library(){
 $('count').textContent=items.length+' 款资产  /  '+items.length*3+' 个 GLB';
 for(const t of ['全部','乘用车','公共交通','两轮车','行人']){
  const b=document.createElement('button');b.textContent=t;b.classList.toggle('on',filter===t);b.onclick=()=>{filter=t;for(const x of $('tabs').children)x.classList.toggle('on',x===b);list();$('list').scrollTop=0};$('tabs').appendChild(b)
 }
 $('lod').onchange=()=>{level=+$('lod').value;show()};$('query').oninput=list;window.addEventListener('hashchange',show);show();
}
async function local(file){
 if(!file)return;
 try{
 const data=await file.arrayBuffer(),v=new DataView(data);if(v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2)throw Error('请选择 GLB 2.0 文件');
 const json=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,v.getUint32(12,true))));
 if([...(json.buffers||[]),...(json.images||[])].some(t=>t.uri))throw Error('仅接受内嵌纹理、无外部链接的 GLB');
 const g=await loader.parseAsync(data,'');const b=new T.Box3().setFromObject(g.scene,true),sz=b.getSize(new V()),c=b.getCenter(new V());
 if(!sz.length()||sz.length()>100)throw Error('模型为空或尺度异常，请检查单位是否为米');
 g.scene.position.sub(new V(c.x,b.min.y,c.z));
 item={dim:[sz.z,sz.x,sz.y],kind:g.animations.length?'walk':'local',speed:1.26};fit(g);
 $('load').textContent='';$('localresult').textContent=[file.name,'长宽高 '+item.dim.map(x=>x.toFixed(3)).join(' × ')+' m','标准轮组 '+wheels.length,'动作 '+clip.length,'蒙皮 '+(json.skins?.length||0)].join('   /   ');
 }catch(e){$('load').textContent='无法载入 · '+e.message}
}
try{init();if(!hasLocal)library();else $('local').onchange=e=>local(e.target.files[0])}catch(e){$('load').textContent='请在启用 WebGL 2 的 Edge 或 Chrome 中打开。'+e.message}

