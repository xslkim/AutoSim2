from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r5 import *
from render import setup,renderer,shoot
cams=[v for v in views('H01') if v['id'] in ['View_N01_SJ_R','View_Q01_H01_R']]+[v for v in read(A/'evidence-extra.json')['H01'] if '_SI_' in v['id']]
for ver in ('before','after'):
    sc,gpu=setup(10)
    parts=[CPU/(('union' if ver=='after' else 'union-before') if job==JOBS['H02'] else ver)/job/'core' for job in read(p.JOIN/'sources.json')]+[CPU/ver/'joined/shangdi/tower']+([CPU/'apron'] if ver=='after' else [])
    for f in parts:renderer.load_section(sc,f,True,preview=False)
    shoot(sc,'seam',ver,'H01',cams,parts,1280,10,gpu)

