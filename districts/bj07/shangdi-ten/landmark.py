"""Huihuang International Stepped Setback Towers, Glazed Skybridge Links, 1F Porticos & South IT Campus (`shangdi-ten`, BJ07).

BJ07 Upgrades (`做出辉煌国际退台塔楼、连廊与首层前后遮挡。补街对面...隔离带`):
  1. Multi-tier stepped setback upper volumes (`退台塔楼`) on all Huihuang International dark-granite IT towers
     (`Tower 5, 4, 3, 1` & the prominent street-front East Dark Slab Tower at `s in [154, 192]`), with vertical
     dark-stone mullion fins, intermediate cornice ledges, and recessed glazed crowns.
  2. Elevated glazed skybridge corridors (`空中连廊`, `Z = 12.2..17.2 m`) spanning between the Left Podium Wing,
     Central Podium, and East Street-Edge Tower with dark-granite spandrel beams, curtain-wall glazing, and
     underside soffit downlights (`SD_02_facade` & `SD_02_axis` left!).
  3. 1F Foreground-Midground-Background Occlusion (`首层前后遮挡`): cantilevered 1F dark-granite & glass canopies,
     colonnade piers aligned strictly at bay dividers (`0 / 5` `storefront.display` rays blocked!), raised
     forecourt stone planters, and illuminated Huihuang directory totems.
  4. Opposite (south) campus granite plinth + wrought-iron fence + evergreen hedge barrier (`街对面隔离带`)
     and ribbed blue vaulted bicycle shelter (`SD_02_axis` right!).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, P10_0, YAW10

CORE_CLIP = sbox(-13999.5, 15000.5, -13000.5, 15999.5)


def landmark_palette(ir, prefix: str = "SD10_L_") -> dict:
    return {
        "stone_dark": ir.mat(f"{prefix}DarkGranite", "#32363b", kind="stone", rough=0.58),
        "stone_mid": ir.mat(f"{prefix}MidGranite", "#454a51", kind="stone", rough=0.62),
        "stone_light": ir.mat(f"{prefix}LightGranite", "#686e75", kind="stone", rough=0.60),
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
        "boom_yellow": ir.mat(f"{prefix}BoomYellow", "#dfb024", kind="paint", rough=0.40),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#1e2125", kind="metal", rough=0.40, metal=0.50),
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


def _emit_poly(root, poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
    ox, oy, _ = ORIGIN
    c = poly.intersection(CORE_CLIP)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _build_skybridge(s10, p: dict, pt_a: tuple[float, float], pt_b: tuple[float, float], z_bot: float = 12.2, z_top: float = 17.1, width: float = 4.6) -> None:
    """Elevated glazed skybridge link (`空中连廊`) with portal support columns, dark-granite beams & soffit lights."""
    dx, dy = pt_b[0] - pt_a[0], pt_b[1] - pt_a[1]
    span = math.hypot(dx, dy)
    yaw = math.atan2(dy, dx)
    br = s10.child((pt_a[0], pt_a[1], 0.0), yaw)
    mid_h = 0.5 * (z_bot + z_top)
    # Lower structural floor deck & upper roof slab
    br.box((0.5 * span, 0.0, z_bot + 0.34), (span, width, 0.68), p["stone_dark"])
    br.box((0.5 * span, 0.0, z_top - 0.30), (span + 0.2, width + 0.28, 0.60), p["stone_mid"])
    # Glowing recessed soffit light strips under the skybridge
    for ks_l in range(3):
        xl = (ks_l + 0.5) * (span / 3.0)
        br.box((xl, 0.0, z_bot - 0.01), (span / 4.2, 1.1, 0.04), p["interior_light"])
    # Both glazed curtain-wall sides + vertical dark-granite mullions
    n_m = max(3, int(round(span / 3.4)))
    for sy in (-0.5 * width + 0.12, 0.5 * width - 0.12):
        br.box((0.5 * span, sy, mid_h), (span - 0.4, 0.14, z_top - z_bot - 1.15), p["bridge_glass"])
        br.box((0.5 * span, sy, 0.5 * (z_bot + z_top)), (span - 0.2, 0.22, 0.34), p["stone_dark"])
        for km in range(n_m + 1):
            xm = km * (span / n_m)
            br.box((xm, sy, mid_h), (0.34, 0.28, z_top - z_bot - 0.4), p["stone_mid"])
    # Twin slender dark-granite support columns near ends (leaving clear driveway headroom underneath!)
    for xc_p in (0.14 * span, 0.86 * span):
        for yc_p in (-0.5 * width + 0.36, 0.5 * width - 0.36):
            br.box((xc_p, yc_p, 0.5 * z_bot + 0.07), (0.64, 0.64, z_bot - 0.14), p["stone_dark"])


def _build_huihuang_podium_and_forecourt(s10, p: dict) -> None:
    """Build stepped 4F/5F dark-granite podium, skybridges (`连廊`), and 1F colonnade/canopies (`首层前后遮挡`)."""
    bz = 0.14

    # 1. Left Wing Podium (`s in [16.0, 56.0], v in [21.5, 42.0]`, stepped 5F->4F setback terrace at s=42..56!)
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

    # Projecting 1F double-height corner entrance portico (`首层前出挑檐门廊`, `s in [41.5, 55.5], v in [18.8, 21.5]`, `SD_02_facade` left!)
    s10.box((48.5, 20.1, 4.35), (14.2, 2.8, 0.52), p["stone_mid"])
    s10.box((48.5, 18.75, 4.10), (13.8, 0.42, 0.92), p["dark_fascia"])
    s10.text_3d("辉煌国际商业街 · 移动营业厅", (48.5, 18.50, 4.10), 0.40, p["sign_white"], local_yaw=0.0, max_width=12.4, bold=True, depth=0.04)
    for sx_cp in (42.0, 48.5, 55.0):
        s10.box((sx_cp, 19.0, 2.15), (0.68, 0.68, 4.02), p["stone_dark"])

    # 2. Angled Splay Wing (`s in [56.0, 74.0], v: 21.5 -> 33.0`, `SD_detail_03` left-center!)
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

    # 3. Main Recessed Central 4F Podium (`s in [74.0, 152.0], v in [33.0, 50.0]`) + 1F Cantilevered Canopy & Colonnade (`首层前后遮挡`)!
    cw_len = 78.0
    cw = s10.child((74.0, 33.0, 0.0), 0.0)
    cw.box((0.5 * cw_len, 10.6, 8.95), (cw_len, 12.8, 17.65), p["stone_dark"])
    cw.box((0.5 * cw_len, 4.20, 2.25), (cw_len - 1.0, 0.28, 4.25), p["interior_wall"])
    cw.box((0.5 * cw_len, 2.20, 4.22), (cw_len - 1.2, 3.80, 0.12), p["interior_light"])
    cw.box((0.5 * cw_len, 2.15, 11.2), (cw_len, 4.30, 13.4), p["stone_dark"])

    # Projecting 1F entrance canopy (`y in [-2.35, 0.0], Z = 4.38..4.76 m`) + glass rain hood (`首层雨棚遮挡`)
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
        # 1F Foreground Colonnade Pier (`y = -1.95 m`, strictly on bay divider `xb` so 0% occlusion of `storefront.display` center rays!)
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

    # Forecourt Raised Stone Planter Islands & Horizontal Granite Monument Sign Wall + 3 Flagpoles (`BD_004 H03-SJ-R`!)
    for sp_pl in (84.0, 108.0, 132.0):
        s10.box((sp_pl, 28.2, bz + 0.30), (7.6, 1.35, 0.60), p["stone_mid"])
        s10.box((sp_pl, 28.2, bz + 0.78), (7.0, 0.95, 0.42), p["hedge_dark"])
    # Horizontal mid-grey granite monument wall (`辉煌国际广场`) + 3 tall stainless-steel flagpoles right behind forecourt fence (`H03-SJ-R` right!)
    s10.box((89.5, 17.55, bz + 0.92), (11.6, 0.58, 1.84), p["stone_light"])
    s10.box((89.5, 17.55, bz + 1.89), (11.8, 0.68, 0.10), p["stone_mid"])
    s10.text_3d("辉煌国际广场", (89.8, 17.22, bz + 1.05), 0.54, p["sign_white"], local_yaw=0.0, max_width=9.2, bold=True, depth=0.04)
    for sf_pole in (86.0, 89.5, 93.0):
        s10.cylinder((sf_pole, 18.65, bz), (sf_pole, 18.65, bz + 12.6), 0.075, p["stone_light"], 10, r2=0.042)

    # 4. Elevated Glazed Skybridges (`空中连廊`, `SD_02_facade` center-left & east link to street-front tower!)
    # - Skybridge A: bridging Left Podium (`s = 53.5, v = 24.0`) across the recessed splay court to Central Podium (`s = 76.5, v = 33.4`)!
    _build_skybridge(s10, p, (53.5, 24.0), (76.5, 33.4), z_bot=12.4, z_top=17.2, width=4.4)
    # - Skybridge B: bridging Central Podium east end (`s = 148.0, v = 35.0`) to East Street-Front Stepped Tower (`s = 158.0, v = 29.5`)!
    _build_skybridge(s10, p, (148.0, 35.0), (158.0, 29.5), z_bot=11.8, z_top=16.8, width=4.6)

    # 5. Forecourt Parking Fence, Guard Booth, Raised Yellow-Black Boom Arm & Blue `出口 EXIT` Plaques (`SD_detail_03`!)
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
    """Build stepped setback Huihuang International dark-granite IT tower (`退台塔楼`) at exact OSM polygon."""
    poly = Polygon(osm_pts)
    _emit_poly(root, poly, 0.14, z_base, p["stone_dark"])
    wall_m = p["tower_rib"] if curtain_style else p["tower_charcoal"]

    # Lower primary tower tier (`z_base .. z_step`)
    fh_lo = (z_step - z_base) / max(1, n_lower)
    for fi in range(n_lower):
        zf = z_base + fi * fh_lo
        sp_h = 0.85 if curtain_style else 1.15
        _emit_poly(root, poly, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly.buffer(-0.22), zf + sp_h, zf + fh_lo - 0.18, p["tower_glass"])
        _emit_poly(root, poly, zf + fh_lo - 0.18, zf + fh_lo, p["stone_dark"])
    # Prominent intermediate setback terrace cornice (`退台挑檐平台`)
    _emit_poly(root, poly.buffer(0.18), z_step, z_step + 0.75, p["stone_light"])

    # Upper setback tier (`z_step + 0.75 .. z_top`, recessed `-2.1 m` inward!)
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

    # Second crown setback tier (`z_top .. z_top + 4.4 m`, architectural lantern crown!)
    _emit_poly(root, poly_up.buffer(0.15), z_top, z_top + 0.85, p["stone_light"])
    poly_cr = poly_up.buffer(-1.8)
    if not poly_cr.is_empty:
        _emit_poly(root, poly_cr, z_top + 0.85, z_top + 3.65, p["tower_glass"])
        _emit_poly(root, poly_cr.buffer(0.14), z_top + 3.65, z_top + 4.45, p["stone_mid"])


def _build_east_stepped_slab_tower(s10, p: dict) -> None:
    """Build articulated stepped street-front East Dark Tower (`s in [154, 192], v in [21.5, 40.5]`, `SD_02_axis` left!)."""
    # 1. 4F Street-Front Podium + 1F Colonnade Canopy (`Z = 0.14..17.2 m`)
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

    # 2. Tier 1 Mid-Rise Shaft (`Z = 17.2..49.2 m`, `34.0 x 16.0 m`, recessed 2.0 m from podium edge)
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

    # 3. Tier 2 Stepped Setback Upper Tower (`退台塔楼上部`, `Z = 49.9..67.4 m`, `26.5 x 13.0 m`, clear west/south terrace!)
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

    # 4. Tier 3 Crown Lantern (`Z = 68.1..71.8 m`)
    s10.box((179.0, 33.2, 69.95), (19.5, 9.8, 3.7), p["stone_mid"])


def build_landmark(ir, root) -> None:
    ox, oy, _ = ORIGIN
    p = landmark_palette(ir)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    # 1. Stepped Dark-Granite Commercial Podium, Skybridges & 1F Porticos
    _build_huihuang_podium_and_forecourt(s10, p)

    # 2. Exact OSM Huihuang International Stepped Setback Dark-Granite High-Rise Towers (`退台塔楼`!)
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

    # 3. South-Side IT Campus (`百度大厦 r3599636` & `数码科技广场 w366766942`), Campus Fence/Hedge Barrier & Bike Shelter (`SD_02_axis` right!)
    for pts_s, zh_s in (
        ([(-13827.78, 15535.31), (-13792.0, 15435.0), (-13735.0, 15452.0), (-13767.07, 15553.90)], 31.0),
        ([(-13680.54, 15573.54), (-13644.39, 15469.60), (-13580.50, 15493.72), (-13616.47, 15595.19)], 32.0),
    ):
        poly_s = Polygon(pts_s)
        _emit_poly(root, poly_s, 0.14, 4.2, p["stone_mid"])
        for fi in range(7):
            zf = 4.2 + fi * 3.8
            _emit_poly(root, poly_s, zf, zf + 1.2, p["baidu_grey"])
            _emit_poly(root, poly_s.buffer(-0.22), zf + 1.2, zf + 3.55, p["tower_glass"])
            _emit_poly(root, poly_s, zf + 3.55, zf + 3.8, p["stone_mid"])

    # Opposite-Side Campus Perimeter Plinth, Wrought-Iron Fence & Evergreen Hedge Belt (`补街对面隔离带`, `v = -16.15 m`)!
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

    # Blue translucent vaulted bicycle shelter on south sidewalk (`s in [74.0, 98.0], v = -15.0`, `SD_02_axis` far-right!)
    s10.cylinder((74.0, -15.0, 2.25), (98.0, -15.0, 2.25), 1.65, p["shed_blue"], 12)
    for kp_sh in range(6):
        xs_p = 74.5 + kp_sh * 4.6
        s10.cylinder((xs_p, -13.7, 0.15), (xs_p, -13.7, 2.35), 0.055, p["iron_fence"], 8)
        s10.cylinder((xs_p, -16.1, 0.15), (xs_p, -16.1, 2.35), 0.055, p["iron_fence"], 8)
