"""Verify paired Cycles and UE captures and re-run the frozen traffic and shop tests."""
from pathlib import Path
import time, json
from PIL import Image
from shapely.geometry import Point
import beijing_polish as p
import beijing_polish_frontage as a
import beijing_polish_audit as qa
from beijing_polish_study_check import neighbor_check, spans

def package_checks():
    p.CPU=a.CPU
    current={k:qa.segment('after',k,j) for k,j in p.JOBS.items()}
    current['joint']=qa.joint('after')
    issues=qa.validates(dict(before=p.read(p.QA/'checks.json')['before'],after=current))
    closest=neighbor_check(a.CPU/'after/joined/shangdi/tower')
    if min(closest.values())<.02:issues.append('adjacent footprint')
    envelope={}
    cameras={}
    for code,job in p.JOBS.items():
        cams=p.read(a.BASE/'views.json')[code]
        d=a.CPU/'after'/job
        envelope[code]=spans(d/('context' if code=='H01' else 'core'),code,next(
            c for c in cams if c['id'].endswith('facade')))
        cars=list(qa._vehicles(d/'core'))
        for c in cams+[p.read(a.BASE/'holdout.json')[code]]:
            cameras[c['id']]=round(min(Point(c['eye'][:2]).distance(b) for _,_,b in cars),3)
        if min(cameras.values())<=0:issues.append('occluded camera')
        assert p.read(d/'views.json')==p.read(p.OLD/job/'views.json')
    rec=dict(geometry=current,paired_camera_vehicle_clearance_m=cameras,neighbor_sample_m=closest,
             calibrated_silhouette=envelope,issues=issues)
    p.save(a.BASE/'geometry.json',rec)
    print('Geometry',envelope,issues,min(closest.values()))
    if issues:raise ValueError(issues)
    return rec

def capture(engine,version,code,name):
    path=(a.SHOW/version/'Cycles/after' if engine=='Cycles' else a.SHOW/'UE'/version)/code/(name+'.png')
    return path

def check():
    unchanged={}
    for label,data in [('BJ13',p.read(p.QA/'sha256.json')['files']),('polish01',p.read(p.QA/'revision.json')),
                       ('building-study',p.read(a.BASE/'prior.json'))]:
        delta=[n for n,h in data.items() if p.sha(p.ROOT/n)!=h]
        if delta:raise ValueError(delta)
        unchanged[label]=len(data)
    views=p.read(a.BASE/'views.json')
    entries={}
    runs=set()
    for code,rows in views.items():
        for c in rows:
            for engine in ('Cycles','UE'):
                pair=[]
                for v in ('before','after'):
                    file=capture(engine,v,code,c['id'])
                    rec=p.read(file.with_suffix('.json'))
                    assert rec['camera']==c,(engine,file)
                    with Image.open(file) as im:
                        assert im.size==(2400,p.height(c,2400))
                        im.verify()
                    with Image.open(file) as im:
                        lo,hi=im.convert('L').getextrema()
                        assert hi-lo>60
                    if engine=='UE':
                        runs.add(rec['run'])
                        pair.append([rec[k] for k in ('camera','version','lighting','warmup','origin')])
                    else:
                        pair.append([rec[k] for k in ('camera','version','samples','exposure','device')])
                    entries[p.relative(file)]=p.sha(file)
                assert pair[0]==pair[1],(engine,c['id'])
    assert len(set(entries.values()))==len(entries),'duplicated formal frames'
    for name,h in p.read(a.BASE/'entrance.json')['references'].items():
        assert p.sha(Path('E:/AutoSim2-input/BJ03/polish/01')/(name+'.png'))==h
    drives={}
    for k,c in p.read(a.BASE/'holdout.json').items():
        dest=a.SHOW/'after/hold/after'/k/(c['id']+'.png')
        assert p.read(dest.with_suffix('.json'))['camera']==c
        with Image.open(dest) as im:im.verify()
        for v in p.sequence(k):
            dest=a.SHOW/'after/drive/after'/k/(v['id']+'.png')
            assert p.read(dest.with_suffix('.json'))['camera']==v
            with Image.open(dest) as im:
                assert im.width==768
                im.verify()
            drives[p.relative(dest)]=p.sha(dest)
    logs={}
    for tag in sorted(runs):
        f=a.SHOW/'QA'/tag
        rows=f.with_suffix('.txt').read_text('utf8').splitlines()
        console=f.with_suffix('.log').read_text('utf8',errors='replace').splitlines()
        slots=[x for x in rows if 'slots verified' in x]
        vsm=[x for x in console if 'Warning:' in x and 'VSM' in x]
        errors=[x for x in console if 'Error:' in x or ('Warning:' in x and 'material' in x.lower() and 'fail' in x.lower())]
        saves=sum(' SAVED ' in x for x in rows)
        assert rows[-1].endswith('DONE') and slots and saves==sum(map(len,views.values()))
        logs[tag]=dict(verified_meshes=len(slots),slots=sum(int(x.split()[-1]) for x in slots),
                       captures=saves,vsm=len(vsm),example=vsm[:1],errors=errors[:5])
        if errors:raise ValueError(errors[:3])
    files=[*a.BASE.glob('*.json'),*p.ROOT.glob('tools/beijing_polish_frontage*')]
    for job in p.JOBS.values():
        files.extend((a.SRC/job/'frontage').glob('*.py'))
        files.extend((a.CPU/'after'/job).rglob('*.npz'))
    files.extend((a.CPU/'after/joined/shangdi/tower').glob('*.npz'))
    src={p.relative(f):p.sha(f) for f in files if f.name!='checks.json'}
    p.save(a.BASE/'checks.json',dict(time=time.strftime('%Y-%m-%d %H:%M:%S'),unchanged=unchanged,
            paired=len(entries),ue=logs,source=src,renders=entries,drive_frames=drives))
    print(unchanged,logs,len(entries))

if __name__=='__main__':
    import sys
    if 'images' not in sys.argv:package_checks()
    if 'geometry' not in sys.argv:check()
