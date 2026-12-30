"""Blender only. No writing into signed scene folders."""
import sys
import math
import time
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish03 as r
from beijing_polish03 import p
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



for c,vs in p.read(r.A/'added.json').items():
    for ver in ('after','before'):
        sc,gpu=setup(8)
        parts=r.paths(c,ver)
        for f in parts:renderer.load_section(sc,f,True,preview=f.name=='context')
        shoot(sc,'diagnostic',ver,c,vs,parts,960,8,gpu)
