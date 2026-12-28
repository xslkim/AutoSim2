"""BJ07 C13 `jinchan` 80 m preview context — Jinchan North Rd junction street-walls, overpass horizon & OCT Grand Theatre."""
from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from landmark import _palette, build_oct_theatre_world


def build_context(ir, root) -> None:
    p = _palette(ir)
    asphalt = ir.mat("JC_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    plaza = ir.mat("JC_Ctx_Plaza", "#96928a", rough=0.78)
    apron = ir.mat("JC_Ctx_Apron", "#77746e", rough=0.85)
    shrub = ir.mat("JC_Ctx_Shrub", "#4d4332", kind="leaf", rough=0.86)
    line_w = ir.mat("JC_Ctx_WhiteLine", "#e2dfd6", kind="paint", rough=0.62)
    bark = ir.mat("JC_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JC_Ctx_Twig", "#706558", rough=0.84)

    ny0, ny1 = 499.85, 576.0
    nym, nspan = 0.5 * (ny0 + ny1), ny1 - ny0
    # Continuous subgrade seal + dual carriageways + northern street-mouth intersection (`金蝉北路` direction)
    root.box((-310.0, nym, -0.10), (350.0, nspan, 0.18), apron)
    root.box((-315.4, nym, -0.05), (7.2, nspan, 0.10), asphalt)
    root.box((-301.0, nym, -0.05), (11.6, nspan, 0.10), asphalt)
    root.box((-282.8, nym, -0.05), (11.2, nspan, 0.10), asphalt)
    root.box((-272.1, nym, -0.05), (6.6, nspan, 0.10), asphalt)
    # Northern E-W cross-street (`ly in [548.0, 564.0]`) closing the intersection vista through the overpass arches!
    root.box((-235.0, 556.0, -0.045), (140.0, 16.0, 0.10), asphalt)
    root.box((-291.8, 522.0, 0.55), (5.4, 44.0, 0.85), shrub)
    root.box((-404.0, nym, 0.07), (170.0, nspan, 0.16), plaza)
    root.box((-202.0, 522.0, 0.07), (132.0, 44.0, 0.16), apron)

    for kd in range(5):
        yd = ny0 + 3.0 + kd * 9.5
        if yd + 3.8 <= 544.0:
            root.box((-302.85, yd + 1.9, 0.003), (0.14, 3.8, 0.003), line_w)
            root.box((-299.05, yd + 1.9, 0.003), (0.14, 3.8, 0.003), line_w)

    for idx, ty in enumerate((508.0, 524.0, 540.0, 568.0)):
        winter_street_tree(root.child((-309.4, ty, 0.16)), Random(71410 + idx), bark, twig, scale=0.92)
        winter_street_tree(root.child((-266.0, ty, 0.16)), Random(71430 + idx), bark, twig, scale=0.92)

    # Cross-Boundary OCT Grand Theatre (`w630718939`) via single-call world constructor
    world_root = root.child((-3500.0, 5500.0, 0.0), 0.0)
    build_oct_theatre_world(ir, world_root)

    # Northern Street-Wall Commercial Podium & NE High-Rise Residential Towers (`E14_axis` through-arch & right skyline!)
    root.box((-248.0, 526.0, 7.5), (26.0, 32.0, 15.0), p["east_tower_lt"])
    for fz_p in (3.0, 7.0, 11.0):
        root.box((-261.1, 526.0, fz_p), (0.16, 24.0, 2.2), p["east_tower_gl"])
    for tx_c, ty_c, zt in ((-224.0, 536.0, 62.0), (-182.0, 546.0, 60.0), (-296.0, 571.0, 34.0)):
        root.box((tx_c, ty_c, 0.5 * zt), (26.0, 16.0 if ty_c > 565 else 22.0, zt), p["east_tower_dk"])
        for fz in range(8, int(zt) - 2, 4):
            root.box((tx_c - 13.05, ty_c, float(fz)), (0.14, 12.0, 2.4), p["east_tower_gl"])
            root.box((tx_c, ty_c - (8.05 if ty_c > 565 else 11.05), float(fz)), (17.0, 0.14, 2.4), p["east_tower_gl"])
