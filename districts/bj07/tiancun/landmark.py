"""Tiancun Rd Articulated North & South Retail Podiums and Fenestrated Residential Blocks (`tiancun`, BJ07).

BJ07 Upgrades (`改善右侧空白体块。保留京粮广场北邻格提案，原站位朝向矛盾单列，不靠移楼解决`):
  1. Fix the BJ06 hidden-window extrusion defect on ALL south-side & west-side residential blocks (the right
     half of `Main` and `Offset`!): replace full-height opaque concrete blocks with true per-floor spandrel +
     recessed dark glazing + cornice slabs, add projecting glazed balcony bays & vertical terracotta stair-core
     strips, and build **1F-2F south-side street-front neighborhood retail podiums** (`物美便利 / 同仁堂药店 /
     家常菜 / 生鲜果蔬`, +2 `storefront.display` bays -> `6` total, `0 / 6` blocked!) directly framing the south
     sidewalk!
  2. Refine the north-side 2F retail podium (right side of `Ref_W21_facade`!) with rhythmic stone pilasters,
     recessed 2F ribbon windows alternating with aluminum louver grilles, and stepped blue accent trim.
  3. Keep `core` (`[-18, 1]`) 100% free of Jingliang Plaza (`w679644066` in `[-18, 2]`), never shifting the
     building or tampering with the registered camera.
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, TC_EB_PTS, TC_WB_PTS, y_tc

CORE_CLIP = sbox(-17999.7, 1000.5, -17000.5, 1999.7)


def landmark_palette(ir, prefix: str = "TC_L_") -> dict:
    return {
        "res_cream": ir.mat(f"{prefix}ResCream", "#d5cec0", rough=0.72),
        "res_warm": ir.mat(f"{prefix}ResWarm", "#c5b6a2", rough=0.73),
        "res_terracotta": ir.mat(f"{prefix}ResTerracotta", "#a35b4c", rough=0.74),
        "res_grey": ir.mat(f"{prefix}ResGrey", "#94989d", rough=0.68),
        "podium_stone": ir.mat(f"{prefix}PodiumStone", "#a8a296", rough=0.70),
        "podium_dark": ir.mat(f"{prefix}PodiumDarkStone", "#545960", rough=0.64),
        "louver_band": ir.mat(f"{prefix}PodiumLouver", "#686e75", kind="metal", rough=0.45, metal=0.35),
        "accent_blue": ir.mat(f"{prefix}AccentBlue", "#2258a6", kind="paint", rough=0.38),
        "accent_green": ir.mat(f"{prefix}AccentGreen", "#266e46", kind="paint", rough=0.40),
        "win_glass": ir.mat(f"{prefix}WinGlass", "#344856", kind="facade_glass", rough=0.09, metal=0.16),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#354a52", kind="glass", rough=0.08),
        "fascia_red": ir.mat(f"{prefix}FasciaRed", "#a82822", kind="paint", rough=0.40, emit=0.22),
        "fascia_dark": ir.mat(f"{prefix}FasciaDark", "#23262b", rough=0.48),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f1f0ea", rough=0.34, emit=0.30),
        "util_green": ir.mat(f"{prefix}UtilityBoxSage", "#b7bfad", rough=0.68),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#25282c", kind="metal", rough=0.42, metal=0.48),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#363430", rough=0.82),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c4baa6", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#b82d25", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#24589c", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d8a82c", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _emit_poly(root, poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
    ox, oy, _ = ORIGIN
    c = poly.intersection(CORE_CLIP)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _build_north_tiancun_retail_podiums(root, p: dict) -> int:
    """Build articulated north-side Tiancun Rd 2F community retail podiums strictly inside `wy <= 1999.6`."""
    ox, oy, _ = ORIGIN
    tc_yaw = math.atan2(1963.5 - 1969.5, -17555.0 - (-17675.0))  # ~ -2.86 deg (+X east, +Y north into shop!)
    pod = root.child((-17615.0 - ox, 1980.2 - oy, 0.14), tc_yaw)
    len_p = 112.0

    # 1. Recessed 1F interior hall (`y in [3.6, 14.2]`) + articulated 2F commercial volume (`Z = 4.35..10.85 m`)
    pod.box((0.0, 8.9, 2.20), (len_p, 10.6, 4.40), p["interior_wall"])
    pod.box((0.0, 7.3, 5.10), (len_p, 13.8, 1.50), p["podium_stone"])
    pod.box((0.0, 7.5, 7.75), (len_p - 0.6, 13.3, 3.80), p["win_glass"])
    pod.box((0.0, 7.2, 10.25), (len_p + 0.4, 14.1, 1.20), p["podium_stone"])
    pod.box((0.0, -0.04, 4.55), (len_p - 2.0, 0.22, 0.42), p["accent_blue"])
    pod.box((0.0, -0.04, 9.75), (len_p - 2.0, 0.24, 0.48), p["accent_blue"])

    # 2. 12 Rhythmic 1F-2F Bays (full-height stone pilasters + alternating 2F louver panels & 2F window mullions!)
    n_bays = 12
    pitch = (len_p - 4.0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    brands = (
        ("田村便民超市", p["fascia_red"], p["sign_white"]),
        ("百姓大药房", p["accent_blue"], p["sign_white"]),
        ("和合快餐 · 主食厨房", p["fascia_red"], p["sign_white"]),
        ("社区生鲜果蔬", p["accent_green"], p["sign_white"]),
        ("兰州牛肉拉面", p["fascia_red"], p["sign_white"]),
        ("链家地产", p["fascia_dark"], p["sign_white"]),
    )
    shop_id = 1
    for bi in range(n_bays + 1):
        px = -0.5 * (len_p - 4.0) + bi * pitch
        pod.box((px, 0.30, 5.42), (0.76, 0.65, 10.84), p["podium_stone"])
        if bi < n_bays:
            cx = px + 0.5 * pitch
            # 2F rhythmic facade: alternating louver grille bays & twin-mullioned glass bays (`改善右侧空白体块`)!
            if bi % 2 == 0:
                pod.box((cx, 0.32, 7.75), (pitch - 1.1, 0.24, 3.60), p["louver_band"])
                for zl_r in (6.4, 7.3, 8.2, 9.1):
                    pod.box((cx, 0.16, zl_r), (pitch - 1.2, 0.10, 0.12), p["podium_dark"])
            else:
                for sub_x in (-0.22 * pitch, 0.22 * pitch):
                    pod.box((cx + sub_x, 0.35, 7.75), (0.14, 0.22, 3.65), p["podium_stone"])
                pod.box((cx, 0.35, 7.55), (pitch - 0.9, 0.22, 0.24), p["podium_dark"])

            # 1F Clear Storefront Glazing + 4 `storefront.display` Bays
            pod.quad((cx - 0.43 * pitch, 0.30, 0.22), (cx + 0.43 * pitch, 0.30, 0.22),
                     (cx + 0.43 * pitch, 0.30, 3.55), (cx - 0.43 * pitch, 0.30, 3.55), p["shop_glass"])
            pod.box((cx, 1.90, 4.15), (0.84 * pitch, 2.80, 0.10), p["interior_light"])
            b_txt, b_bg, b_fg = brands[bi % len(brands)]
            pod.box((cx, -0.02, 3.95), (pitch - 0.78, 0.32, 0.78), b_bg)
            pod.text_3d(b_txt, (cx, -0.21, 3.95), 0.36, b_fg, local_yaw=0.0, max_width=pitch - 1.2, bold=True, depth=0.03)
            if bi in (2, 4, 6, 8):
                shop_display(
                    pod.child((cx, 0.62, 0.02), 0.0),
                    min(3.80, pitch - 1.35),
                    shop_id,
                    p["podium_stone"],
                    p["interior_light"],
                    p["shelf"],
                    tones,
                    clear_depth=2.15,
                )
                shop_id += 1

    # Western North-Side 3F Community Commercial Block (`wx in [-17845, -17715]`, south of Y=1999.5, framing `Main` left!)
    wpod = root.child((-17780.0 - ox, 1988.2 - oy, 0.14), tc_yaw)
    wpod.box((0.0, 4.2, 2.0), (96.0, 7.6, 4.0), p["shop_glass"])
    wpod.box((0.0, 0.30, 3.85), (95.4, 0.34, 0.78), p["fascia_red"])
    for fi_w in range(2):
        zfw = 4.0 + fi_w * 3.2
        wpod.box((0.0, 4.2, zfw + 0.55), (96.2, 7.8, 1.10), p["res_cream"])
        wpod.box((0.0, 4.2, zfw + 2.00), (95.6, 7.3, 1.80), p["win_glass"])
        wpod.box((0.0, 4.2, zfw + 3.05), (96.4, 8.0, 0.30), p["podium_stone"])

    # 3. Foreground Sidewalk Municipal Utility Distribution Boxes (`W21_facade` bottom-right sage-concrete cabinet!)
    ub = root.child((-17654.2 - ox, 1974.6 - oy, 0.15), tc_yaw)
    ub.box((0.0, 0.0, 0.68), (2.35, 0.95, 1.36), p["util_green"])
    ub.box((0.0, 0.0, 1.40), (2.48, 1.06, 0.08), p["podium_stone"])

    ub2 = root.child((-17642.0 - ox, 1975.8 - oy, 0.15), tc_yaw)
    ub2.box((0.0, 0.0, 0.62), (1.15, 0.72, 1.24), p["res_grey"])
    pod.box((0.0, -2.65, 0.22), (len_p - 6.0, 0.32, 0.36), p["podium_stone"])
    pod.box((0.0, -2.65, 0.86), (len_p - 6.0, 0.05, 0.05), p["iron_fence"])
    return shop_id


def _build_south_streetfront_and_fenestrated_slabs(root, p: dict, next_shop_id: int) -> None:
    """Fix right-side blank blocks (`改善右侧空白体块` in `Main` & `Offset`!) with south 1F-2F shops & fenestrated apartments."""
    ox, oy, _ = ORIGIN
    tc_yaw = math.atan2(1951.06 - 1965.85, -17500.0 - (-17812.24))  # -2.71 deg ESE
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]

    # 1. West-of-Hanhe OSM Blocks (`w1326209062`, `w1326209064`) — true per-floor recessed glass!
    for pts_w, zh_w in (
        ([(-17999.7, 1942.8), (-17999.7, 1927.3), (-17970.36, 1927.59), (-17970.46, 1943.19)], 19.5),
        ([(-17999.7, 1895.9), (-17999.7, 1880.8), (-17964.60, 1880.83), (-17964.60, 1891.81)], 19.5),
    ):
        pw = Polygon(pts_w)
        _emit_poly(root, pw, 0.14, 3.6, p["podium_stone"])
        for fi in range(5):
            zf = 3.6 + fi * 3.05
            _emit_poly(root, pw, zf, zf + 1.05, p["res_cream"])
            _emit_poly(root, pw.buffer(-0.20), zf + 1.05, zf + 2.75, p["win_glass"])
            _emit_poly(root, pw, zf + 2.75, zf + 3.05, p["podium_stone"])
        _emit_poly(root, pw.buffer(0.12), zh_w - 0.65, zh_w, p["podium_stone"])

    # 2. South-Side Street-Front 2F Neighborhood Retail Podiums (`Main` & `Offset` immediate right street wall!)
    #    Positioned immediately south of the south sidewalk (`wy = y_tc(TC_EB_PTS, wx) - 14.5`, broken at `X = -17695` branch!).
    #    Note: rotated by `tc_yaw + math.pi` so `+Y` points SOUTH into the shop and `-Y` faces NORTH onto Tiancun Rd!
    south_shop_strips = (
        (-17782.0, 134.0, (("物美便利超市", "fascia_red"), ("同仁堂大药房", "accent_blue"), ("老北京炸酱面", "fascia_red"), ("顺丰速运 · 驿站", "fascia_dark")), True),
        (-17612.0, 138.0, (("京客隆社区生鲜", "accent_green"), ("田村口腔诊所", "accent_blue"), ("庆丰包子铺", "fascia_red"), ("五金建材 · 家政", "fascia_dark")), False),
    )
    for wx_ss, len_ss, s_brands, add_displays in south_shop_strips:
        wy_ss = y_tc(TC_EB_PTS, wx_ss) - 14.5
        sp = root.child((wx_ss - ox, wy_ss - oy, 0.14), tc_yaw + math.pi)
        # In `sp`, `+Y` points SOUTH into the podium (`y in [0..10.5]`), `-Y` faces NORTH onto Tiancun Rd!
        sp.box((0.0, 7.0, 2.15), (len_ss, 6.8, 4.30), p["interior_wall"])
        sp.box((0.0, 5.2, 4.95), (len_ss, 10.2, 1.30), p["podium_stone"])
        sp.box((0.0, 5.3, 7.15), (len_ss - 0.6, 9.7, 3.10), p["win_glass"])
        sp.box((0.0, 5.2, 9.25), (len_ss + 0.4, 10.5, 1.10), p["podium_stone"])

        nb_s = 14
        pt_s = (len_ss - 3.0) / nb_s
        for kbs in range(nb_s + 1):
            pxs = -0.5 * (len_ss - 3.0) + kbs * pt_s
            sp.box((pxs, 0.35, 4.90), (0.68, 0.68, 9.80), p["podium_stone"])
            if kbs < nb_s:
                cxs = pxs + 0.5 * pt_s
                if kbs % 2 == 1:
                    sp.box((cxs, 0.36, 7.15), (pt_s - 0.9, 0.24, 3.05), p["res_warm"])
                sp.quad((cxs - 0.42 * pt_s, 0.30, 0.22), (cxs + 0.42 * pt_s, 0.30, 0.22),
                        (cxs + 0.42 * pt_s, 0.30, 3.55), (cxs - 0.42 * pt_s, 0.30, 3.55), p["shop_glass"])
                sp.box((cxs, 1.85, 4.10), (0.82 * pt_s, 2.70, 0.10), p["interior_light"])
                bt, bc = s_brands[kbs % len(s_brands)]
                sp.box((cxs, -0.02, 3.92), (pt_s - 0.74, 0.32, 0.76), p[bc])
                sp.text_3d(bt, (cxs, -0.20, 3.92), 0.35, p["sign_white"], local_yaw=0.0, max_width=pt_s - 1.1, bold=True, depth=0.03)
                if add_displays and kbs in (3, 9):
                    shop_display(
                        sp.child((cxs, 0.60, 0.02), 0.0),
                        min(3.70, pt_s - 1.30),
                        next_shop_id,
                        p["podium_stone"],
                        p["interior_light"],
                        p["shelf"],
                        tones,
                        clear_depth=2.15,
                    )
                    next_shop_id += 1

    # 3. South-Side 7F-11F Fenestrated Residential Apartment Slabs with Balconies & Terracotta Bays (`改善右侧空白体块`!)
    for k_b, wx0 in enumerate((-17855.0, -17778.0, -17682.0, -17606.0, -17530.0)):
        wy_ref = y_tc(TC_EB_PTS, wx0 + 28.0) - 29.0
        b_poly = Polygon([(wx0, wy_ref - 14.5), (wx0 + 56.0, wy_ref - 17.1), (wx0 + 56.8, wy_ref), (wx0 + 0.8, wy_ref + 2.6)])
        nf = 10 if k_b % 2 == 0 else 7
        col = p["res_cream"] if k_b % 2 == 0 else p["res_warm"]
        fh_r = 2.95
        zh = 3.8 + nf * fh_r

        # Ground floor & true per-floor spandrel + recessed window bands (ZERO solid wall hiding windows!)
        _emit_poly(root, b_poly, 0.14, 3.8, p["podium_stone"])
        for fi in range(nf):
            zf = 3.8 + fi * fh_r
            _emit_poly(root, b_poly, zf, zf + 1.02, col)
            _emit_poly(root, b_poly.buffer(-0.22), zf + 1.02, zf + fh_r - 0.25, p["win_glass"])
            _emit_poly(root, b_poly, zf + fh_r - 0.25, zf + fh_r, p["podium_stone"])
        _emit_poly(root, b_poly.buffer(0.16), zh, zh + 0.65, p["podium_stone"])

        # Projecting North-Facing Balcony Stacks, Vertical Terracotta Stair-Core Strips & AC Condenser Boxes!
        cx_b = wx0 + 28.4
        cy_n = wy_ref + 1.3
        b_sc = root.child((cx_b - ox, cy_n - oy, 0.14), tc_yaw)
        for sx_core in (-18.0, 0.0, 18.0):
            b_sc.box((sx_core, 0.25, 0.5 * zh), (3.4, 0.48, zh - 0.3), p["res_terracotta"])
        for sx_bal in (-23.5, -11.5, -6.5, 6.5, 11.5, 23.5):
            for fi in range(1, nf):
                zfb = 3.66 + fi * fh_r
                b_sc.box((sx_bal, 0.55, zfb + 0.48), (4.2, 1.15, 0.96), col)
                b_sc.box((sx_bal, 0.58, zfb + 1.62), (4.0, 1.05, 1.32), p["win_glass"])
                b_sc.box((sx_bal + 2.55, 0.28, zfb + 0.75), (0.72, 0.36, 0.52), p["res_grey"])


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    next_id = _build_north_tiancun_retail_podiums(root, p)
    _build_south_streetfront_and_fenestrated_slabs(root, p, next_id)
