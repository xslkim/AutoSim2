"""Spring (2021-04) Beiyuan Rd & Line 5 viaduct alternating trees, boxy G-Wagon & oncoming cars for BJ03 B08 beiyuan.

Unified local frame: `origin = (-3875.3, 9715.3, 0.0)`, `rotation_deg = 0.0`.
HARD TILE [-4, 9] BOUNDS: `x in [-122.0, +160.0]`, `y in [-145.0, +282.0]` (Y = 10000.0 is y = +284.7!).
"""

from math import cos, pi, sin
from random import Random

from beijing_assets import traffic
from beijing_assets.foliage import summer_sophora, winter_street_tree, hedge_fringe


def _shell_y(scope, mat, rows, corners=4):
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, hw, rear, front, r) in enumerate(rows):
        centers = (
            (hw - r, front - r, 0.0),
            (-hw + r, front - r, 0.5 * pi),
            (-hw + r, rear + r, pi),
            (hw - r, rear + r, 1.5 * pi),
        )
        for cx, cy, a0 in centers:
            for k in range(corners + 1):
                phi = a0 + (k / corners) * 0.5 * pi
                points.append((cx + r * cos(phi), cy + r * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(points) - n, len(points))))
    scope.mesh(points, faces, mat, smooth=smooth + [False, False])


def build_greenery(ir,root):
    rng=Random(308)
    bark=ir.mat("BY_G_bark","#514535",rough=.87)
    twig=ir.mat("BY_G_twig","#6e5a48",rough=.85)
    soil=ir.mat("BY_G_soil","#4c3e32",rough=.91)
    leaf=[ir.mat(f"BY_G_bud{i}",tone,kind="leaf",rough=.8)
          for i,tone in enumerate(("#506733","#68863c","#749144","#415627","#925d74"))]
    rows=((-14.33,(-54,-40,-24,-13,5.71,16.77,25,33,44,54,63,74,90,101,117,
                    135,153,177,202,222,241,255)),
          (8.23,(-71,-48,-16,9,34,43,68,93,121,150,176,208,239,255)),
          (17.28,(-51,-29,-7,16,33,60,78,116,143,198,224)),
          (33.5,(-36,2,19,36,51,68,90,111,128,163,206)))
    for x,positions in rows:
        for i,y in enumerate(positions):
            tree=root.child((x,y,.15),rng.uniform(-3.,3.))
            tree.cylinder((0.,0.,0.),(0.,0.,.012),.49,soil,9)
            if x<0. and (y in (5.71,-24.,-13.) or i%6==1):
                winter_street_tree(tree,rng,bark,twig,scale=rng.uniform(1.04,1.27),
                                   fine_branches=abs(y)<17,trunk_sides=12)
            else:
                size=rng.uniform(.747,.82) if 0<x<19 else rng.uniform(1.02,1.27)
                spring=leaf if x>15 and i%3==1 else leaf[:4]
                summer_sophora(tree,rng,bark,twig,spring,scale=size,
                               distant=not (y in (16.77,25.,33.,34.) and x<15))
    for y,run in ((-37.,16.),(39.,16.),(66.,24.),(103.,15.),(146.,18.)):
        bed=root.child((7.84,y+run,.15),-pi/2)
        bed.box((run*.5,0.,.244),(run-.19,1.06,.488),leaf[3])
        hedge_fringe(bed,rng,twig,leaf[:4],run,1.34,.61)


def _curb_suv(b,m):
    """White upright SUV, +Y forward, with window returns and a covered spare."""
    paint=m["pearl"]
    # Retain the square haunch, round headlamps and exposed spare in both views.
    traffic._wheels(b,m,(-1.42,1.42),1.002,.39,False)
    _shell_y(b,paint,((.795,.893,-2.275,2.23,.09),
                      (.932,.919,-2.286,2.266,.10),
                      (1.118,.905,-2.28,2.253,.122),
                      (1.163,.858,-2.24,2.187,.155)))
    _shell_y(b,m["liner"],((.38,.698,-2.23,2.24,.12),(.813,.704,-2.25,2.26,.1)))
    _shell_y(b,paint,((1.855,.858,-2.254,.658,.099),
                      (1.944,.872,-2.222,.623,.117),(1.977,.834,-2.17,.565,.115)))
    _shell_y(b,m["glass"],((1.132,.87,-2.254,.823,.078),
                           (1.896,.83,-2.213,.612,.068)))
    for side in (-1,1):
        for y,y1 in ((-2.31,-1.881),(-.973,.971),(1.89,2.21)):
            b.box((side*.806,(y+y1)*.5,.63),(.21,y1-y,.434),paint)
        for axle in (-1.42,1.42):
            for a,c in zip(range(9,171,18),range(27,189,18)):
                a,c=a*pi/180,min(c,171)*pi/180
                b.beam((side*.922,axle+.453*cos(a),.39+.453*sin(a)),
                       (side*.922,axle+.453*cos(c),.39+.453*sin(c)),.13,.066,paint)
        for y,y1 in ((-2.18,-2.14),(-1.357,-1.356),(-.34,-.34),(.78,.59)):
            b.beam((side*.868,y,1.138),(side*.827,y1,1.899),.115,.113,paint)
            b.box((side*.917,y,.812),(.015,.016,.616),m["ash"])
        b.box((side*.927,-.063,.964),(.043,4.22,.055),m["ash"])
        b.box((side*.954,.0,.406),(.211,1.95,.07),m["alloy"])
        b.box((side*.963,.63,1.295),(.27,.16,.151),m["liner"])
        b.box((side*.951,.63,1.35),(.27,.148,.062),paint)
        for y in (-.94,.18):
            b.box((side*.941,y,1.07),(.047,.193,.047),m["ash"])
        for y in (-.82,.457):
            b.box((side*.353,y,1.224),(.52,.203,.401),m["seat"])
            b.box((side*.353,y,1.515),(.3,.16,.251),m["liner"])
        b.box((side*.676,2.26,.93),(.423,.105,.351),m["ash"])
        b.cylinder((side*.676,2.307,.93),(side*.676,2.334,.93),.147,m["bright"],20)
        b.cylinder((side*.676,2.334,.93),(side*.676,2.345,.93),.117,m["lamp"],20)
        b.box((side*.662,-2.30,.78),(.305,.09,.114),m["tail"])
    b.box((0.,2.284,.936),(.917,.063,.38),m["liner"])
    for z in (.804,.893,.979,1.063):
        b.box((0.,2.326,z),(.897,.045,.034),m["bright"])
    b.box((0.,2.237,.558),(1.922,.233,.225),paint)
    b.box((0.,2.335,.539),(1.27,.071,.162),m["liner"])
    b.box((0.,2.388,.542),(.44,.038,.14),m["plate"])
    b.cylinder((0.,-2.26,1.026),(0.,-2.528,1.026),.41,m["ash"],24)
    b.cylinder((0.,-2.526,1.026),(0.,-2.553,1.026),.382,paint,24)


def build_traffic(ir,root):
    m=traffic.palette(ir,"BY_T_")
    south,north=-pi/2,pi/2
    burgundy=ir.mat("BY_T_burgundy","#9a1f26",kind="paint",rough=.21,metal=.33)
    walnut=ir.mat("BY_T_walnut","#433d38",kind="paint",rough=.26,metal=.39)
    green=ir.mat("BY_T_ebike","#468544",kind="paint",rough=.36,metal=.18)
    traffic.car(root.child((-6.08,3.57,0.),-2.44),m,burgundy)
    traffic.car(root.child((-1.83,10.19,0.),-1.73),m,walnut)
    _curb_suv(root.child((-10.76,12.34,0.),pi),m)
    for x,y,tone,tall in (
        (1.82,15.82,"pearl",False),(4.82,17.97,"slate",False),
        (4.91,7.8,"charcoal_car",False),(-4.61,26.36,"charcoal_car",False),
        (-1.42,35.57,"pearl",True),(-7.49,39.32,"bone",True),
        (1.89,44.13,"silver_warm",False),(-1.76,62.3,"bone",False),
        (1.81,83.13,"slate",True),(-1.41,-15.8,"silver_warm",True),
        (-4.64,-29.7,"bone",True),(1.98,-38.5,"slate",False),
        (21.24,20.34,"slate",True),(25.14,41.37,"pearl",False),
        (28.78,56.39,"silver_warm",False),(24.55,-3.48,"charcoal_car",True)):
        traffic.car(root.child((x,y,0.),south if x<18. else north),m,m[tone],tall=tall)
    for i,(y,tone,yaw) in enumerate(((-19.4,"bone",-.04),(-12.54,"charcoal_car",.04),
                                      (-5.36,"slate",3.08),(12.98,"pearl",.08),
                                      (26.17,"slate",3.18),(37.32,"bone",3.09))):
        traffic.car(root.child((-21.37,y,.15),yaw),m,m[tone],tall=i==3)
    for i,y in enumerate((-9.2,-8.,-6.93,-2.82,-1.92,-1.02,.31,2.69,7.93,8.96,20.56,21.63)):
        traffic.cycle(root.child((-14.59,y,.15),.34-.14*(i%4)),m,
                      green if i in (0,4,6) else m[("sun","ink","blue","bone")[i%4]],
                      electric=i not in (1,3,7,11))
    for i,(x,y,yaw) in enumerate(((-15.8,1.62,-.71),(-17.64,4.27,-1.12),
            (-22.38,9.18,.43),(-22.78,10.27,-.8),(-18.92,23.54,1.3),
            (-18.96,30.19,1.64),(-20.98,34.1,-.73),(-14.77,39.54,-.93),
            (-23.64,43.59,-.82),(-18.33,-7.65,-1.19))):
        traffic.pedestrian(root.child((x,y,.15),yaw),m,
                           m[("ink","cotton","denim","clay","sage")[i%5]],
                           m["denim" if i%3 else "ink"],index=i)
    traffic.cycle(root.child((-10.63,-14.32,0.),south),m,m["blue"],rider=m["honey"],electric=True)
