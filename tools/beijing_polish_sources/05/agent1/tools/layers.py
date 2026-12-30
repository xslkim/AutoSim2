from r5 import *
import beijing_pack as pack
from beijing_assets.shop_check import inspect
import numpy as np,importlib,random,runpy
def install(c,ver):
    job=JOBS[c];i=next(i for i,v in J.items() if v==c)
    layer=src/job
    public=ver!='structure'
    ref=PRE/'accepted'/job/m.entry_file(job)
    assert sha(ref)==read(DIS/'seeds.json')[c]['sha256']
    model=ref
    other=A/'accepted'/job/ref.name
    if ver!='calib' and other.exists():
        assert sha(other)==read(other.parent/'review.json')['sha256']
        model=other
    if ver=='union':
        assert c=='H02'
        source=model.read_text('utf8')
        assert source.count('def _build_south_4th_st_tech_complex(')==1
        start=source.index('    raw_bldg = (',source.index('def _build_south_4th_st_tech_complex('))
        end=source.index('    west_hedge = ',start)
        assert 20<source[start:end].count(chr(10))<100 and source[start:end].count('    raw_bldg = (')==1
        out=A/'compiled/union'/job/model.name
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(source[:start]+'    s4_sc = root.child((P4_0[0] - ox, P4_0[1] - oy, 0.0), YAW4)'+chr(10)+source[end:],'utf8')
        save(A/'seam-source.json',dict(original=key(model),original_hash=sha(model),layer=key(out),layer_hash=sha(out),removed_lines=source[start:end].count(chr(10))))
        model=out
    if layer.is_dir():sys.path.insert(0,str(layer))
    m.read_model(job)
    mesh,ir=m.read_model(job,model,return_ir=True)
    shop=inspect(ir)
    assert shop['blocked']==0,shop
    mod=sys.modules[model.stem]
    if c=='H06' and not public and model!=ref:
        import public05
        public05.shelters(ir,job,mod)
    street='road' if c in ('H06','F01') else 'street'
    env='greenery' if c in ('H06','F01') else 'env'
    if public:
        from public05 import apply
        apply(ir,job,sys.modules.get('street'),sys.modules[model.stem],ver)
    if public and ver!='calib':
        from foreground import update
        update(c,ir,sys.modules.get('street'),mod)
    pack._validate(ir,read(base(c)/'assignment.json')['bounds_xy_m'])
    folder=CPU/'stage'/ver/job;ir.write_section(folder)
    section=read(folder/'section.json')
    assert not section['instances'] and not section['lights']
    dst=paths(c,ver)[0];meta=read(dst/'section.json')
    mapping=[]
    for mat in section['materials']:
        if mat not in meta['materials']:
            if any(x['name']==mat['name'] for x in meta['materials']):
                mat=dict(mat,name='Pass03_'+mat['name'])
                if mat not in meta['materials'] and any(x['name']==mat['name'] for x in meta['materials']):
                    mat=dict(mat,name='Pass04_'+mat['name'])
            if mat not in meta['materials']:meta['materials'].append(mat)
        mapping.append(meta['materials'].index(mat))
    changed={}
    for b in section['batches']:
        old,=[v for v in meta['batches'] if v['name']==b['name']]
        assert not old['point_attrs']
        with np.load(folder/b['file'],allow_pickle=False) as data:arr=dict(data)
        arr['mat_indices']=np.asarray(mapping,dtype=np.int32)[arr['mat_indices']]
        if ver=='before':
            with np.load(dst/old['file']) as data:
                for k in data.files:assert np.array_equal(arr[k],data[k]),(c,b['name'],k)
            continue
        np.savez_compressed(dst/old['file'],**arr)
        meta['batches'][meta['batches'].index(old)]=dict(b,file=old['file'],category=old['category'])
        changed[b['name']]=[old['num_faces'],b['num_faces']]
    if ver!='before':
        for k in ['faces','verts']:meta['stats']['total_'+k]=sum(b['num_'+k] for b in meta['batches'])
        save(dst/'section.json',meta)
    save(dst.parent/'shop_checks.json',shop)
    save(dst.parent/'build.json',dict(model=key(model),sha256=sha(model),changed=changed,shop=shop['total']))
    print(c,ver,changed,flush=True)

