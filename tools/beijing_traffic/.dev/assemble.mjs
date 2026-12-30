import fs from 'node:fs';
import {PNG} from 'pngjs';
import {NodeIO,Accessor} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {mergeDocuments,unpartition,prune} from '@gltf-transform/functions';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
for(const [name,base,person] of [['jing-taxi','family-sedan','driver'],['courier','delivery-scooter','delivery'],['commuter','city-bicycle','pedal']])for(const l of [0,1,2]){
 const doc=await io.read(person==='driver'?'.dev/cab'+l+'.glb':'portable/'+base+'/lod'+l+'.glb');
 const root=doc.getRoot(),sc=root.listScenes()[0];
 for(const n of root.listNodes()){
  if(n.getName()==='kickstand')n.dispose();
  if(name==='commuter'&&n.getName()==='body'&&n.getMesh()){
   const m=n.getWorldMatrix();
   for(const p of n.getMesh().listPrimitives()){
    const pos=p.getAttribute('POSITION'),v=[];
    for(let k=0;k<pos.getCount();k++){
     pos.getElement(k,v);
     const z=v[2]*m[10]+m[14],h=v[1]*m[5]+m[13];
     if(z<-.04&&z>-.47&&h>.672){v[1]-=.155*Math.min(1,(h-.672)/.215)/m[5];pos.setElement(k,v)}
    }
   }
  }
 }
 const actor=await io.read('.dev/'+person+l+'.glb');
 if(person==='delivery'){
  const tx=actor.getRoot().listMaterials()[0].getBaseColorTexture();
  const im=PNG.sync.read(Buffer.from(tx.getImage())),p=im.data;
  for(let k=0;k<p.length;k+=4){
   const [r,g,b]=[p[k],p[k+1],p[k+2]];
   if(b>g*1.25 && b>r*1.36 && b>39){
    p[k]=Math.min(255,b*1.36);p[k+1]=Math.min(209,b*.94);p[k+2]=Math.min(76,r*.68);
   }
  }
  tx.setImage(PNG.sync.write(im));
 }
 mergeDocuments(doc,actor);
 const bsc=root.listScenes()[1];
 for(const child of bsc.listChildren())sc.addChild(child);
 bsc.dispose();
 for(const clip of root.listAnimations())clip.setName('pedal');
 await doc.transform(prune(),unpartition());
 const namefile=name+'/lod'+l+'.glb';
 for(const d of ['portable','web'])fs.mkdirSync(d+'/'+name,{recursive:true});
 const bin=await io.writeBinary(doc);
 fs.writeFileSync('portable/'+namefile,bin);
 fs.writeFileSync('web/'+namefile+'.js','receive("'+namefile+'","'+Buffer.from(bin).toString('base64')+'");');
 console.log(namefile,bin.length,root.listAnimations().length)
}
