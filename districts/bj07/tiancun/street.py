"""Tiancun Rd (田村路) & Hanhe Rd (旱河路) Divided Arterials, Parking Bands & Continuous Curbs (`tiancun`, BJ07).

BJ07 Upgrades (`tiancun · 100% -> 0.0%` Apron overlap):
  1. Union all `Z = 0.00 m` roadways (`eb_poly` Tiancun Rd Eastbound, `wb_poly` Tiancun Rd Westbound,
     `hanhe_box` Hanhe Rd 4-way corridor, intersection corner fillets, and south residential throat)
     into `road_union`, and subtract `road_union` + continuous curbs + sidewalks + medians from
     `TC_S_ApronStone` (`0.0%` overlap, subgrade strictly at `Z = -0.32 .. -0.030 m`).
  2. Restore continuous granite curbs (`连续路缘`) wrapping smoothly around all four Hanhe Rd intersection
     corners and rounded median bullnoses, plus curbside motor-vehicle parallel parking bands (`停车带`)
     and painted white non-motorized bicycle/e-bike parking corrals (`非机动车停放`) on both sidewalks.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-17700.0, 1960.0, 0.0)
TILE_WORLD = sbox(-18000.0, 1000.2, -17000.2, 2000.0)

TC_EB_PTS = [
    (-18000.0, 1972.833),
    (-17910.59, 1971.80),
    (-17888.66, 1969.79),
    (-17812.24, 1965.85),
    (-17500.00, 1951.06),
    (-17380.00, 1945.38),
]

TC_WB_PTS = [
    (-18000.0, 1980.433),
    (-17918.31, 1981.60),
    (-17891.02, 1981.49),
    (-17781.64, 1977.64),
    (-17733.91, 1972.51),
    (-17604.97, 1966.01),
    (-17380.00, 1955.25),
]


def y_tc(pts: list[tuple[float, float]], wx: float) -> float:
    if wx <= pts[0][0]:
        return pts[0][1]
    if wx >= pts[-1][0]:
        return pts[-1][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= wx <= x1:
            t = (wx - x0) / max(1e-6, x1 - x0)
            return y0 + t * (y1 - y0)
    return pts[-1][1]


def band_tc(pts: list[tuple[float, float]], dy_s: float, dy_n: float) -> Polygon:
    south = [(x, y + dy_s) for x, y in pts]
    north = [(x, y + dy_n) for x, y in reversed(pts)]
    return Polygon(south + north)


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


def _draw_ebike_corral(root, wx_c: float, wy_c: float, yaw: float, length: float, width: float, mat: int) -> None:
    """Crisp painted white sidewalk non-motorized parking corral box (`非机动车停放框`) at Z = 0.153 m."""
    ox, oy, _ = ORIGIN
    sc = root.child((wx_c - ox, wy_c - oy, 0.153), yaw)
    hw, hl = 0.5 * width, 0.5 * length
    t = 0.08
    sc.quad((-hl, -hw, 0.0), (hl, -hw, 0.0), (hl, -hw + t, 0.0), (-hl, -hw + t, 0.0), mat)
    sc.quad((-hl, hw - t, 0.0), (hl, hw - t, 0.0), (hl, hw, 0.0), (-hl, hw, 0.0), mat)
    sc.quad((-hl, -hw, 0.0), (-hl + t, -hw, 0.0), (-hl + t, hw, 0.0), (-hl, hw, 0.0), mat)
    sc.quad((hl - t, -hw, 0.0), (hl, -hw, 0.0), (hl, hw, 0.0), (hl - t, hw, 0.0), mat)
    n_div = max(2, int(round(length / 3.2)))
    for kd in range(1, n_div):
        xd = -hl + kd * (length / n_div)
        sc.quad((xd - 0.035, -hw, 0.0), (xd + 0.035, -hw, 0.0), (xd + 0.035, hw, 0.0), (xd - 0.035, hw, 0.0), mat)


def build_street(ir, root) -> None:
    rng = Random(60501)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TC_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#3c3f45", rough=0.84, kind="asphalt")
    asphalt_sec = mat("AsphaltSec", "#43464d", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#31343a", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#363940", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#8b8881", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#98938b", rough=0.78)
    curb_granite = mat("CurbGranite", "#939089", rough=0.74)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade strictly below Z = -0.02 m across [-18000, -17380] x [1760, 2000]
    emit_world_poly(root, sbox(-18000.0, 1760.0, -17380.0, 2000.0), -0.32, -0.030, subgrade)

    # 2. Union All Z = 0.00 m Divided Carriageways, Hanhe Rd & Junction Fillets FIRST (`road_union`)
    eb_poly = Polygon(
        [(-18000.0, 1964.833), (-17910.59, 1963.80), (-17888.66, 1961.50), (-17812.24, 1957.25), (-17500.0, 1942.46), (-17380.0, 1936.78)]
        + list(reversed([(-18000.0, 1975.433), (-17910.59, 1974.40), (-17888.66, 1971.35), (-17812.24, 1967.40), (-17500.0, 1952.61), (-17380.0, 1946.93)]))
    )
    wb_poly = Polygon(
        [(-18000.0, 1977.833), (-17918.31, 1978.90), (-17891.02, 1978.60), (-17781.64, 1971.30), (-17733.91, 1966.16), (-17604.97, 1959.66), (-17380.0, 1948.90)]
        + list(reversed([(-18000.0, 1988.433), (-17918.31, 1989.60), (-17891.02, 1989.49), (-17781.64, 1985.64), (-17733.91, 1980.51), (-17604.97, 1974.01), (-17380.0, 1963.25)]))
    )

    hanhe_box = Polygon([(-17928.0, 1780.0), (-17874.0, 1780.0), (-17874.0, 2000.0), (-17928.0, 2000.0)])
    # Smooth corner radii at Tiancun Rd x Hanhe Rd & south residential access street (`X = -17695`)
    junc_hanhe_core = sbox(-17934.0, 1956.0, -17868.0, 1993.5)
    south_branch = LineString([(-17695.0, 1953.0), (-17698.0, 1820.0)]).buffer(4.8, cap_style=2)

    tc_main = unary_union([eb_poly, wb_poly])
    sec_roads = unary_union([hanhe_box, junc_hanhe_core, south_branch])
    road_union = unary_union([tc_main, sec_roads])

    # Hanhe Rd & Tiancun Rd Raised Median Islands (`连续路缘`)
    med_full = Polygon(
        [(-18000.0, 1975.433), (-17910.59, 1974.40), (-17888.66, 1971.35), (-17812.24, 1967.40), (-17500.0, 1952.61), (-17380.0, 1946.93)]
        + list(reversed([(-18000.0, 1977.833), (-17918.31, 1978.90), (-17891.02, 1978.60), (-17781.64, 1971.30), (-17733.91, 1966.16), (-17604.97, 1959.66), (-17380.0, 1948.90)]))
    )
    med_polys = []
    for xm0, xm1 in ((-18000.0, -17934.5), (-17867.5, -17382.0)):
        med_polys.append(med_full.intersection(sbox(xm0, 1900.0, xm1, 2000.0)))
    hanhe_meds = [
        sbox(-17903.5, 1785.0, -17896.5, 1954.5),
        sbox(-17903.5, 1993.8, -17897.5, 2000.0),
    ]
    all_medians = unary_union(med_polys + hanhe_meds)

    # Cut medians cleanly out of `road_union` so asphalt and median islands are 100% disjoint!
    road_clean = road_union.difference(all_medians.buffer(0.01))
    emit_world_poly(root, tc_main.difference(all_medians.buffer(0.01)), -0.06, 0.0, asphalt)
    emit_world_poly(root, road_clean.difference(tc_main), -0.06, 0.0, asphalt_sec)

    for mp in med_polys:
        emit_world_poly(root, mp, -0.02, 0.185, curb_granite)
        emit_world_poly(root, mp.buffer(-0.24), 0.16, 0.205, hedge_soil)
    for hm in hanhe_meds:
        emit_world_poly(root, hm, -0.02, 0.185, curb_granite)

    # 3. Continuous Unbroken Outer Granite Curbs (`恢复连续路缘`) & Pedestrian Sidewalks!
    # Generating curb ring directly from `road_clean.buffer(0.32).difference(road_clean)` guarantees a
    # continuous 0.32 m granite curb wrapping smoothly around every straight edge, Hanhe Rd corner & branch throat!
    road_clip_zone = sbox(-17999.95, 1782.0, -17382.0, 1999.95)
    outer_curb_ring = road_clean.buffer(0.32, join_style=1).difference(road_clean).difference(all_medians.buffer(0.05)).intersection(road_clip_zone)
    outer_sw_ring = road_clean.buffer(5.60, join_style=1).difference(road_clean.buffer(0.32, join_style=1)).difference(all_medians.buffer(0.10)).intersection(road_clip_zone)

    emit_world_poly(root, outer_curb_ring, -0.02, 0.158, curb_granite)
    emit_world_poly(root, outer_sw_ring, -0.02, 0.150, sidewalk_paver)

    # Tactile blind-guide strips on both north & south Tiancun Rd sidewalks
    north_tac = band_tc(TC_WB_PTS, 10.20, 10.55).intersection(outer_sw_ring.buffer(-0.4))
    south_tac = band_tc(TC_EB_PTS, -10.55, -10.20).intersection(outer_sw_ring.buffer(-0.4))
    emit_world_poly(root, north_tac, 0.148, 0.154, tactile_yel)
    emit_world_poly(root, south_tac, 0.148, 0.154, tactile_yel)

    # Subtract `road_clean` + `all_medians` + `outer_curb_ring` + `outer_sw_ring` from `TC_S_ApronStone` (`100% -> 0.0%`!)
    carve_out = unary_union([
        road_clean.buffer(0.05),
        all_medians.buffer(0.02),
        outer_curb_ring.buffer(0.01),
        outer_sw_ring.buffer(0.01),
    ])
    parcel_apron = sbox(-18000.0, 1780.0, -17380.0, 2000.0).difference(carve_out)
    emit_world_poly(root, parcel_apron, -0.02, 0.145, apron_stone)

    # 4. Restored Lane Markings, Curbside Motor Parking Bands (`停车带`) & Sidewalk E-Bike Corrals (`非机动车停放`)!
    tc_yaw = math.atan2(1966.01 - 1972.51, -17604.97 - (-17733.91))  # -2.88 deg ESE

    for xs0, xs1 in ((-18000.0, -17935.0), (-17866.0, -17384.0)):
        cb = sbox(xs0, 1900.0, xs1, 2000.0)
        # Westbound (north carriageway): solid median edge, dashed motor divider, solid motor/bike-parking divider (`Y_wb + 4.30`, `W21_facade`!)
        emit_world_paint(root, band_tc(TC_WB_PTS, 4.22, 4.36).intersection(cb), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_WB_PTS, -6.10, -5.96).intersection(cb), 0.0035, paint_white)
        # Eastbound (south carriageway): solid median edge (`Y_eb + 1.25`) & solid motor/parking-band divider (`Y_eb - 4.50`)
        emit_world_paint(root, band_tc(TC_EB_PTS, 1.18, 1.32).intersection(cb), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_EB_PTS, -4.56, -4.42).intersection(cb).difference(south_branch.buffer(1.2)), 0.0035, paint_white)

    wx_d = -17862.0
    while wx_d < -17392.0:
        cb_d = sbox(wx_d, 1900.0, wx_d + 3.6, 2000.0)
        emit_world_paint(root, band_tc(TC_WB_PTS, -0.95, -0.81).intersection(cb_d), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_EB_PTS, -1.55, -1.41).intersection(cb_d), 0.0035, paint_white)
        wx_d += 9.2

    # Curbside Parallel Motor-Vehicle Parking Stalls (`停车带`, 6.0 x 2.35 m white bays along both EB south & WB north outer bands!)
    def paint_parking_band(pts_ref, v_in: float, v_out: float, x_start: float, n_stalls: int) -> None:
        x_end = x_start + n_stalls * 6.0
        cb_p = sbox(x_start, 1900.0, x_end, 2000.0)
        emit_world_paint(root, band_tc(pts_ref, v_in - 0.06, v_in + 0.06).intersection(cb_p), 0.0036, paint_white)
        emit_world_paint(root, band_tc(pts_ref, v_out - 0.06, v_out + 0.06).intersection(cb_p), 0.0036, paint_white)
        for kp in range(n_stalls + 1):
            xp = x_start + kp * 6.0
            yp0 = y_tc(pts_ref, xp) + min(v_in, v_out)
            yp1 = y_tc(pts_ref, xp) + max(v_in, v_out)
            emit_world_paint(root, sbox(xp - 0.06, yp0, xp + 0.06, yp1), 0.0036, paint_white)

    # South carriageway (`eb_poly`) curbside parking bands (`Main` & `Offset` right foreground/midground!)
    paint_parking_band(TC_EB_PTS, -7.75, -5.35, -17846.0, 22)
    paint_parking_band(TC_EB_PTS, -7.75, -5.35, -17682.0, 22)
    # North carriageway (`wb_poly`) curbside parking bands (`Main` & `Offset` left, paused across `W21_facade` delivery e-bike zone `-17665..-17620`!)
    paint_parking_band(TC_WB_PTS, 5.40, 7.75, -17846.0, 26)
    paint_parking_band(TC_WB_PTS, 5.40, 7.75, -17616.0, 16)

    # Painted White Sidewalk Non-Motorized Bicycle / E-Bike Parking Corrals (`非机动车停放框`)!
    # North sidewalk corrals (`W21_facade` foreground right & further east)
    _draw_ebike_corral(root, -17643.0, y_tc(TC_WB_PTS, -17643.0) + 9.25, tc_yaw, 24.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17736.0, y_tc(TC_WB_PTS, -17736.0) + 9.25, tc_yaw, 18.0, 1.65, paint_white)
    # South sidewalk corrals (`Main` & `Offset` right sidewalk!)
    _draw_ebike_corral(root, -17752.0, y_tc(TC_EB_PTS, -17752.0) - 9.25, tc_yaw, 18.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17652.0, y_tc(TC_EB_PTS, -17652.0) - 9.25, tc_yaw, 20.0, 1.65, paint_white)

    # Zebra crosswalks at Hanhe Rd signalized intersection (`X = -17934` & `-17868`)
    for x_zc in (-17934.0, -17868.0):
        y_mid = y_tc(TC_EB_PTS, x_zc) + 4.0
        for ky_z in range(-8, 11):
            root.quad(
                (x_zc - 2.2 - ox, y_mid + ky_z * 1.1 - oy, 0.0036),
                (x_zc + 2.2 - ox, y_mid + ky_z * 1.1 - oy, 0.0036),
                (x_zc + 2.2 - ox, y_mid + ky_z * 1.1 + 0.52 - oy, 0.0036),
                (x_zc - 2.2 - ox, y_mid + ky_z * 1.1 + 0.52 - oy, 0.0036),
                paint_white,
            )

    # Tire wear, tar crack seals & manhole covers
    tc_sc = root.child((-17733.91 - ox, 1972.51 - oy, 0.0), tc_yaw)
    worn_tracks(tc_sc, 5.0, 220.0, (-3.4, 1.6, -11.5, -14.8), asphalt_wear, seed=60502)
    crack_seals(tc_sc, ((35.0, -2.1, 105.0, -1.8), (52.0, 2.8, 124.0, 3.1)), tar_seam, seed=60503)
    for mx_s, my_s in ((58.0, 5.8), (82.0, -2.5), (106.0, 6.1)):
        iron_cover(tc_sc, mx_s, my_s, cast_iron, drain_pit)

    for _ in range(12):
        wx_p = rng.uniform(-17850.0, -17500.0)
        wy_p = y_tc(TC_WB_PTS, wx_p) + rng.uniform(-4.8, 4.2)
        root.box((wx_p - ox, wy_p - oy, 0.0006), (rng.uniform(2.6, 5.6), rng.uniform(1.0, 2.0), 0.0012), asphalt_patch)
