"""User-authorized Text-to-3D pilot. No local image uploads. Prompts and ids only in job ledger."""
from pathlib import Path
import requests,time,getpass,json,re,sys
from urllib.parse import urlparse
D=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/fleet4/meshy'
D.mkdir(exist_ok=True,parents=True)
prompts={
'han':"One realistic BYD Han EV 2022 Chinese four door electric saloon. Large 5m long sleek sedan, pearl ice silver, elegant flowing fastback roofline, long wheelbase 2.92m. Smooth closed nose with silver dragon face trim, narrow LED headlights, wide slim continuous ruby red taillight bar over trunk, rear license plate recess. Tinted windows with chrome surround, mirrors, flush handles, 4 round tires with detailed machined multi-spoke alloy wheels.",
'marvel':"One realistic Roewe MARVEL X 2019 Chinese midsize fully electric crossover SUV, deep metallic petrol blue. Sporty 4.68m long five-door SUV, 1.61m tall, long hood, swept roof, full width horizontal chrome grille with narrow LED headlights. Sculpted tailgate with two ruby LED taillights joined by a silver strip, short roof spoiler, rear wiper. Chrome window surrounds, black panoramic roof, dark tinted glass, side mirrors, 4 silver split spoke alloy wheels.",
'bus':"A single Beijing Foton BJ6123EVCA electric low floor urban transit bus. Long rectangular Chinese city bus 12m long 2.54m wide 3.2m tall. Exactly two axles, large front overhang, single deck, flat tall black glass front, tall rectangular side windows with black pillars, double doors only on right. Beijing bus ivory white body with sky blue lower panels, dark blue waist stripe, white roof AC box. Rear black destination LED, engine grille, vertical red tail lights."
}
common=" Vehicle only, factory stock, precise symmetry, all tires straight on same level, realistic PBR. No people, ground, base or background."
if '--bus-retry' in sys.argv:
 prompts={'urban':"One single complete photorealistic 3D model of a long modern low-floor city transit bus in Beijing, Foton electric bus, sky blue and ivory white, product shot from front three quarter viewpoint. Single solid assembled boxy vehicle, realistic 12 meter long body and two axles, large dark windows, roof air conditioner, passenger double doors. Show only one vehicle viewed from a single angle."}
ledger=D/'tasks.json'
jobs=json.loads(ledger.read_bytes()) if ledger.exists() else {}
def save():
 f=ledger.with_suffix('.tmp'); f.write_text(json.dumps(jobs,indent=2)); f.replace(ledger)
def api(endpoint,data=None):
 r=requests.request('POST' if data else 'GET','https://api.meshy.ai/openapi/'+endpoint,headers={'Authorization':'Bearer '+key},json=data,timeout=(12,40),allow_redirects=False)
 if r.status_code not in (200,201,202):
  msg=r.text.replace(key,'[redacted]')
  print(r.status_code,re.sub('msy_[a-zA-Z0-9_-]+|https?://[^ ]+','***',msg)[:320],flush=True)
  raise RuntimeError('HTTP '+str(r.status_code))
 return r.json()
def record(name,status):
 job=jobs[name];job['status']=status.get('status');job['progress']=status.get('progress')
 for k in ['credits_consumed','consumed_credits','cost','created_at','finished_at']:
  if isinstance(status.get(k),(int,float)):job[k]=status[k]
 save()
def pull(name):
 job=jobs[name];id=job['id']
 assert re.fullmatch('[a-f0-9-]+',id)
 r=api('v2/tasks/'+id)
 record(name,r)
 if job['status'] in ('FAILED','CANCELED','CANCELLED','EXPIRED'):return True
 if job['status']!='SUCCEEDED':return False
 output=r.get('output',r)
 if not output.get('model_urls',{}).get('glb'):print('output keys',list(output));return False
 for label,url in [('glb',output['model_urls']['glb']),('png',output.get('thumbnail_url'))]:
  target=D/(name+'.'+label)
  if not url or target.exists():continue
  assert urlparse(url).scheme=='https'
  res=requests.get(url,timeout=90)
  if not res.ok:print('download',res.status_code);return False
  if label=='glb':assert res.content[:4]==b'glTF'
  target.write_bytes(res.content)
  print(name,label,len(res.content),flush=True)
 return True
if __name__=='__main__':
 key=getpass.getpass('Meshy (private input): ').strip()
 try:
  balance=lambda:api('v1/balance')['balance']
  left=balance();print('Available',left,flush=True)
  ans=input('Type submit3 to use up to 90 prepaid credits, resume to poll only: ').strip()
  if ans not in ('submit3','resume'):sys.exit()
  if ans=='submit3':
   for name,p in prompts.items():
    if name in jobs:continue
    if left<30:print('Insufficient for',name);break
    payload=dict(prompt=p+common,ai_model='meshy-7.5',should_texture=True,texture_model='meshy-7',enable_pbr=True,texture_resolution='4k',target_formats=['glb'],should_remesh=True,target_polycount=155000)
    r=api('v2/text-to-3d',payload)
    jobs[name]=dict(id=r.get('id') or r.get('result'),request=payload)
    record(name,r);assert jobs[name]['id']
    print('created',name,flush=True);left-=30
  todo=list(jobs)
  for i in range(320):
   for name in todo[:]:
    try:
     if pull(name):todo.remove(name)
    except requests.RequestException as e:print('download/poll',type(e).__name__)
   if i%4==0 or not todo:print([(n,s.get('status'),s.get('progress')) for n,s in jobs.items()],flush=True)
   if not todo:break
   time.sleep(8)
  print('Remaining',balance())
 except Exception as e:print('Stopped',type(e).__name__)
 finally:key=None
