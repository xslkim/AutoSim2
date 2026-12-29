"""Validate the second pass without changing any previous acceptance state."""
import sys,json,math,re
from pathlib import Path
from PIL import Image
from shapely.geometry import Point
from beijing_polish_duo import p,BASE,CPU,SHOW,REF,SRC,CODES,cameras
def geometry():
    import beijing_polish_audit as qa
    from beijing_polish_study_check import neighbor_check
    p.CPU=CPU/'after'
    p.holdout=lambda:p.read(BASE/'holdout.json')
    lines=p.lines
    from beijing_polish_duo import local10
    p.lines=lambda c:lines(c)+([('eastjoin',[local10(196.,4.65,0.)[:2],local10(178.,4.65,0.)[:2]],False)] if c=='H03' else [])
    g={c:qa.segment('after',c,j) for c,j in CODES.items()}
    g['joint']=qa.joint('after')
    orig=p.read(REF.parent/'checks.json')['before']
    issues=qa.validates(dict(before=orig,after=g))
    # The first acceptance expected the original vehicle count. Check every
    # original footprint and all extra parked cars rather than assuming parity.
    legacy={}
    for c,j in CODES.items():
        def cars(v):return list(qa._vehicles(CPU/v/'after'/j/'core'))
        old,new=cars('before'),cars('after')
        oldcars={v.wkb for _,_,v in old}
        remaining=[a for a,b,f in new if f.wkb not in oldcars]
        assert len(old)==len(oldcars) and oldcars<={v.wkb for _,_,v in new}
        assert not g[c]['vehicles']['issues'] and not g[c]['collisions']['issues']
        assert len(remaining)==(9 if c=='H03' else 0)
        # Project ENU centres onto the axes of the pre-existing parking bays.
        a=math.atan2(54.87,177.94)
        bays=[]
        for x,y in remaining:
            x+=13866.44;y-=15596.41
            s,t=x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)
            assert abs(t-22.4)<.12 and 77<s<150
            bays.append([round(s,3),round(t,3)])
        legacy[c]=dict(retained=len(old),new_parking=bays,added=len(remaining))
        g[c]['extra_camera_clearance']={v['id']:round(min(Point(v['eye'][:2]).distance(poly) for _,_,poly in new),3) for v in cameras(c)}
        assert min(g[c]['extra_camera_clearance'].values())>0
        assert p.read(BASE/('replayed-'+c+'.json'))['equal']
    # Record the legacy count diagnostic explicitly; all collision results and
    # exact centres above are mandatory even if the original count differs.
    import importlib.util
    roadsrc=p.ROOT/g['H01']['modules']['street']
    spec=importlib.util.spec_from_file_location('duo_street_info',roadsrc)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    road=mod.build_road_geometry()[3]
    a=math.radians(24.)
    mast=Point(-13015.23+6.9*math.cos(a),13976.59+6.9*math.sin(a))
    base=mast.buffer(.41)
    support={'center':list(mast.coords[0]),'radius':.41,'road_m':round(base.distance(road),3),
             'car_m':round(min(base.distance(poly) for _,_,poly in qa._vehicles(CPU/'after/after/shangdi-info/core')),3)}
    assert support['road_m']>.75 and support['car_m']>.05
    unexpected=[x for x in issues if x!='H03 collisions']
    near=neighbor_check(CPU/'after/after/joined/shangdi/tower')
    assert min(near.values())>.02
    assert set(issues)=={'H03 collisions'} and g['H03']['collisions']['vehicles']==len(legacy['H03']['new_parking'])+legacy['H03']['retained']
    assert orig['H03']['vehicles']['vehicles']==legacy['H03']['retained']
    assert all(g[c]['collisions']['vehicles']==g[c]['vehicles']['vehicles'] for c in CODES)
    east={k:{v:p.read(CPU/v/'after/shangdi-ten/drive.json')[k][-1] for v in ('before','after')} for k in ('runs','fixed')}
    cross=east['runs']
    assert all(x['id']=='eastjoin' for x in cross.values()) and cross['after']['bad']==cross['after']['hits']==0
    result=dict(geometry=g,previous_count_diagnostic=issues,issues=unexpected,traffic=legacy,sign_footing=support,neighbor=near,east=cross,east_no_traffic=east['fixed'])
    p.save(BASE/'geometry.json',result)
    print('checks',issues,legacy,min(near.values()))
    if unexpected:raise ValueError(unexpected)
def path(engine,ver,code,cam):
    root=SHOW/'UE'/ver if engine=='UE' else SHOW/ver/'Cycles/after'
    return root/code/(cam['id']+'.png')
def captures():
    frozen=p.read(BASE/'baseline.json')
    frozen.update(p.read(REF/'checks.json')['source'])
    changed=[name for name,h in frozen.items() if not (p.ROOT/name).is_file() or p.sha(p.ROOT/name)!=h]
    assert not changed,changed
    shots={}
    runs=set()
    for code,job in CODES.items():
        for f in (SRC/job).glob('*.py'):
            assert p.sha(f)==p.sha(BASE/'layer/after'/job/f.name)
        for cam in cameras(code):
            for engine in ('Cycles','UE'):
                pair=[]
                for ver in ('before','after'):
                    f=path(engine,ver,code,cam)
                    with Image.open(f) as im:
                        im.load()
                        assert im.size==(2400,p.height(cam,2400)) and im.convert('L').getextrema()[1]>75
                    meta=p.read(f.with_suffix('.json'))
                    assert meta['camera']==cam,f
                    shots[p.relative(f)]=p.sha(f)
                    fields=['camera','version','lighting','warmup','origin'] if engine=='UE' else ['camera','device','version','samples','exposure']
                    if engine=='UE':runs.add(meta['run'])
                    pair.append([meta[x] for x in fields])
                assert pair[0]==pair[1],f
    logs={}
    for run in sorted(runs):
        r=SHOW/'QA'/run
        txt=r.with_suffix('.txt').read_text('utf8')
        log=r.with_suffix('.log').read_text('utf8',errors='ignore')
        assert txt.rstrip().endswith('DONE')
        errors=[l for l in log.splitlines() if 'Error:' in l or ('Warning:' in l and 'material' in l.lower())]
        warnings=[l for l in log.splitlines() if 'Warning:' in l and ('VSM' in l or 'Virtual Shadow' in l)]
        slots=[int(n) for n in re.findall(r'slots verified \S+ (\d+)',txt)]
        assert len(slots)==sum(len(p.read(Path(f))['meshes']) for f in p.read(r.with_suffix('.json'))['files'])
        logs[run]=dict(images=txt.count('SAVED '),meshes=len(slots),slots=sum(slots),vsm=warnings,errors=errors)
    assert len(shots)==80 and len(set(shots.values()))==80
    source={p.relative(f):p.sha(f) for f in [*(f for job in CODES.values() for f in (SRC/job).glob('*.py')),*Path(__file__).parent.glob('beijing_polish_duo*.py')]}
    models={p.relative(f):p.sha(f) for f in CPU.rglob('*') if f.suffix in ('.npz','.json')}
    for f in [BASE/'cameras.json',BASE/'holdout.json',Path(__file__).with_name('beijing_polish_review_index.html')]:
        source[p.relative(f)]=p.sha(f)
    p.save(BASE/'verified.json',dict(unchanged=len(frozen),images=shots,sources=source,models=models,runs=logs))
    print('images',len(shots),'unchanged',len(frozen),'log',logs)
if __name__=='__main__':
    if 'geometry' in sys.argv:geometry()
    else:captures()
