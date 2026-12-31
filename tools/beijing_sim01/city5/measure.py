"""Compare masks at identical camera poses. Keep the recorded throughput separate from the rendering benchmark."""
import sys,os,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import visibility as vis
from visibility import cv2,np
from traffic import CODES,OUT,read
G=OUT/'lab/city5'
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
def profile(c,group):
 root=G/group/c
 q=read(root/'timing.json')
 times=q['ms']
 hw=np.loadtxt(OUT/'logs'/(q['tag']+'.csv'),delimiter=',',skiprows=1)
 hw=hw[(hw[:,0]>=q['start'])&(hw[:,0]<=q['end'])]
 data=dict(fps=round(q['fps'],2),frames=q['count'],seconds=round(q['seconds'],3),tag=q['tag'],median=round(float(np.median(times)),2),p95=round(float(np.percentile(times,95)),2),peakMiB=int(hw[:,1].max()) if hw.size else None,util=round(float(hw[:,2].mean()),2) if hw.size else None)
 if (root/'delivery.json').exists():
  d=read(root/'delivery.json')
  data.update(skipped=d['skipped'],published=len(d['published']),latencyP95=round(float(np.percentile(d['latency'],95)),2))
  assert d['published']==list(range(len(times)))
 return data
def profiles():
 r={}
 for c in CODES:
  camera=read(G/'drives'/c/'camera.json')
  assert 'LUMEN' in camera['pp']['dynamic_global_illumination_method'] and camera['image']==[1920,1080]
  assert all(camera['cvars'][key]==1 for key in ('r.RayTracing','r.Lumen.HardwareRayTracing','r.Shadow.Virtual.Enable'))
  r[c]={g:profile(c,g) for g in ['drives','bench','pipe','survey'] if (G/g/c/'timing.json').exists()}
 save(G/'performance.json',r)
 return r
def views():
 db=json.JSONDecoder().raw_decode((OUT/'index.html').read_text('utf8').split('const db=',1)[1])[0]
 vis.CH=G/'check';old=read(OUT/'visibility.json')
 report={}
 for c in CODES:
  report[c]={}
  for k,v in old[c].items():
   base=OUT/'check'/(c+'-'+k+'-busy.json')
   src=vis.CH/base.name
   if not src.with_name(src.stem+'-id.png').exists():continue
   v0=read(base)['v'];v1=read(src)['v']
   assert v0['eye']==v1['eye'] and v0['target']==v1['target'] and v0['hfov']==v1['hfov']
   assert cv2.imread(str(src.with_name(src.stem+'-id.png'))).shape[:2]==cv2.imread(str(base.with_name(base.stem+'-id.png'))).shape[:2]
   r=report[c][k]=dict(original=v['legacy']['visible'],before=v['busy']['visible'])
   for t in ['normal','busy','survey']:
    if not (vis.CH/(c+'-'+k+'-'+t+'-id.png')).exists():continue
    data=vis.current(c,k,t)
    visible=[a for a in data['items'] if a['cls'] in ('car','bus','van','taxi')]
    data['motor']=len(visible);data['parked']=sum(a['role']=='park' for a in visible)
    data['bus']=sum(a['cls']=='bus' for a in visible)
    data['flow']=len(visible)-data['parked']-data['bus']
    r[t]=data
   print(c,k,r['original'],r['before'],r['normal']['visible'],r['busy']['visible'],r['busy']['motor'],flush=True)
   row=next((row for row in db[c]['views'] if row['k']==k),None)
   if row:
    for a in ['oldUE','cycles','ref']:
     r[a]='../../'+row[a]
     assert (G/r[a]).exists(),r[a]
    r['field']=row['field']
 save(G/'visibility.json',report)
 return report
def lighting():
 result={}
 for c in ['H03','F01']:
  def file(k):return G/'check'/(c+'-sensor-'+k+'.png')
  if not file('refOff').exists():continue
  p=read(file('on').with_suffix('.json'))
  im=cv2.imread(str(file('on')))
  r=result[c]={}
  for k in ('off','repeat','refOff'):
   test=read(file(k).with_suffix('.json'))
   assert p['v']==test['v'] and p['cvars']==test['cvars']
   if k=='off':assert 'NONE' in test['pp']['dynamic_global_illumination_method']
   if k=='refOff':assert 'NONE' in test['pp']['reflection_method']
   delta=cv2.absdiff(im,cv2.imread(str(file(k))))
   r[k]=dict(meanAbs=float(delta.mean()),over8=float(np.mean(np.max(delta,axis=2)>8)))
 save(G/'lighting.json',result)
 return result
if __name__=='__main__':
 print(profiles())
 views();print(lighting())
