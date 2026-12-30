"""Exercise real Blender glTF imports and sample all supplied poses; renderable geometry only."""
import bpy,json,math,struct,re,hashlib,sys
from pathlib import Path
import numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent
def vertices():
 graph=bpy.context.evaluated_depsgraph_get()
 result=[]
 for src in bpy.context.scene.objects:
  if src.type!='MESH' or src.hide_render or src.name.startswith('Icosphere'):continue
  o=src.evaluated_get(graph)
  v=np.empty(len(o.data.vertices)*3,dtype=np.float32)
  o.data.vertices.foreach_get('co',v)
  mat=np.array(o.matrix_world)
  result.append(v.reshape((-1,3))@mat[:3,:3].T+mat[:3,3])
 return np.concatenate(result)
def process(file):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.fps=30
 assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(file))
 raw=file.read_bytes()
 g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 assert not any(t.get('uri')for t in g.get('buffers',[])+g.get('images',[]))
 assert all(x.size[0]>0 and x.has_data for x in bpy.data.images if x.type=='IMAGE')
 wheels=[]
 for o in sc.objects:
  if re.fullmatch('wheel_[FR][RL]?',o.name):
   a=o.matrix_world.to_quaternion()@Vector((1,0,0))
   assert abs(a.x)>.99
   wheels.append([o.name,round(o.matrix_world.translation.z,5),round(a.x)])
 arms=[o for o in sc.objects if o.type=='ARMATURE']
 clips={}
 if arms:
  arm=arms[0]
  for a in bpy.data.actions:
   arm.animation_data.action=a
   key='pedal' if file.parent.name=='commuter' else a.name.split('_skeleton')[0]
   lo=[];hi=[];feet=[]
   for frame in np.linspace(*a.frame_range,31 if key=='walk' else 8):
    sc.frame_set(round(frame));xyz=vertices()
    lo.append(xyz.min(axis=0));hi.append(xyz.max(axis=0))
    feet.append(round(float(xyz[:,2].min()),4))
   clips[key]={'frames':list(a.frame_range),'size':(np.max(hi,0)-np.min(lo,0)).round(4).tolist(),'groundRange':[min(feet),max(feet)]}
   if key=='walk':assert np.ptp([x[1]for x in hi])>.04
  if file.parent.name=='commuter':assert 'pedal'in clips and len(wheels)==2
  else:
   assert set(clips)=={'walk','idle','look_around','wave'}
   arm.animation_data.action=next(a for a in bpy.data.actions if a.name.startswith('walk'))
 else:assert len(wheels)in(2,4),file
 sc.frame_set(1)
 xyz=vertices()
 assert np.isfinite(xyz).all()
 return dict(file=str(file.relative_to(D).as_posix()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),tris=sum(g['accessors'][p['indices']]['count']//3 if 'indices'in p else g['accessors'][p['attributes']['POSITION']]['count']//3 for m in g['meshes']for p in m['primitives']),textures=len(g.get('images',[])),wheels=wheels,bones=len(arms[0].data.bones)if arms else 0,clips=clips,low=xyz.min(axis=0).round(4).tolist(),high=xyz.max(axis=0).round(4).tolist())
if __name__=='__main__':
 tests={}
 for path in sorted(D.glob('portable/*/lod*.glb')):
  id=path.parent.name;result=process(path)
  tests.setdefault(id,[]).append(result)
  print('PASS',id,path.stem,result['tris'],result['bones'],flush=True)
 (D/'verified-models.json').write_text(json.dumps(tests,ensure_ascii=False,indent=2),'utf8')
 print('COVERAGE',len(tests),sum(map(len,tests.values())))
