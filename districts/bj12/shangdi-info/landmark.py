"""BJ12 H01 `shangdi-info`: Jinrong Kemao Arcade, Open Shichuang Forecourt & BD_010 H01-SJ Shangdi 3rd St Corner Hierarchy.

BJ12 Upgrades (`不得修改 shichuang_tower.py 或在主体中重复造楼；核三街街角楼层次、实创前场与弧楼首层白柱视线`):
  1. Preserves open Shichuang Forecourt (`实创前场`, zero Shichuang building geometry in `core`, `shichuang_tower.py`
     untouched) so `Ref_SD_01_facade` keeps an unobstructed view of the curved tower 1F white pilotis & 2F white podium,
     and joint `shangdi` loads `shichuang_tower.py` exactly once.
  2. Upgrades the NW corner of Shangdi 3rd St × Information Rd (`(-13044, 13840)`) to the attested monumental cream-stone
     portal-frame corner building (`北侧米黄门式街角大楼`, `BD_010 H01-SJ-R` center: 8F cream-stone frame with 4 square
     top-frieze openings, deep dark-blue curtain-wall recess, and terracotta-red double-column `T` portal frame!).
  3. Sets back the SW-of-3rd-St campus building (`北京市上地实验学校` setback `X <= -13022`) to open up the wide landscaped
     SW park/sidewalk & set-back bus waiting lightbox zone (`BD_010 H01-SJ-R` left) while closing the `info-west-southbound`
     southward horizon cleanly.
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, W_COS, build_road_geometry, x_west_center

JINRONG_KEMAO_OSM = [
    (-13103.76, 13996.62),
    (-13077.83, 13945.94),
    (-13084.54, 13943.40),
    (-13056.72, 13874.99),
    (-13044.34, 13880.93),
    (-13039.70, 13893.69),
    (-13059.80, 13945.70),
    (-13083.44, 13997.72),
    (-13091.18, 13999.65),
]

WEST_PARCEL_BLOCKS = [
    (
        "w283053036",
        [(-13169.91, 13979.12), (-13157.67, 13937.26), (-13124.35, 13946.91), (-13136.59, 13988.77)],
        24.5,
        7,
        "office_grey",
    ),
    (
        "w478997660",
        [(-13193.55, 13886.46), (-13186.24, 13860.40), (-13107.04, 13885.02), (-13114.35, 13910.85)],
        26.0,
        7,
        "office_beige",
    ),
    (
        "w478997658",
        [(-13178.43, 13827.87), (-13171.13, 13801.79), (-13091.93, 13826.41), (-13099.23, 13852.25)],
        28.0,
        8,
        "office_grey",
    ),
    (
        "w478997659",
        [(-13289.51, 13794.11), (-13282.20, 13768.05), (-13203.00, 13792.67), (-13210.31, 13818.51)],
        25.5,
        7,
        "office_beige",
    ),
    (
        "w478997661",
        [(-13306.72, 13850.51), (-13299.41, 13824.45), (-13220.22, 13849.06), (-13227.52, 13874.90)],
        26.0,
        7,
        "office_grey",
    ),
    (
        "w283053035",
        [(-13321.31, 13933.00), (-13307.71, 13890.20), (-13273.13, 13901.09), (-13286.72, 13943.89)],
        22.5,
        6,
        "office_beige",
    ),
    (
        "w795048321_south",
        [(-13363.32, 14017.59), (-13353.24, 13988.40), (-13257.50, 14017.14), (-13270.33, 14055.90)],
        29.0,
        8,
        "office_grey",
    ),
    (
        "south_west_streetwall_annex",
        [(-13096.0, 13863.0), (-13054.0, 13855.5), (-13046.5, 13872.0), (-13088.0, 13881.0)],
        18.2,
        5,
        "office_grey",
    ),
    # Set-back SW-of-3rd-St campus buildings (`北京市上地实验学校` & south horizon, preserving the wide SW garden/bus setback!)
    (
        "sd3_sw_school_setback_block",
        [(-13096.0, 13756.0), (-13088.5, 13732.0), (-13024.0, 13752.0), (-13031.5, 13776.0)],
        21.5,
        5,
        "office_beige",
    ),
    (
        "sd3_south_horizon_east_wing",
        [(-13056.0, 13726.0), (-13048.5, 13702.0), (-13001.5, 13716.5), (-13008.5, 13740.5)],
        26.0,
        7,
        "portal_cream",
    ),
    (
        "sd3_south_west_horizon_block",
        [(-13176.0, 13734.0), (-13168.5, 13710.0), (-13102.0, 13730.5), (-13109.5, 13754.5)],
        24.0,
        6,
        "office_grey",
    ),
]


def landmark_palette(ir, prefix: str = "SDI_L_") -> dict:
    return {
        "podium_terra": ir.mat(f"{prefix}PodiumTerra", "#a66d5b", rough=0.72),
        "portal_red": ir.mat(f"{prefix}PortalRed", "#9a4b40", rough=0.64),
        "portal_cream": ir.mat(f"{prefix}PortalCream", "#dfd8c8", kind="stone", rough=0.62),
        "podium_stone": ir.mat(f"{prefix}PodiumStone", "#7b7872", rough=0.76),
        "tower_beige": ir.mat(f"{prefix}TowerBeige", "#aba396", rough=0.68),
        "tower_trim": ir.mat(f"{prefix}TowerTrim", "#c8c1b5", rough=0.60),
        "office_grey": ir.mat(f"{prefix}OfficeGrey", "#8e9398", rough=0.66),
        "office_beige": ir.mat(f"{prefix}OfficeBeige", "#b5ab9c", rough=0.68),
        "win_glass": ir.mat(f"{prefix}WinGlass", "#304453", kind="facade_glass", rough=0.09, metal=0.18),
        "deep_curtain": ir.mat(f"{prefix}DeepCurtain", "#20303c", kind="facade_glass", rough=0.07, metal=0.24),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#354a54", kind="glass", rough=0.08),
        "fascia_dark": ir.mat(f"{prefix}FasciaDark", "#251e1d", rough=0.46),
        "canopy_alu": ir.mat(f"{prefix}CanopyAlu", "#32373e", kind="metal", rough=0.38, metal=0.45),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f0eee8", rough=0.35, emit=0.28),
        "sign_blue": ir.mat(f"{prefix}SignBlue", "#1c58a6", kind="paint", rough=0.36),
        "boc_red": ir.mat(f"{prefix}BocRed", "#b82824", kind="paint", rough=0.38, emit=0.25),
        "mullion": ir.mat(f"{prefix}Mullion", "#2a2f35", kind="metal", rough=0.36, metal=0.48),
        "gate_granite": ir.mat(f"{prefix}GateGranite", "#313438", kind="stone", rough=0.44),
        "iron_rail": ir.mat(f"{prefix}IronRail", "#23272c", kind="metal", rough=0.42, metal=0.55),
        "inox_silver": ir.mat(f"{prefix}InoxSilver", "#bcc3ca", kind="metal", rough=0.28, metal=0.76),
        "boom_red": ir.mat(f"{prefix}BoomRed", "#c93028", kind="paint", rough=0.40),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#3b3834", rough=0.80),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#eedbb8", rough=0.40, emit=0.52),
        "shelf": ir.mat(f"{prefix}Shelf", "#c8bea8", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#b5332a", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#25589c", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d8a82c", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _emit_poly(root, poly, z0: float, z1: float, wall_mat: int, top_mat: int | None = None, road_avoid=None) -> None:
    ox, oy, _ = ORIGIN
    clipped = poly.intersection(sbox(-13999.6, 13000.4, -13000.25, 13999.75))
    if road_avoid is not None:
        clipped = clipped.difference(road_avoid)
    if clipped.is_empty:
        return
    loc = translate(clipped, xoff=-ox, yoff=-oy)
    root.extrude_shapely(loc, z0, z1, wall_mat=wall_mat, top_mat=top_mat if top_mat is not None else wall_mat)


def _build_nw_3rd_st_monumental_portal_building(root, p: dict) -> None:
    """Attested NW corner monumental cream-stone portal-arch office building (`北侧米黄门式街角大楼`, `BD_010 H01-SJ-R`!)."""
    ox, oy, _ = ORIGIN
    # Sits cleanly inside `core` (`X in [-13066, -13025], Y in [13823, 13857]`), facing SE toward Shangdi 3rd St junction!
    cx, cy = -13045.5, 13840.2
    yaw = math.radians(-20.0)  # local -Y faces SSE (160 deg) toward `H01-SJ-R`, local +X faces ENE (70 deg) toward Information Rd
    b = root.child((cx - ox, cy - oy, 0.14), yaw)

    W, D, H = 32.0, 17.5, 29.2
    # Main backing mass & flank cream-stone portal legs (`5.6 m` wide left & right piers + `6.2 m` tall top attic beam!)
    b.box((0.0, 2.2, 0.5 * H), (W, D - 4.4, H), p["portal_cream"])
    for sx_leg in (-0.5 * W + 2.8, 0.5 * W - 2.8):
        b.box((sx_leg, -0.5 * D + 2.4, 0.5 * H), (5.6, 4.8, H), p["portal_cream"])
        for kz_w in range(6):
            zw = 3.2 + kz_w * 3.5
            b.box((sx_leg, -0.5 * D - 0.04, zw), (1.5, 0.10, 2.0), p["win_glass"])
            b.box((sx_leg, 0.5 * D + 0.04, zw), (1.5, 0.10, 2.0), p["win_glass"])

    # Monumental top cream-stone portal lintel (`Z = 23.0..29.2 m`) with 4 recessed lattice frieze openings (`H01-SJ-R`!)
    b.box((0.0, -0.5 * D + 2.4, 26.1), (W, 4.8, 6.2), p["portal_cream"])
    b.box((0.0, -0.5 * D + 2.4, 29.4), (W + 0.6, 5.2, 0.40), p["tower_trim"])
    for kx_f in (-7.2, -2.4, 2.4, 7.2):
        b.box((kx_f, -0.5 * D - 0.05, 25.8), (3.4, 0.24, 1.85), p["deep_curtain"])
        b.box((kx_f, -0.5 * D - 0.12, 25.8), (3.4, 0.08, 0.14), p["portal_cream"])
        b.box((kx_f, -0.5 * D - 0.12, 25.8), (0.14, 0.08, 1.85), p["portal_cream"])

    # Deep recessed dark-blue glass curtain-wall center bay (`width = 20.8 m`, `Z = 0.2..23.0 m`) on BOTH south & north faces!
    b.box((0.0, 0.0, 11.5), (20.8, D - 2.2, 23.0), p["deep_curtain"])
    for y_mull in (-0.5 * D + 1.05, 0.5 * D - 1.05):
        for kx_m in range(-4, 5):
            b.box((kx_m * 2.25, y_mull, 11.5), (0.14, 0.18, 22.8), p["mullion"])
        for kz_m in range(1, 7):
            b.box((0.0, y_mull, kz_m * 3.35), (20.6, 0.18, 0.18), p["mullion"])

    # Signature inner terracotta-red giant `T`-column portal frame inside the south recessed atrium (`H01-SJ-R` center!)
    for sx_tc in (-2.2, 2.2):
        b.box((sx_tc, -0.5 * D + 1.35, 10.2), (1.05, 1.05, 20.4), p["portal_red"])
    b.box((0.0, -0.5 * D + 1.35, 20.6), (11.6, 1.15, 1.10), p["portal_red"])
    # 1F entrance canopy & granite steps facing 3rd St corner
    b.box((0.0, -0.5 * D - 0.45, 3.65), (9.6, 2.2, 0.22), p["canopy_alu"])
    b.box((0.0, -0.5 * D - 0.35, 0.08), (10.4, 2.4, 0.16), p["tower_trim"])

    # East elevation (facing `info-west-southbound` & right-turn slip lane `w174646967`): gridded stone-and-glass bays
    for ky_e in (-4.8, 0.0, 4.8):
        for kz_e in range(7):
            b.box((0.5 * W + 0.04, ky_e, 2.4 + kz_e * 3.5), (0.12, 3.2, 2.1), p["win_glass"])


def _campus_perimeter_fence(root, pts: list[tuple[float, float]], p: dict, road_avoid=None) -> None:
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 3.20)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-13998.0 <= px <= -13003.2 and 13002.0 <= py <= 13998.8):
                continue
            if road_avoid is not None and road_avoid.contains(Point(px, py)):
                continue
            sc = root.child((px - ox, py - oy, 0.145), yaw)
            sc.box((0.0, 0.0, 1.08), (0.48, 0.48, 2.16), p["podium_stone"])
            sc.box((0.0, 0.0, 2.20), (0.58, 0.58, 0.10), p["tower_trim"])
            if bi < nb:
                nx_p, ny_p = x0 + (bi + 1) / nb * (x1 - x0), y0 + (bi + 1) / nb * (y1 - y0)
                if not (-13998.0 <= nx_p <= -13003.2 and 13002.0 <= ny_p <= 13998.8):
                    continue
                if road_avoid is not None and road_avoid.contains(Point(0.5 * (px + nx_p), 0.5 * (py + ny_p))):
                    continue
                sc.box((0.5 * bl, 0.0, 0.28), (bl, 0.32, 0.56), p["podium_stone"])
                sc.box((0.5 * bl, 0.0, 0.58), (bl, 0.38, 0.06), p["tower_trim"])
                sc.box((0.5 * bl, 0.0, 1.94), (bl, 0.05, 0.05), p["iron_rail"])
                sc.box((0.5 * bl, 0.0, 0.72), (bl, 0.05, 0.05), p["iron_rail"])
                n_pk = max(4, int(round(bl / 0.22)))
                for kp in range(1, n_pk):
                    xk = kp * (bl / n_pk)
                    sc.cylinder((xk, 0.0, 0.60), (xk, 0.0, 2.00), 0.015, p["iron_rail"], 6)


def _campus_gatezone(root, wx: float, wy: float, yaw: float, throat_w: float, title: str, p: dict) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.145), yaw)
    hw = 0.5 * throat_w

    sc.box((-hw - 2.40, 0.0, 1.18), (4.30, 0.72, 2.36), p["gate_granite"])
    sc.box((-hw - 2.40, 0.0, 2.42), (4.55, 0.86, 0.12), p["tower_trim"])
    sc.text_3d(title, (-hw - 2.40, -0.40, 1.35), 0.34, p["sign_white"], local_yaw=0.0, max_width=3.7, bold=True, depth=0.03)

    sc.box((hw + 1.85, 0.20, 1.35), (2.45, 2.15, 2.70), p["gate_granite"])
    sc.box((hw + 1.85, 0.20, 1.52), (2.52, 2.22, 1.25), p["shop_glass"])
    sc.box((hw + 1.65, -0.10, 2.82), (3.45, 3.10, 0.18), p["canopy_alu"])
    sc.box((hw + 1.65, -0.10, 2.71), (3.20, 2.85, 0.04), p["interior_light"])
    for xw in (hw + 3.35, hw + 4.25):
        sc.box((xw, 0.0, 1.05), (0.12, 0.12, 2.10), p["inox_silver"])
    sc.box((hw + 3.80, 0.0, 2.08), (1.10, 0.24, 0.12), p["inox_silver"])

    for sgn in (-1.0, 1.0):
        px_b = sgn * (hw + 0.42)
        sc.box((px_b, -0.45, 0.54), (0.34, 0.34, 1.08), p["boom_red"])
        sc.box((px_b, -0.45, 1.10), (0.38, 0.38, 0.06), p["inox_silver"])
        arm_len = min(3.1, hw - 0.35)
        sc.beam((px_b, -0.45, 0.92), (px_b - sgn * arm_len, -0.45, 0.96), 0.06, 0.08, p["sign_white"])
        for kb in range(3):
            bx = px_b - sgn * (0.55 + kb * 0.95)
            sc.box((bx, -0.45, 0.94), (0.36, 0.07, 0.09), p["boom_red"])


def _build_jinrong_kemao_tower(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    poly = Polygon(JINRONG_KEMAO_OSM)

    _emit_poly(root, poly.buffer(-3.55), 0.14, 4.30, p["interior_wall"])
    _emit_poly(root, poly, 0.14, 0.42, p["podium_stone"])
    _emit_poly(root, poly, 4.30, 8.15, p["podium_terra"])
    _emit_poly(root, poly.buffer(0.16), 8.15, 8.44, p["tower_trim"])

    ex0, ey0 = -13046.5, 13911.2
    ex1, ey1 = -13081.0, 13992.0
    seg_dx, seg_dy = ex1 - ex0, ey1 - ey0
    seg_len = math.hypot(seg_dx, seg_dy)
    facade_yaw = math.atan2(seg_dy, seg_dx)
    arcade = root.child(((0.5 * (ex0 + ex1)) - ox, (0.5 * (ey0 + ey1)) - oy, 0.0), facade_yaw)

    arcade.box((0.0, -0.18, 3.98), (seg_len - 1.2, 0.44, 0.88), p["fascia_dark"])
    arcade.box((0.0, -0.68, 4.46), (seg_len - 0.8, 1.45, 0.14), p["canopy_alu"])
    arcade.box((0.0, -0.68, 4.37), (seg_len - 1.4, 1.25, 0.04), p["tower_trim"])

    half_s = 0.5 * (seg_len - 3.0)
    arcade.quad((-half_s, 0.08, 0.36), (half_s, 0.08, 0.36), (half_s, 0.08, 3.54), (-half_s, 0.08, 3.54), p["shop_glass"])
    arcade.box((0.0, 3.45, 2.20), (seg_len - 3.2, 0.24, 3.90), p["interior_wall"])
    arcade.box((0.0, 1.75, 4.18), (seg_len - 3.2, 3.20, 0.12), p["interior_light"])

    n_bays = 6
    bay_pitch = (seg_len - 4.0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_idx = 1
    for bi in range(n_bays + 1):
        px_l = -0.5 * (seg_len - 4.0) + bi * bay_pitch
        arcade.box((px_l, -0.04, 2.15), (0.82, 0.60, 3.75), p["podium_terra"])
        if bi < n_bays:
            cx_l = px_l + 0.5 * bay_pitch
            arcade.box((cx_l, -0.06, 6.20), (2.32, 0.24, 2.02), p["tower_trim"])
            arcade.box((cx_l, -0.14, 5.22), (2.48, 0.34, 0.14), p["podium_stone"])
            arcade.quad((cx_l - 0.98, -0.12, 5.34), (cx_l + 0.98, -0.12, 5.34),
                        (cx_l + 0.98, -0.12, 7.06), (cx_l - 0.98, -0.12, 7.06), p["win_glass"])
            arcade.box((cx_l, -0.14, 6.20), (0.07, 0.08, 1.72), p["tower_trim"])
            if bi in (1, 2, 3, 4):
                shop_display(
                    arcade.child((cx_l, 0.35, 0.16), 0.0),
                    min(3.80, bay_pitch - 1.35),
                    shop_idx,
                    p["mullion"],
                    p["interior_light"],
                    p["shelf"],
                    tones,
                    clear_depth=2.20,
                )
                shop_idx += 1

    for sx_b, stxt, scol, sh in (
        (-16.0, "烟酒茶行", p["boc_red"], 0.48),
        (-4.5, "中国银行", p["sign_white"], 0.52),
        (3.8, "BANK OF CHINA", p["sign_white"], 0.36),
        (15.5, "中国银行 · 24h自助", p["sign_white"], 0.44),
    ):
        arcade.text_3d(stxt, (sx_b, -0.42, 3.98), sh, scol, local_yaw=0.0, max_width=7.8, bold=True, depth=0.04)
    arcade.cylinder((-8.2, -0.39, 3.98), (-8.2, -0.46, 3.98), 0.32, p["boc_red"], 14)

    tower_upper = poly.buffer(-1.35)
    _emit_poly(root, tower_upper.buffer(-0.35), 8.44, 11.35, p["win_glass"])
    _emit_poly(root, tower_upper, 11.35, 11.65, p["tower_trim"])

    z_u0, z_u1 = 11.65, 34.65
    n_uf = 7
    ufh = (z_u1 - z_u0) / n_uf
    for fi in range(n_uf):
        zf = z_u0 + fi * ufh
        _emit_poly(root, tower_upper, zf, zf + 1.15, p["tower_beige"])
        _emit_poly(root, tower_upper.buffer(-0.24), zf + 1.15, zf + ufh - 0.22, p["win_glass"])
        _emit_poly(root, tower_upper.buffer(0.06), zf + ufh - 0.22, zf + ufh, p["tower_trim"])

    n_pil = 14
    for ki in range(n_pil + 1):
        px_u = -0.5 * (seg_len - 5.0) + ki * ((seg_len - 5.0) / n_pil)
        arcade.box((px_u, 1.28, 0.5 * (z_u0 + z_u1)), (1.15, 0.48, z_u1 - z_u0), p["tower_beige"])

    _emit_poly(root, tower_upper, z_u1, z_u1 + 1.15, p["tower_beige"])
    _emit_poly(root, tower_upper.buffer(0.20), z_u1 + 1.15, z_u1 + 1.44, p["tower_trim"])


def _build_west_tech_blocks_and_streetwall_gates(root, p: dict, road_avoid) -> None:
    ox, oy, _ = ORIGIN
    _build_nw_3rd_st_monumental_portal_building(root, p)

    for _, pts, z_top, n_fl, wall_key in WEST_PARCEL_BLOCKS:
        poly = Polygon(pts)
        _emit_poly(root, poly, 0.14, 0.90, p["podium_stone"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.22), 0.90, 3.35, p["shop_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.35, 3.85, p["tower_trim"], road_avoid=road_avoid)
        fh = (z_top - 3.85) / n_fl
        for fi in range(n_fl):
            zf = 3.85 + fi * fh
            _emit_poly(root, poly, zf, zf + 1.10, p[wall_key], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.22), zf + 1.10, zf + fh - 0.20, p["win_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(0.05), zf + fh - 0.20, zf + fh, p["tower_trim"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(0.16), z_top, z_top + 0.85, p["tower_trim"], road_avoid=road_avoid)

    w_wall_off = (-8.60 - 4.85) / W_COS
    _campus_perimeter_fence(
        root,
        [(x_west_center(13872.5) + w_wall_off, 13872.5), (x_west_center(13892.0) + w_wall_off, 13892.0)],
        p,
        road_avoid=road_avoid,
    )
    _campus_perimeter_fence(
        root,
        [
            (x_west_center(13859.5) + w_wall_off, 13859.5),
            (-13022.5, 13848.0),
            (-13034.8, 13816.8),
            (-13067.5, 13806.2),
        ],
        p,
        road_avoid=road_avoid,
    )
    _campus_perimeter_fence(
        root,
        [(-13081.0, 13801.8), (-13130.0, 13786.0), (-13215.0, 13759.5)],
        p,
        road_avoid=road_avoid,
    )
    # Set-back school/park fence behind the SW greenbelt & bus waiting lightbox zone (`BD_010 H01-SJ-R` left!)
    _campus_perimeter_fence(
        root,
        [(-13022.0, 13772.0), (-13088.0, 13752.0), (-13180.0, 13724.0)],
        p,
        road_avoid=road_avoid,
    )

    west_gate_yaw = math.atan2(13882.50 - 14000.0, -13002.13 - (-13055.055))
    _campus_gatezone(
        root,
        x_west_center(13899.0) + (-8.60 - 6.20) / W_COS,
        13899.0,
        west_gate_yaw,
        9.6,
        "金隅嘉华科技园",
        p,
    )
    _campus_gatezone(
        root,
        x_west_center(13866.0) + (-8.60 - 6.60) / W_COS,
        13866.0,
        west_gate_yaw,
        8.6,
        "上地信息产业园",
        p,
    )
    sd3_gate_yaw = math.atan2(13776.73 - 13811.00, -13136.25 - (-13030.77)) + math.pi
    _campus_gatezone(
        root,
        -13074.2,
        13811.5,
        sd3_gate_yaw,
        8.8,
        "金隅嘉华南门",
        p,
    )

    # Low Shichuang Forecourt Granite Bollards & Directory Plinth (`实创前场`, open view to curved 1F white pilotis!)
    fc_yaw = west_gate_yaw + math.pi
    fc = root.child((-13018.2 - ox, 13982.5 - oy, 0.148), fc_yaw)
    for bx_f in (-5.2, -3.6, 3.6, 5.2):
        fc.cylinder((bx_f, 0.0, 0.0), (bx_f, 0.0, 0.62), 0.11, p["podium_stone"], 10)
        fc.cylinder((bx_f, 0.0, 0.56), (bx_f, 0.0, 0.62), 0.115, p["inox_silver"], 10)
    fc.box((-4.5, 0.6, 0.58), (1.45, 0.22, 1.16), p["gate_granite"])
    fc.box((-4.5, 0.58, 0.88), (1.32, 0.24, 0.36), p["sign_blue"])
    fc.text_3d("实创前场 P", (-4.5, 0.44, 0.88), 0.18, p["sign_white"], local_yaw=0.0, max_width=1.20, bold=True, depth=0.02)


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _, _, _, road_union, _, _, _ = build_road_geometry()
    road_avoid = road_union.buffer(0.45)
    _build_jinrong_kemao_tower(root, p)
    _build_west_tech_blocks_and_streetwall_gates(root, p, road_avoid)
