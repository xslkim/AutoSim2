"""Check the meshes, including slanted and narrow underside strips."""
import numpy as np, shapely as sh
from check import isolate,r
def test(ver):
    folder=r.paths('F01',ver)[0];s=r.read(folder/'section.json')
    deck=[];wires=[];rod=[]
    for b in s['batches']:
        if not b['name'].endswith(('_blocks','_landmark','_traffic')):continue
        with np.load(folder/b['file']) as a:
            V=a['verts'].reshape(-1,3).astype(float)
            M=a['mat_indices'];I=a['loop_starts'];N=a['loop_totals'];L=a['loops']
        for j in np.unique(M):
            label=s['materials'][j]['name']
            if not any(t in label for t in ['Bridge','CatenaryWire','TrolleyPole']):continue
            for h in np.where(M==j)[0]:
                pts=V[L[I[h]:I[h]+N[h]]]
                if 'TrolleyPole' in label:
                    if pts[:,1].max()<-10499.:rod.append(pts[:,2].max())
                    continue
                if pts[:,1].max()<-10525. or pts[:,1].min()>-10517. or pts[:,2].max()<4.20:continue
                for k in range(1,len(pts)-1):
                    a=pts[[0,k,k+1]]
                    a[:,:2]-=(-5180,-10521)
                    poly=sh.Polygon(a[:,:2])
                    if poly.area<1.e-9:continue
                    plane=np.linalg.solve(np.column_stack((a[:,:2],np.ones(3))),a[:,2])
                    (wires if 'CatenaryWire' in label else deck).append((poly,plane,label))
    tree=sh.STRtree([d[0] for d in deck])
    nearest={}
    for shape,p,_ in wires:
        for j in tree.query(shape,predicate='intersects'):
            q,t,mat=deck[j];ix=shape.intersection(q).intersection(sh.box(-12,-1.70,12,1.70))
            if ix.is_empty:continue
            pts=sh.get_coordinates(ix);h=np.column_stack((pts,np.ones(len(pts))))
            gap=h@(t-p);n=gap.argmin()
            if h[n]@t<3.8:continue
            x,y=pts[n];group=round(shape.centroid.x-5180,0)
            if group not in nearest or gap[n]<nearest[group][0]:
                nearest[group]=[float(gap[n]),mat,round(x-5180,3),round(y-10521,3),round(float(h[n]@p),4),round(float(h[n]@t),4)]
    assert nearest and rod
    return dict(collector=float(max(rod)),minimum=float(min(x[0] for x in nearest.values())),intersections=nearest)
def run():
    data={ver:test(ver) for ver in ['before','after']}
    r.save(r.A/'contact.json',data)
    print(data)
if __name__=='__main__':
    isolate();run()
