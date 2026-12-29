"""Shangdi architecture experiment. Reuse the delivered renderer, isolate every output."""
import sys
import runpy
import subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish as p

BASE=p.QA/'building-study'
ORIG=p.SOURCE
SHOW=p.SHOW/'building-study'
CPU=p.CPU/'building-study'

CAMS={k:[c['id'] for c in p.cameras(k) if c.get('reference')] for k in p.JOBS}
MODES=('registered','lens','draft','model','check','join','linked')

def build(code):
    import shutil
    # Each build gets its own module search path and process. Materialise the
    # original helpers in the sandbox, retaining the two authored overrides.
    for file in (ORIG/p.JOBS[code]).glob('*.py'):
        if file.name in ('joint.py','landmark.py'):
            continue
        dest=BASE/'layer'/p.JOBS[code]/file.name
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(file,dest)
    override='joint.py' if code=='H01' else 'landmark.py'
    assert (ORIG/p.JOBS[code]/'building-study'/override).exists()
    for file in (ORIG/p.JOBS[code]/'building-study').glob('*.py'):
        shutil.copyfile(file,BASE/'layer'/p.JOBS[code]/file.name)
    p.CPU=CPU
    p.SOURCE=BASE/'layer'
    p.build('after',code)

def render(phase, codes):
    assert phase in MODES
    lens=p.read(BASE/'lens.json')
    if phase in ('model','draft','check','join','linked'):
        p.CPU=CPU
    original=p.cameras
    def cameras(code):
        cams=original(code)
        for c in cams:
            if c.get('reference') and phase not in ('registered','check','join','linked'):
                c['hfov']=lens['detail' if c.get('closeup') else code]['test_fov']
        return cams
    p.cameras=cameras
    p.SHOW=SHOW/phase
    p.TARGET=CAMS
    sys.argv=['cycles','--',{'draft':'proof','check':'preview','join':'join','linked':'linked'}.get(phase,'cycles'),'after',*codes]
    runpy.run_path(str(p.ROOT/'tools/beijing_polish_cycles.py'))

def main():
    if '--' in sys.argv:
        phase,*codes=sys.argv[sys.argv.index('--')+1:]
        render(phase,codes)
        return
    action,*codes=sys.argv[1:]
    codes=codes or list(p.JOBS)
    assert all(k in p.JOBS for k in codes)
    if action=='build':
        for code in codes:
            subprocess.run([sys.executable,'-B','-X','utf8',__file__,'assemble',code],cwd=p.ROOT,check=True)
    elif action=='assemble':
        build(*codes)
    elif action in MODES:
        log=p.local(BASE/('-'.join([action,*codes])+'.log'))
        with log.open('wb') as f:
            subprocess.run([p.BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',__file__,
                            '--',action,*codes],cwd=p.ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
        print(log)
    else:
        raise ValueError(action)

if __name__=='__main__':main()

