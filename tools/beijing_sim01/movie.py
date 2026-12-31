"""Lossless ordering. Encode every RGB capture exactly once and concatenate complete sections."""
from sources import *
import subprocess,sys,hashlib
from traffic import FPS,SECONDS
def encode(c):
 folder=D/'film'/c
 n=SECONDS[c]*FPS
 rows=(folder/'frames.jsonl').read_text('utf8').splitlines()
 assert len(rows)==n
 assert [json.loads(x)['n'] for x in rows]==list(range(n))
 for i in range(n):
  with Image.open(folder/f'{i:05d}.png') as im:
   assert im.size==(1920,1080)
   im.verify()
 run('ffmpeg','-loglevel','error','-y','-framerate','30','-start_number','0','-i',folder/'%05d.png','-frames:v',str(n),'-an','-c:v','libx264','-threads','8','-crf','15','-preset','fast','-pix_fmt','yuv420p','-video_track_timescale','30000','-movflags','+faststart',D/(c+'.mp4'))
 print('encoded',c,n,flush=True)
def run(*args):subprocess.run(args,check=True,cwd=D)
def verify():
 codes=list(VIEWS)
 files=[c+'.mp4' for c in codes]
 (D/'concat.txt').write_text(''.join("file '"+f+"'\n" for f in files),'utf8')
 run('ffmpeg','-loglevel','error','-y','-f','concat','-i','concat.txt','-c','copy','-movflags','+faststart','drive.mp4')
 movie=cv2.VideoCapture(str(D/'drive.mp4'))
 assert movie.get(cv2.CAP_PROP_FPS)==FPS
 i=0;result={};ims=[]
 for c in codes:
  n=SECONDS[c]*FPS;prev=None;diffs=[];examples=[];errors=[];single=cv2.VideoCapture(str(D/(c+'.mp4')))
  stamp=i
  for j in range(n):
   ok,im=movie.read()
   ok1,src=single.read()
   assert ok and ok1 and im.shape==(1080,1920,3) and np.array_equal(im,src)
   orig=cv2.imread(str(D/'film'/c/f'{j:05d}.png'))
   errors.append(round(float(cv2.absdiff(im,orig).mean()),3))
   if j in [0,n//4,n//2,n*3//4,n-1]:
    ims.append((f'{c} {j}',Image.fromarray(im[:,:,::-1])))
    examples.append([j,errors[-1]])
   small=cv2.resize(im,(320,180),interpolation=cv2.INTER_AREA)
   if prev is not None:diffs.append(round(float(cv2.absdiff(small,prev).mean()),3))
   prev=small;i+=1
  assert not single.read()[0]
  result[c]=dict(start=stamp,count=n,encodedVsRGB=examples,maxError=max(errors),avgError=round(float(np.mean(errors)),3),adjacentMAE=diffs,duplicates=diffs.count(0),maxAt=int(np.argmax(diffs))+1)
 assert not movie.read()[0] and i==sum(SECONDS.values())*30
 ts=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=pts_time','-of','json',str(D/'drive.mp4')]))
 err=max(abs(float(z['pts_time'])-k/FPS) for k,z in enumerate(ts['frames']))
 assert len(ts['frames'])==i and err<1e-6
 (D/'movie.json').write_text(json.dumps(dict(sections=result,frames=i,secs=i/FPS,max_pts_error=err),indent=1),'utf8')
 sheet(ims,5,360,D/'contact.jpg',.5625)
 print(i,'presentation timestamps checked. Duration',i/FPS,flush=True)
if __name__=='__main__':
 for c in sys.argv[1:] or VIEWS:
  if c!='verify':encode(c)
 if not sys.argv[1:] or 'verify' in sys.argv:verify()
