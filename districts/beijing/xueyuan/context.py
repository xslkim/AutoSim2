"""Estimated local-review surroundings for Xueyuan Road & Qinghua East Road (`xueyuan`).

Extends both disjoint avenue axes cleanly toward their distant horizons without
connecting unphotographed junctions or duplicating hero university gates/facades.
"""
from math import radians
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from blocks import _generic_slab, _palette


def build_context(ir, root):
    p = _palette(ir)
    asphalt = ir.mat("XY_Ctx_Asphalt", "#474b52", kind="asphalt", rough=0.84)
    line = ir.mat("XY_Ctx_Line", "#d8d4c8", rough=0.62)
    amber = ir.mat("XY_Ctx_Amber", "#d59838", rough=0.60)
    paver = ir.mat("XY_Ctx_Paver", "#969792", rough=0.76)
    bark = ir.mat("XY_Ctx_Bark", "#4d4439", rough=0.90)
    twig = ir.mat("XY_Ctx_Twig", "#63594c", rough=0.88)
    pines = [
        ir.mat(f"XY_Ctx_Pine_{i}", c, kind="leaf", rough=0.78)
        for i, c in enumerate(("#243b2c", "#2f4733", "#3b5437"))
    ]
    rng = Random(202606)

    # =========================================================================
    # 1. SECTOR 1 CONTINUATION — XUEYUAN ROAD NORTH & SOUTH HORIZON (`xy`)
    # =========================================================================
    xy = root.child((0.0, 0.0, 0.0), radians(11.98))
    # North continuation (y_xy in [178.0, 385.0])
    xy.box((11.6, 281.5, -0.08), (34.0, 207.0, 0.16), asphalt)
    for lx in (3.2, 6.4, 17.4, 28.4):
        xy.box((lx, 281.5, 0.003), (0.14, 205.0, 0.003), line)
    xy.box((-26.0, 281.5, 0.0), (42.0, 207.0, 0.28), paver)
    xy.box((48.0, 281.5, 0.0), (38.0, 207.0, 0.28), paver)

    for ty in range(184, 376, 14):
        winter_street_tree(xy.child((4.65, ty + rng.uniform(-1.5, 1.5), 0.15)),
                           rng, bark, twig, scale=rng.uniform(0.92, 1.15))
        winter_street_tree(xy.child((29.6, ty + rng.uniform(-1.5, 1.5), 0.15)),
                           rng, bark, twig, scale=rng.uniform(0.88, 1.10))

    # Distant Xueyuan Rd north skyline slabs (staggered heights, keeping carriageway clear!)
    for idx, (bx, by, bw, bd, fl, wk, gk) in enumerate((
        (-28.0, 212.0, 30.0, 22.0, 11, "campus_beige", "acad_win"),
        (-32.0, 276.0, 34.0, 24.0, 16, "peach_tower", "acad_win"),
        (-26.0, 342.0, 32.0, 24.0, 14, "res_pale", "dist_blue"),
        (48.0, 218.0, 24.0, 22.0, 15, "peach_tower", "acad_win"),
        (52.0, 286.0, 28.0, 24.0, 19, "res_pale", "dist_blue"),
        (46.0, 348.0, 26.0, 22.0, 13, "campus_beige", "acad_win"),
    )):
        _generic_slab(xy, p, bx, by, bw, bd, fl, wk, gk, step=3.10, seed=910 + idx)

    # Inner CUMT campus winter pines & background academic buildings behind the East Gate arch
    for px, py, ph in ((-33.5, 4.8, 8.8), (-35.2, 7.6, 9.4), (-38.0, -7.5, 8.2)):
        evergreen_cypress(xy.child((px, py, 0.16)), rng, bark, pines, height=ph, radius=1.75)
    _generic_slab(xy, p, -82.0, -4.0, 24.0, 38.0, 9, "cumt_taupe", "acad_win", step=3.40, seed=930)

    # =========================================================================
    # 2. SECTOR 2 CONTINUATION — QINGHUA EAST ROAD EAST & WEST HORIZON (`qh`)
    # =========================================================================
    qh = root.child((-440.3, 461.5, 0.0), radians(1.51))
    # East continuation (u_qh in [150.0, 330.0])
    qh.box((240.0, 0.0, -0.08), (180.0, 26.0, 0.16), asphalt)
    for av in (-6.34, 6.34):
        qh.box((240.0, av, 0.0035), (178.0, 0.13, 0.0035), amber)
    for sv in (-1.0, 1.0):
        qh.box((240.0, sv * 33.5, 0.0), (180.0, 41.0, 0.28), paver)
    for tu in range(155, 322, 12):
        winter_street_tree(qh.child((tu, 7.95, 0.15)), rng, bark, twig, scale=rng.uniform(0.90, 1.12))
        winter_street_tree(qh.child((tu, -7.95, 0.15)), rng, bark, twig, scale=rng.uniform(0.90, 1.12))

    # Distant blue-glass & residential horizon towers along eastern Qinghua East Rd (WDK_02_bonus center-left!)
    for idx, (ux, vy, bw, bd, fl, wk, gk) in enumerate((
        (174.0, 34.0, 22.0, 20.0, 18, "res_pale", "dist_blue"),
        (206.0, 29.0, 24.0, 20.0, 21, "res_pale", "dist_blue"),
        (246.0, 32.0, 28.0, 22.0, 12, "res_cream", "acad_win"),
        (178.0, -36.0, 26.0, 20.0, 14, "res_pale", "acad_win"),
        (224.0, -34.0, 28.0, 20.0, 11, "res_terra", "acad_win"),
    )):
        _generic_slab(qh, p, ux, vy, bw, bd, fl, wk, gk, step=3.25, seed=950 + idx)
