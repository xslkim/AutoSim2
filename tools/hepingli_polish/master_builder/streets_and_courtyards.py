"""Layers 3 & 4 of Greater Hepingli (`BeijingHepingli`) 5-Layer Reconstruction:
- Layer 3: Continuous Ground Roads, North Moat Canal, Ditan Evergreen Pine/Cypress Forest,
  North 3rd Ring Heping West Bridge -- Heping East Bridge Cantilevered Box-Girder Viaduct
  (yellow-black multi-column piers, blue bridge plaques, under-bridge white arch-top fenced parking,
  NO false glass sound barriers!), Dark-Red Dedicated Bike Lanes, Beijing White Guardrails,
  Overhead Directional Signs, L-Frame Traffic Signals, and 1.1m Whitewashed Sophora Street Trees!
- Layer 4: 100% 4-Sided Fenestrated Urban Fabric & Soviet Red-Brick Pitched-Roof Ministry Courtyards.
"""

from __future__ import annotations

import math
from random import Random
from typing import Any, Dict, List

import shapely as s

from beijing_assets import foliage
from ir_model import DistrictIR, triangulate_shapely_polygon
from hepingli_polish.master_builder.bev_plan import MASTER_BOUNDS


def make_street_and_fabric_palette(ir: DistrictIR) -> Dict[str, int]:
    p: Dict[str, int] = {}
    p["ground"] = ir.mat("HPL_urban_ground_plaster", "#646862", rough=0.88)
    p["sidewalk"] = ir.mat("HPL_sidewalk_pavers", "#8e8b84", rough=0.80)
    p["curb"] = ir.mat("HPL_granite_curb", "#a8a59d", rough=0.72)
    p["asphalt"] = ir.mat("HPL_road_asphalt", "#353940", kind="asphalt", rough=0.82)
    p["bike_red"] = ir.mat("HPL_bike_lane_red_asphalt", "#7c3833", kind="asphalt", rough=0.78)
    p["park_grass"] = ir.mat("HPL_park_grass", "#415938", rough=0.86)
    p["water_canal"] = ir.mat("HPL_moat_water", "#2b4f4d", rough=0.14, metal=0.10)

    # Markings, Beijing white guardrails, traffic signs, and bridge concrete
    p["line_white"] = ir.mat("HPL_lane_white", "#e6e4de", rough=0.58)
    p["line_yellow"] = ir.mat("HPL_lane_yellow", "#deb035", rough=0.58)
    p["guardrail_white"] = ir.mat("HPL_guardrail_white_metal", "#e8eaed", rough=0.34, metal=0.28)
    p["fence_black"] = ir.mat("HPL_fence_black_metal", "#272a2e", rough=0.46, metal=0.62)
    p["sign_blue"] = ir.mat("HPL_traffic_sign_blue", "#1b4e96", rough=0.36, emit=0.38)
    p["pole_silver"] = ir.mat("HPL_pole_galv_metal", "#9fa7b0", rough=0.38, metal=0.70)
    p["bridge_conc"] = ir.mat("HPL_viaduct_warm_concrete", "#a4a29b", rough=0.76)
    p["bridge_soffit"] = ir.mat("HPL_viaduct_soffit_concrete", "#828482", rough=0.80)
    p["hazard_yellow"] = ir.mat("HPL_pier_hazard_yellow", "#e3b124", rough=0.46)
    p["hazard_black"] = ir.mat("HPL_pier_hazard_black", "#232528", rough=0.56)
    p["banner_red"] = ir.mat("HPL_civic_banner_red", "#b52822", rough=0.52)

    # 1.1m Whitewashed Sophora & Ditan Evergreen Pines
    p["bark"] = ir.mat("HPL_sophora_bark", "#4c433a", rough=0.88)
    p["twig_winter"] = ir.mat("HPL_sophora_twig", "#554b41", rough=0.85)
    p["trunk_whitewash"] = ir.mat("HPL_trunk_lime_whitewash", "#e7e5df", rough=0.82)
    p["leaf0"] = ir.mat("HPL_leaf_summer_0", "#445e36", rough=0.74)
    p["leaf1"] = ir.mat("HPL_leaf_summer_1", "#536e41", rough=0.72)
    p["pine_dark"] = ir.mat("HPL_cypress_pine_dark", "#263d2b", rough=0.78)
    p["pine_mid"] = ir.mat("HPL_cypress_pine_mid", "#314d36", rough=0.76)

    # Fabric Architectural Materials + Translucent Glass
    p["curtain_glass"] = ir.mat("HPL_fabric_curtain_glass", "#486378", kind="glass", rough=0.09, metal=0.18)
    p["window_glass"] = ir.mat("HPL_fabric_clear_glass", "#42596b", kind="glass", rough=0.10, metal=0.12)
    p["storefront_glass"] = ir.mat("HPL_fabric_storefront_glass", "#547080", kind="glass", rough=0.08, metal=0.08)
    p["blind_warm"] = ir.mat("HPL_fabric_blind_warm", "#d4cbbd", rough=0.78)
    p["blind_cool"] = ir.mat("HPL_fabric_blind_cool", "#bec8d1", rough=0.78)
    p["shop_lit"] = ir.mat("HPL_fabric_shop_lit", "#ffebc7", rough=0.38, emit=1.10)

    p["soviet_brick"] = ir.mat("HPL_fab_soviet_red_brick", "#8f4739", rough=0.82)
    p["soviet_plaster"] = ir.mat("HPL_fab_soviet_warm_plaster", "#c2a596", rough=0.78)
    p["soviet_roof"] = ir.mat("HPL_fab_soviet_red_roof", "#7b3c33", rough=0.74)
    p["cornice_white"] = ir.mat("HPL_fab_white_plaster", "#e0ddd5", rough=0.72)
    p["plaster_cream"] = ir.mat("HPL_fab_cream_plaster", "#c7bea9", rough=0.78)
    p["plaster_grey"] = ir.mat("HPL_fab_grey_plaster", "#9a9b98", rough=0.80)
    p["apt_terracotta"] = ir.mat("HPL_fab_terracotta_brick", "#9b5646", rough=0.80)
    p["office_granite"] = ir.mat("HPL_fab_office_granite", "#b3afa6", rough=0.56)
    p["plinth_stone"] = ir.mat("HPL_fab_plinth_granite", "#5a5c5f", rough=0.76)
    p["roof_conc"] = ir.mat("HPL_fab_roof_concrete", "#787a7d", rough=0.84)
    p["shop_sign_red"] = ir.mat("HPL_fab_shop_red", "#a82d26", rough=0.45, emit=0.45)
    p["shop_sign_gold"] = ir.mat("HPL_fab_shop_gold", "#cf962b", rough=0.42, emit=0.48)
    p["shop_sign_blue"] = ir.mat("HPL_fab_shop_blue", "#23538f", rough=0.44, emit=0.45)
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


def build_continuous_ground_roads_and_parks(
    ir: DistrictIR,
    p: Dict[str, int],
    roads: List[Dict[str, Any]],
    parks: List[s.Polygon],
    waterways: List[s.Polygon],
) -> None:
    b = ir.batch("hepingli_ground_and_roads")
    x0, y0, x1, y1 = MASTER_BOUNDS
    # Base urban ground plane
    _box_xy(b, x0 - 120.0, y0 - 120.0, x1 + 120.0, y1 + 120.0, -0.40, -0.04, p["ground"])
    _box_xy(b, -1080.0, 7100.0, -820.0, 7380.0, -0.40, -0.04, p["ground"])

    # Parks (including Ditan Park lawn)
    if parks:
        pk_union = s.union_all(parks)
        _paint_poly(b, pk_union, -0.015, p["park_grass"])
    # Ensure Ditan Park outer belt (`X=[-4350..-3767], Y=[4410..4995]`) is lush park lawn
    _box_xy(b, -4350.0, 4410.0, -3767.5, 4995.0, -0.03, 0.01, p["park_grass"])

    # Waterways & North Moat (`北护城河` along Y=[4195..4224])
    if waterways:
        _paint_poly(b, s.union_all(waterways), -0.01, p["water_canal"])
    _box_xy(b, -4780.0, 4196.0, -2720.0, 4222.0, -0.35, -0.02, p["water_canal"])

    # Ground carriageways & sidewalks
    ground_polys = [r["geom"].buffer(r["half_w"], cap_style="flat", join_style="mitre") for r in roads if not r["bridge"]]
    if ground_polys:
        road_union = s.union_all(ground_polys)
        sw_ring = road_union.buffer(4.2).difference(road_union)
        _paint_poly(b, sw_ring, 0.04, p["sidewalk"])
        _paint_poly(b, road_union, 0.02, p["asphalt"])

    # Dedicated Dark-Red Bike Lanes (`暗红色非机动车道`: Hepingli West St, Hepingli North St, North 3rd Ring South Aux Rd)
    # 1) Hepingli West St (`Y=[4340..6325]` along both outer edges of main carriageway)
    for bx0, bx1 in ((-3799.5, -3796.2), (-3773.8, -3770.5)):
        _box_xy(b, bx0, 5276.0, bx1, 6320.0, 0.01, 0.032, p["bike_red"])
    for bx0, bx1 in ((-3767.2, -3763.8), (-3742.5, -3739.2)):
        _box_xy(b, bx0, 4560.0, bx1, 5025.0, 0.01, 0.032, p["bike_red"])
    # 2) North 3rd Ring East Rd South Auxiliary Rd (`X=[-3650..-2920], Y=[6345.2..6348.2]`, visible in HPL-10-F/R!)
    _box_xy(b, -3650.0, 6344.6, -2920.0, 6347.6, 0.01, 0.034, p["bike_red"])
    _box_xy(b, -3650.0, 6339.8, -3246.0, 6344.6, 0.01, 0.075, p["sidewalk"])
    _box_xy(b, -3218.0, 6339.8, -2920.0, 6344.6, 0.01, 0.075, p["sidewalk"])


def build_north_3rd_ring_bridges_and_streetscapes(ir: DistrictIR, p: Dict[str, int]) -> None:
    b = ir.batch("hepingli_bridges_and_furniture")
    rng = Random("Hepingli-Bridges-Furniture-2026")

    # ------------------------------------------------------------------
    # 1. North 3rd Ring Continuous Elevated Box-Girder Viaduct (`和平西桥 — 和平东桥`, `X=[-4350..-2820]`)
    #    Notice OSM centerline follows North 3rd Ring slight ENE angle:
    #    At Heping West Bridge (`X=-3818`): `Y_center = 6357.5` (`Y=[6345..6370]`)
    #    At Heping East Bridge (`X=-3232`): `Y_center = 6374.5` (`Y=[6362..6387]`)
    # ------------------------------------------------------------------
    def ring3_yc(x_val: float) -> float:
        t = max(0.0, min(1.0, (x_val - (-4050.0)) / 950.0))
        return 6352.0 + t * 24.5

    n_seg = 48
    xs = [-4320.0 + i * (1500.0 / n_seg) for i in range(n_seg + 1)]
    half_deck = 12.6
    half_soffit = 9.8  # 2.8m cantilevered overhang wings (`悬挑翼缘箱梁`!)
    z_soffit = 5.05
    z_wing_tip = 5.95
    z_deck = 6.55
    z_parapet = 7.55

    for x_a, x_b in zip(xs[:-1], xs[1:]):
        ya, yb = ring3_yc(x_a), ring3_yc(x_b)
        # Asphalt elevated deck
        b.quad((x_a, ya - half_deck, z_deck), (x_b, yb - half_deck, z_deck), (x_b, yb + half_deck, z_deck), (x_a, ya + half_deck, z_deck), p["asphalt"])
        # Bottom soffit slab
        b.quad((x_a, ya + half_soffit, z_soffit), (x_b, yb + half_soffit, z_soffit), (x_b, yb - half_soffit, z_soffit), (x_a, ya - half_soffit, z_soffit), p["bridge_soffit"])
        # Sloped cantilevered south & north wings (`HPL-10-F/R` exact profile!)
        b.quad((x_a, ya - half_soffit, z_soffit), (x_b, yb - half_soffit, z_soffit), (x_b, yb - half_deck, z_wing_tip), (x_a, ya - half_deck, z_wing_tip), p["bridge_conc"])
        b.quad((x_b, yb + half_soffit, z_soffit), (x_a, ya + half_soffit, z_soffit), (x_a, ya + half_deck, z_wing_tip), (x_b, yb + half_deck, z_wing_tip), p["bridge_conc"])
        # Warm-grey concrete outer parapets (NO false glass sound barrier!) + stainless steel handrail
        for side_s in (-1.0, 1.0):
            ys_a, ys_b = ya + side_s * half_deck, yb + side_s * half_deck
            if side_s < 0:
                b.quad((x_a, ys_a, z_wing_tip), (x_b, ys_b, z_wing_tip), (x_b, ys_b, z_parapet), (x_a, ys_a, z_parapet), p["bridge_conc"])
            else:
                b.quad((x_b, ys_b, z_wing_tip), (x_a, ys_a, z_wing_tip), (x_a, ys_a, z_parapet), (x_b, ys_b, z_parapet), p["bridge_conc"])
            _tube(b, [(x_a, ys_a, z_parapet + 0.16), (x_b, ys_b, z_parapet + 0.16)], 0.045, p["pole_silver"], sides=6)
            _tube(b, [(x_a, ys_a, z_parapet + 0.34), (x_b, ys_b, z_parapet + 0.34)], 0.045, p["pole_silver"], sides=6)
        # Under-wing grey drainage pipe along south cantilever (`HPL-10-F/R` detail!)
        _tube(b, [(x_a, ya - half_deck + 1.1, z_wing_tip - 0.32), (x_b, yb - half_deck + 1.1, z_wing_tip - 0.32)], 0.11, p["pole_silver"], sides=6)

    # Multi-column concrete piers with Yellow-Black reflective hazard stripes + Under-bridge White Arch-Top Iron Fence Parking!
    for px in range(-4290, -2840, 32):
        # Keep Hepingli West St (`X in [-3832..-3800]`) & Hepingli East St (`X in [-3246..-3218]`) main spans clear!
        if -3831.0 < px < -3801.0 or -3245.0 < px < -3219.0:
            continue
        yc = ring3_yc(float(px))
        is_xiqiao_pier = abs(px - (-3833.0)) < 18.0 or abs(px - (-3799.0)) < 18.0
        for dy_p in (-7.2, 0.0, 7.2):
            _box_xy(b, px - 0.65, yc + dy_p - 0.65, px + 0.65, yc + dy_p + 0.65, 0.0, z_soffit, p["bridge_conc"])
            if is_xiqiao_pier or abs(px - (-3248.0)) < 20.0:
                for st_i in range(5):
                    sz0 = 0.35 + st_i * 0.42
                    m_hz = p["hazard_yellow"] if st_i % 2 == 0 else p["hazard_black"]
                    _box_xy(b, px - 0.69, yc + dy_p - 0.69, px + 0.69, yc + dy_p + 0.69, sz0, sz0 + 0.21, m_hz)
        # Cross cap beam
        _box_xy(b, px - 0.85, yc - 8.6, px + 0.85, yc + 8.6, z_soffit - 0.85, z_soffit, p["bridge_soffit"])

    # Blue Bridge Name Plaques (`和平西桥` on both south & north faces at `X=-3816`, `和平东桥` at `X=-3232`)
    for bx_plq in (-3816.0, -3232.0):
        yc_plq = ring3_yc(bx_plq)
        for side_s in (-1.0, 1.0):
            _box_xy(b, bx_plq - 2.6, yc_plq + side_s * (half_deck + 0.12) - 0.10, bx_plq + 2.6, yc_plq + side_s * (half_deck + 0.12) + 0.10, 6.25, 7.35, p["sign_blue"])
            _box_xy(b, bx_plq + 4.2, yc_plq + side_s * (half_deck + 0.12) - 0.10, bx_plq + 5.3, yc_plq + side_s * (half_deck + 0.12) + 0.10, 6.30, 7.25, p["sign_blue"])

    # Under-bridge White Arch-Top Fence Parking & Civic Red Banner along North 3rd Ring East (`X=[-3650..-3252]`, `HPL-10-F/R`)
    for fx in range(-3620, -3254, 4):
        yc_f = ring3_yc(float(fx)) - 9.5
        _box_xy(b, float(fx), yc_f - 0.05, float(fx) + 3.6, yc_f + 0.05, 0.0, 1.65, p["guardrail_white"])
    yc_ban = ring3_yc(-3282.0) - 9.55
    _box_xy(b, -3292.0, yc_ban - 0.08, -3274.0, yc_ban + 0.08, 0.45, 1.45, p["banner_red"])
    # SE Bus Terminal white perimeter fence (`X=[-3216..-3150], Y=6341.5`, `HPL-10-R` left foreground)
    _box_xy(b, -3216.0, 6341.2, -3150.0, 6341.6, 0.0, 1.85, p["guardrail_white"])

    # ------------------------------------------------------------------
    # 2. Beijing White Central & Roadside Guardrails + Lane Markings + Crosswalks + Gantries
    # ------------------------------------------------------------------
    def add_white_guardrail(x_a: float, y_a: float, x_b: float, y_b: float, nose_sign: bool = False) -> None:
        L = math.hypot(x_b - x_a, y_b - y_a)
        if L < 2.0:
            return
        _tube(b, [(x_a, y_a, 0.96), (x_b, y_b, 0.96)], 0.04, p["guardrail_white"], sides=6)
        _tube(b, [(x_a, y_a, 0.28), (x_b, y_b, 0.28)], 0.035, p["guardrail_white"], sides=6)
        n_posts = max(2, int(L // 2.8))
        for i in range(n_posts + 1):
            t = i / n_posts
            px, py = x_a + (x_b - x_a) * t, y_a + (y_b - y_a) * t
            _box_xy(b, px - 0.06, py - 0.06, px + 0.06, py + 0.06, 0.0, 1.02, p["guardrail_white"])
        if nose_sign:
            _box_xy(b, x_b - 0.35, y_b - 0.08, x_b + 0.35, y_b + 0.08, 1.15, 1.95, p["sign_blue"])
            _box_xy(b, x_b - 0.05, y_b - 0.05, x_b + 0.05, y_b + 0.05, 0.0, 1.20, p["pole_silver"])

    # Hepingli West St central white guardrails stopping cleanly at intersections (`HPL-01`, `HPL-03`, `HPL-06`, `HPL-07`, `HPL-09`)
    add_white_guardrail(-3781.0, 5060.0, -3781.2, 5232.0, nose_sign=True)   # South of HPL-01 crossroad
    add_white_guardrail(-3786.5, 5545.0, -3783.2, 5286.0, nose_sign=True)   # North of HPL-01 crossroad (`HPL-01-R` foreground!)
    add_white_guardrail(-3794.0, 5592.0, -3815.5, 6312.0, nose_sign=True)   # South of Heping West Bridge (`HPL-09-F`)
    add_white_guardrail(-3758.5, 4560.0, -3756.5, 4668.0, nose_sign=False)  # Ditan East Gate median
    add_white_guardrail(-3755.5, 4702.0, -3775.0, 5025.0, nose_sign=False)
    add_white_guardrail(-3985.0, 4245.0, -3956.0, 4355.0, nose_sign=False)  # South mouth (`HPL-07-F/R`)
    # Dongdan Market West Auxiliary Rd guardrail (`HPL-02-F/R`)
    add_white_guardrail(-3795.2, 5052.0, -3796.5, 5130.0, nose_sign=False)
    # Hepingli North St central guardrails (`HPL-04-F/R`, `HPL-05-F/R`)
    add_white_guardrail(-3755.0, 5264.5, -3238.0, 5274.5, nose_sign=False)
    add_white_guardrail(-4620.0, 5246.0, -3805.0, 5256.0, nose_sign=False)
    # Hepingli Middle St guardrails (`HPL-HO1-S` natural GIS corridor)
    add_white_guardrail(-4120.0, 5042.5, -3785.0, 5042.5, nose_sign=False)
    # Andingmenwai Ave central guardrail (`HPL-08-F/R`)
    add_white_guardrail(-4662.0, 4320.0, -4660.0, 5180.0, nose_sign=False)

    # White dashed lane markings & zebra crosswalks at HPL-01, HPL-03, HPL-06, HPL-09
    for y_cw, x_c in ((5238.0, -3781.0), (5280.0, -3783.0), (5575.0, -3790.0), (4684.0, -3755.0), (6324.0, -3815.0), (6390.0, -3821.0)):
        for k_s in range(-5, 6):
            _box_xy(b, x_c + k_s * 1.8 - 0.45, y_cw - 2.2, x_c + k_s * 1.8 + 0.45, y_cw + 2.2, 0.01, 0.036, p["line_white"])
    # Northbound 4-lane dividers on Hepingli West St (`HPL-01-F` & `HPL-09-F`)
    for lane_dx in (-6.6, -3.3, 0.0, 3.3, 6.6):
        for y_d in range(5070, 5232, 9):
            _box_xy(b, -3777.0 + lane_dx - 0.08, float(y_d), -3777.0 + lane_dx + 0.08, float(y_d) + 4.2, 0.01, 0.035, p["line_white"])
        for y_d in range(6210, 6318, 9):
            _box_xy(b, -3811.5 + lane_dx - 0.08, float(y_d), -3811.5 + lane_dx + 0.08, float(y_d) + 4.2, 0.01, 0.035, p["line_white"])

    # Overhead Blue Multi-Lane Directional Gantries & L-Frame Traffic Signals (`HPL-01`, `HPL-03`, `HPL-04`, `HPL-10`, `HPL-HO2` natural road nose)
    def add_cantilever_sign(px: float, py: float, arm_dx: float, arm_dy: float, sign_w: float = 4.6) -> None:
        _tube(b, [(px, py, 0.0), (px, py, 6.4)], 0.16, p["pole_silver"], sides=8)
        tx, ty = px + arm_dx, py + arm_dy
        _tube(b, [(px, py, 6.1), (tx, ty, 6.1)], 0.11, p["pole_silver"], sides=6)
        mx, my = px + 0.58 * arm_dx, py + 0.58 * arm_dy
        L = max(0.5, math.hypot(arm_dx, arm_dy))
        ux, uy = arm_dx / L, arm_dy / L
        b.quad(
            (mx - ux * 0.5 * sign_w, my - uy * 0.5 * sign_w, 5.15),
            (mx + ux * 0.5 * sign_w, my + uy * 0.5 * sign_w, 5.15),
            (mx + ux * 0.5 * sign_w, my + uy * 0.5 * sign_w, 7.05),
            (mx - ux * 0.5 * sign_w, my - uy * 0.5 * sign_w, 7.05),
            p["sign_blue"],
        )
        b.quad(
            (mx + ux * 0.5 * sign_w, my + uy * 0.5 * sign_w, 5.15),
            (mx - ux * 0.5 * sign_w, my - uy * 0.5 * sign_w, 5.15),
            (mx - ux * 0.5 * sign_w, my - uy * 0.5 * sign_w, 7.05),
            (mx + ux * 0.5 * sign_w, my + uy * 0.5 * sign_w, 7.05),
            p["sign_blue"],
        )

    add_cantilever_sign(-3766.5, 5228.0, -11.5, 0.0, sign_w=4.2)  # HPL-01 south approach gantry
    add_cantilever_sign(-3797.5, 5668.0, 10.5, 0.0, sign_w=4.8)   # HPL-03-R blue 4-lane gantry
    add_cantilever_sign(-3318.0, 5261.0, 0.0, 9.5, sign_w=4.8)    # HPL-04-F blue 5-lane gantry
    add_cantilever_sign(-3246.0, 6343.0, 0.0, 9.0, sign_w=3.8)    # HPL-10 intersection gantry

    # Dual-arm & single-arm avenue streetlights along Hepingli West St, North St, Andingmenwai & North 3rd Ring
    for y_lt in range(4280, 6310, 34):
        xc = -3783.0 if y_lt > 5040 else (-3756.0 if y_lt > 4620 else -3965.0)
        for sx_l in (-13.5, 13.5):
            _tube(b, [(xc + sx_l, float(y_lt), 0.0), (xc + sx_l, float(y_lt), 9.6), (xc + sx_l * 0.78, float(y_lt), 10.4)], 0.10, p["pole_silver"], sides=6)
    for x_lt in range(-3620, -2920, 30):
        _tube(b, [(float(x_lt), 6344.2, 0.0), (float(x_lt), 6344.2, 9.8), (float(x_lt), 6347.2, 10.5)], 0.11, p["pole_silver"], sides=6)

    # ------------------------------------------------------------------
    # 3. Botanical Foliage:
    #    - 1.1m Whitewashed Trunk Sophora Japonica (`国槐防虫涂白 1.1m`) along Hepingli Streets!
    #    - Dense Evergreen Pine & Cypress Outer Forest Belt inside Ditan Park (`X=[-3835..-3770], Y=[4430..4970]`)!
    # ------------------------------------------------------------------
    leaf_mats = [p["leaf0"], p["leaf1"]]

    def plant_whitewashed_sophora(tx: float, ty: float, summer: bool, sc: float = 0.92) -> None:
        sc_tree = b.child((tx, ty, 0.0), rng.uniform(0.0, 2.0 * math.pi))
        if summer:
            _tube(b, [(tx, ty, 0.0), (tx, ty, 1.12)], 0.19 * sc, p["trunk_whitewash"], sides=7)
            foliage.summer_sophora(sc_tree, rng, p["bark"], p["twig_winter"], leaf_mats, scale=sc)
        else:
            foliage.winter_street_tree(sc_tree, rng, p["bark"], p["twig_winter"], scale=sc, lime=p["trunk_whitewash"])

    # HPL-01 crossroad quadrant trees (2022-08 summer foliage!) + HPL-02..10 winter clear-branch trees (matching winter streetviews so facades stay unobstructed!)
    for y_tr in range(4580, 6280, 14):
        is_sum = 5190 <= y_tr <= 5340
        xc = -3784.0 if y_tr > 5040 else -3756.0
        for dx_tr in (-15.2, 15.2):
            if 4668 <= y_tr <= 4700 and dx_tr < 0:
                continue  # Keep Ditan East Gate plaza entrance open!
            if 5595 <= y_tr <= 5678 and dx_tr < 0:
                continue  # Keep Tianfengli Mall forecourt clear!
            plant_whitewashed_sophora(xc + dx_tr, float(y_tr), summer=is_sum, sc=rng.uniform(0.82, 1.02))

    # Dongdan Market West Auxiliary sidewalk trees (`X=-3800.2`, winter bare branches matching HPL-02-F/R!)
    for y_tr in range(5058, 5132, 9):
        plant_whitewashed_sophora(-3800.2, float(y_tr), summer=False, sc=0.82)

    # Hepingli North St (`HPL-04` & `HPL-05`) & Hepingli Middle St (`HPL-HO1-S`) winter 1.1m whitewashed Sophora trees
    for x_tr in range(-4560, -3230, 13):
        if -3805 < x_tr < -3760 or -4208 < x_tr < -4190 or -3322 < x_tr < -3307:
            continue
        plant_whitewashed_sophora(float(x_tr), 5283.2 if x_tr > -3770 else 5268.5, summer=False, sc=0.88)
        plant_whitewashed_sophora(float(x_tr), 5249.5 if x_tr > -3770 else 5233.5, summer=False, sc=0.86)
    for x_tr in range(-4080, -3785, 13):
        plant_whitewashed_sophora(float(x_tr), 5049.5, summer=False, sc=0.84)
        plant_whitewashed_sophora(float(x_tr), 5034.5, summer=False, sc=0.84)

    # Evergreen Cypress / Juniper Cones inside Ditan Outer Park Belt (`X=[-3826..-3771], Y=[4440..4965]`) & Hepingli Hospital Forecourt!
    pine_mats = [p["pine_dark"], p["pine_mid"]]

    def plant_evergreen_cypress(cx_t: float, cy_t: float, h_t: float = 9.5, rad_t: float = 1.85) -> None:
        sc_cyp = b.child((cx_t, cy_t, 0.0), rng.uniform(0.0, 2.0 * math.pi))
        foliage.evergreen_cypress(sc_cyp, rng, p["bark"], pine_mats, height=h_t, radius=min(2.2, rad_t * 0.78))

    for py_c in range(4445, 4965, 11):
        for px_c in (-3773.5, -3783.0, -3794.0, -3808.0, -3821.0):
            if 4668 <= py_c <= 4702 and px_c > -3815.0:
                continue  # Leave Ditan East Gate plaza & Pailou vista open!
            plant_evergreen_cypress(px_c + rng.uniform(-2.2, 2.2), float(py_c) + rng.uniform(-2.2, 2.2), h_t=rng.uniform(8.2, 12.4), rad_t=rng.uniform(2.2, 3.1))

    # Tall dark evergreen junipers inside Hepingli Hospital forecourt (`HPL-05-F` exact visual!)
    for hx_j in (-4214.0, -4209.0, -4196.0, -4190.5, -4183.5):
        plant_evergreen_cypress(hx_j, 5218.5, h_t=10.5, rad_t=2.1)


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
    # Overhanging white cornice slab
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


def build_all_hepingli_fabric_buildings(ir: DistrictIR, p: Dict[str, int], buildings: List[Dict[str, Any]]) -> Dict[str, int]:
    b_cor = ir.batch("hepingli_corridor_buildings")
    b_fab = ir.batch("hepingli_fabric_buildings")
    rng = Random("Hepingli-Fabric-2026")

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
    sign_mats = [p["shop_sign_red"], p["shop_sign_gold"], p["shop_sign_blue"]]

    n_cor = 0
    n_fab = 0
    for bldg in buildings:
        poly: s.Polygon = s.geometry.polygon.orient(bldg["poly"], sign=1.0)
        h_m = float(bldg["height_m"])
        lv = max(1, int(bldg["levels"]))
        is_cor = bldg["tier"] == "corridor"
        batch = b_cor if is_cor else b_fab
        if is_cor:
            n_cor += 1
        else:
            n_fab += 1

        wall_m, gable_m, trim_m = style_map.get(bldg["style"], (p["plaster_cream"], p["plaster_cream"], p["cornice_white"]))
        ring = list(poly.exterior.coords)
        floor_h = h_m / lv
        has_retail = is_cor and lv >= 3 and bldg["style"] in ("warm_plaster_retail", "red_white_apt", "stone_office")

        # Extrude main walls & roof slab
        for idx_e, ((ax, ay), (bx, by)) in enumerate(zip(ring[:-1], ring[1:])):
            seg_len = math.hypot(bx - ax, by - ay)
            if seg_len < 0.8:
                continue
            em = wall_m if seg_len >= 16.0 else gable_m
            batch.quad((ax, ay, 0.0), (bx, by, 0.0), (bx, by, 1.05), (ax, ay, 1.05), p["plinth_stone"])
            batch.quad((ax, ay, 1.05), (bx, by, 1.05), (bx, by, h_m), (ax, ay, h_m), em)

            # 100% 4-sided fenestration!
            if seg_len >= 4.2 and lv >= 2:
                ux, uy = (bx - ax) / seg_len, (by - ay) / seg_len
                nx, ny = uy, -ux  # outward normal
                bay_w = 3.2 if bldg["style"] != "stone_office" else 2.4
                n_bays = max(1, int(seg_len // bay_w))
                step = seg_len / n_bays

                if has_retail and seg_len >= 10.0:
                    sm = sign_mats[(idx_e + int(abs(ax))) % len(sign_mats)]
                    sx0, sy0 = ax + ux * 0.8 + nx * 0.08, ay + uy * 0.8 + ny * 0.08
                    sx1, sy1 = bx - ux * 0.8 + nx * 0.08, by - uy * 0.8 + ny * 0.08
                    batch.quad((sx0, sy0, 0.25), (sx1, sy1, 0.25), (sx1, sy1, 3.15), (sx0, sy0, 3.15), p["storefront_glass"])
                    ix0, iy0 = ax + ux * 0.9 - nx * 0.25, ay + uy * 0.9 - ny * 0.25
                    ix1, iy1 = bx - ux * 0.9 - nx * 0.25, by - uy * 0.9 - ny * 0.25
                    batch.quad((ix0, iy0, 0.30), (ix1, iy1, 0.30), (ix1, iy1, 3.05), (ix0, iy0, 3.05), p["shop_lit"])
                    batch.quad((sx0 + nx * 0.06, sy0 + ny * 0.06, 3.15), (sx1 + nx * 0.06, sy1 + ny * 0.06, 3.15), (sx1 + nx * 0.06, sy1 + ny * 0.06, 3.85), (sx0 + nx * 0.06, sy0 + ny * 0.06, 3.85), sm)

                start_lv = 1 if has_retail else 0
                if is_cor:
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
                            # White window sill / balcony ledge
                            batch.quad((p0x + nx * 0.07, p0y + ny * 0.07, wz0 - 0.14), (p1x + nx * 0.07, p1y + ny * 0.07, wz0 - 0.14), (p1x + nx * 0.07, p1y + ny * 0.07, wz0), (p0x + nx * 0.07, p0y + ny * 0.07, wz0), trim_m)
                else:
                    # Efficient continuous horizontal window bands on outer fabric buildings (100% fenestrated, low triangle count!)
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
