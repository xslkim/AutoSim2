from beijing_polish03 import *
from PIL import Image,ImageStat
import beijing_polish_long as w
import re,collections,json
from shapely.geometry import Point
from beijing_bj11_traffic import _vehicles
result={'jobs':{},'sha256':{},'ue':{},'frames':{},'near_black':[]}
def mark(f,hash0=None):
    key=os.path.relpath(f,A).replace(os.sep,'/')
    h=p.sha(f)
    if hash0:assert h==hash0,(f,hash0,h)
    result['sha256'][key]=h
    return h
def check_img(f):
    with Image.open(f) as im:
        im.load()
        if max(ImageStat.Stat(im).mean[:3])<30:result['near_black'].append(str(f))
        mark(f)
        return im.size
e=p.read(A/'evidence.json')
for k,v in e.items():
    if 'pic' in v:mark(Path(v['pic']),v['sha256'])
result['evidence']={'new':sum(v['status']=='ok' for v in e.values()),'reused':sum(v['status']=='reuse' for v in e.values()),'direct_03':sum(v.get('matched',False) for v in e.values())}
ad=p.read(A/'added.json')
tg=p.read(A/'target.json')
for i,c in J.items():
    a=p.read(A/(c+'.json'));job=a['job'];d=w.dest(i)
    mark(d/'overlay'/m.entry_file(job),a['result']['sha256'])
    mark(w.hand.pinned(i),a['versions']['before']['source'])
    decisions=collections.Counter(p.read(f)['verdict'] for f in d.glob('steps/*/record.json'))
    assert sum(decisions.values())==16
    for v in a['photos'].values():mark(Path(v['pic']),v['sha'])
    phys=p.read(A/'physical.json')[c]
    gaps={}
    for ver in ('after','before'):
        root=CPU/ver/job;v=a['versions'][ver]
        for k,h in v['stable'].items():mark(m.VERSION/job/k,h)
        for k,h in {**v['stable'],**v['changed']}.items():mark(root/k,h)
        for k in ['cars','view','traffic']:assert not phys[ver][k]['issues']
        cars=list(_vehicles(root/'core'))
        gaps[ver]={x['id']:round(min(body.distance(Point(x['eye'][:2])) for _,z,body in cars if abs(z)<1),3) for x in ad[c]}
        assert min(gaps[ver].values())>0
    assert gaps['before']==gaps['after']
    drive=p.read(A/(c+'-after-drive.json'))
    assert drive==p.read(A/(c+'-before-drive.json'))
    stats={k:[sum(y[f] for y in drive[k]) for f in ('bad','hits')] for k in ('runs','fixed')}
    result['jobs'][c]=dict(decisions=decisions,probe_car_gap=gaps['after'],drive_bad_hits=stats,shop=v['shop'],cams=len(a['views']),paired=len(a['photos']))
    for mode in ['street','diagnostic','detail','ue-proof','UE']:
        w0=1600 if mode in ('detail','UE') else 960
        n=result['frames'].get(mode,0)
        for x in ad[c] if mode=='diagnostic' else a['views']:
            key=x['id']
            if mode not in ('street','diagnostic') and key not in tg[c]:continue
            both=bool(mode!='street' or key in a['photos'] or key in ('Main','Offset'))
            prev=None
            for ver in (['after','before'] if both else ['after']):
                f=SHOW/mode/ver/c/(key+'.png')
                size=check_img(f);n+=1
                assert size==(w0,p.height(x,w0)),(f,size)
                meta=f.with_suffix('.json');mark(meta);details=p.read(meta)
                assert details['camera']==x
                fixed={k:v for k,v in details.items() if k not in ('seconds','parts')}
                if prev:assert prev==fixed,(f,prev,fixed)
                prev=fixed
        result['frames'][mode]=n
for tag in ('proof','UE'):
    t=sorted((SHOW/'QA').glob(tag+'-*.txt'))[-1]
    lines=t.read_text('utf8').strip().splitlines()
    assert lines[-1].endswith('DONE') and sum(' SAVED ' in x for x in lines)==32
    slots=[int(l.split()[-1]) for l in lines if 'slots verified' in l]
    assert len(slots)==sum(len(p.read(f)['meshes']) for f in (SHOW/'export').glob('*/*/ue.json'))
    mark(t)
    log=t.with_suffix('.log');mark(log)
    ls=log.read_text('utf8',errors='ignore').splitlines()
    result['ue'][tag]=dict(run=t.stem,meshes=len(slots),slots=sum(slots),errors=[s for s in ls if 'Error:' in s],warnings=[s for s in ls if 'Warning:' in s])
print(json.dumps({k:v for k,v in result.items() if k!='sha256'},ensure_ascii=False))
p.save(A/'verified.json',result)

