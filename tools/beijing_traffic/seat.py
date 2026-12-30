"""Two-link inverse kinematics on real imported skeletons. Export seated meshes and an in-place cycling loop."""
from pathlib import Path
import bpy,math,json
from math import sin,cos,pi
from mathutils import Vector as V,Matrix,Quaternion
D=Path(__file__).resolve().parent
def update():bpy.context.view_layer.update()
def unit(v):return v.normalized()
def solve(a,c,bend,u,v):
 e=unit(c-a);dist=max(abs(u-v)+.001,min(u+v-.001,(c-a).length))
 x=(u*u-v*v+dist*dist)/(2*dist)
 return a+e*x+unit(bend-e*e.dot(bend))*math.sqrt(max(0,u*u-x*x))
def pose(task,lod):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=24
 cab=task=='driver';pedal=task=='pedal'
 person='casual-walker'if cab else 'cyclist'
 bpy.ops.import_scene.gltf(filepath=str(D/'portable'/person/('lod%d.glb'%max(lod,1 if cab else 0))))
 arm=next(o for o in sc.objects if o.type=='ARMATURE');arm.animation_data_clear()
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 P=arm.pose.bones
 mesh=next(o for o in sc.objects if o.type=='MESH'and o.parent==arm)
 for obj in list(sc.objects):
  if obj.name.startswith('Icosphere'):bpy.data.objects.remove(obj,do_unlink=True)
 scale=.925 if cab else 1
 target=V((.37,.398,.557)if cab else ((0,.212,.934)if pedal else (0,.239,.931)))
 arm.scale=(scale,)*3;arm.location=target-P['hips'].bone.head_local*scale;update()
 lean=math.radians(-8 if cab else (21 if pedal else 12))
 def where(k):return arm.matrix_world@P[k].head
 def aim(k,vector):
  p=P[k];current=arm.matrix_world.to_3x3()@(p.tail-p.head)
  p.matrix=Matrix.Translation(p.head)@(unit(current).rotation_difference(unit(vector))@p.matrix.to_quaternion()).to_matrix().to_4x4()
  update()
 def pair(k1,k2,end,bend):
  a=where(k1);b=solve(a,end,V(bend),P[k1].length*scale,P[k2].length*scale)
  aim(k1,b-a);aim(k2,end-b)
 def rotate(k,ang):
  p=P[k];p.matrix=Matrix.Translation(p.head)@(Quaternion((1,0,0),ang)@p.matrix.to_quaternion()).to_matrix().to_4x4();update()
 err=[]
 n=36 if pedal else 0
 for i in range(n+1):
  sc.frame_set(1+i);ang=2*pi*i/max(1,n)
  for b in P:b.matrix_basis=Matrix.Identity(4)
  update()
  rotate('spine',lean);rotate('neck',-lean*.84)
  for s,side in [(1,'L'),(-1,'R')]:
   t='_'+side
   palm=V((.37+s*.153,.060,1.011) if cab else ((s*.255,-.238,1.107)if pedal else(s*.274,-.167,1.089)))
   wrist=palm+V((0,.073,.043))
   pair('upperarm'+t,'forearm'+t,wrist,(s*.62,.68,-1))
   aim('hand'+t,palm-wrist)
   if cab:ankle=V((.37+s*.133,-.212,.236))
   elif pedal:ankle=V((s*.147,.17*s*cos(ang)+.108,.282+.17*s*sin(ang)+.094))
   else:ankle=V((s*.146,-.077,.375))
   pair('thigh'+t,'calf'+t,ankle,(s*.21,-1,.45))
   aim('foot'+t,V((s*.01,-.134,-.060)))
   err.append([round((where('hand'+t)-wrist).length,4),round((where('foot'+t)-ankle).length,4)])
  if pedal:
   for b in P:
    if b.name.split('_')[0]in ['thigh','calf','foot','toe','upperarm','forearm','hand','spine','neck']:
     b.keyframe_insert('rotation_quaternion',frame=i+1,group=b.name)
 sc.frame_start=1;sc.frame_end=n+1;sc.frame_set(1)
 bpy.ops.object.select_all(action='DESELECT')
 if pedal:
  arm.animation_data.action.name='pedal';arm.select_set(True);mesh.select_set(True)
 else:
  graph=bpy.context.evaluated_depsgraph_get();ev=mesh.evaluated_get(graph)
  data=bpy.data.meshes.new_from_object(ev);actor=bpy.data.objects.new(task,data)
  sc.collection.objects.link(actor);actor.matrix_world=mesh.matrix_world;actor.select_set(True)
 path=D/'.dev'/('%s%d.glb'%(task,lod))
 bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=pedal,export_frame_range=True,export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=True,export_extras=False)
 print('POSE',task,lod,[max(r)for r in zip(*err)],path.stat().st_size)
for name in ['driver','delivery','pedal']:
 for i in range(3):pose(name,i)
