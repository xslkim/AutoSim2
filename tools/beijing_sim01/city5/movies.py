"""Encode full UE time sequences without interpolation, then check all actual decoded frames against their sources."""
import numpy as np,cv2,subprocess,json,sys,time
from pathlib import Path
D=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/city5'
def read(p):return json.loads(p.read_bytes())
def encode(c,survey=False):
 count={'H03':450,'F01':450,'H01':180,'H02':240,'C09':270,'H06':270}[c]
 path=D/('survey' if survey else 'drives')/c
 dst=D/('survey-'+c+'.mp4' if survey else c+'.mp4');meta=dst.with_suffix('.json')
 if meta.exists() and dst.exists() and read(meta)['tag']==read(path/'timing.json')['tag']:return
 data=read(path/'delivery.json')
 assert data['published']==list(range(count)) and not data['skipped']
 frames=[json.loads(x) for x in (path/'frames.jsonl').read_bytes().splitlines()]
 assert len(frames)==count and all(f['n']==i and abs(f['t']-i/30)<.00001 for i,f in enumerate(frames))
 assert len(list(path.glob('proof*.bmp')))==count
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','30','-start_number','0','-i',str(path/'proof%05d.bmp'),'-frames:v',str(count),'-an','-c:v','libx264','-threads','6','-crf','15','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)],check=True)
 cap=cv2.VideoCapture(str(dst));assert cap.get(cv2.CAP_PROP_FPS)==30
 diffs=[]
 for i in range(count):
  ok,im=cap.read();assert ok and im.shape==(1080,1920,3)
  ref=cv2.imread(str(path/f'proof{i:05d}.bmp'))
  delta=np.mean(cv2.mean(cv2.absdiff(im,ref))[:3])
  diffs.append(float(delta))
 assert not cap.read()[0];cap.release()
 assert max(diffs)<7
 stats=dict(tag=read(path/'timing.json')['tag'],seconds=count/30,shape=[1920,1080],fps=30,frames=len(diffs),maxMAE=max(diffs),meanMAE=np.mean(diffs),bytes=dst.stat().st_size)
 meta.write_text(json.dumps(stats,indent=1))
 print(dst.name,stats,flush=True)
if __name__=='__main__':
 if '--survey' in sys.argv:
  for c in ['H03','F01']:encode(c,True)
 else:
  for c in sys.argv[1:] or 'H03 F01 H01 H02 H06 C09'.split():encode(c)
