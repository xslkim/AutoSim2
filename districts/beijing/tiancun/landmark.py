"""Tiancun Rd Residential & Ground-Floor Neighborhood Retail (`田村路住商`, strictly inside cell [-18, 1]).

Follows `BJ06-ports.md` & `assignment.json`:
  - Models the authentic Tiancun Rd residential apartment slabs & 1F-2F community retail podiums
    (`住商底商`, 4 `beijing_assets.storefront.display(..., clear_depth=2.15)` bays, `0/4` blocked!),
    sidewalk utility boxes & planter railings strictly inside `[-18000, 1000, -17000, 2000]`.
  - NEVER shifts or duplicates Jingliang Plaza (`w679644066` in `[-18, 2]`) into `[-18, 1]`!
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
        "res_grey": ir.mat(f"{prefix}ResGrey", "#94989d", rough=0.68),
        "podium_stone": ir.mat(f"{prefix}PodiumStone", "#a8a296", rough=0.70),
        "louver_band": ir.mat(f"{prefix}PodiumLouver", "#686e75", kind="metal", rough=0.45, metal=0.35),
        "accent_blue": ir.mat(f"{prefix}AccentBlue", "#2258a6", kind="paint", rough=0.38),
        "win_glass": ir.mat(f"{prefix}WinGlass", "#364956", kind="facade_glass", rough=0.09, metal=0.16),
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


def _build_north_tiancun_retail_podiums(root, p: dict) -> None:
    """Build genuine north-side Tiancun Rd 2F community retail podiums strictly inside `wy <= 1999.6` (`[-18, 1]`)."""
    ox, oy, _ = ORIGIN
    # Segment east of Hanhe Rd: `wx in [-17680, -17560]`, `wy_wb ~ 1969 -> 1964`, so `wy_front ~ 1982.5..1978.0`,
    # giving `17..21 m` building depth strictly south of `Y = 2000.0`!
    tc_yaw = math.atan2(1963.5 - 1969.5, -17555.0 - (-17675.0))  # ~ -2.86 deg (+X east, +Y north into shop!)
    pod = root.child((-17615.0 - ox, 1980.2 - oy, 0.14), tc_yaw)
    len_p = 112.0  # wx from -17671 to -17559; north back wall at local y = +14.8 -> max wy = 1997.8 < 2000.0!

    # 1. Recessed 1F interior hall (`y in [3.6, 14.2]`) + 2F neighborhood commercial upper fascia (`Z = 4.35..10.8 m`)
    pod.box((0.0, 8.9, 2.20), (len_p, 10.6, 4.40), p["interior_wall"])
    pod.box((0.0, 7.2, 7.60), (len_p, 14.0, 6.45), p["podium_stone"])
    pod.box((0.0, 0.12, 7.80), (len_p - 4.0, 0.28, 4.80), p["louver_band"])
    pod.box((0.0, -0.02, 7.45), (len_p - 6.0, 0.16, 0.95), p["accent_blue"])

    # 2. 1F Neighborhood Convenience Storefronts & 4 `beijing_assets.storefront.display(..., clear_depth=2.15)` Bays!
    n_bays = 12
    pitch = (len_p - 4.0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    brands = (
        ("田村便民超市", p["fascia_red"], p["sign_white"]),
        ("百姓大药房", p["accent_blue"], p["sign_white"]),
        ("和合快餐 · 主食厨房", p["fascia_red"], p["sign_white"]),
        ("社区生鲜果蔬", p["fascia_dark"], p["sign_white"]),
        ("兰州牛肉拉面", p["fascia_red"], p["sign_white"]),
        ("链家地产", p["fascia_dark"], p["sign_white"]),
    )
    shop_id = 1
    for bi in range(n_bays + 1):
        px = -0.5 * (len_p - 4.0) + bi * pitch
        pod.box((px, 0.25, 2.20), (0.72, 0.55, 4.35), p["podium_stone"])
        if bi < n_bays:
            cx = px + 0.5 * pitch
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

    # 3. Foreground Sidewalk Municipal Utility Distribution Box (`W21_facade` bottom-right sage-concrete cabinet!)
    # Placed on the north sidewalk edge at `(-17654.2, 1974.6)` (strictly inside `[-18, 1]`)
    ub = root.child((-17654.2 - ox, 1974.6 - oy, 0.15), tc_yaw)
    ub.box((0.0, 0.0, 0.68), (2.35, 0.95, 1.36), p["util_green"])
    ub.box((0.0, 0.0, 1.40), (2.48, 1.06, 0.08), p["podium_stone"])

    # Secondary electrical box & low black wrought-iron planter fence along sidewalk back edge
    ub2 = root.child((-17642.0 - ox, 1975.8 - oy, 0.15), tc_yaw)
    ub2.box((0.0, 0.0, 0.62), (1.15, 0.72, 1.24), p["res_grey"])
    pod.box((0.0, -2.65, 0.22), (len_p - 6.0, 0.32, 0.36), p["podium_stone"])
    pod.box((0.0, -2.65, 0.86), (len_p - 6.0, 0.05, 0.05), p["iron_fence"])


def _build_south_and_west_residential_slabs(root, p: dict) -> None:
    """Build Tiancun south-side 6F-11F residential apartment slabs & OSM west blocks inside `[-18, 1]`."""
    # Exact OSM blocks west of Hanhe Rd (`w1326209062`, `w1326209064`, clipped cleanly to `X >= -17999.7`)
    for pts_w, zh_w in (
        ([(-17999.7, 1942.8), (-17999.7, 1927.3), (-17970.36, 1927.59), (-17970.46, 1943.19)], 19.5),
        ([(-17999.7, 1895.9), (-17999.7, 1880.8), (-17964.60, 1880.83), (-17964.60, 1891.81)], 19.5),
    ):
        pw = Polygon(pts_w)
        _emit_poly(root, pw, 0.14, zh_w, p["res_cream"])
        for fi in range(5):
            _emit_poly(root, pw.buffer(-0.18), 3.6 + fi * 3.0, 5.4 + fi * 3.0, p["win_glass"])

    # South-side Tiancun Rd residential apartment slabs (`wy in [1895, 1944]`, `wx in [-17860, -17460]`)
    for k_b, wx0 in enumerate((-17855.0, -17780.0, -17705.0, -17630.0, -17555.0)):
        wy_ref = y_tc(TC_EB_PTS, wx0 + 28.0) - 22.0
        b_poly = Polygon([(wx0, wy_ref - 15.0), (wx0 + 56.0, wy_ref - 17.6), (wx0 + 56.8, wy_ref), (wx0 + 0.8, wy_ref + 2.6)])
        zh = 33.0 if k_b % 2 == 0 else 21.0
        nf = 10 if k_b % 2 == 0 else 6
        col = p["res_cream"] if k_b % 2 == 0 else p["res_warm"]
        _emit_poly(root, b_poly, 0.14, 3.8, p["podium_stone"])
        _emit_poly(root, b_poly, 3.8, zh, col)
        for fi in range(nf - 1):
            zf = 4.2 + fi * 2.85
            _emit_poly(root, b_poly.buffer(-0.18), zf, zf + 1.65, p["win_glass"])


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _build_north_tiancun_retail_podiums(root, p)
    _build_south_and_west_residential_slabs(root, p)
