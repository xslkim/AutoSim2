import fs from 'node:fs';
import {NodeIO,Accessor} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
for(const l of [0,1,2]){
 const doc=await io.read('portable/family-sedan/lod'+l+'.glb');
 const root=doc.getRoot(),buf=root.listBuffers()[0],scene=root.listScenes()[0];
 const texture=s=>doc.createTexture(s).setImage(fs.readFileSync('.dev/'+s+'.png')).setMimeType('image/png');
 const attr=(name,data,type)=>doc.createAccessor(name).setBuffer(buf).setType(type).setArray(new Float32Array(data));
 const paint=doc.createMaterial('Jing · petrol blue & amber').setBaseColorTexture(texture('livery')).setDoubleSided(true).setMetallicFactor(.37).setRoughnessFactor(.28);
 for(const n of root.listNodes()){
  if(!n.getMesh())continue;
  const M=n.getWorldMatrix();
  for(const p of n.getMesh().listPrimitives()){
   if(!['paint_body','paint'].includes(p.getMaterial()?.getName()))continue;
   const pos=p.getAttribute('POSITION'),uv=[],v=[];
   for(let i=0;i<pos.getCount();i++){
    const [x,y,z]=pos.getElement(i,v);
    const [X,Y,Z]=[0,1,2].map(k=>M[k]*x+M[k+4]*y+M[k+8]*z+M[k+12]);
    const side=/^door_F[LR]_body/.test(n.getName());
    uv.push(side?.5-Math.sign(X)*(Z-.26)/4.0:.055,1-Y/2);
   }
   p.setMaterial(paint).setAttribute('TEXCOORD_0',attr('local paint',uv,'VEC2'));
  }
 }
 const trim=doc.createMaterial('Roof gasket').setBaseColorFactor([.014,.021,.025,1]).setMetallicFactor(.1).setRoughnessFactor(.54).setDoubleSided(true);
 const ivory=doc.createMaterial('Roof lamp').setBaseColorFactor([.93,.96,.9,1]).setMetallicFactor(0).setRoughnessFactor(.4).setDoubleSided(true);
 const sign=doc.createMaterial('Roof label').setBaseColorTexture(texture('sign')).setRoughnessFactor(.39).setMetallicFactor(0).setDoubleSided(true);
 const mesh=doc.createMesh('taxi lamp');
 function layer(hi,lo,w,u,d,t,material,label){
  const ring=(w,d,y)=>[[-w,y,d],[w,y,d],[w,y,-d],[-w,y,-d]];
  const a=ring(w,d,lo),b=ring(u,t,hi);
  function quad(v,m,uv){
   const p=doc.createPrimitive().setMaterial(m).setAttribute('POSITION',attr('lamp',v.flat(),'VEC3')).setIndices(doc.createAccessor().setType('SCALAR').setBuffer(buf).setArray(new Uint16Array([0,1,2,0,2,3])));
   if(uv)p.setAttribute('TEXCOORD_0',attr('lamp artwork',[0,1,1,1,1,0,0,0],'VEC2'));
   mesh.addPrimitive(p);
  }
  quad(b,material);quad([...a].reverse(),material);
  for(let i=0;i<4;i++){
    const j=(i+1)%4;let show=label&&i%2===0;
    quad([a[i],a[j],b[j],b[i]],show?sign:material,show);
  }
 }
 layer(1.465,1.41,.253,.245,.105,.10,trim,false);
 layer(1.579,1.465,.236,.205,.096,.063,ivory,true);
 layer(1.589,1.579,.205,.194,.063,.057,ivory,false);
 const lamp=doc.createNode('roof_lamp').setTranslation([0,0,-.19]).setMesh(mesh);
 scene.listChildren()[0].addChild(lamp);
 const tags=doc.createMaterial('fictional plates').setBaseColorTexture(texture('plate')).setMetallicFactor(.1).setRoughnessFactor(.52).setDoubleSided(true);
 for(const sign of [1,-1]){
  const y=sign>0?.46:.625,z=sign>0?2.414:-2.440;
  const geom=doc.createMesh('fleet id');
  geom.addPrimitive(doc.createPrimitive().setMaterial(tags).setAttribute('POSITION',attr('plate',[-.26*sign,y-.061,z,.26*sign,y-.061,z,.26*sign,y+.061,z,-.26*sign,y+.061,z],'VEC3')).setAttribute('TEXCOORD_0',attr('plate ink',[0,1,1,1,1,0,0,0],'VEC2')).setIndices(doc.createAccessor().setType('SCALAR').setBuffer(buf).setArray(new Uint16Array([0,1,2,0,2,3]))));
  scene.listChildren()[0].addChild(doc.createNode('plate_'+sign).setMesh(geom));
 }
 fs.mkdirSync('portable/jing-taxi',{recursive:true});fs.mkdirSync('web/jing-taxi',{recursive:true});
 const b=await io.writeBinary(doc),file='jing-taxi/lod'+l+'.glb';fs.writeFileSync('.dev/cab'+l+'.glb',b);
 fs.writeFileSync('portable/'+file,b);fs.writeFileSync('web/'+file+'.js','receive("'+file+'","'+Buffer.from(b).toString('base64')+'");');
 console.log(file,b.length);
}
