from pathlib import Path
from PIL import Image
import json,sys
from verify import M,read,save,take
V={
'Han':[('F01',30,1210,490,'汉 EV · 右前方跟车','后窗能否看见座椅、尾灯是否分层、后保险杠有没有多余的号牌位置。'),('H03',140,330,460,'汉 EV · 对向停车让行','观察日行灯、轮胎和挡风玻璃。路人和树影在三个版本中的位置保持一致。')],
'X':[('F01',210,1210,401,'荣威 MARVEL X · 隔车道并行','目标是远侧蓝色 SUV。白色轿车形成部分遮挡，可在行驶片段内观察前后轮和轮眉。'),('H03',30,1090,450,'荣威 MARVEL X · 减速制动','比较侧门曲面、贯通装饰件、刹车灯边缘以及后风挡的透光效果。')],
'Bus':[('F01',80,282,351,'北京公交 · 接近站台','比较后窗与进风格栅。两车均采用北京公交风格的试验涂装，车门和线路信息未与运营车辆标定。'),('H03',250,0,316,'北京公交 · 对向会车','同一交通槽位中的 12 米级车辆。左侧和下方遮挡来自场景内的其他交通参与者。')]}
notes={'Han':['上一轮通用三厢车，已修正车漆和灯组。','汉 EV 高精度底模，保留分层内饰、玻璃、车轮和门缝。选用于连续行驶。','车身轮廓完整。后窗不透光，保险杠仍有多余的牌照造型。'],
'X':['上轮 SUV 外形偏方，灯组和轮眉较简化。','车身网格较轻。车标、透明车窗和独立灯带更适合近景，选用于连续行驶。','侧面线条和车轮细节丰富，尾门字符有误，深色窗户无法看到车内。'],
'Bus':['上轮通用公交，车窗和电子屏已经过局部修整。','中车 12 米级底模，重做蓝白涂装、车尾检修格栅和侧面文字。','福田风格生成车体，重建窗面、灯组、轮轴和站牌。选用于连续行驶。']}
out=M/'frames';out.mkdir(exist_ok=True)
data=dict(views={},notes=notes)
sources=['stock','tad','meshy']
old=Image.new('RGB',(1860,990))
chosen=Image.new('RGB',(1240,990))
def build():
 for row,(name,views) in enumerate(V.items()):
  data['views'][name]=items=[]
  for c,n,x,y,title,tip in views:
   entry=dict(c=c,title=title,tip=tip,meta=f'{c}   /   第 {n} 帧   /   {n/30:.2f} s')
   for j,fam in enumerate(sources):
    p=take(fam,c)/f'proof{n:05d}.bmp'
    dst=out/f'{c}-{name}-{fam}'
    with Image.open(p) as src:
     im=src.convert('RGB');im.save(str(dst)+'.png',compress_level=2)
     tile=im.crop((x,y,x+620,y+330))
     tile.save(str(dst)+'-crop.png',compress_level=2)
     entry[fam]=[f'frames/{dst.name}-crop.png',f'frames/{dst.name}.png']
     if c==('H03' if name=='X' else 'F01'):
      old.paste(tile,(620*j,330*row))
      if j==0:chosen.paste(tile,(0,330*row))
   if c==('H03' if name=='X' else 'F01'):
    with Image.open(take('select',c)/f'proof{n:05d}.bmp') as src:chosen.paste(src.crop((x,y,x+620,y+330)),(620,330*row))
   items.append(entry)
  for gap in [5,15,30]:
   x,y,w,h=(620,151,680,760) if name=='Bus' and gap==5 else (650,338,620,500) if gap==5 else (750,340,420,330) if gap==15 else (810,384,300,240)
   entry=dict(c='F01',title=views[0][4].split(' · ')[0]+f' · 名义车尾距离 {gap} 米',meta=f'F01   /   静止标定   /   {w} × {h} px')
   for fam in sources:
    n=f'{fam}-{name}-{gap}'
    with Image.open(M/'calibration'/(n+'.png')) as im:im.crop((x,y,x+w,y+h)).save(out/(n+'.png'))
    entry[fam]=[f'frames/{n}.png',f'calibration/{n}.png']
   items.append(entry)
 for c in ('H03','F01'):
  with Image.open(take('select',c)/'proof00030.bmp') as im:im.convert('RGB').save(out/(c+'.jpg'),quality=96)
 old.save(M/'three.png');chosen.save(M/'comparison.png');save(M/'views.json',data)
def write():
 db=read(M/'views.json');db['perf']=read(M/'perf.json')
 template=Path(__file__).with_name('gallery.html').read_text('utf8')
 (M/'index.html').write_text(template.replace('__DATA__',json.dumps(db,ensure_ascii=False)),'utf8')
if __name__=='__main__':
 if '--html' not in sys.argv:build()
 if '--crops' not in sys.argv:write()
