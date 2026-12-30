"""Blender 4.2 background command. Bake one independent local-origin .blend per existing short track."""
import sys,bpy,math,json,re,time
import numpy as np
from mathutils import Vector as V,Quaternion
from pathlib import Path
D=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D))
from adapter import *
from inspect_assets import vertices
from math import pi,cos,sin
FPS=24;N=36
def objects_for(row,lod):
 sc=bpy.context.scene
 before=set(sc.objects);actions=set(bpy.data.actions)
 sc.frame_set(1)
 bpy.ops.import_scene.gltf(filepath=str(D/row['files'][lod]))
 objs=list(set(sc.objects)-before)
 for ob in list(objs):
  if ob.name.startswith('Icosphere'):
   objs.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
 root=bpy.data.objects.new(row['id'],None);sc.collection.objects.link(root)
 root['model']=row['asset'];root['enu0']=row['position'];root['mps']=row['speed_mps']
 for ob in objs:
  if not ob.parent:ob.parent=root
 parts=[];human=None
 for ob in objs:
  if ob.type=='ARMATURE':
   arm=ob;human=next(o for o in objs if o.type=='MESH' and o.parent==ob)
   anim=next(a for a in set(bpy.data.actions)-actions if row['kind']=='bike'or a.name.startswith('walk'))
   arm.animation_data_clear();arm.animation_data_create();arm.animation_data.action=anim
   a,b=anim.frame_range
   phase=0 if row['kind']=='bike'else (row['style']*.371)%1.
   stride=.351*4*pi if row['kind']=='bike'else 1.26
   frames=stride/row['speed_mps']*FPS
   # Imported clips are in place. Use travelled distance to drive the phase.
   for fc in anim.fcurves:
    for kp in fc.keyframe_points:
     x=kp.co.x;kp.co.x=1+frames*((x-a)/(b-a)-phase);kp.interpolation='LINEAR'
    fc.update();fc.modifiers.new('CYCLES')
  if re.fullmatch(r'wheel_[FR][RL]?|cranks|pedal_[LR]',ob.name.split('.')[0]):
   sign=round((ob.matrix_world.to_quaternion()@V((1,0,0))).x)
   radius=ob.matrix_world.translation.z if ob.name.startswith('wheel_') else .351*2
   if ob.name.startswith('pedal_'):sign*=-1
   assert radius>.1 and abs(sign)==1
   ob.rotation_mode='QUATERNION';parts.append((ob,ob.rotation_quaternion.copy(),sign/radius))
 if row['kind']!='walk':assert len(parts)>=2
 return root,parts,human
def minz(human):
 o=human.evaluated_get(bpy.context.evaluated_depsgraph_get())
 v=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',v)
 m=np.array(o.matrix_world)
 return (v.reshape((-1,3))@m[2,:3]).min()+m[2,3]
def animate(code,data,row,meta,lod):
 sc=bpy.context.scene;root,parts,human=objects_for(row,lod)
 info=meta[row['asset']][lod];low=V(info['low']);high=V(info['high'])
 off=(low+high)*.5;off.z=low.z
 root.rotation_euler.z=row['yaw_rad']+pi/2
 shift=root.rotation_euler.to_matrix()@off
 origin=[*data['camera']['eye'][:2],0.]
 if row['kind']=='walk':shift=V((0,0,0))
 travel=[]
 for i in range(N+1):
  f=i+1;sc.frame_set(f)
  xyz=V(tuple(x-y for x,y in zip(sample(row,i/FPS-.75),origin)));root.location=xyz-shift
  if row['kind']=='walk':
   bpy.context.view_layer.update()
   root.location.z+=xyz.z-minz(human)
  root.keyframe_insert(data_path='location',frame=f)
  travel.append(tuple(root.location))
  for ob,q,factor in parts:
   ob.rotation_quaternion=q@Quaternion((1,0,0),factor*i*row['speed_mps']/FPS)
   ob.keyframe_insert(data_path='rotation_quaternion',frame=f)
 for ob in [root]+[e[0]for e in parts]:
  for fc in ob.animation_data.action.fcurves:
   for key in fc.keyframe_points:key.interpolation='LINEAR'
 return dict(asset=row['asset'],name=root.name,parts=len(parts),speed=row['speed_mps'],start=travel[0],end=travel[-1],zrange=[min(x[2]for x in travel),max(x[2]for x in travel)])
def bench(data):
 sc=bpy.context.scene
 cam=bpy.data.cameras.new('Review');ob=bpy.data.objects.new('Track review',cam);sc.collection.objects.link(ob);sc.camera=ob
 cam.lens=32;cam.clip_end=500
 bounds=[V(t['position']) for t in data['tracks']];o=V(data['camera']['eye']);o.z=0
 mid=sum(bounds,V((0,0,0)))/len(bounds)-o
 ob.location=mid+V((27,-27,56));ob.rotation_euler=(mid-ob.location).to_track_quat('-Z','Y').to_euler()
 sc.world=bpy.data.worlds.new('Studio');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.64,.77,.93,1);bg.inputs[1].default_value=.72
 sun=bpy.data.lights.new('Day','SUN');sun.energy=3.15;sun.angle=.12
 so=bpy.data.objects.new('Day',sun);sc.collection.objects.link(so);so.rotation_euler=(-.47,.43,.5)
 def mat(name,rgb):
  m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=.78
  return m
 asphalt=mat('test pavement',(.135,.146,.158))
 curb=mat('test slab',(.44,.441,.417));white=mat('test guide',(.68,.69,.67))
 def slab(center,dims,material,yaw=0):
  bpy.ops.mesh.primitive_cube_add(size=1,location=center,rotation=(0,0,yaw));a=bpy.context.object;a.name=material.name;a.dimensions=dims;a.data.materials.append(material)
 slab((0,0,-.11),(400,400,.22),asphalt)
 if data['code']=='H03':
  a=data['tracks'][0]['yaw_rad'];f=V((cos(a),sin(a),0));rt=V((sin(a),-cos(a),0))
  for j in (14.25,-24.25):
   slab(f*30+rt*j+V((0,0,.07)),(180,16,.15),curb,a)
  for j in (-11.9,-8.7,-5.,-1.56,1.8):
   for i in range(-3,14):slab(f*(i*6)+rt*j+V((0,0,.002)),(3,.115,.004),white,a)
  for x in [6.18,-16.18]:slab(f*30+rt*x+V((0,0,.067)),(170,.14,.135),white,a)
 else:
  for row in data['tracks']:
   if row['kind']=='walk':slab(V(row['position'])-o-V((0,0,.04)),(3.6,1.1,.08),curb,row['yaw_rad'])
 sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
 sc.render.engine='CYCLES';sc.cycles.samples=8;sc.render.use_persistent_data=True
def bake(code):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 sc=bpy.context.scene;sc.render.fps=FPS;sc.frame_end=N+1
 data=read(D/'tracks'/(code+'.json'));meta=read(D/'verified-models.json')
 report=[]
 for row in data['tracks']:
  lod=0 if code=='H03'and (row['kind']in('taxi','bike','scooter','walk')) else 1
  res=animate(code,data,row,meta,lod);report.append(res);print('BAKED',code,row['id'],res['asset'],res['zrange'],flush=True)
 bench(data)
 sc.frame_set(1)
 for ob,r in zip([bpy.data.objects[x['name']]for x in report],report):
  assert (ob.location-V(r['start'])).length<.002
 sc.frame_set(N+1)
 for r in report:
  ob=bpy.data.objects[r['name']]
  assert (ob.location-V(r['end'])).length<.002
 sc.frame_set(1)
 (D/'tracks'/(code+'-baked.json')).write_text(json.dumps(report,indent=2),'utf8')
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'tracks'/(code+'.blend')),compress=True)
if __name__=='__main__':
 for code in sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else JOBS:bake(code)
