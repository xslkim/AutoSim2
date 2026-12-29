"""Run under Blender 4.2, using the same cameras and timed traffic as UE."""
import math,sys,time
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from beijing_show import *
import beijing_pack_preview as r

def light(sc,v):
    az=math.radians(v['sun'])
    alt=math.radians(v['alt'])
    sun=bpy.data.objects['Sun']
    sun.rotation_euler=Vector((-math.sin(az)*math.cos(alt),-math.cos(az)*math.cos(alt),-math.sin(alt))).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=7.8
    sun.data.color=(1.,.843,.665)
    sun.data.angle=math.radians(1.45)
    nt=sc.world.node_tree
    sky=next(n for n in nt.nodes if n.type=='TEX_SKY')
    sky.sun_elevation=alt
    sky.sun_rotation=-az
    sky.dust_density=.52
    nt.nodes.get('Background').inputs['Strength'].default_value=.38
    sc.view_settings.exposure=-.18+v['ev']
    sc.world.mist_settings.start=58. if v['id']=='P01' else 16.
    sc.world.mist_settings.depth=1200 if v['id']=='P01' else 550
    for n in sc.node_tree.nodes:
        if n.type=='MATH':n.inputs[1].default_value=.52 if v['id']=='P01' else .38
        if n.type=='MIX_RGB':n.inputs[2].default_value=(.59,.71,.88,1.)

def render(w,samples,ids):
    out=OUT/('Cycles' if w>=1920 else 'draft')
    for job in dict.fromkeys(v['job'] for v in shots() if v['id'] in ids):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene
        gpu=r.enable_gpu_optix(sc)
        sc.cycles.samples=samples
        sc.cycles.use_denoising=True
        sc.cycles.max_bounces=6
        sc.cycles.transparent_max_bounces=8
        sc.cycles.sample_clamp_indirect=5
        sc.cycles.seed=1313
        sc.cycles.adaptive_threshold=.017
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_mode='RGB'
        sc.render.resolution_x=w
        sc.render.resolution_y=round(w*9/16)
        sc.render.resolution_percentage=100
        sc.render.use_persistent_data=True
        r.setup_light(sc)
        r.aerial_perspective(sc)
        parts=sections(job)
        ego=[]
        for p in parts:
            r.load_section(sc,p,True,preview=p.name=='context')
            if p.parent.name=='ego':ego=[o for o in sc.objects if o.name.startswith('CameraCar')]
        first=next(v for v in shots() if v['job']==job)
        bpy.ops.mesh.primitive_plane_add(size=16000,location=(*first['eye'][:2],-.44))
        m=bpy.data.materials.new('Distant ground')
        m.use_nodes=True
        m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.165,.17,.15,1.)
        bpy.context.object.data.materials.append(m)
        bpy.ops.object.camera_add()
        cam=sc.camera=bpy.context.object
        cam.data.sensor_fit='HORIZONTAL'
        cam.data.clip_end=10000
        cam.data.clip_start=.06
        for v in shots():
            if v['job']!=job or v['id'] not in ids:continue
            start=time.monotonic()
            light(sc,v)
            for ob in ego:ob.hide_render=v['id'].startswith('P')
            cam.location=Vector(v['eye'])
            cam.rotation_euler=(Vector(v['target'])-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.angle=math.radians(v['hfov'])
            sc.render.filepath=str(out/(v['id']+'.png'))
            bpy.ops.render.render(write_still=True)
            save(out/(v['id']+'.json'),dict(camera=v,version=bpy.app.version_string,device=gpu,samples=samples,parts=[str(p.relative_to(ROOT)) for p in parts],seconds=round(time.monotonic()-start,2)))
            print('BJSHOW',job,v['id'],flush=True)
if __name__=='__main__':
    width,n,*keys=sys.argv[sys.argv.index('--')+1:]
    render(int(width),int(n),keys or [v['id'] for v in shots()])
