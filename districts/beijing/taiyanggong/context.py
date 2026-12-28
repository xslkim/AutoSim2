"""Preview-only 80 m margin surroundings for BJ06 C09 `taiyanggong`.

Strictly obeys extended bounds `[-2080, 5920, -920, 7080]` (`[-2000, 6000, -1000, 7000]` + 80 m).
Continues Taiyanggong Middle Rd NE (`ly in [305.5, 422.0]`) with distant horizon residential towers
and SW (`ly in [-295.0, -214.5]`) without crossing outside the 80 m margin.
"""
from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from landmark import _build_residential_slab, _palette


def build_context(ir, root) -> None:
    p = _palette(ir)
    asphalt = ir.mat("TYG_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("TYG_Ctx_Apron", "#75726d", rough=0.85)
    line_w = ir.mat("TYG_Ctx_WhiteLine", "#dfdCD3", kind="paint", rough=0.62)
    hedge = ir.mat("TYG_Ctx_Hedge", "#2a3822", kind="leaf", rough=0.82)
    fence_w = ir.mat("TYG_Ctx_Fence", "#e5e7e9", kind="paint", rough=0.36)
    bark = ir.mat("TYG_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("TYG_Ctx_Twig", "#706558", rough=0.84)

    # 1. NE Avenue Continuation (`ly in [305.5, 420.0], lx in [-56.0, +92.0]`)
    # At `(lx=+92, ly=+420)`: wx = -1370.8 + 71.9 + 262.0 = -1036.9 <= -920; wy = 6653.1 - 57.4 + 328.2 = 6923.9 <= 7080
    # At `(lx=-56, ly=+420)`: wy = 6653.1 + 34.9 + 328.2 = 7016.2 <= 7080!
    ny0, ny1 = 305.5, 420.0
    nym, nspan = 0.5 * (ny0 + ny1), ny1 - ny0
    root.box((-2.9, nym, -0.05), (21.4, nspan, 0.10), asphalt)
    root.box((13.8, nym, -0.05), (7.2, nspan, 0.10), asphalt)
    root.box((-19.0, nym, -0.05), (6.4, nspan, 0.10), asphalt)
    root.box((54.0, nym, -0.05), (72.0, nspan, 0.16), apron)
    root.box((-40.0, nym, -0.05), (34.0, nspan, 0.16), apron)
    root.box((-3.24, nym, 0.52), (0.14, nspan, 1.00), fence_w)
    root.box((9.00, nym, 0.52), (1.70, nspan, 0.80), hedge)
    root.box((-14.70, nym, 0.52), (1.60, nspan, 0.80), hedge)
    for kd in range(11):
        yd = ny0 + 3.0 + kd * 10.0
        if yd + 4.0 <= ny1:
            root.box((0.52, yd + 2.0, 0.003), (0.14, 4.0, 0.003), line_w)
            root.box((4.16, yd + 2.0, 0.003), (0.14, 4.0, 0.003), line_w)

    for idx, ty in enumerate(range(316, 414, 20)):
        winter_street_tree(root.child((9.00, float(ty), 0.16)), Random(61200 + idx), bark, twig, scale=0.88)
        winter_street_tree(root.child((-14.70, float(ty), 0.16)), Random(61220 + idx), bark, twig, scale=0.88)

    # Distant horizon towers framing the vanishing point of `TYG_02_axis`
    _build_residential_slab(root, p, 28.0, 66.0, 326.0, 362.0, 74.0, 24, p["res_cream"], p["res_slate"])
    _build_residential_slab(root, p, -56.0, -26.0, 338.0, 376.0, 62.0, 20, p["res_warm"], p["res_trim"])

    # 2. SW Avenue Continuation behind camera (`ly in [-292.0, -214.5]`)
    sy0, sy1 = -292.0, -214.5
    sym, sspan = 0.5 * (sy0 + sy1), sy1 - sy0
    root.box((-2.9, sym, -0.05), (21.4, sspan, 0.10), asphalt)
    root.box((13.8, sym, -0.05), (7.2, sspan, 0.10), asphalt)
    root.box((-19.0, sym, -0.05), (6.4, sspan, 0.10), asphalt)
    root.box((48.0, sym, -0.05), (60.0, sspan, 0.16), apron)
    root.box((-44.0, sym, -0.05), (42.0, sspan, 0.16), apron)
    root.box((-3.24, sym, 0.52), (0.14, sspan, 1.00), fence_w)

    # 3. Taiyanggong South St NW/SE Crossroad Extensions (`ly in [102.0, 138.0]`)
    root.box((-168.0, 120.0, -0.05), (72.0, 36.0, 0.10), asphalt)
    root.box((192.0, 120.0, -0.05), (40.0, 36.0, 0.10), asphalt)
