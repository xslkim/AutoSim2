"""Only reinstate 04 context details supported by the receiving street mesh."""
from r5 import *
import numpy as np,shapely as sh
def masks():
    d=paths('H02','before')[0];s=read(d/'section.json')
    with np.load(d/next(b['file'] for b in s['batches'] if b['name'].endswith('_street'))) as a:
        V=a['verts'].reshape(-1,3);L=a['loops'];I=a['loop_starts'];n=a['loop_totals'];m=a['mat_indices']
    def surface(names,z):
        rr=[]
        for j in np.where(np.isin(m,[i for i,v in enumerate(s['materials']) if v['name'] in names]))[0]:
            v=V[L[I[j]:I[j]+n[j]]]
            if abs(v[:,2]-z).max()<.0001 and v[:,1].min()<14085:
                p=sh.Polygon(v[:,:2])
                if p.area>1e-6:rr.append(p)
        return sh.union_all(rr).buffer(-.04)
    return surface(['SD5_S_AsphaltInfo','SD5_S_AsphaltMain'],0.),surface(['SD5_S_HedgeSoil'],.20)
def patch(s,stop):
    block=s[s.index(stop):]
    snippet=block[len('    return\n'):block.index('    for v in (-6.04,')]
    snippet=snippet.replace('    # SI / N01-SJ reverse. Existing 4th Street context only, never loaded in the joint.', '    from island import masks\n    support,soil=masks()\n    north_band=north_band.intersection(support)')
    start=block.index('    # North median behind')
    end=block.index('    for j in range(6):',start)
    mass=block[start:end].replace('        m=root.child','        if not soil.contains(Point(x,y)):continue\n        m=root.child').replace('            for r in (-1,1):','            for r in (-1,1):').replace('                ht=rng.uniform','                if not soil.contains(Point(x+xp*.913-yp*.407,y+xp*.407+yp*.913).buffer(.38)):continue\n                ht=rng.uniform').replace('        m.box((0.,0.,-.085),(7.65,.759,.257),privet[0])','        # Limit each cluster to the original planting pit.\n        for t in range(-9,10):\n            dx=.388*t\n            if soil.contains(Point(x+dx*.913,y+dx*.407).buffer(.47)):m.box((dx,0.,-.39),(.41,.745,.55),privet[0])')
    return s[:s.index(stop)]+snippet+mass+'    return\n'
if __name__=='__main__':
    import r5
    sys.path[:0]=[str(d/'shangdi-info')for d in (A/'layer/after',ROOT/'districts/bj13',ROOT/'districts/bj11',ROOT/'districts')]
    r5.courtyard(A/'layer/after/shangdi-info')
    out=read(CPU/'apron/section.json')
    print(out['stats'])

