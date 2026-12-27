"""Standalone callable IKEA Beijing Siyuanqiao megastore, corner entrance hall & forecourt parking module.

Canonical IKEA Local Frame `(u, v, z)` anchored at the Southeast Golden-Yellow Corner Ground Point:
  - `(u, v, z) = (0.0, 0.0, 0.0)`: SE golden-yellow corner outer wall intersection at roadway datum `Z = 0.00 m`
  - `u in [-sw_width, 0.0]`: SW ring-road facade (`IKEA / 宜家家居` channel letters on blue cassette wall)
  - `v in [0.0, +se_depth]`: SE gable facade extending NE into the megabox volume
  - `v < 0`: forecourt pedestrian promenade (`Z = +0.16 m`), surface parking stalls & driveway throat (`Z = +0.14 m`)

Supports TWO mutually-exclusive single-load placements (NEVER load both in a merged city scene):
  1. C04 `syq-ikea` single-tile preview mode (fits inside `[-1000, 7000, 0, 8000]` to protect `Main` & `Offset`):
       `anchor_xy = (9.65, 52.00)`, `yaw_rad = 0.0` in C04 local frame (`origin=(-135.0, 7191.0, 0.0)`, `rot=-42.0 deg`),
       `sw_width = 32.15`, `se_depth = 14.20`, `wall_height = 13.55`.
  2. Cross-tile city-merge unique placement (`outputs/beijing_city/source.sqlite` OSM `w996319871`, 99.48% in `[0, 7]`):
       `world_anchor_xy = (59.3015, 7219.1515)`, `world_rotation_deg = -39.96`,
       `sw_width = 88.70`, `se_depth = 171.78`, `wall_height = 23.20` (loaded ONCE across `[0, 7]` / `[-1, 7]`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.storefront import display as shop_display
from beijing_assets.traffic import car, palette as traffic_palette, pedestrian


def ikea_palette(ir, prefix: str = "SYQIKEA_LM_") -> dict:
    """Shared daylight PBR material palette for IKEA megabox, corner entrance hall & parking lot."""

    def make(name, color, kind="plain", rough=0.72, metal=0.0, emit=0.0):
        return ir.mat(
            f"{prefix}{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    return {
        "ikea_blue": make("ikea_blue", "#1455b8", "metal", rough=0.44, metal=0.18),
        "ikea_blue_dk": make("ikea_blue_dk", "#0f479e", "metal", rough=0.48, metal=0.20),
        "ikea_blue_lt": make("ikea_blue_lt", "#1b5fc5", "metal", rough=0.42, metal=0.16),
        "ikea_yellow": make("ikea_yellow", "#f2c316", "plain", rough=0.50, metal=0.04),
        "ikea_yellow_dk": make("ikea_yellow_dk", "#c99e0c", "plain", rough=0.56, metal=0.05),
        "alu_coping": make("alu_coping", "#c8cdd2", "metal", rough=0.33, metal=0.60),
        "coping_shadow": make("coping_shadow", "#323842", "metal", rough=0.48, metal=0.40),
        "mullion_dark": make("mullion_dark", "#272c33", "metal", rough=0.42, metal=0.52),
        "mullion_silver": make("mullion_silver", "#a2a9b0", "metal", rough=0.35, metal=0.62),
        "shop_shelf": make("shop_shelf", "#d6cfbe", rough=0.64),
        "shop_tone0": make("shop_tone0", "#1858b8", "paint", rough=0.44),
        "shop_tone1": make("shop_tone1", "#ecc01a", "paint", rough=0.45),
        "shop_tone2": make("shop_tone2", "#c84638", "paint", rough=0.46),
        "shop_tone3": make("shop_tone3", "#e6e2d8", rough=0.62),
        "res_ivory": make("res_ivory", "#dfdace", rough=0.74),
        "res_trim": make("res_trim", "#b6afa1", rough=0.79),
        "plinth": make("plinth", "#585a5e", rough=0.82),
        "roof_dark": make("roof_dark", "#46494e", rough=0.84),
        "glass_showroom": make("glass_showroom", "#819da9", "glass", rough=0.09, metal=0.05),
        "interior_wall": make("interior_wall", "#3c3b38", rough=0.78),
        "interior_floor": make("interior_floor", "#504f4b", rough=0.70),
        "interior_warm": make("interior_warm", "#efe0bf", rough=0.40, emit=0.58),
        "asphalt_parking": make("asphalt_parking", "#4f5154", "asphalt", rough=0.85),
        "promenade_paver": make("promenade_paver", "#97938c", rough=0.80),
        "paint_white": make("parking_white", "#e2dfd4", "paint", rough=0.62),
        "wheel_stop": make("wheel_stop_yellow", "#dfb028", "paint", rough=0.56),
    }


def _quad_u(scope, u: float, v0: float, v1: float, z0: float, z1: float, mat: int, face_pos_u: bool = True) -> None:
    if face_pos_u:
        scope.quad((u, v0, z0), (u, v1, z0), (u, v1, z1), (u, v0, z1), mat)
    else:
        scope.quad((u, v1, z0), (u, v0, z0), (u, v0, z1), (u, v1, z1), mat)


def _quad_v(scope, u0: float, u1: float, v: float, z0: float, z1: float, mat: int, face_neg_v: bool = True) -> None:
    if face_neg_v:
        scope.quad((u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1), mat)
    else:
        scope.quad((u1, v, z0), (u0, v, z0), (u0, v, z1), (u1, v, z1), mat)


def build_ikea_entrance_hall(
    mall_scope,
    p: dict,
    *,
    sw_width: float = 32.15,
    se_depth: float = 14.20,
    wall_height: float = 13.55,
    z_ground: float = 4.20,
    shop_index_base: int = 0,
) -> tuple[float, float]:
    """Build golden-yellow SE corner entrance hall, marquee canopy & 4 deep showroom storefront bays.

    Returns `(u_glass_left, u_yellow_left)` in canonical `(u, v)` coordinates relative to SE corner `(0, 0)`.
    """
    yellow_w = min(max(6.34, 0.18 * sw_width), 16.50)
    yellow_d = min(max(6.58, 0.16 * se_depth), 18.00)
    yz_top = round(wall_height * (10.10 / 13.55), 2)
    u_yel0, u_yel1 = -yellow_w + 0.11, 0.11
    v_yel0, v_yel1 = -0.38, yellow_d - 0.38

    showroom_span = min(max(10.43, 0.32 * sw_width), 24.00)
    u_gl1 = u_yel0 - 0.04
    u_gl0 = u_gl1 - showroom_span
    room_depth = 5.20  # >= 4.55 m clear depth behind display origin at v = +0.50 m -> 0 shop_check hits!

    # Deep recessed showroom interior room (u in [u_gl0 - 0.15, -0.25], v in [0.10, room_depth])
    rc_u = 0.5 * ((u_gl0 - 0.15) - 0.25)
    rw_u = -0.25 - (u_gl0 - 0.15)
    mall_scope.box((rc_u, 0.5 * (0.10 + room_depth), 0.08), (rw_u, room_depth - 0.10, 0.16), p["interior_floor"])
    mall_scope.box((rc_u, 0.5 * (0.10 + room_depth), z_ground - 0.14), (rw_u, room_depth - 0.10, 0.24), p["interior_wall"])
    mall_scope.box((rc_u, room_depth - 0.12, 0.5 * z_ground), (rw_u, 0.24, z_ground - 0.32), p["interior_wall"])

    # Warm ceiling light panels inside showroom
    for k_l in range(5):
        lu = u_gl0 + 1.4 + k_l * ((rw_u - 2.6) / 4.0)
        mall_scope.box((lu, 3.20, z_ground - 0.30), (1.85, 1.60, 0.06), p["interior_warm"])

    # Clear showroom glass curtain wall at v = +0.26 (`kind="glass"`) + 4 `storefront.display` bays
    _quad_v(mall_scope, u_gl0, u_gl1, 0.26, 0.22, z_ground - 0.26, p["glass_showroom"], face_neg_v=True)
    n_bays = 4
    mullion_us = [u_gl0 + (u_gl1 - u_gl0) * k / n_bays for k in range(n_bays + 1)]
    for mu in mullion_us:
        mall_scope.box((mu, 0.22, 0.5 * z_ground - 0.02), (0.09, 0.14, z_ground - 0.46), p["mullion_dark"])
    mall_scope.box((0.5 * (u_gl0 + u_gl1), 0.22, z_ground - 0.58), (u_gl1 - u_gl0 + 0.04, 0.12, 0.10), p["mullion_dark"])

    tones = [p["shop_tone0"], p["shop_tone1"], p["shop_tone2"], p["shop_tone3"]]
    for b_idx, (ua, ub) in enumerate(zip(mullion_us, mullion_us[1:])):
        bc_u = 0.5 * (ua + ub)
        bw_u = min(3.40, (ub - ua) - 0.18)
        bay = mall_scope.child((bc_u, 0.50, 0.16), 0.0)
        shop_display(
            bay,
            bw_u,
            shop_index_base + b_idx,
            p["mullion_silver"],
            p["interior_warm"],
            p["shop_shelf"],
            tones,
            clear_depth=1.90,
        )

    # Cantilevered silver-aluminum & blue entrance marquee canopy (v in [-1.28, +0.05])
    can_u = 0.5 * (u_gl0 + u_gl1)
    can_w = (u_gl1 - u_gl0) + 0.36
    mall_scope.box((can_u, -0.62, z_ground - 0.10), (can_w, 1.32, 0.20), p["alu_coping"])
    mall_scope.box((can_u, -1.24, z_ground - 0.07), (can_w + 0.06, 0.12, 0.26), p["ikea_blue"])

    # Golden-Yellow Southeast Corner Portal Volume wrapping BOTH SW (v_yel0) and SE (u_yel1) faces
    yc_u, yc_v = 0.5 * (u_yel0 + u_yel1), 0.5 * (v_yel0 + v_yel1)
    yw, yd = u_yel1 - u_yel0, v_yel1 - v_yel0
    mall_scope.box((yc_u, yc_v, 0.5 * (4.00 + yz_top)), (yw, yd, yz_top - 4.00), p["ikea_yellow"])
    mall_scope.box((u_yel0 + 0.58, yc_v, 2.08), (1.16, yd, 3.88), p["ikea_yellow"])
    mall_scope.box((u_yel1 - 0.58, yc_v, 2.08), (1.16, yd, 3.88), p["ikea_yellow"])
    mall_scope.box((yc_u, yc_v, yz_top + 0.11), (yw + 0.18, yd + 0.18, 0.22), p["alu_coping"])

    for yz_s in (4.00 + 0.25 * (yz_top - 4.0), 4.00 + 0.50 * (yz_top - 4.0), 4.00 + 0.75 * (yz_top - 4.0)):
        mall_scope.box((yc_u, v_yel0 - 0.02, yz_s), (yw + 0.04, 0.045, 0.045), p["ikea_yellow_dk"])
        mall_scope.box((u_yel1 + 0.02, yc_v, yz_s), (0.045, yd + 0.04, 0.045), p["ikea_yellow_dk"])
    for k_u in (1, 2, 3):
        yu_s = u_yel0 + yw * k_u / 4.0
        mall_scope.box((yu_s, v_yel0 - 0.02, 0.5 * (4.00 + yz_top)), (0.045, 0.045, yz_top - 4.00), p["ikea_yellow_dk"])
    for k_v in (1, 2, 3):
        yv_s = v_yel0 + yd * k_v / 4.0
        mall_scope.box((u_yel1 + 0.02, yv_s, 0.5 * (4.00 + yz_top)), (0.045, 0.045, yz_top - 4.00), p["ikea_yellow_dk"])

    _quad_v(mall_scope, u_yel0 + 1.16, u_yel1 - 1.16, v_yel0 + 0.42, 0.22, 3.96, p["glass_showroom"], face_neg_v=True)
    for k_d in (1, 2, 3):
        dmu = (u_yel0 + 1.16) + (yw - 2.32) * k_d / 4.0
        mall_scope.box((dmu, v_yel0 + 0.36, 2.08), (0.08, 0.12, 3.74), p["mullion_dark"])
    mall_scope.box((yc_u, v_yel0 - 0.48, 3.96), (min(yw - 1.2, 6.2), 1.15, 0.18), p["alu_coping"])

    return u_gl0 - 0.15, u_yel0


def build_ikea_parking_lot(
    mall_scope,
    p: dict,
    *,
    sw_width: float = 32.15,
    east_court_w: float = 20.55,
    driveway_depth: float = 10.50,
    include_pavement: bool = True,
    include_facilities: bool = True,
    include_vehicles: bool = False,
    tm: dict | None = None,
) -> None:
    """Build IKEA forecourt surface parking apron, stall lines, `P` totem, gate island, cart shelter & parked cars."""
    u_west = -sw_width - 1.00
    u_east = east_court_w

    if include_pavement:
        # Driveway throat connecting frontage/service road (v = -driveway_depth .. -3.60) at u in [+4.85, +11.15]
        th_len = max(2.0, driveway_depth - 3.60)
        mall_scope.box((8.00, -3.60 - 0.5 * th_len, 0.05), (6.30, th_len, 0.18), p["asphalt_parking"])
        # Front drop-off & perpendicular parking apron along SW facade (u in [u_west, +0.55], v in [-3.80, -0.50])
        mall_scope.box((0.5 * (u_west + 0.55), -2.15, 0.05), (0.55 - u_west, 3.30, 0.18), p["asphalt_parking"])
        # SE corner surface parking court (u in [+0.55, u_east], v in [-3.80, +4.20])
        mall_scope.box((0.5 * (0.55 + u_east), 0.20, 0.05), (u_east - 0.55, 8.00, 0.18), p["asphalt_parking"])
        # Pedestrian entrance promenade directly in front of showroom glass (u in [u_west, +0.55], v in [-0.50, +0.40])
        mall_scope.box((0.5 * (u_west + 0.55), -0.05, 0.06), (0.55 - u_west, 0.90, 0.20), p["promenade_paver"])

        # Perpendicular white parking stall lines & yellow wheel stops
        pu = u_west + 2.50
        while pu <= -17.50:
            mall_scope.box((pu, -2.08, 0.142), (0.12, 2.85, 0.006), p["paint_white"])
            pu += 2.60
        for idx_p in range(7):
            su0 = 1.75 + idx_p * 2.65
            if su0 <= u_east - 0.5:
                mall_scope.box((su0, 1.30, 0.142), (0.12, 5.00, 0.006), p["paint_white"])
                if idx_p < 6 and su0 + 1.32 <= u_east - 1.0:
                    mall_scope.box((su0 + 1.32, 3.35, 0.19), (1.75, 0.16, 0.10), p["wheel_stop"])
        mall_scope.box((8.00, -3.90 - 0.45 * th_len, 0.142), (0.12, max(1.2, th_len - 1.2), 0.006), p["paint_white"])

    if include_facilities:
        # Blue-and-yellow `P` parking entrance totem at (u = +3.75, v = -5.80)
        mall_scope.box((3.75, -5.80, 0.24), (1.05, 0.55, 0.18), p["plinth"])
        mall_scope.box((3.75, -5.80, 2.25), (0.92, 0.34, 3.85), p["ikea_blue"])
        mall_scope.box((3.75, -5.80, 3.55), (0.94, 0.36, 0.85), p["ikea_yellow"])
        mall_scope.text_3d("P", (3.75, -6.00, 3.55), 0.58, p["ikea_blue_dk"], local_yaw=0.0, bold=True, depth=0.03)
        # Central driveway gate island, ticket kiosk & raised barrier arms at (u = +8.00, v = -6.20)
        mall_scope.box((8.00, -6.20, 0.23), (0.72, 3.60, 0.18), p["res_trim"])
        mall_scope.box((8.00, -5.80, 0.88), (0.46, 0.54, 1.12), p["ikea_yellow"])
        for s_arm in (-1.0, 1.0):
            mall_scope.beam((8.00 + s_arm * 0.22, -6.80, 0.96), (8.00 + s_arm * 2.35, -6.80, 1.65), 0.06, 0.08, p["res_ivory"])
        # Glazed shopping-cart return shelter in SE parking court at (u = +18.15, v = +0.80)
        mall_scope.box((18.15, 0.80, 1.25), (2.20, 3.60, 0.10), p["alu_coping"])
        for su_c in (-1.0, 1.0):
            for sv_c in (-1.65, 1.65):
                mall_scope.box((18.15 + su_c, 0.80 + sv_c, 0.68), (0.07, 0.07, 1.10), p["mullion_silver"])

    if include_vehicles and tm is not None:
        for pu_lot, pv_lot, pyaw, pcol, ptall in (
            (-29.35, -2.20, math.pi * 0.5, tm["pearl"], False),
            (-24.15, -2.20, math.pi * 0.5, tm["blue"], True),
            (-18.95, -2.20, -math.pi * 0.5, tm["silver_warm"], False),
            (3.05, 1.20, math.pi * 0.5, tm["bone"], True),
            (8.35, 1.20, -math.pi * 0.5, tm["red"], False),
            (13.65, 1.20, math.pi * 0.5, tm["slate"], True),
        ):
            if pu_lot >= u_west + 1.0:
                car(mall_scope.child((pu_lot, pv_lot, 0.14), pyaw), tm, pcol, tall=ptall)

        pedestrian(mall_scope.child((-14.45, -0.15, 0.16), 0.0), tm, tm["clay"], tm["denim"], index=0, winter=True)
        pedestrian(mall_scope.child((-8.05, -0.20, 0.16), math.pi), tm, tm["ink"], tm["cotton"], index=2, winter=True)
        pedestrian(mall_scope.child((-1.25, -1.40, 0.14), -math.pi * 0.5), tm, tm["sage"], tm["ink"], index=5, winter=True)


def build_ikea_mall(
    ir,
    root_scope,
    *,
    anchor_xy: tuple[float, float] = (9.65, 52.00),
    yaw_rad: float = 0.0,
    sw_width: float = 32.15,
    se_depth: float = 14.20,
    wall_height: float = 13.55,
    include_annex: bool = True,
    include_pavement: bool = False,
    include_facilities: bool = True,
    include_vehicles: bool = False,
    shop_index_base: int = 0,
    palette: dict | None = None,
) -> dict:
    """Build IKEA Beijing Siyuanqiao blue-yellow megabox, corner entrance hall & forecourt parking facilities.

    `anchor_xy` places the SE golden-yellow corner `(u=0, v=0)` inside `root_scope`.
    """
    rng = Random(40401)
    p = palette if palette is not None else ikea_palette(ir)
    mall = root_scope.child((float(anchor_xy[0]), float(anchor_xy[1]), 0.0), float(yaw_rad))

    z_ground = 4.20
    z_top = float(wall_height)
    u0, u1 = -float(sw_width), 0.0
    v0, v1 = 0.0, float(se_depth)
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)

    # 1. Entrance Hall, Golden-Yellow SE Corner Portal & 4 Deep Showroom Storefront Bays
    u_solid_right, u_yel_left = build_ikea_entrance_hall(
        mall,
        p,
        sw_width=sw_width,
        se_depth=se_depth,
        wall_height=z_top,
        z_ground=z_ground,
        shop_index_base=shop_index_base,
    )

    # Ground-floor solid blue service bays west of showroom & north of 5.20 m showroom depth
    if u_solid_right > u0 + 0.4:
        mall.box((0.5 * (u0 + u_solid_right), cv, 0.5 * z_ground), (u_solid_right - u0, se_depth, z_ground), p["ikea_blue_dk"])
    if se_depth > 5.30:
        rear_d = se_depth - 5.20
        mall.box((0.5 * (u_solid_right + u1), 5.20 + 0.5 * rear_d, 0.5 * z_ground), (u1 - u_solid_right, rear_d, z_ground), p["ikea_blue_dk"])

    # 2. Upper Cobalt-Blue Modular Cassette Megabox Volume (Z = z_ground .. z_top)
    mall.box((cu, cv, 0.5 * (z_ground + z_top)), (sw_width, se_depth, z_top - z_ground), p["ikea_blue"])

    panel_w = 1.78 if sw_width < 50.0 else 2.85
    n_pu = max(8, int(round(sw_width / panel_w)))
    actual_pw = sw_width / n_pu
    blue_tones = (p["ikea_blue"], p["ikea_blue_lt"], p["ikea_blue_dk"])
    n_rows = max(4, int(round((z_top - z_ground) / 2.30)))
    row_h = (z_top - z_ground - 0.16) / n_rows

    for i in range(n_pu + 1):
        pu = u0 + i * actual_pw
        z_rib_lo = 0.24 if pu < u_solid_right + 0.05 else z_ground
        if pu < u_yel_left - 0.02 or z_rib_lo >= z_ground:
            mall.box((pu, -0.025, 0.5 * (z_rib_lo + z_top)), (0.055, 0.06, z_top - z_rib_lo), p["ikea_blue_dk"])
        if i < n_pu:
            pcu = pu + 0.5 * actual_pw
            for hz_idx in range(n_rows):
                hz0 = z_ground + 0.10 + hz_idx * row_h
                if rng.random() < 0.38:
                    mall.box(
                        (pcu, -0.012, hz0 + 0.48 * row_h),
                        (actual_pw - 0.10, 0.022, row_h * 0.94),
                        blue_tones[(i + hz_idx) % 3],
                    )
    for hz_idx in range(1, n_rows):
        z_seam = z_ground + 0.08 + hz_idx * row_h
        mall.box((cu, -0.02, z_seam), (sw_width + 0.04, 0.045, 0.045), p["ikea_blue_dk"])
        mall.box((0.02, cv, z_seam), (0.045, se_depth + 0.04, 0.045), p["ikea_blue_dk"])

    n_pv = max(6, int(round(se_depth / panel_w)))
    for j in range(n_pv + 1):
        pv = v0 + se_depth * j / n_pv
        mall.box((0.025, pv, 0.5 * (z_ground + z_top)), (0.06, 0.055, z_top - z_ground), p["ikea_blue_dk"])

    gl_v0 = min(se_depth - 2.2, max(6.6, 0.45 * se_depth))
    gl_v1 = min(se_depth - 0.8, gl_v0 + 6.0)
    if gl_v1 > gl_v0 + 1.2:
        _quad_u(mall, -0.22, gl_v0, gl_v1, 0.26, 3.90, p["glass_showroom"], face_pos_u=True)
        for k_m in range(4):
            mv = gl_v0 + (gl_v1 - gl_v0) * k_m / 3.0
            mall.box((-0.16, mv, 2.08), (0.14, 0.09, 3.70), p["mullion_dark"])

    # 3. Multi-Step Silver-Anodized Aluminum Roof Parapet Coping & Shadow Reveal (屋面收边)
    mall.box((cu, cv, z_top - 0.08), (sw_width + 0.10, se_depth + 0.10, 0.08), p["coping_shadow"])
    mall.box((cu, cv, z_top + 0.14), (sw_width + 0.28, se_depth + 0.28, 0.26), p["alu_coping"])
    mall.box((cu, cv, z_top + 0.30), (sw_width + 0.36, se_depth + 0.36, 0.09), p["mullion_silver"])
    mall.box((cu, cv, z_top + 0.05), (sw_width - 0.45, se_depth - 0.45, 0.10), p["roof_dark"])
    for frac_u in (0.24, 0.55, 0.82):
        hu = u0 + sw_width * frac_u
        hv = min(se_depth - 3.5, 8.4)
        mall.box((hu, hv, z_top + 0.72), (3.6, 2.8, 1.15), p["mullion_silver"])
        mall.box((hu, hv - 1.45, z_top + 0.72), (3.4, 0.10, 0.95), p["coping_shadow"])

    # 4. Giant Golden-Yellow 3D 'IKEA' & '宜家家居' Channel Letters on Upper-Left SW Blue Facade
    logo_u = -0.62 * sw_width
    h_en = round(1.82 * (z_top / 13.55), 2)
    h_zh = round(1.52 * (z_top / 13.55), 2)
    w_en = round(8.25 * (z_top / 13.55), 2)
    w_zh = round(8.00 * (z_top / 13.55), 2)
    z_en = round(z_top * (11.26 / 13.55), 2)
    z_zh = round(z_top * (8.88 / 13.55), 2)
    mall.text_3d("IKEA", (logo_u + 0.03, -0.03, z_en - 0.02), h_en, p["ikea_yellow_dk"], local_yaw=0.0, max_width=w_en, bold=True, depth=0.08)
    mall.text_3d("IKEA", (logo_u, -0.10, z_en), h_en, p["ikea_yellow"], local_yaw=0.0, max_width=w_en, bold=True, depth=0.10)
    mall.text_3d("宜家家居", (logo_u + 0.03, -0.03, z_zh - 0.02), h_zh, p["ikea_yellow_dk"], local_yaw=0.0, max_width=w_zh, bold=True, depth=0.07)
    mall.text_3d("宜家家居", (logo_u, -0.09, z_zh), h_zh, p["ikea_yellow"], local_yaw=0.0, max_width=w_zh, bold=True, depth=0.09)

    if include_annex:
        # Secondary NW warehouse annex (matches C04 preview setback or OSM w996319871 NW L-step)
        mall.box((-sw_width - 19.25, se_depth + 6.80, 0.45 * z_top), (24.5, 13.0, 0.90 * z_top), p["ikea_blue_dk"])
        mall.box((-sw_width - 19.25, se_depth + 6.80, 0.90 * z_top + 0.12), (24.7, 13.2, 0.24), p["alu_coping"])

    if include_pavement or include_facilities or include_vehicles:
        tm = traffic_palette(ir, prefix="IKEA_T_") if include_vehicles else None
        build_ikea_parking_lot(
            mall,
            p,
            sw_width=sw_width,
            include_pavement=include_pavement,
            include_facilities=include_facilities,
            include_vehicles=include_vehicles,
            tm=tm,
        )

    return p


def build_ikea_complex_world(
    ir,
    world_root,
    *,
    world_anchor_xy: tuple[float, float] = (59.3015, 7219.1515),
    world_rotation_deg: float = -39.96,
    sw_width: float = 88.70,
    se_depth: float = 171.78,
    wall_height: float = 23.20,
    include_vehicles: bool = True,
    shop_index_base: int = 0,
) -> dict:
    """Single-load cross-tile city-merge entry point aligned to OSM `w996319871` (`source.sqlite`).

    Places the SE golden-yellow corner at ENU `(59.3015, 7219.1515, 0.0)` with `rotation_deg = -39.96`,
    matching `w996319871` (`SW: (-8.68, 7276.12) -> (59.30, 7219.15)`, `SE: -> (171.61, 7349.13)`).
    Invoke ONCE at city-merge assembly across cells `[0, 7]` and `[-1, 7]`.
    """
    return build_ikea_mall(
        ir,
        world_root,
        anchor_xy=world_anchor_xy,
        yaw_rad=math.radians(world_rotation_deg),
        sw_width=sw_width,
        se_depth=se_depth,
        wall_height=wall_height,
        include_annex=False,
        include_pavement=True,
        include_facilities=True,
        include_vehicles=include_vehicles,
        shop_index_base=shop_index_base,
    )
