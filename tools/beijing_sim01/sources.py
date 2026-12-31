"""Local-only evidence. No network or edits to sources."""
from pathlib import Path
import json,cv2,numpy as np,os
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2]
S=ROOT/'outputs/beijing_show/polish05/agent1'
P=ROOT/'outputs/beijing_polish/05/agent1'
D=ROOT/'outputs/beijing_sim/01'
T=P/'traffic-library'
A=ROOT/'outputs/beijing_local/versions/polish05/agent1/after'
VIEWS=dict(H03=[0,2,1],F01=[0,2,3],H01=[0,2],H02=[1,2],H06=[1,0],C09=[4,1])
R=lambda f:json.loads(f.read_bytes())
def spec(c):return R(S/'export/after'/c/'ue.json')
def sheet(ims,n,w,out,ratio=.625):
 h=round(w*ratio)
 board=Image.new('RGB',(n*w,((len(ims)+n-1)//n)*(h+18)),'#1b1b1b')
 draw=ImageDraw.Draw(board)
 for i,(name,path) in enumerate(ims):
  im=Image.open(path) if isinstance(path,(str,Path)) else path
  im.thumbnail((w,h))
  x=i%n*w;y=i//n*(h+18)
  board.paste(im,(x+(w-im.width)//2,y))
  draw.text((x+5,y+h+1),name)
 board.save(out,quality=93)
def views(c):
 for i in VIEWS[c]:
  v=spec(c)['cams'][i];k=v['id']
  yield k,Path((R(P/'photos.json')[c]|R(P/'supp-photos.json')[c])[k][1]),S/'Cycles/after'/c/(k+'.png'),S/'UE/after'/c/(k+'.png')
if __name__=='__main__':
 d=D/'lab'
 d.mkdir(exist_ok=True,parents=True)
 for c in VIEWS:
  sheet([(k,p) for k,*paths in views(c) for p in paths],3,532,d/(c+'.jpg'))
 f=S/'street-film'
 v=cv2.VideoCapture(str(f/'BJ13-streets.mp4'))
 n=0;ims=[];rows=[]
 for s in R(f/'shots.json')['shots']:
  count=s['frames']
  for i in range(count):
   ok,img=v.read();assert ok
   if i in (0,count//3,count//2,count-1):
    ims.append((s['id']+' '+str(n+i),Image.fromarray(img[:,:,::-1])))
  rows.append(dict(s,first=n,end=n+count-1,scale=1.5*24/count if s['dynamic'] else 0))
  n+=count
 assert n==v.get(cv2.CAP_PROP_FRAME_COUNT)==540 and v.get(cv2.CAP_PROP_FPS)==24
 (D/'old-film.json').write_text(json.dumps(rows,indent=1))
 sheet(ims,4,336,d/'old.jpg',9/16)
