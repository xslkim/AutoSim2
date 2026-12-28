"""Fushi Rd (阜石路 G109) Ground Auxiliary Carriageways, Central Under-Bridge Reserve & Guardrails (`fushi-brt`).

World-aligned metric frame (`ORIGIN = (-18100.0, 1650.0, 0.0)`, `rotation_deg = 0.0`):
  wx = -18100.0 + lx, wy = 1650.0 + ly
  Tile bounds `[-19000, 1000, -18000, 2000]` -> `lx in [-900.0, +100.0]`, `ly in [-650.0, +350.0]`.

Exact 4-Way Multi-Level East Seam at `X = -18000.0` (`BJ06-ports.md`):
  1. `w119983736` (`阜石路东行地面`, south ground carriageway, `Z = 0.0`): `(-18000.0, 1589.441)`, `114.53 deg`,
     `width_m = 12.60`, `left_curb_xy = [-18000.0, 1595.377]`, `right_curb_xy = [-18000.0, 1581.527]`.
  2. `w29422013` (`阜石路东行高架`, `layer=2`, `Z = 8.40 m`): `(-18000.0, 1604.975)`, `114.91 deg`.
  3. `w42372296` (`阜石路西行高架`, `layer=2`, `Z = 8.40 m`): `(-18000.0, 1617.776)`, `294.93 deg`.
  4. `w119983726` (`阜石路西行地面`, north ground carriageway where `W21_axis` `(-18063.0, 1650.6)` stands!, `Z = 0.0`):
     `(-18000.0, 1630.322)`, `294.66 deg`, `width_m = 16.00`,
     `left_curb_xy = [-18000.0, 1614.037]` (under-bridge median reserve curb),
     `right_curb_xy = [-18000.0, 1631.642]` (north red-brick sidewalk curb).

Central Under-Bridge Median Reserve (`Y in [1595.377, 1614.037]` at `X = -18000`, `[1624.5, 1642.8]` at `X = -18063`):
  Holds ALL twin viaduct piers (`双柱墩`) behind raised granite curbs & black steel fence — ZERO piers in any lane!
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-18100.0, 1650.0, 0.0)
TILE_WORLD = sbox(-18999.8, 1000.2, -18000.0, 1999.8)

# Exact OSM polylines for the 4 Fushi Rd ways inside [-18360, -18000]
WB_GROUND_PTS = [
    (-18000.0, 1630.322),
    (-18129.78, 1689.91),
    (-18168.05, 1704.33),
    (-18208.88, 1717.67),
    (-18285.25, 1733.08),
    (-18360.0, 1738.6),
]

EB_GROUND_PTS = [
    (-18360.0, 1704.4),
    (-18289.47, 1698.08),
    (-18231.51, 1686.13),
    (-18172.33, 1668.08),
    (-18000.0, 1589.441),
]

WB_VIADUCT_PTS = [
    (-18000.0, 1617.776),
    (-18113.58, 1670.58),
    (-18158.78, 1687.78),
    (-18204.38, 1703.10),
    (-18267.00, 1717.89),
    (-18360.0, 1730.8),
]

EB_VIADUCT_PTS = [
    (-18360.0, 1718.9),
    (-18268.32, 1706.01),
    (-18206.87, 1691.32),
    (-18162.32, 1677.11),
    (-18118.24, 1659.87),
    (-18000.0, 1604.975),
]


def y_interp(pts: list[tuple[float, float]], wx: float) -> float:
    ordered = sorted(pts, key=lambda p: p[0])
    if wx <= ordered[0][0]:
        return ordered[0][1]
    if wx >= ordered[-1][0]:
        return ordered[-1][1]
    for (x0, y0), (x1, y1) in zip(ordered, ordered[1:]):
        if x0 <= wx <= x1:
            t = (wx - x0) / max(1e-6, x1 - x0)
            return y0 + t * (y1 - y0)
    return ordered[-1][1]


def corridor_band_x(pts: list[tuple[float, float]], v_south: float, v_north: float, cos_end: float) -> Polygon:
    """Build ribbon polygon shifted in Y by perpendicular distances `[v_south, v_north]` (`v > 0` NNE, `v < 0` SSW)."""
    ordered = sorted(pts, key=lambda p: p[0])
    south_edge, north_edge = [], []
    for i, (x, y) in enumerate(ordered):
        if i == len(ordered) - 1 and abs(x - (-18000.0)) < 0.05:
            south_edge.append((x, y + v_south / cos_end))
            north_edge.append((x, y + v_north / cos_end))
            continue
        if i == 0:
            dx, dy = ordered[1][0] - x, ordered[1][1] - y
        elif i == len(ordered) - 1:
            dx, dy = x - ordered[i - 1][0], y - ordered[i - 1][1]
        else:
            dx, dy = ordered[i + 1][0] - ordered[i - 1][0], ordered[i + 1][1] - ordered[i - 1][1]
        ln = math.hypot(dx, dy)
        # Since ordered runs west -> east (dx > 0), NNE unit normal is (-dy/ln, +dx/ln)
        nx, ny = -dy / ln, dx / ln
        south_edge.append((x + v_south * nx, y + v_south * ny))
        north_edge.append((x + v_north * nx, y + v_north * ny))
    return Polygon(south_edge + list(reversed(north_edge)))


def emit_world_poly(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_WORLD) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def emit_world_paint(root, geom, z: float, mat: int, clip_box=TILE_WORLD) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.paint_shapely(translate(c, xoff=-ox, yoff=-oy), z, mat)


def _white_arch_guardrail(root, xs: list[float], v_perp: float, post_mat: int, base_mat: int) -> None:
    """White metal U-arch non-motorized divider guardrail (`隔离栏`, `W21_axis` left foreground!)."""
    ox, oy, _ = ORIGIN
    cos_wb = math.cos(math.radians(294.66 - 270.0))
    pts = [(wx, y_interp(WB_GROUND_PTS, wx) + v_perp / cos_wb) for wx in xs]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.25)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-18998.0 <= px <= -18000.6):
                continue
            sc = root.child((px - ox, py - oy, 0.0), yaw)
            sc.box((0.0, 0.0, 0.03), (0.26, 0.34, 0.06), base_mat)
            sc.box((0.0, 0.0, 0.42), (0.06, 0.06, 0.78), post_mat)
            if bi < nb:
                nx_p = x0 + (bi + 1) / nb * (x1 - x0)
                if nx_p <= -18000.6:
                    sc.box((0.5 * bl, 0.0, 0.76), (bl, 0.04, 0.04), post_mat)
                    sc.box((0.5 * bl, 0.0, 0.16), (bl, 0.04, 0.04), post_mat)
                    for ka in range(6):
                        ax = 0.14 + (ka + 0.5) * ((bl - 0.28) / 6.0)
                        sc.cylinder((ax - 0.10, 0.0, 0.16), (ax - 0.10, 0.0, 0.74), 0.012, post_mat, 6)
                        sc.cylinder((ax + 0.10, 0.0, 0.16), (ax + 0.10, 0.0, 0.74), 0.012, post_mat, 6)
                        sc.box((ax, 0.0, 0.74), (0.22, 0.025, 0.025), post_mat)


def build_street(ir, root) -> None:
    rng = Random(60401)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"FSB_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4a4d53", rough=0.84, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3f45", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#42454b", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#26282a", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("ApronConc", "#8e8b84", rough=0.82)
    median_paver = mat("UnderBridgePaver", "#7d7a74", rough=0.83)
    brick_red = mat("SidewalkRedBrick", "#9b6d63", rough=0.80)
    curb_granite = mat("CurbGranite", "#928f88", rough=0.75)

    paint_white = mat("WhiteLine", "#e2dfd5", rough=0.60, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("GuardrailWhite", "#e9ece8", rough=0.34, metal=0.18, kind="paint")
    fence_black = mat("MedianFenceBlack", "#23262a", rough=0.45, metal=0.45, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    cos_wb = math.cos(math.radians(294.66 - 270.0))   # 0.90880
    cos_eb = math.cos(math.radians(114.53 - 90.0))    # 0.90974

    # 1. Subgrade & District Ground Apron across [-18380, -18000]
    emit_world_poly(root, sbox(-18380.0, 1460.0, -18000.0, 1860.0), -0.32, -0.008, subgrade)
    emit_world_poly(root, sbox(-18360.0, 1480.0, -18000.0, 1840.0), -0.008, 0.145, apron_conc)

    # 2. North Ground Carriageway (`阜石路西行地面 w119983726`, v in [-14.80, +1.20], width 16.0 m)
    wb_road = corridor_band_x(WB_GROUND_PTS, -14.80, 1.20, cos_wb)
    emit_world_poly(root, wb_road, -0.06, 0.0, asphalt)

    # North Sidewalk (`v in [+1.20, +5.80]`, red permeable brick + granite curb + tactile paving, `W21_axis` left!)
    emit_world_poly(root, corridor_band_x(WB_GROUND_PTS, 1.20, 1.48, cos_wb), -0.02, 0.156, curb_granite)
    emit_world_poly(root, corridor_band_x(WB_GROUND_PTS, 1.48, 5.80, cos_wb), -0.02, 0.150, brick_red)
    emit_world_poly(root, corridor_band_x(WB_GROUND_PTS, 3.10, 3.45, cos_wb), 0.148, 0.154, tactile_yel)

    # North Side-Street Mouth (`田村东路` / north residential access branch at `X ~ -18008` in `W21_axis` left-midground, plus `w1146578561` at `-18285`)
    for xb_m in (-18014.0, -18285.25):
        yb_m = y_interp(WB_GROUND_PTS, xb_m)
        br = LineString([(xb_m, yb_m), (xb_m + 6.0, yb_m + 52.0)]).buffer(6.5, cap_style=2)
        emit_world_poly(root, br, -0.05, 0.0, asphalt)

    # 3. South Ground Carriageway (`阜石路东行地面 w119983736`, v in [-7.20, +5.40], width 12.6 m) & South Sidewalk
    eb_road = corridor_band_x(EB_GROUND_PTS, -7.20, 5.40, cos_eb)
    emit_world_poly(root, eb_road, -0.06, 0.0, asphalt)
    emit_world_poly(root, corridor_band_x(EB_GROUND_PTS, -7.48, -7.20, cos_eb), -0.02, 0.156, curb_granite)
    emit_world_poly(root, corridor_band_x(EB_GROUND_PTS, -12.00, -7.48, cos_eb), -0.02, 0.150, brick_red)

    # 4. Central Under-Bridge Raised Median Reserve (`桥下中央分隔带`, strictly between `EB +5.40` and `WB -14.80`)
    north_med_edge = sorted(corridor_band_x(WB_GROUND_PTS, -15.05, -14.80, cos_wb).exterior.coords[:len(WB_GROUND_PTS)], key=lambda p: p[0])
    south_med_edge = sorted(corridor_band_x(EB_GROUND_PTS, 5.40, 5.65, cos_eb).exterior.coords[:len(EB_GROUND_PTS)], key=lambda p: p[0])
    med_poly = Polygon(south_med_edge + list(reversed(north_med_edge)))
    emit_world_poly(root, med_poly, -0.02, 0.180, curb_granite)
    emit_world_poly(root, med_poly.buffer(-0.28), 0.16, 0.190, median_paver)

    # Black steel posts/fence along the under-bridge median reserve edge (`W21_axis` right-center!)
    for wx_f in range(-18240, -18002, 4):
        wy_f = y_interp(WB_GROUND_PTS, float(wx_f)) - 15.10 / cos_wb
        root.box((float(wx_f) - ox, wy_f - oy, 0.62), (0.07, 0.07, 0.90), fence_black)

    # 5. White U-Arch Non-Motorized Bike-Lane Divider Guardrail (`隔离栏`, `v = -3.85 m` from WB_GROUND_PTS, `W21_axis` left!)
    # Notice at X = -18063: Y_osm = 1659.25 -> guardrail Y = 1659.25 - 3.85/0.9088 = 1655.01 (`+4.41 m` left of camera Y=1650.6!)
    _white_arch_guardrail(root, [-18160.0, -18110.0, -18063.0, -18022.0], -3.85, fence_white, fence_black)

    # 6. Westbound & Eastbound Lane Markings, Tire Wear & Crack Seals (`W21_axis`!)
    # Solid white bike-lane line (`v = -3.65`) & median curb line (`v = -14.55`)
    for v_s in (-3.65, -14.55):
        emit_world_paint(root, corridor_band_x(WB_GROUND_PTS, v_s - 0.075, v_s + 0.075, cos_wb), 0.0034, paint_white)

    # Dashed white motor-lane dividers between the 3 westbound lanes (`v = -7.30` and `v = -10.95`, visible under Honda Fit & black sedan!)
    for v_d in (-7.30, -10.95):
        wx_d = -18320.0
        while wx_d < -18004.0:
            seg_pts = [(wx_d, y_interp(WB_GROUND_PTS, wx_d)), (min(-18000.5, wx_d + 3.8), y_interp(WB_GROUND_PTS, min(-18000.5, wx_d + 3.8)))]
            emit_world_paint(root, corridor_band_x(seg_pts, v_d - 0.075, v_d + 0.075, cos_wb), 0.0035, paint_white)
            wx_d += 9.5

    # Eastbound lane lines on south carriageway
    for v_e in (-4.40, 5.15):
        emit_world_paint(root, corridor_band_x(EB_GROUND_PTS, v_e - 0.075, v_e + 0.075, cos_eb), 0.0034, paint_white)

    # Tire-polish tracks & crack seals oriented along local corridor (`-24.66 deg` ESE)
    wb_yaw = math.atan2(1630.322 - 1689.91, -18000.0 - (-18129.78))  # -24.66 deg
    wb_sc = root.child((-18129.78 - ox, 1689.91 - oy, 0.0), wb_yaw)
    worn_tracks(wb_sc, 4.0, 134.0, (-5.5, -9.1, -12.7), asphalt_wear, seed=60402)
    crack_seals(wb_sc, ((35.0, -6.2, 95.0, -5.9), (48.0, -9.8, 112.0, -10.1)), tar_seam, seed=60403)
    for sx_m, sv_m in ((58.0, -5.4), (82.0, -8.8), (105.0, -2.0)):
        iron_cover(wb_sc, sx_m, sv_m, cast_iron, drain_pit)

    for _ in range(14):
        wx_p = rng.uniform(-18220.0, -18006.0)
        wy_p = y_interp(WB_GROUND_PTS, wx_p) - rng.uniform(2.0, 13.5) / cos_wb
        root.box((wx_p - ox, wy_p - oy, 0.0006), (rng.uniform(2.5, 5.8), rng.uniform(1.1, 2.2), 0.0012), asphalt_patch)
