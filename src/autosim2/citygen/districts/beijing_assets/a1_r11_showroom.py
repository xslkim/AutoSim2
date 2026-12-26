"""North Hongda Road low showroom, service forecourt and winter planting.

Coordinates are metres from the Rongjing intersection along Hongda. Negative
t is north. Negative d is the showroom side. The fit-out is a scenic estimate.
No street-view pixels, brand marks or dealer names are used as assets.
"""
from math import cos, sin, tau
from random import Random

from .a1_r10_hongda import ORIGIN
from .roads_streetscape import HD_BRG, _line_point
from .street_life import _add_tube_3d


TRIM = "metal_silver_clad"
STEEL = "foyer_stainless_gate"
SEAM = "igu_spacer_silver"
CLAD = "white_plaster_aged"
WALL = "office_facade_light"
INK = "office_facade_dark"
DARK = "portal_metal_dark"
BLUE = "r05_dock"
GLOW = "r09_mall_line"
GLASS = "arch_glass_clear"
MARK = "road_marking_white"
KERB = "curb_granite"
UV = ((0.,0.),(1.,0.),(1.,1.),(0.,1.))


def _xy(t,d):
    return _line_point(ORIGIN,HD_BRG,t,d)


def _p(t,d,h):
    return (*_xy(t,d),h)


class _Street:
    def __init__(self,mb):
        self.mb = mb

    def box(self,t,d,z,l,w,h,m,bottom=False,uv=2.5):
        self.mb.add_box(*_xy(t,d),z,l,w,h,m,bearing_deg=HD_BRG,bottom=bottom,
                        uv_scale_m=uv)

    def pipe(self,a,b,r,m=TRIM):
        _add_tube_3d(self.mb,_p(*a),_p(*b),r,m,sides=7)

    def window(self,a,b,d,lo,hi):
        self.mb.add_quad(_p(a,d,lo),_p(b,d,lo),_p(b,d,hi),_p(a,d,hi),GLASS,uvs=UV)

    def gallery(self,a,b,d,n,doors=False):
        """Double-height retail window below a strip of clerestory windows."""
        box = self.box
        l = b-a
        c = (a+b)/2
        step = l/n
        # Slabs and roof lip return over the set-back curtain wall.
        box(c,d-4.02,.081,l,9.21,.101,"plaza_granite_light")
        box(c,d-3.82,5.36,l,9.05,.27,TRIM,True)
        box(c,d-3.75,8.765,l,9.21,.238,CLAD,True)
        box(c,d+.153,.182,l,.398,.244,SEAM)
        box(c,d+.091,5.459,l,.456,.928,CLAD)
        box(c,d+.108,8.325,l,.511,.674,CLAD)
        box(c,d+.355,5.37,l,.112,.105,SEAM)
        box(c,d+.342,6.313,l,.071,.055,TRIM)
        box(c,d+.395,8.926,l,.119,.079,STEEL)
        box(c,d-.154,3.874,l,.165,.078,INK)
        for i in range(n+1):
            t = a+i*step
            box(t,d-.10,.341,.074,.236,8.034,INK)
            box(t,d+.027,.332,.039,.048,7.989,TRIM)
            if i%4==0:
                box(t,d-2.158,.182,.398,.467,8.622,WALL)
            if i==0:
                continue
            mid = t-step*.5
            left,right = t-step+.034,t-.034
            entry = doors and abs(mid-c)<step*1.2
            self.window(left,right,d-.06,.424,3.883)
            self.window(left,right,d-.06,3.932,5.369)
            self.window(left,right,d-.06,6.374,8.338)
            box(mid,d-5.817,6.321,step-.022,.13,2.382,
                "r09_mall_opal" if i%5==1 else "r09_mall_liner")
            if i%6 in (0,1):
                box(mid,d-.509,7.046,step-.071,.068,1.573,"r09_mall_shade")
            if i%2:
                box(mid,d-2.183,5.313,step*.78,.161,.053,GLOW,True)
            if entry:
                box(mid,d+.054,2.929,step,.196,.136,TRIM)
                box(mid,d+.043,.44,step-.12,.063,.13,SEAM)
                for j in (-1,1):
                    t0 = mid+j*.104
                    self.pipe((t0,d+.079,1.),(t0,d+.079,2.),.022)
                box(mid,d,1.471,step-.13,.032,.072,MARK)
        for k in (-1,1):
            x = c+k*(l*.5-.136)
            box(x,d-4.13,.174,.274,8.89,8.537,CLAD)
            box(x,d+.358,.178,.291,.153,8.446,TRIM)
        if doors:
            box(c,d+1.146,3.84,6.426,2.59,.231,TRIM,True)
            box(c,d+2.44,3.85,6.367,.046,.092,BLUE)
            box(c,d+2.202,3.799,5.958,.116,.043,GLOW,True)
            for k in (-1,1):
                self.pipe((c+k*2.68,d+.19,5.283),(c+k*2.68,d+2.24,4.06),.034,SEAM)
        # Service desk, recessed decorative wall and linear luminaire.
        box(c,d-7.79,.182,l,.271,5.14,INK)
        box(c,d-7.6,.533,l*.66,.242,3.95,"r09_mall_opal")
        box(c,d-6.83,.182,l*.27,.716,1.035,WALL)
        box(c,d-6.83,1.217,l*.28,.776,.075,TRIM)
        box(c,d-5.877,5.276,l*.75,.211,.09,GLOW,True)

    def station_end(self):
        """The low return facing the crossing, with paired workshop bays."""
        box = self.box
        box(-35.19,-39.89,.08,20.02,30.16,8.987,CLAD)
        box(-35.19,-39.89,9.067,20.31,30.42,.147,TRIM)
        box(-35.19,-39.89,9.216,14.9,19.41,.65,WALL)
        for t in (-41.47,-35.26,-29.05):
            box(t,-24.745,.178,5.67,.155,4.141,INK)
            box(t,-24.652,.271,5.34,.086,3.937,"station_body_grey")
            for j in range(12):
                box(t,-24.594,.412+.308*j,5.273,.041,.026,SEAM)
            box(t,-24.548,2.747,5.24,.059,.494,"curtain_wall_silver")
            for j in range(5):
                box(t-2.28+j*1.14,-24.506,2.74,.068,.054,.508,TRIM)
            box(t,-24.373,4.351,5.801,1.151,.17,TRIM,True)
            box(t,-24.197,4.287,3.406,.119,.069,GLOW,True)
        for i in range(3):
            t = -41.44+i*6.24
            box(t,-24.747,5.862,5.603,.211,1.848,"bj_office_window_glass")
            box(t,-24.611,5.787,5.764,.451,.086,TRIM,True)
            for j in range(6):
                box(t-2.755+j*1.102,-24.611,5.85,.067,.103,1.901,SEAM)
        # A ribbon around the corner keeps the white hall legible from A1.
        for i in range(6):
            d = -27.31-i*5.02
            box(-25.104,d,.182,.188,4.82,.392,SEAM)
            for z,h in ((.582,3.429),(5.835,1.858)):
                box(-25.093,d,z,.213,4.665,h,"bj_office_window_glass")
                for k in range(5):
                    box(-24.977,d-2.31+k*1.155,z,.089,.059,h,TRIM)
            box(-24.926,d,4.051,.714,5.,.143,SEAM,True)
        box(-34.996,-24.753,8.484,20.419,.468,.219,WALL)

    def sign(self,t,d,tall):
        """Free-standing enamel pylon with a simple unlettered circular inset."""
        box = self.box
        height = 6.65 if tall else 5.04
        half = 1.246 if tall else .988
        box(t,d,.171,.831,2*half+.245,.236,KERB)
        box(t,d,.408,.399,2*half,height-.408,TRIM)
        box(t-.214,d,.516,.065,2*half-.082,height-.59,CLAD)
        for z in (.53,height*.454,height-1.91):
            box(t-.252,d,z,.027,half*2-.094,.043,SEAM)
        center = height-.951
        rings = []
        for i in range(25):
            a = i*tau/24
            rings.append([_p(t-.263-x,d+r*cos(a),center+r*sin(a))
                          for r,x in ((.488,0),(.498,.041),(.414,.046),(.412,0))])
        self.mb.add_loft(rings[:-1],BLUE if tall else INK,closed_u=True,flip=True)
        box(t-.296,d,center-.043,.087,.745,.086,SEAM)
        if not tall:
            for k in (-1,1):
                for j in range(3):
                    box(t-.276,d+k*(.645-.038*j),center+.096-.099*j,
                        .055,.578-j*.091,.041,INK)

    def fence(self,a,b,d):
        """Open forecourt fence, with clear sight lines over the low kickboard."""
        box = self.box
        n = round((b-a)/2.64)
        for j in range(n+1):
            t = a+(b-a)*j/n
            box(t,d,.162,.113,.141,1.23,MARK)
            box(t,d,.167,.209,.328,.153,KERB)
            box(t,d,1.392,.149,.162,.038,TRIM)
            if j:
                mid = t-(b-a)*.5/n
                step = (b-a)/n
                for h in (.337,1.229):
                    box(mid,d,h,step,.052,.044,MARK)
                for k in range(1,8):
                    box(t-k*step/8,d,.374,.023,.031,.868,SEAM)

    def forecourt(self):
        box = self.box
        box(-68.1,-23.947,.011,94.2,18.934,.146,"sidewalk_paver",uv=2.1)
        box(-63.52,-23.814,.083,44.646,15.679,.083,"concrete_light",uv=4.6)
        box(-92.72,-21.402,.15,8.83,13.777,.018,"asphalt_road",uv=4.)
        # Shallow dropped driveway crosses the footpath at the north gate.
        box(-92.72,-12.264,.13,8.832,4.562,.056,"asphalt_road",uv=4.)
        self.mb.add_quad(*[_p(t,d,z) for t,d,z in (
            (-97.136,-9.06,.016),(-88.304,-9.06,.016),
            (-88.304,-10.013,.186),(-97.136,-10.013,.186))],"asphalt_road",uv_scale_m=4.)
        for i in range(9):
            box(-96.629+.979*i,-12.161,.186,.402,3.097,.008,MARK)
        for a,b in ((-114.57,-97.3),(-87.87,-24.35)):
            box(.5*(a+b),-15.242,.154,b-a,1.362,.054,"median_grass")
            box(.5*(a+b),-15.977,.135,b-a,.124,.126,KERB)
            self.fence(a,b,-16.112)
        for x in (-87.768,-97.641):
            box(x,-16.647,.155,.51,.56,1.068,WALL)
            box(x,-16.647,1.224,.542,.591,.123,BLUE)
        # The nearest lane of nose-in display vehicles leaves a clear service aisle.
        for t in (-84.,-80.9,-77.8,-74.7,-71.6,-68.5,-65.4,-62.3,-59.2,-56.1,-53.,-49.9):
            box(t-1.55,-19.587,.166,.067,5.51,.007,MARK)
            for k in (-1,1):
                box(t+k*.79,-17.569,.166,.494,.172,.098,"r05_rubber")
                box(t+k*.79,-17.569,.264,.28,.171,.011,"road_marking_yellow")
        for t in (-87.56,-86.78,-86.,-85.22):
            self.mb.add_cylinder(*_xy(t,-14.102),.16,.093,.063,.57,INK,segments=8)
            self.mb.add_cylinder(*_xy(t,-14.102),.73,.065,.063,.088,MARK,segments=8)
        self.sign(-81.982,-15.201,False)
        self.sign(-49.284,-15.204,True)
        # One slender asymmetric lamp, offset from the pale sign.
        self.mb.add_cylinder(*_xy(-72.9,-10.972),.159,.103,.066,8.58,STEEL,segments=10)
        self.pipe((-72.9,-10.972,8.66),(-72.9,-8.72,9.087),.055)
        box(-72.9,-8.54,9.012,.286,.939,.089,STEEL,True)
        box(-72.9,-8.54,8.986,.206,.736,.031,TRIM,True)


def add_showroom(mb):
    """Append to the opaque building builder before extract_windows."""
    hall = _Street(mb)
    box = hall.box
    hall.forecourt()
    box(-79.1,-46.57,.01,66.93,16.66,8.876,WALL)
    box(-79.1,-46.57,8.886,67.05,16.82,.177,TRIM)
    box(-101.1,-46.,9.064,13.21,9.052,.711,CLAD)
    hall.gallery(-112.45,-92.03,-30.91,12)
    hall.gallery(-92.03,-70.21,-30.06,12,doors=True)
    hall.gallery(-70.21,-46.12,-31.91,14,doors=True)
    hall.station_end()
    # A glazed corner entrance and staggered blade reduce the apparent height
    # of the near white volume and set it apart from the workshop beyond.
    box(-93.4,-30.509,.157,1.775,1.076,9.493,CLAD)
    box(-93.4,-29.932,4.886,1.341,.121,.194,BLUE)
    box(-70.21,-30.891,.151,1.041,3.115,9.169,CLAD)
    box(-45.83,-38.143,.157,1.139,14.068,8.868,WALL)


def add_tree_belt(tmb,street_tree):
    """Existing street trees flank the footway. These fill the wider gaps."""
    from .a1_r06_greenery import _spray
    rng = Random(11982)
    box = _Street(tmb).box
    # Beds stay clear of the piers at d=21.95 and the tactile strip at 12.35.
    box(-71.,20.722,.012,99.5,12.475,.131,"median_grass",uv=2.2)
    box(-71.,14.564,.127,99.5,.118,.112,KERB)
    box(-71.,30.631,.008,99.5,7.405,.15,"sidewalk_paver",uv=3.3)
    for i in range(12):
        box(-103.+3.11*i,30.147,.158,.072,5.667,.008,MARK)
    for a,b,d,h in ((-117.,-91.,16.85,.68),(-88.,-61.,17.09,.81),
                    (-58.,-27.,16.87,.7),(-113.,-69.,25.59,.84),(-64.,-25.,25.42,.76)):
        # A dense, clipped core under uneven leaf tips, with deliberately
        # uneven seams and gaps between the hedges, footway and evergreens.
        n = round((b-a)/.57)
        rings = []
        for i in range(n+1):
            t = a+(b-a)*i/n
            w = rng.uniform(.361,.454)
            top = h+rng.uniform(-.045,.052)
            rings.append([_p(t,d+x*w,z) for x,z in (
                (-.72,.156),(-1.,.32),(-.95,top),(-.63,top+.095),
                (.67,top+.088),(1.,top-.012),(.972,.278),(.74,.153))])
            for k in (-1.,1.):
                _spray(tmb,rng,_p(t,d+k*.34,top-.045),rng.uniform(0,tau),
                       rng.uniform(.43,1.31),.565,.602,.93)
        tmb.add_loft(rings,"foliage_dark",cap_start=True,cap_end=True,uv_scale_m=1.4)
    for i,t in enumerate((-101.,-96.4,-83.,-79.4,-76.6,-72.7,-68.6,-62.3,-54.4,
                           -50.3,-45.1,-42.2,-38.4,-29.5)):
        d = rng.uniform(16.075,17.205)
        street_tree(tmb,f"bj:r11:evergreen:{i}",*_xy(t,d),.143,
                    rng.uniform(3.51,5.21),rng.uniform(1.38,2.077),
                    "cypress",False,HD_BRG)
    for t,d,h,r in ((-70.,11.42,9.48,3.11),(-42.,11.42,8.7,3.01),
                    (-64.5,-11.39,6.91,1.99),(-39.,-11.39,7.75,2.53)):
        street_tree(tmb,f"bj:hongda:showroom:{t}",*_xy(t,d),.16,h,r,
                    "scholar",True,HD_BRG)


def add_parked(scene):
    """Reuse R08 vehicle and wheel meshes. None of these actors has a track."""
    from .a1_r08_cars import AXLE,TRACK
    props = scene["props"]
    props[:] = [p for p in props if not p["id"].startswith("R11_Dealer_")]
    actors = {p["id"]:p for p in props}
    # Relative headings. +90 faces the road, 0 points towards the intersection.
    for i,(t,d,heading,model,z) in enumerate((
        (-84.,-19.64,91.,5,.166),(-80.9,-19.64,89.,2,.166),
        (-77.8,-19.69,90.,1,.166),(-74.7,-19.67,91.,7,.166),
        (-68.5,-19.64,90.,8,.166),(-65.4,-19.57,91.,5,.166),
        (-59.2,-19.6,90.,13,.166),(-53.,-19.6,89.,10,.166),
        (-88.41,-33.166,22.,3,.182),(-66.78,-35.02,31.,7,.182),
        (-95.225,30.12,-88.,8,.158),(-92.115,30.11,-89.,6,.158),
        (-89.005,30.17,-89.,2,.158),(-82.785,30.18,-91.,0,.158),
    )):
        origin = _xy(t,d)
        theta = HD_BRG+heading
        car = actors[f"R06_Traffic_{model:02d}"]
        name = f"R11_Dealer_{i:02d}"
        props.append(dict(car,id=name,position_en_m=[*origin,z],bearing_deg=theta,
                          tags=["R11_Parked"]))
        for end,x in (("F",AXLE),("B",-AXLE)):
            for side,y in (("L",-TRACK),("R",TRACK)):
                wheel = actors[f"R08_Wheel_{model:02d}_{end}{side}"]
                height = z+wheel["position_en_m"][2]-car["position_en_m"][2]
                props.append(dict(wheel,id=name+"_"+end+side,bearing_deg=theta,
                    position_en_m=[*_line_point(origin,theta,x,y),height],tags=["R11_Parked"]))
    for j,(t,angle) in enumerate(((-102.55,77.),(-101.72,84.),(-100.82,76.),(-99.91,88.))):
        bike = actors[f"A1_cycle_{j:02d}"]
        props.append(dict(bike,id=f"R11_Dealer_Bike_{j}",bearing_deg=HD_BRG+angle,
            position_en_m=[*_xy(t,-13.584),.16],tags=["R11_Parked"]))
