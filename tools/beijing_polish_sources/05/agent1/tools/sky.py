import sys,math,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import setup,renderer
from mathutils import Vector
from r5 import *
ver=sys.argv[-1]
sc,gpu=setup(1)
for f in paths('H03',ver):renderer.load_section(sc,f,True,preview=f.name=='context')
bpy.context.view_layer.update()
graph=bpy.context.evaluated_depsgraph_get()
out={}
for v in views('H03')+read(A/'evidence-extra.json')['H03']+read(A/'late.json')['H03']:
 if v['id'] not in ('Audit_Q56_TF_F','Audit_Q56_TF_R','View_H03_SJ_F','View_H03_SJ_R','Forecourt','EastEnd','Ref_SD_02_axis','Check_Q36_HT_F','Check_Q36_HT_R'):continue
 a=Vector(v['eye']);front=(Vector(v['target'])-a).normalized();right=front.cross(Vector((0,0,1))).normalized();up=right.cross(front)
 k=2*math.tan(math.radians(v['hfov']/2));wh=v.get('frame_wh',[16,9]);g=out[v['id']]={}
 for h in [.055,.105,.125,.145,.165,.185,.235,.38]:
    row=g[str(h)]=[]
    for n in range(501):
        ray=(front+right*k*(n/500-.5)+up*k*(.5-h)*wh[1]/wh[0]).normalized()
        ok,pos,normal,idx,obj,_=sc.ray_cast(graph,a,ray,distance=260)
        if ok:
            x=pos.x+13866.44;y=pos.y-15596.41;t=math.atan2(54.87,177.94)
            row.append([round(x*math.cos(t)+y*math.sin(t),1),round(-x*math.sin(t)+y*math.cos(t),1),round(pos.z,1),obj.material_slots[obj.data.polygons[idx].material_index].name])
        else:row.append(None)
save(A/('sky-'+ver+'.json'),out)

