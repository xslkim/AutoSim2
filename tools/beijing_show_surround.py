"""Camera-specific Beijing backdrop layers; never a routable or surveyed map.

Use the local OSM index for nearby streets and large footprints. Towers in
unmapped gaps, elevations, facade rhythms and landscape are art direction.
"""
from pathlib import Path
import json
import math
import random
import sqlite3
import sys

import numpy as np
import shapely as s
from shapely.geometry.polygon import orient

from beijing_show import ROOT, OUT, SRC, read
from beijing_pack import DistrictIR

DB = ROOT/"outputs/beijing_city/source.sqlite"
WIDTH = dict(motorway=15,trunk=14,primary=13,secondary=12,tertiary=10,
             unclassified=8,residential=7,living_street=5,service=4)


def feature_rows(area):
    x0,y0,x1,y1 = area.bounds
    with sqlite3.connect(DB.as_uri()+"?mode=ro",uri=True) as con:
        rows = con.execute(
            "select f.kind,f.subtype,f.geom,f.tags from spatial s join features f on f.id=s.id "
            "where s.x1>? and s.x0<? and s.y1>? and s.y0<? order by f.id",(x0,x1,y0,y1)).fetchall()
    shapes = s.from_wkb([r[2] for r in rows])
    for i in np.flatnonzero(s.intersects(area,shapes)):
        kind,sub,_,tags = rows[i]
        yield kind,sub,shapes[i],json.loads(tags)


def number(t,k):
    try:
        return float(t.get(k,0))
    except (TypeError,ValueError):
        return 0


def cone(view,reach):
    xy = np.array(view["eye"][:2])
    d = np.array(view["target"][:2])-xy
    d = d / np.linalg.norm(d)
    p = np.array([-d[1],d[0]])
    spread = math.tan(math.radians(view["hfov"]*.5+7))
    return s.Polygon([xy-60*d-130*p,xy-60*d+130*p,
                      xy+reach*d+(130+reach*spread)*p,xy+reach*d-(130+reach*spread)*p])


def build(job,views):
    rng = random.Random("BJ13-background-"+job)
    pick,rf = rng.choice,rng.uniform
    first = views[0]
    eye = s.Point(first["eye"][:2])
    big = job=="fengke"
    second = job=="taiyanggong"
    reach = 4050 if big else 2450 if second else 1750
    cap = 344000 if big else 142000 if second else 69000
    ir = DistrictIR("surround_"+job)
    batch = ir.batch("backdrop_"+job)
    def palette(label,colors,**kw):
        return [ir.mat("sky_"+label+str(i),"#"+c,**kw) for i,c in enumerate(colors.split())]
    walls=palette("Wall","c0bab0 d1c5af a4988a bcc0bf 939d9e a2968d d2c6b9 b78a73 acafa9 bba790 8d8983")
    shade=palette("Glazing","546777 3c5264 5a6c74 57616b 384958 636e72 677f88 4d595e",rough=.32,metal=.25)
    roof=palette("Roof","84898a 858382 a09a90 6c7577 afada9 959292")
    stone=palette("Trim","bbb9b0 9b9b92 767b7c 52575a 5f6a6d dbdbd0")
    green=palette("Land","57644b 585f48 747949 6a7351 656f54 767750")
    leaf=palette("Crown","495b39 354832 515e3a 6f7338 3f513e 6b693f 394b31 76723c 746049 6a7143")
    road=palette("Road","555859 505358 616260 646767",kind="asphalt",rough=.84)
    ir.stats.update(visual_background_only=True,source="© OpenStreetMap contributors, ODbL",
                    inferred="Unmapped infill, heights, roof details, windows, plazas, carriageway widths and vegetation",
                    camera_ids=[v["id"] for v in views])
    field = s.union_all([cone(v,reach) for v in views]).intersection(eye.buffer(reach,quad_segs=28))
    if big:
        # The entire central Fengke streetscape, towers and crossings stay untouched.
        own = s.box(-14232,-10010,-13998,-8997).union(s.box(-15005,-10010,-14000,-9650))
    else:
        bounds=read(SRC/job/"assignment.json")["bounds_xy_m"]
        own=s.box(*bounds).buffer(79,join_style=2)
        if second:
            own=own.intersection(eye.buffer(627))
    field=field.difference(own)
    s.prepare(field)
    roads, buildings=[],[]
    for kind,sub,g,t in feature_rows(field):
        if kind=="building":
            if g.area<65 or not g.is_valid or not field.contains(g):
                continue
            buildings.append((g,sub,t))
        elif kind=="road" and t.get("tunnel")!="yes":
            w = WIDTH.get(sub,6)
            if (not t.get("oneway") and sub in ("primary","secondary","tertiary")):
                w*=1.45
            if g.distance(eye)>1550 and w<9: continue
            roads.append((g,w))
    if big:
        # Continuation across the northern edge. Keep the existing asphalt at Z=0.
        roads.append((s.LineString([(-14110,-9002),(-14105,-8755),(-14145,-8270)]),33))
        roads.extend((s.LineString([(-14650,y),(-14230,y+5)]),10) for y in [-9613,-9350])
    corridors=[g.buffer(.5*w+4,quad_segs=2) for g,w in roads]
    rt=s.STRtree(corridors)
    # Secondary layers use gently different elevations to avoid coincident faces.
    batch.paint_shapely(field,-.255,pick(green))
    for i,(g,w) in enumerate(roads):
        for line in s.get_parts(g.intersection(field)):
            if not isinstance(line,s.LineString) or line.length<2:continue
            strip=line.simplify(1.).buffer(w*.5,cap_style=2,join_style=2)
            batch.paint_shapely(strip,-.061+i%7*.007,pick(road))
            if line.distance(eye)<1050:
                batch.paint_shapely(strip.buffer(3.,join_style=2),-.09-i%6*.011,pick(stone[:3]))
            if w>11 and line.distance(eye)<1300:
                stripe=line.simplify(1.).buffer(.16,cap_style=2,join_style=2)
                batch.paint_shapely(stripe,-.006,stone[0])

    lots=[]
    for geom,sub,t in buildings:
        d=geom.distance(eye)
        if d>1900 and geom.area<230:continue
        if d>1150 and geom.area<120:continue
        poly=geom.simplify(.38 if d<850 else 2.5)
        if not isinstance(poly,s.Polygon) or poly.area<40:continue
        tag_h = number(t,"height") or 3.3*number(t,"building:levels")
        h = tag_h or (rf(9,25) if poly.area>5000 or sub in ("industrial","warehouse","factory") else
                      rf(8,17) if poly.area<330 else pick([rf(16,35),rf(25,68),rf(14,26)]))
        lots.append((poly,min(h,197),True))

    index=s.STRtree([g for g,_,_ in lots])
    # Infill follows neighbourhood blocks instead of a single regular skyline.
    # Wide margins leave side streets and corridors for real building outlines.
    x0,y0,x1,y1 = (round(n) for n in field.bounds)
    step=66 if big else 82
    for ix,x in enumerate(range(x0,x1,step)):
        for iy,y in enumerate(range(y0,y1,step)):
            if not s.contains_xy(field,x,y):continue
            d=math.hypot(x-eye.x,y-eye.y)
            if rng.random() < (.08 if d<1100 else .40 if d<2300 else .61):continue
            zone=math.sin(x*.013+y*.009)+math.cos(y*.017)
            w,h=rf(24,step*.78),rf(22,step*.76)
            dx,dy=rf(-5,5),rf(-5,5)
            rot=.03 if big and d<800 else round(.2*math.sin((ix//5+iy//6)*4.39),2)
            u=(math.cos(rot),math.sin(rot))
            poly=s.Polygon([(x+dx+a*u[0]-b*u[1],y+dy+b*u[0]+a*u[1])
                            for a,b in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))])
            clear=poly.buffer(4,join_style=2)
            if not field.contains(clear) or len(index.query(clear,predicate="intersects")) or len(rt.query(clear,predicate="intersects")):
                continue
            high = rf(27,64) if zone>.4 else rf(12,41)
            if d>790 and rng.random()<(.19 if zone>.35 else .08):
                high=rf(72,157)
            if d<510:high=min(high,43)
            lots.append((poly,high,False))
    lots.sort(key=lambda item:item[0].distance(eye))
    # Render surface bands only on facades that face a registered camera.
    def volume(poly,height):
        d=poly.distance(eye)
        glass=rng.random()<(.37 if d<950 else .21)
        main,window=(pick(shade),pick(stone[:3])) if glass else (pick(walls),pick(shade))
        top=pick(roof)
        poly=orient(poly,1.)
        x,y=poly.representative_point().coords[0]
        if d<980:
            batch.paint_shapely(poly.buffer(4,join_style=2),.165,pick(stone[:3]))
        batch.extrude_shapely(poly,-.3,height,main,top)
        floor=rf(3.05,4.2)
        levels=max(1,int(height/floor))
        if d<1080 and poly.area>175:
            radius=min(8.,poly.boundary.distance(s.Point(x,y))*.72)
            if radius>1:
                batch.box((x,y,height+.93),(radius*1.8,radius*1.15,1.9),pick(stone))
                if d<750:
                    for side in [-1,1]:
                        batch.box((x+radius*side*.49,y,height+2.2),(radius*.51,radius*.88,.8),pick(stone[2:4]))
        if d>2250:return
        ring=list(poly.exterior.coords)
        for (xa,ya),(xb,yb) in zip(ring,ring[1:]):
            length=math.hypot(xb-xa,yb-ya)
            if length<4:continue
            ux,uy=(xb-xa)/length,(yb-ya)/length
            nx,ny=uy,-ux
            if all(nx*(v["eye"][0]-xa)+ny*(v["eye"][1]-ya)<-20 for v in views):continue
            def panel(l,r,b,t,offset,mat):
                ax,ay=xa+l*ux+nx*offset,ya+l*uy+ny*offset
                bx,by=xa+r*ux+nx*offset,ya+r*uy+ny*offset
                batch.quad((ax,ay,b),(bx,by,b),(bx,by,t),(ax,ay,t),mat)
            every=1 if d<1100 else 2 if d<1580 else 4
            for level in range(0,levels,every):
                f=height/levels
                z=level*f
                panel(.55,length-.55,z+.82,z+f*(.48 if glass else .79),.06,window)
            if d<760:
                pitch=rf(3.,5.) if d<500 else rf(5.,8.)
                for offset in np.arange(pitch,length-.45,pitch):
                    panel(offset-.19,offset+.19,.33,height-.21,.115,main if not glass else stone[1])
                panel(-.18,length+.18,height-.66,height+.32,.23,pick(stone))
                panel(.05,length-.05,.1,min(3.3,height),.19,pick(shade))
    def count():
        return len(batch.buf.loops)-2*batch.buf.num_faces
    fitted=0
    for geom,h,real in lots:
        if count()>.81*cap:break
        volume(geom,h)
        fitted+=1
    occupied=s.STRtree([g for g,_,_ in lots[:fitted]])
    def tree(x,y,r):
        if big and math.hypot(x-eye.x,y-eye.y)<915:
            # Clumps supported on an exposed trunk for high-angle perspectives.
            bark=stone[3]
            batch.box((x,y,.76*r),(.35,.34,1.54*r),bark)
            for dx,dy,h,f in [(0,0,2.01,.87),(-.38,.37,1.55,.75),(.45,.12,1.76,.58),(.05,-.51,1.4,.71)]:
                xx,yy=x+r*dx,y+r*dy
                hh=r*h
                pts=[(xx,yy,hh-f*r)]
                for k in range(6):
                    a=k*math.pi/3
                    pts.append((xx+math.cos(a)*r*f,yy+math.sin(a)*r*f,hh+r*rf(-.3,.3)))
                pts.append((xx+.18*r,yy+.1*r,hh+f*r))
                batch.mesh(pts,[(i+1,1+(i+1)%6,7) for i in range(6)]+
                           [(1+(i+1)%6,i+1,0) for i in range(6)],pick(leaf),smooth=True)
            return
        # Two irregular rings and an off-centre crown apex.
        tw=rf(.65,1.1)
        pts=[(x,y,.1)]
        for radius,z in [(r*.81,r*.8),(r,1.6*r)]:
            for k in range(5):
                a=k*2*math.pi/5+tw
                pts.append((x+math.cos(a)*radius,y+math.sin(a)*radius*tw,z*rf(.82,1.2)))
        pts.append((x+.24*r,y-.1*r,2.53*r))
        faces=[]
        for k in range(5):
            i=k+1
            j=(k+1)%5+1
            faces.extend([(0,j,i),(i,j,j+5,i+5),(i+5,j+5,11)])
        batch.mesh(pts,faces,pick(leaf),smooth=True)
    if big:
        # Indicative foreground only. These parking courts are deliberately off
        # the drive route and further south than the first occupied cube tower.
        cars=palette("Parked","383f48 d8dbd8 d8d9d4 92999c 555960 5c6b77 924435 2b343f",rough=.28,metal=.42)
        rubber=palette("Tyre","252628",rough=.87)[0]
        lane=palette("Line","deddd3",rough=.74)[0]
        ir.stats.update(parked_low_detail=0,skyline_boxes=350)
        def plaza(x,y,w,h,material,z=.18):
            batch.box((x,y,z-.12),(w,h,.24),material)
        def row(x,y,n):
            for i in range(n+1):
                px=x+i*2.68
                plaza(px,y,.1,5.25,lane,.203)
                if i==n or rng.random()<.20:continue
                paint=pick(cars)
                ir.stats["parked_low_detail"]+=1
                cx,cy=px+1.34+rf(-.1,.1),y+rf(-.16,.16)
                batch.box((cx,cy,.77),(1.84,4.53,.81),paint)
                batch.box((cx,cy+.11,1.31),(1.68,3.,.53),shade[1])
                batch.box((cx,cy+.11,1.59),(1.62,2.01,.08),paint)
                for a in (-.85,.85):
                    for b in (-1.38,1.38):
                        batch.box((cx+a,cy+b,.47),(.25,.58,.58),rubber)
        plaza(-14194,-9562,84,57,stone[1])
        plaza(-14198,-9558,72,41,road[0],.19)
        for ky in [-9574,-9563,-9556,-9543]:
            row(-14227.5,ky,21)
        plaza(-14191,-9588,84,4,road[1],.21)
        plaza(-14194,-9583,78,4,green[1],.24)
        for x in [-14232.,-14224.,-14215.,-14206.,-14192.,-14180.,-14168.,-14159.]:
            tree(x,-9583,rf(2.8,4.1))
            tree(x,-9532,rf(2.4,3.6))
        for y in np.arange(-9576,-9533,6.2):
            tree(-14160,y,rf(1.9,3.4))
            tree(-14234,y,rf(2.3,3.5))
        plaza(-14047,-9573,83,33,green[2],.23)
        plaza(-14047,-9573,82,4,stone[0],.30)
        for x in np.arange(-14080,-14008,7.2):
            tree(x,-9562,rf(2.9,4.5))
            tree(x,-9583,rf(3.,4.6))
        # Landscaped service yards behind the street frontage.
        for x in (-14243.,-14267.):
            for y in np.arange(-9522,-9367,6.8):
                if len(occupied.query(s.Point(x,y).buffer(3.),predicate="intersects")):continue
                tree(x+rf(-1,1),y,rf(2.3,5.))
        plaza(-14254,-9445,8.1,157,road[1],.182)
        for x,y,w,h,z in [
                (-14058,-9528,38,25,44.55),(-14057,-9470,38,34,43.05),
                (-14051,-9412,52,26,24.8),(-14046,-9370,52,17,41.8),
                (-14041,-9301,52,40,49.3),(-14030,-9229,36,39,57.8),
                (-14193,-9508,35,22,46.1),(-14191,-9446,35,25,42.1),
                (-14193,-9386,38,27,26.6),(-14184,-9160,43,30,60.6)]:
            # Parapet edging, lift overruns, ducting and condenser banks.
            plaza(x,y,w,h,pick(roof),z+.14)
            for side in (-1,1):
                batch.box((x+side*w*.5,y,z+.35),(.22,h,.68),stone[0])
                batch.box((x,y+side*h*.5,z+.35),(w,.22,.68),stone[0])
            batch.box((x+w*.24,y+.13*h,z+1.9),(w*.29,h*.38,3.85),pick(walls[:4]))
            batch.box((x+w*.24,y+.13*h,z+3.93),(w*.29+.6,h*.38+.6,.32),stone[2])
            batch.box((x,y-.22*h,z+.52),(w*.82,1.14,.83),stone[1])
            for xx in np.arange(x-w*.39,x-.02*w,3.6):
                for yy in (y,y+3.35):
                    batch.box((xx,yy,z+.78),(2.85,2.39,1.27),stone[0])
                    batch.box((xx,yy,z+1.47),(1.78,1.78,.095),stone[3])
                    for k in range(5):
                        batch.box((xx,yy+k*.31-.62,z+1.57),(1.82,.064,.096),stone[1])
        # Keep the skyline above the plane at the far end of the aerial cone.
        for _ in range(350):
            a=rf(-1.28,.39)
            r=rf(4140,5700)
            x,y=eye.x+math.sin(a)*r,eye.y+math.cos(a)*r
            h=rf(60.,219.)*(.85+.27*math.cos(20*a))
            batch.box((x,y,h/2-.5),(rf(45,103),rf(42,88),h),pick(walls+shade))
    near_roads=sorted(roads,key=lambda item:item[0].distance(eye))
    for g,w in near_roads:
        if count()>=cap or g.distance(eye)>1320:break
        for segment in s.get_parts(g.intersection(field)):
            if not isinstance(segment,s.LineString): continue
            for d in np.arange(4,segment.length-1,rf(9,13)):
                coord=np.array(segment.interpolate(d).coords[0])
                tangent=np.array(segment.interpolate(d+1).coords[0])-coord
                for side in [-1,1]:
                    cx,cy=coord+side*np.array([-tangent[1],tangent[0]])*(w*.5+rf(5.,7.))
                    pt=s.Point(cx,cy)
                    if not field.contains(pt) or rng.random()<.17 or len(occupied.query(pt,predicate="intersects")):continue
                    tree(cx,cy,rf(2.1,4.35))
                if count()>=cap:break
    ir.stats.update(buildings=fitted,source_footprints=sum(int(x[-1]) for x in lots[:fitted]),
                    road_ways=len(roads),triangles=count())
    path=OUT/"surround"/job
    ir.write_section(path)
    print(job,ir.stats,flush=True)


if __name__=="__main__":
    cameras=read(OUT/"cameras.json")
    for job in sys.argv[1:] or dict.fromkeys(v["job"] for v in cameras):
        build(job,[v for v in cameras if v["job"]==job])
