"""Fushi Rd Viaduct & `H04-PD / PT` Curved Switchback Slab, Single Flared-Capital Piers & Landings (`bj10/fushi-brt`).

BJ10 Upgrades (`依据 H04-PD 和 PT 修西端折返弧板、单根扩口柱帽、缓台和栏杆。坡脚到桥面连续，按规范另交实际 walk.json，踏面数量证据不足须注明`):
  1. Curved West Switchback Landing Slab (`西端折返弧板`, `H04-PD-F` & `H04-PD-R`):
     - Replaces BJ09's square flat-ended slab (`s = 9.76..13.42`) with a sleek 24-segment semicircular
       cantilevered curved deck (`center = (11.35, 4.125), R = 1.605 m`, `s_tip = 9.745 m`, `Z_top = 3.420 m`)
       featuring a recessed medium-grey structural girder soffit and crisp overhanging white deck rim.
  2. Single Flared-Capital Piers (`单根扩口柱帽`, `H04-PD-F` & `H04-PD-R`):
     - Replaces BJ09's twin flat-headed columns under the west switchback with ONE centered chamfered-rectangular
       concrete pier at `(s = 11.75, u = 4.125)` topped by a 3D pyramidal flared capital (`扩口四棱台柱帽`),
       allowing the curved semicircular nose to cantilever gracefully westward.
     - Upgrades all ramp & upper-deck piers (`下跑缓台单柱`, `上跑缓台单柱`, `上层平桥单柱`) to matching single
       chamfered shafts with flared 3D capitals and dark base collars.
  3. Intermediate Rest Landings (`缓台`) & Continuous Curved/Sloped Dense-Baluster Guardrails (`栏杆`):
     - Widens & articulates both horizontal intermediate rest landings (`下跑缓台` `s = 23.30..25.90` at `Z = 1.800 m`
       and `上跑缓台` `s = 21.54..24.04` at `Z = 5.055 m`) with distinct medium-grey structural box-girder side webs
       so the horizontal landing inflection reads clearly in side views (`Audit_H04_PT`, `Offset`).
     - Wraps dense `0.18 m`-spaced vertical-bar metallic guardrails continuously around the `180 deg` semicircular
       west arc and along all flights & landings without obstructing the walking envelope.
  4. Preserves continuous 3D physical walkability (`Z = 0.150 -> 6.690 m`) for `walk.json` while noting in
     `review.md` that exact tread count/dimensions remain unconfirmed from side-view street photography.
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

# Lower flight: 11 treads (`s = 36.02 -> 25.90`), `2.60 m` horizontal lower rest landing (`s = 25.90 -> 23.30`), 11 treads (`23.30 -> 13.40`)
OV_N1 = 11
OV_DS1_A = 0.92
OV_DS1_B = 0.90
OV_DZ1 = (OV_Z_MID - OV_Z_PAD) / (2 * OV_N1)

# Upper flight: 11 treads (`s = 13.40 -> 21.54`), `2.50 m` horizontal upper rest landing (`s = 21.54 -> 24.04`), 11 treads (`24.04 -> 32.18`)
OV_N2 = 11
OV_DS2 = 0.74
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
    spacing: float = 0.18,
    end_posts: tuple[bool, bool] = (True, True),
) -> None:
    """Dense vertical-baluster Beijing municipal pedestrian overpass railing (`H04-PD-F` & `H04-PT-F`!)."""
    seg = math.hypot(s1 - s0, u1 - u0)
    if seg < 0.04:
        return
    sc.beam((s0, u0, z0 + height), (s1, u1, z1 + height), 0.060, 0.060, rail_mat)
    sc.beam((s0, u0, z0 + 0.90), (s1, u1, z1 + 0.90), 0.035, 0.035, post_mat)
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
        z_top_p = pz + height if is_main else pz + 0.90
        sc.cylinder((ps, pu, pz + (0.0 if is_main else 0.12)), (ps, pu, z_top_p), rad, rail_mat if is_main else post_mat, 6)


def _guardrail_polyline(
    sc,
    pts_suz: list[tuple[float, float, float]],
    post_mat: int,
    rail_mat: int,
    height: float = 1.06,
    spacing: float = 0.18,
) -> None:
    """Continuous curved/multi-segment dense-baluster guardrail without duplicate corner posts."""
    n_seg = len(pts_suz) - 1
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
    """Single concrete column with chamfered shaft, dark base collar & 3D flared pyramidal capital (`单根扩口柱帽`, `H04-PD`!)."""
    z_neck = max(0.45, z_soffit - cap_h)
    z_collar = min(1.02, z_neck - 0.12)
    shaft_poly = _chamfer_rect_poly(s_c, u_c, 0.5 * shaft_s, 0.5 * shaft_u, ch=0.09)
    if z_collar > 0.20:
        sc.extrude_shapely(shaft_poly.buffer(0.024, join_style=2), 0.14, z_collar, wall_mat=p["pier_collar"], top_mat=p["pier_collar"])
    sc.extrude_shapely(shaft_poly, 0.14, z_neck + 0.02, wall_mat=p["overpass_pier"], top_mat=p["overpass_pier"])

    # True 3D Flared Pyramidal Capital (`扩口四棱台柱帽`) flaring smoothly from `(shaft_s, shaft_u)` to `(cap_s, cap_u)`!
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
    # Upper capital bearing lip flush with girder soffit
    _box_bounds(sc, s_c - hs1, s_c + hs1, u_c - hu1, u_c + hu1, z_top_flare - 0.01, z_soffit + 0.015, p["overpass_pier"])


def _curved_west_switchback_poly(s_east: float = 13.42, s_arc_center: float = 11.35, u_center: float = 4.125, radius: float = 1.605, n_arc: int = 24) -> Polygon:
    """Semicircular west-ended switchback slab polygon (`西端折返弧板`, `s_tip = 9.745 m`, `u in [2.52, 5.73]`)."""
    pts = [(s_east, u_center - radius)]
    for k in range(n_arc + 1):
        ang = -0.5 * math.pi + (k / n_arc) * math.pi
        pts.append((s_arc_center - radius * math.cos(ang), u_center + radius * math.sin(ang)))
    pts.append((s_east, u_center + radius))
    return Polygon(pts)


def compute_north_overpass_walk_points() -> list[list[float]]:
    """Return dense world ENU `[x, y, z]` samples (`<= 0.72 m` horiz, `<= 0.15 m` vert) from sidewalk toe to upper deck."""
    pts_local: list[tuple[float, float, float]] = []

    # 1. Sidewalk toe & ground entry threshold pad (`s = 38.30 -> 36.15`, `Z = 0.150 -> 0.180 m`)
    pts_local.extend([
        (38.30, 4.95, OV_Z_SIDEWALK),
        (37.75, 4.95, OV_Z_SIDEWALK),
        (37.25, 4.95, OV_Z_PAD),
        (36.70, 4.95, OV_Z_PAD),
        (36.16, 4.95, OV_Z_PAD),
    ])

    # 2. Lower Flight 1A (`11` treads `s = 36.02 -> 25.90`, `Z = 0.180 -> 1.800 m`)
    for k in range(1, OV_N1 + 1):
        sb = 36.02 - (k - 1) * OV_DS1_A
        sa = 36.02 - k * OV_DS1_A
        zt = OV_Z_PAD + k * OV_DZ1
        pts_local.append((sb - 0.24, 4.95, zt))
        pts_local.append((sa + 0.22, 4.95, zt))

    # 3. Lower Intermediate Rest Landing (`下跑缓台`, `s = 25.90 -> 23.30`, `Z = 1.800 m`)
    for sl in (25.60, 25.00, 24.40, 23.80, 23.42):
        pts_local.append((sl, 4.95, OV_Z_LOW_REST))

    # 4. Lower Flight 1B (`11` treads `s = 23.30 -> 13.40`, `Z = 1.800 -> 3.420 m`)
    for k in range(1, OV_N1 + 1):
        sb = 23.30 - (k - 1) * OV_DS1_B
        sa = 23.30 - k * OV_DS1_B
        zt = OV_Z_LOW_REST + k * OV_DZ1
        pts_local.append((sb - 0.23, 4.95, zt))
        pts_local.append((sa + 0.21, 4.95, zt))

    # 5. Curved Semicircular West Switchback Turnaround (`西端折返弧板`, `Z = 3.420 m`, centered at `(11.40, 4.15), R_walk = 0.80 m`)
    #    Even with `±0.30 m` lateral walk-audit tracks, outer track radius is `1.10 m << 1.545 m` curved guardrail!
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

    # 6. Upper Flight 2A (`11` treads `s = 13.40 -> 21.54`, `Z = 3.420 -> 5.055 m`)
    for k in range(1, OV_N2 + 1):
        sa = 13.40 + (k - 1) * OV_DS2
        sb = 13.40 + k * OV_DS2
        zt = OV_Z_MID + k * OV_DZ2
        pts_local.append((sa + 0.19, 3.35, zt))
        pts_local.append((sb - 0.17, 3.35, zt))

    # 7. Widened Upper Intermediate Rest Landing (`上跑缓台`, `s = 21.54 -> 24.04`, `Z = 5.055 m`, `H04-PD-F`!)
    for sl in (21.82, 22.35, 22.90, 23.45, 23.90):
        pts_local.append((sl, 3.35, OV_Z_HIGH_REST))

    # 8. Upper Flight 2B (`11` treads `s = 24.04 -> 32.18`, `Z = 5.055 -> 6.690 m`)
    for k in range(1, OV_N2 + 1):
        sa = 24.04 + (k - 1) * OV_DS2
        sb = 24.04 + k * OV_DS2
        zt = OV_Z_HIGH_REST + k * OV_DZ2
        pts_local.append((sa + 0.19, 3.35, zt))
        pts_local.append((sb - 0.17, 3.35, zt))

    # 9. Upper Overpass Junction Deck (`s = 32.18 -> 41.17`, `Z = 6.690 m`)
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
        "deck_asphalt": ir.mat(f"{prefix}DeckAsphalt", "#494c51", kind="asphalt", rough=0.84),
        "walk_white": ir.mat(f"{prefix}OverpassWhite", "#dcdad3", rough=0.54),
        "overpass_girder": ir.mat(f"{prefix}OverpassBoxWeb", "#8d8a82", rough=0.72),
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
    """Curved semicircular west switchback, single flared-capital piers, widened rest landings & dense balusters (`H04-PD/PT`)."""
    ox, oy, _ = ORIGIN
    ov_sc = root.child((OV_WX0 - ox, OV_WY0 - oy, 0.0), OV_YAW)

    # 1. Ground Entry Threshold Pad (`s in [36.02, 37.55]`, `Z = 0.150 -> 0.180 m`, `u in [4.16, 5.74]`)
    _box_bounds(ov_sc, 36.02, 37.55, 4.16, 5.74, 0.12, OV_Z_PAD, p["walk_white"])

    # 2. Lower Flight 1A (`11` treads `s = 36.02 -> 25.90`, `Z = 0.180 -> 1.800 m`) + dark-soffit sloped box girder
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

    # 3. Lower Intermediate Rest Landing (`下跑缓台`, `s in [23.30, 25.90]`, `Z_top = 1.800 m`) + Single Flared-Capital Pier!
    _box_bounds(ov_sc, 23.28, 25.92, 4.22, 5.68, 1.38, 1.66, p["overpass_girder"])
    _box_bounds(ov_sc, 23.28, 25.92, 4.16, 5.74, 1.66, OV_Z_LOW_REST, p["walk_white"])
    _single_flared_capital_pier(ov_sc, 24.60, 4.95, 1.39, 0.54, 0.62, 1.12, 1.44, 0.36, p)

    # 4. Lower Flight 1B (`11` treads `s = 23.30 -> 13.40`, `Z = 1.800 -> 3.420 m`) + sloped box girder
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

    # 5. Semicircular Curved West Switchback Deck (`西端折返弧板`, `s_tip = 9.745 .. 13.42, u in [2.52, 5.73], Z_top = 3.420 m`)
    #    Supported by ONE Single Centered Flared-Capital Pier (`单根扩口柱帽`, `H04-PD-F` & `H04-PD-R`!)
    sw_poly = _curved_west_switchback_poly(s_east=13.42, s_arc_center=11.35, u_center=4.125, radius=1.605, n_arc=24)
    ov_sc.extrude_shapely(sw_poly.buffer(-0.09), 2.98, 3.26, wall_mat=p["overpass_girder"], top_mat=p["overpass_girder"])
    ov_sc.extrude_shapely(sw_poly, 3.26, OV_Z_MID, wall_mat=p["walk_white"], top_mat=p["walk_white"])
    _single_flared_capital_pier(ov_sc, 11.75, 4.125, 2.99, 0.74, 0.88, 1.48, 2.54, 0.56, p)

    # 6. Upper Flight 2A (`11` treads `s = 13.40 -> 21.54`, `Z = 3.420 -> 5.055 m`) + sleek sloped girder web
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

    # 7. Widened Upper Intermediate Rest Landing (`上跑缓台`, `s in [21.54, 24.04]`, `Z_top = 5.055 m`) + Single Flared-Capital Pier!
    _box_bounds(ov_sc, 21.52, 24.06, 2.56, 4.14, 4.61, 4.91, p["overpass_girder"])
    _box_bounds(ov_sc, 21.52, 24.06, 2.51, 4.19, 4.91, OV_Z_HIGH_REST, p["walk_white"])
    _single_flared_capital_pier(ov_sc, 22.79, 3.35, 4.62, 0.66, 0.74, 1.38, 1.56, 0.52, p)

    # 8. Upper Flight 2B (`11` treads `s = 24.04 -> 32.18`, `Z = 5.055 -> 6.690 m`) + sleek sloped girder web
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

    # 9. Upper Overpass Junction Deck (`s in [32.16, 41.30], u in [2.30, 4.70]`, `Z_top = 6.690 m`) + Single Flared-Capital Piers!
    _box_bounds(ov_sc, 32.16, 41.30, 2.38, 4.62, 6.01, 6.51, p["overpass_girder"])
    _box_bounds(ov_sc, 32.16, 41.30, 2.30, 4.70, 6.51, OV_Z_UPPER, p["walk_white"])
    _single_flared_capital_pier(ov_sc, 33.15, 3.50, 6.02, 0.76, 0.86, 1.54, 2.24, 0.62, p)
    _single_flared_capital_pier(ov_sc, 41.17, 3.50, 6.02, 0.82, 0.90, 1.62, 2.34, 0.64, p)

    # 10. Continuous Dense Vertical-Baluster Guardrails (`0.18 m` spacing), including Curved Semicircular West Railing!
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

    # Smooth 18-segment `180 deg` curved outer guardrail wrapping seamlessly around the west semicircular slab (`R_rail = 1.545 m`)!
    west_curve_rail: list[tuple[float, float, float]] = [(13.40, 5.67, OV_Z_MID), (11.35, 5.67, OV_Z_MID)]
    for k_r in range(1, 18):
        ang_r = 0.5 * math.pi - (k_r / 18.0) * math.pi
        west_curve_rail.append((11.35 - 1.545 * math.cos(ang_r), 4.125 + 1.545 * math.sin(ang_r), OV_Z_MID))
    west_curve_rail.extend([(11.35, 2.58, OV_Z_MID), (13.40, 2.58, OV_Z_MID)])
    _guardrail_polyline(ov_sc, west_curve_rail, p["rail_picket"], p["rail_silver"], spacing=0.17)

    # Short inner divider closure between lower & upper flights at `s = 13.40` (outside the curved turnaround)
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

    # 11. Main Longitudinal Overpass Span (`p_w1 -> p_w2`, `Z_top = 6.690 m`) + Mid-Span Single Flared-Capital Pier!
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

    for wx_pw in range(-18145, -18035, 6):
        wy0 = y_interp(WB_GROUND_PTS, float(wx_pw)) + 15.8 / cos_wb
        wy1 = y_interp(WB_GROUND_PTS, float(wx_pw + 6)) + 15.8 / cos_wb
        seg_l = math.hypot(6.0, wy1 - wy0)
        w_yaw = math.atan2(wy1 - wy0, 6.0)
        wsc = root.child((float(wx_pw) - ox, wy0 - oy, 0.145), w_yaw)
        wsc.box((0.0, 0.0, 1.08), (0.52, 0.52, 2.16), p["res_stone"])
        wsc.box((0.5 * seg_l, 0.0, 0.92), (seg_l, 0.34, 1.84), p["park_brick"])
        wsc.box((0.5 * seg_l, 0.0, 1.88), (seg_l + 0.1, 0.44, 0.10), p["res_stone"])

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
