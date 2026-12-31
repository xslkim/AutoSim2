"""Read a drive by frame number. ENU metres, RGB uint8, OpenCV pinhole axes.
    from tools.beijing_sim01.dataset import Drive
    d = Drive('H03')
    f = d[80]
    xyz = f['state']['actors'][1]['enu']
    m = f['T_camera_enu']
    k = f['K']
No resampling. Missing auxiliary frames return aux=None.
"""
from pathlib import Path
import json
import cv2
import numpy as np
ROOT=Path(__file__).resolve().parents[2]/'outputs/beijing_sim/01'
def transform(cam):
 origin=np.array(cam['eye'],float)
 f=np.array(cam['target'])-origin
 f/=np.linalg.norm(f)
 r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r)
 mat=np.eye(4)
 mat[:3,:3]=[r,np.cross(f,r),f]
 mat[:3,3]=-mat[:3,:3]@origin
 return mat
def image(p,flags):
 im=cv2.imread(str(p),flags)
 if im is None:raise IOError(p)
 return im
class Drive:
 def __init__(self,code,root=ROOT):
  self.code=code
  self.folder=Path(root)/'film'/code
  self.replay=Path(root)/'replay'/code
  self.calib=json.loads((self.folder/'camera.json').read_bytes())
  self.K=np.array(self.calib['K'],float)
  self.states=[json.loads(s) for s in (self.folder/'frames.jsonl').read_bytes().splitlines()]
  aux=Path(root)/'samples.json'
  data=json.loads(aux.read_bytes()) if aux.exists() else {}
  self.classes=data.get('classes',[])
  self.samples=data.get('samples',{}).get(code,{})
 def __len__(self):return len(self.states)
 def __getitem__(self,i):
  if not 0<=i<len(self):raise IndexError(i)
  s=self.states[i]
  assert s['n']==i
  n=f'{i:05d}'
  rgb=cv2.cvtColor(image(self.folder/(n+'.png'),cv2.IMREAD_COLOR),cv2.COLOR_BGR2RGB)
  output=dict(clip=self.code,rgb=rgb,state=s,K=self.K.copy(),T_camera_enu=transform(s['cam']),aux=None)
  if n in self.samples:
   def get(ext):return image(self.replay/(n+'-'+ext),cv2.IMREAD_UNCHANGED)
   depth=np.load(self.replay/(n+'-depth-m.npy'),allow_pickle=False)
   output['aux']=dict(depth_m=depth,instance=get('instance.png'),semantic=get('category.png'),
    foreground_valid=get('valid.png')>0,boxes=self.samples[n]['instances'],projections=self.samples[n]['projected'])
  return output
def read_latest(folder):
 """Read a completed slot from live, stream or pipe. Retry if the producer advanced."""
 folder=Path(folder)
 status=folder/'status.json'
 for _ in range(5):
  try:
   before=status.read_bytes()
   record=json.loads(before)
   if 'rgb' not in record:return None
   raw=(folder/record['rgb']).read_bytes()
   if before!=status.read_bytes():continue
   rgb=cv2.cvtColor(cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR),cv2.COLOR_BGR2RGB)
   assert record['frame']['n']==record['n']
   return record['frame'],rgb
  except (OSError,ValueError):continue
 return None
if __name__=='__main__':
 info={}
 for c in ('H03','F01','H01','H02','H06','C09'):
  d=Drive(c)
  frames=sorted(set([*map(int,d.samples),1]))
  for i in frames:
   v=d[i]
   assert v['rgb'].shape==(1080,1920,3)
   assert np.allclose(v['T_camera_enu']@[*v['state']['cam']['eye'],1],[0,0,0,1])
   a=v['aux']
   if a is None:assert i==1;continue
   for key in ['depth_m','instance','semantic','foreground_valid']:assert a[key].shape==(1080,1920)
   assert np.all(a['semantic'][a['foreground_valid']]>0)
   assert int(a['semantic'].max())<len(d.classes)
  for name in ['pipe','stream']:
   fr,rgb=read_latest(ROOT/name/c)
   assert fr==d.states[fr['n']] and rgb.shape==(1080,1920,3)
  info[c]=dict(frames=len(d),verifiedAux=len(d.samples),readLatest=True)
  print(c,info[c],flush=True)
 (ROOT/'loader.json').write_text(json.dumps(info,indent=1),'utf8')
