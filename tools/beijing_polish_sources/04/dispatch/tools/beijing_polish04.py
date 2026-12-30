"""Fourth round, private CPU projections with the validated third-round module as reference."""
from pathlib import Path
import os,sys,json,shutil,html
from urllib.parse import quote
here=Path(__file__).resolve().parents[1]
out=here.parent
old=out.parent/'03'
sys.path.insert(0,str(old/'agent1/tools'))
import beijing_polish03 as r
import beijing_polish_long as w
from PIL import Image
m=r.m
read=m.read
sha=m.sha
def save(f,x):
    f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def run(op,role,rev='',*sel):
    i=int(role)
    c=r.J[i];job=r.JOBS[c]
    src=w.dest(i)/'overlay'/m.entry_file(job)
    meta=read(r.A/(c+'.json'))
    assert sha(src)==meta['result']['sha256']==read(here/'seeds.json')[c]['sha256'],'03 source drift'
    smoke=op=='smoke'
    d=(here/'qa'/c if smoke else out/('agent'+str(i))/job)
    assert d.resolve()==d
    dst=d/'overlay'/src.name
    if op=='status':
        print(c,job,'03',sha(src),'04',sha(dst) if dst.exists() else 'not started')
        print('checked',sorted(f.parent.name for f in d.glob('probes/*/checks.json')))
        return
    if op=='start' or smoke:
        dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists():
            with dst.open('xb') as stream:stream.write(src.read_bytes())
        assert dst.resolve()==dst
        print(dst,sha(dst),'same' if sha(dst)==sha(src) else 'preserving changed file')
        if not smoke:return
        rev='check';sel=[read(r.A/'added.json')[c][0]['id']]
    assert op in ('preview','finish','smoke') and m.NAME.fullmatch(rev)
    folder=d/'probes'/rev
    assert folder.resolve()==folder and dst.resolve()==dst
    cams=[v for v in meta['views'] if not v.get('held')]+read(r.A/'added.json')[c]
    pool={v['ref']:dict(path=Path(v['pic']),h=v['sha']) for v in meta['photos'].values()}
    pool.update({k:dict(path=Path(v['pic']),h=v['sha256']) for k,v in read(r.A/'evidence.json').items() if v['job']==job and v['status']=='ok'})
    if (d/'diagnostic.json').is_file():
        extra=read(d/'diagnostic.json')
        assert all(x['id'].startswith('Test04_') for x in extra)
        cams.extend(extra)
    ids=[v['id'] for v in cams]
    assert len(ids)==len(set(k.lower() for k in ids)) and all(m.NAME.fullmatch(k) for k in ids)
    snap=folder/src.name
    if op=='finish':
        ch=read(folder/'checks.json')
        assert ch['full'] and ch['cameras']==cams
        assert sha(dst)==sha(snap)==ch['models']['after']['sha256'] and ch['models']['before']['sha256']==sha(src)
        assert all(sha(folder/k)==val for k,val in ch['images'].items())
        assert all(sha(pool[k]['path'])==h for k,h in ch['photos'].items())
        for name in ['report.md','evidence.md','requests.md','progress.md']:
            assert (d/name).is_file() and (d/name).stat().st_size>0,name
        record=dict(job=job,agent=i,revision=rev,baseline=sha(src),candidate=sha(dst),cameras=len(cams),changed=ch['changed'])
        hand=d/'handoff.json'
        if hand.exists() and read(hand)!=record:raise RuntimeError('Archive previous handoff in your own folder before replacing it')
        save(hand,record)
        print(record);return
    assert set(sel)<=set(ids),(set(sel)-set(ids))
    if sel:cams=[v for v in cams if v['id'] in sel]
    if rev.lower().startswith('zero') or smoke:assert sha(src)==sha(dst)
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(dst,snap)
    models={};images={};photos={}
    for side,f in [('before',src),('after',snap)]:
        geom,models[side]=w.r.geometry(job,f)
        for v in cams:
            image=folder/(side+'-'+v['id']+'.png')
            Image.fromarray(m.projection(geom,v)).save(image)
            images[image.name]=sha(image)
        del geom
    assert sha(dst)==sha(snap)==models['after']['sha256']
    diff=[k for k in [v['id'] for v in cams] if images['before-'+k+'.png']!=images['after-'+k+'.png']]
    if sha(src)==sha(dst):assert not diff
    body=['<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:3%;font:15px system-ui;background:#f4f6f1}section{display:flex;gap:9px}a{flex:1;min-width:0}img{width:100%}@media(max-width:740px){section{display:block}}</style>',
          f'<h1>{job} / {rev}</h1><p>单模块 CPU 几何检查。街景为参照，估位有误差。车流、玻璃反射与树冠以全街复拍为准。</p>']
    for v in cams:
        ref=v.get('reference');k=v['id'];pics=[]
        if ref:
            f=pool[ref]['path'];photos[ref]=sha(f)
            assert photos[ref]==pool[ref]['h']
            pics.append((ref,f))
        pics.extend([(title,folder/(tag+'-'+k+'.png')) for tag,title in [('before','03'),('after','04')]])
        body.append(f'<h3>{k}</h3><section>')
        for title,f in pics:
            url=quote(os.path.relpath(f,folder).replace(os.sep,'/'),safe='/-._')
            body.append(f'<a href="{url}">{html.escape(title)}<img src="{url}" loading="lazy"></a>')
        body.append('</section>')
    (folder/'index.html').write_text('\n'.join(body)+'</html>','utf8')
    save(folder/'checks.json',dict(job=job,agent=i,revision=rev,cameras=cams,models=models,images=images,photos=photos,changed=diff,full=not sel))
    print(folder/'index.html','frames',len(cams),'changed',diff)
if __name__=='__main__':run(*sys.argv[1:])

