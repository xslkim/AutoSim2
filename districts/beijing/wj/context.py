"""Preview-only 80 m margin surroundings for Wangjing Xiyuan Zone 4 & Futong West St (`wj`).

Strictly obeys `[-80, 8920, 1080, 10080]` (`bounds_xy_m = [0, 9000, 1000, 10000]` + `read_margin_m = 80`):
  1. Futong West St NE Corridor Continuation (`X_world in [999.5, 1077.5]`, `u in [45..158]` ahead of `Ref_WJ_04_bikelane`):
     - Continues the dedicated auxiliary bikeway, Futong West St main carriageway, white median/service
       guardrails, granite sidewalks, clipped hedge, compound fence, lush summer `summer_sophora` green
       tunnel, distant cyclists/cars, and the upper-right distant Wangjing Yuan beige residential tower
       (`u in [19, 49], v in [-35, -19]`, `X_world in [1002, 1024]`) without closing the corridor.
  2. Wangjing St SE Continuation (`ly in [-165, -71]`, `X_world in [960, 1076]`) & Hongchang Rd NE Branch Continuation:
     - Continues Wangjing St SE behind `Offset` toward Futong West St and extends Hongchang Rd NE
       (`ly in [162, 176], lx in [54, 118]`) with opposing residential massing & winter street trees,
       never blocking road axes or duplicating Wangjing SOHO.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import hedge_fringe, summer_sophora, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette
from landmark import _palette, _residential_tower
from street import FT_ORIGIN, FT_YAW, _white_bike_guardrail


def _futong_west_ne_continuation(ir, root, p):
    """Continue Futong West St NE (`heading = 40.55 deg`) across X_world = 1000..1077 m for `Ref_WJ_04_bikelane`."""
    ft = root.child(FT_ORIGIN, FT_YAW)
    rng = Random(202605)

    asphalt = ir.mat("WJ_Ctx_Asphalt", "#4f5257", kind="asphalt", rough=0.84)
    line_w = ir.mat("WJ_Ctx_WhiteLine", "#dcd9ce", kind="paint", rough=0.63)
    paver = ir.mat("WJ_Ctx_Paver", "#8d8983", rough=0.81)
    curb = ir.mat("WJ_Ctx_Curb", "#86827c", rough=0.77)
    white_rail = ir.mat("WJ_Ctx_WhiteRail", "#e4e7e9", kind="paint", rough=0.35, metal=0.16)
    rail_shoe = ir.mat("WJ_Ctx_RailShoe", "#46494c", kind="metal", rough=0.55, metal=0.46)
    bark = ir.mat("WJ_Ctx_Bark", "#554c42", rough=0.89)
    twig = ir.mat("WJ_Ctx_Twig", "#494239", rough=0.85)
    summer_leaves = tuple(
        ir.mat(f"WJ_Ctx_SumLeaf_{i}", c, kind="leaf", rough=0.72)
        for i, c in enumerate(("#335526", "#446c2f", "#568238", "#699644"))
    )

    def ctx_ft_box(u0: float, u1: float, v0: float, v1: float, z0: float, z1: float, m: int) -> None:
        va, vb = min(v0, v1), max(v0, v1)
        # Keep X_world <= 1076.5 m (3.5 m buffer inside 1080.0 m margin!)
        u_cap = (1076.5 - 964.9 + 0.759839 * va) / 0.650111
        ua, ub = min(u0, u1), min(u_cap, max(u0, u1))
        if ub - ua < 0.1 or vb - va < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        ft.box(((ua + ub) * 0.5, (va + vb) * 0.5, (z0 + z1) * 0.5), (ub - ua, vb - va, abs(z1 - z0)), m)

    # Seamless continuation from core's diagonal clip (`u ~ 37..58`) out to `X_world ~ 1076 m` (`u ~ 145..175`)
    ctx_ft_box(55.0, 178.0, 5.80, 24.50, -0.06, 0.0, asphalt)
    ctx_ft_box(51.5, 172.0, 2.15, 5.80, -0.04, 0.150, paver)
    ctx_ft_box(44.5, 162.0, -4.85, 2.15, -0.06, 0.0, asphalt)
    ctx_ft_box(36.5, 152.0, -11.50, -4.85, -0.04, 0.150, paver)
    ctx_ft_box(10.0, 128.0, -37.00, -11.50, -0.08, 0.140, curb)
    ctx_ft_box(86.0, 205.0, 24.50, 55.00, -0.08, 0.140, curb)

    # Lane dashes & white median guardrail continuation
    _white_bike_guardrail(ft, 15.55, 65.0, 172.0, white_rail, rail_shoe, along_x=True)
    _white_bike_guardrail(ft, 5.65, 54.0, 168.0, white_rail, rail_shoe, along_x=True)
    ud = 48.0
    while ud + 2.4 <= 156.0:
        ctx_ft_box(ud, ud + 2.4, -0.17, -0.03, 0.0, 0.0035, line_w)
        ud += 6.2

    # Continuation of right-side clipped hedge & compound fence (`u in [35.5, 140.0]`)
    ctx_ft_box(35.5, 142.0, -9.55, -8.75, 0.15, 1.10, p["hedge_dark"])
    hedge_fringe(
        ft.child((138.0, -9.15, 0.41), math.pi),
        rng,
        p["hedge_twig"],
        (p["hedge_dark"], p["hedge_mid"], p["hedge_top"]),
        102.0,
        0.80,
        0.70,
    )
    ctx_ft_box(35.5, 142.0, -10.20, -9.90, 0.15, 0.70, p["compound_wall"])
    for up_f in range(38, 140, 5):
        ft.box((float(up_f), -10.05, 1.18), (0.66, 0.60, 2.04), p["tower_tan_dk"])

    # Lush summer Sophora canopy tunnel continuing down Futong West St (`distant=True` to keep poly count lean!)
    for idx, tu in enumerate(range(42, 142, 11)):
        summer_sophora(ft.child((float(tu), -5.85, 0.15)), Random(92100 + idx), bark, twig, summer_leaves, scale=0.98, distant=True)
    for idx, tu in enumerate(range(60, 156, 12)):
        summer_sophora(ft.child((float(tu), 3.55, 0.15)), Random(92150 + idx), bark, twig, summer_leaves, scale=1.00, distant=True)

    # Upper-right Wangjing Yuan beige high-rise residential towers rising above the summer canopy (`WJ_04_bikelane` top-right!)
    # At u in [19, 49], v in [-35, -19]: X_world in [1002, 1024] <= 1076 m!
    _residential_tower(ft, p, 19.0, 49.0, -35.0, -19.0, 48.5, "tower_tan", "tower_tan_dk", face_plus_x=False, seed=311)
    _residential_tower(ft, p, 58.0, 88.0, -35.5, -19.5, 45.0, "tower_ivory", "tower_trim", face_plus_x=False, seed=312)
    # Distant left-side residential tower across Futong West St (`u in [102, 134], v in [32, 49]`, X_world <= 1030 m!)
    _residential_tower(ft, p, 102.0, 134.0, 32.0, 49.0, 42.0, "tower_ivory", "tower_trim", face_plus_x=False, seed=313)

    # Distant bikeway cyclists & parked cars so the green tunnel reads alive all the way to the vanishing point
    tm = traffic_palette(ir, prefix="WJ_CtxT_")
    car(ft.child((52.0, -3.52, 0.0), 0.0), tm, tm["charcoal_car"], tall=False)
    car(ft.child((68.0, -3.52, 0.0), 0.0), tm, tm["pearl"], tall=True)
    cycle(ft.child((54.0, 0.35, 0.0), 0.0), tm, tm["blue"], electric=False, rider=tm["cotton"], summer=True)


def _wangjing_st_se_and_ne_surroundings(ir, root, p):
    """Continue Wangjing St SE (`ly in [-162, -71]`, `X_world <= 1075 m`) & Hongchang Rd NE (`lx in [54, 118]`)."""
    asphalt = ir.mat("WJ_Ctx_Asphalt", "#4f5257", kind="asphalt", rough=0.84)
    gold = ir.mat("WJ_Ctx_Gold", "#d8a436", kind="paint", rough=0.60)
    line_w = ir.mat("WJ_Ctx_WhiteLine", "#dcd9ce", kind="paint", rough=0.63)
    apron = ir.mat("WJ_Ctx_Apron", "#78756f", rough=0.84)
    bark = ir.mat("WJ_Ctx_Bark", "#554c42", rough=0.89)
    twig = ir.mat("WJ_Ctx_Twig", "#494239", rough=0.85)
    rng = Random(202606)

    # 1. SE Wangjing St continuation (`ly in [-158.0, -71.0]`): at lx = +14.0, ly = -158.0 -> X_world = 1039.4 <= 1080!
    root.box((-3.0, -114.5, -0.06), (23.0, 87.0, 0.12), asphalt)
    for dx_y in (-5.22, -4.98):
        root.box((dx_y, -114.5, 0.003), (0.14, 86.0, 0.003), gold)
    for lx_l in (-8.50, -1.70, 1.70, 5.20):
        root.box((lx_l, -114.5, 0.003), (0.12, 86.0, 0.003), line_w)
    root.box((-44.0, -114.5, 0.0), (59.0, 87.0, 0.28), apron)
    root.box((24.0, -114.5, 0.0), (31.0, 87.0, 0.28), apron)

    for idx, ty in enumerate(range(-150, -74, 14)):
        winter_street_tree(root.child((-15.75, float(ty), 0.15)), rng, bark, twig, scale=0.92)
        winter_street_tree(root.child((9.55, float(ty), 0.15)), rng, bark, twig, scale=0.92)

    # Opposing SE residential blocks along Wangjing St (X_world <= 1068 m!)
    _residential_tower(root, p, -60.0, -36.0, -126.0, -94.0, 46.0, "tower_white", "tower_trim", face_plus_x=True, seed=401)
    _residential_tower(root, p, 19.5, 39.5, -96.0, -64.0, 42.0, "tower_tan", "tower_tan_dk", face_plus_x=False, seed=402)

    # 2. Hongchang Rd NE T-junction branch continuation (`lx in [54.5, 118.0], ly in [162.0, 176.0]`, X_world <= 860, Y_world <= 9865!)
    root.box((86.25, 169.0, -0.06), (63.5, 14.0, 0.12), asphalt)
    root.box((86.25, 146.0, 0.0), (63.5, 32.0, 0.28), apron)
    root.box((86.25, 192.0, 0.0), (63.5, 32.0, 0.28), apron)
    for tx_h in range(60, 114, 14):
        winter_street_tree(root.child((float(tx_h), 160.5, 0.15)), rng, bark, twig, scale=0.90)
        winter_street_tree(root.child((float(tx_h), 177.5, 0.15)), rng, bark, twig, scale=0.90)
    _residential_tower(root, p, 64.0, 98.0, 128.0, 152.0, 38.0, "tower_tan", "tower_tan_dk", face_plus_x=False, seed=403)


def build_context(ir, root):
    """Assemble preview-only 80 m margin surroundings for `wj` (`Wangjing St` & `Futong West St`)."""
    p = _palette(ir)
    _futong_west_ne_continuation(ir, root, p)
    _wangjing_st_se_and_ne_surroundings(ir, root, p)
