import bpy, numpy as np,json
from pathlib import Path
G=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/city5'
for name in ['Chen','Lin']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(next((G/'people').glob(name+'*walking_glb_url.glb'))))
 sc=bpy.context.scene
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 obj=next(o for o in sc.objects if o.type=='MESH')
 first,last=arm.animation_data.action.frame_range
 print('@@',name,first,last,len(obj.data.polygons),flush=True)
 vs=[];ns=[];joints=[]
 for t in np.linspace(first,last,25):
  sc.frame_set(int(t),subframe=float(t%1))
  ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
  w=np.array(ev.matrix_world)
  def read(seq,key,n=1,integer=False):
   a=np.empty(len(seq)*n,dtype='i' if integer else 'f');seq.foreach_get(key,a)
   return a.reshape(-1,n)
  if len(vs)==0:
   me.calc_loop_triangles();tri=read(me.loop_triangles,'vertices',3,True)
   loops=read(me.loop_triangles,'loops',3,True)
   uv=read(me.uv_layers[0].data,'uv',2)[loops]
  v=read(me.vertices,'co',3)@w[:3,:3].T+w[:3,3]
  n=read(me.vertices,'normal',3)@np.linalg.inv(w[:3,:3])
  n/=np.maximum(1.e-8,np.linalg.norm(n,axis=-1,keepdims=True))
  vs.append(v);ns.append(n)
  jt=np.array([list(arm.matrix_world@arm.pose.bones['mixamorig:'+b].head) for b in ('Hips','LeftFoot','LeftToeBase','RightFoot','RightToeBase','Head')]);joints.append(jt)
  if len(vs) in [1,7,13,19,25]:print('@@',len(vs),v.min(0).round(2),v.max(0).round(2),jt[:3].round(2).flatten(),flush=True)
  ev.to_mesh_clear()
 np.savez(G/('analysis/'+name+'.npz'),v=vs,norm=ns,tri=tri,uv=uv,j=joints)
