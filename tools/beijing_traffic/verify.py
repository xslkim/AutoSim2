"""Recheck project source hashes, files, sampled records, video and both mesh variants."""
from pathlib import Path
import json,hashlib,struct,math,itertools,re,subprocess,zipfile,sys,concurrent.futures
from library import D,ROOT,cfg,read,dump
import adapter
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def geometry(p):
 with p.open('rb') as f:
  magic,version,length,n,section=struct.unpack('<4s4I',f.read(20));g=json.loads(f.read(n))
 assert magic==b'glTF'and version==2 and length==p.stat().st_size
 count=sum(g['accessors'][prim['indices']]['count']//3 for m in g['meshes']for prim in m['primitives'])
 return [count,len(g['nodes']),len(g.get('animations',[])),len(g.get('skins',[]))]
def ue_stats(p):
 s=p.read_text('utf8',errors='ignore')
 return {k:re.findall(r'Display: (\S+) has (?:some )?'+k,s)for k in ['degenerate tangent bases','nearly zero bi-normals','nearly zero tangents']}
a=read(D.parent/'verified.json')['sha256']
def check(it):
 k,v=it;path=(D.parent/k).resolve()
 if not path.exists()or digest(path)!=v:return k
with concurrent.futures.ThreadPoolExecutor(5)as pool:bad=[k for k in pool.map(check,a.items())if k]
q={'prior':{'hash_count':len(a),'changed_or_unavailable':bad}}
print('baseline',len(a),len(bad),bad[:3])
raw=0;variants={}
for item in read(D/'catalogue.json').values():
 for f in item['files']:
  p=D/'assets'/item['slug']/('lod%d.glb'%f['lod'])
  assert digest(p)==f['sha256'] and item['license']=='CC0-1.0'
  raw+=1
for row in read(D/'library.json'):
 for f in row['lods']:
  a=D/f['file'];u=D/f['file'].replace('portable/','ue-ready/')
  assert digest(a)==f['sha256'] and geometry(a)==geometry(u) and geometry(a)[0]==f['tris']
  variants[u.relative_to(D).as_posix()]=digest(u)
 assert (D/'thumbs'/(row['id']+'.jpg')).stat().st_size>1000
dump(D/'ue-hashes.json',variants)
q.update(source_cc0_files=raw,portable_glbs=len(variants),ue_variants=len(variants))
q['checks']={}
for code in adapter.JOBS:
 d=read(D/'tracks'/(code+'.json'));rows=d['tracks'];r=read(D/'tracks'/(code+'-baked.json'))
 assert digest(ROOT/d['source'])==d['source_sha256']
 assert len(rows)==len(r) and not d['continuous_xy_overlaps']
 for x,y in zip(rows,r):
  assert x['id']==y['name'] and math.isclose(math.dist(y['start'][:2],y['end'][:2]),1.5*x['speed_mps'],abs_tol=.0001)
  x['size']=cfg['ENVELOPE'][x['kind']]
 assert not any(adapter.interval(a,b)for a,b in itertools.combinations(rows,2))
 q['checks'][code]=dict(rows=len(r),pairs=len(r)*(len(r)-1)//2,original_envelope_xy_collision_count=0,blend_sha=digest(D/'tracks'/(code+'.blend')))
q['movie']=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,duration,r_frame_rate','-of','json',str(D/'motion.mp4')]))['streams']
assert q['movie'][0]['nb_frames']=='144'and len(q['movie'])==1
q['browser']=sum(x.startswith('3D ') for x in (D/'browser-final.log').read_text('utf8').splitlines())
assert q['browser']==57
assert 'Errors []'in(D/'pages-final.log').read_text('utf8')
q['ue']={id:data['counts'] for id,data in read(D/'ue-import.json').items()}
assert len(q['ue'])==7 and 'TRAFFIC FINISHED'in(D/'ue.log').read_text('utf8',errors='ignore')
q['ue_diagnostics']={'before':ue_stats(D/'qa/ue-before.log'),'after':ue_stats(D/'ue.log')}
print('UE residuals',q['ue_diagnostics']['after'])
dump(D/'qa/final.json',q)
if '--pack'in sys.argv:
 with zipfile.ZipFile(D/'AutoSim2-traffic-glb.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as out:
  for pattern in ['portable/*/*.glb','ue-ready/*/*.glb','library.json','catalogue.json','ue-hashes.json','verified-models.json','ue-import.json','tracks/*.json','tracks/*.blend','qa/final.json','motion.mp4','README.md','licenses/*.txt','*.html','inside.css','viewer.js','library.js','tracks.js','thumbs/*.jpg','web/*/*.js','frames/0019.png','adapter.py','acquire.py','bake.py','inspect_assets.py','film.py','verify.py','library.py','livery.py','seat.py','ue_probe.py','probe_ue_host.py','sources/tevy.html','.dev/*.mjs','.dev/test.cjs','.dev/pages.cjs','.dev/viewer.js','.dev/package*.json']:
   for p in sorted(D.glob(pattern)):out.write(p,p.relative_to(D))
 with zipfile.ZipFile(D/'AutoSim2-traffic-glb.zip')as z:
  assert not z.testzip()
  print('archive',len(z.namelist()),(D/'AutoSim2-traffic-glb.zip').stat().st_size)
print(raw,len(variants),q['browser'],sum(x['rows']for x in q['checks'].values()))
