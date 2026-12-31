"""UE RGB <-> instance mask, optical-axis depth and oriented boxes; no detector or image edits."""
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from sources import *
from functools import lru_cache
from collections import Counter
from scipy.ndimage import label
from math import tan,cos,sin,radians,atan2
import math
CH=D/'check'
THRESHOLD=100 # at 1280, do not count a few pixels as a recognizable distant object
def projection(cam,width,height):
 center=np.array(cam['eye'])
 z=np.array(cam['target'])-center;z/=np.linalg.norm(z)
 x=np.cross(z,[0,0,1]);x/=np.linalg.norm(x)
 y=np.cross(z,x)
 return center,width/2/tan(radians(cam['hfov']/2)),np.stack((x,y,z))
def counts(a):
 return dict(Counter(('park_' if r['role']=='park' else 'wait_' if r['role']=='wait' else '')+r['cls'] for r in a))
@lru_cache(maxsize=1)
def components(c):
 meta=R(D/'survey'/(c+'.json'))
 old=np.load(D/'survey'/(c+'.npz'))['legacy']
 labels,n=label(cv2.dilate(old,np.ones((5,5),np.uint8)))
 from scipy.ndimage import find_objects,maximum_filter
 sizes={}
 for i,(y,x) in enumerate(find_objects(labels),1):
  length=max(x.stop-x.start-4,y.stop-y.start-4)/20
  cls='bus' if length>8 else 'motor' if length>3 else 'two' if length>1.15 else 'person'
  sizes[i]=dict(id=i,cls=cls,role='unknown',length=length,sd=[(x.start+x.stop)/40-150,(y.start+y.stop)/40-50])
 return meta,maximum_filter(labels,size=5),sizes
def depth(f):
 im=cv2.imread(str(f),cv2.IMREAD_UNCHANGED)
 assert im is not None and im.ndim==3
 return im[:,:,2]/100
def old(c,k):
 prefix=c+'-'+k+'-legacy'
 image=cv2.imread(str(CH/(prefix+'-id.png')))
 meta,labels,sizes=components(c)
 cam=R(CH/(prefix+'.json'))['v']
 h,w=image.shape[:2]
 pos,f,Rt=projection(cam,w,h)
 yy,xx=np.where((image==255).all(axis=2))
 Z=depth(CH/(prefix+'-depth.exr'))[yy,xx]
 world=(np.stack(((xx+.5-w/2)/f,(yy+.5-h/2)/f,np.ones(len(xx))),axis=-1)*Z[:,None])@Rt+pos
 loc=np.rint((((world[:,:2]-meta['origin'])@np.array(meta['basis']).T)+[150,50])*20).astype('int64')
 ok=(loc>=0).all(axis=1)&(loc<np.array(labels.shape[::-1])).all(axis=1)
 ids=labels[loc[ok,1],loc[ok,0]]
 result=[dict(sizes[i],px=int(n)) for i,n in Counter(map(int,ids)).items() if n>=THRESHOLD and i in sizes]
 return dict(visible=len(result),items=result,classes=counts(result),unknownPixels=len(xx)-int((ids>0).sum()),maskPixels=len(xx))
def mask_ids(mask):
 # 5x5x5 palette. RGBA8_sRGB conversion quantizes linear values.
 lut=np.full(256,-1,dtype=np.int16)
 lut[[113,156,188,213,235]]=np.arange(5)
 channels=lut[mask[:,:,::-1]]
 return (channels@np.array([1,5,25],np.int16))*np.all(channels>=0,axis=-1)
def boxes(cam,frame,img,path,mask=None,colors=None):
 h,w=img.shape[:2]
 pos,f,rt=projection(cam,w,h)
 result=[]
 angle=math.atan2(rt[2,1],rt[2,0])
 if mask is not None:ids=mask_ids(mask)
 for a in frame['actors']:
  if a['id']=='ego':continue
  p=np.array(a['enu'])
  l,b,t=a['box'];yaw=a['yaw']
  forward=np.array([cos(yaw),sin(yaw),0])*l/2
  right=np.array([sin(yaw),-cos(yaw),0])*b/2
  pts=np.array([p+i*forward+j*right+[0,0,k] for k in (0,t) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))])
  xyz=(pts-pos)@rt.T
  if xyz[:,2].min()<.1:continue
  uv=(xyz[:,:2]/xyz[:,2:]*f+[w/2,h/2])
  x0,y0=uv.min(axis=0);x1,y1=uv.max(axis=0)
  if x0>w or x1<0 or y0>h or y1<0:continue
  col=(72,208,255) if a['cls'] in ('courier','cyclist') else ((122,253,61) if a['cls']=='person' else (229,200,55))
  if mask is not None:
   rgb=colors[a['id']]
   i=int(round(np.dot(np.array(rgb)*6-1,[1,5,25])))
   yy,xx=np.where(ids==i)
   if len(xx)<THRESHOLD:continue
   test=((xx>=x0-2)&(xx<=x1+2)&(yy>=y0-2)&(yy<=y1+2)).mean()
  else:test=None
  result.append(dict(id=a['id'],xyxy=np.round([x0,y0,x1,y1],1).tolist(),inside=test))
  if x1-x0<24:continue
  iv=uv.round().astype(int)
  for j in range(4):
   for u,v in [(j,(j+1)%4),(j+4,(j+1)%4+4),(j,j+4)]:cv2.line(img,tuple(iv[u]),tuple(iv[v]),col,1,cv2.LINE_AA)
  cv2.putText(img,a['id'],(max(int(x0),0),max(int(y0-4),12)),cv2.FONT_HERSHEY_SIMPLEX,.42,col,1,cv2.LINE_AA)
 cv2.imwrite(str(path),img)
 return result
def current(c,k,d):
 prefix=c+'-'+k+'-'+d
 a=R(CH/(prefix+'.json'))
 col=R(CH/(prefix+'-colors.json'))
 mask=cv2.imread(str(CH/(prefix+'-id.png')))
 ids=mask_ids(mask)
 ns=np.bincount(ids.ravel(),minlength=126)
 result=[]
 for r in a['frame']['actors']:
  if r['id']=='ego':continue
  i=int(round(np.dot(np.array(col[r['id']])*6-1,[1,5,25])))
  if ns[i]>=THRESHOLD:result.append(dict(r,px=int(ns[i])))
 x=dict(visible=len(result),items=result,classes=counts(result),maskPixels=int((ids>0).sum()))
 if d=='busy':
  img=cv2.imread(str(CH/(prefix+'.png')))
  x['projection']=boxes(a['v'],a['frame'],img,CH/(prefix+'-boxes.png'),mask,col)
 return x
def run():
 report={}
 for c in VIEWS:
  report[c]={}
  for k in [v[0] for v in views(c)]+['front']:
   if not (CH/(c+'-'+k+'-busy-id.png')).exists():continue
   row=report[c][k]=dict(legacy=old(c,k),normal=current(c,k,'normal'),busy=current(c,k,'busy'))
   print(c,k,*[r['visible'] for r in row.values()],row['legacy']['unknownPixels'],row['legacy']['maskPixels'],row['busy']['classes'],flush=True)
 (D/'visibility.json').write_text(json.dumps(report,indent=1),'utf8')
if __name__=='__main__':run()
