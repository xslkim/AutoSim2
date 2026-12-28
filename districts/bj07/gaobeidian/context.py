"""BJ07 C11 `gaobeidian` 80 m preview context — Articulated distant skyline (`远端楼群`) & 3rd high-voltage pylon.

Strictly obeys `[4920, -2080, 6080, -920]` (`lx, ly in [-580, +580]`).
Continues Sub-Site A (`E12_axis` Jingtong Expressway + Batong Line acoustic viaduct + high-voltage corridor +
6-tower articulated horizon cluster) eastward to `xa = +390 m`, and Sub-Site B (`E12_facade`) outer margin.
"""
from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from street import site_a_scope, site_b_scope


def _ctx_horizon_tower(sa, cx: float, cy: float, wx: float, wy: float, z_top: float, wall_m: int, trim_m: int, glass_m: int) -> None:
    sa.box((cx, cy, 0.5 * z_top), (wx, wy, z_top), wall_m)
    sa.box((cx, cy, z_top + 0.45), (wx + 0.5, wy + 0.5, 0.90), trim_m)
    sa.box((cx, cy, z_top + 1.65), (0.52 * wx, 0.56 * wy, 1.70), wall_m)
    xw = cx - 0.5 * wx - 0.06
    for fz in range(5, int(z_top) - 2, 4):
        sa.box((xw + 0.03, cy, float(fz) - 0.2), (0.14, wy + 0.2, 0.28), trim_m)
        sa.quad(
            (xw, cy + 0.42 * wy, float(fz)),
            (xw, cy - 0.42 * wy, float(fz)),
            (xw, cy - 0.42 * wy, float(fz) + 2.2),
            (xw, cy + 0.42 * wy, float(fz) + 2.2),
            glass_m,
        )


def build_context(ir, root) -> None:
    asphalt = ir.mat("GBD_Ctx_Asphalt", "#4d5056", kind="asphalt", rough=0.84)
    apron = ir.mat("GBD_Ctx_Apron", "#7a7770", rough=0.85)
    via_conc = ir.mat("GBD_Ctx_ViaConc", "#9b9890", rough=0.78)
    acoustic = ir.mat("GBD_Ctx_Acoustic", "#dcd9d0", rough=0.54)
    sandstone = ir.mat("GBD_Ctx_Sandstone", "#c7b6a0", rough=0.68)
    office_gl = ir.mat("GBD_Ctx_Glass", "#31495e", kind="facade_glass", rough=0.10, metal=0.22)
    trim = ir.mat("GBD_Ctx_Trim", "#ebe7de", rough=0.58)
    pylon_st = ir.mat("GBD_Ctx_Pylon", "#788088", kind="metal", rough=0.44, metal=0.56)
    grass = ir.mat("GBD_Ctx_Grass", "#6d684f", rough=0.90)
    brick = ir.mat("GBD_Ctx_Brick", "#827e78", rough=0.80)
    bark = ir.mat("GBD_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("GBD_Ctx_Twig", "#706558", rough=0.84)
    lime = ir.mat("GBD_Ctx_Lime", "#ecebe6", kind="paint", rough=0.76)

    # 1. Sub-Site A Eastward Continuation (`xa in [238.0, 390.0], ya in [-40.0, +54.0]`)
    sa = site_a_scope(root)
    x0, x1 = 238.0, 390.0
    xm, span = 0.5 * (x0 + x1), x1 - x0
    sa.box((xm, -1.6, -0.05), (span, 7.2, 0.10), asphalt)
    sa.box((xm, 15.0, 0.02), (span, 21.3, 0.12), asphalt)
    sa.box((xm, -22.0, 0.25), (span, 34.0, 0.60), grass)
    sa.box((xm, 38.0, 0.0), (span, 28.0, 0.16), apron)
    sa.box((xm, 31.5, 7.3), (span, 9.2, 1.8), via_conc)
    sa.box((xm, 26.8, 9.8), (span, 0.3, 3.2), acoustic)
    sa.box((xm, 36.2, 9.8), (span, 0.3, 3.2), acoustic)
    for px in range(252, 388, 24):
        sa.box((float(px), 31.5, 3.2), (1.9, 2.6, 6.2), via_conc)
    for idx, tx in enumerate(range(244, 386, 13)):
        winter_street_tree(sa.child((float(tx), -6.15, 0.16)), Random(71400 + idx), bark, twig, scale=0.88, lime=lime)

    # 3rd receding high-voltage lattice pylon (`(326.0, 53.5)`) continuing the transmission line corridor!
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            sa.beam((326.0 + sx * 2.4, 53.5 + sy * 2.4, 0.0), (326.0 + sx * 0.5, 53.5 + sy * 0.5, 33.0), 0.16, 0.16, pylon_st)
    for za_c, sp_c in ((21.0, 4.8), (26.0, 4.1), (30.8, 3.4)):
        sa.beam((326.0, 53.5 - sp_c, za_c), (326.0, 53.5 + sp_c, za_c), 0.18, 0.22, pylon_st)

    # Articulated multi-building horizon cluster (`远端楼群`) framing the Jingtong Expressway vanishing point!
    _ctx_horizon_tower(sa, 296.0, 43.0, 24.0, 15.0, 44.0, sandstone, trim, office_gl)
    _ctx_horizon_tower(sa, 334.0, 39.0, 26.0, 16.0, 50.0, acoustic, trim, office_gl)
    _ctx_horizon_tower(sa, 368.0, 19.0, 24.0, 18.0, 52.0, acoustic, trim, office_gl)
    _ctx_horizon_tower(sa, 378.0, -4.0, 22.0, 16.0, 46.0, sandstone, trim, office_gl)
    _ctx_horizon_tower(sa, 358.0, -24.0, 24.0, 17.0, 42.0, brick, trim, office_gl)

    # 2. Sub-Site B Outer Forecourt & Cross-Road Margin (`xb in [-152.0, -92.0], yb in [-80.0, +80.0]`)
    sb = site_b_scope(root)
    sb.box((-122.0, 0.0, -0.05), (60.0, 160.0, 0.12), apron)
    sb.box((-128.0, 18.0, 6.5), (28.0, 42.0, 13.0), brick)
