"""R07 approach furniture. RJ metres, +s towards Hongda, +r station side."""
from math import pi, sin, cos
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point, _add_lane_arrow
from .street_life import _add_tube_3d


def add_approach(mb):
    """S01/03–06 cues. Keep the s=86 F post, its two rails and backing plate."""
    white, silver = "guardrail_white", "metal_silver_clad"
    black, blue = "metal_dark", "sign_blue"
    road, amber = "road_marking_white", "road_marking_yellow"

    def xy(s,r):
        return _line_point(RJ_ORIGIN,RJ_BRG,s,r)

    def box(s,r,z,l,w,h,m,angle=0):
        mb.add_box(*xy(s,r),z,l,w,h,m,bearing_deg=RJ_BRG+angle,bottom=True)

    def cyl(s,r,z,b,t,h,m,n=12):
        mb.add_cylinder(*xy(s,r),z,b,t,h,m,segments=n)

    def pipe(a,b,rad,m):
        _add_tube_3d(mb,(*xy(*a[:2]),a[2]),(*xy(*b[:2]),b[2]),rad,m,sides=8)

    # Bolt a replaceable blue face to the existing R05 mounting panel. All
    # arrows face motorists approaching from the southwest, as in S05.
    box(85.732,4.65,5.402,.055,4.844,2.096,blue)
    for z in (5.45,7.417):
        box(85.696,4.65,z,.018,4.747,.033,white)
    for r in (2.29,7.01):
        box(85.696,r,5.483,.018,.034,1.934,white)
    for r in (3.863,5.437):
        for j in range(5):
            box(85.695,r,5.64+.351*j,.023,.057,.192,white)
    for i,r in enumerate((3.08,4.65,6.22)):
        stem=r if i else r+.15
        box(85.693,stem,5.889,.023,.137, .869 if i else .739,white)
        if i:
            for d in (-1,1):
                pipe((85.677,r,6.962),(85.677,r+d*.232,6.637),.071,white)
            box(85.693,r,6.745,.023,.137,.17,white)
        else:
            pipe((85.677,stem,6.57),(85.677,stem-.136,6.759),.074,white)
            pipe((85.677,stem-.136,6.759),(85.677,r-.356,6.759),.074,white)
            for d in (-1,1):
                pipe((85.677,r-.376,6.759),(85.677,r-.176,6.759+d*.178),.066,white)

    # S04 slim tapered pole with plated base, junction box and a hanging
    # gimbal. The longer S01 arm carries two sets of hooded cameras.
    for s,r,long_arm in ((78.8,14.88,False),(118.1,14.425,True)):
        cyl(s,r,.16,.193,.18,.052,silver)
        cyl(s,r,.212,.148,.107,.444,white)
        cyl(s,r,.65,.108,.078,5.872,white)
        for i in range(6):
            a=i*pi/3
            cyl(s+.158*cos(a),r+.158*sin(a),.21,.016,.016,.028,black,6)
        for z in (.576,2.335,2.77,6.054,6.355):
            cyl(s,r,z,.121,.121,.041,silver)
        box(s,r-.153,2.299,.269,.206,.535,silver)
        box(s-.143,r-.155,2.318,.025,.19,.5,white)
        box(s-.159,r-.15,2.465,.01,.131,.263,blue)
        box(s,r,6.10,.258,.254,.256,silver)
        reach=6.67 if long_arm else 3.68
        end=r-reach
        pipe((s,r,6.22),(s,end+.34,6.48),.076,white)
        pipe((s,r,5.98),(s,r-.91,6.248),.046,silver)
        if long_arm:
            for u in (r-3.36,r-6.13):
                z=6.22+.26*(r-u)/(reach-.34)
                box(s,u,z-.063,.226,.68,.212,silver)
                for d in (-1,1):
                    v=u+d*.216
                    box(s-.036,v,z+.143,.48,.186,.164,white)
                    box(s-.063,v,z+.292,.558,.21,.033,silver)
                    pipe((s-.261,v,z+.216),(s-.317,v,z+.189),.067,black)
                    pipe((s-.315,v,z+.189),(s-.326,v,z+.184),.049,"window_dark_glass")
        else:
            for j in range(6):
                def elbow(i):
                    a=i*pi/12
                    return s,end+.34-.34*sin(a),6.14+.34*cos(a)
                pipe(elbow(j),elbow(j+1),.068,white)
            cyl(s,end,5.995,.062,.059,.16,white)
            cyl(s,end,5.913,.156,.066,.134,white)
            cyl(s,end,5.786,.144,.156,.133,white)
            mb._add_ellipsoid(*xy(s,end),5.784,.126,.126,.143,"window_dark_glass",6,12)

    # Advance lane arrows ahead of the footbridge. The existing arrow groups
    # for the main intersection start at s=127. Keep actual lanes clear.
    for r,kind in ((3.28,"left"),(6.13,"straight"),(8.98,"straight_right")):
        _add_lane_arrow(mb,*xy(70.5,r),RJ_BRG,kind,z_top=.027)
    # Painted tapered refuge and reflective bollards in the station-side
    # curb margin, outside the rightmost motor lane and the cycle separator.
    for s,d in ((75.9,-1),(82.35,1)):
        for i in range(4):
            box(s+d*(i*.487+.27),13.702,.021,.132,.49-i*.089,.005,road,d*29)
        box(s,13.744,.023,.476,.424,.061,"curb_granite")
        cyl(s,13.744,.081,.142,.115,.087,black)
        cyl(s,13.744,.162,.083,.054,.691,amber)
        for z in (.337,.558,.757):
            cyl(s,13.744,z,.081,.079,.062,white)
    # Side-street entrance. Leave an opening and avoid the stair landing
    # at the west end of the footbridge and existing s=76/84 bollards.
    for s in (67.1,68.8,70.5,79.8,81.5):
        cyl(s,15.12,.158,.232,.204,.093,"curb_granite")
        mb._add_ellipsoid(*xy(s,15.12),.48,.270,.270,.270,"concrete_medium",9,14)
    for s in (71.93,77.15):
        cyl(s,15.07,.16,.149,.134,.101,black)
        cyl(s,15.07,.259,.087,.086,.707,silver)
        for z in (.681,.815):
            cyl(s,15.07,z,.09,.09,.067,"lantern_red")
        cyl(s,15.07,.966,.089,.062,.042,black)
