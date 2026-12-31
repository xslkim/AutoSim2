import bpy,json
from pathlib import Path
from mathutils import Vector
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'outputs/beijing_sim/01'
out=D/'lab/car-review/assets'
def body(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(D/'vehicles'/(name+'.glb')))
 a=next(o for o in bpy.context.scene.objects if o.name.startswith('AS2P00'))
 return a
def surfaces(ob,face,y,z):
 ok,co,no,i=ob.ray_cast((face*10,y,z),(-face,0,0))
 if not ok:return None
 m=ob.material_slots[ob.data.polygons[i].material_index].name
 return [round(co.x,4),m,round(no.x,2)]
if __name__=='__main__':
 result={}
 for name in ['estate-car','hatchback','suv','family-sedan','city-bus','delivery-van']:
  a=body(name)
  coords=defaultdict(list)
  for f in a.data.polygons:
   m=a.material_slots[f.material_index].name
   if 'alker' in m:continue
   for i in f.vertices:
    p=a.data.vertices[i].co
    if p.x<0:coords[m].append(p.copy())
  b={m:[[round(op(v),4) for v in zip(*points)] for op in (min,max)] for m,points in coords.items()}
  result[name]=dict(bounds=b,rows={})
  for n in range(10,160 if name=='city-bus' else 80):
   z=round(n*.02,2)
   result[name]['rows'][str(z)]=[surfaces(a,-1,y*.05,z) for y in range(26)]
 (out/'study.json').write_text(json.dumps(result),'utf8')
