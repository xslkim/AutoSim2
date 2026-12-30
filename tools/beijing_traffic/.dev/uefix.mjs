// UE computes MikkTSpace even on uniform metal, rubber and glass with no UV set.
// Give only such primitives an independent local parametrization per triangle.
// Keep textured vertices and animation nodes unchanged.
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {prune,unpartition} from '@gltf-transform/functions';
import fs from 'node:fs';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
for(const record of JSON.parse(fs.readFileSync('library.json')))for(const level of record.lods){
 const doc=await io.read(level.file),root=doc.getRoot(),buf=root.listBuffers()[0];
 let n=0;
 for(const mesh of root.listMeshes())for(const p of mesh.listPrimitives()){
  const paint=record.id==='jing-taxi'&&p.getMaterial()?.getName()==='Jing · petrol blue & amber'&&!/^door_F[RL]_body/.test(mesh.getName());
  if(p.getAttribute('TEXCOORD_0')&&!paint)continue;
  if(!paint&&p.getMaterial()?.getBaseColorTexture()||p.getMaterial()?.getNormalTexture()||p.getMaterial()?.getMetallicRoughnessTexture()){if(record.id!=='family-minivan'||mesh.getName()!=='cabin_lining')throw Error('missing mapped UV');console.log('Unchanged missing headliner UV',record.id);continue;}
  const ix=p.getIndices().getArray(),count=ix.length;
  for(const key of p.listSemantics()){
   const a=p.getAttribute(key),src=a.getArray(),s=a.getElementSize(),dst=new src.constructor(count*s);
   for(let i=0;i<count;i++)for(let j=0;j<s;j++)dst[i*s+j]=src[ix[i]*s+j];
   p.setAttribute(key,a.clone().setArray(dst));
  }
  const ids=count<65535?new Uint16Array(count):new Uint32Array(count);
  const uv=new Float32Array(count*2);
  for(let i=0;i<count;i++){ids[i]=i;uv[2*i]=i%3===1?1:0;uv[2*i+1]=i%3===2?1:0}
  if(paint){
   // The plain horizontal stripes on the non-door panels include a large solid-colour gutter.
   // Keep physical heights in V and unfold the width into this gutter.
   const old=p.getAttribute('TEXCOORD_0').getArray();
   for(let i=0;i<count;i+=3){
    const ii=[i,i+1,i+2].sort((a,b)=>old[a*2+1]-old[b*2+1]);
    for(const k of ii){uv[k*2]=.04;uv[k*2+1]=old[k*2+1]}
    uv[2*ii[1]]=.14;
    if(uv[ii[2]*2+1]-uv[ii[0]*2+1]<.0001)uv[ii[2]*2+1]+=.00014;
   }
  }
  // Cell-based UV seams already isolate each corner. Where the simplified
  // glass edge has a grazing normal, orient that corner toward its actual face.
  if(record.id==='jing-taxi' && ['door_FR_glass_side_R','boot_body'].includes(mesh.getName()) && p.getAttribute('NORMAL')){
   const ns=p.getAttribute('NORMAL'),ps=p.getAttribute('POSITION');
   for(let i=0;i<count;i+=3){
    const a=ps.getElement(i,[]),b=ps.getElement(i+1,[]).map((v,k)=>v-a[k]),c=ps.getElement(i+2,[]).map((v,k)=>v-a[k]);
    const cross=b.map((_,k)=>b[(k+1)%3]*c[(k+2)%3]-b[(k+2)%3]*c[(k+1)%3]);
    const len=Math.hypot(...cross);if(len<1e-12)continue;
    const face=cross.map(x=>x/len);
    for(let k=i;k<i+3;k++){
      const n=ns.getElement(k,[]),dp=n.reduce((s,x,k)=>s+x*face[k],0);
      if(Math.abs(dp)<.25)ns.setElement(k,face);
    }
    if(paint && Math.max(uv[2*i+1],uv[2*i+3],uv[2*i+5])-Math.min(uv[2*i+1],uv[2*i+3],uv[2*i+5])<.0005){
      uv[2*i]=.04;uv[2*i+2]=.12;uv[2*i+4]=.04;
      uv[2*i+3]=uv[2*i+1];uv[2*i+5]=uv[2*i+1]+.0007;
    }
   }
  }
  p.setIndices(doc.createAccessor().setType('SCALAR').setBuffer(buf).setArray(ids));
  p.setAttribute('TEXCOORD_0',doc.createAccessor().setType('VEC2').setBuffer(buf).setArray(uv));
  n+=count/3;
 }
 await doc.transform(prune({keepAttributes:true}),unpartition());
 fs.mkdirSync('ue-ready/'+record.id,{recursive:true});
 const out=level.file.replace('portable/','ue-ready/');
 if(!n)fs.copyFileSync(level.file,out);else await io.write(out,doc);
 console.log(out,n);
}
