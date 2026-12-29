"""Isolated Shangdi replay and revision. Never enters any handoff/claim or publish commands."""
import hashlib
import json
import math
import os
from pathlib import Path
import random
import runpy
import subprocess
import sys
import time
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'outputs'
QA = OUT/'beijing_polish/01/agent1'
SOURCE = ROOT/'districts/polish01'
CPU = OUT/'beijing_local/versions/polish01'
SHOW = OUT/'beijing_show/polish01'
OLD = CPU.with_name('bj13-final')
JOIN = OUT/'beijing_city/bj13/shangdi'
JOBS = {'H01':'shangdi-info','H03':'shangdi-ten'}
TARGET = {'H01':['Ref_SD_01_facade','Route_01'],'H03':['Ref_SD_02_facade','BJ11_H03_01','BJ13_H03_01']}
BLENDER = Path(os.getenv('BLENDER_EXE',r'C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'))
sys.path.insert(0,str(ROOT/'tools'))

def read(file):
    return json.loads(file.read_bytes())

def local(path):
    if path.resolve()!=path or not any(path.is_relative_to(d) for d in (QA,CPU,SHOW)):
        raise ValueError(path)
    return path

def save(file,data):
    local(file).parent.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2)+'\n','utf8')

def relative(p):
    return p.relative_to(ROOT).as_posix()

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def refs():
    data=(OUT/'beijing_catalog/baidu.local.js').read_text('utf8').split(' = ',1)[1].strip().rstrip(';')
    return {k:dict(src=ROOT.parent/unquote(v['path']),date=v['date'],heading=v['heading'])
            for k,v in json.loads(data)['images'].items() if k.startswith(
             ('SD_01_','SD_02_','SD_detail_03','N01-SC-','N01-SJ-','H01-SJ-','H03-SJ-','H03-JJ-'))}

def baseline():
    import beijing_bj11 as b
    files=set()
    for job in JOBS.values():
        t=read(OLD/job/'assignment.json')
        for folder in b.folders(t):
            files.update(folder.glob('*.py'))
        files.update((OLD/job).rglob('*'))
    for job in read(JOIN/'sources.json'):
        p=OLD/job
        if b.q.digest(p,b.q.files(p))!=read(p/'receipt.json')['release'] or read(p/'receipt.json')['issues']:
            raise ValueError('Stale receipt '+job)
        files.update((p/'core').glob('*'))
        files.update(p/v for v in ['assignment.json','receipt.json','views.json'])
    files.update(JOIN.rglob('*'))
    for pattern in ('beijing_assets/**/*.py','beijing_catalog*','beijing_show*.py','beijing_pack*.py',
                    'beijing_bj*.py','beijing_guomao/ir_model.py','beijing_view_checks.py'):
        files.update((ROOT/'tools').glob(pattern))
    files.update((OUT/'beijing_show/BJ13').glob('*/D05.*'))
    files.add(OUT/'beijing_show/BJ13/cameras.json')
    return {**{relative(f):sha(f) for f in sorted(files) if f.is_file()},
            **{os.path.relpath(r['src'],ROOT).replace('\\','/'):sha(r['src']) for r in refs().values()}}

def lock(action):
    f=QA/'sha256.json'
    records=baseline()
    if action=='init' and not f.exists():
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
        if not head.startswith('21a505b'):raise ValueError(head)
        save(f,dict(commit=head,created=time.strftime('%Y-%m-%d %H:%M:%S'),files=records))
    old=read(f)['files']
    delta=[k for k in old.keys()|records.keys() if old.get(k)!=records.get(k)]
    save(QA/'hash-check.json',dict(count=len(records),changed=delta,checked=time.strftime('%Y-%m-%d %H:%M:%S')))
    if delta:raise ValueError(delta)
    print('Baseline verified',len(records))

def build(version,code):
    import numpy as np
    import beijing_bj11 as b
    import beijing_pack as pack
    from beijing_assets.shop_check import inspect
    if version not in ('before','after'):raise ValueError(version)
    job=JOBS[code]
    src=OLD/job
    dst=local(CPU/version/job)
    t=read(src/'assignment.json')
    folders=b.folders(t)
    if version=='after':folders.insert(0,SOURCE/job)
    sys.path[:0]=[str(d) for d in folders]
    recipe=runpy.run_path(str(folders[-1]/'build.py'))
    origin=recipe['ORIGIN']
    random.seed(2026)
    np.random.seed(2026)
    ir=pack.DistrictIR(t['wave']+'_'+job if version=='before' else 'polish01_'+job)
    for key in ('street','landmark','env','traffic'):
        root=ir.batch(job+'_'+key).child(origin,0.)
        recipe['build_'+key](ir,root)
    bounds=t['bounds_xy_m']
    pack._validate(ir,bounds)
    cams=[dict(v,eye=root.to_world(v['eye']),target=root.to_world(v['target'])) for v in recipe['VIEWS']]
    cams.extend(pack.reference_cameras(t,cams[0]['eye'][2],match_frame=True))
    cams.extend(t['diagnostics'])
    save(dst/'views.json',cams)
    if read(dst/'views.json')!=read(src/'views.json'):raise ValueError('Camera drift')
    save(dst/'assignment.json',t)
    stats={'core':ir.write_section(local(dst/'core'))}
    side=pack.DistrictIR('preview_only_'+job)
    for m in ir.materials:
        side.mat(m['name'],m['color'],m['kind'],m['rough'],m['metal'],m['emit'],m['tile_m'],**m['extra'])
    outer=side.batch(job+'_surroundings',category='preview_only')
    recipe['build_context'](side,outer.child(origin,0.))
    a,c,d,e=bounds
    margin=t['read_margin_m']
    pack._validate(side,[a-margin,c-margin,d+margin,e+margin])
    side.stats['preview_only']=True
    stats['context']=side.write_section(local(dst/'context'))
    save(dst/'shop_checks.json',inspect(ir))
    info=dict(stats=stats,origin=origin,bounds=bounds,views=len(cams),
              folders=[relative(d) for d in folders],
              modules={k:relative(Path(sys.modules[k].__file__)) for k in ('street','env_traffic','context','landmark','shichuang_tower','joint') if k in sys.modules})
    if version=='before':
        for part in ('core','context'):
            section=read(src/part/'section.json')
            if section!=read(dst/part/'section.json'):raise ValueError('Replay metadata mismatch '+part)
            for batch in section['batches']:
                with np.load(src/part/batch['file']) as x,np.load(dst/part/batch['file']) as y:
                    if any(not np.array_equal(x[k],y[k]) for k in x.files):raise ValueError(batch['name'])
        info['arrays_identical']=True
    save(dst/'build.json',info)
    print(code,version,info,flush=True)
    if code=='H01':
        tower=local(CPU/version/'joined/shangdi/tower')
        if version=='before':
            import shutil
            shutil.copytree(JOIN/'tower',tower,dirs_exist_ok=True)
        else:
            mod=runpy.run_path(str(SOURCE/job/'joint.py'))
            obj=pack.DistrictIR('shichuang_unique')
            mod['build'](obj,obj.batch('single_shichuang'))
            obj.write_section(tower)

def child(*args):
    subprocess.run([sys.executable,'-B','-X','utf8',__file__,*args],cwd=ROOT,check=True)

def blender(mode,*args):
    if not all(s.replace('-','').isalnum() for s in (mode,*args)):raise ValueError(args)
    log=local(SHOW/'QA'/('-'.join((mode,*args))+'.log'))
    log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('wb') as f:
        subprocess.run([BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',
                        ROOT/'tools/beijing_polish_cycles.py','--',mode,*args],cwd=ROOT,stdout=f,
                       stderr=subprocess.STDOUT,check=True)
    print(log)

def height(cam,w):
    x,y=cam.get('frame_wh',(16,9))
    return round(w*y/x)

def cameras(code):
    return [dict(v,job=JOBS[code],sun=161.,alt=29.,ev=0.,traffic_s=0.) for v in read(OLD/JOBS[code]/'views.json')]

def lines(code):
    if code=='H01':
        return [('north',[[-13010.56,13950],[-13031.81,13999]],False)]
    return [('ten',[[-13828.58,15602.59],[-13726.331,15634.12]],False),
            ('nine',[[-13517.35,15415.0],[-13499.66,15369.0]],False),
            ('eight',[[-13490.0,15001],[-13502.62,15031]],False)]

def sequence(code):
    shots=[]
    for label,(a,b),_ in lines(code):
        n=math.ceil(math.dist(a,b)/9)
        for i in range(n+1):
            xy=[s+(t-s)*i/n for s,t in zip(a,b)]
            shots.append(dict(id=f'{label}-{i:02}',eye=xy+[1.62],
                         target=[x+t-s for x,s,t in zip(xy,a,b)]+[1.32],
                         hfov=82,sun=161.,alt=29.,ev=0.,traffic_s=0.))
    return shots

def holdout():
    # Independent manifest stays separate from all modelling and preview cameras.
    rows = {}
    for c,name,eye,to in [('H01','A',[-13053.8,13992.0,1.68],[-13001.3,14016.,6.9]),
                          ('H03','B',[-13769.5,15623.0,1.64],[-13814.,15647.,6.2])]:
        rows[c]=dict(id=name,eye=eye,target=to,hfov=80.,sun=161.,alt=29.,ev=0.,traffic_s=0.)
    path=QA/'holdout.json'
    if not path.exists():save(path,rows)
    if read(path)!=rows:raise ValueError('Holdout registration changed')
    return rows

def main(action,*args):
    if action in ('init','verify'):
        lock(action)
        holdout()
    elif action=='part':build(*args)
    elif action in ('before','after'):
        lock('verify')
        for code in args or JOBS:child('part',action,code)
    elif action in ('preview','proof','cycles','hold','drive','join','linked'):blender(action,*args)
    elif action in ('export','ue'):
        import beijing_polish_export as ue
        getattr(ue,action)(*args)
    elif action in ('audit','gallery'):
        import beijing_polish_audit as review
        getattr(review,action)(*args)
    else:raise ValueError(action)

if __name__=='__main__':
    main(*sys.argv[1:])
