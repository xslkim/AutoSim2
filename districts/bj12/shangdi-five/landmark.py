"""BJ12 H02 `shangdi-five`: `BD_008 H02-TC` South Reddish-Brown Tech Complex, Engraved Sign Wall & `BD_010 H02-LJ` 6th St Corner.

BJ12 Upgrades (`补南侧红褐街墙、入口挑檐、蓝色路牌、红砖步道与树池；绿篱直角内折、刻字景墙、道闸和院内垂直车位；H02-LJ 六街口开口与退距`):
  1. Builds the South-of-4th-St 8F Tech Complex (`上地科技综合楼`, `BD_008 H02-TC-F/R`, closing `BJ11_H02_01` south void):
     - Strictly inside `H02 core` (`X <= -13001.6, Y >= 14002.0`) and `100%` subtracted against `SHICHUANG_KEEP_OUT`
       (`0.000 m^2` overlap with single-load `shichuang_tower.py`!).
     - Features a 2F rusticated light-grey granite podium (`Z = 0.14..7.45 m`), 6F reddish-brown brick upper facade
       (`Z = 7.45..26.6 m`) with punched casement windows & curved upper curtain-glass crown, a projecting semi-cylindrical
       vertical glass bay (`半圆柱弧形玻璃凸窗`), and a wide cantilevered main entrance canopy (`首层挑檐门厅`) with tension rods.
     - Forecourt framed by the **right-angle inward-folded evergreen hedge (`绿篱直角内折`)**, **white stone engraved
       `上地科技综合楼` monument wall (`刻字景墙`)**, and **twin dark boom-gate pedestals (`深色道闸门柱`)**, while keeping the
       north side 100% continuous green-mesh low wall (`H02-CX`, zero north mirror gates!).
  2. Adds `BD_010 H02-LJ-F/R` Shangdi 6th St x Information Rd deep-setback campus buildings (`弘源首著大厦`, `上地研华科技大厦`)
     and wrought-iron/hedge corner perimeter walls (`街角围墙`).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.storefront import display as shop_display
from street import (
    CHUANGYE_EXT_LINE,
    INFO_EAST_PTS,
    INFO_WEST_PTS,
    ORIGIN,
    P4_0,
    P5_0,
    P5_1,
    SD4_EXT_LINE,
    SD5_EAST_EXT_LINE,
    YAW4,
    YAW5,
    YAW5E,
    pt4,
    pt5,
)

CORE_CLIP = sbox(-13999.8, 14000.02, -13000.0, 14999.9)

INNO_CENTER = (-13037.5, 14087.5)
INNO_YAW_DEG = 24.0

# Exact Shichuang Tower (`w283044146` + `w915791974`) exclusion buffer so `H02 core` NEVER overlaps `shichuang_tower.py`!
SHICHUANG_KEEP_OUT = Polygon([
    (-13002.6, 14045.0),
    (-12996.0, 14027.0),
    (-12980.0, 14001.0),
    (-12904.0, 14050.0),
    (-12915.0, 14077.0),
    (-13000.5, 14047.5),
]).buffer(0.8)


def landmark_palette(ir, prefix: str = "SD5_L_") -> dict:
    return {
        "yellow_brick": ir.mat(f"{prefix}YellowBrick", "#c49c72", rough=0.72),
        "tan_band": ir.mat(f"{prefix}TanBand", "#9e7758", rough=0.75),
        "trellis_white": ir.mat(f"{prefix}TrellisWhite", "#e6e7e4", rough=0.42, metal=0.22),
        "win_frame_w": ir.mat(f"{prefix}WinFrameWhite", "#dedfda", rough=0.46),
        "corner_glass": ir.mat(f"{prefix}CornerGlass", "#263b38", kind="facade_glass", rough=0.08, metal=0.16),
        "office_glass": ir.mat(f"{prefix}OfficeGlass", "#2e3f49", kind="facade_glass", rough=0.09, metal=0.15),
        "cyl_glass": ir.mat(f"{prefix}CylCurtainGlass", "#465f73", kind="facade_glass", rough=0.07, metal=0.22),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#374c52", kind="glass", rough=0.08),
        "red_brick": ir.mat(f"{prefix}SouthRedBrick", "#8f4e42", rough=0.76),
        "tech_red_brick": ir.mat(f"{prefix}TechComplexBrick", "#8a483c", rough=0.72),
        "rustic_granite": ir.mat(f"{prefix}RusticGreyGranite", "#aba8a0", rough=0.70),
        "monument_white": ir.mat(f"{prefix}MonumentStoneWhite", "#e7e5de", rough=0.52),
        "hedge_green": ir.mat(f"{prefix}TrimmedHedge", "#2d4226", kind="leaf", rough=0.84),
        "cream_trim": ir.mat(f"{prefix}CreamTrim", "#d8d1c3", rough=0.66),
        "white_wall": ir.mat(f"{prefix}AnnexWhite", "#e3e4df", rough=0.64),
        "alu_silver": ir.mat(f"{prefix}AluSilverPanel", "#bfc5cc", kind="metal", rough=0.38, metal=0.32),
        "dark_band": ir.mat(f"{prefix}AluDarkBand", "#323840", kind="metal", rough=0.42, metal=0.40),
        "green_mesh": ir.mat(f"{prefix}GreenWireMesh", "#2b4d3b", kind="metal", rough=0.48, metal=0.35),
        "green_post": ir.mat(f"{prefix}GreenFencePost", "#234031", kind="metal", rough=0.44, metal=0.42),
        "plinth_stone": ir.mat(f"{prefix}FencePlinth", "#c4bfb5", rough=0.70),
        "teal_roof": ir.mat(f"{prefix}AnnexTealRoof", "#4e7573", kind="metal", rough=0.48, metal=0.28),
        "campus_grey": ir.mat(f"{prefix}CampusGrey", "#94979b", rough=0.70),
        "campus_beige": ir.mat(f"{prefix}CampusBeige", "#b4aa9a", rough=0.70),
        "campus_terra": ir.mat(f"{prefix}CampusTerra", "#a66452", rough=0.72),
        "gate_granite": ir.mat(f"{prefix}GateBlackGranite", "#1d2024", rough=0.38),
        "booth_dark": ir.mat(f"{prefix}BoothDark", "#25282c", kind="metal", rough=0.44, metal=0.35),
        "booth_roof": ir.mat(f"{prefix}BoothRoof", "#b8b4aa", rough=0.62),
        "inox": ir.mat(f"{prefix}InoxGate", "#b6bcc2", kind="metal", rough=0.28, metal=0.78),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#23262a", kind="metal", rough=0.42, metal=0.52),
        "boom_red": ir.mat(f"{prefix}BoomRed", "#c4302a", kind="paint", rough=0.45),
        "cardboard": ir.mat(f"{prefix}ParcelBox", "#a98860", rough=0.82),
        "cone_black": ir.mat(f"{prefix}ConeBlack", "#292b2e", rough=0.76),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#3b3935", rough=0.80),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#eedcb9", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c8bea8", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#26589c", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#c24135", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d6a62e", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _emit_poly(root, poly, z0: float, z1: float, wall_m: int, top_m: int | None = None, clip_box=CORE_CLIP) -> None:
    ox, oy, _ = ORIGIN
    c = poly.intersection(clip_box)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _road_sidewalk_keepout():
    sd5_west = LineString([(-13467.0, 14191.65), (-13333.81, 14252.79), (-13196.17, 14314.82), P5_0]).buffer(8.80, cap_style=2)
    sd5_mid = Polygon([pt5(-6.0, -9.35), pt5(149.0, -9.35), pt5(149.0, 8.95), pt5(-6.0, 8.95)])
    sd6 = LineString([(-13590.8, 14462.1), (-13456.6, 14524.7), (-13315.7, 14585.9), (-13301.5, 14592.7), (-13165.24, 14654.61), (-13024.6, 14714.1)]).buffer(8.60, cap_style=2)
    sd7 = LineString([(-13704.0, 14723.1), (-13435.3, 14843.5), (-13425.5, 14859.5), (-13282.57, 14908.31), (-13152.4, 14947.9)]).buffer(10.80, cap_style=2)
    kaituo = LineString([(-13220.92, 13995.33), (-13333.81, 14252.79), (-13456.6, 14524.7), (-13577.5, 14783.6)]).buffer(8.60, cap_style=2)
    throats = unary_union([
        LineString([(-13122.0, 14195.0), (-13098.0, 14205.5)]).buffer(4.55, cap_style=2),
        LineString([(-13248.0, 14474.0), (-13222.0, 14485.0)]).buffer(4.55, cap_style=2),
        LineString([(-13352.0, 14696.0), (-13325.0, 14708.0)]).buffer(4.55, cap_style=2),
        LineString([(-13168.0, 14232.0), (-13194.0, 14221.0)]).buffer(4.35, cap_style=2),
        LineString([(-13256.0, 14418.0), (-13284.0, 14406.0)]).buffer(4.55, cap_style=2),
        LineString([(-13022.5, 14333.0), (-12994.0, 14345.5)]).buffer(4.35, cap_style=2),
        LineString([(-13098.0, 14500.0), (-13072.0, 14512.0)]).buffer(4.55, cap_style=2),
    ])
    return unary_union([
        LineString(INFO_WEST_PTS).buffer(13.35, cap_style=2),
        LineString(INFO_EAST_PTS).buffer(13.35, cap_style=2),
        SD4_EXT_LINE.buffer(9.20, cap_style=2, join_style=2),
        CHUANGYE_EXT_LINE.buffer(9.50, cap_style=2, join_style=2),
        SD5_EAST_EXT_LINE.buffer(9.20, cap_style=2, join_style=2),
        sd5_west,
        sd5_mid,
        sd6,
        sd7,
        kaituo,
        throats,
    ])


def _secondary_gate_station(root, p: dict, wx: float, wy: float, yaw_deg: float, title: str, throat_half: float = 4.65) -> None:
    ox, oy, _ = ORIGIN
    if not (-13992.0 <= wx <= -13009.0 and 14008.0 <= wy <= 14992.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.14), math.radians(yaw_deg))
    x_booth = -(throat_half + 1.15)
    x_wall = -(throat_half + 3.85)
    x_post = throat_half + 0.45
    sc.box((x_booth, 0.0, 1.15), (1.8, 2.2, 2.30), p["booth_dark"])
    sc.box((x_booth, 0.0, 2.38), (2.3, 2.6, 0.16), p["booth_roof"])
    sc.quad((x_booth - 0.65, -1.12, 0.95), (x_booth + 0.65, -1.12, 0.95),
            (x_booth + 0.65, -1.12, 2.05), (x_booth - 0.65, -1.12, 2.05), p["shop_glass"])
    sc.box((x_wall, -0.35, 0.88), (3.2, 0.46, 1.76), p["gate_granite"])
    sc.box((x_wall, -0.35, 1.80), (3.36, 0.56, 0.08), p["booth_roof"])
    sc.text_3d(title, (x_wall, -0.62, 0.98), 0.28, p["inox"], local_yaw=0.0, max_width=2.9, bold=True, depth=0.02)
    sc.box((x_post, 0.0, 0.62), (0.28, 0.28, 1.24), p["booth_dark"])
    span = (x_post - 0.25) - (x_booth + 1.05)
    n_seg = 6
    seg_w = span / n_seg
    for ks in range(n_seg):
        xc = (x_booth + 1.05) + (ks + 0.5) * seg_w
        sc.box((xc, 0.10, 1.04), (seg_w, 0.06, 0.08), p["boom_red"] if ks % 2 == 0 else p["win_frame_w"])


def _lobby_entrance_canopy(root, p: dict, wx: float, wy: float, yaw_deg: float, width: float = 6.4) -> None:
    ox, oy, _ = ORIGIN
    if not (-13994.0 <= wx <= -13004.5 and 14006.0 <= wy <= 14994.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.14), math.radians(yaw_deg))
    sc.box((0.0, -0.85, 0.05), (width + 1.2, 2.1, 0.10), p["cream_trim"])
    sc.box((0.0, -0.32, 1.72), (width, 0.72, 3.32), p["booth_dark"])
    sc.box((0.0, -0.95, 3.36), (width + 1.1, 2.05, 0.18), p["booth_dark"])
    sc.box((0.0, -0.95, 3.47), (width + 0.9, 1.85, 0.05), p["inox"])
    for dx_p in (-0.5 * width + 0.22, 0.5 * width - 0.22):
        sc.box((dx_p, -1.72, 1.66), (0.18, 0.18, 3.32), p["booth_dark"])
    for dx_g in (-0.26 * width, 0.0, 0.26 * width):
        sc.quad((dx_g - 0.11 * width, -0.70, 0.14), (dx_g + 0.11 * width, -0.70, 0.14),
                (dx_g + 0.11 * width, -0.70, 3.05), (dx_g - 0.11 * width, -0.70, 3.05), p["shop_glass"])
    sc.box((0.0, -0.71, 2.25), (width - 0.5, 0.05, 0.07), p["inox"])
    sc.box((0.0, -0.25, 3.02), (width - 0.8, 0.45, 0.08), p["interior_light"])


def _green_mesh_low_wall_world(root, p: dict, pts: list[tuple[float, float]]) -> None:
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.80)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-13998.0 <= px <= -13000.25 and 14002.0 <= py <= 14998.0):
                continue
            sc = root.child((px - ox, py - oy, 0.14), yaw)
            sc.box((0.0, 0.0, 0.86), (0.06, 0.06, 1.72), p["green_post"])
            if bi < nb and (x0 + (bi + 1) / nb * (x1 - x0)) <= -13000.25:
                sc.box((0.5 * bl, 0.0, 0.19), (bl, 0.24, 0.38), p["plinth_stone"])
                sc.box((0.5 * bl, 0.0, 1.68), (bl, 0.04, 0.04), p["green_post"])
                sc.box((0.5 * bl, 0.0, 1.04), (bl, 0.03, 0.03), p["green_post"])
                sc.box((0.5 * bl, 0.0, 0.44), (bl, 0.04, 0.04), p["green_post"])
                n_w = max(5, int(round(bl / 0.24)))
                for kw in range(1, n_w):
                    xw = kw * (bl / n_w)
                    sc.cylinder((xw, 0.0, 0.42), (xw, 0.0, 1.68), 0.011, p["green_mesh"], 5)


def _fence_run_world(root, p: dict, x0: float, y0: float, x1: float, y1: float, gate_t: tuple[float, float] | None = None, gate_title: str | None = None) -> None:
    ox, oy, _ = ORIGIN
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 2.5:
        return
    yaw = math.atan2(dy, dx)
    sc = root.child((x0 - ox, y0 - oy, 0.14), yaw)
    n_bays = max(1, int(round(ln / 4.8)))
    step = ln / n_bays
    for kb in range(n_bays + 1):
        s_here = kb * step
        wx_h = x0 + (s_here / ln) * dx
        if wx_h > -13000.35:
            continue
        in_gate = gate_t is not None and (gate_t[0] + 0.15 < s_here < gate_t[1] - 0.15)
        if not in_gate:
            sc.box((s_here, 0.0, 0.88), (0.44, 0.44, 1.76), p["cream_trim"])
            sc.box((s_here, 0.0, 1.79), (0.52, 0.52, 0.07), p["booth_roof"])
        if kb < n_bays:
            s_mid = s_here + 0.5 * step
            wx_m = x0 + (s_mid / ln) * dx
            if wx_m > -13000.55:
                continue
            if gate_t is not None and not (s_here + step <= gate_t[0] + 0.05 or s_here >= gate_t[1] - 0.05):
                continue
            sc.box((s_mid, 0.0, 0.18), (step - 0.40, 0.24, 0.36), p["cream_trim"])
            sc.box((s_mid, 0.0, 1.50), (step - 0.40, 0.05, 0.05), p["iron_fence"])
            sc.box((s_mid, 0.0, 0.42), (step - 0.40, 0.05, 0.05), p["iron_fence"])
            n_pick = max(4, int(round((step - 0.5) / 0.52)))
            for kp in range(n_pick):
                sp = s_here + 0.32 + kp * ((step - 0.64) / max(1, n_pick - 1))
                sc.box((sp, 0.0, 0.96), (0.035, 0.035, 1.12), p["iron_fence"])
    if gate_t is not None:
        g0, g1 = gate_t
        for gs in (g0, g1):
            if x0 + (gs / ln) * dx <= -13000.45:
                sc.box((gs, 0.0, 1.04), (0.62, 0.62, 2.08), p["gate_granite"])
                sc.box((gs, 0.0, 2.12), (0.74, 0.74, 0.09), p["booth_roof"])
        if gate_title and x0 + ((g0 - 1.8) / ln) * dx <= -13001.5:
            sc.box((g0 - 1.65, -0.05, 0.92), (2.75, 0.44, 1.84), p["gate_granite"])
            sc.box((g0 - 1.65, -0.05, 1.88), (2.90, 0.54, 0.08), p["booth_roof"])
            sc.text_3d(gate_title, (g0 - 1.65, -0.30, 1.04), 0.25, p["inox"], local_yaw=0.0, max_width=2.45, bold=True, depth=0.02)
        sc.box((0.5 * (g0 + g1), 1.85, 0.01), (g1 - g0 - 0.5, 4.2, 0.02), p["campus_grey"])


def _build_gaoli_2000_building(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    sw_x, sw_y = -13126.37, 14371.03
    se_x, se_y = -13075.07, 14394.86
    b_yaw = math.atan2(se_y - sw_y, se_x - sw_x)
    b = root.child((sw_x - ox, sw_y - oy, 0.14), b_yaw)

    len_x = 46.5
    dep_y = 19.2
    z_1f = 4.35
    z_top = 20.15

    b.box((0.5 * len_x + 1.8, 0.5 * (3.70 + dep_y), 0.5 * z_1f), (len_x - 3.6, dep_y - 3.70, z_1f), p["interior_wall"])
    b.box((len_x - 2.2, 1.85, 0.5 * z_1f), (4.4, 3.70, z_1f), p["yellow_brick"])

    upper_poly = Polygon([(3.85, 0.0), (len_x, 0.0), (len_x, dep_y), (0.0, dep_y), (0.0, 3.85)])
    b.extrude_shapely(upper_poly, z_1f, z_top, wall_mat=p["yellow_brick"], top_mat=p["booth_roof"])

    n_upper = 4
    fh = (z_top - z_1f) / n_upper
    for fi in range(n_upper + 1):
        zb = z_1f + fi * fh
        b.box((0.5 * (3.85 + len_x), -0.05, zb), (len_x - 3.85, 0.12, 0.42), p["tan_band"])
        b.box((-0.05, 0.5 * (3.85 + dep_y), zb), (0.12, dep_y - 3.85, 0.42), p["tan_band"])

    bay_x0, bay_x1 = 4.20, len_x - 1.20
    n_bays = 6
    pitch = (bay_x1 - bay_x0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_id = 1
    for bi in range(n_bays + 1):
        px = bay_x0 + bi * pitch
        b.box((px, -0.14, 0.5 * z_top), (0.86, 0.36, z_top), p["yellow_brick"])
        if bi < n_bays:
            cx = px + 0.5 * pitch
            for fi in range(n_upper):
                wz0 = z_1f + fi * fh + 0.78
                wz1 = z_1f + (fi + 1) * fh - 0.52
                wzm = 0.5 * (wz0 + wz1)
                wh = wz1 - wz0
                for sub_off in (-0.24 * pitch, 0.24 * pitch):
                    wx_c = cx + sub_off
                    ww = 0.34 * pitch
                    b.box((wx_c, -0.03, wzm), (ww + 0.14, 0.08, wh + 0.14), p["win_frame_w"])
                    b.quad((wx_c - 0.5 * ww, -0.08, wz0), (wx_c + 0.5 * ww, -0.08, wz0),
                           (wx_c + 0.5 * ww, -0.08, wz1), (wx_c - 0.5 * ww, -0.08, wz1), p["office_glass"])
                    b.box((wx_c, -0.09, wzm), (0.06, 0.05, wh), p["win_frame_w"])
                    b.box((wx_c, -0.09, wzm + 0.22 * wh), (ww, 0.05, 0.06), p["win_frame_w"])

            if bi < 5:
                b.quad((cx - 0.42 * pitch, 0.28, 0.24), (cx + 0.42 * pitch, 0.28, 0.24),
                       (cx + 0.42 * pitch, 0.28, z_1f - 0.32), (cx - 0.42 * pitch, 0.28, z_1f - 0.32), p["shop_glass"])
                b.box((cx, 0.24, z_1f - 1.15), (0.84 * pitch, 0.08, 0.08), p["win_frame_w"])
                b.box((cx, 1.85, z_1f - 0.16), (0.82 * pitch, 2.80, 0.10), p["interior_light"])
                if bi in (0, 1, 2):
                    shop_display(
                        b.child((cx, 0.55, 0.02), 0.0),
                        min(3.60, pitch - 1.30),
                        shop_id,
                        p["win_frame_w"],
                        p["interior_light"],
                        p["shelf"],
                        tones,
                        clear_depth=2.20,
                    )
                    shop_id += 1

    for ky in range(4):
        py_g = 4.5 + ky * 4.4
        b.box((-0.12, py_g, 0.5 * z_top), (0.32, 0.78, z_top), p["yellow_brick"])
        if ky < 3:
            wy_g = py_g + 2.2
            for fi in range(1, n_upper + 1):
                wz_g = 0.8 + fi * fh
                b.box((-0.04, wy_g, wz_g), (0.08, 1.05, 1.65), p["win_frame_w"])
                b.quad((-0.09, wy_g + 0.45, wz_g - 0.75), (-0.09, wy_g - 0.45, wz_g - 0.75),
                       (-0.09, wy_g - 0.45, wz_g + 0.75), (-0.09, wy_g + 0.45, wz_g + 0.75), p["office_glass"])

    corner_poly = Polygon([(0.15, 3.85), (3.85, 0.15), (4.25, 0.15), (4.25, 4.25), (0.15, 4.25)])
    b.extrude_shapely(corner_poly, 0.0, z_top - 0.25, wall_mat=p["corner_glass"], top_mat=p["booth_roof"])
    for fi in range(1, n_upper + 1):
        zb_c = z_1f + (fi - 1) * fh
        b.beam((0.05, 3.92, zb_c + 0.12), (3.92, 0.05, zb_c + 0.12), 0.18, 0.26, p["booth_dark"])
        if fi >= 2:
            for dz_r in (0.55, 0.88):
                b.cylinder((-0.05, 3.85, zb_c + dz_r), (0.02, 2.55, zb_c + dz_r), 0.025, p["trellis_white"], 6)
                b.cylinder((0.02, 2.55, zb_c + dz_r), (2.55, 0.02, zb_c + dz_r), 0.025, p["trellis_white"], 6)
                b.cylinder((2.55, 0.02, zb_c + dz_r), (3.85, -0.05, zb_c + dz_r), 0.025, p["trellis_white"], 6)

    z_tr = z_top + 0.72
    out_tr = 1.65
    b.beam((-out_tr, -out_tr, z_tr), (len_x + 0.6, -out_tr, z_tr), 0.20, 0.22, p["trellis_white"])
    b.beam((-out_tr, -out_tr, z_tr), (-out_tr, dep_y + 0.4, z_tr), 0.20, 0.22, p["trellis_white"])
    nx_r = 20
    for kr in range(nx_r + 1):
        xr = -out_tr + kr * ((len_x + 0.6 + out_tr) / nx_r)
        b.beam((xr, -out_tr, z_tr), (xr, 1.4, z_tr), 0.14, 0.18, p["trellis_white"])
        if 0.0 <= xr <= len_x:
            b.box((xr, 0.10, z_top + 0.36), (0.16, 0.16, 0.72), p["trellis_white"])
    ny_r = 9
    for kr_y in range(1, ny_r + 1):
        yr = -out_tr + kr_y * ((dep_y + 0.4 + out_tr) / ny_r)
        b.beam((-out_tr, yr, z_tr), (1.4, yr, z_tr), 0.14, 0.18, p["trellis_white"])
        if 0.0 <= yr <= dep_y:
            b.box((0.10, yr, z_top + 0.36), (0.16, 0.16, 0.72), p["trellis_white"])


def _scissor_gate(scope, p: dict, x0: float, x1: float, y: float, height: float = 1.42) -> None:
    span = abs(x1 - x0)
    n_seg = max(4, int(round(span / 0.38)))
    dx = (x1 - x0) / n_seg
    for i in range(n_seg):
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        for dy_g in (-0.11, 0.11):
            scope.cylinder((xa, y + dy_g, 0.06), (xa, y + dy_g, height), 0.016, p["inox"], 6)
            scope.beam((xa, y + dy_g, 0.12), (xb, y + dy_g, height - 0.08), 0.018, 0.022, p["inox"])
            scope.beam((xa, y + dy_g, height - 0.08), (xb, y + dy_g, 0.12), 0.018, 0.022, p["inox"])
    scope.box((x1 + (0.18 if x1 > x0 else -0.18), y, 0.5 * (height + 0.12)), (0.36, 0.44, height + 0.04), p["inox"])
    scope.box((x1 + (0.18 if x1 > x0 else -0.18), y - 0.23, height - 0.18), (0.28, 0.03, 0.12), p["boom_red"])


def _build_campus_gate_complex(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    bz = 0.14

    g.box((41.65, 9.45, bz + 0.96), (6.1, 0.52, 1.92), p["gate_granite"])
    g.box((41.65, 9.45, bz + 1.96), (6.26, 0.62, 0.08), p["booth_roof"])
    g.box((44.62, 9.45, bz + 1.04), (0.56, 0.64, 2.08), p["gate_granite"])
    g.text_3d("高立二千大厦", (41.6, 9.16, bz + 1.24), 0.32, p["inox"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.03)
    g.text_3d("GAOLI 2000 · 望海大厦", (41.6, 9.16, bz + 0.78), 0.19, p["inox"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.02)

    _scissor_gate(g.child((0.0, 0.0, bz)), p, 45.3, 52.8, 10.65, height=1.46)

    g.box((54.4, 10.85, bz + 1.22), (1.95, 2.55, 2.44), p["booth_dark"])
    g.box((54.4, 10.75, bz + 2.52), (2.75, 3.35, 0.18), p["booth_roof"])
    g.box((54.7, 11.25, bz + 2.86), (0.78, 0.34, 0.52), p["win_frame_w"])
    g.quad((53.55, 9.55, bz + 1.05), (55.25, 9.55, bz + 1.05), (55.25, 9.55, bz + 2.15), (53.55, 9.55, bz + 2.15), p["shop_glass"])
    g.quad((55.40, 9.70, bz + 1.05), (55.40, 11.75, bz + 1.05), (55.40, 11.75, bz + 2.15), (55.40, 9.70, bz + 2.15), p["shop_glass"])

    g.box((55.85, 9.65, bz + 0.26), (0.58, 0.48, 0.52), p["cardboard"])
    g.box((56.35, 9.95, bz + 0.20), (0.44, 0.42, 0.40), p["cardboard"])
    _scissor_gate(g.child((0.0, 0.0, bz)), p, 55.5, 58.6, 11.25, height=1.18)

    for bs_x in (58.8, 63.8):
        g.box((bs_x, 14.5, bz + 0.65), (0.28, 0.28, 1.30), p["booth_dark"])
        g.box((bs_x, 13.9, bz + 0.58), (0.22, 0.22, 1.15), p["gate_granite"])
    for seg_i in range(6):
        ax0 = 59.0 + seg_i * 0.68
        g.box((ax0 + 0.34, 14.5, bz + 0.98), (0.68, 0.06, 0.08), p["boom_red"] if seg_i % 2 == 0 else p["win_frame_w"])

    for kp_f in range(13):
        fp_s = 64.5 + kp_f * 5.6
        g.box((fp_s, 9.4, bz + 0.85), (0.48, 0.48, 1.70), p["cream_trim"])
        if kp_f < 12:
            g.box((fp_s + 2.8, 9.4, bz + 0.20), (5.15, 0.28, 0.40), p["tan_band"])
            g.box((fp_s + 2.8, 9.4, bz + 1.42), (5.15, 0.06, 0.06), p["iron_fence"])
            for rf in range(8):
                g.box((fp_s + 0.6 + rf * 0.62, 9.4, bz + 0.92), (0.04, 0.04, 1.00), p["iron_fence"])

    g.box((59.6, 4.65, 0.025), (0.38, 0.38, 0.05), p["cone_black"])
    g.cylinder((59.6, 4.65, 0.05), (59.6, 4.65, 0.72), 0.14, p["cone_black"], 10, r2=0.035)

    _secondary_gate_station(root, p, -13012.5, 14337.4, -65.5, "上地科技园")
    _secondary_gate_station(root, p, -13083.0, 14506.9, -65.5, "自主创新园")
    _secondary_gate_station(root, p, -13107.0, 14201.5, 24.5, "信息产业园")
    _secondary_gate_station(root, p, -13233.0, 14480.4, 24.5, "上地六街园")


def _build_south_4th_st_tech_complex(root, p: dict) -> None:
    """Build `上地科技综合楼` (`南侧红褐街墙`, `BD_008 H02-TC-F/R`) + right-angle hedge, engraved wall & boom gate!

    Strictly clipped inside `H02 core` (`X <= -13001.2, Y >= 14001.5`) and `100%` subtracted against
    `SHICHUANG_KEEP_OUT` so `shichuang_tower.py` is NEVER duplicated or intersected (`不重复造实创`).
    """
    ox, oy, _ = ORIGIN
    safe_clip = sbox(-13999.5, 14001.5, -13001.2, 14999.5)
    info_keep = LineString(INFO_EAST_PTS).buffer(13.45)

    # 1. 8-Story Reddish-Brown Tech Complex Footprint (`d in [16.5, 48.0], v in [-30.0, -15.6]`)
    raw_bldg = (
        Polygon([pt4(16.5, -29.5), pt4(47.5, -29.5), pt4(47.5, -15.6), pt4(16.5, -15.6)])
        .difference(SHICHUANG_KEEP_OUT)
        .difference(info_keep)
    )

    # 1F–2F Rusticated Light-Grey Granite Podium Base (`首二层浅灰花岗岩基座`, `Z = 0.14 .. 7.45 m`, `H02-TC-F/R`!)
    _emit_poly(root, raw_bldg, 0.14, 7.45, p["rustic_granite"], clip_box=safe_clip)
    for zr_c in (1.25, 3.85, 7.25):
        _emit_poly(root, raw_bldg.buffer(0.08), zr_c, zr_c + 0.22, p["cream_trim"], clip_box=safe_clip)
    for z_w1 in (1.55, 4.45):
        _emit_poly(root, raw_bldg.buffer(-0.18), z_w1, z_w1 + 1.85, p["office_glass"], clip_box=safe_clip)

    # 3F–8F Reddish-Brown Brick Upper Facade (`南侧红褐街墙`, `Z = 7.45 .. 26.65 m`, `6` upper floors!)
    fh_tc = 3.20
    for fi_t in range(6):
        zf0 = 7.45 + fi_t * fh_tc
        is_top_glass = fi_t >= 4
        _emit_poly(root, raw_bldg, zf0, zf0 + 1.15, p["tech_red_brick"], clip_box=safe_clip)
        _emit_poly(
            root,
            raw_bldg.buffer(-0.16 if is_top_glass else -0.20),
            zf0 + 1.15,
            zf0 + fh_tc - 0.18,
            p["cyl_glass"] if is_top_glass else p["office_glass"],
            clip_box=safe_clip,
        )
        _emit_poly(root, raw_bldg, zf0 + fh_tc - 0.18, zf0 + fh_tc, p["tech_red_brick"], clip_box=safe_clip)
    _emit_poly(root, raw_bldg.buffer(0.14), 26.65, 27.15, p["rustic_granite"], clip_box=safe_clip)

    # Vertical brick piers between punched windows along the north (`v = -15.6`) street-facing elevation (`H02-TC-F/R`!)
    s4_sc = root.child((P4_0[0] - ox, P4_0[1] - oy, 0.0), YAW4)
    for d_pier in (17.5, 20.8, 28.0, 31.4, 34.8, 38.2, 41.6, 44.8):
        px_w, _ = pt4(d_pier, -15.55)
        if px_w <= -13003.5:
            s4_sc.box((d_pier, -15.55, 4.10), (1.15, 0.36, 6.70), p["rustic_granite"])
            s4_sc.box((d_pier, -15.55, 17.05), (1.18, 0.36, 19.20), p["tech_red_brick"])

    # Iconic Projecting Semi-Cylindrical Vertical Glass Curtain-Wall Bay (`半圆柱弧形玻璃凸窗`, `d = 24.4, v = -15.3`, `Z = 7.45..26.8 m`!)
    cx_cyl, cy_cyl = pt4(24.4, -15.3)
    cyl_poly = Point(cx_cyl, cy_cyl).buffer(2.55, quad_segs=12).difference(SHICHUANG_KEEP_OUT)
    _emit_poly(root, cyl_poly, 7.15, 7.48, p["booth_dark"], clip_box=safe_clip)
    _emit_poly(root, cyl_poly, 7.48, 26.85, p["cyl_glass"], clip_box=safe_clip)
    for fi_c in range(7):
        zc_r = 7.45 + fi_c * fh_tc
        _emit_poly(root, cyl_poly.buffer(0.05), zc_r - 0.06, zc_r + 0.06, p["alu_silver"], clip_box=safe_clip)

    # Wide Cantilevered Main Entrance Canopy with Diagonal Tension Tie-Rods (`入口挑檐`, `d = 34.2, v = -13.7`, `H02-TC-F/R`!)
    s4_sc.box((34.2, -15.1, 2.05), (8.6, 1.4, 3.80), p["shop_glass"])
    s4_sc.box((34.2, -13.65, 4.08), (9.4, 3.85, 0.22), p["booth_dark"])
    s4_sc.box((34.2, -13.65, 4.22), (9.5, 3.92, 0.08), p["alu_silver"])
    for d_rod in (30.4, 32.9, 35.5, 38.0):
        s4_sc.beam((d_rod, -15.45, 5.75), (d_rod, -12.15, 4.22), 0.05, 0.05, p["inox"])
    s4_sc.box((34.2, -14.8, 3.92), (7.6, 2.0, 0.06), p["interior_light"])

    # 2. Continuous Trimmed Evergreen Hedge with Crisp 90-deg Right-Angle Inward Fold (`绿篱直角内折`, `BD_008 H02-TC-F/R`!)
    #    - West segment along sidewalk edge `v = -8.92` (`d = 15.2 -> 29.4`) + 90-deg inward fold `v = -8.92 -> -12.55` at `d = 29.4`
    #    - East segment: 90-deg inward fold `v = -12.55 -> -8.92` at `d = 38.0` + sidewalk edge `d = 38.0 -> 56.5`
    west_hedge = unary_union([
        LineString([pt4(15.2, -8.92), pt4(29.4, -8.92)]).buffer(0.42, cap_style=2),
        LineString([pt4(29.4, -8.92), pt4(29.4, -12.55)]).buffer(0.42, cap_style=2),
    ]).difference(info_keep)
    east_hedge = unary_union([
        LineString([pt4(38.0, -12.55), pt4(38.0, -8.92)]).buffer(0.42, cap_style=2),
        LineString([pt4(38.0, -8.92), pt4(57.2, -8.92)]).buffer(0.42, cap_style=2),
    ]).difference(SHICHUANG_KEEP_OUT)
    _emit_poly(root, west_hedge, 0.142, 0.92, p["hedge_green"], clip_box=safe_clip)
    _emit_poly(root, east_hedge, 0.142, 0.92, p["hedge_green"], clip_box=safe_clip)

    # 3. White Stone Engraved Monument Sign Wall (`白色「上地科技综合楼」刻字景墙`, `d = 40.5, v = -10.45`, `H02-TC-F/R` `围墙折点`!)
    mon = s4_sc.child((40.5, -10.45, 0.142), 0.18)
    mon.box((0.0, 0.0, 0.16), (2.90, 0.85, 0.32), p["rustic_granite"])
    mon.box((0.0, 0.0, 0.72), (2.65, 0.56, 0.84), p["monument_white"])
    mon.text_3d("上地科技综合楼", (0.0, 0.30, 0.76), 0.25, p["gate_granite"], local_yaw=math.pi, max_width=2.35, bold=True, depth=0.025)
    mon.text_3d("上地科技综合楼", (0.0, -0.30, 0.76), 0.25, p["gate_granite"], local_yaw=0.0, max_width=2.35, bold=True, depth=0.025)

    # 4. Twin Dark Boom-Gate Pedestals, License-Plate Camera Posts & Red-White Barrier Arm (`深色道闸门柱`, `H02-TC-F/R` `门柱`!)
    for d_gate in (30.6, 36.8):
        s4_sc.box((d_gate, -11.35, 0.72), (0.34, 0.38, 1.16), p["gate_granite"])
        s4_sc.box((d_gate, -10.55, 0.98), (0.18, 0.18, 1.68), p["booth_dark"])
        s4_sc.box((d_gate, -10.55, 1.84), (0.32, 0.36, 0.16), p["booth_dark"])
    for ks_b in range(6):
        db_c = 31.1 + (ks_b + 0.5) * 0.86
        s4_sc.box((db_c, -11.35, 1.04), (0.86, 0.06, 0.08), p["boom_red"] if ks_b % 2 == 0 else p["win_frame_w"])


def _build_inno_tower_and_4th_st_green_mesh_courtyard(root, p: dict) -> None:
    """Preserved clear `inno` deep curtain-wall tower + `BD_007 H02-CX` continuous green-mesh low wall (`ZERO` north gates!)."""
    ox, oy, _ = ORIGIN
    ix, iy = INNO_CENTER
    inno = root.child((ix - ox, iy - oy, 0.14), math.radians(INNO_YAW_DEG))

    inno.box((0.0, 0.0, 15.8), (28.0, 10.0, 31.6), p["white_wall"])
    inno.box((11.9, 0.0, 16.4), (4.2, 10.2, 32.8), p["white_wall"])
    inno.box((0.0, 0.0, 31.78), (28.4, 10.3, 0.36), p["cream_trim"])

    for y_face in (-5.06, 5.06):
        inno.box((-1.6, y_face, 15.0), (19.6, 0.14, 20.8), p["office_glass"])
        y_mull = -5.16 if y_face < 0 else 5.16
        for km_i in range(-3, 4):
            inno.box((-1.6 + km_i * 2.8, y_mull, 15.0), (0.24, 0.10, 20.8), p["white_wall"])
        for kz_i in range(5):
            inno.box((-1.6, y_mull, 6.8 + kz_i * 4.1), (19.6, 0.10, 0.24), p["white_wall"])
        for zr_u in (27.2, 29.5):
            for kw_u in range(-3, 3):
                inno.box((-0.2 + kw_u * 2.8, y_face, zr_u), (1.95, 0.12, 1.25), p["office_glass"])

    for kz_w in range(7):
        zw = 5.4 + kz_w * 3.6
        for dy_w in (-2.4, 2.4):
            inno.box((-14.06, dy_w, zw), (0.14, 2.8, 1.9), p["office_glass"])
            inno.box((-14.12, dy_w, zw - 1.02), (0.08, 3.0, 0.16), p["cream_trim"])

    inno.box((-1.6, -5.85, 0.06), (7.6, 1.9, 0.12), p["cream_trim"])
    inno.box((-1.6, -5.35, 1.85), (6.4, 0.75, 3.55), p["booth_dark"])
    inno.box((-1.6, -6.10, 3.58), (7.4, 2.15, 0.20), p["booth_dark"])
    inno.box((-1.6, -6.10, 3.70), (7.2, 1.95, 0.06), p["inox"])
    for dx_g in (-3.2, -1.6, 0.0):
        inno.quad((dx_g - 0.65, -5.74, 0.16), (dx_g + 0.65, -5.74, 0.16),
                  (dx_g + 0.65, -5.74, 3.25), (dx_g - 0.65, -5.74, 3.25), p["shop_glass"])

    for dx_d in (-5.5, 0.8):
        inno.cylinder((dx_d, -1.2, 31.6), (dx_d, -2.0, 33.5), 1.32, p["white_wall"], 12, r2=0.25)

    # NORTH side of 4th St: 100% unbroken green-mesh low wall (`H02-CX`, ZERO mirror gates!)
    _green_mesh_low_wall_world(
        root,
        p,
        [(-13068.6, 14106.5), (-13049.5, 14063.1), (-13000.25, 14084.10)],
    )

    w915_poly = Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14),
        (-12957.17, 14122.36), (-12967.71, 14145.85), (-12996.79, 14133.77), (-13011.91, 14168.65),
    ])
    _emit_poly(root, w915_poly, 0.14, 1.10, p["alu_silver"])
    _emit_poly(root, w915_poly.buffer(-0.18), 1.10, 3.00, p["office_glass"])
    _emit_poly(root, w915_poly, 3.00, 4.15, p["dark_band"])
    for fi_g in range(3):
        zfg = 4.15 + fi_g * 3.60
        _emit_poly(root, w915_poly, zfg, zfg + 1.15, p["alu_silver"])
        _emit_poly(root, w915_poly.buffer(-0.18), zfg + 1.15, zfg + 3.05, p["office_glass"])
        _emit_poly(root, w915_poly, zfg + 3.05, zfg + 3.60, p["alu_silver"])
    _emit_poly(root, w915_poly.buffer(-0.22), 14.95, 17.35, p["corner_glass"])
    _emit_poly(root, w915_poly, 17.35, 17.65, p["alu_silver"])
    sw_corner_atr = Point(-13017.17, 14096.14).buffer(3.2).intersection(w915_poly.buffer(0.06))
    _emit_poly(root, sw_corner_atr, 0.14, 17.45, p["corner_glass"])
    s4_yaw = math.atan2(14122.36 - 14096.14, -12957.17 - (-13017.17))
    w_sc = root.child((-13017.17 - ox, 14096.14 - oy, 0.14), s4_yaw)
    for km_p in range(1, 5):
        if -13017.17 + km_p * 4.2 * math.cos(s4_yaw) <= -13001.2:
            w_sc.box((km_p * 4.2, 0.10, 7.6), (1.35, 0.24, 14.8), p["alu_silver"])
    w_sc.box((7.5, -0.95, 3.85), (5.2, 1.85, 0.14), p["alu_silver"])

    # SOUTH side of 4th St: `BD_008 H02-TC` Reddish-Brown Tech Complex, Right-Angle Hedge, Monument Wall & Boom Gate!
    _build_south_4th_st_tech_complex(root, p)

    _fence_run_world(root, p, -13000.5, 14259.5, -13037.5, 14341.0, gate_t=(21.0, 29.0), gate_title="创业研发园")
    _lobby_entrance_canopy(root, p, -13004.8, 14201.8, -65.5, width=5.8)
    _lobby_entrance_canopy(root, p, -13026.5, 14249.8, -65.5, width=5.8)
    _lobby_entrance_canopy(root, p, -13015.0, 14409.5, -156.9, width=6.4)
    _lobby_entrance_canopy(root, p, -13001.5, 14364.5, 114.5, width=6.0)


def _build_6th_st_corner_fences_and_buildings(root, p: dict, keepout) -> None:
    """`BD_010 H02-LJ-F/R`: Shangdi 6th St x Information Rd deep-setback buildings (`弘源首著大厦`, `研华科技大厦`) & corner walls."""
    # 1. NW Corner White-Framed Curtain-Glass `弘源首著大厦` (`w910718286`, `8F`, open bollard forecourt!)
    hy_poly = Polygon([
        (-13451.0, 14579.0), (-13440.7, 14557.2), (-13376.2, 14586.3), (-13352.0, 14597.5),
        (-13364.0, 14624.0), (-13438.0, 14590.5),
    ]).difference(keepout)
    _emit_poly(root, hy_poly, 0.14, 4.2, p["white_wall"])
    for fi_h in range(7):
        zfh = 4.2 + fi_h * 3.5
        _emit_poly(root, hy_poly, zfh, zfh + 0.75, p["white_wall"])
        _emit_poly(root, hy_poly.buffer(-0.18), zfh + 0.75, zfh + 3.25, p["cyl_glass"])
        _emit_poly(root, hy_poly, zfh + 3.25, zfh + 3.50, p["white_wall"])

    # 2. NE Corner `上地研华科技大厦` (`w910718288`, `8F` white/green-tinted glass block behind deep red-brick & iron-fence setback!)
    yh_poly = Polygon([
        (-13302.0, 14668.0), (-13290.3, 14665.2), (-13278.0, 14626.5),
        (-13245.0, 14641.0), (-13262.0, 14682.0),
    ]).difference(keepout)
    _emit_poly(root, yh_poly, 0.14, 4.0, p["white_wall"])
    for fi_y in range(7):
        zfy = 4.0 + fi_y * 3.4
        _emit_poly(root, yh_poly, zfy, zfy + 0.95, p["white_wall"])
        _emit_poly(root, yh_poly.buffer(-0.20), zfy + 0.95, zfy + 3.15, p["corner_glass"])
        _emit_poly(root, yh_poly, zfy + 3.15, zfy + 3.40, p["white_wall"])

    # 3. NE & SE Corner Black Wrought-Iron & Evergreen Hedge Campus Perimeter Boundaries (`街角围墙`, `BD_010 H02-LJ-F/R`!)
    _fence_run_world(root, p, -13308.5, 14636.0, -13292.0, 14603.5)
    _fence_run_world(root, p, -13292.0, 14603.5, -13254.0, 14620.5)
    se6_hedge = LineString([(-13276.0, 14568.5), (-13284.5, 14581.5), (-13252.0, 14596.0)]).buffer(0.45, cap_style=2).difference(keepout)
    _emit_poly(root, se6_hedge, 0.145, 0.95, p["hedge_green"])


def _build_south_and_surrounding_campus_blocks(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)

    g.box((94.0, -25.5, 9.8), (74.0, 17.5, 19.3), p["red_brick"])
    for fi in range(5):
        zf = 1.2 + fi * 3.7
        g.box((94.0, -16.65, zf + 2.95), (74.4, 0.28, 0.32), p["cream_trim"])
        for kw in range(14):
            wx_s = 59.5 + kw * 5.2
            g.box((wx_s, -16.68, zf + 1.45), (1.92, 0.16, 2.08), p["cream_trim"])
            g.quad((wx_s + 0.80, -16.58, zf + 0.54), (wx_s - 0.80, -16.58, zf + 0.54),
                   (wx_s - 0.80, -16.58, zf + 2.36), (wx_s + 0.80, -16.58, zf + 2.36), p["office_glass"])
            g.box((wx_s, -16.56, zf + 1.45), (0.06, 0.04, 1.82), p["win_frame_w"])
            g.box((wx_s, -16.56, zf + 1.55), (1.60, 0.04, 0.06), p["win_frame_w"])
    g.box((85.5, -16.25, 1.85), (5.8, 0.95, 3.45), p["booth_dark"])
    g.box((85.5, -15.45, 3.48), (6.6, 1.85, 0.18), p["cream_trim"])
    for dx_sr in (-1.4, 0.0, 1.4):
        g.quad((85.5 + dx_sr + 0.55, -15.75, 0.20), (85.5 + dx_sr - 0.55, -15.75, 0.20),
               (85.5 + dx_sr - 0.55, -15.75, 3.15), (85.5 + dx_sr + 0.55, -15.75, 3.15), p["shop_glass"])
    g.box((94.0, -25.5, 19.75), (75.0, 18.2, 0.65), p["cream_trim"])

    for ks_f in range(18):
        fs_s = 32.0 + ks_f * 5.6
        if 82.0 <= fs_s <= 89.0:
            continue
        g.box((fs_s, -9.4, 1.05), (0.50, 0.50, 1.85), p["cream_trim"])
        if ks_f < 17 and not (79.0 <= fs_s <= 89.0):
            g.box((fs_s + 2.8, -9.4, 0.32), (5.10, 0.30, 0.38), p["cream_trim"])
            g.box((fs_s + 2.8, -9.4, 1.68), (5.10, 0.06, 0.06), p["win_frame_w"])
            for rf in range(8):
                g.box((fs_s + 0.6 + rf * 0.62, -9.4, 1.08), (0.04, 0.04, 1.18), p["win_frame_w"])

    g5e = root.child((P5_1[0] - ox, P5_1[1] - oy, 0.0), YAW5E)
    for v_fe in (-9.3, 9.3):
        for kf_e in range(6):
            sf_e = 12.0 + kf_e * 5.4
            if kf_e == 3:
                continue
            if P5_1[0] + sf_e * math.cos(YAW5E) - abs(v_fe) * math.sin(YAW5E) <= -13002.0:
                g5e.box((sf_e, v_fe, 0.95), (0.44, 0.44, 1.65), p["cream_trim"])
                if kf_e < 5 and kf_e != 2:
                    g5e.box((sf_e + 2.7, v_fe, 0.30), (4.95, 0.28, 0.34), p["tan_band"])
                    g5e.box((sf_e + 2.7, v_fe, 1.48), (4.95, 0.05, 0.05), p["iron_fence"])
                    for rf_e in range(7):
                        g5e.box((sf_e + 0.6 + rf_e * 0.70, v_fe, 0.90), (0.035, 0.035, 1.05), p["iron_fence"])

    g.box((43.0, 32.5, 11.2), (16.5, 18.5, 22.0), p["white_wall"])
    g.cylinder((34.75, 32.5, 21.8), (51.25, 32.5, 21.8), 2.8, p["teal_roof"], 14)
    for fi in range(6):
        zf_a = 1.8 + fi * 3.3
        g.box((43.0, 23.18, zf_a + 1.82), (16.7, 0.18, 0.28), p["campus_grey"])
        for xa_w in (36.6, 39.8, 43.0, 46.2, 49.4):
            g.box((xa_w, 23.21, zf_a + 0.85), (2.25, 0.10, 1.65), p["win_frame_w"])
            g.quad((xa_w - 1.02, 23.14, zf_a + 0.12), (xa_w + 1.02, 23.14, zf_a + 0.12),
                   (xa_w + 1.02, 23.14, zf_a + 1.58), (xa_w - 1.02, 23.14, zf_a + 1.58), p["office_glass"])
        for ya_w in (25.5, 29.0, 32.5, 36.0, 39.5):
            g.quad((51.30, ya_w - 0.55, zf_a), (51.30, ya_w + 0.55, zf_a),
                   (51.30, ya_w + 0.55, zf_a + 1.55), (51.30, ya_w - 0.55, zf_a + 1.55), p["office_glass"])

    rot_x, rot_y = -13173.8 - ox, 14361.2 - oy
    root.cylinder((rot_x, rot_y, 0.14), (rot_x, rot_y, 9.2), 5.4, p["corner_glass"], 18)
    for zr_b in (0.35, 4.65, 9.05):
        root.cylinder((rot_x, rot_y, zr_b), (rot_x, rot_y, zr_b + 0.36), 5.58, p["cream_trim"], 18)

    _build_inno_tower_and_4th_st_green_mesh_courtyard(root, p)

    keepout = _road_sidewalk_keepout()
    _build_6th_st_corner_fences_and_buildings(root, p, keepout)

    osm_blocks = [
        ([(-13005.21, 14372.73), (-12995.75, 14351.62), (-12966.96, 14289.50), (-12904.85, 14318.05), (-12922.53, 14410.58)], 28.8, 8, "campus_terra"),
        ([(-13038.0, 14416.0), (-13029.0, 14397.5), (-12980.0, 14419.5), (-12989.0, 14438.5)], 22.4, 6, "campus_beige"),
        ([(-13128.9, 14640.1), (-13059.7, 14485.6), (-13032.9, 14482.7), (-12980.5, 14498.4), (-13048.0, 14656.0)], 29.0, 8, "campus_grey"),
        ([(-13195.04, 14411.73), (-13175.79, 14364.55), (-13164.90, 14359.89), (-13144.20, 14374.32), (-13170.09, 14428.23)], 21.5, 6, "campus_grey"),
        ([(-13155.68, 14439.82), (-13148.20, 14424.27), (-13098.79, 14447.84), (-13106.26, 14463.37)], 19.0, 5, "campus_beige"),
        ([(-13113.37, 14231.12), (-13095.05, 14190.99), (-13054.73, 14208.09), (-13072.15, 14248.00)], 22.0, 6, "campus_beige"),
        ([(-13037.3, 14201.9), (-13029.8, 14184.2), (-12997.3, 14198.7), (-13005.7, 14216.1)], 21.5, 6, "campus_terra"),
        ([(-13059.0, 14250.3), (-13051.4, 14232.5), (-13018.9, 14247.1), (-13027.4, 14264.4)], 21.5, 6, "campus_beige"),
        ([(-13233.37, 14070.34), (-13212.50, 14022.80), (-13145.15, 14052.10), (-13131.00, 14097.39), (-13165.0, 14112.0)], 23.0, 6, "campus_grey"),
        ([(-13256.82, 14127.70), (-13242.84, 14097.05), (-13180.85, 14125.07), (-13158.16, 14137.80), (-13185.04, 14196.71)], 22.5, 6, "campus_beige"),
        ([(-13239.80, 14249.92), (-13215.19, 14198.38), (-13189.81, 14210.76), (-13207.58, 14254.97)], 21.0, 6, "campus_grey"),
        ([(-13311.23, 14345.90), (-13292.83, 14303.33), (-13256.16, 14320.25), (-13246.51, 14347.54), (-13262.84, 14383.67), (-13303.08, 14367.44)], 22.0, 6, "campus_beige"),
        ([(-13191.6, 14474.7), (-13184.7, 14457.4), (-13142.1, 14476.0), (-13150.5, 14492.5)], 21.5, 6, "campus_terra"),
        ([(-13226.2, 14493.7), (-13215.3, 14485.0), (-13147.8, 14514.0), (-13156.5, 14531.0)], 28.0, 8, "campus_grey"),
        ([(-13296.0, 14636.0), (-13278.0, 14602.0), (-13188.0, 14642.0), (-13204.0, 14678.0)], 25.0, 7, "campus_beige"),
        ([(-13364.0, 14786.0), (-13344.0, 14742.0), (-13242.0, 14786.0), (-13262.0, 14830.0)], 28.0, 8, "campus_grey"),
        ([(-13448.0, 14956.0), (-13426.0, 14908.0), (-13328.0, 14950.0), (-13348.0, 14996.0)], 26.0, 7, "campus_terra"),
        ([(-13331.4, 14463.2), (-13296.7, 14389.8), (-13271.6, 14401.3), (-13307.5, 14475.1)], 22.0, 6, "campus_grey"),
        ([(-13394.4, 14430.3), (-13381.6, 14404.9), (-13317.1, 14433.0), (-13329.2, 14459.3)], 19.0, 5, "campus_beige"),
        ([(-13361.7, 14538.6), (-13341.6, 14492.5), (-13328.5, 14497.5), (-13348.4, 14544.9)], 22.0, 6, "campus_terra"),
        ([(-13444.3, 14713.3), (-13416.4, 14654.2), (-13382.0, 14670.0), (-13410.0, 14728.0)], 28.5, 8, "campus_grey"),
        ([(-13544.7, 14772.9), (-13524.1, 14724.3), (-13434.3, 14755.8), (-13452.0, 14802.0)], 21.0, 6, "campus_beige"),
        ([(-13548.0, 14986.0), (-13524.0, 14932.0), (-13478.0, 14952.0), (-13502.0, 14998.0)], 28.5, 8, "campus_grey"),
        ([(-13098.0, 14000.05), (-13084.5, 14000.05), (-13091.18, 14002.56)], 8.15, 2, "tan_band"),
    ]
    for pts, z_h, n_fl, col_k in osm_blocks:
        poly = Polygon(pts)
        if z_h > 10.0:
            poly = poly.difference(keepout)
        if poly.is_empty:
            continue
        base_m = p["tan_band"]
        _emit_poly(root, poly, 0.14, 1.05, base_m)
        if z_h > 10.0:
            _emit_poly(root, poly.buffer(-0.18), 1.05, 2.95, p["office_glass"])
            _emit_poly(root, poly, 2.95, 3.60, base_m)
        else:
            _emit_poly(root, poly, 1.05, 3.60, base_m)
        fh_b = (z_h - 3.6) / max(1, n_fl - 1)
        for fi in range(max(1, n_fl - 1)):
            zf = 3.6 + fi * fh_b
            _emit_poly(root, poly, zf, zf + 1.1, p[col_k])
            _emit_poly(root, poly.buffer(-0.18), zf + 1.1, zf + fh_b - 0.2, p["office_glass"])
            _emit_poly(root, poly, zf + fh_b - 0.2, zf + fh_b, p["cream_trim"])
        _emit_poly(root, poly.buffer(0.12), z_h, z_h + 0.65, p["cream_trim"], clip_box=sbox(-13999.6, 14000.1, -13000.15, 14999.7))


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _build_gaoli_2000_building(root, p)
    _build_campus_gate_complex(root, p)
    _build_south_and_surrounding_campus_blocks(root, p)
