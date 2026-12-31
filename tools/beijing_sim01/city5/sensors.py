"""Export separate frame diagnostics for the selected fleet. RGB video and replay inputs remain unmodified."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fleet4.verify import cv2,np,depth,mask_ids,seq,read,save,json,D
from traffic import CODES
M=D/'lab/city5'
names=dict(H03='辉煌国际',F01='南苑路和义南站',H01='实创大厦',H02='上地五街六街',H06='清河站',C09='太阳宫凯德')

from visibility import boxes
from collections import Counter
types=['background','car','taxi','van','bus','bicycle','scooter','cyclist','courier','person']
palette=np.array([[17,27,36],[63,147,223],[255,193,50],[86,211,215],[156,124,226],[174,226,93],[64,181,127],[35,220,207],[235,115,27],[250,107,142]],dtype='uint8')
page="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>车辆校验 · RGB 与标注</title><style>
body{background:#122028;color:#e5f0f3;margin:3%;font:15px system-ui;line-height:1.6}a{color:#75e0ca;text-decoration:none}article{padding:14px 0;border-bottom:1px solid #526069}section{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px}img{width:100%;display:block;margin-top:8px}span{margin-right:14px}h2{font-size:19px} @media(max-width:850px){section{grid-template-columns:1fr 1fr}}</style>
<a href="index.html">返回车辆对照</a><h1>六段车载传感器抽帧</h1><p>按行驶记录在 UE 中重新采集，按图打开原尺寸样本。RGB 是重放画面，时域照明会产生少量差异。深度图仅作预览，50 米以外按 50 米显示，亮色近、暗色远。原始 EXR 的红通道为光轴深度，单位厘米。分割按可见轮廓平涂，玻璃计入整车。图中铰接公交用整车近似框。标注另含两节车体和折棚的独立三维框，以及根据可见像素求出的二维框。投影框只画八角点均在镜头前且实例至少可见 100 像素的物体。</p><p>"""
page+=''.join('<span style="color:rgb(%d,%d,%d)">■ %s</span>'%(*rgb,label) for rgb,label in zip(palette[1:],['轿车及 SUV','出租车','厢式车','公交','自行车','摩托及电动车','骑行者','配送骑手','行人']))+'</p>'
def links(a):
 if 'hinge' not in a:return None
 import math
 xy=np.array(a['enu'][:2]);yaw=a['yaw']
 forward=lambda x:np.array([math.cos(x),math.sin(x)])
 pivot=xy-1.55*forward(yaw)
 def part(key,left,right,angle,width,height):
  center=pivot+(.5*(left+right))*forward(angle)
  return dict(mesh=key,enu=center.tolist()+[0.],yaw=angle,box=[right-left,width,height])
 # Body boxes are bottom-centre ENU. They include the full axle assemblies.
 angle=math.radians(a['hinge'])
 return [part('P00',.62,10.56,yaw,2.93,3.31),part('P01',-7.462,-.62,yaw-angle,2.54,3.31),part('P02',-.704,.704,yaw-.5*angle,2.44,3.16)]
result={};vehicle=[]
for c in CODES:
 p=M/'replay'/c;src=M/'drives'/c
 fr=seq(p);assert fr==seq(src)
 cam=read(p/'camera.json');base=read(src/'camera.json')
 for k in ('K','warm','pp','cvars','capture','light','rig_m','image'):assert cam[k]==base[k],k
 assert len(list(p.glob('*-id.png')))>=6
 for path in sorted(p.glob('*-id.png')):
  n=path.name[:5];f=fr[int(n)];table=read(p/(n+'-colors.json'))
  ids=mask_ids(cv2.imread(str(path)))
  im=cv2.imread(str(p/(n+'.png')));orig=cv2.imread(str(src/('proof'+n+'.bmp')))
  mae=float(cv2.absdiff(im,orig).mean())
  z=depth(p/(n+'-depth.exr'))
  assert z.shape==ids.shape==(1080,1920) and len(np.unique(ids))>1
  idmap={a:int(round(np.dot(np.array(rgb)*6-1,[1,5,25]))) for a,rgb in table.items()}
  typesByID=np.zeros(126,dtype='uint8')
  for a in f['actors']:
   if a['id']!='ego':typesByID[idmap[a['id']]]=types.index(a['cls'])
  labels=typesByID[ids]
  cv2.imwrite(str(p/(n+'-classes.png')),labels)
  cv2.imwrite(str(p/(n+'-instances.png')),ids.astype('uint8'))
  cv2.imwrite(str(p/(n+'-semantic.png')),palette[labels][:,:,::-1])
  rawdepth=np.nan_to_num(z,nan=50,posinf=50,neginf=50)
  cv2.imwrite(str(p/(n+'-depth.png')),np.where(rawdepth>0,(50-np.clip(rawdepth,0,50))*5.1,0).astype('uint8'))
  proj=boxes(f['cam'],f,im,p/(n+'-boxes.png'),cv2.imread(str(path)),table)
  focus={}
  for a in f['actors']:
   if 'asset' not in a or a['cls']=='person':continue
   id=a['id'];vals=z[ids==idmap[id]]
   if len(vals)<100:continue
   values=vals[(vals>0)&(vals<500)&np.isfinite(vals)]
   inside=next((r['inside'] for r in proj if r['id']==id),None)
   if inside is not None:vehicle.append(inside)
   focus[id]=dict(id=id,asset=a['asset'],pixels=len(vals),median_z_m=round(float(np.median(values)),3) if len(values) else None,inside=inside)
  visible=[]
  ns=np.bincount(ids.ravel(),minlength=126)
  for a in f['actors']:
   if a['id']=='ego':continue
   id=a['id'];index=idmap[id]
   if ns[index]<100:continue
   ys,xs=np.where(ids==index)
   if len(xs)<100:continue
   visible.append(dict(id=id,instance=index,category=a['cls'],asset=a.get('asset',a['model']),px=len(xs),
     visible_xyxy=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]))
  buses={a['id']:links(a) for a in f['actors'] if 'hinge' in a}
  info=dict(articulated=buses,visible=visible,n=int(n),time=f['t'],mae=round(mae,4),samples=focus,labels=types,instances=idmap,boxes=proj)
  result[c+n]=info
  save(p/(n+'-annotations.json'),dict(info,frame=f))
  stem=f'replay/{c}/{n}'
  header=names[c]+' · '+str(int(n))+' 帧　'+format(f['t'],'.2f')+' s'
  page+='<article><h2>'+header+'</h2><section>'+''.join(f'<a href="{stem}{suffix}.png">{label}<img loading="lazy" alt="{label}" src="{stem}{suffix}.png"></a>' for label,suffix in [('RGB',''),('投影框','-boxes'),('深度','-depth'),('语义','-semantic')])+'</section><p>'+''.join(f'<span><a href="{stem}-{suffix}">{label}</a></span>' for label,suffix in [('原始深度','depth.exr'),('类别编号','classes.png'),('实例编号','instances.png'),('参与者与框','annotations.json')])+'</p></article>'
(M/'sensors.html').write_text(page+'</html>','utf8')
stats=dict(count=len(result),sampled_projections=len(vehicle),min_target_fraction=float(min(vehicle)),mae_range=[min(r['mae'] for r in result.values()),max(r['mae'] for r in result.values())])
print(stats)
save(M/'sensors.json',dict(stats=stats,results=result))
