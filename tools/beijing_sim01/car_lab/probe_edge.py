import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from inspect_geometry import *
for n in ('estate-car','hatchback','suv'):
 a=body(n);me=a.data
 print('MODEL',n)
 for m in ('glass','panel_gap_body'):
  verts={v for p in me.polygons if me.materials[p.material_index].name==m and p.center.x<-1.4 and p.center.z>1.015 and abs(p.normal.x)>.35 for v in p.vertices}
  rows=defaultdict(list)
  for v in verts:
   x,y,z=me.vertices[v].co
   rows[round(z,2)].append(round(y,3))
  print(m,[(z,min(y),max(y),len(y)) for z,y in sorted(rows.items())][:25])
