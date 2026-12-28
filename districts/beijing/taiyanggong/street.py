"""Taiyanggong Middle Rd (太阳宫中路) 4-carriageway avenue, median fence & CapitaMall terrace (`taiyanggong`).

Local coordinate frame (`origin = (-1370.8, 6653.1, 0.0)`, `rotation_deg = -38.60`):
  +Y = NE along Taiyanggong Middle Rd (heading 38.60 deg CW from North, matching `TYG_02_axis` 38.64 deg)
  +X = SE (right, toward SE greenbelt, service lane & CapitaMall `w669450403`)
  -X = NW (left, across double-yellow centerline & white arch median fence toward `w297128516`)

Core bounds `lx in [-132.0, +172.0], ly in [-215.0, +306.0]` stay strictly inside tile `[-2, 6]`
(`[-2000, 6000, -1000, 7000]`).
"""
from __future__ import annotations

from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_LX_MIN, _LX_MAX = -132.0, 172.0
_LY_MIN, _LY_MAX = -215.0, 306.0
MALL_TERRACE_Z = 0.65


def build_street(ir, root) -> None:
    rng = Random(60901)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TYG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4b4e54", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltService", "#52555b", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt")
    asphalt_salt = mat("AsphaltWinterDust", "#63625f", rough=0.87, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)
    gutter_conc = mat("GutterConc", "#7d7a74", rough=0.83)
    subgrade = mat("Subgrade", "#413f3b", rough=0.92)
    lot_apron = mat("LotApron", "#74716c", rough=0.85)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)

    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    curb_alt = mat("CurbGraniteAlt", "#7f7c75", rough=0.79)
    sidewalk_lt = mat("SidewalkGraniteLt", "#9b9790", rough=0.76)
    sidewalk_dk = mat("SidewalkGraniteDk", "#88847d", rough=0.79)
    retaining_white = mat("RetainingWallWhite", "#d8d6d0", rough=0.66)
    retaining_cap = mat("RetainingWallCap", "#96938c", rough=0.72)

    white_line = mat("WhiteLine", "#e2dfd6", rough=0.62, kind="paint")
    faded_line = mat("FadedArrow", "#c2bfb6", rough=0.68, kind="paint")
    amber_line = mat("AmberLine", "#d9a22e", rough=0.60, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")

    fence_white = mat("MedianFenceWhite", "#e8eaec", rough=0.34, metal=0.18, kind="paint")
    fence_base = mat("MedianFenceBase", "#626568", rough=0.78)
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

    # 1. Subgrade seal & off-street parcel aprons
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.36, -0.008, subgrade)
    box_xy(21.0, 171.5, -214.0, 102.0, -0.007, 0.145, lot_apron)
    box_xy(21.0, 171.5, 138.0, 305.0, -0.007, 0.145, lot_apron)
    box_xy(-131.5, -22.2, -214.0, 102.0, -0.007, 0.145, lot_apron)
    box_xy(-131.5, -22.2, 138.0, 305.0, -0.007, 0.145, lot_apron)

    # 2. Taiyanggong Middle Rd main carriageways & auxiliary service lanes + Taiyanggong South St crossroad
    # Main dual carriageway: NW SW-bound lx in [-13.6, -3.24], SE NE-bound lx in [-3.24, +7.80]
    box_xy(-13.60, 7.80, -214.5, 305.5, -0.05, 0.0, asphalt)
    # NW & SE auxiliary service lanes (辅路): lx in [-22.20, -15.80] and [+10.20, +17.40]
    box_xy(-22.20, -15.80, -214.5, 305.5, -0.05, 0.0, asphalt_aux)
    box_xy(10.20, 17.40, -214.5, 305.5, -0.05, 0.0, asphalt_aux)
    # Taiyanggong South St (太阳宫南街) orthogonal intersection ahead at ly in [102.0, 138.0]
    box_xy(-131.5, 171.5, 102.0, 138.0, -0.048, 0.0, asphalt)
    # Mall south cross-access driveway at ly in [-102.0, -90.0]
    box_xy(17.40, 171.5, -102.0, -90.0, -0.048, 0.0, asphalt_aux)

    # Winter road salt/dust streak near right curb (visible in TYG_02_axis foreground right!)
    box_xy(5.15, 7.65, -45.0, 96.0, 0.0, 0.0008, asphalt_salt)

    # Shared `beijing_assets.road` worn tire tracks (rotated +90 deg so tracks run along +Y!), crack seals & manholes
    road_along = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_along, -210.0, 302.0, (-6.0, -2.35, 1.25, 5.1, 8.6, 11.9), asphalt_wear, seed=60902)
    worn_tracks(road_along, -205.0, 300.0, (-13.2, 18.8), asphalt_wear, seed=60903)
    crack_seals(
        root,
        (
            (-1.2, -16.0, -0.9, 14.0),
            (2.8, 6.0, 3.1, 34.0),
            (-6.5, -8.0, -6.2, 24.0),
            (13.4, -14.0, 13.6, 22.0),
        ),
        tar_seam,
        seed=60904,
    )
    for _ in range(28):
        px = rng.choice((rng.uniform(-12.8, 7.2), rng.uniform(10.8, 16.8)))
        py = rng.uniform(-195.0, 290.0)
        pw, pl = rng.uniform(0.9, 2.3), rng.uniform(2.8, 9.2)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0010, asphalt_patch)

    for mx, my in ((-1.4, 8.5), (4.6, -5.2), (12.6, 4.0), (-8.4, 19.0), (2.2, 48.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # 3. Roadway paint markings (Z = 0.0034 m)
    # Double yellow centerline at lx = -3.37 and lx = -3.11 (camera at lx = 0.0 is +3.24 m right of center!)
    for y_seg0, y_seg1 in ((-212.0, 97.5), (142.5, 304.0)):
        flat_quad(-3.44, -3.30, y_seg0, y_seg1, 0.0035, amber_line)
        flat_quad(-3.18, -3.04, y_seg0, y_seg1, 0.0035, amber_line)
        # Solid white curb edge lines
        for sx_edge in (-13.38, 7.56):
            flat_quad(sx_edge - 0.07, sx_edge + 0.07, y_seg0, y_seg1, 0.0034, white_line)

    # Dashed white lane dividers on NE-bound (lx = +0.52, +4.16) & SW-bound (lx = -6.75, -10.15) main lanes
    for lx_d in (-10.15, -6.75, 0.52, 4.16):
        for kd in range(54):
            yd = -208.0 + kd * 9.5
            if (yd + 3.8 <= 95.0) or (yd >= 145.0 and yd + 3.8 <= 302.0):
                flat_quad(lx_d - 0.07, lx_d + 0.07, yd, yd + 3.8, 0.0034, white_line)

    # Service-lane parking stall ticks along SE outer curb (`lx in [14.8, 17.25]`, matching parked cars in `TYG_02_facade`!)
    flat_quad(14.72, 14.83, -86.0, 92.0, 0.0034, faded_line)
    for kp in range(28):
        yp = -84.0 + kp * 6.2
        if yp + 6.0 <= 92.0:
            flat_quad(14.80, 17.26, yp - 0.05, yp + 0.05, 0.0034, faded_line)

    # Intersection stop lines & zebra crosswalks at Taiyanggong South St (`ly = 98..102` & `ly = 138..142`)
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

    # 4. White Rounded-Top Beijing Median Guardrail (`lx = -3.24`, prominent on left of `TYG_02_axis`!)
    def build_median_fence(y_start: float, y_end: float, detailed_near: bool) -> None:
        bay_len = 3.0
        n_bays = int((y_end - y_start) // bay_len)
        for bi in range(n_bays):
            yb0 = y_start + bi * bay_len
            yb1 = yb0 + bay_len
            # Heavy cast base & white post
            box_xy(-3.48, -3.00, yb0 - 0.18, yb0 + 0.18, 0.0, 0.075, fence_base)
            box_xy(-3.31, -3.17, yb0 - 0.07, yb0 + 0.07, 0.075, 1.08, fence_white)
            # Top & bottom horizontal rails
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

    # 5. Main-to-Service Planted Divider Islands (`lx in [-15.8, -13.6]` & `lx in [7.8, 10.2]`)
    # Concrete gutters along outer curbs
    for gx_c in (-13.47, 7.67, -15.93, 10.33, 17.27, -22.07):
        box_xy(gx_c - 0.12, gx_c + 0.12, -214.0, 97.5, 0.0, 0.0014, gutter_conc)
        box_xy(gx_c - 0.12, gx_c + 0.12, 142.5, 304.0, 0.0, 0.0014, gutter_conc)

    # Right (SE) greenbelt island with exact foreground gap `ly in [-1.1, +0.7]` seen in `TYG_02_facade`!
    for ry0, ry1 in ((-212.0, -1.1), (0.7, 96.5), (143.5, 303.0)):
        box_xy(7.80, 8.04, ry0, ry1, -0.01, 0.175, curb_granite)
        box_xy(9.96, 10.20, ry0, ry1, -0.01, 0.175, curb_granite)
        box_xy(7.80, 10.20, ry0, ry0 + 0.18, -0.01, 0.175, curb_alt)
        box_xy(7.80, 10.20, ry1 - 0.18, ry1, -0.01, 0.175, curb_alt)
        box_xy(8.04, 9.96, ry0 + 0.18, ry1 - 0.18, -0.01, 0.155, hedge_soil)
    # Paved step-through gap at ly in [-1.1, +0.7]
    box_xy(7.80, 10.20, -1.10, 0.70, -0.01, 0.135, sidewalk_dk)

    # Left (NW) greenbelt island
    for ly0, ly1 in ((-212.0, 96.5), (143.5, 303.0)):
        box_xy(-15.80, -15.56, ly0, ly1, -0.01, 0.175, curb_granite)
        box_xy(-13.84, -13.60, ly0, ly1, -0.01, 0.175, curb_granite)
        box_xy(-15.56, -13.84, ly0 + 0.18, ly1 - 0.18, -0.01, 0.155, hedge_soil)

    # 6. Outer Sidewalks, White Retaining Wall & CapitaMall Raised Promenade (`Z = 0.65 m`)
    # SE outer sidewalk along service lane (`lx in [17.40, 20.10], Z = 0.15 m`)
    for sy0, sy1 in ((-212.0, -102.0), (-90.0, 101.5), (138.5, 303.0)):
        box_xy(17.40, 17.65, sy0, sy1, -0.01, 0.156, curb_granite)
        box_xy(17.65, 20.15, sy0, sy1, -0.01, 0.150, sidewalk_lt)
        flat_quad(18.55, 18.91, sy0 + 0.8, sy1 - 0.8, 0.153, tactile_yel)

    # NW outer sidewalk (`lx in [-27.50, -22.20], Z = 0.15 m`)
    for sy0, sy1 in ((-212.0, 101.5), (138.5, 303.0)):
        box_xy(-22.45, -22.20, sy0, sy1, -0.01, 0.156, curb_granite)
        box_xy(-27.50, -22.45, sy0, sy1, -0.01, 0.150, sidewalk_dk)
        flat_quad(-24.60, -24.24, sy0 + 0.8, sy1 - 0.8, 0.153, tactile_yel)

    # White-painted low retaining planter wall between SE sidewalk and CapitaMall promenade (`TYG_02_facade` right!)
    # Runs `ly in [-86.0, +14.0]` & `[+27.0, +52.0]` at `lx in [19.85, 21.15]`, leaving `ly in [14.0, 27.0]` open for steps!
    for wy0, wy1 in ((-86.0, 14.0), (27.0, 52.0)):
        box_xy(19.85, 20.22, wy0, wy1, 0.14, 0.84, retaining_white)
        box_xy(19.80, 20.28, wy0, wy1, 0.84, 0.90, retaining_cap)
        box_xy(20.22, 21.25, wy0, wy1, 0.14, 0.78, hedge_soil)

    # Granite entry steps leading up to CapitaMall SEPHORA / NW Entrance (`ly in [14.0, 27.0], Z = 0.15 -> 0.65 m`)
    for si in range(4):
        sx0 = 19.65 + si * 0.38
        sz1 = 0.15 + (si + 1) * ((MALL_TERRACE_Z - 0.15) / 4.0)
        box_xy(sx0, 21.40, 14.0, 27.0, 0.14, sz1, sidewalk_lt if si % 2 == 0 else curb_granite)

    # CapitaMall elevated granite forecourt promenade (`lx in [21.25, 28.5], ly in [-88.0, +62.0], Z = 0.65 m`)
    box_xy(21.25, 28.50, -88.0, 62.0, 0.0, MALL_TERRACE_Z - 0.015, subgrade)
    for ci in range(15):
        cy0 = -88.0 + ci * 10.0
        box_xy(21.25, 28.50, cy0, cy0 + 9.96, MALL_TERRACE_Z - 0.015, MALL_TERRACE_Z, sidewalk_lt if ci % 2 == 0 else sidewalk_dk)
