"""Opt-in calibrated Beijing slots and kinematic two-body BRT, in survey coordinates."""
from traffic import World as Base,OUT,read,blend,offset,PEDS,cos,sin,atan2,pi
import math,random
G=OUT/'lab/city5'
CAT=read(G/'S02/fleet.json')
MOTORS=('car','taxi','bus','van')
# Explicit sight-line decisions. Only trim excess slots, leave road geometry alone.
CUT={
'H03':{'l5.25_4','l5.25_60','l-1.8_39','l1.8_71','l-1.8_135','p-21.4_108','p-21.4_84.5','p-21.4_53.3','p-15.06_44.2','p-15.06_51.5','p-15.06_65','p-15.06_67.6','p-15.06_70.1'},
'F01':{'l-3.62_5','l-3.62_93','l-0.05_52','w-15.7_26','w-15.7_32','w-15.7_40','w-15.7_54','w-15.7_61','w-18.25_34','w-18.25_37','w-18.25_51','l7.24_92'},
'H01':{'l-2.8_7','l-17.25_14','l-24.15_34'},
'H02':{'p2.36_8','p2.36_111','w5.92_14'},
'H06':{'l-4.15_109','l-12.1_42','l-9.57_62','w6.12_50','w6.12_56','w6.12_61','w6.12_69','w6.12_76'},
'C09':{'l-6.96_94','l-10.65_30','l-17.45_37'}}
PIN={
'H03':{'l5.25_32':'ProX','l1.8_43':'HQ7','exit':'VW','l-1.8_52':'VW','arrival0':'ProHan','arrival1':'HS5','p-21.4_48.1':'ProHan','p-21.4_66.3':'HS5'},
'F01':{'l-7.18_35':'ProHan','l-3.62_27':'VW','l-0.05_17':'HS5','l-3.62_55':'JingB','l-31.35_88':'HQ7','l-34.8_62':'VW','l-0.05_125':'U8'},
'H01':{'p12_37.9':'VW','follower':'VW','l-2.8_24':'ProX'},
'H02':{'l-1.82_45':'VW','p2.36_32':'ProHan','p-5.4_29':'ProX'},
'H06':{'pickup':'ProX','l-0.65_49':'HQ7'},
'C09':{'l6.4_39':'ProHan','p10.25_24.6':'HS5','p10.25_54.2':'U8'}}
def departure(x,sign):
 # s away from the stop point along the bus's heading.
 t=(x-(48 if sign>0 else 43))*sign
 w=blend(t,-29,-5)*(1-blend(t,6,33))
 return offset('F01',x,0)-sign*(.488 if sign>0 else 1.020)*w
def hitch(x,lane,sign):
 d=lane+departure(x,sign)
 ang=(0 if sign>0 else pi)+atan2(departure(x+.05,sign)-departure(x-.05,sign),.1)
 p=CAT['Jing18']['pivot']
 return d,ang,x+p*cos(ang),d+p*sin(ang)
def follow(last,position,angle,axle=4.08):
 dx,dy=[b-a for a,b in zip(last,position)]
 # Midpoint integration of the rear axle no-side-slip constraint.
 def delta(r):return (-dx*sin(r)+dy*cos(r))/axle
 return angle+delta(angle+.5*delta(angle))
class World(Base):
 def reset(self):
  survey=self.density=='survey'
  if survey:self.density='normal' if self.code in ('H01','H06') else 'busy'
  super().reset()
  code=self.code
  self.items=[a for a in self.items if a['id'] not in CUT[code] or a['id']=='ego']
  if code=='H01':self.byid['follower']['s']=-5.9
  if code=='F01' and self.density=='busy':
   for j,(d,v) in enumerate([(-42,1.09),(-38,1.13),(-35,1.01),(-25,-1.10)]):
    self.add('bridge'+str(j),PEDS[j],90.6+(-.54 if v>0 else .54),d,v,v,'bridge',5.88)
  if code=='H03':
   for j,(x,d,v) in enumerate([(154,-1.8,-7.9),(180,-5.25,-7.65),(206,-1.8,-8.15)]):
    if j!=1 or self.density=='busy':self.add('arrival'+str(j),'car',x,d,v*.94,v)
  if code=='F01':
   for a in self.items:
    # Shift the initial platoon, keeping the measured lane centres and longitudinal car-following.
    if a['id']=='l-7.18_35':a.update(s=20.,v=8.93,goal=9.46)
    if a['id']=='l-3.62_27':a.update(s=38.,v=9.22,goal=9.56)
    if a['id']=='l-3.62_55':a.update(s=9.,v=8.11,goal=8.6)
    if a['id']=='l-0.05_17':a.update(s=26.,v=8.4,goal=8.84)
  if code=='H03' and self.density=='normal':
   self.add('l-1.8_78','jing-taxi',78,-1.8,-6.8,-7.84)
  if survey:
   self.density='survey'
   if code=='H03':
    # Existing asphalt lot starts at s=20. Stay on either side of the gate, never in the throat.
    for j,x in enumerate([23.38,25.76,37.72]):
     self.add('lot'+str(j),'hatchback',x,-21.18,role='park',z=.135,angle=pi/2)
    self.items=[a for a in self.items if a['id']!='l1.8_43']
    for a in self.items:
     if a['id']=='l5.25_32':a['s']=58.
   if code=='F01':
    self.items=[a for a in self.items if a['id'] not in {'l-31.35_54','l-34.8_62','w-15.7_38','w-18.25_29'}]
   if code=='H06':
    for a in self.items:
     if a['id']=='stationBus':a.update(s=78.,v=5.2)
   if code=='C09':
    self.items=[a for a in self.items if a['id'] not in {'l6.4_65','l-6.96_78','l-3.25_59','l-10.65_89','l-14.1_115'}]
  self.byid={a['id']:a for a in self.items}
  rng=random.Random(str(self.seed)+'/'+code)
  # White/silver/charcoal are more common in the two survey samples.
  paint=['e6e6e2','dcdedb','f0efed','e9eae9','c2c7ca','9da3a7','656a70','41474f','232734','15191f','20252b','272729','1d3553','72242a']
  rng.shuffle(paint)
  cars=[a for a in self.items if a['kind'] in MOTORS and a['id']!='ego']
  for i,a in enumerate(cars):
   key=PIN[code].get(a['id'])
   if a['id'].startswith('lot'):key=('ProX','VW','HQ7')[int(a['id'][-1])]
   if a['kind']=='taxi':key='JingB'
   if a['kind']=='van':key='Wuling'
   if a['kind']=='bus':key='Jing18' if code=='F01' else 'ProBus'
   if a['lane']==-9.57:key='VW'
   a.update(asset=key,plate=i,paint=paint[i%len(paint)])
   if key=='JingB':
    a.update(kind='taxi',paint=rng.choice(['176193','146559','1b518b','19786f','7e3034']))
   if key=='Jing18':
    d,ang,px,py=hitch(a['s'],a['lane'],a['dir'])
    a.update(pin=(px,py),tail=ang)
   if a['id']=='l-3.62_27':a['paint']='eff0ed'
   if a['id']=='l-1.8_52':a['paint']='999fa5'
   if a['id']=='l-7.18_35':a['paint']='46505c'
  ev=('ProHan','ProX','U8')
  quota=round(len(cars)*.18)-sum(a['asset'] in ev for a in cars)
  pool=[a for a in cars if not a['asset']];rng.shuffle(pool)
  # Stratification prevents a few close samples from turning the entire street into EVs.
  pattern=['VW','HQ7','Haval','VW','HS5','HQ7','VW','Wuling','Haval','VW','HQ7']
  rng.shuffle(pattern)
  for j,a in enumerate(pool):
   a['asset']=ev[j%2] if j<quota else pattern[j%len(pattern)]
  for a in cars:
   k=a['asset'];a['box']=CAT[k]['dim']
   a['registration']='green' if k in ev else 'cab' if k=='JingB' else 'bus' if k in ('ProBus','Jing18') else 'blue'
  for j,a in enumerate([a for a in self.items if a['kind']=='person']):
   if j%4 in (0,1,2) or a['role']=='cross':
    k='Lin' if j%2==0 else 'Chen'
    a.update(asset=k,box=CAT[k]['dim'])
    if a['role']=='wait':a['box']=[.58,.72,CAT[k]['dim'][2]]
 def step(self):
  t=self.t;super().step()
  if self.t==t:return
  for a in self.items:
   if 'pin' not in a:continue
   _,ang,x,y=hitch(a['s'],a['lane'],a['dir'])
   a.update(tail=follow(a['pin'],(x,y),a['tail']),pin=(x,y))
 def frame(self):
  out=super().frame()
  e,n=self.site['origin'];f,r=self.site['basis']
  for a in out['actors']:
   rec=self.byid[a['id']]
   if 'asset' not in rec:continue
   a.update(asset=rec['asset'])
   if 'plate' in rec:a.update(paint=rec['paint'],plate=rec['plate'],registration=rec['registration'])
   if 'pin' not in rec:continue
   x=rec['s'];d,ang,px,py=hitch(x,rec['lane'],rec['dir'])
   a.update(sd=[x,d],enu=[e+x*f[0]+d*r[0],n+x*f[1]+d*r[1],0.],yaw=atan2(f[1],f[0])-ang,hinge=math.degrees(rec['tail']-ang),
            joint_sd=[px,py],rear_angle_sd=rec['tail'])
  return out
