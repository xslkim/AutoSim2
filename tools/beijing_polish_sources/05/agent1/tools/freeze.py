from r5 import *
import numpy as np
from beijing_bj11_traffic import _vehicles
from shapely.geometry import Point
def lock(f,x):
    if f.exists():assert read(f)==x,f
    else:save(f,x)
def upstream():
    seeds=read(DIS/'seeds.json')
    assert sha(PRE/'verified.json')==seeds['manifest']
    h=read(PRE/'verified.json')['sha256']
    for f,v in h.items():assert sha(PRE/f)==v,f
    for c,j in JOBS.items():
        if c in DUO:
            for f,v in seeds[c]['layer'].items():assert sha(ROOT/f)==v
        else: assert sha(ROOT/seeds[c]['source'])==seeds[c]['sha256']
    print('verified upstream',len(h))
def zero():
    result={}
    for name,orig in [('before','after'),('union-before','union')]:
        source=OLDCPU/orig;dst=p.local(CPU/name)
        if not dst.exists():shutil.copytree(source,dst)
        for f in source.rglob('*'):
            if f.is_file() and f.suffix in ('.json','.npz'):assert sha(f)==sha(dst/f.relative_to(source)),str(f)
        for f in source.rglob('section.json'):
            d=read(f);other=read(dst/f.relative_to(source));assert d==other
            for b in d['batches']:
                npz=f.parent/b['file']
                with np.load(npz) as a,np.load(dst/npz.relative_to(source)) as y:
                    assert all(np.array_equal(a[k],y[k]) for k in a.files)
                result[key(npz)]=[b['num_faces'],b['num_verts'] if 'num_verts' in b else len(a.files),len(d['materials']),sha(npz)]
    lock(A/'zero.json',result)
    print('same batches',len(result))
def cams():
    for x in ('views','flows','target','more-targets','evidence-extra','safe','supplement','supp-photos','photos'):
        f=PRE/(x+'.json')
        if not (A/f.name).exists():shutil.copyfile(f,p.local(A/f.name))
        assert sha(f)==sha(A/f.name)
    holds={};reserve={}
    for c in JOBS:
        vehicles=[b for _,z,b in _vehicles(base(c)/'core')if abs(z)<1]
        flow=read(A/'flows.json')[c]
        old=[x['eye']for x in views(c)+flow+read(PRE/'holdout.json')[c]+read(A/'evidence-extra.json').get(c,[])]
        for site in ([read(U/'cameras.json')[c]]if c in DUO else [read(B/(c+'.json'))['views']]):
            old.extend(x['eye'] for x in site)
        holds[c]=[];reserve[c]=[]
        for letter,rows in [('F',flow[:4]),('R',flow[4:])]:
            for bank,suffix in [(holds,'Hold05'),(reserve,'Spare05')]:
                for j in (1,0,2):
                    row=rows[j];a=np.array(row['eye']);b=np.array(rows[j+1]['eye'])
                    cand=[(a+t*(b-a)).round(3).tolist() for t in (.49,.62,.39,.29,.71,.2,.8)]
                    pt=next((w for w in cand if min(math.dist(w[:2],q[:2])for q in old)>3.5 and min(g.distance(Point(w[:2]))for g in vehicles)>1.95),None)
                    if pt:break
                assert pt,c
                old.append(pt)
                dx,dy,dz=np.array(row['target'])-a
                d=math.radians((1 if letter=='R' else -1)*(7 if bank is holds else -6))
                t=[pt[0]+dx*math.cos(d)-dy*math.sin(d),pt[1]+dy*math.cos(d)+dx*math.sin(d),pt[2]+dz]
                bank[c].append(dict(row,id=suffix+'_'+letter,eye=pt,target=np.round(t,3).tolist()))
    lock(A/'reserve.json',reserve);lock(A/'holdout.json',holds)
    files=['reserve','holdout','flows','views','safe','target','more-targets','supplement','supp-photos','photos','evidence-extra']
    lock(A/'lock.json',{k:sha(A/(k+'.json')) for k in files})
    print('locked independent 12+12, registered',sum(len(read(base(c)/'views.json')) for c in JOBS))
if __name__=='__main__':
    zero();cams();upstream()

