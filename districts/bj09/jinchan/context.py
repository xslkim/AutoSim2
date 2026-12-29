"""BJ09 C13 `jinchan` 80 m preview context — Seam-aligned north preview (`OCT Grand Theatre`) & fenestrated south horizon.

Note: During Coordinator joint `C13 + C14` acceptance, `context` is disabled so `OCT Grand Theatre` (`w630718939`)
is loaded solely by `C14` `core` with zero duplication. All south-horizon preview blocks have 4-sided windows
so `Route_01` has zero blank grey walls on the horizon.
"""
from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from landmark import _hip_roof, _palette, _punched_windows_4sides, build_oct_theatre_world


def build_context(ir, root) -> None:
    p = _palette(ir)
    asphalt = ir.mat("JC_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    plaza = ir.mat("JC_Ctx_Plaza", "#96928a", rough=0.78)
    apron = ir.mat("JC_Ctx_Apron", "#77746e", rough=0.85)
    shrub = ir.mat("JC_Ctx_Shrub", "#334828", kind="leaf", rough=0.86)
    line_w = ir.mat("JC_Ctx_WhiteLine", "#e2dfd6", kind="paint", rough=0.62)
    bark = ir.mat("JC_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JC_Ctx_Twig", "#706558", rough=0.84)

    # 1. Northward Seam-Aligned Preview (`ly in [500.0, 576.0]`, i.e., `Y in [-5000.0, -4924.0]`)
    ny0, ny1 = 500.0, 576.0
    nym, nspan = 0.5 * (ny0 + ny1), ny1 - ny0
    root.box((-310.0, nym, -0.10), (350.0, nspan, 0.18), apron)
    root.box((-316.33, nym, -0.05), (7.2, nspan, 0.10), asphalt)
    root.box((-303.19, nym, -0.05), (11.6, nspan, 0.10), asphalt)
    root.box((-287.04, nym, -0.05), (11.2, nspan, 0.10), asphalt)
    root.box((-273.91, nym, -0.05), (6.6, nspan, 0.10), asphalt)
    root.box((-235.0, 566.0, -0.045), (140.0, 16.0, 0.10), asphalt)
    root.box((-295.0, 528.0, 0.55), (4.6, 52.0, 0.85), shrub)
    root.box((-405.0, nym, 0.07), (170.0, nspan, 0.16), plaza)
    root.box((-202.0, 528.0, 0.07), (132.0, 52.0, 0.16), apron)

    for kd in range(6):
        yd = ny0 + 3.0 + kd * 9.5
        if yd + 3.8 <= 554.0:
            root.box((-305.12, yd + 1.9, 0.003), (0.14, 3.8, 0.003), line_w)
            root.box((-301.26, yd + 1.9, 0.003), (0.14, 3.8, 0.003), line_w)

    for idx, ty in enumerate((510.0, 526.0, 544.0, 568.0)):
        winter_street_tree(root.child((-310.8, ty, 0.16)), Random(81610 + idx), bark, twig, scale=0.92)
        winter_street_tree(root.child((-267.5, ty, 0.16)), Random(81630 + idx), bark, twig, scale=0.92)

    # Preview-only OCT Grand Theatre (`w630718939`) for standalone `C13` cameras
    world_root = root.child((-3500.0, 5500.0, 0.0), 0.0)
    build_oct_theatre_world(ir, world_root)

    # Preview Viggo Plaza & NE skyline for standalone `C13` north views (4-sided fenestration!)
    root.box((-248.0, 528.0, 6.5), (24.0, 32.0, 13.0), p["ovp_coral"])
    _punched_windows_4sides(root, -260.0, 512.0, -236.0, 544.0, 4.5, 12.2, 3.4, 4.2, 1.8, 2.0, p["east_tower_gl"], p["ovp_trim"])
    _hip_roof(root, -260.5, 511.5, -235.5, 544.5, 13.0, 15.4, p["ovp_roof"])
    for tx_c, ty_c, zt in ((-220.0, 536.0, 58.0), (-180.0, 546.0, 56.0), (-296.0, 571.0, 32.0)):
        wy_t = 16.0 if ty_c > 565 else 22.0
        root.box((tx_c, ty_c, 0.5 * zt), (26.0, wy_t, zt), p["east_tower_dk"])
        _punched_windows_4sides(root, tx_c - 13.0, ty_c - 0.5 * wy_t, tx_c + 13.0, ty_c + 0.5 * wy_t, 5.0, zt - 1.0, 3.2, 4.5, 2.0, 1.8, p["east_tower_gl"], p["ovp_trim"])

    # 2. Articulated Southward Horizon Continuation past `Y = -5470` (`ly in [-65.0, +30.0]`) for `Route_01` & `C13-JN-F`!
    sy0, sy1 = -65.0, 30.0
    sym, sspan = 0.5 * (sy0 + sy1), sy1 - sy0
    root.box((-290.0, sym, -0.10), (320.0, sspan, 0.18), apron)
    root.box((-318.0, sym, -0.05), (7.2, sspan, 0.10), asphalt)
    root.box((-304.2, sym, -0.05), (11.6, sspan, 0.10), asphalt)
    root.box((-286.6, sym, -0.05), (11.2, sspan, 0.10), asphalt)
    root.box((-275.8, sym, -0.05), (6.6, sspan, 0.10), asphalt)
    root.box((-296.0, sym, 0.52), (4.4, sspan - 2.0, 0.74), shrub)
    for idx, ty_s in enumerate((-48.0, -24.0, 0.0, 20.0)):
        winter_street_tree(root.child((-312.5, ty_s, 0.16)), Random(81650 + idx), bark, twig, scale=0.86)
        winter_street_tree(root.child((-268.0, ty_s, 0.16)), Random(81670 + idx), bark, twig, scale=0.86)
    for sx_b, sy_b, swx, swy, szt, sm in (
        (-208.0, -19.0, 68.0, 22.0, 50.0, p["east_tower_ochre"]),
        (-262.0, -34.0, 28.0, 20.0, 38.0, p["east_tower_warm"]),
        (-336.0, -28.0, 30.0, 22.0, 34.0, p["east_tower_lt"]),
        (-298.0, -54.0, 32.0, 16.0, 28.0, p["east_tower_warm"]),
    ):
        root.box((sx_b, sy_b, 0.5 * szt), (swx, swy, szt), sm)
        _punched_windows_4sides(root, sx_b - 0.5 * swx, sy_b - 0.5 * swy, sx_b + 0.5 * swx, sy_b + 0.5 * swy, 4.0, szt - 1.0, 3.2, 4.5, 2.0, 1.8, p["east_tower_gl"], p["ovp_trim"])
