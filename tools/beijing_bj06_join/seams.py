"""Static BJ06 asphalt probes at shared boundaries, excluding all preview context."""
import json, math, sys
from pathlib import Path
import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT/'outputs/beijing_local/versions/bj06'
PAIRS = [('shangdi-info','shangdi-five','north','south'),
         ('nanyuan-brt','nanyuan-heyi','south','north'),
         ('fengke','fengtai-abp','west','east')]

def read(path):
    return json.loads(path.read_bytes())

sys.path.insert(0, str(ROOT/'tools'))
from beijing_road_cover import surfaces

def audit(src=SRC, overrides=None):
    overrides = overrides or {}
    result = []
    for a,b,ea,eb in PAIRS:
        left,mask_a = surfaces(overrides.get(a,src/a)/'core')
        right,mask_b = surfaces(overrides.get(b,src/b)/'core')
        mask = sh.union_all([*mask_a.values(),*mask_b.values()])
        def ports(job,edge):
            return [p for p in read(src/job/'ports.json') if p['edge']==edge and p['xy_m'] is not None]
        for p in ports(a,ea):
            q = min(ports(b,eb),key=lambda t:math.dist(t['xy_m'],p['xy_m']))
            xy = math.dist(p['xy_m'],q['xy_m'])
            dz = abs(p['z_m']-q['z_m'])
            angle = abs((p['bearing_deg']-q['bearing_deg']+180)%360-180)
            reverse = a=='fengke'
            if reverse:
                angle = abs(180-angle)
            sides = ('left_curb_xy','right_curb_xy')
            curb = max(math.dist(p[k],q[l]) for k,l in
                       zip(sides, sides[::-1] if reverse else sides))
            theta = math.radians(p['bearing_deg'])
            direction = np.array([math.sin(theta), math.cos(theta)])
            normal = np.array([direction[1],-direction[0]])
            samples = np.array([p['xy_m']+d*direction+w*normal
                                for d in np.arange(-9.95,10,.1) for w in (-1,0,1)])
            hit = sh.intersects_xy(left,*samples.T) | sh.intersects_xy(right,*samples.T)
            hidden = hit & sh.intersects_xy(mask,*samples.T)
            by_job = {job:int(sh.intersects_xy(sh.union_all(list(m.values())),*samples.T).sum())
                      for job,m in ((a,mask_a),(b,mask_b))}
            result.append(dict(pair=[a,b],port=p['id'],xy_m=xy,dz_m=dz,heading_deg=angle,
                               curb_m=curb,samples=len(hit),miss=int((~hit).sum()),
                               apron_hits=int(hidden.sum()),apron_by_job=by_job,
                               first_miss=samples[~hit][:1].tolist(),
                               preliminary=xy<=.2 and dz<=.05 and angle<=2 and curb<=.2 and bool(hit.all() and not hidden.any())))
    return result

if __name__=='__main__':
    rows = audit()
    dst = ROOT/'outputs/beijing_city/bj06/seams.json'
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(rows,indent=2),encoding='utf8')
    for row in rows:
        print(row['port'],row['preliminary'],row['miss'],row['apron_hits'],row['curb_m'],row['first_miss'])
