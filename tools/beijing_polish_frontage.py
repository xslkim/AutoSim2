"""Isolated architectural detail pass. Always compare against building-study."""
from pathlib import Path
import json,math,sys,runpy,subprocess,shutil,os,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish as p
import beijing_polish_study as prev
BASE=p.QA/'frontage'
CPU=p.CPU/'frontage'
SHOW=p.SHOW/'frontage'
SRC=p.SOURCE
ORIGINAL=p.cameras
def shot(code,key,eye,target,fov,kind,ref=None):
    return dict(id=key,eye=list(eye),target=list(target),hfov=fov,frame_wh=[1024,640],
                job=p.JOBS[code],sun=161.,alt=29.,ev=0.,traffic_s=0.,kind=kind,reference=ref)
def local10(x,y,z):
    a=math.atan2(54.87,177.94)
    return [-13866.44+math.cos(a)*x-math.sin(a)*y,15596.41+math.sin(a)*x+math.cos(a)*y,z]
def register():
    import beijing_polish_frontage_fit as fit
    estimates=fit.cameras()
    estimates.append(fit.entry_cam())
    estimates.append(fit.reverse_cam())
    check=fit.entrance_stone(*estimates[-2:])
    check['references']={key:p.sha(Path('E:/AutoSim2-input/BJ03/polish/01')/(key+'.png')) for key in check['views']}
    p.save(BASE/'entrance.json',check)
    allcams={}
    for code in p.JOBS:
        cams=[dict(p.read(f)['camera'],kind='calibrated') for f in sorted(
              (prev.SHOW/'model/Cycles/after'/code).glob('Ref_*.json'))]
        for row in estimates:
            if row['code']!=code:continue
            key=row['image']
            cams.append(shot(code,'View_'+key.replace('-','_'),row['eye'],row['target'],row['hfov'],'estimated',key))
            if 'frame_wh' in row:cams[-1]['frame_wh']=row['frame_wh']
        if code=='H01':
            cams.extend([shot(code,'Portal',[-13009.,13983.2,1.68],[-12977.6,14003.8,5.66],61.,'inspect'),
                         shot(code,'Loggia',[-13028.,14008.,1.7],[-13002.,14026.,8.5],68.,'inspect')])
        else:
            cams.extend([shot(code,'Arcade',local10(73.4,24.65,1.66),local10(79.,33.,2.75),78.,'inspect'),
                         shot(code,'WestShop',local10(60.3,16.7,1.68),local10(56.3,21.7,2.88),80.,'inspect')])
        allcams[code]=cams
    p.save(BASE/'fit.json',estimates)
    p.save(BASE/'views.json',allcams)
    # Two unopened cameras form a separate, model-only check.
    p.save(BASE/'holdout.json',{
     'H01':shot('H01','C',[-13023.,13995.45,1.67],[-12990.,14009.,5.45],72.,'blind'),
     'H03':shot('H03','D',local10(99.,13.,1.66),local10(80.,32.,4.),77.,'blind')})
    files=[]
    for job in p.JOBS.values():
        files.extend((SRC/job/'building-study').glob('*.py'))
        files.extend((prev.CPU/'after'/job).rglob('*.npz'))
    files.extend((prev.SHOW/'model').rglob('*.png'))
    files.extend([prev.BASE/'index.html',prev.BASE/'study-checks.json',prev.BASE/'lens.json'])
    if not (BASE/'prior.json').exists():
        p.save(BASE/'prior.json',{p.relative(f):p.sha(f) for f in files})
    print({k:len(v) for k,v in allcams.items()})

def assemble(code):
    job=p.JOBS[code]
    dest=BASE/'layer'/job
    dest.mkdir(parents=True,exist_ok=True)
    for folder in (SRC/job,SRC/job/'building-study',SRC/job/'frontage'):
        for f in folder.glob('*.py'):
            shutil.copyfile(f,dest/f.name)
    p.CPU=CPU
    p.SOURCE=BASE/'layer'
    p.build('after',code)

def versions(version):
    if version not in ('before','after'):raise ValueError(version)
    p.CPU=prev.CPU if version=='before' else CPU
    p.SHOW=SHOW/version
    p.cameras=lambda k:p.read(BASE/'views.json')[k]
    p.TARGET={k:[v['id'] for v in p.cameras(k)] for k in p.JOBS}

def blender(mode,version,*codes):
    versions(version)
    if mode in ('preview','join','linked'):
        p.cameras=ORIGINAL
    if mode=='hold':
        p.QA=BASE
    if mode=='shop':
        p.TARGET={'H03':['Arcade','WestShop']}
        mode='cycles'
    if mode=='extra':
        p.TARGET={'H01':['View_Q01_H01_F']}
        mode='cycles'
    if mode in ('recheck','reproof'):
        p.TARGET={'H01':['View_Q01_H01_R']}
        mode='proof' if mode=='reproof' else 'cycles'
    if mode=='proof':
        p.SHOW=p.SHOW/'draft'
    if mode not in ('preview','join','linked','hold','drive','proof','cycles'):raise ValueError(mode)
    sys.argv=['cycles','--',mode,'after',*codes]
    runpy.run_path(str(p.ROOT/'tools/beijing_polish_cycles.py'))

def command(*args):
    if '--' in args:
        blender(*args[args.index('--')+1:])
        return
    act,*tail=args
    if act=='register':return register()
    if act=='assemble':return assemble(*tail)
    if act=='build':
        for k in tail or p.JOBS:
            if k not in p.JOBS:raise ValueError(k)
            subprocess.run([sys.executable,'-B','-X','utf8',__file__,'assemble',k],check=True,cwd=p.ROOT)
        return
    if act in ('export','ueproof','ue'):
        import beijing_polish_frontage_engine as engine
        return engine.execute(act,*tail)
    if any(not v.isalnum() for v in args):raise ValueError(args)
    log=p.local(BASE/('-'.join(args)+'.log'))
    with log.open('wb') as f:
        subprocess.run([p.BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',__file__,'--',*args],
                       cwd=p.ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
    print(log)
if __name__=='__main__':command(*sys.argv[1:])
