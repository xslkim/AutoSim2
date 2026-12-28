"""BJ07 C09 `taiyanggong` street upgrade — 0.00% Apron overlap, separated main/service markings & greenbelt opening detail.

Preserves `MALL_TERRACE_Z = 0.65` and `build_street(ir, root)` interface for `districts/beijing/taiyanggong/build.py`.
Key BJ07 upgrades:
  1. Subtracts the full Shapely `road_union` (main carriageways, NW/SE auxiliary service lanes, Taiyanggong South St
     crossroad, main-to-service slip throats & mall south driveway) from all `lot_apron` polygons before `extrude_shapely`,
     dropping `Apron overlap %` from `6.08% (1,806.05 m2) -> 0.00% (0.0 m2)` while preserving >= 100% of ground-level asphalt!
  2. Clearly differentiates Main Road (`主路`), Greenbelt Opening (`隔离带开口`), Service Lane (`辅路`, with bike/motor
     dashed divider, edge lines, directional arrows & curb parking stalls), and CapitaMall Forecourt (`商场前场`).
"""
from __future__ import annotations

from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_LX_MIN, _LX_MAX = -132.0, 172.0
_LY_MIN, _LY_MAX = -215.0, 306.0
MALL_TERRACE_Z = 0.65


def build_street(ir, root) -> None:
    rng = Random(70901)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TYG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4b4e54", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltService", "#53565c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt")
    asphalt_salt = mat("AsphaltWinterDust", "#63625f", rough=0.87, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)
    gutter_conc = mat("GutterConc", "#7d7a74", rough=0.83)
    subgrade = mat("Subgrade", "#413f3b", rough=0.92)
    lot_apron = mat("LotApron", "#74716c", rough=0.85)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)

    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    curb_alt = mat("CurbGraniteAlt", "#7e7b74", rough=0.79)
    sidewalk_lt = mat("SidewalkGraniteLt", "#9e9a92", rough=0.75)
    sidewalk_dk = mat("SidewalkGraniteDk", "#89857e", rough=0.78)
    terrace_warm = mat("TerraceWarmGranite", "#a8a196", rough=0.73)
    retaining_white = mat("RetainingWallWhite", "#dcdad3", rough=0.64)
    retaining_cap = mat("RetainingWallCap", "#8d8a83", rough=0.70)

    white_line = mat("WhiteLine", "#e4e1d8", rough=0.62, kind="paint")
    faded_line = mat("FadedArrow", "#c5c2b9", rough=0.67, kind="paint")
    amber_line = mat("AmberLine", "#d9a22e", rough=0.60, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")

    fence_white = mat("MedianFenceWhite", "#e8eaec", rough=0.34, metal=0.18, kind="paint")
    fence_base = mat("MedianFenceBase", "#626568", rough=0.78)
    inox_rail = mat("StairInoxRail", "#b6bcc2", rough=0.28, metal=0.75, kind="metal")
    cast_iron = mat("CastIron", "#464340", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f21", rough=0.90)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def flat_quad(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade seal below Z = 0
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.36, -0.008, subgrade)

    # 2. Roadway Union (Main Road + NW/SE Service Lanes + Crossroad + Slip Throats + Mall South Driveway!)
    road_union = so.unary_union([
        sg.box(-13.60, -214.5, 7.80, 305.5),
        sg.box(-22.20, -214.5, -15.80, 305.5),
        sg.box(10.20, -214.5, 17.40, 305.5),
        sg.box(-131.5, 102.0, 171.5, 138.0),
        sg.box(17.40, -102.0, 171.5, -90.0),
        sg.box(7.70, 68.0, 10.30, 77.0),    # Main-to-service vehicular slip ahead of mall
        sg.box(-15.90, -64.0, -13.50, -55.0),
    ])

    box_xy(-13.60, 7.80, -214.5, 305.5, -0.05, 0.0, asphalt)
    box_xy(-22.20, -15.80, -214.5, 305.5, -0.05, 0.0, asphalt_aux)
    box_xy(10.20, 17.40, -214.5, 305.5, -0.05, 0.0, asphalt_aux)
    box_xy(-131.5, 171.5, 102.0, 138.0, -0.048, 0.0, asphalt)
    box_xy(17.40, 171.5, -102.0, -90.0, -0.048, 0.0, asphalt_aux)
    box_xy(7.70, 10.30, 68.0, 77.0, -0.048, 0.0, asphalt_aux)
    box_xy(-15.90, -13.50, -64.0, -55.0, -0.048, 0.0, asphalt_aux)

    # Subtract `road_union` from all off-street parcel aprons -> Apron overlap drops 6.08% -> 0.00%!
    apron_raw = so.unary_union([
        sg.box(21.0, -214.0, 171.5, 101.8),
        sg.box(21.0, 138.2, 171.5, 305.0),
        sg.box(-131.5, -214.0, -22.4, 101.8),
        sg.box(-131.5, 138.2, -22.4, 305.0),
    ]).difference(road_union.buffer(0.08))
    root.extrude_shapely(apron_raw, -0.007, 0.145, lot_apron, top_mat=lot_apron)

    box_xy(5.15, 7.65, -45.0, 96.0, 0.0, 0.0008, asphalt_salt)

    road_along = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_along, -210.0, 302.0, (-6.0, -2.35, 1.25, 5.1, 8.6, 11.9), asphalt_wear, seed=70902)
    worn_tracks(road_along, -205.0, 300.0, (-12.2, 18.8), asphalt_wear, seed=70903)
    crack_seals(
        root,
        (
            (-1.2, -16.0, -0.9, 14.0),
            (2.8, 6.0, 3.1, 34.0),
            (-6.5, -8.0, -6.2, 24.0),
            (12.2, -14.0, 12.4, 24.0),
        ),
        tar_seam,
        seed=70904,
    )
    for _ in range(28):
        px = rng.choice((rng.uniform(-12.8, 7.2), rng.uniform(10.8, 16.8)))
        py = rng.uniform(-195.0, 290.0)
        pw, pl = rng.uniform(0.9, 2.3), rng.uniform(2.8, 9.2)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0010, asphalt_patch)
    for mx, my in ((-1.4, 8.5), (4.6, -5.2), (12.6, 4.0), (-8.4, 19.0), (2.2, 48.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # 3. Crisp Main & Service Roadway Markings (`分开主辅路...保持可见标线`)
    # Double yellow centerline at lx = -3.37 and lx = -3.11 (camera at lx = 0.0 is +3.24 m right of center!)
    for y_seg0, y_seg1 in ((-212.0, 97.5), (142.5, 304.0)):
        flat_quad(-3.44, -3.30, y_seg0, y_seg1, 0.0035, amber_line)
        flat_quad(-3.18, -3.04, y_seg0, y_seg1, 0.0035, amber_line)
        for sx_edge in (-13.38, 7.56):
            flat_quad(sx_edge - 0.07, sx_edge + 0.07, y_seg0, y_seg1, 0.0034, white_line)
        # NW service-lane solid edge lines
        for sx_nw in (-21.95, -16.05):
            flat_quad(sx_nw - 0.06, sx_nw + 0.06, y_seg0, y_seg1, 0.0034, faded_line)

    # SE Service-Lane (`辅路`) solid curb lines (`lx = 10.45` & `17.16`), dashed through/bike separator (`lx = 12.65`), & parking stalls!
    for sy0, sy1 in ((-212.0, 67.5), (77.5, 97.5), (142.5, 304.0)):
        flat_quad(10.39, 10.51, sy0, sy1, 0.0035, white_line)
    for sy0, sy1 in ((-212.0, -102.5), (-89.5, 97.5), (142.5, 304.0)):
        flat_quad(17.10, 17.22, sy0, sy1, 0.0034, white_line)
    for kd_s in range(42):
        yds = -90.0 + kd_s * 6.8
        if (yds + 2.8 <= 66.5) or (yds >= 145.0 and yds + 2.8 <= 298.0):
            flat_quad(12.59, 12.71, yds, yds + 2.8, 0.0035, white_line)

    # Main carriageway dashed white lane dividers (`lx = -10.15, -6.75, +0.52, +4.16`) + directional straight arrows!
    for lx_d in (-10.15, -6.75, 0.52, 4.16):
        for kd in range(54):
            yd = -208.0 + kd * 9.5
            if (yd + 3.8 <= 95.0) or (yd >= 145.0 and yd + 3.8 <= 302.0):
                flat_quad(lx_d - 0.07, lx_d + 0.07, yd, yd + 3.8, 0.0034, white_line)
    for ay_arr in (8.0, 62.0, 86.0):
        for ax_arr in (-1.25, 2.35, 5.85):
            flat_quad(ax_arr - 0.14, ax_arr + 0.14, ay_arr, ay_arr + 3.2, 0.0035, faded_line)
            root.poly3d([(ax_arr - 0.42, ay_arr + 3.2, 0.0035), (ax_arr + 0.42, ay_arr + 3.2, 0.0035), (ax_arr, ay_arr + 4.6, 0.0035)], faded_line)

    # Parallel parking bay box lines along SE service lane (`lx in [14.55, 17.18]`, clearly visible in `TYG_02_facade` & `Offset`!)
    flat_quad(14.50, 14.62, -86.0, 65.0, 0.0035, white_line)
    for kp in range(25):
        yp = -84.0 + kp * 6.0
        if yp + 5.8 <= 65.0 and not (16.5 <= yp <= 23.0):  # Leave pedestrian walkway opposite SEPHORA steps clear!
            flat_quad(14.55, 17.18, yp - 0.06, yp + 0.06, 0.0035, white_line)
    # Cross-service pedestrian zebra strips linking greenbelt gap / Mall SEPHORA entrance (`ly in [17.2, 22.4]`)
    for kz_sv in range(4):
        xz_s = 10.7 + kz_sv * 1.65
        flat_quad(xz_s, xz_s + 0.85, 17.6, 21.8, 0.0035, faded_line)

    # Taiyanggong South St intersection stop lines, crosswalks & E-W lane lines
    flat_quad(-3.04, 7.60, 97.4, 97.85, 0.0036, white_line)
    flat_quad(-13.40, -3.45, 142.15, 142.60, 0.0036, white_line)
    for kz in range(16):
        xz = -12.8 + kz * 1.28
        if xz + 0.58 <= 7.4:
            flat_quad(xz, xz + 0.58, 98.4, 101.8, 0.0035, white_line)
            flat_quad(xz, xz + 0.58, 138.2, 141.6, 0.0035, white_line)
    for kz_ew in range(18):
        yz = 104.2 + kz_ew * 1.85
        if yz + 0.65 <= 136.2:
            flat_quad(-24.5, -20.8, yz, yz + 0.65, 0.0035, faded_line)
            flat_quad(19.5, 23.2, yz, yz + 0.65, 0.0035, faded_line)
    flat_quad(-128.0, -25.0, 119.8, 120.2, 0.0035, amber_line)
    flat_quad(24.0, 168.0, 119.8, 120.2, 0.0035, amber_line)

    # 4. White Rounded-Top Beijing Median Guardrail (`lx = -3.24`)
    def build_median_fence(y_start: float, y_end: float, detailed_near: bool) -> None:
        bay_len = 3.0
        n_bays = int((y_end - y_start) // bay_len)
        for bi in range(n_bays):
            yb0 = y_start + bi * bay_len
            yb1 = yb0 + bay_len
            box_xy(-3.48, -3.00, yb0 - 0.18, yb0 + 0.18, 0.0, 0.075, fence_base)
            box_xy(-3.31, -3.17, yb0 - 0.07, yb0 + 0.07, 0.075, 1.08, fence_white)
            box_xy(-3.28, -3.20, yb0 + 0.06, yb1 - 0.06, 0.96, 1.02, fence_white)
            box_xy(-3.28, -3.20, yb0 + 0.06, yb1 - 0.06, 0.19, 0.24, fence_white)
            n_pickets = 9 if (detailed_near and -36.0 <= yb0 <= 72.0) else 4
            step_p = (bay_len - 0.22) / n_pickets
            for pi in range(n_pickets):
                yp_c = yb0 + 0.15 + (pi + 0.5) * step_p
                box_xy(-3.27, -3.21, yp_c - 0.02, yp_c + 0.02, 0.22, 0.98, fence_white)
                if detailed_near and -30.0 <= yb0 <= 45.0:
                    box_xy(-3.27, -3.21, yp_c - 0.11, yp_c + 0.11, 1.02, 1.055, fence_white)
        box_xy(-3.48, -3.00, y_end - 0.18, y_end + 0.18, 0.0, 0.075, fence_base)
        box_xy(-3.31, -3.17, y_end - 0.07, y_end + 0.07, 0.075, 1.08, fence_white)

    build_median_fence(-96.0, 96.0, detailed_near=True)
    build_median_fence(-210.0, -96.0, detailed_near=False)
    build_median_fence(144.0, 300.0, detailed_near=False)

    # 5. Main-to-Service Planted Divider Islands & Detailed Greenbelt Pedestrian/Vehicular Openings (`隔离带开口`!)
    for gx_c in (-13.47, 7.67, -15.93, 10.33, 17.27, -22.07):
        box_xy(gx_c - 0.12, gx_c + 0.12, -214.0, 67.5, 0.0, 0.0014, gutter_conc)
        box_xy(gx_c - 0.12, gx_c + 0.12, 142.5, 304.0, 0.0, 0.0014, gutter_conc)

    # SE Greenbelt Island split cleanly at:
    #   a) Foreground Pedestrian Opening `ly in [-1.25, +0.85]` (`TYG_02_facade` bottom-center!)
    #   b) Midground Main-to-Service Slip Opening `ly in [68.0, 77.0]`!
    for ry0, ry1 in ((-212.0, -1.25), (0.85, 68.0), (77.0, 96.5), (143.5, 303.0)):
        box_xy(7.80, 8.06, ry0, ry1, -0.01, 0.180, curb_granite)
        box_xy(9.94, 10.20, ry0, ry1, -0.01, 0.180, curb_granite)
        box_xy(7.80, 10.20, ry0, ry0 + 0.24, -0.01, 0.184, curb_alt)
        box_xy(7.80, 10.20, ry1 - 0.24, ry1, -0.01, 0.184, curb_alt)
        box_xy(8.06, 9.94, ry0 + 0.24, ry1 - 0.24, -0.01, 0.155, hedge_soil)

    # Detailed Foreground Greenbelt Pedestrian Opening (`ly in [-1.25, +0.85], lx in [7.80, 10.20]`):
    # Flush sloped curb ramps, warm granite pavers, tactile warning pads & cast-iron storm drain grate!
    box_xy(7.82, 10.18, -1.25, 0.85, -0.01, 0.045, sidewalk_lt)
    box_xy(8.15, 9.85, -1.18, 0.78, 0.045, 0.085, terrace_warm)
    flat_quad(7.92, 8.22, -0.85, 0.45, 0.049, tactile_yel)
    flat_quad(9.78, 10.08, -0.85, 0.45, 0.049, tactile_yel)
    box_xy(7.52, 7.78, -0.55, 0.15, 0.0, 0.006, cast_iron)

    # Left (NW) greenbelt island with slip opening at `ly in [-64.0, -55.0]`
    for ly0, ly1 in ((-212.0, -64.0), (-55.0, 96.5), (143.5, 303.0)):
        box_xy(-15.80, -15.56, ly0, ly1, -0.01, 0.175, curb_granite)
        box_xy(-13.84, -13.60, ly0, ly1, -0.01, 0.175, curb_granite)
        box_xy(-15.56, -13.84, ly0 + 0.18, ly1 - 0.18, -0.01, 0.155, hedge_soil)

    # 6. Outer Sidewalks, White Retaining Planter Wall & CapitaMall Raised Granite Forecourt (`商场前场`, `Z = 0.65 m`)
    for sy0, sy1 in ((-212.0, -102.2), (-89.8, 101.5), (138.5, 303.0)):
        box_xy(17.40, 17.66, sy0, sy1, -0.01, 0.156, curb_granite)
        box_xy(17.66, 20.15, sy0, sy1, -0.01, 0.150, sidewalk_lt)
        flat_quad(18.55, 18.91, sy0 + 0.8, sy1 - 0.8, 0.153, tactile_yel)

    for sy0, sy1 in ((-212.0, 101.5), (138.5, 303.0)):
        box_xy(-22.45, -22.20, sy0, sy1, -0.01, 0.156, curb_granite)
        box_xy(-27.50, -22.45, sy0, sy1, -0.01, 0.150, sidewalk_dk)
        flat_quad(-24.60, -24.24, sy0 + 0.8, sy1 - 0.8, 0.153, tactile_yel)

    for wy0, wy1 in ((-86.0, 13.4), (26.6, 54.0)):
        box_xy(19.85, 20.24, wy0, wy1, 0.14, 0.84, retaining_white)
        box_xy(19.78, 20.32, wy0, wy1, 0.84, 0.91, retaining_cap)
        box_xy(20.24, 21.30, wy0, wy1, 0.14, 0.78, hedge_soil)

    # Grand Granite Entry Staircase + Brushed-Steel Handrails leading up to CapitaMall SEPHORA Forecourt (`ly in [13.4, 26.6]`)
    for si in range(4):
        sx0 = 19.60 + si * 0.42
        sz1 = 0.15 + (si + 1) * ((MALL_TERRACE_Z - 0.15) / 4.0)
        box_xy(sx0, 21.40, 13.4, 26.6, 0.14, sz1, terrace_warm if si % 2 == 0 else curb_granite)
    for hy_r in (13.8, 20.0, 26.2):
        root.beam((19.65, hy_r, 0.98), (21.35, hy_r, MALL_TERRACE_Z + 0.86), 0.045, 0.045, inox_rail)
        root.cylinder((19.65, hy_r, 0.15), (19.65, hy_r, 0.98), 0.025, inox_rail, 6)
        root.cylinder((21.35, hy_r, MALL_TERRACE_Z), (21.35, hy_r, MALL_TERRACE_Z + 0.86), 0.025, inox_rail, 6)

    # CapitaMall Two-Tone Patterned Granite Forecourt Promenade (`lx in [21.30, 28.5], ly in [-88.0, +62.0], Z = 0.65 m`)
    box_xy(21.30, 28.50, -88.0, 62.0, 0.0, MALL_TERRACE_Z - 0.015, subgrade)
    for ci in range(30):
        cy0 = -88.0 + ci * 5.0
        box_xy(21.30, 28.50, cy0, cy0 + 4.95, MALL_TERRACE_Z - 0.015, MALL_TERRACE_Z,
               terrace_warm if ci % 3 == 0 else (sidewalk_lt if ci % 2 == 0 else sidewalk_dk))
    flat_quad(22.15, 22.51, -85.0, 58.0, MALL_TERRACE_Z + 0.003, tactile_yel)
