import sys,math,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r5 import *
from render import setup,renderer
from mathutils import Vector
ver=sys.argv[-1]
sc,gpu=setup(1)
for f in paths('H01',ver):renderer.load_section(sc,f,True,preview=f.name=='context')
bpy.context.view_layer.update();graph=bpy.context.evaluated_depsgraph_get()
out={}
for v in views('H01')+read(A/'evidence-extra.json')['H01']:
 if v['id']not in ('View_N01_SJ_R','Check_Q36_SI_F','Check_Q36_SI_R'):continue
 a=Vector(v['eye']);points=out[v['id']]=[]
 for ax,ay,bx,by,count in [(-12972.61,14058.72,-13002.4,14045.9,9),(-12926.2,14071.13,-12959.78,14055.75,10)]:
    for j in range(count):
        for k in (2,5,7):
            for slot,dz,s in (('window',2.29,.5),('pier',2.38,.15),('spandrel',.86,.5)):
                u=(j+s)/count
                pt=Vector((ax+(bx-ax)*u,ay+(by-ay)*u,8.32+k*3.593+dz))
                ok,y,n,i,obj,_=sc.ray_cast(graph,a,(pt-a).normalized(),distance=245)
                mat=obj.material_slots[obj.data.polygons[i].material_index].name if ok else 'none'
                points.append([count,j,k,slot,mat,round((y-pt).length,3),round(n.x,3),round(n.y,3)])
from collections import Counter
for k,a in out.items():print(k,Counter(x[4]for x in a if x[0]==9).most_common(8))
save(A/('north-'+ver+'.json'),out)

