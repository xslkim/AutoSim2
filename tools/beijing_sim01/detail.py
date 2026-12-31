"""Local geometry additions, fictional identifiers. All units in metres, +X forward."""
import bpy
from mathutils import Matrix,Vector
from math import pi
def trim(part,name):
 if name=='jing-taxi':return
 seq=['family-sedan','hatchback','suv','estate-car','delivery-van','city-bus']
 if name not in seq:return
 idx=seq.index(name)
 def material(label,color):
  m=bpy.data.materials.new(label);m.use_nodes=True
  m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*color,1)
  return m
 ink=material('PlateInk',(.83,.83,.79) if idx!=5 else (.015,.018,.012))
 plate=material('PlateBG',(.006,.055,.38) if idx!=5 else (.86,.43,.011))
 black=material('Bezel',(.008,.009,.014))
 parts=[part]
 def block(p,dim,m):
  bpy.ops.mesh.primitive_cube_add(size=1,location=p)
  o=bpy.context.object;o.scale=dim;o.data.materials.append(m);parts.append(o)
 font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
 for face in [-1,1]:
  z=[.6,.53,.67,.57,.57,.68][idx] if face<0 else [.45,.44,.49,.48,.48,.48][idx]
  hits=[]
  for y in (-.18,0,.18):
   for dz in (-.045,0,.045):
    hit,pt,_,_=part.ray_cast((face*9,y,z+dz),(-face,0,0))
    if hit:hits.append(face*pt.x)
  x=max(hits)
  print('plate',name,face,x,z)
  block(((x-.015)*face,0,z),(.05,.47,.164),black)
  block(((x+.012)*face,0,z),(.01,.444,.142),plate)
  curve=bpy.data.curves.new('ID','FONT');curve.body='京'+['A','M','Q','K','N','B'][idx]+'·'+['6T290','1Y673','9F186','B3572','V7813','27195'][idx]
  curve.font=font;curve.align_x='CENTER';curve.align_y='CENTER'
  curve.resolution_u=3;curve.extrude=.003
  o=bpy.data.objects.new('ID',curve);bpy.context.collection.objects.link(o)
  o.location=((x+.019)*face,0,z);o.rotation_euler=(pi/2,0,pi/2*face)
  curve.materials.append(ink)
  bpy.ops.object.select_all(action='DESELECT')
  o.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.ops.object.convert(target='MESH')
  o=bpy.context.object
  o.scale=(.41/o.dimensions.x,.101/o.dimensions.y,.16)
  parts.append(o)
 if idx<4:
  # Real 3-D grille louvers / bumper surround on the generic simplified hatchbacks.
  if idx!=0:
   for i in range(4):
    z=.36+i*.031
    hit,pt,_,_=part.ray_cast((9,.12,z),(-1,0,0))
    if hit:block((pt.x-.012,0,z),(.03,1.01,.019),black)
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=part
 bpy.ops.object.join()
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.mesh.select_mode(type='FACE')
 bpy.ops.object.mode_set(mode='OBJECT')

def repair_uv(mesh):
 # A collapsed chart gives zero tangent vectors after Interchange welding.
 # Keep textured faces intact except at singularities.
 import numpy as np
 layer=mesh.uv_layers.active
 if not layer:layer=mesh.uv_layers.new()
 n=len(mesh.loops)
 uvs=np.empty(n*2,dtype='float32')
 layer.data.foreach_get('uv',uvs)
 xy=uvs.reshape(-1,2)
 mesh.calc_loop_triangles()
 ids=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
 mesh.loop_triangles.foreach_get('loops',ids)
 ids=ids.reshape(-1,3)
 uv=xy[ids]
 area=np.linalg.det(uv[:,1:]-uv[:,:1])
 bad=ids[np.abs(area)<1.e-11]
 if not len(bad):return
 base=xy[bad[:,0]].copy()
 for i,delta in enumerate([(0,0),(.0008,0),(0,.0008)]):
  xy[bad[:,i]]=base+delta
 layer.data.foreach_set('uv',uvs)
 mesh.update()
