"""Read-only against external deliveries. Pinning requires an explicit, reviewed SHA."""
from r5 import *
import re, csv
from collections import Counter
def inspect(i,c):
    j=JOBS[c];d=A.parent/f'agent{i}'/j
    basefile=PRE/'accepted'/j/m.entry_file(j)
    seed=read(DIS/'seeds.json')[c]['sha256']
    assert sha(basefile)==seed==read(PRE/'handoffs.json')[c]['accepted']
    f=d/'overlay'/basefile.name
    r=dict(site=c,job=j,author=i,base=seed,draft=sha(f) if f.is_file() else None,
        probes=sorted(u.parent.name for u in d.glob('probes/*/checks.json')),state='尚未交接',used=seed)
    accepted=A/'accepted'/j/basefile.name
    if accepted.is_file():
        review=read(accepted.parent/'review.json')
        assert review['sha256']==sha(accepted) and review['base']==seed
        r['used']=sha(accepted)
    if not (d/'handoff.json').is_file():return r
    h=read(d/'handoff.json')
    rev=h['revision']
    assert m.NAME.fullmatch(rev)
    root=d/'probes'/rev
    assert root.resolve()==root
    info=read(root/'checks.json')
    cams=views(c)+read(A/'evidence-extra.json').get(c,[])
    if (d/'diagnostic.json').is_file():
        more=read(d/'diagnostic.json')
        assert all(x['id'].startswith('Test05_') and m.NAME.fullmatch(x['id']) for x in more)
        cams+=more
    assert info['full'] and info['cameras']==cams
    ids=[v['id']for v in cams]
    assert len(set(k.lower()for k in ids))==len(ids)
    assert sha(f)==sha(root/basefile.name)==info['models']['after']['sha256']==h['candidate']!=seed
    assert seed==info['models']['before']['sha256']==h['baseline']
    assert set(info['images'])=={t+'-'+k+'.png' for k in ids for t in ('before','after')}
    for k,v in info['images'].items():assert sha(root/k)==v
    pool={x:Path(y) for x,y in photos(c).values()}
    pool.update({v['reference']:Path(read(B/'evidence.json')[v['reference']]['pic']) for v in read(A/'evidence-extra.json').get(c,[])})
    assert set(info['photos'])=={v['reference']for v in cams if v.get('reference')}
    for k,v in info['photos'].items():assert sha(pool[k])==v
    delta=[k for k in ids if info['images']['before-'+k+'.png']!=info['images']['after-'+k+'.png']]
    assert info['changed']==delta
    assert h==dict(job=j,agent=i,revision=rev,baseline=seed,candidate=sha(f),cameras=len(ids),changed=delta)
    for q in ('report','progress','evidence','requests'):assert (d/(q+'.md')).stat().st_size>0
    r.update(changed=delta,reverse=[k for k in delta if k.endswith('_R')],cameras=len(ids),revision=rev,state='已接入' if r['used']==sha(f) else '交接文件通过，待复核视图及全街边界')
    return r
def snapshot():
    data={}
    for i,c in J.items():
        try:data[c]=inspect(i,c)
        except Exception as e:data[c]=dict(author=i,used=read(DIS/'seeds.json')[c]['sha256'],state='拒绝交接 '+repr(e),probes=[])
    for i in (5,6):
        folder=A.parent/f'agent{i}'
        shots=Path(f'E:/AutoSim2-input/BJ03/polish/05-agent{i}')
        data[str(i)]=dict(notes=[key(f) for f in folder.rglob('*.md') if not f.name=='progress.md'],images={f.name:sha(f) for f in shots.rglob('*.png')},anchors=len(list(csv.DictReader((folder/'anchors.csv').open(encoding='utf-8-sig')))) if (folder/'anchors.csv').exists() else 0)
    return data
def pin(c,digest,reason):
    assert len(reason)>15
    i=next(i for i in J if J[i]==c)
    r=inspect(i,c)
    assert r['draft']==digest and r.get('cameras') and r['changed']
    j=JOBS[c];dst=A/'accepted'/j/m.entry_file(j)
    assert not dst.exists()
    dst.parent.mkdir(exist_ok=True,parents=True)
    source=A.parent/f'agent{i}'/j/'probes'/r['revision']/dst.name
    shutil.copyfile(source,dst)
    assert sha(dst)==digest
    save(dst.parent/'review.json',dict(base=r['base'],sha256=digest,reason=reason,entry=r))
if __name__=='__main__':
    if sys.argv[1:2]==['pin']:pin(*sys.argv[2:])
    d=snapshot()
    print(json.dumps(d,ensure_ascii=False,indent=1))
    if sys.argv[1:2]==['record']:
        save(A/'intake.json',d)
        save(A/'receipts'/(time.strftime('%Y%m%d-%H%M%S')+'.json'),d)

