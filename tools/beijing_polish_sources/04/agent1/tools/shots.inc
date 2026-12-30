
from r4 import A,CPU,SHOW,read,save
def render(mode,ver,*codes):
    for c in codes or r.JOBS:
        proof=mode in ('proof','trial','roads','structure')
        high=mode=='Cycles'
        if mode in ('flow','hold'):
            vs=read(A/('flows.json' if mode=='flow' else 'holdout.json'))[c]
        elif mode=='review':
            vs=[v for v in r.views(c) if v['id'] not in r.names(c) and (ver!='before' or v['id'] in read(A/'photos.json')[c] or v['id'] in ('Main','Offset'))]
        elif mode=='empty':vs=[v for v in r.views(c) if v['id'] in r.names(c)]
        else:vs=[v for v in r.views(c) if v['id'] in r.names(c)]
        if mode=='proof':
            vs+=[v for v in r.views(c) if v['id'] in ('Main','Offset','Eval_CY_Road','Eval_EL_R','Test03_Q35_EL_R','Test03_Q35_CE_F','Test03_Q35_CE_R','Test03_Q35_EL_F','Test03_Q25_YJ_R','View_N01_SC_R','View_Q01_H01_F','Ref_SD_02_facade','Ref_SD_detail_03','BJ11_H03_01','BJ13_H03_01','BJ13_H03_02','Route_01','Eval_QZ_F','Eval_LT_R')]
        if not vs:continue
        width,n=(1920,22) if high else (1456,13) if mode=='hold' else (928,7) if proof or mode=='empty' else (800,5)
        sc,gpu=setup(n)
        parts=r.paths(c,ver)
        for f in parts:renderer.load_section(sc,f,True,preview=f.name=='context')
        if mode=='empty':
            cars=[o for o in sc.collection.objects if o.name.endswith('_traffic')]
            assert len(cars)==1
            for o in cars:sc.collection.objects.unlink(o)
        shoot(sc,mode,ver,c,vs,parts,width,n,gpu)
if __name__=='__main__':
    ms,ver,*codes=sys.argv[sys.argv.index('--')+1:]
    for mode in ms.split(','):render(mode,ver,*codes)

