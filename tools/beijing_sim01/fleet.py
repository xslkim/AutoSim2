"""Normalize licensed LOD0 cars / LOD1 vulnerable road users assets for Interchange, retain full material slots, wheel pivots and gait samples."""
import bpy,sys,re,math,json
from mathutils import Vector,Matrix
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[2]
source=root/'outputs/beijing_polish/05/agent1/traffic-library'
out=root/'outputs/beijing_sim/01/vehicles'
out.mkdir(exist_ok=True,parents=True)
models='family-sedan hatchback estate-car suv jing-taxi delivery-van city-bus courier commuter city-bicycle delivery-scooter casual-walker hiker road-worker dog-walker'.split()
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from detail import trim,repair_uv
info={}
for name in models:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 ctx=bpy.context;sc=ctx.scene
 lod=0 if name in models[:7] else 1
 bpy.ops.import_scene.gltf(filepath=str(source/'ue-ready'/name/f'lod{lod}.glb'))
 if name in models[:4]:
  before=set(sc.objects)
  bpy.ops.import_scene.gltf(filepath=str(source/'ue-ready/jing-taxi/lod1.glb'))
  for ob in set(sc.objects)-before:
   if ob.name.startswith('driver'):
    ob.location.y+=dict(suv=-.06,hatchback=.03).get(name,0)
    ob.location.z+=dict(suv=.125,hatchback=.002,**{'estate-car':.04}).get(name,0)
   else:bpy.data.objects.remove(ob,do_unlink=True)
 mesh=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and not o.name.startswith('Icosphere')]
 arms=[o for o in sc.objects if o.type=='ARMATURE']
 ped=bool(arms) and name!='commuter'
 if arms:
  arm=arms[0];action=next(a for a in bpy.data.actions if (not ped or a.name.startswith('walk')))
  arm.animation_data_clear();arm.animation_data_create();arm.animation_data.action=action
  f0,f1=action.frame_range
 sc.frame_set(1);ctx.view_layer.update()
 rot=Matrix.Rotation(math.pi/2,4,'Z')
 wheels=[o for o in sc.objects if re.fullmatch('wheel_[FR][RL]?',o.name)]
 def parent(o):
  while o:
   if o in wheels:return o
   o=o.parent
 def bounds(objs):
  vs=[]
  for o in objs:
   v=np.empty(len(o.data.vertices)*3,dtype=np.float32)
   o.data.vertices.foreach_get('co',v)
   vs.append(v.reshape((-1,3)))
  return np.vstack(vs)
 parts=[];poses=16 if arms else 1
 for j in range(poses):
  if arms:
   pos=f0+(f1-f0)*j/poses
   sc.frame_set(int(pos),subframe=pos%1)
  dg=ctx.evaluated_depsgraph_get()
  created={}
  for o in mesh:
   w=parent(o)
   if w and j:continue
   ev=o.evaluated_get(dg)
   data=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
   data.transform(rot@ev.matrix_world)
   x=bpy.data.objects.new('part',data);sc.collection.objects.link(x)
   created.setdefault(w,[]).append(x)
  if not j:
   pts=bounds([o for arr in created.values() for o in arr])
   lo=pts.min(axis=0);hi=pts.max(axis=0)
   center=Vector((lo+hi)/2);center.z=lo[2]
   if ped:center.x=center.y=0
   info[name]=dict(dim=(hi-lo).round(4).tolist(),wheels={},poses=poses)
  if ped:center.z=float(bounds(created[None])[:,2].min())
  for w,objs in created.items():
   bpy.ops.object.select_all(action='DESELECT')
   for o in objs:o.select_set(True)
   ctx.view_layer.objects.active=objs[0]
   if len(objs)>1:bpy.ops.object.join()
   part=ctx.view_layer.objects.active
   key='P%02d'%j
   offset=center
   if w:
    key='W'+w.name.split('_')[1]
    offset=rot@w.matrix_world.translation
    p=offset-center
    info[name]['wheels'][key]=[p.x,-p.y,p.z]
   part.data.transform(Matrix.Translation(-offset))
   if not w:trim(part,name)
   repair_uv(part.data)
   part.name=part.data.name='AS2'+key
   parts.append(part)
 bpy.ops.object.select_all(action='DESELECT')
 for p in parts:p.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),use_selection=True,export_format='GLB',export_yup=True,export_animations=False,export_skins=False,export_tangents=True)
 print(name,info[name],flush=True)
 (out/'fleet.json').write_text(json.dumps(info,indent=2),'utf8')
