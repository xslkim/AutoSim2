"""Compare a few hand-read facade anchors, then run the original geometry tests on the trial."""
import math
import numpy as np
import beijing_polish as p
import beijing_polish_study as s

# Coordinates are in the original 1015 x 938 viewer, manually marked to about 3 to 5 px.
MEASURES={'H01':dict(y=376,x=[428,812],roof=238),'H03':dict(y=211,x=[322,392])}

def spans(folder,code,cam):
    meta=p.read(folder/'section.json')
    item=meta['batches'][int(code=='H03')]
    names=[m['name'] for m in meta['materials']]
    with np.load(folder/item['file']) as data:
        pick=np.array([n.startswith(('SC_W_','StudySC')) if code=='H01' else True for n in names])
        points=data['verts'].reshape(-1,3).astype(float)
        end=data['loop_starts']+data['loop_totals']-1
        i=data['loops']
        j=np.roll(i,-1)
        j[end]=i[data['loop_starts']]
        take=np.repeat(pick[data['mat_indices']],data['loop_totals'])
        i,j=i[take],j[take]
        ids=np.unique(i)
    eye=np.array(cam['eye'])
    front=np.array(cam['target'])-eye
    front/=np.linalg.norm(front)
    right=np.cross(front,[0,0,1.])
    right/=np.linalg.norm(right)
    up=np.cross(right,front)
    w,h=cam['frame_wh']
    f=.5*w/math.tan(math.radians(cam['hfov']/2))
    rel=points-eye
    depth=rel@front
    # All buildings crossing either scan line are far in front of the near plane.
    y=MEASURES[code]['y']
    vertical=(h/2-y)*depth-f*(rel@up)
    keep=(depth[i]>1)&(depth[j]>1)&((vertical[i]>0)!=(vertical[j]>0))
    i,j=i[keep],j[keep]
    a=vertical[i]/(vertical[i]-vertical[j])
    xyz=rel[i]*(1-a[:,None])+rel[j]*a[:,None]
    xs=w/2+f*(xyz@right)/(xyz@front)
    if code=='H01':
        top=np.min(h/2-f*(rel[ids]@up)/depth[ids])
        return dict(x=[round(float(xs.min()),2),round(float(xs.max()),2)],roof=round(float(top),2))
    # Remaining projected edges delimit the gap between the western building
    # and the first glazed tower. Test face spans as well to detect a closed gap.
    center=sum(MEASURES[code]['x'])/2
    with np.load(folder/item['file']) as data:
        loops=data['loops']
        starts=data['loop_starts']
        counts=data['loop_totals']
        ii=loops
        jj=np.roll(ii,-1)
        jj[starts+counts-1]=loops[starts]
        mask=(depth[ii]>1)&(depth[jj]>1)&((vertical[ii]>0)!=(vertical[jj]>0))
        assert len(xs)==int(mask.sum())
        v=np.full(len(ii),np.nan)
        v[mask]=xs
        low=np.fmin.reduceat(v,starts)
        high=np.fmax.reduceat(v,starts)
        if np.any((low<=center)&(high>=center)):
            return dict(x=None)
    return dict(x=[round(float(xs[xs<center].max()),2),round(float(xs[xs>center].min()),2)])

def metrics():
    result={}
    for code,job in p.JOBS.items():
        records={'reference':dict(MEASURES[code])}
        for phase in ['registered','lens','model']:
            folder=(s.CPU if phase=='model' else p.CPU)/'after'/job/('context' if code=='H01' else 'core')
            f=next((s.SHOW/phase/'Cycles/after'/code).glob('*facade.json'))
            records[phase]=spans(folder,code,p.read(f)['camera'])
        for v in records.values():
            v['span_px']=round(v['x'][1]-v['x'][0],2) if v['x'] else 0
        result[code]=records
    return result

def neighbor_check(folder):
    import shapely as sh
    from beijing_bj10_screen import sections
    result={}
    for height in (.8,2.2,4.1,6.1,8.9,11.,13.,16.,19.,22.,24.,26.,28.,31.):
        sc=sh.union_all([sh.union_all(a) for _,a,_ in sections(folder,height)])
        other=sh.union_all([sh.union_all(a[sh.intersects(a,sh.box(-13042,14020,-13000,14060))]) 
                            for mobile,a,labels in sections(p.OLD/'shangdi-five/core',height) if not mobile])
        if not other.is_empty:
            result[str(height)]=round(float(sc.distance(other)),3)
    return result

def verify():
    import beijing_polish_audit as audit
    from PIL import Image
    import time
    frozen=p.read(p.QA/'sha256.json')['files']
    revision=p.read(p.QA/'revision.json')
    changed=[k for k,v in {**frozen,**revision}.items() if p.sha(p.ROOT/k)!=v]
    if changed:raise ValueError(changed)
    renders={}
    for code,cams in s.CAMS.items():
        for name in cams:
            rows=[]
            for phase in ['registered','lens','model']:
                path=s.SHOW/phase/'Cycles/after'/code/(name+'.png')
                rec=p.read(path.with_suffix('.json'))
                with Image.open(path) as im:
                    im.verify()
                    assert im.size==(2400,p.height(rec['camera'],2400))
                rows.append(rec)
                renders[p.relative(path)]={'sha256':p.sha(path),'seconds':rec['seconds']}
            a,b,c=rows
            assert a['camera']==next(v for v in p.cameras(code) if v['id']==name)
            assert dict(a['camera'],hfov=b['camera']['hfov'])==b['camera']==c['camera']
            assert a['parts']==b['parts'] and b['parts']!=c['parts']
            for k in ('exposure','samples','version','device'):
                assert a[k]==b[k]==c[k]
    results=metrics()
    spacing=neighbor_check(s.CPU/'after/joined/shangdi/tower')
    assert min(spacing.values())>0
    p.CPU=s.CPU
    current={k:audit.segment('after',k,j) for k,j in p.JOBS.items()}
    current['joint']=audit.joint('after')
    issues=audit.validates(dict(before=p.read(p.QA/'checks.json')['before'],after=current))
    data=dict(checked=time.strftime('%Y-%m-%d %H:%M:%S'),metrics=results,neighbor_section_clearance_m=spacing,
              unchanged=dict(baseline=len(frozen),polish01=len(revision)),changed=changed,images=renders,
              geometry_tests=current,issues=issues)
    p.save(s.BASE/'study-checks.json',data)
    p.save(s.BASE/'anchors.json',results)
    print(results,spacing,issues)
    if issues:raise ValueError(issues)

if __name__=='__main__':verify()

