"""Estimated local-review surroundings for Futong East Ave & Wangjing SOHO (`wj-soho`).

Continues the cut-off SSE (`ly <= -183.5`) and NNW (`ly >= +207.5`) Futong East Ave
boulevard corridors, recessed Wangjing CBD office towers (`Caterpillar Tower B` /
`Daimler Tower A` SSE setback for an airy `Ref_WJ_01_axis` vista, plus NNW `Rongke`/
`Xinhuicheng` massing for `C06-F` & curtain-wall reflections), and winter street trees.

All coordinates are authored in the local frame `origin = (1788.0, 9372.6, 0.0)`,
`rotation_deg = 22.37`, staying strictly within the 80 m review margin around
tile `[1000, 9000, 2000, 10000]` (i.e. ENU `[920, 8920, 2080, 10080]`).
"""
from __future__ import annotations

from math import tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from landmark import _cbd_curtain_tower, _palette


def _boulevard_continuation(root, y0: float, y1: float, mats: dict, rng: Random) -> None:
    """Continue Futong East Ave asphalt, double-yellow centerline (lx=+5.10), sidewalks & winter trees."""
    ym = 0.5 * (y0 + y1)
    ylen = y1 - y0
    root.box((3.10, ym, -0.08), (31.40, ylen, 0.16), mats["asphalt"])
    for lx_y in (4.96, 5.24):
        root.box((lx_y, ym, 0.0032), (0.13, ylen - 1.0, 0.0032), mats["yellow"])
    for lx_w in (-8.65, -5.18, -1.72, 1.68, 8.55, 11.95, 15.35):
        root.box((lx_w, ym, 0.0030), (0.13, ylen - 1.5, 0.0030), mats["white"])

    root.box((-54.0, ym, 0.0), (82.8, ylen, 0.30), mats["pad"])
    root.box((52.0, ym, 0.0), (66.4, ylen, 0.30), mats["pad"])
    root.box((-12.73, ym, 0.075), (0.26, ylen, 0.155), mats["curb"])
    root.box((18.93, ym, 0.075), (0.26, ylen, 0.155), mats["curb"])

    y_cur = y0 + 8.0
    while y_cur < y1 - 6.0:
        winter_street_tree(
            root.child((-14.2, y_cur, 0.15), rng.random() * tau),
            rng,
            mats["bark"],
            mats["twig"],
            scale=rng.uniform(0.88, 1.04),
        )
        winter_street_tree(
            root.child((20.2, y_cur, 0.15), rng.random() * tau),
            rng,
            mats["bark"],
            mats["twig"],
            scale=rng.uniform(0.88, 1.02),
        )
        y_cur += 18.0


def build_context(ir, root) -> None:
    p = _palette(ir)
    mats = {
        "asphalt": ir.mat("WS_Ctx_Asphalt", "#4a4d52", kind="asphalt", rough=0.84),
        "pad": ir.mat("WS_Ctx_Pad", "#8b8984", rough=0.79),
        "curb": ir.mat("WS_Ctx_Curb", "#82807a", rough=0.77),
        "white": ir.mat("WS_Ctx_White", "#d8d5cb", kind="paint", rough=0.63),
        "yellow": ir.mat("WS_Ctx_Amber", "#d5a338", kind="paint", rough=0.61),
        "bark": ir.mat("WS_Ctx_Bark", "#554c42", rough=0.89),
        "twig": ir.mat("WS_Ctx_Twig", "#665b4f", rough=0.86),
    }
    pines = tuple(
        ir.mat(f"WS_Ctx_Pine_{i}", col, kind="leaf", rough=0.76)
        for i, col in enumerate(("#2b4129", "#374f31", "#445d3a"))
    )
    rng = Random(202606)

    # 1. SSE Futong East Ave continuation (-362 <= ly <= -183.5) for Ref_WJ_01_axis horizon vista
    _boulevard_continuation(root, -362.0, -183.5, mats, rng)
    for idx, (x0, x1, y0, y1, h) in enumerate((
        (26.5, 56.0, -236.0, -192.0, 42.0),
        (27.5, 60.0, -292.0, -248.0, 48.0),
        (28.0, 62.0, -352.0, -306.0, 44.0),
    )):
        _cbd_curtain_tower(root, p, x0, x1, y0, y1, h, coarse=True, seed=910 + idx)

    # Recessed West-side SSE Wangjing Lixinghang (`Caterpillar B` / distant avenue bend) towers (`WJ_01_axis`)
    for idx, (x0, x1, y0, y1, h) in enumerate((
        (-86.0, -44.0, -244.0, -198.0, 54.0),
        (-82.0, -40.0, -304.0, -256.0, 56.0),
        (-74.0, -36.0, -356.0, -314.0, 46.0),
        (-24.0, 10.0, -394.0, -366.0, 60.0),
        (16.0, 48.0, -392.0, -365.0, 50.0),
    )):
        _cbd_curtain_tower(root, p, x0, x1, y0, y1, h, coarse=True, seed=920 + idx)
    root.box((0.0, -378.0, 0.0), (118.0, 32.0, 0.30), mats["pad"])

    # 2. NNW Futong East Ave continuation (+207.5 <= ly <= +345.0) for C06-F vista & reflections
    _boulevard_continuation(root, 207.5, 345.0, mats, rng)
    for idx, (x0, x1, y0, y1, h) in enumerate((
        (26.5, 62.0, 214.0, 258.0, 48.0),
        (28.0, 64.0, 272.0, 318.0, 54.0),
        (-74.0, -30.0, 224.0, 268.0, 38.0),
        (-76.0, -32.0, 282.0, 328.0, 44.0),
    )):
        _cbd_curtain_tower(root, p, x0, x1, y0, y1, h, coarse=True, seed=930 + idx)

    # 3. Far-WSW park & peripheral low urban blocks (-310 <= lx <= -214) keeping pure sky behind SOHO towers
    root.box((-262.0, 10.0, 0.0), (96.0, 370.0, 0.28), mats["pad"])
    for idx, (cx, cy, w, d, h) in enumerate((
        (-258.0, -125.0, 42.0, 48.0, 14.0),
        (-264.0, -52.0, 38.0, 44.0, 9.5),
        (-268.0, 24.0, 40.0, 52.0, 7.5),
        (-260.0, 118.0, 42.0, 48.0, 11.0),
    )):
        root.box((cx, cy, 0.5 * h), (w, d, h), p["cbd_dark" if idx % 2 == 0 else "park_pavilion"])
        root.box((cx, cy, h + 0.16), (w + 0.4, d + 0.4, 0.32), p["apt_trim"])
    for k in range(10):
        ty = -140.0 + k * 33.0
        evergreen_cypress(
            root.child((-224.0, ty, 0.15)),
            rng,
            mats["bark"],
            pines,
            height=rng.uniform(5.8, 7.6),
            radius=1.55,
        )
