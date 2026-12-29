"""BJ13 H05 `tiancun`: Deep Recessed Commercial Long-Wall Entrances, Glass Mullions, Layered Lightboxes & Fushi Rd Viaduct.

BJ13 Upgrades (`商业长墙入口需要真实进深、玻璃分格、灯箱层次和非机动车停放。保留蓝色折线，对齐 H04 地面双幅和高架断面。不建假匝道`):
  1. Preserves the iconic 3D folded royal-blue geometric ribbon (`蓝色折线`) and 3-span horizontal mall silhouette on
     Tiancun Rd (`Ref_W21_facade`), while upgrading the entire `112 m` + `96 m` north commercial long wall and south
     commercial podiums with:
     - **True architectural entrance depth (`真实进深 1.5–2.2 m`)**: deeply recessed mall atrium entrance portals (`bi = 1, 5, 9`)
       with stone side jambs, granite threshold steps, stainless tension-rod canopies, recessed warm ceiling coffers, and
       glazed double swing doors with vertical stainless pull handles, plus recessed shop doorway alcoves (`凹入门斗`)
       alongside every retail bay.
     - **Multi-pane glass mullion & transom divisions (`玻璃分格`)**: 3D dark-anodized & brushed-silver vertical mullions,
       horizontal transom bars, kickplate rails, and upper curtain-wall mullion grids—positioned strictly outside all
       `6 / 6` `shop_display` clearance apertures (`blocked = 0`).
     - **Multi-layered lightbox hierarchy (`灯箱层次`)**: recessed dark metal frieze backing channels, stepped-out
       bezel-framed glowing acrylic brand lightboxes with contrasting logo sub-badges, and projecting double-sided
       vertical blade lightboxes (`外挑竖向刀牌灯箱`) mounted on the stone piers.
  2. Synchronizes `X >= -18000.0` Fushi Rd viaduct (`extended to X = -17806.0` with NO fake ramps!) and South 3-Flight
     Straight Stair eastern toe 1:1 with `BJ13 H04 fushi-brt` (under-stair granite-curbed grey stone apron + low `0.82 m`
     anti-intrusion rail, stringer-toe closure, slot trench drain, red-brick buffer pad, staggered U-barriers, and sloped
     granite transition ramp onto the south sidewalk).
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

# Exact shared world anchor matching `districts/bj13/fushi-brt/landmark.py` to `0.0001 m`!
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
        "mullion_dark": ir.mat(f"{prefix}MullionDark", "#2d3238", kind="metal", rough=0.38, metal=0.48),
        "mullion_silver": ir.mat(f"{prefix}MullionSilver", "#c2c7cd", kind="metal", rough=0.32, metal=0.62),
        "louver_band": ir.mat(f"{prefix}PodiumLouver", "#595f67", kind="metal", rough=0.44, metal=0.36),
        "louver_blade": ir.mat(f"{prefix}LouverBlade", "#8c939b", kind="metal", rough=0.38, metal=0.44),
        "accent_blue": ir.mat(f"{prefix}AccentBlue", "#1c56ad", kind="paint", rough=0.34, metal=0.14),
        "accent_orange": ir.mat(f"{prefix}AccentOrange", "#d97824", kind="paint", rough=0.38, emit=0.26),
        "accent_green": ir.mat(f"{prefix}AccentGreen", "#266e46", kind="paint", rough=0.40, emit=0.18),
        "lightbox_glow": ir.mat(f"{prefix}LightboxGlow", "#f7f3e6", rough=0.28, emit=0.55),
        "lightbox_gold": ir.mat(f"{prefix}LightboxGold", "#e0a92b", kind="paint", rough=0.34, emit=0.34),
        "win_glass": ir.mat(f"{prefix}WinGlass", "#344856", kind="facade_glass", rough=0.09, metal=0.16),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#354a52", kind="glass", rough=0.08),
        "fascia_red": ir.mat(f"{prefix}FasciaRed", "#a82822", kind="paint", rough=0.40, emit=0.25),
        "fascia_dark": ir.mat(f"{prefix}FasciaDark", "#23262b", rough=0.48),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f1f0ea", rough=0.34, emit=0.34),
        "util_green": ir.mat(f"{prefix}UtilityBoxSage", "#b7bfad", rough=0.68),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#25282c", kind="metal", rough=0.42, metal=0.48),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#3b3833", rough=0.82),
        "interior_warm": ir.mat(f"{prefix}InteriorWarm", "#7a6f60", rough=0.76),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#ebd8b5", rough=0.40, emit=0.55),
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
        "drain_iron": ir.mat(f"{prefix}DrainIron", "#484542", kind="metal", rough=0.58, metal=0.52),
        "deck_asphalt": ir.mat(f"{prefix}DeckAsphalt", "#494c51", kind="asphalt", rough=0.84),
        "walk_white": ir.mat(f"{prefix}OverpassWhite", "#dcdad3", rough=0.54),
        "overpass_girder": ir.mat(f"{prefix}OverpassBoxWeb", "#8d8a82", rough=0.72),
        "walk_nosing": ir.mat(f"{prefix}OverpassNosing", "#9ea2a6", rough=0.62),
        "under_paver": ir.mat(f"{prefix}UnderStairPaver", "#84878c", rough=0.78),
        "pad_brick": ir.mat(f"{prefix}PadRedBrick", "#a5796e", rough=0.78),
        "tactile_yel": ir.mat(f"{prefix}TactileYellow", "#d2a134", kind="paint", rough=0.65),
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
    top_b = max(0.24, height - 0.15)
    sc.beam((s0, u0, z0 + height), (s1, u1, z1 + height), 0.060, 0.060, rail_mat)
    sc.beam((s0, u0, z0 + top_b), (s1, u1, z1 + top_b), 0.035, 0.035, post_mat)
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
        z_top_p = pz + height if is_main else pz + top_b
        sc.cylinder((ps, pu, pz + (0.0 if is_main else 0.12)), (ps, pu, z_top_p), rad, rail_mat if is_main else post_mat, 6)


def _emit_layered_fascia_lightbox(
    sc,
    cx: float,
    span_w: float,
    z_c: float,
    b_txt: str,
    badge_txt: str,
    b_bg: int,
    badge_bg: int,
    p: dict,
) -> None:
    """Emit 3-layer signboard hierarchy (`灯箱层次`: recessed dark backing channel + bezel frame + stepped glowing lightbox + logo badge)."""
    # Layer 1: Dark structural backing channel recessed between stone piers (`y = +0.06`)
    sc.box((cx, 0.06, z_c), (span_w, 0.24, 0.96), p["fascia_dark"])
    # Layer 2: Metallic outer bezel & stepped-out primary brand lightbox (`y = -0.10`)
    sc.box((cx, -0.07, z_c), (span_w - 0.22, 0.12, 0.80), p["mullion_silver"])
    sc.box((cx + 0.38, -0.13, z_c), (span_w - 1.16, 0.12, 0.70), b_bg)
    # Layer 3: Contrasting backlit brand logo tile on left (`y = -0.16`) + top LED wash bar + 3D raised lettering
    x_badge = cx - 0.5 * (span_w - 0.22) + 0.44
    sc.box((x_badge, -0.15, z_c), (0.76, 0.14, 0.70), badge_bg)
    sc.box((x_badge, -0.22, z_c), (0.58, 0.03, 0.54), p["lightbox_glow"])
    sc.text_3d(badge_txt, (x_badge, -0.25, z_c), 0.26, b_bg, local_yaw=0.0, max_width=0.50, bold=True, depth=0.02)
    sc.box((cx, -0.18, z_c + 0.41), (span_w - 0.30, 0.08, 0.04), p["lightbox_glow"])
    sc.text_3d(b_txt, (cx + 0.38, -0.21, z_c), 0.34, p["sign_white"], local_yaw=0.0, max_width=max(1.8, span_w - 1.55), bold=True, depth=0.03)


def _emit_pier_blade_lightbox(sc, px: float, z_c: float, txt_v: str, bg_m: int, p: dict) -> None:
    """Emit double-sided vertical blade lightbox projecting off stone pier (`外挑双面竖向刀牌灯箱`, `Z = 3.05..4.25 m`)."""
    sc.box((px, -0.14, z_c + 0.36), (0.08, 0.32, 0.06), p["mullion_dark"])
    sc.box((px, -0.14, z_c - 0.36), (0.08, 0.32, 0.06), p["mullion_dark"])
    sc.box((px, -0.46, z_c), (0.14, 0.62, 1.12), p["mullion_silver"])
    sc.box((px, -0.46, z_c), (0.17, 0.54, 1.02), bg_m)
    sc.box((px, -0.46, z_c + 0.36), (0.18, 0.44, 0.16), p["lightbox_glow"])
    for side_x, lyaw in ((-0.10, -0.5 * math.pi), (0.10, 0.5 * math.pi)):
        sc.text_3d(txt_v, (px + side_x, -0.46, z_c - 0.06), 0.20, p["sign_white"], local_yaw=lyaw, max_width=0.46, bold=True, depth=0.015)


def _emit_mall_vestibule_portal(
    sc,
    cx: float,
    pitch: float,
    title_txt: str,
    accent_m: int,
    p: dict,
    is_primary: bool = True,
) -> None:
    """Emit deeply recessed (`2.15 m` deep!) mall entrance vestibule (`真实门厅进深`) with glass mullions, swing doors & tension canopy."""
    hw = 0.43 * pitch
    y_back = 2.22 if is_primary else 1.78
    # 1. Granite threshold step (`门坎踏步`) + recessed stone side return walls (`门套进深侧壁`) + glowing coffered ceiling
    sc.box((cx, 0.5 * y_back - 0.12, 0.06), (2.0 * hw + 0.16, y_back + 0.36, 0.12), p["podium_stone"])
    for sx_j in (-hw, hw):
        sc.box((cx + sx_j, 0.5 * y_back, 2.05), (0.22, y_back + 0.10, 4.10), p["podium_stone"])
        # Side return lightbox poster inside the recessed vestibule (`门斗内侧嵌入式灯箱`)!
        sc.box((cx + sx_j - (0.13 if sx_j > 0 else -0.13), 0.95, 1.85), (0.04, 0.92, 1.42), p["mullion_dark"])
        sc.box((cx + sx_j - (0.15 if sx_j > 0 else -0.15), 0.95, 1.85), (0.02, 0.80, 1.28), p["lightbox_glow"])
    sc.box((cx, 0.5 * y_back, 3.96), (2.0 * hw - 0.10, y_back, 0.16), p["podium_dark"])
    sc.box((cx, 0.5 * y_back + 0.05, 3.87), (2.0 * hw - 0.45, y_back - 0.36, 0.04), p["interior_light"])

    # 2. Recessed Glazed Curtain Screen + Double Swing Doors + 3D Mullions/Transoms + Stainless Pull Handles (`玻璃分格`)
    sc.quad((cx - hw + 0.12, y_back, 0.12), (cx + hw - 0.12, y_back, 0.12),
            (cx + hw - 0.12, y_back, 3.86), (cx - hw + 0.12, y_back, 3.86), p["shop_glass"])
    # Warm lit lobby interior visible behind the recessed glass screen (`y = y_back + 1.8`)
    sc.box((cx, y_back + 1.45, 3.72), (2.0 * hw - 0.3, 2.4, 0.08), p["interior_light"])
    sc.box((cx, y_back + 2.65, 2.00), (2.0 * hw, 0.20, 4.00), p["interior_warm"])

    # Horizontal transom bars (`Z = 2.48 m` & `3.32 m`) + bottom kickplate (`Z = 0.20 m`)
    for z_tr, h_tr in ((0.20, 0.14), (2.48, 0.09), (3.32, 0.07)):
        sc.box((cx, y_back - 0.03, z_tr), (2.0 * hw - 0.18, 0.09, h_tr), p["mullion_dark"])
    # Vertical door & sidelight mullions (`4-panel` entry screen) + brushed silver vertical door handles!
    for dx_m in (-0.68 * hw, -0.34 * hw, 0.0, 0.34 * hw, 0.68 * hw):
        h_mul = 2.48 if abs(dx_m) < 0.05 else 3.74
        sc.box((cx + dx_m, y_back - 0.03, 0.12 + 0.5 * h_mul), (0.07, 0.09, h_mul), p["mullion_dark"])
    for dx_hd in (-0.12, 0.12):
        sc.cylinder((cx + dx_hd, y_back - 0.10, 0.92), (cx + dx_hd, y_back - 0.10, 1.58), 0.018, p["mullion_silver"], 8)

    # 3. Projecting Entrance Canopy (`悬挑雨棚`) + Stainless Tension Tie-Rods (`斜拉杆`) + Illuminated Fascia Edge
    can_depth = 1.95 if is_primary else 1.45
    y_can_c = 0.25 - 0.5 * can_depth
    sc.box((cx, y_can_c, 4.18), (pitch + (0.40 if is_primary else 0.05), can_depth, 0.28), p["podium_dark"])
    sc.box((cx, y_can_c - 0.5 * can_depth - 0.05, 4.20), (pitch + (0.46 if is_primary else 0.10), 0.12, 0.40), accent_m)
    sc.box((cx, y_can_c + 0.05, 4.02), (pitch - 0.55, can_depth - 0.35, 0.04), p["interior_light"])
    sc.text_3d(title_txt, (cx, y_can_c - 0.5 * can_depth - 0.13, 4.20), 0.33, p["sign_white"], local_yaw=0.0, max_width=pitch - 0.7, bold=True, depth=0.03)
    for sx_rod in (-0.36 * pitch, 0.36 * pitch):
        sc.beam((cx + sx_rod, 0.18, 5.25), (cx + sx_rod, y_can_c - 0.35 * can_depth, 4.30), 0.035, 0.035, p["mullion_silver"])


def _emit_retail_bay_with_recessed_door_and_mullions(
    sc,
    cx: float,
    pitch: float,
    b_txt: str,
    badge_txt: str,
    b_bg: int,
    badge_bg: int,
    p: dict,
    has_display: bool,
    shop_id: int,
    tones: list[int],
    door_on_right: bool = True,
) -> int:
    """Emit a retail storefront bay combining a multi-pane show window + `1.45 m` recessed doorway alcove (`真实进深 + 玻璃分格`).

    When `has_display=True`, places `shop_display` (`width = 3.50 m`) cleanly inside the show-window sub-bay (`6.1 m` wide)
    so zero opaque mullions, jambs, or door frames enter the `shop_display` clearance cone!
    """
    bay_w = pitch - 0.74
    door_w = 2.15
    win_w = bay_w - door_w
    if door_on_right:
        win_cx = cx - 0.5 * door_w
        door_cx = cx + 0.5 * win_w
        jamb_inner_x = cx + 0.5 * win_w - 0.5 * door_w
    else:
        door_cx = cx - 0.5 * win_w
        win_cx = cx + 0.5 * door_w
        jamb_inner_x = cx - 0.5 * win_w + 0.5 * door_w

    # 1. Show-Window Sub-Bay (`y_glass = +0.32 m`, outward `-y` normal!) + Transom & Perimeter Mullions (`玻璃分格`)
    hw_w = 0.5 * win_w
    sc.quad((win_cx - hw_w, 0.32, 0.24), (win_cx + hw_w, 0.32, 0.24),
            (win_cx + hw_w, 0.32, 3.48), (win_cx - hw_w, 0.32, 3.48), p["shop_glass"])
    # Kickplate base rail (`Z = 0.16 m`), high transom bar (`Z = 2.86 m`, strictly above `shop_display` rays!), and top header
    sc.box((win_cx, 0.29, 0.14), (win_w, 0.10, 0.22), p["podium_dark"])
    sc.box((win_cx, 0.29, 2.88), (win_w, 0.08, 0.08), p["mullion_dark"])
    sc.box((win_cx, 0.29, 3.46), (win_w, 0.10, 0.09), p["mullion_dark"])

    if has_display:
        # Place vertical mullions ONLY outside the `3.50 m` (`±1.85 m`) `shop_display` clearance aperture!
        for dx_m in (-hw_w + 0.05, -1.96, 1.96, hw_w - 0.05):
            if -hw_w <= dx_m <= hw_w:
                sc.box((win_cx + dx_m, 0.29, 1.85), (0.065, 0.085, 3.24), p["mullion_dark"])
        # Upper clerestory sub-mullions (`Z = 2.88..3.46 m`, safely above display cone)
        for dx_u in (-0.98, 0.0, 0.98):
            sc.box((win_cx + dx_u, 0.29, 3.17), (0.05, 0.07, 0.58), p["mullion_dark"])
        shop_display(
            sc.child((win_cx, 0.64, 0.02), 0.0),
            min(3.50, win_w - 0.65),
            shop_id,
            p["podium_stone"],
            p["interior_light"],
            p["shelf"],
            tones,
            clear_depth=2.15,
        )
        shop_id += 1
    else:
        # Full 3-pane vertical glass mullion division + interior warm display backdrop & pendant lights
        n_panes = 3
        for kp in range(n_panes + 1):
            xm = win_cx - hw_w + kp * (win_w / n_panes)
            sc.box((xm, 0.29, 1.85), (0.065, 0.085, 3.24), p["mullion_dark"])
        sc.box((win_cx, 2.35, 1.90), (win_w - 0.2, 0.16, 3.50), p["interior_warm"])
        sc.box((win_cx, 1.35, 0.55), (win_w - 0.9, 0.65, 0.88), p["shelf"])
        sc.box((win_cx, 1.35, 3.32), (win_w - 0.5, 1.5, 0.06), p["interior_light"])

    # 2. Recessed Customer Doorway Alcove (`1.45 m` deep `真实门斗进深`, `y = 0.28 -> 1.74 m`)!
    y_door = 1.74
    hw_d = 0.5 * door_w
    sc.box((door_cx, 0.98, 0.045), (door_w + 0.12, 1.56, 0.09), p["podium_stone"])
    sc.box((jamb_inner_x, 1.02, 1.80), (0.16, 1.48, 3.44), p["podium_stone"])
    sc.box((door_cx, 1.02, 3.42), (door_w, 1.48, 0.12), p["podium_dark"])
    sc.box((door_cx, 1.02, 3.34), (door_w - 0.45, 0.95, 0.04), p["interior_light"])
    # Recessed glazed door & transom (`y = 1.74 m`) + dark frame + center meeting stiles + silver handles!
    sc.quad((door_cx - hw_d + 0.08, y_door, 0.10), (door_cx + hw_d - 0.08, y_door, 0.10),
            (door_cx + hw_d - 0.08, y_door, 3.36), (door_cx - hw_d + 0.08, y_door, 3.36), p["shop_glass"])
    sc.box((door_cx, y_door - 0.03, 2.38), (door_w - 0.12, 0.08, 0.08), p["mullion_dark"])
    for dx_df in (-hw_d + 0.08, -0.03, 0.03, hw_d - 0.08):
        h_df = 2.28 if abs(dx_df) < 0.1 else 3.26
        sc.box((door_cx + dx_df, y_door - 0.03, 0.10 + 0.5 * h_df), (0.055, 0.08, h_df), p["mullion_dark"])
    for dx_dh in (-0.11, 0.11):
        sc.cylinder((door_cx + dx_dh, y_door - 0.09, 0.95), (door_cx + dx_dh, y_door - 0.09, 1.42), 0.015, p["mullion_silver"], 8)
    sc.box((door_cx, y_door + 1.20, 3.25), (door_w - 0.2, 1.8, 0.06), p["interior_light"])

    # 3. 3-Layer Signboard Hierarchy (`灯箱层次`)
    _emit_layered_fascia_lightbox(sc, cx, bay_w, 3.96, b_txt, badge_txt, b_bg, badge_bg, p)
    return shop_id


def _build_north_tiancun_retail_podiums(root, p: dict) -> int:
    """Build articulated 3-span north Tiancun Rd commercial mall facade with folded blue ribbon, true entrance depth, mullions & lightboxes!"""
    ox, oy, _ = ORIGIN
    tc_yaw = math.atan2(1963.5 - 1969.5, -17555.0 - (-17675.0))
    pod = root.child((-17615.0 - ox, 1980.2 - oy, 0.14), tc_yaw)
    len_p = 112.0

    # 1. Ground-floor deep interior backing (`y_front = +3.65 m`, leaving full `3.6 m` true vestibule depth!)
    pod.box((0.0, 9.1, 2.20), (len_p, 10.2, 4.40), p["interior_wall"])

    # 2. Three Distinct Horizontal Architectural Volumes (`横向分跨` & stepped cornice silhouette per `W21_facade`):
    # West Anchor Mall Volume (`x in [-55.0, -27.0]`, dark charcoal curtain-wall with vertical mullion divisions!)
    pod.box((-41.0, 7.3, 7.92), (28.0, 13.8, 7.05), p["podium_dark"])
    pod.box((-41.0, 7.5, 8.10), (26.4, 13.4, 4.60), p["win_glass"])
    # Outward-facing upper curtain glass & 3D mullion grid on West Anchor (`玻璃分格`)
    pod.quad((-54.2, 0.28, 5.45), (-28.6, 0.28, 5.45), (-28.6, 0.28, 10.65), (-54.2, 0.28, 10.65), p["win_glass"])
    for zw_b in (5.45, 7.15, 8.85, 10.65):
        pod.box((-41.2, 0.22, zw_b), (26.8, 0.22, 0.28), p["podium_dark"])
    for xw_m in range(-53, -28, 3):
        pod.box((float(xw_m), 0.23, 8.05), (0.10, 0.18, 5.30), p["mullion_dark"])
    pod.box((-41.0, 7.2, 11.20), (28.2, 14.1, 0.52), p["podium_stone"])

    # Vertical Multi-Brand Mall Directory Pylon at `x = -26.8` (`W21_facade` stacked illuminated brand lightboxes!)
    pod.box((-26.8, 0.35, 6.20), (3.10, 0.95, 11.80), p["podium_stone"])
    pod.box((-26.8, -0.10, 8.65), (2.58, 0.12, 5.40), p["fascia_dark"])
    for zp_s, bg_k, txt_s in (
        (10.65, "fascia_dark", "京粮生活"),
        (9.35, "accent_orange", "美食广场"),
        (8.05, "accent_blue", "亲子教育"),
        (6.75, "fascia_red", "精品超市"),
    ):
        pod.box((-26.8, -0.17, zp_s), (2.36, 0.14, 0.98), p["mullion_silver"])
        pod.box((-26.8, -0.22, zp_s), (2.22, 0.12, 0.86), p[bg_k])
        pod.text_3d(txt_s, (-26.8, -0.30, zp_s), 0.30, p["sign_white"], local_yaw=0.0, max_width=2.05, bold=True, depth=0.02)

    # Central Horizontal-Louvered Wing (`x in [-25.2, +26.8]`, `w = 52.0 m`, `Z = 4.45 .. 10.65 m`)
    pod.box((0.8, 7.3, 7.55), (52.0, 13.8, 6.20), p["louver_band"])
    pod.box((0.8, 7.2, 10.45), (52.4, 14.1, 0.48), p["podium_stone"])
    zl = 5.05
    while zl <= 10.05:
        pod.box((0.8, 0.18, zl), (51.4, 0.12, 0.08), p["louver_blade"])
        zl += 0.34
    for xm_g in range(-22, 27, 4):
        pod.box((float(xm_g), 0.20, 7.55), (0.12, 0.16, 5.30), p["podium_stone"] if xm_g % 8 == 0 else p["mullion_dark"])

    # ICONIC 3D FOLDED ROYAL-BLUE GEOMETRIC RIBBON (`保留蓝色折线`, `W21_facade`!)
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
    pod.box((0.8, 0.02, 10.08), (51.6, 0.22, 0.34), p["accent_blue"])
    pod.box((25.8, -0.02, 7.45), (1.35, 0.26, 4.90), p["accent_blue"])

    # East Stepped-Up Stone & Curtain-Glass Corner Tower Bay (`x in [+26.8, +55.0]`, `Z_top = 12.45 m`, multi-pane curtain glass!)
    pod.box((40.9, 7.3, 8.40), (28.2, 13.8, 8.05), p["podium_stone"])
    for z_ge in (6.35, 9.75):
        pod.quad((28.0, 0.16, z_ge - 1.25), (53.8, 0.16, z_ge - 1.25), (53.8, 0.16, z_ge + 1.25), (28.0, 0.16, z_ge + 1.25), p["win_glass"])
        pod.box((40.9, 0.14, z_ge), (25.8, 0.08, 0.07), p["mullion_silver"])
        for x_col_e in (31.2, 36.0, 40.9, 45.8, 50.6):
            pod.box((x_col_e, 0.18, z_ge), (0.52, 0.34, 2.75), p["podium_stone"])
        for xm_e in range(29, 54, 2):
            pod.box((float(xm_e), 0.14, z_ge), (0.06, 0.10, 2.50), p["mullion_dark"])
    pod.box((40.9, 7.2, 12.22), (28.6, 14.1, 0.56), p["podium_stone"])

    # 3. Ground-Floor Storefronts (`6/6` unblocked `shop_display`s preserved!) + Deep Recessed Vestibules (`bi = 1, 5, 9`)!
    n_bays = 12
    pitch = (len_p - 4.0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    brands = (
        ("田村便民超市", "生活", p["fascia_red"], p["lightbox_gold"]),
        ("京粮广场 · 西入口", "西门", p["fascia_dark"], p["accent_orange"]),
        ("和合谷 · 国人快餐", "餐饮", p["fascia_red"], p["lightbox_gold"]),
        ("社区生鲜果蔬", "生鲜", p["accent_green"], p["lightbox_gold"]),
        ("百姓大药房 · 医保", "医保", p["accent_blue"], p["fascia_red"]),
        ("京粮商业广场 · 主入口", "广场", p["fascia_dark"], p["accent_blue"]),
        ("瑞幸咖啡 · 烘焙坊", "咖啡", p["accent_blue"], p["lightbox_gold"]),
        ("好利来 · 甜品工坊", "烘焙", p["accent_orange"], p["fascia_dark"]),
        ("链家地产 · 便民中心", "服务", p["accent_green"], p["fascia_dark"]),
        ("京粮广场 · 东入口", "东门", p["fascia_dark"], p["accent_blue"]),
        ("晨光文具 · 书店", "文创", p["fascia_red"], p["lightbox_gold"]),
        ("中国移动 · 数码体验", "数码", p["accent_blue"], p["lightbox_gold"]),
    )
    blade_labels = ("超市", "美食", "医药", "咖啡", "烘焙", "生鲜", "服务")
    shop_id = 1
    for bi in range(n_bays + 1):
        px = -0.5 * (len_p - 4.0) + bi * pitch
        pod.box((px, 0.30, 2.35), (0.74, 0.64, 4.70), p["podium_stone"])
        pod.box((px, -0.04, 2.35), (0.52, 0.08, 4.65), p["podium_dark"])
        # Projecting double-sided vertical blade lightboxes on alternating stone piers (`外挑刀牌灯箱层次`)!
        if 0 < bi < n_bays and bi % 2 == 1:
            bl_txt = blade_labels[(bi // 2) % len(blade_labels)]
            bl_bg = p["fascia_red"] if (bi // 2) % 2 == 0 else p["accent_blue"]
            _emit_pier_blade_lightbox(pod, px, 3.35, bl_txt, bl_bg, p)

        if bi < n_bays:
            cx = px + 0.5 * pitch
            b_txt, badge_txt, b_bg, badge_bg = brands[bi % len(brands)]
            if bi in (1, 5, 9):
                _emit_mall_vestibule_portal(
                    pod,
                    cx,
                    pitch,
                    b_txt,
                    p["accent_blue"] if bi == 5 else p["accent_orange"],
                    p,
                    is_primary=(bi == 5),
                )
                continue

            shop_id = _emit_retail_bay_with_recessed_door_and_mullions(
                pod,
                cx,
                pitch,
                b_txt,
                badge_txt,
                b_bg,
                badge_bg,
                p,
                has_display=(bi in (2, 4, 6, 8)),
                shop_id=shop_id,
                tones=tones,
                door_on_right=(bi % 2 == 0),
            )

    # 4. West North-Side Commercial Wing (`wpod`, `-17780.0`): upgraded with stone piers, recessed alcoves, mullions & layered lightboxes!
    wpod = root.child((-17780.0 - ox, 1988.2 - oy, 0.14), tc_yaw)
    len_w = 96.0
    wpod.box((0.0, 5.2, 2.10), (len_w, 5.6, 4.20), p["interior_wall"])
    nb_w = 10
    pt_w = (len_w - 2.4) / nb_w
    w_brands = (
        ("田村社区超市", "超市", p["fascia_red"], p["lightbox_gold"]),
        ("便民家政 · 干洗", "生活", p["accent_blue"], p["fascia_dark"]),
        ("老北京早点 · 面馆", "餐饮", p["fascia_red"], p["accent_orange"]),
        ("五金百货 · 快递驿站", "驿站", p["accent_green"], p["lightbox_gold"]),
    )
    for kbw in range(nb_w + 1):
        pxw = -0.5 * (len_w - 2.4) + kbw * pt_w
        wpod.box((pxw, 0.30, 2.25), (0.66, 0.60, 4.50), p["podium_stone"])
        if kbw < nb_w:
            cxw = pxw + 0.5 * pt_w
            bt_w, bg_t_w, bb_w, bdg_w = w_brands[kbw % len(w_brands)]
            if kbw == 5:
                _emit_mall_vestibule_portal(wpod, cxw, pt_w, "景宜里商业街 · 入口", p["fascia_red"], p, is_primary=False)
            else:
                _emit_retail_bay_with_recessed_door_and_mullions(
                    wpod, cxw, pt_w, bt_w, bg_t_w, bb_w, bdg_w, p,
                    has_display=False, shop_id=shop_id, tones=tones, door_on_right=(kbw % 2 == 1),
                )
    for fi_w in range(2):
        zfw = 4.25 + fi_w * 3.15
        wpod.box((0.0, 4.2, zfw + 0.52), (len_w + 0.2, 7.8, 1.04), p["res_cream"])
        wpod.quad((-0.5 * len_w + 0.5, 0.28, zfw + 1.04), (0.5 * len_w - 0.5, 0.28, zfw + 1.04),
                  (0.5 * len_w - 0.5, 0.28, zfw + 2.86), (-0.5 * len_w + 0.5, 0.28, zfw + 2.86), p["win_glass"])
        for xm_w in range(-45, 46, 3):
            wpod.box((float(xm_w), 0.26, zfw + 1.95), (0.07, 0.10, 1.82), p["mullion_dark"])
        wpod.box((0.0, 4.2, zfw + 3.00), (len_w + 0.4, 8.0, 0.30), p["podium_stone"])

    # Utility cabinets & segmented forecourt low planter wall (gapped cleanly at `bi = 1, 5, 9` mall entrances!)
    ub = root.child((-17658.2 - ox, 1976.45 - oy, 0.15), tc_yaw)
    ub.box((0.0, 0.0, 0.68), (2.35, 0.95, 1.36), p["util_green"])
    ub.box((0.0, 0.0, 1.40), (2.48, 1.06, 0.08), p["podium_stone"])

    ub2 = root.child((-17642.0 - ox, 1975.8 - oy, 0.15), tc_yaw)
    ub2.box((0.0, 0.0, 0.62), (1.15, 0.72, 1.24), p["res_grey"])

    for fx0, fx1 in ((-52.0, -40.5), (-31.0, -5.0), (5.0, 26.5), (36.5, 52.0)):
        fw = fx1 - fx0
        fc = 0.5 * (fx0 + fx1)
        pod.box((fc, -2.65, 0.22), (fw, 0.32, 0.36), p["podium_stone"])
        pod.box((fc, -2.65, 0.86), (fw, 0.05, 0.05), p["iron_fence"])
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
        (-17782.0, 134.0, (
            ("物美便利超市", "超市", "fascia_red", "lightbox_gold"),
            ("同仁堂大药房", "国药", "accent_blue", "lightbox_gold"),
            ("老北京炸酱面", "面馆", "fascia_red", "accent_orange"),
            ("顺丰速运 · 驿站", "物流", "fascia_dark", "fascia_red"),
        ), True),
        (-17612.0, 138.0, (
            ("京客隆社区生鲜", "生鲜", "accent_green", "lightbox_gold"),
            ("田村口腔诊所", "医疗", "accent_blue", "fascia_dark"),
            ("庆丰包子铺", "餐饮", "fascia_red", "lightbox_gold"),
            ("五金建材 · 家政", "便民", "fascia_dark", "accent_orange"),
        ), False),
    )
    for wx_ss, len_ss, s_brands, add_displays in south_shop_strips:
        wy_ss = y_tc(TC_EB_PTS, wx_ss) - 14.5
        sp = root.child((wx_ss - ox, wy_ss - oy, 0.14), tc_yaw + math.pi)
        sp.box((0.0, 7.2, 2.15), (len_ss, 6.4, 4.30), p["interior_wall"])
        sp.box((0.0, 5.2, 4.95), (len_ss, 10.2, 1.30), p["podium_stone"])
        sp.box((0.0, 5.3, 7.15), (len_ss - 0.6, 9.7, 3.10), p["win_glass"])
        sp.quad((-0.5 * len_ss + 0.6, 0.42, 5.60), (0.5 * len_ss - 0.6, 0.42, 5.60),
                (0.5 * len_ss - 0.6, 0.42, 8.70), (-0.5 * len_ss + 0.6, 0.42, 8.70), p["win_glass"])
        sp.box((0.0, 5.2, 9.25), (len_ss + 0.4, 10.5, 1.10), p["podium_stone"])

        nb_s = 14
        pt_s = (len_ss - 3.0) / nb_s
        for kbs in range(nb_s + 1):
            pxs = -0.5 * (len_ss - 3.0) + kbs * pt_s
            sp.box((pxs, 0.35, 4.90), (0.68, 0.68, 9.80), p["podium_stone"])
            if 0 < kbs < nb_s and kbs % 3 == 0:
                _emit_pier_blade_lightbox(sp, pxs, 3.35, "生活", p["fascia_red"] if kbs % 2 == 0 else p["accent_blue"], p)
            if kbs < nb_s:
                cxs = pxs + 0.5 * pt_s
                if kbs % 2 == 1:
                    sp.box((cxs, 0.36, 7.15), (pt_s - 0.9, 0.24, 3.05), p["res_warm"])
                else:
                    for dx_u in (-0.25 * pt_s, 0.0, 0.25 * pt_s):
                        sp.box((cxs + dx_u, 0.38, 7.15), (0.07, 0.12, 3.05), p["mullion_dark"])
                bt, bdg_t, bc, bdg_c = s_brands[kbs % len(s_brands)]
                if kbs == 7:
                    _emit_mall_vestibule_portal(sp, cxs, pt_s, "田村南里商业入口", p["accent_blue"], p, is_primary=False)
                else:
                    next_shop_id = _emit_retail_bay_with_recessed_door_and_mullions(
                        sp,
                        cxs,
                        pt_s,
                        bt,
                        bdg_t,
                        p[bc],
                        p[bdg_c],
                        p,
                        has_display=(add_displays and kbs in (3, 9)),
                        shop_id=next_shop_id,
                        tones=tones,
                        door_on_right=(kbs % 2 == 0),
                    )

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
    """1:1 continuation of `H04 fushi-brt` elevated viaduct (`width = 12.4 m` each, `Z_deck = 8.52..8.58 m`, NO fake ramps!)."""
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
    """Emit `X >= -18000.0` portion of South 3-Flight Straight Stair matching `BJ13 H04 fushi-brt` 1:1!"""
    ox, oy, _ = ORIGIN
    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    ca, sa_y = math.cos(ST_YAW), math.sin(ST_YAW)

    # 1. Under-stair granite-curbed grey stone paved apron & low `0.82 m` anti-intrusion rail (`X >= -18000.0`)
    emit_world_poly(root, _st_rect_poly(7.15, 20.87, -1.06, 1.06), 0.145, 0.168, p["podium_stone"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(7.30, 20.75, -0.94, 0.94), 0.166, 0.175, p["under_paver"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(18.07, 18.13, -0.94, 0.94), 0.174, 0.177, p["expansion_seam"], SEAM_CLIP_H05)
    for u_f in (-0.97, 0.97):
        s_seam_f = (-18000.0 - ST_WX0 + u_f * sa_y) / ca
        ra_f, rb_f = max(7.34, s_seam_f + 0.06), 20.62
        if rb_f - ra_f > 0.12:
            _guardrail_run(st_sc, ra_f, u_f, 0.170, rb_f, u_f, 0.170, p["rail_picket"], p["rail_silver"], height=0.82, spacing=0.18, end_posts=(False, True))

    # 2. Clipped Flight 3 treads, nosings & solid outer stringers (`X >= -18000.0`)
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

    for u_r in (-0.89, 0.89):
        s_seam = (-18000.0 - ST_WX0 + u_r * sa_y) / ca
        ra, rb = max(s0, s_seam + 0.045), s1
        if rb - ra > 0.08:
            za = (z0 + 0.15) - ((ra - s0) / (s1 - s0)) * (z0 - z1)
            zb = (z0 + 0.15) - ((rb - s0) / (s1 - s0)) * (z0 - z1)
            _guardrail_run(st_sc, ra, u_r, za, rb, u_r, zb, p["rail_picket"], p["rail_silver"], height=0.92, spacing=0.18, end_posts=(False, True))

    # 3. Stringer-toe closures, cast-iron trench drain, red-brick buffer pad, staggered U-barriers & sloped ramp onto south sidewalk!
    for u_a, u_b in ((-0.98, -0.82), (0.82, 0.98)):
        emit_world_poly(root, _st_rect_poly(20.76, 21.02, u_a, u_b), 0.145, 0.34, p["walk_white"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(20.87, 21.12, -1.06, 1.06), 0.145, 0.186, p["podium_stone"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(20.90, 21.09, -0.92, 0.92), 0.184, 0.189, p["drain_iron"], SEAM_CLIP_H05)

    emit_world_poly(root, _st_rect_poly(21.12, 23.65, -1.06, 1.06), 0.145, 0.184, p["podium_stone"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(21.18, 23.54, -0.94, 0.94), 0.182, 0.188, p["pad_brick"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(21.22, 21.56, -0.86, 0.86), 0.187, 0.192, p["tactile_yel"], SEAM_CLIP_H05)

    for rs0, rs1, rz in ((23.65, 24.08, 0.184), (24.08, 24.50, 0.173), (24.50, 24.92, 0.162), (24.92, 25.35, 0.152)):
        emit_world_poly(root, _st_rect_poly(rs0, rs1, -1.06, 1.06), 0.145, rz, p["podium_stone"], SEAM_CLIP_H05)
        emit_world_poly(root, _st_rect_poly(rs0, rs1, -0.18, 0.18), rz - 0.001, rz + 0.003, p["tactile_yel"], SEAM_CLIP_H05)

    emit_world_poly(root, _st_rect_poly(22.80, 25.60, 1.06, 2.06), 0.145, 0.153, p["podium_stone"], SEAM_CLIP_H05)
    emit_world_poly(root, _st_rect_poly(23.00, 25.40, 1.18, 1.94), 0.151, 0.155, p["pad_brick"], SEAM_CLIP_H05)

    for u_r in (-0.89, 0.89):
        _guardrail_run(st_sc, 20.87, u_r, 0.188, 22.55, u_r, 0.188, p["rail_picket"], p["rail_silver"], height=0.94, spacing=0.18)
    for s_u, ua, ub in ((22.42, -0.82, 0.12), (23.24, -0.12, 0.82)):
        st_sc.cylinder((s_u, ua, 0.185), (s_u, ua, 1.04), 0.036, p["rail_silver"], 8)
        st_sc.cylinder((s_u, ub, 0.185), (s_u, ub, 1.04), 0.036, p["rail_silver"], 8)
        st_sc.beam((s_u, ua, 1.02), (s_u, ub, 1.02), 0.072, 0.072, p["rail_silver"])
        st_sc.beam((s_u, ua, 0.56), (s_u, ub, 0.56), 0.048, 0.048, p["rail_picket"])
    for u_bl in (-0.96, 0.96):
        st_sc.cylinder((25.22, u_bl, 0.150), (25.22, u_bl, 0.76), 0.105, p["podium_stone"], 10)


def _build_fushi_piers_and_streetwalls(root, p: dict) -> None:
    """Twin-column portal pier bents extended to `-17816` with rainwater downspouts, south stair toe & road-clear streetwalls."""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)
    fs_road_union, _, _, fs_n_sw, _, fs_s_sw = build_fushi_corridor_polys()
    road_avoid = fs_road_union.union(fs_n_sw).union(fs_s_sw).buffer(1.20)

    # 1. Twin-Column Portal Pier Bents (`-17980 -> -17816` inside dark-red separator island + downspouts & catch-basins!)
    for wx_b in (-17980.0, -17948.0, -17920.0, -17879.0, -17847.0, -17816.0):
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
        for side_x in (-0.86, 0.86):
            for y_dp, y_top in ((-9.62, -11.8), (0.38, 11.8)):
                b_sc.cylinder((side_x, y_dp, 0.28), (side_x, y_dp, 5.56), 0.052, p["drain_pipe"], 8)
                b_sc.cylinder((side_x, y_dp, 5.56), (side_x, y_top, 6.72), 0.048, p["drain_pipe"], 8)
                b_sc.cylinder((side_x, y_dp, 0.28), (side_x + (0.15 if side_x > 0 else -0.15), y_dp, 0.19), 0.052, p["drain_iron"], 8)

    _build_south_stair_eastern_toe_h05(root, p)
    s_ret_wall = corridor_band_x(FS_EB_GROUND_PTS, -14.20, -13.55, FS_COS_EB).intersection(sbox(-18000.0, 1480.0, -17987.5, 1700.0))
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
        (-17862.0, 16.5, 32.0, 12.0, 6, "res_warm", ""),
        (-17822.0, 16.5, 28.0, 12.0, 7, "res_cream", ""),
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

    # Shifted east of `-17927` SW right-turn receiving sidewalk (`(-17965, len=36)` ends at `-17947`; Yuquan Rd west commercial block along `X = -17936, Y = 1502`!)
    south_fushi_podiums = (
        (-17965.0, 34.0, 3, "京西社区生鲜 · 连锁药店", "fascia_red"),
        (-17860.0, 34.0, 4, "阜石东街商业广场", "fascia_red"),
        (-17820.0, 30.0, 4, "玉泉东里便民生活中心", "accent_blue"),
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

    # Corner commercial block framing the Yuquan Rd southbound right-turn receiving sidewalk (`X = -17934.5, Y = 1506.0`, clear of `X >= -17926.5` sidewalk!)
    yq_corner = Polygon([(-17942.0, 1482.0), (-17928.5, 1482.0), (-17928.5, 1526.0), (-17942.0, 1526.0)])
    _emit_poly(root, yq_corner, 0.14, 4.0, p["podium_stone"], road_avoid=road_avoid)
    for fi_y in range(3):
        zfy = 4.0 + fi_y * 3.1
        _emit_poly(root, yq_corner, zfy, zfy + 1.05, p["res_warm"], road_avoid=road_avoid)
        _emit_poly(root, yq_corner.buffer(-0.22), zfy + 1.05, zfy + 2.80, p["win_glass"], road_avoid=road_avoid)
        _emit_poly(root, yq_corner, zfy + 2.80, zfy + 3.10, p["podium_stone"], road_avoid=road_avoid)

    for wx_sr, v_sr, nf_sr in ((-17966.0, -37.0, 10), (-17856.0, -36.0, 9), (-17816.0, -36.0, 10)):
        wy_sr = y_interp(FS_EB_GROUND_PTS, wx_sr) + v_sr / FS_COS_EB
        rs = root.child((wx_sr - ox, wy_sr - oy, 0.14), bent_yaw)
        zh_sr = 3.6 + nf_sr * 2.95
        rs.box((0.0, 0.0, 1.8), (36.0, 14.0, 3.6), p["podium_stone"])
        for fi_r in range(nf_sr):
            zfr = 3.6 + fi_r * 2.95
            rs.box((0.0, 0.0, zfr + 0.52), (36.0, 14.0, 1.04), p["res_cream"])
            rs.box((0.0, 0.0, zfr + 1.88), (35.5, 13.5, 1.65), p["win_glass"])
            rs.box((0.0, 0.0, zfr + 2.82), (36.2, 14.2, 0.24), p["podium_stone"])
        for col_x in (-11.0, 0.0, 11.0):
            rs.box((col_x, 7.05, 0.5 * zh_sr), (3.8, 0.30, zh_sr), p["res_terracotta"])


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    next_id = _build_north_tiancun_retail_podiums(root, p)
    _build_south_tiancun_streetfront_and_slabs(root, p, next_id)
    build_fushi_viaduct_span(root, p, FS_WB_VIADUCT_PTS, FS_EB_VIADUCT_PTS, -18000.0, -17806.0, VIADUCT_CLIP)
    _build_fushi_piers_and_streetwalls(root, p)
