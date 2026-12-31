"""From repository root, python -B tools/beijing_sim01/run.py --help."""
from pathlib import Path
import json,os,subprocess,time,argparse,threading
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
OUT=ROOT/'outputs/beijing_sim/01'
LOG=OUT/'logs'
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('mode',choices=['ab','import','check','film','live','bench','replay','mainview','stream','pipe','calibrate','city-review','city-import','car-import','fleet-import','fleet-stills'])
 p.add_argument('codes',nargs='*',default=['H03','F01','H01','H02','H06','C09'])
 p.add_argument('--hw',action='store_true')
 p.add_argument('--width',type=int,default=1920)
 p.add_argument('--warm',type=int,default=72)
 p.add_argument('--frames',type=int,default=0)
 p.add_argument('--seed',type=int,default=5901)
 p.add_argument('--density',choices=['normal','busy','survey'],default='busy')
 p.add_argument('--event',choices=['drive','stop'],default='drive')
 p.add_argument('--out',default='lab/trial')
 p.add_argument('--save-study-frames',action='store_true',help='save 150 test frames plus selected close-ups under lab/car-review')
 p.add_argument('--coachwork',action='store_true',help='opt-in car study, separate output path')
 p.add_argument('--reverse',action='store_true')
 p.add_argument('--fleet',choices=['stock','tad','meshy','select'])
 p.add_argument('--series',choices=['V01','V02','V03','V04'],default='V03')
 p.add_argument('--city5',action='store_true')
 p.add_argument('--record',action='store_true')
 a=p.parse_args()
 if a.density=='survey' and not a.city5:raise ValueError('Use --city5 for survey density')
 assert all(c in ['H03','F01','H01','H02','H06','C09'] for c in a.codes)
 dest=(OUT/a.out).resolve()
 assert dest.is_relative_to(OUT) and dest!=OUT and not dest.is_relative_to(OUT/'dispatch')
 if a.fleet and any(c not in ('H03','F01') for c in a.codes):p.error('Choose H03 and/or F01 for --fleet')
 if a.mode=='fleet-stills' and a.codes!=['F01']:p.error('Use fleet-stills F01')
 if a.mode=='city-review':
  if not a.city5 or any(c not in ('H03','F01') for c in a.codes):p.error('city-review F01 H03 --city5')
 if a.city5 or a.mode=='city-import':
  if a.fleet or a.coachwork or not dest.is_relative_to(OUT/'lab/city5'):p.error('Use --out lab/city5/<run> with --city5')
 elif a.fleet or a.mode in ('fleet-import','fleet-stills') or a.record:
  if not dest.is_relative_to(OUT/'lab/fleet4') or a.coachwork or (a.record and not a.fleet):raise ValueError('Use --out lab/fleet4/<run> with --fleet and no --coachwork')
 if a.save_study_frames and not a.coachwork:raise ValueError('Use --coachwork')
 if a.coachwork or a.mode=='car-import':
  if not dest.is_relative_to(OUT/'lab/car-review'):raise ValueError('Use --out lab/car-review/<run> for prototype vehicles')
 dest.mkdir(parents=True,exist_ok=True)
 LOG.mkdir(exist_ok=True)
 tag=a.mode+'-'+time.strftime('%Y%m%d-%H%M%S')
 plan=LOG/(tag+'.json')
 exe=Path(os.getenv('UE_EDITOR_CMD',r'C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'))
 cmd=[exe,ROOT/'ue/AutoSim2City/AutoSim2City.uproject','/Engine/Maps/Entry',f'-ExecutePythonScript={BASE/"scene.py"}',
 '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False',
 '-DDC=InstalledNoZenLocalFallback','-RenderOffscreen','-unattended','-NoSound','-nop4','-nosplash','-stdout','-FullStdOutLogOutput','-NoVSync','-d3d12',f'-abslog={LOG/(tag+"-engine.log")}']
 if a.hw:cmd+=['-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True,[/Script/Engine.RendererSettings]:r.SkinCache.CompileShaders=True']
 plan.write_text(json.dumps(dict(vars(a),tag=tag,cmd=list(map(str,cmd))),indent=2),'utf8')
 print(plan,flush=True)
 def sample():
  with plan.with_suffix('.csv').open('w') as io:
   io.write('unix_s,total_used_MiB,gpu_util_percent,power_W\n')
   while proc.poll() is None:
    s=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,utilization.gpu,power.draw','--format=csv,noheader,nounits'],text=True,creationflags=subprocess.CREATE_NO_WINDOW)
    print(time.time(),s.strip(),sep=',',file=io,flush=True)
    time.sleep(.45)
 env=dict(os.environ,BJ_SIM_PLAN=str(plan),AS2_VSM_PROBE='no_skirt_shadow',PYTHONDONTWRITEBYTECODE='1')
 with plan.with_suffix('.log').open('wb') as io:
  proc=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=io,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
  threading.Thread(target=sample,daemon=True).start()
  rc=proc.wait()
 done=plan.with_suffix('.txt')
 if rc or not done.exists() or not done.read_text('utf8').rstrip().endswith('DONE'):
  raise RuntimeError((rc,done))
 print('DONE',tag)
