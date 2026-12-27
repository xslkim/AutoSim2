"""Winter/late-autumn Olympic Park greenery, plaza cyclists, pedestrians & vehicles for BJ03 B05 oly-axis.

Unified local frame: `origin = (-5950.0, 9560.0, 0.0)`, `rotation_deg = 0.0`.
HARD TILE [-6, 9] BOUNDS: `x in [-48.5, +490.0]`, `y in [-557.5, +130.0]`.
"""

from math import cos, pi, sin, tau
from random import Random


from beijing_assets import traffic, foliage


def _winter_tree(scope, rng, bark, twig, soil, kerb, scale=1.0, pollarded=False, foliage_mat=None):
    """Winter bare tree, pruned pollarded plaza tree, or late-autumn foliaged broadleaf tree."""
    scope.box((0.0, 0.0, 0.01), (1.22, 1.22, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.65, 0.0, 0.03), (0.08, 1.36, 0.05), kerb)
        scope.box((0.0, s * 0.65, 0.03), (1.22, 0.08, 0.05), kerb)

    base = scope.child((0.,0.,.019))
    if foliage_mat:
        foliage.summer_sophora(base, rng, bark, twig, foliage_mat, scale, distant=True)
        return
    if not pollarded:
        foliage.winter_street_tree(base, rng, bark, twig, scale, fine_branches=scale>1.1)
        return

    h_trunk = rng.uniform(2.55, 3.35) * scale
    r0 = rng.uniform(0.15, 0.21) * scale
    lx, ly = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
    scope.cylinder((0.0, 0.0, 0.02), (lx, ly, h_trunk), r0, bark, 8, r2=r0 * 0.68)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    n_main = 5 if pollarded else 6
    for i in range(n_main):
        az = az0 + i * (tau / n_main) + rng.uniform(-0.20, 0.20)
        sp1 = rng.uniform(0.95, 1.55 if not pollarded else 1.25) * scale
        rs1 = rng.uniform(1.45 if pollarded else 2.25, 2.05 if pollarded else 3.25) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.52, bark, 6, r2=r0 * (0.34 if pollarded else 0.25))
        if pollarded:
            for sub in (-1, 1):
                az2 = az + sub * 0.35
                p2 = (p1[0] + 0.38 * scale * cos(az2), p1[1] + 0.38 * scale * sin(az2), p1[2] + 0.55 * scale)
                scope.cylinder(p1, p2, r0 * 0.24, twig, 5, r2=r0 * 0.14)
            continue

def build_greenery(ir, root):
    """Trimmed winter hedges on National Stadium North Rd + bare & semi-evergreen plaza trees."""
    bark = ir.mat("OA_G_Bark", "#4b433a", rough=0.90)
    twig = ir.mat("OA_G_Twig", "#5d5348", rough=0.87)
    soil = ir.mat("OA_G_Soil", "#453c31", rough=0.95)
    kerb = ir.mat("OA_G_Kerb", "#8b8b85", rough=0.76)
    hedge = ir.mat("OA_G_Hedge", "#4d5936", kind="leaf", rough=0.84)
    hedge_top = ir.mat("OA_G_HedgeTop", "#59663e", kind="leaf", rough=0.82)
    olive = tuple(ir.mat("OA_G_Autumn%d"%i,c,kind="leaf",rough=.78)
                  for i,c in enumerate(("#4a4832","#65633d","#534d2a","#3d452b")))
    rng = Random(2137)
    # Exposed returning ends of the two clipped roadside beds.
    foliage.hedge_fringe(root.child((-20.2,12.8,.18)),rng,twig,
                         (hedge,hedge_top,olive[3]),13.,2.42,.92)
    foliage.hedge_fringe(root.child((36.,-11.5,.18),pi),rng,twig,
                         (hedge,hedge_top,olive[3]),16.5,2.22,.85)
    for x in (50.,64.,76.,89.,102.,121.,141.):
        _winter_tree(root.child((x,-10.5,.18)),rng,bark,twig,soil,kerb,rng.uniform(.89,1.08))


    # 1. Foreground trimmed evergreen boxwood hedges on National Stadium North Rd (OLY_01_axis left & right!)
    # Left median hedge (x in [-46.5, -7.2], y = +12.8) — keep strictly x >= -48.0!
    root.box((-26.85, 12.8, 0.62), (39.3, 2.4, 0.96), hedge)
    root.box((-26.85, 12.8, 1.11), (38.8, 2.2, 0.08), hedge_top)
    # Right foreground corner hedge (x in [+19.5, +36.0], y = -11.5)
    root.box((27.75, -11.5, 0.58), (16.5, 2.2, 0.88), hedge)
    # East avenue median hedges (x in [+46.0, +240.0], y = +18.2 & y = -10.5)
    root.box((143.0, 18.2, 0.56), (194.0, 2.3, 0.84), hedge)
    root.box((125.0, -10.5, 0.54), (156.0, 2.1, 0.80), hedge)

    # 2. Winter bare street trees along National Stadium North Rd (OLY_01_axis left-center!)
    for idx, x in enumerate((-38.0, -27.0, -16.0, -8.5, 50.0, 62.0, 74.0, 88.0, 104.0, 122.0, 142.0)):
        _winter_tree(root.child((x, 21.8, 0.15)), Random(8100 + idx), bark, twig, soil, kerb, scale=1.18 if x < 0 else 1.02)

    # 3. Bird's Nest SW Forecourt trees (OLY_01_facade left & center-left!)
    # Far-left pruned pollarded winter trees
    _winter_tree(root.child((-35.5, -456.0, 0.15)), Random(8201), bark, twig, soil, kerb, scale=0.92, pollarded=True)
    _winter_tree(root.child((-22.5, -438.0, 0.15)), Random(8202), bark, twig, soil, kerb, scale=0.96, pollarded=False)
    # Trio of tall semi-evergreen foliaged trees standing in front of Bird's Nest left bowl in OLY_01_facade!
    for idx, (tx, ty, sc) in enumerate((
        (12.5, -418.0, 1.28),
        (36.0, -404.0, 1.20),
        (51.0, -396.0, 1.24),
    )):
        _winter_tree(root.child((tx, ty, 0.15)), Random(8300 + idx), bark, twig, soil, kerb, scale=sc, foliage_mat=olive)


def build_traffic(ir,root):
    # Ordinary winter visitors and a few through vehicles, not an event crowd.
    m = traffic.palette(ir,"OA_V_")
    for x,y,a,c in ((53.,6.,pi,"slate"),(68.,-6.2,0,"charcoal_car"),
                    (86.,-1.8,0.,"pearl"),(118.,10.2,pi,"ink"),(147.,14.2,pi,"bone")):
        traffic.car(root.child((x,y,.002),a),m,m[c],tall=x==118.)
    traffic.cycle(root.child((27.3,-17.8,.151),.08),m,m["blue"],rider=m["ink"])
    visitors = [(36.,-16.7,-.55),(34.,-19.1,2.6),(33.,-18.7,-.6),
                (45.,-22.,.7),(45.8,-22.7,.9),(64.,-21.,.48),
                (74.,-17.6,1.5),(74.9,-18.2,1.78),(75.5,-17.,-1.9),
                (-27.5,-438.,.9),(-26.8,-438.3,.9),(17.,-453.,1.52),
                (73.,-397.,.9),(72.,-396.7,.69),(67.,-373.,.27)]
    rng = Random(712)
    for cx,cy,n in ((49.,-28.,4),(69.,-40.,6),(40.,-74.,3),(99.,-93.,5)):
        for k in range(n):
            visitors.append((cx+1.02*(k%3),cy+k//3+rng.uniform(-.16,.16),rng.uniform(-2.,1.)))
    for i,(x,y,yaw) in enumerate(visitors):
        coat = ("ink","slate","blue","ink","clay","maroon","ink","sage")[i%8]
        traffic.pedestrian(root.child((x,y,.152),yaw),m,m[coat],m["ink"],index=i,
                           winter=True,stride=.07 if i%3 else .145)
