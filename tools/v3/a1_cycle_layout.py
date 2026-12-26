"""Rebuild the A1 rack in an isolated folder. Does not touch any live UE package or day IR."""
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from autosim2.citygen.districts.beijing_assets import street_life as street
from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.schema import ActorSpec, CityIRScene, CameraSpec, CustomMeshSpec, MaterialSpec

FOLDER = ROOT/'outputs/v3/r02/cycle'
ASSET = ROOT/'assets/street/A1-cycle-v01'
GROUP = 'bj:bikes:forecourt_a1_flank'
LEVEL = .16
GAP = .78
STOP = .81
COUNT = 10
ROW = street.ST_BRG
ORIGIN = street._st_point(-46,22.8)
LENGTH = COUNT*GAP+.6
C = street._line_point(ORIGIN,ROW,(COUNT-1)*GAP/2)


def parking(mb):
    """Use in place of the old Group A call, retaining white paint and moving the stop."""
    for side in (-1,1):
        e,n=street._line_point(C,ROW,0,side*.975)
        mb.add_box(e,n,LEVEL,LENGTH,.08,.004,'road_marking_white',bearing_deg=ROW)
        e,n=street._line_point(C,ROW,side*LENGTH/2)
        mb.add_box(e,n,LEVEL,.08,1.95,.004,'road_marking_white',bearing_deg=ROW)
    e,n=street._line_point(C,ROW,0,STOP)
    mb.add_box(e,n,LEVEL-.01,LENGTH-.3,.08,.06,'metal_silver_clad',bearing_deg=ROW)


def positions():
    # Observe the actual existing generator in memory, including randomised skipped slots.
    points=[]
    def collect(mb,bike_id,cx,cy,z_surface,bearing_deg,frame_mat):
        rng=street.random.Random(street._stable_seed(bike_id))
        heading=bearing_deg+rng.uniform(-5.5,5.5)
        points.append((bike_id, cx,cy,z_surface,heading,frame_mat))
    with patch.object(street,'_add_parked_bicycle',collect):
        street._add_bike_parking_rack_group(MeshBuilder('dry_run'),GROUP,ORIGIN,ROW,ROW+90,
                                            LEVEL,COUNT,GAP)
    return points


def read_obj(path):
    lines=path.read_text('utf8').splitlines()
    vertices=np.array([[float(c)/100 for c in x.split()[1:]] for x in lines if x.startswith('v ')])
    slots=[x.split()[1] for x in lines if x.startswith('usemtl ')]
    triangles=sum(x.startswith('f ') for x in lines)
    return vertices,slots,triangles


def compile_group():
    FOLDER.mkdir(exist_ok=True,parents=True)
    spec=json.loads((ASSET/'model.json').read_text('utf8'))
    scene=CityIRScene('beijing','yizhuang_ronghua_01','CycleCheck',
                      {'lat':39.79245,'lon':116.50573},[1000,1000])
    scene.cameras=[CameraSpec(id='probe')]
    scene.materials={name:MaterialSpec(**props) for name,props in spec['materials'].items()}
    scene.materials.update(cycle_teal=MaterialSpec([.023,.687,.724],.26,.28),
                           cycle_slate=MaterialSpec([.216,.287,.363],.26,.28))
    shapes={}
    for level,record in enumerate(spec['lod']):
        path=ASSET/(record['mesh']+'.obj')
        v,slots,tri=read_obj(path)
        assert set(slots)==set(spec['materials']) and tri==record['triangles']
        assert np.allclose(v.min(0),record['min_m'],atol=1e-5)
        assert np.allclose(v.max(0),record['max_m'],atol=1e-5)
        assert all(abs(v[np.abs(v[:,0]-x)<.05,2].min())<1e-6 for x in (-.54,.54))
        shapes[level]=v
        scene.custom_meshes.append(CustomMeshSpec(record['mesh'],str(path.resolve()),'prop',materials=slots))
    current=positions()
    shades={'bike_yellow':'cycle_frame','bike_cyan':'cycle_teal','metal_dark':'cycle_slate'}
    extents=[]
    offsets=[]
    fwd=np.array(street.bearing_unit_en(ROW))
    side=np.array(street.bearing_right_en(ROW))
    for i,(key,e,n,z,brg,m) in enumerate(current):
        rel=np.array([e,n])-C
        u,w=float(rel@fwd),float(rel@side)
        a=math.radians(brg-ROW)
        angle=math.degrees(a)
        # Blender model axes in row space, +Y is local left.
        x,y,h=np.concatenate(list(shapes.values())).T
        along=u+x*math.cos(a)+y*math.sin(a)
        depth=w+x*math.sin(a)-y*math.cos(a)
        shallow=depth[h<.051]
        clearance=(STOP-.04)-float(shallow.max())
        assert clearance>.01 and np.abs(depth).max()<.935 and np.abs(along).max()<LENGTH/2-.04
        extents.append((float(along.min()),float(along.max())))
        shade=shades[m]
        # Offline preview assignment. These are explicit mesh choices, not automatic distance switching.
        mesh=spec['lod'][0 if i==0 else 1]['mesh']
        scene.add_actor(ActorSpec(id='A1_cycle_'+key[-2:],category='props',kind='mesh',
             mesh_id=mesh,position_en_m=[e,n,z],bearing_deg=brg,material='cycle_charcoal',
             material_overrides={'cycle_frame':shade},tags=['A1_Cycle']))
        offsets.append(dict(id=key,u=u,w=w,rotation_z=90-angle,color=shade,
                            stop_clearance_m=clearance,mesh=mesh))
    gaps=[b[0]-a[1] for a,b in zip(extents,extents[1:])]
    assert min(gaps)>0 and not scene.validate()
    rack=MeshBuilder('A1_parking')
    parking(rack)
    rack.export_obj(FOLDER/'A1_parking.obj')
    data=scene.to_dict()
    fragment={k:data[k] for k in ['custom_meshes','materials','props']}
    (FOLDER/'group_a.json').write_text(json.dumps(fragment,indent=2)+'\n',encoding='utf8')
    for mesh in fragment['custom_meshes']:
        mesh['obj_path']=Path(mesh['obj_path']).name
    (ASSET/'group_a.json').write_text(json.dumps(fragment,indent=2)+'\n',encoding='utf8')
    summary=dict(count=len(current),row_bearing=ROW,centre_en_m=C,length=LENGTH,
                 min_along_clearance_m=min(gaps),min_stop_clearance_m=min(r['stop_clearance_m'] for r in offsets),
                 stop_m=STOP,layout=offsets)
    (FOLDER/'layout.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    print('Bikes',len(current),'min spacing / rail clearance (m)',min(gaps),summary['min_stop_clearance_m'])
    print(current[0],current[-1])


if __name__=='__main__':
    compile_group()
