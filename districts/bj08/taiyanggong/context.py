"""BJ08 C09 `taiyanggong` 80 m preview context — Taiyanggong North St (`太阳宫北街`) junction preview in `[-2, 7]`.

Strictly obeys `[-2080, 5920, -920, 7080]` (`+80 m` preview margin).
Per BJ08 instructions (`太阳宫北街主体留在邻格，仅预览可见部分`), previews the `Y = 7000 -> 7076` continuation of
Taiyanggong Middle Rd (`w1131694654`, `w1131694647`, `w1131694651`, `w1131694650`) into the Taiyanggong North St
(`太阳宫北街 w1131694653 / w23892323`, `[-1087, 7052]`) signalized intersection so `Route_01` (`[-1162, 6930]`)
has an authentic, gap-free intersection horizon ahead without placing Taiyanggong North St inside `C09` `core`.
"""
from __future__ import annotations

import math
from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.foliage import winter_street_tree
from landmark import _palette
from street import world_poly_to_local, world_scope

_CTX_CLIP = sg.box(-2076.0, 5924.0, -924.0, 7076.0)


def _w_lane(pts, w):
    return sg.LineString(pts).buffer(w * 0.5, cap_style=2, join_style=2)


def build_context(ir, root) -> None:
    p = _palette(ir)
    ws = world_scope(root)
    asphalt = ir.mat("TYG_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("TYG_Ctx_Apron", "#75726d", rough=0.85)
    line_w = ir.mat("TYG_Ctx_WhiteLine", "#dfdcd3", kind="paint", rough=0.62)
    fence_w = ir.mat("TYG_Ctx_Fence", "#e5e7e9", kind="paint", rough=0.36)
    pole_g = ir.mat("TYG_Ctx_Pole", "#b8bec4", kind="metal", rough=0.36, metal=0.55)
    sig_r = ir.mat("TYG_Ctx_SigR", "#d9322a", rough=0.32, emit=0.65)
    bark = ir.mat("TYG_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("TYG_Ctx_Twig", "#706558", rough=0.84)

    # 1. North Neighbor Cell `[-2, 7]` Preview (`Y in [7000.0, 7076.0]`): Taiyanggong Middle Rd + Taiyanggong North St Junction!
    north_box = sg.box(-1220.0, 7000.0, -980.0, 7076.0)
    n_roads_w = so.unary_union([
        _w_lane([(-1111.269, 7000.0), (-1079.72, 7043.59), (-1056.0, 7076.0)], 11.04),
        _w_lane([(-1124.427, 7000.0), (-1087.07, 7051.79), (-1069.5, 7076.0)], 10.36),
        _w_lane([(-1099.259, 7000.0), (-1072.84, 7037.10), (-1044.5, 7076.0)], 7.20),
        _w_lane([(-1136.382, 7000.0), (-1092.68, 7061.15), (-1081.8, 7076.0)], 6.40),
        # Taiyanggong North St (`太阳宫北街 w1131694653` SE arm + `w23892323` NW arm at `[-1085, 7050]`)
        _w_lane([(-1110.0, 7076.0), (-1092.68, 7061.15), (-1079.72, 7043.59), (-1042.0, 7007.5)], 18.0),
    ]).intersection(north_box)

    n_apron_w = north_box.difference(n_roads_w.buffer(0.05))
    root.extrude_shapely(world_poly_to_local(n_roads_w, _CTX_CLIP), -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(world_poly_to_local(n_apron_w, _CTX_CLIP), -0.09, 0.14, apron, top_mat=apron)

    # Continuing median fence up to Taiyanggong North St stop line (`(-1118.2, 7000.2) -> (-1094.5, 7032.8)`)
    ws.beam((-1118.2, 7000.2, 0.52), (-1094.5, 7032.8, 0.52), 0.16, 0.96, fence_w)
    # Stop line & zebra crosswalk at Taiyanggong North St south mouth (`[-1088, 7035]`, visible ahead in `Route_01`!)
    ne_yaw = math.radians(54.0)
    zc = ws.child((-1086.0, 7034.0, 0.0), ne_yaw)
    zc.box((-1.5, -5.0, 0.003), (0.45, 10.5, 0.003), line_w)
    for kz in range(8):
        zc.box((1.5, -8.5 + kz * 2.2, 0.003), (3.0, 0.8, 0.003), line_w)
    # Taiyanggong North St intersection signal mast arms (`[-1077, 7034]` & `[-1096, 7058]`)
    for sx_m, sy_m, arm_l in ((-1076.5, 7032.0, 9.0), (-1098.0, 7058.0, -9.0)):
        sm = ws.child((sx_m, sy_m, 0.15), ne_yaw)
        sm.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.4), 0.14, pole_g, 8)
        sm.beam((0.0, 0.0, 6.0), (0.0, arm_l, 6.0), 0.14, 0.16, pole_g)
        sm.box((0.0, arm_l * 0.65, 6.0), (0.28, 0.85, 0.34), sig_r)

    for idx, u_t in enumerate((0.25, 0.55, 0.85)):
        winter_street_tree(ws.child((-1105.0 + u_t * 22.0, 7002.0 + u_t * 30.0, 0.15)), Random(81200 + idx), bark, twig, scale=0.88)
        winter_street_tree(ws.child((-1132.0 + u_t * 26.0, 7002.0 + u_t * 35.0, 0.15)), Random(81210 + idx), bark, twig, scale=0.88)

    # Distant horizon towers beyond Taiyanggong North St (`strictly inside Y <= 7074, X >= -1200`!)
    ws.box((-1038.0, 7060.0, 26.0), (28.0, 22.0, 52.0), p["res_warm"])
    ws.box((-1138.0, 7062.0, 24.0), (30.0, 20.0, 48.0), p["res_pearl"])

    # 2. Southern & Cross-Street 80 m Margin Preview (`preserved` for `Main`, `Offset`, `TYG_02`)
    sy0, sy1 = -292.0, -214.5
    sym, sspan = 0.5 * (sy0 + sy1), sy1 - sy0
    root.box((4.0, sym, -0.09), (138.0, sspan, 0.14), apron)
    root.box((-2.9, sym, -0.05), (21.4, sspan, 0.10), asphalt)
    root.box((13.8, sym, -0.05), (7.2, sspan, 0.10), asphalt)
    root.box((-19.0, sym, -0.05), (6.4, sspan, 0.10), asphalt)
    root.box((-3.24, sym, 0.52), (0.14, sspan, 1.00), fence_w)
    root.box((-168.0, 120.0, -0.05), (72.0, 36.0, 0.10), asphalt)
    root.box((192.0, 120.0, -0.05), (40.0, 36.0, 0.10), asphalt)
