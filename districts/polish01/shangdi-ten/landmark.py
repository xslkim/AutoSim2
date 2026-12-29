"""Polish 01 · shangdi-ten · landmark. Derived from frozen BJ13, unchanged ENU frame."""
from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, P10_0, YAW10, build_road_corridors

CORE_CLIP = sbox(-13999.6, 15000.3, -13000.4, 15999.6)


def landmark_palette(ir, prefix: str = "SD10_L_") -> dict:
    return {
        "stone_dark": ir.mat(f"{prefix}DarkGranite", "#32363b", kind="stone", rough=0.58),
        "stone_mid": ir.mat(f"{prefix}MidGranite", "#454a51", kind="stone", rough=0.62),
        "stone_light": ir.mat(f"{prefix}LightGranite", "#686e75", kind="stone", rough=0.60),
        "stone_warm": ir.mat(f"{prefix}WarmBeigeStone", "#b3a896", kind="stone", rough=0.66),
        "cream_trim": ir.mat(f"{prefix}CreamTrim", "#d5cec0", kind="stone", rough=0.64),
        "rongke_white": ir.mat(f"{prefix}RongkeWhite", "#dcdad3", kind="stone", rough=0.60),
        "shuma_white": ir.mat(f"{prefix}ShumaWhite", "#e4e3dc", kind="stone", rough=0.58),
        "brick_campus": ir.mat(f"{prefix}CampusTerracotta", "#8e5a49", rough=0.70),
        "brick_red_deep": ir.mat(f"{prefix}BrickDeep", "#78493c", rough=0.72),
        "alu_silver": ir.mat(f"{prefix}AluSilver", "#9ea5ad", kind="metal", rough=0.42, metal=0.42),
        "alu_dark": ir.mat(f"{prefix}AluDark", "#2b3036", kind="metal", rough=0.44, metal=0.38),
        "stone_seam": ir.mat(f"{prefix}StoneSeam", "#1b1e22", rough=0.72),
        "tower_charcoal": ir.mat(f"{prefix}TowerCharcoal", "#383c42", rough=0.62),
        "tower_rib": ir.mat(f"{prefix}TowerRib", "#4f555e", rough=0.55),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#26383f", kind="facade_glass", rough=0.07, metal=0.20),
        "tower_glass": ir.mat(f"{prefix}TowerGlass", "#2b3d4a", kind="facade_glass", rough=0.08, metal=0.22),
        "curtain_blue": ir.mat(f"{prefix}CurtainBlue", "#314857", kind="facade_glass", rough=0.07, metal=0.24),
        "shuma_glass": ir.mat(f"{prefix}ShumaGlass", "#4a6375", kind="facade_glass", rough=0.06, metal=0.26),
        "bridge_glass": ir.mat(f"{prefix}BridgeGlass", "#344e5c", kind="glass", rough=0.07, metal=0.16),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#31444b", kind="glass", rough=0.08),
        "red_fascia": ir.mat(f"{prefix}RedFascia", "#b52621", kind="paint", rough=0.38, emit=0.24),
        "dark_fascia": ir.mat(f"{prefix}DarkFascia", "#1f2226", rough=0.46),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f1f0ea", rough=0.34, emit=0.32),
        "sign_blue": ir.mat(f"{prefix}SignBlue", "#1c58a6", kind="paint", rough=0.36),
        "sign_green": ir.mat(f"{prefix}SignGreen", "#1f6b45", kind="paint", rough=0.38),
        "boom_yellow": ir.mat(f"{prefix}BoomYellow", "#dfb024", kind="paint", rough=0.40),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#1e2125", kind="metal", rough=0.40, metal=0.50),
        "mesh_green": ir.mat(f"{prefix}FenceGreen", "#274a37", kind="metal", rough=0.48, metal=0.30),
        "hedge_dark": ir.mat(f"{prefix}CampusHedge", "#2b3c27", kind="leaf", rough=0.82),
        "baidu_grey": ir.mat(f"{prefix}BaiduGrey", "#7c838a", rough=0.64),
        "shed_blue": ir.mat(f"{prefix}BikeShedBlue", "#396d8c", kind="glass", rough=0.18),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#232220", rough=0.84),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c4baa6", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#b82d26", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#25589c", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d8a82c", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _emit_poly(root, poly, z0: float, z1: float, wall_m: int, top_m: int | None = None, road_avoid=None) -> None:
    ox, oy, _ = ORIGIN
    g = poly.intersection(CORE_CLIP)
    if road_avoid is not None:
        g = g.difference(road_avoid)
    if g.is_empty:
        return
    root.extrude_shapely(translate(g, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _add_poly_pilasters(
    root,
    poly: Polygon,
    z0: float,
    z1: float,
    spacing: float,
    pw: float,
    pd: float,
    mat: int,
    road_avoid=None,
    sub_mullion_mat: int | None = None,
) -> None:
    if poly.is_empty or z1 <= z0 + 0.3:
        return
    geoms = [poly] if isinstance(poly, Polygon) else list(getattr(poly, "geoms", ()))
    ox, oy, _ = ORIGIN
    zc = 0.5 * (z0 + z1)
    hz = z1 - z0
    for gm in geoms:
        coords = list(gm.exterior.coords)
        for (x0, y0), (x1, y1) in zip(coords, coords[1:]):
            seg = math.hypot(x1 - x0, y1 - y0)
            if seg < 3.6:
                continue
            yaw = math.atan2(y1 - y0, x1 - x0)
            n_b = max(1, int(round(seg / spacing)))
            step = seg / n_b
            tx, ty = (x1 - x0) / seg, (y1 - y0) / seg
            for k in range(n_b + 1):
                s_p = k * step
                wx, wy = x0 + s_p * tx, y0 + s_p * ty
                if not (-13998.5 <= wx <= -13001.5 and 15000.6 <= wy <= 15998.5):
                    continue
                if road_avoid is not None and road_avoid.contains(Point(wx, wy)):
                    continue
                sc = root.child((wx - ox, wy - oy, 0.0), yaw)
                sc.box((0.0, 0.0, zc), (pw, pd, hz), mat)
                if sub_mullion_mat is not None and k < n_b:
                    wx_m, wy_m = x0 + (s_p + 0.5 * step) * tx, y0 + (s_p + 0.5 * step) * ty
                    if (-13998.5 <= wx_m <= -13001.5 and 15000.6 <= wy_m <= 15998.5) and (
                        road_avoid is None or not road_avoid.contains(Point(wx_m, wy_m))
                    ):
                        scm = root.child((wx_m - ox, wy_m - oy, 0.0), yaw)
                        scm.box((0.0, 0.0, zc), (0.14, 0.22, hz), sub_mullion_mat)


def _build_skybridge(s10, p: dict, pt_a: tuple[float, float], pt_b: tuple[float, float], z_bot: float = 12.2, z_top: float = 17.1, width: float = 4.6) -> None:
    dx, dy = pt_b[0] - pt_a[0], pt_b[1] - pt_a[1]
    span = math.hypot(dx, dy)
    yaw = math.atan2(dy, dx)
    br = s10.child((pt_a[0], pt_a[1], 0.0), yaw)
    mid_h = 0.5 * (z_bot + z_top)
    br.box((0.5 * span, 0.0, z_bot + 0.34), (span, width, 0.68), p["stone_dark"])
    br.box((0.5 * span, 0.0, z_top - 0.30), (span + 0.2, width + 0.28, 0.60), p["stone_mid"])
    for ks_l in range(3):
        xl = (ks_l + 0.5) * (span / 3.0)
        br.box((xl, 0.0, z_bot - 0.01), (span / 4.2, 1.1, 0.04), p["interior_light"])
    n_m = max(3, int(round(span / 3.4)))
    for sy in (-0.5 * width + 0.12, 0.5 * width - 0.12):
        br.box((0.5 * span, sy, mid_h), (span - 0.4, 0.14, z_top - z_bot - 1.15), p["bridge_glass"])
        br.box((0.5 * span, sy, 0.5 * (z_bot + z_top)), (span - 0.2, 0.22, 0.34), p["stone_dark"])
        for km in range(n_m + 1):
            xm = km * (span / n_m)
            br.box((xm, sy, mid_h), (0.34, 0.28, z_top - z_bot - 0.4), p["stone_mid"])
    for xc_p in (0.14 * span, 0.86 * span):
        for yc_p in (-0.5 * width + 0.36, 0.5 * width - 0.36):
            br.box((xc_p, yc_p, 0.5 * z_bot + 0.07), (0.64, 0.64, z_bot - 0.14), p["stone_dark"])


def _build_huihuang_podium_and_forecourt(s10, p: dict) -> None:
    bz = 0.14

    s10.box((29.0, 31.75, 11.2), (26.0, 20.5, 22.2), p["stone_dark"])
    s10.box((49.0, 31.75, 9.2), (14.0, 20.5, 18.2), p["stone_dark"])
    for bi in range(6):
        px = 18.5 + bi * 7.0
        zh_p = 22.2 if px < 42.0 else 18.2
        s10.box((px, 21.32, 0.5 * zh_p + 0.1), (1.10, 0.42, zh_p), p["stone_mid"])
        s10.box((px + 0.56, 21.28, 0.5 * zh_p + 0.1), (0.05, 0.46, zh_p), p["stone_seam"])
        if bi < 5:
            cx = px + 3.5
            zt_g = 21.0 if cx < 42.0 else 17.2
            s10.quad((cx - 2.7, 21.42, 4.4), (cx + 2.7, 21.42, 4.4),
                     (cx + 2.7, 21.42, zt_g), (cx - 2.7, 21.42, zt_g), p["podium_glass"])
            for dx_m in (-0.92, 0.92):
                s10.box((cx + dx_m, 21.38, 0.5 * (4.4 + zt_g)), (0.12, 0.16, zt_g - 4.4), p["alu_dark"])
            for z_sp in (8.2, 12.2, 16.2) if cx < 42.0 else (8.2, 12.2):
                s10.box((cx, 21.36, z_sp), (5.5, 0.30, 0.85), p["stone_dark"])

    s10.box((48.5, 20.1, 4.35), (14.2, 2.8, 0.52), p["stone_mid"])
    s10.box((48.5, 18.75, 3.92), (13.4, 0.36, 0.76), p["dark_fascia"])
    s10.text_3d("辉煌国际商业街 · 移动营业厅", (48.5, 18.52, 3.92), 0.36, p["sign_white"], local_yaw=0.0, max_width=12.0, bold=True, depth=0.03)
    for sx_cp in (42.0, 48.5, 55.0):
        s10.box((sx_cp, 19.0, 2.15), (0.68, 0.68, 4.02), p["stone_dark"])

    ang_yaw = math.atan2(33.0 - 21.5, 74.0 - 56.0)
    ang_len = math.hypot(74.0 - 56.0, 33.0 - 21.5)
    aw = s10.child((56.0, 21.5, 0.0), ang_yaw)
    aw.box((0.5 * ang_len, 6.5, 11.4), (ang_len, 13.0, 14.2), p["stone_dark"])
    aw.box((4.6, 6.5, 2.15), (7.6, 12.5, 4.10), p["interior_wall"])
    aw.box((15.0, 6.5, 2.15), (11.2, 12.5, 4.10), p["stone_dark"])
    n_am = 6
    bay_am = ang_len / n_am
    for ka in range(n_am + 1):
        xa = ka * bay_am
        aw.box((xa, -0.14, 9.6), (0.72, 0.36, 17.6), p["stone_mid"])
        aw.box((xa + 0.37, -0.16, 9.6), (0.04, 0.40, 17.6), p["stone_seam"])
        if ka < n_am:
            cxa = xa + 0.5 * bay_am
            aw.quad((cxa - 1.35, -0.04, 4.6), (cxa + 1.35, -0.04, 4.6),
                    (cxa + 1.35, -0.04, 17.6), (cxa - 1.35, -0.04, 17.6), p["podium_glass"])
            aw.box((cxa, -0.06, 11.1), (0.11, 0.14, 13.0), p["alu_dark"])
            for zs_a in (8.6, 12.8, 17.8):
                aw.box((cxa, -0.10, zs_a), (bay_am, 0.26, 0.78), p["stone_dark"])
                aw.box((cxa, -0.14, zs_a + 0.40), (bay_am, 0.30, 0.04), p["stone_seam"])
            if ka >= 2:
                aw.quad((cxa - 1.28, 0.12, 0.20), (cxa + 1.28, 0.12, 0.20),
                        (cxa + 1.28, 0.12, 3.48), (cxa - 1.28, 0.12, 3.48), p["shop_glass"])
                aw.box((cxa, 0.09, 2.35), (bay_am - 0.8, 0.08, 0.08), p["alu_dark"])
                aw.box((cxa, 0.09, 1.25), (0.10, 0.08, 2.20), p["alu_dark"])

    aw.box((bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), p["sign_white"])
    aw.text_3d("地下车库入口", (bay_am, -0.39, 3.92), 0.34, p["red_fascia"], local_yaw=0.0, max_width=5.8, bold=True, depth=0.03)
    aw.box((3.0 * bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), p["red_fascia"])
    aw.text_3d("招商银行 · 24H自助", (3.0 * bay_am, -0.39, 3.92), 0.32, p["sign_white"], local_yaw=0.0, max_width=5.8, bold=True, depth=0.03)
    aw.box((5.0 * bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), p["dark_fascia"])
    aw.text_3d("美食广场 · 精品咖啡", (5.0 * bay_am, -0.39, 3.92), 0.31, p["sign_white"], local_yaw=0.0, max_width=5.8, bold=True, depth=0.03)

    cw_len = 78.0
    cw = s10.child((74.0, 33.0, 0.0), 0.0)
    cw.box((0.5 * cw_len, 10.6, 8.95), (cw_len, 12.8, 17.65), p["stone_dark"])
    cw.box((0.5 * cw_len, 4.20, 2.25), (cw_len - 1.0, 0.28, 4.25), p["interior_wall"])
    cw.box((0.5 * cw_len, 2.20, 4.22), (cw_len - 1.2, 3.80, 0.12), p["interior_light"])
    cw.box((0.5 * cw_len, 2.15, 11.2), (cw_len, 4.30, 13.4), p["stone_dark"])

    cw.box((0.5 * cw_len, -1.15, 4.56), (cw_len + 0.8, 2.30, 0.36), p["stone_mid"])
    cw.box((0.5 * cw_len, -2.55, 4.46), (cw_len + 0.4, 0.65, 0.10), p["bridge_glass"])

    n_cb = 13
    c_pitch = cw_len / n_cb
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_idx = 1
    brand_fascias = (
        ("中国电信", p["red_fascia"], p["sign_white"]),
        ("瑞幸咖啡", p["dark_fascia"], p["sign_white"]),
        ("罗森便利", p["sign_blue"], p["sign_white"]),
        ("吉野家", p["red_fascia"], p["sign_white"]),
        ("和合谷", p["red_fascia"], p["sign_white"]),
        ("赛百味", p["dark_fascia"], p["boom_yellow"]),
    )
    for kb in range(n_cb + 1):
        xb = kb * c_pitch
        cw.box((xb, -0.14, 8.95), (0.88, 0.42, 17.65), p["stone_mid"])
        cw.box((xb - 0.45, -0.16, 8.95), (0.04, 0.46, 17.65), p["stone_seam"])
        cw.box((xb + 0.45, -0.16, 8.95), (0.04, 0.46, 17.65), p["stone_seam"])
        if kb % 2 == 0:
            cw.box((xb, -1.95, 2.26), (0.62, 0.62, 4.24), p["stone_dark"])
        if kb < n_cb:
            cxb = xb + 0.5 * c_pitch
            cw.quad((cxb - 2.45, -0.03, 4.78), (cxb + 2.45, -0.03, 4.78),
                    (cxb + 2.45, -0.03, 17.20), (cxb - 2.45, -0.03, 17.20), p["podium_glass"])
            for dx_cm in (-0.82, 0.82):
                cw.box((cxb + dx_cm, -0.06, 10.99), (0.11, 0.14, 12.4), p["alu_dark"])
            for zs_c in (8.50, 12.65, 17.35):
                cw.box((cxb, -0.10, zs_c), (c_pitch - 0.88, 0.30, 0.82), p["stone_dark"])
                cw.box((cxb, -0.15, zs_c + 0.42), (c_pitch, 0.36, 0.04), p["stone_seam"])

            cw.quad((cxb - 2.45, 0.22, 0.24), (cxb + 2.45, 0.22, 0.24),
                    (cxb + 2.45, 0.22, 3.65), (cxb - 2.45, 0.22, 3.65), p["shop_glass"])
            cw.box((cxb, 0.18, 2.48), (c_pitch - 0.96, 0.07, 0.08), p["alu_dark"])
            b_txt, b_bg, b_fg = brand_fascias[kb % len(brand_fascias)]
            cw.box((cxb, -2.26, 4.02), (c_pitch - 1.04, 0.26, 0.62), b_bg)
            cw.text_3d(b_txt, (cxb, -2.41, 4.02), 0.33, b_fg, local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)
            if kb in (0, 1, 2, 3, 4):
                shop_display(
                    cw.child((cxb, 0.55, bz), 0.0),
                    min(3.80, c_pitch - 1.50),
                    shop_idx,
                    p["stone_mid"],
                    p["interior_light"],
                    p["shelf"],
                    tones,
                    clear_depth=2.30,
                )
                shop_idx += 1

    for sp_pl in (84.0, 108.0, 132.0):
        s10.box((sp_pl, 28.2, bz + 0.30), (7.6, 1.35, 0.60), p["stone_mid"])
        s10.box((sp_pl, 28.2, bz + 0.78), (7.0, 0.95, 0.42), p["hedge_dark"])

    s10.box((89.5, 17.90, bz + 0.09), (12.2, 1.44, 0.18), p["stone_dark"])
    s10.box((89.5, 17.55, bz + 0.96), (11.6, 0.56, 1.80), p["stone_light"])
    s10.box((89.5, 17.55, bz + 1.91), (11.8, 0.66, 0.10), p["stone_mid"])
    s10.box((85.1, 17.25, bz + 1.08), (0.68, 0.08, 0.68), p["sign_white"])
    s10.box((85.1, 17.22, bz + 1.08), (0.42, 0.08, 0.42), p["stone_mid"])
    s10.text_3d("辉煌国际广场", (90.4, 17.23, bz + 1.08), 0.54, p["sign_white"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.04)
    for sf_pole in (86.0, 89.5, 93.0):
        s10.cylinder((sf_pole, 18.30, bz + 0.18), (sf_pole, 18.30, bz + 12.65), 0.072, p["alu_silver"], 10, r2=0.038)
        s10.cylinder((sf_pole, 18.30, bz + 12.65), (sf_pole, 18.30, bz + 12.80), 0.065, p["alu_silver"], 8, r2=0.02)

    _build_skybridge(s10, p, (53.5, 24.0), (76.5, 33.4), z_bot=12.4, z_top=17.2, width=4.4)
    _build_skybridge(s10, p, (148.0, 35.0), (158.0, 29.5), z_bot=11.8, z_top=16.8, width=4.6)

    for fs0, fs1 in ((18.0, 63.8), (75.2, 176.0)):
        n_fp = max(2, int(round((fs1 - fs0) / 4.2)))
        step_f = (fs1 - fs0) / n_fp
        s10.box((0.5 * (fs0 + fs1), 16.0, bz + 0.65), (fs1 - fs0, 0.06, 0.06), p["iron_fence"])
        s10.box((0.5 * (fs0 + fs1), 16.0, bz + 1.25), (fs1 - fs0, 0.06, 0.06), p["iron_fence"])
        for kf in range(n_fp + 1):
            xf = fs0 + kf * step_f
            s10.box((xf, 16.0, bz + 0.68), (0.10, 0.10, 1.36), p["iron_fence"])
            if kf < n_fp:
                for rf in range(1, 7):
                    s10.box((xf + rf * (step_f / 7.0), 16.0, bz + 0.66), (0.035, 0.035, 1.24), p["iron_fence"])

    s10.box((66.8, 23.2, bz + 1.20), (2.1, 2.3, 2.40), p["stone_mid"])
    s10.box((66.8, 23.2, bz + 2.46), (2.5, 2.7, 0.14), p["stone_dark"])
    s10.box((64.2, 15.85, bz + 1.15), (0.72, 0.08, 1.18), p["sign_blue"])
    s10.text_3d("行人慢行", (64.2, 15.78, bz + 1.35), 0.16, p["sign_white"], local_yaw=0.0, max_width=0.62, bold=True, depth=0.02)
    s10.box((73.8, 16.8, bz + 0.85), (1.45, 0.08, 0.92), p["sign_blue"])
    s10.box((75.4, 16.2, bz + 1.65), (0.95, 0.08, 0.68), p["sign_blue"])
    s10.text_3d("出口", (75.4, 16.13, bz + 1.78), 0.22, p["sign_white"], local_yaw=0.0, max_width=0.80, bold=True, depth=0.02)
    s10.text_3d("EXIT", (75.4, 16.13, bz + 1.52), 0.16, p["sign_white"], local_yaw=0.0, max_width=0.80, bold=True, depth=0.02)
    s10.box((69.4, 18.2, bz + 0.55), (0.36, 0.36, 1.10), p["boom_yellow"])
    for kz_b in range(9):
        zb_seg = bz + 1.10 + kz_b * 0.45
        s10.box((69.4, 18.2, zb_seg + 0.22), (0.14, 0.22, 0.44), p["boom_yellow"] if kz_b % 2 == 0 else p["dark_fascia"])


def _build_stepped_dark_highrise_tower(
    root,
    p: dict,
    osm_pts: list[tuple[float, float]],
    z_base: float,
    z_step: float,
    z_top: float,
    n_lower: int,
    n_upper: int,
    curtain_style: bool = False,
) -> None:
    poly = Polygon(osm_pts)
    _emit_poly(root, poly, 0.14, z_base, p["stone_dark"])
    wall_m = p["tower_rib"] if curtain_style else p["tower_charcoal"]

    fh_lo = (z_step - z_base) / max(1, n_lower)
    for fi in range(n_lower):
        zf = z_base + fi * fh_lo
        sp_h = 0.72 if curtain_style else 0.92
        _emit_poly(root, poly, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly.buffer(-0.24), zf + sp_h, zf + fh_lo - 0.16, p["tower_glass"])
        _emit_poly(root, poly, zf + fh_lo - 0.16, zf + fh_lo, p["stone_dark"])
    _add_poly_pilasters(root, poly, z_base, z_step, spacing=3.8, pw=0.56, pd=0.38, mat=p["tower_rib"], sub_mullion_mat=p["alu_dark"])
    _emit_poly(root, poly.buffer(0.18), z_step, z_step + 0.75, p["stone_light"])

    poly_up = poly.buffer(-2.2)
    if poly_up.is_empty:
        poly_up = poly.buffer(-0.8)
    fh_up = (z_top - (z_step + 0.75)) / max(1, n_upper)
    for fi in range(n_upper):
        zf = z_step + 0.75 + fi * fh_up
        sp_h = 0.68 if curtain_style else 0.85
        _emit_poly(root, poly_up, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly_up.buffer(-0.22), zf + sp_h, zf + fh_up - 0.16, p["tower_glass"])
        _emit_poly(root, poly_up, zf + fh_up - 0.16, zf + fh_up, p["stone_dark"])
    _add_poly_pilasters(root, poly_up, z_step + 0.75, z_top, spacing=3.8, pw=0.48, pd=0.34, mat=p["tower_rib"], sub_mullion_mat=p["alu_dark"])

    _emit_poly(root, poly_up.buffer(0.16), z_top, z_top + 0.85, p["stone_light"])
    poly_cr = poly_up.buffer(-2.0)
    if not poly_cr.is_empty:
        _emit_poly(root, poly_cr, z_top + 0.85, z_top + 4.05, p["tower_glass"])
        _add_poly_pilasters(root, poly_cr, z_top + 0.85, z_top + 4.05, spacing=3.6, pw=0.42, pd=0.30, mat=p["stone_mid"])
        _emit_poly(root, poly_cr.buffer(0.14), z_top + 4.05, z_top + 4.75, p["stone_mid"])


def _build_east_stepped_slab_tower(s10, p: dict) -> None:
    s10.box((173.0, 31.0, 8.65), (38.0, 18.5, 17.0), p["stone_dark"])
    s10.box((173.0, 20.3, 4.45), (38.6, 2.8, 0.42), p["stone_mid"])
    for kp_e in range(7):
        xp_e = 155.0 + kp_e * 6.0
        s10.box((xp_e, 19.3, 2.22), (0.62, 0.62, 4.16), p["stone_dark"])
        s10.box((xp_e, 21.65, 8.65), (0.85, 0.42, 17.0), p["stone_mid"])
        if kp_e < 6:
            cx_e = xp_e + 3.0
            s10.quad((cx_e - 2.35, 21.72, 4.8), (cx_e + 2.35, 21.72, 4.8),
                     (cx_e + 2.35, 21.72, 16.5), (cx_e - 2.35, 21.72, 16.5), p["podium_glass"])

    s10.box((174.0, 31.5, 33.2), (34.0, 16.0, 32.0), p["tower_charcoal"])
    for fi in range(9):
        zf_e = 17.6 + fi * 3.5
        s10.quad((157.4, 23.44, zf_e + 0.95), (190.6, 23.44, zf_e + 0.95),
                 (190.6, 23.44, zf_e + 2.95), (157.4, 23.44, zf_e + 2.95), p["tower_glass"])
        s10.quad((156.94, 39.0, zf_e + 0.95), (156.94, 23.9, zf_e + 0.95),
                 (156.94, 23.9, zf_e + 2.95), (156.94, 39.0, zf_e + 2.95), p["tower_glass"])
    for km_e in range(9):
        xm_e = 157.5 + km_e * 4.12
        s10.box((xm_e, 23.38, 33.2), (0.48, 0.36, 32.0), p["tower_rib"])
    s10.box((174.0, 31.5, 49.55), (34.8, 16.6, 0.70), p["stone_light"])

    s10.box((177.2, 32.6, 58.65), (26.5, 13.0, 17.5), p["tower_charcoal"])
    for fi in range(5):
        zf_u = 50.2 + fi * 3.4
        s10.quad((164.4, 26.04, zf_u + 0.85), (190.0, 26.04, zf_u + 0.85),
                 (190.0, 26.04, zf_u + 2.85), (164.4, 26.04, zf_u + 2.85), p["tower_glass"])
        s10.quad((163.88, 38.7, zf_u + 0.85), (163.88, 26.4, zf_u + 0.85),
                 (163.88, 26.4, zf_u + 2.85), (163.88, 38.7, zf_u + 2.85), p["tower_glass"])
    for km_u in range(7):
        xm_u = 164.5 + km_u * 4.25
        s10.box((xm_u, 25.98, 58.65), (0.44, 0.32, 17.5), p["tower_rib"])
    s10.box((177.2, 32.6, 67.75), (27.2, 13.6, 0.70), p["stone_light"])
    s10.box((179.0, 33.2, 69.95), (19.5, 9.8, 3.7), p["stone_mid"])


def _build_campus_office_block(
    root,
    p: dict,
    pts: list[tuple[float, float]],
    floors: int,
    style: str,
    road_avoid,
) -> None:
    poly = Polygon(pts)
    if style == "warm_pilaster":
        _emit_poly(root, poly, 0.14, 0.75, p["stone_mid"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.24), 0.75, 3.45, p["shop_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.45, 4.10, p["cream_trim"], road_avoid=road_avoid)
        fh = 3.65
        for fi in range(max(1, floors - 1)):
            zf = 4.10 + fi * fh
            _emit_poly(root, poly, zf, zf + 0.95, p["stone_warm"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.22), zf + 0.95, zf + fh - 0.22, p["tower_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.22, zf + fh, p["cream_trim"], road_avoid=road_avoid)
        zt = 4.10 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=5.2, pw=0.72, pd=0.36, mat=p["cream_trim"], road_avoid=road_avoid, sub_mullion_mat=p["alu_dark"])
        _emit_poly(root, poly.buffer(0.16), zt, zt + 0.60, p["cream_trim"], road_avoid=road_avoid)
        pent = poly.buffer(-4.2)
        if not pent.is_empty:
            _emit_poly(root, pent, zt + 0.60, zt + 3.40, p["stone_warm"], road_avoid=road_avoid)
    elif style == "curtain_tech":
        _emit_poly(root, poly, 0.14, 0.65, p["stone_dark"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.28), 0.65, 3.70, p["curtain_blue"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.70, 4.15, p["alu_dark"], road_avoid=road_avoid)
        fh = 3.70
        for fi in range(max(1, floors - 1)):
            zf = 4.15 + fi * fh
            _emit_poly(root, poly, zf, zf + 0.48, p["alu_silver"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.14), zf + 0.48, zf + fh - 0.12, p["curtain_blue"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.12, zf + fh, p["alu_dark"], road_avoid=road_avoid)
        zt = 4.15 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=4.0, pw=0.28, pd=0.24, mat=p["alu_silver"], road_avoid=road_avoid, sub_mullion_mat=p["alu_dark"])
        _emit_poly(root, poly.buffer(0.12), zt, zt + 0.85, p["alu_silver"], road_avoid=road_avoid)
    elif style == "brick_campus":
        _emit_poly(root, poly, 0.14, 0.95, p["stone_mid"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.20), 0.95, 3.25, p["shop_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.25, 3.85, p["cream_trim"], road_avoid=road_avoid)
        fh = 3.55
        for fi in range(max(1, floors - 1)):
            zf = 3.85 + fi * fh
            _emit_poly(root, poly, zf, zf + 1.08, p["brick_campus"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.22), zf + 1.08, zf + fh - 0.24, p["podium_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.24, zf + fh, p["brick_red_deep"], road_avoid=road_avoid)
        zt = 3.85 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=4.6, pw=0.84, pd=0.34, mat=p["cream_trim"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(0.18), zt, zt + 0.65, p["cream_trim"], road_avoid=road_avoid)
    else:
        _emit_poly(root, poly, 0.14, 0.70, p["stone_dark"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.30), 0.70, 3.75, p["podium_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.75, 4.25, p["stone_mid"], road_avoid=road_avoid)
        fh = 3.75
        wall_m = p["tower_charcoal"] if floors >= 12 else p["baidu_grey"]
        for fi in range(max(1, floors - 1)):
            zf = 4.25 + fi * fh
            _emit_poly(root, poly, zf, zf + 0.85, wall_m, road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.20), zf + 0.85, zf + fh - 0.18, p["tower_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.18, zf + fh, p["stone_mid"], road_avoid=road_avoid)
        zt = 4.25 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=5.8, pw=0.66, pd=0.34, mat=p["stone_light"], road_avoid=road_avoid, sub_mullion_mat=p["alu_dark"])
        _emit_poly(root, poly.buffer(0.15), zt, zt + 0.65, p["stone_light"], road_avoid=road_avoid)


def _build_shangdi_9th_t_junction_landmarks(root, p: dict, road_avoid) -> None:
    """Attested Shangdi 9th St × Chuangye North Rd T-junction architectural framing (`BD_010 H03-JJ-F` & `H03-JJ-R`!)."""
    ox, oy, _ = ORIGIN

    # 1. South-of-9th-St `融科融智` Horizontal 5F Off-White Modern R&D Building (`H03-JJ-F` center behind pine belt!)
    rk_poly = Polygon([
        (-13545.5, 15291.0), (-13433.5, 15326.2), (-13439.0, 15308.8), (-13551.0, 15273.6),
    ])
    _emit_poly(root, rk_poly, 0.14, 4.10, p["rongke_white"], road_avoid=road_avoid)
    for fi_r in range(4):
        zf_r = 4.10 + fi_r * 3.70
        _emit_poly(root, rk_poly, zf_r, zf_r + 1.15, p["rongke_white"], road_avoid=road_avoid)
        _emit_poly(root, rk_poly.buffer(-0.22), zf_r + 1.15, zf_r + 3.35, p["podium_glass"], road_avoid=road_avoid)
        _emit_poly(root, rk_poly, zf_r + 3.35, zf_r + 3.70, p["rongke_white"], road_avoid=road_avoid)
    _emit_poly(root, rk_poly, 18.90, 20.65, p["rongke_white"], road_avoid=road_avoid)
    _add_poly_pilasters(root, rk_poly, 0.14, 20.65, spacing=7.2, pw=0.68, pd=0.28, mat=p["rongke_white"], road_avoid=road_avoid)
    # Rooftop chiller screen + attested upper-left `融科融智` facade characters facing north (`H03-JJ-F` center!)
    rk_yaw = math.atan2(15333.2 - 15298.0, -13436.0 - (-13548.0))
    rk_sc = root.child((-13501.5 - ox, 15304.8 - oy, 0.0), rk_yaw)
    rk_sc.box((6.0, -4.5, 21.35), (11.5, 4.2, 1.45), p["stone_light"])
    rk_sc.text_3d("融科融智", (-2.5, 0.32, 19.65), 0.78, p["brick_red_deep"], local_yaw=math.pi, max_width=7.5, bold=True, depth=0.05)

    # 2. NW Corner `数码科技广场` (`w366766942`) White-Stone Frame, Curtain-Wall Glazing & Dark-Roofed SE Corner Canopy (`H03-JJ-R` left!)
    sm_pts = [(-13680.5, 15573.5), (-13644.4, 15469.6), (-13605.0, 15356.3), (-13540.3, 15380.4), (-13580.5, 15493.7), (-13616.5, 15595.2)]
    sm_poly = Polygon(sm_pts)
    _emit_poly(root, sm_poly, 0.14, 0.80, p["stone_mid"], road_avoid=road_avoid)
    _emit_poly(root, sm_poly.buffer(-0.26), 0.80, 4.00, p["shuma_glass"], road_avoid=road_avoid)
    _emit_poly(root, sm_poly, 4.00, 4.55, p["shuma_white"], road_avoid=road_avoid)
    for fi_s in range(7):
        zf_s = 4.55 + fi_s * 3.70
        _emit_poly(root, sm_poly, zf_s, zf_s + 0.72, p["shuma_white"], road_avoid=road_avoid)
        _emit_poly(root, sm_poly.buffer(-0.20), zf_s + 0.72, zf_s + 3.52, p["shuma_glass"], road_avoid=road_avoid)
        _emit_poly(root, sm_poly, zf_s + 3.52, zf_s + 3.70, p["shuma_white"], road_avoid=road_avoid)
    _add_poly_pilasters(root, sm_poly, 0.14, 30.45, spacing=5.4, pw=0.76, pd=0.36, mat=p["shuma_white"], road_avoid=road_avoid, sub_mullion_mat=p["alu_silver"])
    _emit_poly(root, sm_poly.buffer(0.18), 30.45, 31.10, p["shuma_white"], road_avoid=road_avoid)
    # Iconic SE corner projecting white-stone frame & dark-charcoal cantilevered roof (`(-13540.3, 15380.4)`, `H03-JJ-R` upper-left!)
    sm_c_yaw = math.atan2(15380.4 - 15356.3, -13540.3 - (-13605.0))
    sm_c = root.child((-13542.5 - ox, 15381.2 - oy, 0.14), sm_c_yaw)
    sm_c.box((0.0, 2.5, 16.4), (7.6, 6.2, 32.8), p["shuma_glass"])
    for sx_f in (-3.6, 3.6):
        sm_c.box((sx_f, 2.5, 16.8), (1.15, 6.5, 33.6), p["shuma_white"])
    sm_c.box((0.0, 2.2, 33.4), (8.6, 7.2, 0.55), p["alu_dark"])

    # 3. NE Corner `京蒙高科` 2F Dark-Grey Granite SW Podium Corner + 9F Light-Beige Main Office Building (`H03-JJ-F` left & `H03-JJ-R` right!)
    jm_podium = Polygon([(-13480.5, 15372.5), (-13447.0, 15383.5), (-13454.0, 15403.5), (-13487.5, 15392.5)])
    _emit_poly(root, jm_podium, 0.14, 0.85, p["stone_dark"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium.buffer(-0.22), 0.85, 3.95, p["podium_glass"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium, 3.95, 4.75, p["stone_mid"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium.buffer(-0.22), 4.75, 7.95, p["podium_glass"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium.buffer(0.10), 7.95, 8.70, p["stone_dark"], road_avoid=road_avoid)
    _add_poly_pilasters(root, jm_podium, 0.14, 8.70, spacing=4.6, pw=0.64, pd=0.30, mat=p["stone_mid"], road_avoid=road_avoid)

    jm_main = Polygon([(-13476.0, 15389.0), (-13426.0, 15405.5), (-13435.0, 15430.5), (-13485.0, 15414.0)])
    _build_campus_office_block(root, p, list(jm_main.exterior.coords)[:-1], 9, "warm_pilaster", road_avoid)

    # Evergreen hedge along NE `京蒙高科` sidewalk of Shangdi 9th St (`H03-JJ-R` right!)
    ne9_hedge = Polygon([(-13476.0, 15368.8), (-13420.0, 15386.4), (-13420.5, 15387.8), (-13476.5, 15370.2)]).difference(road_avoid)
    _emit_poly(root, ne9_hedge, 0.15, 1.05, p["hedge_dark"])


def _lobby_canopy_world(root, p: dict, wx: float, wy: float, facing_deg: float, title: str, width: float = 6.8) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(facing_deg)
    sc = root.child((wx - ox, wy - oy, 0.14), yaw)
    sc.box((0.85, 0.0, 0.06), (2.2, width + 1.2, 0.12), p["cream_trim"])
    sc.box((0.35, 0.0, 1.82), (0.85, width, 3.52), p["alu_dark"])
    sc.box((1.15, 0.0, 3.58), (2.40, width + 1.2, 0.22), p["alu_dark"])
    sc.box((1.15, 0.0, 3.71), (2.24, width + 1.0, 0.06), p["alu_silver"])
    sc.box((0.95, 0.0, 3.44), (1.70, width - 0.8, 0.06), p["interior_light"])
    for dy_c in (-0.5 * width + 0.24, 0.5 * width - 0.24):
        sc.box((2.05, dy_c, 1.72), (0.22, 0.22, 3.44), p["alu_dark"])
    for dy_g in (-0.27 * width, 0.0, 0.27 * width):
        sc.quad((0.78, dy_g - 0.11 * width, 0.14), (0.78, dy_g + 0.11 * width, 0.14),
                (0.78, dy_g + 0.11 * width, 3.25), (0.78, dy_g - 0.11 * width, 3.25), p["shop_glass"])
    sc.text_3d(title, (2.37, 0.0, 3.58), 0.26, p["sign_white"], local_yaw=0.5 * math.pi, max_width=width - 0.8, bold=True, depth=0.02)


def _masonry_iron_fence_world(root, p: dict, pts: list[tuple[float, float]], road_avoid, gate_gap: tuple[float, float] | None = None) -> None:
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 2.2:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        n_b = max(1, int(round(seg / 4.8)))
        step = seg / n_b
        tx, ty = (x1 - x0) / seg, (y1 - y0) / seg
        nx, ny = -ty, tx
        for kb in range(n_b + 1):
            s_h = kb * step
            if gate_gap is not None and (gate_gap[0] + 0.2 < s_h < gate_gap[1] - 0.2):
                continue
            wx, wy = x0 + s_h * tx, y0 + s_h * ty
            if not (-13998.0 <= wx <= -13002.0 and 15000.8 <= wy <= 15998.0) or road_avoid.contains(Point(wx, wy)):
                continue
            sc = root.child((wx - ox, wy - oy, 0.14), yaw)
            sc.box((0.0, 0.0, 0.88), (0.44, 0.44, 1.76), p["cream_trim"])
            sc.box((0.0, 0.0, 1.79), (0.52, 0.52, 0.07), p["stone_mid"])
            if kb < n_b:
                if gate_gap is not None and not (s_h + step <= gate_gap[0] + 0.1 or s_h >= gate_gap[1] - 0.1):
                    continue
                wx_m, wy_m = x0 + (s_h + 0.5 * step) * tx, y0 + (s_h + 0.5 * step) * ty
                if road_avoid.contains(Point(wx_m, wy_m)):
                    continue
                sc.box((0.5 * step, 0.0, 0.20), (step - 0.40, 0.26, 0.40), p["stone_light"])
                sc.box((0.5 * step, 0.0, 1.54), (step - 0.40, 0.05, 0.05), p["iron_fence"])
                sc.box((0.5 * step, 0.0, 0.46), (step - 0.40, 0.05, 0.05), p["iron_fence"])
                for kp in range(1, 7):
                    sc.box((kp * (step / 7.0), 0.0, 1.00), (0.035, 0.035, 1.08), p["iron_fence"])
                hx_m, hy_m = wx_m + 0.65 * nx, wy_m + 0.65 * ny
                if not road_avoid.contains(Point(hx_m, hy_m)):
                    sc.box((0.5 * step, 0.65, 0.56), (step - 0.15, 0.72, 1.12), p["hedge_dark"])


def _campus_gatehouse_world(root, p: dict, wx: float, wy: float, facing_deg: float, title: str) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(facing_deg)
    sc = root.child((wx - ox, wy - oy, 0.14), yaw)
    for dy_p in (-4.1, 4.1):
        sc.box((0.0, dy_p, 1.08), (0.68, 0.68, 2.16), p["stone_dark"])
        sc.box((0.0, dy_p, 2.20), (0.80, 0.80, 0.09), p["cream_trim"])
    sc.box((-1.15, -5.35, 1.18), (2.1, 1.9, 2.36), p["stone_mid"])
    sc.box((-1.15, -5.35, 2.42), (2.5, 2.3, 0.14), p["stone_dark"])
    sc.quad((0.01, -5.95, 0.92), (0.01, -4.75, 0.92), (0.01, -4.75, 2.02), (0.01, -5.95, 2.02), p["shop_glass"])
    sc.box((0.15, 5.85, 0.88), (0.46, 2.95, 1.76), p["stone_dark"])
    sc.box((0.15, 5.85, 1.80), (0.56, 3.10, 0.08), p["cream_trim"])
    sc.text_3d(title, (0.40, 5.85, 0.96), 0.25, p["sign_white"], local_yaw=0.5 * math.pi, max_width=2.65, bold=True, depth=0.02)
    sc.box((-0.45, -3.35, 0.56), (0.32, 0.32, 1.12), p["boom_yellow"])
    for ks in range(6):
        yc = -3.0 + (ks + 0.5) * 1.05
        sc.box((-0.45, yc, 1.02), (0.06, 1.05, 0.08), p["red_fascia"] if ks % 2 == 0 else p["sign_white"])


def _street_sign_world(root, p: dict, wx: float, wy: float, facing_deg: float, top_txt: str, bot_txt: str, bg_mat: int) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(facing_deg)
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.85), 0.048, p["alu_silver"], 8)
    sc.box((0.0, 0.0, 2.65), (0.08, 1.45, 0.58), bg_mat)
    sc.text_3d(top_txt, (0.055, 0.0, 2.78), 0.19, p["sign_white"], local_yaw=0.5 * math.pi, max_width=1.28, bold=True, depth=0.02)
    sc.text_3d(bot_txt, (0.055, 0.0, 2.50), 0.14, p["sign_white"], local_yaw=0.5 * math.pi, max_width=1.28, bold=False, depth=0.02)


def _glass_corner(s10, p):
    """Estimated terraced office wall and recessed entry. Measurements in the street frame."""
    # The reflective bay behind the diagonal retail frontage reads through the gap
    # between the long east wing and the cut-back western slab in both SJ views.
    for start, width, y, depth, floors, material in (
        (74., 34., 59., 22., 15, "curtain_blue"),
        (108., 22., 57., 22., 14, "tower_glass"),
        (130., 18., 50.5, 22., 16, "tower_charcoal"),
    ):
        height = floors * 3.72
        face = s10.child((start, y, .15))
        face.box((width/2,depth/2,height/2),(width,depth,height),p[material])
        n = round(width/1.64)
        for i in range(n+1):
            x = width*i/n
            strong = i%3 == 0
            face.box((x,-.14,height/2),(.60 if strong else .085,.54 if strong else .16,height),
                     p['tower_rib' if strong else 'alu_dark'])
        for i in range(floors):
            z = i*3.72
            face.box((width/2,-.07,z+.36),(width,.18,.72),p['tower_glass' if start < 130 else 'tower_charcoal'])
            face.box((width/2,-.11,z+2.92),(width,.12,.085),p['alu_dark'])
            if start >= 130:
                for j in range(n):
                    face.box((width*(j+.5)/n,-.045,z+1.9),(.96,.12,1.72),p['shuma_glass'])
        # Side returns of the punched-window dark slab, most legible from Offset.
        if start >= 130:
            for z in range(floors):
                for j in range(8):
                    face.box((-.08,1.5+2.7*j,z*3.72+1.9),(.17,1.21,1.84),p['shuma_glass'])
            for i in range(7):
                face.box((width*i/6,.05,height+1.65),(.42,.45,3.30),p['tower_rib'])
            face.box((width/2,.05,height+3.18),(width+.24,.5,.64),p['tower_rib'])
    # Horizontal transoms, narrow metal reveals and a return at the parking exit.
    diagonal = s10.child((56.,21.5,0.), math.atan2(11.5,18.))
    for wall,length,bays in ((diagonal,math.hypot(18.,11.5),6),(s10.child((74.,33.,0.)),78.,13)):
        pitch=length/bays
        for i in range(bays):
            x=(i+.5)*pitch
            for z in (6.96,11.06,15.24):
                wall.box((x,-.185,z),(pitch-.64,.105,.085),p['alu_dark'])
            for z in (5.1,9.22,13.45,17.23):
                wall.box((i*pitch,-.353,z),(.77,.038,.038),p['stone_seam'])
    # Glazed corner of the two-storey bank lobby, with recessed slab edges.
    for z in (5.05,9.2,13.35):
        for x in (17.9,18.9,19.9,20.9):
            diagonal.box((x,-.39,z+1.62),(.98,.075,3.17),p["curtain_blue"])
            diagonal.box((x-.48,-.46,z+1.62),(.043,.08,3.22),p["alu_dark"])
        diagonal.box((19.4,-.42,z-.13),(4.0,.20,.24),p["alu_dark"])
    # Back of the guard post and overhead threshold with narrow supports.
    kiosk=s10.child((66.8,23.2,.15))
    kiosk.box((0.,-1.22,1.52),(1.92,.16,1.24),p['curtain_blue'])
    kiosk.box((0.,-1.42,2.29),(2.54,.88,.15),p['alu_silver'])
    for x in (-.87,0.,.87):
        kiosk.box((x,-1.34,1.52),(.055,.08,1.24),p['alu_dark'])
    for x in (63.95,73.7):
        s10.box((x,16.12,.8),(.095,.095,1.48),p['iron_fence'])
    for x in (73.4,74.2):
        s10.box((x,16.72,.97),(.04,.05,.89),p['alu_silver'])
    for i in range(7):
        s10.box((72.8+.32*i,16.69,1.21),(.16,.05,.085),p['sign_white'])


def build_landmark(ir, root) -> None:
    ox, oy, _ = ORIGIN
    p = landmark_palette(ir)
    _, _, road_union, _ = build_road_corridors()
    road_avoid = road_union.buffer(0.35)
    fence_avoid = road_union.buffer(3.35)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    # 1. Stepped Dark-Granite Commercial Podium, Skybridges, Refined Shopfronts & Plinth-Separated Flagpoles
    _build_huihuang_podium_and_forecourt(s10, p)

    # 2. Huihuang International Stepped Dark-Granite High-Rise Towers with Vertical Pilasters & Mullions
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13866.30, 15648.87), (-13862.99, 15631.17), (-13817.94, 15643.44), (-13820.57, 15662.23), (-13862.54, 15656.79)],
        z_base=18.0, z_step=53.0, z_top=72.5, n_lower=10, n_upper=5, curtain_style=False,
    )
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13861.05, 15683.45), (-13850.71, 15676.25), (-13843.94, 15685.33), (-13831.22, 15675.29),
         (-13810.98, 15701.70), (-13824.67, 15711.09), (-13817.11, 15721.29), (-13826.28, 15727.02)],
        z_base=18.0, z_step=55.5, z_top=74.5, n_lower=11, n_upper=5, curtain_style=True,
    )
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13795.71, 15725.74), (-13790.78, 15707.50), (-13741.27, 15720.85), (-13746.79, 15740.41), (-13786.05, 15736.96)],
        z_base=0.15, z_step=61.0, z_top=77., n_lower=16, n_upper=4, curtain_style=True,
    )
    _build_east_stepped_slab_tower(s10, p)
    _glass_corner(s10,p)

    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13701.76, 15701.63), (-13693.24, 15685.84), (-13650.12, 15699.18), (-13653.41, 15709.20), (-13671.39, 15720.27)],
        z_base=14.0, z_step=46.0, z_top=63.0, n_lower=9, n_upper=5, curtain_style=True,
    )
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13964.52, 15636.67), (-13944.14, 15634.62), (-13924.40, 15696.33), (-13878.41, 15763.83), (-13894.32, 15783.60), (-13950.0, 15710.0)],
        z_base=8.0, z_step=25.5, z_top=36.0, n_lower=5, n_upper=3, curtain_style=False,
    )

    # 3. Shangdi 9th St × Chuangye North Rd T-Junction Landmarks (`融科融智`, `数码科技广场` SE corner, `京蒙高科`)!
    _build_shangdi_9th_t_junction_landmarks(root, p, road_avoid)

    # 4. Diversified Campus & Office Blocks around 8th/9th/10th St (`数码科技广场 w366766942` handled above!)
    osm_campus_blocks = (
        ([(-13827.8, 15535.3), (-13761.3, 15320.3), (-13700.6, 15338.9), (-13728.1, 15427.7), (-13741.2, 15470.2), (-13767.1, 15553.9)], 8, "grid_modern"),
        ([(-13521.1, 15497.8), (-13519.0, 15491.5), (-13483.0, 15475.9), (-13438.0, 15492.4), (-13449.8, 15523.1)], 14, "grid_modern"),
        ([(-13493.3, 15431.9), (-13487.0, 15416.0), (-13424.7, 15438.0), (-13425.6, 15445.5), (-13448.6, 15457.5)], 14, "grid_modern"),
        ([(-13922.0, 15397.9), (-13907.9, 15348.3), (-13896.0, 15351.7), (-13910.1, 15401.3)], 6, "warm_pilaster"),
        ([(-13478.1, 15045.7), (-13466.0, 15019.4), (-13408.9, 15045.3), (-13420.9, 15071.6)], 7, "warm_pilaster"),
        ([(-13410.0, 15072.4), (-13385.6, 15020.4), (-13361.7, 15031.6), (-13386.1, 15083.5)], 6, "curtain_tech"),
        ([(-13336.7, 15100.9), (-13328.0, 15081.0), (-13291.8, 15085.8), (-13285.4, 15051.4), (-13250.6, 15065.8), (-13267.1, 15114.3), (-13276.7, 15128.5)], 8, "curtain_tech"),
        ([(-13270.7, 15021.8), (-13258.4, 14992.3), (-13221.9, 15007.3), (-13234.2, 15036.9)], 9, "warm_pilaster"),
        ([(-13603.9, 14984.4), (-13593.4, 14960.8), (-13538.6, 14985.5), (-13549.4, 15009.8), (-13563.5, 15003.7), (-13590.7, 14988.1)], 9, "curtain_tech"),
        ([(-13550.7, 15278.6), (-13478.7, 15118.0), (-13437.2, 15136.9), (-13395.7, 15155.9), (-13467.0, 15315.8), (-13497.8, 15302.1)], 4, "brick_campus"),
        ([(-13589.3, 15262.0), (-13566.4, 15215.2), (-13554.4, 15221.2), (-13577.3, 15268.0)], 4, "warm_pilaster"),
        ([(-13562.8, 15210.1), (-13545.7, 15173.9), (-13533.7, 15180.4), (-13550.9, 15216.1)], 4, "warm_pilaster"),
        ([(-13752.1, 15210.1), (-13673.1, 15030.5), (-13607.3, 15059.4), (-13688.8, 15238.4)], 4, "brick_campus"),
        ([(-13779.0, 15016.9), (-13766.3, 14988.6), (-13702.2, 15018.4), (-13714.6, 15045.5)], 4, "warm_pilaster"),
        ([(-13845.5, 15167.4), (-13783.4, 15029.3), (-13719.6, 15059.1), (-13780.2, 15196.0)], 4, "brick_campus"),
        ([(-13429.3, 15324.8), (-13386.8, 15227.6), (-13375.4, 15233.0), (-13417.1, 15330.1)], 6, "curtain_tech"),
        ([(-13386.9, 15342.0), (-13355.5, 15269.6), (-13342.1, 15276.1), (-13373.5, 15347.6)], 6, "curtain_tech"),
    )
    for b_pts, b_fl, b_style in osm_campus_blocks:
        _build_campus_office_block(root, p, b_pts, b_fl, b_style, road_avoid)

    _lobby_canopy_world(root, p, -13472.0, 15032.5, 246.5, "上地国际创业园 C座", width=6.6)
    _lobby_canopy_world(root, p, -13448.0, 15059.2, 336.2, "创业园 C座 北门", width=6.2)

    # 5. UNBROKEN South-of-9th-St `融科融智` Campus Fence (`南侧融科融智围栏不断开`, `gate_gap=None`!) + 8th St Walls
    # Note: reversing vertex order so `nx, ny` (+left) points SOUTH into the `融科融智` campus garden!
    _masonry_iron_fence_world(
        root, p,
        [(-13376.0, 15372.6), (-13490.0, 15336.9), (-13616.0, 15297.6)],
        fence_avoid,
        gate_gap=None,
    )

    _masonry_iron_fence_world(
        root, p,
        [(-13588.0, 15019.0), (-13514.0, 15052.8), (-13395.0, 15106.5)],
        road_union.buffer(3.65),
        gate_gap=(67.5, 79.5),
    )
    _campus_gatehouse_world(root, p, -13447.8, 15085.5, 156.2, "上地创业园北院")

    for side_pts in (
        [(-13473.6, 15001.2), (-13485.0, 15027.0)],
        [(-13516.2, 15001.2), (-13529.0, 15030.2)],
    ):
        _masonry_iron_fence_world(root, p, side_pts, road_union.buffer(3.65))

    _street_sign_world(root, p, -13510.8, 15052.2, 156.5, "上地八街 单行→", "←西 东→ 创业路/上地东路", p["sign_blue"])
    _street_sign_world(root, p, -13493.8, 15043.8, 156.5, "信息路 终点", "右转上地八街 →", p["sign_green"])
    _street_sign_world(root, p, -13521.6, 15006.5, 336.6, "信息路", "上地七街 / 上地五街 ↓", p["sign_green"])
    _street_sign_world(root, p, -13883.8, 15584.5, 343.0, "信息北路 单行↓", "仅准南行至上地九街", p["sign_blue"])
    _street_sign_world(root, p, -13618.2, 15656.5, 339.0, "创业北路 单行↓", "南行至上地九街丁字口", p["sign_blue"])

    # 6. Opposite-Side (10th St South) Campus Plinth, Wrought-Iron Fence, Evergreen Hedge & Blue Vaulted Bike Shelter
    for sf0, sf1 in ((8.0, 115.5), (131.5, 232.0)):
        flen = sf1 - sf0
        fmid = 0.5 * (sf0 + sf1)
        s10.box((fmid, -16.15, 0.34), (flen, 0.36, 0.42), p["stone_light"])
        s10.box((fmid, -16.75, 0.62), (flen - 0.4, 0.85, 0.96), p["hedge_dark"])
        s10.box((fmid, -16.15, 1.56), (flen, 0.06, 0.06), p["iron_fence"])
        n_sp = max(3, int(round(flen / 4.8)))
        for ks_p in range(n_sp + 1):
            xsp = sf0 + ks_p * (flen / n_sp)
            s10.box((xsp, -16.15, 0.92), (0.42, 0.42, 1.58), p["stone_mid"])
            if ks_p < n_sp:
                for kr_s in range(1, 7):
                    s10.box((xsp + kr_s * ((flen / n_sp) / 7.0), -16.15, 1.04), (0.04, 0.04, 1.02), p["iron_fence"])

    arch_pts = []
    n_arc = 10
    for ka in range(n_arc + 1):
        th = math.pi * (0.12 + 0.76 * ka / n_arc)
        arch_pts.append((-15.0 + 1.55 * math.cos(th), 2.15 + 0.72 * math.sin(th)))
    for ka in range(n_arc):
        y0_a, z0_a = arch_pts[ka]
        y1_a, z1_a = arch_pts[ka + 1]
        s10.quad((74.0, y0_a, z0_a), (98.0, y0_a, z0_a), (98.0, y1_a, z1_a), (74.0, y1_a, z1_a), p["shed_blue"])
        s10.quad((74.0, y1_a, z1_a + 0.05), (98.0, y1_a, z1_a + 0.05), (98.0, y0_a, z0_a + 0.05), (74.0, y0_a, z0_a + 0.05), p["shed_blue"])
    for kp_sh in range(6):
        xs_p = 74.5 + kp_sh * 4.6
        s10.cylinder((xs_p, -13.62, 0.15), (xs_p, -13.62, 2.40), 0.055, p["iron_fence"], 8)
        s10.cylinder((xs_p, -16.38, 0.15), (xs_p, -16.38, 2.40), 0.055, p["iron_fence"], 8)
        s10.box((xs_p, -15.0, 2.40), (0.07, 2.78, 0.07), p["iron_fence"])
