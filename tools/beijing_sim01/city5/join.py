"""Lossless packet concatenation of independent routes. No transition frames, map links or captions."""
from pathlib import Path
import subprocess,json
G=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/city5'
routes=['H03','F01','H01','H02','H06','C09']
def read(p):return json.loads(p.read_bytes())
def probe(path):
 data=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,nb_frames,r_frame_rate,duration:packet=pts_time,duration_time','-of','json',str(path)])
 d=json.loads(data);s=d['streams'][0]
 times=sorted(float(p['pts_time']) for p in d['packets'])
 expected=max(abs(t-i/30) for i,t in enumerate(times))
 assert s['width']==1920 and s['height']==1080 and s['r_frame_rate']=='30/1' and expected<.00001
 return dict(s,timestampError=expected)
def join():
 n=0;results={}
 for c in routes:
  data=read(G/(c+'.json'));assert data['maxMAE']<7
  meta=probe(G/(c+'.mp4'));n+=int(meta['nb_frames'])
  assert int(meta['nb_frames'])==data['frames']
  results[c]=dict(meta,seconds=data['seconds'])
 (G/'list.txt').write_text(''.join("file '"+c+".mp4'\n" for c in routes),'utf8')
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',str(G/'list.txt'),'-an','-c','copy','-movflags','+faststart',str(G/'drive.mp4')],check=True)
 m=probe(G/'drive.mp4')
 assert int(m['nb_frames'])==n==1860
 results['drive']=m
 print(m)
 (G/'media.json').write_text(json.dumps(results,indent=2),'utf8')
 (G/'blind.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>前视相机</title><style>body{margin:0;background:black}video{width:100vw;height:100vh}</style><video controls playsinline autofocus src="drive.mp4"></video></html>','utf8')
if __name__=='__main__':join()
