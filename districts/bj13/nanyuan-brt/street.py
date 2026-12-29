"""BJ12 F01 `nanyuan-brt` — Full-width `F01-TL` + `F01-JM` railway crossing, Central BRT guardrail gap & preserved 6.0 m East Service.

Key BJ12 Revisions (`docs/parallel/BJ12-work.md`, `BD_009 F01-TL-F/R`, `BD_007 F01-BK-F/R` & `BD_007 F01-JM-F/R`):
  1. Copied directly from `districts/bj11/nanyuan-brt/street.py`, retaining top-level literal numeric constant tables
     `WY_STATIONS` and `CX_EAST_SERVICE` (`13` stations), `W_EAST_SERVICE = 6.00 m`, and exact 4-carriageway N/S seams.
  2. Connects the `Y ≈ -10360.0` railway spur (`F01-TL` west side + `F01-JM` east side) across the full Nanyuan Rd
     cross-section (`West sidewalk -> West Aux -> West main-service divider gap -> West Main -> Central BRT wide
     guardrail opening -> East Main -> East main-service divider gap -> East Aux -> East sidewalk`):
     - Continuous raised West sidewalk across `Y ≈ -10358` (removing the unverified asphalt road T-branch there) with
       concrete crossing sleeper apron and dual 3D standard-gauge (`1.435 m`) steel rails.
     - Flush concrete crossing panels (`Z = 0.0018 m`, `kind="asphalt"`) and embedded dual steel rail grooves/crowns
       (`Z = 0.0032..0.0038 m`, `kind="asphalt"`) across West Aux, West Main, Central BRT, East Main, and East Aux
       (`covered_m2 == 0.0`), plus low concrete crossing aprons across the West & East main-service divider breaks.
     - Dedicated `~10.8 m` wide railway opening in BOTH West and East Central BRT white round-arch guardrails and
       central median curb, finished with red-and-white striped warning end posts and black-and-white striped low
       protective bollard clusters inside the central median heads (`F01-TL-R`).
     - West Aux solid longitudinal motor/bicycle split line (`ws_c - 1.25 m`), inner divider curb edge line, and
       transverse white stop lines on West Aux, West Main, and East Main approaching the railway crossing.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Point, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -5164.4, -10587.4

WY_STATIONS = (
    -11000.0,
    -10909.0,
    -10738.9,
    -10732.0,
    -10638.9,
    -10587.4,
    -10566.0,
    -10493.5,
    -10380.0,
    -10266.4,
    -10160.0,
    -10059.5,
    -10000.0,
)

CX_WEST_SERVICE = (
    -5188.217,
    -5191.337,
    -5198.970,
    -5199.280,
    -5203.524,
    -5204.728,
    -5204.950,
    -5205.902,
    -5211.900,
    -5215.960,
    -5219.820,
    -5224.088,
    -5226.331,
)
CX_WEST_MAIN = (
    -5177.229,
    -5180.665,
    -5187.087,
    -5187.348,
    -5190.869,
    -5192.819,
    -5193.620,
    -5196.362,
    -5200.650,
    -5204.720,
    -5208.570,
    -5212.752,
    -5214.996,
)
CX_EAST_MAIN = (
    -5145.643,
    -5149.162,
    -5155.836,
    -5156.106,
    -5159.667,
    -5161.637,
    -5162.456,
    -5165.232,
    -5169.625,
    -5174.080,
    -5178.205,
    -5182.012,
    -5184.319,
)

# Coordinated 6.00 m East Auxiliary centerline (`WY_STATIONS` 1:1):
# Preserves exact south port (-5136.207 at Y=-11000.0) and north seam (-5174.800 at Y=-10000.0), while maintaining
# 9.66..9.92 m center spacing from CX_EAST_MAIN across the northern separated segment (1.16..1.42 m physical divider).
CX_EAST_SERVICE = (
    -5136.207,
    -5139.370,
    -5146.120,
    -5146.900,
    -5150.550,
    -5152.450,
    -5152.720,
    -5155.332,
    -5159.705,
    -5164.160,
    -5168.355,
    -5172.352,
    -5174.800,
)

W_WEST_SERVICE = 7.00
W_WEST_MAIN = 11.00
W_EAST_MAIN = 11.00
W_EAST_SERVICE = 6.00

NORTH_BEARINGS = {"ws": 177.84, "wm": 177.84, "em": 357.78, "es": 358.24}

# Unified `F01-TL` (west) + `F01-JM` (east) railway spur level crossing (`~161 m` north of `Y = -10521` Heyi Farm overpass)
# Nearly perpendicular to Nanyuan Rd's `357.8°` axis (`dy/dx = -0.040`, passing East Aux at `-10360.0` and West Aux at `-10357.9`).
RAIL_CROSSING_Y = -10360.0
RAIL_SLOPE_DY_DX = -0.040
F01_BK_GATE_Y0 = -10103.5
F01_BK_GATE_Y1 = -10086.5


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


def east_div_cx(wy: float) -> float:
    """Exact midpoint of the physical East Main-Service divider at Y = wy."""
    em_e = interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN
    es_w = interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE
    return 0.5 * (em_e + es_w)


def east_div_width(wy: float) -> float:
    em_e = interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN
    es_w = interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE
    return max(0.0, es_w - em_e)


def west_div_cx(wy: float) -> float:
    """Exact midpoint of the physical West Main-Service divider at Y = wy."""
    ws_e = interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE
    wm_w = interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN
    return 0.5 * (ws_e + wm_w)


def rail_wy_at_wx(wx: float) -> float:
    """World Y of the `F01-TL` / `F01-JM` railway spur centerline across the full Nanyuan Rd cross-section."""
    es_ref = interp_cx(CX_EAST_SERVICE, RAIL_CROSSING_Y)
    return RAIL_CROSSING_Y + (wx - es_ref) * RAIL_SLOPE_DY_DX


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def _lane_poly_extended(table: tuple[float, ...], width: float, north_bearing_deg: float) -> Polygon:
    rad = math.radians(north_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy < 0:
        ux, uy = -ux, -uy
    dx_n = ux / uy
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


def _build_rail_end_post(root, wx: float, wy: float, rail_white: int, warn_red: int, rail_base: int, sign_blue: int | None = None) -> None:
    """Red-and-white striped warning termination post at the Central BRT guardrail railway crossing opening (`F01-TL-R`)."""
    lx, ly = w2l(wx, wy)
    root.box((lx, ly, 0.05), (0.38, 0.28, 0.10), rail_base)
    n_bands = 6
    z_base = 0.10
    band_h = 0.175
    for bi in range(n_bands):
        z0 = z_base + bi * band_h
        z1 = z0 + band_h
        bmat = warn_red if bi % 2 == 0 else rail_white
        root.cylinder((lx, ly, z0), (lx, ly, z1), 0.062, bmat, segments=10)
    if sign_blue is not None:
        root.cylinder((lx, ly, 1.15), (lx, ly, 1.98), 0.036, rail_white, segments=8)
        root.box((lx, ly, 1.74), (0.42, 0.05, 0.48), sign_blue)
        root.box((lx, ly - 0.032, 1.74), (0.28, 0.01, 0.08), rail_white)


def _build_bw_bollard_cluster(root, wx_c: float, wy_c: float, pad_conc: int, dark_blk: int, rail_white: int) -> None:
    """Black-and-white striped low protective bollard cluster (`黑白条纹防撞矮桩墩` in `F01-TL-R` Central BRT median nose)."""
    cx, cy = w2l(wx_c, wy_c)
    root.box((cx, cy, 0.08), (1.16, 0.92, 0.16), pad_conc)
    for dx_p, dy_p in ((-0.38, -0.26), (0.38, -0.26), (-0.38, 0.26), (0.38, 0.26)):
        px, py = cx + dx_p, cy + dy_p
        for bi in range(5):
            za = 0.16 + bi * 0.13
            zb = za + 0.13
            root.cylinder((px, py, za), (px, py, zb), 0.058, dark_blk if bi % 2 == 0 else rail_white, segments=10)


def _build_arch_guardrail(
    root,
    wx_fn,
    wy_start: float,
    wy_end: float,
    crosswalk_ys: tuple[float, ...],
    rail_white: int,
    rail_base: int,
    paint_gore: int,
    rail_gap_half: float = 5.45,
    fine_zone: bool = False,
):
    panel_len = 3.00
    rail_center_y = rail_wy_at_wx(wx_fn(RAIL_CROSSING_Y))
    rail_s = rail_center_y - rail_gap_half
    rail_n = rail_center_y + rail_gap_half

    # Build exact sub-spans so panels meet `rail_s` and `rail_n` cleanly with ZERO floating gap to `_build_rail_end_post`!
    sub_spans: list[tuple[float, float]] = []
    if wy_start < rail_s < wy_end:
        sub_spans.append((wy_start, rail_s))
        if rail_n < wy_end:
            sub_spans.append((rail_n, wy_end))
    elif wy_start < rail_n < wy_end:
        sub_spans.append((rail_n, wy_end))
    else:
        sub_spans.append((wy_start, wy_end))

    p_global = 0
    for sp_y0, sp_y1 in sub_spans:
        if sp_y1 - sp_y0 < 1.0:
            continue
        n_panels = max(1, int(round((sp_y1 - sp_y0) / panel_len)))
        dy_p = (sp_y1 - sp_y0) / n_panels
        for p_idx in range(n_panels):
            wy0 = sp_y0 + p_idx * dy_p
            wy1 = sp_y0 + (p_idx + 1) * dy_p
            ym_p = 0.5 * (wy0 + wy1)
            p_global += 1
            if any(abs(ym_p - cy) < 3.4 for cy in crosswalk_ys):
                continue
            p0x, p0y = w2l(wx_fn(wy0), wy0)
            p1x, p1y = w2l(wx_fn(wy1), wy1)
            root.box((p0x, p0y, 0.045), (0.34, 0.22, 0.09), rail_base)
            root.cylinder((p0x, p0y, 0.09), (p0x, p0y, 1.06), 0.036, rail_white, segments=8)
            if p_idx == n_panels - 1:
                root.box((p1x, p1y, 0.045), (0.34, 0.22, 0.09), rail_base)
                root.cylinder((p1x, p1y, 0.09), (p1x, p1y, 1.06), 0.036, rail_white, segments=8)
            if p_global % 2 == 0:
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
                if fine_zone and (
                    (wy0 >= -10618.0 and wy1 <= -10515.0)
                    or (wy0 >= -10395.0 and wy1 <= -10325.0)
                    or (wy0 >= -10135.0)
                ):
                    root.cylinder((ax, ay, 0.18), (ax, ay, 0.88), 0.015, rail_white, segments=6)
                    root.cylinder((bx, by, 0.18), (bx, by, 0.88), 0.015, rail_white, segments=6)
                    root.cylinder((ax, ay, 0.88), (mx, my, 0.95), 0.015, rail_white, segments=6)
                    root.cylinder((mx, my, 0.95), (bx, by, 0.88), 0.015, rail_white, segments=6)
                else:
                    root.box((mx, my, 0.56), (0.026, 0.24, 0.74), rail_white)


def build_street(ir, root) -> None:
    rng = Random(300401)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYB_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4c4f54", rough=0.83, kind="asphalt")
    asphalt_brt = mat("AsphaltBRT", "#45494f", rough=0.81, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#53565b", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#7e463e", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414348", rough=0.78, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3e43", rough=0.72, kind="asphalt")
    rail_deck_road = mat("RailCrossingSlab", "#6f6d67", rough=0.78, kind="asphalt")
    rail_joint_road = mat("RailSlabJoint", "#434549", rough=0.76, kind="asphalt")
    rail_groove_road = mat("RailGrooveSteel", "#2a2d32", rough=0.46, metal=0.38, kind="asphalt")
    rail_crown_road = mat("RailCrownSteel", "#767c84", rough=0.34, metal=0.62, kind="asphalt")
    rail_steel_sw = mat("RailSteelSidewalk", "#4b5057", rough=0.40, metal=0.68, kind="metal")
    rail_sleeper_sw = mat("RailSleeperConc", "#7c7972", rough=0.80, kind="stone")
    tar_seam = mat("TarSeam", "#27282a", rough=0.56)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    apron_conc = mat("LotApron", "#77746e", rough=0.85)
    ramp_conc = mat("GateRampConc", "#8e8a82", rough=0.80)
    sidewalk_paver = mat("SidewalkPaver", "#949089", rough=0.78)
    sidewalk_alt = mat("SidewalkAlt", "#8a857d", rough=0.80)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    curb_orange = mat("CurbOrange", "#d9883b", rough=0.66, kind="paint")
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    paint_faded = mat("PaintWhiteFaded", "#bfbcb2", rough=0.68, kind="paint")
    paint_gore = mat("PaintGoreYellow", "#d8a532", rough=0.58, kind="paint")
    warn_red = mat("RailWarnRed", "#c93329", rough=0.42, kind="paint")
    keep_blue = mat("KeepSideBlue", "#1c5dad", rough=0.38, kind="paint")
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

    box_w(-5395.0, -5002.0, -11000.0, -10000.0, -0.36, -0.008, subgrade)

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

    p_em_throat = _gap_poly(
        lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN - 0.3,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE + 0.3,
        [-10742.0, -10638.9, -10587.4, -10566.0],
    )
    p_em_north_slip = _gap_poly(
        lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN - 0.3,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE + 0.3,
        [-10103.5, -10075.8],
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

    # Local access branches: per `BD_009 F01-TL-F/R`, the West sidewalk is continuous across the `Y ≈ -10358` railway spur
    # (no asphalt T-road there; tracks cross the raised West sidewalk directly into the railway spur gate).
    branches = []
    for wy_br in (-10909.0, -10491.5):
        branches.append(_rect_poly(-5358.0, interp_cx(CX_WEST_SERVICE, wy_br) - 2.8, wy_br - 4.0, wy_br + 4.0))
    branches.append(_rect_poly(-5334.0, interp_cx(CX_WEST_SERVICE, -10205.0) - 2.8, -10209.0, -10201.0))
    branches.append(_rect_poly(-5285.0, interp_cx(CX_WEST_SERVICE, -10045.0) - 2.8, -10048.5, -10041.5))
    for wy_ebr in (-10908.8, -10730.0):
        branches.append(_rect_poly(interp_cx(CX_EAST_SERVICE, wy_ebr) + 2.4, -5025.0, wy_ebr - 3.9, wy_ebr + 3.9))

    es_bk_out = interp_cx(CX_EAST_SERVICE, 0.5 * (F01_BK_GATE_Y0 + F01_BK_GATE_Y1)) + 0.5 * W_EAST_SERVICE
    bk_throat = Polygon([
        w2l(es_bk_out - 0.4, F01_BK_GATE_Y0 - 2.2),
        w2l(es_bk_out + 12.6, F01_BK_GATE_Y0 + 0.4),
        w2l(es_bk_out + 12.6, F01_BK_GATE_Y1 - 0.4),
        w2l(es_bk_out - 0.4, F01_BK_GATE_Y1 + 2.2),
    ])
    branches.append(bk_throat)

    main_poly = unary_union([p_wm, p_em]).intersection(tile_clip)
    brt_poly = p_brt.difference(main_poly).intersection(tile_clip)
    serv_poly = unary_union([p_ws, p_es, p_em_throat, p_em_north_slip, p_wm_throat, *branches]).difference(
        unary_union([main_poly, brt_poly])
    ).intersection(tile_clip)
    all_road_poly = unary_union([main_poly, brt_poly, serv_poly]).intersection(tile_clip)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(brt_poly, -0.05, 0.0, asphalt_brt, top_mat=asphalt_brt)
    root.extrude_shapely(serv_poly, -0.05, 0.0, asphalt_service, top_mat=asphalt_service)

    # Differentiated slow-traffic pavement:
    # ONLY the southern & BRT-station commercial frontage (`Y <= -10526`, verified by `BD_004 F01-BR-F`) carries the
    # brick-red bicycle belt; north of the Heyi Farm overpass (`Y > -10520`, verified by `F01-JM` & `F01-BK`), East Aux
    # is natural grey asphalt with a solid white longitudinal slow-lane divider line (`es + 0.85 m`)!
    red_serv = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.40,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE - 0.12,
            [-10586.0, -10566.0, -10526.0],
        ),
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.40,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE - 0.12,
            [-10996.0, -10909.0, -10744.0],
        ),
    ]).intersection(serv_poly)
    root.extrude_shapely(red_serv, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # Full-width embedded `F01-TL` (west) + `F01-JM` (east) railway spur level crossing across ALL carriageways & Central BRT:
    # Flush precast concrete crossing panels (`Z = 0.0018 m`, `kind="asphalt"`) + transverse panel joints (`Z = 0.0022 m`)
    # + standard-gauge (`1.435 m`) dual steel rail flangeway grooves (`Z = 0.0032 m`) & steel rail heads (`Z = 0.0038 m`).
    ws_rl_w = interp_cx(CX_WEST_SERVICE, -10358.0) - 0.5 * W_WEST_SERVICE + 0.05
    es_rl_e = interp_cx(CX_EAST_SERVICE, RAIL_CROSSING_Y) + 0.5 * W_EAST_SERVICE - 0.04
    rail_line_road = LineString([
        w2l(ws_rl_w, rail_wy_at_wx(ws_rl_w)),
        w2l(es_rl_e, rail_wy_at_wx(es_rl_e)),
    ])
    rail_slab_poly = rail_line_road.buffer(1.52, cap_style="flat").intersection(all_road_poly)
    root.extrude_shapely(rail_slab_poly, -0.02, 0.0018, rail_deck_road, top_mat=rail_deck_road)

    # Subtle concrete panel border seams along north/south edges of the precast crossing deck
    for edge_off in (-1.48, 1.48):
        j_line = LineString([
            w2l(ws_rl_w, rail_wy_at_wx(ws_rl_w) + edge_off),
            w2l(es_rl_e, rail_wy_at_wx(es_rl_e) + edge_off),
        ])
        root.extrude_shapely(j_line.buffer(0.055, cap_style="flat").intersection(all_road_poly), 0.0, 0.0023, rail_joint_road, top_mat=rail_joint_road)

    for g_off in (-0.718, 0.718):
        g_line = LineString([
            w2l(ws_rl_w, rail_wy_at_wx(ws_rl_w) + g_off),
            w2l(es_rl_e, rail_wy_at_wx(es_rl_e) + g_off),
        ])
        g_poly = g_line.buffer(0.095, cap_style="flat").intersection(all_road_poly)
        c_poly = g_line.buffer(0.036, cap_style="flat").intersection(all_road_poly)
        root.extrude_shapely(g_poly, 0.0, 0.0032, rail_groove_road, top_mat=rail_groove_road)
        root.extrude_shapely(c_poly, 0.0, 0.0038, rail_crown_road, top_mat=rail_crown_road)

    # 3. Sidewalks & Dividers (`Z = 0.15 m`), with dedicated railway openings in West Divider, Central BRT Median & East Divider!
    wy_rail_wdiv = rail_wy_at_wx(west_div_cx(-10358.0))
    wy_rail_cmed = rail_wy_at_wx(interp_cx(CX_WEST_MAIN, -10358.5) + 0.5 * W_WEST_MAIN + 1.10)
    wy_rail_ediv = rail_wy_at_wx(east_div_cx(-10360.0))

    wdiv_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE + 0.03,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN - 0.03,
            seg_ys,
        )
        for seg_ys in (
            [-11000.0, -10914.5],
            [-10903.5, -10633.0],
            [-10611.0, -10534.5],
            [-10526.5, -10497.0],
            [-10486.0, wy_rail_wdiv - 3.9],
            [wy_rail_wdiv + 3.9, -10211.0],
            [-10199.0, -10186.0],
            [-10163.0, -10051.0],
            [-10039.0, -10000.0],
        )
    ]).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    wdiv_soil = wdiv_curb.buffer(-0.24).intersection(apron_clip)

    cmed_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 0.35,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 1.85,
            seg_ys,
        )
        for seg_ys in (
            [-11000.0, -10915.0],
            [-10903.0, -10665.0],
            [-10485.0, wy_rail_cmed - 5.6],
            [wy_rail_cmed + 5.6, -10212.0],
            [-10198.0, -10000.0],
        )
    ]).difference(main_poly.buffer(0.03)).intersection(tile_clip)
    cmed_soil = cmed_curb.buffer(-0.22).intersection(apron_clip)

    # East Main-Service Divider breaks cleanly for the `Y ≈ -10360` railway spur and the `F01-BK` (`-10104.2 .. -10075.0`) merge opening
    bk_nose_r = 0.5 * max(0.72, east_div_width(-10075.2) - 0.10)
    bk_nose_pt = Point(*w2l(east_div_cx(-10075.0), -10075.0)).buffer(bk_nose_r, quad_segs=10)
    ediv_curb = unary_union([
        *[
            _gap_poly(
                lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.04,
                lambda wy: interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE - 0.04,
                seg_ys,
            )
            for seg_ys in (
                [-11000.0, -10914.5],
                [-10903.5, -10742.5],
                [-10565.5, -10534.5],
                [-10526.5, -10493.5, -10380.0, wy_rail_ediv - 3.9],
                [wy_rail_ediv + 3.9, -10266.4, -10211.0],
                [-10199.0, -10160.0, -10104.2],
                [-10075.0, -10059.5, -10000.0],
            )
        ],
        bk_nose_pt,
    ]).difference(all_road_poly.buffer(0.04)).intersection(tile_clip)
    ediv_soil = ediv_curb.buffer(-0.18).intersection(apron_clip)

    root.extrude_shapely(unary_union([wdiv_curb, cmed_curb, ediv_curb]), -0.01, 0.15, curb_granite, top_mat=curb_granite)
    soil_union = unary_union([g for g in (wdiv_soil, cmed_soil, ediv_soil) if not g.is_empty])
    if not soil_union.is_empty:
        root.extrude_shapely(soil_union, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)

    # Flush concrete crossing pads & exposed steel rails across the West and East Main-Service Divider breaks (strictly outside `all_road_poly`)
    div_rail_zone = rail_line_road.buffer(1.52, cap_style="flat").difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    if not div_rail_zone.is_empty:
        root.extrude_shapely(div_rail_zone, -0.01, 0.024, rail_sleeper_sw, top_mat=rail_sleeper_sw)
        for g_off in (-0.718, 0.718):
            g_div = LineString([
                w2l(ws_rl_w, rail_wy_at_wx(ws_rl_w) + g_off),
                w2l(es_rl_e, rail_wy_at_wx(es_rl_e) + g_off),
            ]).buffer(0.036, cap_style="flat").difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
            if not g_div.is_empty:
                root.extrude_shapely(g_div, 0.020, 0.042, rail_steel_sw, top_mat=rail_steel_sw)

    ys = list(WY_STATIONS)
    wy_rail_ws_edge = rail_wy_at_wx(interp_cx(CX_WEST_SERVICE, -10358.0) - 0.5 * W_WEST_SERVICE)
    wy_rail_es_edge = rail_wy_at_wx(interp_cx(CX_EAST_SERVICE, RAIL_CROSSING_Y) + 0.5 * W_EAST_SERVICE)
    # Pause `Z = 0.15 m` full-height sidewalks across the railway crossing throat (`±3.85 m`) so sloped curb ramps (`路缘坡`)
    # and the flush level rail deck (`Z = 0.028..0.045 m`) connect smoothly without a 15 cm vertical step!
    rail_sw_cut_w = _rect_poly(-5240.0, interp_cx(CX_WEST_SERVICE, -10358.0), wy_rail_ws_edge - 3.85, wy_rail_ws_edge + 3.85)
    rail_sw_cut_e = _rect_poly(interp_cx(CX_EAST_SERVICE, RAIL_CROSSING_Y), -5135.0, wy_rail_es_edge - 3.55, wy_rail_es_edge + 3.55)

    sw_west_full = _gap_poly(
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.8,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 0.05,
        ys,
    ).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    sw_east_full = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 0.05,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 3.85,
        ys,
    ).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)

    sw_west = sw_west_full.difference(rail_sw_cut_w)
    sw_east = sw_east_full.difference(rail_sw_cut_e)
    root.extrude_shapely(sw_west, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)
    root.extrude_shapely(sw_east, -0.01, 0.15, sidewalk_alt, top_mat=sidewalk_alt)

    # Distinctive orange-yellow painted curbstones (`橙黄色路缘石` in `F01-JM-F/R` & `F01-BK-F/R`) along the East sidewalk edge
    # (pausing cleanly across the East railway crossing panels just as seen in `F01-JM-R` foreground!)
    orange_curb = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 0.05,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 0.24,
        [-10520.0, -10493.5, -10380.0, -10266.4, -10160.0, -10059.5, -10000.4],
    ).intersection(sw_east)
    root.extrude_shapely(orange_curb, -0.005, 0.153, curb_orange, top_mat=curb_orange)

    # `F01-JM` sloped concrete driveway apron (`门前斜坡道` at `Y = -10382.5 .. -10375.0`) & white stall box on sidewalk
    es_jm_out = interp_cx(CX_EAST_SERVICE, -10378.8) + 0.5 * W_EAST_SERVICE
    root.prism(
        [
            w2l(es_jm_out + 0.12, -10383.0),
            w2l(es_jm_out + 3.65, -10381.8),
            w2l(es_jm_out + 3.65, -10375.6),
            w2l(es_jm_out + 0.12, -10374.4),
        ],
        0.04,
        0.156,
        ramp_conc,
    )
    es_box_out = interp_cx(CX_EAST_SERVICE, -10388.5) + 0.5 * W_EAST_SERVICE
    for bx0, bx1, by0, by1 in (
        (es_box_out + 0.45, es_box_out + 2.35, -10391.2, -10391.08),
        (es_box_out + 0.45, es_box_out + 2.35, -10386.6, -10386.48),
        (es_box_out + 0.45, es_box_out + 0.57, -10391.2, -10386.48),
        (es_box_out + 2.23, es_box_out + 2.35, -10391.2, -10386.48),
    ):
        quad_w(bx0, bx1, by0, by1, 0.154, paint_white)

    # `F01-TL` (West outer crossing, curb ramps & pedestrian bypass) + `F01-JM` (East sidewalk crossing & curb ramps):
    #   1) Sloped concrete/granite curb ramps (`路缘坡`, `2.15 m` long on North & South flanks) descending smoothly from
    #      the `Z = 0.15 m` West & East sidewalks down to the `Z = 0.032 m` level railway crossing throat!
    sw_e_w = interp_cx(CX_EAST_SERVICE, RAIL_CROSSING_Y) + 0.5 * W_EAST_SERVICE + 0.08
    sw_e_e = sw_e_w + 8.15
    sw_w_e = interp_cx(CX_WEST_SERVICE, -10358.0) - 0.5 * W_WEST_SERVICE - 0.08
    sw_w_w = sw_w_e - 12.60

    # West Sidewalk North & South Sloped Curb Ramps (`西侧道口路缘坡`, `ws_out - 3.80 .. ws_out - 0.08`) & Outer Pedestrian Bypass Apron (`人行绕行`)
    ws_rmp_xm = 0.5 * (sw_w_e - 3.72 + sw_w_e)
    for sgn_rmp in (-1.0, 1.0):
        y_outer = wy_rail_ws_edge + sgn_rmp * 3.85
        y_inner = wy_rail_ws_edge + sgn_rmp * 1.65
        rx_c, ry_0 = w2l(ws_rmp_xm, y_outer)
        _, ry_1 = w2l(ws_rmp_xm, y_inner)
        root.beam((rx_c, ry_0, 0.095), (rx_c, ry_1, 0.022), 3.72, 0.11, ramp_conc)
        # Tactile warning blister strip at the top of each West curb ramp
        quad_w(sw_w_e - 2.45, sw_w_e - 1.15, min(y_outer, y_outer - sgn_rmp * 0.42), max(y_outer, y_outer - sgn_rmp * 0.42), 0.154, tactile_yellow)
        # Granite curb cheek wall along road edge of each sloped ramp
        cx_k, _ = w2l(sw_w_e - 0.10, y_outer)
        root.beam((cx_k, ry_0, 0.105), (cx_k, ry_1, 0.026), 0.20, 0.10, curb_granite)

    # East Sidewalk North & South Sloped Curb Ramps (`F01-JM-R` foreground!)
    es_rmp_xm = 0.5 * (sw_e_w + sw_e_w + 3.75)
    for sgn_rmp in (-1.0, 1.0):
        y_outer = wy_rail_es_edge + sgn_rmp * 3.55
        y_inner = wy_rail_es_edge + sgn_rmp * 1.58
        rx_c, ry_0 = w2l(es_rmp_xm, y_outer)
        _, ry_1 = w2l(es_rmp_xm, y_inner)
        root.beam((rx_c, ry_0, 0.095), (rx_c, ry_1, 0.022), 3.75, 0.11, ramp_conc)
        quad_w(sw_e_w + 1.85, sw_e_w + 2.55, min(y_outer, y_outer - sgn_rmp * 0.40), max(y_outer, y_outer - sgn_rmp * 0.40), 0.154, tactile_yellow)

    #   2) Flush at-grade precast concrete crossing deck (`Z = 0.030 m`), concrete sleeper ties & continuous standard-gauge
    #      (`1.435 m`) 3D steel rails (`Z = 0.048 m` — flush with road rail crowns!) across West & East outer railway corridors
    for r_xa, r_xb in ((sw_e_w, sw_e_e), (sw_w_w, sw_w_e)):
        root.prism(
            [
                w2l(r_xa, rail_wy_at_wx(r_xa) - 1.65),
                w2l(r_xb, rail_wy_at_wx(r_xb) - 1.65),
                w2l(r_xb, rail_wy_at_wx(r_xb) + 1.65),
                w2l(r_xa, rail_wy_at_wx(r_xa) + 1.65),
            ],
            -0.01,
            0.030,
            rail_sleeper_sw,
        )
        # Precast concrete sleeper ties (`轨枕`) every 0.65 m outside the pedestrian crossing mats
        n_ties = max(4, int(abs(r_xb - r_xa) / 0.65))
        for kt in range(n_ties):
            wx_t = r_xa + (kt + 0.5) * ((r_xb - r_xa) / n_ties)
            # Keep the dedicated pedestrian bypass crossing mats smooth & trip-free
            if (sw_w_e - 4.4 <= wx_t <= sw_w_e - 0.3) or (sw_e_w + 0.3 <= wx_t <= sw_e_w + 3.6):
                continue
            wy_t = rail_wy_at_wx(wx_t)
            tx_l, ty_l = w2l(wx_t, wy_t)
            root.box((tx_l, ty_l, 0.022), (0.24, 2.42, 0.030), curb_granite)
        for g_off in (-0.718, 0.718):
            rx0, ry0 = w2l(r_xa, rail_wy_at_wx(r_xa) + g_off)
            rx1, ry1 = w2l(r_xb, rail_wy_at_wx(r_xb) + g_off)
            root.beam((rx0, ry0, 0.042), (rx1, ry1, 0.042), 0.075, 0.036, rail_steel_sw)

    #   3) Dedicated West Outer Pedestrian Bypass & Flush Inter-Rail Crossing Mats (`西侧道口外缘与人行绕行`, `BJ13_F01_01` & `F01-TL-F/R`):
    #      Connects North sidewalk -> outer bypass apron (`ws_out - 5.6 .. ws_out - 0.8`) -> flush anti-slip concrete crossing mats -> South sidewalk!
    west_bypass_apron = Polygon([
        w2l(sw_w_e - 6.20, wy_rail_ws_edge - 6.60),
        w2l(sw_w_e - 3.68, wy_rail_ws_edge - 6.60),
        w2l(sw_w_e - 3.68, wy_rail_ws_edge + 6.60),
        w2l(sw_w_e - 6.20, wy_rail_ws_edge + 6.60),
    ]).difference(all_road_poly.buffer(0.10)).intersection(tile_clip)
    if not west_bypass_apron.is_empty:
        root.extrude_shapely(west_bypass_apron, -0.01, 0.032, sidewalk_paver, top_mat=sidewalk_paver)
    # Three precast concrete pedestrian crossing panels laid flush between & beside the rails on BOTH West & East sidewalks (`F01-TL` & `F01-JM-R`)
    for px_a, px_b in ((sw_w_e - 4.35, sw_w_e - 0.35), (sw_e_w + 0.25, sw_e_w + 3.65)):
        for p_off, p_hw in ((-1.16, 0.34), (0.0, 0.58), (1.16, 0.34)):
            root.prism(
                [
                    w2l(px_a, rail_wy_at_wx(px_a) + p_off - p_hw),
                    w2l(px_b, rail_wy_at_wx(px_b) + p_off - p_hw),
                    w2l(px_b, rail_wy_at_wx(px_b) + p_off + p_hw),
                    w2l(px_a, rail_wy_at_wx(px_a) + p_off + p_hw),
                ],
                0.010,
                0.041,
                ramp_conc,
            )
    # White pedestrian walking guide lines across the West outer pedestrian crossing (`ws_out - 4.25` & `ws_out - 0.95`)
    for x_wg in (sw_w_e - 4.25, sw_w_e - 0.95):
        quad_w(x_wg - 0.06, x_wg + 0.06, rail_wy_at_wx(x_wg) - 1.62, rail_wy_at_wx(x_wg) + 1.62, 0.043, paint_white)

    tactile_east = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 2.05,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 2.38,
        ys,
    ).intersection(sw_east.buffer(-0.20))
    root.extrude_shapely(tactile_east, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    tactile_west = _gap_poly(
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 2.05,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 1.72,
        ys,
    ).intersection(sw_west.buffer(-0.20))
    if not tactile_west.is_empty:
        root.extrude_shapely(tactile_west, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    raw_apron = unary_union([
        _gap_poly(lambda wy: -5385.0, lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.6, ys),
        _gap_poly(lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 3.7, lambda wy: -5004.0, ys),
    ])
    clean_apron = raw_apron.difference(
        unary_union([
            all_road_poly.buffer(0.18),
            sw_west_full.buffer(0.04),
            sw_east_full.buffer(0.04),
            west_bypass_apron.buffer(0.04),
            _rect_poly(sw_w_w, sw_w_e, wy_rail_ws_edge - 2.0, wy_rail_ws_edge + 2.0),
            _rect_poly(sw_e_w, sw_e_e, wy_rail_es_edge - 2.0, wy_rail_es_edge + 2.0),
            wdiv_curb, ediv_curb, cmed_curb,
        ])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Road Wear, Crack Seals, Asphalt Patches & Manhole Covers
    nb_yaw = math.pi * 0.5 + 0.039
    for wx_r, wy_r, s0, s1, sd in ((-5161.64, -10587.4, -135.0, 220.0, 26041), (-5180.40, -10100.0, -70.0, 92.0, 28041)):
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
        wx_p = interp_cx(CX_EAST_MAIN, wy_p) + rng.uniform(-4.8, 4.8)
        pw, pl = rng.uniform(1.1, 2.3), rng.uniform(2.8, 7.6)
        box_w(wx_p - 0.5 * pw, wx_p + 0.5 * pw, wy_p - 0.5 * pl, wy_p + 0.5 * pl, 0.0, 0.0012, asphalt_patch)

    for wx_m, wy_m in (
        (-5160.2, -10574.0), (-5157.8, -10561.5), (-5165.4, -10552.0),
        (-5178.5, -10104.0), (-5170.8, -10093.5), (-5181.2, -10064.0),
    ):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # 5. Calibrated 4-Carriageway, BRT, East & West Slow-Lane White Split Lines (`F01-TL` & `F01-JM`), Yellow Box (`F01-BK`) & Railway Stop Lines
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
        if abs(ym - rail_wy_at_wx(em_c)) > 5.8:
            for off in (-1.83, 1.83):
                quad_w(em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
        if abs(ym - rail_wy_at_wx(wm_c)) > 5.8:
            for off in (-1.83, 1.83):
                quad_w(wm_c + off - 0.075, wm_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)
        if (ym < -10628.0 or ym > -10524.0) and abs(ym - rail_wy_at_wx(0.5 * (wm_c + em_c))) > 6.2:
            quad_w(em_c - 6.10, em_c - 5.94, wy_a, wy_b, 0.0034, paint_gore)
            quad_w(wm_c + 5.94, wm_c + 6.10, wy_a, wy_b, 0.0034, paint_gore)
            brt_mid = 0.5 * (wm_c + 7.6 + em_c - 6.0)
            quad_w(brt_mid - 0.08, brt_mid + 0.08, wy_a, wy_b, 0.0034, paint_gore)

    # Continuous longitudinal edge & motor/bicycle split white lines along East Service (`F01-JM/BK`) AND West Service (`F01-TL`):
    for k_ed in range(100):
        wy0 = -10998.0 + k_ed * 10.0
        wy1 = min(-10000.3, wy0 + 10.0)
        if wy0 >= -10000.5:
            break
        ym = 0.5 * (wy0 + wy1)
        if any(abs(ym - cy) < 5.5 for cy in crosswalk_ys):
            continue
        em_c = interp_cx(CX_EAST_MAIN, ym)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        es_c = interp_cx(CX_EAST_SERVICE, ym)
        ws_c = interp_cx(CX_WEST_SERVICE, ym)
        if abs(ym - rail_wy_at_wx(em_c - 5.30)) > 5.8:
            quad_w(em_c - 5.38, em_c - 5.23, wy0, wy1, 0.0034, paint_white)
        if abs(ym - rail_wy_at_wx(wm_c + 5.30)) > 5.8:
            quad_w(wm_c + 5.23, wm_c + 5.38, wy0, wy1, 0.0034, paint_white)
        if ((ym > -10564.0 and not (-10104.0 <= ym <= -10075.0)) or ym < -10744.0) and abs(ym - rail_wy_at_wx(em_c + 5.30)) > 5.8:
            quad_w(em_c + 5.23, em_c + 5.38, wy0, wy1, 0.0034, paint_white)
        if not (-10633.0 <= ym <= -10611.0) and not (-10186.0 <= ym <= -10163.0) and abs(ym - rail_wy_at_wx(wm_c - 5.30)) > 5.8:
            quad_w(wm_c - 5.38, wm_c - 5.23, wy0, wy1, 0.0034, paint_white)
        # West Service inner curb edge line & motor/bicycle longitudinal white split line (`F01-TL-F` & `F01-TL-R`)
        if not (-10633.0 <= ym <= -10611.0) and not (-10186.0 <= ym <= -10163.0) and abs(ym - rail_wy_at_wx(ws_c)) > 5.4:
            quad_w(ws_c + 3.24, ws_c + 3.37, wy0, wy1, 0.0034, paint_white)
            if not any(abs(ym - wb_y) < 6.0 for wb_y in (-10909.0, -10491.5, -10205.0, -10045.0)):
                quad_w(ws_c - 1.32, ws_c - 1.18, wy0, wy1, 0.0034, paint_faded)
        # East Service inner west white edge line & motor/bicycle longitudinal white split line (`F01-BK` & `F01-JM`)
        if ym > -10520.0 and not (-10104.5 <= ym <= -10075.0) and abs(ym - RAIL_CROSSING_Y) > 5.4:
            quad_w(es_c - 2.90, es_c - 2.77, wy0, wy1, 0.0034, paint_white)
            if not (F01_BK_GATE_Y0 - 2.0 <= ym <= F01_BK_GATE_Y1 + 2.0):
                quad_w(es_c + 0.80, es_c + 0.94, wy0, wy1, 0.0035, paint_white)
        elif (-10585.0 <= ym <= -10526.0) or ym < -10744.0:
            quad_w(es_c + 0.34, es_c + 0.47, wy0 + 0.4, wy1 - 0.4, 0.0034, paint_white)

    # Transverse white stop lines before/after the full-width railway spur crossing (`F01-TL` West Aux/Main & `F01-JM` East Aux/Main)
    for dy_stop in (-4.6, 4.6):
        wy_es_st = rail_wy_at_wx(interp_cx(CX_EAST_SERVICE, RAIL_CROSSING_Y)) + dy_stop
        es_st = interp_cx(CX_EAST_SERVICE, wy_es_st)
        quad_w(es_st - 2.82, es_st + 2.88, wy_es_st - 0.16, wy_es_st + 0.16, 0.0036, paint_white)

        wy_ws_st = rail_wy_at_wx(interp_cx(CX_WEST_SERVICE, -10358.0)) + dy_stop
        ws_st = interp_cx(CX_WEST_SERVICE, wy_ws_st)
        quad_w(ws_st - 3.36, ws_st + 3.32, wy_ws_st - 0.16, wy_ws_st + 0.16, 0.0036, paint_white)

    wy_wm_stop = rail_wy_at_wx(interp_cx(CX_WEST_MAIN, -10358.4)) + 4.8
    wm_st_c = interp_cx(CX_WEST_MAIN, wy_wm_stop)
    quad_w(wm_st_c - 5.28, wm_st_c + 5.28, wy_wm_stop - 0.18, wy_wm_stop + 0.18, 0.0036, paint_white)

    wy_em_stop = rail_wy_at_wx(interp_cx(CX_EAST_MAIN, -10359.6)) - 4.8
    em_st_c = interp_cx(CX_EAST_MAIN, wy_em_stop)
    quad_w(em_st_c - 5.28, em_st_c + 5.28, wy_em_stop - 0.18, wy_em_stop + 0.18, 0.0036, paint_white)

    # Yellow keep-clear / diagonal channelizing markings at the `F01-BK` unit entrance & main-aux merge (`Y = -10103.5 .. -10086.5`)
    es_bk_c = interp_cx(CX_EAST_SERVICE, -10095.0)
    gx0, gx1 = es_bk_c + 0.90, es_bk_c + 2.92
    gy0, gy1 = F01_BK_GATE_Y0 + 0.8, F01_BK_GATE_Y1 - 0.8
    for bx0, bx1, by0, by1 in (
        (gx0, gx1, gy0, gy0 + 0.14),
        (gx0, gx1, gy1 - 0.14, gy1),
        (gx0, gx0 + 0.14, gy0, gy1),
        (gx1 - 0.14, gx1, gy0, gy1),
    ):
        quad_w(bx0, bx1, by0, by1, 0.0035, paint_gore)
    root.prism([w2l(gx0, gy0), w2l(gx0 + 0.14, gy0), w2l(gx1, gy1), w2l(gx1 - 0.14, gy1)], 0.0, 0.0035, paint_gore)
    root.prism([w2l(gx1 - 0.14, gy0), w2l(gx1, gy0), w2l(gx0 + 0.14, gy1), w2l(gx0, gy1)], 0.0, 0.0035, paint_gore)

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

    for gore_tip_y, gore_base_y in ((-10583.5, -10566.2), (-10093.0, -10075.6)):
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

    # Crash barrels ONLY at the southern BRT island & `Y = -10566.6` diverge nose (`S16_axis`!)
    for wx_b, wy_b, rad_b in (
        (east_div_cx(-10566.6), -10566.6, 0.40),
        (-5173.95, -10617.2, 0.38),
    ):
        bx_l, by_l = w2l(wx_b, wy_b)
        for ring_i in range(4):
            z_r0 = ring_i * 0.23
            root.cylinder((bx_l, by_l, z_r0), (bx_l, by_l, z_r0 + 0.21), rad_b, barrel_yellow, segments=14)
            root.cylinder((bx_l, by_l, z_r0 + 0.21), (bx_l, by_l, z_r0 + 0.23), rad_b - 0.03, barrel_black, segments=14)
        root.cylinder((bx_l, by_l, 0.42), (bx_l, by_l, 0.56), rad_b + 0.006, paint_gore, segments=14)

    # 6. Dual-Side White Round-Arch Median Guardrails with Dedicated Wide Railway Opening & End Warning Posts (`F01-TL-F/R`)
    east_rail_fn = lambda wy: interp_cx(CX_EAST_MAIN, wy) - 5.58
    west_rail_fn = lambda wy: interp_cx(CX_WEST_MAIN, wy) + 5.58
    _build_arch_guardrail(root, east_rail_fn, -10997.0, -10001.0, crosswalk_ys, rail_white, rail_base, paint_gore, rail_gap_half=5.45, fine_zone=True)
    _build_arch_guardrail(root, west_rail_fn, -10997.0, -10665.0, crosswalk_ys, rail_white, rail_base, paint_gore, rail_gap_half=5.45, fine_zone=False)
    _build_arch_guardrail(root, west_rail_fn, -10524.0, -10001.0, crosswalk_ys, rail_white, rail_base, paint_gore, rail_gap_half=5.45, fine_zone=True)

    # 4 Red-and-white warning end posts anchored flush to the Central BRT guardrail railway breaks (`rail_gap_half = 5.45 m`)
    for r_fn in (west_rail_fn, east_rail_fn):
        wy_rc = rail_wy_at_wx(r_fn(RAIL_CROSSING_Y))
        _build_rail_end_post(root, r_fn(wy_rc - 5.45), wy_rc - 5.45, rail_white, warn_red, rail_base, sign_blue=keep_blue if r_fn is east_rail_fn else None)
        _build_rail_end_post(root, r_fn(wy_rc + 5.45), wy_rc + 5.45, rail_white, warn_red, rail_base, sign_blue=keep_blue)

    # Red-and-white warning end posts at West Main-Service Divider noses & West crossing outer curb noses (`警示端柱`, `BJ13_F01_01` & `F01-TL-R`)
    for dy_wd in (-3.98, 3.98):
        wy_wd_p = wy_rail_wdiv + dy_wd
        _build_rail_end_post(root, west_div_cx(wy_wd_p), wy_wd_p, rail_white, warn_red, rail_base, sign_blue=None)
    for dy_ws_p in (-3.95, 3.95):
        wy_ws_p = wy_rail_ws_edge + dy_ws_p
        wx_ws_p = interp_cx(CX_WEST_SERVICE, wy_ws_p) - 0.5 * W_WEST_SERVICE - 0.42
        _build_rail_end_post(root, wx_ws_p, wy_ws_p, rail_white, warn_red, rail_base, sign_blue=None)

    # Black-and-white low protective bollard clusters at Central BRT median heads AND East Main-Service Divider heads (`F01-TL-R`!)
    for dy_cl in (-5.85, 5.85):
        wy_cl = wy_rail_cmed + dy_cl
        wx_cl = interp_cx(CX_WEST_MAIN, wy_cl) + 0.5 * W_WEST_MAIN + 1.10
        _build_bw_bollard_cluster(root, wx_cl, wy_cl, curb_granite, barrel_black, rail_white)
    for dy_ecl in (-4.35, 4.35):
        wy_ecl = wy_rail_ediv + dy_ecl
        _build_bw_bollard_cluster(root, east_div_cx(wy_ecl), wy_ecl, curb_granite, barrel_black, rail_white)
