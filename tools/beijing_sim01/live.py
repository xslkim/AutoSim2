"""Interactive sensor console: python -B tools/beijing_sim01/live.py H03"""
import argparse,sys,time,subprocess,json,os
from pathlib import Path
from run import ROOT,BASE,OUT
from traffic import CODES
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('code',choices=CODES)
 ap.add_argument('--density',choices=['normal','busy','survey'],default='busy')
 ap.add_argument('--seed',type=int,default=5901)
 ap.add_argument('--width',type=int,default=960)
 ap.add_argument('--test',action='store_true')
 ap.add_argument('--coachwork',action='store_true',help='optional near-car prototype')
 ap.add_argument('--city5',action='store_true')
 ap.add_argument('--fleet',choices=['stock','meshy','tad','select'])
 ap.add_argument('--series',choices=['V01','V02','V03','V04'],default='V03')
 a=ap.parse_args()
 if a.density=='survey' and not a.city5:raise ValueError('Use --city5 for survey density')
 if sum(map(bool,(a.fleet,a.coachwork,a.city5)))>1:ap.error('Use one fleet at a time')
 name=('lab/city5/live/' if a.city5 else 'lab/fleet4/live/' if a.fleet else 'lab/car-review/live/' if a.coachwork else 'live/')+time.strftime('%Y%m%d-%H%M%S')
 path=OUT/name/a.code
 order=path/'control.json'
 view=None
 task=subprocess.Popen([sys.executable,'-B',BASE/'run.py','live',a.code,'--hw','--out',name,'--density',a.density,'--seed',str(a.seed),'--width',str(a.width)]+(['--city5'] if a.city5 else [])+(['--coachwork'] if a.coachwork else [])+(['--fleet',a.fleet,'--series',a.series] if a.fleet else []),cwd=ROOT)
 def send(action):
  if not order.exists():return
  f=order.with_suffix('.tmp')
  f.write_text(json.dumps(dict(action=action,nonce=time.time_ns())))
  for _ in range(15):
   try:
    f.replace(order)
    return
   except PermissionError:time.sleep(.003)
 def status():
  nonlocal view
  try:
   data=json.loads((path/'status.json').read_bytes())
   view=path/data['rgb']
   return data['frame']
  except (ValueError,OSError,KeyError):return None
 if a.test:
  results=[]
  def wait_for(pred):
   start=time.time()
   while task.poll() is None and time.time()-start<150:
    f=status()
    if f and pred(f):return f
    time.sleep(.012)
   raise RuntimeError('No response from UE')
  try:
   wait_for(lambda f:f['n']>3)
   send('pause');time.sleep(.4)
   frame=status();time.sleep(.3);assert status()['n']==frame['n']
   results.append(['pause',frame['n']])
   send('step');s=wait_for(lambda f:f['n']==frame['n']+1)
   results.append(['step',s['n']])
   send('reset');s=wait_for(lambda f:f['n']==0)
   results.append(['reset',s['n']])
   send('brake');s=wait_for(lambda f:f['n']>5 and f['actors'][0]['state']=='brake')
   results.append(['brake',s['n'],s['actors'][0]['acc']])
   send('run');s=wait_for(lambda f:f['n']>s['n']+1 and f['actors'][0]['state']!='brake')
   results.append(['run',s['n'],s['actors'][0]['acc']])
   from PIL import Image
   with Image.open(view) as im:
    assert im.size==(a.width,round(a.width*9/16)) and im.convert('L').getextrema()[1]>100
   print(results)
   (OUT/('lab/city5/live-test-'+a.code+'.json' if a.city5 else 'lab/fleet4/live-test-'+a.fleet+('-F01' if a.code=='F01' else '')+'.json' if a.fleet else 'lab/car-review/live-test.json' if a.coachwork else 'live-test.json')).write_text(json.dumps(dict(path=str(path),checks=results)))
  finally:
   send('quit')
   if task.wait(timeout=100):raise RuntimeError('UE failed')
  return
 import tkinter as tk
 from tkinter import ttk
 from PIL import ImageTk,Image
 win=tk.Tk();win.title('AutoSim2  ·  前视相机')
 image=ttk.Label(win);image.pack()
 label=tk.StringVar(value='正在加载 UE 5.9，请稍候')
 ttk.Label(win,textvariable=label,padding=12).pack()
 bar=ttk.Frame(win);bar.pack(pady=10)
 for name,k in [('行驶','run'),('制动','brake'),('暂停','pause'),('单步','step'),('复位','reset'),('退出','quit')]:
  ttk.Button(bar,text=name,command=lambda cmd=k:send(cmd)).pack(side='left',padx=3)
 def tick():
  if task.poll() is not None:
   label.set('本段结束' if task.returncode==0 else '加载失败，详见 logs')
   return
  fr=status()
  if fr and view and view.exists():
   try:
    with Image.open(view) as im:
     if a.fleet or a.city5:im.thumbnail((max(640,win.winfo_screenwidth()-88),max(360,win.winfo_screenheight()-236)),Image.Resampling.BILINEAR)
     pic=ImageTk.PhotoImage(im.convert('RGB'))
    image.configure(image=pic);image.image=pic
    ego,back=fr['actors'][:2]
    label.set(f"仿真时间 {fr['t']:.2f} s    自车 {ego['v']*3.6:.1f} km/h    后车 {back['v']*3.6:.1f} km/h    帧号 {fr['n']}")
   except OSError:pass
  win.after(28,tick)
 def close():
  send('quit');win.destroy()
 win.protocol('WM_DELETE_WINDOW',close)
 tick();win.mainloop()
if __name__=='__main__':main()
