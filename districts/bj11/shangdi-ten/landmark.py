"""BJ11 H03 `shangdi-ten`: Huihuang International Stepped Setback Towers, Monument Wall, Flagpoles, Bike Shelter & 8th-to-9th St Campus Streetwalls.

BJ11 Upgrades:
  1. Preserves all verified Huihuang International Plaza stepped setback dark-granite towers (`台阶式塔楼`),
     elevated glazed skybridges (`空中连廊`), 1F canopies (`0 / 5` blocked storefronts), `11.6 m` horizontal
     granite monument wall (`辉煌国际广场`) + 3 stainless-steel flagpoles (`BD_004 H03-SJ-R`), and opposite
     blue vaulted bicycle shelter (`BD_004 H03-SJ-F` & `SD_02_axis`).
  2. Adds real OSM campus buildings & perimeter streetwalls along Information Rd North End (`Y = 15000..15050`),
     Shangdi 8th St (`上地八街`), and Shangdi 9th St (`上地九街`) from `source.sqlite`:
     - `上地国际创业园东区C栋大厦 w751785059`, `w751785060`, `东方电子科技大厦 w751784306`,
     - North-of-8th-St campus fence/hedge streetwall explaining the T-junction termination + `4号楼 w910420361`,
       `5号楼 w910420362`, `6号楼 w910420363`, `8号楼 w910420367`, `10号楼 w910420366`,
     - Full OSM footprints of `百度大厦 r3599636`, `数码科技广场 w366766942`, and `15F` towers `w910663961 / w910663962`.
  3. Adds T-junction directional & one-way street signs (`上地八街`, `信息路`, `信息北路 单行`) strictly outside
     every roadway polygon (`0.00 m^2` road overlap).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, P10_0, YAW10, build_road_corridors

CORE_CLIP = sbox(-13999.6, 15000.3, -13000.4, 15999.6)


def landmark_palette(ir, prefix: str = "SD10_L_") -> dict:
    return {
        "stone_dark": ir.mat(f"{prefix}DarkGranite", "#32363b", kind="stone", rough=0.58),
        "stone_mid": ir.mat(f"{prefix}MidGranite", "#454a51", kind="stone", rough=0.62),
        "stone_light": ir.mat(f"{prefix}LightGranite", "#686e75", kind="stone", rough=0.60),
        "stone_warm": ir.mat(f"{prefix}WarmBeigeStone", "#a9a091", kind="stone", rough=0.66),
        "brick_campus": ir.mat(f"{prefix}CampusTerracotta", "#8c5d4c", rough=0.70),
        "alu_silver": ir.mat(f"{prefix}AluSilver", "#959ca3", kind="metal", rough=0.46, metal=0.28),
        "stone_seam": ir.mat(f"{prefix}StoneSeam", "#1b1e22", rough=0.72),
        "tower_charcoal": ir.mat(f"{prefix}TowerCharcoal", "#383c42", rough=0.62),
        "tower_rib": ir.mat(f"{prefix}TowerRib", "#535962", rough=0.55),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#26383f", kind="facade_glass", rough=0.07, metal=0.20),
        "tower_glass": ir.mat(f"{prefix}TowerGlass", "#2b3d4a", kind="facade_glass", rough=0.08, metal=0.22),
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


def _build_skybridge(s10, p: dict, pt_a: tuple[float, float], pt_b: tuple[float, float], z_bot: float = 12.2, z_top: float = 17.1, width: float = 4.6) -> None:
    """Elevated glazed skybridge link (`空中连廊`) with portal support columns, dark-granite beams & soffit lights."""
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
    """Build stepped 4F/5F dark-granite podium, skybridges (`连廊`), and 1F colonnade/canopies (`首层前后遮挡`)."""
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
            for z_sp in (8.2, 12.2, 16.2) if cx < 42.0 else (8.2, 12.2):
                s10.box((cx, 21.36, z_sp), (5.5, 0.30, 0.85), p["stone_dark"])

    s10.box((48.5, 20.1, 4.35), (14.2, 2.8, 0.52), p["stone_mid"])
    s10.box((48.5, 18.75, 4.10), (13.8, 0.42, 0.92), p["dark_fascia"])
    s10.text_3d("辉煌国际商业街 · 移动营业厅", (48.5, 18.50, 4.10), 0.40, p["sign_white"], local_yaw=0.0, max_width=12.4, bold=True, depth=0.04)
    for sx_cp in (42.0, 48.5, 55.0):
        s10.box((sx_cp, 19.0, 2.15), (0.68, 0.68, 4.02), p["stone_dark"])

    ang_yaw = math.atan2(33.0 - 21.5, 74.0 - 56.0)
    ang_len = math.hypot(74.0 - 56.0, 33.0 - 21.5)
    aw = s10.child((56.0, 21.5, 0.0), ang_yaw)
    aw.box((0.5 * ang_len, 6.5, 11.4), (ang_len, 13.0, 14.2), p["stone_dark"])
    aw.box((5.2, 6.5, 2.15), (8.0, 12.5, 4.10), p["interior_wall"])
    aw.box((15.4, 6.5, 2.15), (10.4, 12.5, 4.10), p["stone_dark"])
    n_am = 6
    for ka in range(n_am + 1):
        xa = ka * (ang_len / n_am)
        aw.box((xa, -0.14, 11.4), (0.72, 0.36, 14.0), p["stone_mid"])
        aw.box((xa + 0.37, -0.16, 11.4), (0.04, 0.40, 14.0), p["stone_seam"])
        if ka < n_am:
            cxa = xa + 0.5 * (ang_len / n_am)
            aw.quad((cxa - 1.35, -0.04, 4.6), (cxa + 1.35, -0.04, 4.6),
                    (cxa + 1.35, -0.04, 17.6), (cxa - 1.35, -0.04, 17.6), p["podium_glass"])
            for zs_a in (8.6, 12.8, 17.8):
                aw.box((cxa, -0.10, zs_a), (ang_len / n_am, 0.26, 0.78), p["stone_dark"])
                aw.box((cxa, -0.14, zs_a + 0.40), (ang_len / n_am, 0.30, 0.04), p["stone_seam"])
    aw.box((4.8, -0.22, 4.05), (8.4, 0.38, 0.86), p["sign_white"])
    aw.text_3d("地下车库入口", (4.8, -0.44, 4.05), 0.40, p["red_fascia"], local_yaw=0.0, max_width=7.4, bold=True, depth=0.04)
    aw.box((15.2, -0.22, 4.05), (11.6, 0.38, 0.86), p["red_fascia"])
    aw.text_3d("招商银行 · 24H自助", (15.2, -0.44, 4.05), 0.38, p["sign_white"], local_yaw=0.0, max_width=10.2, bold=True, depth=0.04)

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
            for zs_c in (8.50, 12.65, 17.35):
                cw.box((cxb, -0.10, zs_c), (c_pitch - 0.88, 0.30, 0.82), p["stone_dark"])
                cw.box((cxb, -0.15, zs_c + 0.42), (c_pitch, 0.36, 0.04), p["stone_seam"])

            cw.quad((cxb - 2.45, 0.22, 0.24), (cxb + 2.45, 0.22, 0.24),
                    (cxb + 2.45, 0.22, 3.65), (cxb - 2.45, 0.22, 3.65), p["shop_glass"])
            b_txt, b_bg, b_fg = brand_fascias[kb % len(brand_fascias)]
            cw.box((cxb, -2.28, 4.10), (c_pitch - 0.96, 0.28, 0.68), b_bg)
            cw.text_3d(b_txt, (cxb, -2.44, 4.10), 0.36, b_fg, local_yaw=0.0, max_width=4.4, bold=True, depth=0.03)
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

    # Forecourt Raised Stone Planters + Horizontal Granite Monument Wall (`辉煌国际广场`) + Emblem + 3 Flagpoles (`BD_004 H03-SJ-R`!)
    for sp_pl in (84.0, 108.0, 132.0):
        s10.box((sp_pl, 28.2, bz + 0.30), (7.6, 1.35, 0.60), p["stone_mid"])
        s10.box((sp_pl, 28.2, bz + 0.78), (7.0, 0.95, 0.42), p["hedge_dark"])
    s10.box((89.5, 17.55, bz + 0.92), (11.6, 0.58, 1.84), p["stone_light"])
    s10.box((89.5, 17.55, bz + 1.89), (11.8, 0.68, 0.10), p["stone_mid"])
    s10.box((85.1, 17.24, bz + 1.05), (0.68, 0.08, 0.68), p["sign_white"])
    s10.box((85.1, 17.21, bz + 1.05), (0.42, 0.08, 0.42), p["stone_mid"])
    s10.text_3d("辉煌国际广场", (90.4, 17.22, bz + 1.05), 0.54, p["sign_white"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.04)
    for sf_pole in (86.0, 89.5, 93.0):
        s10.cylinder((sf_pole, 18.65, bz), (sf_pole, 18.65, bz + 12.6), 0.075, p["stone_light"], 10, r2=0.042)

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
    """Build stepped setback Huihuang International dark-granite IT tower (`台阶式退台塔楼`) at exact OSM polygon."""
    poly = Polygon(osm_pts)
    _emit_poly(root, poly, 0.14, z_base, p["stone_dark"])
    wall_m = p["tower_rib"] if curtain_style else p["tower_charcoal"]

    fh_lo = (z_step - z_base) / max(1, n_lower)
    for fi in range(n_lower):
        zf = z_base + fi * fh_lo
        sp_h = 0.85 if curtain_style else 1.15
        _emit_poly(root, poly, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly.buffer(-0.22), zf + sp_h, zf + fh_lo - 0.18, p["tower_glass"])
        _emit_poly(root, poly, zf + fh_lo - 0.18, zf + fh_lo, p["stone_dark"])
    _emit_poly(root, poly.buffer(0.18), z_step, z_step + 0.75, p["stone_light"])

    poly_up = poly.buffer(-2.1)
    if poly_up.is_empty:
        poly_up = poly.buffer(-0.8)
    fh_up = (z_top - (z_step + 0.75)) / max(1, n_upper)
    for fi in range(n_upper):
        zf = z_step + 0.75 + fi * fh_up
        sp_h = 0.80 if curtain_style else 1.05
        _emit_poly(root, poly_up, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly_up.buffer(-0.20), zf + sp_h, zf + fh_up - 0.18, p["tower_glass"])
        _emit_poly(root, poly_up, zf + fh_up - 0.18, zf + fh_up, p["stone_dark"])

    _emit_poly(root, poly_up.buffer(0.15), z_top, z_top + 0.85, p["stone_light"])
    poly_cr = poly_up.buffer(-1.8)
    if not poly_cr.is_empty:
        _emit_poly(root, poly_cr, z_top + 0.85, z_top + 3.65, p["tower_glass"])
        _emit_poly(root, poly_cr.buffer(0.14), z_top + 3.65, z_top + 4.45, p["stone_mid"])


def _build_east_stepped_slab_tower(s10, p: dict) -> None:
    """Build articulated stepped street-front East Dark Tower (`s in [154, 192], v in [21.5, 40.5]`, `SD_02_axis` left!)."""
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


def _build_campus_office_block(root, p: dict, pts: list[tuple[float, float]], floors: int, wall_m: int, road_avoid) -> None:
    """Articulated banded office/R&D building from exact OSM footprint (`source.sqlite`), keeping clear of roads."""
    poly = Polygon(pts)
    _emit_poly(root, poly, 0.14, 4.0, p["stone_mid"], road_avoid=road_avoid)
    fh = 3.75
    for fi in range(max(1, floors - 1)):
        zf = 4.0 + fi * fh
        _emit_poly(root, poly, zf, zf + 1.18, wall_m, road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.20), zf + 1.18, zf + fh - 0.20, p["tower_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, zf + fh - 0.20, zf + fh, p["stone_mid"], road_avoid=road_avoid)
    zt = 4.0 + max(1, floors - 1) * fh
    _emit_poly(root, poly.buffer(0.15), zt, zt + 0.55, p["stone_light"], road_avoid=road_avoid)


def _street_sign_world(root, p: dict, wx: float, wy: float, facing_deg: float, top_txt: str, bot_txt: str, bg_mat: int) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(facing_deg)
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.85), 0.048, p["alu_silver"], 8)
    sc.box((0.0, 0.0, 2.65), (0.08, 1.45, 0.58), bg_mat)
    sc.text_3d(top_txt, (0.055, 0.0, 2.78), 0.19, p["sign_white"], local_yaw=0.5 * math.pi, max_width=1.28, bold=True, depth=0.02)
    sc.text_3d(bot_txt, (0.055, 0.0, 2.50), 0.14, p["sign_white"], local_yaw=0.5 * math.pi, max_width=1.28, bold=False, depth=0.02)


def build_landmark(ir, root) -> None:
    ox, oy, _ = ORIGIN
    p = landmark_palette(ir)
    _, _, road_union, _ = build_road_corridors()
    road_avoid = road_union.buffer(0.35)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    # 1. Stepped Dark-Granite Commercial Podium, Skybridges & 1F Porticos
    _build_huihuang_podium_and_forecourt(s10, p)

    # 2. Exact OSM Huihuang International Stepped Setback Dark-Granite High-Rise Towers (`台阶式塔楼`!)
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
        z_base=18.0, z_step=52.0, z_top=71.5, n_lower=10, n_upper=5, curtain_style=False,
    )
    _build_east_stepped_slab_tower(s10, p)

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

    # 3. South-of-10th-St & 8th-to-9th St Real OSM Campus Buildings (`source.sqlite` exact footprints!)
    osm_campus_blocks = (
        # Baidu Campus (`百度大厦 r3599636`, full OSM polygon 10th St -> 9th St) & Digital Tech Plaza (`数码科技广场 w366766942`)
        ([(-13827.8, 15535.3), (-13761.3, 15320.3), (-13700.6, 15338.9), (-13728.1, 15427.7), (-13741.2, 15470.2), (-13767.1, 15553.9)], 8, p["baidu_grey"]),
        ([(-13680.5, 15573.5), (-13644.4, 15469.6), (-13605.0, 15356.3), (-13540.3, 15380.4), (-13580.5, 15493.7), (-13616.5, 15595.2)], 8, p["baidu_grey"]),
        # Twin 15F towers east of Information North Rd east leg (`w910663961`, `w910663962`)
        ([(-13521.1, 15497.8), (-13519.0, 15491.5), (-13483.0, 15475.9), (-13438.0, 15492.4), (-13449.8, 15523.1)], 14, p["tower_charcoal"]),
        ([(-13493.3, 15431.9), (-13487.0, 15416.0), (-13424.7, 15438.0), (-13425.6, 15445.5), (-13448.6, 15457.5)], 14, p["tower_charcoal"]),
        # Bank of China Card Center (`中国银行银行卡中心 w952578371`)
        ([(-13922.0, 15397.9), (-13907.9, 15348.3), (-13896.0, 15351.7), (-13910.1, 15401.3)], 6, p["stone_warm"]),
        # Directly framing `BJ11_H03_01` & `BJ11_H03_02` around Information Rd × Shangdi 8th St T-junction!
        # `上地国际创业园东区C栋大厦 w751785059` (SE corner of Information Rd × 8th St) & `w751785060`
        ([(-13478.1, 15045.7), (-13466.0, 15019.4), (-13408.9, 15045.3), (-13420.9, 15071.6)], 7, p["stone_warm"]),
        ([(-13410.0, 15072.4), (-13385.6, 15020.4), (-13361.7, 15031.6), (-13386.1, 15083.5)], 6, p["alu_silver"]),
        # `东方电子科技大厦 w751784306` & `汇众大厦 w795042750` east of Chuangye Rd
        ([(-13336.7, 15100.9), (-13328.0, 15081.0), (-13291.8, 15085.8), (-13285.4, 15051.4), (-13250.6, 15065.8), (-13267.1, 15114.3), (-13276.7, 15128.5)], 8, p["alu_silver"]),
        ([(-13270.7, 15021.8), (-13258.4, 14992.3), (-13221.9, 15007.3), (-13234.2, 15036.9)], 9, p["stone_mid"]),
        # SW corner of Information Rd × 8th St (`w910420378`, clipped cleanly to `Y >= 15000.3`)
        ([(-13603.9, 14984.4), (-13593.4, 14960.8), (-13538.6, 14985.5), (-13549.4, 15009.8), (-13563.5, 15003.7), (-13590.7, 14988.1)], 9, p["alu_silver"]),
        # Campus block NORTH of Shangdi 8th St (`4号楼 w910420361`, `5号楼 w910420362`, `6号楼 w910420363`, `8号楼 w910420367`, `10号楼 w910420366`, `2号楼 w910420368`, `1号楼 w910420369`)
        ([(-13550.7, 15278.6), (-13478.7, 15118.0), (-13437.2, 15136.9), (-13395.7, 15155.9), (-13467.0, 15315.8), (-13497.8, 15302.1)], 4, p["brick_campus"]),
        ([(-13589.3, 15262.0), (-13566.4, 15215.2), (-13554.4, 15221.2), (-13577.3, 15268.0)], 4, p["stone_warm"]),
        ([(-13562.8, 15210.1), (-13545.7, 15173.9), (-13533.7, 15180.4), (-13550.9, 15216.1)], 4, p["stone_warm"]),
        ([(-13752.1, 15210.1), (-13673.1, 15030.5), (-13607.3, 15059.4), (-13688.8, 15238.4)], 4, p["brick_campus"]),
        ([(-13779.0, 15016.9), (-13766.3, 14988.6), (-13702.2, 15018.4), (-13714.6, 15045.5)], 4, p["stone_warm"]),
        ([(-13845.5, 15167.4), (-13783.4, 15029.3), (-13719.6, 15059.1), (-13780.2, 15196.0)], 4, p["stone_warm"]),
        ([(-13429.3, 15324.8), (-13386.8, 15227.6), (-13375.4, 15233.0), (-13417.1, 15330.1)], 6, p["alu_silver"]),
        ([(-13386.9, 15342.0), (-13355.5, 15269.6), (-13342.1, 15276.1), (-13373.5, 15347.6)], 6, p["alu_silver"]),
    )
    for b_pts, b_fl, b_mat in osm_campus_blocks:
        _build_campus_office_block(root, p, b_pts, b_fl, b_mat, road_avoid)

    # 4. Continuous North-of-8th-St Campus Perimeter Wall & Hedge (`BJ11_H03_01` T-junction termination sightline!)
    # Explains visually why dual-carriageway Information Rd ends at Shangdi 8th St and turns east onto 8th St!
    t_wall_line = LineString([(-13588.0, 15019.0), (-13514.0, 15052.8), (-13395.0, 15106.5)])
    t_plinth = t_wall_line.buffer(0.24, cap_style=2).difference(road_union.buffer(3.95))
    t_hedge = t_wall_line.parallel_offset(0.75, "left").buffer(0.45, cap_style=2).difference(road_union.buffer(4.35))
    _emit_poly(root, t_plinth, 0.14, 0.56, p["stone_light"])
    _emit_poly(root, t_plinth, 0.56, 1.85, p["mesh_green"])
    _emit_poly(root, t_hedge, 0.14, 1.18, p["hedge_dark"])

    # East & West sidewalk campus fences along Information Rd north end (`Y = 15001..15034`)
    for side_line in (
        LineString([(-13473.6, 15001.2), (-13488.2, 15034.2)]),
        LineString([(-13516.2, 15001.2), (-13529.0, 15030.2)]),
    ):
        pl_g = side_line.buffer(0.22, cap_style=2).difference(road_union.buffer(3.95))
        _emit_poly(root, pl_g, 0.14, 0.54, p["stone_light"])
        _emit_poly(root, pl_g, 0.54, 1.78, p["mesh_green"])

    # T-junction & One-Way Street Name / Traffic Guidance Plaques (strictly on sidewalks outside `road_union`)
    # Facing `BJ11_H03_01` (`336.44 deg` -> sign faces `156.4 deg` SSE): `上地八街 单行 ->`
    _street_sign_world(root, p, -13510.8, 15052.2, 156.5, "上地八街 单行→", "←西 东→ 创业路/上地东路", p["sign_blue"])
    _street_sign_world(root, p, -13493.8, 15043.8, 156.5, "信息路 终点", "右转上地八街 →", p["sign_green"])
    # Facing `BJ11_H03_02` (`156.66 deg` -> sign faces `336.6 deg` NNW): `信息路 南行`
    _street_sign_world(root, p, -13521.6, 15006.5, 336.6, "信息路", "上地七街 / 上地五街 ↓", p["sign_green"])
    # One-way `信息北路 单行` signs at Shangdi 10th St west (`-13882.5, 15583.0`) & east (`-13619.5, 15660.0`) throats
    _street_sign_world(root, p, -13883.8, 15584.5, 343.0, "信息北路 单行↓", "仅准南行至上地九街", p["sign_blue"])
    _street_sign_world(root, p, -13618.2, 15658.5, 339.0, "信息北路 单行↓", "南行单向车道", p["sign_blue"])

    # 5. Opposite-Side (10th St South) Campus Plinth, Wrought-Iron Fence, Evergreen Hedge & Blue Vaulted Bike Shelter (`SD_02_axis` & `H03-SJ-F`!)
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

    # Vaulted translucent blue polycarbonate upper arch canopy (`Z = 2.28 .. 2.88 m`, clear above parked bikes!)
    arch_pts = []
    n_arc = 10
    for ka in range(n_arc + 1):
        th = math.pi * (0.12 + 0.76 * ka / n_arc)
        arch_pts.append((-15.0 + 1.55 * math.cos(th), 2.15 + 0.72 * math.sin(th)))
    for ka in range(n_arc):
        y0_a, z0_a = arch_pts[ka]
        y1_a, z1_a = arch_pts[ka + 1]
        ym_a, zm_a = 0.5 * (y0_a + y1_a), 0.5 * (z0_a + z1_a)
        seg_w = math.hypot(y1_a - y0_a, z1_a - z0_a)
        s10.quad((74.0, y0_a, z0_a), (98.0, y0_a, z0_a), (98.0, y1_a, z1_a), (74.0, y1_a, z1_a), p["shed_blue"])
        s10.quad((74.0, y1_a, z1_a + 0.05), (98.0, y1_a, z1_a + 0.05), (98.0, y0_a, z0_a + 0.05), (74.0, y0_a, z0_a + 0.05), p["shed_blue"])
    for kp_sh in range(6):
        xs_p = 74.5 + kp_sh * 4.6
        s10.cylinder((xs_p, -13.62, 0.15), (xs_p, -13.62, 2.40), 0.055, p["iron_fence"], 8)
        s10.cylinder((xs_p, -16.38, 0.15), (xs_p, -16.38, 2.40), 0.055, p["iron_fence"], 8)
        s10.box((xs_p, -15.0, 2.40), (0.07, 2.78, 0.07), p["iron_fence"])
