import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import isolate,r
isolate()
from render import setup,renderer
import bpy
from mathutils.bvhtree import BVHTree
from collections import Counter
result={}
for ver in ('before','after'):
    sc,gpu=setup(1);renderer.load_section(sc,r.paths('F01',ver)[0],True)
    mesh=next(o for o in sc.collection.objects if o.name.endswith(('_blocks','_landmark')))
    names=[m.name for m in mesh.data.materials]
    pts=[mesh.matrix_world@v.co for v in mesh.data.vertices]
    wire=[];bridge=[];mat=[]
    for f in mesh.data.polygons:
        n=names[f.material_index]
        if 'Bridge' not in n and 'CatenaryWire' not in n:continue
        if not -10575<f.center.y<-10493:continue
        if 'CatenaryWire' in n:
            wire.append(tuple(f.vertices))
        else:
            bridge.append(tuple(f.vertices));mat.append(n)
    assert wire and bridge
    def tree(polys):return BVHTree.FromPolygons(pts,polys,all_triangles=False)
    hits=tree(wire).overlap(tree(bridge))
    pairs=Counter(mat[j]for i,j in hits)
    pos=[[mat[j],[[round(v,4) for v in pts[p]] for p in bridge[j]]] for i,j in hits]
    print(ver,len(wire),len(bridge),len(hits),pairs,flush=True)
    deck=tree(bridge)
    shifted={}
    orig=pts
    for dx in [0.,3.9,4.25,4.35,4.45,4.60]:
        pts=[v.copy()for v in orig]
        for i in {i for ids in wire for i in ids}:
            v=pts[i]
            factor=max(0.,min(1.,(v.y+10644.)/57.,(-10468.-v.y)/28.5))
            v.x+=dx*factor
        trial=tree(wire).overlap(deck)
        shifted[str(dx)]=dict(overlaps=len(trial),materials=Counter(mat[j]for i,j in trial))
    result[ver]=dict(hits=len(hits),pairs=pairs,triangles=pos,wire_only_experiment=shifted)
    print(shifted)

r.save(r.A/'wire-hits.json',result)
