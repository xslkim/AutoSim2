"""Isolated round 02 checks. Uses the last reviewed overlay, never BJ13 as the visual baseline."""
import argparse, json, os, sys
from pathlib import Path
from urllib.parse import quote,unquote
import beijing_polish_parallel as m

DOC=m.DOC/'round02'
OUT=m.TASK.parent/'02'
REVIEW=m.TASK/'agent1/review'
CODES={2:'H06',3:'C09',4:'F01',7:'H02'}
MANIFEST='8c94254e3e54d07dbcca48cbcba55f40af58292c47352e24bef0190ee5c6699f'
OWNER={5:'02-agent5',6:'02-agent6'}
def safe(path):
    m.require(path.resolve()==path,'Linked path outside assigned folder')
    return path
def save(file,data):
    with safe(file).open('x',encoding='utf8') as stream:
        json.dump(data,stream,ensure_ascii=False,allow_nan=False,indent=2)
def context(i):
    code=CODES[i]
    job=m.ASSIGNMENTS[i]
    old=m.TASK/f'agent{i}'/job/'overlay'/m.entry_file(job)
    new=safe(OUT/f'agent{i}'/job/'overlay'/m.entry_file(job))
    raw=REVIEW/'manifest.json'
    m.require(m.sha(raw)==MANIFEST,'Review manifest changed')
    info=m.read(REVIEW/f'{code}.json')
    m.require(info['job']==job and info['agent']==i and info['source']==m.sha(old),'Review source changed')
    m.require(all(m.sha(m.ROOT/file)==h for file,h in info['baseline'].items()),'Frozen package changed')
    return job,old,new,info
def start(i):
    if i in OWNER:
        src=DOC/f'agent{i}.csv'
        dst=safe(m.INPUT/'polish'/OWNER[i]/'manifest.csv')
    else:
        _,src,dst,_=context(i)
    if dst.exists():return dict(path=str(dst),created=False)
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('xb') as stream:stream.write(src.read_bytes())
    return dict(path=str(dst),created=True,sha256=m.sha(src))
def cameras(job,code,folder):
    entries=m.read(REVIEW/'manifest.json')
    v=m.read(m.VERSION/job/'views.json')
    matched={}
    for r in entries['views']:
        if r['code']!=code:continue
        cam=r['cam']
        if not r['registered']:v.append(cam)
        else:
            base=next(x for x in v if x['id']==cam['id'])
            m.require(all(base[k]==cam[k] for k in ('eye','target','hfov','frame_wh')),'Reference mismatch')
        photo=(REVIEW/unquote(r['photo'])).resolve()
        m.require(m.sha(photo)==entries['sha256'][r['photo']],'Photo mismatch')
        matched[cam['id']]=(r['id'],photo)
    if (folder/'diagnostic.json').is_file():
        extra=m.read(folder/'diagnostic.json')
        m.require(isinstance(extra,list) and all(x['id'].startswith('Test02_') for x in extra),'Use Test02_ for new cameras')
        v.extend(extra)
    m.require(all(m.NAME.fullmatch(x['id']) for x in v) and len({x['id'].lower() for x in v})==len(v),'Invalid camera id')
    return v,matched

def geometry(job,source):
    import numpy as np
    mesh=m.read_model(job,source)
    stats=dict(source=m.rel(source),sha256=m.sha(source),faces=len(mesh['loop_totals']),vertices=len(mesh['verts']))
    pieces=[m.triangles(mesh)]
    if job=='shangdi-hub':
        # The roadside shelters in this job belong to greenery. Include the other
        # fixed foreground structures; omit botanical meshes for the CPU preview.
        import beijing_pack as pack
        module=sys.modules[source.stem]
        for name in ('road','greenery'):
            ir=pack.DistrictIR('round02_'+name)
            getattr(module,'build_'+name)(ir,ir.batch(job+'_'+name).child((0.,0.,0.),0.))
            pack._validate(ir,m.read(m.VERSION/job/'assignment.json')['bounds_xy_m'])
            buf,=ir.buffers
            layer={k:np.asarray(getattr(buf,k)) for k in ('verts','loops','loop_starts','loop_totals','mat_indices')}
            layer['verts']=layer['verts'].reshape(-1,3).astype(float)
            layer['materials']=ir.materials
            stats[name+'_faces']=len(layer['loop_totals'])
            keep=np.array([not mat['name'].startswith(('SDH_G_Pine','SDH_G_Bark','SDH_G_Twig')) for mat in ir.materials])[layer['mat_indices']]
            for key in ('loop_starts','loop_totals','mat_indices'):layer[key]=layer[key][keep]
            points,tris,colors=m.triangles(layer)
            used,indices=np.unique(tris.ravel(),return_inverse=True)
            pieces.append((points[used],indices.reshape(-1,3),colors))
    points,indices,colors=[],[],[]
    n=0
    for xyz,tri,col in pieces:
        points.append(xyz);indices.append(tri+n);colors.append(col);n+=len(xyz)
    return (np.concatenate(points),np.concatenate(indices),np.concatenate(colors)),stats

def probe(i,revision):
    from PIL import Image
    job,old,new,base=context(i)
    m.require(new.is_file() and m.NAME.fullmatch(revision or ''),'Start first and use a new revision')
    folder=new.parent.parent
    out=safe(folder/'probes'/revision)
    m.require(not out.exists(),'Use a fresh revision')
    views,photos=cameras(job,CODES[i],folder)
    out.mkdir(parents=True,exist_ok=False)
    models,images={},{}
    unchanged=m.sha(old)==m.sha(new)
    for key,src in [('before',old),('after',new)]:
        shapes,models[key]=geometry(job,src)
        for view in views:
            path=out/(key+'-'+view['id']+'.png')
            Image.fromarray(m.projection(shapes,view)).save(path)
            images[path.name]=m.sha(path)
        del shapes
    changed=[v['id'] for v in views if images['before-'+v['id']+'.png']!=images['after-'+v['id']+'.png']]
    m.require(not unchanged or not changed,'Identical source did not replay identically')
    m.require(m.sha(new)==models['after']['sha256'] and context(i)[3]==base,'Inputs changed during projection')
    save(out/'checks.json',dict(agent=i,job=job,revision=revision,models=models,cameras=views,images=images,
        previous_revision=base['revision'],changed=changed,baseline_unchanged=True,review_sha256=MANIFEST))
    page=['<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>第二轮 · CPU 对照</title>',
      '<style>body{font:15px/1.6 system-ui;margin:2%;background:#f2f5f3;color:#123b36}section{display:flex;gap:12px}figure{margin:0;flex:1;min-width:0}img{width:100%}@media(max-width:700px){section{display:block}}</style>',
      f'<h1>{job} · {revision}</h1><p>CPU 形体复核，玻璃按不透明处理。省略车流、树冠与背景。Test 和 Review 为估算机位。<a href="checks.json">检查清单</a></p>']
    for v in sorted(views,key=lambda v:v['id'] not in photos):
        key=v['id']
        page.append(f'<h2>{key}</h2><section>')
        items=[photos[key]] if key in photos else []
        for side,label in [('before','01 已复核候选'),('after','02 当前候选')]:
            items.append((label,out/(side+'-'+key+'.png')))
        for label,f in items:
            uri=quote(os.path.relpath(f,out).replace(chr(92),'/'),safe='/.-_')
            page.append(f'<figure>{label}<a href="{uri}"><img loading="lazy" src="{uri}"></a></figure>')
        page.append('</section>')
    (out/'index.html').write_text('\n'.join(page),'utf8')
    return dict(page=m.rel(out/'index.html'),views=len(views),street_photos=len(photos),changed=changed)

def capture(i,final):
    from PIL import Image
    folder=safe(m.INPUT/'polish'/OWNER[i])
    result=m.capture_check(folder,DOC/f'agent{i}.csv',final)
    prior=set()
    for entry in m.rows(m.EXTRA/'manifest.csv')[1]:
        if entry['status']=='ok':prior.add(entry['panoid'])
    raw=m.rows(folder/'manifest.csv')[1]
    seen={r['shot'] for r in m.rows(m.EXTRA/'manifest.csv')[1] if r['status']=='ok'}
    # Old validator covers BD, the registered library and agent 5's first batch.
    for r in raw:
        if r['status']=='reuse' and r['source'] in seen:
            msg=r['shot']+' source must be an existing reference code'
            if msg in result['issues']:result['issues'].remove(msg)
        if r['status']=='ok' and r['panoid'] in prior:
            result['issues'].append(r['shot']+' repeated first-round panorama')
    if final:
        ids={r['shot']:r for r in raw if r['status'] in ('ok','candidate')}
        paths=[(m.ROOT/r['file']) for r in m.read(m.LIB/'manifest.json')['images']]
        paths.extend(f/r['file'] for f,r in m.archive() if r['status']=='ok' and r.get('file'))
        paths.extend(m.EXTRA/r['file'] for r in m.rows(m.EXTRA/'manifest.csv')[1] if r['status']=='ok')
        def pixels(f):
            with Image.open(f) as im:return m.hashlib.sha256(im.convert('RGB').tobytes()).digest()
        if ids and not result['issues']:
            hashes={pixels(folder/r['file']):k for k,r in ids.items()}
            for f in set(paths):
                if not f.is_file():continue
                key=hashes.get(pixels(f))
                if key:result['issues'].append(key+' duplicates archived pixels')
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['start','probe','capture'])
    parser.add_argument('agent',type=int,choices=[2,3,4,5,6,7])
    parser.add_argument('revision',nargs='?')
    parser.add_argument('--final',action='store_true')
    a=parser.parse_args()
    if a.action=='start':result=start(a.agent)
    elif a.action=='probe':
        m.require(a.agent in CODES,'Model role required')
        result=probe(a.agent,a.revision)
    else:
        m.require(a.agent in OWNER,'Capture role required')
        result=capture(a.agent,a.final)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result.get('issues'):raise SystemExit(1)
if __name__=='__main__':main()
