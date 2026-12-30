"""Validate both current physical street assemblies and independent evidence."""
from beijing_polish03 import *
import beijing_polish_long as w
import beijing_polish_audit as q
from beijing_bj11_traffic import _vehicles
from shapely.geometry import Point
import collections
import hashlib
from PIL import Image
import json

def geometry():
    report={}
    for c,job in JOBS.items():
        data=p.read(A/(c+'.json'))
        stat={}
        for ver in ('before','after'):
            base=CPU/ver/job
            aux=data['versions'][ver]
            assert all(p.sha(base/k)==v for k,v in {**aux['stable'],**aux['changed']}.items())
            assert all(p.sha(m.VERSION/job/k)==v for k,v in aux['stable'].items())
            cars=list(_vehicles(base/'core'))
            gaps={v['id']:round(min((body.distance(Point(v['eye'][:2])) for _,z,body in cars if abs(z)<1),default=999),3) for v in data['views']}
            res=dict(camera_gap=gaps,cars=q.bj13.driving(m.read(base/'assignment.json'),base),
                    view=q.beijing_view_checks.check(base),traffic=q.traffic.check(job,base))
            stat[ver]=res
            print(c,ver,'gap',[(k,v) for k,v in gaps.items() if v<.35],'tests',[(k,str(x['issues'])[:200]) for k,x in res.items() if 'issues' in x],flush=True)
        assert stat['before']['camera_gap']==stat['after']['camera_gap']
        report[c]=stat
    p.save(A/'physical.json',report)

def evidence():
    report={}
    allrows=[]
    for role in (5,6):
        for num in (2,3):
            valid=(w.captured(role,True) if num==3 else w.r.capture(role,True))
            assert not valid['issues'],valid
            folder=m.INPUT/'polish'/f'0{num}-agent{role}'
            for row in m.rows(folder/'manifest.csv')[1]:
                if row['status']=='ok':allrows.append((folder,row))
                if num==3:report[row['shot']]=dict(job=row['job'],status=row['status'],source=row['source'] if row['status']=='reuse' else None)
    seen=set()
    pano=set()
    for folder,row in allrows:
        f=folder/row['file']
        with Image.open(f) as im:h=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
        assert row['panoid'] not in pano and h not in seen
        pano.add(row['panoid']);seen.add(h)
        key=row['shot']
        if key in report:report[key].update(pic=str(f),sha256=p.sha(f),date=row['capture_date'])
    for c,j in JOBS.items():
        data=p.read(A/(c+'.json'))
        used={v['ref'] for v in data['photos'].values()}
        for k,v in report.items():
            if v['job']==j:v['matched']=k in used
    print('Evidence',len(report),collections.Counter(r['status'] for r in report.values()),'02/03 unique',len(seen))
    p.save(A/'evidence.json',report)
if __name__=='__main__':
    geometry()
    evidence()

