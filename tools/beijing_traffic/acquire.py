"""Acquire a narrow catalogue of CC0 GLBs, with hashes supplied by the publisher."""
import json,hashlib,struct,requests,concurrent.futures,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent
want='family-sedan suv hatchback estate-car family-minivan city-bus delivery-van city-bicycle motor-scooter delivery-scooter casual-walker dog-walker road-worker hiker cyclist yellow-taxi'.split()
def digest(data):return hashlib.sha256(data).hexdigest()
def fetch(pair):
 model,f=pair
 assert model['license']=='CC0-1.0' and f['path'].startswith('/models/'+model['slug']+'/')
 name=model['slug'];d=D/'assets'/name;d.mkdir(exist_ok=True,parents=True)
 path=d/('lod%d.glb'%f['lod'])
 url='https://tevy.dev'+f['path']
 if path.exists():data=path.read_bytes()
 elif '--offline'in sys.argv:return (name,f['lod'],'missing')
 else:
  try:
   q=requests.get(url,timeout=24);q.raise_for_status()
   data=q.content
  except Exception as e:return (name,f['lod'],str(e)[:160])
 if digest(data)!=f['sha256'] or len(data)!=f['bytes']:return (name,f['lod'],'rejected hash/size mismatch')
 assert data[:4]==b'glTF' and struct.unpack_from('<I',data,8)[0]==len(data)
 n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n])
 assert not any(x.get('uri') for x in g.get('buffers',[])+g.get('images',[]))
 if not path.exists():path.write_bytes(data)
 return (name,f['lod'],'ok')
def main():
 s=D/'sources/tevy.html'
 if not s.exists():
  res=requests.get('https://tevy.dev/models.json',timeout=25);res.raise_for_status()
  s.parent.mkdir(exist_ok=True,parents=True);s.write_bytes(res.content)
 ref=json.loads(s.read_bytes())
 models={o['slug']:o for o in ref['models']if o['slug'] in want}
 assert len(models)==len(want)
 todo=[(models[k],f)for i in (0,1,2) for k in want for f in models[k]['files']if f['lod']==i]
 with concurrent.futures.ThreadPoolExecutor(5) as pool:
  results=[]
  for r in pool.map(fetch,todo):
   print(r,flush=True);results.append(r)
 filtered={k:dict(v,files=[f for f in v['files']if (k,f['lod'],'ok')in results],url='https://tevy.dev/models/'+k)for k,v in models.items()}
 (D/'catalogue.json').write_text(json.dumps(filtered,indent=2,ensure_ascii=False),'utf8')
 print('OK',sum(z=='ok'for x,y,z in results),len(todo))
if __name__=='__main__':main()
