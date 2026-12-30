"""Private candidate assembly. No write to signed deliveries or any agent source."""
import sys,shutil,os,runpy,subprocess,time
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=D.parent
assert D.name=='recheck-final01' and P.name=='agent1' and P.parent.name=='05'
sys.path.insert(0,str(P/'tools'))
import r5 as r
assert P==r.A
C=r.CPU; S=r.SHOW
def isolate():
    r.A=r.p.QA=D
    r.CPU=r.p.CPU=C/D.name
    r.SHOW=r.p.SHOW=S/D.name
    r.src=D/'stage-source'
    assert all(p.resolve()==p and p.name==D.name for p in [r.A,r.CPU,r.SHOW])
def start():
    import intake
    state=intake.snapshot()
    now=time.strftime('%Y-%m-%d %H:%M:%S')
    for i,c in r.J.items():
        x=state[c]
        assert x.get('revision')=='final01' and x['cameras'] and x['changed'],x
        j=r.JOBS[c];f=P.parent/f'agent{i}'/j/'probes'/x['revision']/r.m.entry_file(j)
        # Local staging interface required by the original loader. Never copied to production.
        out=D/'accepted'/j/f.name
        out.parent.mkdir(exist_ok=True,parents=True)
        if out.exists():assert r.sha(out)==x['draft']
        else:shutil.copyfile(f,out)
        assert r.sha(f)==r.sha(out)==x['draft']
        r.save(out.parent/'review.json',dict(sha256=x['draft'],status='temporary trial only',base=x['base']))
    r.save(D/'receipt.json',dict(timestamp=now,production=r.sha(P/'verified.json'),data=state))
    for f in list(r.read(P/'lock.json'))+['late','recipes']:
        shutil.copyfile(P/(f+'.json'),D/(f+'.json'))
    isolate()
    for old,new in [('after','before'),('after','after'),('apron','apron'),('union','union-before')]:
        shutil.copytree(C/old,r.CPU/new,dirs_exist_ok=True)
    for c in ['H06','C09','F01','H02','union']:
        print('Build',c,flush=True)
        subprocess.run([sys.executable,'-B','-X','utf8',__file__,'candidate',c],check=True)
    print('READY',now)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    op,*a=args
    if op=='prepare':start()
    else:
        isolate()
        if op=='candidate':
            if a[0]=='union':r.package('H02','union')
            elif a[0] in r.J.values():r.package(a[0],'after')
            else:raise ValueError(a)
        elif op=='contact':
            sys.modules["check"]=sys.modules[__name__]
            import wire
            wire.run()
        elif op=='checks':
            import geometry,overlap,siteaudit
            geometry.test('after');overlap.run();siteaudit.verify_extra()
        elif op in ('ray','flowcheck','drive','anchors_check','lane','seam','render'):
            sys.argv=[str(r.T/(op+'.py')),'--',*a]
            runpy.run_path(sys.argv[0],run_name='__main__')
        elif op=='preview':
            from render import setup,renderer,shoot
            for c in a or list(r.J.values()):
                cams=[v for v in r.views(c)+r.read(D/'evidence-extra.json').get(c,[])+r.read(D/'late.json').get(c,[]) if v['id'] in r.names(c) or v['id'] in ('Test03_H06_ZY_R','Check_Q35_EL_F','Check_Q35_CE_F','Test04_Q36_CY_R','Test03_Q26_MT_R','Review_C09_KD_R','Check_Q35_CE_R','Check_Q35_EL_R','Test04_Q35_TL_F','Review_F01_BR_F','Test04_Q36_CY_F','Test03_Q36_RC_R','Eval_CY_Road','Test04_Q35_JM_R','Test04_Q36_WS_R','Road04_Q36_WS_R')]
                cams.extend([v for v in r.read(D/'flows.json')[c] if v['id'] in ('Run04_F4','Run04_R3')])
                r.save(D/('cameras-'+c+'.json'),cams)
                for ver in ('before','after'):
                    sc,gpu=setup(8);parts=r.paths(c,ver)
                    for f in parts:renderer.load_section(sc,f,True,preview=f.name=='context')
                    shoot(sc,'proof',ver,c,cams,parts,960,8,gpu)
        else:raise ValueError(op)

