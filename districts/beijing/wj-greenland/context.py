"""Estimated local-review surroundings for Hongtai East St & Wangjing Greenland Center (`wj-greenland`).

Continues the NW & SE Hongtai East St corridors, the NE branch street, Alibaba Center's
NW companion office wing (`C07-F` far-left), and full-depth SW residential courtyard
massing (`WJ_02_axis` & `C07-R` right) without blocking roads or duplicating landmarks.

All coordinates are authored in the local frame `origin = (2051.3, 9715.3, 0.0)`,
`rotation_deg = -43.09`, strictly inside the 80 m review margin around tile
`[2000, 9000, 3000, 10000]` (i.e. ENU `[1920, 8920, 3080, 10080]`).
"""
from __future__ import annotations

from math import tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from landmark import _build_alibaba_vertical_mullion_block, _palette


def _hongtai_corridor_continuation(root, x0: float, x1: float, mats: dict, rng: Random) -> None:
    """Continue Hongtai East St carriageway (ly in [-6.35, +17.40]), 4-stripe centerline & winter trees."""
    xm = 0.5 * (x0 + x1)
    xlen = x1 - x0
    root.box((xm, 5.52, -0.08), (xlen, 23.75, 0.16), mats["asphalt"])
    # 4-stripe centerline continuing ly = +3.55 m
    for ly_w in (3.18, 3.92):
        root.box((xm, ly_w, 0.0030), (xlen - 1.0, 0.12, 0.0030), mats["white"])
    for ly_y in (3.42, 3.68):
        root.box((xm, ly_y, 0.0032), (xlen - 1.0, 0.13, 0.0032), mats["yellow"])
    for ly_d in (-3.90, -0.35, 7.85, 11.80):
        root.box((xm, ly_d, 0.0028), (xlen - 1.5, 0.12, 0.0028), mats["white"])

    # Flanking sidewalks & curbs
    root.box((xm, 26.0, 0.0), (xlen, 17.2, 0.28), mats["pad"])
    root.box((xm, -12.0, 0.0), (xlen, 11.3, 0.28), mats["pad"])
    root.box((xm, 17.53, 0.075), (xlen, 0.26, 0.155), mats["curb"])
    root.box((xm, -6.48, 0.075), (xlen, 0.26, 0.155), mats["curb"])

    x_cur = x0 + 9.0
    while x_cur < x1 - 6.0:
        winter_street_tree(
            root.child((x_cur, 19.0, 0.15), rng.random() * tau),
            rng,
            mats["bark"],
            mats["twig"],
            scale=rng.uniform(0.88, 1.04),
        )
        winter_street_tree(
            root.child((x_cur, -7.8, 0.15), rng.random() * tau),
            rng,
            mats["bark"],
            mats["twig"],
            scale=rng.uniform(0.88, 1.02),
        )
        x_cur += 16.0


def build_context(ir, root) -> None:
    p = _palette(ir)
    mats = {
        "asphalt": ir.mat("WJG_Ctx_Asphalt", "#4d5054", kind="asphalt", rough=0.84),
        "pad": ir.mat("WJG_Ctx_Pad", "#8e8b85", rough=0.79),
        "curb": ir.mat("WJG_Ctx_Curb", "#838079", rough=0.77),
        "white": ir.mat("WJG_Ctx_White", "#dcd9cf", kind="paint", rough=0.62),
        "yellow": ir.mat("WJG_Ctx_Amber", "#d89c38", kind="paint", rough=0.60),
        "bark": ir.mat("WJG_Ctx_Bark", "#63594d", rough=0.88),
        "twig": ir.mat("WJG_Ctx_Twig", "#8a7c68", rough=0.84),
    }
    pines = tuple(
        ir.mat(f"WJG_Ctx_Pine_{i}", col, kind="leaf", rough=0.76)
        for i, col in enumerate(("#283d26", "#354d30", "#425b39"))
    )
    rng = Random(202607)

    # 1. NW Hongtai East St continuation (-132 <= lx <= -36) behind Main/C07-R + Alibaba NW wing (`C07-F` far-left!)
    _hongtai_corridor_continuation(root, -132.0, -36.0, mats, rng)
    # Alibaba Center West/NW 11-story dark-grey vertical-mullion companion office block (`C07-F.png` far-left!)
    _build_alibaba_vertical_mullion_block(
        root, p, x0=-96.0, x1=-46.0, y0=20.0, y1=56.0, h=41.0, dark_tone=True, red_logo=False, coarse=True
    )
    root.box((-84.0, 44.0, 0.0), (92.0, 56.0, 0.28), mats["pad"])

    # 2. SE Hongtai East St continuation (+221.2 <= lx <= +376.0) for Ref_WJ_02_axis horizon canyon
    _hongtai_corridor_continuation(root, 221.2, 376.0, mats, rng)
    se_towers = (
        (232.0, 266.0, 24.0, 54.0, 52.0, "apt_stripe_g", "apt_stripe_w"),
        (278.0, 314.0, 25.0, 56.0, 46.0, "apt_brown", "apt_stripe_w"),
        (326.0, 362.0, 24.0, 54.0, 42.0, "apt_stripe_g", "apt_stripe_w"),
        (234.0, 272.0, -44.0, -14.0, 44.0, "apt_brown", "apt_stripe_w"),
        (286.0, 326.0, -44.0, -14.0, 40.0, "apt_stripe_g", "apt_stripe_w"),
        # Gentle distant avenue bend closure beyond lx = 376 m so axis vista ends in realistic buildings
        (378.0, 404.0, -12.0, 26.0, 48.0, "apt_stripe_g", "apt_stripe_w"),
    )
    for ax0, ax1, ay0, ay1, ah, wk, tk in se_towers:
        cx, cy = 0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)
        w, d = ax1 - ax0, ay1 - ay0
        root.box((cx, cy, 0.5 * ah), (w, d, ah), p[wk])
        root.box((cx, cy, ah + 0.25), (w + 0.4, d + 0.4, 0.50), p[tk])
        for sx_p in [ax0 + 4.5 * k for k in range(int(w // 4.5) + 1)]:
            root.box((sx_p, ay0 - 0.10 if ay0 > 0 else ay1 + 0.10, 0.5 * ah), (0.85, 0.22, ah), p[tk])

    # 3. SW Residential Courtyard Deepening (24 <= lx <= 212, -58 <= ly <= -20.4) for C07-R & WJ_02_axis right
    root.box((118.0, -40.0, 0.0), (192.0, 40.0, 0.28), mats["pad"])
    for bx0, bx1, bh in ((32.0, 78.0, 52.0), (92.0, 138.0, 48.0), (150.0, 196.0, 44.0)):
        cx = 0.5 * (bx0 + bx1)
        root.box((cx, -34.0, 0.5 * bh), (bx1 - bx0, 22.0, bh), p["apt_brown"])
        root.box((cx, -34.0, bh + 3.2), (bx1 - bx0 - 0.8, 21.2, 6.4), p["apt_stripe_w"])
    for kx in range(8):
        evergreen_cypress(
            root.child((36.0 + kx * 22.0, -21.8, 0.15)),
            rng,
            mats["bark"],
            pines,
            height=rng.uniform(5.5, 7.2),
            radius=1.50,
        )

    # 4. NE Branch Street (`远安北二路`) continuation (+198.2 <= ly <= +366.0) to Wangda Rd (`望达路`, ly=356..372)
    #    plus GIS-anchored distant cross-avenue skyline towers (`昆泰嘉瑞公寓` w691614971 & `阿里B` corridor)
    #    closing the left-branch blank horizon across `Ref_WJ_02_facade`, `Main`, and `Offset`!
    ym_b = 0.5 * (198.2 + 366.0)
    ylen_b = 366.0 - 198.2
    root.box((-7.35, ym_b, -0.08), (23.7, ylen_b, 0.16), mats["asphalt"])
    root.box((-28.0, ym_b, 0.0), (17.5, ylen_b, 0.28), mats["pad"])
    root.box((18.0, ym_b, 0.0), (27.0, ylen_b, 0.28), mats["pad"])
    root.box((-19.33, ym_b, 0.075), (0.26, ylen_b, 0.155), mats["curb"])
    root.box((4.63, ym_b, 0.075), (0.26, ylen_b, 0.155), mats["curb"])
    for bx_d in (-13.2, -1.35):
        for kd in range(18):
            yd0 = 200.0 + kd * 9.0
            if yd0 + 3.6 <= 354.0:
                root.box((bx_d, yd0 + 1.8, 0.0030), (0.14, 3.6, 0.0030), mats["white"])
    root.box((-7.20, 274.0, 0.42), (0.06, 152.0, 0.58), mats["white"])

    # Distant Wangda Rd (`望达路`, w474563700) T-bend & cross-avenue carriage apron at ly in [356.0, 374.0]
    root.box((3.0, 365.0, -0.08), (92.0, 18.0, 0.16), mats["asphalt"])
    root.box((-2.0, 408.0, 0.0), (98.0, 68.0, 0.26), mats["pad"])

    for idx_b, (bx0, bx1, by0, by1, bh, wk, tk) in enumerate((
        (-35.5, -20.5, 208.0, 246.0, 30.0, "apt_stripe_w", "mullion_silver"),
        (-35.0, -20.5, 256.0, 296.0, 34.0, "apt_brown", "apt_stripe_w"),
        (-35.0, -20.5, 304.0, 350.0, 36.0, "apt_stripe_g", "apt_stripe_w"),
        (7.8, 26.0, 210.0, 248.0, 28.0, "apt_stripe_g", "apt_stripe_w"),
        (8.0, 27.0, 258.0, 298.0, 32.0, "apt_stripe_w", "mullion_silver"),
        (8.2, 26.8, 306.0, 350.0, 35.0, "apt_brown", "apt_stripe_w"),
    )):
        bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
        bw, bd = bx1 - bx0, by1 - by0
        root.box((bcx, bcy, 0.5 * bh), (bw, bd, bh), p[wk])
        root.box((bcx, bcy, bh + 0.22), (bw + 0.3, bd + 0.3, 0.44), p[tk])
        fx_s = bx1 + 0.08 if bcx < 0.0 else bx0 - 0.08
        for ky_w in range(5):
            wy_s = by0 + (ky_w + 0.5) * (bd / 5.0)
            root.box((fx_s, wy_s, 0.5 * bh), (0.14, 2.4, bh - 2.2), p["dark_glass"][(idx_b + ky_w) % 4])

    for kt in range(7):
        ty_b = 212.0 + kt * 22.0
        winter_street_tree(
            root.child((-19.8, ty_b, 0.15), rng.random() * tau),
            rng,
            mats["bark"],
            mats["twig"],
            scale=0.92,
        )
        winter_street_tree(
            root.child((6.6, ty_b + 6.0, 0.15), rng.random() * tau),
            rng,
            mats["bark"],
            mats["twig"],
            scale=0.90,
        )

    # Distant Cross-Avenue Skyline Beyond Wangda Rd (`WJ_02_facade` bottom-left vista, strictly inside ENU <= 10080 m!):
    #   - Right-center warm terracotta high-rise (`昆泰嘉瑞公寓` w691614971: lx in [-13.5, +15.0], ly in [376.0, 408.0])
    #   - Left-center light grey-white office/apartment tower (`阿里B` vista: lx in [-39.5, -10.5], ly in [408.0, 438.0])
    #   - East-bend striped office block (`嘉瑞文化中心` w860279450 flank: lx in [18.0, 46.0], ly in [374.0, 414.0])
    vista_towers = (
        (-13.5, 15.0, 376.0, 408.0, 58.0, "apt_brown", "apt_stripe_w", True),
        (-39.5, -10.5, 408.0, 438.0, 62.0, "apt_stripe_w", "posco_silver", False),
        (18.0, 46.0, 374.0, 414.0, 52.0, "apt_stripe_g", "apt_stripe_w", False),
    )
    for vx0, vx1, vy0, vy1, vh, vwk, vtk, warm_crown in vista_towers:
        vcx, vcy = 0.5 * (vx0 + vx1), 0.5 * (vy0 + vy1)
        vw, vd = vx1 - vx0, vy1 - vy0
        root.box((vcx, vcy, 0.5 * vh), (vw, vd, vh), p[vwk])
        if warm_crown:
            root.box((vcx, vcy, vh + 2.1), (vw - 0.5, vd - 0.5, 4.2), p[vtk])
            root.box((vcx, vcy, vh + 4.35), (vw + 0.3, vd + 0.3, 0.40), p[vtk])
        else:
            root.box((vcx, vcy, vh + 0.35), (vw + 0.4, vd + 0.4, 0.70), p[vtk])
        n_vc = max(4, int(vw // 4.2))
        for kc in range(n_vc):
            wx_v = vx0 + (kc + 0.5) * (vw / n_vc)
            root.box((wx_v, vy0 - 0.12, 0.5 * vh), (1.75, 0.18, vh - 2.4), p["dark_glass"][kc % 4])
            root.box((wx_v - 1.15, vy0 - 0.14, 0.5 * vh), (0.34, 0.22, vh - 1.2), p[vtk])
