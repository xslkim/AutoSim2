"""Blender only. No writing into signed scene folders."""
import sys
import math
import time
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import r4 as r
from r4 import p
import beijing_pack_preview as renderer
from beijing_show_cycles import light
from beijing_bj08_join import check

def examine(sc,lines):
    runs=check(sc,bpy.context.evaluated_depsgraph_get(),lines)
    cars=[o for o in sc.collection.objects if o.name.endswith('_traffic')]
    for o in cars:sc.collection.objects.unlink(o)
    fixed=check(sc,bpy.context.evaluated_depsgraph_get(),lines)
    for o in cars:sc.collection.objects.link(o)
    return dict(runs=runs,fixed=fixed,traffic_layers=len(cars))

def setup(n):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    gpu=renderer.enable_gpu_optix(sc)
    sc.cycles.samples=n
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=6
    sc.cycles.transparent_max_bounces=8
    sc.cycles.sample_clamp_indirect=5
    sc.cycles.seed=1313
    sc.cycles.adaptive_threshold=.017
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.use_persistent_data=True
    renderer.setup_light(sc)
    renderer.aerial_perspective(sc)
    return sc,gpu

def shoot(sc,mode,version,code,cams,parts,width,n,gpu):
    out=p.local(p.SHOW/('Cycles' if mode=='cycles' else mode)/version/code)
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.mesh.primitive_plane_add(size=16000,location=(*cams[0]['eye'][:2],-.44))
    mat=bpy.data.materials.new('Distant ground')
    mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.165,.17,.15,1.)
    bpy.context.object.data.materials.append(mat)
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_end=10000
    cam.data.clip_start=.06
    for v in cams:
        start=time.monotonic()
        light(sc,v)
        sc.render.resolution_x=width
        sc.render.resolution_y=p.height(v,width)
        cam.location=Vector(v['eye'])
        cam.rotation_euler=(Vector(v['target'])-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.angle=math.radians(v['hfov'])
        sc.render.filepath=str(out/(v['id']+'.png'))
        bpy.ops.render.render(write_still=True)
        p.save(out/(v['id']+'.json'),dict(camera=v,version=bpy.app.version_string,device=gpu,samples=n,
            exposure=sc.view_settings.exposure,parts=[p.relative(x) for x in parts],seconds=round(time.monotonic()-start,2)))
        print('POLISH',version,code,v['id'],flush=True)



from r4 import A,CPU,SHOW,read,save
def render(mode,ver,*codes):
    for c in codes or r.JOBS:
        proof=mode in ('proof','trial','roads','structure')
        high=mode=='Cycles'
        if mode in ('flow','hold'):
            vs=read(A/('flows.json' if mode=='flow' else 'holdout.json'))[c]
        elif mode=='safety':vs=[v for v in r.views(c) if v['id'].startswith('Road04_')]
        elif mode=='missing':
            vs=[v for v in r.views(c) if v['id'] not in r.names(c) and v['id'] not in r.photos(c) and v['id'] not in ('Main','Offset')]
        elif mode=='review':
            vs=[v for v in r.views(c) if v['id'] not in r.names(c) and (ver!='before' or v['id'] in r.photos(c) or v['id'] in ('Main','Offset'))]
        elif mode=='empty':vs=[v for v in r.views(c) if v['id'] in r.names(c)]
        else:vs=[v for v in r.views(c) if v['id'] in r.names(c)]
        if mode=='proof':
            vs+=[v for v in r.views(c) if v['id'] in ('Main','Offset','Eval_CY_Road','Eval_EL_R','Test03_Q35_EL_R','Test03_Q35_CE_F','Test03_Q35_CE_R','Test03_Q35_EL_F','Test03_Q25_YJ_R','View_N01_SC_R','View_Q01_H01_F','Ref_SD_02_facade','Ref_SD_detail_03','BJ11_H03_01','BJ13_H03_01','BJ13_H03_02','Route_01','Eval_QZ_F','Eval_LT_R')]
        if not vs:continue
        width,n=(1920,22) if high else (1456,13) if mode=='hold' else (928,7) if proof or mode=='empty' else (800,5)
        sc,gpu=setup(n)
        parts=r.paths(c,ver)
        for f in parts:renderer.load_section(sc,f,True,preview=f.name=='context')
        if mode=='empty':
            cars=[o for o in sc.collection.objects if o.name.endswith('_traffic')]
            assert len(cars)==1
            for o in cars:sc.collection.objects.unlink(o)
        shoot(sc,'review' if mode in ('missing','safety') else mode,ver,c,vs,parts,width,n,gpu)
if __name__=='__main__':
    ms,ver,*codes=sys.argv[sys.argv.index('--')+1:]
    for mode in ms.split(','):render(mode,ver,*codes)

