"""Estimated approach extensions for preview only. No surveyed A01 link."""
from math import pi
from random import Random
from blocks import _palette, _tech_office_block
from beijing_assets import foliage, traffic
from road import _golden_bicycle_fence


def build_context(ir, root):
    p = _palette(ir)
    r = Random(871)
    asphalt = p["service_road"]
    paint = p["res_trim"]
    # The cut continues east from x=280 at -4.4 m. Rise before the skyline.
    for a,b,z0,z1 in ((280.,375.,-4.4,0.),(375.,635.,0.,0.)):
        root.quad((a,10.5,z0),(b,10.5,z1),(b,43.5,z1),(a,43.5,z0),asphalt)
        for y in (10.5,43.5):
            root.quad((a,y,z0-.09),(b,y,z1-.09),(b,y,.13),(a,y,.13),p["concrete"])
    root.box((457.5,-2.,-.11),(355.,25.,.22),asphalt)
    root.box((459.7,-76.,.03),(350.6,123.,.24),p["plaza"])
    root.box((459.7,82.,.03),(350.6,77.,.24),p["plaza"])
    for y in (-2.35,1.55,14.1,17.7,21.3,32.3,35.9,39.5):
        for x in range(382 if y>10 else 285,630,9):
            root.box((x,y,.003),(3.6,.14,.004),paint)
    root.box((282.2,82.25,.03),(4.4,77.5,.24),p["plaza"])
    root.box((282.,-22.25,.03),(4.,15.5,.24),p["plaza"])
    # Modest west and south extensions respect the 80 m preview allowance.
    root.box((-137.25,14.5,-.12),(77.5,58.,.24),asphalt)
    root.box((-137.5,-76.,.02),(77.,123.,.26),p["plaza"])
    root.box((-137.5,83.,.02),(77.,79.,.26),p["plaza"])
    root.box((90.,-178.,-.13),(530.,80.,.26),asphalt)
    for a,b in ((-175.,-46.),(-24.,208.),(238.,355.)):
        root.box(((a+b)/2,-178.,.055),(b-a,80.,.19),p["plaza"])
    for x in (-35.,223.):
        for i in range(8):
            root.box((x,-143.-9*i,.003),(.15,4.,.004),p["warn_yellow"])
    for i,(x,y,floors) in enumerate(((-145.,-63.,10),(-138.,56.,7),(-102.,-199.,14),
                 (-19.,-195.,13),(79.,-188.,9),(163.,-205.,11),(263.,-197.,14),
                 (314.,-68.,14),(340.,58.,8),(390.,-49.,10),(436.,57.,11),
                 (483.,-53.,15),(557.,52.,18))):
        _tech_office_block(root,p,x,x+33.,y,y+28.,floors,3.45,"grey_stone",
                           "ideal" if i%2 else "sky",ribbon=True,seed=601+i)
    for x in range(293,452,16):
        for y in (-17.,48.):
            foliage.winter_street_tree(root.child((x,y,.15)),r,p["bark"],p["bark"],r.uniform(.9,1.32))
    m=traffic.palette(ir,"ZGCN_T_")
    for x,y in ((-35.,-159.),(223.,-178.),(315.,-.42),(396.,3.6)):
        traffic.car(root.child((x+3. if x<270 else x,y,0.),pi/2 if x<270 else 0.),m,m["slate"])

    # West return of the service road. Model the visible stair and street edge
    # only, with no assumed metro station, destination or cross-tile tie.
    _tech_office_block(root,p,-175.,-149.,-55.,-22.,8,3.5,"warm_stone","ideal",
                       ribbon=True,seed=741)
    _tech_office_block(root,p,-126.,-104.,-34.,-25.,4,3.4,"grey_stone","sky",
                       ribbon=False,seed=749)
    bronze=ir.mat("ZGCN_C_Rail","#aa8c58",kind="metal",rough=.46,metal=.44)
    _golden_bicycle_fence(root,-175.,-99.,-6.8,.003,bronze,p["dark_frame"])
    for y in (-14.18,-7.32):
        root.box((-137.,y,.002),(77.,.15,.003),paint)
    for y in (-2.35,1.55):
        for x in range(-172,-100,9):
            root.box((x,y,.002),(3.55,.14,.003),paint)
    for i in range(38):
        root.box((-100.-i*2,-14.55,.087),(1.98,.22,.174),p["curb_stone"])
    for x in (-104.,-114.,-124.,-133.,-145.,-154.,-167.):
        foliage.winter_street_tree(root.child((x,-16.7,.15)),r,p["bark"],p["bark"],
                                     r.uniform(1.15,1.48),fine_branches=x>-135.)
    root.box((-151.,-19.7,.63),(43.,1.95,.96),p["hedge"])
    for j in range(12):
        x=-108.-j*.34
        root.box((x,-21.3,.23+.08*j),(.34,4.,.16*(1+j)),p["grey_stone"])
        root.box((x+.13,-21.3,.318+.16*j),(.08,4.,.019),p["annex_white"])
        for y in (-23.19,-19.41):
            if j%3==0:
                root.box((x,y,.82+.16*j),(.064,.064,1.07),p["steel_ring"])
    for y in (-23.19,-19.41):
        root.beam((-108.,y,1.35),(-112.,y,3.23),.067,.067,p["steel_ring"])
    root.box((-115.,-21.3,1.11),(6.18,4.,1.92),p["grey_stone"])
    root.box((-116.,-21.3,3.51),(4.1,4.,2.88),p["podium_navy"])
    root.box((-115.1,-21.3,5.05),(6.34,4.6,.22),p["silver_fin"])
    for x in (-118.,-112.2):
        for y in (-19.44,-23.16):
            root.box((x,y,3.55),(.17,.16,3.),p["steel_ring"])
    for x in (-103.,-131.,-159.):
        root.cylinder((x,-15.4,.15),(x,-15.4,11.),.15,p["cab_grey"],9,r2=.075)
        root.beam((x,-15.4,10.4),(x,-12.3,11.7),.11,.11,p["silver_fin"])
        root.box((x,-12.,11.72),(.32,1.,.14),p["cab_grey"])
    for x,y,c in ((-109.,-4.3,"pearl"),(-137.,-.4,"ink"),(-155.,-4.3,"slate")):
        traffic.car(root.child((x,y,.002)),m,m[c],tall=c=="slate")
    traffic.cycle(root.child((-119.,-9.2,.003)),m,m["ink"],rider=m["slate"])
    for j in range(3):
        traffic.pedestrian(root.child((-102.-1.1*j,-18.5-.27*j,.15),2.4),m,
                           m[("ink","slate","blue")[j]],m["ink"],index=5+j,winter=True)
