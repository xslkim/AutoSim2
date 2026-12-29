"""BJ12 H05 `tiancun`: Articulated Folded-Blue Mall Facade (`W21_facade`) + Fushi Rd Viaduct Downspouts & South Stair Toe (`H05-YS`).

BJ12 Upgrades (`沿商场立面补横向分跨和蓝色折线，保留配电箱与停车带净空；按实景补门墩雨落管、岛缘、红白过街线、停止线、弯臂信号杆和梯口关系`):
  1. Upgrades the north Tiancun Rd commercial mall facade (`_build_north_tiancun_retail_podiums`) per `W21_facade`:
     - Differentiates the `112 m` commercial block into 3 distinct horizontal architectural spans (`横向分跨` & stepped
       cornice heights `11.45 m / 10.65 m / 12.55 m`): a dark-grey west anchor wing + vertical multi-brand directory
       pylon, a `54 m` central horizontal-louvered curtain-wall wing (`深灰横向百叶幕墙`) with a recessed main mall
       entrance canopy (`bi = 5`), and a stepped-up light-stone & glass east corner bay.
     - Builds the iconic **3D folded/zigzag royal-blue geometric ribbon (`蓝色折线`)** plunging into a crisp `V`-fold
       on the left, running horizontally across the central louver bays, and stepping diagonally up on the right,
       while preserving all `6 / 6` unblocked `shop_display`s and utility cabinet / parking band clearances.
  2. Pairs with `H04 fushi-brt` across `X = -18000.0` (`ST_WX0 = -18015.40`, `ST_WY0 = 1585.9082`, `ST_YAW = -0.42814`):
     - Emits the `X >= -18000.0` eastern steps, solid concrete outer stringers, and vertical-baluster handrails of
       the South 3-Flight Straight Stair's lower flight (`下跑`), plus the red-brick buffer landing pad (`下口红砖平台`)
       and staggered anti-e-bike U-barriers (`错位 U 栏`) in `H05 core` with zero overlap across `X = -18000.0`.
  3. Adds twin grey-white vertical rainwater downspouts (`门墩雨落管`) on all Fushi Rd twin-column portal piers.
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import (
    FS_COS_EB,
    FS_COS_V,
    FS_COS_WB,
    FS_EB_GROUND_PTS,
    FS_EB_VIADUCT_PTS,
    FS_WB_GROUND_PTS,
    FS_WB_VIADUCT_PTS,
    ORIGIN,
    TC_EB_PTS,
    TC_WB_PTS,
    TILE_WORLD,
    build_fushi_corridor_polys,
    corridor_band_x,
    emit_world_poly,
    y_interp,
    y_tc,
)

CORE_CLIP = sbox(-17999.7, 1000.5, -17000.5, 1999.7)
VIADUCT_CLIP = sbox(-17999.98, 1000.5, -17000.5, 1999.7)
SEAM_CLIP_H05 = sbox(-18000.0, 1000.2, -17000.2, 1999.8)

# Exact shared world anchor matching `districts/bj12/fushi-brt/landmark.py` to `0.0001 m`!
ST_WX0 = -18015.40
ST_WY0 = 1589.441 + (-18015.40 - (-18000.0)) * ((1589.441 - 1668.08) / (-18000.0 - (-18172.33))) - 9.65 / FS_COS_EB
ST_YAW = math.atan2(1589.441 - 1668.08, -18000.0 - (-18172.33))


def landmark_palette(ir, prefix: str = "TC_L_") -> dict:
    return {
        "res_cream": ir.mat(f"{prefix}ResCream", "#d5cec0", rough=0.72),
        "res_warm": ir.mat(f"{prefix}ResWarm", "#c5b6a2", rough=0.73),
        "res_terracotta": ir.mat(f"{prefix}ResTerracotta", "#a35b4c", rough=0.74),
        "res_grey": ir.mat(f"{prefix}ResGrey", "#94989d", rough=0.68),
        "podium_stone": ir.mat(f"{prefix}PodiumStone", "#b4aea2", rough=0.68),
        "podium_dark": ir.mat(f"{prefix}PodiumDarkStone", "#464b52", rough=0.62),
        "louver_band": ir.mat(f"{prefix}PodiumLouver", "#595f67", kind="metal", rough=0.44, metal=0.36),
        "louver_blade": ir.mat(f"{prefix}LouverBlade", "#8c939b", kind="metal", rough=0.38, metal=0.44),
        "accent_blue": ir.mat(f"{prefix}AccentBlue", "#1c56ad", kind="paint", rough=0.34, metal=0.14),
        "accent_orange": ir.mat(f"{prefix}AccentOrange", "#d97824", kind="paint", rough=0.38, emit=0.22),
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
        # Exact H04 `fushi-brt` viaduct, overpass stair & downspout palette colors!
        "conc_beam": ir.mat(f"{prefix}ConcGirder", "#7b7870", rough=0.78),
        "conc_soffit": ir.mat(f"{prefix}ConcSoffitDark", "#5d5a53", rough=0.84),
        "conc_diaphragm": ir.mat(f"{prefix}ConcDiaphragm", "#6f6c65", rough=0.80),
        "expansion_seam": ir.mat(f"{prefix}ExpansionSeam", "#1f2124", rough=0.90),
        "conc_pier": ir.mat(f"{prefix}ConcPier", "#87847c", rough=0.76),
        "conc_parapet": ir.mat(f"{prefix}ConcParapet", "#98958d", rough=0.72),
        "drain_pipe": ir.mat(f"{prefix}DrainPipeGrey", "#c6c8cb", kind="metal", rough=0.44, metal=0.25),
        "deck_asphalt": ir.mat(f"{prefix}DeckAsphalt", "#494c51", kind="asphalt", rough=0.84),
        "walk_white": ir.mat(f"{prefix}OverpassWhite", "#dcdad3", rough=0.54),
        "overpass_girder": ir.mat(f"{prefix}OverpassBoxWeb", "#8d8a82", rough=0.72),
        "walk_nosing": ir.mat(f"{prefix}OverpassNosing", "#9ea2a6", rough=0.62),
        "pad_brick": ir.mat(f"{prefix}PadRedBrick", "#a5796e", rough=0.78),
        "rail_silver": ir.mat(f"{prefix}RailSilver", "#aeb4ba", kind="metal", rough=0.36, metal=0.52),
        "rail_picket": ir.mat(f"{prefix}RailPicket", "#c8cdd1", kind="metal", rough=0.40, metal=0.38),
        "brt_blue": ir.mat(f"{prefix}BrtBlue", "#1e5fb0", kind="paint", rough=0.36, metal=0.18),
        "brt_silver": ir.mat(f"{prefix}BrtSilver", "#cfd4d9", kind="metal", rough=0.32, metal=0.52),
        "brt_glass": ir.mat(f"{prefix}BrtGlass", "#3c586b", kind="facade_glass", rough=0.08, metal=0.18),
        "park_brick": ir.mat(f"{prefix}ParkWallBrick", "#8a4d41", rough=0.78),
    }


def _emit_poly(root, poly, z0: float, z1: float, wall_m: int, top_m: int | None = None, road_avoid=None) -> None:
    ox, oy, _ = ORIGIN
    c = poly.intersection(CORE_CLIP)
    if road_avoid is not None:
        c = c.difference(road_avoid)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _st_xy(s: float, u: float) -> tuple[float, float]:
    ca, sa = math.cos(ST_YAW), math.sin(ST_YAW)
    return (ST_WX0 + s * ca - u * sa, ST_WY0 + s * sa + u * ca)


def _st_rect_poly(s0: float, s1: float, u0: float, u1: float) -> Polygon:
    return Polygon([_st_xy(s0, u0), _st_xy(s1, u0), _st_xy(s1, u1), _st_xy(s0, u1)])


def _guardrail_run(
    sc,
    s0: float,
    u0: float,
    z0: float,
    s1: float,
    u1: float,
    z1: float,
    post_mat: int,
    rail_mat: int,
    height: float = 0.92,
    spacing: float = 0.18,
    end_posts: tuple[bool, bool] = (True, True),
) -> None:
    seg = math.hypot(s1 - s0, u1 - u0)
    if seg < 0.04:
        return
    sc.beam((s0, u0, z0 + height), (s1, u1, z1 + height), 0.060, 0.060, rail_mat)
    sc.beam((s0, u0, z0 + height - 0.15), (s1, u1, z1 + height - 0.15), 0.035, 0.035, post_mat)
    sc.beam((s0, u0, z0 + 0.12), (s1, u1, z1 + 0.12), 0.040, 0.040, post_mat)
    n_posts = max(1, int(round(seg / spacing)))
    for i in range(n_posts + 1):
        if i == 0 and not end_posts[0]:
            continue
        if i == n_posts and not end_posts[1]:
            continue
        t = i / n_posts
        ps = s0 + t * (s1 - s0)
        pu = u0 + t * (u1 - u0)
        pz = z0 + t * (z1 - z0)
        is_main = (i == 0 or i == n_posts or i % 6 == 0)
        rad = 0.025 if is_main else 0.012
        z_top_p = pz + height if is_main else pz + height - 0.15
        sc.cylinder((ps, pu, pz + (0.0 if is_main else 0.12)), (ps, pu, z_top_p), rad, rail_mat if is_main else post_mat, 6)


def _build_north_tiancun_retail_podiums(root, p: dict) -> int:
    """Build articulated 3-span north Tiancun Rd commercial mall facade with folded blue ribbon (`W21_facade`)!"""
    ox, oy, _ = ORIGIN
    tc_yaw = math.atan2(1963.5 - 1969.5, -17555.0 - (-17675.0))
    pod = root.child((-17615.0 - ox, 1980.2 - oy, 0.14), tc_yaw)
    len_p = 112.0

    # 1. Ground-floor interior backing (`Z = 0..4.4 m`, strictly inside `wy <= 1999.6`!)
    pod.box((0.0, 8.9, 2.20), (len_p, 10.6, 4.40), p["interior_wall"])

    # 2. Three Distinct Horizontal Architectural Volumes (`横向分跨` & stepped cornice silhouette per `W21_facade`!):
    #    - West Anchor Mall Volume (`x in [-55.0, -27.0]`, dark charcoal facade `Z_top = 11.45 m`)
    #    - Central Louvered Wing (`x in [-27.0, +27.0]`, `54 m` horizontal-louver curtain screen `Z_top = 10.65 m` + folded blue ribbon!)
    #    - East Stepped Corner Tower Bay (`x in [+27.0, +55.0]`, light stone-grid & curtain-glass `Z_top = 12.45 m`)
    # West Anchor Volume (`x = -41.0, w = 28.0`)
    pod.box((-41.0, 7.3, 7.92), (28.0, 13.8, 7.05), p["podium_dark"])
    pod.box((-41.0, 7.5, 8.10), (26.4, 13.4, 4.60), p["win_glass"])
    for zw_b in (5.8, 7.4, 9.0, 10.8):
        pod.box((-41.0, 0.24, zw_b), (27.6, 0.24, 0.34), p["podium_dark"])
    pod.box((-41.0, 7.2, 11.20), (28.2, 14.1, 0.52), p["podium_stone"])

    # Vertical Multi-Brand Mall Directory Pylon at `x = -26.8` (`W21_facade` center-left stacked brand column!)
    pod.box((-26.8, 0.35, 6.20), (3.10, 0.95, 11.80), p["podium_stone"])
    for zp_s, bg_k, txt_s in (
        (10.6, "fascia_dark", "京粮生活"),
        (9.3, "accent_orange", "美食广场"),
        (8.0, "accent_blue", "亲子教育"),
        (6.7, "fascia_red", "精品超市"),
    ):
        pod.box((-26.8, -0.14, zp_s), (2.35, 0.14, 0.96), p[bg_k])
        pod.text_3d(txt_s, (-26.8, -0.23, zp_s), 0.30, p["sign_white"], local_yaw=0.0, max_width=2.1, bold=True, depth=0.02)

    # Central Horizontal-Louvered Wing (`x in [-25.2, +26.8]`, `w = 52.0 m`, `Z = 4.45 .. 10.65 m`)
    pod.box((0.8, 7.3, 7.55), (52.0, 13.8, 6.20), p["louver_band"])
    pod.box((0.8, 7.2, 10.45), (52.4, 14.1, 0.48), p["podium_stone"])
    # Crisp horizontal metallic louver blades & vertical sub-mullion grid across `Z = 4.95 .. 10.10 m`
    zl = 5.05
    while zl <= 10.05:
        pod.box((0.8, 0.18, zl), (51.4, 0.12, 0.08), p["louver_blade"])
        zl += 0.34
    for xm_g in range(-22, 27, 6):
        pod.box((float(xm_g), 0.20, 7.55), (0.14, 0.16, 5.30), p["podium_stone"])

    # ICONIC 3D FOLDED ROYAL-BLUE GEOMETRIC RIBBON (`蓝色折线`, `W21_facade_TiancunRd_JingliangPlaza.png`!):
    #   Left diagonal plunge `(-25.0, 9.25) -> (-19.2, 5.55)` -> upward `V` return `(-19.2, 5.55) -> (-14.2, 7.05)`
    #   -> bold horizontal run `(-14.2, 7.05) -> (+11.8, 7.05)` -> right diagonal step `(+11.8, 7.05) -> (+17.6, 8.95)`
    #   -> upper-right horizontal tail `(+17.6, 8.95) -> (+26.5, 8.95)` + upper framing blue trim!
    blue_ribbon_pts = [
        (-25.0, 9.25),
        (-19.2, 5.55),
        (-14.2, 7.05),
        (11.8, 7.05),
        (17.6, 8.95),
        (26.5, 8.95),
    ]
    for (x0_b, z0_b), (x1_b, z1_b) in zip(blue_ribbon_pts, blue_ribbon_pts[1:]):
        pod.beam((x0_b, -0.02, z0_b), (x1_b, -0.02, z1_b), 0.28, 1.08, p["accent_blue"])
    # Secondary upper blue cornice accent & vertical blue framing end-caps (`W21_facade` right louver frame!)
    pod.box((0.8, 0.02, 10.08), (51.6, 0.22, 0.34), p["accent_blue"])
    pod.box((25.8, -0.02, 7.45), (1.35, 0.26, 4.90), p["accent_blue"])

    # East Stepped-Up Stone & Curtain-Glass Corner Tower Bay (`x in [+26.8, +55.0]`, `Z_top = 12.45 m`, `W21_facade` far right!)
    pod.box((40.9, 7.3, 8.40), (28.2, 13.8, 8.05), p["podium_stone"])
    for fi_e, z_ge in enumerate((6.35, 9.75)):
        pod.box((40.9, 0.32, z_ge), (25.8, 0.30, 2.55), p["win_glass"])
        for x_col_e in (31.2, 36.0, 40.9, 45.8, 50.6):
            pod.box((x_col_e, 0.18, z_ge), (0.52, 0.34, 2.75), p["podium_stone"])
    pod.box((40.9, 7.2, 12.22), (28.6, 14.1, 0.56), p["podium_stone"])

    # 3. Ground-Floor Storefronts (`6/6` unblocked `shop_display`s preserved!) + Recessed Mall Main Entrance Portal (`bi = 5`)!
    n_bays = 12
    pitch = (len_p - 4.0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    brands = (
        ("田村便民超市", p["fascia_red"], p["sign_white"]),
        ("百姓大药房", p["accent_blue"], p["sign_white"]),
        ("和合谷 · 国人快餐", p["fascia_red"], p["sign_white"]),
        ("社区生鲜果蔬", p["accent_green"], p["sign_white"]),
        ("京粮商业广场 · 主入口", p["fascia_dark"], p["sign_white"]),
        ("链家地产", p["fascia_dark"], p["sign_white"]),
    )
    shop_id = 1
    for bi in range(n_bays + 1):
        px = -0.5 * (len_p - 4.0) + bi * pitch
        pod.box((px, 0.30, 2.35), (0.74, 0.64, 4.70), p["podium_stone"])
        if bi < n_bays:
            cx = px + 0.5 * pitch
            if bi == 5:
                # Recessed Mall Main Entrance Portal (`商业主入口门廊`, projecting canopy + recessed glass doors, zero `shop_display` conflict!)
                pod.quad((cx - 0.42 * pitch, 1.35, 0.22), (cx + 0.42 * pitch, 1.35, 0.22),
                         (cx + 0.42 * pitch, 1.35, 3.85), (cx - 0.42 * pitch, 1.35, 3.85), p["shop_glass"])
                pod.box((cx, -0.62, 4.18), (pitch + 0.35, 1.85, 0.34), p["podium_dark"])
                pod.box((cx, -1.48, 4.20), (pitch + 0.42, 0.16, 0.44), p["accent_blue"])
                pod.text_3d("京粮广场 · 入口", (cx, -1.59, 4.20), 0.34, p["sign_white"], local_yaw=0.0, max_width=pitch - 0.8, bold=True, depth=0.03)
                pod.box((cx, 0.55, 4.02), (pitch - 0.6, 1.6, 0.08), p["interior_light"])
                continue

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

    wpod = root.child((-17780.0 - ox, 1988.2 - oy, 0.14), tc_yaw)
    wpod.box((0.0, 4.2, 2.0), (96.0, 7.6, 4.0), p["shop_glass"])
    wpod.box((0.0, 0.30, 3.85), (95.4, 0.34, 0.78), p["fascia_red"])
    for fi_w in range(2):
        zfw = 4.0 + fi_w * 3.2
        wpod.box((0.0, 4.2, zfw + 0.55), (96.2, 7.8, 1.10), p["res_cream"])
        wpod.box((0.0, 4.2, zfw + 2.00), (95.6, 7.3, 1.80), p["win_glass"])
        wpod.box((0.0, 4.2, zfw + 3.05), (96.4, 8.0, 0.30), p["podium_stone"])

    # Utility cabinets & low forecourt fence (`保留配电箱与停车带净空`!)
    ub = root.child((-17658.2 - ox, 1976.45 - oy, 0.15), tc_yaw)
    ub.box((0.0, 0.0, 0.68), (2.35, 0.95, 1.36), p["util_green"])
    ub.box((0.0, 0.0, 1.40), (2.48, 1.06, 0.08), p["podium_stone"])

    ub2 = root.child((-17642.0 - ox, 1975.8 - oy, 0.15), tc_yaw)
    ub2.box((0.0, 0.0, 0.62), (1.15, 0.72, 1.24), p["res_grey"])
    pod.box((0.0, -2.65, 0.22), (len_p - 6.0, 0.32, 0.36), p["podium_stone"])
    pod.box((0.0, -2.65, 0.86), (len_p - 6.0, 0.05, 0.05), p["iron_fence"])
    return shop_id


def _build_south_tiancun_streetfront_and_slabs(root, p: dict, next_shop_id: int) -> None:
    ox, oy, _ = ORIGIN
    tc_yaw = math.atan2(1951.06 - 1965.85, -17500.0 - (-17812.24))
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]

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

    south_shop_strips = (
        (-17782.0, 134.0, (("物美便利超市", "fascia_red"), ("同仁堂大药房", "accent_blue"), ("老北京炸酱面", "fascia_red"), ("顺丰速运 · 驿站", "fascia_dark")), True),
        (-17612.0, 138.0, (("京客隆社区生鲜", "accent_green"), ("田村口腔诊所", "accent_blue"), ("庆丰包子铺", "fascia_red"), ("五金建材 · 家政", "fascia_dark")), False),
    )
    for wx_ss, len_ss, s_brands, add_displays in south_shop_strips:
        wy_ss = y_tc(TC_EB_PTS, wx_ss) - 14.5
        sp = root.child((wx_ss - ox, wy_ss - oy, 0.14), tc_yaw + math.pi)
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

    for k_b, wx0 in enumerate((-17855.0, -17778.0, -17682.0, -17606.0, -17530.0)):
        wy_ref = y_tc(TC_EB_PTS, wx0 + 28.0) - 29.0
        b_poly = Polygon([(wx0, wy_ref - 14.5), (wx0 + 56.0, wy_ref - 17.1), (wx0 + 56.8, wy_ref), (wx0 + 0.8, wy_ref + 2.6)])
        nf = 10 if k_b % 2 == 0 else 7
        col = p["res_cream"] if k_b % 2 == 0 else p["res_warm"]
        fh_r = 2.95
        zh = 3.8 + nf * fh_r

        _emit_poly(root, b_poly, 0.14, 3.8, p["podium_stone"])
        for fi in range(nf):
            zf = 3.8 + fi * fh_r
            _emit_poly(root, b_poly, zf, zf + 1.02, col)
            _emit_poly(root, b_poly.buffer(-0.22), zf + 1.02, zf + fh_r - 0.25, p["win_glass"])
            _emit_poly(root, b_poly, zf + fh_r - 0.25, zf + fh_r, p["podium_stone"])
        _emit_poly(root, b_poly.buffer(0.16), zh, zh + 0.65, p["podium_stone"])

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


def build_fushi_viaduct_span(root, p: dict, wb_v_pts, eb_v_pts, x_min: float, x_max: float, clip_box) -> None:
    """1:1 continuation of `H04 fushi-brt` elevated viaduct (`width = 12.4 m` each, `Z_deck = 8.52..8.58 m ≈ 8.55 m`!)."""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)

    wb_deck = corridor_band_x(wb_v_pts, -5.95, 6.20, FS_COS_V).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    eb_deck = corridor_band_x(eb_v_pts, -6.20, 5.95, FS_COS_V).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    for dk in (wb_deck, eb_deck):
        emit_world_poly(root, dk, 8.05, 8.52, p["conc_soffit"], clip_box)
        emit_world_poly(root, dk, 8.52, 8.58, p["deck_asphalt"], clip_box)
    long_joint = corridor_band_x(wb_v_pts, -6.48, -5.92, FS_COS_V).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    emit_world_poly(root, long_joint, 8.02, 8.50, p["expansion_seam"], clip_box)

    for pts_v, u0, u1 in (
        (wb_v_pts, 5.78, 6.24),
        (wb_v_pts, -6.15, -5.78),
        (eb_v_pts, 5.78, 6.15),
        (eb_v_pts, -6.24, -5.78),
    ):
        bar = corridor_band_x(pts_v, u0, u1, FS_COS_V).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
        emit_world_poly(root, bar, 8.52, 9.56, p["conc_parapet"], clip_box)

    fascia_n = corridor_band_x(wb_v_pts, 5.55, 6.26, FS_COS_V).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    fascia_s = corridor_band_x(eb_v_pts, -6.26, -5.55, FS_COS_V).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    emit_world_poly(root, fascia_n, 7.82, 8.54, p["conc_parapet"], clip_box)
    emit_world_poly(root, fascia_s, 7.82, 8.54, p["conc_parapet"], clip_box)

    for pts_v in (wb_v_pts, eb_v_pts):
        for u_rib in (-4.65, -1.65, 1.65, 4.65):
            rib = corridor_band_x(pts_v, u_rib - 0.56, u_rib + 0.56, FS_COS_V).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
            emit_world_poly(root, rib, 6.76, 8.06, p["conc_beam"], clip_box)

    wx_j = -18076.0
    idx_j = 16
    while wx_j <= x_max - 6.0:
        if wx_j >= x_min + 6.0:
            yc_j = 0.5 * (y_interp(wb_v_pts, wx_j) + y_interp(eb_v_pts, wx_j))
            jsc = root.child((wx_j - ox, yc_j - oy, 0.0), bent_yaw)
            for yc_dk in (-6.1, 6.1):
                jsc.box((0.0, yc_dk, 7.50), (0.58, 10.6, 1.06), p["conc_diaphragm"])
            if idx_j % 2 == 0:
                jsc.box((0.0, 0.0, 8.03), (0.24, 25.1, 0.12), p["expansion_seam"])
                jsc.box((0.0, 0.0, 7.40), (0.20, 23.8, 1.32), p["expansion_seam"])
                jsc.box((0.0, 12.35, 8.68), (0.22, 0.85, 1.78), p["expansion_seam"])
                jsc.box((0.0, -12.35, 8.68), (0.22, 0.85, 1.78), p["expansion_seam"])
        wx_j += 16.0
        idx_j += 1

    brt_clip = sbox(max(x_min, -18014.0), 1000.0, min(x_max, -17962.0), 2000.0)
    if not brt_clip.is_empty and brt_clip.bounds[2] - brt_clip.bounds[0] > 0.4:
        brt_box = corridor_band_x(wb_v_pts, -9.5, 4.8, FS_COS_V).intersection(brt_clip)
        emit_world_poly(root, brt_box, 8.58, 9.55, p["brt_silver"], clip_box)
        emit_world_poly(root, brt_box.buffer(-0.18), 9.55, 12.15, p["brt_glass"], clip_box)
        emit_world_poly(root, brt_box, 12.15, 13.05, p["brt_blue"], clip_box)
        emit_world_poly(root, brt_box.buffer(0.15), 13.05, 13.25, p["brt_silver"], clip_box)


def _build_south_stair_eastern_toe_h05(root, p: dict) -> None:
    """Emit `X >= -18000.0` portion of South 3-Flight Straight Stair (`下跑` east steps + red-brick pad + staggered U-barriers)."""
    ox, oy, _ = ORIGIN
    s0, s1 = 15.75, 20.87
    z0, z1 = 2.120, 0.185
    n_steps = 16
    ds = (s1 - s0) / n_steps
    dz = (z0 - z1) / n_steps

    for k in range(1, n_steps + 1):
        sa = s0 + (k - 1) * ds
        sb = s0 + k * ds
        zt = z0 - k * dz
        zb_step = max(0.145, zt - 0.26)
        emit_world_poly(root, _st_rect_poly(sa - 0.01, sb, -0.82, 0.82), zb_step, zt, p["walk_white"], SEAM_CLIP_H05)
        emit_world_poly(root, _st_rect_poly(sb - 0.045, sb, -0.80, 0.80), zt - 0.016, zt + 0.002, p["walk_nosing"], SEAM_CLIP_H05)
        for sub in (0, 1):
            ssa = sa + 0.5 * sub * ds
            ssb = sa + 0.5 * (sub + 1) * ds
            t_mid = ((ssa + ssb) * 0.5 - s0) / (s1 - s0)
            zm = z0 - t_mid * (z0 - z1)
            zb_str = max(0.145, zm - 0.34)
            for u_a, u_b in ((-0.96, -0.82), (0.82, 0.96)):
                emit_world_poly(root, _st_rect_poly(ssa - 0.005, ssb + 0.005, u_a, u_b), zb_str, zm + 0.02, p["overpass_girder"], SEAM_CLIP_H05)
                emit_world_poly(root, _st_rect_poly(ssa - 0.005, ssb + 0.005, u_a - 0.005, u_b + 0.005), zm + 0.02, zm + 0.16, p["walk_white"], SEAM_CLIP_H05)

    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    ca, sa_y = math.cos(ST_YAW), math.sin(ST_YAW)
    for u_r in (-0.89, 0.89):
        s_seam = (-18000.0 - ST_WX0 + u_r * sa_y) / ca
        ra, rb = max(s0, s_seam + 0.045), s1
        if rb - ra > 0.08:
            za = (z0 + 0.15) - ((ra - s0) / (s1 - s0)) * (z0 - z1)
            zb = (z0 + 0.15) - ((rb - s0) / (s1 - s0)) * (z0 - z1)
            _guardrail_run(st_sc, ra, u_r, za, rb, u_r, zb, p["rail_picket"], p["rail_silver"], height=0.92, spacing=0.18, end_posts=(False, True))

    # Red-brick buffer landing pad (`下口红砖平台`, `s = 20.87 -> 23.60`) & Staggered Anti-E-Bike U-Barriers (`错位 U 栏`)!
    emit_world_poly(root, _st_rect_poly(20.87, 23.60, -1.04, 1.04), 0.145, 0.182, p["podium_stone"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(20.95, 23.48, -0.92, 0.92), 0.180, 0.188, p["pad_brick"], SEAM_CLIP_H05)
    for u_r in (-0.89, 0.89):
        _guardrail_run(st_sc, 20.87, u_r, 0.188, 22.45, u_r, 0.188, p["rail_picket"], p["rail_silver"], height=0.94, spacing=0.18)
    for s_u, ua, ub in ((22.35, -0.82, 0.12), (23.15, -0.12, 0.82)):
        st_sc.cylinder((s_u, ua, 0.185), (s_u, ua, 1.04), 0.036, p["rail_silver"], 8)
        st_sc.cylinder((s_u, ub, 0.185), (s_u, ub, 1.04), 0.036, p["rail_silver"], 8)
        st_sc.beam((s_u, ua, 1.02), (s_u, ub, 1.02), 0.072, 0.072, p["rail_silver"])
        st_sc.beam((s_u, ua, 0.56), (s_u, ub, 0.56), 0.048, 0.048, p["rail_picket"])


def _build_fushi_piers_and_streetwalls(root, p: dict) -> None:
    """Twin-column portal pier bents with rainwater downspouts (`门墩雨落管`, `H05-YS`), south stair toe & streetwalls."""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)
    fs_road_union, _, _, _, _, _ = build_fushi_corridor_polys()
    road_avoid = fs_road_union.buffer(0.45)

    # 1. Twin-Column Portal Pier Bents (`py_off in (-8.80, -0.45)` inside dark-red separator island + vertical rainwater downspouts!)
    for wx_b in (-17980.0, -17948.0, -17920.0, -17879.0):
        yc_v = 0.5 * (y_interp(FS_WB_VIADUCT_PTS, wx_b) + y_interp(FS_EB_VIADUCT_PTS, wx_b))
        b_sc = root.child((wx_b - ox, yc_v - oy, 0.0), bent_yaw)
        for py_off in (-8.80, -0.45):
            b_sc.box((0.0, py_off, 2.92), (1.65, 1.55, 5.52), p["conc_pier"])
            b_sc.box((0.0, py_off, 0.32), (1.85, 1.75, 0.32), p["conc_beam"])
        b_sc.box((0.0, 0.0, 6.20), (1.85, 23.8, 1.12), p["conc_beam"])
        for yg_b in (-10.75, -7.75, -4.45, -1.45, 1.45, 4.45, 7.75, 10.75):
            b_sc.box((0.0, yg_b, 6.77), (0.95, 0.85, 0.14), p["expansion_seam"])
        b_sc.beam((0.0, 0.3, 5.35), (0.0, 11.6, 6.15), 1.65, 0.76, p["conc_beam"])
        b_sc.beam((0.0, -9.4, 5.55), (0.0, -11.6, 6.15), 1.65, 0.68, p["conc_beam"])
        # Grey-white twin vertical rainwater downspouts (`门墩灰白双竖向雨落管`, `BD_009 H05-YS-F/R` common anchor #1!)
        for side_x in (-0.86, 0.86):
            for y_dp, y_top in ((-9.62, -11.8), (0.38, 11.8)):
                b_sc.cylinder((side_x, y_dp, 0.18), (side_x, y_dp, 5.56), 0.052, p["drain_pipe"], 8)
                b_sc.cylinder((side_x, y_dp, 5.56), (side_x, y_top, 6.72), 0.048, p["drain_pipe"], 8)

    # Eastern toe of South 3-Flight Straight Stair (`X >= -18000.0`) + stone retaining wall continuation (`H04-ND-R`)
    _build_south_stair_eastern_toe_h05(root, p)
    s_ret_wall = corridor_band_x(FS_EB_GROUND_PTS, -14.20, -13.55, FS_COS_EB).intersection(sbox(-18000.0, 1480.0, -17988.0, 1700.0))
    emit_world_poly(root, s_ret_wall, 0.14, 2.85, p["podium_stone"], SEAM_CLIP_H05)
    emit_world_poly(root, s_ret_wall.buffer(0.06), 2.85, 3.02, p["walk_white"], SEAM_CLIP_H05)

    yc_sg = 0.5 * (y_interp(FS_WB_VIADUCT_PTS, -17948.0) + y_interp(FS_EB_VIADUCT_PTS, -17948.0))
    sg_eb = root.child((-17948.0 - ox, yc_sg - oy, 0.0), bent_yaw)
    sg_eb.box((-1.02, -7.2, 6.18), (0.10, 5.8, 1.35), p["accent_green"])
    sg_eb.text_3d("↑ 西四环 · 晋元桥   玉泉路 ↕", (-1.10, -7.2, 6.18), 0.34, p["sign_white"], local_yaw=-0.5 * math.pi, max_width=5.2, bold=True, depth=0.02)

    yc_wb = 0.5 * (y_interp(FS_WB_VIADUCT_PTS, -17980.0) + y_interp(FS_EB_VIADUCT_PTS, -17980.0))
    sg_wb = root.child((-17980.0 - ox, yc_wb - oy, 0.0), bent_yaw)
    sg_wb.box((1.02, 7.6, 6.18), (0.10, 5.8, 1.35), p["accent_blue"])
    sg_wb.text_3d("↑ 金安桥 · 西五环   砂石厂路 →", (1.10, 7.6, 6.18), 0.34, p["sign_white"], local_yaw=0.5 * math.pi, max_width=5.2, bold=True, depth=0.02)

    dragon_seal = Polygon([(-17850.1, 1650.1), (-17849.1, 1607.6), (-17802.9, 1607.1), (-17802.9, 1651.0)])
    _emit_poly(root, dragon_seal, 0.14, 4.2, p["podium_stone"], road_avoid=road_avoid)
    for fi_d in range(3):
        zfd = 4.2 + fi_d * 3.8
        _emit_poly(root, dragon_seal, zfd, zfd + 1.35, p["park_brick"], road_avoid=road_avoid)
        _emit_poly(root, dragon_seal.buffer(-0.22), zfd + 1.35, zfd + 3.50, p["win_glass"], road_avoid=road_avoid)
        _emit_poly(root, dragon_seal, zfd + 3.50, zfd + 3.80, p["podium_stone"], road_avoid=road_avoid)

    north_fushi_blocks = (
        (-17972.0, 14.5, 36.0, 11.0, 3, "res_warm", "阜石路便民超市 · 餐饮"),
        (-17934.0, 14.5, 24.0, 11.0, 4, "res_cream", "玉泉社区服务中心"),
        (-17962.0, 31.0, 42.0, 13.5, 9, "res_cream", ""),
        (-17870.0, 16.0, 28.0, 12.0, 6, "res_warm", ""),
    )
    for wx_nb, v_nb, blen, bdep, bnfl, bcol, title_n in north_fushi_blocks:
        wy_nb = y_interp(FS_WB_GROUND_PTS, wx_nb) + v_nb / FS_COS_WB
        nsc = root.child((wx_nb - ox, wy_nb - oy, 0.14), bent_yaw)
        bzh = 3.8 + (bnfl - 1) * 3.05
        nsc.box((0.0, 0.0, 1.9), (blen, bdep, 3.8), p["shop_glass"] if title_n else p["podium_stone"])
        if title_n:
            nsc.box((0.0, -0.5 * bdep + 0.10, 3.78), (blen - 0.8, 0.34, 0.76), p["fascia_red"])
            nsc.text_3d(title_n, (0.0, -0.5 * bdep - 0.10, 3.78), 0.34, p["sign_white"], local_yaw=0.0, max_width=blen - 3.0, bold=True, depth=0.03)
        for fi_n in range(bnfl - 1):
            zfn = 3.8 + fi_n * 3.05
            nsc.box((0.0, 0.0, zfn + 0.52), (blen, bdep, 1.04), p[bcol])
            nsc.box((0.0, 0.0, zfn + 1.95), (blen - 0.4, bdep - 0.4, 1.75), p["win_glass"])
            nsc.box((0.0, 0.0, zfn + 2.92), (blen + 0.16, bdep + 0.16, 0.24), p["podium_stone"])
        nsc.box((0.0, 0.0, bzh + 0.28), (blen + 0.30, bdep + 0.30, 0.55), p["podium_stone"])

    # Shifted west edge of first south commercial block to `-17966` (`len = 34`) so `X = -18000..-17987` south stair toe stays open!
    south_fushi_podiums = (
        (-17967.0, 34.0, 3, "京西社区生鲜 · 连锁药店", "fascia_red"),
        (-17934.0, 24.0, 4, "玉泉百货 · 汽服", "accent_blue"),
        (-17862.0, 34.0, 4, "阜石东街商业广场", "fascia_red"),
    )
    for wx_sp, len_sp, nfl_sp, title_sp, fcol_k in south_fushi_podiums:
        wy_sp = y_interp(FS_EB_GROUND_PTS, wx_sp) - 18.8 / FS_COS_EB
        sp_sc = root.child((wx_sp - ox, wy_sp - oy, 0.14), bent_yaw)
        dep_sp = 11.0
        zh_sp = 4.0 + (nfl_sp - 1) * 3.2
        sp_sc.box((0.0, 0.0, 2.0), (len_sp - 0.6, dep_sp - 0.8, 4.0), p["shop_glass"])
        n_bays_s = max(2, int(round(len_sp / 5.5)))
        pitch_s = len_sp / n_bays_s
        for kb_s in range(n_bays_s + 1):
            xp_s = -0.5 * len_sp + kb_s * pitch_s
            sp_sc.box((xp_s, 0.5 * dep_sp - 0.35, 0.5 * zh_sp), (0.66, 0.70, zh_sp), p["podium_stone"])
        sp_sc.box((0.0, 0.5 * dep_sp - 0.10, 3.85), (len_sp - 0.8, 0.34, 0.78), p[fcol_k])
        sp_sc.text_3d(title_sp, (0.0, 0.5 * dep_sp + 0.10, 3.85), 0.34, p["sign_white"], local_yaw=math.pi, max_width=len_sp - 3.5, bold=True, depth=0.03)
        for fi_s in range(nfl_sp - 1):
            zf_s = 4.0 + fi_s * 3.2
            sp_sc.box((0.0, 0.0, zf_s + 0.52), (len_sp, dep_sp, 1.04), p["res_cream"] if fi_s % 2 == 0 else p["res_terracotta"])
            sp_sc.box((0.0, 0.0, zf_s + 1.98), (len_sp - 0.45, dep_sp - 0.45, 1.82), p["win_glass"])
            sp_sc.box((0.0, 0.0, zf_s + 3.05), (len_sp + 0.15, dep_sp + 0.15, 0.28), p["podium_stone"])

    for wx_sr, v_sr, nf_sr in ((-17966.0, -37.0, 10), (-17858.0, -36.0, 9)):
        wy_sr = y_interp(FS_EB_GROUND_PTS, wx_sr) + v_sr / FS_COS_EB
        rs = root.child((wx_sr - ox, wy_sr - oy, 0.14), bent_yaw)
        zh_sr = 3.6 + nf_sr * 2.95
        rs.box((0.0, 0.0, 1.8), (38.0, 14.0, 3.6), p["podium_stone"])
        for fi_r in range(nf_sr):
            zfr = 3.6 + fi_r * 2.95
            rs.box((0.0, 0.0, zfr + 0.52), (38.0, 14.0, 1.04), p["res_cream"])
            rs.box((0.0, 0.0, zfr + 1.88), (37.5, 13.5, 1.65), p["win_glass"])
            rs.box((0.0, 0.0, zfr + 2.82), (38.2, 14.2, 0.24), p["podium_stone"])
        for col_x in (-11.5, 0.0, 11.5):
            rs.box((col_x, 7.05, 0.5 * zh_sr), (3.8, 0.30, zh_sr), p["res_terracotta"])


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    next_id = _build_north_tiancun_retail_podiums(root, p)
    _build_south_tiancun_streetfront_and_slabs(root, p, next_id)
    build_fushi_viaduct_span(root, p, FS_WB_VIADUCT_PTS, FS_EB_VIADUCT_PTS, -18000.0, -17852.0, VIADUCT_CLIP)
    _build_fushi_piers_and_streetwalls(root, p)
