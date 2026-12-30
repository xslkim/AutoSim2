import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import setup,renderer,examine
from r5 import *
ver=sys.argv[-1];rr={}
for c in JOBS:
    sc,gpu=setup(1)
    for f in paths(c,ver):renderer.load_section(sc,f,True,preview=f.name=='context')
    bpy.context.view_layer.update()
    vv=read(A/'flows.json')[c]
    lines=[('run'+s,[v['eye'][:2] for v in vv if v['id'].startswith('Run04_'+s)],False)for s in ('F','R')]
    rr[c]=examine(sc,lines)
    print(c,[(d['id'],d['bad'],d['hits'])for x in ['runs','fixed']for d in rr[c][x]])
save(A/('flowcheck-'+ver+'.json'),rr)

