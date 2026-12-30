"""Map the actual BJ13 short performances to library models in ENU metres. No lane changes or added participants."""
from pathlib import Path
import math,json,hashlib,itertools,collections
D=Path(__file__).resolve().parent
ROOT=D.parents[4]
SRC=ROOT/'outputs/beijing_show/BJ13/actors'
JOBS={'H03':'shangdi-ten','H02':'shangdi-five','C09':'taiyanggong','F01':'nanyuan-brt'}
slots={'car':['family-sedan','estate-car','hatchback'],'taxi':['jing-taxi'],'suv':['suv'],'bike':['commuter'],'scooter':['courier'],'walk':['casual-walker','hiker','dog-walker']}
read=lambda p:json.loads(p.read_bytes())
def sample(row,t):
 if not -.75<=t<=.75:raise ValueError('outside the validated short track')
 return [p+v*t for p,v in zip(row['position'],row['velocity'])]
def axes(a):
 c=math.cos(a);s=math.sin(a);return ((c,s),(-s,c))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def interval(a,b):
 # Continuous separating-axis test. Orientation is constant on the existing straight clips.
 u=axes(a['yaw_rad']);v=axes(b['yaw_rad']);lo=-.75;hi=.75
 for sep in u+v:
  reach=sum(abs(dot(d,sep))*extent*.5 for r,p in [(a,u),(b,v)] for d,extent in zip(p,r['size']))
  delta=dot(sep,[x-y for x,y in zip(a['position'],b['position'])])
  speed=dot(sep,[x-y for x,y in zip(a['velocity'],b['velocity'])])
  if abs(speed)<1.e-7:
   if abs(delta)>=reach:return None
  else:
   start,end=sorted([(-reach-delta)/speed,(reach-delta)/speed])
   lo=max(lo,start);hi=min(hi,end)
   if lo>=hi:return None
 return lo,hi
def run():
 performances={}
 records={i['id']:i for i in read(D/'library.json')}
 for code,s in JOBS.items():
  p=SRC/s/'tracks.json';data=read(p)
  assert data['seconds']==[-.75,.75]
  for row in data['tracks']:
   kind=row['kind'];pool=slots[kind];id=pool[row['style']%len(pool)];r=records[id]
   assert r['fit'] and kind==r['kind']
   sp=math.hypot(*row['velocity'])
   assert dot(axes(row['yaw_rad'])[0],row['velocity'])/sp>.99999
   # Centre actual swept footprint, including mirrors, rider, and walking extrema.
   row.update(asset=id,speed_mps=sp,files=[v['file']for v in r['lods']],size=r['dim'])
   row['stops']=[sample(row,t)for t in (-.75,0,.75)]
   row['length_m']=round(sp*1.5,4)
   row['revolutions']=[round(sp*1.5/(2*math.pi*w[1]),5)for w in r['lods'][0]['wheels']]
  hits=[(a['id'],b['id'],t) for a,b in itertools.combinations(data['tracks'],2)if(t:=interval(a,b))]
  data.update(continuous_xy_overlaps=hits,source=str(p.relative_to(ROOT)),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),code=code)
  (D/'tracks').mkdir(exist_ok=True)
  (D/'tracks'/(code+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
  performances[code]=data
  print(code,len(data['tracks']),collections.Counter(x['kind']for x in data['tracks']),hits)
 (D/'tracks.js').write_text('window.perfs='+json.dumps(performances,ensure_ascii=False)+';','utf8')
if __name__=='__main__':run()
