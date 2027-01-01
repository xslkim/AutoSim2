"""Layers 3 & 4 of Greater Hepingli (`BeijingHepingli`, `rev_03_polish`) 5-Layer Reconstruction:
- Layer 3: Continuous Ground Roads, North Moat Canal, Ditan Evergreen Pine/Cypress + Broadleaf Forest,
  North 3rd Ring Heping West Bridge -- Heping East Bridge Cantilevered Box-Girder Viaduct
  (3D `和平西桥` / `和平东桥` plaques, expressway green directional signs, yellow-black multi-column piers,
  under-bridge white arch-top fenced parking, NO false glass sound barriers), Dark-Red Bike Lanes,
  Camera-Cleared (`>= 4.95m`) Beijing White U-Top Guardrails, Overhead Blue Directional Gantries,
  and Dense 1.1m Whitewashed Sophora Street Trees (`fine_branches=True` near cameras, restored along
  Tianfengli `HPL-03`, South Gateway `HPL-07`, and full dual-side summer canopies at `HPL-01`).
- Layer 4: 100% 4-Sided Fenestrated Urban Fabric & Soviet Red-Brick Pitched-Roof Ministry Courtyards
  with Neighborhood 1F Retail Signboards & Residential AC Outdoor Units.
"""

from __future__ import annotations

import math
from random import Random
from typing import Any, Dict, List

import shapely as s

from beijing_assets import foliage
from ir_model import DistrictIR, triangulate_shapely_polygon
from hepingli_polish.master_builder.arch_helpers import (
    add_ac_unit,
    add_beijing_arch_guardrail,
    is_cam_clear_xy,
    load_street_camera_eyes,
    min_cam_dist_xy,
    signboard_3d,
)
from hepingli_polish.master_builder.bev_plan import MASTER_BOUNDS


def make_street_and_fabric_palette(ir: DistrictIR) -> Dict[str, int]:
    p: Dict[str, int] = {}
    p["ground"] = ir.mat("HPL_urban_ground_plaster", "#646862", kind="paver", rough=0.88)
    p["sidewalk"] = ir.mat("HPL_sidewalk_pavers", "#8e8b84", kind="paver", rough=0.80)
    p["curb"] = ir.mat("HPL_granite_curb", "#a8a59d", kind="stone", rough=0.72)
    p["asphalt"] = ir.mat("HPL_road_asphalt", "#33373e", kind="asphalt", rough=0.82)
    p["bike_red"] = ir.mat("HPL_bike_lane_red_asphalt", "#7c3833", kind="asphalt", rough=0.78)
    p["park_grass"] = ir.mat("HPL_park_grass", "#415938", rough=0.86)
    p["water_canal"] = ir.mat("HPL_moat_water", "#2b4f4d", rough=0.14, metal=0.10)

    # Markings, Beijing white guardrails, traffic signs, and bridge concrete (zero #ffffff!)
    p["line_white"] = ir.mat("HPL_lane_white", "#e6e4de", rough=0.58)
    p["line_yellow"] = ir.mat("HPL_lane_yellow", "#deb035", rough=0.58)
    p["guardrail_white"] = ir.mat("HPL_guardrail_white_metal", "#e7eaee", kind="metal", rough=0.34, metal=0.28)
    p["guardrail_foot"] = ir.mat("HPL_guardrail_cast_foot", "#2b2e33", rough=0.72)
    p["fence_black"] = ir.mat("HPL_fence_black_metal", "#272a2e", kind="metal", rough=0.46, metal=0.62)
    p["sign_blue"] = ir.mat("HPL_traffic_sign_blue", "#1b4e96", rough=0.36, emit=0.35)
    p["sign_green_exp"] = ir.mat("HPL_expressway_sign_green", "#1b6b46", rough=0.36, emit=0.34)
    p["sign_ivory"] = ir.mat("HPL_sign_text_ivory", "#ebe8e0", rough=0.38, emit=0.35)
    p["pole_silver"] = ir.mat("HPL_pole_galv_metal", "#9fa7b0", kind="metal", rough=0.38, metal=0.70)
    p["bridge_conc"] = ir.mat("HPL_viaduct_warm_concrete", "#a4a29b", kind="concrete", rough=0.76)
    p["bridge_soffit"] = ir.mat("HPL_viaduct_soffit_concrete", "#828482", kind="concrete", rough=0.80)
    p["hazard_yellow"] = ir.mat("HPL_pier_hazard_yellow", "#e3b124", rough=0.46)
    p["hazard_black"] = ir.mat("HPL_pier_hazard_black", "#232528", rough=0.56)
    p["banner_red"] = ir.mat("HPL_civic_banner_red", "#b52822", rough=0.52)

    # 1.1m Whitewashed Sophora & Ditan Evergreen Pines
    p["bark"] = ir.mat("HPL_sophora_bark", "#4c433a", rough=0.88)
    p["twig_winter"] = ir.mat("HPL_sophora_twig", "#554b41", rough=0.85)
    p["trunk_whitewash"] = ir.mat("HPL_trunk_lime_whitewash", "#e6e4de", rough=0.82)
    p["leaf0"] = ir.mat("HPL_leaf_summer_0", "#3f5932", rough=0.74)
    p["leaf1"] = ir.mat("HPL_leaf_summer_1", "#4f6b3e", rough=0.72)
    p["pine_dark"] = ir.mat("HPL_cypress_pine_dark", "#263d2b", rough=0.78)
    p["pine_mid"] = ir.mat("HPL_cypress_pine_mid", "#314d36", rough=0.76)

    # Fabric Architectural Materials + Translucent Glass
    p["curtain_glass"] = ir.mat("HPL_fabric_curtain_glass", "#486378", kind="curtain_glass", rough=0.09, metal=0.18)
    p["window_glass"] = ir.mat("HPL_fabric_clear_glass", "#42596b", kind="glass", rough=0.10, metal=0.12)
    p["storefront_glass"] = ir.mat("HPL_fabric_storefront_glass", "#547080", kind="storefront_glass", rough=0.08, metal=0.08)
    p["blind_warm"] = ir.mat("HPL_fabric_blind_warm", "#d4cbbd", rough=0.78)
    p["blind_cool"] = ir.mat("HPL_fabric_blind_cool", "#bec8d1", rough=0.78)
    p["shop_lit"] = ir.mat("HPL_fabric_shop_lit", "#f2dfb9", rough=0.38, emit=0.78)

    p["soviet_brick"] = ir.mat("HPL_fab_soviet_red_brick", "#8f4739", kind="brick", rough=0.82)
    p["soviet_plaster"] = ir.mat("HPL_fab_soviet_warm_plaster", "#c2a596", kind="plaster", rough=0.78)
    p["soviet_roof"] = ir.mat("HPL_fab_soviet_red_roof", "#7b3c33", rough=0.74)
    p["cornice_white"] = ir.mat("HPL_fab_white_plaster", "#e0ddd5", kind="plaster", rough=0.72)
    p["plaster_cream"] = ir.mat("HPL_fab_cream_plaster", "#c7bea9", kind="plaster", rough=0.78)
    p["plaster_grey"] = ir.mat("HPL_fab_grey_plaster", "#9a9b98", kind="plaster", rough=0.80)
    p["apt_terracotta"] = ir.mat("HPL_fab_terracotta_brick", "#9b5646", kind="brick", rough=0.80)
    p["office_granite"] = ir.mat("HPL_fab_office_granite", "#b3afa6", kind="stone", rough=0.56)
    p["plinth_stone"] = ir.mat("HPL_fab_plinth_granite", "#5a5c5f", kind="stone", rough=0.76)
    p["roof_conc"] = ir.mat("HPL_fab_roof_concrete", "#787a7d", kind="concrete", rough=0.84)
    p["shop_sign_red"] = ir.mat("HPL_fab_shop_red", "#a82d26", rough=0.45, emit=0.38)
    p["shop_sign_gold"] = ir.mat("HPL_fab_shop_gold", "#cf962b", rough=0.42, emit=0.40)
    p["shop_sign_blue"] = ir.mat("HPL_fab_shop_blue", "#23538f", rough=0.44, emit=0.38)
    p["shop_sign_green"] = ir.mat("HPL_fab_shop_green", "#246e49", rough=0.44, emit=0.38)
    p["ac_body"] = ir.mat("HPL_fab_ac_offwhite", "#dbd7cf", rough=0.62)
    p["ac_grille"] = ir.mat("HPL_fab_ac_grille", "#31343a", rough=0.55)
    return p


def _paint_poly(batch: Any, poly: Any, z: float, mat: int) -> None:
    for part in s.get_parts(poly):
        if part.geom_type == "Polygon" and part.area > 0.2:
            xy, faces, _ = triangulate_shapely_polygon(part)
            if len(faces):
                batch.mesh([(float(x), float(y), z) for x, y in xy], faces.tolist(), mat)


def _box_xy(b: Any, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    b.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)), (max(0.04, x1 - x0), max(0.04, y1 - y0), max(0.04, z1 - z0)), mat)


def _tube(b: Any, pts: list, r: float, mat: int, sides: int = 6) -> None:
    for p1, p2 in zip(pts[:-1], pts[1:]):
        b.cylinder(p1, p2, r, mat, segments=sides)


def _plant_compact_park_conifer(b: Any, rng: Random, cx: float, cy: float, h: float, rad: float, bark: int, pine_mats: List[int]) -> None:
    """Efficient 4-tier layered conifer for deep park interiors (>115m from street cameras, ~110 faces vs 8.3k)."""
    b.cylinder((cx, cy, 0.0), (cx, cy, h * 0.45), 0.16, bark, segments=6)
    for tier in range(4):
        t = tier / 4.0
        z0 = h * (0.18 + 0.19 * tier)
        z1 = min(h, z0 + h * 0.30)
        r0 = rad * (1.0 - 0.58 * t)
        b.cylinder((cx, cy, z0), (cx, cy, z1), r0, pine_mats[tier % len(pine_mats)], segments=7, r2=0.12)


def build_continuous_ground_roads_and_parks(
    ir: DistrictIR,
    p: Dict[str, int],
    roads: List[Dict[str, Any]],
    parks: List[s.Polygon],
    waterways: List[s.Polygon],
) -> None:
    b = ir.batch("hepingli_ground_and_roads")
    x0, y0, x1, y1 = MASTER_BOUNDS
    _box_xy(b, x0 - 120.0, y0 - 120.0, x1 + 120.0, y1 + 120.0, -0.40, -0.04, p["ground"])

    if parks:
        _paint_poly(b, s.union_all(parks), -0.015, p["park_grass"])
    _box_xy(b, -4350.0, 4410.0, -3767.5, 4995.0, -0.03, 0.01, p["park_grass"])

    if waterways:
        _paint_poly(b, s.union_all(waterways), -0.01, p["water_canal"])
    _box_xy(b, -4780.0, 4196.0, -2720.0, 4222.0, -0.35, -0.02, p["water_canal"])

    ground_polys = [r["geom"].buffer(r["half_w"], cap_style="flat", join_style="mitre") for r in roads if not r["bridge"]]
    if ground_polys:
        road_union = s.union_all(ground_polys)
        sw_ring = road_union.buffer(4.5).difference(road_union)
        _paint_poly(b, sw_ring, 0.04, p["sidewalk"])
        _paint_poly(b, road_union, 0.02, p["asphalt"])

    # Dedicated Dark-Red Bike Lanes (`暗红色非机动车道`)
    for bx0, bx1 in ((-3800.5, -3797.0), (-3773.2, -3769.8)):
        _box_xy(b, bx0, 5280.0, bx1, 6320.0, 0.01, 0.032, p["bike_red"])
    for bx0, bx1 in ((-3767.2, -3763.8), (-3742.5, -3739.2)):
        _box_xy(b, bx0, 4560.0, bx1, 5025.0, 0.01, 0.032, p["bike_red"])
    _box_xy(b, -3650.0, 6344.6, -2920.0, 6347.6, 0.01, 0.034, p["bike_red"])
    _box_xy(b, -3650.0, 6339.8, -3246.0, 6344.6, 0.01, 0.075, p["sidewalk"])
    _box_xy(b, -3218.0, 6339.8, -2920.0, 6344.6, 0.01, 0.075, p["sidewalk"])


def build_north_3rd_ring_bridges_and_streetscapes(ir: DistrictIR, p: Dict[str, int]) -> None:
    b = ir.batch("hepingli_bridges_and_furniture")
    rng = Random("Hepingli-Bridges-Furniture-2026-Rev03")

    # ------------------------------------------------------------------
    # 1. North 3rd Ring Continuous Elevated Box-Girder Viaduct (`和平西桥 — 和平东桥`, `X=[-4350..-2820]`)
    # ------------------------------------------------------------------
    def ring3_yc(x_val: float) -> float:
        t = max(0.0, min(1.0, (x_val - (-4050.0)) / 950.0))
        return 6352.0 + t * 24.5

    n_seg = 48
    xs = [-4320.0 + i * (1500.0 / n_seg) for i in range(n_seg + 1)]
    half_deck = 12.6
    half_soffit = 9.8
    z_soffit = 5.05
    z_wing_tip = 5.95
    z_deck = 6.55
    z_parapet = 7.55

    for x_a, x_b in zip(xs[:-1], xs[1:]):
        ya, yb = ring3_yc(x_a), ring3_yc(x_b)
        b.quad((x_a, ya - half_deck, z_deck), (x_b, yb - half_deck, z_deck), (x_b, yb + half_deck, z_deck), (x_a, ya + half_deck, z_deck), p["asphalt"])
        b.quad((x_a, ya + half_soffit, z_soffit), (x_b, yb + half_soffit, z_soffit), (x_b, yb - half_soffit, z_soffit), (x_a, ya - half_soffit, z_soffit), p["bridge_soffit"])
        b.quad((x_a, ya - half_soffit, z_soffit), (x_b, yb - half_soffit, z_soffit), (x_b, yb - half_deck, z_wing_tip), (x_a, ya - half_deck, z_wing_tip), p["bridge_conc"])
        b.quad((x_b, yb + half_soffit, z_soffit), (x_a, ya + half_soffit, z_soffit), (x_a, ya + half_deck, z_wing_tip), (x_b, yb + half_deck, z_wing_tip), p["bridge_conc"])
        for side_s in (-1.0, 1.0):
            ys_a, ys_b = ya + side_s * half_deck, yb + side_s * half_deck
            if side_s < 0:
                b.quad((x_a, ys_a, z_wing_tip), (x_b, ys_b, z_wing_tip), (x_b, ys_b, z_parapet), (x_a, ys_a, z_parapet), p["bridge_conc"])
            else:
                b.quad((x_b, ys_b, z_wing_tip), (x_a, ys_a, z_wing_tip), (x_a, ys_a, z_parapet), (x_b, ys_b, z_parapet), p["bridge_conc"])
            _tube(b, [(x_a, ys_a, z_parapet + 0.16), (x_b, ys_b, z_parapet + 0.16)], 0.045, p["pole_silver"], sides=6)
            _tube(b, [(x_a, ys_a, z_parapet + 0.34), (x_b, ys_b, z_parapet + 0.34)], 0.045, p["pole_silver"], sides=6)
        _tube(b, [(x_a, ya - half_deck + 1.1, z_wing_tip - 0.32), (x_b, yb - half_deck + 1.1, z_wing_tip - 0.32)], 0.11, p["pole_silver"], sides=6)

    # Multi-column piers with Yellow-Black reflective hazard stripes
    for px in range(-4290, -2840, 32):
        if -3831.0 < px < -3801.0 or -3245.0 < px < -3219.0:
            continue
        yc = ring3_yc(float(px))
        is_main_pier = abs(px - (-3833.0)) < 18.0 or abs(px - (-3799.0)) < 18.0 or abs(px - (-3248.0)) < 22.0
        for dy_p in (-7.2, 0.0, 7.2):
            if not is_cam_clear_xy(float(px), yc + dy_p, 4.95):
                continue
            _box_xy(b, px - 0.65, yc + dy_p - 0.65, px + 0.65, yc + dy_p + 0.65, 0.0, z_soffit, p["bridge_conc"])
            if is_main_pier:
                for st_i in range(5):
                    sz0 = 0.35 + st_i * 0.42
                    m_hz = p["hazard_yellow"] if st_i % 2 == 0 else p["hazard_black"]
                    _box_xy(b, px - 0.69, yc + dy_p - 0.69, px + 0.69, yc + dy_p + 0.69, sz0, sz0 + 0.21, m_hz)
        _box_xy(b, px - 0.85, yc - 8.6, px + 0.85, yc + 8.6, z_soffit - 0.85, z_soffit, p["bridge_soffit"])

    # Blue 3D Bridge Name Plaques (`和平西桥` at `X=-3816`, `和平东桥` at `X=-3232`) + Expressway Green Directional Signs!
    for bx_plq, b_title in ((-3816.0, "和平西桥"), (-3232.0, "和平东桥")):
        yc_plq = ring3_yc(bx_plq)
        for side_s in (-1.0, 1.0):
            signboard_3d(
                b,
                (bx_plq, yc_plq + side_s * (half_deck + 0.10), 6.80),
                (0.0, side_s),
                5.4,
                1.15,
                p["sign_blue"],
                p["guardrail_white"],
                b_title,
                p["sign_ivory"],
                depth=0.14,
            )
            signboard_3d(
                b,
                (bx_plq + 4.6, yc_plq + side_s * (half_deck + 0.10), 6.80),
                (0.0, side_s),
                1.25,
                1.05,
                p["sign_blue"],
                p["guardrail_white"],
                "4.5m",
                p["sign_ivory"],
                depth=0.12,
            )

    # North 3rd Ring Expressway Green Directional Gantry Signs (`绿底白字三环主路指路牌`)
    for gx_e, g_txt, g_sub in (
        (-3848.0, "北三环东路  三元桥  京承高速 →", "← 安贞桥  马甸桥"),
        (-3268.0, "太阳宫桥  三元桥  首都机场 →", "和平里东街  和平东桥出口 ↗"),
    ):
        gy_e = ring3_yc(gx_e)
        _tube(b, [(gx_e, gy_e - half_deck + 0.2, z_parapet), (gx_e, gy_e - half_deck + 0.2, z_parapet + 5.2)], 0.16, p["pole_silver"], sides=8)
        _tube(b, [(gx_e, gy_e - half_deck + 0.2, z_parapet + 4.9), (gx_e, gy_e - 2.0, z_parapet + 4.9)], 0.12, p["pole_silver"], sides=6)
        signboard_3d(
            b,
            (gx_e - 0.15, gy_e - 7.2, z_parapet + 4.85),
            (-1.0, 0.0),
            7.8,
            2.35,
            p["sign_green_exp"],
            p["guardrail_white"],
            g_txt,
            p["sign_ivory"],
            subtext=g_sub,
            sub_mat=p["sign_ivory"],
            depth=0.16,
        )

    # Under-bridge White Arch-Top Fence Parking & Civic Red Banner along North 3rd Ring East (`HPL-10-F/R`)
    add_beijing_arch_guardrail(
        b, (-3620.0, ring3_yc(-3620.0) - 9.5), (-3254.0, ring3_yc(-3254.0) - 9.5),
        p["guardrail_white"], p["guardrail_foot"], detailed=True, height=1.55,
    )
    yc_ban = ring3_yc(-3282.0) - 9.60
    signboard_3d(b, (-3283.0, yc_ban, 1.02), (0.0, -1.0), 14.0, 0.85, p["banner_red"], p["sign_ivory"], "文明交通  礼让行人  平安北京", p["sign_ivory"], depth=0.08)
    add_beijing_arch_guardrail(
        b, (-3216.0, 6341.3), (-3150.0, 6341.3),
        p["guardrail_white"], p["guardrail_foot"], detailed=True, height=1.65,
    )

    # ------------------------------------------------------------------
    # 2. Camera-Cleared (`>= 4.95m`) Beijing White Arch Guardrails, Lane Markings & Overhead Signs
    # ------------------------------------------------------------------
    def gr(xa: float, ya: float, xb: float, yb: float, nose: bool = False, det: bool = True) -> None:
        add_beijing_arch_guardrail(
            b, (xa, ya), (xb, yb),
            p["guardrail_white"], p["guardrail_foot"],
            sign_mat=p["sign_blue"], pole_mat=p["pole_silver"],
            nose_sign_end=nose, detailed=det,
        )

    # Hepingli West St central & bike-lane white guardrails (aligned to true lane dividers & >5m clear of all cameras!)
    gr(-3781.2, 5060.0, -3781.2, 5232.0, nose=True)    # South of HPL-01 crossroad (`eye.x=-3774.6`, dist=6.6m!)
    gr(-3786.5, 5545.0, -3783.2, 5286.0, nose=True)    # North of HPL-01 crossroad (`HPL-01-R` foreground, dist=7.2m!)
    gr(-3794.0, 5592.0, -3818.2, 6312.0, nose=True)    # South of Heping West Bridge (`HPL-09-F eye.x=-3812.2`, dist=6.0m!)
    # Tianfengli Mall roadside white bike-lane guardrail (`HPL-03-F/R`)
    gr(-3802.2, 5592.0, -3808.2, 5684.0, nose=False)
    # Ditan East Gate median guardrails stopping cleanly outside the plaza intersection (`HPL-06-F eye=(-3753.6, 4661.2)`)
    gr(-3759.6, 4560.0, -3759.2, 4652.0, nose=True)
    gr(-3756.5, 4706.0, -3775.0, 5025.0, nose=False)
    # Ditan East Gate west sidewalk white pedestrian guardrail (`HPL-06-F/R` anchor2!)
    gr(-3766.0, 4699.5, -3770.5, 4785.0, nose=False)
    gr(-3765.5, 4600.0, -3766.0, 4668.0, nose=False)
    # South Gateway (`HPL-07-F/R`) central & bike-lane guardrails on true median/curb (`>5.5m` from eyes!)
    gr(-3981.5, 4260.0, -3951.5, 4355.0, nose=False)   # True center median east of `HPL-07-F` (`-3958.5, 4335.9`)
    gr(-3989.5, 4256.0, -3978.5, 4352.0, nose=False)   # West bike-lane white guardrail in front of Jindingxuan/TANGO/12F!
    # Dongdan Market West Auxiliary Rd guardrail (`HPL-02-F/R`)
    gr(-3795.4, 5052.0, -3797.5, 5128.0, nose=False)
    # Hepingli North St central guardrails (`HPL-04`, `HPL-05`) & auxiliary island guardrail (`HPL-05-R`)
    gr(-3755.0, 5264.5, -3238.0, 5274.5, nose=False)
    gr(-4620.0, 5252.5, -3805.0, 5256.5, nose=False, det=False)
    gr(-4260.0, 5236.5, -4130.0, 5238.5, nose=False)   # Hospital south aux separator guardrail (`HPL-05-R`)
    # Hepingli Middle St (`HPL-HO1-S` natural corridor — clipped cleanly >=4.95m around camera)
    gr(-4120.0, 5044.5, -3788.0, 5044.5, nose=False)
    # Andingmenwai Ave central guardrail (`HPL-08-F/R`)
    gr(-4664.2, 4320.0, -4664.2, 5180.0, nose=False, det=False)
    gr(-4651.5, 4410.0, -4651.5, 4548.0, nose=False)   # East bike-lane white guardrail in front of COFCO Plaza!

    # White dashed lane markings & zebra crosswalks
    for y_cw, x_c in ((5238.0, -3781.0), (5280.0, -3783.0), (5575.0, -3790.0), (4684.0, -3755.0), (6324.0, -3815.0), (6390.0, -3821.0)):
        for k_s in range(-5, 6):
            _box_xy(b, x_c + k_s * 1.8 - 0.45, y_cw - 2.2, x_c + k_s * 1.8 + 0.45, y_cw + 2.2, 0.01, 0.036, p["line_white"])
    for lane_dx in (-6.6, -3.3, 0.0, 3.3, 6.6):
        for y_d in range(5070, 5232, 9):
            _box_xy(b, -3777.0 + lane_dx - 0.08, float(y_d), -3777.0 + lane_dx + 0.08, float(y_d) + 4.2, 0.01, 0.035, p["line_white"])
        for y_d in range(6210, 6318, 9):
            _box_xy(b, -3811.5 + lane_dx - 0.08, float(y_d), -3811.5 + lane_dx + 0.08, float(y_d) + 4.2, 0.01, 0.035, p["line_white"])

    # Overhead Blue Multi-Lane Directional Gantries with 3D Street Names
    def add_cantilever_sign(px: float, py: float, arm_dx: float, arm_dy: float, txt: str, sub: str, sign_w: float = 4.6) -> None:
        if not is_cam_clear_xy(px, py, 5.2):
            return
        _tube(b, [(px, py, 0.0), (px, py, 6.45)], 0.16, p["pole_silver"], sides=8)
        tx, ty = px + arm_dx, py + arm_dy
        _tube(b, [(px, py, 6.15), (tx, ty, 6.15)], 0.11, p["pole_silver"], sides=6)
        mx, my = px + 0.58 * arm_dx, py + 0.58 * arm_dy
        L = max(0.5, math.hypot(arm_dx, arm_dy))
        ux, uy = arm_dx / L, arm_dy / L
        nx, ny = -uy, ux
        for side in (1.0, -1.0):
            signboard_3d(
                b,
                (mx + nx * side * 0.06, my + ny * side * 0.06, 6.10),
                (nx * side, ny * side),
                sign_w,
                1.95,
                p["sign_blue"],
                p["guardrail_white"],
                txt,
                p["sign_ivory"],
                subtext=sub,
                sub_mat=p["sign_ivory"],
                depth=0.10,
            )

    add_cantilever_sign(-3766.5, 5228.0, -11.5, 0.0, "↑ 北三环  和平西桥", "← 和平里北街 →", sign_w=4.4)
    add_cantilever_sign(-3797.5, 5668.0, 10.5, 0.0, "↑ 地坛公园  雍和宫", "← 青年沟路 →", sign_w=4.8)
    add_cantilever_sign(-3318.0, 5261.0, 0.0, 9.5, "↑ 和平里东街  北三环", "← 和平西桥  东直门 →", sign_w=4.8)
    add_cantilever_sign(-3246.0, 6343.0, 0.0, 9.0, "↑ 三元桥  京承高速", "和平里东街 ↘", sign_w=4.0)

    # Avenue streetlights (camera-cleared)
    for y_lt in range(4260, 6310, 32):
        xc = -3783.0 if y_lt > 5040 else (-3756.0 if y_lt > 4620 else -3970.0)
        for sx_l in (-13.8, 13.8):
            lx = xc + sx_l
            if is_cam_clear_xy(lx, float(y_lt), 5.2):
                _tube(b, [(lx, float(y_lt), 0.0), (lx, float(y_lt), 9.6), (xc + sx_l * 0.78, float(y_lt), 10.4)], 0.10, p["pole_silver"], sides=6)
    for x_lt in range(-3620, -2920, 30):
        if is_cam_clear_xy(float(x_lt), 6344.2, 5.2):
            _tube(b, [(float(x_lt), 6344.2, 0.0), (float(x_lt), 6344.2, 9.8), (float(x_lt), 6347.2, 10.5)], 0.11, p["pole_silver"], sides=6)

    # ------------------------------------------------------------------
    # 3. Botanical Foliage (1.1m Whitewashed Sophora + Ditan Cypresses, budgeted cleanly!)
    # ------------------------------------------------------------------
    leaf_mats = [p["leaf0"], p["leaf1"]]

    def plant_whitewashed_sophora(tx: float, ty: float, summer: bool, sc: float = 0.92) -> None:
        d_cam = min_cam_dist_xy(tx, ty)
        if d_cam < 8.4:
            return
        if d_cam > 165.0:
            # Lightweight BEV street-tree representation (>165m from street cameras, visible from 3D BEV cameras!)
            _tube(b, [(tx, ty, 0.0), (tx, ty, 1.12)], 0.18 * sc, p["trunk_whitewash"], sides=6)
            _tube(b, [(tx, ty, 1.12), (tx, ty, 3.2 * sc)], 0.14 * sc, p["bark"], sides=6)
            if summer:
                b.cylinder((tx, ty, 2.8 * sc), (tx, ty, 6.6 * sc), 2.3 * sc, p["leaf0"], segments=7, r2=0.8 * sc)
            return
        sc_tree = b.child((tx, ty, 0.0), rng.uniform(0.0, 2.0 * math.pi))
        if summer:
            _tube(b, [(tx, ty, 0.0), (tx, ty, 1.14)], 0.195 * sc, p["trunk_whitewash"], sides=8)
            foliage.summer_sophora(sc_tree, rng, p["bark"], p["twig_winter"], leaf_mats, scale=sc, distant=(d_cam > 58.0))
        else:
            foliage.winter_street_tree(
                sc_tree, rng, p["bark"], p["twig_winter"],
                scale=sc, fine_branches=(d_cam <= 48.0), lime=p["trunk_whitewash"],
            )

    # A) HPL-01 Crossroad dense summer Sophora canopy on BOTH sides (`Y=[5160..5355]`, `9.5m` spacing!)
    for y_tr in range(5162, 5356, 10):
        if 5236 <= y_tr <= 5274:
            continue  # Keep intersection open
        for lx_tr in (-3798.2, -3765.8):
            if 5272 <= y_tr <= 5283 and lx_tr < -3780:
                continue  # Leave Exit A2 portal clear
            plant_whitewashed_sophora(lx_tr, float(y_tr), summer=True, sc=rng.uniform(0.92, 1.10))

    # B) Hepingli West St Winter Avenue Trees (`Y=[4570..5155]` & `Y=[5365..6290]`, INCLUDING Tianfengli Mall roadside!)
    for y_tr in range(4570, 6290, 12):
        if 5158 <= y_tr <= 5360:
            continue
        xc = -3786.0 if y_tr > 5360 else (-3783.0 if y_tr > 5040 else -3756.0)
        if y_tr > 5580:
            # North of Qingniangou Rd (including Tianfengli Mall `Y=[5595..5680]`!):
            # roadside curb trees along `-3805.2` (in front of Tianfengli forecourt!) and `-3774.5` (east curb)
            w_tx = -3805.5 - max(0.0, (y_tr - 5600.0) * 0.025)
            e_tx = -3775.0 - max(0.0, (y_tr - 5600.0) * 0.025)
            # Leave narrow driveway entrances at `Y=5602` & `Y=5668` open
            if not (5598 <= y_tr <= 5605 or 5665 <= y_tr <= 5673):
                plant_whitewashed_sophora(w_tx, float(y_tr), summer=False, sc=rng.uniform(0.88, 1.04))
            plant_whitewashed_sophora(e_tx, float(y_tr), summer=False, sc=rng.uniform(0.86, 1.02))
        else:
            for dx_tr in (-15.0, 15.0):
                if 4668 <= y_tr <= 4700 and dx_tr < 0:
                    continue  # Keep Ditan East Gate plaza & Pailou open
                plant_whitewashed_sophora(xc + dx_tr, float(y_tr), summer=False, sc=rng.uniform(0.86, 1.02))

    # C) South Gateway (`HPL-07-F/R`, `Y=[4248..4365]`): Dense winter whitewashed street trees in front of Jindingxuan, TANGO & 12F Residential!
    for idx_s, y_tr in enumerate(range(4250, 4364, 9)):
        t_s = (y_tr - 4250.0) / 114.0
        w_curb_x = -3990.5 + t_s * 10.5
        e_curb_x = -3956.0 + t_s * 12.0
        if not (4297 <= y_tr <= 4304 or 4332 <= y_tr <= 4340):  # Keep TANGO & Jindingxuan main portals framed, not blocked
            plant_whitewashed_sophora(w_curb_x, float(y_tr), summer=False, sc=rng.uniform(0.86, 1.00))
        if idx_s % 2 == 0:
            plant_whitewashed_sophora(e_curb_x, float(y_tr), summer=False, sc=0.88)

    # D) Dongdan Market West Auxiliary sidewalk trees (`HPL-02-F/R`) & Andingmenwai COFCO Plaza tree array (`HPL-08-F/R`)
    for y_tr in range(5058, 5132, 9):
        plant_whitewashed_sophora(-3800.4, float(y_tr), summer=False, sc=0.84)
    for y_tr in range(4414, 4542, 10):
        plant_whitewashed_sophora(-4649.5, float(y_tr), summer=False, sc=0.88)
        if y_tr % 20 == 4:
            plant_whitewashed_sophora(-4636.5, float(y_tr), summer=False, sc=0.82)

    # E) Hepingli North St (`HPL-04` & `HPL-05`) & Hepingli Middle St (`HPL-HO1-S`) winter 1.1m whitewashed Sophora trees
    for x_tr in range(-4560, -3230, 11):
        if -3805 < x_tr < -3760 or -4208 < x_tr < -4190 or -3322 < x_tr < -3307:
            continue
        plant_whitewashed_sophora(float(x_tr), 5283.4 if x_tr > -3770 else 5268.5, summer=False, sc=0.90)
        plant_whitewashed_sophora(float(x_tr), 5249.5 if x_tr > -3770 else 5233.2, summer=False, sc=0.88)
    for x_tr in range(-4080, -3788, 11):
        plant_whitewashed_sophora(float(x_tr), 5050.2, summer=False, sc=0.86)
        plant_whitewashed_sophora(float(x_tr), 5033.8, summer=False, sc=0.86)

    # F) Ditan Outer Park Belt Evergreen Cypresses + Winter Park Trees (Full high-detail near `HPL-06`/`HO2`, compact deeper inside!)
    pine_mats = [p["pine_dark"], p["pine_mid"]]

    def plant_park_cypress(cx_t: float, cy_t: float, h_t: float = 9.5, rad_t: float = 2.2) -> None:
        d_c = min_cam_dist_xy(cx_t, cy_t)
        if d_c < 8.4:
            return
        if d_c <= 68.0:
            sc_cyp = b.child((cx_t, cy_t, 0.0), rng.uniform(0.0, 2.0 * math.pi))
            foliage.evergreen_cypress(sc_cyp, rng, p["bark"], pine_mats, height=h_t, radius=min(2.25, rad_t * 0.80))
        else:
            _plant_compact_park_conifer(b, rng, cx_t, cy_t, h_t, min(2.4, rad_t * 0.82), p["bark"], pine_mats)

    for py_c in range(4445, 4965, 10):
        for px_c in (-3773.0, -3782.0, -3793.0, -3806.0, -3820.0):
            if 4668 <= py_c <= 4702 and px_c > -3815.0:
                continue
            plant_park_cypress(
                px_c + rng.uniform(-2.0, 2.0),
                float(py_c) + rng.uniform(-2.0, 2.0),
                h_t=rng.uniform(8.4, 12.6),
                rad_t=rng.uniform(2.2, 3.1),
            )
        # Mix tall winter broadleaf park trees along the outer Ditan belt (`Pano_HPL_06_F` realistic park canopy!)
        if py_c % 20 == 5 and not (4668 <= py_c <= 4702):
            plant_whitewashed_sophora(-3777.5, float(py_c), summer=False, sc=1.02)

    for hx_j in (-4214.0, -4209.0, -4196.0, -4190.5, -4183.5):
        plant_park_cypress(hx_j, 5218.5, h_t=10.5, rad_t=2.1)


def _add_pitched_roof_poly(b: Any, poly: s.Polygon, z_eave: float, rise: float, roof_mat: int, gable_mat: int, cornice_mat: int) -> None:
    rect = poly.minimum_rotated_rectangle
    coords = list(rect.exterior.coords)[:4]
    if len(coords) < 4:
        return
    d01 = math.hypot(coords[1][0] - coords[0][0], coords[1][1] - coords[0][1])
    d12 = math.hypot(coords[2][0] - coords[1][0], coords[2][1] - coords[1][1])
    if d01 < d12:
        coords = [coords[1], coords[2], coords[3], coords[0]]
        d01, d12 = d12, d01
    if d01 < 6.0 or d12 < 4.5 or d12 > 26.0:
        return
    p0, p1, p2, p3 = coords
    b.quad((p0[0], p0[1], z_eave + 0.12), (p1[0], p1[1], z_eave + 0.12), (p2[0], p2[1], z_eave + 0.12), (p3[0], p3[1], z_eave + 0.12), cornice_mat)
    r0 = (0.5 * (p0[0] + p3[0]), 0.5 * (p0[1] + p3[1]), z_eave + rise)
    r1 = (0.5 * (p1[0] + p2[0]), 0.5 * (p1[1] + p2[1]), z_eave + rise)
    v = [
        (p0[0], p0[1], z_eave + 0.12),
        (p1[0], p1[1], z_eave + 0.12),
        (p2[0], p2[1], z_eave + 0.12),
        (p3[0], p3[1], z_eave + 0.12),
        r0,
        r1,
    ]
    b.mesh(v, [(0, 1, 5, 4), (2, 3, 4, 5)], roof_mat)
    b.mesh(v, [(3, 0, 4), (1, 2, 5)], gable_mat)


SHOP_NAMES = (
    "北京稻香村",
    "同仁堂大药房",
    "中国工商银行",
    "便民果蔬超市",
    "老北京炸酱面",
    "中国建设银行",
    "好邻居便利店",
    "链家地产",
)


def build_all_hepingli_fabric_buildings(ir: DistrictIR, p: Dict[str, int], buildings: List[Dict[str, Any]]) -> Dict[str, int]:
    b_cor = ir.batch("hepingli_corridor_buildings")
    b_fab = ir.batch("hepingli_fabric_buildings")

    style_map = {
        "soviet_red_pitched": (p["soviet_plaster"], p["soviet_brick"], p["cornice_white"]),
        "soviet_brick_flat": (p["soviet_brick"], p["soviet_brick"], p["cornice_white"]),
        "red_white_apt": (p["apt_terracotta"], p["cornice_white"], p["cornice_white"]),
        "warm_plaster_retail": (p["plaster_cream"], p["apt_terracotta"], p["cornice_white"]),
        "grey_plaster_slab": (p["plaster_grey"], p["plaster_grey"], p["cornice_white"]),
        "modern_highrise": (p["plaster_cream"], p["office_granite"], p["cornice_white"]),
        "stone_office": (p["office_granite"], p["office_granite"], p["plinth_stone"]),
        "white_clinic": (p["cornice_white"], p["cornice_white"], p["plinth_stone"]),
    }
    sign_mats = [p["shop_sign_red"], p["shop_sign_gold"], p["shop_sign_blue"], p["shop_sign_green"]]

    n_cor = 0
    n_fab = 0
    for bldg in buildings:
        poly: s.Polygon = s.geometry.polygon.orient(bldg["poly"], sign=1.0)
        c_pt = poly.centroid
        if min_cam_dist_xy(c_pt.x, c_pt.y) < 48.0:
            # Ensure zero building wall ever intrudes within 5.1m of any street camera eye
            for _, cx_e, cy_e, _ in load_street_camera_eyes():
                if abs(c_pt.x - cx_e) < 60.0 and abs(c_pt.y - cy_e) < 60.0:
                    cam_disk = s.Point(cx_e, cy_e).buffer(5.15)
                    if poly.intersects(cam_disk):
                        diff_p = poly.difference(cam_disk)
                        parts_p = [pt for pt in s.get_parts(diff_p) if pt.geom_type == "Polygon" and pt.area > 20.0]
                        if not parts_p:
                            poly = None
                            break
                        poly = s.geometry.polygon.orient(max(parts_p, key=lambda g_p: g_p.area), sign=1.0)
            if poly is None:
                continue
        h_m = float(bldg["height_m"])
        lv = max(1, int(bldg["levels"]))
        is_cor = bldg["tier"] == "corridor"
        d_bldg_cam = min_cam_dist_xy(c_pt.x, c_pt.y)
        near_cam = d_bldg_cam <= 95.0
        detail_bays = is_cor and d_bldg_cam <= 135.0
        batch = b_cor if is_cor else b_fab
        if is_cor:
            n_cor += 1
        else:
            n_fab += 1

        wall_m, gable_m, trim_m = style_map.get(bldg["style"], (p["plaster_cream"], p["plaster_cream"], p["cornice_white"]))
        ring = list(poly.exterior.coords)
        floor_h = h_m / lv
        has_retail = is_cor and lv >= 3 and bldg["style"] in ("warm_plaster_retail", "red_white_apt", "stone_office")

        for idx_e, ((ax, ay), (bx, by)) in enumerate(zip(ring[:-1], ring[1:])):
            seg_len = math.hypot(bx - ax, by - ay)
            if seg_len < 0.8:
                continue
            em = wall_m if seg_len >= 16.0 else gable_m
            batch.quad((ax, ay, 0.0), (bx, by, 0.0), (bx, by, 1.05), (ax, ay, 1.05), p["plinth_stone"])
            batch.quad((ax, ay, 1.05), (bx, by, 1.05), (bx, by, h_m), (ax, ay, h_m), em)

            if seg_len >= 4.2 and lv >= 2:
                ux, uy = (bx - ax) / seg_len, (by - ay) / seg_len
                nx, ny = uy, -ux
                bay_w = 3.2 if bldg["style"] != "stone_office" else 2.4
                n_bays = max(1, int(seg_len // bay_w))
                step = seg_len / n_bays

                if has_retail and seg_len >= 10.0:
                    s_hash = idx_e + int(abs(ax * 0.7 + ay * 0.3))
                    sm = sign_mats[s_hash % len(sign_mats)]
                    sx0, sy0 = ax + ux * 0.8 + nx * 0.08, ay + uy * 0.8 + ny * 0.08
                    sx1, sy1 = bx - ux * 0.8 + nx * 0.08, by - uy * 0.8 + ny * 0.08
                    batch.quad((sx0, sy0, 0.25), (sx1, sy1, 0.25), (sx1, sy1, 3.15), (sx0, sy0, 3.15), p["storefront_glass"])
                    ix0, iy0 = ax + ux * 0.9 - nx * 0.25, ay + uy * 0.9 - ny * 0.25
                    ix1, iy1 = bx - ux * 0.9 - nx * 0.25, by - uy * 0.9 - ny * 0.25
                    batch.quad((ix0, iy0, 0.30), (ix1, iy1, 0.30), (ix1, iy1, 3.05), (ix0, iy0, 3.05), p["shop_lit"])
                    if near_cam and seg_len >= 14.0:
                        n_sh = min(3, max(1, int(seg_len // 11.0)))
                        sh_w = (seg_len - 2.0) / n_sh
                        for sh_i in range(n_sh):
                            u_mid = 1.0 + (sh_i + 0.5) * sh_w
                            scx, scy = ax + ux * u_mid, ay + uy * u_mid
                            sh_mat = sign_mats[(s_hash + sh_i) % len(sign_mats)]
                            sh_txt = SHOP_NAMES[(s_hash + sh_i * 3) % len(SHOP_NAMES)]
                            signboard_3d(
                                batch, (scx, scy, 3.55), (nx, ny),
                                min(8.8, sh_w - 0.6), 0.74, sh_mat, p["cornice_white"],
                                sh_txt, p["sign_ivory"], depth=0.12,
                            )
                    else:
                        batch.quad(
                            (sx0 + nx * 0.06, sy0 + ny * 0.06, 3.15),
                            (sx1 + nx * 0.06, sy1 + ny * 0.06, 3.15),
                            (sx1 + nx * 0.06, sy1 + ny * 0.06, 3.85),
                            (sx0 + nx * 0.06, sy0 + ny * 0.06, 3.85),
                            sm,
                        )

                start_lv = 1 if has_retail else 0
                if detail_bays:
                    for fl_i in range(start_lv, lv):
                        wz0 = fl_i * floor_h + 0.85
                        wz1 = min(h_m - 0.35, (fl_i + 1) * floor_h - 0.38)
                        if wz1 - wz0 < 0.65:
                            continue
                        bm = p["blind_warm"] if fl_i % 2 == 0 else p["blind_cool"]
                        for k in range(n_bays):
                            u0, u1 = (k + 0.18) * step, (k + 0.82) * step
                            p0x, p0y = ax + ux * u0 + nx * 0.05, ay + uy * u0 + ny * 0.05
                            p1x, p1y = ax + ux * u1 + nx * 0.05, ay + uy * u1 + ny * 0.05
                            batch.quad((p0x, p0y, wz0), (p1x, p1y, wz0), (p1x, p1y, wz1), (p0x, p0y, wz1), p["window_glass"])
                            batch.quad((p0x - nx * 0.03, p0y - ny * 0.03, wz0), (p1x - nx * 0.03, p1y - ny * 0.03, wz0), (p1x - nx * 0.03, p1y - ny * 0.03, wz1), (p0x - nx * 0.03, p0y - ny * 0.03, wz1), bm)
                            batch.quad((p0x + nx * 0.08, p0y + ny * 0.08, wz0 - 0.14), (p1x + nx * 0.08, p1y + ny * 0.08, wz0 - 0.14), (p1x + nx * 0.08, p1y + ny * 0.08, wz0), (p0x + nx * 0.08, p0y + ny * 0.08, wz0), trim_m)
                            if near_cam and lv <= 8 and (fl_i + k) % 4 == 1 and k < n_bays - 1:
                                ac_u = (k + 0.93) * step
                                add_ac_unit(batch, ax + ux * ac_u, ay + uy * ac_u, wz0 + 0.45, (nx, ny), p["ac_body"], p["ac_grille"])
                else:
                    for fl_i in range(start_lv, lv):
                        wz0 = fl_i * floor_h + 0.90
                        wz1 = min(h_m - 0.35, (fl_i + 1) * floor_h - 0.42)
                        if wz1 - wz0 < 0.65:
                            continue
                        p0x, p0y = ax + ux * 0.6 + nx * 0.04, ay + uy * 0.6 + ny * 0.04
                        p1x, p1y = bx - ux * 0.6 + nx * 0.04, by - uy * 0.6 + ny * 0.04
                        batch.quad((p0x, p0y, wz0), (p1x, p1y, wz0), (p1x, p1y, wz1), (p0x, p0y, wz1), p["curtain_glass"])

        _paint_poly(batch, poly, h_m, p["roof_conc"])
        if bldg.get("pitched"):
            _add_pitched_roof_poly(batch, poly, h_m, 2.45, p["soviet_roof"], gable_m, p["cornice_white"])

    return {"corridor_built": n_cor, "fabric_built": n_fab}
