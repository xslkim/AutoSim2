"""Fushi Rd Viaduct, `H04-PT` Refined Overpass Piers/Balusters/Cheeks & Street-Corner Horizon (`bj09/fushi-brt`).

BJ09 Upgrades (`用 H04-PT 核折返、支柱、栏杆、坡脚和踏面。无法判定台阶时保留已连通结构并标待证，改善街角与远景`):
  1. Preserves the proven 100%-connected 2-flight `180 deg` switchback walkable overpass trajectory
     (`Z = 0.150 -> 1.800 -> 3.420 -> 5.055 -> 6.690 m`, `compute_north_overpass_walk_points()`, `129` points)
     while adding continuous sloped outer box-girder fascia cheek plates (`连续斜梁侧板`) along both flights
     so side elevations (`Audit_H04_PT`, `Offset`) match `H04-PT-F`'s smooth municipal girder profile (marking
     the interior step-vs-slope surface detail as pending close-up verification).
  2. Upgrades overpass columns to warm light-grey concrete piers (`#cbc8c0`) with dark protective base collars
     (`H04-PT-R` right!) and flared hammerhead pier caps (`外挑盖梁柱帽`, `H04-PT-F`!), plus an intermediate
     east-span sidewalk pier at `s = 53.5` (`wx ≈ -18038`, clear of `-18024.5` side-street throat!).
  3. Upgrades all overpass guardrails to dense `0.18 m`-spaced vertical steel balusters (`密集竖杆栏杆`, `H04-PT-F`!).
  4. Closes the blank sky background & street corner in `Audit_H04_PT`, `Offset`, and `Main` (`core` inside
     `X <= -18000.5`): adds the `龙徽1910` red-brick park perimeter wall behind the overpass, NE side-street
     corner commercial/park entrance & 9F–11F residential background apartments (`Y = 1658..1765`).
"""

from __future__ import annotations

import math
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import (
    EB_GROUND_PTS,
    EB_VIADUCT_PTS,
    ORIGIN,
    TILE_WORLD,
    WB_GROUND_PTS,
    WB_VIADUCT_PTS,
    corridor_band_x,
    emit_world_poly,
    y_interp,
)

# Shared Anchor & Exact Geometry Constants for North Switchback Overpass & `walk.json`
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
OV_DS1 = 0.92
OV_DZ1 = (OV_Z_MID - OV_Z_PAD) / (2 * OV_N1)

OV_N2 = 11
OV_DS2 = 0.78
OV_DZ2 = (OV_Z_UPPER - OV_Z_MID) / (2 * OV_N2)


def _ov_to_world(s: float, u: float, z: float) -> list[float]:
    ca, sa = math.cos(OV_YAW), math.sin(OV_YAW)
    return [
        round(OV_WX0 + s * ca - u * sa, 4),
        round(OV_WY0 + s * sa + u * ca, 4),
        round(z, 4),
    ]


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
    spacing: float = 0.19,
) -> None:
    """Dense vertical-baluster Beijing municipal pedestrian overpass railing (`H04-PT-F`!)."""
    seg = math.hypot(s1 - s0, u1 - u0)
    if seg < 0.05:
        return
    sc.beam((s0, u0, z0 + height), (s1, u1, z1 + height), 0.062, 0.062, rail_mat)
    sc.beam((s0, u0, z0 + 0.90), (s1, u1, z1 + 0.90), 0.036, 0.036, post_mat)
    sc.beam((s0, u0, z0 + 0.12), (s1, u1, z1 + 0.12), 0.042, 0.042, post_mat)
    n_posts = max(1, int(round(seg / spacing)))
    for i in range(n_posts + 1):
        t = i / n_posts
        ps = s0 + t * (s1 - s0)
        pu = u0 + t * (u1 - u0)
        pz = z0 + t * (z1 - z0)
        is_main = (i == 0 or i == n_posts or i % 6 == 0)
        rad = 0.026 if is_main else 0.012
        z_top_p = pz + height if is_main else pz + 0.90
        sc.cylinder((ps, pu, pz + (0.0 if is_main else 0.12)), (ps, pu, z_top_p), rad, rail_mat if is_main else post_mat, 6)


def _overpass_hammerhead_pier(sc, s_c: float, u_c: float, z_soffit: float, radius: float, cap_u_w: float, p: dict) -> None:
    """Warm-grey concrete overpass column with dark protective base collar & flared hammerhead cap (`H04-PT-F/R`!)."""
    sc.cylinder((s_c, u_c, 0.14), (s_c, u_c, min(0.95, z_soffit - 0.25)), radius + 0.025, p["pier_collar"], 12)
    sc.cylinder((s_c, u_c, 0.14), (s_c, u_c, z_soffit - 0.34), radius, p["overpass_pier"], 14)
    # Tapered hammerhead pier capital (`盖梁柱帽`)
    _box_bounds(sc, s_c - radius - 0.18, s_c + radius + 0.18, u_c - 0.36 * cap_u_w, u_c + 0.36 * cap_u_w, z_soffit - 0.52, z_soffit - 0.26, p["overpass_pier"])
    _box_bounds(sc, s_c - radius - 0.30, s_c + radius + 0.30, u_c - 0.50 * cap_u_w, u_c + 0.50 * cap_u_w, z_soffit - 0.26, z_soffit + 0.01, p["overpass_pier"])


def compute_north_overpass_walk_points() -> list[list[float]]:
    """Return dense world ENU `[x, y, z]` samples (`<= 0.70 m` horiz, `<= 0.15 m` vert) from sidewalk to upper deck."""
    pts_local: list[tuple[float, float, float]] = []

    pts_local.extend([
        (38.10, 4.95, OV_Z_SIDEWALK),
        (37.55, 4.95, OV_Z_SIDEWALK),
        (37.05, 4.95, OV_Z_PAD),
        (36.50, 4.95, OV_Z_PAD),
        (35.95, 4.95, OV_Z_PAD),
    ])

    for k in range(1, OV_N1 + 1):
        sb = 35.80 - (k - 1) * OV_DS1
        sa = 35.80 - k * OV_DS1
        zt = OV_Z_PAD + k * OV_DZ1
        pts_local.append((sb - 0.24, 4.95, zt))
        pts_local.append((sa + 0.22, 4.95, zt))

    for sl in (25.35, 24.85, 24.30, 23.75):
        pts_local.append((sl, 4.95, OV_Z_LOW_REST))

    for k in range(1, OV_N1 + 1):
        sb = 23.52 - (k - 1) * OV_DS1
        sa = 23.52 - k * OV_DS1
        zt = OV_Z_LOW_REST + k * OV_DZ1
        pts_local.append((sb - 0.24, 4.95, zt))
        pts_local.append((sa + 0.22, 4.95, zt))

    pts_local.extend([
        (13.10, 4.95, OV_Z_MID),
        (12.50, 4.95, OV_Z_MID),
        (11.90, 4.82, OV_Z_MID),
        (11.45, 4.48, OV_Z_MID),
        (11.25, 4.02, OV_Z_MID),
        (11.38, 3.58, OV_Z_MID),
        (11.85, 3.35, OV_Z_MID),
        (12.50, 3.35, OV_Z_MID),
        (13.15, 3.35, OV_Z_MID),
    ])

    for k in range(1, OV_N2 + 1):
        sa = 13.40 + (k - 1) * OV_DS2
        sb = 13.40 + k * OV_DS2
        zt = OV_Z_MID + k * OV_DZ2
        pts_local.append((sa + 0.20, 3.35, zt))
        pts_local.append((sb - 0.18, 3.35, zt))

    for sl in (22.25, 22.70, 23.18):
        pts_local.append((sl, 3.35, OV_Z_HIGH_REST))

    for k in range(1, OV_N2 + 1):
        sa = 23.42 + (k - 1) * OV_DS2
        sb = 23.42 + k * OV_DS2
        zt = OV_Z_HIGH_REST + k * OV_DZ2
        pts_local.append((sa + 0.20, 3.35, zt))
        pts_local.append((sb - 0.18, 3.35, zt))

    for idx_u, su in enumerate((32.30, 32.95, 33.65, 34.35, 35.05, 35.75, 36.45, 37.15, 37.85, 38.55, 39.25, 39.95, 40.60, 41.17)):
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
        "deck_asphalt": ir.mat(f"{prefix}DeckAsphalt", "#494c51", kind="asphalt", rough=0.84),
        "walk_white": ir.mat(f"{prefix}OverpassWhite", "#dcdad3", rough=0.54),
        "overpass_pier": ir.mat(f"{prefix}OverpassPierGrey", "#c6c3bb", rough=0.68),
        "pier_collar": ir.mat(f"{prefix}PierBaseCollar", "#7e8287", rough=0.64),
        "walk_nosing": ir.mat(f"{prefix}OverpassNosing", "#9ea2a6", rough=0.62),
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
    emit_world_poly(root, fascia_n, 7.82, 8.54, p["conc_parapet"], clip_box)

    for pts_v in (WB_VIADUCT_PTS, EB_VIADUCT_PTS):
        for u_rib in (-4.65, -1.65, 1.65, 4.65):
            rib = corridor_band_x(pts_v, u_rib - 0.56, u_rib + 0.56, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
            emit_world_poly(root, rib, 6.76, 8.06, p["conc_beam"], clip_box)

    wx_j = -18332.0
    idx_j = 0
    while wx_j <= x_max - 1.5:
        if wx_j >= x_min + 1.5:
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
    """Connected 2-flight switchback structure + smooth side cheek plates, hammerhead piers & dense balusters."""
    ox, oy, _ = ORIGIN
    ov_sc = root.child((OV_WX0 - ox, OV_WY0 - oy, 0.0), OV_YAW)

    # 1. Ground Entry Threshold Pad (`Z = 0.150 -> 0.180 m`, `u in [4.20, 5.70]`)
    _box_bounds(ov_sc, 35.80, 37.35, 4.16, 5.74, 0.12, OV_Z_PAD, p["walk_white"])

    # 2. Flight 1A (`11` physical treads `s = 35.80 -> 25.68`, `Z = 0.180 -> 1.800 m`) + continuous side fascia cheek plates!
    ov_sc.beam((35.50, 4.95, 0.08), (25.68, 4.95, 1.44), 1.46, 0.24, p["walk_white"])
    for u_ck in (4.19, 5.71):
        ov_sc.beam((36.10, u_ck, 0.12), (25.68, u_ck, 1.62), 0.10, 0.44, p["walk_white"])
    for k in range(1, OV_N1 + 1):
        sa = 35.80 - k * OV_DS1
        sb = 35.80 - (k - 1) * OV_DS1
        zt = OV_Z_PAD + k * OV_DZ1
        zb = max(0.13, zt - 0.32)
        _box_bounds(ov_sc, sa, sb + 0.02, 4.20, 5.70, zb, zt, p["walk_white"])
        _box_bounds(ov_sc, sb - 0.04, sb + 0.005, 4.24, 5.66, zt - 0.015, zt + 0.001, p["walk_nosing"])

    # 3. Lower Rest Landing (`s in [23.52, 25.68]`, `Z_top = 1.800 m`) + sculpted hammerhead pier
    _box_bounds(ov_sc, 23.50, 25.70, 4.16, 5.74, 1.38, OV_Z_LOW_REST, p["walk_white"])
    _overpass_hammerhead_pier(ov_sc, 24.60, 4.95, 1.39, 0.26, 1.50, p)

    # 4. Flight 1B (`11` physical treads `s = 23.52 -> 13.40`, `Z = 1.800 -> 3.420 m`) + side fascia cheek plates!
    ov_sc.beam((23.52, 4.95, 1.50), (13.40, 4.95, 3.10), 1.46, 0.24, p["walk_white"])
    for u_ck in (4.19, 5.71):
        ov_sc.beam((23.52, u_ck, 1.62), (13.40, u_ck, 3.24), 0.10, 0.46, p["walk_white"])
    for k in range(1, OV_N1 + 1):
        sa = 23.52 - k * OV_DS1
        sb = 23.52 - (k - 1) * OV_DS1
        zt = OV_Z_LOW_REST + k * OV_DZ1
        _box_bounds(ov_sc, sa, sb + 0.02, 4.20, 5.70, zt - 0.32, zt, p["walk_white"])
        _box_bounds(ov_sc, sb - 0.04, sb + 0.005, 4.24, 5.66, zt - 0.015, zt + 0.001, p["walk_nosing"])

    # 5. `180 deg` Switchback Mid-Landing (`s in [9.80, 13.40], u in [2.55, 5.70]`, `Z_top = 3.420 m`) + hammerhead piers
    _box_bounds(ov_sc, 9.76, 13.42, 2.51, 5.74, 2.94, OV_Z_MID, p["walk_white"])
    _box_bounds(ov_sc, 10.18, 11.22, 2.65, 5.60, 2.68, 2.96, p["overpass_pier"])
    _overpass_hammerhead_pier(ov_sc, 10.70, 5.10, 2.69, 0.29, 1.30, p)
    _overpass_hammerhead_pier(ov_sc, 10.70, 3.12, 2.69, 0.29, 1.30, p)

    # 6. Flight 2A (`11` physical treads `s = 13.40 -> 21.98`, `Z = 3.420 -> 5.055 m`) + side fascia cheek plates!
    ov_sc.beam((13.40, 3.35, 3.12), (21.98, 3.35, 4.74), 1.56, 0.24, p["walk_white"])
    for u_ck2 in (2.54, 4.16):
        ov_sc.beam((13.40, u_ck2, 3.24), (21.98, u_ck2, 4.87), 0.10, 0.46, p["walk_white"])
    for k in range(1, OV_N2 + 1):
        sa = 13.40 + (k - 1) * OV_DS2
        sb = 13.40 + k * OV_DS2
        zt = OV_Z_MID + k * OV_DZ2
        _box_bounds(ov_sc, sa - 0.02, sb, 2.55, 4.15, zt - 0.32, zt, p["walk_white"])
        _box_bounds(ov_sc, sa - 0.005, sa + 0.04, 2.59, 4.11, zt - 0.015, zt + 0.001, p["walk_nosing"])

    # 7. Upper Rest Landing (`s in [21.98, 23.42]`, `Z_top = 5.055 m`) + hammerhead pier
    _box_bounds(ov_sc, 21.96, 23.44, 2.51, 4.19, 4.62, OV_Z_HIGH_REST, p["walk_white"])
    _overpass_hammerhead_pier(ov_sc, 22.70, 3.35, 4.63, 0.32, 1.65, p)

    # 8. Flight 2B (`11` physical treads `s = 23.42 -> 32.00`, `Z = 5.055 -> 6.690 m`) + side fascia cheek plates!
    ov_sc.beam((23.42, 3.35, 4.76), (32.00, 3.35, 6.38), 1.56, 0.24, p["walk_white"])
    for u_ck2 in (2.54, 4.16):
        ov_sc.beam((23.42, u_ck2, 4.87), (32.00, u_ck2, 6.50), 0.10, 0.46, p["walk_white"])
    for k in range(1, OV_N2 + 1):
        sa = 23.42 + (k - 1) * OV_DS2
        sb = 23.42 + k * OV_DS2
        zt = OV_Z_HIGH_REST + k * OV_DZ2
        _box_bounds(ov_sc, sa - 0.02, sb, 2.55, 4.15, zt - 0.32, zt, p["walk_white"])
        _box_bounds(ov_sc, sa - 0.005, sa + 0.04, 2.59, 4.11, zt - 0.015, zt + 0.001, p["walk_nosing"])

    # 9. Upper Overpass Junction Deck (`s in [31.98, 41.30], u in [2.30, 4.70]`, `Z_top = 6.690 m`) + hammerhead piers
    _box_bounds(ov_sc, 31.98, 41.30, 2.30, 4.70, 6.010, OV_Z_UPPER, p["walk_white"])
    _overpass_hammerhead_pier(ov_sc, 32.85, 3.50, 6.02, 0.38, 2.25, p)
    _overpass_hammerhead_pier(ov_sc, 41.17, 3.50, 6.02, 0.44, 2.35, p)

    # 10. Dense Vertical-Picket Municipal Guardrails (`0.19 m` baluster spacing, zero walking-path obstruction!)
    for u_f1 in (4.23, 5.67):
        _guardrail_run(ov_sc, 37.25, u_f1, OV_Z_PAD, 35.80, u_f1, OV_Z_PAD, p["rail_picket"], p["rail_silver"])
        _guardrail_run(ov_sc, 35.80, u_f1, OV_Z_PAD, 25.68, u_f1, OV_Z_LOW_REST, p["rail_picket"], p["rail_silver"])
        _guardrail_run(ov_sc, 25.68, u_f1, OV_Z_LOW_REST, 23.52, u_f1, OV_Z_LOW_REST, p["rail_picket"], p["rail_silver"])
        _guardrail_run(ov_sc, 23.52, u_f1, OV_Z_LOW_REST, 13.40, u_f1, OV_Z_MID, p["rail_picket"], p["rail_silver"])

    _guardrail_run(ov_sc, 13.40, 5.67, OV_Z_MID, 9.84, 5.67, OV_Z_MID, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 9.84, 5.67, OV_Z_MID, 9.84, 2.58, OV_Z_MID, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 9.84, 2.58, OV_Z_MID, 13.40, 2.58, OV_Z_MID, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 13.40, 4.23, OV_Z_MID, 13.40, 4.12, OV_Z_MID, p["rail_picket"], p["rail_silver"])

    for u_f2 in (2.58, 4.12):
        _guardrail_run(ov_sc, 13.40, u_f2, OV_Z_MID, 21.98, u_f2, OV_Z_HIGH_REST, p["rail_picket"], p["rail_silver"])
        _guardrail_run(ov_sc, 21.98, u_f2, OV_Z_HIGH_REST, 23.42, u_f2, OV_Z_HIGH_REST, p["rail_picket"], p["rail_silver"])
        _guardrail_run(ov_sc, 23.42, u_f2, OV_Z_HIGH_REST, 32.02, u_f2, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])

    _guardrail_run(ov_sc, 32.02, 4.12, OV_Z_UPPER, 32.02, 4.66, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 32.02, 2.58, OV_Z_UPPER, 32.02, 2.34, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 32.02, 4.66, OV_Z_UPPER, 41.20, 4.66, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])
    _guardrail_run(ov_sc, 32.02, 2.34, OV_Z_UPPER, 41.20, 2.34, OV_Z_UPPER, p["rail_picket"], p["rail_silver"])

    # 11. Main Longitudinal Overpass Span (`p_w1 -> p_w2`, `Z_top = 6.690 m`) + Mid-Span Sidewalk Pier (`H04-PT-F` & `H04-PT-R`!)
    p_w1 = _ov_to_world(41.17, 3.50, 6.35)
    p_w2 = [-18002.85, 1636.95, 6.35]
    dx_sp, dy_sp = p_w2[0] - p_w1[0], p_w2[1] - p_w1[1]
    span_len = math.hypot(dx_sp, dy_sp)
    span_yaw = math.atan2(dy_sp, dx_sp)
    sp_sc = root.child((p_w1[0] - ox, p_w1[1] - oy, 0.0), span_yaw)
    sp_sc.beam((0.0, 0.0, 6.35), (span_len, 0.0, 6.35), 2.40, 0.68, p["walk_white"])
    _guardrail_run(sp_sc, 0.0, 1.16, OV_Z_UPPER, span_len, 1.16, OV_Z_UPPER, p["rail_picket"], p["rail_silver"], spacing=0.22)
    _guardrail_run(sp_sc, 0.0, -1.16, OV_Z_UPPER, span_len, -1.16, OV_Z_UPPER, p["rail_picket"], p["rail_silver"], spacing=0.22)
    # Additional east sidewalk hammerhead pier at `13.5 m` along span (`wx ≈ -18036.8`, strictly on north sidewalk west of `-18024.5` branch!)
    _overpass_hammerhead_pier(sp_sc, 13.5, 0.0, 6.02, 0.42, 2.30, p)


def _build_piers_overpass_and_station_entrance(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)

    for wx_b in (-18236.0, -18204.0, -18172.0, -18140.0, -18108.0, -18076.0, -18044.0, -18012.0):
        yc_v = 0.5 * (y_interp(WB_VIADUCT_PTS, wx_b) + y_interp(EB_VIADUCT_PTS, wx_b))
        b_sc = root.child((wx_b - ox, yc_v - oy, 0.0), bent_yaw)
        for py_off in (-4.25, 4.25):
            b_sc.box((0.0, py_off, 2.92), (1.65, 1.55, 5.52), p["conc_pier"])
            b_sc.box((0.0, py_off, 0.32), (1.85, 1.75, 0.32), p["conc_beam"])
        b_sc.box((0.0, 0.0, 6.20), (1.85, 23.6, 1.12), p["conc_beam"])
        for yg_b in (-10.75, -7.75, -4.45, -1.45, 1.45, 4.45, 7.75, 10.75):
            b_sc.box((0.0, yg_b, 6.77), (0.95, 0.85, 0.14), p["expansion_seam"])
        for sy_h in (-1.0, 1.0):
            b_sc.beam((0.0, sy_h * 5.0, 5.45), (0.0, sy_h * 11.6, 6.15), 1.65, 0.72, p["conc_beam"])

        if abs(wx_b - (-18012.0)) < 0.5:
            b_sc.box((0.0, 16.8, 6.18), (1.75, 14.5, 1.05), p["conc_parapet"])
            b_sc.beam((0.0, 10.5, 5.25), (0.0, 14.8, 6.15), 1.65, 0.80, p["conc_parapet"])
            # North portal column with dark grey base protective collar (`H04-PT-R` right foreground!)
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

    ys_st = y_interp(EB_GROUND_PTS, -18011.0) - 9.6 / math.cos(math.radians(24.53))
    st_sc = root.child((-18011.0 - ox, ys_st - oy, 0.15), bent_yaw)
    st_sc.beam((-4.5, 0.0, 0.45), (7.5, 0.0, 5.25), 2.0, 0.62, p["res_red"])
    st_sc.cylinder((7.5, 0.0, 0.0), (7.5, 0.0, 5.25), 0.42, p["conc_pier"], 10)


def _build_residential_park_wall_and_corner_horizon(root, p: dict) -> None:
    """North park perimeter wall, NE street corner & background towers closing `Audit_H04_PT` & `Offset` sky!"""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)
    cos_wb = math.cos(math.radians(24.66))
    cos_eb = math.cos(math.radians(24.53))

    # 1. `龙徽1910文化创意产业园` Red-Brick & Stone-Coping Park Perimeter Wall behind North Sidewalk (`H04-PT-F` left!)
    for wx_pw in range(-18145, -18035, 6):
        wy0 = y_interp(WB_GROUND_PTS, float(wx_pw)) + 15.8 / cos_wb
        wy1 = y_interp(WB_GROUND_PTS, float(wx_pw + 6)) + 15.8 / cos_wb
        seg_l = math.hypot(6.0, wy1 - wy0)
        w_yaw = math.atan2(wy1 - wy0, 6.0)
        wsc = root.child((float(wx_pw) - ox, wy0 - oy, 0.145), w_yaw)
        wsc.box((0.0, 0.0, 1.08), (0.52, 0.52, 2.16), p["res_stone"])
        wsc.box((0.5 * seg_l, 0.0, 0.92), (seg_l, 0.34, 1.84), p["park_brick"])
        wsc.box((0.5 * seg_l, 0.0, 1.88), (seg_l + 0.1, 0.44, 0.10), p["res_stone"])

    # 2. North Residential Slabs (`w1326209068`) + Background Mid-Rise Apartment & Creative-Park Towers (`Y = 1665..1758`)
    n_bldg1 = Polygon([
        (-18250.54, 1750.99), (-18179.91, 1726.46), (-18118.61, 1725.97), (-18061.91, 1710.86),
        (-18057.11, 1724.95), (-18129.18, 1739.84), (-18244.36, 1764.19),
    ])
    emit_world_poly(root, n_bldg1, 0.14, 3.8, p["res_stone"])
    for fi in range(6):
        zf = 3.8 + fi * 2.95
        emit_world_poly(root, n_bldg1, zf, zf + 1.02, p["res_cream"])
        emit_world_poly(root, n_bldg1.buffer(-0.20), zf + 1.02, zf + 2.65, p["res_glass"])
        emit_world_poly(root, n_bldg1, zf + 2.65, zf + 2.95, p["res_stone"])
    emit_world_poly(root, n_bldg1.buffer(0.12), 21.5, 22.05, p["res_stone"])

    # Additional North-East Street-Corner & Horizon Closure Blocks (`100%` inside `core` `X <= -18001.2`, clear of `shop_sc`!)
    # Closes the empty left/center horizon seen in `BJ08 H04-PT.png` and `Offset.png`!
    north_horizon_blocks = (
        # Creative-park red-brick & glass 4F hall behind the park trees (`X = -18075, Y = 1692`, framing `shop_sc`)
        (-18074.0, 1696.0, 26.0, 12.5, 4, "park_brick"),
        # 10F Residential Tower rising behind the north side-street (`Offset` & `H04-PT` center-left skyline!)
        (-18020.0, 1706.0, 28.0, 13.5, 10, "res_warm"),
        # NE Side-Street Corner 7F Residential/Commercial Block (`X = -18009.5, Y = 1666.0`, max X <= -18001.2!)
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

    # North commercial convenience pavilion at side-street corner (`X = -18038, Y = 1693`, `0 / 2` blocked storefronts!)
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

    # 3. Opposite-Side (South) Street-Front Podiums & 12F Residential High-Rises
    south_podium_specs = (
        (-18008.5, 11.0, 3, "社区便民服务", "shop_dark"),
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


def build_landmark(ir, root) -> None:
    p = viaduct_palette(ir)
    build_viaduct_span(root, p, -18350.0, -18000.0, TILE_WORLD)
    _build_piers_overpass_and_station_entrance(root, p)
    _build_residential_park_wall_and_corner_horizon(root, p)
