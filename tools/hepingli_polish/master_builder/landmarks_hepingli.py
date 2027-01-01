"""Layer 2 of Greater Hepingli (`BeijingHepingli`, `rev_03_polish`) 5-Layer Reconstruction:
Bespoke 1:1 Stereo-Verified Landmarks (`HPL-01` .. `HPL-10`).

Key `rev_03_polish` Photographic Upgrades:
1. Tianfengli Mall (`天丰利生活广场 / 服装小商品市场`, `HPL-03-F/R`):
   - Replaced saturated royal-blue waffle grid & blank white rectangle with muted slate grey-blue
     commercial facade (`#536273` / `#627182`), framed multi-panel colorful retail billboards
     (`天丰利生活广场`, `肯德基 KFC` crimson-white corner flagship, vertical clothing/dining/jewelry
     lightboxes with 3D CJK text), glazed 1F shopfronts, steel-glass entrance canopy, and shared bikes.
2. South Gateway Trio (`金鼎轩` + `糖果 TANGO` + `12F 粉米色住宅楼`, `HPL-07-F/R`):
   - Jindingxuan: Multi-eave pitched golden glazed-tile roofs (`黄琉璃瓦重檐歇山飞檐`), green-blue-gold
     painted architrave beams (`彩画额枋`), crimson columns, mahogany lattice dining windows, projecting
     Pailou entrance porch with gold `金鼎轩` calligraphy plaque, and hanging red palace lanterns.
   - TANGO: Matte charcoal-black / dark-slate stone modern club volume with geometric panel relief,
     recessed glass entrance slot, and 3D cut-out metallic `糖果 TANGO` & `北京市民族文化交流中心` signage.
   - 12F Residential Block: Authentic 1990s Beijing warm pinkish-tan / terracotta-beige apartment slab
     with protruding white enclosed balconies, wall-mounted AC outdoor units, and 1F convenience shops.
3. Full 3D CJK signage & architectural refinement across Line 5 Exit A2, Dongdan Market (`东单菜市场`),
   Soviet Zone 7 (`和平里七区`), Hepingli Hospital (`北京市和平里医院` green-glazed `影壁`), Ditan East Gate
   pitched-roof Pailou & tile-coped crimson imperial wall, COFCO Plaza (`中粮置地广场`), and North 3rd Ring towers.
"""

from __future__ import annotations

import math
from typing import Any, Dict

import shapely as s

from ir_model import DistrictIR, triangulate_shapely_polygon
from hepingli_polish.master_builder.arch_helpers import (
    add_ac_unit,
    add_red_lantern,
    add_shared_bikes_row,
    add_wrought_iron_compound_wall,
    oriented_box,
    pitched_chinese_roof,
    signboard_3d,
    wall_text_yaw,
)


def make_landmark_palette(ir: DistrictIR) -> Dict[str, int]:
    p: Dict[str, int] = {}
    # Translucent curtain & storefront glass (Non-Nanite translucent pipeline)
    p["curtain_glass_blue"] = ir.mat("HPL_curtain_glass_blue", "#4e6d87", kind="curtain_glass", rough=0.07, metal=0.20)
    p["curtain_glass_dark"] = ir.mat("HPL_curtain_glass_dark", "#384e61", kind="curtain_glass", rough=0.08, metal=0.22)
    p["clear_glass"] = ir.mat("HPL_clear_glass_annex", "#6a8899", kind="clear_glass", rough=0.07, metal=0.10)
    p["storefront_glass"] = ir.mat("HPL_storefront_glass", "#587485", kind="storefront_glass", rough=0.07, metal=0.08)

    # Interior daytime blinds & warm retail interiors (realistic sRGB, never #ffffff)
    p["blind_warm"] = ir.mat("HPL_office_blind_warm", "#d7d0c2", rough=0.78)
    p["blind_cool"] = ir.mat("HPL_office_blind_cool", "#c2ccd4", rough=0.76)
    p["shop_lit"] = ir.mat("HPL_shop_interior_lit", "#f2ddb6", rough=0.40, emit=0.85)
    p["dining_warm"] = ir.mat("HPL_dining_warm_glow", "#e8c589", rough=0.46, emit=0.65)

    # Dongdan Market (`HPL-02`)
    p["dongdan_charcoal"] = ir.mat("HPL_dongdan_charcoal_stone", "#3b3e44", kind="stone", rough=0.72)
    p["dongdan_charcoal_alt"] = ir.mat("HPL_dongdan_charcoal_stone_alt", "#464a51", kind="stone", rough=0.70)
    p["dongdan_trim"] = ir.mat("HPL_dongdan_metal_trim", "#5c636b", kind="metal", rough=0.42, metal=0.58)
    p["terrace_granite"] = ir.mat("HPL_terrace_grey_granite", "#828589", kind="stone", rough=0.66)
    p["sign_red"] = ir.mat("HPL_sign_red_market", "#b82924", rough=0.40, emit=0.42)
    p["kfc_red"] = ir.mat("HPL_kfc_crimson_red", "#c42622", rough=0.36, emit=0.45)
    p["ivory_sign"] = ir.mat("HPL_sign_ivory_white", "#ebe7df", rough=0.38, emit=0.42)

    # Tianfengli Mall (`HPL-03`) — Muted Grey-Blue / Slate Commercial Facade + Multi-Color Billboards
    p["tfl_slate_a"] = ir.mat("HPL_tfl_slate_bluegrey_a", "#526174", kind="metal", rough=0.44, metal=0.36)
    p["tfl_slate_b"] = ir.mat("HPL_tfl_slate_bluegrey_b", "#606f82", kind="metal", rough=0.40, metal=0.40)
    p["tfl_slate_trim"] = ir.mat("HPL_tfl_silver_frame", "#9aa3ad", kind="metal", rough=0.34, metal=0.64)
    p["tfl_podium_stone"] = ir.mat("HPL_tfl_podium_warm_grey", "#7c8085", kind="stone", rough=0.64)
    p["ad_amber"] = ir.mat("HPL_tfl_ad_amber_gold", "#d6942c", rough=0.38, emit=0.42)
    p["ad_teal"] = ir.mat("HPL_tfl_ad_teal_blue", "#2b6782", rough=0.38, emit=0.38)
    p["ad_coral"] = ir.mat("HPL_tfl_ad_coral_red", "#c9483b", rough=0.38, emit=0.42)
    p["ad_cream"] = ir.mat("HPL_tfl_ad_warm_cream", "#e5dfd3", rough=0.42, emit=0.36)
    p["ad_plum"] = ir.mat("HPL_tfl_ad_fashion_plum", "#5d3b66", rough=0.40, emit=0.36)

    # Beijing Business Today (`北京商报`)
    p["bbt_blue_conc"] = ir.mat("HPL_bbt_bluegrey_concrete", "#566b7e", kind="stone", rough=0.70)
    p["bbt_cream_trim"] = ir.mat("HPL_bbt_cream_frame", "#ccc7bb", rough=0.72)
    p["bbt_brown_louver"] = ir.mat("HPL_bbt_brown_metal_louver", "#59483b", kind="metal", rough=0.50, metal=0.40)
    p["steel_silver"] = ir.mat("HPL_steel_silver_metal", "#aeb6be", kind="metal", rough=0.34, metal=0.74)

    # Subway Line 5 (`HPL-01`) & Soviet Zone 7 (`HPL-04`)
    p["subway_white_metal"] = ir.mat("HPL_subway_white_metal", "#e5e9ed", kind="metal", rough=0.34, metal=0.36)
    p["subway_navy"] = ir.mat("HPL_subway_navy_sign", "#1a417d", rough=0.34, emit=0.48)
    p["soviet_red_brick"] = ir.mat("HPL_soviet_red_brick", "#8e4638", kind="brick", rough=0.82)
    p["soviet_rose_plaster"] = ir.mat("HPL_soviet_rose_plaster", "#c4a395", kind="plaster", rough=0.78)
    p["soviet_roof_red"] = ir.mat("HPL_soviet_roof_red_tile", "#7d3b32", rough=0.72)
    p["soviet_cornice_white"] = ir.mat("HPL_soviet_cornice_plaster", "#e3dfd7", kind="plaster", rough=0.72)
    p["plinth_dark_stone"] = ir.mat("HPL_plinth_dark_granite", "#55585c", kind="stone", rough=0.74)

    # Hepingli Hospital (`HPL-05`)
    p["hosp_white_plaster"] = ir.mat("HPL_hosp_white_plaster", "#e1e4e6", kind="plaster", rough=0.68)
    p["hosp_green_tile"] = ir.mat("HPL_hosp_green_glazed_tile", "#255c40", rough=0.28, metal=0.16)
    p["hosp_grey_brick"] = ir.mat("HPL_hosp_grey_brick", "#666a6e", kind="brick", rough=0.80)
    p["gold_emblem"] = ir.mat("HPL_gold_metal_sign", "#d8ab3e", kind="metal", rough=0.30, metal=0.68, emit=0.38)

    # Ditan East Gate (`HPL-06`) & Jindingxuan / TANGO / 12F Residential (`HPL-07`)
    p["imperial_crimson"] = ir.mat("HPL_imperial_crimson_wall", "#8c2722", kind="plaster", rough=0.72)
    p["imperial_gold_tile"] = ir.mat("HPL_imperial_gold_roof", "#c99224", rough=0.26, metal=0.22)
    p["imperial_gold_ridge"] = ir.mat("HPL_imperial_gold_ridge", "#dba632", rough=0.24, metal=0.28)
    p["imperial_beam_green"] = ir.mat("HPL_imperial_painted_beam", "#225a46", rough=0.46)
    p["imperial_bracket_blue"] = ir.mat("HPL_imperial_dougong_blue", "#23466e", rough=0.48)
    p["imperial_grey_tile"] = ir.mat("HPL_imperial_grey_coping_tile", "#52565a", rough=0.68)
    p["mahogany_wood"] = ir.mat("HPL_jdx_mahogany_lattice", "#4e231c", rough=0.58)
    p["plaque_lacquer"] = ir.mat("HPL_jdx_black_lacquer", "#201b1a", rough=0.28, metal=0.18)
    p["lantern_red"] = ir.mat("HPL_palace_lantern_red", "#cc241e", rough=0.34, emit=0.72)
    p["marble_white"] = ir.mat("HPL_marble_white_stone", "#dfdbd2", kind="stone", rough=0.62)
    p["jdx_neon_green"] = ir.mat("HPL_jdx_emerald_sign", "#1f7a44", rough=0.36, emit=0.48)

    # TANGO (`糖果俱乐部`) — Matte Charcoal-Black / Dark-Slate Stone Modern Club
    p["tango_charcoal_a"] = ir.mat("HPL_tango_matte_charcoal_a", "#272a2f", kind="stone", rough=0.56, metal=0.28)
    p["tango_charcoal_b"] = ir.mat("HPL_tango_matte_charcoal_b", "#32363d", kind="metal", rough=0.48, metal=0.42)
    p["tango_grey_panel"] = ir.mat("HPL_tango_recessed_grey_stone", "#999c9f", kind="stone", rough=0.62)
    p["tango_gold_sign"] = ir.mat("HPL_tango_amber_gold_text", "#ebb02d", rough=0.30, metal=0.45, emit=0.82)

    # 12F 1990s Beijing Pinkish-Tan / Terracotta-Beige Residential Block (`HPL-07`)
    p["apt_pinkish_tan"] = ir.mat("HPL_apt_pinkish_terracotta", "#ab7f75", kind="plaster", rough=0.76)
    p["apt_warm_beige"] = ir.mat("HPL_apt_warm_sand_beige", "#cfc1ad", kind="plaster", rough=0.76)
    p["ac_body"] = ir.mat("HPL_ac_unit_offwhite", "#dcd8d0", rough=0.62)
    p["ac_grille"] = ir.mat("HPL_ac_unit_dark_grille", "#31343a", rough=0.55)

    # COFCO Landmark Plaza (`HPL-08`) & North 3rd Ring Towers (`HPL-09`, `HPL-10`)
    p["cofco_dark_stone"] = ir.mat("HPL_cofco_dark_granite_fin", "#363a3f", kind="stone", rough=0.46, metal=0.28)
    p["cofco_base_granite"] = ir.mat("HPL_cofco_light_granite", "#b9b6ae", kind="stone", rough=0.52)
    p["pingan_orange"] = ir.mat("HPL_pingan_orange_sign", "#d94f21", rough=0.36, emit=0.55)
    p["bluestar_cream"] = ir.mat("HPL_bluestar_cream_stone", "#d6d1c4", kind="stone", rough=0.66)
    p["guizhou_silver"] = ir.mat("HPL_guizhou_silver_metal", "#9ba4ad", kind="metal", rough=0.38, metal=0.62)
    p["cinema_grey_stone"] = ir.mat("HPL_cinema_grey_stone", "#86898e", kind="stone", rough=0.70)
    p["billboard_indigo"] = ir.mat("HPL_cinema_billboard_navy", "#354573", rough=0.38, emit=0.40)

    # Shared Bike Colors
    p["bike_yellow"] = ir.mat("HPL_shared_bike_meituan", "#e3b522", rough=0.38, metal=0.22)
    p["bike_blue"] = ir.mat("HPL_shared_bike_hellobike", "#2673c4", rough=0.38, metal=0.22)
    p["bike_green"] = ir.mat("HPL_shared_bike_didibike", "#279e71", rough=0.38, metal=0.22)
    p["bike_tire"] = ir.mat("HPL_shared_bike_rubber", "#24262a", rough=0.82)
    return p


def _extrude_box_xy(b: Any, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
    sx, sy, sz = max(0.05, x1 - x0), max(0.05, y1 - y0), max(0.05, z1 - z0)
    b.box((cx, cy, cz), (sx, sy, sz), mat)


def _tube(b: Any, pts: list, r: float, mat: int, sides: int = 6) -> None:
    for p1, p2 in zip(pts[:-1], pts[1:]):
        b.cylinder(p1, p2, r, mat, segments=sides)


def _curtain_facade_rect(
    b: Any,
    p0: tuple,
    p1: tuple,
    z0: float,
    z1: float,
    bay_w: float,
    floor_h: float,
    glass_mat: int,
    mullion_mat: int,
    blind_a: int,
    blind_b: int,
    mullion_depth: float = 0.16,
    mullion_w: float = 0.14,
) -> None:
    dx_raw, dy_raw = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx_raw, dy_raw)
    if L < 0.8 or z1 <= z0 + 0.4:
        return
    ux, uy = dx_raw / L, dy_raw / L
    nx, ny = uy, -ux  # outward normal for CCW wall p0->p1

    b.quad((p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1), glass_mat)

    ix0, iy0 = p0[0] - nx * 0.42, p0[1] - ny * 0.42
    ix1, iy1 = p1[0] - nx * 0.42, p1[1] - ny * 0.42
    zf = z0
    fi = 0
    while zf < z1 - 0.15:
        zt = min(z1, zf + floor_h)
        bm = blind_a if (fi % 2 == 0) else blind_b
        b.quad((ix0, iy0, zf), (ix1, iy1, zf), (ix1, iy1, zt), (ix0, iy0, zt), bm)
        tx0, ty0 = p0[0] + nx * 0.04, p0[1] + ny * 0.04
        tx1, ty1 = p1[0] + nx * 0.04, p1[1] + ny * 0.04
        b.quad((tx0, ty0, zt - 0.22), (tx1, ty1, zt - 0.22), (tx1, ty1, zt), (tx0, ty0, zt), mullion_mat)
        zf += floor_h
        fi += 1

    n_bays = max(1, int(round(L / bay_w)))
    step = L / n_bays
    for k in range(n_bays + 1):
        u_pos = k * step
        mx = p0[0] + ux * u_pos
        my = p0[1] + uy * u_pos
        hw = 0.5 * mullion_w
        ax, ay = mx - ux * hw, my - uy * hw
        bx, by = mx + ux * hw, my + uy * hw
        ox, oy = nx * mullion_depth, ny * mullion_depth
        b.quad((ax + ox, ay + oy, z0), (bx + ox, by + oy, z0), (bx + ox, by + oy, z1), (ax + ox, ay + oy, z1), mullion_mat)
        b.quad((bx, by, z0), (bx + ox, by + oy, z0), (bx + ox, by + oy, z1), (bx, by, z1), mullion_mat)
        b.quad((ax + ox, ay + oy, z0), (ax, ay, z0), (ax, ay, z1), (ax + ox, ay + oy, z1), mullion_mat)


def _curtain_box(
    b: Any,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    z0: float,
    z1: float,
    bay_w: float,
    floor_h: float,
    glass_mat: int,
    mullion_mat: int,
    blind_a: int,
    blind_b: int,
    roof_mat: int,
    mullion_depth: float = 0.18,
) -> None:
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        _curtain_facade_rect(
            b, corners[i], corners[(i + 1) % 4], z0, z1, bay_w, floor_h, glass_mat, mullion_mat, blind_a, blind_b, mullion_depth=mullion_depth
        )
    _extrude_box_xy(b, x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, z1, z1 + 0.45, roof_mat)


def _build_subway_pavilion(
    b: Any,
    p: Dict[str, int],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    open_east: bool = True,
    station_label: str = "和平里北街站 A2",
) -> None:
    _extrude_box_xy(b, x0 - 0.35, y0 - 0.35, x1 + 0.35, y1 + 0.35, 0.0, 0.26, p["terrace_granite"])
    h_roof = 3.62
    for px in (x0 + 0.16, 0.5 * (x0 + x1), x1 - 0.16):
        for py in (y0 + 0.16, y1 - 0.16):
            _extrude_box_xy(b, px - 0.12, py - 0.12, px + 0.12, py + 0.12, 0.26, h_roof, p["subway_white_metal"])
    # Glass walls + stainless horizontal transoms
    b.quad((x0, y0, 0.26), (x1, y0, 0.26), (x1, y0, 2.98), (x0, y0, 2.98), p["clear_glass"])
    b.quad((x1, y1, 0.26), (x0, y1, 0.26), (x0, y1, 2.98), (x1, y1, 2.98), p["clear_glass"])
    _extrude_box_xy(b, x0, y0 - 0.04, x1, y0 + 0.04, 1.15, 1.24, p["subway_white_metal"])
    _extrude_box_xy(b, x0, y1 - 0.04, x1, y1 + 0.04, 1.15, 1.24, p["subway_white_metal"])
    if open_east:
        b.quad((x0, y1, 0.26), (x0, y0, 0.26), (x0, y0, 2.98), (x0, y1, 2.98), p["clear_glass"])
    else:
        b.quad((x1, y0, 0.26), (x1, y1, 0.26), (x1, y1, 2.98), (x1, y0, 2.98), p["clear_glass"])
    # Overhanging white steel roof frame & Beijing Subway navy fascia + 3D text
    _extrude_box_xy(b, x0 - 0.42, y0 - 0.42, x1 + 0.42, y1 + 0.42, 2.98, h_roof, p["subway_white_metal"])
    nx_f = 1.0 if open_east else -1.0
    fx = (x1 + 0.40) if open_east else (x0 - 0.40)
    signboard_3d(
        b,
        (fx, 0.5 * (y0 + y1), 3.30),
        (nx_f, 0.0),
        max(2.2, (y1 - y0) - 0.4),
        0.52,
        p["subway_navy"],
        p["subway_white_metal"],
        station_label,
        p["ivory_sign"],
        depth=0.10,
        frame_t=0.05,
    )
    # Also side fascia facing South for approaching northbound drivers
    signboard_3d(
        b,
        (0.5 * (x0 + x1), y0 - 0.40, 3.30),
        (0.0, -1.0),
        max(2.6, (x1 - x0) - 0.6),
        0.50,
        p["subway_navy"],
        p["subway_white_metal"],
        f"北京地铁 {station_label}",
        p["ivory_sign"],
        depth=0.10,
        frame_t=0.05,
    )
    # Tall vertical Beijing Subway totem pillar
    tx = (x1 + 1.45) if open_east else (x0 - 1.45)
    ty = y0 + 0.6
    _extrude_box_xy(b, tx - 0.28, ty - 0.20, tx + 0.28, ty + 0.20, 0.0, 4.45, p["subway_navy"])
    _extrude_box_xy(b, tx - 0.30, ty - 0.22, tx + 0.30, ty + 0.22, 3.65, 4.25, p["ivory_sign"])
    b.text_3d("M", (tx + nx_f * 0.24, ty, 3.95), 0.38, p["sign_red"], local_yaw=wall_text_yaw(nx_f, 0.0), bold=True, depth=0.03)


def build_all_hepingli_landmarks(ir: DistrictIR) -> Dict[str, Any]:
    p = make_landmark_palette(ir)
    b = ir.batch("hepingli_landmarks")
    bike_mats = [p["bike_yellow"], p["bike_blue"], p["bike_green"]]

    # ------------------------------------------------------------------
    # 1. `HPL-01`: Subway Line 5 Hepingli Beijie Station Exits (A2 at NW crossroad corner + A1/D/C) + Shared Bikes
    # ------------------------------------------------------------------
    _build_subway_pavilion(b, p, -3808.5, 5274.2, -3798.2, 5281.2, open_east=True, station_label="5号线 和平里北街站 A2")
    _build_subway_pavilion(b, p, -3844.5, 5276.8, -3831.0, 5284.0, open_east=True, station_label="5号线 和平里北街站 A1")
    _build_subway_pavilion(b, p, -3843.5, 5228.5, -3830.5, 5235.2, open_east=True, station_label="5号线 和平里北街站 D")
    _build_subway_pavilion(b, p, -3738.5, 5230.2, -3725.5, 5237.2, open_east=False, station_label="5号线 和平里北街站 C")
    add_shared_bikes_row(b, (-3797.5, 5282.5), (-3797.5, 5292.0), bike_mats, p["bike_tire"], p["steel_silver"], z_ground=0.06)

    # ------------------------------------------------------------------
    # 2. `HPL-02`: Dongdan Market (`东单菜市场 · 和平里西街1号`, `w916929359`, X=[-3835.8,-3811.8], Y=[5056.7,5125.5])
    # ------------------------------------------------------------------
    dx0, dy0, dx1, dy1 = -3835.8, 5056.7, -3811.8, 5125.5
    _extrude_box_xy(b, dx0, dy0, dx1 - 3.2, dy1, 0.0, 17.2, p["dongdan_charcoal"])
    _extrude_box_xy(b, dx1 - 3.2, dy0, dx1, 5064.0, 0.0, 17.2, p["dongdan_charcoal"])
    _extrude_box_xy(b, dx1 - 3.2, 5064.0, dx1, 5112.0, 4.4, 17.2, p["dongdan_charcoal"])
    # Subtle horizontal architectural stone belt courses along East & North facades
    for z_belt in (4.35, 8.65, 13.15, 16.95):
        _extrude_box_xy(b, dx1 - 0.15, dy0, dx1 + 0.08, 5112.0, z_belt, z_belt + 0.24, p["dongdan_charcoal_alt"])
    # Recessed 1F supermarket entrance + 3D "东单菜市场" crimson header + warm lit market interior
    _extrude_box_xy(b, dx1 - 3.15, 5071.0, dx1 - 2.95, 5105.0, 0.35, 3.65, p["shop_lit"])
    b.quad((dx1 - 2.85, 5070.5, 0.35), (dx1 - 2.85, 5105.5, 0.35), (dx1 - 2.85, 5105.5, 3.65), (dx1 - 2.85, 5070.5, 3.65), p["storefront_glass"])
    # Entrance columns along dx1
    for py_col in (5066.5, 5076.5, 5088.0, 5099.5, 5109.5):
        _extrude_box_xy(b, dx1 - 0.75, py_col - 0.42, dx1 - 0.05, py_col + 0.42, 0.42, 4.40, p["dongdan_charcoal_alt"])
    signboard_3d(
        b,
        (dx1 - 2.65, 5088.5, 3.92),
        (1.0, 0.0),
        22.0,
        0.92,
        p["sign_red"],
        p["gold_emblem"],
        "东单菜市场  便民生活超市",
        p["ivory_sign"],
        depth=0.18,
    )
    # Street-facing fascia plaque above main entrance bays + NE "和平里西街1号" street plate
    signboard_3d(
        b,
        (dx1 + 0.08, 5088.5, 4.02),
        (1.0, 0.0),
        11.5,
        0.78,
        p["sign_red"],
        p["gold_emblem"],
        "东单菜市场",
        p["gold_emblem"],
        depth=0.14,
    )
    signboard_3d(
        b,
        (dx1 + 0.08, 5118.5, 3.35),
        (1.0, 0.0),
        2.6,
        0.56,
        p["subway_navy"],
        p["ivory_sign"],
        "和平里西街1号",
        p["ivory_sign"],
        depth=0.08,
    )
    # Raised front granite terrace & 1.2m grey stone retaining wall + stainless pipe handrail
    _extrude_box_xy(b, dx1 - 3.2, 5065.0, dx1 + 2.6, 5110.5, 0.0, 0.42, p["terrace_granite"])
    _extrude_box_xy(b, dx1 + 2.35, 5067.5, dx1 + 2.85, 5108.5, 0.0, 1.18, p["terrace_granite"])
    _tube(b, [(dx1 + 2.60, 5068.0, 1.42), (dx1 + 2.60, 5108.0, 1.42)], 0.035, p["steel_silver"], sides=6)
    add_shared_bikes_row(b, (-3803.2, 5068.0), (-3803.2, 5078.0), bike_mats, p["bike_tire"], p["steel_silver"], z_ground=0.06)

    # NE corner 2-4F full-height dark blue-grey glass curtain block (`Y=[5112..5125.5], Z=[4.4..16.8]`)
    _extrude_box_xy(b, dx1 - 3.2, 5112.0, dx1, dy1, 0.0, 4.4, p["dongdan_charcoal"])
    _curtain_facade_rect(b, (dx1 + 0.04, 5112.0), (dx1 + 0.04, dy1), 4.4, 16.8, 1.8, 4.1, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_cool"], p["blind_warm"])
    _curtain_facade_rect(b, (dx1, dy1 + 0.04), (dx1 - 8.5, dy1 + 0.04), 4.4, 16.8, 1.8, 4.1, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_cool"], p["blind_warm"])
    # 2F & 4F continuous horizontal ribbon windows + 3F 3 distinct large square windows
    for wz0, wz1 in ((5.05, 7.35), (13.85, 15.65)):
        _curtain_facade_rect(b, (dx1 + 0.05, 5065.0), (dx1 + 0.05, 5111.5), wz0, wz1, 2.2, wz1 - wz0, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.09)
    for wy_c in (5078.0, 5089.5, 5101.0):
        _curtain_facade_rect(b, (dx1 + 0.05, wy_c - 2.4), (dx1 + 0.05, wy_c + 2.4), 9.3, 12.1, 1.6, 2.8, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.11)
    _extrude_box_xy(b, dx0 + 0.4, dy0 + 0.4, dx1 - 0.2, dy1 - 0.4, 17.2, 17.9, p["dongdan_trim"])

    # ------------------------------------------------------------------
    # 3. `HPL-03`: Tianfengli Mall (`天丰利生活广场 / 服装小商品市场`, `w917239109`)
    #    & Beijing Business Today (`北京商报`, `w917239108`)
    # ------------------------------------------------------------------
    # 3A. Beijing Business Today (`北京商报` 5F blue-grey corner office block + rooftop lattice tower + 1F `稻香村` bakery)
    bx0, by0, bx1, by1 = -3907.8, 5581.1, -3827.8, 5598.8
    _extrude_box_xy(b, bx0, by0, bx1 - 7.5, by1, 0.0, 19.6, p["bbt_blue_conc"])
    _extrude_box_xy(b, bx1 - 7.5, by0, bx1, by1, 0.0, 20.4, p["bbt_brown_louver"])
    # 1F traditional crimson-gold `北京稻香村` + pharmacy + convenience store along South & East corner
    _extrude_box_xy(b, bx0 + 6.0, by0 - 0.22, bx1 - 7.5, by0 + 0.4, 0.0, 4.15, p["plinth_dark_stone"])
    b.quad((bx0 + 8.0, by0 - 0.26, 0.25), (bx1 - 8.5, by0 - 0.26, 0.25), (bx1 - 8.5, by0 - 0.26, 3.25), (bx0 + 8.0, by0 - 0.26, 3.25), p["storefront_glass"])
    _extrude_box_xy(b, bx0 + 8.5, by0 + 0.1, bx1 - 8.8, by0 + 0.35, 0.3, 3.15, p["shop_lit"])
    signboard_3d(b, (bx1 - 19.5, by0 - 0.26, 3.72), (0.0, -1.0), 18.0, 0.86, p["sign_red"], p["gold_emblem"], "北京稻香村  糕点熟食", p["gold_emblem"])
    signboard_3d(b, (bx1 - 40.5, by0 - 0.26, 3.72), (0.0, -1.0), 16.5, 0.84, p["ad_teal"], p["ivory_sign"], "金象大药房  医保定点", p["ivory_sign"])
    signboard_3d(b, (bx1 + 0.06, 0.5 * (by0 + by1), 3.72), (1.0, 0.0), 13.5, 0.86, p["sign_red"], p["gold_emblem"], "稻香村 · 便民超市", p["gold_emblem"])

    # 2F-5F crisp white-framed window grid on South & East faces
    for lv_i in range(1, 5):
        wz0 = 0.9 + lv_i * 3.75
        wz1 = wz0 + 2.05
        _extrude_box_xy(b, bx0 + 2.0, by0 - 0.14, bx1 - 7.6, by0 + 0.1, wz0 - 0.16, wz0, p["bbt_cream_trim"])
        _curtain_facade_rect(b, (bx0 + 3.0, by0 - 0.08), (bx1 - 8.0, by0 - 0.08), wz0, wz1, 3.2, 2.1, p["curtain_glass_dark"], p["bbt_cream_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.10)
        _curtain_facade_rect(b, (bx1 + 0.06, by0 + 1.6), (bx1 + 0.06, by1 - 1.6), wz0, wz1, 2.8, 2.1, p["curtain_glass_dark"], p["bbt_cream_trim"], p["blind_cool"], p["blind_warm"], mullion_depth=0.09)
    # Rooftop `北京商报` 3D signboard & lattice steel radio tower
    signboard_3d(b, (bx1 - 16.0, by0 - 0.15, 20.75), (0.0, -1.0), 12.5, 1.85, p["ivory_sign"], p["steel_silver"], "北京商报", p["sign_red"], depth=0.22)
    tcx, tcy = bx0 + 28.0, 0.5 * (by0 + by1)
    for leg_dx, leg_dy in ((-2.3, -2.3), (2.3, -2.3), (2.3, 2.3), (-2.3, 2.3)):
        _tube(b, [(tcx + leg_dx, tcy + leg_dy, 19.6), (tcx + leg_dx * 0.25, tcy + leg_dy * 0.25, 31.5)], 0.15, p["steel_silver"], sides=6)
    for hz in (22.5, 25.5, 28.5):
        _extrude_box_xy(b, tcx - 1.6, tcy - 1.6, tcx + 1.6, tcy + 1.6, hz, hz + 0.14, p["steel_silver"])
    _tube(b, [(tcx, tcy, 30.0), (tcx, tcy, 35.8)], 0.12, p["steel_silver"], sides=6)

    # 3B. Tianfengli Mall (`天丰利生活广场 / 服装小商品市场`):
    #     Muted Grey-Blue / Slate Commercial Facade + Colorful Multi-Panel Retail Billboards + KFC + Canopy + Shared Bikes!
    tx0, ty0, tx1, ty1 = -3884.8, 5600.6, -3834.5, 5675.7
    chamfer = 14.8
    tfl_poly = s.Polygon([
        (tx0, ty0),
        (tx1, ty0),
        (tx1, ty1 - chamfer),
        (tx1 - chamfer, ty1),
        (tx0, ty1),
    ])
    xy_t, f_t, _ = triangulate_shapely_polygon(tfl_poly)
    ring_t = list(tfl_poly.exterior.coords)
    # 1F warm-grey commercial stone podium (`Z=0..4.5m`) & 2F-4F muted slate grey-blue metallic upper mass (`Z=4.5..19.8m`)
    for (ax, ay), (cx_p, cy_p) in zip(ring_t[:-1], ring_t[1:]):
        b.quad((ax, ay, 0.0), (cx_p, cy_p, 0.0), (cx_p, cy_p, 4.5), (ax, ay, 4.5), p["tfl_podium_stone"])
        b.quad((ax, ay, 4.5), (cx_p, cy_p, 4.5), (cx_p, cy_p, 19.8), (ax, ay, 19.8), p["tfl_slate_a"])
    b.mesh([(float(x), float(y), 19.8) for x, y in xy_t], f_t.tolist(), p["dongdan_charcoal"])

    # Subtle architectural muted slate aluminum panel grid + silver aluminum horizontal & vertical trim bands (NO blue waffle blocks!)
    for z_band in (4.5, 9.5, 14.5, 19.45):
        _extrude_box_xy(b, tx1 - 0.05, ty0, tx1 + 0.12, ty1 - chamfer, z_band, z_band + 0.30, p["tfl_slate_trim"])
    panel_step = 3.6
    y_cur = ty0 + 0.8
    idx_p = 0
    while y_cur + panel_step <= ty1 - chamfer - 0.4:
        _extrude_box_xy(b, tx1 - 0.02, y_cur - 0.08, tx1 + 0.10, y_cur + 0.08, 4.5, 19.7, p["tfl_slate_trim"])
        if idx_p % 2 == 0:
            _extrude_box_xy(b, tx1 - 0.02, y_cur + 0.18, tx1 + 0.07, y_cur + panel_step - 0.18, 4.85, 19.35, p["tfl_slate_b"])
        y_cur += panel_step
        idx_p += 1

    # East Facade Multi-Panel Colorful Retail Advertisement Billboards & Vertical Lightboxes!
    # 1) Upper main `天丰利生活广场` parapet sign facing East
    signboard_3d(
        b,
        (tx1 + 0.12, 5631.5, 18.05),
        (1.0, 0.0),
        19.5,
        2.35,
        p["kfc_red"],
        p["tfl_slate_trim"],
        "天丰利生活广场",
        p["ivory_sign"],
        subtext="TIANFENGLI LIFESTYLE & APPAREL MARKET",
        sub_mat=p["gold_emblem"],
        depth=0.24,
    )
    # 2) Framed colorful vertical & horizontal tenant advertisement lightboxes along East facade (`5604..5658`)
    east_ads = [
        (5607.5, 11.8, 7.6, 6.2, p["ad_amber"], "服装小商品市场", "1F-3F 精品服饰 · 鞋帽箱包", p["ivory_sign"]),
        (5617.8, 11.8, 7.8, 6.2, p["ad_coral"], "吉野家 · 美食汇", "B1/4F 特色餐饮 · 奶茶烘焙", p["ivory_sign"]),
        (5631.5, 12.2, 13.5, 5.4, p["ad_teal"], "天丰利百货生活馆", "居家日用 · 文体玩具 · 数码配件", p["ivory_sign"]),
        (5645.2, 11.8, 7.8, 6.2, p["ad_plum"], "黄金珠宝 · 美容", "品牌专柜 · 钟表眼镜", p["gold_emblem"]),
        (5654.8, 11.8, 7.2, 6.2, p["kfc_red"], "肯德基 KFC", "24H 欢乐餐厅 →", p["ivory_sign"]),
    ]
    for ay_c, az_c, aw, ah, abg, atxt, asub, atcol in east_ads:
        signboard_3d(
            b,
            (tx1 + 0.12, ay_c, az_c),
            (1.0, 0.0),
            aw,
            ah,
            abg,
            p["tfl_slate_trim"],
            atxt,
            atcol,
            subtext=asub,
            sub_mat=p["ad_cream"],
            depth=0.22,
            frame_t=0.14,
        )

    # 3) 1F Glazed Shopfronts + Main Mall Projecting Steel-and-Glass Entrance Canopy (`Y=[5624.5..5638.5]`)
    b.quad((tx1 + 0.08, ty0 + 1.5, 0.22), (tx1 + 0.08, ty1 - chamfer - 0.5, 0.22), (tx1 + 0.08, ty1 - chamfer - 0.5, 3.55), (tx1 + 0.08, ty0 + 1.5, 3.55), p["storefront_glass"])
    _extrude_box_xy(b, tx1 - 0.35, ty0 + 2.0, tx1 - 0.10, ty1 - chamfer - 1.0, 0.25, 3.45, p["shop_lit"])
    # Main entrance projecting canopy + columns + vestibule
    _extrude_box_xy(b, tx1 - 0.2, 5624.5, tx1 + 3.6, 5638.5, 4.15, 4.55, p["dongdan_charcoal"])
    _extrude_box_xy(b, tx1 + 3.35, 5624.3, tx1 + 3.72, 5638.7, 4.10, 4.65, p["tfl_slate_trim"])
    for cy_col in (5625.2, 5637.8):
        _tube(b, [(tx1 + 3.2, cy_col, 0.16), (tx1 + 3.2, cy_col, 4.18)], 0.16, p["steel_silver"], sides=8)
    signboard_3d(b, (tx1 + 3.74, 5631.5, 4.85), (1.0, 0.0), 11.5, 0.92, p["subway_navy"], p["tfl_slate_trim"], "天丰利市场 主入口", p["ivory_sign"], depth=0.14)
    # 1F individual tenant fascia signboards flanking main entrance
    shop_1f = [
        (5608.0, 9.2, p["ad_coral"], "好邻居便利 · 烟酒"),
        (5618.2, 9.2, p["ad_teal"], "华为授权体验店"),
        (5644.5, 9.2, p["ad_amber"], "味多美烘焙坊"),
        (5654.5, 8.8, p["kfc_red"], "KFC 肯德基甜品站"),
    ]
    for sy_c, sw, sbg, stxt in shop_1f:
        signboard_3d(b, (tx1 + 0.12, sy_c, 3.92), (1.0, 0.0), sw, 0.78, sbg, p["tfl_slate_trim"], stxt, p["ivory_sign"], depth=0.14)

    # 4) NE 45° Chamfered Corner (`(tx1, ty1-chamfer) -> (tx1-chamfer, ty1)`):
    #    Multi-Panel Framed Commercial Billboard (NO blank white rectangle!) + Iconic 1F `肯德基 KFC` Red-White Corner & Canopy!
    c_mid_x = tx1 - 0.5 * chamfer
    c_mid_y = ty1 - 0.5 * chamfer
    cn_x, cn_y = math.sqrt(0.5), math.sqrt(0.5)  # outward NE normal (+X, +Y)
    cham_len = chamfer * math.sqrt(2.0)  # ~20.9m

    # Brushed silver structural frame around NE 2F-4F multi-panel billboard (`Z=[5.3..18.9]`)
    oriented_box(b, (c_mid_x + cn_x * 0.14, c_mid_y + cn_y * 0.14, 12.1), (cn_x, cn_y), cham_len - 0.6, 0.24, 13.6, p["tfl_slate_trim"])
    # Top banner panel on NE corner: bold crimson `天丰利 · 生活广场`
    signboard_3d(
        b,
        (c_mid_x + cn_x * 0.24, c_mid_y + cn_y * 0.24, 17.0),
        (cn_x, cn_y),
        cham_len - 1.6,
        2.8,
        p["kfc_red"],
        p["gold_emblem"],
        "天丰利生活广场",
        p["ivory_sign"],
        subtext="服装 · 百货 · 餐饮 · 儿童生活中心",
        sub_mat=p["gold_emblem"],
        depth=0.18,
    )
    # 3 colorful side-by-side vertical lifestyle ad panels in the middle (`Z=[6.0..15.2]`)
    cu_x, cu_y = -cn_y, cn_x  # L-to-R vector along NE chamfer
    ne_panels = [
        (-6.2, 5.8, p["ad_teal"], "时尚服饰城", "1F-2F 潮流女装", p["ivory_sign"]),
        (0.0, 6.2, p["ad_cream"], "天丰利大集", "精品小商品 · 家居", p["sign_red"]),
        (6.2, 5.8, p["ad_amber"], "亲子美食汇", "肯德基 · 必胜客", p["ivory_sign"]),
    ]
    for u_off, pw_i, pbg_i, ptxt_i, psub_i, ptc_i in ne_panels:
        signboard_3d(
            b,
            (c_mid_x + cu_x * u_off + cn_x * 0.24, c_mid_y + cu_y * u_off + cn_y * 0.24, 10.6),
            (cn_x, cn_y),
            pw_i,
            8.6,
            pbg_i,
            p["tfl_slate_trim"],
            ptxt_i,
            ptc_i,
            subtext=psub_i,
            sub_mat=p["dongdan_charcoal"] if pbg_i == p["ad_cream"] else p["ivory_sign"],
            depth=0.18,
        )

    # 1F NE Corner `肯德基 KFC` Flagship Canopy, Red-White Striped Sign & Glazed Corner Dining Room
    oriented_box(b, (c_mid_x + cn_x * 1.45, c_mid_y + cn_y * 1.45, 4.48), (cn_x, cn_y), cham_len + 1.2, 2.9, 0.38, p["dongdan_charcoal"])
    signboard_3d(
        b,
        (c_mid_x + cn_x * 0.22, c_mid_y + cn_y * 0.22, 3.88),
        (cn_x, cn_y),
        cham_len - 1.2,
        0.96,
        p["kfc_red"],
        p["ivory_sign"],
        "KFC  肯德基  24小时餐厅",
        p["ivory_sign"],
        depth=0.18,
    )
    # KFC red-and-white vertical bucket stripes beside corner glass doors
    for s_k in (-7.2, -6.4, 6.4, 7.2):
        oriented_box(
            b,
            (c_mid_x + cu_x * s_k + cn_x * 0.12, c_mid_y + cu_y * s_k + cn_y * 0.12, 1.85),
            (cn_x, cn_y),
            0.38,
            0.16,
            3.2,
            p["kfc_red"] if abs(s_k) > 6.8 else p["ivory_sign"],
        )
    c_p0 = (tx1 + 0.08, ty1 - chamfer + 0.08)
    c_p1 = (tx1 - chamfer + 0.08, ty1 + 0.08)
    b.quad((c_p0[0], c_p0[1], 0.22), (c_p1[0], c_p1[1], 0.22), (c_p1[0], c_p1[1], 3.38), (c_p0[0], c_p0[1], 3.38), p["storefront_glass"])
    b.quad((c_p0[0] - 0.25, c_p0[1] - 0.25, 0.26), (c_p1[0] - 0.25, c_p1[1] - 0.25, 0.26), (c_p1[0] - 0.25, c_p1[1] - 0.25, 3.25), (c_p0[0] - 0.25, c_p0[1] - 0.25, 3.25), p["shop_lit"])

    # Rooftop decorative steel frames & central red flag + Forecourt granite apron & curbside shared bikes
    for py_f in range(int(ty0 + 6), int(ty1 - chamfer), 8):
        _tube(b, [(tx1 - 0.3, float(py_f), 19.8), (tx1 - 0.3, float(py_f), 21.4), (tx1 - 1.8, float(py_f), 21.9)], 0.09, p["tfl_slate_trim"], sides=6)
    _tube(b, [(tx1 - 0.8, 5638.0, 19.8), (tx1 - 0.8, 5638.0, 25.8)], 0.10, p["steel_silver"], sides=6)
    _extrude_box_xy(b, tx1 - 0.8, 5638.0, tx1 + 1.3, 5638.12, 24.4, 25.7, p["sign_red"])
    _extrude_box_xy(b, tx1, ty0, -3815.5, ty1 + 2.0, 0.0, 0.16, p["terrace_granite"])
    # Low granite curb island separating Tianfengli forecourt parking from bike lane (`X=-3815.8`) + shared bikes!
    _extrude_box_xy(b, -3816.4, 5604.0, -3815.2, 5658.0, 0.0, 0.28, p["terrace_granite"])
    add_shared_bikes_row(b, (-3814.2, 5610.0), (-3814.2, 5624.0), bike_mats, p["bike_tire"], p["steel_silver"], z_ground=0.06)
    add_shared_bikes_row(b, (-3814.2, 5648.0), (-3814.2, 5662.0), bike_mats, p["bike_tire"], p["steel_silver"], z_ground=0.06)

    # ------------------------------------------------------------------
    # 4. `HPL-04`: Hepingli Zone 7 South Gate Soviet 4F Red-Brick Pitched-Roof Slab (`和平里七区`)
    # ------------------------------------------------------------------
    sx0, sy0, sx1, sy1 = -3392.0, 5297.2, -3322.5, 5311.8
    z_eave = 13.2
    _extrude_box_xy(b, sx0, sy0, sx1, sy1, 0.0, 1.15, p["plinth_dark_stone"])
    b.quad((sx0, sy0, 1.15), (sx1, sy0, 1.15), (sx1, sy0, z_eave), (sx0, sy0, z_eave), p["soviet_rose_plaster"])
    b.quad((sx1, sy1, 1.15), (sx0, sy1, 1.15), (sx0, sy1, z_eave), (sx1, sy1, z_eave), p["soviet_rose_plaster"])
    b.quad((sx1, sy0, 1.15), (sx1, sy1, 1.15), (sx1, sy1, z_eave), (sx1, sy0, z_eave), p["soviet_red_brick"])
    b.quad((sx0, sy1, 1.15), (sx0, sy0, 1.15), (sx0, sy0, z_eave), (sx0, sy1, z_eave), p["soviet_red_brick"])
    _extrude_box_xy(b, sx0 - 0.48, sy0 - 0.58, sx1 + 0.48, sy1 + 0.58, z_eave - 0.32, z_eave + 0.12, p["soviet_cornice_white"])
    ym = 0.5 * (sy0 + sy1)
    z_ridge = z_eave + 2.85
    v_roof = [
        (sx0 - 0.48, sy0 - 0.58, z_eave + 0.12),
        (sx1 + 0.48, sy0 - 0.58, z_eave + 0.12),
        (sx1 + 0.48, sy1 + 0.58, z_eave + 0.12),
        (sx0 - 0.48, sy1 + 0.58, z_eave + 0.12),
        (sx0 - 0.48, ym, z_ridge),
        (sx1 + 0.48, ym, z_ridge),
    ]
    b.mesh(v_roof, [(0, 1, 5, 4), (2, 3, 4, 5)], p["soviet_roof_red"])
    b.mesh(
        [(sx0, sy0, z_eave), (sx0, sy1, z_eave), (sx0, ym, z_ridge), (sx1, sy0, z_eave), (sx1, sy1, z_eave), (sx1, ym, z_ridge)],
        [(1, 0, 2), (3, 4, 5)],
        p["soviet_red_brick"],
    )
    # Soviet red-brick rooftop chimney stacks & east gable attic vent window
    for ch_x in (sx0 + 14.0, sx0 + 34.0, sx0 + 54.0):
        _extrude_box_xy(b, ch_x - 0.55, ym - 0.45, ch_x + 0.55, ym + 0.45, z_eave + 1.4, z_ridge + 0.95, p["soviet_red_brick"])
        _extrude_box_xy(b, ch_x - 0.65, ym - 0.55, ch_x + 0.65, ym + 0.55, z_ridge + 0.95, z_ridge + 1.12, p["soviet_cornice_white"])
    _extrude_box_xy(b, sx1 - 0.05, ym - 0.65, sx1 + 0.10, ym + 0.65, z_eave + 0.65, z_eave + 1.65, p["soviet_cornice_white"])
    # 4 floors of protruding white enclosed balconies + casement windows + AC outdoor units
    for idx_bay, bx_c in enumerate(range(int(sx0 + 5), int(sx1 - 3), 6)):
        for lv_i in range(4):
            bz0 = 1.2 + lv_i * 3.0
            _extrude_box_xy(b, float(bx_c) - 1.55, sy0 - 0.65, float(bx_c) + 1.55, sy0, bz0, bz0 + 1.05, p["soviet_cornice_white"])
            _curtain_facade_rect(
                b, (float(bx_c) - 1.5, sy0 - 0.68), (float(bx_c) + 1.5, sy0 - 0.68), bz0 + 1.05, bz0 + 2.45,
                1.0, 1.4, p["clear_glass"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.06
            )
            if (idx_bay + lv_i) % 2 == 0:
                add_ac_unit(b, float(bx_c) + 2.15, sy0, bz0 + 1.65, (0.0, -1.0), p["ac_body"], p["ac_grille"])
    # East gable wall windows (`sx1`, visible in `HPL-04-R`)
    for lv_i in range(4):
        wz0 = 1.95 + lv_i * 3.0
        for wy_g in (sy0 + 3.4, sy1 - 3.4):
            _curtain_facade_rect(
                b, (sx1 + 0.05, wy_g - 0.9), (sx1 + 0.05, wy_g + 0.9), wz0, wz0 + 1.55,
                0.9, 1.55, p["clear_glass"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.07
            )
    # Slender black wrought-iron courtyard fence (`Y=5291.45`) + Zone 7 South Gate archway with 3D `和平里七区` plaque
    add_wrought_iron_compound_wall(b, (-3400.0, 5291.45), (-3321.5, 5291.45), p["hosp_grey_brick"], p["hosp_grey_brick"], p["tango_charcoal_a"], height=2.0)
    add_wrought_iron_compound_wall(b, (-3308.0, 5291.45), (-3240.0, 5291.45), p["hosp_grey_brick"], p["hosp_grey_brick"], p["tango_charcoal_a"], height=2.0)
    _extrude_box_xy(b, -3321.5, 5291.0, -3320.5, 5292.0, 0.0, 4.35, p["soviet_cornice_white"])
    _extrude_box_xy(b, -3309.0, 5291.0, -3308.0, 5292.0, 0.0, 4.35, p["soviet_cornice_white"])
    _extrude_box_xy(b, -3321.8, 5290.85, -3307.7, 5292.15, 3.85, 4.65, p["soviet_cornice_white"])
    signboard_3d(b, (-3314.75, 5290.82, 4.25), (0.0, -1.0), 6.2, 0.68, p["sign_red"], p["gold_emblem"], "和平里七区", p["gold_emblem"], depth=0.10)
    _extrude_box_xy(b, -3324.4, 5292.2, -3321.6, 5294.9, 0.0, 2.85, p["soviet_cornice_white"])
    _curtain_facade_rect(b, (-3324.4, 5292.15), (-3321.6, 5292.15), 0.95, 2.25, 0.9, 1.3, p["clear_glass"], p["dongdan_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.05)

    # ------------------------------------------------------------------
    # 5. `HPL-05`: Beijing Hepingli Hospital (`北京市和平里医院`)
    # ------------------------------------------------------------------
    hx0, hy0, hx1, hy1 = -4238.7, 5180.6, -4169.9, 5214.8
    _extrude_box_xy(b, hx0, hy0, hx1, hy1, 0.0, 19.2, p["hosp_white_plaster"])
    _extrude_box_xy(b, -4198.5, 5192.0, -4187.0, 5204.5, 19.2, 23.0, p["hosp_white_plaster"])
    bay_step = (hx1 - hx0 - 2.4) / 17.0
    for bi in range(17):
        wx0 = hx0 + 1.4 + bi * bay_step
        wx1 = wx0 + bay_step * 0.72
        for lv_i in range(5):
            wz0 = 1.1 + lv_i * 3.65
            wz1 = wz0 + 2.05
            _curtain_facade_rect(b, (wx1, hy1 + 0.05), (wx0, hy1 + 0.05), wz0, wz1, 1.1, 2.1, p["curtain_glass_dark"], p["subway_white_metal"], p["blind_cool"], p["blind_warm"], mullion_depth=0.06)
    # Outpatient canopy + 3D `门诊部` sign
    _extrude_box_xy(b, -4208.0, 5214.8, -4192.0, 5220.2, 3.85, 4.30, p["hosp_green_tile"])
    signboard_3d(b, (-4200.0, 5220.25, 4.65), (0.0, 1.0), 8.2, 0.88, p["hosp_white_plaster"], p["hosp_green_tile"], "北京市和平里医院 · 门诊楼", p["sign_red"], depth=0.12)
    _extrude_box_xy(b, hx0 - 4.0, 5214.8, hx1 + 2.0, 5230.5, 0.0, 0.14, p["terrace_granite"])

    # Traditional Grey-Brick Green-Glazed-Tile Screen Wall (`影壁` at `X=[-4191.5..-4179.5], Y=5230.15`) with pitched roof & 3D Gold Text!
    _extrude_box_xy(b, -4191.8, 5229.55, -4179.2, 5230.75, 0.0, 0.58, p["marble_white"])
    _extrude_box_xy(b, -4191.5, 5229.68, -4179.5, 5230.62, 0.58, 3.65, p["hosp_grey_brick"])
    pitched_chinese_roof(b, -4191.7, 5229.55, -4179.3, 5230.75, 3.65, 0.95, 0.55, p["hosp_green_tile"], p["hosp_green_tile"], beam_mat=p["imperial_beam_green"])
    signboard_3d(
        b,
        (-4185.5, 5230.66, 2.22),
        (0.0, 1.0),
        9.2,
        1.15,
        p["hosp_grey_brick"],
        p["marble_white"],
        "北京市和平里医院",
        p["gold_emblem"],
        depth=0.10,
    )
    # 1F Green-Glazed Gatehouse with glazed guard windows & Red-White Barrier Arm
    _extrude_box_xy(b, -4207.5, 5227.5, -4200.5, 5230.5, 0.0, 3.20, p["soviet_cornice_white"])
    _curtain_facade_rect(b, (-4201.0, 5230.54), (-4207.0, 5230.54), 1.05, 2.45, 1.5, 1.4, p["clear_glass"], p["dongdan_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.05)
    _curtain_facade_rect(b, (-4200.46, 5228.0), (-4200.46, 5230.1), 1.05, 2.45, 1.0, 1.4, p["clear_glass"], p["dongdan_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.05)
    pitched_chinese_roof(b, -4207.7, 5227.3, -4200.3, 5230.7, 3.20, 0.72, 0.45, p["hosp_green_tile"], p["hosp_green_tile"])
    _extrude_box_xy(b, -4199.8, 5229.6, -4199.2, 5230.2, 0.0, 1.18, p["pingan_orange"])
    _extrude_box_xy(b, -4199.2, 5229.82, -4192.5, 5229.98, 0.96, 1.08, p["sign_red"])
    _curtain_box(b, -4299.3, 5184.4, -4249.9, 5207.1, 0.0, 39.5, 2.4, 3.8, p["curtain_glass_blue"], p["bluestar_cream"], p["blind_cool"], p["blind_warm"], p["dongdan_charcoal"], mullion_depth=0.28)
    _extrude_box_xy(b, -4249.9, 5186.0, -4238.7, 5206.0, 0.0, 15.6, p["hosp_white_plaster"])

    # ------------------------------------------------------------------
    # 6. `HPL-06`: Ditan Park East Gate Plaza, Ornate Pitched-Roof 3-Bay 4-Pillar Pailou,
    #    6 Carved Stone Bollards, & Inner Tile-Coped Crimson Imperial Wall (`东天门`)
    # ------------------------------------------------------------------
    _extrude_box_xy(b, -3828.0, 4666.0, -3766.5, 4704.0, 0.0, 0.16, p["marble_white"])
    for by_bol in (4673.0, 4677.2, 4681.4, 4687.6, 4691.8, 4696.0):
        _extrude_box_xy(b, -3768.6, by_bol - 0.44, -3767.8, by_bol + 0.44, 0.16, 0.92, p["marble_white"])
        _extrude_box_xy(b, -3768.64, by_bol - 0.46, -3767.76, by_bol + 0.46, 0.50, 0.68, p["plinth_dark_stone"])

    # Ornate 3-Bay 4-Pillar Ditan East Gate Pailou (`X=-3775.8`, `Y_center=4685.0`)
    px_pl = -3775.8
    pillar_ys = [4677.4, 4681.3, 4688.7, 4692.6]
    for idx_p, py_p in enumerate(pillar_ys):
        top_z = 7.45 if idx_p in (1, 2) else 6.15
        # White marble plinth + crimson drum-stone base (`夹杆石`) + crimson column + cloud finial (`云罐`)
        _extrude_box_xy(b, px_pl - 0.78, py_p - 0.68, px_pl + 0.78, py_p + 0.68, 0.16, 0.48, p["marble_white"])
        _extrude_box_xy(b, px_pl - 0.62, py_p - 0.52, px_pl + 0.62, py_p + 0.52, 0.48, 1.25, p["imperial_crimson"])
        _tube(b, [(px_pl, py_p, 1.25), (px_pl, py_p, top_z)], 0.32, p["imperial_crimson"], sides=10)
        _extrude_box_xy(b, px_pl - 0.36, py_p - 0.36, px_pl + 0.36, py_p + 0.36, top_z, top_z + 0.55, p["imperial_gold_ridge"])

    # Center bay painted green-blue-gold architrave + pitched golden glazed-tile roof + `地坛` plaque + red lanterns
    _extrude_box_xy(b, px_pl - 0.38, 4681.3, px_pl + 0.38, 4688.7, 5.35, 6.45, p["imperial_beam_green"])
    _extrude_box_xy(b, px_pl - 0.42, 4681.3, px_pl + 0.42, 4688.7, 6.45, 6.85, p["imperial_bracket_blue"])
    pitched_chinese_roof(
        b, px_pl - 0.65, 4680.8, px_pl + 0.65, 4689.2,
        z_eave=6.85, rise=1.25, overhang=0.95,
        tile_mat=p["imperial_gold_tile"], ridge_mat=p["imperial_gold_ridge"], upturned=True,
    )
    signboard_3d(b, (px_pl + 0.44, 4685.0, 6.12), (1.0, 0.0), 2.5, 1.05, p["imperial_crimson"], p["gold_emblem"], "地 坛", p["gold_emblem"], depth=0.12)
    add_red_lantern(b, px_pl + 0.35, 4682.6, 5.32, p["lantern_red"], p["gold_emblem"], scale=1.05)
    add_red_lantern(b, px_pl + 0.35, 4687.4, 5.32, p["lantern_red"], p["gold_emblem"], scale=1.05)

    # Side bays painted lintels & pitched golden glazed-tile roofs
    for sy_a, sy_b in ((4677.4, 4681.3), (4688.7, 4692.6)):
        _extrude_box_xy(b, px_pl - 0.34, sy_a, px_pl + 0.34, sy_b, 4.45, 5.35, p["imperial_beam_green"])
        pitched_chinese_roof(
            b, px_pl - 0.55, sy_a - 0.25, px_pl + 0.55, sy_b + 0.25,
            z_eave=5.55, rise=0.98, overhang=0.82,
            tile_mat=p["imperial_gold_tile"], ridge_mat=p["imperial_gold_ridge"], upturned=True,
        )
        add_red_lantern(b, px_pl + 0.30, 0.5 * (sy_a + sy_b), 4.42, p["lantern_red"], p["gold_emblem"], scale=0.9)

    # Inner Ditan Crimson Imperial Wall (`X=-3829`) with authentic pitched dark-grey/green tile coping + `东天门` pitched pavilion!
    _extrude_box_xy(b, -3830.4, 4440.0, -3828.0, 4960.0, 0.0, 0.55, p["plinth_dark_stone"])
    _extrude_box_xy(b, -3830.2, 4440.0, -3828.2, 4960.0, 0.55, 4.65, p["imperial_crimson"])
    # Pitched tile coping along the entire 520m imperial red wall
    v_wall_roof = [
        (-3830.65, 4440.0, 4.60), (-3830.65, 4960.0, 4.60),
        (-3827.75, 4960.0, 4.60), (-3827.75, 4440.0, 4.60),
        (-3829.20, 4440.0, 5.22), (-3829.20, 4960.0, 5.22),
    ]
    b.mesh(v_wall_roof, [(1, 0, 4, 5), (3, 2, 5, 4)], p["imperial_grey_tile"])
    _extrude_box_xy(b, -3833.8, 4674.0, -3825.5, 4696.0, 0.0, 7.6, p["imperial_crimson"])
    pitched_chinese_roof(
        b, -3834.2, 4673.2, -3825.2, 4696.8,
        z_eave=7.6, rise=2.6, overhang=1.35,
        tile_mat=p["hosp_green_tile"], ridge_mat=p["imperial_gold_ridge"],
        beam_mat=p["imperial_beam_green"], bracket_mat=p["imperial_bracket_blue"],
    )

    # ------------------------------------------------------------------
    # 7. `HPL-07`: South Gateway Trio (`金鼎轩` + `糖果俱乐部 TANGO` + `12F 粉米色老北京住宅楼`)
    # ------------------------------------------------------------------
    # 7A. `金鼎轩` (`Jindingxuan` Ditan Flagship, `X=[-4036.0,-3985.2], Y=[4318.5,4353.5]`):
    #     Ornate Traditional Chinese Multi-Eave Golden Glazed-Tile Pavilion (`黄琉璃瓦重檐歇山/牌楼门头` + `金鼎轩`金字匾 + 红灯笼)!
    jx0, jy0, jx1, jy1 = -4036.0, 4318.5, -3985.2, 4353.5
    # White marble podium terrace & steps along East frontage
    _extrude_box_xy(b, jx0 - 0.6, jy0 - 0.6, jx1 + 2.8, jy1 + 0.6, 0.0, 0.45, p["marble_white"])
    # Deep crimson walls recessed 0.85m behind red perimeter colonnade (eliminates toy horizontal stripes!)
    _extrude_box_xy(b, jx0, jy0, jx1 - 0.85, jy1, 0.45, 15.6, p["imperial_crimson"])

    # Perimeter crimson columns (`朱红圆柱`) along East (`jx1`) and South (`jy0`) faces
    col_ys = [jy0 + 1.5 + i * 4.0 for i in range(9)]
    for py_c in col_ys:
        _extrude_box_xy(b, jx1 - 0.45, py_c - 0.45, jx1 + 0.45, py_c + 0.45, 0.45, 0.95, p["marble_white"])
        _tube(b, [(jx1, py_c, 0.95), (jx1, py_c, 15.4)], 0.27, p["imperial_crimson"], sides=10)
    for px_c in range(int(jx0 + 3), int(jx1), 5):
        _tube(b, [(float(px_c), jy0, 0.95), (float(px_c), jy0, 15.4)], 0.25, p["imperial_crimson"], sides=8)

    # Mahogany lattice dining windows (`木格花窗`) + warm interior dining glow + white marble terrace balustrades
    floor_zs = [(0.95, 3.45), (4.95, 7.25), (8.85, 11.05), (12.65, 14.75)]
    for fl_idx, (wz0, wz1) in enumerate(floor_zs):
        for py_a, py_b in zip(col_ys[:-1], col_ys[1:]):
            # Skip 1F center bays where the grand projecting entrance Pailou stands
            if fl_idx == 0 and 4329.0 <= 0.5 * (py_a + py_b) <= 4343.0:
                continue
            wy0, wy1 = py_a + 0.55, py_b - 0.55
            # Warm lit interior behind mahogany lattice glass
            b.quad((jx1 - 0.72, wy0, wz0), (jx1 - 0.72, wy1, wz0), (jx1 - 0.72, wy1, wz1), (jx1 - 0.72, wy0, wz1), p["dining_warm"])
            b.quad((jx1 - 0.58, wy0, wz0), (jx1 - 0.58, wy1, wz0), (jx1 - 0.58, wy1, wz1), (jx1 - 0.58, wy0, wz1), p["storefront_glass"])
            # Mahogany wood perimeter & lattice bars
            _extrude_box_xy(b, jx1 - 0.62, wy0 - 0.10, jx1 - 0.50, wy1 + 0.10, wz0 - 0.10, wz0 + 0.06, p["mahogany_wood"])
            _extrude_box_xy(b, jx1 - 0.62, wy0 - 0.10, jx1 - 0.50, wy1 + 0.10, wz1 - 0.06, wz1 + 0.10, p["mahogany_wood"])
            for sub_k in (0.25, 0.50, 0.75):
                ym_l = wy0 + (wy1 - wy0) * sub_k
                _extrude_box_xy(b, jx1 - 0.60, ym_l - 0.04, jx1 - 0.50, ym_l + 0.04, wz0, wz1, p["mahogany_wood"])
            _extrude_box_xy(b, jx1 - 0.60, wy0, jx1 - 0.50, wy1, 0.5 * (wz0 + wz1) - 0.04, 0.5 * (wz0 + wz1) + 0.04, p["mahogany_wood"])
            # Hanging red palace lantern in each bay!
            if fl_idx in (0, 1, 2):
                add_red_lantern(b, jx1 + 0.42, 0.5 * (py_a + py_b), wz1 + 0.45, p["lantern_red"], p["gold_emblem"], scale=0.88)

        # White marble carved balustrade (`汉白玉栏杆`) on 2F & 3F balconies
        if fl_idx in (1, 2):
            bz_rail = wz0 - 0.45
            _extrude_box_xy(b, jx1 - 0.12, jy0 + 1.0, jx1 + 0.12, jy1 - 1.0, bz_rail, bz_rail + 0.72, p["marble_white"])

    # Multi-eave pitched golden glazed-tile roofs + green/blue/gold painted architrave beams (`彩画额枋`) at each story!
    for z_tier, ov_h, r_h in ((4.25, 1.15, 0.78), (8.15, 1.10, 0.78), (11.95, 1.15, 0.82)):
        # Painted green/blue architrave beam
        _extrude_box_xy(b, jx0 - 0.15, jy0 - 0.15, jx1 + 0.22, jy1 + 0.15, z_tier - 0.52, z_tier - 0.14, p["imperial_beam_green"])
        _extrude_box_xy(b, jx0 - 0.25, jy0 - 0.25, jx1 + 0.32, jy1 + 0.25, z_tier - 0.14, z_tier + 0.04, p["imperial_bracket_blue"])
        # Sloped overhanging golden glazed-tile perimeter eave skirt (not a thick yellow block!)
        ex0, ey0, ex1, ey1 = jx0 - ov_h, jy0 - ov_h, jx1 + ov_h + 0.25, jy1 + ov_h
        ix0, iy0, ix1, iy1 = jx0 - 0.1, jy0 - 0.1, jx1 + 0.15, jy1 + 0.1
        ze_tip = z_tier + 0.08
        ze_top = z_tier + r_h
        b.quad((ex1, ey0, ze_tip), (ex1, ey1, ze_tip), (ix1, iy1, ze_top), (ix1, iy0, ze_top), p["imperial_gold_tile"])
        b.quad((ex0, ey0, ze_tip), (ex1, ey0, ze_tip), (ix1, iy0, ze_top), (ix0, iy0, ze_top), p["imperial_gold_tile"])
        b.quad((ex1, ey1, ze_tip), (ex0, ey1, ze_tip), (ix0, iy1, ze_top), (ix1, iy1, ze_top), p["imperial_gold_tile"])
    # Top 4F Grand Imperial Double-Eave Pitched Hip-and-Gable Golden Glazed-Tile Roof (`Z=15.6..18.6m`)
    pitched_chinese_roof(
        b, jx0, jy0, jx1 + 0.2, jy1,
        z_eave=15.65, rise=2.85, overhang=1.55,
        tile_mat=p["imperial_gold_tile"], ridge_mat=p["imperial_gold_ridge"],
        beam_mat=p["imperial_beam_green"], bracket_mat=p["imperial_bracket_blue"], upturned=True,
    )

    # Grand Projecting 2-Story Ornate Entrance Pailou Porch (`抱厦牌楼门头`, `X=[jx1..jx1+3.2], Y=[4329.5..4342.5]`)
    px_porch = jx1 + 2.65
    for py_p in (4330.2, 4334.0, 4338.0, 4341.8):
        _extrude_box_xy(b, px_porch - 0.45, py_p - 0.45, px_porch + 0.45, py_p + 0.45, 0.45, 1.05, p["marble_white"])
        _tube(b, [(px_porch, py_p, 1.05), (px_porch, py_p, 6.45)], 0.26, p["imperial_crimson"], sides=10)
    pitched_chinese_roof(
        b, jx1 - 0.2, 4329.4, px_porch + 0.4, 4342.6,
        z_eave=6.55, rise=1.65, overhang=1.10,
        tile_mat=p["imperial_gold_tile"], ridge_mat=p["imperial_gold_ridge"],
        beam_mat=p["imperial_beam_green"], bracket_mat=p["imperial_bracket_blue"], upturned=True,
    )
    # Iconic Black-Lacquer & Gold Calligraphy Plaque `金鼎轩` + Emerald `24小时营业` Sign + Palace Lanterns!
    signboard_3d(
        b,
        (px_porch + 0.45, 4336.0, 5.55),
        (1.0, 0.0),
        6.4,
        1.55,
        p["plaque_lacquer"],
        p["gold_emblem"],
        "金 鼎 轩",
        p["gold_emblem"],
        subtext="JINDINGXUAN · 始创于1993",
        sub_mat=p["gold_emblem"],
        depth=0.18,
    )
    signboard_3d(
        b,
        (jx1 + 0.35, 4336.0, 13.75),
        (1.0, 0.0),
        11.5,
        1.45,
        p["jdx_neon_green"],
        p["gold_emblem"],
        "金鼎轩 · 24小时营业",
        p["ivory_sign"],
        depth=0.16,
    )
    for ly_p in (4332.1, 4336.0, 4339.9):
        add_red_lantern(b, px_porch + 0.45, ly_p, 4.75, p["lantern_red"], p["gold_emblem"], scale=1.15)

    # 7B. `糖果俱乐部 TANGO` (`w917251004`, `X=[-4042.0,-3987.0], Y=[4284.5,4317.2], H=17.2m`):
    #     Sleek Matte Charcoal-Black / Dark-Slate Stone Modern Club with Subtle Geometric Relief & 3D `糖果 TANGO` Signage!
    tg_x0, tg_x1 = -4042.0, -3987.0
    _extrude_box_xy(b, tg_x0, 4284.5, tg_x1, 4317.2, 0.0, 1.35, p["plinth_dark_stone"])
    _extrude_box_xy(b, tg_x0, 4284.5, tg_x1, 4317.2, 1.35, 17.2, p["tango_charcoal_a"])
    # Subtle faceted geometric stone/metal relief panels across East & North club facade
    for idx_ty, ty_p in enumerate(range(4285, 4315, 4)):
        if 4296 <= ty_p <= 4303:
            continue  # Recessed entrance canyon
        for idx_tz, tz_p in enumerate((1.6, 5.4, 9.2, 13.0)):
            if (idx_ty + idx_tz) % 2 == 0:
                _extrude_box_xy(b, tg_x1 - 0.05, float(ty_p) + 0.15, tg_x1 + 0.16, float(ty_p) + 3.75, tz_p, tz_p + 3.55, p["tango_charcoal_b"])
    # Vertical architectural fin ribs framing the recessed glass entrance canyon (`Y=[4296.2..4304.2]`)
    for rib_y in (4295.8, 4304.6):
        _extrude_box_xy(b, tg_x1 - 0.2, rib_y - 0.28, tg_x1 + 0.42, rib_y + 0.28, 0.0, 17.35, p["tango_charcoal_b"])
    _extrude_box_xy(b, tg_x1 - 0.5, 4295.6, tg_x1 + 2.45, 4304.8, 4.05, 4.48, p["dongdan_trim"])
    b.quad((tg_x1 + 0.06, 4296.4, 0.2), (tg_x1 + 0.06, 4304.0, 0.2), (tg_x1 + 0.06, 4304.0, 4.05), (tg_x1 + 0.06, 4296.4, 4.05), p["storefront_glass"])
    _extrude_box_xy(b, tg_x1 - 0.45, 4297.0, tg_x1 - 0.20, 4303.4, 0.25, 3.85, p["dining_warm"])

    # Direct 3D Cut-Out Metallic Signage `糖果 TANGO` (NO solid yellow block!) + Upper-Left White Institutional Text
    yaw_east = wall_text_yaw(1.0, 0.0)
    b.text_3d("糖果 TANGO", (tg_x1 + 0.22, 4309.2, 11.2), 1.75, p["tango_gold_sign"], local_yaw=yaw_east, max_width=12.0, bold=True, depth=0.14)
    b.text_3d("STAR LIVE · 雍和宫店", (tg_x1 + 0.22, 4309.2, 9.2), 0.72, p["ivory_sign"], local_yaw=yaw_east, max_width=11.0, bold=True, depth=0.08)
    b.text_3d("北京市民族文化交流中心", (tg_x1 + 0.20, 4290.4, 14.6), 0.78, p["ivory_sign"], local_yaw=yaw_east, max_width=9.5, bold=True, depth=0.08)

    # Recessed 3F Light-Grey Commercial Mid-Block (`Y=[4270.2..4284.5], X_east=-3989.2, H=12.4m`) — now fully fenestrated with 1F shops!
    mx1 = tg_x1 - 2.2
    _extrude_box_xy(b, tg_x0 + 4.0, 4270.2, mx1, 4284.5, 0.0, 12.4, p["tango_grey_panel"])
    _extrude_box_xy(b, tg_x0 + 3.8, 4270.0, mx1 + 0.2, 4284.7, 12.15, 12.55, p["dongdan_charcoal"])
    for wz0_m in (5.0, 8.7):
        _curtain_facade_rect(b, (mx1 + 0.05, 4271.4), (mx1 + 0.05, 4283.3), wz0_m, wz0_m + 2.1, 2.2, 2.1, p["curtain_glass_dark"], p["soviet_cornice_white"], p["blind_cool"], p["blind_warm"], mullion_depth=0.08)
    b.quad((mx1 + 0.06, 4271.5, 0.2), (mx1 + 0.06, 4283.2, 0.2), (mx1 + 0.06, 4283.2, 3.35), (mx1 + 0.06, 4271.5, 3.35), p["storefront_glass"])
    signboard_3d(b, (mx1 + 0.08, 4277.3, 3.82), (1.0, 0.0), 10.6, 0.78, p["ad_teal"], p["ivory_sign"], "便利超市 · 咖啡茶饮", p["ivory_sign"], depth=0.12)

    # 7C. Adjacent 12F 1990s Beijing Residential Block (`X=[-4026.5,-3991.2], Y=[4248.2,4270.0], H=36.6m, 12F`):
    #     Warm Pinkish-Tan / Terracotta-Beige Plaster + Recessed Balconies + AC Outdoor Units + 1F Convenience Shopfronts!
    ax0, ay0, ax1, ay1 = -4026.5, 4248.2, -3991.2, 4270.0
    _extrude_box_xy(b, ax0, ay0, ax1, ay1, 0.0, 3.95, p["plinth_dark_stone"])
    _extrude_box_xy(b, ax0, ay0, ax1, ay1, 3.95, 36.6, p["apt_warm_beige"])
    # Pinkish-terracotta vertical architectural bays on East & South faces (authentic 1990s Beijing residential palette!)
    for by_s0, by_s1 in ((ay0 + 0.4, ay0 + 6.8), (ay1 - 6.8, ay1 - 0.4)):
        _extrude_box_xy(b, ax1 - 0.12, by_s0, ax1 + 0.10, by_s1, 3.95, 36.4, p["apt_pinkish_tan"])
    for bx_s0, bx_s1 in ((ax0 + 1.5, ax0 + 10.5), (ax0 + 19.5, ax1 - 2.0)):
        _extrude_box_xy(b, bx_s0, ay0 - 0.10, bx_s1, ay0 + 0.12, 3.95, 36.4, p["apt_pinkish_tan"])

    # 1F Convenience Shopfronts along East (`ax1`) & South (`ay0`) street corner
    b.quad((ax1 + 0.06, ay0 + 1.2, 0.2), (ax1 + 0.06, ay1 - 1.2, 0.2), (ax1 + 0.06, ay1 - 1.2, 3.25), (ax1 + 0.06, ay0 + 1.2, 3.25), p["storefront_glass"])
    _extrude_box_xy(b, ax1 - 0.35, ay0 + 1.5, ax1 - 0.12, ay1 - 1.5, 0.25, 3.15, p["shop_lit"])
    signboard_3d(b, (ax1 + 0.10, ay0 + 6.2, 3.58), (1.0, 0.0), 9.0, 0.72, p["sign_red"], p["ivory_sign"], "京客隆便民超市", p["ivory_sign"], depth=0.12)
    signboard_3d(b, (ax1 + 0.10, ay0 + 15.8, 3.58), (1.0, 0.0), 8.6, 0.72, p["jdx_neon_green"], p["ivory_sign"], "老北京家常菜 · 药店", p["ivory_sign"], depth=0.12)
    signboard_3d(b, (0.5 * (ax0 + ax1), ay0 - 0.10, 3.58), (0.0, -1.0), 22.0, 0.72, p["ad_amber"], p["ivory_sign"], "社区便民服务 · 烟酒水果 · 五金建材", p["ivory_sign"], depth=0.12)

    # Floors 2..12: Protruding enclosed white-framed balconies + recessed casement windows + split AC outdoor units!
    for lv_i in range(1, 12):
        fz0 = 1.0 + lv_i * 2.95
        # East facade (`ax1`): central protruding white enclosed balcony bay + flanking recessed windows + AC units
        _extrude_box_xy(b, ax1, ay0 + 7.2, ax1 + 0.62, ay1 - 7.2, fz0, fz0 + 1.02, p["apt_warm_beige"])
        _curtain_facade_rect(
            b, (ax1 + 0.64, ay0 + 7.25), (ax1 + 0.64, ay1 - 7.25), fz0 + 1.02, fz0 + 2.32,
            1.45, 1.3, p["clear_glass"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.06
        )
        for wy_side, ac_off in ((ay0 + 3.5, 2.1), (ay1 - 3.5, -2.1)):
            _curtain_facade_rect(
                b, (ax1 + 0.13, wy_side - 1.5), (ax1 + 0.13, wy_side + 1.5), fz0 + 0.75, fz0 + 2.15,
                1.0, 1.4, p["curtain_glass_dark"], p["soviet_cornice_white"], p["blind_cool"], p["blind_warm"], mullion_depth=0.06
            )
            if (lv_i + int(ac_off)) % 2 == 0:
                add_ac_unit(b, ax1 + 0.10, wy_side + ac_off, fz0 + 1.35, (1.0, 0.0), p["ac_body"], p["ac_grille"])
        # South facade (`ay0`, prominent foreground of `Pano_HPL_07_R`!): 3 enclosed balcony bays + recessed windows + AC units
        for bx_bal in (ax0 + 6.0, ax0 + 15.2, ax0 + 24.4):
            _extrude_box_xy(b, bx_bal - 2.4, ay0 - 0.58, bx_bal + 2.4, ay0, fz0, fz0 + 1.00, p["soviet_cornice_white"])
            _curtain_facade_rect(
                b, (bx_bal - 2.35, ay0 - 0.60), (bx_bal + 2.35, ay0 - 0.60), fz0 + 1.00, fz0 + 2.30,
                1.2, 1.3, p["clear_glass"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.06
            )
            if (lv_i + int(abs(bx_bal))) % 2 == 1:
                add_ac_unit(b, bx_bal + 3.25, ay0 - 0.08, fz0 + 1.35, (0.0, -1.0), p["ac_body"], p["ac_grille"])
    # Rooftop cornice & elevator penthouse
    _extrude_box_xy(b, ax0 - 0.25, ay0 - 0.25, ax1 + 0.25, ay1 + 0.25, 36.6, 37.05, p["soviet_cornice_white"])
    _extrude_box_xy(b, ax0 + 9.0, ay0 + 5.5, ax1 - 7.5, ay1 - 5.5, 37.05, 39.8, p["apt_pinkish_tan"])

    # ------------------------------------------------------------------
    # 8. `HPL-08`: COFCO Landmark Plaza (`中粮置地广场`) + PingAn Bank + Footbridge + Transit Shelter
    # ------------------------------------------------------------------
    cx0, cx1 = -4627.3, -4562.0
    _extrude_box_xy(b, cx0, 4410.1, cx1, 4496.0, 0.0, 6.0, p["cofco_base_granite"])
    b.quad((cx0 - 0.08, 4414.0, 0.3), (cx0 - 0.08, 4492.0, 0.3), (cx0 - 0.08, 4492.0, 4.9), (cx0 - 0.08, 4414.0, 4.9), p["storefront_glass"])
    _extrude_box_xy(b, cx0 - 4.8, 4445.0, cx0 + 0.2, 4461.0, 5.2, 5.75, p["cofco_dark_stone"])
    signboard_3d(b, (cx0 - 4.85, 4453.0, 5.50), (-1.0, 0.0), 9.5, 0.62, p["cofco_dark_stone"], p["steel_silver"], "中粮置地广场  COFCO PLAZA", p["ivory_sign"], depth=0.10)
    for fy_pole in (4435.0, 4438.5, 4442.0):
        _tube(b, [(cx0 - 5.5, fy_pole, 0.0), (cx0 - 5.5, fy_pole, 13.5)], 0.09, p["steel_silver"], sides=6)
    for ty_a, ty_b in ((4410.1, 4449.0), (4457.0, 4496.0)):
        _curtain_box(b, cx0, ty_a, cx1, ty_b, 6.0, 68.5, 1.65, 4.0, p["curtain_glass_dark"], p["cofco_dark_stone"], p["blind_cool"], p["blind_warm"], p["cofco_dark_stone"], mullion_depth=0.34)
    # Upper tower COFCO emblem facing West onto Andingmenwai Ave
    b.text_3d("COFCO 中粮置地广场", (cx0 - 0.42, 4478.0, 64.5), 1.9, p["ivory_sign"], local_yaw=wall_text_yaw(-1.0, 0.0), max_width=18.0, bold=True, depth=0.14)
    _curtain_box(b, cx0 + 4.5, 4448.8, cx1 - 4.5, 4457.2, 6.0, 66.5, 2.2, 4.0, p["clear_glass"], p["cofco_dark_stone"], p["blind_warm"], p["blind_cool"], p["cofco_dark_stone"], mullion_depth=0.14)
    # 4F Stepped Chamfered Annex + 2F PingAn Bank Wing
    _extrude_box_xy(b, cx0 - 2.5, 4496.0, cx1 - 12.0, 4526.0, 0.0, 5.2, p["cofco_base_granite"])
    _curtain_box(b, cx0 - 2.8, 4496.0, cx1 - 12.0, 4526.0, 5.2, 19.2, 2.6, 4.5, p["clear_glass"], p["cofco_dark_stone"], p["blind_warm"], p["blind_cool"], p["cofco_dark_stone"], mullion_depth=0.28)
    _extrude_box_xy(b, cx0 - 3.1, 4495.8, cx1 - 11.8, 4526.2, 18.5, 19.5, p["cofco_dark_stone"])
    _curtain_box(b, cx0 - 2.2, 4526.0, cx1 - 18.0, 4549.1, 0.0, 11.2, 2.8, 4.6, p["clear_glass"], p["cofco_dark_stone"], p["blind_warm"], p["blind_cool"], p["cofco_dark_stone"], mullion_depth=0.22)
    signboard_3d(b, (cx0 - 2.25, 4537.5, 4.35), (-1.0, 0.0), 15.5, 1.05, p["pingan_orange"], p["steel_silver"], "平安银行  PING AN BANK", p["ivory_sign"], depth=0.14)
    # Granite front plaza + Andingmenwai Pedestrian Footbridge with glass parapets & central pier + Bus Stop Shelter
    _extrude_box_xy(b, -4641.5, 4408.0, cx0 + 0.5, 4550.0, 0.0, 0.15, p["cofco_base_granite"])
    _extrude_box_xy(b, -4686.0, 4551.0, -4641.0, 4555.2, 5.4, 6.3, p["steel_silver"])
    b.quad((-4686.0, 4551.0, 6.3), (-4641.0, 4551.0, 6.3), (-4641.0, 4551.0, 7.45), (-4686.0, 4551.0, 7.45), p["clear_glass"])
    _tube(b, [(-4686.0, 4551.0, 7.48), (-4641.0, 4551.0, 7.48)], 0.05, p["steel_silver"], sides=6)
    _tube(b, [(-4662.2, 4553.1, 0.0), (-4662.2, 4553.1, 5.4)], 0.45, p["cofco_base_granite"], sides=10)
    b.quad((-4643.5, 4533.0, 0.15), (-4641.5, 4533.0, 0.15), (-4641.5, 4551.0, 5.6), (-4643.5, 4551.0, 5.6), p["steel_silver"])
    b.quad((-4643.5, 4533.0, 1.15), (-4643.5, 4551.0, 6.6), (-4643.5, 4551.0, 5.6), (-4643.5, 4533.0, 0.15), p["clear_glass"])
    # Bus stop shelter (`地坛西门站`, visible in `HPL-08-R`)
    _extrude_box_xy(b, -4649.8, 4496.0, -4647.8, 4506.5, 3.05, 3.25, p["dongdan_charcoal"])
    for by_s in (4496.5, 4506.0):
        _tube(b, [(-4648.4, by_s, 0.0), (-4648.4, by_s, 3.08)], 0.08, p["steel_silver"], sides=6)
    signboard_3d(b, (-4648.4, 4501.2, 1.75), (-1.0, 0.0), 3.4, 1.65, p["ad_teal"], p["steel_silver"], "地坛西门站", p["ivory_sign"], depth=0.12)

    # ------------------------------------------------------------------
    # 9. `HPL-09` & `HPL-10`: North 3rd Ring Skyline Landmarks & Hepingli East St Corner
    # ------------------------------------------------------------------
    _curtain_box(b, -3920.0, 6411.9, -3862.4, 6428.6, 0.0, 56.0, 3.2, 3.6, p["curtain_glass_dark"], p["bluestar_cream"], p["blind_warm"], p["blind_cool"], p["bluestar_cream"], mullion_depth=0.35)
    signboard_3d(b, (-3878.0, 6411.8, 53.2), (0.0, -1.0), 22.0, 3.2, p["subway_navy"], p["bluestar_cream"], "BLUESTAR 中国蓝星", p["ivory_sign"], depth=0.25)
    _curtain_box(b, -3787.5, 6415.4, -3760.2, 6498.3, 0.0, 70.0, 2.5, 3.8, p["curtain_glass_blue"], p["guizhou_silver"], p["blind_cool"], p["blind_warm"], p["guizhou_silver"], mullion_depth=0.22)
    signboard_3d(b, (-3787.6, 6434.0, 64.0), (-1.0, 0.0), 16.0, 3.8, p["sign_red"], p["guizhou_silver"], "贵州大厦", p["ivory_sign"], depth=0.25)
    _build_subway_pavilion(b, p, -3876.0, 6317.8, -3863.5, 6324.4, open_east=True, station_label="5号线 和平西桥站 A")
    _build_subway_pavilion(b, p, -3792.0, 6313.0, -3779.0, 6320.0, open_east=False, station_label="5号线 和平西桥站 B")

    # HPL-10 SW Corner 7F Grey Stone Cinema/Commercial Building (`金鸡百花影城`) + Multi-Shop 1F Frontage + Police Kiosk
    _extrude_box_xy(b, -3349.0, 6289.5, -3248.0, 6338.5, 0.0, 26.5, p["cinema_grey_stone"])
    b.quad((-3247.9, 6338.6, 0.2), (-3315.0, 6338.6, 0.2), (-3315.0, 6338.6, 3.4), (-3247.9, 6338.6, 3.4), p["storefront_glass"])
    _extrude_box_xy(b, -3314.5, 6338.1, -3248.5, 6338.4, 0.25, 3.25, p["shop_lit"])
    signboard_3d(b, (-3257.0, 6338.62, 3.95), (0.0, 1.0), 16.0, 0.95, p["pingan_orange"], p["ivory_sign"], "正新鸡排 · 台湾盐酥鸡", p["ivory_sign"], depth=0.16)
    signboard_3d(b, (-3276.0, 6338.62, 3.95), (0.0, 1.0), 18.0, 0.95, p["sign_red"], p["gold_emblem"], "金鸡百花影城 · 咖啡茶饮", p["ivory_sign"], depth=0.16)
    signboard_3d(b, (-3298.0, 6338.62, 3.95), (0.0, 1.0), 20.0, 0.95, p["ad_teal"], p["ivory_sign"], "好邻居便利店 · 社区大药房", p["ivory_sign"], depth=0.16)
    signboard_3d(
        b,
        (-3258.5, 6338.65, 11.4),
        (0.0, 1.0),
        19.0,
        9.2,
        p["billboard_indigo"],
        p["steel_silver"],
        "金鸡百花影城",
        p["ivory_sign"],
        subtext="IMAX 激光巨幕 · 杜比全景声",
        sub_mat=p["gold_emblem"],
        depth=0.22,
    )
    signboard_3d(
        b,
        (-3247.92, 6326.5, 11.4),
        (1.0, 0.0),
        18.0,
        9.2,
        p["billboard_indigo"],
        p["steel_silver"],
        "爱影电影文化中心",
        p["ivory_sign"],
        subtext="餐饮 · 影院 · 休闲生活",
        sub_mat=p["ad_cream"],
        depth=0.22,
    )
    for lv_i in range(1, 7):
        wz0 = 1.0 + lv_i * 3.7
        _curtain_facade_rect(b, (-3248.0, 6338.58), (-3348.0, 6338.58), wz0, wz0 + 2.0, 3.4, 2.0, p["curtain_glass_dark"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.08)

    # 1F Police Kiosk (`治安巡逻警务站`) at NE forecourt `(-3253, 6343.2)`
    _extrude_box_xy(b, -3258.5, 6341.0, -3249.5, 6346.2, 0.0, 3.1, p["soviet_cornice_white"])
    b.quad((-3249.5, 6346.25, 0.4), (-3258.5, 6346.25, 0.4), (-3258.5, 6346.25, 2.65), (-3249.5, 6346.25, 2.65), p["clear_glass"])
    _extrude_box_xy(b, -3259.2, 6340.4, -3248.8, 6346.8, 3.1, 3.55, p["subway_navy"])
    signboard_3d(b, (-3254.0, 6346.85, 3.32), (0.0, 1.0), 8.6, 0.46, p["subway_navy"], p["ivory_sign"], "和平里治安巡逻警务工作站", p["ivory_sign"], depth=0.08)

    return {"bespoke_complexes": 10}
