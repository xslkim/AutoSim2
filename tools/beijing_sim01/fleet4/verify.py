"""Evaluation on the recorded samples. No write to the old regression or replay outputs."""
import sys,json,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from visibility import D,cv2,depth,projection,mask_ids
import numpy as np
from fleet4.layout import scenario
import test_sim as ts
M=D/'lab/fleet4'
def read(p):return json.loads(p.read_bytes())
def save(p,data):p.write_text(json.dumps(data,indent=1,ensure_ascii=False),'utf8')
def take(v,c):return M/('take' if v in ('stock','meshy') else 'final')/v/c
def seq(p):return [json.loads(s) for s in (p/'frames.jsonl').read_bytes().splitlines()]
def instances():
 d=M/'calibration';checks={}
 types=['background','car','taxi','van','bus','bicycle','scooter','cyclist','courier','person']
 for model in ('Han','X','Bus'):
  for gap in [5,15,30]:
   state=None
   for source in ['stock','tad','meshy']:
    key=f'{source}-{model}-{gap}';c=read(d/(key+'.json'));fr=c['frame']
    assert c['cvars']['r.Lumen.HardwareRayTracing']==1.0
    match=[c[k] for k in ['frame','warm','cvars','capture','pp','id']]
    if state is None:state=match
    else:assert state==match,key
    assert (d/(key+'.png')).stat().st_size>1.e5
    if gap!=15:continue
    table=read(d/(key+'-colors.json'))
    classes={a['id']:a['cls'] for a in fr['actors']}
    z=depth(d/(key+'-depth.exr'))
    mask=mask_ids(cv2.imread(str(d/(key+'-id.png'))))
    ixs={a:int(round(np.dot(np.array(rgb)*6-1,[1,5,25]))) for a,rgb in table.items()}
    t=np.zeros(126,dtype='uint8')
    for id,i in ixs.items():t[i]=types.index(classes[id])
    cv2.imwrite(str(d/(key+'-instances.png')),mask.astype('uint8'))
    cv2.imwrite(str(d/(key+'-classes.png')),t[mask])
    y,x=np.where(mask==ixs[c['id']])
    assert len(x)>5000
    zz=z[y,x];valid=zz[np.isfinite(zz)&(zz>0)&(zz<1000)]
    assert 14.3<np.median(valid)<17
    checks[key]=dict(actor=c['id'],instance=ixs[c['id']],pixels=len(x),bounds_xyxy=[int(x.min()),int(y.min()),int(x.max()),int(y.max())],depth_median_m=round(float(np.median(valid)),3))
    save(d/(key+'-ids.json'),dict(labels=types,instances=ixs))
 print('depth at nominal 15 m',[(k,r['depth_median_m']) for k,r in checks.items()])
 save(M/'range-check.json',checks)
def motion():
 ts.World=scenario('V03')
 report={}
 for c in ('H03','F01'):
  f=ts.sample(c)
  s=ts.check(c,f);s['repeat']=ts.sample(c)==f
  assert s['repeat'] and not any(s[k] for k in ('low','collision','offroad','unmapped'))
  braking=ts.check(c,ts.sample(c,event='stop'))
  assert braking['rearDist']<s['rearDist'] and not braking['collision']
  report[c]=dict(drive=s,brake=braking,recordings={},targets={})
  for j,item in enumerate(f[0]['actors']):
   if not item.get('specimen'):continue
   samples=[fr['actors'][j] for fr in f]
   report[c]['targets'][item['specimen']]=dict(id=item['id'],travel_m=samples[-1]['travel'],states=sorted({a['state'] for a in samples}),brake_frames=sum(1 for a in samples if a['acc']<-.9 or a['v']<.2))
  ref=None
  for v in ('stock','tad','meshy','select'):
   p=take(v,c)
   if not (p/'frames.jsonl').exists() and '--partial' in sys.argv:continue
   assert seq(p)==f,(p,'traffic')
   cam=read(p/'camera.json')
   values={k:cam[k] for k in ['K','image','rig_m','pp','light','capture','cvars','warm']}
   if ref is None:ref=values
   assert ref==values and cam['cfg']['fleet']==v
   delivery=read(p/'delivery.json')
   assert delivery['published']==list(range(len(f))) and not delivery['skipped']
   stats=read(p/'timing.json')
   report[c]['recordings'][v]=dict(tag=cam['tag'],same_states_and_camera=True,frames=len(f),published=len(delivery['published']),recording_fps=round(stats['fps'],2))
  print(c,s['egoMean'],list(report[c]['recordings']),s['minRearGap'],braking['minRearGap'])
 report['ranges']=read(M/'range-check.json')
 save(M/'checks.json',report)
def catalog():
 data=read(M/'V03/fleet.json');ue=read(M/'V03/ue.json');summary={}
 for name,spec in data.items():
  assert set(ue[name])=={'P00','WFL','WFR','WRL','WRR'}
  err=[]
  for wh,pivot in spec['wheels'].items():
   entry=ue[name][wh]
   err.append(abs(pivot[2]+entry['center'][2]-.5*entry['size'][2]))
  assert max(err)<.008
  summary[name]=dict(input=spec['src'],triangles=sum(sum(p.values()) for p in spec['triangles'].values()),bounds=spec['dim'],wheelbase_m=spec['wheelbase'],wheel_pivots_m=spec['wheels'],max_rest_gap_mm=round(1000*max(err),2),ue_path=ue[name]['P00']['path'])
 tasks=read(M/'meshy/tasks.json')
 save(M/'models.json',dict(geometry=summary,meshy_credits=sum(k['consumed_credits'] for k in tasks.values()),tad_sha=read(M/'raw/tad.json')['sha'],uncorrected_meshy_bus='bus.glb',selected=['ProHan','ProX','AiBus']))
def metrics():
 results={}
 for c in ['H03','F01']:
  ref=seq(take('select',c));results[c]={}
  for label,v in [('render','render'),('rgb','select')]:
   root=M/'benchmark'/v/c
   f=seq(root);assert f==ref[:len(f)]
   t=read(root/'timing.json')
   info=read(root/'camera.json')
   assert info['cfg']['fleet']=='select' and info['image']==[1920,1080]
   gpu=np.loadtxt(D/'logs'/(t['tag']+'.csv'),skiprows=1,delimiter=',')
   hw=gpu[(gpu[:,0]>=t['start'])&(gpu[:,0]<=t['end'])]
   r=results[c][label]=dict(tag=t['tag'],count=len(f),fps=round(t['fps'],2),step_p50_ms=round(float(np.median(t['ms'])),2),step_p95_ms=round(float(np.percentile(t['ms'],95)),2),max_step_ms=round(max(t['ms']),2),system_vram_mib=int(hw[:,1].max()) if len(hw) else None)
   if label=='rgb':
    data=read(root/'delivery.json')
    assert data['published']==list(range(180)) and not data['skipped']
    r.update(latency_p95_ms=round(float(np.percentile(data['latency'],95)),2),dropped=len(data['skipped']))
 print(results)
 save(M/'perf.json',results)
if __name__=='__main__':
 catalog();instances();motion()
 if '--partial' not in sys.argv:metrics()
