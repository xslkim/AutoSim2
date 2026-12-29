"""BJ13 H01 `shangdi-info`: Full-Boundary Landmark Plinths, Storefront Setbacks, Entrance Canopies & Zero Shichuang Duplication.

BJ13 Upgrades (`BD_010 H01-SJ-F/R` + `BJ12/acceptance.md`, `docs/parallel/BJ13-work.md` #3):
  1. Extends inside-tile (`[-14000, 13000, -13000, 14000]`) landmark podium plinths (`地标底座`), recessed storefront
     colonnades (`商铺退界`), and cantilevered aluminum-and-glass entrance canopies (`入口遮雨棚`) cleanly right up to
     both the `Y = 14000.0` north boundary and `X = -13000.0` east boundary (`补到界`):
     - Closes the south-wing (`Y = 13875..13911`) & north-seam (`Y = 13992..14000.0`) ground-floor arcade break on
       `金融科贸大厦` (`JINRONG_KEMAO_OSM`, fixing `BJ12/acceptance.md` `街墙有分跨`) with continuous granite plinth steps,
       recessed 1F commercial/lobby glazing, terracotta piers, and tension-rod entrance canopies right up to `Y = 14000.0`;
     - Adds stepped stone plinth bases, recessed 1F storefront/lobby glazing, and cantilevered entrance canopies on
       `south_west_streetwall_annex`, the NW 3rd St Monumental Portal Landmark (`北侧米黄门式街角大楼`), and the south-east
       boundary wing (`sd3_south_horizon_east_wing`) right up to `X = -13000.0`;
     - Completes the inside-tile Shichuang west forecourt granite plinth & planter terrace right up to `X = -13000.0`
       and `Y = 14000.0` without duplicating a single polygon of Shichuang Tower (`不复制实创塔楼`).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import MultiPolygon, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, W_COS, build_road_geometry, x_west_center

CORE_CLIP = sbox(-13999.9, 13000.02, -13000.01, 13999.99)

# Extended north vertex to `Y = 14000.0` so `金融科贸大厦` podium plinth meets H02 `Y = 14000.05` seamlessly!
JINRONG_KEMAO_OSM = [
    (-13098.00, 14000.00),
    (-13103.76, 13996.62),
    (-13077.83, 13945.94),
    (-13084.54, 13943.40),
    (-13056.72, 13874.99),
    (-13044.34, 13880.93),
    (-13039.70, 13893.69),
    (-13059.80, 13945.70),
    (-13083.44, 13997.72),
    (-13084.50, 14000.00),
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
    # Continuous streetwall transition wing linking `金融科贸大厦` south corner to the 3rd St NW portal building!
    (
        "south_west_streetwall_annex",
        [(-13096.0, 13863.0), (-13048.5, 13856.5), (-13041.0, 13874.0), (-13088.0, 13881.0)],
        20.5,
        5,
        "office_beige",
    ),
    (
        "sd3_sw_school_setback_block",
        [(-13096.0, 13756.0), (-13088.5, 13732.0), (-13024.0, 13752.0), (-13031.5, 13776.0)],
        21.5,
        5,
        "office_beige",
    ),
    # Extended cleanly right up to `X = -13000.0` (`补到界`)!
    (
        "sd3_south_horizon_east_wing",
        [(-13056.0, 13726.0), (-13048.5, 13702.0), (-13000.0, 13716.8), (-13000.0, 13742.8)],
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
        "plinth_granite": ir.mat(f"{prefix}PlinthGranite", "#686661", kind="stone", rough=0.72),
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


def _orient_ccw(geom):
    if geom.is_empty:
        return geom
    if isinstance(geom, Polygon):
        return orient(geom, sign=1.0)
    if isinstance(geom, MultiPolygon):
        return MultiPolygon([orient(g, sign=1.0) for g in geom.geoms if not g.is_empty])
    return geom


def _emit_poly(root, poly, z0: float, z1: float, wall_mat: int, top_mat: int | None = None, road_avoid=None, clip_box=CORE_CLIP) -> None:
    ox, oy, _ = ORIGIN
    clipped = poly.intersection(clip_box)
    if road_avoid is not None:
        clipped = clipped.difference(road_avoid)
    clipped = _orient_ccw(clipped)
    if clipped.is_empty:
        return
    loc = translate(clipped, xoff=-ox, yoff=-oy)
    root.extrude_shapely(loc, z0, z1, wall_mat=wall_mat, top_mat=top_mat if top_mat is not None else wall_mat)


def _entrance_canopy_world(root, p: dict, wx: float, wy: float, yaw_deg: float, width: float = 7.4, depth: float = 2.3) -> None:
    """Cantilevered dark-aluminum & glass entrance canopy with stainless tension tie-rods & granite plinth (`入口遮雨棚`)."""
    ox, oy, _ = ORIGIN
    if not (-13994.0 <= wx <= -13002.6 and 13003.0 <= wy <= 13997.4):
        return
    sc = root.child((wx - ox, wy - oy, 0.145), math.radians(yaw_deg))
    # Stepped granite entrance plinth (`地标底座`)
    sc.box((0.0, -0.5 * depth + 0.15, 0.08), (width + 1.2, depth + 0.5, 0.16), p["plinth_granite"])
    sc.box((0.0, -0.5 * depth + 0.25, 0.18), (width + 0.5, depth + 0.1, 0.08), p["tower_trim"])
    # Recessed 1F glazed vestibule portal (`商铺退界 / 门厅退台`)
    sc.box((0.0, 0.28, 1.88), (width - 0.4, 0.68, 3.45), p["mullion"])
    for dx_g in (-0.26 * width, 0.0, 0.26 * width):
        w_pane = 0.20 * width
        sc.quad((dx_g - 0.5 * w_pane, -0.08, 0.22), (dx_g + 0.5 * w_pane, -0.08, 0.22),
                (dx_g + 0.5 * w_pane, -0.08, 3.35), (dx_g - 0.5 * w_pane, -0.08, 3.35), p["shop_glass"])
    # Cantilevered marquee slab + warm soffit light + diagonal stainless tension rods (`入口遮雨棚`)
    sc.box((0.0, -0.5 * depth, 3.68), (width + 0.8, depth, 0.20), p["canopy_alu"])
    sc.box((0.0, -0.5 * depth, 3.80), (width + 0.9, depth + 0.08, 0.06), p["inox_silver"])
    sc.box((0.0, -0.5 * depth + 0.10, 3.56), (width - 0.4, depth - 0.4, 0.05), p["interior_light"])
    for k_rod in (-0.36 * width, -0.12 * width, 0.12 * width, 0.36 * width):
        sc.beam((k_rod, 0.10, 5.05), (k_rod, -depth + 0.25, 3.82), 0.045, 0.045, p["inox_silver"])


def _build_nw_3rd_st_monumental_portal_building(root, p: dict) -> None:
    """Attested NW corner monumental cream-stone portal-arch office building (`北侧米黄门式街角大楼`, `BD_010 H01-SJ-R`!)."""
    ox, oy, _ = ORIGIN
    cx, cy = -13045.5, 13840.2
    yaw = math.radians(-20.0)
    b = root.child((cx - ox, cy - oy, 0.14), yaw)

    W, D, H = 32.0, 17.5, 29.2
    # Sculpted full-perimeter granite landmark plinth base (`地标底座`)
    b.box((0.0, 0.0, 0.32), (W + 1.4, D + 1.4, 0.64), p["plinth_granite"])
    b.box((0.0, 0.0, 0.70), (W + 0.8, D + 0.8, 0.14), p["tower_trim"])

    b.box((0.0, 2.2, 0.5 * H), (W, D - 4.4, H), p["portal_cream"])
    for sx_leg in (-0.5 * W + 2.8, 0.5 * W - 2.8):
        b.box((sx_leg, -0.5 * D + 2.4, 0.5 * H), (5.6, 4.8, H), p["portal_cream"])
        for kz_w in range(6):
            zw = 3.2 + kz_w * 3.5
            b.box((sx_leg, -0.5 * D - 0.04, zw), (1.5, 0.10, 2.0), p["win_glass"])
            b.box((sx_leg, 0.5 * D + 0.04, zw), (1.5, 0.10, 2.0), p["win_glass"])

    b.box((0.0, -0.5 * D + 2.4, 26.1), (W, 4.8, 6.2), p["portal_cream"])
    b.box((0.0, -0.5 * D + 2.4, 29.4), (W + 0.6, 5.2, 0.40), p["tower_trim"])
    for kx_f in (-7.2, -2.4, 2.4, 7.2):
        b.box((kx_f, -0.5 * D - 0.05, 25.8), (3.4, 0.24, 1.85), p["deep_curtain"])
        b.box((kx_f, -0.5 * D - 0.12, 25.8), (3.4, 0.08, 0.14), p["portal_cream"])
        b.box((kx_f, -0.5 * D - 0.12, 25.8), (0.14, 0.08, 1.85), p["portal_cream"])

    b.box((0.0, 0.0, 11.5), (20.8, D - 2.2, 23.0), p["deep_curtain"])
    for y_mull in (-0.5 * D + 1.05, 0.5 * D - 1.05):
        for kx_m in range(-4, 5):
            b.box((kx_m * 2.25, y_mull, 11.5), (0.14, 0.18, 22.8), p["mullion"])
        for kz_m in range(1, 7):
            b.box((0.0, y_mull, kz_m * 3.35), (20.6, 0.18, 0.18), p["mullion"])

    for sx_tc in (-2.2, 2.2):
        b.box((sx_tc, -0.5 * D + 1.35, 10.2), (1.05, 1.05, 20.4), p["portal_red"])
    b.box((0.0, -0.5 * D + 1.35, 20.6), (11.6, 1.15, 1.10), p["portal_red"])

    # South 3rd St main portal entrance canopy + East Information Rd side-arcade setback & entrance canopy (`商铺退界 + 入口遮雨棚`)!
    b.box((0.0, -0.5 * D - 0.75, 3.82), (11.4, 2.8, 0.24), p["canopy_alu"])
    b.box((0.0, -0.5 * D - 0.75, 3.68), (10.6, 2.4, 0.05), p["interior_light"])
    for kr_s in (-4.2, -1.4, 1.4, 4.2):
        b.beam((kr_s, -0.5 * D + 0.55, 5.25), (kr_s, -0.5 * D - 1.95, 3.94), 0.05, 0.05, p["inox_silver"])
    b.box((0.0, -0.5 * D - 0.55, 0.12), (12.2, 2.8, 0.24), p["tower_trim"])

    # East elevation (`+X` facing `info-west-southbound` & divergence throat): 1F recessed storefront arcade + canopy + upper windows!
    b.box((0.5 * W - 0.55, 0.0, 2.15), (1.2, D - 2.4, 3.50), p["deep_curtain"])
    b.box((0.5 * W + 1.05, 0.0, 3.78), (2.2, 9.6, 0.20), p["canopy_alu"])
    b.box((0.5 * W + 1.05, 0.0, 3.66), (1.9, 8.8, 0.04), p["interior_light"])
    for ky_r in (-3.6, 0.0, 3.6):
        b.beam((0.5 * W - 0.02, ky_r, 5.05), (0.5 * W + 2.00, ky_r, 3.88), 0.045, 0.045, p["inox_silver"])
    for ky_e in (-4.8, 0.0, 4.8):
        for kz_e in range(1, 7):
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
            if not (-13998.0 <= px <= -13000.35 and 13002.0 <= py <= 13999.2):
                continue
            if road_avoid is not None and road_avoid.contains(Point(px, py)):
                continue
            sc = root.child((px - ox, py - oy, 0.145), yaw)
            sc.box((0.0, 0.0, 1.08), (0.48, 0.48, 2.16), p["podium_stone"])
            sc.box((0.0, 0.0, 2.20), (0.58, 0.58, 0.10), p["tower_trim"])
            if bi < nb:
                nx_p, ny_p = x0 + (bi + 1) / nb * (x1 - x0), y0 + (bi + 1) / nb * (y1 - y0)
                if not (-13998.0 <= nx_p <= -13000.35 and 13002.0 <= ny_p <= 13999.2):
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
    """`金融科贸大厦`: Continuous ground-floor granite plinth, recessed storefront arcade & canopies right up to `Y = 14000.0`!"""
    ox, oy, _ = ORIGIN
    poly = Polygon(JINRONG_KEMAO_OSM)

    # Full-footprint stepped granite landmark plinth (`地标底座`, `Z = 0.14..0.52 m`) + recessed 1F storefront core (`商铺退界`)
    _emit_poly(root, poly.buffer(0.32), 0.14, 0.36, p["plinth_granite"])
    _emit_poly(root, poly, 0.36, 0.56, p["podium_stone"])
    _emit_poly(root, poly.buffer(-3.55), 0.56, 4.30, p["interior_wall"])
    # Close the south (`Y = 13875..13911`) & west/north perimeter 1F walls with recessed glazing + terracotta corner piers (`消除街墙分跨`!)
    south_wing_clip = sbox(-13090.0, 13873.0, -13038.0, 13912.5)
    north_seam_clip = sbox(-13105.0, 13991.5, -13080.0, 14000.0)
    for wing_c in (south_wing_clip, north_seam_clip):
        w_sub = poly.intersection(wing_c)
        _emit_poly(root, w_sub.buffer(-0.95), 0.56, 3.88, p["shop_glass"])
        _emit_poly(root, w_sub, 3.88, 4.30, p["fascia_dark"])
    # Corner terracotta piers on south & north ends of `金融科贸大厦`
    for px_c, py_c in ((-13044.5, 13881.3), (-13040.2, 13893.5), (-13043.2, 13902.5), (-13083.5, 13997.5)):
        root.box((px_c - ox, py_c - oy, 2.22), (1.05, 1.05, 3.96), p["podium_terra"])

    _emit_poly(root, poly, 4.30, 8.15, p["podium_terra"])
    _emit_poly(root, poly.buffer(0.16), 8.15, 8.44, p["tower_trim"])

    # South-east lobby entrance canopy on `金融科贸大厦` south wing (`(-13042.2, 13887.4)`, visible in `Main` & `Offset`!)
    _entrance_canopy_world(root, p, -13042.0, 13887.3, 111.0, width=7.6, depth=2.3)

    # Extended main east storefront arcade (`(-13046.5, 13911.2) -> (-13083.4, 13997.6)`, reaching cleanly to `Y ~ 13998`!)
    ex0, ey0 = -13046.5, 13911.2
    ex1, ey1 = -13083.4, 13997.6
    seg_dx, seg_dy = ex1 - ex0, ey1 - ey0
    seg_len = math.hypot(seg_dx, seg_dy)
    facade_yaw = math.atan2(seg_dy, seg_dx)
    arcade = root.child(((0.5 * (ex0 + ex1)) - ox, (0.5 * (ey0 + ey1)) - oy, 0.0), facade_yaw)

    arcade.box((0.0, -0.18, 3.98), (seg_len - 0.6, 0.44, 0.88), p["fascia_dark"])
    # Continuous projecting dark-aluminum & stainless entrance canopy (`入口遮雨棚`) with tension tie-rods!
    arcade.box((0.0, -0.88, 4.46), (seg_len - 0.2, 1.85, 0.16), p["canopy_alu"])
    arcade.box((0.0, -0.88, 4.36), (seg_len - 0.8, 1.62, 0.04), p["interior_light"])
    for kr_a in range(-6, 7):
        arcade.beam((kr_a * 6.8, -0.05, 5.55), (kr_a * 6.8, -1.65, 4.54), 0.045, 0.045, p["inox_silver"])

    half_s = 0.5 * (seg_len - 2.4)
    arcade.quad((-half_s, 0.08, 0.56), (half_s, 0.08, 0.56), (half_s, 0.08, 3.58), (-half_s, 0.08, 3.58), p["shop_glass"])
    arcade.box((0.0, 3.45, 2.20), (seg_len - 2.6, 0.24, 3.90), p["interior_wall"])
    arcade.box((0.0, 1.75, 4.18), (seg_len - 2.6, 3.20, 0.12), p["interior_light"])

    n_bays = 7
    bay_pitch = (seg_len - 3.6) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_idx = 1
    for bi in range(n_bays + 1):
        px_l = -0.5 * (seg_len - 3.6) + bi * bay_pitch
        arcade.box((px_l, -0.04, 2.22), (0.84, 0.64, 3.65), p["podium_terra"])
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
        (-19.0, "烟酒茶行", p["boc_red"], 0.48),
        (-6.5, "中国银行", p["sign_white"], 0.52),
        (2.8, "BANK OF CHINA", p["sign_white"], 0.36),
        (14.5, "中国银行 · 24h自助", p["sign_white"], 0.44),
        (27.5, "科贸商务中心", p["sign_white"], 0.42),
    ):
        arcade.text_3d(stxt, (sx_b, -0.42, 3.98), sh, scol, local_yaw=0.0, max_width=7.8, bold=True, depth=0.04)
    arcade.cylinder((-10.2, -0.39, 3.98), (-10.2, -0.46, 3.98), 0.32, p["boc_red"], 14)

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

    n_pil = 15
    for ki in range(n_pil + 1):
        px_u = -0.5 * (seg_len - 4.0) + ki * ((seg_len - 4.0) / n_pil)
        arcade.box((px_u, 1.28, 0.5 * (z_u0 + z_u1)), (1.15, 0.48, z_u1 - z_u0), p["tower_beige"])

    _emit_poly(root, tower_upper, z_u1, z_u1 + 1.15, p["tower_beige"])
    _emit_poly(root, tower_upper.buffer(0.20), z_u1 + 1.15, z_u1 + 1.44, p["tower_trim"])


def _build_west_tech_blocks_and_streetwall_gates(root, p: dict, road_avoid) -> None:
    ox, oy, _ = ORIGIN
    _build_nw_3rd_st_monumental_portal_building(root, p)

    for b_id, pts, z_top, n_fl, wall_key in WEST_PARCEL_BLOCKS:
        poly = Polygon(pts)
        # Stepped granite landmark plinth base (`地标底座`) + deeper `-0.75 m` 1F storefront setback (`商铺退界`)!
        _emit_poly(root, poly.buffer(0.24), 0.14, 0.42, p["plinth_granite"], road_avoid=road_avoid)
        _emit_poly(root, poly, 0.42, 0.90, p["podium_stone"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.75), 0.90, 3.65, p["shop_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.65, 4.10, p["fascia_dark"] if "streetwall" in b_id or "horizon_east" in b_id else p["tower_trim"], road_avoid=road_avoid)
        fh = (z_top - 4.10) / n_fl
        for fi in range(n_fl):
            zf = 4.10 + fi * fh
            _emit_poly(root, poly, zf, zf + 1.10, p[wall_key], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.22), zf + 1.10, zf + fh - 0.20, p["win_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(0.05), zf + fh - 0.20, zf + fh, p["tower_trim"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(0.16), z_top, z_top + 0.85, p["tower_trim"], road_avoid=road_avoid)

    # Projecting 1F entrance canopies (`入口遮雨棚`) on visible street-front buildings right up to `X = -13000.0`!
    _entrance_canopy_world(root, p, -13044.5, 13865.2, 113.0, width=7.2, depth=2.1)
    _entrance_canopy_world(root, p, -13024.0, 13734.5, 162.0, width=8.4, depth=2.3)
    _entrance_canopy_world(root, p, -13054.0, 13764.5, 162.0, width=7.8, depth=2.1)
    _entrance_canopy_world(root, p, -13128.5, 13962.0, 16.0, width=6.8, depth=2.0)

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
    _campus_perimeter_fence(
        root,
        [(-13001.0, 13766.0), (-13022.0, 13772.0), (-13088.0, 13752.0), (-13180.0, 13724.0)],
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

    # Inside-tile Shichuang West Forecourt Granite Plinth Curb, Bollards & Directory Plinth brought cleanly to `X = -13000.0, Y = 14000.0`!
    shichuang_plinth_strip = Polygon([
        (-13004.2, 13992.5), (-13000.0, 13992.5), (-13000.0, 14000.0), (-13007.4, 14000.0),
    ])
    _emit_poly(root, shichuang_plinth_strip, 0.145, 0.42, p["plinth_granite"], road_avoid=road_avoid)
    _emit_poly(root, shichuang_plinth_strip.buffer(-0.25), 0.42, 0.52, p["tower_trim"], road_avoid=road_avoid)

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
