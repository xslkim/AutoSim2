"""Checks for model review, including photo provenance, full streets and render pairs."""
from beijing_polish_review import A,CPU,SHOW,JOBS,loc,views,m,p
from PIL import Image,ImageStat
import json

def photos():
    a5=m.INPUT/'polish/01'
    assert m.read(a5/'check_result.json')['check_passed']
    assert not m.read(m.EXTRA/'checks.json')['issues'] and not m.capture_check(m.EXTRA,m.DOC/'agent6.csv',True)['issues']
    extra=[(m.EXTRA,row) for row in m.rows(m.EXTRA/'manifest.csv')[1]]
    shots={r['shot']:(f/r['file'],r['capture_date']) for f,r in [*m.archive(),*extra] if r['status']=='ok'}
    for code in JOBS:
        job=loc(code)[1]
        for v in m.read(m.VERSION/job/'assignment.json')['reference_views']:
            shots[v['id']]=(m.ROOT/v['file'],v['capture_datetime'][:7])
    new=[r for r in m.rows(a5/'manifest.csv')[1]]+[r for _,r in extra]
    assert len(new)==len({r['panoid'] for r in new if r['panoid']})==14
    assert len({m.sha(shots[r['shot']][0]) for r in new})==14
    assert all(r['status']=='ok' and r['anchor1'] and r['anchor2'] for r in new)
    return shots

def frame(f):
    with Image.open(f) as im:
        im.load()
        assert im.format=='PNG' and ImageStat.Stat(im.convert('L')).stddev[0]>6, f
        return list(im.size)
def audit():
    import beijing_polish_audit as q
    import beijing_polish_intake as intake
    from beijing_bj11_traffic import _vehicles
    from shapely.geometry import Point
    shots=photos()
    results={}
    for c,i in JOBS.items():
        i,j,d=loc(c)
        assert intake.accept(d,j,i)[:2]==('可人工复核',[])
        control=m.read(A/(c+'.json'))
        assert all(m.sha(m.ROOT/k)==v for k,v in control['baseline'].items())
        assert all(m.sha(CPU/'after'/j/k)==v for k,v in {**control['unchanged'],**control['rebuilt']}.items())
        result=results[c]={}
        for ver,folder in [('before',m.VERSION/j),('after',CPU/'after'/j)]:
            cars=list(_vehicles(folder/'core'))
            gaps={v['id']:round(min((body.distance(Point(v['eye'][:2])) for _,z,body in cars if abs(z)<1),default=999),2) for v in views(c)}
            checks=dict(cars=q.bj13.driving(m.read(folder/'assignment.json'),folder),
                view=q.beijing_view_checks.check(folder),traffic=q.traffic.check(j,folder),camera_gap_xy=gaps)
            result[ver]=checks
            print(c,ver,[(k,str(v['issues'])[:120]) for k,v in checks.items() if 'issues' in v],min(gaps.values()),flush=True)
            checks['routes']=m.read(A/(c+'-'+ver+'-drive.json'))
            checks['coverage']=m.read(A/(c+'-'+ver+'-coverage.json'))
            assert min(gaps.values())>0 and not checks['view']['issues'] and not checks['cars']['issues']
        assert result['before']['routes']==result['after']['routes']
        assert not any(v['misses'] for v in result['after']['coverage'].values())
    p.save(A/'checks.json',results)

if __name__=='__main__':audit()
