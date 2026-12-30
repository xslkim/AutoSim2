from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import setup,renderer
from r5 import *
from mathutils import Vector
out={}
for c,pts in read(A/'late.json').items():
    sc,gpu=setup(1)
    for f in paths(c,'before'):renderer.load_section(sc,f,True,preview=f.name=='context')
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for v in pts:
        def ray(x,y):
            pos=Vector((x,y,2.36))
            ok,p,n,i,obj,_=sc.ray_cast(deps,pos,(0,0,-1),distance=6.)
            if not ok or 'Asphalt' not in obj.material_slots[obj.data.polygons[i].material_index].name:return False
            return not any(sc.ray_cast(deps,pos,(math.cos(a),math.sin(a),0.),distance=1.40)[0] for a in range(8))
        x,y,z=v['eye'];cands=[]
        for i in range(-21,22):
            for j in range(-21,22):
                if ray(x+i,y+j):cands.append((i*i+j*j,x+i,y+j))
        out[v['id']]=sorted(cands)
        print(v['id'],out[v['id']][:4])
save(A/'survey.json',out)