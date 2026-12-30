import sys,math,bpy
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish03 as r
from beijing_polish03 import p
import beijing_pack_preview as renderer
log={}
addon=p.read(r.A/'added.json')
for c in r.JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    for f in r.paths(c,'after'):
        renderer.load_section(sc,f,True,preview=f.name=='context')
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    def ray(x,d,dist=160):
        eye=Vector(x)
        ok,v,normal,idx,obj,mat=sc.ray_cast(deps,eye,Vector(d),distance=dist)
        if not ok:return None
        m=obj.material_slots[obj.data.polygons[idx].material_index].name
        return [round((v-eye).length,3),obj.name,m]
    info=log[c]={}
    for v in r.views(c)+addon[c]:
        pt=Vector(v['eye']);to=Vector(v['target'])-pt
        info[v['id']]=dict(down=ray(pt,(0,0,-1),12),up=ray(pt,(0,0,1),100),front=ray(pt,to.normalized()),sides=[ray(pt,(math.cos(i*math.pi/4),math.sin(i*math.pi/4),0),1.2) for i in range(8)])
    if c=='H02':
        info['sweep']=[(x,y,ray((x,y,2.15),(0,0,-1),5),ray((x,y,2.15),(0,0,1),120)) for y in range(14160,14291,10) for x in range(-13090,-13001,5)]
p.save(r.A/'rays.json',log)

