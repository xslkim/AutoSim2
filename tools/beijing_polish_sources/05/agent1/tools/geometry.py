from r5 import *
import shapely as sh
from shapely.affinity import translate,rotate
from beijing_bj10_screen import sections
from beijing_bj11_traffic import _vehicles
from shapely.geometry import box
from shapely.affinity import rotate,translate
from beijing_bj11_traffic import _vehicles
def contact(d):
 def rect(cx,cy,hd,x0,y0,x1,y1):return translate(rotate(box(x0,y0,x1,y1),hd,origin=(0,0)),cx,cy)
 stripe=rect(-12904,14462.5,-59.2,-3.1,-11.2,-2.72,11.2)
 walk=rect(-12904,14462.5,-59.2,-1.9,-11.2,1.9,11.2)
 return [[float(round(x,2)) for x in [*xy,f.distance(stripe),f.intersection(stripe).area,f.intersection(walk).area]]for xy,z,f in _vehicles(d) if f.distance(stripe)<10]

def trolley(d,dx,dy):
    o,z,f=next((x,z,b) for x,z,b in _vehicles(d) if b.area>16 and x[1]<-10480)
    swept=sh.union_all([f,translate(f,dx,dy)]).convex_hull
    result={}
    for z in [.20,.55,1.34,2.47,3.25,3.52,3.98]:
        closest=(999,'')
        for mobile,geos,names in sections(d,z):
            if mobile:continue
            sel=sh.intersects(geos,box(-5186,-10575,-5175,-10515))
            if not sel.any():continue
            dist=sh.distance(geos[sel],swept);idx=dist.argmin()
            closest=min(closest,(round(float(dist[idx]),4),str(names[sel][idx])))
        result[str(z)]=closest
    return result
def neighbor(v):
    tower=CPU/v/'joined/shangdi/tower'
    result={}
    for height in (.8,2.2,4.1,6.1,8.9,11.,13.,16.,19.,22.,24.,26.,28.,31.):
        sc=sh.union_all([sh.union_all(a) for _,a,_ in sections(tower,height)])
        other=sh.union_all([sh.union_all(a[sh.intersects(a,sh.box(-13042,14020,-13000,14060))])
                            for mobile,a,labels in sections(paths('H02','union' if v=='after' else 'union-before')[0],height) if not mobile])
        if not other.is_empty:result[str(height)]=round(float(sc.distance(other)),3)
    return result
def test(ver):
    import beijing_polish_audit as q
    report={}
    for c,j in JOBS.items():
        d=paths(c,ver)[0]
        if not d.exists():continue
        cars=list(_vehicles(d))
        after={b.wkb for _,_,b in cars}
        missing=[x.tolist() for x,z,b in _vehicles(base(c)/'core') if b.wkb not in after]
        cams=views(c)+read(A/'flows.json')[c]+read(A/'holdout.json')[c]+read(A/'reserve.json')[c]+read(A/'evidence-extra.json').get(c,[])+read(A/'late.json').get(c,[])
        gaps={v['id']:round(float(min(b.distance(sh.Point(v['eye'][:2])) for _,_,b in cars)),3) for v in cams}
        traffic=q.traffic.check(j,d.parent)
        driving=q.bj13.driving(read(d.parent/'assignment.json'),d.parent)
        view=q.beijing_view_checks.check(d.parent)
        shops=read(d.parent/'shop_checks.json')
        report[c]=dict(traffic=traffic,vehicles=driving,view=view,changed_centers=missing,gaps=gaps,shops={k:shops[k]for k in ('total','blocked')})
        print(c,len(cars),len(missing),[k for k,v in gaps.items()if v<.1],str([v['issues']for v in (view,driving,traffic)])[:240],report[c]['shops'],flush=True)
    for name,d in [('north_signal',contact(paths('H06',ver)[0])),('trolley',trolley(paths('F01',ver)[0],-1.75,42)),('trolley_lane',trolley(paths('F01',ver)[0],-3.05,45))]:
        report[name]=d;print(name,d,flush=True)
    if 'H01' in report:
        report['joint_gap']=neighbor(ver)
        print('joint_gap',report['joint_gap'],flush=True)
    save(A/('geometry-'+ver+'.json'),report)
if __name__=='__main__':
    for v in sys.argv[1:]:test(v)

