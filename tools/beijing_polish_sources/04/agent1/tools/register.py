from r4 import *
from beijing_bj11_traffic import _vehicles
from shapely.geometry import Point
focus={'H01':['Ref_SD_01_facade','View_N01_SJ_R','View_Q01_H01_R','Portal'],'H03':['View_H03_SJ_R','View_H03_SJ_F','EastEnd','Forecourt'],'H06':['Test03_Q26_MT_F','Test03_Q26_QH_R','Eval_WS_F'],'C09':['Test03_Q25_KD_F','Test03_Q25_KD_R','Review_Q01_C09_R','Eval_CE_F'],'F01':['Test03_Q25_BR_F','Test03_Q25_BR_R','Eval_SG_F','Review_Q01_F01_F'],'H02':['Test_Q06_GL_F','Test_Q06_GL_R','Ref_SD_03_facade','Test03_Q36_RC_F']}
seq={
'H01':([-13010.56,13950],(-.43367,1),[(0,[-13,4,28,47],-30,17), (6,[62,34,3,-19],-148,51)]),
'H03':([-13866.44,15596.41],(177.94,54.87),[(0,[38,72,106,139],28,59),(5,[168,134,102,70],149,121)]),
'H02':([-13179.417,14322.060],(134.229,61.014),[(-1.65,[11,42,75,104],24,28),(1.65,[127,101,72,41],153,94)]),
'H06':([-12804,14282],(-.592,1),[(-7,[-55,-25,9,45],-47,-34),(7,[78,41,5,-27],-134,56)]),
'C09':([-1370.8,6653.1],(.6239,.7815),[(-5.65,[-23,3,36,67],-35,-8),(6.0,[85,58,30,4],-145,47)]),
'F01':([-5173.95,-10617.2],(-.0402,1),[(-17.3,[5,33,69,103],14,49),(17.9,[135,103,74,36],163,92)])}
main={};flows={};holds={};photos={};audit={}
for c,job in JOBS.items():
 cars=list(_vehicles(base(c)/'core'))
 vs=read(U/'cameras.json')[c] if c in DUO else read(B/(c+'.json'))['views']+read(B/'added.json')[c]
 vs=[v for v in vs if not v.get('held')]
 dic={v['id']:v for v in vs}
 registered=read(base(c)/'views.json')
 for v in registered:
    if v['id'] not in dic:dic[v['id']]=v
 def normal(v):return dict(v,job=job,sun=161.,alt=29.,ev=0.,traffic_s=0.)
 def gap(pt):return min(f.distance(Point(pt[:2])) for _,z,f in cars if abs(z)<1.)
 main[c]=[normal(v) for v in dic.values()]
 assert set(focus[c])<=set(dic)
 photos[c]={}
 if c in DUO:
    for v in read(U/'manifest.json')['views']:
        if v['code']==c and v.get('photo'):
            pic=(U/unquote(v['photo'])).resolve()
            assert sha(pic)==v['photo_sha256']
            photos[c][v['id']]=[dic[v['id']]['reference'],str(pic)]
 else:
    pool={x['ref']:x['pic'] for x in read(B/(c+'.json'))['photos'].values()}
    pool.update({k:v['pic'] for k,v in read(B/'evidence.json').items() if 'pic' in v})
    for v in vs:
        if v.get('reference'):photos[c][v['id']]=[v['reference'],pool[v['reference']]]
 o,u,sets=seq[c];theta=math.atan2(u[1],u[0]);tx=math.cos(theta);ty=math.sin(theta)
 flows[c]=[];holds[c]=[]
 def road(st,lat):
    return [round(o[0]+tx*st-ty*lat,3),round(o[1]+ty*st+tx*lat,3),1.88]
 old=[x['eye'] for x in vs+registered]
 for index,(lat,ss,aim,secret) in enumerate(sets):
    for pos,num in enumerate(ss+[secret]):
        blind=pos==4
        pt=next(z for det in [0,3,-3,6,-6,9,-9,12,-12] if gap(z:=road(num+det,lat))>1.35 and (not blind or min(math.dist(z[:2],q[:2]) for q in old)>3))
        old.append(pt)
        ang=theta+math.radians(aim if not blind else aim*0.76+(0 if index==0 else (-43 if aim<0 else 43)))
        v=normal(dict(id=('Blind04_' if blind else 'Run04_')+('FR'[index])+str(pos+1),eye=pt,target=[round(pt[0]+45*math.cos(ang),3),round(pt[1]+45*math.sin(ang),3),6.25 if c in ('H03','C09') else 4.16],hfov=86.,frame_wh=[1280,720]))
        (holds if blind else flows)[c].append(v)
 audit[c]={v['id']:round(gap(v['eye']),3) for v in main[c]+flows[c]+holds[c]}
for n,x in [('target',focus),('views',main),('flows',flows),('holdout',holds),('photos',photos),('car-distance',audit)]:
 f=A/(n+'.json')
 if (A/'camera-lock.json').exists():assert read(f)==x,n
 else:save(f,x)
print({c:[len(main[c]),len(photos[c]),len(flows[c]),len(holds[c])] for c in JOBS})

