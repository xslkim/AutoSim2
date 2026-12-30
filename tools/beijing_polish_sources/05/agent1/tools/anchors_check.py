"""Revisit stitched mesh positions, not a second copy of the architectural drawings."""
import sys,math,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r5 import *
from render import setup,renderer
from mathutils import Vector
out={}
for c in ('H02','C09','F01','H06','H03'):
    sc,gpu=setup(1)
    renderer.load_section(sc,paths(c,'after')[0],True)
    skip=[o for o in sc.collection.objects if o.name.endswith('_traffic')]
    for o in skip:sc.collection.objects.unlink(o)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    def pick(x,y,z=2.5,d=(0,0,-1),length=12.):
        ok,v,_,idx,obj,_=sc.ray_cast(deps,Vector((x,y,z)),Vector(d),distance=length)
        if not ok:return None
        return [obj.material_slots[obj.data.polygons[idx].material_index].name,round(v.z,3),round((Vector((x,y,z))-v).length,3)]
    def world(o,a,x,y):
        return (o[0]+x*math.cos(a)-y*math.sin(a),o[1]+x*math.sin(a)+y*math.cos(a))
    rec=out[c]={}
    if c=='C09':
        def test(x,y):return pick(*world((-1370.8,6653.1),math.radians(-38.6),x,y),2.85)
        rec['steps']={str(y):[test(x,y)for x in (19.72,20.06,20.45,20.81,21.15)]for y in (34.2,35.9,37.6,-30.4,-28.3,-26.1)}
        rec['curb']={str(y):test(20.75,y)for y in (13.9,16.,20.,26.2,31.,39.5,44.65,46.65,49.35,52.4)}
        rec['walk']={str(y):test(20.0,y) for y in (56,58,60,62)}
        rec['pedestrian']=test(23.5,63.2)
    if c=='F01':
        a=.0385
        rec['columns']={str(y):pick(*world((-5175.4,-10577.0),a,-.62,y),2.05,(math.cos(a),math.sin(a),0),1.2) for y in [-.56,5.,10.56,16.12]}
        rec['gaps']={str(y):pick(*world((-5175.4,-10577.0),a,-.62,y),2.05,(math.cos(a),math.sin(a),0),1.2) for y in [2.22,7.78,13.34]}
        rec['west_crossing']=pick(-5217.86,-10364.25,1.75)
    if c=='H03':
        rec['bikes']=[pick(x,y,1.6)for x,y in ((-13524.,15354.45),(-13522.2,15355.05))]
    if c=='H02':
        a=math.atan2(61.014,134.229)
        for pos in ((24.8,-6.50),(30.1,-6.50),(22.95,-6.24)):
            x,y=world((-13179.417,14322.06),a,*pos)
            rec[str(pos)]=[pick(x,y,1.45),pick(x-.33,y,1.45)]
    if c=='H06':
        rec['west']=pick(-12862.5,14376.0)
    print(c,str(rec)[:220],flush=True)
save(A/'anchors-check.json',out)

