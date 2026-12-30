"""Third-pass full streets, no modification of accepted or candidate packages."""
import sys,subprocess,shutil,math,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
A=HERE.parent
ROOT=A.parents[3]
sys.path[:0]=[str(HERE),str(ROOT/'tools'),str(A.parent/'dispatch/tools')]
import beijing_polish as p
import beijing_polish_parallel as m
CPU=ROOT/'outputs/beijing_local/versions/polish03/agent1'
SHOW=ROOT/'outputs/beijing_show/polish03/agent1'
p.QA,p.CPU,p.SHOW=A,CPU,SHOW
J={2:'H06',3:'C09',4:'F01',7:'H02'}
JOBS={c:m.ASSIGNMENTS[i] for i,c in J.items()}
p.JOBS=JOBS
def paths(c,ver):
    f=CPU/ver/JOBS[c]
    return [f/'core',f/'context']
def views(c):
    return p.read(A/(c+'.json'))['views']
def one(i):
    import beijing_polish_long as w
    import numpy as np
    from beijing_assets.shop_check import inspect
    import beijing_pack as pack
    c=J[i]
    d=w.dest(i)
    hand=p.read(d/'handoff.json')
    job=JOBS[c]
    meta0=m.VERSION/job
    result=w.finalize(i,hand['revision'])
    checks=p.read(d/'probes'/hand['revision']/'checks.json')
    cams,refs=w.cameras(i,d)
    extra=p.read(d/'holdout.json')
    photo={}
    for k,(ref,pic) in refs.items():
        assert p.sha(pic)==checks['photos'][k]['sha256']
        photo[k]=dict(ref=ref,pic=str(pic),sha=p.sha(pic))
    vs=[]
    for v in cams+extra:
        row=dict(v,job=job,sun=161.,alt=29.,ev=0.,traffic_s=0.)
        if v['id'] in photo:row['reference']=photo[v['id']]['ref']
        if v in extra:row['held']=True
        vs.append(row)
    assert len(set(v['id'] for v in vs))==len(vs)
    info=dict(result=result,job=job,agent=i,views=vs,photos=photo,hold=[v['id'] for v in extra],versions={})
    m.read_model(job)
    for ver,src in [('before',w.hand.pinned(i)),('after',d/'overlay'/m.entry_file(job))]:
        assert p.sha(src)==checks['models'][ver]['sha256']
        mesh,ir=m.read_model(job,src,return_ir=True)
        shop=inspect(ir)
        if i==2:
            fn=sys.modules[src.stem].build_greenery
            fn(ir,ir.batch(job+'_greenery').child((0.,0.,0.),0.))
        pack._validate(ir,p.read(meta0/'assignment.json')['bounds_xy_m'])
        stage=p.local(CPU/'stage'/ver/job)
        ir.write_section(stage)
        part=p.read(stage/'section.json')
        assert not part['instances'] and not part['lights']
        assert part['batches'][0]['num_faces']==checks['models'][ver]['faces']
        if i==2:assert part['batches'][1]['num_faces']==checks['models'][ver]['greenery_faces']
        meta=p.read(meta0/'core/section.json')
        idx=[]
        for mat in part['materials']:
            if mat not in meta['materials']:
                if any(x['name']==mat['name'] for x in meta['materials']):
                    mat=dict(mat,name='Pass03_'+mat['name'])
                meta['materials'].append(mat)
            idx.append(meta['materials'].index(mat))
        dst=p.local(CPU/ver/job)
        skipped=['core/section.json']
        mounted=[]
        for batch in part['batches']:
            prior,=[b for b in meta['batches'] if b['name']==batch['name']]
            assert not prior['point_attrs']
            with np.load(stage/batch['file'],allow_pickle=False) as ar:arr=dict(ar)
            arr['mat_indices']=np.asarray(idx,dtype=np.int32)[arr['mat_indices']]
            new=dst/'core'/prior['file']
            p.local(new).parent.mkdir(parents=True,exist_ok=True)
            np.savez_compressed(new,**arr)
            meta['batches'][meta['batches'].index(prior)]=dict(batch,category=prior['category'],file=prior['file'])
            skipped.append('core/'+prior['file'])
            mounted.append(batch['name'])
        stable={}
        for name in ('assignment.json','views.json','context','core'):
            file=meta0/name
            for f in (file.rglob('*') if file.is_dir() else [file]):
                key=f.relative_to(meta0).as_posix()
                if not f.is_file() or key in skipped:continue
                p.local(dst/key).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(f,dst/key)
                stable[key]=p.sha(f)
                assert stable[key]==p.sha(dst/key)
        for k in ('faces','verts'):meta['stats']['total_'+k]=sum(x['num_'+k] for x in meta['batches'])
        p.save(dst/'core/section.json',meta)
        info['versions'][ver]=dict(source=p.sha(src),stable=stable,changed={k:p.sha(dst/k) for k in skipped},mounted=mounted,shop={k:shop[k] for k in ('total','blocked')})
    p.save(A/(c+'.json'),info)
    print(c,len(vs),info['versions']['after']['shop'],mounted,flush=True)
if __name__=='__main__':
    action,*args=sys.argv[1:]
    if action=='one':one(int(args[0]))
    if action=='build':
        for i in J:subprocess.run([sys.executable,'-B','-X','utf8',__file__,'one',str(i)],check=True)
    if action in ('render','proof','detail','retake'):
        with (A/('-'.join([action,*args])+'.log')).open('wb') as out:
            subprocess.run([p.BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',HERE/'beijing_polish03_cycles.py','--',action,*args],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT,check=True)

