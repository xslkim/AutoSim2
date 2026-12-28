"""Information Rd (信息路) Dual Carriageway, Y=14000 Seam & Median Guardrail/Green Island (`shangdi-info`).

World-aligned metric frame (`ORIGIN = (-13050.0, 13950.0, 0.0)`, `rotation_deg = 0.0`):
  wx = -13050.0 + lx, wy = 13950.0 + ly
  Tile bounds `[-14000, 13000, -13000, 14000]` -> `lx in [-950.0, +50.0]`, `ly in [-950.0, +50.0]`.

Exact Y = 14000.0 North Seam (`BJ06-ports.md`, shared 1-to-1 with H02 `shangdi-five`):
  1. West Carriageway (`信息路西幅南行`, OSM `w22800022`, bearing `155.75 deg`):
     - OSM reference point at `Y = 14000`: `(-13055.055, 14000.0)`
     - Outer west curb (`right_curb_xy` southbound): `(-13064.487, 14000.0)` (`8.60 m` perp WSW)
     - Inner median curb (`left_curb_xy` southbound): `(-13049.571, 14000.0)` (`5.00 m` perp ENE)
     - Carriageway net width: `13.60 m` (`2.80 m` bike lane + `3 x 3.60 m` motor lanes, `Z = 0.00 m`).
  2. Central Median Green Island & White Arch Guardrail (`中央白栏在绿岛处收头`):
     - At `Y = 14000`: `X in [-13049.571, -13041.195]` (`7.67 m` perp width, `Z = 0.18 m` granite curb).
     - Tapers southward to a rounded granite bullnose at `Y = 13958.5`, where the white metal round-arch
       median guardrail (`中央白栏`, `Y = 13898..13958.8`) terminates (`SD_01_axis` & `SD_01_facade`!).
  3. East Carriageway (`信息路东幅北行`, OSM `w40367328`, bearing `336.56 deg`):
     - OSM reference point at `Y = 14000`: `(-13035.745, 14000.0)`
     - Inner median curb (`left_curb_xy` northbound): `(-13041.195, 14000.0)` (`5.00 m` perp WSW)
     - Outer east curb (`right_curb_xy` northbound): `(-13026.372, 14000.0)` (`8.60 m` perp ENE)
     - Carriageway net width: `13.60 m` (`3 x 3.60 m` motor lanes + `2.80 m` bike lane, `Z = 0.00 m`).
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13050.0, 13950.0, 0.0)
TILE_WORLD = sbox(-13999.8, 13000.2, -13000.02, 14000.0)

# Exact Y=14000 seam geometry constants (reused verbatim in ports.json & H02!)
W_SLOPE = -72.29 / 160.49          # dX/dY along w22800022: (-13074.42,14042.99)->(-13002.13,13882.50)
E_SLOPE = -69.71 / 160.75          # dX/dY along w40367328: (-12987.50,13888.75)->(-13057.21,14049.50)
W_COS = math.cos(math.radians(155.75 - 180.0))  # 0.911762
E_COS = math.cos(math.radians(360.0 - 336.56))  # 0.917477


def x_west_center(wy: float) -> float:
    return -13055.055 + W_SLOPE * (wy - 14000.0)


def x_east_center(wy: float) -> float:
    return -13035.745 + E_SLOPE * (wy - 14000.0)


def to_local_poly(world_poly: Polygon) -> Polygon:
    ox, oy, _ = ORIGIN
    from shapely.affinity import translate
    return translate(world_poly, xoff=-ox, yoff=-oy)


def emit_world_poly(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_WORLD) -> None:
    clipped = geom.intersection(clip_box)
    if clipped.is_empty:
        return
    loc = to_local_poly(clipped)
    root.extrude_shapely(loc, z0, z1, wall_mat=mat, top_mat=mat, bottom_mat=None)


def emit_world_paint(root, geom, z: float, mat: int, clip_box=TILE_WORLD) -> None:
    clipped = geom.intersection(clip_box)
    if clipped.is_empty:
        return
    loc = to_local_poly(clipped)
    root.paint_shapely(loc, z, mat)


def _white_arch_fence_run(root, pts_world: list[tuple[float, float]], post_mat: int, rail_mat: int, base_mat: int) -> None:
    """Beijing municipal white steel U-arch traffic guardrail (`中央白栏` / `机非白栏`)."""
    ox, oy, _ = ORIGIN
    for (wx0, wy0), (wx1, wy1) in zip(pts_world, pts_world[1:]):
        seg_len = math.hypot(wx1 - wx0, wy1 - wy0)
        if seg_len < 0.5:
            continue
        yaw = math.atan2(wy1 - wy0, wx1 - wx0)
        n_bays = max(1, int(round(seg_len / 2.20)))
        bay_l = seg_len / n_bays
        for bi in range(n_bays + 1):
            t = bi / n_bays
            px, py = wx0 + t * (wx1 - wx0), wy0 + t * (wy1 - wy0)
            if not (-13999.0 <= px <= -13001.0 and 13001.0 <= py <= 13999.4):
                continue
            sc = root.child((px - ox, py - oy, 0.0), yaw)
            sc.box((0.0, 0.0, 0.03), (0.28, 0.34, 0.06), base_mat)
            sc.box((0.0, 0.0, 0.48), (0.065, 0.065, 0.88), post_mat)
            if bi < n_bays:
                nx_p, ny_p = wx0 + (bi + 1) / n_bays * (wx1 - wx0), wy0 + (bi + 1) / n_bays * (wy1 - wy0)
                if not (-13999.0 <= nx_p <= -13001.0 and 13001.0 <= ny_p <= 13999.4):
                    continue
                sc.box((0.5 * bay_l, 0.0, 0.84), (bay_l, 0.042, 0.045), rail_mat)
                sc.box((0.5 * bay_l, 0.0, 0.18), (bay_l, 0.040, 0.040), rail_mat)
                n_arch = 7
                step_a = (bay_l - 0.16) / n_arch
                for ai in range(n_arch):
                    ax = 0.08 + (ai + 0.5) * step_a
                    sc.cylinder((ax - 0.32 * step_a, 0.0, 0.18), (ax - 0.32 * step_a, 0.0, 0.77), 0.013, rail_mat, 6)
                    sc.cylinder((ax + 0.32 * step_a, 0.0, 0.18), (ax + 0.32 * step_a, 0.0, 0.77), 0.013, rail_mat, 6)
                    sc.box((ax, 0.0, 0.78), (0.66 * step_a, 0.026, 0.028), rail_mat)


def _turn_arrow_world(root, wx: float, wy: float, heading_deg: float, kind: str, mat: int) -> None:
    """ crisp white thermoplastic lane arrow (`straight`, `left`, `right`, `straight_right`) in world coords."""
    if not (-13996.0 <= wx <= -13003.5 and 13004.0 <= wy <= 13996.0):
        return
    ox, oy, _ = ORIGIN
    # TransformScope +X along travel direction: yaw = pi/2 - radians(heading_deg)
    yaw = 0.5 * math.pi - math.radians(heading_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0038
    if "straight" in kind:
        sc.quad((-1.9, -0.14, z), (0.9, -0.14, z), (0.9, 0.14, z), (-1.9, 0.14, z), mat)
        sc.poly3d(((0.9, -0.44, z), (2.2, 0.0, z), (0.9, 0.44, z)), mat)
    if kind == "left":
        sc.quad((-1.8, -0.14, z), (0.3, -0.14, z), (0.3, 0.14, z), (-1.8, 0.14, z), mat)
        sc.quad((0.05, 0.14, z), (0.45, 0.14, z), (0.45, 0.85, z), (0.05, 0.85, z), mat)
        sc.poly3d(((-0.20, 0.85, z), (0.25, 1.48, z), (0.72, 0.85, z)), mat)
    if "right" in kind:
        sc.quad((-1.8, -0.14, z), (0.3, -0.14, z), (0.3, 0.14, z), (-1.8, 0.14, z), mat)
        sc.quad((0.05, -0.85, z), (0.45, -0.85, z), (0.45, -0.14, z), (0.05, -0.14, z), mat)
        sc.poly3d(((-0.20, -0.85, z), (0.72, -0.85, z), (0.25, -1.48, z)), mat)


def build_street(ir, root) -> None:
    rng = Random(60101)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SDI_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#484b50", rough=0.84, kind="asphalt")
    asphalt_sec = mat("AsphaltSec", "#505358", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414348", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#26282a", rough=0.55)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#87847d", rough=0.82)
    sidewalk_brick = mat("SidewalkBrick", "#8f7e74", rough=0.81)
    sidewalk_grey = mat("SidewalkGrey", "#96938c", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e2dfd5", rough=0.60, kind="paint")
    paint_arrow = mat("FadedArrow", "#dbd8ce", rough=0.63, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("FenceWhite", "#eaedea", rough=0.34, metal=0.18, kind="paint")
    fence_base = mat("FenceRubberBase", "#2b2d30", rough=0.82)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade & Urban Block Ground Apron inside [-14000, 13000, -13000, 14000]
    emit_world_poly(root, sbox(-13420.0, 13650.0, -13000.02, 14000.0), -0.32, -0.008, subgrade)
    emit_world_poly(root, sbox(-13360.0, 13720.0, -13000.02, 14000.0), -0.008, 0.145, apron_stone)

    # 2. Xinxi Rd (信息路) Dual Carriageway + Southern Junction Throat (Y = 13780 .. 14000)
    y_lo, y_hi = 13795.0, 14000.0
    dx_w_out, dx_w_in = -8.60 / W_COS, 5.00 / W_COS
    dx_e_in, dx_e_out = -5.00 / E_COS, 8.60 / E_COS

    west_road_poly = Polygon([
        (x_west_center(y_lo) + dx_w_out, y_lo),
        (x_west_center(y_lo) + dx_e_out + 6.0, y_lo),  # unified asphalt across southern median opening
        (x_east_center(13960.0) + dx_e_out, 13960.0),
        (x_east_center(y_hi) + dx_e_out, y_hi),
        (x_east_center(y_hi) + dx_e_in, y_hi),
        (x_east_center(13960.0) + dx_e_in, 13960.0),
        (x_west_center(13960.0) + dx_w_in, 13960.0),
        (x_west_center(y_hi) + dx_w_in, y_hi),
        (x_west_center(y_hi) + dx_w_out, y_hi),
    ])
    emit_world_poly(root, west_road_poly, -0.06, 0.0, asphalt)

    # Shangdi 3rd St (上地三街, southern E-W arterial w22800010 & w161444970) & West Service Aisle (w27083783)
    sd3_line = LineString([(-13350.0, 13722.0), (-13030.77, 13811.0), (-12974.71, 13826.5)])
    emit_world_poly(root, sd3_line.buffer(13.5, cap_style=2), -0.06, 0.0, asphalt_sec)
    aisle_line = LineString([(-13138.1, 13800.0), (-13073.6, 13823.8), (-13107.6, 13937.7), (-13132.0, 13999.0)])
    emit_world_poly(root, aisle_line.buffer(3.8, cap_style=2), -0.05, 0.0, asphalt_sec)

    # 3. Outer Sidewalks, Granite Curbs & Tactile Paving along Both Sides of Xinxi Rd
    dx_sw_w = (-8.60 - 4.40) / W_COS
    dx_curb_w = (-8.60 - 0.28) / W_COS
    west_curb = Polygon([
        (x_west_center(13818.0) + dx_curb_w, 13818.0),
        (x_west_center(13818.0) + dx_w_out, 13818.0),
        (x_west_center(y_hi) + dx_w_out, y_hi),
        (x_west_center(y_hi) + dx_curb_w, y_hi),
    ])
    west_sw = Polygon([
        (x_west_center(13818.0) + dx_sw_w, 13818.0),
        (x_west_center(13818.0) + dx_curb_w, 13818.0),
        (x_west_center(y_hi) + dx_curb_w, y_hi),
        (x_west_center(y_hi) + dx_sw_w, y_hi),
    ])
    emit_world_poly(root, west_curb, -0.02, 0.156, curb_granite)
    emit_world_poly(root, west_sw, -0.02, 0.150, sidewalk_grey)

    dx_tac_w0, dx_tac_w1 = (-8.60 - 2.55) / W_COS, (-8.60 - 2.18) / W_COS
    west_tac = Polygon([
        (x_west_center(13825.0) + dx_tac_w0, 13825.0),
        (x_west_center(13825.0) + dx_tac_w1, 13825.0),
        (x_west_center(y_hi) + dx_tac_w1, y_hi),
        (x_west_center(y_hi) + dx_tac_w0, y_hi),
    ])
    emit_world_poly(root, west_tac, 0.148, 0.154, tactile_yel)

    dx_curb_e = (8.60 + 0.28) / E_COS
    dx_sw_e = (8.60 + 4.40) / E_COS
    east_curb = Polygon([
        (x_east_center(13895.0) + dx_e_out, 13895.0),
        (x_east_center(13895.0) + dx_curb_e, 13895.0),
        (x_east_center(y_hi) + dx_curb_e, y_hi),
        (x_east_center(y_hi) + dx_e_out, y_hi),
    ])
    east_sw = Polygon([
        (x_east_center(13895.0) + dx_curb_e, 13895.0),
        (x_east_center(13895.0) + dx_sw_e, 13895.0),
        (x_east_center(y_hi) + dx_sw_e, y_hi),
        (x_east_center(13895.0) + dx_sw_e + 12.0, y_hi),
        (x_east_center(y_hi) + dx_curb_e, y_hi),
    ])
    emit_world_poly(root, east_curb, -0.02, 0.156, curb_granite)
    emit_world_poly(root, east_sw, -0.02, 0.150, sidewalk_brick)

    # 4. Central Planted Median Green Island (`绿岛`, Y = 13958.5 .. 14000.0) with Rounded South Bullnose!
    y_nose = 13960.5
    nose_cx = 0.5 * (x_west_center(y_nose) + dx_w_in + x_east_center(y_nose) + dx_e_in)
    median_pts = [
        (x_west_center(y_hi) + dx_w_in, y_hi),
        (x_west_center(y_nose) + dx_w_in, y_nose),
        (nose_cx - 1.9, y_nose - 2.1),
        (nose_cx + 1.9, y_nose - 2.1),
        (x_east_center(y_nose) + dx_e_in, y_nose),
        (x_east_center(y_hi) + dx_e_in, y_hi),
    ]
    median_poly = Polygon(median_pts)
    emit_world_poly(root, median_poly, -0.02, 0.180, curb_granite)
    emit_world_poly(root, median_poly.buffer(-0.28), 0.16, 0.200, hedge_soil)

    # 5. White Round-Arch Median Guardrail (`中央白栏在绿岛处收头`, Y = 13896 .. 13958.6) & East Turn-Channel Fence!
    # Look at SD_01_axis & SD_01_facade: white U-arch fence runs from the green island nose south-southeast
    # along the median, plus a curved white U-arch sidewalk/channelizing fence on the east side!
    fence_median = [
        (nose_cx - 1.35, 13958.4),
        (x_west_center(13940.0) + dx_w_in + 0.55, 13940.0),
        (x_west_center(13900.0) + dx_w_in + 0.55, 13900.0),
    ]
    _white_arch_fence_run(root, fence_median, fence_white, fence_white, fence_base)

    # Secondary white U-arch channelizing guardrail framing the median turn pocket (`SD_01_facade` center-right!)
    fence_pocket = [
        (nose_cx + 2.20, 13958.2),
        (x_east_center(13944.0) + dx_e_in - 0.35, 13944.0),
        (x_east_center(13922.0) + dx_e_in - 0.35, 13922.0),
    ]
    _white_arch_fence_run(root, fence_pocket, fence_white, fence_white, fence_base)

    # East curb sidewalk white safety fence (`SD_01_facade` far-right foreground, strictly X <= -13000.6)
    fence_east_curb = [
        (x_east_center(13996.0) + dx_e_out + 0.35, 13996.0),
        (x_east_center(13962.0) + dx_e_out + 0.35, 13962.0),
        (-13001.2, 13946.5),
    ]
    _white_arch_fence_run(root, fence_east_curb, fence_white, fence_white, fence_base)

    # 6. Roadway Lane Markings, Bike Dividers, Turn Arrows & Tar Crack Seals (`SD_01_axis`!)
    # Solid white bike-lane lines & median edge lines on West and East carriageways
    for u_off in (-5.80, 4.72):
        dx = u_off / W_COS
        ln = LineString([(x_west_center(13825.0) + dx, 13825.0), (x_west_center(y_hi) + dx, y_hi)])
        emit_world_paint(root, ln.buffer(0.075, cap_style=2), 0.0034, paint_white)

    for u_off in (-4.72, 5.80):
        dx = u_off / E_COS
        ln = LineString([(x_east_center(13895.0) + dx, 13895.0), (x_east_center(y_hi) + dx, y_hi)])
        emit_world_paint(root, ln.buffer(0.075, cap_style=2), 0.0034, paint_white)

    # Dashed white motor-lane dividers (3 lanes each way: u = -2.20 and +1.40 on W; u = -1.40 and +2.20 on E)
    for u_off in (-2.20, 1.40):
        dx = u_off / W_COS
        wy_c = 13830.0
        while wy_c < 13997.0:
            wy_n = min(13999.5, wy_c + 3.8)
            ln = LineString([(x_west_center(wy_c) + dx, wy_c), (x_west_center(wy_n) + dx, wy_n)])
            emit_world_paint(root, ln.buffer(0.07, cap_style=2), 0.0034, paint_white)
            wy_c += 9.2

    for u_off in (-1.40, 2.20):
        dx = u_off / E_COS
        wy_c = 13898.0
        while wy_c < 13997.0:
            wy_n = min(13999.5, wy_c + 3.8)
            ln = LineString([(x_east_center(wy_c) + dx, wy_c), (x_east_center(wy_n) + dx, wy_n)])
            emit_world_paint(root, ln.buffer(0.07, cap_style=2), 0.0034, paint_white)
            wy_c += 9.2

    # Southbound lane arrows visible ahead of `SD_01_axis` (`wy = 13958` & `13918`, pointing 155.75 deg!)
    for wy_a in (13958.0, 13918.0):
        _turn_arrow_world(root, x_west_center(wy_a) + (-4.00 / W_COS), wy_a, 155.75, "straight_right", paint_arrow)
        _turn_arrow_world(root, x_west_center(wy_a) + (-0.40 / W_COS), wy_a, 155.75, "straight", paint_arrow)
        _turn_arrow_world(root, x_west_center(wy_a) + (3.10 / W_COS), wy_a, 155.75, "left", paint_arrow)

    # Prominent longitudinal tar crack seals down the west carriageway (`SD_01_axis` center foreground!) & tire wear
    # Anchor at wy = 13902.0 where x_west_center = -13010.9 (keeping all +/-4 m lanes strictly <= -13004 < -13000!)
    road_yaw = math.atan2(14000.0 - 13882.50, -13055.055 - (-13002.13))  # ~114.25 deg CCW from +X
    w_scope = root.child((x_west_center(13902.0) - ox, 13902.0 - oy, 0.0), road_yaw)
    worn_tracks(w_scope, 2.0, 102.0, (-4.0, -0.4, 3.1), asphalt_wear, seed=60102)
    crack_seals(
        w_scope,
        (
            (18.0, -3.1, 82.0, -2.5),
            (21.0, -2.4, 86.0, -1.9),
            (4.0, 0.8, 58.0, 1.3),
            (44.0, 2.6, 98.0, 2.2),
        ),
        tar_seam,
        seed=60103,
    )

    for _ in range(16):
        wy_p = rng.uniform(13845.0, 13992.0)
        u_p = rng.uniform(-7.2, 4.0)
        px = x_west_center(wy_p) + u_p / W_COS
        if px <= -13003.5:
            root.box((px - ox, wy_p - oy, 0.0006), (rng.uniform(1.6, 3.2), rng.uniform(2.8, 6.5), 0.0012), asphalt_patch)

    for wy_m, u_m in ((13922.0, -4.8), (13948.0, -1.2), (13976.0, -5.2), (13965.0, 11.5)):
        mx = x_west_center(wy_m) + u_m / W_COS
        if mx <= -13002.0:
            iron_cover(root, mx - ox, wy_m - oy, cast_iron, drain_pit)
