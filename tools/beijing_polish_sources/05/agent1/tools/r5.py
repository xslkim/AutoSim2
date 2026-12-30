import sys,os,shutil,math,time,subprocess,json,hashlib
from pathlib import Path
from urllib.parse import unquote
T=Path(__file__).resolve().parent
A=T.parent
ROOT=A.parents[3]
U=A.parents[1]/'02/agent1'
B=A.parents[1]/'03/agent1'
sys.dont_write_bytecode=True
sys.path[:0]=[str(T),str(ROOT/'tools'),str(B/'tools')]
import beijing_polish as p
import beijing_polish_parallel as m
CPU=ROOT/'outputs/beijing_local/versions/polish05/agent1'
SHOW=ROOT/'outputs/beijing_show/polish05/agent1'
D=CPU.parents[1]/'polish02/agent1/after/after'
F=CPU.parents[1]/'polish03/agent1/after'
J={2:'H06',3:'C09',4:'F01',7:'H02'}
DUO={'H01':'shangdi-info','H03':'shangdi-ten'}
JOBS={**DUO,**{c:m.ASSIGNMENTS[i] for i,c in J.items()}}
p.JOBS=JOBS
p.CPU,p.QA,p.SHOW=CPU,A,SHOW
read,save,sha=p.read,p.save,p.sha
src=A/'source'
PRE=A.parents[1]/'04/agent1'
OLDCPU=CPU.parents[1]/'polish04/agent1'
DIS=A.parent/'dispatch'
for d in (A,CPU,SHOW):assert d.resolve()==d and d.name=='agent1' and d.parent.name in ('05','polish05')
def base(c):return OLDCPU/'after'/JOBS[c]
def paths(c,ver):return [CPU/ver/JOBS[c]/k for k in ['core','context']]
def views(c):return read(A/'views.json')[c]+read(A/'supplement.json')[c]+read(A/'safe.json')[c]
def photos(c):
    z={**read(A/'photos.json')[c],**read(A/'supp-photos.json')[c]}
    for v in read(A/'safe.json')[c]:z[v['id']]=z[v['id'].replace('Road04','Test04')]
    return z
def names(c):return read(A/'target.json')[c]+read(A/'more-targets.json')[c]
def key(f):return os.path.relpath(f,ROOT).replace(os.sep,'/')

def package(c,ver):
    job=JOBS[c];dst=p.local(CPU/ver/job);assert ver in ('after','structure','union','probe','calib','trial','west','rear');before=False
    if c in DUO:
        layer=A/'layer'/ver/job
        layer.mkdir(parents=True,exist_ok=True)
        for d in [U/'layer/after'/job,PRE/'source'/job]+([] if ver=='calib' else [src/job]):
            for f in d.glob('*.py'):
                if d==src/job:
                    if ver=='structure' and f.stem not in ('joint','landmark'):continue
                    if ver=='public' and f.stem in ('joint','landmark'):continue
                shutil.copyfile(f,layer/f.name)
        if ver=='trial' and c=='H03':shutil.copyfile(A/'trials/first-pass/step1.py',layer/'landmark.py')
        if ver in ('west','rear'):
            assert c=='H03'
            f=layer/'landmark.py';s=(A/'trials/first-pass/landmark.py').read_text('utf8')
            old,new=('w(37.8,44.1),w(21.52,56.55)','w(43.8,50.1),w(21.52,56.55)') if ver=='west' else ('(-13855.05, 15688.45), (-13846.71, 15681.25)','(-13863.55, 15685.85), (-13855.21, 15678.65)')
            assert s.count(old)==1
            f.write_text(s.replace(old,new),'utf8')
        p.SOURCE=layer.parent
        p.CPU=CPU/'stage'/ver
        p.build('after',c)
        shutil.copytree(p.CPU/'after'/job,dst,dirs_exist_ok=True)
        if c=='H01':shutil.copytree(p.CPU/'after/joined/shangdi/tower',CPU/ver/'joined/shangdi/tower',dirs_exist_ok=True)
        p.CPU=CPU
        if c=='H01' and ver in ('after','probe','trial'):courtyard(layer)
    else:
        shutil.copytree(base(c),dst,dirs_exist_ok=True)
        from layers import install
        install(c,ver)
    assert read(base(c)/'views.json')==read(dst/'views.json')
    

def courtyard(layer):
    import beijing_pack as pack,runpy
    source=layer/'context.py';s=source.read_text('utf8')
    start='    # Reverse view Q01-H01-R'
    end='    # Opposite sides of the median'
    back='    # Three reverse panoramas'
    stop='    # SI / N01-SJ reverse'
    assert all(s.count(q)==1 for q in [start,end,back,stop])
    s=s.replace(start,"    trash=root; courtyard=ir.batch('existing_forecourt').child(ORIGIN,0.);root=courtyard"+chr(10)+start).replace(end,"    root=trash"+chr(10)+end).replace(back,"    root=courtyard"+chr(10)+back).replace(stop,"    return"+chr(10)+stop)
    from island import patch
    s=patch(s,'    return'+chr(10)+stop)
    srcfile=p.local(A/'compiled/joined/context.py')
    srcfile.parent.mkdir(parents=True,exist_ok=True)
    srcfile.write_text(s,'utf8')
    scope=runpy.run_path(str(srcfile))
    ir=pack.DistrictIR('existing_forecourt')
    scope['build_context'](ir,ir.batch('discard').child(scope['ORIGIN'],0.))
    assert len(ir.buffers)==2
    ir.buffers=ir.buffers[1:]
    ir.instances=[];ir.lights=[]
    ir.write_section(p.local(CPU/'apron'))
    save(A/'apron.json',dict(source=sha(source),partial=sha(srcfile),groups=[start,back]))
if __name__=='__main__':
    ver,*codes=sys.argv[1:]
    for c in codes or JOBS:
        if len(codes)==1:package(c,ver)
        else:subprocess.run([sys.executable,'-B','-X','utf8',__file__,ver,c],check=True)
