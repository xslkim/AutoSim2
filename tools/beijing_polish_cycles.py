"""Blender only. No writing into signed scene folders."""
import sys
import math
import time
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish as p
import beijing_pack_preview as renderer
from beijing_show_cycles import light
from beijing_bj08_join import check

def paths():
    spec=p.read(p.JOIN/'plan.json')
    paths=[]
    for key,xy,bearing,_,offset in spec['seams']:
        a=math.radians(bearing)
        f=Vector((math.sin(a),math.cos(a)))
        c=Vector(xy)+offset*Vector((f.y,-f.x))
        paths.append((key,[list(c+n*f) for n in (-10,10)],True))
    for job in p.read(p.JOIN/'sources.json'):
        for i,row in enumerate(p.read(p.OLD/job/'assignment.json')['paths']):
            paths.append((job+'-'+str(i+1),row,False))
    paths.extend((k,pts,False) for k,pts in spec['special'].items())
    assert [k for k,_,_ in paths]==spec['directions']+spec['routes']+list(spec['special'])
    return paths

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

def render(mode,version,*codes):
    assert version in ('before','after')
    base=p.CPU/version
    if mode in ('join','linked'):
        sc,gpu=setup(8)
        for job in p.read(p.JOIN/'sources.json'):
            renderer.load_section(sc,(base if job in p.JOBS.values() else p.OLD)/job/'core',True)
        folder=base/'joined/shangdi'
        renderer.load_section(sc,folder/'tower',True)
        if mode=='linked':
            # Same four frozen cores, NO preview context and exactly one standalone tower.
            parts=[(base if job in p.JOBS.values() else p.OLD)/job/'core' for job in p.read(p.JOIN/'sources.json')]
            parts.append(folder/'tower')
            cams=[v for code in p.JOBS for v in p.cameras(code) if v['id'] in ('Route_01','Ref_SD_01_facade','BJ11_H03_02')]
            for key,xy,bearing,_,offset in p.read(p.JOIN/'plan.json')['seams']:
                a=math.radians(bearing)
                x,y=math.sin(a),math.cos(a)
                cams.append(dict(id=key,eye=[xy[0]-13*x,xy[1]-13*y,1.64],
                                 target=[xy[0]+29*x,xy[1]+29*y,1.34],hfov=82.,sun=161.,alt=29.,ev=0.,traffic_s=0.))
            shoot(sc,mode,version,'joint',cams,parts,1200,8,gpu)
            return
        result=examine(sc,paths())
        p.save(folder/'check.json',result)
        for group in ['runs','fixed']:
            print(group,{k:sum(x[k] for x in result[group]) for k in ['ground','bad','body','hits']})
        return
    width,n={'preview':(864,6),'proof':(960,8),'cycles':(2400,40),'hold':(1920,32),'drive':(768,5)}[mode]
    for code in codes or p.JOBS:
        d=base/p.JOBS[code]
        cams=p.cameras(code)
        sc,gpu=setup(n)
        parts=[d/'core',d/'context']
        renderer.load_section(sc,parts[0],True)
        if mode=='preview':
            coverage=dict(core=renderer.coverage(sc,cams))
            local_lines=p.lines(code)
            p.save(d/'drive.json',examine(sc,local_lines))
        renderer.load_section(sc,parts[1],True,preview=True)
        if mode=='preview':
            coverage['combined']=renderer.coverage(sc,cams)
            p.save(d/'coverage.json',coverage)
        if mode in ('proof','cycles'):cams=[v for v in cams if v['id'] in p.TARGET[code]]
        if mode=='hold':cams=[p.read(p.QA/'holdout.json')[code]]
        if mode=='drive':cams=p.sequence(code)
        shoot(sc,mode,version,code,cams,parts,width,n,gpu)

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

render(*sys.argv[sys.argv.index('--')+1:])
