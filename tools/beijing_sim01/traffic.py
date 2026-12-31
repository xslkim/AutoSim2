"""Deterministic longitudinal traffic on surveyed routes. Pure Python runs unchanged on host and UE."""
import math,random,json
from pathlib import Path
from math import sin,cos,sqrt,atan2,pi
OUT=Path(__file__).resolve().parents[2]/'outputs/beijing_sim/01'
read=lambda path:json.loads(path.read_bytes())
FPS=30
DT=1/FPS
CODES=['H03','F01','H01','H02','H06','C09']
SECONDS=dict(H03=15,F01=15,H01=6,H02=8,H06=9,C09=9)
MODEL=read(OUT/'vehicles/fleet.json')
DIMS={k:[round(v,4) for v in m['dim']] for k,m in MODEL.items()}
for k in ['hiker','dog-walker','road-worker','casual-walker']:DIMS[k]=[1.09,.68,1.85]
DIMS['commuter']=[1.89,.68,1.75]
CARS=['family-sedan','hatchback','suv','estate-car']
PEDS=['casual-walker','dog-walker','hiker','road-worker']
TYPES={'city-bus':'bus','jing-taxi':'taxi','delivery-van':'van','courier':'courier','commuter':'cyclist','city-bicycle':'bicycle','delivery-scooter':'scooter',**{k:'person' for k in PEDS}}
PAINT=['e4e4e0','2c3540','bcbfc2','556879','d2d3d1','28282f','923838','888e95','edeae5','273e5d']
def blend(x,a,b):
 f=min(max(0,(x-a)/(b-a)),1)
 return f*f*(3-2*f)
def offset(c,s,d):
 if c=='F01':
  if 5<=d<9:return .011*min(100,max(0,s-20))
  return .0033*(s-45)
 if c=='H06':
  if d<-6:return .043*max(0,s-65)
  if d<5:return .037*max(0,s-126)
 if c=='H01' and d<-12:return -.014*s
 return 0.
def pose(c,a):
 # Position, heading and ground elevation in road coordinates. d points right.
 x=a['s'];d=a['lane'];side=a['dir'];angle=pi if side<0 else 0
 z=a['ground'];role=a['role']
 if role=='cross':
  x=19.7;d=4.9-a['travel'];angle=-pi/2
  z=.148*blend(-d,10.25,10.85)
 elif role=='bridge':
  d+=side*a['travel']
  x-=.0395*d
  angle=atan2(side,-.0395*side)
 elif role=='exit':
  t=a['travel'];r=6.3
  q=min(pi/2,max(0,(t-2.85)/r))
  x=32.55-r*(1-cos(q))-max(0,t-2.85-r*pi/2)
  d=-14.4+min(2.85,t)+r*sin(q)
  angle=pi/2+q
  z=.135*(1-blend(d,-16,-10))
 elif role in ('park','wait'):angle=a['angle']
 elif role=='platform':pass
 else:
  d+=offset(c,x,d)
  angle+=atan2(offset(c,x+.4,a['lane'])-offset(c,x-.4,a['lane']),.8)
 return x,d,z,angle
class World:
 def __init__(self,code,density='busy',seed=5901,event='drive',reverse=False):
  self.code=code;self.density=density;self.seed=seed;self.event=event
  self.reverse=reverse
  self.site=read(OUT/'survey'/(code+'.json'))
  self.reset()
 def reset(self):
  self.t=0;self.paused=False;self.items=[];self.rng=random.Random(self.seed)
  from routes import populate
  populate(self)
  self.limit=SECONDS[self.code]*FPS
  self.byid={a['id']:a for a in self.items}
  assert len(self.byid)==len(self.items) and 'ego' in self.byid
  self.ego=self.byid['ego']
  self.brake=False
  # Feasible initial approach speeds for finite queues.
  for a in self.items:
   if a['role']=='flow' and a['dir']>0 and self.code in ('H02','C09','H01'):
    end={'H02':123,'C09':118,'H01':60}[self.code]
    a['v']=min(a['v'],sqrt(3.6*max(0,end-a['s']-a['box'][0]/2)))
 def add(self,id,model,s,d,speed=0,goal=0,role='flow',z=0,angle=0,station=None,sign=1):
  if model=='car':
   model=self.rng.choice(CARS)
   # H06: narrow taper at the far end of the opposing lane. Avoid the median.
   if self.code=='H06' and d==-9.57 and s>130 and DIMS[model][1]>2.10:model='hatchback'
  if model=='person':model=self.rng.choice(PEDS)
  if speed<0 or goal<0:sign=-1
  a=dict(id=id,model=model,kind=TYPES.get(model,'car'),role=role,s=s,lane=d,dir=sign,angle=angle,ground=z,
    v=abs(speed),goal=abs(goal),travel=0.,acc=0.,state=role,station=station,dwell=None,
    paint=self.rng.choice(PAINT),phase=self.rng.random(),box=DIMS[model])
  self.items.append(a)
  return a
 def signals(self):
  return dict(zebra=self.code=='H03' and self.byid['zebra']['travel']<15.55,
    gate=self.code=='H03' and self.byid['exit']['travel']<12.75,
    junction='stop' if self.code=='C09' else 'uncontrolled')
 def update(self,a,sig):
  if a['goal']==0:return 0.,a['role']
  v=a['v'];s=a['s'];d=a['lane'];sign=a['dir'];role=a['role'];kind=a['kind']
  # Simple special paths have hard geometric limits.
  if role=='cross':return min(a["goal"],sqrt(3*max(0,17.52-a["travel"])),max(0,(17.52-a["travel"])/DT)),'cross'
  if role=='exit':
   # Wait outside the cycle lane until the next westbound gap clears.
   free=all(not (o['lane'] in (-8.65,-5.25) and 21<o['s']<33+o['v']*4.5) for o in self.items)
   wait=a['travel']<1.5 and not free
   target=min(a['goal'],sqrt(3.2*max(0,1.2-a['travel']))) if wait else a['goal']
   if sig['zebra']:
    target=min(target,max(0,sqrt(3*max(0,12.45-a['travel']))-.03))
   return max(v-2*DT,min(target,v+1.4*DT)),('yield' if wait else 'turn')
  if role in ('walk','platform','bridge'):return a['goal'],role
  target=a['goal'];reason='drive'
  gap=1e6;lead=0.;stop=1e6
  for b in self.items:
   if b is a or b['dir']!=sign or b['role'] in ('park','wait','walk','cross','platform','bridge'):continue
   if b['role']=='exit':
    bx,bd,_,_=pose(self.code,b)
    if d!=-5.25 or bd<-10:continue
   else:
    if b['lane']!=d:continue
    bx=b['s']
   dist=(bx-s)*sign
   if dist>0:
    delta=dist-(a['box'][0]+b['box'][0])/2
    if delta<gap:gap=delta;lead=b['v']
  if gap<100:
   tau=1.24 if self.density=='busy' else 1.55
   desired=max(0,min(lead+(gap-2.-tau*v)*.66,sqrt(lead**2+5.4*max(0,gap-2.))))
   if desired<target:target=desired;reason='follow'
  if self.code=='H03':
   # Pedestrian clears each direction independently. No invented traffic signal.
   if (sign>0 and self.byid['zebra']['travel']<6.0) or (sign<0 and sig['zebra']):
    line=16.12 if sign>0 else 23.5
    if sign*(line-s)>0:stop=sign*(line-s)-a['box'][0]/2-.65
   if sign<0 and d in (-5.25,-8.65) and 1.5<=self.byid['exit']['travel']<12.75 and s>36:
    stop=min(stop,s-35-a['box'][0]/2)
  if self.code=='C09' and sign>0:stop=120.-s-a['box'][0]/2-1.
  if self.code=='H02' and sign>0:stop=125.7-s-a['box'][0]/2-1.
  if self.code=='H01':
   if sign>0:stop=(64 if d<2 else 61)-s-a['box'][0]/2
   else:stop=s+40-a['box'][0]/2
  if self.code=='H03' and sign<0:stop=min(stop,s+36.-a['box'][0]/2)
  if self.code=='H03' and sign>0:stop=min(stop,196.-s-a['box'][0]/2)
  if self.code=='F01' and sign<0:stop=min(stop,s+130.-a['box'][0]/2)
  if self.code=='F01' and sign>0:stop=min(stop,235-s-a['box'][0]/2)
  if a['station']:
   goal,seconds=a['station']
   if a['dwell'] is None and abs(goal-s)<.12 and v<.65:a['dwell']=self.t
   if a['dwell'] is None or self.t-a['dwell']<seconds*FPS:
    stop=min(stop,(goal-s)*sign)
  stop_v=min(max(0,sqrt(2*1.95*max(stop,0))-.032),max(0,stop/DT))
  if stop_v<target:
   target=stop_v;reason=('station' if a['station'] else 'stop')
  if a['id']=='ego' and ((self.event=='stop' and self.t>=FPS*2) or self.brake):
   return max(0,v-3.4*DT),'brake'
  acc=1.32 if kind in ('bus','van') else (1.06 if kind in ('cyclist','courier') else 1.85)
  v1=max(v-4.6*DT,min(target,v+acc*DT))
  return max(0,min(v1,(gap-.45)/DT,max(0,stop)/DT)),reason
 def step(self):
  if self.paused or self.t>=self.limit:return
  sig=self.signals()
  updates=[self.update(a,sig) for a in self.items]
  for a,(v,r) in zip(self.items,updates):
   a['acc']=(v-a['v'])/DT;a['v']=v;a['state']=r
   a['travel']+=v*DT
   if a['role'] not in ('cross','exit','bridge'):a['s']+=v*DT*a['dir']
  self.t+=1
 def frame(self):
  e,n=self.site['origin'];f,r=self.site['basis']
  actors=[]
  for a in self.items:
   x,d,z,ang=pose(self.code,a)
   yaw=atan2(f[1],f[0])-ang
   px=e+x*f[0]+d*r[0];py=n+x*f[1]+d*r[1]
   actors.append(dict(id=a['id'],cls=a['kind'],model=a['model'],role=a['role'],state=a['state'],
     enu=[round(px,5),round(py,5),round(z,5)],yaw=round(yaw,7),v=round(a['v'],5),acc=round(a['acc'],5),
     box=a['box'],travel=round(a['travel'],6),sd=[round(x,4),round(d,4)]))
  ego=next(a for a in actors if a['id']=='ego')
  ex,ey,_=ego['enu'];y=ego['yaw']
  cam=dict(id='front',eye=[ex+.7*cos(y),ey+.7*sin(y),1.47],target=[ex+40.7*cos(y),ey+40.7*sin(y),1.47+40*math.tan(math.radians(-1.3))],hfov=96. if self.code=="H03" else 89.,frame_wh=[16,9],sun=161.,alt=29.,ev=0.)
  return dict(n=self.t,t=self.t/FPS,cam=cam,signals=self.signals(),actors=actors)
