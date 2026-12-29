"""Agent 1 · isolated, reproducible second building comparison, E:/AutoSim2."""
import sys,math,os,subprocess,time,shutil,runpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish as p
from beijing_polish_frontage import local10,shot
REF=p.QA/'frontage'
OLD=p.CPU/'frontage/after'
OLD_SRC=p.SOURCE
BASE=p.QA.parents[1]/'02/agent1'
SHOW=p.SHOW.parent/'polish02/agent1'
CPU=p.CPU.parent/'polish02/agent1'
SRC=p.SOURCE.parent/'polish02'
CODES=p.JOBS
p.QA,p.CPU,p.SHOW=BASE,CPU,SHOW
def hh(key,x,y,heading,tilt,photo):
    a,b=math.radians(heading),math.radians(tilt)
    return shot('H03',key,local10(x,y,2.15),local10(x+40*math.cos(a),y+40*math.sin(a),2.15+40*math.tan(b)),101.45,'estimated',photo)
def register():
    cams=p.read(REF/'views.json')
    cams['H03'] += [r['cam'] for r in p.read(REF.parent/'review/manifest.json')['views'] if r['code']=='HH']
    cams['H03'] += [hh('Forecourt',73.5,5.1,49.,6.,'Q06-HH-F'),hh('EastEnd',192.,4.7,139.,10.,'Q06-HH-R')]
    p.save(BASE/'cameras.json',cams)
    if not (BASE/'holdout.json').exists():
        p.save(BASE/'holdout.json',{'H03':shot('H03','Blind_A',local10(129,10.,1.76),local10(83.,39.,9.),80.,'blind'),
            'H01':shot('H01','Blind_B',[-13018.,13984.,1.72],[-12976.,14014.,9.5],84.,'blind')})
def init():
    entries={}
    for code,job in CODES.items():
        for folder in (OLD_SRC/job,OLD_SRC/job/'building-study',OLD_SRC/job/'frontage'):
            entries.update({p.relative(f):p.sha(f) for f in folder.glob('*.py')})
        for folder in (OLD/job,OLD/'joined/shangdi/tower'):
            entries.update({p.relative(f):p.sha(f) for f in folder.rglob('*') if f.suffix in ('.npz','.json')})
        for name in (['joint','context','env_traffic'] if code=='H01' else ['landmark','env_traffic']):
            src=next(x for x in [OLD_SRC/job/'frontage'/(name+'.py'),OLD_SRC/job/(name+'.py')] if x.exists())
            dest=SRC/job/src.name
            assert dest==dest.resolve()
            dest.parent.mkdir(exist_ok=True,parents=True)
            if not dest.exists():shutil.copyfile(src,dest)
    entries.update(p.read(REF/'checks.json')['renders'])
    entries.update(p.read(REF.parent/'sha256.json')['files'])
    for f in (REF/'views.json',REF.parent/'review/manifest.json'):
        entries[p.relative(f)]=p.sha(f)
    f=BASE/'baseline.json'
    if f.exists():assert p.read(f)==entries
    else:p.save(f,entries)
    register()
def assemble(ver,code):
    assert ver in ('before','after')
    job=CODES[code]
    layer=p.local(BASE/'layer'/ver/job)
    layer.mkdir(parents=True,exist_ok=True)
    for folder in (OLD_SRC/job,OLD_SRC/job/'building-study',OLD_SRC/job/'frontage',SRC/job if ver=='after' else OLD_SRC/job/'frontage'):
        for f in folder.glob('*.py'):shutil.copyfile(f,layer/f.name)
    p.SOURCE=layer.parent
    p.CPU=CPU/ver
    p.build('after',code)
    if ver=='before':
        import numpy as np
        for part in [job+'/core',job+'/context']+(['joined/shangdi/tower'] if code=='H01' else []):
            base=OLD/part
            out=p.CPU/'after'/part
            meta=p.read(base/'section.json')
            assert meta==p.read(out/'section.json'),part
            for b in meta['batches']:
                with np.load(base/b['file']) as a,np.load(out/b['file']) as d:
                    assert all(np.array_equal(a[k],d[k]) for k in a.files),b
        p.save(BASE/('replayed-'+code+'.json'),dict(equal=True,baseline=p.relative(OLD),views=p.read(OLD/job/'views.json')))
def cameras(code):
    return p.read(BASE/'cameras.json')[code]
def choose(ver):
    assert ver in ('before','after')
    p.CPU=CPU/ver
    p.SHOW=SHOW/ver
    p.cameras=cameras
    p.TARGET={code:[v['id'] for v in cameras(code)] for code in CODES}
def run():
    args=sys.argv[1:]
    if '--' in args:
        mode,ver,*codes=args[args.index('--')+1:]
        original=p.cameras
        choose(ver)
        if mode in ('preview','join','linked'):p.cameras=original
        if mode in ('preview','drive'):
            base_lines=p.lines
            p.lines=lambda c:base_lines(c)+([('eastjoin',[local10(196.,4.65,0.)[:2],local10(178.,4.65,0.)[:2]],False)] if c=='H03' else [])
        if mode.startswith('draft'):
            p.SHOW=p.SHOW/mode
            mode='proof'
        sys.argv=['blender','--',mode,'after',*codes]
        runpy.run_path(str(p.ROOT/'tools/beijing_polish_cycles.py'))
        return
    act,*tail=args
    if act=='init':return init()
    if act=='register':return register()
    if act=='assemble':return assemble(*tail)
    if act in ('ue','ueproof','export'):
        import beijing_polish_duo_engine as engine
        if act=='export':
            for v in tail:
                choose(v)
                p.SHOW=SHOW
                engine.export(v)
        else:engine.ue('UE' if act=='ue' else 'proof',*tail)
        return
    ver,*codes=tail
    assert ver in ('before','after') and all(k in CODES for k in codes) and act.isalnum()
    log=p.local(BASE/('-'.join(args)+'.log'))
    with log.open('wb') as f:
        def call(cmd):
            r=subprocess.run(cmd,cwd=p.ROOT,stdout=f,stderr=subprocess.STDOUT)
            if r.returncode:raise RuntimeError(log.read_text('utf8',errors='ignore')[-1200:])
        if act=='build':
            for code in codes or CODES:call([sys.executable,'-B','-X','utf8',__file__,'assemble',ver,code])
        else:call([p.BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',__file__,'--',*args])
    print(log)
if __name__=='__main__':run()
