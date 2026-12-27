"""Winter trees, tour coach, Beichen West Rd cars & Water Cube plaza visitors for BJ03 B04 oly.

Unified local frame: `origin = (-6450.0, 8880.0, 0.0)`, `rotation_deg = 0.0`.
HARD NORTH TILE LIMIT: `y <= +118.5 m` (since Y = 9000.0 is y = +120.0).
"""

from math import cos, pi, sin, tau
from random import Random


from beijing_assets import traffic, foliage


def _winter_ash_tree(scope, rng, bark, twig, soil, kerb, scale=1.0, whitewash=None):
    """Tall winter Fraxinus/Sophora ceremonial street tree with fine bare twig crown."""
    scope.box((0.0, 0.0, 0.01), (1.28, 1.28, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.68, 0.0, 0.03), (0.09, 1.42, 0.05), kerb)
        scope.box((0.0, s * 0.68, 0.03), (1.28, 0.09, 0.05), kerb)

    foliage.winter_street_tree(scope.child((0.,0.,.018)), rng, bark, twig, scale,
                               fine_branches=scale>1.15, trunk_sides=14, lime=whitewash)


def build_greenery(ir, root):
    """Ceremonial winter street-tree colonnades on Beichen West Rd & Water Cube grove."""
    bark = ir.mat("OLY_G_Bark", "#4a4239", rough=0.90)
    twig = ir.mat("OLY_G_Twig", "#5c5247", rough=0.87)
    soil = ir.mat("OLY_G_Soil", "#433b30", rough=0.95)
    kerb = ir.mat("OLY_G_Kerb", "#8d8d87", rough=0.76)
    evergreen = ir.mat("OLY_G_Evergreen", "#334634", kind="leaf", rough=0.78)

    rng = Random(202604)
    # 1. West sidewalk winter trees directly in front of Pangu Plaza colonnade (OLY_02_facade foreground!)
    # Keep y strictly <= +109.0 so outer twigs stay <= +114.5 < +118.5!
    west_ys = [-128.0, -115.0, -102.0, -89.0, -73.5, -63.0, -50.0, -37.0,
               -12.5, -4.5, 3.5, 11.5, 19.0, 42.0, 53.0, 64.0, 75.0, 86.0, 97.0, 107.0]
    for idx, y in enumerate(west_ys):
        sc = rng.uniform(1.23, 1.50) if -16.0 <= y <= 22.0 else rng.uniform(0.96, 1.15)
        _winter_ash_tree(root.child((-18.4, y, 0.15)), Random(7100 + idx), bark, twig, soil, kerb, scale=sc)

    # 2. East sidewalk & Olympic park edge winter trees (OLY_02_axis right!)
    for idx, y in enumerate(range(-124, 108, 11)):
        _winter_ash_tree(root.child((26.2, float(y), 0.15)), Random(7200 + idx), bark, twig, soil, kerb, scale=1.05)
        if idx % 2 == 0:
            _winter_ash_tree(root.child((33.5, float(y) + 4.0, 0.15)), Random(7300 + idx), bark, twig, soil, kerb, scale=1.12)

    # 3. Water Cube north-east park grove (visible right of Water Cube NE corner in OLY_03_WaterCube!)
    for idx, (gx, gy) in enumerate((
        (220.0, 27.0), (225.0, 38.0), (232.0, 44.0), (218.0, 49.0), (235.0, 56.0), (212.0, 62.0),
    )):
        _winter_ash_tree(root.child((gx, gy, 0.15)), Random(7400 + idx), bark, twig, soil, kerb, scale=1.08)
        foliage.evergreen_cypress(root.child((gx-2.,gy+1.,.15)),rng,bark,(evergreen,)*3,
                                  height=rng.uniform(3.5,5.3),radius=1.22)


def build_traffic(ir, root):
    m = traffic.palette(ir,"OLY_T_")
    gold = ir.mat("OLY_T_GoldCoach","#c2aa76",kind="paint",rough=.33,metal=.19)
    # Gold and claret livery only, no invented route name.
    traffic.bus(root.child((-14.75,-1.5,.003),-pi/2),m,m["maroon"],gold,gold)
    traffic.cycle(root.child((-12.85,-3.8,.003),-pi/2),m,m["ink"],electric=True,rider=m["blue"])
    for x,y,yaw,colour,tall in ((-19.7,24.,.37,"ink",False),(-6.2,-36.,-pi/2,"pearl",True),
             (-1.8,12.,-pi/2,"charcoal_car",False),(1.6,48.,-pi/2,"slate",False),
             (13.5,-18.,pi/2,"ink",False),(17.2,32.,pi/2,"bone",True),
             (21.,55.,pi/2,"slate",False),(-9.4,74.,-pi/2,"pearl",True)):
        traffic.car(root.child((x,y,.061 if x<-18 else 0.),yaw),m,m[colour],tall=tall)
    rng=Random(4512)
    # 2014 East 1 plaza visitors independent of January 2023 road traffic.
    visitors=[(260.,-24.5,.4,"maroon"),(248.,5.3,.8,"ink"),(249.,7.,2.8,"maroon"),
              (-22.,-14.,1.4,"sage"),(-20.,8.,-1.65,"ink"),(-20.,9.,-1.41,"slate")]
    for i in range(16):
        visitors.append((246.+(i%4)*1.12+rng.uniform(-.25,.25),
                         20.+(i//4)*1.07+rng.uniform(-.25,.25),
                         rng.uniform(2.,4.),rng.choice(("ink","slate","blue","ink"))))
    for i,(x,y,a,c) in enumerate(visitors):
        traffic.pedestrian(root.child((x,y,.152),a),m,m[c],m["ink"],index=i,
                           stride=.03 if i>5 else .13,winter=True)
