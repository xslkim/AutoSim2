"""Two original adult pedestrians with walk cycles. Explicit, bounded spend. Never store access links or credentials."""
import time,re,getpass,json,requests,sys
from pathlib import Path
D=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/city5/people'
D.mkdir(exist_ok=True,parents=True)
tasks=D/'jobs.json'
J=json.loads(tasks.read_bytes()) if tasks.exists() else {}
prompts={'Lin':('Adult Chinese woman, 34, commuting to work, natural realistic East Asian face and body proportions. Black hair tied back in low bun. Muted terracotta hip length fitted zip jacket with standing collar, ivory knit top, straight dark blue denim jeans and light beige sneakers.',1.65),'Chen':('Adult Chinese man age 44 walking to work in Beijing, short cropped black hair. Asian face, dark framed spectacles, navy blue utility jacket unzipped over dove grey crew neck shirt, khaki chino trousers and dark running shoes.',1.76)}
def api(method,data=None):
 r=requests.request('POST' if data else 'GET','https://api.meshy.ai/openapi/'+method,json=data,headers={'Authorization':'Bearer '+key},timeout=(15,55),allow_redirects=False)
 if r.status_code not in (200,201,202):
  print('HTTP',r.status_code,re.sub('msy_[a-zA-Z0-9_-]+|https?://[^ ]+','***',r.text.replace(key,'***'))[:135],flush=True)
  raise ValueError('api')
 return r.json()
def store():
 t=tasks.with_suffix('.tmp');t.write_text(json.dumps(J,indent=2));t.replace(tasks)
def links(obj,trail=''):
 if isinstance(obj,dict):
  for k,v in obj.items():yield from links(v,trail+'_'+k)
 elif isinstance(obj,list):
  for i,v in enumerate(obj):yield from links(v,trail+str(i))
 elif isinstance(obj,str) and obj.startswith('https://'):yield trail.lower(),obj
def pull(name):
 task=J[name]
 r=api('v2/tasks/'+task['id'])
 for k in ['status','progress','consumed_credits']:task[k]=r.get(k)
 store()
 if task['status']!='SUCCEEDED':return False
 for path,url in links(r.get('output',{})):
  ext=url.split('?')[0].split('.')[-1].lower()
  if 'thumb' in path and ext in ['jpg','png','webp']:file=D/(name+'.'+ext)
  elif ext in ('glb','fbx') and 'run' not in path and 'low_poly' not in path:file=D/(name+path+'.'+ext)
  else:continue
  if file.is_file():continue
  x=requests.get(url,timeout=100)
  if x.status_code!=200:print('download status',x.status_code);return False
  if ext=='glb':assert x.content[:4]==b'glTF'
  file.write_bytes(x.content);print(file.name,len(x.content),flush=True)
 return True
def run():
 left=api('v1/balance')['balance'];print('balance',left,flush=True)
 do=input('Use up to 70 prepaid credits for two people with rigging? Type generate or resume: ').strip()
 if do not in ('generate','resume'):return
 for rig in [False,True]:
  todo=[]
  for n,(p,h) in prompts.items():
   name=n+'Rig' if rig else n
   if rig and J.get(n,{}).get('status')!='SUCCEEDED':continue
   if name not in J:
    if do=='resume' or left<(5 if rig else 30):continue
    req=dict(input_task_id=J[n]['id'],height_meters=h) if rig else dict(prompt=p+' Full body only. Neutral A pose with separate arms and feet. Empty hands. Realistic fabric with seams. No bags, no props, no floor. Photorealistic game character.',pose_mode='a-pose',ai_model='meshy-7.5',texture_model='meshy-7',should_texture=True,texture_resolution='2k',should_remesh=True,target_polycount=24500,enable_pbr=True,target_formats=['glb'])
    q=api('v2/'+('rigging' if rig else 'text-to-3d'),req)
    J[name]=dict(id=q.get('id') or q.get('result'),payload=req);store()
    left-=5 if rig else 30
   todo.append(name)
  for i in range(190):
   for name in todo[:]:
    try:
     if pull(name) or J[name]['status'] in ('FAILED','EXPIRED','CANCELED','CANCELLED'):todo.remove(name)
    except requests.RequestException as e:print(type(e).__name__,flush=True)
   if not todo:break
   time.sleep(7)
 print('remaining',api('v1/balance')['balance'])
if __name__=='__main__':
 key=getpass.getpass('Private Meshy key: ').strip()
 try:run()
 except Exception as err:print(type(err).__name__)
 finally:key=None
