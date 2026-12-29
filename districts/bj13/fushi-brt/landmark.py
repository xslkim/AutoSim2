"""Fushi Rd Viaduct, Preserved North Switchback (`2079`-pt `walk.json`) & South Stair Toe/Drainage/Streetwall (`bj13/fushi-brt`).

BJ13 Upgrades (`按 H04-ND、H04-PT 从南梯下口做至人行道，与 H05 核分界，补梯下铺面、平台收口、排水、分隔带端头与桥下远端街墙`):
  1. Preserves `_build_north_switchback_overpass` and `compute_north_overpass_walk_points` 100% intact (`2079` pts).
  2. Completes the South 3-Flight Straight Stair (`H04-ND-F/R` & `H05-YS-F/R`), cleanly partitioned at `X = -18000.0` with `H05`:
     - Under-stair granite-curbed grey stone paved apron (`梯下硬化铺面`, `s = 7.15..20.87`) enclosed by a low `0.82 m`
       vertical-picket anti-intrusion perimeter rail (`梯下防钻护栏`).
     - Landing drip-edge copings, soffit closure fascias & stringer-toe concrete end-closures (`平台收口`) on the top
       junction (`Z = 5.92 m`), both intermediate landings (`Z = 4.02 m`, `2.12 m`), and bottom riser (`s = 20.87`).
     - Stair-toe cast-iron slot trench drain (`梯口截水沟箅子`), red-brick lower buffer pad (`Z = 0.188 m`), tactile
       warning blister strip, staggered anti-e-bike U-barriers, and smooth stepped granite transition ramp (`s = 23.65..25.35`,
       `Z = 0.186 -> 0.150 m`) tying flush onto the south sidewalk & curb crosswalk wait apron (`从南梯下口做至人行道`).
  3. Adds rainwater downspout base elbow boots & ground catch-basin grates (`桥墩排水散水口`), extends western viaduct
     portal piers (`-18332..-18268`) inside `med_islands`, and builds articulated windowed western under-viaduct streetwalls
     strictly outside `road_union.buffer(6.8)` (`桥下远端街墙，不挡路面`, closing `BJ12_H04_02` & `Route_01`).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import (
    EB_GROUND_PTS,
    EB_VIADUCT_PTS,
    ORIGIN,
    TILE_WORLD,
    WB_GROUND_PTS,
    WB_VIADUCT_PTS,
    build_street_corridor_polys,
    corridor_band_x,
    emit_world_poly,
    y_interp,
)

# Shared Anchor & Exact Geometry Constants for North Switchback Overpass & `walk.json` (100% preserved!)
OV_WX0 = -18088.0
OV_WY0 = y_interp(WB_GROUND_PTS, OV_WX0)
OV_YAW = math.atan2(1630.322 - 1689.91, -18000.0 - (-18129.78))

OV_Z_SIDEWALK = 0.150
OV_Z_PAD = 0.180
OV_Z_LOW_REST = 1.800
OV_Z_MID = 3.420
OV_Z_HIGH_REST = 5.055
OV_Z_UPPER = 6.690

OV_N1 = 11
OV_DS1_A = 0.92
OV_DS1_B = 0.90
OV_DZ1 = (OV_Z_MID - OV_Z_PAD) / (2 * OV_N1)

OV_N2 = 11
OV_DS2 = 0.74
OV_DZ2 = (OV_Z_UPPER - OV_Z_MID) / (2 * OV_N2)

# Shared World Anchor for South 3-Flight East-Descending Straight Stair (`H04-ND`, paired across `X = -18000.0` with `H05`!)
ST_COS_EB = math.cos(math.radians(114.53 - 90.0))
ST_WX0 = -18015.40
ST_WY0 = y_interp(EB_GROUND_PTS, ST_WX0) - 9.65 / ST_COS_EB
ST_YAW = math.atan2(1589.441 - 1668.08, -18000.0 - (-18172.33))


def _ov_to_world(s: float, u: float, z: float) -> list[float]:
    ca, sa = math.cos(OV_YAW), math.sin(OV_YAW)
    return [
        round(OV_WX0 + s * ca - u * sa, 4),
        round(OV_WY0 + s * sa + u * ca, 4),
        round(z, 4),
    ]


def _st_xy(s: float, u: float) -> tuple[float, float]:
    ca, sa = math.cos(ST_YAW), math.sin(ST_YAW)
    return (ST_WX0 + s * ca - u * sa, ST_WY0 + s * sa + u * ca)


def _st_rect_poly(s0: float, s1: float, u0: float, u1: float) -> Polygon:
    return Polygon([_st_xy(s0, u0), _st_xy(s1, u0), _st_xy(s1, u1), _st_xy(s0, u1)])


def _box_bounds(sc, s0: float, s1: float, u0: float, u1: float, z0: float, z1: float, mat: int) -> None:
    sc.box(
        (0.5 * (s0 + s1), 0.5 * (u0 + u1), 0.5 * (z0 + z1)),
        (s1 - s0, u1 - u0, z1 - z0),
        mat,
    )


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
    height: float = 1.06,
    spacing: float = 0.18,
    end_posts: tuple[bool, bool] = (True, True),
) -> None:
    """Dense vertical-baluster Beijing municipal pedestrian overpass railing (`H04-PD-F`, `H04-PT-F` & `H04-ND-R`)."""
    seg = math.hypot(s1 - s0, u1 - u0)
    if seg < 0.04:
        return
    top_b = max(0.24, height - 0.16)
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


def _guardrail_polyline(
    sc,
    pts_suz: list[tuple[float, float, float]],
    post_mat: int,
    rail_mat: int,
    height: float = 1.06,
    spacing: float = 0.18,
) -> None:
    for idx, ((s0, u0, z0), (s1, u1, z1)) in enumerate(zip(pts_suz, pts_suz[1:])):
        _guardrail_run(
            sc,
            s0,
            u0,
            z0,
            s1,
            u1,
            z1,
            post_mat,
            rail_mat,
            height=height,
            spacing=spacing,
            end_posts=(idx == 0, True),
        )


def _chamfer_rect_poly(s_c: float, u_c: float, hs: float, hu: float, ch: float = 0.09) -> Polygon:
    c = min(ch, 0.35 * min(hs, hu))
    return Polygon([
        (s_c - hs + c, u_c - hu),
        (s_c + hs - c, u_c - hu),
        (s_c + hs, u_c - hu + c),
        (s_c + hs, u_c + hu - c),
        (s_c + hs - c, u_c + hu),
        (s_c - hs + c, u_c + hu),
        (s_c - hs, u_c + hu - c),
        (s_c - hs, u_c - hu + c),
    ])


def _single_flared_capital_pier(
    sc,
    s_c: float,
    u_c: float,
    z_soffit: float,
    shaft_s: float,
    shaft_u: float,
    cap_s: float,
    cap_u: float,
    cap_h: float,
    p: dict,
) -> None:
    """Single concrete column with chamfered shaft, dark base collar & 3D flared pyramidal capital (`扩口柱帽方柱`)."""
    z_neck = max(0.45, z_soffit - cap_h)
    z_collar = min(1.02, z_neck - 0.12)
    shaft_poly = _chamfer_rect_poly(s_c, u_c, 0.5 * shaft_s, 0.5 * shaft_u, ch=0.08)
    if z_collar > 0.20:
        sc.extrude_shapely(shaft_poly.buffer(0.024, join_style=2), 0.14, z_collar, wall_mat=p["pier_collar"], top_mat=p["pier_collar"])
    sc.extrude_shapely(shaft_poly, 0.14, z_neck + 0.02, wall_mat=p["overpass_pier"], top_mat=p["overpass_pier"])

    hs0, hu0 = 0.48 * shaft_s, 0.48 * shaft_u
    hs1, hu1 = 0.50 * cap_s, 0.50 * cap_u
    z_top_flare = z_soffit - 0.08
    flare_verts = [
        (s_c - hs0, u_c - hu0, z_neck),
        (s_c + hs0, u_c - hu0, z_neck),
        (s_c + hs0, u_c + hu0, z_neck),
        (s_c - hs0, u_c + hu0, z_neck),
        (s_c - hs1, u_c - hu1, z_top_flare),
        (s_c + hs1, u_c - hu1, z_top_flare),
        (s_c + hs1, u_c + hu1, z_top_flare),
        (s_c - hs1, u_c + hu1, z_top_flare),
    ]
    flare_faces = (
        (4, 5, 6, 7),
        (0, 3, 2, 1),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    )
    sc.mesh(flare_verts, flare_faces, p["overpass_pier"])
    _box_bounds(sc, s_c - hs1, s_c + hs1, u_c - hu1, u_c + hu1, z_top_flare - 0.01, z_soffit + 0.015, p["overpass_pier"])


def _curved_west_switchback_poly(s_east: float = 13.42, s_arc_center: float = 11.35, u_center: float = 4.125, radius: float = 1.605, n_arc: int = 24) -> Polygon:
    pts = [(s_east, u_center - radius)]
    for k in range(n_arc + 1):
        ang = -0.5 * math.pi + (k / n_arc) * math.pi
        pts.append((s_arc_center - radius * math.cos(ang), u_center + radius * math.sin(ang)))
    pts.append((s_east, u_center + radius))
    return Polygon(pts)


def compute_north_overpass_walk_points() -> list[list[float]]:
    """Return dense world ENU `[x, y, z]` samples (`<= 0.72 m` horiz, `<= 0.15 m` vert) from sidewalk toe to upper deck."""
    pts_local: list[tuple[float, float, float]] = []
    pts_local.extend([
        (38.30, 4.95, OV_Z_SIDEWALK),
        (37.75, 4.95, OV_Z_SIDEWALK),
        (37.25, 4.95, OV_Z_PAD),
        (36.70, 4.95, OV_Z_PAD),
        (36.16, 4.95, OV_Z_PAD),
    ])
    for k in range(1, OV_N1 + 1):
        sb = 36.02 - (k - 1) * OV_DS1_A
        sa = 36.02 - k * OV_DS1_A
        zt = OV_Z_PAD + k * OV_DZ1
        pts_local.append((sb - 0.24, 4.95, zt))
        pts_local.append((sa + 0.22, 4.95, zt))
    for sl in (25.60, 25.00, 24.40, 23.80, 23.42):
        pts_local.append((sl, 4.95, OV_Z_LOW_REST))
    for k in range(1, OV_N1 + 1):
        sb = 23.30 - (k - 1) * OV_DS1_B
        sa = 23.30 - k * OV_DS1_B
        zt = OV_Z_LOW_REST + k * OV_DZ1
        pts_local.append((sb - 0.23, 4.95, zt))
        pts_local.append((sa + 0.21, 4.95, zt))
    pts_local.extend([
        (13.15, 4.95, OV_Z_MID),
        (12.55, 4.95, OV_Z_MID),
        (11.95, 4.95, OV_Z_MID),
    ])
    for k_arc in range(9):
        ang = 0.5 * math.pi - (k_arc / 8.0) * math.pi
        pts_local.append((11.40 - 0.80 * math.cos(ang), 4.15 + 0.80 * math.sin(ang), OV_Z_MID))
    pts_local.extend([
        (11.95, 3.35, OV_Z_MID),
        (12.55, 3.35, OV_Z_MID),
        (13.18, 3.35, OV_Z_MID),
    ])
    for k in range(1, OV_N2 + 1):
        sa = 13.40 + (k - 1) * OV_DS2
        sb = 13.40 + k * OV_DS2
        zt = OV_Z_MID + k * OV_DZ2
        pts_local.append((sa + 0.19, 3.35, zt))
        pts_local.append((sb - 0.17, 3.35, zt))
    for sl in (21.82, 22.35, 22.90, 23.45, 23.90):
        pts_local.append((sl, 3.35, OV_Z_HIGH_REST))
    for k in range(1, OV_N2 + 1):
        sa = 24.04 + (k - 1) * OV_DS2
        sb = 24.04 + k * OV_DS2
        zt = OV_Z_HIGH_REST + k * OV_DZ2
        pts_local.append((sa + 0.19, 3.35, zt))
        pts_local.append((sb - 0.17, 3.35, zt))
    for idx_u, su in enumerate((32.45, 33.10, 33.80, 34.50, 35.20, 35.90, 36.60, 37.30, 38.00, 38.70, 39.40, 40.05, 40.65, 41.17)):
        uu = 3.35 + (3.50 - 3.35) * min(1.0, idx_u / 5.0)
        pts_local.append((su, uu, OV_Z_UPPER))

    world_pts = [_ov_to_world(s, u, z) for s, u, z in pts_local]
    p_w1 = _ov_to_world(41.17, 3.50, OV_Z_UPPER)
    p_w2 = [-18002.85, 1636.95, OV_Z_UPPER]
    span_len = math.hypot(p_w2[0] - p_w1[0], p_w2[1] - p_w1[1])
    for d_span in (0.65, 1.30, 1.95, 2.60, 3.25, 3.90):
        t = d_span / span_len
        world_pts.append([
            round(p_w1[0] + t * (p_w2[0] - p_w1[0]), 4),
            round(p_w1[1] + t * (p_w2[1] - p_w1[1]), 4),
            OV_Z_UPPER,
        ])
    return world_pts


def viaduct_palette(ir, prefix: str = "FSB_L_") -> dict:
    return {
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
        "overpass_pier": ir.mat(f"{prefix}OverpassPierGrey", "#c6c3bb", rough=0.68),
        "pier_collar": ir.mat(f"{prefix}PierBaseCollar", "#7e8287", rough=0.64),
        "walk_nosing": ir.mat(f"{prefix}OverpassNosing", "#9ea2a6", rough=0.62),
        "under_paver": ir.mat(f"{prefix}UnderStairPaver", "#84878c", rough=0.78),
        "pad_brick": ir.mat(f"{prefix}PadRedBrick", "#a5796e", rough=0.78),
        "tactile_yel": ir.mat(f"{prefix}TactileYellow", "#d2a134", kind="paint", rough=0.65),
        "rail_silver": ir.mat(f"{prefix}RailSilver", "#aeb4ba", kind="metal", rough=0.36, metal=0.52),
        "rail_picket": ir.mat(f"{prefix}RailPicket", "#c8cdd1", kind="metal", rough=0.40, metal=0.38),
        "brt_blue": ir.mat(f"{prefix}BrtBlue", "#1e5fb0", kind="paint", rough=0.36, metal=0.18),
        "brt_silver": ir.mat(f"{prefix}BrtSilver", "#cfd4d9", kind="metal", rough=0.32, metal=0.52),
        "brt_glass": ir.mat(f"{prefix}BrtGlass", "#3c586b", kind="facade_glass", rough=0.08, metal=0.18),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f2f1eb", rough=0.34, emit=0.32),
        "res_cream": ir.mat(f"{prefix}ResCream", "#cfc6b6", rough=0.72),
        "res_warm": ir.mat(f"{prefix}ResWarmBeige", "#c5b59f", rough=0.72),
        "res_stone": ir.mat(f"{prefix}PodiumStone", "#a9a194", rough=0.70),
        "res_red": ir.mat(f"{prefix}ResBrickRed", "#9b5648", rough=0.75),
        "park_brick": ir.mat(f"{prefix}ParkWallBrick", "#8a4d41", rough=0.78),
        "roof_slate": ir.mat(f"{prefix}RoofSlateDark", "#464a50", rough=0.74),
        "util_green": ir.mat(f"{prefix}UtilityCabinGreen", "#385242", rough=0.66),
        "res_glass": ir.mat(f"{prefix}ResGlass", "#364854", kind="facade_glass", rough=0.10),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#354a52", kind="glass", rough=0.08),
        "shop_red": ir.mat(f"{prefix}ShopFasciaRed", "#b82d25", kind="paint", rough=0.40, emit=0.22),
        "shop_dark": ir.mat(f"{prefix}ShopFasciaDark", "#25292e", rough=0.46),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#353330", rough=0.82),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c4baa6", rough=0.66),
    }


def build_viaduct_span(root, p: dict, x_min: float, x_max: float, clip_box) -> None:
    ox, oy, _ = ORIGIN
    cos_v = math.cos(math.radians(24.92))
    bent_yaw = math.radians(-24.8)

    wb_deck = corridor_band_x(WB_VIADUCT_PTS, -5.95, 6.20, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    eb_deck = corridor_band_x(EB_VIADUCT_PTS, -6.20, 5.95, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    for dk in (wb_deck, eb_deck):
        emit_world_poly(root, dk, 8.05, 8.52, p["conc_soffit"], clip_box)
        emit_world_poly(root, dk, 8.52, 8.58, p["deck_asphalt"], clip_box)
    long_joint = corridor_band_x(WB_VIADUCT_PTS, -6.48, -5.92, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    emit_world_poly(root, long_joint, 8.02, 8.50, p["expansion_seam"], clip_box)

    for pts_v, u0, u1 in (
        (WB_VIADUCT_PTS, 5.78, 6.24),
        (WB_VIADUCT_PTS, -6.15, -5.78),
        (EB_VIADUCT_PTS, 5.78, 6.15),
        (EB_VIADUCT_PTS, -6.24, -5.78),
    ):
        bar = corridor_band_x(pts_v, u0, u1, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
        emit_world_poly(root, bar, 8.52, 9.56, p["conc_parapet"], clip_box)
    fascia_n = corridor_band_x(WB_VIADUCT_PTS, 5.55, 6.26, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    fascia_s = corridor_band_x(EB_VIADUCT_PTS, -6.26, -5.55, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    emit_world_poly(root, fascia_n, 7.82, 8.54, p["conc_parapet"], clip_box)
    emit_world_poly(root, fascia_s, 7.82, 8.54, p["conc_parapet"], clip_box)

    for pts_v in (WB_VIADUCT_PTS, EB_VIADUCT_PTS):
        for u_rib in (-4.65, -1.65, 1.65, 4.65):
            rib = corridor_band_x(pts_v, u_rib - 0.56, u_rib + 0.56, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
            emit_world_poly(root, rib, 6.76, 8.06, p["conc_beam"], clip_box)

    wx_j = -18332.0
    idx_j = 0
    while wx_j <= x_max - 6.0:
        if wx_j >= x_min + 6.0:
            yc_j = 0.5 * (y_interp(WB_VIADUCT_PTS, wx_j) + y_interp(EB_VIADUCT_PTS, wx_j))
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
        brt_box = corridor_band_x(WB_VIADUCT_PTS, -9.5, 4.8, cos_v).intersection(brt_clip)
        emit_world_poly(root, brt_box, 8.58, 9.55, p["brt_silver"], clip_box)
        emit_world_poly(root, brt_box.buffer(-0.18), 9.55, 12.15, p["brt_glass"], clip_box)
        emit_world_poly(root, brt_box, 12.15, 13.05, p["brt_blue"], clip_box)
        emit_world_poly(root, brt_box.buffer(0.15), 13.05, 13.25, p["brt_silver"], clip_box)


def _build_north_switchback_overpass(root, p: dict) -> None:
    """Curved semicircular west switchback, single flared-capital piers, widened rest landings & dense balusters (`H04-PD/PT`)."""
    ox, oy, _ = ORIGIN
    ov_sc = root.child((OV_WX0 - ox, OV_WY0 - oy, 0.0), OV_YAW)

    _box_bounds(ov_sc, 36.02, 37.55, 4.16, 5.74, 0.12, OV_Z_PAD, p["walk_white"])

    ov_sc.beam((35.72, 4.95, 0.08), (25.90, 4.95, 1.44), 1.38, 0.24, p["overpass_girder"])
    for u_ck in (4.18, 5.72):
        ov_sc.beam((36.20, u_ck, 0.12), (25.90, u_ck, 1.56), 0.08, 0.34, p["overpass_girder"])
        ov_sc.beam((36.20, u_ck, 0.22), (25.90, u_ck, 1.72), 0.11, 0.14, p["walk_white"])
    for k in range(1, OV_N1 + 1):
        sa = 36.02 - k * OV_DS1_A
        sb = 36.02 - (k - 1) * OV_DS1_A
        zt = OV_Z_PAD + k * OV_DZ1
        zb = max(0.13, zt - 0.30)
        _box_bounds(ov_sc, sa, sb + 0.02, 4.20, 5.70, zb, zt, p["walk_white"])
        _box_bounds(ov_sc, sb - 0.04, sb + 0.005, 4.24, 5.66, zt - 0.015, zt + 0.001, p["walk_nosing"])

    _box_bounds(ov_sc, 23.28, 25.92, 4.22, 5.68, 1.38, 1.66, p["overpass_girder"])
    _box_bounds(ov_sc, 23.28, 25.92, 4.16, 5.74, 1.66, OV_Z_LOW_REST, p["walk_white"])
    _single_flared_capital_pier(ov_sc, 24.60, 4.95, 1.39, 0.54, 0.62, 1.12, 1.44, 0.36, p)

    ov_sc.beam((23.30, 4.95, 1.48), (13.40, 4.95, 3.06), 1.38, 0.24, p["overpass_girder"])
    for u_ck in (4.18, 5.72):
        ov_sc.beam((23.30, u_ck, 1.56), (13.40, u_ck, 3.16), 0.08, 0.34, p["overpass_girder"])
        ov_sc.beam((23.30, u_ck, 1.72), (13.40, u_ck, 3.34), 0.11, 0.14, p["walk_white"])
    for k in range(1, OV_N1 + 1):
        sa = 23.30 - k * OV_DS1_B
        sb = 23.30 - (k - 1) * OV_DS1_B
        zt = OV_Z_LOW_REST + k * OV_DZ1
        _box_bounds(ov_sc, sa, sb + 0.02, 4.20, 5.70, zt - 0.30, zt, p["walk_white"])
        _box_bounds(ov_sc, sb - 0.04, sb + 0.005, 4.24, 5.66, zt - 0.015, zt + 0.001, p["walk_nosing"])

    sw_poly = _curved_west_switchback_poly(s_east=13.42, s_arc_center=11.35, u_center=4.125, radius=1.605, n_arc=24)
    ov_sc.extrude_shapely(sw_poly.buffer(-0.09), 2.98, 3.26, wall_mat=p["overpass_girder"], top_mat=p["overpass_girder"])
    ov_sc.extrude_shapely(sw_poly, 3.26, OV_Z_MID, wall_mat=p["walk_white"], top_mat=p["walk_white"])
    _single_flared_capital_pier(ov_sc, 11.75, 4.125, 2.99, 0.74, 0.88, 1.48, 2.54, 0.56, p)

    ov_sc.beam((13.40, 3.35, 3.10), (21.54, 3.35, 4.70), 1.46, 0.24, p["overpass_girder"])
    for u_ck2 in (2.53, 4.17):
        ov_sc.beam((13.40, u_ck2, 3.16), (21.54, u_ck2, 4.79), 0.08, 0.36, p["overpass_girder"])
        ov_sc.beam((13.40, u_ck2, 3.34), (21.54, u_ck2, 4.97), 0.11, 0.14, p["walk_white"])
    for k in range(1, OV_N2 + 1):
        sa = 13.40 + (k - 1) * OV_DS2
        sb = 13.40 + k * OV_DS2
        zt = OV_Z_MID + k * OV_DZ2
        _box_bounds(ov_sc, sa - 0.02, sb, 2.55, 4.15, zt - 0.30, zt, p["walk_white"])
        _box_bounds(ov_sc, sa - 0.005, sa + 0.04, 2.59, 4.11, zt - 0.015, zt + 0.001, p["walk_nosing"])

    _box_bounds(ov_sc, 21.52, 24.06, 2.56, 4.14, 4.61, 4.91, p["overpass_girder"])
    _box_bounds(ov_sc, 21.52, 24.06, 2.51, 4.19, 4.91, OV_Z_HIGH_REST, p["walk_white"])
    _single_flared_capital_pier(ov_sc, 22.79, 3.35, 4.62, 0.66, 0.74, 1.38, 1.56, 0.52, p)

    ov_sc.beam((24.04, 3.35, 4.72), (32.18, 3.35, 6.34), 1.46, 0.24, p["overpass_girder"])
    for u_ck2 in (2.53, 4.17):
        ov_sc.beam((24.04, u_ck2, 4.79), (32.18, u_ck2, 6.42), 0.08, 0.36, p["overpass_girder"])
        ov_sc.beam((24.04, u_ck2, 4.97), (32.18, u_ck2, 6.60), 0.11, 0.14, p["walk_white"])
    for k in range(1, OV_N2 + 1):
        sa = 24.04 + (k - 1) * OV_DS2
        sb = 24.04 + k * OV_DS2
        zt = OV_Z_HIGH_REST + k * OV_DZ2
        _box_bounds(ov_sc, sa - 0.02, sb, 2.55, 4.15, zt - 0.30, zt, p["walk_white"])
        _box_bounds(ov_sc, sa - 0.005, sa + 0.04, 2.59, 4.11, zt - 0.015, zt + 0.001, p["walk_nosing"])

    _box_bounds(ov_sc, 32.16, 41.30, 2.38, 4.62, 6.01, 6.51, p["overpass_girder"])
    _box_bounds(ov_sc, 32.16, 41.30, 2.30, 4.70, 6.51, OV_Z_UPPER, p["walk_white"])
    _single_flared_capital_pier(ov_sc, 33.15, 3.50, 6.02, 0.76, 0.86, 1.54, 2.24, 0.62, p)
    _single_flared_capital_pier(ov_sc, 41.17, 3.50, 6.02, 0.82, 0.90, 1.62, 2.34, 0.64, p)

    for u_f1 in (4.23, 5.67):
        _guardrail_polyline(
            ov_sc,
            [
                (37.45, u_f1, OV_Z_PAD),
                (36.02, u_f1, OV_Z_PAD),
                (25.90, u_f1, OV_Z_LOW_REST),
                (23.30, u_f1, OV_Z_LOW_REST),
                (13.40, u_f1, OV_Z_MID),
            ],
            p["rail_picket"],
            p["rail_silver"],
        )

    west_curve_rail: list[tuple[float, float, float]] = [(13.40, 5.67, OV_Z_MID), (11.35, 5.67, OV_Z_MID)]
    for k_r in range(1, 18):
        ang_r = 0.5 * math.pi - (k_r / 18.0) * math.pi
        west_curve_rail.append((11.35 - 1.545 * math.cos(ang_r), 4.125 + 1.545 * math.sin(ang_r), OV_Z_MID))
    west_curve_rail.extend([(11.35, 2.58, OV_Z_MID), (13.40, 2.58, OV_Z_MID)])
    _guardrail_polyline(ov_sc, west_curve_rail, p["rail_picket"], p["rail_silver"], spacing=0.17)

    _guardrail_run(ov_sc, 13.40, 4.23, OV_Z_MID, 13.40, 4.12, OV_Z_MID, p["rail_picket"], p["rail_silver"])

    for u_f2 in (2.58, 4.12):
        _guardrail_polyline(
            ov_sc,
            [
                (13.40, u_f2, OV_Z_MID),
                (21.54, u_f2, OV_Z_HIGH_REST),
                (24.04, u_f2, OV_Z_HIGH_REST),
                (32.20, u_f2, OV_Z_UPPER),
            ],
            p["rail_picket"],
            p["rail_silver"],
        )

    _guardrail_run(ov_sc, 32.20, 4.12, OV_Z_UPPER, 32.20, 4.66, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 32.20, 2.58, OV_Z_UPPER, 32.20, 2.34, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 32.20, 4.66, OV_Z_UPPER, 41.20, 4.66, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 32.20, 2.34, OV_Z_UPPER, 41.20, 2.34, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])

    p_w1 = _ov_to_world(41.17, 3.50, 6.35)
    p_w2 = [-18002.85, 1636.95, 6.35]
    dx_sp, dy_sp = p_w2[0] - p_w1[0], p_w2[1] - p_w1[1]
    span_len = math.hypot(dx_sp, dy_sp)
    span_yaw = math.atan2(dy_sp, dx_sp)
    sp_sc = root.child((p_w1[0] - ox, p_w1[1] - oy, 0.0), span_yaw)
    sp_sc.beam((0.0, 0.0, 6.26), (span_len, 0.0, 6.26), 2.24, 0.50, p["overpass_girder"])
    sp_sc.beam((0.0, 0.0, 6.60), (span_len, 0.0, 6.60), 2.40, 0.18, p["walk_white"])
    _guardrail_run(sp_sc, 0.0, 1.16, OV_Z_UPPER, span_len, 1.16, OV_Z_UPPER, p["rail_picket"], p["rail_silver"], spacing=0.20)
    _guardrail_run(sp_sc, 0.0, -1.16, OV_Z_UPPER, span_len, -1.16, OV_Z_UPPER, p["rail_picket"], p["rail_silver"], spacing=0.20)
    _single_flared_capital_pier(sp_sc, 13.5, 0.0, 6.02, 0.80, 0.88, 1.58, 2.30, 0.62, p)


def _emit_straight_flight_with_solid_stringers(
    sc,
    s0: float,
    s1: float,
    z_top0: float,
    z_top1: float,
    n_steps: int,
    p: dict,
) -> None:
    """Emit straight concrete flight (`s0 -> s1`, descending `z_top0 -> z_top1`) with solid outer cheek stringer beams."""
    sc.beam((s0, 0.0, z_top0 - 0.24), (s1, 0.0, z_top1 - 0.24), 1.66, 0.24, p["overpass_girder"])
    for u_str in (-0.89, 0.89):
        sc.beam((s0, u_str, z_top0 - 0.16), (s1, u_str, z_top1 - 0.16), 0.14, 0.36, p["overpass_girder"])
        sc.beam((s0, u_str, z_top0 + 0.07), (s1, u_str, z_top1 + 0.07), 0.15, 0.16, p["walk_white"])

    ds = (s1 - s0) / n_steps
    dz = (z_top0 - z_top1) / n_steps
    for k in range(1, n_steps + 1):
        sa = s0 + (k - 1) * ds
        sb = s0 + k * ds
        zt = z_top0 - k * dz
        zb = max(0.14, zt - 0.28)
        _box_bounds(sc, sa - 0.015, sb, -0.82, 0.82, zb, zt, p["walk_white"])
        _box_bounds(sc, sb - 0.04, sb + 0.005, -0.80, 0.80, zt - 0.016, zt + 0.001, p["walk_nosing"])


def emit_south_stair_under_apron(root, p: dict, clip_box, x_side: str) -> None:
    """Emit granite-curbed grey hard-paved under-stair apron & low `0.82 m` anti-intrusion rail (`梯下铺面与防钻栏`, `H04-ND-R` / `H05-YS-F`).

    Partitioned cleanly at `X = -18000.0` (`x_side == 'west'` for `H04 core`, `'east_ctx'` for `H04 context.py`).
    """
    ox, oy, _ = ORIGIN
    emit_world_poly(root, _st_rect_poly(7.15, 20.87, -1.06, 1.06), 0.145, 0.168, p["res_stone"], clip_box)
    emit_world_poly(root, _st_rect_poly(7.30, 20.75, -0.94, 0.94), 0.166, 0.175, p["under_paver"], clip_box)
    for s_j in (10.80, 14.60, 18.10):
        emit_world_poly(root, _st_rect_poly(s_j - 0.03, s_j + 0.03, -0.94, 0.94), 0.174, 0.177, p["expansion_seam"], clip_box)

    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    ca, sa_y = math.cos(ST_YAW), math.sin(ST_YAW)
    if x_side == "west":
        _guardrail_run(st_sc, 7.34, -0.97, 0.170, 7.34, 0.97, 0.170, p["rail_picket"], p["rail_silver"], height=0.82, spacing=0.18)
    for u_f in (-0.97, 0.97):
        s_seam = (-18000.0 - ST_WX0 + u_f * sa_y) / ca
        if x_side == "west":
            ra, rb = 7.34, min(20.62, s_seam - 0.06)
        else:
            ra, rb = max(7.34, s_seam + 0.06), 20.62
        if rb - ra > 0.12:
            _guardrail_run(
                st_sc,
                ra,
                u_f,
                0.170,
                rb,
                u_f,
                0.170,
                p["rail_picket"],
                p["rail_silver"],
                height=0.82,
                spacing=0.18,
                end_posts=(x_side == "west", x_side != "west"),
            )


def emit_south_stair_lower_flight_clipped(root, p: dict, clip_box, x_side: str) -> None:
    """Emit the `X = -18000.0` straddling Lower Straight Flight (`s = 15.75 -> 20.87`, `16` steps, `Z: 2.12 -> 0.185 m`)."""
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
        emit_world_poly(root, _st_rect_poly(sa - 0.01, sb, -0.82, 0.82), zb_step, zt, p["walk_white"], clip_box)
        emit_world_poly(root, _st_rect_poly(sb - 0.045, sb, -0.80, 0.80), zt - 0.016, zt + 0.002, p["walk_nosing"], clip_box)
        for sub in (0, 1):
            ssa = sa + 0.5 * sub * ds
            ssb = sa + 0.5 * (sub + 1) * ds
            t_mid = ((ssa + ssb) * 0.5 - s0) / (s1 - s0)
            zm = z0 - t_mid * (z0 - z1)
            zb_str = max(0.145, zm - 0.34)
            for u_a, u_b in ((-0.96, -0.82), (0.82, 0.96)):
                emit_world_poly(root, _st_rect_poly(ssa - 0.005, ssb + 0.005, u_a, u_b), zb_str, zm + 0.02, p["overpass_girder"], clip_box)
                emit_world_poly(root, _st_rect_poly(ssa - 0.005, ssb + 0.005, u_a - 0.005, u_b + 0.005), zm + 0.02, zm + 0.16, p["walk_white"], clip_box)

    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    ca, sa_y = math.cos(ST_YAW), math.sin(ST_YAW)
    for u_r in (-0.89, 0.89):
        s_seam = (-18000.0 - ST_WX0 + u_r * sa_y) / ca
        if x_side == "west":
            ra, rb = s0, min(s1, s_seam - 0.045)
        else:
            ra, rb = max(s0, s_seam + 0.045), s1
        if rb - ra > 0.08:
            za = (z0 + 0.15) - ((ra - s0) / (s1 - s0)) * (z0 - z1)
            zb = (z0 + 0.15) - ((rb - s0) / (s1 - s0)) * (z0 - z1)
            _guardrail_run(
                st_sc,
                ra,
                u_r,
                za,
                rb,
                u_r,
                zb,
                p["rail_picket"],
                p["rail_silver"],
                height=0.92,
                spacing=0.18,
                end_posts=(x_side == "west", x_side != "west"),
            )


def emit_south_stair_eastern_toe(root, p: dict, clip_box) -> None:
    """Emit stringer-toe closure, trench drain, red-brick buffer pad, staggered U-barriers & sloped ramp onto south sidewalk."""
    ox, oy, _ = ORIGIN
    # 1. Stringer-toe concrete end-closures (`梯梁端头平台收口`, `s = 20.76..21.02`) + Cast-iron slot trench drain (`截水沟箅子`)
    for u_a, u_b in ((-0.98, -0.82), (0.82, 0.98)):
        emit_world_poly(root, _st_rect_poly(20.76, 21.02, u_a, u_b), 0.145, 0.34, p["walk_white"], clip_box)
    emit_world_poly(root, _st_rect_poly(20.87, 21.12, -1.06, 1.06), 0.145, 0.186, p["res_stone"], clip_box)
    emit_world_poly(root, _st_rect_poly(20.90, 21.09, -0.92, 0.92), 0.184, 0.189, p["drain_iron"], clip_box)

    # 2. Red-brick buffer landing pad (`下口红砖缓冲平台`, `s = 21.12 -> 23.65`, `Z = 0.188 m`) + tactile warning strip
    emit_world_poly(root, _st_rect_poly(21.12, 23.65, -1.06, 1.06), 0.145, 0.184, p["res_stone"], clip_box)
    emit_world_poly(root, _st_rect_poly(21.18, 23.54, -0.94, 0.94), 0.182, 0.188, p["pad_brick"], clip_box)
    emit_world_poly(root, _st_rect_poly(21.22, 21.56, -0.86, 0.86), 0.187, 0.192, p["tactile_yel"], clip_box)

    # 3. Sloped granite transition ramp (`s = 23.65 -> 25.35`, descending smoothly `0.185 -> 0.150 m` onto south sidewalk!)
    ramp_slices = (
        (23.65, 24.08, 0.184),
        (24.08, 24.50, 0.173),
        (24.50, 24.92, 0.162),
        (24.92, 25.35, 0.152),
    )
    for rs0, rs1, rz in ramp_slices:
        emit_world_poly(root, _st_rect_poly(rs0, rs1, -1.06, 1.06), 0.145, rz, p["res_stone"], clip_box)
        emit_world_poly(root, _st_rect_poly(rs0, rs1, -0.18, 0.18), rz - 0.001, rz + 0.003, p["tactile_yel"], clip_box)

    # 4. Curb-side pedestrian crosswalk wait apron (`连接人行道与路缘等候区`, `s = 22.80..25.60, u = +1.06..+2.06`)
    emit_world_poly(root, _st_rect_poly(22.80, 25.60, 1.06, 2.06), 0.145, 0.153, p["res_stone"], clip_box)
    emit_world_poly(root, _st_rect_poly(23.00, 25.40, 1.18, 1.94), 0.151, 0.155, p["pad_brick"], clip_box)

    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    for u_r in (-0.89, 0.89):
        _guardrail_run(st_sc, 20.87, u_r, 0.188, 22.55, u_r, 0.188, p["rail_picket"], p["rail_silver"], height=0.94, spacing=0.18)

    # Staggered Anti-E-Bike Metallic U-Barriers (`错位防非机动车 U 形栏`, `BD_009 H04-ND-R` bottom-left foreground)
    for s_u, ua, ub in ((22.42, -0.82, 0.12), (23.24, -0.12, 0.82)):
        st_sc.cylinder((s_u, ua, 0.185), (s_u, ua, 1.04), 0.036, p["rail_silver"], 8)
        st_sc.cylinder((s_u, ub, 0.185), (s_u, ub, 1.04), 0.036, p["rail_silver"], 8)
        st_sc.beam((s_u, ua, 1.02), (s_u, ub, 1.02), 0.072, 0.072, p["rail_silver"])
        st_sc.beam((s_u, ua, 0.56), (s_u, ub, 0.56), 0.048, 0.048, p["rail_picket"])

    # Sidewalk granite transition bollards (`s = 25.22, u = ±0.96`)
    for u_bl in (-0.96, 0.96):
        st_sc.cylinder((25.22, u_bl, 0.150), (25.22, u_bl, 0.76), 0.105, p["res_stone"], 10)


def _emit_landing_closure_trim(sc, s0: float, s1: float, u_half: float, z_soffit: float, z_top: float, p: dict) -> None:
    """Emit crisp projecting drip-edge coping & soffit fascia closure (`平台收口`) around horizontal stair landings."""
    for u_side in (-u_half, u_half):
        _box_bounds(sc, s0 - 0.04, s1 + 0.04, u_side - 0.055, u_side + 0.055, z_top - 0.16, z_top + 0.035, p["walk_white"])
        _box_bounds(sc, s0 - 0.02, s1 + 0.02, u_side - 0.040, u_side + 0.040, z_soffit - 0.045, z_soffit + 0.02, p["walk_nosing"])
    for s_kn in (s0, s1):
        _box_bounds(sc, s_kn - 0.045, s_kn + 0.045, -u_half, u_half, z_soffit - 0.03, z_top - 0.01, p["overpass_girder"])


def _build_south_straight_overpass_stair_h04(root, p: dict) -> None:
    """Build `H04 core` portion (`X <= -18000.0`) of the South Transverse Overpass Span & 3-Flight Straight Stair (`H04-ND`)."""
    ox, oy, _ = ORIGIN
    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)

    # 1. South Transverse Overpass Span (`u = -1.00 -> +21.80 m`, `Z_soffit = 5.38 m`, `Z_top = 5.92 m`)
    _box_bounds(st_sc, -1.06, 1.26, -0.96, 21.85, 5.38, 5.76, p["overpass_girder"])
    _box_bounds(st_sc, -1.16, 1.36, -1.02, 21.95, 5.76, 5.92, p["walk_white"])
    # Transverse bridge fascia drip-edge coping (`天桥横梁平台收口`)
    _box_bounds(st_sc, -1.20, -1.12, -1.04, 21.95, 5.72, 5.96, p["walk_nosing"])
    _box_bounds(st_sc, 1.32, 1.40, 1.00, 21.95, 5.72, 5.96, p["walk_nosing"])
    _box_bounds(st_sc, -1.20, 1.60, -1.05, -0.97, 5.72, 5.96, p["walk_nosing"])

    _guardrail_run(st_sc, -1.10, -0.94, 5.92, -1.10, 21.80, 5.92, p["rail_picket"], p["rail_silver"], spacing=0.19)
    _guardrail_run(st_sc, 1.30, 1.00, 5.92, 1.30, 21.80, 5.92, p["rail_picket"], p["rail_silver"], spacing=0.19)
    _guardrail_run(st_sc, -1.10, -0.94, 5.92, 1.55, -0.94, 5.92, p["rail_picket"], p["rail_silver"], spacing=0.18)

    # Central separator-island transfer pier (`u = 20.90`) & South Main Bridge Pier (`天桥南主墩`, `u = 1.08`)
    _single_flared_capital_pier(st_sc, 0.10, 20.90, 5.39, 0.78, 0.88, 1.46, 1.92, 0.56, p)
    _single_flared_capital_pier(st_sc, 0.10, 1.08, 5.39, 0.84, 0.94, 1.56, 2.05, 0.58, p)
    # Grey rainwater downspout + base elbow boot + ground catch-basin grate on South Main Bridge Pier (`H04-ND-F`!)
    st_sc.cylinder((-0.36, 1.56, 0.28), (-0.36, 1.56, 4.86), 0.045, p["drain_pipe"], 8)
    st_sc.cylinder((-0.36, 1.56, 4.86), (-0.36, 1.95, 5.42), 0.045, p["drain_pipe"], 8)
    st_sc.cylinder((-0.36, 1.56, 0.28), (-0.36, 1.78, 0.16), 0.048, p["drain_iron"], 8)
    st_sc.box((-0.36, 1.84, 0.153), (0.34, 0.34, 0.014), p["drain_iron"])

    # 2. Top Junction Platform (`s in [-1.16, 1.55]`, `Z_top = 5.92 m`) + Flared-Capital Square Column #3 (`s = 1.35`)
    _box_bounds(st_sc, 1.15, 1.56, -0.96, 0.96, 5.38, 5.76, p["overpass_girder"])
    _box_bounds(st_sc, 1.15, 1.56, -1.00, 1.00, 5.76, 5.92, p["walk_white"])
    _emit_landing_closure_trim(st_sc, 1.15, 1.56, 0.98, 5.38, 5.92, p)
    _single_flared_capital_pier(st_sc, 1.35, 0.0, 5.39, 0.56, 0.62, 1.06, 1.36, 0.48, p)

    # 3. Flight 1 — Upper Straight Flight (`上跑`, `s = 1.55 -> 6.35 m`, `15` steps, `Z: 5.92 -> 4.02 m`)
    _emit_straight_flight_with_solid_stringers(st_sc, 1.55, 6.35, 5.92, 4.02, 15, p)

    # 4. Upper Horizontal Intermediate Landing (`第一/上层水平休息平台`, `s = 6.35 -> 8.65 m`, `Z_top = 4.02 m`) + Closure!
    _box_bounds(st_sc, 6.33, 8.67, -0.95, 0.95, 3.58, 3.86, p["overpass_girder"])
    _box_bounds(st_sc, 6.33, 8.67, -0.98, 0.98, 3.86, 4.02, p["walk_white"])
    for u_lip in (-0.89, 0.89):
        _box_bounds(st_sc, 6.33, 8.67, u_lip - 0.07, u_lip + 0.07, 4.02, 4.17, p["walk_white"])
    _emit_landing_closure_trim(st_sc, 6.33, 8.67, 0.98, 3.58, 4.02, p)
    _single_flared_capital_pier(st_sc, 7.50, 0.0, 3.59, 0.54, 0.60, 1.04, 1.34, 0.44, p)

    # 5. Flight 2 — Middle Straight Flight (`中跑`, `s = 8.65 -> 13.45 m`, `15` steps, `Z: 4.02 -> 2.12 m`)
    _emit_straight_flight_with_solid_stringers(st_sc, 8.65, 13.45, 4.02, 2.12, 15, p)

    # 6. Lower Horizontal Intermediate Landing (`第二/下层水平休息平台`, `s = 13.45 -> 15.75 m`, `Z_top = 2.12 m`) + Closure!
    _box_bounds(st_sc, 13.43, 15.76, -0.95, 0.95, 1.68, 1.96, p["overpass_girder"])
    _box_bounds(st_sc, 13.43, 15.76, -0.98, 0.98, 1.96, 2.12, p["walk_white"])
    for u_lip in (-0.89, 0.89):
        _box_bounds(st_sc, 13.43, 15.76, u_lip - 0.07, u_lip + 0.07, 2.12, 2.27, p["walk_white"])
    _emit_landing_closure_trim(st_sc, 13.43, 15.76, 0.98, 1.68, 2.12, p)
    _single_flared_capital_pier(st_sc, 14.60, 0.0, 1.69, 0.52, 0.58, 1.02, 1.30, 0.36, p)

    # Continuous vertical-baluster metal handrails across Upper & Middle flights
    for u_r in (-0.89, 0.89):
        _guardrail_polyline(
            st_sc,
            [
                (1.55, u_r, 6.07),
                (6.35, u_r, 4.17),
                (8.65, u_r, 4.17),
                (13.45, u_r, 2.27),
                (15.75, u_r, 2.27),
            ],
            p["rail_picket"],
            p["rail_silver"],
            height=0.92,
            spacing=0.18,
        )

    # 7. Under-stair granite-curbed grey stone apron & anti-intrusion perimeter rail + Western Flight 3 (`X <= -18000.0`)
    emit_south_stair_under_apron(root, p, TILE_WORLD, x_side="west")
    emit_south_stair_lower_flight_clipped(root, p, TILE_WORLD, x_side="west")

    # Small green roadside utility box behind the upper south stair columns (`H04-ND-R`)
    st_sc.box((-2.2, -3.4, 1.15), (2.4, 1.5, 2.0), p["util_green"])


def _build_piers_overpass_and_station_entrance(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)

    # Twin-column portal pier bents extended westward to `-18332` (`BJ12_H04_02` / `Route_01` under-viaduct depth!)
    for wx_b in (-18332.0, -18300.0, -18268.0, -18236.0, -18204.0, -18172.0, -18140.0, -18108.0, -18076.0, -18044.0, -18012.0):
        yc_v = 0.5 * (y_interp(WB_VIADUCT_PTS, wx_b) + y_interp(EB_VIADUCT_PTS, wx_b))
        b_sc = root.child((wx_b - ox, yc_v - oy, 0.0), bent_yaw)
        for py_off in (-8.80, -0.45):
            b_sc.box((0.0, py_off, 2.92), (1.65, 1.55, 5.52), p["conc_pier"])
            b_sc.box((0.0, py_off, 0.32), (1.85, 1.75, 0.32), p["conc_beam"])
        b_sc.box((0.0, 0.0, 6.20), (1.85, 23.8, 1.12), p["conc_beam"])
        for yg_b in (-10.75, -7.75, -4.45, -1.45, 1.45, 4.45, 7.75, 10.75):
            b_sc.box((0.0, yg_b, 6.77), (0.95, 0.85, 0.14), p["expansion_seam"])
        b_sc.beam((0.0, 0.3, 5.35), (0.0, 11.6, 6.15), 1.65, 0.76, p["conc_beam"])
        b_sc.beam((0.0, -9.4, 5.55), (0.0, -11.6, 6.15), 1.65, 0.68, p["conc_beam"])

        # Grey-white vertical rainwater downspouts + base elbow boots + ground catch-basin grates (`门墩雨落管与散水暗井`)
        if wx_b >= -18110.0:
            for y_dp, y_top in ((-9.62, -11.8), (0.38, 11.8)):
                b_sc.cylinder((0.88, y_dp, 0.30), (0.88, y_dp, 5.56), 0.055, p["drain_pipe"], 8)
                b_sc.cylinder((0.88, y_dp, 5.56), (0.88, y_top, 6.72), 0.050, p["drain_pipe"], 8)
                b_sc.cylinder((0.88, y_dp, 0.30), (1.06, y_dp, 0.19), 0.055, p["drain_iron"], 8)
                b_sc.box((1.14, y_dp, 0.192), (0.36, 0.36, 0.014), p["drain_iron"])

        if abs(wx_b - (-18012.0)) < 0.5:
            b_sc.box((0.0, 16.8, 6.18), (1.75, 14.5, 1.05), p["conc_parapet"])
            b_sc.beam((0.0, 10.5, 5.25), (0.0, 14.8, 6.15), 1.65, 0.80, p["conc_parapet"])
            b_sc.cylinder((0.0, 23.6, 0.15), (0.0, 23.6, 1.25), 0.61, p["pier_collar"], 14)
            b_sc.cylinder((0.0, 23.6, 1.25), (0.0, 23.6, 6.15), 0.58, p["overpass_pier"], 14)
            b_sc.box((0.0, 17.8, 6.56), (2.65, 12.6, 0.26), p["walk_white"])
            b_sc.box((1.22, 17.8, 7.20), (0.06, 12.6, 1.02), p["rail_silver"])
            b_sc.box((-1.22, 16.1, 7.20), (0.06, 9.2, 1.02), p["rail_silver"])

            b_sc.box((0.1, 9.2, 6.72), (3.9, 6.8, 0.36), p["brt_silver"])
            b_sc.box((0.1, 9.2, 8.38), (3.7, 6.5, 2.95), p["brt_glass"])
            b_sc.box((0.1, 9.2, 10.12), (4.0, 6.9, 0.58), p["brt_blue"])
            b_sc.box((0.1, 9.2, 10.48), (4.2, 7.1, 0.16), p["brt_silver"])
            b_sc.beam((0.2, 11.6, 7.45), (0.2, 3.6, 9.65), 3.1, 2.15, p["brt_glass"])
            b_sc.beam((0.2, 11.8, 8.65), (0.2, 3.4, 10.85), 3.3, 0.36, p["brt_blue"])
            b_sc.box((-1.82, 9.2, 8.15), (0.24, 4.4, 2.55), p["brt_silver"])
            b_sc.box((-1.72, 9.2, 7.85), (0.12, 3.2, 2.05), p["interior_light"])
            b_sc.box((-1.92, 9.2, 10.12), (0.16, 6.6, 0.62), p["brt_blue"])
            b_sc.text_3d("BRT4 站台入口", (-2.04, 9.2, 10.12), 0.36, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=5.8, bold=True, depth=0.03)

    _build_north_switchback_overpass(root, p)
    _build_south_straight_overpass_stair_h04(root, p)


def _emit_safe_streetwall_block(root, poly: Polygon, n_floors: int, wall_m: int, p: dict, road_avoid) -> None:
    """Emit a road-clear (`difference(road_avoid)`) multi-story windowed building block (`桥下远端街墙，不挡路面`)."""
    ox, oy, _ = ORIGIN
    safe = poly.intersection(TILE_WORLD).difference(road_avoid)
    if safe.is_empty or safe.area < 8.0:
        return
    loc = translate(safe, xoff=-ox, yoff=-oy)
    root.extrude_shapely(loc, 0.14, 3.80, wall_mat=p["res_stone"], top_mat=p["res_stone"])
    for fi in range(n_floors - 1):
        zf = 3.80 + fi * 3.00
        root.extrude_shapely(loc, zf, zf + 1.02, wall_mat=wall_m, top_mat=wall_m)
        inset = safe.buffer(-0.22)
        if not inset.is_empty:
            root.extrude_shapely(translate(inset, xoff=-ox, yoff=-oy), zf + 1.02, zf + 2.72, wall_mat=p["res_glass"], top_mat=p["res_glass"])
        root.extrude_shapely(loc, zf + 2.72, zf + 3.00, wall_mat=p["res_stone"], top_mat=p["res_stone"])
    zh = 3.80 + (n_floors - 1) * 3.00
    cap = safe.buffer(0.14).intersection(TILE_WORLD).difference(road_avoid)
    if not cap.is_empty:
        root.extrude_shapely(translate(cap, xoff=-ox, yoff=-oy), zh, zh + 0.55, wall_mat=p["res_stone"], top_mat=p["roof_slate"])


def _build_residential_park_wall_and_corner_horizon(root, p: dict) -> None:
    """North park perimeter wall, south stone retaining wall, NE corner & road-clear under-viaduct distant streetwalls."""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)
    cos_wb = math.cos(math.radians(24.66))
    cos_eb = math.cos(math.radians(24.53))
    road_union, _, _, n_sw, _, s_sw = build_street_corridor_polys()
    road_safe_avoid = road_union.union(n_sw).union(s_sw).buffer(1.6)

    for wx_pw in range(-18145, -18035, 6):
        wy0 = y_interp(WB_GROUND_PTS, float(wx_pw)) + 15.8 / cos_wb
        wy1 = y_interp(WB_GROUND_PTS, float(wx_pw + 6)) + 15.8 / cos_wb
        seg_l = math.hypot(6.0, wy1 - wy0)
        w_yaw = math.atan2(wy1 - wy0, 6.0)
        wsc = root.child((float(wx_pw) - ox, wy0 - oy, 0.145), w_yaw)
        wsc.box((0.0, 0.0, 1.08), (0.52, 0.52, 2.16), p["res_stone"])
        wsc.box((0.5 * seg_l, 0.0, 0.92), (seg_l, 0.34, 1.84), p["park_brick"])
        wsc.box((0.5 * seg_l, 0.0, 1.88), (seg_l + 0.1, 0.44, 0.10), p["res_stone"])

    # Stone park slope retaining wall + top white coping & low metal rail behind south stair (`H04-ND-R` background)
    s_ret_wall = corridor_band_x(EB_GROUND_PTS, -14.20, -13.55, cos_eb).intersection(sbox(-18030.0, 1480.0, -18000.0, 1700.0))
    emit_world_poly(root, s_ret_wall, 0.14, 2.85, p["res_stone"], TILE_WORLD)
    emit_world_poly(root, s_ret_wall.buffer(0.06), 2.85, 3.02, p["walk_white"], TILE_WORLD)

    n_bldg1 = Polygon([
        (-18250.54, 1750.99), (-18179.91, 1726.46), (-18118.61, 1725.97), (-18061.91, 1710.86),
        (-18057.11, 1724.95), (-18129.18, 1739.84), (-18244.36, 1764.19),
    ])
    _emit_safe_streetwall_block(root, n_bldg1, 7, p["res_cream"], p, road_safe_avoid)

    north_horizon_blocks = (
        (-18074.0, 1696.0, 26.0, 12.5, 4, "park_brick"),
        (-18020.0, 1706.0, 28.0, 13.5, 10, "res_warm"),
        (-18010.5, 1668.5, 14.0, 12.0, 7, "res_cream"),
    )
    for bx, by, blen, bdep, bnfl, bcol in north_horizon_blocks:
        bsc = root.child((bx - ox, by - oy, 0.14), bent_yaw)
        bzh = 3.8 + (bnfl - 1) * 3.0
        bsc.box((0.0, 0.0, 1.9), (blen, bdep, 3.8), p["res_stone"])
        for fi_h in range(bnfl - 1):
            zfh = 3.8 + fi_h * 3.0
            bsc.box((0.0, 0.0, zfh + 0.55), (blen, bdep, 1.10), p[bcol])
            bsc.box((0.0, 0.0, zfh + 2.00), (blen - 0.4, bdep - 0.4, 1.75), p["res_glass"])
            bsc.box((0.0, 0.0, zfh + 2.90), (blen + 0.16, bdep + 0.16, 0.22), p["res_stone"])
        bsc.box((0.0, 0.0, bzh + 0.28), (blen + 0.30, bdep + 0.30, 0.55), p["res_stone"])

    shop_sc = root.child((-18038.0 - ox, 1693.0 - oy, 0.14), bent_yaw)
    shop_sc.box((0.0, 6.2, 2.2), (16.0, 2.2, 4.4), p["interior_wall"])
    shop_sc.box((0.0, 4.8, 5.1), (16.2, 5.4, 1.4), p["res_cream"])
    shop_sc.box((0.0, 4.95, 6.8), (15.8, 5.1, 2.0), p["res_glass"])
    shop_sc.box((0.0, 4.8, 8.3), (16.4, 5.5, 1.0), p["res_stone"])
    shop_sc.box((0.0, 2.05, 3.85), (16.2, 0.36, 0.82), p["shop_red"])
    shop_sc.text_3d("田村便民生活超市 · 药房", (0.0, 1.84, 3.85), 0.34, p["sign_white"], local_yaw=0.0, max_width=13.5, bold=True, depth=0.03)
    shop_sc.quad((-7.4, 2.22, 0.2), (7.4, 2.22, 0.2), (7.4, 2.22, 3.45), (-7.4, 2.22, 3.45), p["shop_glass"])
    shop_sc.box((0.0, 3.6, 4.05), (14.6, 2.6, 0.10), p["interior_light"])
    tones = [p["shop_red"], p["brt_blue"], p["res_cream"]]
    for idx_s, sx_b in enumerate((-3.8, 3.8), start=1):
        shop_display(shop_sc.child((sx_b, 2.50, 0.02), 0.0), 3.60, idx_s, p["brt_silver"], p["interior_light"], p["shelf"], tones, clear_depth=2.10)

    south_podium_specs = (
        (-18054.0, 42.0, 4, "京西百货 · 餐饮 · 汽服", "shop_red"),
        (-18106.0, 44.0, 3, "阜石路邻里商业中心", "brt_blue"),
        (-18160.0, 46.0, 4, "生鲜超市 · 连锁药店", "shop_red"),
    )
    for wx_sp, len_sp, nfl_sp, title_sp, fcol_k in south_podium_specs:
        wy_sp = y_interp(EB_GROUND_PTS, wx_sp) - 18.8 / cos_eb
        sp_sc = root.child((wx_sp - ox, wy_sp - oy, 0.14), bent_yaw)
        dep_sp = 11.2
        zh_sp = 4.0 + (nfl_sp - 1) * 3.3
        sp_sc.box((0.0, -0.4, 2.0), (len_sp - 0.6, dep_sp - 0.8, 4.0), p["shop_glass"])
        n_bays_s = max(2, int(round(len_sp / 5.5)))
        pitch_s = len_sp / n_bays_s
        for kb_s in range(n_bays_s + 1):
            xp_s = -0.5 * len_sp + kb_s * pitch_s
            sp_sc.box((xp_s, 0.5 * dep_sp - 0.35, 0.5 * zh_sp), (0.68, 0.72, zh_sp), p["res_stone"])
        sp_sc.box((0.0, 0.5 * dep_sp - 0.10, 3.85), (len_sp - 0.8, 0.34, 0.78), p[fcol_k])
        if len_sp >= 20.0:
            sp_sc.text_3d(title_sp, (0.0, 0.5 * dep_sp + 0.10, 3.85), 0.34, p["sign_white"], local_yaw=math.pi, max_width=len_sp - 4.0, bold=True, depth=0.03)
        for fi_s in range(nfl_sp - 1):
            zf_s = 4.0 + fi_s * 3.3
            sp_sc.box((0.0, 0.0, zf_s + 0.55), (len_sp, dep_sp, 1.10), p["res_cream"] if fi_s % 2 == 0 else p["res_red"])
            sp_sc.box((0.0, 0.0, zf_s + 2.05), (len_sp - 0.45, dep_sp - 0.45, 1.90), p["res_glass"])
            sp_sc.box((0.0, 0.0, zf_s + 3.15), (len_sp + 0.15, dep_sp + 0.15, 0.30), p["res_stone"])
        sp_sc.box((0.0, 0.0, zh_sp + 0.28), (len_sp + 0.35, dep_sp + 0.35, 0.56), p["res_stone"])

    for wx_s, wy_s, zh_s in ((-18026.0, 1546.0, 36.0), (-18078.0, 1570.0, 34.0), (-18136.0, 1596.0, 35.0)):
        rs = root.child((wx_s - ox, wy_s - oy, 0.14), bent_yaw)
        rs.box((0.0, 0.0, 0.5 * zh_s), (36.0, 14.5, zh_s), p["res_cream"])
        for col_x in (-11.0, 0.0, 11.0):
            rs.box((col_x, 7.22, 0.5 * zh_s), (4.2, 0.25, zh_s), p["res_red"])
        for fi in range(11):
            zf = 2.8 + fi * 2.95
            rs.quad((16.5, 7.36, zf + 0.8), (-16.5, 7.36, zf + 0.8), (-16.5, 7.36, zf + 2.35), (16.5, 7.36, zf + 2.35), p["res_glass"])

    # Western Under-Viaduct Distant Streetwalls (`X = -18350..-18195`, strictly outside `road_safe_avoid`, closing `BJ12_H04_02` & `Route_01`!)
    for x0_w, x1_w, v0_n, v1_n, nf_n, col_n in (
        (-18298.0, -18252.0, 14.5, 27.5, 6, p["res_warm"]),
        (-18352.0, -18304.0, 14.5, 28.0, 8, p["res_cream"]),
    ):
        pts_wn = [(x0_w, y_interp(WB_GROUND_PTS, x0_w)), (x1_w, y_interp(WB_GROUND_PTS, x1_w))]
        _emit_safe_streetwall_block(root, corridor_band_x(pts_wn, v0_n, v1_n, cos_wb), nf_n, col_n, p, road_safe_avoid)

    for x0_s, x1_s, v0_s, v1_s, nf_s, col_s in (
        (-18242.0, -18192.0, -30.5, -17.5, 5, p["res_red"]),
        (-18298.0, -18248.0, -31.5, -18.0, 7, p["res_cream"]),
        (-18352.0, -18304.0, -32.0, -18.0, 9, p["res_warm"]),
    ):
        pts_ws = [(x0_s, y_interp(EB_GROUND_PTS, x0_s)), (x1_s, y_interp(EB_GROUND_PTS, x1_s))]
        _emit_safe_streetwall_block(root, corridor_band_x(pts_ws, v0_s, v1_s, cos_eb), nf_s, col_s, p, road_safe_avoid)


def build_landmark(ir, root) -> None:
    p = viaduct_palette(ir)
    build_viaduct_span(root, p, -18350.0, -18000.0, TILE_WORLD)
    _build_piers_overpass_and_station_entrance(root, p)
    _build_residential_park_wall_and_corner_horizon(root, p)
