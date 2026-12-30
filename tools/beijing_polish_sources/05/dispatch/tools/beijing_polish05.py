"""Fifth round CPU-only probes. Read the selected 04 module and leave earlier deliveries untouched."""
from pathlib import Path
import os,sys,json,shutil,html
from urllib.parse import quote
here=Path(__file__).resolve().parents[1]
out=here.parent
old=out.parent/'04'
sys.path.insert(0,str(old/'agent1/tools'))
sys.dont_write_bytecode=True
import r4 as r
sys.path.insert(0,str(out.parent/'03/dispatch/tools'))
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
    src=r.A/'accepted'/job/m.entry_file(job)
    lock=read(here/'seeds.json')
    assert sha(r.A/'verified.json')==lock['manifest'] and sha(src)==lock[c]['sha256']==read(r.A/'handoffs.json')[c]['accepted'],'04 source drift'
    smoke=op=='smoke'
    d=(here/'qa'/c if smoke else out/('agent'+str(i))/job)
    assert d.resolve()==d
    dst=d/'overlay'/src.name
    if op=='status':
        print(c,job,'04',sha(src),'05',sha(dst) if dst.exists() else 'not started')
        print('checked',sorted(f.parent.name for f in d.glob('probes/*/checks.json')))
        return
    if op=='start' or smoke:
        dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists():
            with dst.open('xb') as stream:stream.write(src.read_bytes())
        assert dst.resolve()==dst
        print(dst,sha(dst),'same' if sha(dst)==sha(src) else 'preserving changed file')
        if not smoke:return
        rev=rev or 'check';sel=[r.names(c)[0],r.names(c)[-1]]
    assert op in ('preview','finish','smoke','cameras') and (op=='cameras' or m.NAME.fullmatch(rev))
    folder=d/'probes'/rev
    assert folder.resolve()==folder and dst.resolve()==dst
    cams=r.views(c)+read(r.A/'evidence-extra.json').get(c,[])
    manifest=read(r.A/'verified.json')['sha256']
    pool={}
    for ref,pic in r.photos(c).values():
        path=Path(pic)
        pool[ref]=dict(path=path,h=manifest[os.path.relpath(path,r.A).replace(os.sep,'/')])
    for v in read(r.A/'evidence-extra.json').get(c,[]):
        ref=v['reference']
        path=Path(read(r.B/'evidence.json')[ref]['pic'])
        assert sha(path)==read(r.B/'evidence.json')[ref]['sha256']
        pool[ref]=dict(path=path,h=sha(path))
    if (d/'diagnostic.json').is_file():
        extra=read(d/'diagnostic.json')
        assert all(x['id'].startswith('Test05_') for x in extra)
        cams.extend(extra)
    ids=[v['id'] for v in cams]
    assert len(ids)==len(set(k.lower() for k in ids)) and all(m.NAME.fullmatch(k) for k in ids)
    snap=folder/src.name
    if op=='finish':
        ch=read(folder/'checks.json')
        assert ch['full'] and ch['cameras']==cams
        expected={tag+'-'+k+'.png' for tag in ('before','after') for k in ids}
        assert set(ch['images'])==expected and ch['changed']==[k for k in ids if ch['images']['before-'+k+'.png']!=ch['images']['after-'+k+'.png']]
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
    if op=='cameras':
        for v in cams:print(v['id'],v.get('reference','-'))
        return
    if sel:cams=[v for v in cams if v['id'] in sel]
    for v in cams:
        assert not v.get('reference') or v['reference'] in pool,v.get('reference')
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
          f'<h1>{job} / {rev}</h1><p>第四轮验收模块与第五轮候选的单模块 CPU 投影。街景为参照，估位有误差。车流、玻璃反射与树冠以全街复拍为准。</p>']
    for v in cams:
        ref=v.get('reference');k=v['id'];pics=[]
        if ref:
            f=pool[ref]['path'];photos[ref]=sha(f)
            assert photos[ref]==pool[ref]['h']
            pics.append((ref,f))
        pics.extend([(title,folder/(tag+'-'+k+'.png')) for tag,title in [('before','04'),('after','05')]])
        body.append(f'<h3>{k}</h3><section>')
        for title,f in pics:
            url=quote(os.path.relpath(f,folder).replace(os.sep,'/'),safe='/-._')
            body.append(f'<a href="{url}">{html.escape(title)}<img src="{url}" loading="lazy"></a>')
        body.append('</section>')
    (folder/'index.html').write_text('\n'.join(body)+'</html>','utf8')
    save(folder/'checks.json',dict(job=job,agent=i,revision=rev,cameras=cams,models=models,images=images,photos=photos,changed=diff,full=not sel))
    print(folder/'index.html','frames',len(cams),'changed',diff)
if __name__=='__main__':run(*sys.argv[1:])

