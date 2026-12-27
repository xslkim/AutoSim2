"""Preview-only northern continuation, within 80 m of the parcel."""
from math import pi
from random import Random
from beijing_assets import foliage, traffic
from beijing_assets.road import worn_tracks
from blocks import _palette, _pangu_flying_eave_tower, _diamond_trellis_bay, _quad_face


def build_context(ir,root):
    p=_palette(ir)
    rng=Random(4357)
    m=traffic.palette(ir,"OLY_T_")
    asphalt=ir.mat("OLY_C_Asphalt","#43474d",kind="asphalt",rough=.81)
    bark=ir.mat("OLY_C_Bark","#4b4134",rough=.87)
    root.box((3.5,158.95,-.08),(42.,81.9,.16),asphalt)
    root.box((-76.,158.95,.05),(117.,81.9,.2),p["west_plaza"])
    root.box((202.25,158.95,.05),(355.5,81.9,.2),p["east_park"])
    root.box((422.1,-4.,.05),(155.8,244.,.2),p["east_park"])
    root.box((342.1,-42.,.05),(4.2,168.,.2),p["east_park"])
    # Retain the north-east corner of the Water Cube apron. Infill the
    # missing far edges slightly lower than the original paving.
    root.box((440.,158.95,.05),(120.,81.9,.2),p["east_park"])
    root.box((338.,-22.,-.04),(324.,303.,.22),p["east_park"])
    root.box((338.,-219.,-.045),(324.,91.,.23),p["east_park"])
    # Higher southern glass shoulder seen only on the reverse view.
    root.box((-77.,-241.,.05),(115.,166.,.20),p["west_plaza"])
    root.box((3.5,-241.,-.06),(42.,170.,.12),asphalt)
    root.box((-57.,-193.,11.1),(59.,61.,22.),p["pangu_shadow"])
    for i in range(29):
        z=22.1+i*3.88
        top=i>22
        dx=(i-22)*.84 if top else 0.
        root.box((-59.+dx,-193.,z+1.92),(45.,45.,3.86),
                 p["pangu_sky"][2 if top else i%2])
        root.box((-59.+dx,-193.,z+.10),(45.2,45.2,.24),p["silver_mullion"])
        for j in range(16):
            root.box((-36.43+dx,-214.+j*2.8,z+1.93),(.16,.093,3.87),p["silver_mullion"])
    root.box((-56.,-193.,135.),(53.,50.,1.3),p["pangu_trim"])
    _east_return(root,p,rng,m,bark)
    root.box((7.,158.95,.085),(5.6,81.9,.17),p["plaza_dark"])
    for x in (5.45,8.55):
        root.box((x,158.95,.46),(1.65,81.9,.6),p["park_lawn"])
    leaves=(p["park_lawn"],ir.mat("OLY_C_Shoots","#675a3e",kind="leaf",rough=.91),
            ir.mat("OLY_C_Holly","#393d2e",kind="leaf",rough=.86))
    foliage.hedge_fringe(root.child((5.45,141.,.16),-pi/2),rng,bark,leaves,22.5,1.65,.61)
    for k in range(40):
        for x in (4.28,9.72):
            root.box((x,119.+2.04*k,.089),(.26,2.02,.178),p["wc_plinth"])
    for j in range(31):
        root.box((7.,119.+2.6*j,.68),(.075,.075,1.04),p["attic_dark"])
    root.box((7.,158.95,1.12),(.065,81.9,.05),p["attic_dark"])
    worn_tracks(root.child((0.,0.,0.),pi/2),118.,199.,(9.4,6.,2.,-1.8),
                ir.mat("OLY_C_Rubber","#3e4146",kind="asphalt",rough=.63),seed=810)
    for y in (148.,160.,173.,191.):
        foliage.winter_street_tree(root.child((7.,y,.17)),rng,bark,bark,rng.uniform(.66,.84))
    for x in (-7.85,-4.05,-.25,11.75,15.35,19.05):
        for y in range(118,198,10):
            root.box((x,y+2.,.003),(.15,4.,.004),p["pangu_shadow"])
    for x in (-11.35,3.88,10.12,22.75,24.18):
        root.box((x,158.95,.003),(.15,81.9,.004),p["pangu_shadow"])
    for x in (-18.6,26.,32.):
        for y in range(125,194,10):
            if x>30. and y>=175.:
                continue
            foliage.winter_street_tree(root.child((x,y,.15)),rng,bark,bark,rng.uniform(.88,1.16),
                                         fine_branches=(y<145 and x<30))
    # Inferred podium with a double-height break and distant monolithic skyline.
    root.box((-46.,155.,8.3),(35.,72.,16.3),p["attic_dark"])
    _pangu_flying_eave_tower(root,p,-74.,-31.,128.,179.,16.45,13,3.3,seed=4850)
    bay=root.child((-26.5,0.,0.),pi/2)
    for k in range(10):
        y=119.+k*6.8
        root.box((-25.4,y,8.3),(1.8,1.65,16.3),p["pangu_granite"])
        if k not in (1,2):
            _quad_face(bay,y+3.4,0.,.2,5.15,16.2,p["pangu_violet"])
            _diamond_trellis_bay(root,-26.38,y+.825,y+5.975,.2,16.4,5,11,p["lattice_white"])
    # The four stone fins are estimated at preview depth. Use the angular
    # height, rhythm of recesses and return faces visible from the avenue.
    for k,height in enumerate((17.9,18.3,18.65,19.2)):
        x=31.3+k*7.2
        root.box((x,188.,height/2+.15),(5.65,21.,height),p["travertine"])
        west=root.child((x-2.825,188.,.15),-pi/2)
        for j in range(5):
            z=1.6+j*3.21
            _quad_face(west,0.,-.051,z,17.5,1.92,p["slot_glass"])
            root.box((x,177.465,z+.22),(5.64,.08,.055),p["travertine_dark"])
        for t in range(12):
            west.box((t*1.57-8.64,-.16,height/2),(.69,.37,height),p["travertine"])
        if k:
            root.box((x-3.6,187.,8.),(1.62,15.,15.7),p["stadium_glass"])
    for y in (134.,161.,188.):
        for x,side in ((-17.94,1.),(24.92,-1.)):
            root.cylinder((x,y,.15),(x,y,10.5),.14,p["silver_mullion"],9,r2=.081)
            root.beam((x,y,10.45),(x+1.83*side,y,11.24),.11,.10,p["silver_mullion"])
            root.box((x+2.*side,y,11.25),(.79,.28,.12),p["slot_glass"])
    for x,y,c in ((-6.2,132.4,"pearl"),(-2.,153.,"slate"),(1.6,176.,"blue"),(13.5,146.,"bone"),
                  (-6.,176.,"slate"),(-2.2,186.,"ink"),(1.7,193.,"pearl"),(17.1,177.,"blue"),
                  (13.7,168.,"charcoal_car"),(21.,190.,"bone"),(13.4,195.,"maroon")):
        traffic.car(root.child((x,y,0.),-pi/2 if x<4 else pi/2),m,m[c],tall=c=="pearl")
    traffic.bus(root.child((-9.56,191.,0.),-pi/2),m,m["slate"],m["pearl"],m["bone"])
    for x in (-12.,7.,25.):
        root.cylinder((x,183.,0.),(x,183.,6.8),.15,p["silver_mullion"],9)
    for h in (5.9,6.7):
        root.box((6.5,183.,h),(37.,.15,.15),p["silver_mullion"])
    for j in range(37):
        root.beam((j-12.,183.,5.9+.8*(j%2)),(j-11.,183.,6.7-.8*(j%2)),.046,.054,p["silver_mullion"])
    for x in (-6.,1.,12.5,18.):
        root.box((x,182.8,6.3),(4.64,.15,1.84),p["silver_mullion"] if x<7 else p["sign_navy"])
        for z in (5.57,7.03):
            root.box((x,182.69,z),(4.37,.1,.047),p["pangu_trim"])
        if x<7:
            for offset in (-1.88,-.54,.54,1.88):
                root.box((x+offset,182.68,6.3),(.065,.13,1.78),p["travertine_dark"])


def _east_return(root,p,rng,m,bark):
    # These views look away from the venue. Return cheeks and balcony
    # reveals belong to the existing boxes, not a second Water Cube.
    for x0,x1,y0,y1,h in ((329.,341.5,46.,62.,22.),(331.,343.,66.,84.,26.)):
        width,depth=x1-x0,y1-y0
        faces=((x0,(y0+y1)/2,-pi/2,depth),((x0+x1)/2,y1,pi,width),
               ((x0+x1)/2,y0,0.,width))
        for x,y,yaw,w in faces:
            side=root.child((x,y,.15),yaw)
            n=int(h//3.2)
            _quad_face(side,0.,-.042,.12,w-1.22,3.11,p["stadium_glass"])
            for j in range(1,n):
                z=3.36+(j-1)*(h-3.36)/(n-1)
                for k in range(4):
                    xc=(k-1.5)*(w-1.38)/4.
                    _quad_face(side,xc,-.041,z+.75,(w-1.38)/4.-.33,1.86,p["pangu_sky"][(j+k)%4])
                    side.box((xc,-.095,z+1.63),(.075,.17,1.84),p["silver_mullion"])
                side.box((0.,-.137,z+.44),(w-.12,.29,.18),p["pangu_shadow"])
            for k in range(5):
                side.box(((k-2.)*(w-1.38)/4.,-.19,1.72),(.3,.42,3.45),p["travertine"])
        root.box(((x0+x1)*.5,(y0+y1)*.5,h+.99),(5.,8.,1.12),p["dist_grey"])
    for x,y,n in ((398.,61.,7),(432.,26.,9),(468.,-31.,8),(420.,127.,10),
                  (359.,168.,7),(483.,103.,9),(484.,173.,14),(391.,-55.,11),
                  (435.,-94.,8),(377.,-102.,6),(352.,-150.,9),(312.,-149.,7)):
        z0=.07 if y<-126 else .15
        root.box((x,y,n*1.62+z0),(22.,29.,n*3.24),p["dist_beige"])
        root.box((x,y,n*3.24+z0+.17),(22.46,29.46,.34),p["wc_plinth"])
        for i in range(n):
            root.box((x-11.04,y,2.17+3.24*i),(.1,27.,1.5),p["slot_glass"])
            root.box((x,y+14.54,2.17+3.24*i),(19.8,.1,1.5),p["stadium_glass"])
    for i in range(12):
        x,y=309.+rng.uniform(-1.,1.),13.+8.4*i
        foliage.winter_street_tree(root.child((x,y,.15)),rng,bark,bark,rng.uniform(.84,1.18))
    for y in (22.,55.,83.):
        root.box((308.9,y,.5),(2.3,21.,.7),p["park_lawn"])
        root.box((307.63,y,.285),(.26,21.2,.27),p["plaza_dark"])
    for i,(x,y) in enumerate(((289.,73.),(290.,74.),(304.,68.),(315.,60.),(295.,88.))):
        traffic.pedestrian(root.child((x,y,.15),.92 if i%2 else 2.87),m,
                           m[("maroon","ink","blue")[i%3]],m["ink"],index=i,winter=False)
