"""Winter greenery, street furniture, and grounded vehicles for BJ03 B01 zgc-n.

Authored in the unified local metric frame `origin = (-12900.0, 8140.0, 0.0)`,
`rotation_deg = 0.0` (+X East, +Y North, +Z Up). Both ZGC_01_axis and
ZGC_01_facade were captured in January 2023, so deciduous street trees use
multi-order bare winter branching with fine terminal twig fans, paired with
pruned winter evergreen hedges and shared vehicles grounded at Z=0.
"""

from math import pi, tau
from random import Random


from beijing_assets import foliage, traffic


def _winter_tree(scope, rng, bark, twig, soil, kerb, height_scale=1.0, whitewash=True):
    """Multi-order winter deciduous street tree (Sophora/Fraxinus) with lacy terminal twigs."""
    scope.box((0.0, 0.0, 0.156), (1.28, 1.28, 0.014), soil)
    for s in (-1, 1):
        scope.box((s * 0.68, 0.0, 0.175), (0.09, 1.44, 0.05), kerb)
        scope.box((0.0, s * 0.68, 0.175), (1.28, 0.09, 0.05), kerb)

    foliage.winter_street_tree(scope.child((0., 0., .161)), rng, bark, twig[0],
                               scale=height_scale, fine_branches=whitewash,
                               trunk_sides=13 if whitewash else 9, lime=twig[1] if whitewash else None)


def build_greenery(ir, root):
    """Winter bare street-tree colonnades and pruned evergreen hedges."""
    bark = ir.mat("ZGCN_G_Bark", "#4d443b", rough=0.90)
    twig = ir.mat("ZGCN_G_Twig", "#5c5247", rough=0.87)
    lime = ir.mat("ZGCN_G_Whitewash", "#dcdad2", rough=0.84)
    soil = ir.mat("ZGCN_G_Soil", "#453d32", rough=0.95)
    kerb = ir.mat("ZGCN_G_PitKerb", "#8e8e88", rough=0.76)
    hedge_dk = ir.mat("ZGCN_G_HedgeDark", "#2c3d2b", kind="leaf", rough=0.80)
    hedge_md = ir.mat("ZGCN_G_HedgeMid", "#384b34", kind="leaf", rough=0.78)
    pine = ir.mat("ZGCN_G_Pine", "#253829", kind="leaf", rough=0.76)

    rng = Random(202601)

    # 1. South sidewalk winter street-tree row (avoiding T-junction x in [-49, -21])
    south_xs = [-91.0, -79.5, -68.0, -56.5, -15.0, -3.5, 8.0, 19.5, 31.0, 42.5, 54.0,
                66.0, 78.0, 91.5, 104.0, 117.0, 130.0, 144.0, 158.0, 172.0, 186.0]
    for idx, x in enumerate(south_xs):
        _winter_tree(
            root.child((x, -16.4, 0.0)),
            Random(3100 + idx),
            bark,
            (twig, lime),
            soil,
            kerb,
            height_scale=rng.uniform(0.92, 1.15),
            whitewash=x<86.,
        )

    # Side-street T-junction winter trees framing Ideal Plaza & Drum Tower flanks
    for idx, (tx, ty) in enumerate((
        (-50.1, -36.0), (-50.1, -52.0), (-50.1, -68.0), (-50.1, -84.0), (-50.1, -102.0),
        (-20.2, -38.0), (-20.2, -56.0), (-20.2, -74.0), (-20.2, -94.0), (-20.2, -112.0),
    )):
        _winter_tree(root.child((tx, ty, 0.0)), Random(3500 + idx), bark, (twig, lime), soil, kerb, 0.96, True)

    # 2. Forecourt winter trees & pruned dark hedges in front of Ideal Plaza & SPIC
    for idx, (tx, ty, sc) in enumerate((
        (-60.0, -23.0, 1.12),
        (-74.0, -25.2, 1.22),
        (-88.0, -24.7, 1.14),
        (-8.0, -25.5, 0.94),
        (26.0, -26.8, 1.04),
        (44.0, -26.8, 1.00),
    )):
        _winter_tree(root.child((tx, ty, 0.0)), Random(3300 + idx), bark, (twig, lime), soil, kerb, sc, False)

    leaves = (pine, hedge_dk, hedge_md)
    for start, end, y, z in ((-76., -51., -28.85, .41), (-19., 9.8, -29.35, .37)):
        foliage.hedge_fringe(root.child((end, y, z), pi), rng, twig, leaves, end-start, 1.12, .86)
    for px, py, ph in ((-65.5,-24.3,5.3), (-68.,-25.,4.1), (-79.5,-24.7,6.1)):
        foliage.evergreen_cypress(root.child((px,py,.15)), rng, bark, leaves, ph, 1.38)

    # 3. North-side golden-brown winter poplar/willow row in front of red-roofed 6F blocks
    tan_twig = ir.mat("ZGCN_G_NorthTwig", "#8a7558", rough=0.86)
    for idx, x in enumerate(range(-82, 195, 13)):
        _winter_tree(
            root.child((float(x), 46.8, 0.0)),
            Random(4100 + idx),
            bark,
            (tan_twig, lime),
            soil,
            kerb,
            height_scale=rng.uniform(1.06, 1.42),
            whitewash=False,
        )
    root.box((53.,44.6,.58),(271.,1.15,.86),hedge_md)


def build_traffic(ir, root):
    """January service road. Keep vehicles off the estimated sloping carriageway."""
    m = traffic.palette(ir, "ZGCN_T_")
    green = ir.mat("ZGCN_V_BusGreen", "#619536", kind="paint", rough=.31, metal=.16)
    lime = ir.mat("ZGCN_V_BusLime", "#98b95c", kind="paint", rough=.29, metal=.17)
    traffic.bus(root.child((51., -.65, 0.)), m, green, lime, green)
    traffic.bus(root.child((226., -3.9, 0.), 0.), m, m["blue"], m["pearl"], m["blue"])
    for x, y, yaw, coat, high in (
        (-43.2,-16.5,.22,"pearl",False), (16.5,12.4,0,"charcoal_car",False),
        (1.5,19.6,0,"pearl",True), (48.,16.,0,"silver_warm",False),
        (80.,12.4,0,"bone",False), (117.,3.5,0,"blue",True),
        (38.,34.1,pi,"pearl",False), (82.,37.7,pi,"charcoal_car",True),
        (111.,-4.25,0,"slate",False), (157.,-.38,0,"pearl",False),
        (-67.,-3.9,0,"slate",True), (-31.3,-47.,pi/2,"bone",False),
        (187.,3.53,0,"maroon",False), (212.,-52.,-pi/2,"pearl",False)):
        traffic.car(root.child((x,y,0.),yaw),m,m[coat],tall=high)
    for x,y,color,electric in ((8.5,-9.6,"ink",True), (14.2,-11.4,"blue",True),
                                (-49.,-8.8,"ink",False), (71.,-9.4,"slate",True)):
        traffic.cycle(root.child((x,y,0.)),m,m["charcoal_car"],electric=electric,rider=m[color])
    for i,(x,y,yaw) in enumerate(((-50.2,-18.8,0),(-53.,-18.9,pi),(-58.,-21.,.2),
                                  (-20.,-16.,0),(4.,-18.2,pi),(23.,-19.,0),
                                  (25.,-19.5,0),(52.,-17.4,pi),(81.,-16.9,pi))):
        traffic.pedestrian(root.child((x,y,.152),yaw),m,m[("blue","clay","slate","ink")[i%4]],
                           m["ink"],index=i,winter=True)
    for i,x in enumerate((-70.,-68.95,-67.8,-14.,-12.9,-10.7,12.,13.2,14.6)):
        traffic.cycle(root.child((x,-16.28,.152),1.09+.25*(i%3)),m,
                      m[("ink","blue","pearl")[i%3]],electric=(i%3!=0))
