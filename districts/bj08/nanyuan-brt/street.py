"""BJ08 F01 `nanyuan-brt` — Nanyuan Rd 4-carriageway + Central BRT extension from Y=-10160 to Y=-10000 north seam.

Key BJ08 Changes (`docs/parallel/BJ08.md` & `configs/beijing_bj08.json`):
  1. Preserves the exact 4-carriageway south seam at `Y = -11000.0` (shared with F02 `nanyuan-heyi`) and the central
     BRT1 island station, pedestrian overpass, and under-bridge trolleybus catenary corridor.
  2. Extends all 4 Nanyuan Rd carriageways + central BRT reserve continuously from `Y = -10160.0` to the exact north
     grid boundary `Y = -10000.0` (`a="F01", b="F06"`), extending oblique centerlines past `Y = -10000.0` before
     clipping to `tile_clip` (`Y <= -10000.0`) so each lane meets `F06` at exact `± width / (2 * |cos(bearing)|)`:
       - `ny-w-aux`  (`w241796385`, SB): `X = -5226.331`, `bearing = 177.84 deg`, `width = 7.0 m`
       - `ny-w-main` (`w241796384`, SB): `X = -5214.996`, `bearing = 177.84 deg`, `width = 11.0 m`
       - `ny-e-main` (`w1066694618`, NB): `X = -5184.319`, `bearing = 357.78 deg`, `width = 11.0 m`
       - `ny-e-aux`  (`w886109586`, NB): `X = -5174.800`, `bearing = 358.24 deg`, `width = 6.0 m` (modeling
         approximation shifted +1.24 m East from raw OSM `-5176.042` to avoid overlap with 11.0 m East Main).
  3. Explicitly defines main-service separation & interchange ranges along the northern extension:
     - Separated by granite-curbed planted dividers across `[-10488, -10100]` and `[-10076, -10000]`, with a calibrated
       `24 m` main-to-service slip opening (`[-10100, -10076]`, dashed taper + yellow crash barrel at `-10076` nose)
       visible in diagnostic view `Route_01` (`[-5179.7, -10120, 357.78 deg]`).
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -5164.4, -10587.4

# Piecewise-linear world-X centerlines from Y = -11000.0 south seam to Y = -10000.0 north seam
WY_STATIONS = (
    -11000.0, -10909.0, -10738.9, -10732.0, -10638.9, -10587.4,
    -10566.0, -10493.5, -10380.0, -10266.4, -10160.0, -10059.5, -10000.0,
)

CX_WEST_SERVICE = (
    -5188.217, -5191.337, -5198.970, -5199.280, -5203.524, -5204.728,
    -5204.950, -5205.902, -5211.900, -5215.960, -5219.820, -5224.088, -5226.331,
)
CX_WEST_MAIN = (
    -5177.229, -5180.665, -5187.087, -5187.348, -5190.869, -5192.819,
    -5193.620, -5196.362, -5200.650, -5204.720, -5208.570, -5212.752, -5214.996,
)
CX_EAST_MAIN = (
    -5145.643, -5149.162, -5155.836, -5156.106, -5159.667, -5161.637,
    -5162.456, -5165.232, -5169.625, -5174.080, -5178.205, -5182.012, -5184.319,
)
# Smooth transition on `ny-e-aux` (`w886109586`) from OSM (-5167.10, -10266.4) & (-5171.60, -10160.0)
# to the BJ08 agreed non-overlapping seam center X = -5174.800 at Y = -10000.0 (bearing 358.24 deg)
CX_EAST_SERVICE = (
    -5136.207, -5139.370, -5146.944, -5148.200, -5151.600, -5152.950,
    -5153.200, -5157.729, -5162.520, -5167.104, -5171.560, -5172.974, -5174.800,
)

W_WEST_SERVICE = 7.00
W_WEST_MAIN = 11.00
W_EAST_MAIN = 11.00
W_EAST_SERVICE = 6.00

# Exact north seam bearings (deg clockwise from north) for oblique extension past Y = -10000.0 before clipping
NORTH_BEARINGS = {
    "ws": 177.84,
    "wm": 177.84,
    "em": 357.78,
    "es": 358.24,
}


def interp_cx(table: tuple[float, ...], wy: float) -> float:
    if wy <= WY_STATIONS[0]:
        dy = wy - WY_STATIONS[0]
        slope = (table[1] - table[0]) / (WY_STATIONS[1] - WY_STATIONS[0])
        return table[0] + dy * slope
    if wy >= WY_STATIONS[-1]:
        dy = wy - WY_STATIONS[-1]
        slope = (table[-1] - table[-2]) / (WY_STATIONS[-1] - WY_STATIONS[-2])
        return table[-1] + dy * slope
    for i in range(len(WY_STATIONS) - 1):
        y0, y1 = WY_STATIONS[i], WY_STATIONS[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def _lane_poly_extended(table: tuple[float, ...], width: float, north_bearing_deg: float) -> Polygon:
    """Build perpendicular-width lane polygon extended 15 m beyond Y=-11000 and Y=-10000 before tile clipping."""
    # Northward unit vector along the lane (whether oneway NB ~358 deg or SB ~178 deg):
    rad = math.radians(north_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy < 0:
        ux, uy = -ux, -uy
    dx_n = ux / uy  # dX per +1 m in Y at Y = -10000.0
    s_slope = (table[1] - table[0]) / (WY_STATIONS[1] - WY_STATIONS[0])
    pts = [w2l(table[0] - 15.0 * s_slope, -11015.0)]
    for wy, cx in zip(WY_STATIONS, table):
        pts.append(w2l(cx, wy))
    pts.append(w2l(table[-1] + 15.0 * dx_n, -9985.0))
    return LineString(pts).buffer(0.5 * width, cap_style="flat", join_style="mitre")


def _gap_poly(left_fn, right_fn, y_list: list[float]) -> Polygon:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    return Polygon(pts_a + pts_b).buffer(0)


def _rect_poly(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    x0, y0 = w2l(min(wx0, wx1), min(wy0, wy1))
    x1, y1 = w2l(max(wx0, wx1), max(wy0, wy1))
    return shapely_box(x0, y0, x1, y1)


def ribbon_prism(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_prism(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def build_street(ir, root) -> None:
    rng = Random(280401)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYB_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4c4f54", rough=0.83, kind="asphalt")
    asphalt_brt = mat("AsphaltBRT", "#464a50", rough=0.81, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#53565b", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#7b463f", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414348", rough=0.78, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#27282a", rough=0.56)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    apron_conc = mat("LotApron", "#77746e", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#949089", rough=0.78)
    sidewalk_alt = mat("SidewalkAlt", "#86827b", rough=0.80)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    paint_faded = mat("PaintWhiteFaded", "#bfbcb2", rough=0.68, kind="paint")
    paint_gore = mat("PaintGoreYellow", "#d8a532", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    rail_white = mat("ArchRailWhite", "#ebecee", rough=0.34, metal=0.18, kind="paint")
    rail_base = mat("ArchRailBase", "#4f5256", rough=0.72, metal=0.20)
    barrel_yellow = mat("CrashBarrelYellow", "#e6b122", rough=0.45, kind="paint")
    barrel_black = mat("CrashBarrelBlack", "#25272a", rough=0.65)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f20", rough=0.90)

    tile_clip = _rect_poly(-6000.0, -5000.0, -11000.0, -10000.0)
    apron_clip = _rect_poly(-5999.5, -5000.4, -10999.65, -10000.35)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-5999.8, min(wx0, wx1)) - OX
        xb = min(-5000.2, max(wx0, wx1)) - OX
        ya = max(-11000.0, min(wy0, wy1)) - OY
        yb = min(-10000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa = max(-5999.8, min(wx0, wx1)) - OX
        xb = min(-5000.2, max(wx0, wx1)) - OX
        ya = max(-11000.0, min(wy0, wy1)) - OY
        yb = min(-10000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade ground seal strictly inside [-6000, -11000, -5000, -10000] covering the full 1000 m N-S corridor!
    box_w(-5395.0, -5002.0, -11000.0, -10000.0, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D 4-Carriageway + Central BRT Road Network (`Z = 0.00 m`, exact at Y=-11000 & Y=-10000!)
    ys_ext = [-11012.0, *WY_STATIONS, -9988.0]
    p_ws = _lane_poly_extended(CX_WEST_SERVICE, W_WEST_SERVICE, NORTH_BEARINGS["ws"])
    p_wm = _lane_poly_extended(CX_WEST_MAIN, W_WEST_MAIN, NORTH_BEARINGS["wm"])
    p_em = _lane_poly_extended(CX_EAST_MAIN, W_EAST_MAIN, NORTH_BEARINGS["em"])
    p_es = _lane_poly_extended(CX_EAST_SERVICE, W_EAST_SERVICE, NORTH_BEARINGS["es"])
    p_brt = _gap_poly(
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN - 0.1,
        lambda wy: interp_cx(CX_EAST_MAIN, wy) - 0.5 * W_EAST_MAIN + 0.1,
        ys_ext,
    )

    # Explicit Main-Service Merge / Slip Openings (`主辅分合范围`):
    #   1) BRT island throat East main-service merge/diverge (`[-10742.0, -10566.0]`) & West bus throat (`[-10632.0, -10612.0]`)
    #   2) Northern East main-to-service slip opening (`[-10100.0, -10076.0]`, ahead of `Route_01`) & West slip (`[-10185.0, -10164.0]`)
    p_em_throat = _gap_poly(
        lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN - 0.3,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE + 0.3,
        [-10742.0, -10638.9, -10587.4, -10566.0],
    )
    p_em_north_slip = _gap_poly(
        lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN - 0.3,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE + 0.3,
        [-10100.0, -10076.0],
    )
    p_wm_throat = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE - 0.3,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN + 0.3,
            [-10632.0, -10612.0],
        ),
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE - 0.3,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN + 0.3,
            [-10185.0, -10164.0],
        ),
    ])

    # Cross residential & compound branch streets (`Y = -10909`, `-10730`, `-10494`, `-10360`, `-10205`, `-10045`)
    branches = []
    for wy_br in (-10909.0, -10494.0, -10360.0, -10205.0, -10045.0):
        branches.append(_rect_poly(-5370.0, interp_cx(CX_WEST_SERVICE, wy_br) - 2.8, wy_br - 4.4, wy_br + 4.4))
    for wy_ebr in (-10908.8, -10730.0, -10493.6, -10360.0, -10205.0, -10045.0):
        branches.append(_rect_poly(interp_cx(CX_EAST_SERVICE, wy_ebr) + 2.4, -5003.0, wy_ebr - 4.2, wy_ebr + 4.2))

    main_poly = unary_union([p_wm, p_em]).intersection(tile_clip)
    brt_poly = p_brt.difference(main_poly).intersection(tile_clip)
    serv_poly = unary_union([p_ws, p_es, p_em_throat, p_em_north_slip, p_wm_throat, *branches]).difference(
        unary_union([main_poly, brt_poly])
    ).intersection(tile_clip)
    all_road_poly = unary_union([main_poly, brt_poly, serv_poly]).intersection(tile_clip)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(brt_poly, -0.05, 0.0, asphalt_brt, top_mat=asphalt_brt)
    root.extrude_shapely(serv_poly, -0.05, 0.0, asphalt_service, top_mat=asphalt_service)

    # Red non-motorized warning band along East Service diverge & northern slip zones
    red_serv = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.35,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE - 0.12,
            [-10566.0, -10500.0],
        ),
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.35,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE - 0.12,
            [-10130.0, -10002.0],
        ),
    ]).intersection(serv_poly)
    root.extrude_shapely(red_serv, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # 3. Sidewalks, Main-Service Dividers (`Z = 0.15 m`, exact match at Y=-11000 & Y=-10000!) & Subtracted `LotApron`
    wdiv_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN,
            seg_ys,
        )
        for seg_ys in (
            [-11000.0, -10914.5], [-10903.5, -10633.0], [-10611.0, -10534.5],
            [-10526.5, -10500.0], [-10488.0, -10366.0], [-10354.0, -10211.0],
            [-10199.0, -10186.0], [-10163.0, -10051.0], [-10039.0, -10000.0],
        )
    ]).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    wdiv_soil = wdiv_curb.buffer(-0.24).intersection(apron_clip)

    # Central median planted strip on West edge of BRT corridor (south of BRT island & north of Y=-10490 up to Y=-10000!)
    cmed_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 2.10,
            seg_ys,
        )
        for seg_ys in ([-11000.0, -10915.0], [-10903.0, -10665.0], [-10485.0, -10212.0], [-10198.0, -10000.0])
    ]).difference(main_poly.buffer(0.03)).intersection(tile_clip)
    cmed_soil = cmed_curb.buffer(-0.22).intersection(apron_clip)

    ediv_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN,
            lambda wy: max(interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.85, interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE),
            seg_ys,
        )
        for seg_ys in (
            [-11000.0, -10914.5], [-10903.5, -10742.5], [-10566.0, -10534.5],
            [-10526.5, -10499.0], [-10488.0, -10366.0], [-10354.0, -10211.0],
            [-10199.0, -10101.0], [-10075.5, -10051.0], [-10039.0, -10000.0],
        )
    ]).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    ediv_soil = ediv_curb.buffer(-0.20).intersection(apron_clip)

    root.extrude_shapely(unary_union([wdiv_curb, cmed_curb, ediv_curb]), -0.01, 0.15, curb_granite, top_mat=curb_granite)
    soil_union = unary_union([g for g in (wdiv_soil, cmed_soil, ediv_soil) if not g.is_empty])
    if not soil_union.is_empty:
        root.extrude_shapely(soil_union, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)

    ys = list(WY_STATIONS)
    sw_west = _gap_poly(
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.8,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE,
        ys,
    ).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    sw_east = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.4,
        ys,
    ).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sw_west, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)
    root.extrude_shapely(sw_east, -0.01, 0.15, sidewalk_alt, top_mat=sidewalk_alt)

    tactile_east = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.55,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.90,
        ys,
    ).intersection(sw_east.buffer(-0.20))
    root.extrude_shapely(tactile_east, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    # Subtracted Parcel `LotApron` (`0.0 m2` road overlap, strictly inside [-10999.65, -10000.35]!)
    raw_apron = unary_union([
        _gap_poly(
            lambda wy: -5385.0,
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.6,
            ys,
        ),
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.2,
            lambda wy: -5004.0,
            ys,
        ),
    ])
    clean_apron = raw_apron.difference(
        unary_union([all_road_poly.buffer(0.18), sw_west.buffer(0.04), sw_east.buffer(0.04), wdiv_curb, ediv_curb, cmed_curb])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Shared `beijing_assets.road` Wear, Crack Seals, Asphalt Patches & Manhole Covers (including `Route_01` zone!)
    nb_yaw = math.pi * 0.5 + 0.039
    for wx_r, wy_r, s0, s1, sd in ((-5161.64, -10587.4, -135.0, 220.0, 26041), (-5180.40, -10100.0, -70.0, 95.0, 28041)):
        r_nb = root.child((*w2l(wx_r, wy_r), 0.0), nb_yaw)
        worn_tracks(r_nb, s0, s1, (-3.65, 0.0, 3.65), asphalt_wear, seed=sd)
    road_nb = root.child((*w2l(-5161.64, -10587.4), 0.0), nb_yaw)
    crack_seals(
        road_nb,
        ((-36.0, -2.1, 14.0, -1.8), (6.0, 1.4, 48.0, 1.7), (-18.0, 4.2, 26.0, 3.9), (28.0, -3.4, 72.0, -3.1)),
        tar_seam,
        seed=26042,
    )
    for _ in range(34):
        wy_p = rng.uniform(-10720.0, -10012.0)
        wx_p = interp_cx(CX_EAST_MAIN, wy_p) + rng.uniform(-4.8, 7.5)
        pw, pl = rng.uniform(1.1, 2.3), rng.uniform(2.8, 7.6)
        box_w(wx_p - 0.5 * pw, wx_p + 0.5 * pw, wy_p - 0.5 * pl, wy_p + 0.5 * pl, 0.0, 0.0012, asphalt_patch)

    for wx_m, wy_m in ((-5160.2, -10574.0), (-5157.8, -10561.5), (-5165.4, -10552.0), (-5178.5, -10104.0), (-5181.2, -10064.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # 5. Calibrated 4-Carriageway Lane Markings, Merge/Diverge Tapers, Crash Barrels & Pedestrian Crosswalks to Y=-10000!
    crosswalk_ys = (-10624.5, -10530.5, -10205.0)
    for k_seg in range(111):
        wy_a = -10996.0 + k_seg * 9.0
        wy_b = min(-10000.4, wy_a + 3.8)
        if wy_a >= -10001.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if any(abs(ym - cy) < 5.5 for cy in crosswalk_ys):
            continue
        em_c = interp_cx(CX_EAST_MAIN, ym)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        for off in (-1.83, 1.83):
            quad_w(em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
            quad_w(wm_c + off - 0.075, wm_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)
        if ym < -10628.0 or ym > -10524.0:
            quad_w(em_c - 6.10, em_c - 5.94, wy_a, wy_b, 0.0034, paint_gore)
            quad_w(wm_c + 5.94, wm_c + 6.10, wy_a, wy_b, 0.0034, paint_gore)

    for k_ed in range(50):
        wy0 = -10998.0 + k_ed * 20.0
        wy1 = min(-10000.3, wy0 + 20.0)
        if wy0 >= -10000.5:
            break
        ym = 0.5 * (wy0 + wy1)
        if any(abs(ym - cy) < 5.5 for cy in crosswalk_ys):
            continue
        em_c = interp_cx(CX_EAST_MAIN, ym)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        es_c = interp_cx(CX_EAST_SERVICE, ym)
        quad_w(em_c - 5.38, em_c - 5.23, wy0, wy1, 0.0034, paint_white)
        quad_w(wm_c + 5.23, wm_c + 5.38, wy0, wy1, 0.0034, paint_white)
        if (ym > -10564.0 and not (-10101.0 <= ym <= -10075.0)) or ym < -10744.0:
            quad_w(em_c + 5.23, em_c + 5.38, wy0, wy1, 0.0034, paint_white)
            quad_w(es_c + 0.30, es_c + 0.43, wy0 + 1.0, wy1 - 1.0, 0.0034, paint_faded)

    # Pedestrian Zebra Crosswalks & Stop Lines (`Y = -10530.5`, `-10624.5`, and northern `-10205.0`)
    for wy_cw, has_island in ((-10530.5, True), (-10624.5, False), (-10205.0, True)):
        em_c = interp_cx(CX_EAST_MAIN, wy_cw)
        es_c = interp_cx(CX_EAST_SERVICE, wy_cw)
        wm_c = interp_cx(CX_WEST_MAIN, wy_cw)
        ws_c = interp_cx(CX_WEST_SERVICE, wy_cw)
        quad_w(em_c - 5.30, em_c + 5.30, wy_cw - 3.60, wy_cw - 3.15, 0.0036, paint_white)
        quad_w(es_c - 2.80, es_c + 2.80, wy_cw - 3.60, wy_cw - 3.15, 0.0036, paint_white)
        quad_w(wm_c - 5.30, wm_c + 5.30, wy_cw + 3.15, wy_cw + 3.60, 0.0036, paint_white)
        xz = ws_c - 3.10
        while xz + 0.52 <= es_c + 2.75:
            if not (has_island and abs(xz - (wm_c + 6.55)) < 1.3):
                quad_w(xz, xz + 0.50, wy_cw - 1.85, wy_cw + 1.85, 0.0036, paint_white)
            xz += 1.04

    # Diverge V-Gores (`Y = -10566.2` & Northern `Route_01` slip nose `Y = -10075.8`) + South Merge Gore (`Y = -10742.0`)
    for gore_tip_y, gore_base_y in ((-10583.5, -10566.2), (-10091.5, -10075.8)):
        x_in0 = interp_cx(CX_EAST_MAIN, gore_tip_y) + 5.35
        x_in1 = interp_cx(CX_EAST_MAIN, gore_base_y) + 5.45
        x_out1 = interp_cx(CX_EAST_SERVICE, gore_base_y) - 2.95
        root.prism([w2l(x_in0, gore_tip_y), w2l(x_in0 + 0.16, gore_tip_y), w2l(x_in1 + 0.16, gore_base_y), w2l(x_in1, gore_base_y)], 0.0, 0.0036, paint_white)
        root.prism([w2l(x_in0, gore_tip_y), w2l(x_in0 + 0.16, gore_tip_y), w2l(x_out1, gore_base_y), w2l(x_out1 - 0.16, gore_base_y)], 0.0, 0.0036, paint_white)
        for kv in range(4):
            yv = gore_tip_y + 3.5 + kv * 3.0
            u = (yv - gore_tip_y) / (gore_base_y - gore_tip_y)
            xa_v = x_in0 + u * (x_in1 - x_in0) + 0.18
            xb_v = x_in0 + u * (x_out1 - x_in0) - 0.18
            if xb_v > xa_v + 0.22:
                quad_w(xa_v, xb_v, yv, yv + 0.22, 0.0036, paint_white)

    m_base_y, m_tip_y = -10742.0, -10726.5
    xm_in0 = interp_cx(CX_EAST_MAIN, m_base_y) + 5.40
    xm_out0 = interp_cx(CX_EAST_SERVICE, m_base_y) - 2.95
    xm_tip = interp_cx(CX_EAST_MAIN, m_tip_y) + 5.35
    root.prism([w2l(xm_in0, m_base_y), w2l(xm_in0 + 0.16, m_base_y), w2l(xm_tip + 0.16, m_tip_y), w2l(xm_tip, m_tip_y)], 0.0, 0.0036, paint_white)
    root.prism([w2l(xm_out0, m_base_y), w2l(xm_out0 + 0.16, m_base_y), w2l(xm_tip + 0.16, m_tip_y), w2l(xm_tip, m_tip_y)], 0.0, 0.0036, paint_white)

    # Yellow crash-attenuator barrels at diverge noses (`-10566.6`, `-10076.0`) & BRT south nose (`-10617.2`)
    for wx_b, wy_b, rad_b in (
        (-5156.55, -10566.6, 0.43),
        (-5173.95, -10617.2, 0.38),
        (interp_cx(CX_EAST_MAIN, -10076.0) + 5.85, -10076.0, 0.40),
    ):
        bx_l, by_l = w2l(wx_b, wy_b)
        for ring_i in range(4):
            z_r0 = ring_i * 0.23
            root.cylinder((bx_l, by_l, z_r0), (bx_l, by_l, z_r0 + 0.21), rad_b, barrel_yellow, segments=14)
            root.cylinder((bx_l, by_l, z_r0 + 0.21), (bx_l, by_l, z_r0 + 0.23), rad_b - 0.03, barrel_black, segments=14)
        root.cylinder((bx_l, by_l, 0.42), (bx_l, by_l, 0.56), rad_b + 0.006, paint_gore, segments=14)

    # 6. Continuous White Round-Arch Median Guardrail extending all the way to Y = -10001.0 (meeting F06 seamlessly!)
    panel_len = 3.00
    n_panels = int((-10001.0 - (-10655.0)) / panel_len)
    for p_idx in range(n_panels):
        wy0 = -10655.0 + p_idx * panel_len
        wy1 = min(-10001.0, wy0 + panel_len)
        ym_p = 0.5 * (wy0 + wy1)
        if any(abs(ym_p - cy) < 3.4 for cy in crosswalk_ys):
            continue
        wx0 = interp_cx(CX_EAST_MAIN, wy0) - 5.58
        wx1 = interp_cx(CX_EAST_MAIN, wy1) - 5.58
        p0x, p0y = w2l(wx0, wy0)
        p1x, p1y = w2l(wx1, wy1)
        root.box((p0x, p0y, 0.045), (0.34, 0.22, 0.09), rail_base)
        root.cylinder((p0x, p0y, 0.09), (p0x, p0y, 1.06), 0.036, rail_white, segments=8)
        if p_idx % 2 == 0:
            root.box((p0x + 0.14, p0y, 0.36), (0.07, 0.09, 0.68), rail_white)
            root.box((p0x + 0.145, p0y, 0.58), (0.074, 0.094, 0.10), paint_gore)
        root.beam((p0x, p0y, 0.18), (p1x, p1y, 0.18), 0.045, 0.045, rail_white)
        root.beam((p0x, p0y, 0.98), (p1x, p1y, 0.98), 0.050, 0.050, rail_white)
        n_hoops = 7
        for h_i in range(n_hoops):
            t_a = (h_i + 0.18) / n_hoops
            t_b = (h_i + 0.82) / n_hoops
            tm = 0.5 * (t_a + t_b)
            ax, ay = p0x + t_a * (p1x - p0x), p0y + t_a * (p1y - p0y)
            bx, by = p0x + t_b * (p1x - p0x), p0y + t_b * (p1y - p0y)
            mx, my = p0x + tm * (p1x - p0x), p0y + tm * (p1y - p0y)
            if (wy0 >= -10618.0 and wy1 <= -10515.0) or (wy0 >= -10135.0):
                root.cylinder((ax, ay, 0.18), (ax, ay, 0.88), 0.015, rail_white, segments=6)
                root.cylinder((bx, by, 0.18), (bx, by, 0.88), 0.015, rail_white, segments=6)
                root.cylinder((ax, ay, 0.88), (mx, my, 0.95), 0.015, rail_white, segments=6)
                root.cylinder((mx, my, 0.95), (bx, by, 0.88), 0.015, rail_white, segments=6)
            else:
                root.box((mx, my, 0.56), (0.026, 0.24, 0.74), rail_white)
