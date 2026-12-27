"""Siyuanqiao Multi-Level Interchange, Folded Pedestrian Stair-Ramps & North 4th Ring Rd East (IKEA Frontage).

Local coordinate frame (`origin = (-135.0, 7191.0, 0.0)`, `rotation_deg = -42.0`):
  +X = SE (132 deg) along North 4th Ring Rd East toward Siyuan West Bridge & Siyuanqiao main interchange
  +Y = NE (42 deg) across the 4-carriageway ring road toward IKEA Siyuanqiao megastore.

Shared C03/C04 Elevation Consistency Contract:
  - Ground roadway datum (North 4th Ring main & auxiliary lanes, matching C03 Jingmi Rd G101): Z = 0.00 m
  - Sidewalks & curbs: Z = +0.15 m; IKEA forecourt parking apron: Z = +0.14 m; separator islands: Z = +0.18..0.22 m
  - Intermediate curved vehicular interchange ramp: Z_soffit = +3.95 -> +6.35 m (Z_deck = +4.97 -> +7.37 m)
  - Siyuan West Bridge main overpass box girder: Z_soffit = +7.45 m, Z_deck = +8.85 m, parapet Z = +9.62 m
    (consistent with adjacent C03 Capital Airport Express rail viaduct Z_soffit = +7.72 m, Z_deck = +9.40 m)
  - Independent folded-beam pedestrian stair-ramps (人行梯道折梁): Z = +0.20 -> +3.10 -> +6.00 -> +8.85 m
    on independent circular-plinth cylindrical piers & rectangular corbel caps (矩形牛腿), distinct from vehicular ramps.

All core geometry stays strictly inside world tile bounds [-1000, 7000, 0, 8000].
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as sbox

from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from ikea_mall import build_ikea_parking_lot, ikea_palette

IKEA_PREVIEW_ANCHOR_XY = (9.65, 52.00)

ORIGIN_XY = (-135.0, 7191.0)
ROT_RAD = math.radians(-42.0)
_COS_R = math.cos(ROT_RAD)
_SIN_R = math.sin(ROT_RAD)


def world_to_local(wx: float, wy: float) -> tuple[float, float]:
    dx = wx - ORIGIN_XY[0]
    dy = wy - ORIGIN_XY[1]
    return (_COS_R * dx + _SIN_R * dy, -_SIN_R * dx + _COS_R * dy)


def local_to_world(lx: float, ly: float) -> tuple[float, float]:
    return (
        ORIGIN_XY[0] + _COS_R * lx - _SIN_R * ly,
        ORIGIN_XY[1] + _SIN_R * lx + _COS_R * ly,
    )


def world_rect_poly(wx0: float, wy0: float, wx1: float, wy1: float) -> Polygon:
    return Polygon(
        [
            world_to_local(wx0, wy0),
            world_to_local(wx1, wy0),
            world_to_local(wx1, wy1),
            world_to_local(wx0, wy1),
        ]
    )


CORE_SAFE_POLY = world_rect_poly(-999.60, 7000.40, -0.35, 7999.60)


def in_core(lx: float, ly: float, margin: float = 0.6) -> bool:
    wx, wy = local_to_world(lx, ly)
    return (-1000.0 + margin) <= wx <= (0.0 - margin) and (7000.0 + margin) <= wy <= (8000.0 - margin)


def bridge_palette(ir, prefix: str = "SYQ_B_") -> dict[str, int]:
    """Daylight physically-calibrated concrete overpass, folded stair-beam, PVC drain & railing materials."""

    def mat(name: str, color: str, rough: float = 0.78, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"{prefix}{name}", color, kind=kind, rough=rough, metal=metal)

    return {
        "asphalt": mat("DeckAsphalt", "#545658", rough=0.83, kind="asphalt"),
        "soffit": mat("BridgeSoffit", "#6c7075", rough=0.83),
        "web": mat("BridgeWeb", "#8d9196", rough=0.77),
        "fascia": mat("BridgeFascia", "#a4a9ae", rough=0.73),
        "groove": mat("BridgeGroove", "#4a4e53", rough=0.85),
        "pier": mat("BridgePier", "#93979c", rough=0.78),
        "plinth": mat("PierPlinth", "#9fa2a6", rough=0.76),
        "cap": mat("BridgePierCap", "#84888d", rough=0.79),
        "pedestal": mat("BearingPedestal", "#b2b6ba", rough=0.74),
        "bearing": mat("ElastomericBearing", "#303338", rough=0.74, metal=0.12),
        "rain": mat("BridgeRainWeather", "#5b5f65", rough=0.85),
        "pvc_white": mat("DrainPVCWhite", "#dcdfe2", rough=0.36, metal=0.06),
        "clamp": mat("PipeClampSteel", "#50565c", rough=0.44, metal=0.62, kind="metal"),
        "top_rail": mat("BridgeTopRail", "#555b61", rough=0.42, metal=0.60, kind="metal"),
        "stair_beam": mat("StairFoldedBeam", "#cfd3d7", rough=0.68),
        "stair_soffit": mat("StairSoffit", "#878c92", rough=0.78),
        "stair_tread": mat("StairTread", "#999790", rough=0.80),
        "ped_rail": mat("PedBalustrade", "#c8cfd5", rough=0.32, metal=0.70, kind="metal"),
        "mesh_fence": mat("IslandWireFence", "#2e4b3b", rough=0.52, metal=0.38, kind="metal"),
    }


def build_overpass_span(
    root,
    bm: dict[str, int],
    x_center: float,
    half_w: float,
    y_min: float,
    y_max: float,
    pier_ys: tuple[float, ...],
) -> None:
    """Build multi-cell concrete box-girder overpass span (Z_soffit=7.45, Z_deck=8.85, parapet Z=9.62)
    with island-landed cylindrical piers, bearing pedestals & bent white PVC drainage downspouts (C04-D!).
    """
    sw = half_w - 1.70  # soffit half-width
    ww = half_w - 0.50  # web top half-width
    prof = (
        (x_center - sw, 7.45),      # 0: NW soffit
        (x_center + sw, 7.45),      # 1: SE soffit
        (x_center + ww, 8.56),      # 2: SE web top
        (x_center + half_w, 8.65),  # 3: SE wing drip
        (x_center + half_w, 8.86),  # 4: SE slab fascia
        (x_center + half_w - 0.08, 8.93),  # 5: SE dark reveal
        (x_center + half_w - 0.02, 9.02),  # 6: SE parapet base
        (x_center + half_w - 0.02, 9.62),  # 7: SE parapet outer top
        (x_center + half_w - 0.34, 9.62),  # 8: SE parapet inner top
        (x_center + half_w - 0.34, 8.85),  # 9: SE roadway deck edge
        (x_center - half_w + 0.34, 8.85),  # 10: NW roadway deck edge
        (x_center - half_w + 0.34, 9.62),  # 11: NW parapet inner top
        (x_center - half_w + 0.02, 9.62),  # 12: NW parapet outer top
        (x_center - half_w + 0.02, 9.02),  # 13: NW parapet base
        (x_center - half_w + 0.08, 8.93),  # 14: NW dark reveal
        (x_center - half_w, 8.86),  # 15: NW slab fascia
        (x_center - half_w, 8.65),  # 16: NW wing drip
        (x_center - ww, 8.56),      # 17: NW web top
    )
    pmats = (
        bm["soffit"], bm["web"], bm["soffit"], bm["fascia"], bm["groove"], bm["groove"],
        bm["fascia"], bm["fascia"], bm["web"], bm["asphalt"], bm["web"], bm["fascia"],
        bm["fascia"], bm["groove"], bm["groove"], bm["fascia"], bm["soffit"], bm["web"],
    )
    nu = len(prof)
    n_steps = max(2, int(round((y_max - y_min) / 4.0)))
    u_ys = [y_min + (y_max - y_min) * k / n_steps for k in range(n_steps + 1)]
    u_verts = [(px, yv, pz) for yv in u_ys for px, pz in prof]
    u_faces, u_fmats = [], []
    for k in range(len(u_ys) - 1):
        ba, bb = k * nu, (k + 1) * nu
        for i in range(nu):
            j = (i + 1) % nu
            u_faces.append((ba + i, ba + j, bb + j, bb + i))
            u_fmats.append(pmats[i])
    root.mesh(u_verts, u_faces, u_fmats)

    # Precast concrete parapet panel joints & top safety railing
    yp_r = y_min + 1.2
    while yp_r <= y_max - 1.0:
        for s_side in (-1.0, 1.0):
            xf = x_center + s_side * half_w
            root.box((xf, yp_r, 9.24), (0.05, 0.05, 0.72), bm["groove"])
            root.box((xf - s_side * 0.16, yp_r, 9.74), (0.05, 0.05, 0.24), bm["top_rail"])
        yp_r += 2.65
    for s_side in (-1.0, 1.0):
        xr = x_center + s_side * (half_w - 0.16)
        root.cylinder((xr, y_min + 0.3, 9.85), (xr, y_max - 0.3, 9.85), 0.032, bm["top_rail"], segments=8)

    # Longitudinal soffit stiffening ribs
    for rx_rib in (x_center - sw * 0.62, x_center, x_center + sw * 0.62):
        root.box((rx_rib, 0.5 * (y_min + y_max), 7.36), (0.44, y_max - y_min - 0.6, 0.18), bm["soffit"])

    # Multi-column pier bents strictly on islands/verges + bearing pedestals + bent white PVC drainage pipe (C04-D!)
    for py_b in pier_ys:
        cap_w = 2.0 * sw + 0.40
        root.box((x_center, py_b, 6.88), (cap_w, 1.26, 0.84), bm["cap"])
        for bx_off in (-sw * 0.80, -sw * 0.27, sw * 0.27, sw * 0.80):
            root.box((x_center + bx_off, py_b, 7.345), (0.68, 0.66, 0.09), bm["pedestal"])
            root.box((x_center + bx_off, py_b, 7.420), (0.52, 0.50, 0.06), bm["bearing"])
        col_xs = (x_center - sw * 0.72, x_center, x_center + sw * 0.72)
        for ci, cx_p in enumerate(col_xs):
            root.cylinder((cx_p, py_b, 0.15), (cx_p, py_b, 6.48), 0.53, bm["pier"], segments=16)
            root.cylinder((cx_p, py_b, 0.15), (cx_p, py_b, 0.40), 0.64, bm["plinth"], segments=16)
            root.cylinder((cx_p, py_b, 5.90), (cx_p, py_b, 6.46), 0.536, bm["rain"], segments=16)
            # Bent white PVC drainage pipe hugging outer NW pier cap & column (C04-D signature detail!)
            if ci == 0:
                pvc_pts = (
                    (cx_p - 1.15, py_b - 0.34, 7.46),
                    (cx_p - 1.15, py_b - 0.34, 6.36),
                    (cx_p - 0.61, py_b - 0.34, 6.24),
                    (cx_p - 0.61, py_b - 0.34, 0.22),
                )
                for pa, pb in zip(pvc_pts, pvc_pts[1:]):
                    root.cylinder(pa, pb, 0.072, bm["pvc_white"], segments=10)
                for z_cl in (5.60, 4.35, 3.10, 1.85):
                    root.box((cx_p - 0.55, py_b - 0.34, z_cl), (0.14, 0.20, 0.045), bm["clamp"])


def build_pedestrian_folded_stairway(
    root,
    bm: dict[str, int],
    y_center: float,
    x_foot: float,
    x_bridge: float,
    corbel_dir_y: float,
) -> None:
    """Folded-beam pedestrian stair-ramp (斜向人行梯道折梁) supported on 3 independent circular-plinth
    cylindrical piers & eccentric rectangular corbel caps (带圆形柱础圆柱墩与矩形牛腿, C04-F / C04-D!).

    `x_foot` -> `x_bridge` climbs from Z = 0.20 m to Z = 8.85 m outside the main overpass box girder.
    """
    sgn = 1.0 if x_bridge >= x_foot else -1.0
    span = abs(x_bridge - x_foot)
    # 3 flights + 2 intermediate horizontal landings + upper bridge-side landing
    knots_xz = [
        (x_foot, 0.20),
        (x_foot + sgn * 0.65, 0.20),
        (x_foot + sgn * (0.29 * span), 3.10),
        (x_foot + sgn * (0.39 * span), 3.10),
        (x_foot + sgn * (0.65 * span), 6.00),
        (x_foot + sgn * (0.75 * span), 6.00),
        (x_foot + sgn * (0.95 * span), 8.85),
        (x_bridge, 8.85),
    ]
    hw = 0.88  # 1.76 m pedestrian stair width (distinctly slimmer than any motor ramp!)
    beam_d = 0.48
    ya, yb = y_center - hw, y_center + hw

    for (x0, z0), (x1, z1) in zip(knots_xz, knots_xz[1:]):
        zb0 = max(0.15, z0 - beam_d)
        zb1 = max(0.15, z1 - beam_d)
        xa, xb = (x0, x1) if x1 >= x0 else (x1, x0)
        za_t, zb_t = (z0, z1) if x1 >= x0 else (z1, z0)
        za_b, zb_b = (zb0, zb1) if x1 >= x0 else (zb1, zb0)

        f_verts = [
            (xa, ya, za_t), (xb, ya, zb_t), (xb, ya, zb_b), (xa, ya, za_b),
            (xa, yb, za_t), (xb, yb, zb_t), (xb, yb, zb_b), (xa, yb, za_b),
        ]
        f_faces = [
            (0, 1, 5, 4),  # top deck
            (3, 7, 6, 2),  # soffit
            (0, 3, 2, 1),  # SW fascia (-Y, camera-facing!)
            (4, 5, 6, 7),  # NE fascia (+Y)
            (0, 4, 7, 3),  # end cap A
            (1, 2, 6, 5),  # end cap B
        ]
        root.mesh(
            f_verts,
            f_faces,
            [bm["stair_tread"], bm["stair_soffit"], bm["stair_beam"], bm["stair_beam"], bm["stair_beam"], bm["stair_beam"]],
        )

        # Stepped pedestrian stair treads along inclined flights
        seg_dx = abs(x1 - x0)
        seg_dz = z1 - z0
        if seg_dz > 0.35 and seg_dx > 0.8:
            n_steps = max(4, int(round(seg_dz / 0.165)))
            step_l = seg_dx / n_steps
            step_h = seg_dz / n_steps
            for si in range(n_steps):
                sx_c = x0 + sgn * (si + 0.5) * step_l
                sz_top = z0 + (si + 1) * step_h
                root.box((sx_c, y_center, sz_top - 0.04), (step_l * 0.96, 2.0 * hw - 0.24, 0.09), bm["stair_tread"])

        # Dense vertical-picket metal pedestrian balustrades on both edges (C04-F & C04-D!)
        seg_len = math.hypot(x1 - x0, z1 - z0)
        n_pickets = max(2, int(round(seg_len / 0.24)))
        for ry_r in (ya + 0.06, yb - 0.06):
            for h_rail, r_rad in ((0.14, 0.015), (1.08, 0.026)):
                root.cylinder((x0, ry_r, z0 + h_rail), (x1, ry_r, z1 + h_rail), r_rad, bm["ped_rail"], segments=8)
            for pk in range(n_pickets + 1):
                f = pk / n_pickets
                px = x0 + (x1 - x0) * f
                pz = z0 + (z1 - z0) * f
                is_post = (pk == 0) or (pk == n_pickets) or (pk % 6 == 0)
                root.box(
                    (px, ry_r, pz + 0.56),
                    (0.042 if is_post else 0.018, 0.042 if is_post else 0.018, 1.06 if is_post else 0.92),
                    bm["ped_rail"],
                )

    # 3 Independent cylindrical concrete piers with circular base plinths & eccentric rectangular corbels (C04-D!)
    for frac_x, z_land in ((0.34, 3.10), (0.70, 6.00), (0.94, 8.85)):
        px_col = x_foot + sgn * (frac_x * span)
        py_col = y_center + corbel_dir_y * 0.34
        z_cap_top = z_land - beam_d + 0.02
        # Circular base plinth (圆形柱础)
        root.cylinder((px_col, py_col, 0.16), (px_col, py_col, 0.42), 0.50, bm["plinth"], segments=18)
        # Cylindrical concrete pier column (圆柱墩)
        root.cylinder((px_col, py_col, 0.40), (px_col, py_col, z_cap_top - 0.48), 0.35, bm["pier"], segments=16)
        # Rectangular corbel / hammerhead cap block (矩形牛腿盖梁)
        root.box((px_col, y_center + corbel_dir_y * 0.10, z_cap_top - 0.24), (0.78, 2.05, 0.48), bm["stair_beam"])
        root.box((px_col, y_center, z_cap_top + 0.01), (0.52, 1.36, 0.05), bm["bearing"])


def build_street(ir, root) -> None:
    rng = Random(20401)
    bm = bridge_palette(ir)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SYQ_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#555759", rough=0.83, kind="asphalt")
    asphalt_parking = mat("AsphaltParking", "#4f5154", rough=0.85, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#494b4d", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#64625e", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#434446", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#2c2c2b", rough=0.55)
    gutter_conc = mat("GutterConc", "#7f7c76", rough=0.82)
    subgrade = mat("Subgrade", "#45423d", rough=0.92)
    lot_apron = mat("LotApron", "#78756f", rough=0.86)
    tree_earth = mat("TreeBeltEarth", "#595246", rough=0.90)
    winter_turf = mat("WinterTurf", "#605c48", rough=0.89)

    island_top = mat("IslandConcTop", "#a5a198", rough=0.76)
    island_alt = mat("IslandConcAlt", "#9a968d", rough=0.78)
    curb_conc = mat("CurbConc", "#959189", rough=0.77)
    curb_conc_alt = mat("CurbConcAlt", "#88847c", rough=0.80)
    sw_pavers = [
        mat("Sidewalk0", "#97938c", rough=0.80),
        mat("Sidewalk1", "#8d8982", rough=0.82),
        mat("Sidewalk2", "#a09c95", rough=0.79),
    ]
    paint_white = mat("PaintWhiteLine", "#e2dfd4", rough=0.62, kind="paint")
    paint_faded = mat("PaintFaded", "#bfbcb2", rough=0.70, kind="paint")
    paint_yellow_stop = mat("WheelStopYellow", "#dfb028", rough=0.56, kind="paint")
    tactile_yellow = mat("TactilePaving", "#d6a435", rough=0.64, kind="paint")

    galv_wbeam = mat("GalvWBeam", "#999ea3", rough=0.40, metal=0.65, kind="metal")
    galv_post = mat("GalvPost", "#7a7f84", rough=0.46, metal=0.60, kind="metal")
    white_rail = mat("WhiteGuardrail", "#e7eaec", rough=0.35, metal=0.16, kind="paint")
    barrel_yellow = mat("CrashBarrelYellow", "#e5b524", rough=0.42, kind="paint")
    barrel_red = mat("CrashBarrelRed", "#c9352c", rough=0.42, kind="paint")
    cast_iron = mat("CastIron", "#484441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#202123", rough=0.90)

    def clip_extrude(poly: Polygon, z0: float, z1: float, m: int) -> None:
        clipped = CORE_SAFE_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.02:
            root.extrude_shapely(clipped, z0, z1, wall_mat=m, top_mat=m)

    def clip_paint(poly: Polygon, z: float, m: int) -> None:
        clipped = CORE_SAFE_POLY.intersection(poly)
        if not clipped.is_empty and clipped.area > 0.005:
            root.paint_shapely(clipped, z, m)

    # -------------------------------------------------------------------------
    # 1. FULL CORE GROUND SEAL, URBAN FLANK APRONS & IKEA FORECOURT PARKING LOT
    # -------------------------------------------------------------------------
    clip_extrude(sbox(-165.0, -45.0, 190.0, 125.0), -0.36, -0.045, subgrade)
    clip_extrude(sbox(-160.0, 50.5, 165.0, 120.0), -0.04, 0.135, lot_apron)
    clip_extrude(sbox(-160.0, -42.0, 185.0, -11.5), -0.04, 0.140, lot_apron)

    # NE landscaped winter tree-belt ground bed (ly in [44.2, 48.2], broken at lx in [14.5, 20.8] for IKEA parking driveway!)
    clip_extrude(sbox(-160.0, 44.2, 14.5, 48.2), -0.04, 0.150, tree_earth)
    clip_extrude(sbox(20.8, 44.2, 165.0, 48.2), -0.04, 0.150, tree_earth)
    for kt in range(22):
        tx0 = -140.0 + kt * 13.0
        if not (11.0 <= tx0 <= 21.0):
            clip_paint(sbox(tx0, 44.5, tx0 + 9.2, 47.9), 0.153, winter_turf)

    # IKEA Forecourt Surface Parking Lot & Entrance Driveway Organization (delegated to standalone `ikea_mall.py`)
    ip = ikea_palette(ir)
    build_ikea_parking_lot(
        root.child((IKEA_PREVIEW_ANCHOR_XY[0], IKEA_PREVIEW_ANCHOR_XY[1], 0.0), 0.0),
        ip,
        sw_width=32.15,
        include_pavement=True,
        include_facilities=False,
        include_vehicles=False,
    )

    # -------------------------------------------------------------------------
    # 2. NORTH 4TH RING RD EAST 4-CARRIAGEWAY ASPHALT CROSS-SECTION (Z = 0.00 m)
    #    Unbroken all the way to the exact X = 0 m tile boundary (covering Ref_SYQ_01_facade at lx=+105.5!)
    # -------------------------------------------------------------------------
    for cy0, cy1 in ((-5.50, 4.20), (6.60, 18.20), (20.40, 31.80), (33.60, 41.50)):
        clip_extrude(sbox(-162.0, cy0, 185.0, cy1), -0.045, 0.0, asphalt)

    # Under-bridge cross-road apron beneath Siyuan West Bridge (lx in [55.0, 73.0], Z = -0.002 m)
    clip_extrude(sbox(55.0, -32.0, 73.0, 82.0), -0.044, -0.002, asphalt_patch)

    for gy in (-5.36, 4.06, 6.74, 18.06, 20.54, 31.66, 33.74, 41.36):
        clip_paint(sbox(-158.0, gy - 0.13, 182.0, gy + 0.13), 0.0012, gutter_conc)

    for dy0, dy1 in ((-5.25, -4.40), (3.35, 4.05), (6.75, 7.45), (40.50, 41.35)):
        clip_paint(sbox(-155.0, dy0, 180.0, dy1), 0.0008, asphalt_dust)
    for _ in range(42):
        px = rng.uniform(-132.0, 148.0)
        py = rng.choice((rng.uniform(-4.8, 3.6), rng.uniform(7.2, 17.6), rng.uniform(21.0, 31.2), rng.uniform(34.2, 40.8)))
        pw = rng.uniform(2.6, 9.0)
        pl = rng.uniform(0.65, 2.2)
        clip_paint(sbox(px - pw * 0.5, py - pl * 0.5, px + pw * 0.5, py + pl * 0.5), 0.0013, asphalt_patch)

    # Shared `beijing_assets.road.worn_tracks`, `crack_seals`, and `iron_cover`
    worn_tracks(
        root,
        -136.0,
        138.0,
        (-3.1, 1.6, 8.6, 12.3, 16.0, 22.5, 26.1, 29.7, 35.6, 39.4),
        asphalt_wear,
        seed=20402,
    )
    crack_seals(
        root,
        [
            (-6.5, 0.8, 9.5, 1.3),
            (1.2, -1.6, 14.8, -2.0),
            (4.5, 2.4, 5.1, -1.8),
            (10.0, 9.4, 28.0, 9.9),
            (98.0, 0.9, 118.0, 1.4),
            (102.0, -1.8, 121.0, -2.2),
        ],
        tar_seam,
        seed=20403,
    )
    for mx, my in ((3.65, 1.95), (19.5, -1.8), (-16.0, 1.4), (14.2, 11.8), (38.0, 36.2), (109.2, 1.90), (122.0, -1.75)):
        if in_core(mx, my, 1.0):
            iron_cover(root, mx, my, cast_iron, drain_pit)

    # Layered roadway paint markings (Z = 0.0032 m) + SW separator gore chevron stripes (C04-R foreground!)
    for sy_line in (-5.20, 3.88, 6.90, 17.90, 20.70, 31.50, 33.90, 41.20):
        clip_paint(sbox(-158.0, sy_line - 0.075, 182.0, sy_line + 0.075), 0.0032, paint_white)
    xd = -150.0
    while xd + 3.8 <= 178.0:
        clip_paint(sbox(xd, -0.73, xd + 3.8, -0.57), 0.0032, paint_faded)
        xd += 9.4
    for dy_dash in (10.45, 14.15, 24.30, 27.95, 37.55):
        xd = -150.0 + (2.5 if dy_dash > 20.0 else 0.0)
        while xd + 4.0 <= 176.0:
            clip_paint(sbox(xd, dy_dash - 0.075, xd + 4.0, dy_dash + 0.075), 0.0032, paint_white)
            xd += 10.0

    # Gore chevron markings & yellow-red crash cushion barrel on SW separator island merge nose (C04-R!)
    for gx_b in (13.0, 118.0):
        if in_core(gx_b + 3.0, 5.4, 2.0):
            for ci in range(4):
                cx_g = gx_b - 5.2 + ci * 1.35
                root.poly3d(
                    [
                        (cx_g, 4.10, 0.0035),
                        (cx_g + 0.45, 4.10, 0.0035),
                        (cx_g + 1.15, 3.35, 0.0035),
                        (cx_g + 0.70, 3.35, 0.0035),
                    ],
                    paint_white,
                )
            # Yellow-and-red checkered crash cushion barrel (主辅路导流防撞桶)
            for ring_i in range(5):
                zb0 = 0.22 + ring_i * 0.17
                b_mat = barrel_red if ring_i % 2 == 1 else barrel_yellow
                root.cylinder((gx_b, 4.90, zb0), (gx_b, 4.90, zb0 + 0.17), 0.42, b_mat, segments=16)

    # Storm drain grates along island curbs
    for sx, sy in ((-2.85, 4.02), (16.5, 4.02), (35.0, 4.02), (102.5, 4.02), (8.0, -5.32), (114.0, -5.32), (12.0, 41.32)):
        if in_core(sx, sy, 1.0):
            root.box((sx, sy, -0.01), (0.70, 0.30, 0.026), drain_pit)
            for k in range(8):
                root.box((sx - 0.245 + k * 0.07, sy, 0.006), (0.024, 0.26, 0.008), cast_iron)

    # -------------------------------------------------------------------------
    # 3. SEPARATOR ISLANDS, SIDEWALKS, W-BEAM BARRIER & WHITE BEIJING GUARDRAIL
    # -------------------------------------------------------------------------
    # SW concrete main-auxiliary separator island: ly in [+4.20, +6.60], Z = 0.0 .. 0.22 m
    xc = -156.0
    idx = 0
    while xc < 178.0:
        xn = xc + 1.20
        cm = curb_conc if idx % 2 == 0 else curb_conc_alt
        im = island_top if (idx // 2) % 2 == 0 else island_alt
        clip_extrude(sbox(xc + 0.005, 4.20, xn - 0.005, 4.46), -0.01, 0.222, cm)
        clip_extrude(sbox(xc + 0.005, 6.34, xn - 0.005, 6.60), -0.01, 0.222, cm)
        clip_extrude(sbox(xc + 0.005, 4.465, xn - 0.005, 6.335), -0.01, 0.220, im)
        xc = xn
        idx += 1

    # Green wire-mesh fence along SW separator island under the pedestrian stairway (C04-F & C04-D!)
    fx = 31.0
    while fx + 2.5 <= 73.0:
        root.box((fx, 4.42, 0.76), (0.04, 0.04, 1.08), bm["mesh_fence"])
        root.cylinder((fx, 4.42, 1.28), (fx + 2.5, 4.42, 1.28), 0.018, bm["mesh_fence"], segments=6)
        root.cylinder((fx, 4.42, 0.36), (fx + 2.5, 4.42, 0.36), 0.015, bm["mesh_fence"], segments=6)
        fx += 2.5

    # Central expressway median (ly in [+18.20, +20.40], Z = 0.18 m) + Double-sided Galvanized W-Beam Barrier
    clip_extrude(sbox(-156.0, 18.20, 168.0, 20.40), -0.01, 0.180, curb_conc_alt)
    clip_extrude(sbox(-156.0, 18.46, 168.0, 20.14), 0.180, 0.186, island_alt)
    xp = -152.0
    while xp <= 162.0:
        if in_core(xp, 19.30, 1.2):
            root.box((xp, 19.30, 0.49), (0.09, 0.14, 0.62), galv_post)
            root.box((xp, 19.30, 0.63), (0.11, 0.42, 0.12), galv_post)
        xp += 2.50
    for side_s in (-1.0, 1.0):
        wy = 19.30 + side_s * 0.23
        clip_extrude(sbox(-154.0, wy - 0.022, 164.0, wy + 0.022), 0.69, 0.77, galv_wbeam)
        clip_extrude(sbox(-154.0, wy - 0.014 * side_s - 0.018, 164.0, wy - 0.014 * side_s + 0.018), 0.60, 0.69, galv_post)
        clip_extrude(sbox(-154.0, wy - 0.022, 164.0, wy + 0.022), 0.51, 0.60, galv_wbeam)

    # NE main-auxiliary separator island (ly in [+31.80, +33.60], Z = 0.18 m) + Low White Modular Guardrail
    clip_extrude(sbox(-156.0, 31.80, 152.0, 33.60), -0.01, 0.180, island_top)
    for gx_range in ((-8.0, 54.0), (74.0, 146.0)):
        gx = gx_range[0]
        while gx + 2.40 <= gx_range[1]:
            if in_core(gx + 2.40, 32.70, 1.2):
                root.box((gx, 32.70, 0.21), (0.14, 0.22, 0.06), cast_iron)
                root.box((gx, 32.70, 0.49), (0.06, 0.06, 0.58), white_rail)
                root.cylinder((gx + 0.04, 32.70, 0.28), (gx + 2.36, 32.70, 0.28), 0.018, white_rail, segments=8)
                root.cylinder((gx + 0.04, 32.70, 0.74), (gx + 2.36, 32.70, 0.74), 0.022, white_rail, segments=8)
                for pk in range(5):
                    px_k = gx + 0.26 + pk * 0.47
                    root.cylinder((px_k, 32.70, 0.28), (px_k, 32.70, 0.73), 0.013, white_rail, segments=6)
            gx += 2.40

    # SW outer sidewalk (ly in [-11.5, -5.5], Z = 0.15 m) & NE IKEA-side sidewalk (broken at parking entrance [14.5, 20.8])
    clip_extrude(sbox(-156.0, -5.76, 182.0, -5.50), -0.01, 0.154, curb_conc)
    clip_extrude(sbox(-156.0, -11.50, 182.0, -5.765), -0.01, 0.150, sw_pavers[0])
    clip_extrude(sbox(-155.0, -7.38, 180.0, -7.02), 0.148, 0.155, tactile_yellow)

    for ya_x, yb_x in ((-156.0, 14.5), (20.8, 146.0)):
        clip_extrude(sbox(ya_x, 41.50, yb_x, 41.76), -0.01, 0.154, curb_conc)
        clip_extrude(sbox(ya_x, 41.765, yb_x, 44.20), -0.01, 0.150, sw_pavers[1])
        clip_extrude(sbox(ya_x + 0.4, 42.68, yb_x - 0.4, 43.02), 0.148, 0.155, tactile_yellow)

    # -------------------------------------------------------------------------
    # 4. SIYUAN WEST BRIDGE MAIN OVERPASS BOX GIRDER (lx in [+55.5, +72.5])
    #    & INDEPENDENT FOLDED-BEAM PEDESTRIAN STAIR-RAMPS (梯道折梁 + 独立圆墩 + 矩形牛腿)
    # -------------------------------------------------------------------------
    island_pier_ys = (-8.20, 5.40, 19.30, 32.70, 45.20, 60.50, 75.20)
    build_overpass_span(root, bm, x_center=64.0, half_w=8.50, y_min=-26.5, y_max=78.8, pier_ys=island_pier_ys)

    # 1) NE-side folded-beam pedestrian stair-ramp (ly = 42.95, lx = 24.5 -> 55.5, separated from IKEA corner lx=9.7!)
    build_pedestrian_folded_stairway(root, bm, y_center=42.95, x_foot=24.50, x_bridge=55.50, corbel_dir_y=1.0)
    # 2) SW-island near-side folded-beam pedestrian stair-ramp (ly = 5.40, lx = 33.5 -> 55.5, C04-F / C04-R / C04-D!)
    build_pedestrian_folded_stairway(root, bm, y_center=5.40, x_foot=33.50, x_bridge=55.50, corbel_dir_y=1.0)
    # 3) Matching SE-side descending pedestrian stair-ramp visible through the dark underpass (C04-D background!)
    build_pedestrian_folded_stairway(root, bm, y_center=42.95, x_foot=96.00, x_bridge=72.50, corbel_dir_y=1.0)

    # -------------------------------------------------------------------------
    # 5. INTERMEDIATE SWEEPING CURVED VEHICULAR INTERCHANGE RAMP (Z_soffit = 3.95 -> 6.35 m)
    #    Distinct concrete box-girder vehicular ramp passing smoothly underneath upper overpass
    # -------------------------------------------------------------------------
    p0 = (28.5, 75.5, 3.95)
    p1 = (60.0, 55.2, 5.15)
    p2 = (94.0, 44.5, 6.35)

    def bezier_ramp(t: float) -> tuple[float, float, float, float, float]:
        u = 1.0 - t
        bx = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        by = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        bz = u * u * p0[2] + 2.0 * u * t * p1[2] + t * t * p2[2]
        tx = 2.0 * u * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * u * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tl = max(1e-6, math.hypot(tx, ty))
        return bx, by, bz, -ty / tl, tx / tl

    ramp_ring = (
        (-2.10, 0.00), (2.10, 0.00), (3.15, 0.92), (3.55, 0.98),
        (3.55, 1.56), (3.26, 1.56), (3.26, 1.02), (-3.26, 1.02),
        (-3.26, 1.56), (-3.55, 1.56), (-3.55, 0.98), (-3.15, 0.92),
    )
    ramp_rmats = (
        bm["soffit"], bm["web"], bm["soffit"], bm["fascia"], bm["fascia"], bm["web"],
        bm["asphalt"], bm["web"], bm["fascia"], bm["fascia"], bm["soffit"], bm["web"],
    )
    nr = len(ramp_ring)
    n_rt = 24
    r_verts = []
    for k in range(n_rt + 1):
        bx, by, bz, nx, ny = bezier_ramp(k / n_rt)
        for u_off, dz_off in ramp_ring:
            r_verts.append((bx + nx * u_off, by + ny * u_off, bz + dz_off))
    r_faces, r_fmats = [], []
    for k in range(n_rt):
        ba, bb = k * nr, (k + 1) * nr
        for i in range(nr):
            j = (i + 1) % nr
            r_faces.append((ba + i, ba + j, bb + j, bb + i))
            r_fmats.append(ramp_rmats[i])
    root.mesh(r_verts, r_faces, r_fmats)

    for t_pier in (0.10, 0.28, 0.48, 0.74, 0.94):
        bx, by, bz, nx, ny = bezier_ramp(t_pier)
        if 54.8 <= bx <= 73.2 and any(abs(by - py_u) < 3.4 for py_u in island_pier_ys):
            continue
        yaw_p = math.atan2(ny, nx)
        root.cylinder((bx, by, 0.14), (bx, by, bz - 0.68), 0.56, bm["pier"], segments=16)
        root.box((bx, by, bz - 0.36), (4.30, 1.30, 0.66), bm["cap"], local_yaw=yaw_p)
        root.box((bx, by, bz - 0.03), (3.40, 0.92, 0.06), bm["bearing"], local_yaw=yaw_p)
