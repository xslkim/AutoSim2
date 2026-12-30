from r4 import *
from PIL import Image,ImageChops,ImageStat
from handoffs import check
import csv,ast
def intake():
    sheets={};audit={};fp={};plus={};pairs={};assets={};refs={}
    def mark(f):
        assert f.is_file(),f
        assets[key(f)]=sha(f)
    root=Path("E:/AutoSim2-input/BJ03")
    original=read(A/'photos.json')
    for i in [5,6]:
        d=A.parent/f'agent{i}'
        for f in list(d.glob('*.md'))+list(d.glob('*.csv'))+list(d.glob('notes/*.md')):mark(f)
        assert len(list(d.glob('notes/*.md')))==8 and 'READY'in (d/'ready.md').read_text('utf-8-sig')
        rows=list(csv.DictReader((d/'anchors.csv').open(encoding='utf-8-sig')))
        for x in rows:
            assert len(x)==15 and all(v for v in x.values())
            f=Path(x['source'])
            if not f.is_absolute():f=(ROOT if x['source'].startswith('refs/') else root if x['source'].startswith('_capture') else root/'polish')/f
            mark(f)
            with Image.open(f) as im:im.verify()
            refs[x['shot']]=str(f)
        audit[str(i)]=dict(anchors=len(rows),sites=sorted({x['site'] for x in rows}))
    for c in JOBS:
        plus[c]=[];pairs[c]={}
    for i,c in J.items():
        q=check(i,c)
        assert q['status'] in ['文件齐，待逐图核验','已接入'],q
        d=ROOT/q['path'];f=d/'probes'/q['revision']; ch=read(f/'checks.json')
        for path in list(d.glob('*.md'))+list(d.glob('*.json'))+[f/'checks.json',f/m.entry_file(JOBS[c]),d/'overlay'/m.entry_file(JOBS[c])]:mark(path)
        sources={v['ref']:v['pic'] for v in read(B/(c+'.json'))['photos'].values()}
        sources.update({k:x['pic']for k,x in read(B/'evidence.json').items()if x.get('pic')})
        frozen={v['id']:v for v in views(c) if not v['id'].startswith(('Test04_','Road04_'))}
        diff={};pics=[]
        for v in ch['cameras']:
            k=v['id']
            if k in frozen:
                old=frozen.pop(k)
                for name in ['eye','target','hfov']:
                    assert old[name]==v[name],(k,name)
            else:
                assert k.startswith('Test04_'),k
                plus[c].append(dict(v,job=JOBS[c],sun=161.,alt=29.,ev=0.,traffic_s=0.))
            photo=None
            if v.get('reference') in sources:
                r=v['reference'];photo=Path(sources[r])
                assert sha(photo)==ch['photos'][r]
                mark(photo)
                if k.startswith('Test04_'):pairs[c][k]=[r,str(photo)]
            ab=[f/(name+'-'+k+'.png')for name in ('before','after')]
            for pth in ab:mark(pth)
            with Image.open(ab[0])as a,Image.open(ab[1])as b:
                assert a.size==b.size and min(ImageStat.Stat(z.convert('L')).stddev[0]for z in (a,b))>2,(c,k)
                delta=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
                diff[k]=round(sum(ImageStat.Stat(delta).mean)/3,7)
            pics.append([k,str(photo)if photo else None,*map(str,ab)])
        assert not frozen
        assert set(ch['changed'])=={k for k,x in diff.items()if x},(c,set(ch['changed'])^{k for k,x in diff.items()if x})
        def sig(f):
            md=ast.parse(f.read_text('utf-8-sig'))
            return {n.name:ast.dump(n) for n in md.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        old=sig(B.parent/f'agent{i}'/JOBS[c]/'overlay'/m.entry_file(JOBS[c]))
        new=sig(f/m.entry_file(JOBS[c]))
        changes=sorted(n for n in old.keys()|new.keys() if old.get(n)!=new.get(n))
        audit[str(i)]=dict(q,differences=diff,code_changes=changes,stats=ch['models'])
        fp[c]=pics
        print(i,c,len(diff),len(ch['changed']),len(plus[c]),changes[:24])
    for k,x in [('intake',audit),('probe-pairs',fp),('receipt',assets),('supplement',plus),('supp-photos',pairs),('anchors',refs)]:
        file=A/(k+'.json')
        if file.is_file() and k in ('receipt','supplement','supp-photos','anchors'):assert read(file)==x
        else:save(file,x)
    print('sources',len(assets),'anchors',len(refs))
if __name__=='__main__':intake()

