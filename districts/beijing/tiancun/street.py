"""Tiancun Rd (田村路) & Hanhe Rd (旱河路) Divided Arterials, X=-18000 Seam & Median Hedge (`tiancun`).

World-aligned metric frame (`ORIGIN = (-17700.0, 1960.0, 0.0)`, `rotation_deg = 0.0`):
  wx = -17700.0 + lx, wy = 1960.0 + ly
  Tile bounds `[-18000, 1000, -17000, 2000]` -> `lx in [-300.0, +700.0]`, `ly in [-960.0, +40.0]`.

Exact West Seam at `X = -18000.0` (`BJ06-ports.md`, separated ~350 m north of Fushi Rd!):
  1. `w1146578560` (`田村路东行`, south carriageway, `Z = 0.0`): `(-18000.0, 1972.833)`, `90.17 deg`,
     `width_m = 10.60`, `left_curb_xy = [-18000.0, 1975.433]`, `right_curb_xy = [-18000.0, 1964.833]`.
  2. `w1412669173` (`田村路西行`, north carriageway, `Z = 0.0`): `(-18000.0, 1980.433)`, `268.94 deg`,
     `width_m = 10.60`, `left_curb_xy = [-18000.0, 1977.833]`, `right_curb_xy = [-18000.0, 1988.433]`.
  3. North Seam at `Y = 2000.0` (`旱河路` 4-way corridor crossing into `[-18, 2]` past Jingliang Plaza):
     `w1121256069` (`-17923.98`), `w1121256068` (`-17911.03`), `w169692406` (`-17891.07`), `w169692399` (`-17878.16`).
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-17700.0, 1960.0, 0.0)
TILE_WORLD = sbox(-18000.0, 1000.2, -17000.2, 2000.0)

# Exact OSM polylines for Tiancun Rd across [-18000, -17380]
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


def build_street(ir, root) -> None:
    rng = Random(60501)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TC_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4b4e54", rough=0.84, kind="asphalt")
    asphalt_sec = mat("AsphaltSec", "#52555b", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d4046", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#43464c", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#27292b", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#8b8881", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#98938b", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e2dfd5", rough=0.60, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade & District Ground Seal across [-18000, -17380] x [1760, 2000]
    emit_world_poly(root, sbox(-18000.0, 1760.0, -17380.0, 2000.0), -0.32, -0.008, subgrade)
    emit_world_poly(root, sbox(-18000.0, 1780.0, -17380.0, 2000.0), -0.008, 0.145, apron_stone)

    # 2. Tiancun Rd (`田村路`) Divided Eastbound & Westbound Carriageways (Z = 0.00 m)
    # Note: At X = -17662.6 (`Ref_W21_facade`, Y = 1963.1):
    #   Y_eb = 1958.76, Y_wb = 1968.92.
    #   Setting WB south curb at `Y_wb - 6.35 = 1962.57` and EB north curb at `Y_eb + 1.55 = 1960.31`
    #   places the 2.26 m planted median hedge at `Y in [1960.31, 1962.57]` — right on the immediate left
    #   of `Ref_W21_facade` (`Y = 1963.1`) without intersecting the camera lens, while matching `X = -18000` ports!
    eb_poly = Polygon(
        [(-18000.0, 1964.833), (-17910.59, 1963.80), (-17888.66, 1961.50), (-17812.24, 1957.25), (-17500.0, 1942.46), (-17380.0, 1936.78)]
        + list(reversed([(-18000.0, 1975.433), (-17910.59, 1974.40), (-17888.66, 1971.35), (-17812.24, 1967.40), (-17500.0, 1952.61), (-17380.0, 1946.93)]))
    )
    wb_poly = Polygon(
        [(-18000.0, 1977.833), (-17918.31, 1978.90), (-17891.02, 1978.60), (-17781.64, 1971.30), (-17733.91, 1966.16), (-17604.97, 1959.66), (-17380.0, 1948.90)]
        + list(reversed([(-18000.0, 1988.433), (-17918.31, 1989.60), (-17891.02, 1989.49), (-17781.64, 1985.64), (-17733.91, 1980.51), (-17604.97, 1974.01), (-17380.0, 1963.25)]))
    )
    emit_world_poly(root, eb_poly, -0.06, 0.0, asphalt)
    emit_world_poly(root, wb_poly, -0.06, 0.0, asphalt)

    # 3. Hanhe Rd (`旱河路`, North-South Divided Arterial + Auxiliary Lanes at X ~ -17926..-17875, crossing Y = 2000.0!)
    hanhe_box = Polygon([(-17928.0, 1780.0), (-17874.0, 1780.0), (-17874.0, 2000.0), (-17928.0, 2000.0)])
    emit_world_poly(root, hanhe_box, -0.06, 0.0, asphalt_sec)
    # Hanhe Rd median islands south (`Y = 1785..1958`) & north (`Y = 1990..2000`) of Tiancun Rd intersection
    emit_world_poly(root, sbox(-17903.5, 1785.0, -17896.5, 1958.0), -0.02, 0.18, curb_granite)
    emit_world_poly(root, sbox(-17903.5, 1991.5, -17897.5, 2000.0), -0.02, 0.18, curb_granite)

    # 4. Central Planted Median Hedge Bed along Tiancun Rd (broken at Hanhe Rd junction `[-17932, -17870]`!)
    med_full = Polygon(
        [(-18000.0, 1975.433), (-17910.59, 1974.40), (-17888.66, 1971.35), (-17812.24, 1967.40), (-17500.0, 1952.61), (-17380.0, 1946.93)]
        + list(reversed([(-18000.0, 1977.833), (-17918.31, 1978.90), (-17891.02, 1978.60), (-17781.64, 1971.30), (-17733.91, 1966.16), (-17604.97, 1959.66), (-17380.0, 1948.90)]))
    )
    for xm0, xm1 in ((-18000.0, -17932.0), (-17868.0, -17382.0)):
        mp = med_full.intersection(sbox(xm0, 1900.0, xm1, 2000.0))
        emit_world_poly(root, mp, -0.02, 0.185, curb_granite)
        emit_world_poly(root, mp.buffer(-0.24), 0.16, 0.205, hedge_soil)

    # 5. North & South Granite Curbs, Sidewalks & Tactile Paving along Tiancun Rd (paused at Hanhe Rd junction)
    north_curb_full = band_tc(TC_WB_PTS, 8.00, 8.28)
    north_sw_full = band_tc(TC_WB_PTS, 8.28, 13.80)
    north_tac_full = band_tc(TC_WB_PTS, 10.20, 10.55)
    south_curb_full = band_tc(TC_EB_PTS, -8.28, -8.00)
    south_sw_full = band_tc(TC_EB_PTS, -13.50, -8.28)
    for xs0, xs1 in ((-18000.0, -17931.0), (-17870.0, -17382.0)):
        cb = sbox(xs0, 1900.0, xs1, 2000.0)
        emit_world_poly(root, north_curb_full.intersection(cb), -0.02, 0.156, curb_granite)
        emit_world_poly(root, north_sw_full.intersection(cb), -0.02, 0.150, sidewalk_paver)
        emit_world_poly(root, north_tac_full.intersection(cb), 0.148, 0.154, tactile_yel)
        emit_world_poly(root, south_curb_full.intersection(cb), -0.02, 0.156, curb_granite)
        emit_world_poly(root, south_sw_full.intersection(cb), -0.02, 0.150, sidewalk_paver)

    # 6. Crisp Solid White Bike-Lane Divider Line (`W21_facade` center diagonal!) & Dashed Motor Lane Lines
    for xs0, xs1 in ((-18000.0, -17932.0), (-17868.0, -17384.0)):
        cb = sbox(xs0, 1900.0, xs1, 2000.0)
        # Solid white motor/bike divider on westbound carriageway (`Y_wb + 4.30`, `W21_facade` center-right!)
        emit_world_paint(root, band_tc(TC_WB_PTS, 4.22, 4.36).intersection(cb), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_WB_PTS, -6.10, -5.96).intersection(cb), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_EB_PTS, -4.56, -4.42).intersection(cb), 0.0035, paint_white)

    wx_d = -17862.0
    while wx_d < -17392.0:
        cb_d = sbox(wx_d, 1900.0, wx_d + 3.6, 2000.0)
        emit_world_paint(root, band_tc(TC_WB_PTS, -0.95, -0.81).intersection(cb_d), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_EB_PTS, -1.35, -1.21).intersection(cb_d), 0.0035, paint_white)
        wx_d += 9.2

    # Zebra crosswalks at Hanhe Rd signalized intersection (`X = -17930` & `-17871`)
    for x_zc in (-17929.5, -17871.5):
        y_mid = y_tc(TC_EB_PTS, x_zc) + 4.0
        for ky_z in range(-8, 11):
            root.quad(
                (x_zc - 2.2 - ox, y_mid + ky_z * 1.1 - oy, 0.0036),
                (x_zc + 2.2 - ox, y_mid + ky_z * 1.1 - oy, 0.0036),
                (x_zc + 2.2 - ox, y_mid + ky_z * 1.1 + 0.52 - oy, 0.0036),
                (x_zc - 2.2 - ox, y_mid + ky_z * 1.1 + 0.52 - oy, 0.0036),
                paint_white,
            )

    # Tire wear, tar crack seals & manhole covers along Tiancun Rd near `W21_facade`
    tc_yaw = math.atan2(1966.01 - 1972.51, -17604.97 - (-17733.91))  # -2.88 deg
    tc_sc = root.child((-17733.91 - ox, 1972.51 - oy, 0.0), tc_yaw)
    worn_tracks(tc_sc, 5.0, 220.0, (-3.4, 1.6, -11.5, -15.2), asphalt_wear, seed=60502)
    crack_seals(tc_sc, ((35.0, -2.1, 105.0, -1.8), (52.0, 2.8, 124.0, 3.1)), tar_seam, seed=60503)
    for mx_s, my_s in ((58.0, 5.8), (82.0, -2.5), (106.0, 6.1)):
        iron_cover(tc_sc, mx_s, my_s, cast_iron, drain_pit)

    for _ in range(14):
        wx_p = rng.uniform(-17850.0, -17500.0)
        wy_p = y_tc(TC_WB_PTS, wx_p) + rng.uniform(-5.0, 6.8)
        root.box((wx_p - ox, wy_p - oy, 0.0006), (rng.uniform(2.6, 5.8), rng.uniform(1.0, 2.2), 0.0012), asphalt_patch)
