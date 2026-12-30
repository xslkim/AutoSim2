"""Static bridge clearance on real exported triangles. No vehicle animation."""
from r5 import *
import numpy as np
import shapely as sh
def faces(folder):
    section=read(folder/'section.json')
    for b in section['batches']:
        if not b['name'].endswith(('_landmark','_traffic','_blocks')):continue
        with np.load(folder/b['file']) as a:
            L=a['loops'];V=a['verts'].reshape(-1,3).astype(float);m=a['mat_indices'];idx=a['loop_starts'];num=a['loop_totals']
        for mi in np.unique(m):
            label=section['materials'][mi]['name']
            if not any(w in label for w in ['CatenaryWire','BridgeConc','BridgeShadow','TrolleyPole']):continue
            for j in np.flatnonzero(m==mi):
                pts=V[L[idx[j]:idx[j]+num[j]]]
                if np.min(pts[:,1])<-10496.:yield label,pts
def run():
    results={}
    for ver in ('before','after'):
        cable=[];roof=[];collector=[]
        for label,points in faces(paths('F01',ver)[0]):
            if 'TrolleyPole'in label:
                collector.append(points[:,2].max());continue
            if 'CatenaryWire' in label:
                if abs(points[:,1].mean()+10521)<1.0 and 4.85<points[:,2].mean()<4.95:cable.append(points)
            elif points[:,2].min()>4.94 and points[:,1].min()<-10520<points[:,1].max():
                roof.append((label,points))
        assert roof and cable and collector
        w=np.concatenate(cable)
        centers=sorted(set(round(float(z),1) for z in w[:,0]))
        samples=[]
        for x in centers:
            xy=sh.Point(x,-10521.)
            hit=[]
            for label,pts in roof:
                if sh.Polygon(pts[:,:2]).buffer(.002).covers(xy):
                    hit.append((float(pts[:,2].min()),label))
            if hit:
                z,mat=min(hit)
                samples.append([x,round(z,3),mat,round(z-w[:,2].max(),3)])
        assert samples and min(q[-1]for q in samples)>0
        results[ver]=dict(underside=samples,wireTop=round(float(w[:,2].max()),3),collectorTop=round(float(max(collector)),3),rigidTranslationNotCertified=True)
    print(results)
    save(A/'contact.json',results)
if __name__=='__main__':run()
