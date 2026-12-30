import fs from 'node:fs';
import {createRequire} from 'node:module';
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {dequantize} from '@gltf-transform/functions';
import {MeshoptDecoder} from 'meshoptimizer';
import {PNG} from 'pngjs';
import {createHash} from 'node:crypto';
const require=createRequire(import.meta.url);
const src='./.dev/node_modules/three/examples/jsm/libs/basis/';
fs.copyFileSync(src+'basis_transcoder.js','.dev/decoder.cjs');
const mod=await require('./decoder.cjs')({wasmBinary:fs.readFileSync(src+'basis_transcoder.wasm')});
mod.initializeBasis();
await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const items=JSON.parse(fs.readFileSync('catalogue.json')),cache=new Map();
for (const [id,item] of Object.entries(items))for (const f of item.files) {
 const file=id+'/lod'+f.lod+'.glb', raw=fs.readFileSync('assets/'+file);
 if(createHash('sha256').update(raw).digest('hex')!==f.sha256) throw Error(file);
 const path='portable/'+file;
 if(!fs.existsSync(path)||process.argv.includes('--force')){
  const doc=await io.readBinary(raw);
  for(const t of doc.getRoot().listTextures()){
    if(t.getMimeType()!=='image/ktx2')continue;
    const key=createHash('sha256').update(t.getImage()).digest('hex');
    if(!cache.has(key)){
      const k=new mod.KTX2File(t.getImage());
      if(!k.isValid()||!k.startTranscoding())throw Error('KTX2');
      const width=k.getWidth(),height=k.getHeight(),data=Buffer.alloc(k.getImageTranscodedSizeInBytes(0,0,0,13));
      if(!k.transcodeImage(data,0,0,0,13,0,-1,-1))throw Error('Basis');
      k.close(); k.delete();
      cache.set(key,PNG.sync.write({width,height,data},{deflateLevel:4}));
    }
    t.setImage(cache.get(key)).setMimeType('image/png').setURI('');
  }
  await doc.transform(dequantize());
  for(const e of doc.getRoot().listExtensionsUsed())if(['EXT_meshopt_compression','KHR_texture_basisu','KHR_mesh_quantization'].includes(e.extensionName))e.dispose();
  fs.mkdirSync('portable/'+id,{recursive:true});
  await io.write(path,doc);
 }
 fs.mkdirSync('web/'+id,{recursive:true});
 const bin=fs.readFileSync(path);
 fs.writeFileSync('web/'+file+'.js','receive("'+file+'","'+bin.toString('base64')+'");');
 console.log(file,bin.length);
}
fs.mkdirSync('licenses',{recursive:true});
fs.copyFileSync('.dev/node_modules/three/LICENSE','licenses/three-MIT.txt');

