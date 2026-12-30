from r5 import *
def summarize():
    result={}
    for tag in ['before','west','rear','trial','after']:
        f=A/('sky-'+tag+'.json')
        if not f.exists():continue
        out=result[tag]={}
        for k,rows in read(f).items():
            lines=out[k]={}
            for h,row in rows.items():
                visible=[n for n,v in enumerate(row) if v and '_E_' not in v[3] and 'Twig'not in v[3] and 'Bark'not in v[3]]
                spans=[[a/5,b/5]for a,b in zip(visible,visible[1:])if b-a>3]
                lines[h]=dict(gaps=spans,extent=[min(visible)/5,max(visible)/5] if visible else None)
        vals=out['View_H03_SJ_R']['0.145']['gaps']
        l,r=next(x for x in vals if x[0]<57<x[1] or (tag=='west' and x[0]<61<x[1]))
        out['gap']=dict(left=l,right=r,center=(l+r)/2,width=round(r-l,2))
        print(tag,out['gap'])
    save(A/'gaps.json',result)
if __name__=='__main__':summarize()

