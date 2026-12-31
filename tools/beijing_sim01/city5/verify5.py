"""Offline fixed-step and articulated rear-body checks, including pause, stop and replay."""
from pathlib import Path
import sys,math,json,numpy as np
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from city5.world import World,CAT,G,follow,read,MOTORS
import test_sim as ts
ts.World=World
def save(name,d):
 (G/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
def brt(frames):
 # Resolve the true angle of each section when evaluating the platform sweep.
 raw=np.load(G.parents[1]/'survey/F01.npz')
 blk=raw['blocks'];results={}
 for id in ['brtN','brtS']:
  i=next(i for i,a in enumerate(frames[0]['actors']) if a['id']==id)
  rear=[];front=[];angle=[];dist=[];side=[];margins=[]
  for frame in frames:
   a=frame['actors'][i];q=np.array(a['joint_sd']);ang=a['rear_angle_sd'];da=math.radians(a['hinge'])
   angle.append(a['hinge'])
   def vec(t):return np.array([math.cos(t),math.sin(t)])
   rear.append(q-4.08*vec(ang));front.append(q+1.92*vec(ang-da))
   for limits,theta,width in [((-7.461,-.62),ang,1.25),((-.72,.72),ang-da/2,1.22),((.62,10.561),ang-da,1.25)]:
    along=vec(theta);right=vec(theta+math.pi/2)
    cloud=q+np.linspace(*limits,91)[:,None,None]*along+np.linspace(-width,width,9)[None,:,None]*right
    xy=np.rint((cloud+[150,50])*20).astype(int)
    assert not np.any(blk[xy[:,:,1],xy[:,:,0]]),(id,frame['n'])
    # Grid cells nearest the door side. The solid low platform is contiguous here.
    if a['v']<.1:
     for p in cloud[::10,0]:
      x0,j=np.rint((p+[150,50])*20).astype(int)
      obs=np.where(blk[:,x0]>0)[0];margins.append(float(np.min(abs(obs-j))*.05))
   if frame['n']:
    delta=rear[-1]-rear[-2]
    side.append(abs(float(delta@vec(ang+math.pi/2))))
  results[id]=dict(peakDeg=max(map(abs,angle)),minDeg=min(angle),maxDeg=max(angle),maxSlipPerFrameM=max(side),
   stopSideClearanceGridM=min(margins),stopSeconds=sum(a['actors'][i]['v']<.1 for a in frames)/30)
 # Pure kinematic test. Pivot follows a quarter circle of radius 16 m and a 34 m straight.
 alphas=np.linspace(0,math.pi/2,321)
 path=[(16*math.sin(a),16-16*math.cos(a)) for a in alphas]+[(16,16+i*.08) for i in range(1,426)]
 yaw=0.;peak=0.;last=path[0];inner=0.
 for j,p in enumerate(path[1:],1):
  yaw=follow(last,p,yaw);last=p
  phi=alphas[min(j,len(alphas)-1)]
  peak=max(peak,abs(yaw-phi))
  if j<len(alphas):
   axle=np.array(p)-4.08*np.array([math.cos(yaw),math.sin(yaw)])
   inner=max(inner,16.-np.linalg.norm(axle-[0,16]))
 results['offlineTurn']=dict(radiusM=16,peakDeg=math.degrees(peak),residualDeg=math.degrees(abs(math.pi/2-yaw)),rearAxleInwardM=float(inner))
 assert 13<math.degrees(peak)<16 and results['offlineTurn']['residualDeg']<.05
 return results
def main():
 checks={};stats={}
 for c in ts.CODES:
  checks[c]={}
  for d,event in [('busy','drive'),('normal','drive'),('busy','stop'),('survey','drive'),('survey','stop')]:
   fr=ts.sample(c,d,event)
   r=ts.check(c,fr)
   checks[c][d+'-'+event]=r
   if d=='busy' and event=='drive':
    r['sameSeed']=fr==ts.sample(c,d,event)
    r['sameIDs']=all([a['id'] for a in f['actors']]==[a['id'] for a in fr[0]['actors']] for f in fr)
    assert r['sameSeed'] and r['sameIDs']
    rows=fr[0]['actors'][1:]
    drivers=[a for a in rows if a['cls'] in MOTORS]
    assert all(a.get('asset') in CAT for a in drivers)
    stats[c]=dict(vehicles=len(drivers),park=sum(a['role']=='park' for a in drivers),fleet=Counter(a['asset'] for a in drivers),
     registration=Counter(a['registration'] for a in drivers),people=sum(a['cls']=='person' for a in rows),
     meshy=sum(a.get('asset') in ('Chen','Lin') for a in rows),twoWheel=sum(a['cls'] in ('cyclist','bicycle','scooter','courier') for a in rows))
    if c=='F01':save('joint',brt(fr))
   print(c,d,event,*[str(k)+str(r[k][:3]) for k in ['collision','low','unmapped','offroad','lineReview'] if r[k]],r['minRearGap'],flush=True)
  assert checks[c]['busy-stop']['rearDist']<checks[c]['busy-drive']['rearDist']
   # Keep the line-review finding, distinguishing zebra crossing from a lane departure.
  path=G/'drives'/c/'frames.jsonl'
  if path.exists():
   actual=[json.loads(row) for row in path.read_bytes().splitlines()]
   assert actual==ts.sample(c),'UE/CPU state mismatch '+c
   checks[c]['busy-drive']['matchesUE']=True
  path=G/'survey'/c/'frames.jsonl'
  if path.exists():
   assert [json.loads(row) for row in path.read_bytes().splitlines()]==ts.sample(c,'survey'),c
   checks[c]['survey-drive']['matchesUE']=True
  for label,r in checks[c].items():
   assert not any(r[k] for k in ['collision','low','unmapped','offroad']),(c,label)
 save('checks',checks);save('inventory',stats)
if __name__=='__main__':main()
