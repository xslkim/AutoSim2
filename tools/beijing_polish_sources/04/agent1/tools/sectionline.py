import sys, math,bpy
from math import sin,cos,radians,tan
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r4 import *
from render import setup,renderer,shoot
from mathutils import Vector
def loc(x,y,a,x0,y0):return (x0+x*cos(a)-y*sin(a),y0+x*sin(a)+y*cos(a))
def ten(x,y):return loc(x,y,math.atan2(54.87,177.94),-13866.44,15596.41)
def mall(x,y):return loc(x,y,radians(-38.6),-1370.8,6653.1)
d={}
def cam(c,ref,xy,heading,pitch,z=2.34):
    x,y=xy;a=radians(heading)
    d.setdefault(c,[]).append(dict(id='Check_'+ref.replace('-','_'),reference=ref,eye=[x,y,z],target=[x+sin(a)*50,y+cos(a)*50,z+tan(radians(pitch))*50],hfov=101.45,frame_wh=[1024,640],job=JOBS[c],ev=0.,traffic_s=0.,sun=161.,alt=29.,kind='estimate04'))
cam('H03','Q36-HE-F',ten(148,5.0),50,5)
cam('H03','Q36-HE-R',ten(200,5.0),298,5)
cam('H03','Q36-HT-F',ten(-6,0),73,18)
cam('H03','Q36-HT-R',ten(220,5),285,19)
cam('H01','Q36-SC-F',(-13007.2,13946),31.28,4.05)
cam('H01','Q36-SC-R',(-13023.6,13989.5),108,4)
cam('H01','Q36-SI-F',(-13075.8,14068),153,4)
cam('H01','Q36-SI-R',(-13055.6,14076.75),156,4)
for k,x,y,hd,pit in [('CE-F',35,84.5,197.5,5),('CE-R',68,81.5,281.5,5),('EL-F',43,84,164,5),('EL-R',156,69.5,282,19)]:cam('C09','Q35-'+k,mall(x,y),hd,pit,2.5)
cam('F01','Q35-SG-F',(-5163.2,-10564.5),257.5,4)
save(A/'evidence-extra.json',d)
cmd,*sel=sys.argv[sys.argv.index('--')+1:]
rays={}
for c,vs in d.items():
    if sel and c not in sel:continue
    for ver in ['after']:
        sc,gpu=setup(10)
        parts=paths(c,ver)
        for f in parts:renderer.load_section(sc,f,True,preview=f.name=='context')
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        def ray(x,w,dist):
            ok,v,_,idx,obj,_=sc.ray_cast(deps,Vector(x),Vector(w).normalized(),distance=dist)
            return [round((v-Vector(x)).length,2),obj.material_slots[obj.data.polygons[idx].material_index].name] if ok else None
        for cy in [13990,14042,14052,14068]:
            print("SIDE",cy,[(xx,ray((xx,cy,2.35),(0,0,-1),9)[1])for xx in range(-13103,-13013,2)if ray((xx,cy,2.35),(0,0,-1),9) and "Asphalt" in ray((xx,cy,2.35),(0,0,-1),9)[1]]) 
        for v in vs:
            pos=v['eye']
            rays.setdefault(ver,{})[v['id']]=[ray(pos,(0,0,-1),10),ray(pos,Vector(v['target'])-Vector(pos),300),[ray(pos,(cos(i*.785),sin(i*.785),0),1.1)for i in range(8)]]
        if cmd=='shoot':shoot(sc,'evidence',ver,c,vs,parts,1280,10,gpu)
if not sel:save(A/'extra-ray.json',rays)
print(rays['after'])

