"""Preview-only 80 m margin surroundings for BJ06 C13 `jinchan`.

Strictly obeys `[2920, -6080, 4080, -4920]` (`lx, ly in [-580, +580]`).
  1. Continues Jinchan West Rd dual carriageways, bike lane, median hedge & plaza northward across `Y = -5000`
     (`ly in [499.85, 576.0]`) so `Ref_E14_axis` (`47.7 m` south of `Y = -5000` looking North!) and `Main`
     have zero 75 m ground-ray misses under the pedestrian overpass.
  2. Invokes the single-call `build_oct_theatre_world(ir, world_root)` constructor to place OCT Grand Theatre
     (`华侨城大剧院`, OSM `w630718939`) at its true north-cell coordinates `[3015..3118, -5003..-4923]`,
     plus the two dark-brown/glass NE residential high-rises (`E14_axis` upper-right skyline).
"""
from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from landmark import _palette, build_oct_theatre_world


def build_context(ir, root) -> None:
    p = _palette(ir)
    asphalt = ir.mat("JC_Ctx_Asphalt", "#4d5056", kind="asphalt", rough=0.84)
    plaza = ir.mat("JC_Ctx_Plaza", "#96928a", rough=0.78)
    apron = ir.mat("JC_Ctx_Apron", "#77746e", rough=0.85)
    shrub = ir.mat("JC_Ctx_Shrub", "#4d4332", kind="leaf", rough=0.86)
    line_w = ir.mat("JC_Ctx_WhiteLine", "#e2dfd6", kind="paint", rough=0.62)
    bark = ir.mat("JC_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JC_Ctx_Twig", "#706558", rough=0.84)

    # 1. Northern Boulevard Continuation across `Y = -5000` (`ly in [499.85, 576.0]`, strictly `< +580.0`!)
    ny0, ny1 = 499.85, 576.0
    nym, nspan = 0.5 * (ny0 + ny1), ny1 - ny0
    # Continuous subgrade & verge seal across all carriageways and dividers (`lx in [-485.0, -135.0]`)
    root.box((-310.0, nym, -0.10), (350.0, nspan, 0.18), apron)
    root.box((-315.4, nym, -0.05), (7.2, nspan, 0.10), asphalt)
    root.box((-301.0, nym, -0.05), (11.6, nspan, 0.10), asphalt)
    root.box((-282.8, nym, -0.05), (11.2, nspan, 0.10), asphalt)
    root.box((-272.1, nym, -0.05), (6.6, nspan, 0.10), asphalt)
    root.box((-291.8, nym, 0.55), (5.4, nspan, 0.85), shrub)
    root.box((-404.0, nym, 0.07), (170.0, nspan, 0.16), plaza)
    root.box((-202.0, nym, 0.07), (132.0, nspan, 0.16), apron)

    for kd in range(7):
        yd = ny0 + 3.0 + kd * 10.0
        if yd + 3.8 <= ny1:
            root.box((-302.85, yd + 1.9, 0.003), (0.14, 3.8, 0.003), line_w)
            root.box((-299.05, yd + 1.9, 0.003), (0.14, 3.8, 0.003), line_w)

    for idx, ty in enumerate((508.0, 524.0, 542.0, 560.0)):
        winter_street_tree(root.child((-309.4, ty, 0.16)), Random(61410 + idx), bark, twig, scale=0.90)
        winter_street_tree(root.child((-266.0, ty, 0.16)), Random(61430 + idx), bark, twig, scale=0.90)

    # 2. Cross-Boundary OCT Grand Theatre (`w630718939`) via single-call world constructor (`origin` of `root` is `(3500, -5500, 0)`)
    world_root = root.child((-3500.0, 5500.0, 0.0), 0.0)
    build_oct_theatre_world(ir, world_root)

    # 3. NE Residential High-Rise Towers (`E14_axis` upper-right skyline above east end of overpass, `ly in [516, 566]`)
    for tx_c, ty_c, zt in ((-224.0, 536.0, 62.0), (-182.0, 546.0, 60.0)):
        root.box((tx_c, ty_c, 0.5 * zt), (26.0, 22.0, zt), p["east_tower_dk"])
        for fz in range(8, int(zt) - 2, 4):
            root.box((tx_c - 13.05, ty_c, float(fz)), (0.14, 15.0, 2.4), p["east_tower_gl"])
            root.box((tx_c, ty_c - 11.05, float(fz)), (17.0, 0.14, 2.4), p["east_tower_gl"])
