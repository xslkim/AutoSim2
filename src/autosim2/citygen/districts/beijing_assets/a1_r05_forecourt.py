"""R05: the cycle compound, utilities, and plaza edge seen from Rongjing East St.

s increases NE along Rongjing, r increases into the station block. All distances
are estimates in metres. Keep the tactile strip at s=134.5 and the walking path
through the station-side of the forecourt open. No photographic textures.
"""
from __future__ import annotations

from math import cos, pi, sin
from random import Random

from autosim2.citygen.coords import bearing_right_en, bearing_unit_en
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point
from .street_life import _add_tube_3d


def xy(s, r):
    return _line_point(RJ_ORIGIN, RJ_BRG, s, r)


def box(mb, s, r, z, length, width, height, mat, **kw):
    mb.add_box(*xy(s, r), z, length, width, height, mat, bearing_deg=RJ_BRG, **kw)


def _pipe(mb, path, radius, material, sides=6):
    for a, b in zip(path, path[1:]):
        _add_tube_3d(mb, a, b, radius, material, sides=sides)


def _fence(mb, start, end, r):
    """Tall rounded U-pickets and rectangular post shoes, separate from the road median."""
    white = "guardrail_white"
    n = max(1, round((end-start)/2.52))
    step = (end-start)/n
    for z in (0.35, 0.95):
        box(mb, (start+end)*.5, r, z, end-start, .037, .03, white)
    for i in range(n+1):
        s = start + i*step
        box(mb, s, r, .16, .20, .27, .066, "concrete_medium")
        box(mb, s, r, .225, .071, .071, 1.01, white)
        box(mb, s, r, 1.235, .087, .087, .031, white)
        box(mb, s, r-.038, .996, .063, .012, .135, "road_marking_yellow")
        if i == n:
            break
        pitch = step/8
        for k in range(8):
            mid = s + pitch*(k+.5)
            radius = pitch*.398
            path = [(*xy(mid-radius,r), .346)]
            for j in range(7):
                a = pi*j/6
                path.append((*xy(mid-radius*cos(a),r), 1.104+radius*sin(a)))
            path.append((*xy(mid+radius,r), .346))
            _pipe(mb, path, .0145, white, 5)


def _two_wheeler(mb, s, r, bearing, seed, scooter):
    """Open wheels, step-through frames and commuter mopeds for medium views."""
    rng = Random(seed)
    e, n = xy(s, r)
    f = bearing_unit_en(bearing)
    q = bearing_right_en(bearing)
    def pt(x,y,z):
        return e+x*f[0]+y*q[0], n+x*f[1]+y*q[1], .164+z
    def body(x,y,z,l,w,h,m):
        mb.add_box(*pt(x,y,z),l,w,h,m,bearing_deg=bearing, bottom=True)
    def tube(points,rad,m):
        _pipe(mb, [pt(*p) for p in points],rad,m,5)
    def shell(profile, mat, sides=10, exponent=.77):
        # Variable-section mouldings. A clockwise ring in local XY faces up in ENU.
        def shape(x):
            return (abs(x)**exponent) * (1 if x>=0 else -1)
        loft = [[pt(x+rx*shape(cos(j*2*pi/sides)), y-ry*shape(sin(j*2*pi/sides)), z)
                 for j in range(sides)] for z,x,y,rx,ry in profile]
        mb.add_loft(loft,mat,cap_start=True,cap_end=True)
    black = "metal_dark"
    rubber = "r05_rubber"
    steel = "metal_silver_clad"
    paint = rng.choice(("car_paint_black","car_paint_white","car_paint_silver",
                        "r05_moped_wine","r05_dock","foyer_booth_burgundy",black) if scooter else
                       ("bike_cyan","bike_yellow","bike_yellow",steel,"bike_cyan",black))
    wheel = .225 if scooter else .302
    thick = .046 if scooter else .021
    for x in (-.535,.535):
        # The tyre section runs along the local right axis in a left-handed frame.
        ring = []
        for j in range(18):
            a = 2*pi*j/18
            ring.append([pt(x+(wheel-dr)*cos(a),y,wheel+(wheel-dr)*sin(a))
                         for dr,y in ((0,-thick*.62),(0,thick*.62),(thick*1.48,thick*.62),(thick*1.48,-thick*.62))])
        mb.add_loft(ring,rubber,closed_u=True,closed_v=True,flip=True)
        for j in range(4):
            a = j*pi/4
            vx,vz = wheel*cos(a), wheel*sin(a)
            tube([(x-vx,0,wheel-vz),(x+vx,0,wheel+vz)], .012 if scooter else .0055,steel)
        tube([(x,-.062,wheel),(x,.062,wheel)],.086 if scooter else .033,black)
        body(x,0,0,.225,.125,.003,rubber)
        if scooter:
            for y in (-.064,.064):
                tube([(x,y,wheel),(x-.154,y,.438)],.021,steel)
            guard = []
            for j in range(9):
                a=.22+j*.365
                guard.append([pt(x+(wheel+dr)*cos(a),y,wheel+(wheel+dr)*sin(a))
                              for dr,y in ((.023,-.059),(.023,.059),(.011,.059),(.011,-.059))])
            mb.add_loft(guard,paint,cap_start=True,cap_end=True,flip=True)
    tube([(-.535,0,wheel),(-.11,0,.285),(.27,0,.305),(.35,0,.75)],.035,paint)
    tube([(.535,0,wheel),(.37,0,.64),(.32,0,1.014)],.027,steel)
    bar = .972+rng.uniform(-.048,.057)
    turn = rng.uniform(-.056,.056)
    for sign in (-1,1):
        tube([(.32,0,bar),(.27+sign*turn,.207*sign,bar+.061)],.017,steel)
        tube([(.27+sign*turn,.207*sign,bar+.061),(.25+sign*turn,.318*sign,bar+.066)],.023,rubber)
        tube([(.23+sign*turn,sign*.263,bar+.047),(.30+sign*turn,sign*.181,bar+.021)],.009,steel)
    if scooter:
        body(-.018,0,.218,.616,.31,.067,black)
        body(.014,0,.283,.54,.313,.026,rubber)
        # Contoured step-through cowling, rear enclosure, saddle and headlight.
        shell([(.252,-.26,0,.19,.13),(.443,-.34,0,.318,.187),(.554,-.365,0,.334,.194),
               (.65,-.36,0,.291,.177),(.665,-.366,0,.264,.146)],paint)
        shell([(.63,-.35,0,.276,.148),(.67,-.35,0,.302,.17),(.729,-.362,0,.268,.147),
               (.756,-.401,0,.204,.114)],rubber)
        shell([(.233,.27,0,.091,.15),(.324,.304,0,.112,.173),(.52,.40,0,.094,.209),
               (.673,.41,0,.084,.197),(.781,.354,0,.061,.125),(.825,.342,0,.05,.116)],paint)
        shell([(bar-.102,.322,0,.081,.098),(bar-.024,.344,0,.123,.156),
               (bar+.049,.347,0,.106,.129),(bar+.079,.327,0,.075,.081)],paint)
        shell([(bar-.062,.441,0,.023,.058),(bar-.017,.456,0,.037,.097),
               (bar+.024,.451,0,.021,.071)],"white_plaster",8)
        shell([(.491,-.652,0,.031,.06),(.541,-.673,0,.044,.106),(.572,-.655,0,.025,.098)],"lantern_red",8)
        # Carrier hardware remains attached on machines without a top case.
        for sign in (-1,1):
            tube([(-.545,.112*sign,.47),(-.723,.106*sign,.691),(-.526,.101*sign,.683)],.014,steel)
        body(-.743,0,.68,.228,.247,.032,black)
        if rng.random()<.51:
            shell([(.708,-.752,0,.121,.147),(.776,-.755,0,.165,.191),(.884,-.749,0,.17,.195)],black)
            shell([(.881,-.751,0,.173,.198),(.936,-.748,0,.161,.178),(.961,-.75,0,.091,.113)],paint)
            body(-.921,0,.843,.012,.218,.04,"lantern_red")
        for sign in (-1,1):
            if rng.random() < .15:
                continue
            y = .254*sign
            x = .279+sign*turn
            tube([(x,.183*sign,bar+.051),(x,y,bar+.212)],.009,steel)
            shell([(bar+.179,x,y,.011,.028),(bar+.221,x,y,.024,.065),
                   (bar+.262,x,y,.012,.038)],black,8,1)
            body(x-.024,y,bar+.196,.004,.077,.046,steel)
    else:
        tube([(-.535,0,wheel),(-.235,0,.68),(-.11,0,.285)],.023,paint)
        tube([(-.185,0,.49),(.32,0,.666)],.025,paint)
        tube([(-.235,0,.68),(-.267,0,.873)],.017,steel)
        shell([(.843,-.28,0,.088,.051),(.881,-.28,0,.121,.089),(.91,-.298,0,.092,.071)],rubber,8)
        for z in (.65,.827):
            body(.53,0,z,.24,.31,.018,black)
        for a in (.418,.635):
            for y in (-.142,-.062,.062,.142):
                tube([(a,y,.65),(a,y,.83)],.008,black)
    tube([(-.16,0,.305),(-.206,-.18,.002)],.015,black)


def _parking(mb):
    # Keep two access breaks. The white arch fence is inside the curb at r=14.32.
    for a,b in [(107.2,119.65),(121.85,132.55),(136.35,151.45)]:
        _fence(mb,a,b,14.75)
        for edge in (a,b):
            box(mb,edge,17.92,.164,.064,5.96,.004,"road_marking_white")
        box(mb,(a+b)*.5,20.9,.164,b-a,.061,.004,"road_marking_white")
    rng = Random(510023)
    # Two dense curbside rows, a circulation aisle, then pockets of private mopeds.
    for j, (r, ranges) in enumerate([
        (16.1,[(107.9,119),(122.45,131.9),(137,150.8)]),
        (19.45,[(108.1,119),(122.8,131.9),(137.3,150.65)]),
        (24.0,[(110.2,117),(121.3,131.7),(137.3,143.2)]),
    ]):
        for a,b in ranges:
            for i in range(1+int((b-a)/.81)):
                if rng.random()<.113:
                    continue
                s=a+i*.81 + rng.uniform(-.052,.052)
                commuter = rng.random() < (.125 if j==0 else .586)
                bearing = RJ_BRG + (90 if j!=1 else -90)+rng.uniform(-11,11)
                if rng.random()<.12:
                    bearing += 180
                _two_wheeler(mb,s,r+rng.uniform(-.13,.13),bearing,rng.randrange(10**7),commuter)
    # Alternating blue steel locking stands, with aluminium edging.
    for a,b in ((108.15,118.8),(122.45,131.9),(137,150.8)):
        for i in range(round((b-a)/.81)):
            s = a+i*.81
            box(mb,s,17.29,.16,.20,.28,.073,"metal_dark")
            box(mb,s,17.29,.20,.139,.175,.64,"r05_dock")
            box(mb,s,17.29,.84,.15,.18,.067,"metal_silver_clad")
            box(mb,s,17.197,.664,.098,.012,.106,"guardrail_white")


def _power(mb, r07=False):
    # Service enclosures on the SW flank of the flared support, R04_001 P01/P03b.
    cabinets=[(143.72,29.35,2.62,2.25),(146.0,26.98,1.48,1.02),(148.22,27.12,1.52,1.12)]
    if r07:
        cabinets[1:] = [(145.80,26.98,2.08,1.42),(148.03,27.12,1.18,.93)]
    for s,r,w,h in cabinets:
        box(mb,s,r,.16,w+.24,1.37,.187,"concrete_medium")
        box(mb,s,r,.347,w,1.09,h,"r05_cabinet")
        box(mb,s,r,h+.345,w+.115,1.21,.068,"metal_dark")
        for sign in (-1,1):
            cx = s + sign*w*.245
            box(mb,cx,r-.555,.389,w*.474,.046,h-.10,"metal_silver_clad")
            box(mb,s+sign*.08,r-.59,.425+.5*h,.032,.035,.17,"metal_dark")
            for j in range(6):
                box(mb,cx,r-.58,.47+.04*j,w*.335,.012,.015,"r05_dock")
        if h>2:
            for sign in (-1,1):
                box(mb,s+sign*.64,r,h+.413,.058,.061,.231,"metal_dark")
            for j in range(2):
                box(mb,s-.54+j*1.08,r,h+.636,1.06,.927,.065,"r05_dock")
            for k in range(11):
                box(mb,s-1.06+k*.212,r,h+.701,.014,.929,.008,"metal_silver_clad")
    # Drainage turns under both chamfers and down the end face of the pier.
    for side in (-1,1):
        def tip(x,y,z):
            return (*_line_point((148.2,-46.4),147.8,-96+x,side*y),z)
        for shift in (-1.35,1.35):
            path = [tip(shift,4.55,7.68),tip(shift,4.55,7.09),tip(shift,3.92,6.99),
                    tip(shift,3.12,6.175),tip(shift,2.97,6.10),tip(shift,.42,6.10)]
            _pipe(mb,path,.065,"r05_cabinet",10)
            _pipe(mb,[path[-1],tip(shift,.42,.26)],.075,"r05_cabinet",10)
            for z in (.53,1.94,3.43,4.97,6.01):
                e,n,_=tip(shift,.42,z)
                mb.add_cylinder(e,n,z,.091,.091,.086,"metal_dark",segments=10)
                _pipe(mb, [tip(shift,.42,z+.04),tip(shift*.65,.42,z+.04)],.037,"metal_dark")


def _plaza(mb,offset=0.):
    # Short black hazard-striped posts, never spanning the lead-in from the taxi bay.
    for r in (23,25,27,29,31,33,35,37,39,41,43,45,47,49,51,53,55,57,59,61,63,65,67,69,71):
        if offset and r>45:
            if r>67:
                continue
            from .a1_r10_hongda import street_edge
            e,n=street_edge(r,1.,4.08)
        else:
            e,n = xy(157.96,r)
        mb.add_cylinder(e,n,.16,.098,.098,.046,"metal_dark",segments=10)
        mb.add_cylinder(e,n,.206,.064,.061,.603,"metal_dark",segments=10)
        for z in (.34,.542,.738):
            mb.add_cylinder(e,n,z,.067,.067,.069,"road_marking_yellow",segments=10)
    # P02b: two freestanding local information panels, not photo billboards.
    for s,r in ((151.65,34.1),(154.15,34.1)):
        for i in (-1,1):
            box(mb,s+i*1.092,r,.16,.103,.137,2.41,"metal_dark")
            box(mb,s+i*1.092,r,.162,.215,.246,.112,"concrete_dark")
        box(mb,s,r,.96,2.18,.106,1.47,"metal_dark")
        box(mb,s,r+.062,1.03,1.995,.021,1.318,"white_plaster_aged")
        box(mb,s,r+.079,2.183,1.95,.012,.119,"r05_dock")
        for k in range(5):
            box(mb,s-.86+.42*k,r+.077,1.13,.25,.011,.92,"r05_cabinet")
        box(mb,s,r,2.506,2.39,.49,.095,"portal_metal_dark")


def add_forecourt(mb,r07=False):
    _parking(mb)
    if r07:
        _fence(mb,104.15,107.13,14.75)
    _power(mb,r07)
    _plaza(mb)
