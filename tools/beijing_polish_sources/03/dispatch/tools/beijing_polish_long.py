"""Local round 03 helper. No claims, network, engine calls or Git operations."""
import argparse
import csv
import hashlib
import html
import json
import math
import os
from pathlib import Path
import shutil
import sys
from urllib.parse import quote

HOME = Path(__file__).resolve().parents[1]
ROOT = HOME.parents[3]
sys.path.insert(0, str(ROOT/'tools'))
import beijing_polish_handoff as hand
import beijing_polish_round02 as r
import beijing_polish_parallel as m
from beijing_polish_parallel import require, sha, read

BASE = HOME.parent
INPUT = m.INPUT/'polish'
PLAN = read(HOME/'plan.json')


def dest(i):
    p = INPUT/f'03-agent{i}' if i in (5,6) else BASE/f'agent{i}'/m.ASSIGNMENTS[i]
    require(p.resolve()==p, 'Linked or relocated output')
    return p


def safe(f):
    require(f.resolve()==f, f'Unexpected link at {f}')
    return f


def save(f, obj):
    safe(f)
    with f.open('x',encoding='utf8') as stream:
        json.dump(obj,stream,ensure_ascii=False,allow_nan=False,indent=2)


def initialize(i):
    d = dest(i)
    if i in (5,6):
        src, out = HOME/f'agent{i}.csv', d/'manifest.csv'
    else:
        src = hand.pinned(i)
        require(sha(src)==sha(hand.folder(i)/'overlay'/src.name),'02 source drift')
        out = d/'overlay'/src.name
    if not safe(out).exists():
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open('xb') as stream:
            stream.write(src.read_bytes())
    return status(i)


def cameras(i, d):
    job = m.ASSIGNMENTS[i]
    cams, photos = r.cameras(job, r.CODES[i], hand.folder(i))
    if (d/'diagnostic.json').exists():
        added = read(safe(d/'diagnostic.json'))
        require(isinstance(added,list) and all(c['id'].startswith('Test03_') for c in added),'Use Test03_')
        cams.extend(added)
        # Optional photo reference, restricted to accepted local records for this job.
        pool = list(m.archive())
        for tag in ('01-agent6','02-agent5','02-agent6','03-agent5','03-agent6'):
            folder = INPUT/tag
            if (folder/'manifest.csv').is_file():
                try:
                    pool.extend((folder,row) for row in m.rows(folder/'manifest.csv')[1])
                except (OSError,ValueError,UnicodeError,csv.Error):
                    print('Capture manifest busy, retry named references later:',tag,file=sys.stderr)
        known = {row['shot']:folder/row['file'] for folder,row in pool
                 if row.get('status')=='ok' and row.get('job')==job and row.get('file')==row.get('shot','')+'.png'
                 and m.NAME.fullmatch(row['shot'])}
        for c in added:
            if c.get('reference'):
                ref = c['reference']
                require(ref in known and safe(known[ref]).is_file(),f'Not a verified local shot for this district: {ref}')
                photos[c['id']] = (ref,known[ref])
    require(len({v['id'].casefold() for v in cams})==len(cams) and all(m.NAME.fullmatch(v['id']) for v in cams),'Camera id collision')
    return cams,photos


def preview(i, rev):
    from PIL import Image
    require(i in r.CODES and m.NAME.fullmatch(rev or ''),'Use an unused revision name')
    d = dest(i)
    job = m.ASSIGNMENTS[i]
    baseline = hand.pinned(i)
    live = safe(d/'overlay'/baseline.name)
    cams, photos = cameras(i,d)
    out = safe(d/'probes'/rev)
    out.mkdir(parents=True,exist_ok=False)
    snap = out/baseline.name
    shutil.copyfile(live,snap)
    models, images = {}, {}
    # Rebuild both in the selected street frame. A no-edit baseline can reuse
    # the already verified round 02 image only if the entire camera matches.
    prev = hand.folder(i)/'probes'/hand.REV[i]
    v2 = read(prev/'checks.json')
    require(v2['models']['after']['sha256']==sha(baseline),'02 projection not from this source')
    for side,src in [('before',baseline),('after',snap)]:
        shapes, models[side] = r.geometry(job,src)
        for cam in cams:
            key = cam['id']
            path = out/(side+'-'+key+'.png')
            if side=='before' and cam in v2['cameras']:
                orig = prev/('after-'+key+'.png')
                require(sha(orig)==v2['images'][orig.name],'Broken 02 frame')
                shutil.copyfile(orig,path)
            else:
                Image.fromarray(m.projection(shapes,cam)).save(path)
            images[path.name]=sha(path)
        del shapes
    changed = [c['id'] for c in cams if images['before-'+c['id']+'.png'] != images['after-'+c['id']+'.png']]
    require(sha(live)==sha(snap)==models['after']['sha256'],'Source changed during this run')
    require(sha(live)!=sha(baseline) or not changed,'Zero replay mismatch')
    require(not rev.lower().startswith('zero') or sha(live)==sha(baseline),'zero requires unmodified candidate')
    page = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>第三轮投影检查</title><style>body{font:15px/1.6 system-ui;background:#f1f4ef;color:#163e38;margin:3%}section{display:flex;gap:12px}figure{margin:0;flex:1}img{width:100%}a{color:inherit}@media(max-width:720px){section{display:block}}</style>',
            f'<h1>{job} · {rev}</h1><p>CPU 单模块几何。玻璃不透明，车流、背景和树冠不在本次验收中。补拍相机均为估算。<a href="checks.json">记录</a></p>']
    for v in cams:
        key = v['id']
        page.append(f'<h2>{key}</h2><section>')
        rows = [photos[key]] if key in photos else []
        for side,name in [('before','第二轮'),('after','本次候选')]:
            rows.append((name,out/(side+'-'+key+'.png')))
        for title,f in rows:
            url = quote(os.path.relpath(f,out).replace(os.sep,'/'),safe='/-._')
            page.append(f'<figure>{html.escape(title)}<a href="{url}"><img src="{url}" loading="lazy"></a></figure>')
        page.append('</section>')
    (out/'index.html').write_text('\n'.join(page)+'</html>','utf8')
    save(out/'checks.json',dict(agent=i,job=job,revision=rev,models=models,images=images,cameras=cams,changed=changed,
         photos={key:{'id':name,'sha256':sha(f)} for key,(name,f) in photos.items()}))
    return dict(url=str(out/'index.html'),frames=len(cams),changed=changed,snapshot=sha(snap))


def captured(i,final=False):
    from PIL import Image
    folder = dest(i)
    safe(folder/'manifest.csv')
    result = m.capture_check(folder,HOME/f'agent{i}.csv',final)
    rows = m.rows(folder/'manifest.csv')[1]
    previous = list(m.archive())
    for tag in ('01-agent6',f'02-agent{i}'):
        p = INPUT/tag
        if (p/'manifest.csv').exists():
            previous.extend((p,x) for x in m.rows(p/'manifest.csv')[1])
    accepted = {x['shot']:(p,x) for p,x in previous if x['status']=='ok'}
    old_ids = {x['panoid'] for _,x in accepted.values() if x['panoid']}
    issues = result['issues']
    def pixels(f):
        with Image.open(f) as im:
            return hashlib.sha256(im.convert('RGB').tobytes()).digest()
    new = {}
    for x in rows:
        q = x['shot']
        if x['status']=='reuse' and x['source'] in accepted:
            if accepted[x['source']][1]['job']!=x['job']:
                issues.append(q+' reuse from other job')
            else:
                msg=q+' source must be an existing reference code'
                if msg in issues:issues.remove(msg)
        if x['status']=='ok' and x['panoid'] in old_ids:issues.append(q+' repeat panorama')
        if final and not issues and x['status'] in ('ok','candidate'):
            new[pixels(folder/x['file'])]=q
    if final and new and not issues:
        archive = {p/x['file'] for p,x in accepted.values() if x['file']}
        archive.update(m.ROOT/x['file'] for x in read(m.LIB/'manifest.json')['images'])
        for f in archive:
            if f.is_file():
                key=pixels(f)
                if key in new:issues.append(new[key]+' repeats archived pixels')
    return result

def units(i):
    return {f'P{j:02d}':v for j,v in enumerate(PLAN[str(i)]['tasks'],1)}


def status(i):
    d = dest(i)
    if i in (5,6):
        rows=m.rows(d/'manifest.csv')[1] if (d/'manifest.csv').exists() else []
        return dict(root=str(d),todo=[x['shot'] for x in rows if x['status']=='todo'],started=bool(rows))
    revisions = sorted((d/'probes').glob('*/checks.json'),key=lambda p:p.stat().st_mtime_ns)
    live = d/'overlay'/hand.source(i).name
    digest = sha(safe(live)) if live.is_file() else None
    tasks=units(i)
    done=[q for q in tasks if (d/'steps'/q/'record.json').is_file()]
    return dict(root=str(d),source=digest,checkpoints=done,remaining=[q for q in tasks if q not in done],
                last_probe=revisions[-1].parent.name if revisions else None,
                matching=[x.parent.name for x in revisions if read(x)['models']['after']['sha256']==digest],
                incomplete=[x.name for x in (d/'probes').glob('*') if x.is_dir() and not (x/'checks.json').is_file()])


def checkpoint(i, unit, rev, verdict, note):
    require(i in r.CODES and unit in units(i) and m.NAME.fullmatch(rev or ''),'Invalid stage or revision')
    require(verdict in ('adopt','keep','blocked') and note and note.strip(),'Need verdict and observation')
    d = dest(i)
    probe = safe(d/'probes'/rev/'checks.json')
    result = read(probe)
    f = hand.source(i)
    digest = sha(safe(d/'overlay'/f.name))
    require(digest==result['models']['after']['sha256']==sha(probe.parent/f.name),'Probe the current file first')
    if verdict=='adopt':
        require(result['changed'] and digest!=sha(f),'No visible changes since round 02')
    out = safe(d/'steps'/unit)
    out.mkdir(parents=True,exist_ok=True)
    save(out/'record.json',dict(unit=unit,title=units(i)[unit],revision=rev,sha256=digest,
         verdict=verdict,note=note,checks=sha(probe)))
    return status(i)


def finalize(i, rev):
    d=dest(i)
    require(not status(i)['remaining'],'Some tasks still have no record')
    require(m.NAME.fullmatch(rev or ''),'Choose a completed probe')
    f=hand.pinned(i)
    report=d/'probes'/rev/'checks.json'
    checks=read(report)
    require(sha(d/'overlay'/f.name)==checks['models']['after']['sha256']==sha(report.parent/f.name),'Re-probe final source')
    require(checks['models']['before']['sha256']==sha(f),'Baseline mismatch')
    require(checks['cameras']==cameras(i,d)[0],'Camera list changed')
    for name,digest in checks['images'].items():
        require(sha(report.parent/name)==digest,name)
    previous=read(hand.folder(i)/'holdout.json')
    if isinstance(previous,dict):previous=previous.get('holdout_views',[previous])
    used=list(previous)
    zero=False
    for probe in (d/'probes').glob('*/checks.json'):
        result=read(probe)
        used.extend(result['cameras'])
        zero |= result['revision'].lower().startswith('zero') and not result['changed'] and result['models']['after']['sha256']==sha(f)
    require(zero,'Missing clean zero replay')
    for unit in units(i):
        row=read(d/'steps'/unit/'record.json')
        root=d/'probes'/row['revision']
        require(sha(root/'checks.json')==row['checks'] and sha(root/f.name)==row['sha256'],'Checkpoint changed')
    hidden=read(d/'holdout.json')
    require(isinstance(hidden,list) and len(hidden)>=2,'Reserve two fresh views')
    for v in hidden:
        require(m.NAME.fullmatch(v['id']) and all(v['id']!=a['id'] and math.dist(v['eye'],a['eye'])>=1 for a in used),'Used holdout eye or id')
        used.append(v)
    for name in ('evidence.md','report.md','requests.md','handoff.json'):
        require((d/name).stat().st_size>0,name)
    h=read(d/'handoff.json')
    require(h['candidate_sha256']==sha(d/'overlay'/f.name) and h['revision']==rev and h['job']==m.ASSIGNMENTS[i],'Check handoff')
    return dict(valid=True,revision=rev,views=len(checks['cameras']),changed=checks['changed'],sha256=h['candidate_sha256'])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('cmd',choices=['start','status','probe','mark','finish','capture'])
    parser.add_argument('agent',type=int,choices=sorted([*r.CODES,5,6]))
    parser.add_argument('args',nargs='*')
    parser.add_argument('--final',action='store_true')
    a=parser.parse_args()
    i=a.agent
    if a.cmd in ('probe','mark','finish'):require(i in r.CODES,'Not a modeler')
    if a.cmd=='capture':require(i in (5,6),'Not a capture assignment')
    actions={'start':initialize,'status':status,'probe':preview,'finish':finalize,'mark':checkpoint,
             'capture':lambda j:captured(j,a.final)}
    obj=actions[a.cmd](i,*a.args)
    print(json.dumps(obj,indent=2,ensure_ascii=False))
    if obj.get('issues'):raise SystemExit(1)


if __name__=='__main__':
    main()
