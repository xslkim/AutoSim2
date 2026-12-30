"""Make a plain fictional fleet livery for the CC0 sedan. No real vehicle identity."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent/'.dev'
im=Image.new('RGB',(2048,1024),'#065076')
a=ImageDraw.Draw(im)
def y(h):return 1024-int(h*512)
def label(x,y,text,sz,fill):
 a.text((x,y),text,anchor='mm',font=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",sz),fill=fill)
for h1,h2,c in [(.39,.845,'#f1ad34'),(.375,.383,'#f5cd7d'),(.846,.854,'#e9d499'),(.413,.42,'#ac660e')]:
 a.rectangle((0,y(h2),2047,y(h1)),fill=c)
label(1024,y(.664),'京城出租',55,'#113653')
label(1024,y(.536),'B E I J I N G   T A X I',22,'#113653')
im.save(D/'livery.png')
im=Image.new('RGB',(512,128),'#f4f7ef')
a=ImageDraw.Draw(im)
label(256,60,'T A X I',100,'#11594f')
im.save(D/'sign.png')
im=Image.new('RGB',(512,140),'#0b4381');a=ImageDraw.Draw(im)
a.rounded_rectangle((8,7,504,133),radius=10,outline='#f6fcff',width=4)
label(256,67,'京 B·S0130',81,'#f6fcff')
im.save(D/'plate.png')

