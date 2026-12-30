import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import setup,renderer,examine,check,Vector
from r5 import *
ver=sys.argv[-1];rr={}
for c in JOBS:
    sc,gpu=setup(1)
    for f in paths(c,ver):renderer.load_section(sc,f,True,preview=f.name=='context')
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    vv=read(A/'flows.json')[c]
    for s in 'FR':
        pts=[Vector(v['eye'][:2]) for v in vv if v['id'].startswith('Run04_'+s)]
        fw=(pts[-1]-pts[0]).normalized()
        side=Vector([fw.y,-fw.x])
        rec=rr[c+s]=[]
        for shift in (0,-3.5,3.5,-3.25,3.25,-3.75,3.75,-3,3,-2.75,2.75,-4.,4.,-2.5,2.5,-2.25,2.25):
            def asphalt(q):
                ok,v,_,idx,obj,_=sc.ray_cast(graph,(*q,.30),(0,0,-1),distance=.60)
                if not ok:return False
                mat=obj.material_slots[obj.data.polygons[idx].material_index].name.lower()
                return any(k in mat for k in ('asphalt','line','yellow','arrow','mark','zebra','white','stop','lane','paint','road')) and not any(k in mat for k in ('bike','curb','median'))
            xx=[list(pt+side*shift) for pt in pts]
            r=check(sc,graph,[(c+s,xx,False)])[0]
            if r['bad'] or r['hits']:continue
            if not all(asphalt(pts[0].lerp(pts[-1],k/50)+side*(shift+dx))for dx in [-1,0,1]for k in range(51)):continue
            rec.append(dict(shift=shift,line=xx,check=r))
            break
        print(c,s,rec[0]['shift']if rec else None)
save(A/('lanes-'+ver+'.json'),rr)

