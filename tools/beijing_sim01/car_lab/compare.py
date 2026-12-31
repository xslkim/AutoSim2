"""Paired unscaled crops from the two UE sensor runs. No grade or synthesised frames."""
from pathlib import Path
import json,subprocess
from PIL import Image
import numpy as np
import cv2
D=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01'
folder=D/'lab/car-review'
read=lambda p:json.loads(p.read_bytes())
def frames(f):
 return [json.loads(x) for x in f.read_bytes().splitlines()]
def compare():
 sets=[('H03',30,(1090,450,1710,780),'旅行车 · 制动','对齐旧牌照凹槽，移除玻璃后的封板，增加后雨刷、倒车雷达、灯腔和独立发光条。'),
 ('F01',30,(1210,490,1830,820),'轿车 · 跟驰','恢复车身遮蔽贴图与双层车漆，调整后备厢饰条、尾灯和牌照。'),
 ('H03',140,(330,460,950,790),'对向 SUV · 让行','分离日行灯、前格栅和下进气口，保留原有轮组与驾驶员。'),
 ('F01',80,(290,352,910,682),'公交 · 进站','增加发动机舱格栅、组合尾灯、反光片和示意点阵屏。车辆仍为普通短车身。'),
 ('H01',140,(175,435,795,765),'SUV · 侧后','车窗、刹车灯、车漆和牌照在另一种光向下复核。'),
 ('C09',235,(1180,468,1800,798),'旅行车 · 背阴','检查阴影中灯组、后窗和轮廓，同种车型采用不同虚构号码。')]
 tests={};results=[]
 board=Image.new('RGB',(1240,6*330))
 for i,(c,n,r,name,note) in enumerate(sets):
  old=D/'film'/c;new=folder/'v3'/c
  a=frames(old/'frames.jsonl');b=frames(new/'frames.jsonl')
  assert a[:len(b)]==b
  cfg=read(old/'camera.json');cfg2=read(new/'camera.json')
  for k in ['K','image','rig_m','pp','light','capture','cvars','warm']:assert cfg[k]==cfg2[k],k
  delivery=read(new/'delivery.json')
  assert delivery['published']==list(range(len(b))) and not delivery['skipped']
  tests[c]=dict(frames=len(b),matched=True,ordered=True)
  oldfile=old/f'{n:05d}.png';newfile=new/f'proof{n:05d}.bmp'
  for j,f in enumerate([oldfile,newfile]):
   with Image.open(f) as picture:
    assert picture.size==(1920,1080)
    source=picture.convert('RGB')
    if j:source.save(folder/f'full{i}.png',compress_level=3)
    crop=source.crop(r)
    crop.save(folder/f'pair{i}-{j}.png')
    board.paste(crop,(j*620,i*330))
  results.append(dict(c=c,n=n,r=r,title=name,note=note,original=f'../../film/{c}/{n:05d}.png',now=f'full{i}.png'))
 board.save(folder/'comparison.png')
 (folder/'pairs.json').write_text(json.dumps(dict(tests=tests,items=results),ensure_ascii=False,indent=1),'utf8')
 print(tests)
 (folder/'index.html').write_text((Path(__file__).parent/'gallery.html').read_text('utf8').replace('__PAIRS__',json.dumps(results,ensure_ascii=False)),'utf8')
def movie(c):
 path=folder/'v3'/c
 mp4=folder/(c+'-pilot.mp4')
 subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i',str(path/'proof%05d.bmp'),'-frames:v','150','-an','-c:v','libx264','-crf','15','-preset','fast','-threads','6','-pix_fmt','yuv420p','-movflags','+faststart',str(mp4)],check=True)
 cap=cv2.VideoCapture(str(mp4));assert cap.get(cv2.CAP_PROP_FPS)==30
 delta=[]
 for i in range(150):
  ok,img=cap.read();assert ok
  delta.append(cv2.absdiff(img,cv2.imread(str(path/f'proof{i:05d}.bmp'))).mean())
 assert not cap.read()[0]
 cap.release()
 assert max(delta)<6
 print(c,'1:1 checked against all 150 BMPs. max MAE',max(delta))
if __name__=='__main__':
 compare()
 for c in ('H03','F01'):movie(c)
