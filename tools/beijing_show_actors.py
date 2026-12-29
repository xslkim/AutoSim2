"""BJ13 neighbourhood traffic. Run from host Python, not Blender's interpreter.

No changes to the signed sections. One transfer-ready mesh batch per participant,
in source ENU metres, plus trajectories with the exact same identities and styles
for both renderers. Each track is a short local performance, not a navigation AI.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from math import atan2, cos, sin, radians, degrees, pi, tan
import argparse
import json
from pathlib import Path

import numpy as np
import shapely as sh

from beijing_assets import traffic
from beijing_bj11_traffic import _vehicles
from beijing_pack import DistrictIR

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / 'outputs/beijing_local/versions/bj13-final'
OUT = ROOT / 'outputs/beijing_show/BJ13/actors'
CLIP = .75
# Positions below are distances along and to the right of an approved view,
# calibrated against the actual lane centres, kerbs and people in bj13-final.
# The third coordinate is yaw clockwise from the camera, NOT from north.
# "service" cyclists travel on mixed auxiliary roads, "bike" on painted paths.
# Trajectory search never moves a motor vehicle to an arbitrary lateral lane.
PROFILES = {
    'fengke': [
        ('taxi', 16.9,-3.12,1.35), ('suv',34,.78,1.35), ('car',47,-6.16,1.35),
        ('car',58,-2.18,1.35), ('car',31,-14.22,181.35),
        ('bus',49,-20.85,181.35), ('scooter',15.1,9.51,1.35),
        ('bike',26.5,9.89,1.35), ('walk',20,12.27,181), ('walk',22.2,14.05,181),
        ('walk',26.9,13.05,2), ('walk',32,14.56,2), ('walk',42.5,12.45,181),
        ('walk',50,14.3,2), ('walk',53,15.2,5), ('car',31,7.1,1.35),
    ],
    'taiyanggong': [
        ('taxi', 23.8,4.83,-2.45), ('suv',21,-9.31,177.55), ('car',42,-13.52,177.55),
        ('scooter',16.8,10.67,-2.45), ('bike',27.8,10.25,-2.45), ('bike',37,-18.5,177.55),
        ('walk',25,17.54,177.55), ('walk',29.8,18.1,-1), ('walk',34,17.0,-3),
        ('walk',44,16.65,177), ('walk',39,-25.65,177), ('walk',44,-27.1,-2),
        ('walk',56,-25.55,177), ('car',56,-.35,-2.45),
    ],
    'tiancun': [
        ('scooter',17,-13.9,186.7), ('bike',30,-12.5,186.7),
        ('taxi',22.1,-3.06,186.7), ('suv',35,-7,186.7), ('car',50,6.72,6.7),
        ('car',43,-.23,186.7), ('bike',21.6,11.17,6.7), ('scooter',36,13.14,6.7),
        ('walk',23,-17.1,187), ('walk',29,-15.6,6), ('walk',35.2,-17.05,7),
        ('walk',39,-14.6,181), ('walk',22.6,13.91,186), ('walk',29,16.12,187),
        ('walk',31.6,15.13,188), ('walk',38,18.61,7),
    ],
    'nanyuan-brt': [
        ('taxi',22.5,9.34,8.28), ('car',34.5,3.88,8.28),
        ('suv',32,-17.1,188.28), ('bus',52.2,-22.1,188.28),
        ('bike',26.7,17.9,8.28), ('scooter',36.2,19.19,8.28),
        ('walk',31,21.53,7), ('walk',33.1,22.7,8), ('walk',40,22.4,189),
        ('walk',49,24.5,190), ('car',59.5,7.65,8.28),
    ],
    'shangdi-ten': [
        ('taxi',19,-3.17,0), ('suv',32,.09,0), ('car',51,-3.28,0),
        ('car',20,-10.32,180), ('suv',34,-7.03,180), ('car',55,-10.36,180),
        ('scooter',11.3,4.28,0), ('bike',19.8,3.32,0), ('bike',32.2,-14.08,180),
        ('walk',12.3,7.02,180), ('walk',17.8,9,178), ('walk',20,7.05,0),
        ('walk',25,8.1,1), ('walk',33,6.71,180), ('walk',38,-17.88,179),
        ('walk',48,-18.93,0),
    ],
    'fushi-brt': [
        ('taxi',21,.04,0), ('car',50,-4.53,0),
        ('bike',12.8,4.3,0), ('scooter',20.5,3.65,0), ('bike',41.4,4.13,0),
        ('walk',14,6.71,180), ('walk',17.3,8.11,180), ('walk',23,6.8,2),
        ('walk',35,8.16,181), ('walk',42,7.11,180), ('walk',48,8.92,1),
    ],
    'fengtai-abp': [
        ('taxi',31,.41,0), ('suv',18.7,-3.31,180), ('car',42,-3.28,180),
        ('scooter',12.6,4.24,0), ('bike',12.5,-7.11,180), ('walk',12.9,-9.83,180),
        ('walk',15.3,-10.91,180), ('walk',21,-9.6,0), ('walk',12,7.16,180),
        ('walk',17.3,8.5,0), ('walk',26.6,7.13,180), ('walk',31,8.48,181),
        ('walk',38,-9.58,179), ('walk',46,-11.85,0),
    ],
    'jinchan': [
        ('taxi',16.1,-2.01,5.4), ('suv',36,4.14,-4.4), ('car',41,-3.12,-4.5),
        ('scooter',17,10.36,5.5), ('bike',32.5,10.91,5), ('bike',42,11.2,5),
        ('walk',27,17.15,189), ('walk',35.1,19.62,184), ('walk',40,18.27,4),
        ('walk',44,20,2), ('walk',48,18.55,179),
    ],
    'shangdi-five': [
        ('taxi',17.4,.73,.4), ('suv',35,.9,.4), ('car',48.3,.73,.4),
        ('scooter',19.8,4.16,.4), ('bike',30.15,4.51,.4),
        ('walk',13.2,6.86,180), ('walk',18.3,8.45,180), ('walk',21.1,7.4,1),
        ('walk',20.2,-6.13,1), ('walk',27,-7.03,181), ('walk',31.3,6.74,180),
        ('walk',33.3,8.33,179), ('walk',39,-6.81,2),
    ],
    'xingong': [
        ('taxi',17.2,-2.02,-1.74), ('suv',41.5,-18.98,178.26),
        ('car',59,-26.55,178.26), ('car',36.7,-23.05,178.26),
        ('scooter',35.4,2.28,-1.74), ('bike',44,1.03,-1.74),
        ('walk',18.2,10.72,180), ('walk',22.2,12.05,181), ('walk',26.6,10.34,-1),
        ('walk',32,6.96,179), ('walk',41.2,8.01,178), ('walk',47,6.27,0),
        ('walk',35.2,14.38,178), ('walk',40,17.11,0),
    ]
}
# Length, width and roof (including mirrors/helmet). Generous clearance margins
# are intentional because the motion check forbids overlap over a whole clip.
ENVELOPE = {
    'taxi':(4.95,2.34,1.75), 'car':(4.95,2.34,1.70), 'suv':(5.,2.38,1.97),
    'bus':(12.5,3.14,3.75), 'bike':(2.,.94,1.82), 'scooter':(2.,.94,1.82),
    'walk':(1.2,.90,2.05),
}
SPEED = {'taxi':4.65,'suv':4.13,'car':5.15,'bus':4.28,'bike':2.53,'scooter':3.11,'walk':1.12}


def read(p):
    return json.loads(Path(p).read_bytes())


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), 'utf8')


def camera(job):
    name = {'fushi-brt':'Ref_W21_axis', 'fengtai-abp':'Route_01'}.get(job,'Main')
    cam = next(v for v in read(FINAL/job/'views.json') if v['id']==name)
    p, q = cam['eye'], cam['target']
    h = degrees(atan2(q[0]-p[0],q[1]-p[1]))
    x, y, h = {'fushi-brt':(-18070.,1619.30,114.53), 'jinchan':(3217.2,-5051.5,354.)}.get(job,(p[0],p[1],h))
    return dict(id=f'D{list(PROFILES).index(job)+1:02d}',eye=[x,y,1.45],
                target=[x+50*sin(radians(h)), y+50*cos(radians(h)),1.45],hfov=75)


def frame(cam):
    p = np.array(cam['eye'][:2])
    u = np.array(cam['target'][:2])-p
    u = u/np.linalg.norm(u)
    return p, np.array([u,[u[1],-u[0]]])


def sweep(xy, direction, kind, speed):
    l, w, _ = ENVELOPE[kind]
    along = (l/2+speed*CLIP)*direction
    across = w/2*np.array([-direction[1],direction[0]])
    return sh.Polygon([xy+along+across,xy-along+across,xy-along-across,xy+along-across])


def surface(name):
    if name.startswith(('Sidewalk','WalkwayGranite','PlazaGranite','StationPlaza','TransferPlaza','Permeable','PedWalk')):
        return 'walk'
    if name.startswith(('AsphaltBike','BikeLane','BikeRed','SlowBand')):
        return 'cycle'
    if name.startswith(('AsphaltMain','AsphaltBRT','AsphaltService','AsphaltAux','AsphaltInfo','AsphaltSec','AsphaltArterial','AsphaltBranch')):
        return 'road'
    if name.startswith(('PaintWhite','WhiteLine','AmberLine','PaintDivider','YellowLine','BikeOrangeStripe')):
        return 'line'
    return None

class Stage:
    """Intersect projected scene faces with short swept vehicle/body envelopes."""

    def __init__(self, cores, center):
        ground, blocks, bounds = defaultdict(list), [], []
        for path in cores:
            meta = read(path/'section.json')
            names = [m['name'].split('_')[-1] for m in meta['materials']]
            for part in meta['batches']:
                with np.load(path/part['file'], allow_pickle=False) as data:
                    p = data['verts'].reshape(-1,3)[data['loops']]
                    s,n,mat = data['loop_starts'],data['loop_totals'],data['mat_indices']
                lo = np.minimum.reduceat(p,s,axis=0)
                hi = np.maximum.reduceat(p,s,axis=0)
                roi = ((lo[:,:2]<center+98)&(hi[:,:2]>center-98)).all(axis=1)
                if part['name'].endswith(('_road','_street')):
                    flat = roi & (hi[:,2]-lo[:,2]<.002) & (hi[:,2]>=-.003) & (hi[:,2]<=.185)
                    for i in np.flatnonzero(flat):
                        key = surface(names[mat[i]])
                        if key is None or (key=='walk' and hi[i,2]<.09):
                            continue
                        face = sh.Polygon(p[s[i]:s[i]+n[i],:2])
                        if face.is_valid and face.area>1e-7:
                            ground[key,round(float(hi[i,2]),4)].append(face)
                ids = np.flatnonzero(roi & (lo[:,2]<3.95) & (hi[:,2]>.188))
                if not len(ids):
                    continue
                # Small faces are conservatively boxed, long faces use the
                # actual projected convex hull so diagonal kerbs remain clear.
                a,b = lo[ids],hi[ids]
                batch = sh.box(a[:,0]-.001,a[:,1]-.001,b[:,0]+.001,b[:,1]+.001)
                large = np.flatnonzero(np.prod(b[:,:2]-a[:,:2],axis=1)>.08)
                for k in large:
                    i = ids[k]
                    batch[k] = sh.MultiPoint(p[s[i]:s[i]+n[i],:2]).convex_hull
                blocks.append(batch)
                bounds.append(a[:,2])
            for xy,z,body in _vehicles(path):
                if np.linalg.norm(xy-center)<98:
                    blocks.append(np.array([body.buffer(.22)]))
                    bounds.append(np.array([z]))
        self.blocks = sh.STRtree(np.concatenate(blocks) if blocks else [])
        self.zmin = np.concatenate(bounds) if bounds else np.array([])
        self.ground = {key:sh.union_all(v,grid_size=.001) for key,v in ground.items()}
        self.lanes = {key:sh.union_all([p for (k,z),p in self.ground.items() if k==key],grid_size=.001)
                      for key in ('walk','cycle','road','line')}
        self.reserved = []
        for p in self.lanes.values():
            sh.prepare(p)

    def fit(self, kind, body):
        mode = 'walk' if kind=='walk' else 'cycle' if kind in ('bike','scooter') else 'road'
        if mode=='cycle' and not self.lanes['cycle'].covers(body):
            mode = 'road'
        if not self.lanes[mode].covers(body):
            return None
        if kind not in ('bike','scooter','walk'):
            if self.lanes['cycle'].intersects(body) or self.lanes['line'].intersection(body).area>.15:
                return None
        if mode!='walk' and self.lanes['walk'].intersects(body):
            return None
        zvals = [z for (k,z),p in self.ground.items() if k==mode and p.intersects(body)]
        if not zvals or max(zvals)-min(zvals)>.009:
            return None
        z = max(zvals)
        ids = self.blocks.query(body,predicate='intersects')
        if np.any(self.zmin[ids]<z+ENVELOPE[kind][2]):
            return None
        if any(b.intersects(body) for b in self.reserved):
            return None
        return float(z),mode


def plan(job, cam, cores):
    origin, basis = frame(cam)
    stage = Stage(cores,origin)
    tracks, skipped = [], []
    for index,(kind,d,r,a) in enumerate(PROFILES[job]):
        direction = np.array([cos(radians(a)),sin(radians(a))])@basis
        default_speed = SPEED[kind]*(1+.04*((index%5)-2))
        offsets = (0.,1.,-1.,2.5,-2.5,4.1,-4.1,6.2,-6.2,8.4,-8.4)
        lateral = (0.,.6,-.6,1.2,-1.2) if kind=='walk' else (0.,.22,-.22)
        def choose():
            for ratio in (1,.64,.4):
                speed = default_speed*ratio
                for step in offsets:
                    for shift in lateral:
                        xy = origin+np.array([d,r+shift])@basis+step*direction
                        fwd,right = (xy-origin)@basis.T
                        if fwd<9 or abs(right)+.25>fwd*tan(radians(cam['hfov']/2)):
                            continue
                        if fwd<14 and abs(right)<2.05:
                            continue
                        body = sweep(xy,direction,kind,speed)
                        if body.distance(sh.Point(origin))<6.2:
                            continue
                        fit = stage.fit(kind,body)
                        if fit is None:
                            continue
                        z,mode = fit
                        stage.reserved.append(body)
                        return dict(id=f"Show_{job.replace('-','_')}_{index:02d}_{kind}",
                                    kind=kind, position=[*xy.tolist(),z], velocity=[*(speed*direction).tolist(),0.],
                                    yaw_rad=atan2(direction[1],direction[0]), style=index+list(PROFILES).index(job)*17,
                                    surface=mode, camera_xy=[round(fwd,3),round(right,3)])
            return None
        result = choose()
        if result is None:
            skipped.append(dict(kind=kind,d=d,r=r))
        else:
            tracks.append(result)
    return dict(job=job, camera=cam, tracks=tracks, rejected=skipped, seconds=[-CLIP,CLIP],
                space='ENU, metres, seconds, +X east. yaw CCW from east. pose(t) = position + velocity*t.')


def actor(ir, m, row, t):
    idx = row['style']
    kind = row['kind']
    xyz = np.asarray(row['position'])+np.asarray(row['velocity'])*t
    obj = ir.batch(row['id']).child(tuple(xyz),row['yaw_rad'])
    coat = m[('clay','sky_shirt','sand','olive','sage','cotton','ink','denim')[idx%8]]
    if kind=='walk':
        trousers = m[('denim','ink','ash','slate')[idx%4]]
        phase = idx*1.7217+t*2*pi*np.linalg.norm(row['velocity'])/1.03
        traffic.pedestrian(obj,m,coat,trousers,index=idx,stride=.191*sin(phase),winter=idx%4!=0)
    elif kind in ('bike','scooter'):
        paint = m[('blue','sun','red','navy_bus','pearl','maroon')[idx%6]]
        traffic.cycle(obj,m,paint,electric=kind=='scooter',rider=coat,basket=idx%3!=0)
    elif kind=='bus':
        traffic.bus(obj,m,m['navy_bus'],m['bone'],m['blue'])
    else:
        paint = m[('pearl','champagne','maroon','slate','silver_warm','charcoal_car','blue')[idx%7]]
        cab = kind=='taxi'
        traffic.car(obj,m,m['navy_bus' if idx%2 else 'blue'] if cab else paint,
                    tall=kind=='suv',taxi_gold=m['sun'] if cab else None)
        if cab and row['id']=='Show_taiyanggong_00_taxi':
            # The local close-up car gets its own fictitious street fleet details.
            b = obj.child((0,0,0),pi/2)
            navy=ir.mat('CabLetter','#132a4a','paint',.31,.14)
            chrome=ir.mat('CabBright','#c6c9c2','metal',.2,.72)
            ice=ir.mat('CabWhite','#eef2ee','paint',.29,.1)
            for d in (-1,1):
                b.box((d*.907,.015,.653),(.004,1.85,.013),navy)
                b.box((d*.907,.019,.276),(.005,1.845,.012),chrome)
                b.text_3d('京城出租',(d*.909,-.20,.491),.098,navy,local_yaw=d*pi/2,max_width=.63,depth=.002)
                b.text_3d('BEIJING TAXI',(d*.909,-.20,.391),.042,navy,local_yaw=d*pi/2,max_width=.5,depth=.002)
                b.text_3d('013',(d*.909,.66,.474),.094,navy,local_yaw=d*pi/2,max_width=.28,depth=.002)
                b.box((0.,.077+d*.104,1.53),(.329,.015,.092),navy)
                b.text_3d('TAXI',(0.,.077+d*.115,1.53),.065,ice,local_yaw=pi if d>0 else 0,max_width=.26,depth=.002)
            b.box((0.,2.344,.496),(.449,.01,.148),navy)
            b.text_3d('京B·S0130',(0.,2.352,.496),.081,ice,local_yaw=pi,max_width=.401,depth=.002)
            b.box((0.,2.287,.81),(.31,.011,.026),chrome)
            # Seated silhouette behind the windscreen, facing local -Y.
            b.cylinder((.385,-.235,.73),(.385,-.205,1.075),.135,m['denim'],16,.176)
            b.cylinder((.385,-.233,1.07),(.385,-.27,1.17),.065,m['skin'],12)
            traffic._shell(b.child((.385,-.27,0)),m['skin'],(
                (1.117,.055,-.082,.036,.032),(1.186,.087,-.102,.076,.063),
                (1.275,.087,-.086,.10,.062),(1.304,.064,-.044,.073,.04)))
            traffic._shell(b.child((.385,-.27,0)),m['hair'],(
                (1.19,.084,.027,.104,.033),(1.259,.092,-.094,.113,.047),
                (1.308,.078,-.073,.083,.047),(1.331,.04,-.046,.049,.029)))
            for side in (-1,1):
                j=.385+side*.175
                b.cylinder((j,-.22,1.05),(j,-.354,.90),.059,m['denim'],12,.048)
                b.cylinder((j,-.354,.90),(j,-.59,1.023),.047,m['denim'],12,.036)
                b.cylinder((j,-.59,1.023),(j,-.654,1.03),.038,m['skin'],12)
                b.box((.56*side,2.338,.753),(.28,.012,.014),m['tail_led'])
                b.box((.578*side,2.338,.722),(.219,.012,.013),m['lamp'])


def sample_tracks(out_dir, data, time_s=0.):
    """Bake another time sample into a separate section using the original tracks."""
    if not data['seconds'][0]<=time_s<=data['seconds'][1]:
        raise ValueError('Outside swept clip interval')
    ir = DistrictIR('Show_'+data['job'].replace('-','_'))
    m = traffic.palette(ir,'BJShow_T_')
    for row in data['tracks']:
        actor(ir,m,row,time_s)
    ir.stats.update(time_s=time_s, participants=len(data['tracks']))
    stats = ir.write_section(Path(out_dir))
    save(Path(out_dir)/'tracks.json',data)
    return stats


def write_actors(out_dir, cameras, cores, time_s=0.):
    """One job-specific driving camera and a list of its core section directories."""
    cores = [Path(p) for p in cores]
    job = cores[0].parent.name
    if job not in PROFILES or len(cameras)!=1:
        raise ValueError('Expected one matching driving camera and registered BJ13 job')
    cam = cameras[0]
    origin,basis = frame(cam)
    p,r = frame(camera(job))
    if np.linalg.norm(origin-p)>.25 or np.linalg.norm(basis-r)>.03:
        raise ValueError('Camera moved away from inspected route')
    data = plan(job,cam,cores)
    if not data['tracks']:
        raise ValueError('No feasible traffic for '+job)
    stats = sample_tracks(Path(out_dir),data,time_s)
    return dict(job=job, counts=dict(Counter(t['kind'] for t in data['tracks'])),
                camera=cam['id'],rejected=len(data['rejected']), **stats)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('jobs',nargs='*')
    ap.add_argument('--out',type=Path,default=OUT)
    ap.add_argument('--seconds',type=float,default=0.)
    args = ap.parse_args()
    reports = {}
    for job in args.jobs or PROFILES:
        result = write_actors(args.out/job,[camera(job)],[FINAL/job/'core'],args.seconds)
        reports[job] = result
        print(job,result['counts'],'skipped',result['rejected'],flush=True)
    save(args.out/'summary.json',dict(jobs=reports,
        participants=sum(r['participants'] for r in reports.values()),
        seconds=[-CLIP,CLIP], replay='sample_tracks(out_dir, read(path_to_tracks_json), time_s)',
        checks='Swept envelopes over complete interval vs core scene faces, stock vehicle footprints, other actors and flat supporting surfaces.',
        limits='Short local performances. Does not animate pre-existing traffic, run pathfinding, check hidden camera occlusions or certify UE physics.'))


if __name__=='__main__':
    main()
