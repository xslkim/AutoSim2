from r5 import *
import re
from collections import Counter
from shapely.geometry import Polygon
def run():
    total={}
    for tag in ['before','after']:
        geo=read(A/f'geometry-{tag}.json')
        stats=read(A/f'ray-{tag}.json')
        for c,vv in read(A/'late.json').items():
            for v in vv:
                h,front,around=read(A/'late-ray.json')[tag][v['id']]
                stats[c][v['id']]=dict(down=[h[0],'',h[1]],sides=around,front=front,up=None)
        result={}
        for c,rr in stats.items():
            issues={}
            for k,r in rr.items():
                gap=geo[c]['gaps'][k]
                g=r['down'][2] if r['down'] else ''
                if not g or gap<1.2 or any(r['sides']) or r['up'] or not re.search('asphalt|road|line|lane|stripe|paint|arrow|zebra|crosswalk|dash|mark|stop',g,re.I):
                    issues[k]=dict(ground=g,near=any(r['sides']),covered=bool(r['up']),vehicle=gap)
            result[c]=dict(all=len(rr),flag=issues,shortest_formal=min(geo[c]['gaps'][q] for q in names(c)))
        assert sum(b['all']for b in result.values())==284
        total[tag]=result
    print({c:len(v['flag'])for c,v in result.items()})
    assert all(set(total['after'][c]['flag'])<=set(total['before'][c]['flag']) for c in JOBS)
    s=(src/JOBS['H03']/'landmark.py').read_text('utf8')
    import ast
    towers=[ast.literal_eval(x.args[2]) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.Call) and getattr(x.func,'id',None)=='_build_stepped_dark_highrise_tower' and isinstance(x.args[2],ast.List)]
    t=math.atan2(54.87,177.94)
    def w(x,y):return (-13866.44+x*math.cos(t)-y*math.sin(t),15596.41+x*math.sin(t)+y*math.cos(t))
    towerA=Polygon([w(15.59,50.09),w(13.54,32.2),w(42.3,31.28),w(42.3,23.6),w(58.55,23.6),w(58.55,27.1),w(49.,36.4),w(37.8,44.1),w(21.52,56.55)])
    towerB=Polygon(towers[1])
    assert towerB.is_valid and towerB.distance(towerA)>7.
    total['tower_shell_gap']=round(towerA.distance(towerB),3)
    old=read(A/'sky-before.json');new=read(A/'sky-after.json')
    total['stable']=[k for k in old if old[k]==new[k]]
    total['flow']={c:{t:[[r['id'],r['bad'],r['hits']] for r in v[t]] for t in ['runs','fixed']}for c,v in read(A/'flowcheck-after.json').items()}
    print(total['tower_shell_gap'],total['stable'])
    save(A/'coverage05.json',total)
if __name__=='__main__':run()
