"""Estimated local-review surroundings for Xueqing Road & Shengxi 8 Mall (`xueqing`).

Continues Xueqing Road northward into the +80 m preview margin toward Jianting Bridge
(`y in [290.0, 374.0]`, keeping the north horizon open and natural) and extends
Shibanfang South Road east/west without duplicating the Shengxi 8 Mall superblock.
"""
from random import Random

from beijing_assets.foliage import summer_sophora, winter_street_tree
from blocks import _midrise_slab, _palette


def build_context(ir, root):
    p = _palette(ir)
    asphalt = ir.mat("XQ_Ctx_Asphalt", "#454950", kind="asphalt", rough=0.84)
    line = ir.mat("XQ_Ctx_Line", "#dad6ca", rough=0.62)
    amber = ir.mat("XQ_Ctx_Amber", "#d89432", rough=0.58)
    fence = ir.mat("XQ_Ctx_Fence", "#dee3e7", kind="paint", rough=0.34, metal=0.20)
    bark = ir.mat("XQ_Ctx_Bark", "#52483c", rough=0.90)
    twig = ir.mat("XQ_Ctx_Twig", "#665c4f", rough=0.86)
    leaves = tuple(
        ir.mat(f"XQ_Ctx_Leaf_{i}", c, kind="leaf", rough=0.72)
        for i, c in enumerate(("#7da03d", "#91b249", "#638232"))
    )
    rng = Random(202607)

    # 1. Northern Xueqing Road continuation toward Jianting Bridge (y in [290.0, 374.0], <= 377.3!)
    root.box((-2.7, 332.0, -0.08), (31.8, 84.0, 0.16), asphalt)
    root.box((-3.6, 332.0, 0.50), (0.08, 82.0, 0.92), fence)
    for ax in (-3.86, -3.34):
        root.box((ax, 332.0, 0.003), (0.12, 83.0, 0.003), amber)
    for lx in (-13.38, -6.92, -0.35, 3.10, 6.38):
        root.box((lx, 332.0, 0.003), (0.12, 83.0, 0.003), line)
    root.box((-54.0, 332.0, 0.0), (66.0, 84.0, 0.28), p["granite_pad"])
    root.box((54.0, 332.0, 0.0), (76.0, 84.0, 0.28), p["granite_pad"])

    # Distant Jianting Bridge / North 5th Ring horizontal overpass silhouette at y = 362 m
    root.box((-2.0, 362.0, 6.20), (124.0, 6.5, 1.35), p["tower_sub"])
    for px_b in (-34.0, -15.0, 8.5, 32.0):
        root.box((px_b, 362.0, 2.85), (1.4, 2.2, 5.40), p["podium_taupe"])

    # Distant northern horizon residential/office slabs & spring street trees
    for ty in range(246, 356, 14):
        summer_sophora(root.child((8.0, float(ty), 0.15)), rng, bark, twig, leaves,
                       scale=0.92, distant=True)
        summer_sophora(root.child((-14.75, float(ty), 0.15)), rng, bark, twig, leaves,
                       scale=0.90, distant=True)

    for idx, (bx, by, bw, bd, fl, wk, gk) in enumerate((
        (-58.0, 328.0, 26.0, 22.0, 9, "tower_sub", "win_dark"),
        (54.0, 244.0, 34.0, 28.0, 6, "beige_slab", "hotel_blue"),
        (58.0, 304.0, 32.0, 24.0, 7, "tower_sub", "hotel_blue"),
        (56.0, 346.0, 30.0, 20.0, 7, "beige_slab", "win_dark"),
    )):
        _midrise_slab(root, p, bx, by, bw, bd, fl, wk, gk, step=3.20, seed=910 + idx)

    # 2. Eastern Shibanfang South Road continuation (x in [198.0, 296.0])
    root.box((247.0, -47.4, -0.08), (98.0, 15.2, 0.16), asphalt)
    root.box((247.0, -22.0, 0.0), (98.0, 35.6, 0.28), p["granite_pad"])
    root.box((247.0, -72.0, 0.0), (98.0, 34.0, 0.28), p["granite_pad"])
    for tx_e in range(204, 286, 16):
        winter_street_tree(root.child((float(tx_e), -38.75, 0.15)), rng, bark, twig, scale=0.95)
    _midrise_slab(root, p, 232.0, -12.0, 38.0, 24.0, 7, "classic_tan", "win_dark", step=3.35, seed=940)
    _midrise_slab(root, p, 236.0, -74.0, 42.0, 24.0, 8, "beige_slab", "win_dark", step=3.30, seed=941)
