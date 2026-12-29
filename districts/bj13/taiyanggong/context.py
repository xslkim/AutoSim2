"""BJ13 C09 `taiyanggong` 80 m preview context — Accurate temporary preview of `C15` `太阳宫北街` junction (`C09-HK / C09-NE`:
South-Corner stepped grey podium without invented sign text, white school perimeter wall & bilateral green divider belts).
"""
from __future__ import annotations

import math
from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.foliage import winter_street_tree
from landmark import _avenue_streetwall_podium, _build_residential_slab, _palette
from street import _w_lane, world_poly_to_local, world_scope

_CTX_NORTH_CLIP = sg.box(-2076.0, 7000.02, -924.0, 7076.0)


def build_context(ir, root) -> None:
    p = _palette(ir)
    ws = world_scope(root)
    asphalt = ir.mat("TYG_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("TYG_Ctx_Apron", "#75726d", rough=0.85)
    hedge_grn = ir.mat("TYG_Ctx_Hedge", "#324428", kind="leaf", rough=0.82)
    fence_w = ir.mat("TYG_Ctx_Fence", "#e5e7e9", kind="paint", rough=0.36)
    white_paint = ir.mat("TYG_Ctx_Paint", "#e6e3da", kind="paint", rough=0.58)
    pole_m = ir.mat("TYG_Ctx_Pole", "#aeb4bc", kind="metal", rough=0.38, metal=0.55)
    sig_dk = ir.mat("TYG_Ctx_SigDk", "#23272c", rough=0.52)
    sig_red = ir.mat("TYG_Ctx_SigRed", "#d63229", rough=0.32, emit=0.65)
    wall_white = ir.mat("TYG_Ctx_SchoolWall", "#ebe9e2", rough=0.65)
    bark = ir.mat("TYG_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("TYG_Ctx_Twig", "#706558", rough=0.84)

    # 1. Temporary North Neighbor (`C15`) `太阳宫北街` Signalized Junction Preview (`Y in [7000.02, 7076.0]`, `preview_only`)
    n_road_w = so.unary_union([
        _w_lane([(-1117.8, 7000.02), (-1063.0, 7076.0)], 21.4),
        _w_lane([(-1099.26, 7000.02), (-1045.0, 7076.0)], 7.2),
        _w_lane([(-1136.38, 7000.02), (-1082.0, 7076.0)], 6.4),
        _w_lane([(-1026.5, 7000.05), (-1118.0, 7076.0)], 17.5),
    ])
    n_apron_w = sg.box(-1225.0, 7000.02, -975.0, 7074.0).difference(n_road_w.buffer(0.06))
    root.extrude_shapely(world_poly_to_local(n_road_w, _CTX_NORTH_CLIP), -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(world_poly_to_local(n_apron_w, _CTX_NORTH_CLIP), -0.08, 0.14, apron, top_mat=apron)

    ws.beam((-1117.8, 7000.2, 0.92), (-1100.8, 7023.5, 0.92), 0.08, 0.08, fence_w)
    ws.box((-1092.0, 7035.0, 0.005), (18.0, 3.2, 0.005), white_paint, math.radians(-36.0))
    sig_sc = ws.child((-1083.5, 7026.5, 0.14), math.radians(54.0))
    sig_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.6), 0.14, pole_m, 8)
    sig_sc.beam((0.0, 0.0, 6.2), (0.0, 8.8, 6.2), 0.12, 0.12, pole_m)
    sig_sc.box((0.0, 5.2, 6.2), (0.32, 0.95, 0.36), sig_dk)
    sig_sc.box((-0.18, 5.2, 6.2), (0.06, 0.22, 0.22), sig_red)

    # Preview-only South Corner stepped grey commercial podium (`C09-HK`, no fabricated store name!) & NE green belts (`C09-NE`)
    _avenue_streetwall_podium(ws, p, -1072.0, 7011.0, 22.0, 12.0, 13.5, math.radians(54.0), p["unicom_stone"], "", with_portal=False)
    ws.beam((-1065.0, 7058.0, 0.50), (-1052.0, 7075.5, 0.50), 1.35, 0.72, hedge_grn)
    ws.beam((-1080.5, 7068.0, 0.50), (-1074.5, 7075.5, 0.50), 1.35, 0.72, hedge_grn)
    ws.beam((-1089.5, 7073.5, 1.45), (-1087.0, 7075.8, 1.45), 0.32, 2.30, wall_white)

    for idx, (gx_t, gy_t) in enumerate(((-1094.0, 7012.0), (-1141.0, 7015.0), (-1058.0, 7058.0), (-1116.0, 7062.0))):
        winter_street_tree(ws.child((gx_t, gy_t, 0.14)), Random(81200 + idx), bark, twig, scale=0.90)

    _build_residential_slab(ws, p, -1178.0, -1148.0, 7042.0, 7068.0, 64.0, 20, p["res_cream"], p["res_trim"], variant=0)
    _build_residential_slab(ws, p, -1072.0, -1042.0, 7004.0, 7018.0, 72.0, 23, p["res_orange"], p["res_trim"], variant=1)

    # 2. Southern & Cross-Street 80 m Margin Preview (`preserved`)
    sy0, sy1 = -292.0, -214.5
    sym, sspan = 0.5 * (sy0 + sy1), sy1 - sy0
    root.box((4.0, sym, -0.09), (138.0, sspan, 0.14), apron)
    root.box((-2.9, sym, -0.05), (21.4, sspan, 0.10), asphalt)
    root.box((13.8, sym, -0.05), (7.2, sspan, 0.10), asphalt)
    root.box((-19.0, sym, -0.05), (6.4, sspan, 0.10), asphalt)
    root.box((-3.24, sym, 0.52), (0.14, sspan, 1.00), fence_w)
    root.box((-168.0, 120.0, -0.05), (72.0, 36.0, 0.10), asphalt)
    root.box((192.0, 120.0, -0.05), (40.0, 36.0, 0.10), asphalt)
    _build_residential_slab(root, p, -56.0, -24.0, -268.0, -240.0, 46.0, 14, p["res_cream"], p["res_trim"], variant=0)
    _build_residential_slab(root, p, 24.0, 58.0, -266.0, -238.0, 44.0, 13, p["res_warm"], p["res_slate"], variant=1)
