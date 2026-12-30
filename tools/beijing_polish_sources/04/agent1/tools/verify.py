from r4 import *
import re,collections
from PIL import Image,ImageStat
def validate(write=True):
    baseline()
    for k,val in read(A/'camera-lock.json').items():assert sha(A/(k+'.json'))==val,k
    h={};counts=collections.Counter();runs={};sums={}
    def add(f):
        h[os.path.relpath(f,A).replace(os.sep,'/')]=sha(f)
    def image(c,k,v,mode,ver,w):
        out=SHOW/mode/ver/c/(k+'.png')
        assert out.stat().st_size>10000,out
        jsonfile=out.with_suffix('.json')
        data=read(jsonfile)
        assert data['camera']==v and v['traffic_s']==0 and v['sun']==161. and v['alt']==29.,out
        with Image.open(out) as im:
            assert im.size==(w,p.height(v,w)),(im.size,out)
            im.verify()
        if mode in ('UE','Cycles','hold'):
            with Image.open(out) as im:
                im.load()
                sd=ImageStat.Stat(im.convert('L')).stddev[0]
                assert sd>7,(sd,out)
        add(out);add(jsonfile);counts[mode+'/'+ver]+=1
        if mode in ('UE','ue-proof'):
            assert set(data['parts'])=={'context','core'}
            runs.setdefault((mode,ver),{}).setdefault(data['run'],set()).add(c)
            return [data[x]for x in ('origin','lighting','version','warmup')]
        return [data[x]for x in ('version','exposure','samples')]
    def pair(c,k,v,mode,w):
        x,y=[image(c,k,v,mode,ver,w)for ver in ('before','after')]
        assert x==y,(k,mode)
    for k,val in read(A/'extended-lock.json').items():
        assert sha(A/(k+'.json'))==val,k
        add(A/(k+'.json'))
    for name,h0 in read(A/'receipt.json').items():assert sha(ROOT/name)==h0,name
    for i,c in J.items():
        rec=read(A/'handoffs.json')[c]
        expected=rec['sha256']
        assert rec['status']=='已接入' and rec['accepted']==expected
        for r in ('structure','after'):
            assert read(paths(c,r)[0].parent/'build.json')['sha256']==expected
        assert sha(A/'accepted'/JOBS[c]/m.entry_file(JOBS[c]))==expected
    assert read(A/'seam-source.json')['original_hash']==read(A/'handoffs.json')['H02']['sha256']
    for j in read(A/'mobile-crossings.json').values():assert not j['after']
    for j in read(A/'inspect-after.json').values():
        assert not j['crossings'] and len(j['changed'])==1 and j['changed'][0].endswith('_traffic')
    for f in ['extended-lock','safe','intake','anchors','mobile-crossings','anchors-check','site-audit','inspect-after','handoffs','notes']:
        add(A/(f+'.json'))
    for f in [A/'replay.ps1',A/'recheck.ps1',A/'sky-before.json',A/'sky-after.json',A/'probe-pairs.json',T/'sitecheck.cjs']:add(f)
    for c in JOBS:add(A/('zero-'+c+'.json'))
    for name in ['index.html','blind.html']:
        f=A/name
        if not write:assert sha(f)==read(A/'verified.json')['sha256'][name]
    loc=read(A/'anchors-check.json')
    assert len(loc['C09']['steps'])==6 and all([e[1]for e in row]==[.25,.35,.45,.55,.65]for row in loc['C09']['steps'].values())
    assert all('BrtColBlue' in e[0] for e in loc['F01']['columns'].values()) and len(loc['F01']['columns'])==4
    assert not any(e and 'BrtColBlue' in e[0] for e in loc['F01']['gaps'].values())
    assert all('Sidewalk' in e[0] for e in loc['H03']['bikes']) and 'Tactile' in loc['F01']['west_crossing'][0]
    z=read(A/'site-audit.json')
    assert min(z['H06']['clearance_to_road'],z['H06']['clearance_to_bark'])>0 and min(y['road_m'] for y in z['H02']['adopted'])>0
    assert all(not q['traffic']['issues'] and not q['driving']['issues'] for q in read(A/'inspect-after.json').values())
    a=read(A/'lines.json')['H03']['after']['paint']
    assert not a['straight_faces'] and a['turn_heads']==2 and min(a['stop_clearance_m'],a['crosswalk_clearance_m'])>0
    for c in JOBS:
        for section in ['fixed','runs']:
            def faults(v):
                return {r['id']:(r['bad'],r['hits']) for r in read(A/(c+'-'+v+'-drive.json'))[section] if r['hits']or r['bad']}
            assert faults('before')==faults('after'),(c,section)
    for c in JOBS:
        for v in ['before','after']:add(SHOW/'export'/v/c/'ue.json')
    assert len({v['id'] for c in JOBS for v in views(c)if v['id'].startswith('Test04_')})==36
    for ver in ('before','after','structure'):
        for f in (CPU/ver).rglob('*'):
            if f.suffix in ('.json','.npz'):add(f)
    for f in (CPU/'union').rglob('*'):
        if f.suffix in ('.json','.npz'):add(f)
    add(A/'seam-source.json')
    for f in (SHOW/'seam/after/H01').glob('*.json'):
        v=read(f)['camera'];pair('H01',v['id'],v,'seam',1280)
    for folder in [src,T,A/'accepted']:
        for f in folder.rglob('*'):
            if f.suffix in ('.py','.html','.json'):add(f)
    for f in ['views','flows','holdout','photos','target','camera-lock','evidence-extra','lines','geometry-before','geometry-after','ray-before','ray-after','extra-ray','flowcheck-after','flowcheck-before','lanes-after','baseline']:
        add(A/(f+'.json'))
    for f in A.glob('*-drive.json'):add(f)
    for c in JOBS:
        compare(c,store=False)
        for ver in ['before','after']:
            block=read(A/('geometry-'+ver+'.json'))[c]
            assert not any(block[n]['issues'] for n in ['traffic','view','vehicles']) and not block['shops']['blocked']
            ray=read(A/('ray-'+ver+'.json'))[c]
            for k in names(c)+[w['id']for w in read(A/'safe.json')[c]]:
                r=ray[k]
                assert not r['up'] and not any(r['sides']) and block['gaps'][k]>1.2 and r['down'],(k,r)
                if k.startswith('Road04'):assert 'Asphalt'in r['down'][2]
            for v in read(A/'flows.json')[c]+read(A/'holdout.json')[c]:
                r=ray[v['id']]
                assert not r['up'] and not any(r['sides']) and 'Asphalt' in r['down'][2] and block['gaps'][v['id']]>1.2,(v,r)
            assert not any(x['bad']or x['hits']for x in read(A/('flowcheck-'+ver+'.json'))[c]['fixed'])
            assert all(o[0].endswith('_traffic')for row in read(A/('flowcheck-'+ver+'.json'))[c]['runs']for o in row['obstructions'])
        assert read(base(c)/'views.json')==read(paths(c,'after')[0].parent/'views.json')
        for _,path in photos(c).values():add(Path(path))
        for v in views(c):
            k=v['id']
            if k not in names(c):pair(c,k,v,'review',800);continue
            for mode,w in (('proof',928),('ue-proof',960),('empty',928),('Cycles',1920),('UE',1920)):
                pair(c,k,v,mode,w)
            image(c,k,v,'structure','structure',928)
        for v in read(A/'flows.json')[c]:pair(c,v['id'],v,'flow',800)
        for v in read(A/'holdout.json')[c]:image(c,v['id'],v,'hold','after',1456)
        for v in read(A/'evidence-extra.json').get(c,[]):
            r=read(A/'extra-ray.json')['after'][v['id']]
            assert 'Asphalt' in r[0][1] and not any(r[2])
            pair(c,v['id'],v,'evidence',1280)
    for ver in ('before','after'):
        for task in ('joint','C09north'):
            d=read(A/(task+'-'+ver+'-drive.json'))
            assert not any(x['bad'] or x['hits'] for s in ['runs','fixed'] for x in d[s])
    for (mode,ver),tags in runs.items():
        agg=dict(tags={},meshes=0,slots=0,saved=0,vsm=0,warnings=[],errors=[])
        sums[mode+'/'+ver]=agg
        assert set.union(*tags.values())==set(JOBS)
        for tag,used in tags.items():
            txt=SHOW/'QA'/(tag+'.txt');log=txt.with_suffix('.log')
            lines=txt.read_text('utf8').strip();full=log.read_text('utf8',errors='replace').splitlines()
            plan=read(txt.with_suffix('.json'))
            planned=[Path(z).parent.name for z in plan['files']]
            assert used.issubset(set(planned))
            assert lines.endswith('DONE') and lines.count(' SAVED ')==sum(len(names(z))for z in planned),tag
            for z in used:
                for k in names(z):assert ' SAVED '+k in lines
            slots={k:int(n)for k,n in re.findall(r'slots verified (\S+) (\d+)',lines)}
            expected={m['id']:len(m['materials']) for c in used for m in read(SHOW/'export'/ver/c/'ue.json')['meshes']}
            assert {k:slots[k] for k in expected}==expected,(len(slots),len(expected))
            warnings=[l for l in full if 'Warning:'in l]
            errors=[l for l in full if 'Error:' in l or 'Fatal error' in l]
            agg['tags'][tag]=sorted(used)
            agg['meshes']+=len(expected)
            agg['slots']+=sum(expected.values())
            agg['saved']+=sum(len(names(c))for c in used)
            agg['vsm']+=sum('[VSM]' in l for l in warnings)
            agg['warnings']+=warnings
            agg['errors']+=errors
            assert not errors,tag
            for f in (txt,log,txt.with_suffix('.json')):add(f)
    assert sum(counts[x+'/'+y]for x in ('UE','Cycles')for y in ('before','after'))==124
    for c in J.values():
        for v in views(c)+read(A/'flows.json')[c]+read(A/'evidence-extra.json').get(c,[]):
            for mode in ('UE','Cycles','review','flow','evidence'):
                z=SHOW/'premerge'/mode/'after'/c/(v['id']+'.png')
                if z.is_file():
                    assert read(z.with_suffix('.json'))['camera']==v
                    add(z);add(z.with_suffix('.json'))
    if write:
        import page
        page.make()
    for name in ['index.html','blind.html']:add(A/name)
    result=dict(counts=counts,engines=sums,human='待测',sha256=h)
    dest=A/'verified.json'
    if not write:
        prior=read(dest)
        assert prior==result,'new manifest differs'
    else:save(dest,result)
    print('verified',len(h),dict(counts),[(k,v['slots'],v['vsm'])for k,v in sums.items()])
if __name__=='__main__':validate('--check' not in sys.argv)

