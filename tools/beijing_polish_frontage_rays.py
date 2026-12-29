"""Blender scene ray test of a fixed sign panel and a set of storefronts."""
import math,sys
from pathlib import Path
from mathutils import Vector
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish_frontage as f
import beijing_pack_preview as loader
import beijing_polish as p
def targets(code):
    if code=='H01':
        a=math.radians(-39.5)
        return {'sign':[Vector((-12973.3+x*math.cos(a)+3.56*math.sin(a),14001.48+x*math.sin(a)-3.56*math.cos(a),z))
                        for x in [-8.+i*1. for i in range(17)] for z in (5.4,6.4,7.4,8.4,9.4)]}
    return {'bay%d'%(k+1):[Vector(f.local10(x,32.69,z)) for x in [75.+k*6+i*.5 for i in range(9)]
                            for z in (.56,1.14,1.62,2.11,2.94)] for k in range(5)}
def test(sc,graph,cam,pts):
    eye=Vector(cam['eye'])
    forward=(Vector(cam['target'])-eye).normalized()
    right=forward.cross(Vector((0,0,1))).normalized()
    up=right.cross(forward)
    tx=math.tan(math.radians(cam['hfov']/2))
    ty=tx*cam['frame_wh'][1]/cam['frame_wh'][0]
    clipped=0
    visible=0
    hits={}
    for pt in pts:
        delta=pt-eye
        if abs(delta.dot(right))>tx*delta.dot(forward) or abs(delta.dot(up))>ty*delta.dot(forward):
            clipped+=1
            continue
        hit,pos,_,index,o,_=sc.ray_cast(graph,eye,delta.normalized(),distance=delta.length-.02)
        if hit:
            mat=o.material_slots[o.data.polygons[index].material_index].name
            hits[mat]=hits.get(mat,0)+1
        else: visible+=1
    return dict(clear=visible,in_frame=len(pts)-clipped,total=len(pts),blocked=hits)
results={}
for version,folder in [('before',f.prev.CPU),('after',f.CPU)]:
    for code,job in p.JOBS.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene
        for part in ('core','context'):
            loader.load_section(sc,folder/'after'/job/part,True,preview=part=='context')
        graph=bpy.context.evaluated_depsgraph_get()
        for cam in p.read(f.BASE/'views.json')[code]:
            rows={k:test(sc,graph,cam,v) for k,v in targets(code).items()}
            results.setdefault(cam['id'],{})[version]=rows
p.save(f.BASE/'sightlines.json',results)

