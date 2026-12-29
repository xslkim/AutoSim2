"""Local, single-module checks for the BJ13 building workflow. Never assembles a district."""
from __future__ import annotations
import argparse
import csv
import hashlib
import html
import importlib
import json
import math
import os
from pathlib import Path
import random
import re
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'docs/parallel/BJ13-polish'
VERSION = ROOT / 'outputs/beijing_local/versions/bj13-final'
TASK = ROOT / 'outputs/beijing_polish/01'
INPUT = ROOT.parent / 'AutoSim2-input/BJ03'
EXTRA = INPUT / 'polish/01-agent6'
LIB = ROOT / 'refs/BJ/baidu_streetview'
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')
ASSIGNMENTS = {2:'shangdi-hub', 3:'taiyanggong', 4:'nanyuan-brt', 7:'shangdi-five'}


def entry_file(job):
    return 'model.py' if job=='shangdi-hub' else 'landmark.py'


def check_owner(agent, job):
    require(agent==1 or agent>7 or ASSIGNMENTS.get(agent)==job, 'Job is outside this role')


def require(condition, text):
    if not condition:
        raise ValueError(text)


def read(f):
    return json.loads(f.read_bytes())


def rows(f):
    with f.open('r', encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        data = list(reader)
        require(all(None not in r and None not in r.values() for r in data), f'CSV columns: {f.name}')
        return reader.fieldnames, data


def sha(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def rel(f):
    return f.relative_to(ROOT).as_posix()


def sources(job):
    import beijing_bj11
    require(NAME.fullmatch(job), 'Invalid job')
    base = VERSION / job
    t = read(base / 'assignment.json')
    require(t['id'] == job and t['wave'] == 'bj13', 'Only bj13-final assignments are supported')
    folders = beijing_bj11.folders(t)
    require(all(d.resolve() == d and d.is_relative_to(ROOT/'districts') for d in folders), 'Module path')
    return base, t, folders


def archive():
    for f in sorted((INPUT / '_capture').glob('BD_*/manifest.csv')) + [INPUT/'polish/01/manifest.csv']:
        if f.is_file():
            for r in rows(f)[1]:
                if r.get('status') in ('ok', 'candidate', 'view_only'):
                    yield f.parent, r


def inventory(job):
    base, t, folders = sources(job)
    views = read(base/'views.json')
    modules = {}
    files = set()
    for folder in folders:
        for f in sorted(folder.glob('*.py')):
            modules.setdefault(f.stem, rel(f))
            files.add(f)
    files.update(f for f in base.rglob('*') if f.is_file() and f.suffix in ('.json','.png','.npz'))
    files.update(ROOT/r['file'] for r in t['reference_views'])
    groups = {}
    for c in views:
        groups.setdefault(tuple(c['eye']), []).append(c['id'])
    old = []
    for folder, r in archive():
        if r['job'] == job:
            old.append([folder.name,r['shot'],r['status'],r['capture_date']])
    return dict(job=job, bounds=t['bounds_xy_m'], folders=list(map(rel,folders)), modules=modules,
                same_eye=[g for g in groups.values() if len(g)>1], views=[c['id'] for c in views],
                archive=old, baseline={rel(f):sha(f) for f in sorted(files)})


def read_model(job, overlay=None, *, return_ir=False):
    """Run only the landmark recipe with the effective street frame."""
    import numpy as np
    import beijing_pack as pack
    base,t,folders = sources(job)
    filename = entry_file(job)
    active = next(d/filename for d in folders if (d/filename).exists())
    sys.path[:0] = list(map(str,folders))
    # Follow the actual recipe. New cells use world coordinates directly.
    if job=='shangdi-hub':
        origin, yaw, part, builder = (0.,0.,0.), 0., 'blocks', 'build_blocks'
    else:
        street = importlib.import_module('street')
        part, builder, yaw = 'landmark','build_landmark',0.
        if job=='taiyanggong':
            origin, yaw = (street._OX,street._OY,0.), math.radians(street._ROT_DEG)
        elif job=='nanyuan-brt':
            origin, part = (street.OX,street.OY,0.),'blocks'
        else:
            origin = street.ORIGIN
    ir = pack.DistrictIR('module_check')
    expected = overlay or active
    require(expected.is_file() and expected.resolve()==expected, 'Missing or linked '+filename)
    spec = importlib.util.spec_from_file_location(expected.stem, expected)
    module = importlib.util.module_from_spec(spec)
    sys.modules[expected.stem] = module
    spec.loader.exec_module(module)
    random.seed(2026)
    np.random.seed(2026)
    batch_name = job+'_'+part
    getattr(module,builder)(ir,ir.batch(batch_name).child(origin,yaw))
    pack._validate(ir,t['bounds_xy_m'])
    require(len(ir.buffers)==1, 'Expected one landmark batch')
    buf = ir.buffers[0]
    mesh = {k:np.asarray(getattr(buf,k)) for k in ('verts','loops','loop_starts','loop_totals','mat_indices')}
    if not overlay:
        meta = read(base/'core/section.json')
        batch = next(b for b in meta['batches'] if b['name']==batch_name)
        with np.load(base/'core'/batch['file'],allow_pickle=False) as frozen:
            for k in ('verts','loops','loop_starts','loop_totals'):
                require(np.array_equal(mesh[k], frozen[k].reshape(-1)), 'Replay mismatch in '+k)
            # Local indices shift when the street batch is not loaded.
            lookup = {json.dumps(m,sort_keys=True):i for i,m in enumerate(meta['materials'])}
            indices = np.array([lookup.get(json.dumps(m,sort_keys=True),-1) for m in ir.materials])
            require(np.array_equal(indices[mesh['mat_indices']], frozen['mat_indices'].reshape(-1)), 'Replay material mismatch')
    mesh['verts'] = mesh['verts'].reshape(-1,3).astype(float)
    mesh['materials'] = ir.materials
    mesh['source'] = rel(expected)
    return (mesh, ir) if return_ir else mesh


def triangles(mesh):
    import numpy as np
    sizes = mesh['loop_totals']-2
    require(sizes.min()>=1,'Invalid polygon')
    owner = np.repeat(np.arange(len(sizes)),sizes)
    start = mesh['loop_starts'][owner]
    second = start+1+np.arange(len(owner))-np.repeat(np.cumsum(sizes)-sizes,sizes)
    idx = mesh['loops'][np.stack([start,second,second+1],axis=1)]
    color = np.array([m['color'] for m in mesh['materials']])[mesh['mat_indices'][owner]]
    p = mesh['verts'][idx]
    normals = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    norm = np.maximum(1e-10,np.linalg.norm(normals,axis=1))
    light = .73+.27*np.abs(normals @ np.array([-.45,-.64,.62]))/norm
    return mesh['verts'], idx, np.clip(255*color*light[:,None],0,255).astype('uint8')


def projection(geometry, cam):
    """Opaque CPU depth preview. No engine materials, environment, or traffic.
    Approximate fan tessellation. Drop triangles crossing the near plane.
    """
    import numpy as np
    verts,idx,colors = geometry
    w,h = cam.get('frame_wh',[1024,576])
    require(0<w<=2048 and 0<h<=2048 and 1<cam['hfov']<175, 'Camera limits')
    f = w/(2*math.tan(math.radians(cam['hfov'])*.5))
    eye = np.asarray(cam['eye'])
    z = np.subtract(cam['target'],eye)
    z = z/np.linalg.norm(z)
    x = np.cross(z,[0,0,1])
    x /= np.linalg.norm(x)
    p = (verts-eye)@np.array([x,np.cross(z,x),z]).T
    require(np.isfinite(p).all(),'Invalid camera')
    d = 1/np.maximum(.05,p[:,2])
    uv = [w*.5,h*.5]+f*p[:,:2]*d[:,None]
    polys = uv[idx]
    lo = np.maximum(0,np.floor(polys.min(axis=1)).astype(int))
    hi = np.minimum([w-1,h-1],np.ceil(polys.max(axis=1)).astype(int))
    size = hi-lo+1
    ok = (size>0).all(axis=1)&(p[:,2][idx].min(axis=1)>.05)
    depth = np.zeros(h*w)
    out = np.full((h*w,3), [226,232,235],dtype='uint8')
    # Group similar bounding areas to keep memory bounded for both thin and large faces.
    ids = np.flatnonzero(ok)
    area = np.prod(size,axis=1)
    bins = np.ceil(np.log2(area[ids])).astype(int)
    for power in np.unique(bins):
        group = ids[bins==power]
        step = max(1,200000//(2**int(power)))
        for i in range(0,len(group),step):
            subset = group[i:i+step]
            row,offset = np.nonzero(np.arange(area[subset].max())[None,:]<area[subset,None])
            t = subset[row]
            ix = lo[t,0]+offset%size[t,0]
            iy = lo[t,1]+offset//size[t,0]
            a,b,c = polys[subset].transpose(1,0,2)
            ux,uy = (b-a).T
            vx,vy = (c-a).T
            den = ux*vy-uy*vx
            rx,ry = ix+.5-a[row,0],iy+.5-a[row,1]
            valid = np.abs(den)>1e-8
            den[~valid] = 1.
            s = (rx*vy[row]-ry*vx[row])/den[row]
            u = (ry*ux[row]-rx*uy[row])/den[row]
            mask = valid[row]&(s>=0)&(u>=0)&(s+u<=1)
            pixels = iy[mask]*w+ix[mask]
            tri = t[mask]
            da,db,dc = d[idx[tri]].T
            q = da+s[mask]*(db-da)+u[mask]*(dc-da)
            np.maximum.at(depth,pixels,q)
            visible = q==depth[pixels]
            out[pixels[visible]] = colors[tri[visible]]
    return out.reshape(h,w,3)

def probe(args):
    from PIL import Image
    job = args.job
    info = inventory(job)
    check_owner(args.agent,job)
    require(NAME.fullmatch(args.revision),'Invalid revision')
    task = TASK / ('agent'+str(args.agent)) / job
    out = task/'probes'/args.revision
    require(out.resolve()==out and not out.exists(), 'Use a fresh revision in your own directory')
    cameras = read(VERSION/job/'views.json')
    if args.extra:
        extra = read(task/'diagnostic.json')
        require(isinstance(extra,list) and extra and all(c['id'].startswith('Test_') for c in extra), 'Diagnostic ids must start Test_')
        cameras += extra
    names = [c['id'] for c in cameras]
    require(all(NAME.fullmatch(n) for n in names) and len(set(n.lower() for n in names))==len(names),'Duplicate or invalid views')
    files = {r['id']:ROOT/r['file'] for r in read(VERSION/job/'assignment.json')['reference_views']}
    try:
        models = {'before':read_model(job)}
        if not args.baseline:
            models['after'] = read_model(job,task/'overlay'/entry_file(job))
    finally:
        # The IR text builder caches lazy font handles for the life of the process.
        ir = sys.modules.get('ir_model')
        if ir and ir._load_font.cache_info().currsize:
            for weight in (True,False):
                ir._load_font(weight)[0].font.close()
            ir._load_font.cache_clear()
    info.update(revision=args.revision,cameras=cameras,models={},images={})
    out.mkdir(parents=True, exist_ok=False)
    for version,mesh in models.items():
        geometry = triangles(mesh)
        source = mesh['source']
        info['models'][version] = dict(source=source,sha256=sha(ROOT/source),vertices=len(mesh['verts']),
                                       faces=len(mesh['loop_totals']),materials=len(mesh['materials']))
        for c in cameras:
            dst = out/(version+'-'+c['id']+'.png')
            Image.fromarray(projection(geometry,c)).save(dst)
            info['images'][dst.name]=sha(dst)
    info['baseline_unchanged'] = inventory(job)['baseline']==info['baseline']
    require(info['baseline_unchanged'],'Baseline changed while probing')
    require(all(sha(ROOT/v['source'])==v['sha256'] for v in info['models'].values()),'Module changed during probe')
    (out/'checks.json').write_text(json.dumps(info,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
    page = ['''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>建筑模块 · 几何检查</title>
<style>body{margin:2% 3%;font:15px/1.6 system-ui;background:#f5f6f2;color:#183036}a{color:#155758}
section{display:flex;gap:12px}figure{margin:0;flex:1 1 0;min-width:0}img{width:100%;display:block}
figcaption{background:white;padding:6px}h1{font-size:24px}h2{font-size:17px;margin:22px 0 6px}
@media(max-width:780px){section{display:block}}</style>''',
        f'<h1>{html.escape(job)} · 建筑模块几何检查</h1>',
        '<p>按原机位投影。只检查建筑形体，玻璃按不透明处理，省略路面、树木、车辆与补景。Test_ 表示估算机位。<a href="checks.json">检查记录</a></p>']
    for c in cameras:
        key=c['id']
        page.append(f'<h2>{key} · {c["hfov"]:.1f}°</h2><section>')
        panels=[]
        if c.get('reference') in files and not key.startswith('Test_'):
            panels.append(('本机街景参考',files[c['reference']]))
        panels.extend((label,out/(v+'-'+key+'.png')) for v,label in [('before','原模型'),('after','候选模型')] if v in models)
        for label,path in panels:
            uri=quote(os.path.relpath(path,out).replace(chr(92),'/'),safe='/.-_')
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{uri}"><img src="{uri}" alt="{label}"></a></figure>')
        page.append('</section>')
    (out/'index.html').write_text('\n'.join(page+['</html>']),'utf8')
    return dict(path=rel(out/'index.html'),views=len(cameras),models=info['models'])


def capture_check(folder, template, final=False):
    """Read only. Never print private locations or pano ids."""
    from PIL import Image
    fields, plan = rows(template)
    fields2, actual = rows(folder/'manifest.csv')
    require(fields==fields2 and fields[:4]==['shot','stage','machine','job'],'Header changed')
    require([[r[k] for k in fields[:4]] for r in plan]==[[r[k] for k in fields[:4]] for r in actual],
            'Missing, reordered or reassigned shots')
    old = {v['id']:v.get('panoid') for v in read(LIB/'manifest.json')['images']}
    old.update({r['shot']:r.get('panoid') for _,r in archive() if r['status']=='ok'})
    pids = set(filter(None,old.values()))
    positions, hashes, paired, states, problems = set(), set(), {}, {}, []
    for r in actual:
        shot, status = r['shot'], r['status']
        require(shot not in states and shot not in old and NAME.fullmatch(shot),'Duplicate shot name')
        states[shot]=status
        def test(ok, message):
            if not ok:
                problems.append(shot+' '+message)
        test(status in ('ok','reuse','view_only','candidate','missing','blocked','todo'), 'unknown status')
        if status=='todo':
            test(not final, 'unfinished')
        elif status!='ok':
            test(r['note'].strip(),'explain status')
        if status=='reuse':
            test(r['source'].strip() in old,'source must be an existing reference code')
        if status not in ('ok','candidate'):
            test(not r['file'],'unexpected image')
        if status in ('ok','candidate','view_only'):
            test(all(r[k].strip() for k in ('source','locator','usage','evidence','direction')), 'missing observation')
        if status in ('ok','candidate'):
            path = ('candidates/' if status=='candidate' else '')+shot+'.png'
            f = folder/path
            test(r['file']==path,'unexpected path')
            if f.resolve()!=f or not f.is_file():
                problems.append(shot+' missing or linked file')
                continue
            try:
                with Image.open(f) as im:
                    im.load()
                    test(im.format=='PNG' and min(im.size)>0,'not PNG')
                    data = hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
                    test(data not in hashes,'duplicate pixels')
                    hashes.add(data)
            except (OSError,ValueError):
                problems.append(shot+' decode error')
        if status=='ok':
            test(re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',r['capture_date']),'invalid month')
            test(all(r[k].strip() for k in ('position','group','panoid','anchor1','anchor2')), 'incomplete station')
            test(r['anchor1'].strip()!=r['anchor2'].strip(),'need two anchors')
            test(r['panoid'] not in pids and r['position'] not in positions,'repeat station, document reuse')
            positions.add(r['position'])
            pids.add(r['panoid'])
            key=shot.rsplit('-',1)[0]
            values=tuple(r[k] for k in ('group','capture_date','anchor1','anchor2'))
            test(paired.setdefault(key,values)==values,'check month, group and common anchors')
    return dict(states=states,issues=problems,review='人工核对实际站位、视差、版权标识、隐私和可证范围')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    for name in ('inventory','probe'):
        p=sub.add_parser(name)
        p.add_argument('job')
    p.add_argument('--revision',required=True)
    p.add_argument('--agent',type=int,required=True)
    p.add_argument('--baseline',action='store_true')
    p.add_argument('--extra',action='store_true')
    capture=sub.add_parser('capture')
    capture.add_argument('--final',action='store_true')
    args=parser.parse_args()
    if args.command=='capture':
        require((EXTRA/'manifest.csv').is_file(),'Agent 6 must first seed its own manifest.csv from docs/parallel/BJ13-polish/agent6.csv')
        result=capture_check(EXTRA,DOC/'agent6.csv',args.final)
    elif args.command=='inventory':
        result=inventory(args.job)
    else:
        result=probe(args)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result.get('issues'):
        raise SystemExit(1)


if __name__=='__main__':
    main()

