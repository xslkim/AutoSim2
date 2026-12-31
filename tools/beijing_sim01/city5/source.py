"""Download unmodified TAD Sim content into an isolated export-only UE project."""
from pathlib import Path
import json,requests,hashlib,concurrent.futures as cf,time
M=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/city5'
R=M/'raw'
R.mkdir(exist_ok=True,parents=True)
url='https://api.github.com/repos/Tencent/TAD_Sim/git/trees/main?recursive=1'
if not (R/'tad.json').exists():(R/'tad.json').write_bytes((M.parent/'fleet4/raw/tad.json').read_bytes())
if not (R/'tad.json').exists():
 r=requests.get(url,timeout=50);r.raise_for_status();(R/'tad.json').write_bytes(r.content)
data=json.loads((R/'tad.json').read_bytes())
rev=data['sha']
prefix='simcore/sensors/display/Content/'
base='Art/Library/Vehicle/'
def get(p):
 target=R/'Unpack/Content'/p
 if p=='LICENSE':target=R/'TAD_LICENSE.txt'
 target.parent.mkdir(exist_ok=True,parents=True)
 path=p if p=='LICENSE' else prefix+p
 for i in range(3):
  try:
   res=requests.get('https://raw.githubusercontent.com/Tencent/TAD_Sim/'+rev+'/'+path,timeout=35);res.raise_for_status()
   if p=='LICENSE':target.write_bytes(res.content);return
   sha=res.text.split('sha256:')[1].split()[0]
   if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==sha:return
   src='https://media.githubusercontent.com/media/Tencent/TAD_Sim/'
   r=requests.get(src+(rev if i==0 else 'main')+'/'+path,stream=True,timeout=100);r.raise_for_status()
   tmp=target.with_suffix('.part')
   h=hashlib.sha256()
   with tmp.open('wb') as fp:
    for b in r.iter_content(2**18):fp.write(b);h.update(b)
   assert h.hexdigest()==sha
   tmp.replace(target)
   print(target.name,target.stat().st_size,flush=True)
   return
  except Exception as e:print(type(e).__name__,p,flush=True);time.sleep(2)
 raise ValueError(p)
files=['LICENSE']
for x in data['tree']:
 if not x['path'].startswith(prefix+base) or not x['path'].endswith('.uasset'):continue
 p=x['path'][len(prefix):];s=p[len(base):]
 if any(k in s.lower() for k in ('physics','anim','blueprint','sk_zc_bus')):continue
 if (s.startswith('BYD2/') and 'yangwang' in s.lower()) or s.startswith(('DaZhong_Taxi/','HongQi_H7_/','HongQi_HS5/','SK_V_WLHG_A/','mifa/','DaZhong_SUV/','SUV_Haval_H7/','BoxTruck_A/')):files.append(p)
proj=R/'Unpack/Unpack.uproject'
proj.parent.mkdir(exist_ok=True)
proj.write_text(json.dumps(dict(FileVersion=3,EngineAssociation='5.9',Plugins=[dict(Name=n,Enabled=True) for n in ['PythonScriptPlugin','EditorScriptingUtilities']])))
print(rev,len(files),flush=True)
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(get,files))
