import bpy, numpy as np, json, sys
from pathlib import Path
D=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/fleet4'
target=D/'analysis';target.mkdir(exist_ok=True)
def save(o,label):
 me=o.data
 w=np.array(o.matrix_world);inv=np.linalg.inv(w[:3,:3])
 def read(seq,key,n=1,integer=False):
  a=np.empty(len(seq)*n,dtype='i' if integer else 'f')
  seq.foreach_get(key,a)
  return a.reshape(-1,n) if n>1 else a
 v=read(me.vertices,'co',3)@w[:3,:3].T+w[:3,3]
 me.calc_loop_triangles()
 tri=read(me.loop_triangles,'vertices',3,True)
 loops=read(me.loop_triangles,'loops',3,True)
 norm=read(me.corner_normals,'vector',3)@inv
 norm/=np.maximum(1.e-8,np.linalg.norm(norm,axis=-1,keepdims=True))
 uv=read(me.uv_layers[0].data,'uv',2) if me.uv_layers else np.zeros((len(me.loops),2))
 mi=read(me.loop_triangles,'material_index',integer=True)
 mats=[m.name for m in me.materials]
 groups=[g.name for g in o.vertex_groups]
 bi=np.array([max(a.groups,key=lambda g:g.weight).group if a.groups else -1 for a in me.vertices],dtype='i') if groups else np.full(len(v),-1,dtype='i')
 np.savez(target/(label+'.npz'),v=v,tri=tri,norm=norm[loops].astype('f'),uv=uv[loops],mi=mi,mats=mats,groups=groups,bi=bi)
 print('@@',label,o.name,len(tri),v.min(0).round(3),v.max(0).round(3),mats,groups[:25],flush=True)
for path in list((D/'meshy').glob('*.glb'))+list((D/'raw/export').glob('*.fbx')):
 if (target/(path.stem+'.npz')).exists():continue
 bpy.ops.wm.read_factory_settings(use_empty=True)
 if path.suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
 else:bpy.ops.import_scene.gltf(filepath=str(path))
 bpy.context.view_layer.update()
 for i,o in enumerate(sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda x:-len(x.data.polygons))):
  save(o,path.stem if not i else path.stem+str(i))
