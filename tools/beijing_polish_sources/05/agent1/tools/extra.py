import sys, math,bpy
from math import sin,cos,radians,tan
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r5 import *
from render import setup,renderer,shoot
from mathutils import Vector
d=read(A/'evidence-extra.json')
cmd,*sel=sys.argv[sys.argv.index('--')+1:]
rays={}
for c,vs in d.items():
    if sel and c not in sel:continue
    for ver in ['before','after']:
        sc,gpu=setup(10)
        parts=paths(c,ver)
        for f in parts:renderer.load_section(sc,f,True,preview=f.name=='context')
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        def ray(x,w,dist):
            ok,v,_,idx,obj,_=sc.ray_cast(deps,Vector(x),Vector(w).normalized(),distance=dist)
            return [round((v-Vector(x)).length,2),obj.material_slots[obj.data.polygons[idx].material_index].name] if ok else None
        for v in vs:
            pos=v['eye']
            rays.setdefault(ver,{})[v['id']]=[ray(pos,(0,0,-1),10),ray(pos,Vector(v['target'])-Vector(pos),300),[ray(pos,(cos(i*.785),sin(i*.785),0),1.1)for i in range(8)]]
        if cmd=='shoot':shoot(sc,'evidence',ver,c,vs,parts,1280,10,gpu)
if not sel:save(A/'extra-ray.json',rays)
print(rays['after'])

