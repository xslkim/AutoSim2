"""Procedural 8 x 8 material atlas. No real registration data is used."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import random,json
base=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/car-review/assets'
rng=random.Random(41513)
w,h=512,160
im=Image.new('RGB',(8*w,8*h))
ink=ImageDraw.Draw(im)
font=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf',83)
ascii=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',96)
names=[]
for n in range(64):
 bus=n>=56
 x0=n%8*w;y0=n//8*h
 bg,fg=(('#edb726','#1f2220') if bus else ('#093690','#edf2f9'))
 ink.rectangle([x0,y0,x0+w-1,y0+h-1],bg)
 ink.rounded_rectangle([x0+13,y0+10,x0+w-14,y0+h-11],9,outline=fg,width=3)
 tag='京'+rng.choice('AEFGHJKLMNPQ')+'·'+rng.choice('123456789ABDEHJKLNRST')+str(rng.randrange(1000,10000))
 assert tag not in names
 names.append(tag)
 for j,c in enumerate(tag):
  x=[65,131,174,216,274,332,391,449][j]
  if c=='·':ink.ellipse((x0+x-7,y0+73,x0+x+7,y0+87),fill=fg)
  else:ink.text((x0+x,y0+78),c,font=font if not j else ascii,fill=fg,anchor='mm')
im.save(base/'Registrations.png')
(base/'plate-list.json').write_text(json.dumps(names,indent=1,ensure_ascii=False),'utf8')
