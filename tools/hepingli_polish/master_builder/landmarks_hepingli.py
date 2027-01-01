"""Layer 2 of Greater Hepingli (`BeijingHepingli`) 5-Layer Reconstruction:
Bespoke 1:1 Stereo-Verified Landmarks (`HPL-01` .. `HPL-10`).

Every dimension, setback, material color, window band, signage fascia, and entrance canopy
is cross-verified from the 10 `HPL_001` stereo `F/R` pairs (`evidence.md` & `report.md`),
strictly NEVER touching the 2 independent blind holdouts (`HPL-HO1-S`, `HPL-HO2-S`).
"""

from __future__ import annotations

import math
from typing import Any, Dict

import shapely as s

from ir_model import DistrictIR, triangulate_shapely_polygon


def make_landmark_palette(ir: DistrictIR) -> Dict[str, int]:
    p: Dict[str, int] = {}
    # Translucent curtain & storefront glass (`M_AS2_ArchGlass_V2` via `mesh_exporter.py`)
    p["curtain_glass_blue"] = ir.mat("HPL_curtain_glass_blue", "#4b6982", kind="glass", rough=0.08, metal=0.18)
    p["curtain_glass_dark"] = ir.mat("HPL_curtain_glass_dark", "#354a5c", kind="glass", rough=0.09, metal=0.22)
    p["clear_glass"] = ir.mat("HPL_clear_glass_annex", "#6a8899", kind="glass", rough=0.07, metal=0.10)
    p["storefront_glass"] = ir.mat("HPL_storefront_glass", "#567282", kind="glass", rough=0.08, metal=0.08)

    # Interior daytime office blinds & lit retail backers (eliminates black glass voids!)
    p["blind_warm"] = ir.mat("HPL_office_blind_warm", "#d7d0c2", rough=0.78)
    p["blind_cool"] = ir.mat("HPL_office_blind_cool", "#c2ccd4", rough=0.76)
    p["shop_lit"] = ir.mat("HPL_shop_interior_lit", "#ffecc9", rough=0.35, emit=1.25)

    # Dongdan Market (`HPL-02`): 4F dark charcoal stone/brick + grey stone terrace wall + red supermarket header
    p["dongdan_charcoal"] = ir.mat("HPL_dongdan_charcoal_stone", "#383b40", rough=0.74)
    p["dongdan_trim"] = ir.mat("HPL_dongdan_metal_trim", "#585e66", rough=0.45, metal=0.55)
    p["terrace_granite"] = ir.mat("HPL_terrace_grey_granite", "#7d8084", rough=0.68)
    p["sign_red"] = ir.mat("HPL_sign_red_market", "#b82924", rough=0.42, emit=0.55)

    # Tianfengli Mall (`HPL-03`) & Beijing Business Today (`北京商报`)
    p["tfl_indigo_a"] = ir.mat("HPL_tfl_indigo_metal_a", "#263159", rough=0.44, metal=0.42)
    p["tfl_indigo_b"] = ir.mat("HPL_tfl_indigo_metal_b", "#313f70", rough=0.38, metal=0.48)
    p["tfl_led_mesh"] = ir.mat("HPL_tfl_white_led_mesh", "#eef2f7", rough=0.32, emit=0.95)
    p["tfl_lightbox"] = ir.mat("HPL_tfl_white_lightbox", "#e4e9ef", rough=0.36, emit=0.65)
    p["bbt_blue_conc"] = ir.mat("HPL_bbt_bluegrey_concrete", "#53687d", rough=0.72)
    p["bbt_cream_trim"] = ir.mat("HPL_bbt_cream_frame", "#c9c4b8", rough=0.74)
    p["bbt_brown_louver"] = ir.mat("HPL_bbt_brown_metal_louver", "#59483b", rough=0.52, metal=0.38)
    p["steel_silver"] = ir.mat("HPL_steel_silver_metal", "#adb5bd", rough=0.36, metal=0.72)

    # Subway Line 5 (`HPL-01`) & Soviet Zone 7 (`HPL-04`)
    p["subway_white_metal"] = ir.mat("HPL_subway_white_metal", "#e6eaee", rough=0.36, metal=0.35)
    p["subway_navy"] = ir.mat("HPL_subway_navy_sign", "#193f7a", rough=0.34, emit=0.65)
    p["soviet_red_brick"] = ir.mat("HPL_soviet_red_brick", "#8e4638", rough=0.82)
    p["soviet_rose_plaster"] = ir.mat("HPL_soviet_rose_plaster", "#c4a395", rough=0.78)
    p["soviet_roof_red"] = ir.mat("HPL_soviet_roof_red_tile", "#7d3b32", rough=0.72)
    p["soviet_cornice_white"] = ir.mat("HPL_soviet_cornice_plaster", "#e3dfd7", rough=0.72)
    p["plinth_dark_stone"] = ir.mat("HPL_plinth_dark_granite", "#56585c", rough=0.76)

    # Hepingli Hospital (`HPL-05`)
    p["hosp_white_plaster"] = ir.mat("HPL_hosp_white_plaster", "#e2e5e6", rough=0.68)
    p["hosp_green_tile"] = ir.mat("HPL_hosp_green_glazed_tile", "#285e43", rough=0.32, metal=0.14)
    p["hosp_grey_brick"] = ir.mat("HPL_hosp_grey_brick", "#686c70", rough=0.82)
    p["gold_emblem"] = ir.mat("HPL_gold_metal_sign", "#d9ad42", rough=0.32, metal=0.68, emit=0.45)

    # Ditan East Gate (`HPL-06`) & Jindingxuan / Tango / 10F (`HPL-07`)
    p["imperial_crimson"] = ir.mat("HPL_imperial_crimson_wall", "#8f2924", rough=0.74)
    p["imperial_gold_tile"] = ir.mat("HPL_imperial_gold_roof", "#c99126", rough=0.32, metal=0.18)
    p["marble_white"] = ir.mat("HPL_marble_white_stone", "#dedbd2", rough=0.64)
    p["jdx_neon_green"] = ir.mat("HPL_jdx_neon_green", "#2bb557", rough=0.35, emit=1.15)
    p["tango_black_metal"] = ir.mat("HPL_tango_black_perforated_metal", "#212327", rough=0.48, metal=0.58)
    p["tango_grey_panel"] = ir.mat("HPL_tango_recessed_grey_panel", "#a4a7ab", rough=0.62, metal=0.22)
    p["tango_yellow_sign"] = ir.mat("HPL_tango_yellow_sign", "#f2b728", rough=0.34, emit=1.25)
    p["apt_purple"] = ir.mat("HPL_apt_rose_purple_plaster", "#8d5b68", rough=0.76)
    p["apt_cream"] = ir.mat("HPL_apt_warm_cream_plaster", "#cbb68d", rough=0.76)

    # COFCO Landmark Plaza (`HPL-08`) & North 3rd Ring Towers (`HPL-09`, `HPL-10`)
    p["cofco_dark_stone"] = ir.mat("HPL_cofco_dark_granite_fin", "#363a3f", rough=0.46, metal=0.28)
    p["cofco_base_granite"] = ir.mat("HPL_cofco_light_granite", "#b9b6ae", rough=0.52)
    p["pingan_orange"] = ir.mat("HPL_pingan_orange_sign", "#d94f21", rough=0.36, emit=0.85)
    p["bluestar_cream"] = ir.mat("HPL_bluestar_cream_stone", "#d6d1c4", rough=0.66)
    p["guizhou_silver"] = ir.mat("HPL_guizhou_silver_metal", "#9ba4ad", rough=0.38, metal=0.62)
    p["cinema_grey_stone"] = ir.mat("HPL_cinema_grey_stone", "#86898e", rough=0.72)
    p["billboard_purple"] = ir.mat("HPL_cinema_billboard", "#3f3878", rough=0.38, emit=0.55)
    return p


def _extrude_box_xy(b: Any, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int, cap_top: bool = True) -> None:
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
    if L < 1.0 or z1 <= z0 + 0.4:
        return
    ux, uy = dx_raw / L, dy_raw / L
    nx, ny = uy, -ux  # outward normal for CCW wall p0->p1

    # Translucent outer glass sheet
    b.quad((p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1), glass_mat)

    # Recessed daytime office interior blind bands (0.42m behind glass)
    ix0, iy0 = p0[0] - nx * 0.42, p0[1] - ny * 0.42
    ix1, iy1 = p1[0] - nx * 0.42, p1[1] - ny * 0.42
    zf = z0
    fi = 0
    while zf < z1 - 0.15:
        zt = min(z1, zf + floor_h)
        bm = blind_a if (fi % 2 == 0) else blind_b
        b.quad((ix0, iy0, zf), (ix1, iy1, zf), (ix1, iy1, zt), (ix0, iy0, zt), bm)
        # Horizontal spandrel transoms
        tx0, ty0 = p0[0] + nx * 0.04, p0[1] + ny * 0.04
        tx1, ty1 = p1[0] + nx * 0.04, p1[1] + ny * 0.04
        b.quad((tx0, ty0, zt - 0.22), (tx1, ty1, zt - 0.22), (tx1, ty1, zt), (tx0, ty0, zt), mullion_mat)
        zf += floor_h
        fi += 1

    # 3D protruding vertical mullions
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


def _build_subway_pavilion(b: Any, p: Dict[str, int], x0: float, y0: float, x1: float, y1: float, open_east: bool = True) -> None:
    _extrude_box_xy(b, x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, 0.0, 0.24, p["terrace_granite"])
    h_roof = 3.55
    # Corner white steel posts
    for px in (x0 + 0.16, x1 - 0.16):
        for py in (y0 + 0.16, y1 - 0.16):
            _extrude_box_xy(b, px - 0.14, py - 0.14, px + 0.14, py + 0.14, 0.24, h_roof, p["subway_white_metal"])
    # Glass walls on 3 sides
    b.quad((x0, y0, 0.24), (x1, y0, 0.24), (x1, y0, 2.95), (x0, y0, 2.95), p["clear_glass"])
    b.quad((x1, y1, 0.24), (x0, y1, 0.24), (x0, y1, 2.95), (x1, y1, 2.95), p["clear_glass"])
    if open_east:
        b.quad((x0, y1, 0.24), (x0, y0, 0.24), (x0, y0, 2.95), (x0, y1, 2.95), p["clear_glass"])
    else:
        b.quad((x1, y0, 0.24), (x1, y1, 0.24), (x1, y1, 2.95), (x1, y0, 2.95), p["clear_glass"])
    # White roof frame & deep-blue Beijing Subway Line 5 fascia + [M] totem
    _extrude_box_xy(b, x0 - 0.35, y0 - 0.35, x1 + 0.35, y1 + 0.35, 2.95, h_roof, p["subway_white_metal"])
    fx = x1 + 0.38 if open_east else x0 - 0.38
    _extrude_box_xy(b, fx - 0.08, y0 + 0.3, fx + 0.08, y1 - 0.3, 3.04, 3.46, p["subway_navy"])
    tx = (x1 + 1.35) if open_east else (x0 - 1.35)
    ty = 0.5 * (y0 + y1)
    _extrude_box_xy(b, tx - 0.28, ty - 0.18, tx + 0.28, ty + 0.18, 0.0, 4.35, p["subway_navy"])
    _extrude_box_xy(b, tx - 0.24, ty - 0.22, tx + 0.24, ty + 0.22, 3.65, 4.18, p["tfl_lightbox"])


def build_all_hepingli_landmarks(ir: DistrictIR) -> Dict[str, Any]:
    p = make_landmark_palette(ir)
    b = ir.batch("hepingli_landmarks")

    # ------------------------------------------------------------------
    # 1. `HPL-01`: Subway Line 5 Hepingli Beijie Station Exits (A2 right at NW crossroad corner + A1/D/C)
    # ------------------------------------------------------------------
    _build_subway_pavilion(b, p, -3808.5, 5274.2, -3798.2, 5281.2, open_east=True)   # Exit A2 (NW crossroad corner, visible in HPL-01-F/R!)
    _build_subway_pavilion(b, p, -3844.5, 5276.8, -3831.0, 5284.0, open_east=True)   # Exit A1 (west along North St)
    _build_subway_pavilion(b, p, -3843.5, 5228.5, -3830.5, 5235.2, open_east=True)   # Exit D (SW quadrant)
    _build_subway_pavilion(b, p, -3738.5, 5230.2, -3725.5, 5237.2, open_east=False)  # Exit C (SE quadrant)

    # ------------------------------------------------------------------
    # 2. `HPL-02`: Dongdan Market (`东单菜市场 · 和平里西街1号`, `w916929359`, X=[-3835.8,-3811.8], Y=[5056.7,5125.5])
    #    4F dark charcoal stone/brick (17.2m), NE 2-4F blue-grey glass curtain corner,
    #    2F & 4F continuous ribbon windows, 3F 3 square windows, recessed 1F red entrance, 1.2m grey stone terrace wall!
    # ------------------------------------------------------------------
    dx0, dy0, dx1, dy1 = -3835.8, 5056.7, -3811.8, 5125.5
    # Main dark charcoal stone massing (leaving 1F east entrance recessed 3.2m on Y=[5064..5112] and NE glass block on Y=[5112..5125.5])
    _extrude_box_xy(b, dx0, dy0, dx1 - 3.2, dy1, 0.0, 17.2, p["dongdan_charcoal"])
    _extrude_box_xy(b, dx1 - 3.2, dy0, dx1, 5064.0, 0.0, 17.2, p["dongdan_charcoal"])
    _extrude_box_xy(b, dx1 - 3.2, 5064.0, dx1, 5112.0, 4.4, 17.2, p["dongdan_charcoal"])
    # Recessed 1F supermarket entrance + red header sign + lit glass doors
    _extrude_box_xy(b, dx1 - 3.15, 5074.0, dx1 - 2.95, 5102.0, 0.35, 3.65, p["shop_lit"])
    b.quad((dx1 - 2.9, 5072.0, 0.35), (dx1 - 2.9, 5104.0, 0.35), (dx1 - 2.9, 5104.0, 3.7), (dx1 - 2.9, 5072.0, 3.7), p["storefront_glass"])
    _extrude_box_xy(b, dx1 - 3.05, 5073.0, dx1 - 2.55, 5103.0, 3.55, 4.30, p["sign_red"])
    # Raised front granite terrace & 1.2m grey stone retaining wall along east front (X = dx1 + 2.8)
    _extrude_box_xy(b, dx1 - 3.2, 5066.0, dx1 + 2.6, 5109.5, 0.0, 0.42, p["terrace_granite"])
    _extrude_box_xy(b, dx1 + 2.35, 5068.0, dx1 + 2.85, 5108.5, 0.0, 1.22, p["terrace_granite"])
    # NE corner 2-4F full-height dark blue-grey glass curtain block (Y=[5112..5125.5], Z=[4.4..16.8])
    _extrude_box_xy(b, dx1 - 3.2, 5112.0, dx1, dy1, 0.0, 4.4, p["dongdan_charcoal"])
    _curtain_facade_rect(b, (dx1 + 0.04, 5112.0), (dx1 + 0.04, dy1), 4.4, 16.8, 1.8, 4.1, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_cool"], p["blind_warm"])
    _curtain_facade_rect(b, (dx1, dy1 + 0.04), (dx1 - 7.5, dy1 + 0.04), 4.4, 16.8, 1.8, 4.1, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_cool"], p["blind_warm"])
    # 2F continuous horizontal ribbon window (Z=[5.1..7.3]) & 4F high ribbon window (Z=[13.8..15.6])
    for wz0, wz1 in ((5.05, 7.35), (13.85, 15.65)):
        _curtain_facade_rect(b, (dx1 + 0.05, 5065.0), (dx1 + 0.05, 5111.5), wz0, wz1, 2.2, wz1 - wz0, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.08)
    # 3F 3 distinct large square windows (Z=[9.3..12.1])
    for wy_c in (5078.0, 5089.5, 5101.0):
        _curtain_facade_rect(b, (dx1 + 0.05, wy_c - 2.4), (dx1 + 0.05, wy_c + 2.4), 9.3, 12.1, 1.6, 2.8, p["curtain_glass_dark"], p["dongdan_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.10)
    # Rooftop metal railing parapet
    _extrude_box_xy(b, dx0 + 0.4, dy0 + 0.4, dx1 - 0.2, dy1 - 0.4, 17.2, 18.0, p["dongdan_trim"])

    # ------------------------------------------------------------------
    # 3. `HPL-03`: Tianfengli Life MALL (`w917239109`, X=[-3884.8,-3835.7], Y=[5602.5,5675.7])
    #    & Beijing Business Today (`北京商报`, `w917239108`, X=[-3907.8,-3827.8], Y=[5581.1,5598.2])
    # ------------------------------------------------------------------
    # 3A. Beijing Business Today 5F blue-grey corner office block + brown louver corner stairwell + rooftop lattice steel radio tower + Daoxiangcun 1F shop
    bx0, by0, bx1, by1 = -3907.8, 5581.1, -3827.8, 5598.8
    _extrude_box_xy(b, bx0, by0, bx1 - 7.5, by1, 0.0, 19.6, p["bbt_blue_conc"])
    # SE corner brown vertical louver stairwell block
    _extrude_box_xy(b, bx1 - 7.5, by0, bx1, by1, 0.0, 20.4, p["bbt_brown_louver"])
    # 1F Daoxiangcun crimson-gold retail podium along south & east
    _extrude_box_xy(b, bx0 + 8.0, by0 - 0.25, bx1 - 7.5, by0 + 0.4, 0.0, 4.2, p["sign_red"])
    b.quad((bx0 + 10.0, by0 - 0.30, 0.3), (bx1 - 9.0, by0 - 0.30, 0.3), (bx1 - 9.0, by0 - 0.30, 3.3), (bx0 + 10.0, by0 - 0.30, 3.3), p["storefront_glass"])
    # 2F-5F white framed window bands on south & east faces
    for lv_i in range(1, 5):
        wz0 = 0.8 + lv_i * 3.75
        wz1 = wz0 + 2.1
        _extrude_box_xy(b, bx0 + 2.0, by0 - 0.14, bx1 - 7.6, by0 + 0.1, wz0 - 0.18, wz0, p["bbt_cream_trim"])
        _curtain_facade_rect(b, (bx0 + 3.0, by0 - 0.08), (bx1 - 8.0, by0 - 0.08), wz0, wz1, 3.4, 2.2, p["curtain_glass_dark"], p["bbt_cream_trim"], p["blind_warm"], p["blind_cool"], mullion_depth=0.10)
    # White "北京商报" rooftop header plaque & lattice steel radio tower
    _extrude_box_xy(b, bx1 - 21.0, by0 - 0.2, bx1 - 10.5, by0 + 0.8, 19.6, 21.5, p["tfl_lightbox"])
    tcx, tcy = bx0 + 28.0, 0.5 * (by0 + by1)
    for leg_dx, leg_dy in ((-2.4, -2.4), (2.4, -2.4), (2.4, 2.4), (-2.4, 2.4)):
        _tube(b, [(tcx + leg_dx, tcy + leg_dy, 19.6), (tcx + leg_dx * 0.25, tcy + leg_dy * 0.25, 31.5)], 0.16, p["steel_silver"], sides=6)
    _tube(b, [(tcx, tcy, 30.0), (tcx, tcy, 35.5)], 0.12, p["steel_silver"], sides=6)

    # 3B. Tianfengli Life MALL: 4F (19.8m) deep indigo 3D checkerboard embossed aluminum box + NE chamfered white LED mesh screen + KFC canopy
    tx0, ty0, tx1, ty1 = -3884.8, 5600.2, -3834.5, 5675.7
    chamfer = 14.5
    tfl_poly = s.Polygon([
        (tx0, ty0),
        (tx1, ty0),
        (tx1, ty1 - chamfer),
        (tx1 - chamfer, ty1),
        (tx0, ty1),
    ])
    xy_t, f_t, _ = triangulate_shapely_polygon(tfl_poly)
    # Extrude base core
    ring_t = list(tfl_poly.exterior.coords)
    for (ax, ay), (cx_p, cy_p) in zip(ring_t[:-1], ring_t[1:]):
        b.quad((ax, ay, 0.0), (cx_p, cy_p, 0.0), (cx_p, cy_p, 19.8), (ax, ay, 19.8), p["tfl_indigo_a"])
    b.mesh([(float(x), float(y), 19.8) for x, y in xy_t], f_t.tolist(), p["dongdan_charcoal"])

    # 3D checkerboard embossed indigo aluminum panels along East (`tx1`, `ty0..ty1-chamfer`) and North (`ty1`)
    panel_w, panel_h = 2.4, 2.2
    y_cur = ty0 + 0.5
    col_i = 0
    while y_cur + panel_w <= ty1 - chamfer - 0.3:
        z_cur = 4.5
        row_i = 0
        while z_cur + panel_h <= 19.4:
            if (col_i + row_i) % 2 == 0:
                _extrude_box_xy(b, tx1 - 0.05, y_cur + 0.08, tx1 + 0.24, y_cur + panel_w - 0.08, z_cur + 0.08, z_cur + panel_h - 0.08, p["tfl_indigo_b"])
            z_cur += panel_h
            row_i += 1
        y_cur += panel_w
        col_i += 1

    # Two recessed white horizontal rectangular lightboxes on East facade
    for lb_y0, lb_y1 in ((5612.0, 5627.5), (5636.0, 5650.5)):
        _extrude_box_xy(b, tx1 + 0.05, lb_y0, tx1 + 0.36, lb_y1, 9.6, 15.2, p["subway_white_metal"])
        _extrude_box_xy(b, tx1 + 0.22, lb_y0 + 0.45, tx1 + 0.42, lb_y1 - 0.45, 10.05, 14.75, p["tfl_lightbox"])

    # NE Chamfered 2-4F Giant White Mesh LED Screen (`(tx1, ty1-chamfer) -> (tx1-chamfer, ty1)`) + 1F KFC deep-grey canopy & red fascia
    c_p0 = (tx1 + 0.22, ty1 - chamfer + 0.22)
    c_p1 = (tx1 - chamfer + 0.22, ty1 + 0.22)
    b.quad((c_p0[0], c_p0[1], 5.2), (c_p1[0], c_p1[1], 5.2), (c_p1[0], c_p1[1], 18.8), (c_p0[0], c_p0[1], 18.8), p["tfl_led_mesh"])
    # KFC 1F corner canopy & lit shopfront
    b.quad((c_p0[0] + 1.2, c_p0[1] + 1.2, 4.1), (c_p1[0] + 1.2, c_p1[1] + 1.2, 4.1), (c_p1[0], c_p1[1], 4.45), (c_p0[0], c_p0[1], 4.45), p["dongdan_charcoal"])
    b.quad((c_p0[0], c_p0[1], 3.35), (c_p1[0], c_p1[1], 3.35), (c_p1[0], c_p1[1], 4.10), (c_p0[0], c_p0[1], 4.10), p["sign_red"])
    b.quad((c_p0[0] - 0.1, c_p0[1] - 0.1, 0.2), (c_p1[0] - 0.1, c_p1[1] - 0.1, 0.2), (c_p1[0] - 0.1, c_p1[1] - 0.1, 3.35), (c_p0[0] - 0.1, c_p0[1] - 0.1, 3.35), p["storefront_glass"])
    # 1F East retail strip under indigo box
    _extrude_box_xy(b, tx1 - 0.2, ty0 + 2.0, tx1 + 0.55, ty1 - chamfer, 3.5, 4.35, p["sign_red"])
    b.quad((tx1 + 0.08, ty0 + 2.0, 0.2), (tx1 + 0.08, ty1 - chamfer, 0.2), (tx1 + 0.08, ty1 - chamfer, 3.5), (tx1 + 0.08, ty0 + 2.0, 3.5), p["storefront_glass"])

    # Rooftop decorative white arched steel pergola frames & central red flag
    for py_f in range(int(ty0 + 6), int(ty1 - chamfer), 7):
        _tube(b, [(tx1 - 0.3, float(py_f), 19.8), (tx1 - 0.3, float(py_f), 21.6), (tx1 - 1.8, float(py_f), 22.1)], 0.09, p["subway_white_metal"], sides=6)
    _tube(b, [(tx1 - 0.8, 5638.0, 19.8), (tx1 - 0.8, 5638.0, 26.2)], 0.10, p["steel_silver"], sides=6)
    _extrude_box_xy(b, tx1 - 0.8, 5638.0, tx1 + 1.4, 5638.12, 24.7, 26.1, p["sign_red"])
    # Raised surface parking forecourt slab (`X=[-3834.5..-3816.5], Y=[5601..5675]`)
    _extrude_box_xy(b, tx1, ty0, -3815.5, ty1 + 2.0, 0.0, 0.16, p["terrace_granite"])

    # ------------------------------------------------------------------
    # 4. `HPL-04`: Hepingli Zone 7 South Gate Soviet 4F Red-Brick Pitched-Roof Slab (`X=[-3392..-3322.5], Y=[5297.2..5311.8]`)
    #    + Courtyard Gate Arch + Wrought-Iron Fence (`Y=5291.5`)
    # ------------------------------------------------------------------
    sx0, sy0, sx1, sy1 = -3392.0, 5297.2, -3322.5, 5311.8
    z_eave = 13.2
    _extrude_box_xy(b, sx0, sy0, sx1, sy1, 0.0, 1.15, p["plinth_dark_stone"])
    # Warm rose-cream south/north plaster walls & exposed terracotta red-brick east/west gable walls!
    b.quad((sx0, sy0, 1.15), (sx1, sy0, 1.15), (sx1, sy0, z_eave), (sx0, sy0, z_eave), p["soviet_rose_plaster"])
    b.quad((sx1, sy1, 1.15), (sx0, sy1, 1.15), (sx0, sy1, z_eave), (sx1, sy1, z_eave), p["soviet_rose_plaster"])
    b.quad((sx1, sy0, 1.15), (sx1, sy1, 1.15), (sx1, sy1, z_eave), (sx1, sy0, z_eave), p["soviet_red_brick"])
    b.quad((sx0, sy1, 1.15), (sx0, sy0, 1.15), (sx0, sy0, z_eave), (sx0, sy1, z_eave), p["soviet_red_brick"])
    # White molded overhanging eave cornice + crimson double-pitched tile roof + red-brick gable triangles
    _extrude_box_xy(b, sx0 - 0.45, sy0 - 0.55, sx1 + 0.45, sy1 + 0.55, z_eave - 0.32, z_eave + 0.12, p["soviet_cornice_white"])
    ym = 0.5 * (sy0 + sy1)
    z_ridge = z_eave + 2.75
    v_roof = [
        (sx0 - 0.45, sy0 - 0.55, z_eave + 0.12),
        (sx1 + 0.45, sy0 - 0.55, z_eave + 0.12),
        (sx1 + 0.45, sy1 + 0.55, z_eave + 0.12),
        (sx0 - 0.45, sy1 + 0.55, z_eave + 0.12),
        (sx0 - 0.45, ym, z_ridge),
        (sx1 + 0.45, ym, z_ridge),
    ]
    b.mesh(v_roof, [(0, 1, 5, 4), (2, 3, 4, 5)], p["soviet_roof_red"])
    b.mesh(
        [(sx0, sy0, z_eave), (sx0, sy1, z_eave), (sx0, ym, z_ridge), (sx1, sy0, z_eave), (sx1, sy1, z_eave), (sx1, ym, z_ridge)],
        [(1, 0, 2), (3, 4, 5)],
        p["soviet_red_brick"],
    )
    # 4 floors of protruding white enclosed balconies & recessed windows on South facade (`sy0`)
    for bx_c in range(int(sx0 + 5), int(sx1 - 3), 6):
        for lv_i in range(4):
            bz0 = 1.2 + lv_i * 3.0
            _extrude_box_xy(b, float(bx_c) - 1.55, sy0 - 0.65, float(bx_c) + 1.55, sy0, bz0, bz0 + 1.05, p["soviet_cornice_white"])
            _curtain_facade_rect(
                b, (float(bx_c) - 1.5, sy0 - 0.68), (float(bx_c) + 1.5, sy0 - 0.68), bz0 + 1.05, bz0 + 2.45,
                1.0, 1.4, p["clear_glass"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.06
            )
    # Zone 7 South Gate (`X=[-3321.5..-3308.0], Y=5291.5`) white archway + guard kiosk + 1.9m black wrought-iron courtyard fence
    for fx0, fx1 in ((-3400.0, -3321.5), (-3308.0, -3240.0)):
        _extrude_box_xy(b, fx0, 5291.2, fx1, 5291.7, 0.0, 0.55, p["hosp_grey_brick"])
        for px in range(int(fx0), int(fx1), 3):
            _extrude_box_xy(b, float(px) - 0.14, 5291.15, float(px) + 0.14, 5291.75, 0.55, 1.95, p["tango_black_metal"])
        _extrude_box_xy(b, fx0, 5291.40, fx1, 5291.50, 1.78, 1.88, p["tango_black_metal"])
        _extrude_box_xy(b, fx0, 5291.42, fx1, 5291.48, 1.15, 1.23, p["tango_black_metal"])
    # White courtyard gate portal & guardhouse
    _extrude_box_xy(b, -3321.5, 5291.0, -3320.6, 5292.0, 0.0, 4.2, p["soviet_cornice_white"])
    _extrude_box_xy(b, -3308.9, 5291.0, -3308.0, 5292.0, 0.0, 4.2, p["soviet_cornice_white"])
    _extrude_box_xy(b, -3321.7, 5290.9, -3307.8, 5292.1, 3.85, 4.55, p["soviet_cornice_white"])
    _extrude_box_xy(b, -3324.2, 5292.2, -3321.6, 5294.8, 0.0, 2.75, p["soviet_cornice_white"])

    # ------------------------------------------------------------------
    # 5. `HPL-05`: Beijing Hepingli Hospital (`w917228143` 5F White 17-Bay Outpatient + `w917228971` 10F Modern West Tower
    #    + Street-Front Grey-Brick Green-Glazed-Tile Screen Wall `影壁` & Gatehouse at `Y=5230.0`)
    # ------------------------------------------------------------------
    hx0, hy0, hx1, hy1 = -4238.7, 5180.6, -4169.9, 5214.8
    _extrude_box_xy(b, hx0, hy0, hx1, hy1, 0.0, 19.2, p["hosp_white_plaster"])
    # Rooftop stair/elevator penthouse (east-center)
    _extrude_box_xy(b, -4198.5, 5192.0, -4187.0, 5204.5, 19.2, 23.0, p["hosp_white_plaster"])
    # 17 bays x 5 floors regular window grid on North facade (`hy1 = 5214.8`, facing HPL-05-F/R!)
    bay_step = (hx1 - hx0 - 2.4) / 17.0
    for bi in range(17):
        wx0 = hx0 + 1.4 + bi * bay_step
        wx1 = wx0 + bay_step * 0.72
        for lv_i in range(5):
            wz0 = 1.1 + lv_i * 3.65
            wz1 = wz0 + 2.05
            _curtain_facade_rect(b, (wx1, hy1 + 0.05), (wx0, hy1 + 0.05), wz0, wz1, 1.1, 2.1, p["curtain_glass_dark"], p["subway_white_metal"], p["blind_cool"], p["blind_warm"], mullion_depth=0.06)
    # North entrance flat dark grey-green canopy + parking forecourt slab (`Y=[5214.8..5230.2]`)
    _extrude_box_xy(b, -4208.0, 5214.8, -4192.0, 5220.2, 3.85, 4.30, p["hosp_green_tile"])
    _extrude_box_xy(b, hx0 - 4.0, 5214.8, hx1 + 2.0, 5230.5, 0.0, 0.14, p["terrace_granite"])
    # Street-front traditional Grey-Brick Green-Glazed-Tile Screen Wall (`影壁` X=[-4191.5..-4179.5], Y=5230.2) + Gold Characters + Gatehouse
    _extrude_box_xy(b, -4191.5, 5229.7, -4179.5, 5230.6, 0.0, 3.65, p["hosp_grey_brick"])
    _extrude_box_xy(b, -4192.1, 5229.3, -4178.9, 5231.0, 3.65, 4.35, p["hosp_green_tile"])
    _extrude_box_xy(b, -4189.5, 5230.62, -4181.5, 5230.74, 1.65, 2.65, p["gold_emblem"])
    # 1F Green-Glazed Gatehouse & Red-White Barrier Arm (`X=[-4206..-4192]`)
    _extrude_box_xy(b, -4207.5, 5227.5, -4200.5, 5230.5, 0.0, 3.25, p["soviet_cornice_white"])
    _extrude_box_xy(b, -4208.1, 5227.0, -4199.9, 5231.0, 3.25, 3.85, p["hosp_green_tile"])
    _extrude_box_xy(b, -4199.5, 5229.8, -4192.5, 5230.0, 0.95, 1.10, p["sign_red"])
    # 10F Modern Vertical-Fin Blue-Glass West Tower (`w917228971`, X=[-4299.3,-4249.9], Y=[5184.4,5207.1])
    _curtain_box(b, -4299.3, 5184.4, -4249.9, 5207.1, 0.0, 39.5, 2.4, 3.8, p["curtain_glass_blue"], p["bluestar_cream"], p["blind_cool"], p["blind_warm"], p["dongdan_charcoal"], mullion_depth=0.28)
    # 4F connecting white link wing (`X=[-4249.9..-4238.7], Y=[5186..5206]`)
    _extrude_box_xy(b, -4249.9, 5186.0, -4238.7, 5206.0, 0.0, 15.6, p["hosp_white_plaster"])

    # ------------------------------------------------------------------
    # 6. `HPL-06`: Ditan Park East Gate Plaza, 6 Stone Bollards, 3-Bay 4-Pillar Pailou (`X=-3774.5, Y=4684.5`),
    #    and Inner Crimson Imperial Wall & Green-Glazed `东天门` Set Back 52m West (`X=-3828.0`)!
    # ------------------------------------------------------------------
    # Open granite East Gate street-side plaza (`X=[-3828..-3766.5], Y=[4666..4704]`)
    _extrude_box_xy(b, -3828.0, 4666.0, -3766.5, 4704.0, 0.0, 0.16, p["marble_white"])
    # 6 Grey-White rectangular stone vehicle bollards along plaza curb (`X=-3768.2`)
    for by_bol in (4673.0, 4677.2, 4681.4, 4687.6, 4691.8, 4696.0):
        _extrude_box_xy(b, -3768.6, by_bol - 0.45, -3767.8, by_bol + 0.45, 0.16, 0.92, p["marble_white"])
        _extrude_box_xy(b, -3768.62, by_bol - 0.47, -3767.78, by_bol + 0.47, 0.50, 0.68, p["plinth_dark_stone"])
    # 3-Bay 4-Pillar Red-Gold Pailou facing East (`X=-3775.8`, `Y_center=4685.0`, center bay wider & taller than side bays)
    px_pl = -3775.8
    pillar_ys = [4677.6, 4681.4, 4688.6, 4692.4]
    for idx_p, py_p in enumerate(pillar_ys):
        top_z = 7.8 if idx_p in (1, 2) else 6.4
        _extrude_box_xy(b, px_pl - 0.65, py_p - 0.65, px_pl + 0.65, py_p + 0.65, 0.16, 1.15, p["imperial_crimson"])
        _tube(b, [(px_pl, py_p, 1.15), (px_pl, py_p, top_z)], 0.34, p["imperial_crimson"], sides=10)
    # Center high lintel & golden glazed roof (`Y=[4680.8..4689.2]`)
    _extrude_box_xy(b, px_pl - 0.45, 4681.0, px_pl + 0.45, 4689.0, 5.85, 7.15, p["gold_emblem"])
    _extrude_box_xy(b, px_pl - 1.15, 4680.2, px_pl + 1.15, 4689.8, 7.15, 8.05, p["imperial_gold_tile"])
    # Side lower lintels & glazed roofs
    for sy_a, sy_b in ((4677.0, 4681.4), (4688.6, 4693.0)):
        _extrude_box_xy(b, px_pl - 0.40, sy_a + 0.2, px_pl + 0.40, sy_b - 0.2, 4.75, 5.75, p["gold_emblem"])
        _extrude_box_xy(b, px_pl - 0.95, sy_a - 0.3, px_pl + 0.95, sy_b + 0.3, 5.75, 6.50, p["imperial_gold_tile"])
    # Inner Ditan Crimson Imperial Wall & Green-Glazed `东天门` set back 52m inside outer pine belt (`X=-3828.0`)!
    _extrude_box_xy(b, -3830.2, 4440.0, -3828.0, 4960.0, 0.0, 4.6, p["imperial_crimson"])
    _extrude_box_xy(b, -3830.7, 4440.0, -3827.5, 4960.0, 4.6, 5.3, p["hosp_green_tile"])
    _extrude_box_xy(b, -3833.5, 4674.0, -3825.5, 4696.0, 0.0, 7.8, p["imperial_crimson"])
    _extrude_box_xy(b, -3835.0, 4672.0, -3824.0, 4698.0, 7.8, 9.8, p["hosp_green_tile"])

    # ------------------------------------------------------------------
    # 7. `HPL-07`: South Gateway Trio (`金鼎轩` + `糖果大楼 TANGO` + `10F紫粉米黄住宅楼`)
    # ------------------------------------------------------------------
    # 7A. `金鼎轩` (`w384269755`, X=[-4042.0,-3985.5], Y=[4318.5,4354.5]): 4F traditional 3-tier golden glazed-tile eaves + crimson pillars + green neon
    jx0, jy0, jx1, jy1 = -4036.0, 4318.5, -3984.5, 4353.5
    _extrude_box_xy(b, jx0, jy0, jx1, jy1, 0.0, 15.8, p["imperial_crimson"])
    for tier_z in (4.2, 8.2, 12.0, 15.6):
        _extrude_box_xy(b, jx0 - 1.1, jy0 - 1.1, jx1 + 1.4, jy1 + 1.1, tier_z, tier_z + 0.85, p["imperial_gold_tile"])
    # Red columns & glowing dining windows + green "24小时营业" sign strip along East face (`jx1`)
    for py_col in range(int(jy0 + 2), int(jy1), 4):
        _tube(b, [(jx1 + 0.35, float(py_col), 0.0), (jx1 + 0.35, float(py_col), 15.6)], 0.22, p["imperial_crimson"], sides=8)
    for lv_z in (1.0, 5.2, 9.2, 13.0):
        b.quad((jx1 + 0.08, jy0 + 2.0, lv_z), (jx1 + 0.08, jy1 - 2.0, lv_z), (jx1 + 0.08, jy1 - 2.0, lv_z + 2.4), (jx1 + 0.08, jy0 + 2.0, lv_z + 2.4), p["shop_lit"])
    _extrude_box_xy(b, jx1 + 0.9, jy0 + 6.0, jx1 + 1.35, jy1 - 6.0, 12.85, 14.35, p["jdx_neon_green"])

    # 7B. `糖果大楼 TANGO` (`w917251004`): North Matte-Black Perforated Metal Cube (`Y=[4284.5..4317.2], X_east=-3987.0, H=17.2m`)
    #     + Recessed 3F Light-Grey Horizontal-Panel South Wing (`Y=[4270.2..4284.5], X_east=-3989.2, H=12.4m`)
    tg_x0, tg_x1 = -4042.0, -3987.0
    _extrude_box_xy(b, tg_x0, 4284.5, tg_x1, 4317.2, 0.0, 17.2, p["tango_black_metal"])
    # Vertical recessed entrance slot & flat silver-black canopy + glass doors
    _extrude_box_xy(b, tg_x1 - 0.5, 4296.0, tg_x1 + 2.4, 4304.5, 3.85, 4.30, p["steel_silver"])
    b.quad((tg_x1 + 0.08, 4296.8, 0.2), (tg_x1 + 0.08, 4303.8, 0.2), (tg_x1 + 0.08, 4303.8, 3.85), (tg_x1 + 0.08, 4296.8, 3.85), p["storefront_glass"])
    # Yellow "糖果 TANGO / 鱼兴剧场 LIVE" emblem & white top-left "北京市民族文化交流中心" lettering
    _extrude_box_xy(b, tg_x1 + 0.06, 4301.0, tg_x1 + 0.28, 4313.5, 9.4, 11.6, p["tango_yellow_sign"])
    _extrude_box_xy(b, tg_x1 + 0.06, 4286.8, tg_x1 + 0.24, 4296.5, 13.8, 15.0, p["tfl_lightbox"])
    # South 1.8m-recessed 3F light-grey horizontal-panel box (`Y=[4270.2..4284.5], X_east=-3989.0`)
    _extrude_box_xy(b, tg_x0 + 4.0, 4270.2, tg_x1 - 2.0, 4284.5, 0.0, 12.4, p["tango_grey_panel"])

    # 7C. South 10F Rose-Purple & Warm-Cream Residential Tower (`w239151202/201`, `X=[-4026.0,-3991.5], Y=[4248.5,4270.0], H=31.8m`)
    ax0, ay0, ax1, ay1 = -4026.0, 4248.5, -3991.5, 4270.0
    _extrude_box_xy(b, ax0, ay0, ax1, ay1, 0.0, 31.8, p["apt_cream"])
    # Rose-purple vertical structural bays + white enclosed balcony bands on East & South faces
    _extrude_box_xy(b, ax1 - 0.18, ay0 + 2.5, ax1 + 0.12, ay0 + 9.5, 3.8, 31.2, p["apt_purple"])
    _extrude_box_xy(b, ax1 - 0.18, ay1 - 9.5, ax1 + 0.12, ay1 - 2.5, 3.8, 31.2, p["apt_purple"])
    _extrude_box_xy(b, ax0, ay0 - 0.2, ax1 + 0.2, ay1 + 0.2, 0.0, 3.8, p["apt_purple"])
    for lv_i in range(1, 10):
        wz0 = 0.8 + lv_i * 3.05
        _curtain_facade_rect(b, (ax1 + 0.16, ay0 + 1.5), (ax1 + 0.16, ay1 - 1.5), wz0, wz0 + 1.85, 2.6, 1.9, p["curtain_glass_dark"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.14)
        _curtain_facade_rect(b, (ax0 + 2.0, ay0 - 0.16), (ax1 - 1.5, ay0 - 0.16), wz0, wz0 + 1.85, 2.8, 1.9, p["curtain_glass_dark"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.14)
    # Yellow rooftop elevator penthouse
    _extrude_box_xy(b, ax0 + 8.0, ay0 + 5.0, ax1 - 6.0, ay1 - 5.0, 31.8, 34.4, p["apt_cream"])

    # ------------------------------------------------------------------
    # 8. `HPL-08`: COFCO Landmark Plaza (`中粮置地广场 / 玖安广场`, `w917250975`, X=[-4627.3,-4553.9], Y=[4410.1,4549.1])
    #    Twin 16F (68m) dark-charcoal dense-vertical-fin glass towers + central recessed glass atrium +
    #    6m light-grey granite podium + 4F stepped chamfered stone-frame clear-glass annex + 2F PingAn Bank wing + Footbridge!
    # ------------------------------------------------------------------
    cx0, cx1 = -4627.3, -4562.0
    # 6.0m light-grey polished granite ground podium across twin towers (`Y=[4410..4496]`)
    _extrude_box_xy(b, cx0, 4410.1, cx1, 4496.0, 0.0, 6.0, p["cofco_base_granite"])
    b.quad((cx0 - 0.08, 4414.0, 0.3), (cx0 - 0.08, 4492.0, 0.3), (cx0 - 0.08, 4492.0, 4.9), (cx0 - 0.08, 4414.0, 4.9), p["storefront_glass"])
    # Main entrance dark cantilevered canopy + 3 flagpoles (`Y=4453`)
    _extrude_box_xy(b, cx0 - 4.8, 4445.0, cx0 + 0.2, 4461.0, 5.2, 5.75, p["cofco_dark_stone"])
    for fy_pole in (4435.0, 4438.5, 4442.0):
        _tube(b, [(cx0 - 5.5, fy_pole, 0.0), (cx0 - 5.5, fy_pole, 13.5)], 0.09, p["steel_silver"], sides=6)
    # South Tower (`Y=[4410.1..4449.0], Z=[6.0..68.5]`) & North Tower (`Y=[4457.0..4496.0], Z=[6.0..68.5]`) with dense 1.6m dark stone fins!
    for ty_a, ty_b in ((4410.1, 4449.0), (4457.0, 4496.0)):
        _curtain_box(b, cx0, ty_a, cx1, ty_b, 6.0, 68.5, 1.65, 4.0, p["curtain_glass_dark"], p["cofco_dark_stone"], p["blind_cool"], p["blind_warm"], p["cofco_dark_stone"], mullion_depth=0.34)
    # Deep recessed transparent glass central atrium (`Y=[4449.0..4457.0]`)
    _curtain_box(b, cx0 + 4.5, 4448.8, cx1 - 4.5, 4457.2, 6.0, 66.5, 2.2, 4.0, p["clear_glass"], p["cofco_dark_stone"], p["blind_warm"], p["blind_cool"], p["cofco_dark_stone"], mullion_depth=0.14)
    # 4F (`19.2m`) Stepped Chamfered Dark-Stone-Frame Clear-Glass North Annex (`Y=[4496.0..4526.0]`)
    _extrude_box_xy(b, cx0 - 2.5, 4496.0, cx1 - 12.0, 4526.0, 0.0, 5.2, p["cofco_base_granite"])
    _curtain_box(b, cx0 - 2.8, 4496.0, cx1 - 12.0, 4526.0, 5.2, 19.2, 2.6, 4.5, p["clear_glass"], p["cofco_dark_stone"], p["blind_warm"], p["blind_cool"], p["cofco_dark_stone"], mullion_depth=0.28)
    _extrude_box_xy(b, cx0 - 3.1, 4495.8, cx1 - 11.8, 4526.2, 18.5, 19.5, p["cofco_dark_stone"])
    # 2F (`11.2m`) Northernmost Wing with Orange-Red `平安银行` Fascia (`Y=[4526.0..4549.1]`)
    _curtain_box(b, cx0 - 2.2, 4526.0, cx1 - 18.0, 4549.1, 0.0, 11.2, 2.8, 4.6, p["clear_glass"], p["cofco_dark_stone"], p["blind_warm"], p["blind_cool"], p["cofco_dark_stone"], mullion_depth=0.22)
    _extrude_box_xy(b, cx0 - 2.45, 4528.5, cx0 - 2.05, 4546.5, 3.8, 4.85, p["pingan_orange"])
    # Granite front plaza (`X=[-4641..-4627], Y=[4408..4550]`) + Andingmenwai Pedestrian Footbridge Stair Ramp (`Y=[4534..4552]`)
    _extrude_box_xy(b, -4641.5, 4408.0, cx0 + 0.5, 4550.0, 0.0, 0.15, p["cofco_base_granite"])
    _extrude_box_xy(b, -4686.0, 4551.0, -4641.0, 4555.2, 5.4, 6.4, p["steel_silver"])
    b.quad((-4643.5, 4533.0, 0.15), (-4641.5, 4533.0, 0.15), (-4641.5, 4551.0, 5.6), (-4643.5, 4551.0, 5.6), p["steel_silver"])
    b.quad((-4643.5, 4533.0, 1.15), (-4643.5, 4551.0, 6.6), (-4643.5, 4551.0, 5.6), (-4643.5, 4533.0, 0.15), p["clear_glass"])

    # ------------------------------------------------------------------
    # 9. `HPL-09` & `HPL-10`: North 3rd Ring Skyline Landmarks & Hepingli East St Corner
    #    - `BLUESTAR 中国蓝星大厦` (`w300741974`, X=[-3920.0,-3862.4], Y=[6411.9,6428.6], 15F 56m cream-white grid)
    #    - `贵州大厦` (`w164899656`, X=[-3787.5,-3760.2], Y=[6415.4,6498.3], 18F 70m silver-grey glass + red sign)
    #    - `金鸡百花影城` Corner Commercial Building (`w1074569039`, X=[-3349.1,-3281.1], Y=[6289.4,6338.5], 7F 28m) + Police Kiosk
    # ------------------------------------------------------------------
    # China Bluestar 15F cream-white deep-grid tower (`HPL-09-F` left skyline!)
    _curtain_box(b, -3920.0, 6411.9, -3862.4, 6428.6, 0.0, 56.0, 3.2, 3.6, p["curtain_glass_dark"], p["bluestar_cream"], p["blind_warm"], p["blind_cool"], p["bluestar_cream"], mullion_depth=0.35)
    _extrude_box_xy(b, -3876.0, 6411.5, -3863.5, 6412.2, 51.5, 54.8, p["subway_navy"])
    # Guizhou Mansion 18F silver-grey glass curtain tower (`HPL-09-F` right skyline!)
    _curtain_box(b, -3787.5, 6415.4, -3760.2, 6498.3, 0.0, 70.0, 2.5, 3.8, p["curtain_glass_blue"], p["guizhou_silver"], p["blind_cool"], p["blind_warm"], p["guizhou_silver"], mullion_depth=0.22)
    _extrude_box_xy(b, -3787.9, 6428.0, -3787.2, 6444.0, 61.5, 66.2, p["sign_red"])
    # Heping West Bridge Subway Line 5/12 Exits
    _build_subway_pavilion(b, p, -3876.0, 6317.8, -3863.5, 6324.4, open_east=True)
    _build_subway_pavilion(b, p, -3792.0, 6313.0, -3779.0, 6320.0, open_east=False)

    # HPL-10 SW Corner 7F Grey Stone Cinema/Commercial Building (`w1074569039` + extend east wing to Hepingli East St corner `X=-3248`)
    _extrude_box_xy(b, -3349.0, 6289.5, -3248.0, 6338.5, 0.0, 26.5, p["cinema_grey_stone"])
    # Orange-red 1F chicken/cinema shopfronts (`盐酥鸡 / 爱影`) + huge upper purple-blue billboard on North & East faces
    _extrude_box_xy(b, -3315.0, 6338.2, -3247.7, 6339.0, 3.4, 4.5, p["pingan_orange"])
    b.quad((-3247.9, 6338.6, 0.2), (-3315.0, 6338.6, 0.2), (-3315.0, 6338.6, 3.4), (-3247.9, 6338.6, 3.4), p["storefront_glass"])
    _extrude_box_xy(b, -3268.0, 6338.5, -3249.0, 6339.1, 6.2, 16.5, p["billboard_purple"])
    _extrude_box_xy(b, -3248.1, 6316.0, -3247.5, 6337.0, 6.2, 16.5, p["billboard_purple"])
    for lv_i in range(1, 7):
        wz0 = 1.0 + lv_i * 3.7
        _curtain_facade_rect(b, (-3248.0, 6338.58), (-3348.0, 6338.58), wz0, wz0 + 2.0, 3.4, 2.0, p["curtain_glass_dark"], p["soviet_cornice_white"], p["blind_warm"], p["blind_cool"], mullion_depth=0.08)
    # 1F Grey-Roof Glass Police Kiosk (`治安巡逻警务站`) at NE forecourt `(-3253, 6343)`
    _extrude_box_xy(b, -3258.5, 6341.0, -3249.5, 6346.2, 0.0, 3.1, p["soviet_cornice_white"])
    b.quad((-3249.5, 6346.25, 0.4), (-3258.5, 6346.25, 0.4), (-3258.5, 6346.25, 2.65), (-3249.5, 6346.25, 2.65), p["clear_glass"])
    _extrude_box_xy(b, -3259.2, 6340.4, -3248.8, 6346.8, 3.1, 3.55, p["dongdan_charcoal"])

    return {"bespoke_complexes": 10}
