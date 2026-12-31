import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from inspect_geometry import *
for name in ('estate-car','suv','family-sedan','hatchback'):
 a=body(name)
 print('MODEL',name)
 if name in ['estate-car','suv']:
  for y,z in [(0,1.25),(0,1.33),(.515,1.15),(0,1.198),(0,1.478)]:
   x=-4
   hits=[]
   for _ in range(8):
    q,co,no,i=a.ray_cast((x,y,z),(1,0,0))
    if not q:break
    x=co.x+.001
    hits.append((round(x,3),a.material_slots[a.data.polygons[i].material_index].name,round(no.x,2)))
   print(y,z,hits)
 codes={'paint_body':'.','glass':'G','trim_gloss_body':'g','trim_matte_body':'T','light_front_body':'L','reflector_body':'r','panel_gap_body':'*','Bezel':'b','PlateInk':'a','PlateBG':'a','plate':'p','lens':'l','light_front':'F','trim_gloss':'g','trim_matte':'t','lamp_housing_body':'i','lamp_amber_body':'y'}
 for i in range(34,8,-1):
  row=[surfaces(a,1,.025*y,i*.03) for y in range(38)]
  print('%5.2f'%(.03*i),''.join(codes.get(x[1],'?') if x else ' ' for x in row),' '.join(str(x[0]) if x else '   ' for x in row[::9]))
