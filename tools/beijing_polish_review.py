"""Agent 1 local review assembly. No change to signed packages or submitted layers."""
from pathlib import Path
import sys,math,subprocess,shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish as p
import beijing_polish_parallel as m
A=p.QA/'review'
CPU=p.CPU/'review'
SHOW=p.SHOW/'review'
JOBS={'H06':2,'C09':3,'F01':4,'H02':7}
REV={2:'detail04',3:'detail03',4:'detail03',7:'polish03'}
def loc(code):
    i=JOBS[code]
    j=m.ASSIGNMENTS[i]
    return i,j,m.TASK/f'agent{i}'/j
def build(code):
    import numpy as np
    import beijing_polish_intake as intake
    i,j,d=loc(code)
    state,risks,_=intake.accept(d,j,i)
    assert state=='可人工复核' and not risks, (state,risks)
    src=d/'overlay'/m.entry_file(j)
    ctrl=m.read(d/'probes'/REV[i]/'checks.json')
    assert ctrl['models']['after']['sha256']==m.sha(src)
    old=m.VERSION/j
    out=p.local(CPU/'after'/j)
    m.read_model(j)
    mesh,ir=m.read_model(j,src,return_ir=True)
    st=p.local(CPU/'modules'/j)
    ir.write_section(st)
    part=m.read(st/'section.json')
    assert not part['instances'] and not part['lights']
    meta=m.read(old/'core/section.json')
    batch,=part['batches']
    prev,=[b for b in meta['batches'] if b['name']==batch['name']]
    assert not prev['point_attrs'] and batch['num_faces']==ctrl['models']['after']['faces']
    idx=[]
    mats=meta['materials']
    for mat in part['materials']:
        if mat not in mats:
            if any(v['name']==mat['name'] for v in mats):
                mat=dict(mat,name='Review_'+mat['name'])
            mats.append(mat)
        idx.append(mats.index(mat))
    stable={}
    for name in ('assignment.json','views.json','core','context'):
        f=old/name
        for s in (f.rglob('*') if f.is_dir() else [f]):
            if not s.is_file():continue
            k=s.relative_to(old).as_posix()
            if k in ('core/section.json','core/'+prev['file']):continue
            dst=p.local(out/k)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(s,dst)
            stable[k]=m.sha(dst)
            assert stable[k]==m.sha(s)
    with np.load(st/batch['file'],allow_pickle=False) as data:arrays=dict(data)
    arrays['mat_indices']=np.array(idx,dtype=np.int32)[arrays['mat_indices']]
    np.savez_compressed(out/'core'/prev['file'],**arrays)
    meta['batches'][meta['batches'].index(prev)]=dict(batch,category=prev['category'],file=prev['file'])
    for k in ['faces','verts']:
        meta['stats']['total_'+k]=sum(v['num_'+k] for v in meta['batches'])
    p.save(out/'core/section.json',meta)
    p.save(A/(code+'.json'),dict(agent=i,revision=REV[i],job=j,before=prev,after=batch,source=m.sha(src),
        baseline=ctrl['baseline'],unchanged=stable,rebuilt={k:m.sha(out/k) for k in ['core/'+prev['file'],'core/section.json']}))
    print(code,prev['num_faces'],'->',batch['num_faces'],len(stable),'immutable files',flush=True)
def shot(name,eye,hd,pitch,fov=101.45,wh=(1280,800)):
    x,y,z=eye
    a,b=map(math.radians,[hd,pitch])
    return dict(id='Review_'+name.replace('-','_'),eye=eye,target=[x+50*math.sin(a),y+50*math.cos(a),z+50*math.tan(b)],
                hfov=fov,frame_wh=list(wh),reference=name)
def views(code):
    if code=='HH':
        from beijing_polish_frontage import local10
        j='shangdi-ten'
        vs=[shot('Q06-HH-F',local10(52,6.2,2.15),24,6),shot('Q06-HH-R',local10(96,6.25,2.15),294,10)]
    elif code=='JJ':
        j='shangdi-ten'
        vs=[shot('Q01-H03-F',[-13507.1,15393.6,2.15],158.,-1.21,79.2,(1015,938)),shot('Q01-H03-R',[-13463,15363,2.15],268,1.5,79.21,(1015,938))]
    elif code=='SJ':
        j='shangdi-five'
        vs=[shot('Q06-SJ-F',[-13056,14048,2.15],94,5),shot('Q06-SJ-R',[-13010,14074,2.15],216,5)]
    else:
        i,j,d=loc(code)
        vs=m.read(m.VERSION/j/'views.json')
        for v in vs:
            if v['id'].startswith('Ref_'):v['reference']=v['id'][4:]
        refs={2:['H06-GJ-F','H06-GJ-R'],3:['C09-KD-F','C09-KD-R','Q01-C09-F','Q01-C09-R'],
              4:['F01-BR-F','F01-BR-R'],7:['N02-GL-F','N02-GL-R','Q06-GL-F','Q06-GL-R']}
        for v,key in zip(m.read(d/'diagnostic.json'),refs[i],strict=True):
            vs.append(dict({k:v[k] for k in ['eye','target','hfov','frame_wh','id']},reference=key))
        # Review alternatives retain the diagnostic submission in its original file.
        if i==3:
            vs=vs[:-3]+[shot('C09-KD-R',[-1322.2902,6710.3436,2.45],185.6,6.98,101.5,(1024,640)),
                        shot('Q01-C09-F',[-1345.3752,6683.3462,2.45],70,8.5,79.21,(1015,938)),
                        shot('Q01-C09-R',[-1306,6738,2.45],195,5.49,79.21,(1015,938))]
        if i==4:
            vs=vs[:-2]+[shot('F01-BR-F',[-5154,-10617,2.25],349.77,0,101.45,(1024,640)),
                        shot('F01-BR-R',[-5165,-10529,2.25],195,2,101.45,(1024,640))]
            vs.extend([shot('Q01-F01-F',[-5163,-10613,2.25],343,1.5,79.21,(1015,938)),
                       shot('Q01-F01-R',[-5164,-10492,2.25],167,2.5,79.21,(1015,938))])
        if i==2:
            vs=vs[:-1]+[shot('H06-GJ-R',[-12842,14356,2.25],93,3.48,101.45,(1024,640))]
            vs.extend([shot('H06-QH-F',[-12784,14257,2.25],38.5,0,101.45,(1024,640)),
                       shot('H06-QH-R',[-12859,14377,2.25],115,1,101.45,(1024,640))])
    return [dict(v,job=j,sun=161.,alt=29.,ev=0.,traffic_s=0.) for v in vs]
def parts(code,ver):
    older=ver=='before'
    if code=='HH':
        root=p.CPU/('building-study' if older else 'frontage')/'after/shangdi-ten'
    elif code=='JJ':
        root=p.CPU/('frontage' if older else 'junction')/'after/shangdi-ten'
    elif code=='SJ':
        return [p.CPU/'frontage/after/shangdi-info/core',
                (m.VERSION if older else CPU/'after')/'shangdi-five/core',
                (m.VERSION if older else CPU/'after')/'shangdi-hub/core',
                p.CPU/'frontage/after/joined/shangdi/tower']
    else:root=(m.VERSION if older else CPU/'after')/loc(code)[1]
    return [root/'core',root/'context']
def render(mode,*codes):
    log=p.local(SHOW/'QA'/('-'.join((mode,*codes))+'.log'))
    log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('wb') as f:
        process=subprocess.run([p.BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',
            p.ROOT/'tools/beijing_polish_review_cycles.py','--',mode,*codes],cwd=p.ROOT,stdout=f,stderr=subprocess.STDOUT)
    if process.returncode:raise RuntimeError(log.read_text('utf8',errors='ignore')[-900:])
    print(log)
if __name__=='__main__':
    action,*codes=sys.argv[1:]
    if action=='build':
        for c in codes or JOBS:subprocess.run([sys.executable,'-B','-X','utf8',__file__,'one',c],check=True)
    elif action=='one':build(*codes)
    elif action in ('proof','cycles','extra','regression','retake'):render(action,*codes)
    elif action in ('export','ueproof','ue'):
        import beijing_polish_review_engine as eng
        eng.execute(action,*codes)
    else:raise ValueError(action)
