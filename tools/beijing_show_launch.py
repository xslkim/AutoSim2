from beijing_show import *
import os,subprocess,argparse
parser=argparse.ArgumentParser()
parser.add_argument('tag')
parser.add_argument('ids',nargs='*')
parser.add_argument('--width',type=int,default=1920)
parser.add_argument('--warmup',type=int,default=80)
args=parser.parse_args()
ids=args.ids or [v['id'] for v in shots()]
jobs=[v for v in shots() if v['id'].startswith('D') and v['job'] in {x['job'] for x in shots() if x['id'] in ids}]
plan=OUT/'QA'/(args.tag+'.json')
files=[str(OUT/'export'/v['id']/'ue.json') for v in jobs]
assert all(Path(f).exists() for f in files)
save(plan,dict(ids=ids,files=files,width=args.width,height=round(args.width*9/16),warmup=args.warmup,out='UE' if args.width>=1920 else 'proof',tag=args.tag))
env=os.environ.copy()
env.update(AS2_SHOW_PLAN=str(plan),AS2_VSM_PROBE='no_skirt_shadow')
exe=Path(os.getenv('UE_EDITOR_CMD',r'C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'))
cmd=[exe,ROOT/'ue/AutoSim2City/AutoSim2City.uproject','/Engine/Maps/Entry',f"-ExecutePythonScript={ROOT/'tools/beijing_show_ue.py'}",
    '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False',
    '-DDC=InstalledNoZenLocalFallback','-RenderOffscreen','-unattended','-NoSound','-nop4','-nosplash','-stdout','-FullStdOutLogOutput']
with (OUT/'QA'/('UE-'+args.tag+'.log')).open('wb') as log:
    result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=2800,creationflags=subprocess.CREATE_NO_WINDOW)
print('engine exit',result.returncode)
