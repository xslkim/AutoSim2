"""Blender 4.2. Preserve the measured vehicle frame and wheel transforms.
Rebuild the rear valance, lamp elements and glazing trim in real geometry."""
import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inspect_geometry import *
from math import cos,sin,pi
import bmesh
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from detail import repair_uv
def build(name):
 car=body(name)
 car.name='ReviewBody'
 me=car.data
 assert car.matrix_world.translation.length<.001
 bus=name=='city-bus'
 sedan=name=='family-sedan'
 # Remove add-on plates and replace the old sedan's floating rear bar.
 bm=bmesh.new();bm.from_mesh(me)
 def obsolete(f):
  m=me.materials[f.material_index].name
  p=f.calc_center_median()
  return m in ('Bezel','PlateBG','PlateInk','plate') or (sedan and m=='trim_matte' and min(v.co.x for v in f.verts)<-2.39 and .48<p.z<.55)
 remove=[f for f in bm.faces if obsolete(f)]
 if name in ('estate-car','suv','hatchback'):
  # Paint / panel-gap polygons were originally hidden under black proxy windows.
  # Recesses are only removed if the ray passes through the real pane.
  panes=[list(f.vertices) for f in me.polygons if me.materials[f.material_index].name=='glass' and f.center.x<-1.4 and abs(f.normal.x)>.35]
  rear_patches=[[me.vertices[i].co.copy() for i in f] for f in panes]
  glass=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],panes)
  dark=next(i for i,m in enumerate(me.materials) if m.name=='trim_gloss')
  count=0
  for f in bm.faces:
   m=me.materials[f.material_index].name
   co=f.calc_center_median()
   if m not in ('paint_body','panel_gap_body') or co.x>-1.35 or co.z<.99:continue
   if glass.ray_cast(co,(-1,0,0),.026)[0] is not None:
    if m=='panel_gap_body':remove.append(f)
    else:f.material_index=dark
    count+=1
  print('rear glazing',name,count)
 bmesh.ops.delete(bm,geom=remove,context='FACES')
 bm.to_mesh(me);bm.free();me.update()
 tree=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[list(f.vertices) for f in me.polygons])
 def cast(y,z,front=False):
  d=1 if front else -1
  hit=tree.ray_cast((10*d,y,z),(-d,0,0))[0]
  if hit is None:raise RuntimeError((name,y,z))
  if not front and hit.x> {'suv':-1.95,'hatchback':-1.45,'estate-car':-2.1,'family-sedan':-2.05,'city-bus':-5.8}[name]:print('unexpected surface',name,y,z,hit.x)
  return hit.x
 def mat(label,c,metal,rough):
  m=bpy.data.materials.new(label);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Base Color'].default_value=(*c,1)
  p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
  return m
 trim=mat('Recess',(.008,.011,.016),.08,.25)
 satin=mat('Satin',(.34,.36,.38),.83,.215)
 graphite=mat('Graphite',(.062,.07,.08),.65,.28)
 red=mat('ReflectorWine',(.24,.0015,.004),.32,.16)
 led=mat('StopLED',(.42,.0015,.002),.22,.13)
 white=mat('ReverseLens',(.51,.52,.49),.35,.16)
 amber=mat('SignalCell',(.57,.11,.004),.24,.17)
 plate=mat('Registration',(.008,.065,.34),.08,.39)
 items=[]
 def make(v,f,m,uv=False):
  part=bpy.data.meshes.new(m.name)
  part.from_pydata(v,[],f)
  part.materials.append(m)
  uvset=part.uv_layers.new(name='UVMap')
  for l in part.loops:
   if uv:xy=[(0,0),(1,0),(1,1),(0,1)][l.vertex_index]
   else:
    co=part.vertices[l.vertex_index].co;xy=(co.y+co.x*.13,co.z+co.x*.29)
   uvset.data[l.index].uv=xy
  part.update()
  o=bpy.data.objects.new(m.name,part)
  bpy.context.scene.collection.objects.link(o);items.append(o)
  return o
 def box(x,y,z,l,b,h,m,r=0):
  # Eight corners and outward faces, with small rolled-off edges.
  o=make([(x+i*l/2,y+j*b/2,z+k*h/2) for i in (-1,1) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]],
   [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
  if r:
   bm=bmesh.new();bm.from_mesh(o.data)
   bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(l*.44,b*.44,h*.44,r),segments=3,affect='EDGES')
   bm.to_mesh(o.data);bm.free()
  return o
 def strip(a,b,za,zb,h,m,delta=.005,steps=18):
  # Surface-following two-row strip, z control is the local centre.
  v=[]
  for i in range(steps+1):
   q=i/steps;y=a+(b-a)*q
   for j in [-.5,.5]:
    z=za+(zb-za)*q+j*h
    v.append((cast(y,z)-delta,y,z))
  f=[(i,i+1,i+3,i+2) for i in range(0,steps*2,2)]
  if a>b:f=[tuple(reversed(t)) for t in f]
  o=make(v,f,m)
  for poly in o.data.polygons:poly.use_smooth=True
  return o
 def front(a,b,za,zb,h,m,d=.006,steps=14):
  vs=[]
  for i in range(steps+1):
   t=i/steps;y=a+t*(b-a)
   for v in [-.5,.5]:
    z=za+t*(zb-za)+v*h
    vs.append((cast(y,z,True)+d,y,z))
  fs=[(i,i+2,i+3,i+1) for i in range(0,steps*2,2)]
  if b<a:fs=[tuple(reversed(f)) for f in fs]
  o=make(vs,fs,m)
  for f in o.data.polygons:f.use_smooth=True
 def disc(y,z,r,m,d=.006,sy=1):
  x=cast(y,z)-d
  v=[(x,y+r*sy*cos(-i*pi/10),z+r*sin(-i*pi/10)) for i in range(20)]
  make(v,[tuple(range(20))],m)
 def tag(y,z,x,d):
  sign=d
  box(x+d*.004,y,z,.024,.471,.165,trim,.007)
  # Blender +Y is left. Facing the rear, left edge of image is +Y.
  make([(x+d*.018,y+d*k*.22,z+j*.07) for k,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],plate,True)
  for k in [-1,1]:
   for j in [-1,1]:box(x+d*.02,y+k*.167,z+j*.055,.004,.012,.011,satin,.002)
 def place(front,z,cy=0):
  d=1 if front else -1
  x=d*max(d*cast(cy+y,z+t,front) for y in (-.225,-.12,0,.12,.225) for t in (-.074,0,.074))
  tag(cy,z,x,d)
  return x
 zplate={'estate-car':.754,'suv':.881,'hatchback':.767,'family-sedan':.632,'city-bus':.731}[name]
 zfront={'estate-car':.48,'suv':.49,'hatchback':.44,'family-sedan':.45,'city-bus':.48}[name]
 px=place(False,zplate,.046 if bus else 0)
 place(True,zfront,.046 if bus else 0)
 if not bus:
  low,high,offset,span,base,top,bumper={'estate-car':(.879,.989,.562,.839,1.077,1.344,.442),
  'suv':(1.042,1.137,.555,.823,1.265,1.515,.557),
  'hatchback':(.913,1.005,.51,.826,1.106,1.322,.454),
  'family-sedan':(.909,.989,.568,.833,1.165,1.345,.47)}[name]
  zmid=(low+high)/2
  clear=mat('DayLED',(.53,.65,.79),.3,.16)
  # Contoured grille slats and headlamp light guides.
  gz={'estate-car':.645,'suv':.764,'hatchback':.657,'family-sedan':.743}[name]
  head={'estate-car':.703,'suv':.904,'hatchback':.731,'family-sedan':.743}[name]
  spanG=.319 if sedan else .349
  ht=.051 if sedan else .128 if name=='suv' else .066
  front(-spanG,spanG,gz,gz,ht*2,trim)
  for direction in (-1,1):
   front(-spanG,spanG,gz+direction*ht,gz+direction*ht,.012,satin,.012)
   front(direction*spanG,direction*(spanG+.009),gz,gz,ht*2,satin,.012,2)
   inner=.43 if not sedan else .414
   front(direction*inner,direction*.804,head,head+.021,.078 if not sedan else .061,trim,.009)
   front(direction*inner,direction*.799,head+.007,head+.025,.013,clear,.02)
   for i in range(3):
    c=.548+i*.085
    front(direction*c,direction*(c+.049),head-.012,head-.012,.023,white,.017,4)
   front(direction*.783,direction*.811,head-.011,head,.019,amber,.019,2)
   q=.516 if name=='suv' else .433
   front(direction*.603,direction*.79,q,q+.023,.08,trim,.006)
   front(direction*.635,direction*.775,q+.012,q+.032,.012,satin,.011)
   front(direction*.627,direction*.69,q-.012,q-.008,.015,white,.015)
  for j in range(1,6):
   z=gz+ht*(j/3-1)
   front(-spanG+.009,spanG-.009,z,z,.006 if sedan else .009,graphite if j%2 else satin,.013)
  for j in (-1,1):
   front(j*.075,j*.324,.394 if not sedan else .51,.395 if not sedan else .51,.009,graphite,.012)
  for m,r,d in [(satin,.043,.021),(trim,.033,.024)]:
   x=cast(0,gz,True)+d
   make([(x,r*1.19*cos(t*pi/10),gz+r*sin(t*pi/10)) for t in range(20)],[list(range(20))],m)
  front(-.022,.018,gz-.012,gz+.011,.009,satin,.028,3)
  # Separate lamp bezel and red light guides. Only the LED element is driven.
  for side in (-1,1):
   a=offset*side;b=span*side
   strip(a,b,zmid-.009,zmid+.006,high-low+.006,trim,.006)
   strip(a+side*.006,b-side*.006,zmid-.009,zmid+.006,high-low-.008,red,.009)
   strip(a+side*.01,b-side*.007,high-.027,high-.01,.012,led,.013)
   strip(a+side*.019,b-side*.013,low+.01,low+.027,.009,led,.013)
   strip(a+side*.025,a+side*.12,zmid-.008,zmid,.018,white,.015,6)
   for i in range(6):
    y=b-side*(.025+i*.019)
    strip(y-side*.008,y,zmid-.006,zmid+.011,.016,led,.016,2)
   strip(a-side*.098,a,zmid+.004,zmid+.015,.028,trim,.008)
   strip(a-side*.091,a,zmid+.004,zmid+.015,.019,red,.010)
   strip(a-side*.086,a,zmid+.007,zmid+.018,.006,led,.012)
   strip(.635*side,.799*side,bumper,bumper+.002,.023,trim,.005)
   strip(.644*side,.786*side,bumper,bumper+.002,.012,red,.007)
   for yy in (.34,.708):
    disc(yy*side,bumper+.071,.011,graphite)
    disc(yy*side,bumper+.071,.007,trim,.007)
   # Small three-dimensional model designation strokes on the tail gate.
   for i,h in enumerate([.011,.021,.013,.019]):
    y=side*(.367+i*.021)
    strip(y,y+side*.014,zplate-.045,zplate-.043,h,satin,.008,2)
  strip(-.794,.794,bumper-.064,bumper-.064,.017,graphite,.004)
  strip(-.71,.71,bumper-.061,bumper-.061,.006,satin,.007)
  line=zplate+.099
  strip(-.306,.306,line,line,.028,trim,.007)
  strip(-.303,.303,line+.012,line+.012,.011,satin,.013)
  if sedan:
   strip(-.665,.665,.548,.548,.013,satin,.012)
  else:
   # Match the fired ceramic border to the original curved glazing. Clip
   # once per side, retaining only the outside ring behind the pane.
   b,t,wl,wr={'estate-car':(1.126,1.261,.473,.446),'hatchback':(1.152,1.258,.446,.408),'suv':(1.315,1.427,.511,.489)}[name]
   edge_points=[];edge_faces=[]
   def clip(poly,func):
    keep=[];outside=[]
    for j,q in enumerate(poly):
     p=poly[j-1]
     u,v=func(p),func(q)
     if (u<0)!=(v<0):
      on=p.lerp(q,u/(u-v))
      keep.append(on);outside.append(on)
     (outside if v<0 else keep).append(q)
    return keep,outside
   def width(p):return wl+(wr-wl)*(p.z-b)/(t-b)
   for patch in rear_patches:
    for plane in [lambda v:v.z-b,lambda v:t-v.z,lambda v:width(v)-v.y,lambda v:width(v)+v.y]:
     patch,outer=clip(patch,plane)
     if len(outer)>2:
      edge_faces.append(tuple(range(len(edge_points),len(edge_points)+len(outer))))
      edge_points.extend([(p.x+.0018,p.y,p.z) for p in outer])
     if len(patch)<3:break
   make(edge_points,edge_faces,trim)
   # Rear wiper, high level brake light and black window edge.
   for n in range(5):
    z=base+.018+n*(top-base-.045)/5
    strip(-.475,.475,z,z,.0011,graphite,.003)
   strip(-.285,.125,base+.042,base+.037,.015,trim,.015)
   strip(-.08,.34,base+.053,base+.068,.009,trim,.013)
   disc(-.285,base+.042,.021,trim,.019)
   strip(-.166,.166,top+.026,top+.026,.025,trim,.005)
   strip(-.155,.155,top+.026,top+.026,.014,led,.009)
  # Small unbranded medallion and inner insert.
  emblem=.966 if sedan else (.966 if name=='estate-car' else (1.078 if name=='suv' else .97))
  disc(0,emblem,.033,satin,.011,1.45)
  disc(0,emblem,.025,trim,.014,1.48)
  for y in [-.018,.0,.018]:strip(y-.008,y+.008,emblem-.006,emblem+.009,.007,satin,.019,2)
 else:
  # Motor compartment, ventilation, side reflectors and LED BRT destination.
  blue=mat('FleetBlue',(.008,.094,.265),.13,.27)
  whitebus=mat('FleetWhite',(.74,.75,.69),.1,.31)
  panel=mat('MatrixLED',(.95,.24,.01),.07,.3)
  box(-6.186,.046,1.156,.019,1.405,.454,trim,.008)
  for i in range(10):
   box(-6.196,.046,.966+.042*i,.022,1.389,.021,graphite,.006)
  for j in (-1,0,1):box(-6.203,.046+j*.55,1.155,.016,.012,.444,satin,.003)
  for z,h,m in [(1.534,.085,whitebus),(.847,.042,blue),(2.708,.069,blue)]:
   strip(-1.001,1.092,z,z,h,m,.006)
  for k in [-1,1]:
   y=.046+1.095*k
   box(-6.174,y,1.143,.036,.171,.827,trim,.014)
   for i,m in enumerate((red,white,red,red,amber)):
    z=.849+i*.146
    box(-6.196,y,z,.018,.151,.131,m,.007)
    if m==red:
     for n in range(4):box(-6.206,y,z-.041+n*.027,.01,.136,.011,led,.004)
   for j in range(4):
    box(-6.195,.046+k*(.37+.166*j),.51,.014,.162,.058,red if j%2 else white,.004)
  box(-6.188,.046,2.224,.025,1.084,.363,trim,.01)
  strip(-.985,1.075,1.482,1.482,.035,satin,.01)
  strip(-.985,1.075,.864,.864,.095,blue,.011)
  for k in (-1,1):
   for i in range(7):box(-6.18,.046+k*.823,1.014+i*.047,.014,.115,.012,trim,.003)
  for j,char in enumerate(['110101110101110','110101110101101','111010010010010']):
   for i,b in enumerate(char):
    if b=='1':box(-6.205,.046+(1-j)*.245+(1-i%3)*.054,2.224+(2-i//3)*.056,.016,.044,.044,panel,.004)
  # Thin side bands clear of glass and doors.
  for side in (-1,1):
   for z,h,m in [(.84,.09,whitebus),(.741,.059,blue)]:
    for start,end in [(-5.97,-4.39),(-2.38,1.036)]:
     v=[]
     for i in range(22):
      x=start+(end-start)*i/21
      for dz in (-h/2,h/2):
       hit=tree.ray_cast((x,side*4,z+dz),(0,-side,0))[0]
       v.append((x,hit.y+.004*side,z+dz))
     make(v,[(i,i+1,i+3,i+2) if side==1 else (i,i+2,i+3,i+1) for i in range(0,42,2)],m)
 # Triangulate only added details. Retain the source's split normals.
 for o in items:
  bm=bmesh.new();bm.from_mesh(o.data)
  bmesh.ops.triangulate(bm,faces=list(bm.faces))
  bm.to_mesh(o.data);bm.free()
 bpy.ops.object.select_all(action='DESELECT')
 for o in items+[car]:o.select_set(True)
 bpy.context.view_layer.objects.active=car
 bpy.ops.object.join()
 bpy.ops.object.material_slot_remove_unused()
 # Constrain the last 35 cm to the same measured length used by the traffic OBB.
 half=json.loads((D/'vehicles/fleet.json').read_bytes())[name]['dim'][0]*.5
 for sign in (-1,1):
  extent=max(sign*v.co.x for v in me.vertices)
  if extent<=half:continue
  for v in me.vertices:
   q=max(0.,(sign*v.co.x-extent+.35)/.35)
   v.co.x-=sign*(extent-half+.0001)*q
 me.update()
 repair_uv(me);me.calc_loop_triangles()
 data=dict(tris=len(me.loop_triangles),extent=[[round(op(v),5) for v in zip(*(a.co for a in me.vertices))] for op in (min,max)])
 bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),use_selection=True,export_format='GLB',export_yup=True,export_animations=False,export_skins=False,export_tangents=True)
 return data
if __name__=='__main__':
 result={n:build(n) for n in ('estate-car','family-sedan','city-bus','suv','hatchback')}
 (out/'bodies.json').write_text(json.dumps(result,indent=2))
 print(result)
