"""Preview-only 80 m margin surroundings for Guangshun North St & Wangjing Huacai Center (`wj-huacai`).

Strictly obeys `[-80, 9920, 1080, 11080]` (`bounds_xy_m = [0, 10000, 1000, 11000]` + `read_margin_m = 80`):
  In local coordinates (`wx = 399.2 + ly`, `wy = 10947.9 - lx`):
  - `lx in [-132.1, +1027.9]` (`lx >= -129.0` keeps `wy <= 11076.9 <= 11080.0`!)
  - `ly in [-479.2, +680.8]`

Continues:
  1. Northern Guangshun North St Corridor (`lx in [-128.5, -50.0]`, across `Y = 11000 m` toward Wangjing Beilu /
     望京北路 intersection, `WJ_03_facade` left & `C08-R` left-horizon!):
     - Both carriageways, blue-grey median barrier wall & trimmed winter hedge (`foliage.hedge_fringe`),
       outer greenbelt & service lane, winter street trees (`winter_street_tree`), white twin-arm avenue lamps,
       the sunlit ivory/terracotta office/commercial blocks north of Huacai (`WJ_03_facade` far-left), and the
       coral-pink & cream high-rise residential towers on the NW side of Guangshun North St (`C08-R` left!).
  2. Southern Guangshun North St Continuation (`lx in [+202.5, +276.0]`, receding south in `C08-F`!) &
     Eastern Cross-Street / Donghuwan Continuation (`ly in [+232.5, +305.0]`), keeping all road corridors open
     and never duplicating Wangjing Huacai Center.
"""

from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from landmark import _build_fenestrated_block, _palette
from env_traffic import _curved_avenue_lamp


def _north_guangshun_corridor(ir, root, p, mats):
    """Continue Guangshun North St 78 m northward (`lx in [-128.5, -50.0]`, `Y_world in [10997.9, 11076.4]`)."""
    rng = Random(202681)
    x0, x1 = -128.5, -50.0
    xm, span = 0.5 * (x0 + x1), x1 - x0

    # West & East carriageways + East service lane + flanking aprons
    root.box((xm, -3.80, -0.05), (span, 16.40, 0.10), mats["asphalt"])
    root.box((xm, 14.40, -0.05), (span, 13.60, 0.10), mats["asphalt"])
    root.box((xm, 26.80, -0.05), (span, 5.60, 0.10), mats["asphalt"])
    root.box((xm, -28.0, 0.0), (span, 24.0, 0.28), mats["apron"])
    root.box((xm, 68.0, 0.0), (span, 76.8, 0.28), mats["apron"])

    # Lane lines & yellow bus-lane continuation
    for dy_l in (-8.0, -4.4, -0.8, 11.2, 14.5):
        for kd in range(8):
            xd = x0 + 3.0 + kd * 9.4
            if xd + 3.8 <= x1:
                root.box((xd + 1.9, dy_l, 0.003), (3.8, 0.14, 0.003), mats["line_w"])
    for kb in range(10):
        xb = x0 + 2.0 + kb * 7.6
        if xb + 3.6 <= x1:
            root.box((xb + 1.8, 17.75, 0.003), (3.6, 0.15, 0.003), mats["line_y"])

    # Median blue-grey barrier wall + trimmed winter hedge (`ly in [4.40, 7.34]`)
    root.box((xm, 4.66, 0.24), (span, 0.52, 0.50), mats["median_blue"])
    root.box((xm, 6.14, 0.56), (span, 1.80, 0.78), mats["hedge_mats"][0])
    hedge_fringe(root.child((x0, 6.14, 0.19), 0.0), rng, mats["twig"], mats["hedge_mats"], span, 1.85, 0.80)

    # Outer roadside greenbelt hedge (`ly = 22.9`)
    root.box((xm, 22.9, 0.58), (span - 4.0, 1.45, 0.84), mats["hedge_mats"][0])

    # Winter street trees & white twin-arm avenue lamps along northern corridor
    for idx, tx in enumerate(range(-122, -52, 13)):
        winter_street_tree(root.child((float(tx), 6.14, 0.19)), Random(95010 + idx), mats["bark"], mats["twig"], scale=0.68)
        winter_street_tree(root.child((float(tx), 22.9, 0.18)), Random(95030 + idx), mats["bark"], mats["twig"], scale=0.92)
        winter_street_tree(root.child((float(tx), -13.6, 0.15)), Random(95050 + idx), mats["bark"], mats["twig"], scale=0.92)
    for lx_n in (-112.0, -76.0):
        _curved_avenue_lamp(root, mats["white_pole"], mats["dark_trim"], mats["lamp_emit"], lx_n, 21.8, z0=0.15)
        _curved_avenue_lamp(root, mats["white_pole"], mats["dark_trim"], mats["lamp_emit"], lx_n, -12.8, z0=0.15)

    # NE Side (Left of `WJ_03_facade` & north of Huacai): Sunlit Warm-Ivory Classical Block & Mid-Rise Office Slabs
    _build_fenestrated_block(
        root, p, -86.0, -50.2, 52.0, 96.0, 21.5,
        p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=6, n_cols_x=6, n_cols_y=7, faces=("-Y", "+X"),
    )
    _build_fenestrated_block(
        root, p, -124.0, -92.0, 48.0, 92.0, 32.0,
        p["ctx_slate"], p["hc_portal_trim"], p["ctx_glass"],
        n_floors=9, n_cols_x=6, n_cols_y=6, faces=("-Y", "+X"),
    )
    for idx, px_p in enumerate((-56.0, -64.0, -72.0)):
        evergreen_cypress(root.child((px_p, 34.0, 0.15)), Random(95080 + idx), mats["bark"], mats["pine_mats"], height=7.2, radius=1.5)

    # NW Side across Guangshun North St (`C08-R` left skyline!): Stepped Coral-Pink & Cream High-Rise Residential Towers!
    _build_fenestrated_block(
        root, p, -88.0, -54.0, -44.0, -18.0, 38.0,
        p["ctx_coral"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=12, n_cols_x=6, n_cols_y=4, faces=("+Y", "+X"),
    )
    _build_fenestrated_block(
        root, p, -126.0, -94.0, -46.0, -18.5, 41.0,
        p["ctx_coral"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=13, n_cols_x=6, n_cols_y=4, faces=("+Y", "+X"),
    )


def _south_and_east_surroundings(ir, root, p, mats):
    """Continue Guangshun North St southward (`lx in [202.5, 276.0]`) & E-W Cross-Street eastward (`ly in [232.5, 302.0]`)."""
    # 1. Southern Guangshun North St continuation (`C08-F` far-right receding skyline!)
    sx0, sx1 = 202.5, 276.0
    sxm, sspan = 0.5 * (sx0 + sx1), sx1 - sx0
    root.box((sxm, -3.80, -0.05), (sspan, 16.40, 0.10), mats["asphalt"])
    root.box((sxm, 14.40, -0.05), (sspan, 13.60, 0.10), mats["asphalt"])
    root.box((sxm, 4.66, 0.24), (sspan, 0.52, 0.50), mats["median_blue"])
    root.box((sxm, 6.14, 0.56), (sspan, 1.80, 0.78), mats["hedge_mats"][0])
    root.box((sxm, 62.0, 0.0), (sspan, 80.0, 0.28), mats["apron"])
    for idx, tx in enumerate(range(208, 272, 14)):
        winter_street_tree(root.child((float(tx), 22.9, 0.18)), Random(95110 + idx), mats["bark"], mats["twig"], scale=0.94)
    _build_fenestrated_block(
        root, p, 210.0, 258.0, 44.0, 88.0, 36.0,
        p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=11, n_cols_x=6, n_cols_y=5, faces=("-Y", "-X"),
    )

    # 2. Eastern E-W Cross-Street continuation (`ly in [232.5, 302.0]`, keeping canyon open to winter sky!)
    root.box((15.5, 267.25, -0.05), (8.4, 69.5, 0.10), mats["asphalt"])
    root.box((-18.0, 267.25, 0.0), (58.0, 69.5, 0.28), mats["apron"])
    root.box((58.0, 267.25, 0.0), (76.0, 69.5, 0.28), mats["apron"])
    _build_fenestrated_block(
        root, p, -36.0, 8.0, 240.0, 286.0, 24.0,
        p["ctx_warm_grey"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=7, n_cols_x=6, n_cols_y=6, faces=("-Y", "+X"),
    )
    _build_fenestrated_block(
        root, p, 24.0, 72.0, 240.0, 288.0, 32.0,
        p["ctx_terracotta"], p["dh_tan_band"], p["dh_slot_glass"],
        n_floors=10, n_cols_x=6, n_cols_y=6, faces=("-Y", "-X"),
    )


def build_context(ir, root):
    """Assemble preview-only 80 m margin surroundings for `wj-huacai`."""
    p = _palette(ir)
    mats = {
        "asphalt": ir.mat("WJH_Ctx_Asphalt", "#4d5055", kind="asphalt", rough=0.84),
        "apron": ir.mat("WJH_Ctx_Apron", "#78756f", rough=0.84),
        "line_w": ir.mat("WJH_Ctx_WhiteLine", "#e0ddd3", kind="paint", rough=0.62),
        "line_y": ir.mat("WJH_Ctx_YellowLine", "#d6a434", kind="paint", rough=0.60),
        "median_blue": ir.mat("WJH_Ctx_MedianBlue", "#263e47", rough=0.62),
        "white_pole": ir.mat("WJH_Ctx_WhitePole", "#eaede8", kind="paint", rough=0.30, metal=0.20),
        "dark_trim": ir.mat("WJH_Ctx_DarkTrim", "#292e34", kind="metal", rough=0.44, metal=0.48),
        "lamp_emit": ir.mat("WJH_Ctx_Lamp", "#f7efd8", rough=0.25, emit=0.75),
        "bark": ir.mat("WJH_Ctx_Bark", "#5a5146", rough=0.88),
        "twig": ir.mat("WJH_Ctx_Twig", "#6f6456", rough=0.84),
        "hedge_mats": (
            ir.mat("WJH_Ctx_Hedge0", "#25341f", kind="leaf", rough=0.84),
            ir.mat("WJH_Ctx_Hedge1", "#324428", kind="leaf", rough=0.80),
            ir.mat("WJH_Ctx_Hedge2", "#3f5532", kind="leaf", rough=0.78),
        ),
        "pine_mats": (
            ir.mat("WJH_Ctx_Pine0", "#1f3023", kind="leaf", rough=0.82),
            ir.mat("WJH_Ctx_Pine1", "#2a3f2d", kind="leaf", rough=0.79),
            ir.mat("WJH_Ctx_Pine2", "#364f36", kind="leaf", rough=0.76),
        ),
    }
    _north_guangshun_corridor(ir, root, p, mats)
    _south_and_east_surroundings(ir, root, p, mats)
