"""Motion, throughput and physical envelope checks on exported states."""
import csv,sys,json,math
from collections import defaultdict
import numpy as np
from sources import D,R,VIEWS
from traffic import FPS,World,SECONDS
from test_sim import sample
def load(name,code):
 return [json.loads(s) for s in (D/name/code/'frames.jsonl').read_bytes().splitlines()]
def performance(name,c):
 p=D/name/c
 t=R(p/'timing.json')
 meta=R(p/'camera.json')
 ms=np.array(t['ms'])
 with (D/'logs'/(t['tag']+'.csv')).open() as fp:
  sysinfo=np.array([list(map(float,v)) for v in list(csv.reader(fp))[1:] if t['start']<=float(v[0])<=t['end']])
 assert len(sysinfo)>0
 return dict(tag=t['tag'],fps=round(t['fps'],2),seconds=round(t['seconds'],3),count=t['count'],warm=round(meta['warm_s'],2),p50=round(float(np.median(ms)),2),p95=round(float(np.percentile(ms,95)),2),late=int((ms>1000/FPS).sum()),peakMiB=int(sysinfo[:,1].max()),medianGPU=float(np.median(sysinfo[:,2])),samples=len(sysinfo),missingDelivery=R(p/'delivery.json')['skipped'] if name in ('stream','pipe') else None)
def traffic(c,rows):
 w=World(c)
 original=w.byid
 lanes=defaultdict(lambda:dict(maxStopped=0,queueLength=0,maxVehicles100m=0,meanOccupancy100m=0,speedHeadways=[],minBumperGap=1000))
 wrong=set();missing=set();lines={};signal={};near=[]
 for i,r in enumerate(rows):
  assert r['n']==i and abs(r['t']-i/FPS)<1e-8
  actors={a['id']:a for a in r['actors']}
  missing.update(set(actors)^set(original))
  grouped=defaultdict(list)
  for a in actors.values():
   obj=original[a['id']]
   if obj['role']!='flow':continue
   sign=obj['dir'];s,d=a['sd'];end=s+sign*a['box'][0]/2
   if i and (s-before[a['id']]['sd'][0])*sign<-.0002:wrong.add(a['id'])
   if c=='H03':
    line=16.12 if sign==1 else 23.5
    if (line-obj['s'])*sign>=a['box'][0]/2:
     blocked=(actors['zebra']['travel']<(6 if sign==1 else 15.55))
     if blocked:
      gap=sign*(line-end)
      lines[a['id']]=round(min(lines.get(a['id'],1e5),gap),3)
     elif (end-line)*sign>=0 and a['id'] not in signal:signal[a['id']]=i
   if c=='C09' and sign==1:lines[a['id']]=round(min(lines.get(a['id'],1e5),120-end),3)
   if a['cls'] not in ('cyclist','courier'):grouped[(sign,obj['lane'])].append(a)
  before=actors
  for (sign,d),seq in grouped.items():
   rec=lanes[str(d)]
   seq.sort(key=lambda a:a['sd'][0]*sign)
   zone=[a for a in seq if 0<=a['sd'][0]<100]
   rec['maxVehicles100m']=max(rec['maxVehicles100m'],len(zone))
   rec['meanOccupancy100m']+=sum(max(0,min(100,a['sd'][0]+a['box'][0]/2)-max(0,a['sd'][0]-a['box'][0]/2)) for a in seq)/len(rows)
   cnt=0;prev=None
   for a in seq:
    x=sign*a['sd'][0];l=a['box'][0]
    if prev:
     gap=x-last-(prev['box'][0]+l)/2
     rec['minBumperGap']=min(rec['minBumperGap'],round(gap,3))
     if gap>6:cnt=0
     if prev['v']>2 and gap<35:rec['speedHeadways'].append((gap+prev['box'][0])/prev['v'])
    if a['v']<.5:
     if not cnt:start=x-l/2
     cnt+=1
     rec['maxStopped']=max(rec['maxStopped'],cnt)
     rec['queueLength']=round(max(rec['queueLength'],x+l/2-start),2)
    else:cnt=0
    prev=a;last=x
 values=[]
 for rec in lanes.values():
  rec['meanOccupancy100m']=round(rec['meanOccupancy100m'],2)
  t=rec.pop('speedHeadways');values+=t
  rec['medianHeadway']=round(float(np.median(t)),2) if t else None
  if rec['minBumperGap']==1000:rec['minBumperGap']=None
 return dict(lanes=lanes,directionErrors=list(wrong),identityErrors=list(missing),medianHeadway=round(float(np.median(values)),2) if values else None,
   minGap=min([r['minBumperGap'] for r in lanes.values() if r['minBumperGap'] is not None]),maxStopped=max(r['maxStopped'] for r in lanes.values()),maxQueue=max(r['queueLength'] for r in lanes.values()),brakingClearance=lines,releaseFrame=signal)
def response(c,normal,stop):
 def state(frame,id):
  return next(a for a in frame['actors'] if a['id']==id)
 assert normal[:61]==stop[:61]
 delta={}
 for i,(a,b) in enumerate(zip(normal,stop)):
  for x,y in zip(a['actors'],b['actors']):
   if x['v']!=y['v']:delta.setdefault(x['id'],i)
 assert 'follower' in delta and delta['follower']>delta['ego']
 return dict(firstDifferent=delta,final={k:dict(v=state(s[-1],'follower')['v'],travel=state(s[-1],'follower')['travel']) for k,s in [('drive',normal),('stop',stop)]},
 traces=[[i,*(state(a,k)['v'] for a in (normal[i],stop[i]) for k in ('ego','follower'))] for i in range(0,len(normal),5)])
def main():
 results={}
 for c in VIEWS:
  rows=load('film',c)
  assert len(rows)==SECONDS[c]*FPS
  d=results[c]=dict(traffic=traffic(c,rows),perf={},identical={})
  for name in ('film','bench','stream','stop','replay','pipe'):
   if not (D/name/c/'frames.jsonl').exists():continue
   alt=load(name,c)
   src=sample(c,'busy','stop') if name=='stop' else sample(c) if name=='film' else rows
   if name in ('stream','pipe'):
    src=src[:len(alt)]
    assert R(D/name/c/'status.json')['frame']==alt[-1]
    if name=='pipe':
     import cv2
     rec=R(D/name/c/'delivery.json')
     imgs=[]
     for p in sorted((D/name/c).glob('proof*.bmp')):
      n=int(p.stem[5:])
      dest=cv2.imread(str(p));raw=cv2.imread(str(D/'film'/c/f'{n:05d}.png'))
      imgs.append(dict(n=n,mae=round(float(cv2.absdiff(raw,dest).mean()),3)))
     d['output']=dict(ordered=rec['published']==list(range(len(alt))),latencyP50=round(float(np.median(rec['latency'])),2),latencyP95=round(float(np.percentile(rec['latency'],95)),2),proof=imgs)
   d['identical'][name]=src==alt
   if src!=alt:
    print('diff',c,name,len(src),len(alt))
    for i,(a,b) in enumerate(zip(src,alt)):
     if a!=b:
      print(i,[(k,str(a[k])[:120],str(b[k])[:120]) for k in a if a[k]!=b[k]])
      break
   if name=='stop':d['response']=response(c,rows,alt)
   if name!='replay':d['perf'][name]=performance(name,c)
  t=d['traffic']
  print(c,d['identical'],t['minGap'],t['medianHeadway'],t['maxStopped'],t['maxQueue'],min(t['brakingClearance'].values(),default=None),t['directionErrors'],t['identityErrors'],d.get('response',{}).get('firstDifferent'))
 (D/'statistics.json').write_text(json.dumps(results,indent=1),'utf8')
if __name__=='__main__':main()
