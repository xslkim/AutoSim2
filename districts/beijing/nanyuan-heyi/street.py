"""Nanyuan Road (南苑路) 2020 South Corridor & Y=-11000 4-carriageway north seam (`nanyuan-heyi`).

World / local coordinate frame (`origin = (-5178.3, -11045.2, 0.0)`, `rotation_deg = 0.0`):
  wx = -5178.3 + lx,  wy = -11045.2 + ly
  Tile bounds `bounds_xy_m = [-6000, -12000, -5000, -11000]` ->
    `lx in [-821.7, +178.3]`,  `ly in [-954.8, +45.2]`.

Exact 1:1 Four-Carriageway North Seam at `Y = -11000.0` (`ly = +45.200`), matching F01 `nanyuan-brt`:
  1. `nanyuan-north-west-service` (`w241796385`, SB): center `X = -5188.217`, width `7.00 m` -> `[-5191.717, -5184.717]`, bearing `178.07 deg`
  2. `nanyuan-north-west-main`    (`w241796384`, SB): center `X = -5177.229`, width `11.00 m` -> `[-5182.729, -5171.729]`, bearing `177.84 deg`
  3. `nanyuan-north-east-main`    (`w1302654949`, NB): center `X = -5145.643`, width `11.00 m` -> `[-5151.143, -5140.143]`, bearing `357.79 deg`
  4. `nanyuan-north-east-service` (`w1302654950`, NB): center `X = -5136.207`, width `6.00 m` -> `[-5139.207, -5133.207]`, bearing `358.37 deg`
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -5178.3, -11045.2

# Piecewise-linear world-X centerlines from Y = -11320.0 up to the exact Y = -11000.000 north seam
WY_STATIONS = (-11320.0, -11182.6, -11141.1, -11045.2, -11026.9, -11002.6, -11000.0)

CX_WEST_SERVICE = (-5176.420, -5181.920, -5183.480, -5186.695, -5187.310, -5188.128, -5188.217)
CX_WEST_MAIN    = (-5165.150, -5170.330, -5171.900, -5175.522, -5176.213, -5177.131, -5177.229)
CX_EAST_MAIN    = (-5133.400, -5138.580, -5140.180, -5143.898, -5144.605, -5145.543, -5145.643)
CX_EAST_SERVICE = (-5126.100, -5131.404, -5132.505, -5135.045, -5135.530, -5136.134, -5136.207)

W_WEST_SERVICE = 7.00
W_WEST_MAIN = 11.00
W_EAST_MAIN = 11.00
W_EAST_SERVICE = 6.00


def interp_cx(table: tuple[float, ...], wy: float) -> float:
    if wy <= WY_STATIONS[0]:
        return table[0]
    if wy >= WY_STATIONS[-1]:
        return table[-1]
    for i in range(len(WY_STATIONS) - 1):
        y0, y1 = WY_STATIONS[i], WY_STATIONS[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def ribbon_prism(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_prism(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def build_street(ir, root) -> None:
    rng = Random(260402)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYH_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4d5055", rough=0.83, kind="asphalt")
    asphalt_corridor = mat("AsphaltCorridor", "#484c51", rough=0.82, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#55585d", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#74443c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#424449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#262729", rough=0.56)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    apron_conc = mat("LotApron", "#78756f", rough=0.85)
    plaza_paver0 = mat("PlazaPaver0", "#96928b", rough=0.77)
    plaza_paver1 = mat("PlazaPaver1", "#88847d", rough=0.79)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    curb_dark = mat("CurbDark", "#6e6b66", rough=0.80)
    bollard_stone = mat("BollardGranite", "#9e9b94", rough=0.70, kind="stone")
    hedge_soil = mat("HedgeSoil", "#433a30", rough=0.91)
    paint_white = mat("PaintWhite", "#e2dfd5", rough=0.60, kind="paint")
    paint_faded = mat("PaintWhiteFaded", "#c2bfb5", rough=0.68, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    inox_rail = mat("InoxRail", "#aeb4b9", rough=0.32, metal=0.74, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.90)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa, xb = min(wx0, wx1) - OX, max(wx0, wx1) - OX
        ya, yb = min(wy0, wy1) - OY, max(wy0, wy1) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa, xb = min(wx0, wx1) - OX, max(wx0, wx1) - OX
        ya, yb = min(wy0, wy1) - OY, max(wy0, wy1) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade seal strictly inside [-6000, -12000, -5000, -11000] (wy <= -11000.000!)
    box_w(-5360.0, -5002.0, -11320.0, -11000.0, -0.36, -0.008, subgrade)
    gap_prism(
        root,
        lambda wy: -5350.0,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.8,
        list(WY_STATIONS),
        -0.006,
        0.140,
        apron_conc,
    )
    gap_prism(
        root,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.4,
        lambda wy: -5004.0,
        list(WY_STATIONS),
        -0.006,
        0.140,
        apron_conc,
    )

    # 2. Four Nanyuan Road Carriageways (meeting F01 1:1 at Y = -11000.000!)
    ys = list(WY_STATIONS)
    ribbon_prism(root, lambda wy: interp_cx(CX_WEST_SERVICE, wy), 0.5 * W_WEST_SERVICE, ys, -0.05, 0.0, asphalt_service)
    ribbon_prism(root, lambda wy: interp_cx(CX_WEST_MAIN, wy), 0.5 * W_WEST_MAIN, ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: interp_cx(CX_EAST_MAIN, wy), 0.5 * W_EAST_MAIN, ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: interp_cx(CX_EAST_SERVICE, wy), 0.5 * W_EAST_SERVICE, ys, -0.05, 0.0, asphalt_service)

    # Central BRT / bus corridor asphalt between West Main east curb & East Main west curb
    gap_prism(
        root,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
        lambda wy: interp_cx(CX_EAST_MAIN, wy) - 0.5 * W_EAST_MAIN,
        ys,
        -0.05,
        0.0,
        asphalt_corridor,
    )
    # Reddish iron-oxide bike/crosswalk lane patch at E-W community entrance throat (`S16_facade` mid-left!)
    box_w(-5137.8, -5131.6, -11044.0, -11031.5, -0.04, 0.001, asphalt_bike_red)

    # OSM `trunk_link` slip throats (`w1302654948` near -11015, `w1268297813` near -11128) & E-W branches
    box_w(-5141.0, -5135.5, -11026.5, -11003.0, -0.045, 0.0, asphalt_service)
    box_w(-5141.5, -5132.5, -11141.0, -11117.0, -0.045, 0.0, asphalt_service)
    # E-W Heyi community lane (`wy in [-11041.0, -11032.0]`, visible on left of `S16_facade` between residential & supermarket!)
    box_w(-5132.2, -5020.0, -11041.0, -11032.0, -0.04, 0.0, asphalt_service)
    # Southern Jiahezhuang Rd (`嘉禾庄路 w886109578` West at Y=-11165 & East `w543507272` at Y=-11182)
    box_w(-5345.0, -5175.0, -11170.0, -11156.0, -0.04, 0.0, asphalt_service)
    box_w(-5131.0, -5004.0, -11188.0, -11175.0, -0.04, 0.0, asphalt_service)

    # 3. Curbs, Planted Dividers (`Z = 0.15 m`, exact match at Y = -11000.000!) & Retail Forecourt Plaza
    # West sidewalk
    gap_prism(
        root,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.8,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE,
        ys,
        -0.01,
        0.15,
        plaza_paver1,
    )
    # West main-service divider (`[-5184.717, -5182.729]` at Y = -11000.000!)
    for seg_ys in ([-11320.0, -11173.0], [-11153.0, -11000.0]):
        gap_prism(
            root,
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN,
            seg_ys,
            -0.01,
            0.15,
            curb_granite,
        )
        gap_prism(
            root,
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE + 0.24,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN - 0.24,
            seg_ys,
            0.0,
            0.175,
            hedge_soil,
        )

    # Foreground Raised Median Strip directly behind the two white SB sedans in `S16_facade`!
    # Matches F01's `[-5171.729, -5169.629]` at Y = -11000.000, with recessed storm-drain curb inlet at Y = -11044.2!
    for seg_ys in ([-11320.0, -11058.0], [-11051.0, -11000.0]):
        gap_prism(
            root,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 2.10,
            seg_ys,
            -0.01,
            0.15,
            curb_granite,
        )
        gap_prism(
            root,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 0.22,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 1.88,
            seg_ys,
            0.0,
            0.175,
            hedge_soil,
        )
    # Recessed storm-drain gutter grate in foreground median curb (`S16_facade` lower center-left!)
    box_w(-5170.05, -5169.75, -11045.8, -11044.4, -0.02, 0.04, drain_pit)
    box_w(-5170.02, -5169.80, -11045.7, -11044.5, 0.035, 0.05, cast_iron)

    # East main-service divider (`[-5140.143, -5139.207]` at Y = -11000.000, pausing for trunk_links & lane throat)
    for seg_ys in ([-11320.0, -11143.0], [-11115.0, -11043.0], [-11002.6, -11000.0]):
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN,
            lambda wy: max(interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.85, interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE),
            seg_ys,
            -0.01,
            0.15,
            curb_granite,
        )
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.20,
            lambda wy: max(interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.65, interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE - 0.20),
            seg_ys,
            0.0,
            0.175,
            hedge_soil,
        )

    # East outer sidewalk (`[-5133.207, -5128.807]` at Y = -11000.000!) + Wide Supermarket Forecourt Parking Plaza!
    for seg_ys in ([-11320.0, -11189.0], [-11174.0, -11041.5], [-11031.5, -11000.0]):
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.4,
            seg_ys,
            -0.01,
            0.15,
            plaza_paver0,
        )
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.55,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.90,
            seg_ys,
            0.15,
            0.154,
            tactile_yellow,
        )

    # Wide Granite-Paved Supermarket Forecourt Parking & Bike Plaza (`wx in [-5128.5, -5111.5], wy in [-11096.0, -11041.5]`)
    for k_band in range(11):
        ya = -11096.0 + k_band * 4.95
        yb = min(-11041.5, ya + 4.92)
        box_w(-5128.5, -5111.5, ya, yb, -0.01, 0.15, plaza_paver0 if k_band % 2 == 0 else plaza_paver1)
    # Round granite sphere bollards (`球形挡车石墩`) & stainless pedestrian/bike guardrails along forecourt edge (`S16_facade`!)
    for kb in range(16):
        wy_b = -11088.0 + kb * 2.85
        if -11060.5 <= wy_b <= -11054.5:
            continue  # Open vehicular entrance into supermarket forecourt
        bx_l, by_l = w2l(-5127.8, wy_b)
        root.cylinder((bx_l, by_l, 0.15), (bx_l, by_l, 0.25), 0.18, curb_dark, segments=10)
        root.cylinder((bx_l, by_l, 0.25), (bx_l, by_l, 0.56), 0.22, bollard_stone, segments=12, r2=0.14)
    for ry0, ry1 in ((-11079.0, -11063.0), (-11053.5, -11044.0)):
        rx_l, rya_l = w2l(-5131.3, ry0)
        _, ryb_l = w2l(-5131.3, ry1)
        root.beam((rx_l, rya_l, 0.96), (rx_l, ryb_l, 0.96), 0.04, 0.04, inox_rail)
        root.beam((rx_l, rya_l, 0.34), (rx_l, ryb_l, 0.34), 0.03, 0.03, inox_rail)
        for kp in range(int((ry1 - ry0) / 1.5) + 1):
            yp = rya_l + kp * ((ryb_l - rya_l) / max(1, int((ry1 - ry0) / 1.5)))
            root.cylinder((rx_l, yp, 0.15), (rx_l, yp, 0.98), 0.024, inox_rail, segments=8)

    # 4. Shared `beijing_assets.road` Wear, Crack Seals, Manhole Cover & White Arrow Markings (`S16_facade` foreground!)
    sb_yaw = -math.pi * 0.5 + 0.038
    road_sb = root.child((*w2l(-5175.52, -11045.2), 0.0), sb_yaw)
    worn_tracks(road_sb, -44.0, 140.0, (-3.65, 0.0, 3.65), asphalt_wear, seed=26043)
    crack_seals(
        road_sb,
        (
            (-16.0, -1.5, 22.0, -1.2),
            (-8.0, 2.1, 35.0, 1.8),
            (14.0, -3.2, 58.0, -2.9),
        ),
        tar_seam,
        seed=26044,
    )
    for _ in range(18):
        wy_p = rng.uniform(-11140.0, -11005.0)
        wx_p = interp_cx(CX_WEST_MAIN, wy_p) + rng.uniform(-4.8, 4.8)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.4, wy_p + 2.4, 0.0, 0.0011, asphalt_patch)

    # Foreground manhole cover directly in bottom-center of `S16_facade` (`(-5174.5, -11046.9)`)!
    for wx_m, wy_m in ((-5174.5, -11046.9), (-5172.0, -11036.0), (-5143.5, -11052.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # White solid edge line (`wx ~ -5173.7` / `-5170.2`), dashed lane dividers, & southbound straight-ahead arrow (`S16_facade`!)
    for k_ed in range(16):
        wy0 = -11318.0 + k_ed * 19.8
        wy1 = min(-11000.2, wy0 + 19.8)
        ym = 0.5 * (wy0 + wy1)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        quad_w(wm_c + 1.82 - 0.075, wm_c + 1.82 + 0.075, wy0, wy1, 0.0034, paint_white)
        quad_w(wm_c + 5.28 - 0.075, wm_c + 5.28 + 0.075, wy0, wy1, 0.0034, paint_white)
    for k_seg in range(35):
        wy_a = -11316.0 + k_seg * 9.0
        wy_b = wy_a + 3.8
        if wy_b > -11000.5:
            break
        ym = 0.5 * (wy_a + wy_b)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        em_c = interp_cx(CX_EAST_MAIN, ym)
        quad_w(wm_c - 1.83 - 0.075, wm_c - 1.83 + 0.075, wy_a, wy_b, 0.0034, paint_white)
        for off in (-1.83, 1.83):
            quad_w(em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)

    # Southbound straight-ahead white lane arrow visible right behind the white sedan in `S16_facade` (`(-5172.0, -11044.4)`)!
    ax, ay = -5172.0, -11044.4
    quad_w(ax - 0.14, ax + 0.14, ay - 2.1, ay + 1.8, 0.0036, paint_white)
    root.prism([w2l(ax - 0.52, ay - 1.8), w2l(ax + 0.52, ay - 1.8), w2l(ax, ay - 3.4)], 0.0, 0.0036, paint_white)
