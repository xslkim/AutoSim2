"""BJ11 H01 `shangdi-info`: Jinrong Kemao Arcade, Open Shichuang Forecourt & Shangdi 3rd St Campus Entrances / Horizon Walls.

BJ11 Upgrades (`核实创前场、弧楼首层与公交停靠区，补向上地三街的可见路侧与园区入口；不得修改 shichuang_tower.py 或在主体中重复造楼`):
  1. Removes the unverified `实创园区东入口` solid dark-granite gatehouse box at `(-13013.5, 13983.0)` so the
     Shichuang forecourt (`实创前场`) opens cleanly toward the curved tower 1F white pilotis & 2F white podium
     (matching `SD_01_facade` & `BD_003 N01-SC-F/R`), adding low forecourt granite bollards & directory plinth
     without touching `shichuang_tower.py` or rebuilding Shichuang in `core`.
  2. Extends the visible campus entrances & streetwalls southward to Shangdi 3rd St (`补向上地三街的可见路侧与园区入口`):
     - `金隅嘉华科技园东门` (`wy = 13899.0`), `上地信息产业园东门` (`wy = 13866.0`), and **Shangdi 3rd St South Campus
       Entrance (`金隅嘉华大厦南门`)** at `(-13073.6, 13816.5)` on `w27083783`, connected by continuous carved
       stone-plinth & wrought-iron perimeter walls along the `w174646967` right-turn slip lane and 3rd St north curb.
     - Adds south-of-Shangdi-3rd-St tech-park background office blocks (`Y = 13726..13784, X = -13185..-13004`,
       strictly clear of `road_union`) closing the southward boulevard horizon in `info-west-southbound`.
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import E_COS, ORIGIN, W_COS, build_road_geometry, x_east_center, x_west_center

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
        "south_entrance_corner_podium",
        [(-13066.5, 13834.0), (-13036.0, 13823.5), (-13026.5, 13845.0), (-13058.5, 13855.5)],
        15.6,
        4,
        "office_beige",
    ),
    (
        "south_west_streetwall_annex",
        [(-13096.0, 13863.0), (-13054.0, 13855.5), (-13046.5, 13872.0), (-13088.0, 13881.0)],
        18.2,
        5,
        "office_grey",
    ),
    # South-of-Shangdi-3rd-St tech campus streetwall blocks closing the southward boulevard horizon (`Y = 13715..13784`)
    (
        "sd3_south_east_horizon_block",
        [(-13082.0, 13764.0), (-13074.5, 13740.0), (-13004.5, 13762.5), (-13012.0, 13786.5)],
        26.5,
        7,
        "office_beige",
    ),
    (
        "sd3_south_west_horizon_block",
        [(-13176.0, 13734.0), (-13168.5, 13710.0), (-13094.0, 13733.5), (-13101.5, 13757.5)],
        24.0,
        6,
        "office_grey",
    ),
]


def landmark_palette(ir, prefix: str = "SDI_L_") -> dict:
    return {
        "podium_terra": ir.mat(f"{prefix}PodiumTerra", "#a66d5b", rough=0.72),
        "podium_stone": ir.mat(f"{prefix}PodiumStone", "#7b7872", rough=0.76),
        "tower_beige": ir.mat(f"{prefix}TowerBeige", "#aba396", rough=0.68),
        "tower_trim": ir.mat(f"{prefix}TowerTrim", "#c8c1b5", rough=0.60),
        "office_grey": ir.mat(f"{prefix}OfficeGrey", "#8e9398", rough=0.66),
        "office_beige": ir.mat(f"{prefix}OfficeBeige", "#b5ab9c", rough=0.68),
        "win_glass": ir.mat(f"{prefix}WinGlass", "#304453", kind="facade_glass", rough=0.09, metal=0.18),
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


def _campus_perimeter_fence(root, pts: list[tuple[float, float]], p: dict, road_avoid=None) -> None:
    from shapely.geometry import Point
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
    for _, pts, z_top, n_fl, wall_key in WEST_PARCEL_BLOCKS:
        poly = Polygon(pts)
        _emit_poly(root, poly, 0.14, 3.80, p["podium_stone"], road_avoid=road_avoid)
        fh = (z_top - 3.80) / n_fl
        for fi in range(n_fl):
            zf = 3.80 + fi * fh
            _emit_poly(root, poly, zf, zf + 1.10, p[wall_key], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.22), zf + 1.10, zf + fh - 0.20, p["win_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(0.05), zf + fh - 0.20, zf + fh, p["tower_trim"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(0.16), z_top, z_top + 0.85, p["tower_trim"], road_avoid=road_avoid)

    # Continuous Campus Courtyard Street-Wall Closure (`院区街墙`, extending all the way down to Shangdi 3rd St!)
    w_wall_off = (-8.60 - 4.85) / W_COS
    _campus_perimeter_fence(
        root,
        [(x_west_center(13872.5) + w_wall_off, 13872.5), (x_west_center(13892.0) + w_wall_off, 13892.0)],
        p,
        road_avoid=road_avoid,
    )
    # West wall along `w174646967` slip lane down to Shangdi 3rd St corner & turning west along Shangdi 3rd St!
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
    # South-of-Shangdi-3rd-St campus perimeter fence facing 3rd St south sidewalk
    _campus_perimeter_fence(
        root,
        [(-13008.0, 13786.5), (-13088.0, 13761.0), (-13180.0, 13732.0)],
        p,
        road_avoid=road_avoid,
    )

    # Three Verified/OSM Campus Entrances along Information Rd West Side & Shangdi 3rd St (`补向上地三街的园区入口`!)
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
    # Shangdi 3rd St North-Curb Campus Gate (`w27083783`, `(-13074.5, 13813.0)`)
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

    # Low Shichuang Forecourt Granite Bollards & Directory Plinth (`实创前场`, open view to curved 1F pilotis, NO tall gatehouse box!)
    fc_yaw = west_gate_yaw + math.pi
    fc = root.child((-13018.2 - ox, 13982.5 - oy, 0.148), fc_yaw)
    for bx_f in (-5.2, -3.6, 3.6, 5.2):
        fc.cylinder((bx_f, 0.0, 0.0), (bx_f, 0.0, 0.62), 0.11, p["podium_stone"], 10)
        fc.cylinder((bx_f, 0.0, 0.56), (bx_f, 0.0, 0.62), 0.115, p["inox_silver"], 10)
    # Low 1.18 m forecourt parking directory plinth (`实创大厦 访客停车`) — strictly waist-high so 1F pilotis stay 100% visible!
    fc.box((-4.5, 0.6, 0.58), (1.45, 0.22, 1.16), p["gate_granite"])
    fc.box((-4.5, 0.58, 0.88), (1.32, 0.24, 0.36), p["sign_blue"])
    fc.text_3d("实创前场 P", (-4.5, 0.44, 0.88), 0.18, p["sign_white"], local_yaw=0.0, max_width=1.20, bold=True, depth=0.02)


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _, _, _, road_union, _, _, _ = build_road_geometry()
    road_avoid = road_union.buffer(0.45)
    _build_jinrong_kemao_tower(root, p)
    _build_west_tech_blocks_and_streetwall_gates(root, p, road_avoid)
