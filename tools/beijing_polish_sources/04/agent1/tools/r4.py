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
CPU=ROOT/'outputs/beijing_local/versions/polish04/agent1'
SHOW=ROOT/'outputs/beijing_show/polish04/agent1'
D=CPU.parents[1]/'polish02/agent1/after/after'
F=CPU.parents[1]/'polish03/agent1/after'
J={2:'H06',3:'C09',4:'F01',7:'H02'}
DUO={'H01':'shangdi-info','H03':'shangdi-ten'}
JOBS={**DUO,**{c:m.ASSIGNMENTS[i] for i,c in J.items()}}
p.JOBS=JOBS
p.CPU,p.QA,p.SHOW=CPU,A,SHOW
read,save,sha=p.read,p.save,p.sha
src=A/'source'
def base(c):return (D if c in DUO else F)/JOBS[c]
def paths(c,ver):return [CPU/ver/JOBS[c]/k for k in ['core','context']]
def views(c):return read(A/'views.json')[c]+read(A/'supplement.json')[c]+read(A/'safe.json')[c]
def photos(c):
    z={**read(A/'photos.json')[c],**read(A/'supp-photos.json')[c]}
    for v in read(A/'safe.json')[c]:z[v['id']]=z[v['id'].replace('Road04','Test04')]
    return z
def names(c):return read(A/'target.json')[c]+read(A/'more-targets.json')[c]
def key(f):return os.path.relpath(f,ROOT).replace(os.sep,'/')
def baseline():
    h={}
    def add(f,val=None):
        f=f.resolve()
        if key(f) not in h:h[key(f)]=sha(f)
        if val is not None:assert h[key(f)]==val,str(f)
    for f,v in read(B/'verified.json')['sha256'].items():add(B/f,v)
    for f,v in read(U/'baseline.json').items():add(ROOT/f,v)
    for what in ['images','sources','models']:
        for f,v in read(U/'verified.json')[what].items():add(ROOT/f,v)
    for f in [B/'verified.json',U/'verified.json',U/'cameras.json',U/'manifest.json',B/'added.json',B/'evidence.json']:add(f)
    for i,c in J.items():
        job=JOBS[c];src3=B.parent/f'agent{i}'/job/'overlay'/m.entry_file(job)
        add(B/(c+'.json'));add(src3,read(B/(c+'.json'))['result']['sha256'])
        for folder in m.sources(job)[2]:
            for f in folder.glob('*.py'):add(f)
    for c,j in DUO.items():
        for f in (U/'layer/after'/j).glob('*.py'):add(f)
    for parent in [p.OLD/'taiyanggong-north',D/'joined/shangdi/tower',*[base(c) for c in JOBS]]:
        for f in parent.rglob('*'):
            if f.suffix in ('.json','.npz'):add(f)
    file=A/'baseline.json'
    if file.exists():assert read(file)==h
    else:save(file,h)
    print('validated',len(h))
def package(c,ver):
    job=JOBS[c];dst=p.local(CPU/ver/job);before=ver=='before'
    if c in DUO:
        layer=A/'layer'/ver/job
        layer.mkdir(parents=True,exist_ok=True)
        for d in [U/'layer/after'/job]+([] if before else [src/job]):
            for f in d.glob('*.py'):
                if d==src/job:
                    if ver=='structure' and f.stem not in ('joint','landmark'):continue
                    if ver=='public' and f.stem in ('joint','landmark'):continue
                shutil.copyfile(f,layer/f.name)
        p.SOURCE=layer.parent
        p.CPU=CPU/'stage'/ver
        p.build('after',c)
        shutil.copytree(p.CPU/'after'/job,dst,dirs_exist_ok=True)
        if c=='H01':shutil.copytree(p.CPU/'after/joined/shangdi/tower',CPU/ver/'joined/shangdi/tower',dirs_exist_ok=True)
        p.CPU=CPU
    else:
        shutil.copytree(base(c),dst,dirs_exist_ok=True)
        from layers import install
        install(c,ver)
    assert read(base(c)/'views.json')==read(dst/'views.json')
    if before:compare(c)
def compare(c,store=True):
    import numpy as np
    parts=[(base(c)/name,CPU/'before'/JOBS[c]/name) for name in ['core','context']]
    if c=='H01':parts.append((D/'joined/shangdi/tower',CPU/'before/joined/shangdi/tower'))
    report={}
    for s,d in parts:
        ma=read(s/'section.json');mb=read(d/'section.json')
        assert ma==mb,(s,d)
        for b in ma['batches']:
            with np.load(s/b['file']) as x,np.load(d/b['file']) as y:
                assert set(x.files)==set(y.files) and all(np.array_equal(x[k],y[k]) for k in x.files),b['name']
                report[b['name']]=b['num_faces']
    if store:save(A/('zero-'+c+'.json'),report)
    else:assert read(A/('zero-'+c+'.json'))==report
    print('zero',c,report,flush=True)
if __name__=='__main__':
    act,*args=sys.argv[1:]
    if act=='baseline':baseline()
    elif act=='one':package(*args)
    elif act=='build':
        ver,*codes=args
        assert ver in ('before','after','structure','public','trial')
        for c in codes or JOBS:
            subprocess.run([sys.executable,'-B','-u','-X','utf8',__file__,'one',c,ver],check=True)

