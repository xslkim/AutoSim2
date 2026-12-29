// Runs locally. Only a deliberate click on the Baidu link leaves this page.
const pair=el('compare'), model=el('model'), street=el('baidu'), pictures=streets.images;
let selected, current, models, scale=1, dx=0, dy=0, drag;
const labelFor=job=>data.districts.find(r=>r.job===job)?.place||job;
const compass=deg=>deg==null?'':Math.round(deg)%360+'°';
const pathFor=key=>'../../../'+pictures[key].path;
const names=Object.values(streets.scenes);
el('streetCount').textContent=names.length?
  Object.keys(pictures).length+' 张百度街景 · '+names.reduce((n,r)=>n+Object.keys(r.exact).length,0)+
  ' 组登记机位 · 其余按街段对照'+(streets.messages.length?'　部分资料未载入':''):
  '请在本机重新生成街景索引，或检查 baidu.local.js 是否可读。';
function suggested(){
 const view=model.value;
 if(current.exact[view])return current.exact[view];
 const topic=current.tips[view],heading=current.angles[view];
 function cost(k){
  const r=pictures[k];
  const angle=heading==null||r.heading==null?90:Math.abs((r.heading-heading+540)%360-180);
  const related=topic&&(k.startsWith(topic+'-')||k.startsWith((selected.code||'')+'-'+topic+'-'));
  return angle+(related?-400:0);
 }
 return current.options.reduce((a,b)=>cost(a)<=cost(b)?a:b);
}
function displayMatch(){
 const key=street.value,ref=pictures[key],exact=current.exact[model.value]===key;
 const neighbor=selected.job&&ref.job!==selected.job;
 const marker=el('match');
 marker.textContent=exact?'登记机位':neighbor?'邻段参考':selected.job?'同街段参考':'联合道路参考';
 marker.classList.toggle('approx',!exact);
 el('renderImg').src='../../'+models[model.value];
 el('streetImg').src=pathFor(key);
 el('modelMeta').textContent=[model.value,compass(current.angles[model.value]),selected.version||'BJ13 联合'].filter(Boolean).join('　·　');
 el('streetMeta').textContent=[ref.source,ref.date,compass(ref.heading),ref.title].filter(Boolean).join(' · ');
 const jump=el('realLink');
 jump.removeAttribute('href');
 const valid=ref.url&&ref.url.startsWith('https://map.baidu.com/@');
 jump.hidden=!valid;el('noLink').hidden=!!valid;
 if(valid) jump.href=ref.url;
 el('toModel').hidden=!ref.model||ref.job!==selected.job||exact;
 el('restorePair').disabled=key===suggested();
 el('pairHint').textContent=(exact?'按原图登记的视角复拍，视高和视场角为估算值。':
   (neighbor?'来自'+labelFor(ref.job)+'。':'')+'仅供核对空间特征，拍摄点和视角可能不同。')+
   '切换模型时自动推荐，单选街景可固定左图。百度地图可能显示不同年份的全景。';
 const thumbs=[...el('picks').children];
 for(const b of thumbs)b.setAttribute('aria-pressed',String(b.dataset.key===key));
 const thumb=thumbs.find(b=>b.dataset.key===key);
 if(thumb){
  const strip=el('picks');
  if(thumb.offsetLeft<strip.scrollLeft||thumb.offsetLeft+thumb.offsetWidth>strip.scrollLeft+strip.clientWidth)
   strip.scrollLeft=thumb.offsetLeft-(strip.clientWidth-thumb.offsetWidth)/2;
 }
 zoom(1);
}
function showModel(){
 street.value=suggested();
 displayMatch();
}
function openPair(r,initial){
 selected=r;current=scene(r);
 if(!current?.options.length)return;
 models={...r.shots,...r.show};
 el('pairPlace').textContent=[r.code,r.place].filter(Boolean).join('　');
 model.replaceChildren();street.replaceChildren();el('picks').replaceChildren();
 for(const k of Object.keys(models)){
  model.add(new Option((current.exact[k]?'登记 · ':'')+k,k));
 }
 for(const k of current.options){
  const ref=pictures[k];
  street.add(new Option([ref.batch,k,ref.date,compass(ref.heading)].filter(Boolean).join(' · '),k));
  const b=make('button',el('picks'));b.dataset.key=k;
  b.title=[labelFor(ref.job),ref.date,ref.title].join(' · ');
  const img=make('img',b);img.src=pathFor(k);img.alt='';
  make('span',b,k);
  b.onclick=()=>{street.value=k;displayMatch()};
 }
 const query=el('query').value.trim().toLowerCase();
 const requested=Object.keys(models).find(k=>k===initial)||Object.keys(models).find(k=>k.toLowerCase()===query);
 const requestedStreet=!initial&&current.options.find(k=>k.toLowerCase()===query);
 const first=Object.keys(current.exact)[0];
 model.value=requested||pictures[requestedStreet]?.model||
   (el('scope').value==='show'?Object.keys(r.show)[0]:first)||Object.keys(models)[0];
 if(!pair.open){pair.showModal();el('nextModel').focus({preventScroll:true})}
 if(requestedStreet){street.value=requestedStreet;displayMatch()}else showModel();
 pair.scrollTop=0;
}
function changeIndex(select,step){
 select.selectedIndex=(select.selectedIndex+step+select.options.length)%select.options.length;
 select.onchange();
}
function changeJob(step){
 const list=visible.filter(r=>scene(r)?.options.length);
 openPair(list[(list.indexOf(selected)+step+list.length)%list.length]);
}
el('openPair').onclick=()=>openPair(visible.find(r=>scene(r)?.options.length));
el('exitPair').onclick=()=>pair.close();
el('nextJob').onclick=()=>changeJob(1);
el('backJob').onclick=()=>changeJob(-1);
model.onchange=showModel;street.onchange=displayMatch;
el('nextModel').onclick=()=>changeIndex(model,1);
el('prevModel').onclick=()=>changeIndex(model,-1);
el('nextBaidu').onclick=()=>changeIndex(street,1);
el('prevBaidu').onclick=()=>changeIndex(street,-1);
el('restorePair').onclick=showModel;
el('toModel').onclick=()=>{model.value=pictures[street.value].model;showModel()};
pair.onkeydown=e=>{
 if(e.target.tagName==='SELECT')return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
  e.preventDefault();changeIndex(e.shiftKey?street:model,e.key==='ArrowLeft'?-1:1);
 }
};
const stages=[...document.querySelectorAll('.stage')];
const clamp=(n,limit)=>Math.max(-limit,Math.min(limit,n));
function zoom(to){
 scale=Math.max(1,Math.min(4,to));
 dx=clamp(dx,(scale-1)/2);dy=clamp(dy,(scale-1)/2);
 for(const stage of stages){
  stage.classList.toggle('zoomed',scale>1);
  stage.querySelector('img').style.transform='translate('+dx*100+'%,'+dy*100+'%) scale('+scale+')';
 }
 el('resetZoom').textContent=Math.round(scale*100)+'%';
 el('smaller').disabled=scale===1;el('larger').disabled=scale===4;
}
el('smaller').onclick=()=>zoom(scale-.5);
el('larger').onclick=()=>zoom(scale+.5);
el('resetZoom').onclick=()=>zoom(1);
for(const stage of stages){
 const image=stage.querySelector('img'),error=stage.querySelector('span');
 image.onerror=()=>{error.hidden=false;image.style.visibility='hidden'};
 image.onload=()=>{error.hidden=true;image.style.visibility='visible'};
 stage.ondblclick=()=>zoom(scale>1?1:2);
 stage.onwheel=e=>{
  if(e.ctrlKey||e.metaKey||!e.deltaY)return;
  e.preventDefault();
  const rect=stage.getBoundingClientRect(),old=scale;
  const factor=Math.max(1,Math.min(4,old-Math.sign(e.deltaY)*.25))/old;
  dx=dx*factor+((e.clientX-rect.left)/rect.width-.5)*(1-factor);
  dy=dy*factor+((e.clientY-rect.top)/rect.height-.5)*(1-factor);
  zoom(old*factor);
 };
 stage.onpointerdown=e=>{
  if(scale<=1||e.button!==0)return;
  stage.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,dx,dy};
 };
 stage.onpointermove=e=>{
  if(!drag||!stage.hasPointerCapture(e.pointerId))return;
  dx=drag.dx+(e.clientX-drag.x)/stage.clientWidth;
  dy=drag.dy+(e.clientY-drag.y)/stage.clientHeight;
  zoom(scale);
 };
 stage.onlostpointercapture=()=>{drag=null};
}
