from r5 import *
from beijing_bj11_traffic import _vehicles
import beijing_polish_audit as q
def run():
    res={}
    for c in DUO:
        prev=None
        for version in ('before','after'):
            core=paths(c,version)[0]
            orig=read(base(c)/'views.json')
            assert orig==read(core.parent/'views.json')
            cars=list(_vehicles(core))
            origin=(-13026.,13978.5) if c=='H01' else (-13498.,15033.33)
            xy,z,body=min(cars,key=lambda a:math.dist(a[0],origin))
            paint=q.markings(core,c,body)
            r=dict(id=[v['id'] for v in orig],center=xy.tolist(),paint=paint,road_gap=read(A/('geometry-'+version+'.json'))[c]['gaps'],other_car_m=round(min(body.distance(v) for _,_,v in cars if v is not body),3))
            if prev:assert prev['center']==r['center'] and prev['paint']==paint
            prev=r
            print(c,version,r['center'],paint,r['road_gap'].get('Route_01'))
            res.setdefault(c,{})[version]=r
    save(A/'lines.json',res)
if __name__=='__main__':run()

