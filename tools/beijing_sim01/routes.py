"""Seeded layouts in metres. Run04_F1 is s=0, d=0. Positive d is right.
The two profiles specify individual slots. Never add or remove agents mid-shot."""
from math import pi
from traffic import CARS,PEDS
def populate(w):
 a=w.add
 busy=w.density=='busy'
 c=w.code
 def stream(d,speed,base,extra=()):
  for row in list(base)+(list(extra) if busy else []):
   s,model=(row,'car') if isinstance(row,(int,float)) else row
   goal=speed*w.rng.uniform(.96,1.04)
   a(f'l{d}_{s}',model,s,d,goal*.87,goal)
 def parked(d,ss,angle=0,z=0,bikes=False):
  for i,s in enumerate(ss):
   m=(['delivery-scooter','city-bicycle','delivery-scooter'][i%3] if bikes else CARS[(i+int(abs(d)))%4])
   a(f'p{d}_{s}',m,s,d,role='park',z=z,angle=angle)
 def ppl(d,ss,v=0,z=.15,face=-pi/2):
  for i,s in enumerate(ss):
   vel=v*(1+.025*(i%3))
   a(f'w{d}_{s}',PEDS[(i+int(abs(s)))%4],s,d,vel,vel,'walk' if v else 'wait',z,face+.23*(i%3))
 def ego(s,d,v,goal,back):
  a('ego','family-sedan',s,d,v,goal)
  a('follower','hatchback',back,d,v*.98,goal*1.05)
 if c=='H03':
  ego(-7,1.8,6.65,9.2,-21.8)
  stream(1.8,8.2,[43],[(71,'suv')])
  stream(5.25,7.65,[(32,'suv'),86],[(4,'estate-car'),60,(111,'delivery-van')])
  stream(-1.8,-8.4,[52,111],[39,(78,'jing-taxi'),135])
  stream(-5.25,-7.1,[103],[128])
  stream(8.65,4.8,[(27,'courier'),(68,'commuter')],[(7,'commuter'),(47,'courier')])
  stream(-8.65,-4.15,[(83,'commuter')],[(108,'courier')])
  a('zebra','casual-walker',19.7,4.9,1.45,1.45,'cross')
  a('exit','hatchback',32.55,-14.4,1.25,3.15,'exit',sign=-1)
  parked(-21.4,[40.3,42.9,45.5,48.1,50.7,55.9,58.5,63.7,66.3,71.5,76.7,79.3,89.7,92.3,102.7]+([53.3,68.9,84.5,97.5,108] if busy else []),pi/2,.135)
  parked(-15.06,[39,42,46.4,49,53.9,118,120.2,123.6,131,136]+([44.2,51.5,56.2,65,67.6,70.1,126.1] if busy else []),-.16,.146,True)
  parked(14.7,[8.6,10.1,11.55,13.1],1.5,.146,True)
  ppl(-13.73,[44,67]+([55,90] if busy else []),1.16,.146)
  ppl(14.2,[42,62]+([36,72] if busy else []),-1.12,.146)
  ppl(-13.25,[15.7,17.5],0,.146)
 elif c=='F01':
  ego(-4,-7.18,9.2,9.7,-24)
  stream(-7.18,10.25,[(35,'family-sedan')],[74])
  stream(-3.62,9.4,[(27,'estate-car'),93],[5,(55,'jing-taxi'),139])
  stream(-.05,8.6,[(52,'suv')],[(17,'hatchback'),(85,'delivery-van'),125])
  stream(-31.35,-9.8,[88,157] if busy else [88,119,157],[54,119,187])
  stream(-34.8,-10.3,[62,143] if busy else [62,104,143],[104,178])
  stream(-38.3,-8.8,[(111,'delivery-van')],[72,168])
  a('brtN','city-bus',20,-12.16,6.7,8.4,station=(48,4.0))
  a('brtS','city-bus',92,-22.85,-7.2,-8.2,station=(43,5.0))
  stream(7.24,4.1,[(36,'courier'),(69,'commuter')],[(12,'commuter'),(92,'courier')])
  parked(9.87,[44,46.5,52.5,55],0,.15,True)
  ppl(-15.7,[26,38,43,56]+([32,40,48,54,61] if busy else []),0,.36,pi/2)
  ppl(-18.25,[29,46,34,37,51] if busy else [29],0,.36)
  ppl(10.55,[17,69.5],.96)
  ppl(11.74,[34,86]+([88,91] if busy else []))
  # Bridge passers-by in the street-photo time slice, clear of both flights.
  if not busy:
   for j,(d,v) in enumerate([(-42,1.09),(-38,1.13),(-35,1.01),(-25,-1.10)]):
    a('bridge'+str(j),PEDS[j],90.6+(-.54 if v>0 else .54),d,v,v,'bridge',5.88)
 elif c=='H01':
  ego(4,.75,6.9,7.7,-7.5)
  stream(-2.8,6.7,[24],[7,45])
  stream(-6.24,7.1,[36],[(17,'jing-taxi')])
  stream(-17.25,-6.6,[41],[14,60])
  stream(-20.68,-6.5,[24],[49])
  stream(-24.15,-7.6,[57],[34])
  stream(4,3.9,[(16,'commuter')],[(31,'courier')])
  a('bay','city-bus',-10,-27.2,role='park',angle=pi)
  ppl(7.35,[15,17,20,24] if busy else [16,21],0,.157)
  ppl(9.3,[22,26],1.09)
  ppl(-31.26,[16])
  parked(12,[37.9],pi/2,.15)
 elif c=='H02':
  # Single eastbound through arrow and parallel bays. No westbound replay.
  ego(17,-1.82,6.3,7.65,4)
  stream(-1.82,7.5,[45,102],[74])
  stream(.28,4.6,[(34,'courier')],[(57,'commuter')])
  parked(-5.4,[16.8,22.8,29,91.7,104.4] if busy else [22.8,91.7])
  parked(2.36,[8,20,32,44,56,99,111] if busy else [20,44,111])
  parked(-20.1,[45.2,48.6],pi/2,.14)
  ppl(5.92,[20,29]+([14,103] if busy else []),0.84)
  ppl(-9.42,[21,62,86],1.06)
 elif c=='H06':
  ego(18,-.65,7.8,8.6,1)
  stream(-.65,8,[49],[87])
  stream(-4.15,8.3,[(73,'jing-taxi')],[32,109])
  a('pickup','suv',37,3.02,4.5,6.4,station=(61,4))
  a('taxi','jing-taxi',81,3.02,0,6.6,station=(81,5))
  a('stationBus','city-bus',111,-15.25,-6.8,-7.4,station=(66,4.4))
  stream(-12.1,-8.1,[74,146],[42,108])
  stream(-9.57,-7.85,[99],[62,133])
  stream(-18.04,-4.3,[(78,'courier')],[(47,'commuter')])
  ppl(6.12,[53,58,65,72]+([50,56,61,63,69,76] if busy else []))
  ppl(8.76,[34,52,77,104]+([44,64,89,116] if busy else []),1.23,.145)
  ppl(10.73,[58,79,95]+([48,64,91,121] if busy else []),-1.08,.145)
  ppl(14,[46,61,86,112]+([51,57,69,82,101] if busy else []),1.15,.145)
  parked(-20.52,[-2,0,2,4],1.57,.15,True)
 elif c=='C09':
  ego(8,6.4,5.9,7.4,-5)
  stream(6.4,6.85,[39,95],[65,110])
  stream(-3.25,8.2,[32,88],[59,107])
  stream(-6.96,8.95,[51,105],[(24,'jing-taxi'),78,94])
  stream(-10.65,-8.45,[55,116],[30,89])
  stream(-14.1,-8.25,[84],[61,115])
  stream(-17.45,-7.2,[68,102],[37])
  stream(-23.35,-5.5,[(96,'courier')],[(58,'commuter')])
  parked(10.25,[11,17.2,24.6,31.2,37.6,47.8,54.2,60.6,67.2,74,80.6]+([86.7] if busy else []))
  parked(-26,[29,39,49,61,75],pi)
  ppl(12.48,[22,42,74]+([28,54,83] if busy else [78,83]),1.13)
  ppl(-29.55,[75,110],-1.15)
  parked(14.07,[81,83.3,85.6,87.9,90.2,92.5,94.8,97.1],-.12,.15,True)
 else:raise ValueError(c)
 if w.reverse:
  # Reverse approach uses a legal opposing lane participant where available.
  rev=min((a for a in w.items if a['dir']==-1 and a['kind']=='car' and a['role']=='flow'),key=lambda a:abs(a['s']-100),default=None)
  if not rev:raise ValueError('No opposing lane')
  old=next(a for a in w.items if a['id']=='ego')
  old['id'],rev['id']='outbound','ego'
