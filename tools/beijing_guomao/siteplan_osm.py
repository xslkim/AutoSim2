"""
Clean-Room Beijing Multi-Ring Geospatial Siteplan (`siteplan_osm.py` v5.0 — 399 km² Full 2nd/3rd/4th Ring Closure).

Reads `outputs/beijing_guomao/geo/beijing_tiled_osm.json` (399 `1km x 1km` tiles, `X in [-16km, +5km]`, `Y in [-9km, +10km]`)
and constructs:
  - Complete closed Beijing 2nd Ring Road (`32.7 km`), 3rd Ring Road (`48.3 km`), 4th Ring Road (`65.3 km`),
    20 km Ten-Li Chang'an Avenue, 19 km Central Axis, and major arterial corridors (`RoadAxis`)
  - High-precision `0.02 m` 2D Boolean curbed sidewalks (`+0.145 m`), carriageways, parks & water inside
    the `36 km²` eastern metropolis + all outer Ring-2/3/4 camera precincts (`DETAIL_PRECINCTS`)
  - Fast `3 km x 3 km` sector-partitioned 2D Boolean road networks, Imperial/modern lakes (`北海/什刹海/中南海/玉渊潭/龙潭湖/朝阳公园湖/昆玉河/护城河`),
    and urban parks across the remaining `351 km²`
  - All `~50,000` deduplicated real Beijing OSM building footprints (`HD` custom landmark suppression at >14% overlap)
  - O(1) 2D spatial hash grid for pole/tree reservation across `399 km²`.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

from ir_model import OUT_ROOT

TILE_SIZE_M = 1000.0
HD_BOX = box(-2750.0, -2350.0, 2150.0, 2880.0)
INNER_METROPOLIS_BOX = box(-3020.0, -3020.0, 3020.0, 3020.0)
# Inner 399 km² 2nd-4th Ring bounds (`MID_BOX`), 1,080 km² 5th-Ring bounds (`FIVE_RING_BOX`),
# and Full 2,862 km² 6th-Ring Beijing bounds (`CITY_BOX`, `tx in [-30..22], ty in [-25..28]`)!
MID_BOX = box(-16050.0, -9050.0, 5050.0, 10050.0)
FIVE_RING_BOX = box(-27050.0, -15050.0, 9050.0, 15050.0)
CITY_BOX = box(-30050.0, -25050.0, 23050.0, 29050.0)
SITE_BOX = box(-44000.0, -36000.0, 36000.0, 40000.0)

# Colleague R46 Yizhuang 1.18 km x 1.18 km integrated tile cut box (`+4204.05m, -13107.68m`)
R46_CUT_BOX = box(3646.05, -13675.68, 4822.05, -12499.68)

TONGHUI_RIVER_KNOTS: List[Tuple[float, float]] = [
    (-2850.0, -1085.0),
    (-950.0, -945.0),
    (0.0, -878.0),
    (274.2, -853.1),
    (603.3, -817.9),
    (1050.0, -772.0),
    (4950.0, -455.0),
]


class RoadAxis:
    """Surveyed avenue centerline with piecewise-linear chainage, total kerb half-width, and motor carriageway half-width."""

    def __init__(
        self,
        axis_id: str,
        name_zh: str,
        name_en: str,
        orientation: Tuple[str, str],
        knots: Sequence[Tuple[float, float, float, float]],
        lanes_per_side: int = 3,
        has_center_guardrail: bool = True,
        has_bike_guardrail: bool = True,
        is_outer_ring: bool = False,
    ):
        self.axis_id = axis_id
        self.name_zh = name_zh
        self.name_en = name_en
        self.orientation = orientation
        self.knots = [tuple(map(float, k)) for k in knots]
        self.lanes_per_side = lanes_per_side
        self.has_center_guardrail = has_center_guardrail
        self.has_bike_guardrail = has_bike_guardrail
        self.is_outer_ring = is_outer_ring

        self.s: List[float] = [0.0]
        self.angles: List[float] = []
        for (x0, y0, _, _), (x1, y1, _, _) in zip(self.knots, self.knots[1:]):
            self.s.append(self.s[-1] + math.hypot(x1 - x0, y1 - y0))
            self.angles.append(math.atan2(y1 - y0, x1 - x0))
        self.length = self.s[-1]
        self.line = LineString([(k[0], k[1]) for k in self.knots])

    def kerbs_at(self, s_val: float) -> Tuple[float, float]:
        s_clamped = max(0.0, min(self.length, float(s_val)))
        w = float(np.interp(s_clamped, self.s, [k[2] for k in self.knots]))
        edge = float(np.interp(s_clamped, self.s, [k[3] for k in self.knots]))
        return w, edge

    def angle_at(self, s_val: float) -> float:
        for idx, s_next in enumerate(self.s[1:]):
            if s_val <= s_next or idx == len(self.angles) - 1:
                return self.angles[idx]
        return self.angles[-1]

    def point_at(self, s_val: float, lateral_m: float = 0.0, z_m: float = 0.0) -> Tuple[float, float, float]:
        s_clamped = max(0.0, min(self.length, float(s_val)))
        for idx, (s0, s1) in enumerate(zip(self.s, self.s[1:])):
            if s_clamped <= s1 or idx == len(self.angles) - 1:
                t = (s_clamped - s0) / max(1e-6, s1 - s0)
                x0, y0 = self.knots[idx][:2]
                x1, y1 = self.knots[idx + 1][:2]
                ang = self.angles[idx]
                nx, ny = -math.sin(ang), math.cos(ang)
                return (
                    x0 + (x1 - x0) * t + nx * lateral_m,
                    y0 + (y1 - y0) * t + ny * lateral_m,
                    z_m,
                )
        return (self.knots[-1][0], self.knots[-1][1], z_m)

    def mitre_point(self, idx: int, sign: float, use_motor: bool = False) -> Tuple[float, float]:
        x, y, w, edge = self.knots[idx]
        hw = edge if use_motor else w
        a0 = self.angles[max(0, idx - 1)]
        a1 = self.angles[min(len(self.angles) - 1, idx)]
        d = sign * hw / max(0.5, math.cos(0.5 * (a0 - a1)))
        mid = 0.5 * (a0 + a1)
        return (x - math.sin(mid) * d, y + math.cos(mid) * d)

    def polygon(self, pad_m: float = 0.0) -> Polygon:
        left = []
        right = []
        for idx in range(len(self.knots)):
            x, y, w, _ = self.knots[idx]
            a0 = self.angles[max(0, idx - 1)]
            a1 = self.angles[min(len(self.angles) - 1, idx)]
            d = (w + pad_m) / max(0.5, math.cos(0.5 * (a0 - a1)))
            mid = 0.5 * (a0 + a1)
            left.append((x - math.sin(mid) * d, y + math.cos(mid) * d))
            right.append((x + math.sin(mid) * d, y - math.cos(mid) * d))
        return Polygon(left + list(reversed(right))).buffer(0)

    def non_junction_spans(self, other_axes: Sequence["RoadAxis"], margin_m: float = 4.0) -> List[Tuple[float, float]]:
        other_union = shapely.union_all([ax.polygon(margin_m) for ax in other_axes if ax is not self])
        diff = self.line.difference(other_union)
        spans: List[Tuple[float, float]] = []
        for part in shapely.get_parts(diff):
            if not isinstance(part, LineString) or part.length < 10.0:
                continue
            s0 = self.line.project(Point(part.coords[0]))
            s1 = self.line.project(Point(part.coords[-1]))
            a, b = min(s0, s1), max(s0, s1)
            if b - a >= 10.0:
                spans.append((a, b))
        return sorted(spans)


# =============================================================================
# 1. Core & Eastern Metropolis Surveyed Avenues (v1..v4 exact coordinates preserved!)
# =============================================================================
AX_EAST_3RD_RING = RoadAxis(
    "east_3rd_ring",
    "东三环中路",
    "DONG SANHUAN",
    ("南", "北"),
    [
        (-106.0, -2950.0, 27.5, 19.5),
        (-95.0, -2035.0, 28.5, 20.5),
        (-90.0, -1350.0, 27.5, 19.5),
        (-82.0, -760.0, 28.0, 20.0),
        (-70.0, -385.0, 29.5, 21.0),
        (-68.0, 0.0, 27.5, 19.5),
        (-67.0, 184.0, 27.5, 19.5),
        (-71.0, 520.0, 27.0, 19.0),
        (-74.0, 960.0, 27.0, 19.0),
        (-77.0, 1750.0, 26.5, 18.5),
        (-80.0, 2425.0, 28.0, 20.0),
        (-83.0, 2960.0, 26.5, 18.5),
    ],
    lanes_per_side=4,
)

AX_JIANGUO_AVE = RoadAxis(
    "jianguo_ave",
    "建国门外大街",
    "JIANGUOMENWAI DAJIE",
    ("西", "东"),
    [
        (-2950.0, -372.0, 27.5, 19.5),
        (-2305.0, -374.0, 28.5, 20.5),
        (-1450.0, -378.0, 28.5, 20.5),
        (-600.0, -382.0, 29.0, 21.0),
        (-70.0, -385.0, 31.0, 22.0),
        (300.0, -382.0, 28.5, 20.5),
        (1280.0, -386.0, 28.5, 20.5),
        (2410.0, -398.0, 27.5, 19.5),
        (4880.0, -405.0, 26.0, 18.5),
    ],
    lanes_per_side=4,
)

AX_GUANGHUA_RD = RoadAxis(
    "guanghua_rd", "光华路", "GUANGHUA LU", ("西", "东"),
    [(-1420.0, 168.0, 14.5, 10.5), (-412.0, 174.0, 15.0, 10.8), (-67.0, 184.0, 16.0, 11.5),
     (242.0, 190.0, 15.5, 11.0), (594.0, 196.0, 15.0, 10.8), (1380.0, 206.0, 14.5, 10.5)],
    lanes_per_side=2,
)

AX_JINGHUI_ST = RoadAxis(
    "jinghui_st", "景辉街", "JINGHUI JIE", ("西", "东"),
    [(-620.0, -14.0, 12.5, 8.8), (-412.0, -12.0, 13.0, 9.2), (-68.0, -10.0, 13.5, 9.5),
     (242.0, -12.0, 13.5, 9.5), (594.0, -14.0, 13.0, 9.2), (980.0, -16.0, 12.0, 8.5)],
    lanes_per_side=2, has_center_guardrail=False,
)

AX_JINHE_EAST = RoadAxis(
    "jinhe_east_rd", "金和东路", "JINHE DONGLU", ("南", "北"),
    [(244.0, -382.0, 12.5, 8.8), (242.0, -12.0, 13.0, 9.0), (242.0, 190.0, 13.0, 9.0), (240.0, 520.0, 12.0, 8.5)],
    lanes_per_side=2, has_center_guardrail=False,
)

AX_JINTONG_EAST = RoadAxis(
    "jintong_east_rd", "金桐东路", "JINTONG DONGLU", ("南", "北"),
    [(-414.0, -383.0, 12.0, 8.5), (-412.0, -12.0, 12.5, 8.8), (-412.0, 174.0, 12.5, 8.8), (-412.0, 518.0, 12.5, 8.8), (-415.0, 980.0, 12.0, 8.5)],
    lanes_per_side=2, has_center_guardrail=False,
)

AX_ZHENZHI_RD = RoadAxis(
    "zhenzhi_rd", "针织路", "ZHENZHI LU", ("南", "北"),
    [(594.0, -760.0, 13.0, 9.2), (594.0, -380.0, 13.5, 9.5), (594.0, -14.0, 13.5, 9.5), (594.0, 196.0, 13.5, 9.5), (592.0, 680.0, 13.0, 9.2)],
    lanes_per_side=2,
)

AX_JINGHUA_ST = RoadAxis(
    "jinghua_st", "景华街", "JINGHUA JIE", ("西", "东"),
    [(-752.0, 517.0, 11.5, 8.0), (-412.0, 518.0, 12.0, 8.4), (-71.0, 520.0, 12.5, 8.6), (240.0, 520.0, 12.0, 8.4), (593.0, 520.0, 11.5, 8.0)],
    lanes_per_side=2, has_center_guardrail=False,
)

AX_JINTONG_WEST = RoadAxis(
    "jintong_west_rd", "金桐西路", "JINTONG XILU", ("南", "北"),
    [(-765.0, 172.0, 13.0, 9.0), (-768.0, 520.0, 13.5, 9.2), (-774.0, 1080.0, 13.0, 9.0)],
    lanes_per_side=2, has_center_guardrail=False,
)

AX_ZHAOFENG_ST = RoadAxis(
    "zhaofeng_st", "兆丰街", "ZHAOFENG JIE", ("西", "东"),
    [(-414.0, 704.0, 10.5, 7.5), (-72.0, 706.0, 11.0, 7.8)],
    lanes_per_side=2, has_center_guardrail=False,
)

AX_TONGHUI_NORTH = RoadAxis(
    "tonghui_north_rd", "通惠河北路", "TONGHUIHE BEILU", ("西", "东"),
    [(-2400.0, -1005.0, 16.5, 12.5), (-950.0, -899.0, 16.5, 12.5), (0.0, -832.0, 16.5, 12.5),
     (274.2, -807.1, 16.5, 12.5), (603.3, -771.9, 16.5, 12.5), (1050.0, -726.0, 16.5, 12.5), (2600.0, -592.0, 16.5, 12.5)],
    lanes_per_side=3,
)

AX_EAST_2ND_RING = RoadAxis(
    "east_2nd_ring", "东二环主辅路", "DONG ERHUAN", ("南", "北"),
    [(-2260.0, -4580.0, 26.5, 19.0), (-2260.0, -1250.0, 26.5, 19.0), (-2305.0, -374.0, 27.5, 19.5),
     (-2395.0, 980.0, 27.5, 19.5), (-2445.0, 2420.0, 27.0, 19.0), (-2495.0, 3550.0, 26.5, 18.5), (-2520.0, 4175.0, 26.5, 18.5)],
    lanes_per_side=4,
)

AX_CHAOYANGMENWAI = RoadAxis(
    "chaoyangmenwai_ave", "朝阳门外大街", "CHAOYANGMENWAI DAJIE", ("西", "东"),
    [(-3850.0, 1132.0, 18.5, 13.5), (-2405.0, 1128.0, 19.5, 14.0), (-1055.0, 1085.0, 18.5, 13.5), (-74.0, 960.0, 18.0, 13.0)],
    lanes_per_side=3,
)

AX_DONGDAQIAO_RD = RoadAxis(
    "dongdaqiao_rd", "东大桥路", "DONGDAQIAO LU", ("南", "北"),
    [(-1058.0, -380.0, 16.0, 11.5), (-1055.0, 845.0, 16.5, 12.0), (-1052.0, 1380.0, 16.0, 11.5)],
    lanes_per_side=3,
)

AX_SANLITUN_RD = RoadAxis(
    "sanlitun_rd", "三里屯路", "SANLITUN LU", ("南", "北"),
    [(-634.0, 1680.0, 12.5, 8.8), (-632.0, 2425.0, 13.5, 9.2), (-630.0, 2940.0, 12.5, 8.8)],
    lanes_per_side=2,
)

AX_GONGTI_NORTH = RoadAxis(
    "gongti_north_rd", "工人体育场北路", "GONGTI BEILU", ("西", "东"),
    [(-2445.0, 2420.0, 19.0, 13.5), (-1150.0, 2424.0, 19.5, 14.0), (-632.0, 2426.0, 20.0, 14.2), (-80.0, 2425.0, 19.5, 14.0), (2395.0, 2420.0, 18.0, 13.0)],
    lanes_per_side=3,
)

AX_XI_DAWANG_RD = RoadAxis(
    "xi_dawang_rd", "西大望路", "XI DAWANG LU", ("南", "北"),
    [(1286.0, -4500.0, 17.5, 12.5), (1282.0, -2035.0, 18.0, 13.0), (1280.0, -386.0, 19.5, 14.0), (1276.0, 2420.0, 17.5, 12.5)],
    lanes_per_side=3,
)

AX_GUANGQU_RD = RoadAxis(
    "guangqu_rd", "广渠门外大街", "GUANGQU LU", ("西", "东"),
    [(-2260.0, -2030.0, 19.0, 13.5), (-95.0, -2035.0, 20.5, 14.5), (1282.0, -2036.0, 19.5, 14.0), (4850.0, -2042.0, 19.0, 13.5)],
    lanes_per_side=3,
)

# =============================================================================
# 2. v5.0 Complete Closed 2nd Ring, 3rd Ring, 4th Ring & Grand Beijing Axes!
# =============================================================================
# Ten-Li Chang'an Avenue West Extension (`建国门 -> 王府井 -> 天安门 -> 国家大剧院 -> 西单 -> 复兴门 -> 公主坟 -> 五棵松`)
AX_CHANGAN_BOULEVARD = RoadAxis(
    "changan_ave", "长安街", "CHANG'AN JIE", ("西", "东"),
    [
        (-15950.0, -510.0, 28.0, 20.0),
        (-12825.0, -510.0, 29.0, 21.0),
        (-9300.0, -515.0, 29.5, 21.5),
        (-7350.0, -502.0, 30.0, 22.0),
        (-6228.0, -485.0, 31.0, 23.0),
        (-5570.0, -458.0, 32.0, 24.0),
        (-4150.0, -418.0, 29.5, 21.5),
        (-2950.0, -372.0, 28.0, 20.0),
    ],
    lanes_per_side=5,
    has_center_guardrail=False,  # Custom golden Chang'an guardrail built in beijing_ring_landmarks.py!
    is_outer_ring=True,
)

# Complete Closed 2nd Ring Road (`北二环` + `西二环` + `南二环` joining `东二环`)
AX_NORTH_2ND_RING = RoadAxis(
    "north_2nd_ring", "北二环主辅路", "BEI ERHUAN", ("西", "东"),
    [(-9220.0, 3920.0, 26.0, 18.5), (-7105.0, 4168.0, 26.5, 19.0), (-5705.0, 4192.0, 26.5, 19.0), (-4150.0, 4190.0, 26.5, 19.0), (-2520.0, 4175.0, 26.5, 18.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_WEST_2ND_RING = RoadAxis(
    "west_2nd_ring", "西二环主辅路", "XI ERHUAN", ("南", "北"),
    [(-9340.0, -4580.0, 26.5, 19.0), (-9320.0, -2200.0, 26.5, 19.0), (-9300.0, -515.0, 27.5, 19.5), (-9315.0, 1450.0, 27.0, 19.0), (-9220.0, 3920.0, 26.0, 18.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_SOUTH_2ND_RING = RoadAxis(
    "south_2nd_ring", "南二环主辅路", "NAN ERHUAN", ("西", "东"),
    [(-9340.0, -4580.0, 26.5, 19.0), (-7145.0, -4610.0, 26.5, 19.0), (-5545.0, -4620.0, 26.5, 19.0), (-4258.0, -4605.0, 26.5, 19.0), (-2260.0, -4580.0, 26.5, 19.0)],
    lanes_per_side=4, is_outer_ring=True,
)

# Complete Closed 3rd Ring Road (`东三环南北段` + `北三环` + `西三环` + `南三环`)
AX_EAST_3RD_SOUTH = RoadAxis(
    "east_3rd_south", "东三环南路", "DONG SANHUAN NAN", ("南", "北"),
    [(-95.0, -6180.0, 27.0, 19.0), (-102.0, -4500.0, 27.0, 19.0), (-106.0, -2950.0, 27.5, 19.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_EAST_3RD_NORTH = RoadAxis(
    "east_3rd_north", "东三环北路", "DONG SANHUAN BEI", ("南", "北"),
    [(-83.0, 2960.0, 26.5, 18.5), (-88.0, 4350.0, 27.0, 19.0), (-92.0, 5650.0, 27.5, 19.5), (-520.0, 6280.0, 27.0, 19.0)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_NORTH_3RD_RING = RoadAxis(
    "north_3rd_ring", "北三环主辅路", "BEI SANHUAN", ("西", "东"),
    [(-12750.0, 6150.0, 27.0, 19.0), (-11050.0, 6340.0, 27.5, 19.5), (-8500.0, 6350.0, 27.5, 19.5), (-5700.0, 6345.0, 27.5, 19.5), (-2400.0, 6320.0, 27.0, 19.0), (-520.0, 6280.0, 27.0, 19.0)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_WEST_3RD_RING = RoadAxis(
    "west_3rd_ring", "西三环主辅路", "XI SANHUAN", ("南", "北"),
    [(-12150.0, -6380.0, 27.0, 19.0), (-12680.0, -4970.0, 27.5, 19.5), (-12760.0, -2400.0, 27.5, 19.5), (-12825.0, -510.0, 28.0, 20.0), (-12845.0, 850.0, 28.0, 20.0), (-12850.0, 3200.0, 27.5, 19.5), (-12750.0, 6150.0, 27.0, 19.0)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_SOUTH_3RD_RING = RoadAxis(
    "south_3rd_ring", "南三环主辅路", "NAN SANHUAN", ("西", "东"),
    [(-12150.0, -6380.0, 27.0, 19.0), (-8600.0, -6480.0, 27.5, 19.5), (-5545.0, -6490.0, 27.5, 19.5), (-2400.0, -6360.0, 27.0, 19.0), (-95.0, -6180.0, 27.0, 19.0)],
    lanes_per_side=4, is_outer_ring=True,
)

# Complete Closed 4th Ring Road (`东四环` + `北四环` + `西四环` + `南四环`)
AX_EAST_4TH_RING = RoadAxis(
    "east_4th_ring", "东四环主辅路", "DONG SIHUAN", ("南", "北"),
    [(2380.0, -7850.0, 28.5, 20.5), (2410.0, -2038.0, 28.5, 20.5), (2410.0, -398.0, 29.0, 21.0), (2395.0, 2420.0, 28.5, 20.5), (2280.0, 6200.0, 28.5, 20.5), (2090.0, 8270.0, 28.5, 20.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_NORTH_4TH_RING = RoadAxis(
    "north_4th_ring", "北四环主辅路", "BEI SIHUAN", ("西", "东"),
    [(-15320.0, 8120.0, 28.5, 20.5), (-12550.0, 8340.0, 29.0, 21.0), (-9200.0, 8370.0, 29.0, 21.0), (-5880.0, 8395.0, 29.5, 21.5), (-1200.0, 8380.0, 28.5, 20.5), (2090.0, 8270.0, 28.5, 20.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_WEST_4TH_RING = RoadAxis(
    "west_4th_ring", "西四环主辅路", "XI SIHUAN", ("南", "北"),
    [(-14750.0, -8680.0, 28.5, 20.5), (-15360.0, -5095.0, 28.5, 20.5), (-15420.0, -510.0, 29.0, 21.0), (-15440.0, 3200.0, 28.5, 20.5), (-15320.0, 8120.0, 28.5, 20.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_SOUTH_4TH_RING = RoadAxis(
    "south_4th_ring", "南四环主辅路", "NAN SIHUAN", ("西", "东"),
    [(-14750.0, -8680.0, 28.5, 20.5), (-9800.0, -8850.0, 28.5, 20.5), (-5545.0, -8860.0, 28.5, 20.5), (-1200.0, -8620.0, 28.5, 20.5), (2380.0, -7850.0, 28.5, 20.5)],
    lanes_per_side=4, is_outer_ring=True,
)

# Radial & Landmark Frontage Avenues (`前门大街`, `阜通东大街/望京`, `中关村大街`, `丽泽路`, `北辰西/东路`)
AX_QIANMEN_EAST_AVE = RoadAxis(
    "qianmen_east_ave", "前门东大街", "QIANMEN DONGDAJIE", ("西", "东"),
    [(-5495.0, -1328.0, 22.0, 16.0), (-4150.0, -1322.0, 20.0, 14.5), (-2260.0, -1315.0, 19.0, 13.5)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_CENTRAL_AXIS_SOUTH = RoadAxis(
    "yongdingmen_ave", "永定门内大街", "YONGDINGMEN DAJIE", ("南", "北"),
    [(-5545.0, -8860.0, 22.0, 15.5), (-5545.0, -4620.0, 21.0, 15.0), (-5482.0, -1460.0, 20.0, 14.5), (-5482.0, -1220.0, 20.0, 14.5)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_BEICHEN_WEST = RoadAxis(
    "beichen_west_rd", "北辰西路", "BEICHEN XILU", ("南", "北"),
    [(-6365.0, 6345.0, 19.0, 13.5), (-6365.0, 8395.0, 20.0, 14.5), (-6365.0, 9850.0, 19.0, 13.5)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_BEICHEN_EAST = RoadAxis(
    "beichen_east_rd", "北辰东路", "BEICHEN DONGLU", ("南", "北"),
    [(-5355.0, 6345.0, 19.0, 13.5), (-5355.0, 8395.0, 20.0, 14.5), (-5355.0, 9850.0, 19.0, 13.5)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_FUTONG_EAST_AVE = RoadAxis(
    "futong_east_ave", "阜通东大街", "FUTONG DONGDAJIE", ("西", "东"),
    [(920.0, 8750.0, 21.0, 15.0), (1715.0, 9282.0, 22.0, 16.0), (2450.0, 9770.0, 21.0, 15.0)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_ZHONGGUANCUN_AVE = RoadAxis(
    "zhongguancun_ave", "中关村大街", "ZHONGGUANCUN DAJIE", ("南", "北"),
    [(-12430.0, 3950.0, 22.0, 16.0), (-12435.0, 6340.0, 23.0, 16.5), (-12440.0, 8340.0, 23.0, 16.5), (-12445.0, 9850.0, 21.0, 15.0)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_LIZE_RD = RoadAxis(
    "lize_rd", "丽泽路", "LIZE LU", ("西", "东"),
    [(-15360.0, -5095.0, 21.0, 15.0), (-12680.0, -5095.0, 22.0, 16.0), (-11267.0, -5095.0, 22.0, 16.0), (-9340.0, -4580.0, 20.0, 14.5)],
    lanes_per_side=3, is_outer_ring=True,
)

# =============================================================================
# 3. v6.0 Complete Closed Beijing 5th Ring Road (`五环路 98.6 km`) & 5th-Ring District Arterials!
# =============================================================================
AX_EAST_5TH_RING = RoadAxis(
    "east_5th_ring", "东五环主路", "DONG WUHUAN", ("南", "北"),
    [
        (5568.0, -8650.0, 30.0, 22.0),
        (7380.0, -3150.0, 30.5, 22.5),
        (7210.0, -410.0, 31.0, 23.0),
        (6815.0, 1850.0, 30.5, 22.5),
        (4665.0, 7505.0, 30.0, 22.0),
        (3070.0, 9850.0, 30.5, 22.5),
    ],
    lanes_per_side=4, is_outer_ring=True,
)
AX_NORTH_5TH_RING = RoadAxis(
    "north_5th_ring", "北五环主路", "BEI WUHUAN", ("西", "东"),
    [
        (-18650.0, 9900.0, 30.0, 22.0),
        (-12830.0, 11760.0, 30.5, 22.5),
        (-9250.0, 12270.0, 31.0, 23.0),
        (-5880.0, 12310.0, 31.0, 23.0),
        (-260.0, 11500.0, 30.5, 22.5),
        (3070.0, 9850.0, 30.5, 22.5),
    ],
    lanes_per_side=4, is_outer_ring=True,
)
AX_WEST_5TH_RING = RoadAxis(
    "west_5th_ring", "西五环主路", "XI WUHUAN", ("南", "北"),
    [
        (-20300.0, -7350.0, 29.5, 21.5),
        (-19640.0, -6680.0, 29.5, 21.5),
        (-21120.0, -3950.0, 30.0, 22.0),
        (-21590.0, -2950.0, 30.0, 22.0),
        (-21460.0, -480.0, 30.5, 22.5),
        (-21390.0, 1720.0, 30.5, 22.5),
        (-20740.0, 6770.0, 30.0, 22.0),
        (-18650.0, 9900.0, 30.0, 22.0),
    ],
    lanes_per_side=4, is_outer_ring=True,
)
AX_SOUTH_5TH_RING = RoadAxis(
    "south_5th_ring", "南五环主路", "NAN WUHUAN", ("西", "东"),
    [
        (-20300.0, -7350.0, 29.5, 21.5),
        (-16800.0, -12465.0, 30.0, 22.0),
        (-16180.0, -14690.0, 30.0, 22.0),
        (-9750.0, -14880.0, 30.5, 22.5),
        (-5545.0, -14960.0, 30.5, 22.5),
        (-3250.0, -14860.0, 30.0, 22.0),
        (1680.0, -11200.0, 30.5, 22.5),
        (5568.0, -8650.0, 30.0, 22.0),
    ],
    lanes_per_side=4, is_outer_ring=True,
)

# West Chang'an Ave Full 31km Extension: Shijingshan Rd -> Shougang Park & New Shougang Bridge (`石景山路`)
AX_SHIJINGSHAN_RD = RoadAxis(
    "shijingshan_rd", "石景山路", "SHIJINGSHAN LU", ("西", "东"),
    [
        (-26340.0, -477.0, 24.0, 17.5),
        (-24180.0, -478.0, 25.5, 18.5),
        (-21460.0, -482.0, 26.5, 19.5),
        (-18500.0, -496.0, 27.0, 19.5),
        (-15950.0, -510.0, 28.0, 20.0),
    ],
    lanes_per_side=3, is_outer_ring=True,
)
AX_XIUCHI_NORTH_RD = RoadAxis(
    "xiuchi_north_rd", "秀池北路", "XIUCHI BEILU", ("西", "东"),
    [(-26620.0, 1068.0, 11.5, 8.2), (-26320.0, 1068.0, 11.5, 8.2), (-26120.0, 1068.0, 11.5, 8.2)],
    lanes_per_side=2, has_center_guardrail=False, has_bike_guardrail=False, is_outer_ring=True,
)

# Yizhuang BDA Outer Approach Avenues connecting into Colleagues' R46 1.18km x 1.18km Integrated Tile (`R46_CUT_BOX`)!
AX_RONGHUA_AVE = RoadAxis(
    "ronghua_ave", "荣华中路", "RONGHUA ZHONGLU", ("北", "南"),
    [(2820.0, -11220.0, 22.0, 16.0), (3599.0, -12485.0, 22.5, 16.5)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_RONGJING_EAST_ST = RoadAxis(
    "rongjing_east_st", "荣京东街", "RONGJING DONGJIE", ("西", "东"),
    [(4822.0, -12755.0, 19.5, 14.0), (5850.0, -12110.0, 19.5, 14.0)],
    lanes_per_side=3, is_outer_ring=True,
)
AX_HONGDA_MIDDLE_RD = RoadAxis(
    "hongda_middle_rd", "宏达南路", "HONGDA NANLU", ("北", "南"),
    [(4695.0, -13676.0, 15.5, 11.2), (5120.0, -14380.0, 15.5, 11.2)],
    lanes_per_side=2, is_outer_ring=True,
)

# 798 / Jiuxianqiao Road (`酒仙桥路` west of 798 car-free pedestrian art zone!) & Jingtong Expressway (`京通快速路` -> 通州城市副中心!)
AX_JIUXIANQIAO_798 = RoadAxis(
    "jiuxianqiao_rd", "酒仙桥路", "JIUXIANQIAO LU", ("南", "北"),
    [(2320.0, 7450.0, 16.0, 11.5), (2350.0, 8045.0, 16.0, 11.5), (2708.0, 8048.0, 13.5, 9.5)],
    lanes_per_side=2, is_outer_ring=True,
)
AX_JINGTONG_EXP = RoadAxis(
    "jingtong_exp", "京通快速路", "JINGTONG EXPRESSWAY", ("西", "东"),
    [(4880.0, -405.0, 26.0, 19.0), (7210.0, -410.0, 26.5, 19.5), (16850.0, 180.0, 25.5, 18.5), (20630.0, -80.0, 25.0, 18.0)],
    lanes_per_side=4, is_outer_ring=True,
)

# ==============================================================================
# COMPLETE CLOSED 187.6 KM BEIJING 6TH RING ROAD (`G4501 北京六环路` 东·北·西·南全闭合)
# & 6TH-RING RADIAL EXPRESSWAYS (Surveyed 1:1 from 602 OSM `G4501` Motorway Ways!)
# ==============================================================================
AX_EAST_6TH_RING = RoadAxis(
    "east_6th_ring", "东六环主路", "DONG LIUHUAN (G4501)", ("南", "北"),
    [
        (16208.0, -10848.0, 28.5, 21.0),
        (20154.0, -5558.0, 29.0, 21.5),
        (20686.0, 3304.0, 29.0, 21.5),
        (20041.0, 9039.0, 29.0, 21.5),
        (16790.0, 14676.0, 29.0, 21.5),
        (14098.0, 20959.0, 28.5, 21.0),
    ],
    lanes_per_side=4, is_outer_ring=True,
)
AX_NORTH_6TH_RING = RoadAxis(
    "north_6th_ring", "北六环主路", "BEI LIUHUAN (G4501)", ("东", "西"),
    [
        (14098.0, 20959.0, 28.5, 21.0),
        (9780.0, 25801.0, 28.5, 21.0),
        (2256.0, 26889.0, 28.5, 21.0),
        (-4005.0, 27476.0, 28.5, 21.0),
        (-11058.0, 28753.0, 28.5, 21.0),
        (-21622.0, 28426.0, 28.0, 20.5),
        (-25828.0, 24288.0, 28.0, 20.5),
    ],
    lanes_per_side=4, is_outer_ring=True,
)
AX_WEST_6TH_RING = RoadAxis(
    "west_6th_ring", "西六环主路", "XI LIUHUAN (G4501)", ("北", "南"),
    [
        (-25828.0, 24288.0, 28.0, 20.5),
        (-28565.0, 16139.0, 28.0, 20.5),
        (-29712.0, 3875.0, 28.0, 20.5),
        (-27877.0, 608.0, 28.0, 20.5),
        (-27529.0, -4600.0, 28.0, 20.5),
        (-29444.0, -11548.0, 28.0, 20.5),
        (-27318.0, -23784.0, 28.0, 20.5),
    ],
    lanes_per_side=4, is_outer_ring=True,
)
AX_SOUTH_6TH_RING = RoadAxis(
    "south_6th_ring", "南六环主路", "NAN LIUHUAN (G4501)", ("西", "东"),
    [
        (-27318.0, -23784.0, 28.0, 20.5),
        (-19675.0, -24182.0, 28.5, 21.0),
        (-11726.0, -23660.0, 28.5, 21.0),
        (-4672.0, -21238.0, 28.5, 21.0),
        (1685.0, -20018.0, 28.5, 21.0),
        (7822.0, -18160.0, 28.5, 21.0),
        (12767.0, -15273.0, 28.5, 21.0),
        (16208.0, -10848.0, 28.5, 21.0),
    ],
    lanes_per_side=4, is_outer_ring=True,
)
AX_AIRPORT_S12_EXP = RoadAxis(
    "airport_exp", "首都机场高速", "CAPITAL AIRPORT EXPWY", ("南", "北"),
    [(520.0, 5600.0, 25.0, 18.5), (3080.0, 9850.0, 25.5, 19.0), (9850.0, 14120.0, 25.5, 19.0), (13025.0, 15460.0, 24.0, 17.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_JINGZANG_G6_EXP = RoadAxis(
    "jingzang_g6", "京藏高速", "JINGZANG EXPWY (G6)", ("南", "北"),
    [(-7850.0, 6350.0, 26.0, 19.0), (-9250.0, 12270.0, 26.0, 19.0), (-10650.0, 21200.0, 25.5, 18.5), (-11060.0, 28750.0, 25.5, 18.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_JINGGANGAO_G4_EXP = RoadAxis(
    "jinggangao_g4", "京港澳高速", "JINGGANGAO EXPWY (G4)", ("东", "西"),
    [(-12840.0, -2850.0, 26.0, 19.0), (-20310.0, -7360.0, 26.0, 19.0), (-28680.0, -15280.0, 25.5, 18.5)],
    lanes_per_side=4, is_outer_ring=True,
)
AX_JINGKAI_G45_EXP = RoadAxis(
    "jingkai_g45", "京开高速", "JINGKAI EXPWY (G45)", ("北", "南"),
    [(-7650.0, -6850.0, 25.5, 18.5), (-9750.0, -14880.0, 25.5, 18.5), (-4672.0, -21238.0, 25.5, 18.5)],
    lanes_per_side=4, is_outer_ring=True,
)

PRIMARY_AXES: List[RoadAxis] = [
    AX_EAST_3RD_RING,
    AX_JIANGUO_AVE,
    AX_GUANGHUA_RD,
    AX_JINGHUI_ST,
    AX_JINHE_EAST,
    AX_JINTONG_EAST,
    AX_ZHENZHI_RD,
    AX_JINGHUA_ST,
    AX_JINTONG_WEST,
    AX_ZHAOFENG_ST,
    AX_TONGHUI_NORTH,
    AX_EAST_2ND_RING,
    AX_CHAOYANGMENWAI,
    AX_DONGDAQIAO_RD,
    AX_SANLITUN_RD,
    AX_GONGTI_NORTH,
    AX_XI_DAWANG_RD,
    AX_GUANGQU_RD,
    AX_CHANGAN_BOULEVARD,
    AX_NORTH_2ND_RING,
    AX_WEST_2ND_RING,
    AX_SOUTH_2ND_RING,
    AX_EAST_3RD_SOUTH,
    AX_EAST_3RD_NORTH,
    AX_NORTH_3RD_RING,
    AX_WEST_3RD_RING,
    AX_SOUTH_3RD_RING,
    AX_EAST_4TH_RING,
    AX_NORTH_4TH_RING,
    AX_WEST_4TH_RING,
    AX_SOUTH_4TH_RING,
    AX_QIANMEN_EAST_AVE,
    AX_CENTRAL_AXIS_SOUTH,
    AX_BEICHEN_WEST,
    AX_BEICHEN_EAST,
    AX_FUTONG_EAST_AVE,
    AX_ZHONGGUANCUN_AVE,
    AX_LIZE_RD,
    AX_EAST_5TH_RING,
    AX_NORTH_5TH_RING,
    AX_WEST_5TH_RING,
    AX_SOUTH_5TH_RING,
    AX_SHIJINGSHAN_RD,
    AX_XIUCHI_NORTH_RD,
    AX_RONGHUA_AVE,
    AX_RONGJING_EAST_ST,
    AX_HONGDA_MIDDLE_RD,
    AX_JIUXIANQIAO_798,
    AX_JINGTONG_EXP,
    AX_EAST_6TH_RING,
    AX_NORTH_6TH_RING,
    AX_WEST_6TH_RING,
    AX_SOUTH_6TH_RING,
    AX_AIRPORT_S12_EXP,
    AX_JINGZANG_G6_EXP,
    AX_JINGGANGAO_G4_EXP,
    AX_JINGKAI_G45_EXP,
]


class GuomaoSitePlan:
    """Compiled 2D geospatial layers across the 399 km² (21km x 19km) Multi-Ring Beijing Tiled Grid."""

    def __init__(self, exclusion_polys: Sequence[Sequence[Tuple[float, float]]] = (), skip_way_ids: Sequence[int] = ()):
        tiled_path = OUT_ROOT / "geo" / "beijing_tiled_osm.json"
        osm_path = tiled_path if tiled_path.exists() else (OUT_ROOT / "geo" / "guomao_osm.json")
        raw = json.loads(osm_path.read_text(encoding="utf-8"))
        lon0, lat0 = raw["origin"]["lon"], raw["origin"]["lat"]
        self.kx = 111319.49 * math.cos(math.radians(lat0))
        self.ky = 111035.0
        nodes = raw["nodes"]

        def to_xy(nid: int) -> Optional[Tuple[float, float]]:
            pt = nodes.get(str(nid))
            if not pt:
                return None
            return ((pt[0] - lon0) * self.kx, (pt[1] - lat0) * self.ky)

        self.skip_ids = set(int(i) for i in skip_way_ids)
        custom_blocks = [Polygon(pts).buffer(0) for pts in exclusion_polys if len(pts) >= 3]
        self.custom_union = shapely.union_all(custom_blocks) if custom_blocks else Polygon()
        if not self.custom_union.is_empty:
            shapely.prepare(self.custom_union)

        # High-precision 0.02m 2D Boolean curbed street precincts (36 km² eastern metropolis + Ring 2/3/4/5/6 landmark hubs, minus R46_CUT_BOX!)
        self.detail_precinct = shapely.union_all([
            INNER_METROPOLIS_BOX,
            box(-6650.0, -1550.0, -4900.0, 1650.0),   # Tiananmen, Forbidden City, Jingshan, NCPA, Qianmen
            box(-4600.0, -3850.0, -3950.0, -2950.0),  # Temple of Heaven
            box(-13550.0, 350.0, -12650.0, 1250.0),   # West 3rd Ring & 405m CCTV Tower
            box(-11650.0, -5350.0, -10900.0, -4650.0),# SW 3rd Ring Leeza SOHO
            box(-6450.0, 8300.0, -5300.0, 9650.0),    # North 4th Ring Olympic Park Bird's Nest & Water Cube
            box(1250.0, 9050.0, 2050.0, 9750.0),      # NE 4th Ring Wangjing SOHO
            box(-13200.0, 7450.0, -12300.0, 8250.0),  # NW 4th Ring Zhongguancun
            box(-26920.0, -580.0, -25860.0, 1180.0),  # West 5th Ring Ext Shougang Park (Blast Furnace 3 & Big Air)
            box(-16350.0, 8750.0, -15420.0, 9950.0),  # NW 5th Ring Summer Palace Kunming Lake & Foxiangge
            box(2620.0, 7920.0, 3050.0, 8220.0),      # NE 5th Ring 798 Art District
            box(21280.0, -3650.0, 22320.0, -2420.0),  # East 6th Ring Tongzhou BMC 3 Cultural Icons & Grand Canal
            box(16720.0, 300.0, 17520.0, 720.0),      # East 6th Ring Tongzhou Randeng Pagoda & Canal CBD
            box(12320.0, 15420.0, 13980.0, 18680.0),  # NE 6th Ring Beijing Capital Airport T3
            box(-20660.0, -7260.0, -19680.0, -6820.0),# SW 5th/6th Ring Lugou Bridge & Wanping Fortress
            box(-3660.0, 19850.0, -2940.0, 20550.0),  # North 6th Ring Changping Future Science City
        ]).difference(R46_CUT_BOX)
        shapely.prepare(self.detail_precinct)

        way_dict = {w["id"]: w for w in raw["ways"]}
        self.osm_buildings: List[Tuple[Dict[str, Any], Polygon]] = []
        detail_footprints: List[Polygon] = list(custom_blocks)
        minor_road_buffers: List[Polygon] = []
        green_polys: List[Polygon] = []
        water_polys: List[Polygon] = []

        # 3km x 3km sector buckets for fast city-wide outer road/park/water meshing across all 399 km²!
        outer_road_buckets: Dict[Tuple[int, int], List[Polygon]] = defaultdict(list)
        outer_green_buckets: Dict[Tuple[int, int], List[Polygon]] = defaultdict(list)
        outer_water_buckets: Dict[Tuple[int, int], List[Polygon]] = defaultdict(list)

        def _sec_key(x: float, y: float) -> Tuple[int, int]:
            return (int(math.floor(x / 3000.0)), int(math.floor(y / 3000.0)))

        # 1. Extract OSM ways across all 399 km²
        for w in raw["ways"]:
            wid = int(w["id"])
            tags = w.get("tags", {})
            pts = [to_xy(n) for n in w.get("nodes", [])]
            pts = [p for p in pts if p is not None]
            if len(pts) < 2:
                continue

            x0, y0 = pts[0]
            if not (-30150.0 <= x0 <= 23150.0 and -25150.0 <= y0 <= 29150.0):
                continue
            in_5th = -27150.0 <= x0 <= 9150.0 and -15150.0 <= y0 <= 15150.0

            is_closed = len(pts) >= 4 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.30

            if "building" in tags and is_closed:
                if wid in self.skip_ids:
                    continue
                min_b_area = 12.0 if in_5th else 52.0
                poly = Polygon(pts).buffer(0)
                if poly.is_empty or poly.area < min_b_area or not CITY_BOX.intersects(poly):
                    continue
                if not self.custom_union.is_empty and self.custom_union.intersects(poly):
                    if self.custom_union.intersection(poly).area > 0.14 * poly.area:
                        continue
                in_det = self.detail_precinct.intersects(poly)
                for part in shapely.get_parts(poly):
                    if isinstance(part, Polygon) and part.area >= min_b_area:
                        self.osm_buildings.append((w, part))
                        if in_det:
                            detail_footprints.append(part)

            elif "highway" in tags and tags.get("bridge", "no") == "no" and tags.get("tunnel", "no") == "no":
                hw = tags["highway"]
                if hw in ("motorway", "trunk", "primary", "secondary", "tertiary", "residential", "unclassified", "service"):
                    ls = LineString(pts)
                    if R46_CUT_BOX.contains(ls):
                        continue
                    if self.detail_precinct.intersects(ls):
                        if hw in ("secondary", "tertiary", "residential", "unclassified", "service"):
                            half_w = {"secondary": 7.5, "tertiary": 5.5, "residential": 4.5, "unclassified": 4.5, "service": 3.2}[hw]
                            minor_road_buffers.append(ls.buffer(half_w, cap_style="round", join_style="round", quad_segs=2))
                    else:
                        in_mid = -16150.0 <= x0 <= 5150.0 and -9150.0 <= y0 <= 10150.0
                        if (in_5th and hw in ("motorway", "trunk", "primary", "secondary")) or (in_mid and hw == "tertiary") or ((not in_5th) and hw in ("motorway", "trunk", "primary")):
                            half_w = {"motorway": 11.5, "trunk": 10.5, "primary": 9.0, "secondary": 7.0, "tertiary": 5.2}[hw]
                            outer_road_buckets[_sec_key(x0, y0)].append(ls.simplify(2.0).buffer(half_w, cap_style="flat", join_style="bevel"))

            elif is_closed and (
                tags.get("leisure") in ("park", "garden", "pitch")
                or tags.get("landuse") in ("grass", "meadow", "forest", "village_green", "recreation_ground")
            ):
                poly = Polygon(pts).buffer(0)
                if not poly.is_empty and poly.area > 25.0 and CITY_BOX.intersects(poly):
                    if self.detail_precinct.intersects(poly):
                        green_polys.append(poly)
                    else:
                        outer_green_buckets[_sec_key(x0, y0)].append(poly.simplify(1.5, preserve_topology=True))

            elif is_closed and (tags.get("natural") == "water" or "water" in tags or tags.get("waterway") == "riverbank"):
                poly = Polygon(pts).buffer(0)
                if not poly.is_empty and poly.area > 25.0 and CITY_BOX.intersects(poly):
                    # Skip Tongzihe moat here because Forbidden City builds its recessed emerald moat at z=-0.55m!
                    if wid == 4845030 or tags.get("name") == "筒子河":
                        continue
                    if self.detail_precinct.intersects(poly):
                        water_polys.append(poly)
                    else:
                        outer_water_buckets[_sec_key(x0, y0)].append(poly.simplify(1.5, preserve_topology=True))

        # 2. Extract multipolygon building & water relations (e.g., Beihai, Shichahai, Yuyuantan, Kunming/Longtan lakes!)
        for rel in raw.get("relations", []):
            tags = rel.get("tags", {})
            is_bldg_rel = "building" in tags
            is_water_rel = tags.get("natural") == "water" or "water" in tags
            if not (is_bldg_rel or is_water_rel):
                continue
            if tags.get("name") == "筒子河":
                continue
            outers = []
            inners = []
            skip_rel = False
            for m in rel.get("members", []):
                if m.get("type") == "way" and m["ref"] in way_dict:
                    if int(m["ref"]) in self.skip_ids:
                        skip_rel = True
                        break
                    pts = [to_xy(n) for n in way_dict[m["ref"]].get("nodes", [])]
                    pts = [p for p in pts if p is not None]
                    if len(pts) >= 4 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.45:
                        p = Polygon(pts).buffer(0)
                        if not p.is_empty:
                            (inners if m.get("role") == "inner" else outers).append(p)
            if skip_rel or not outers:
                continue
            merged = shapely.union_all(outers)
            if inners:
                merged = merged.difference(shapely.union_all(inners))
            if merged.is_empty or not CITY_BOX.intersects(merged):
                continue

            if is_bldg_rel:
                if not self.custom_union.is_empty and self.custom_union.intersects(merged):
                    if self.custom_union.intersection(merged).area > 0.14 * merged.area:
                        continue
                in_det = self.detail_precinct.intersects(merged)
                for part in shapely.get_parts(merged):
                    if isinstance(part, Polygon) and part.area >= 20.0:
                        self.osm_buildings.append(({"id": int(rel["id"]) + 10_000_000, "tags": tags}, part))
                        if in_det:
                            detail_footprints.append(part)
            elif is_water_rel:
                for part in shapely.get_parts(merged):
                    if isinstance(part, Polygon) and part.area >= 80.0:
                        cx_w, cy_w = part.centroid.x, part.centroid.y
                        if self.detail_precinct.intersects(part):
                            water_polys.append(part)
                        else:
                            outer_water_buckets[_sec_key(cx_w, cy_w)].append(part.simplify(1.8, preserve_topology=True))

        # 3. Assemble High-Precision 2D Boolean Street Surfaces for Detail Precincts
        self.footprints_union = shapely.union_all(detail_footprints, grid_size=0.02) if detail_footprints else Polygon()
        shapely.prepare(self.footprints_union)

        river_ls = LineString(TONGHUI_RIVER_KNOTS)
        self.tonghui_canal_poly = river_ls.buffer(17.0, cap_style="flat", join_style="mitre")
        river_crossings = shapely.union_all([
            AX_EAST_3RD_RING.polygon(pad_m=5.5),
            AX_EAST_2ND_RING.polygon(pad_m=5.5),
            AX_XI_DAWANG_RD.polygon(pad_m=5.5),
            AX_EAST_4TH_RING.polygon(pad_m=5.5),
        ])
        self.tonghui_canal_cut = self.tonghui_canal_poly.difference(river_crossings)
        qingfeng_green_band = river_ls.buffer(47.0, cap_style="flat", join_style="mitre").difference(
            river_ls.buffer(17.2, cap_style="flat", join_style="mitre")
        )

        self.primary_road_union = shapely.union_all([ax.polygon() for ax in PRIMARY_AXES], grid_size=0.02)
        minor_union = shapely.union_all(minor_road_buffers, grid_size=0.04) if minor_road_buffers else Polygon()
        if not minor_union.is_empty:
            minor_union = minor_union.difference(self.footprints_union.buffer(0.6)).difference(self.tonghui_canal_poly.buffer(3.0))

        self.drive_surface = (
            shapely.union_all([self.primary_road_union.intersection(self.detail_precinct), minor_union], grid_size=0.02)
            .difference(self.tonghui_canal_cut)
            .intersection(self.detail_precinct)
        )
        shapely.prepare(self.drive_surface)

        sidewalk_corridors = shapely.union_all(
            [ax.polygon(pad_m=8.2) for ax in PRIMARY_AXES]
            + [
                box(-550.0, -680.0, 580.0, 620.0),
                box(-1030.0, 440.0, -755.0, 585.0),
                box(625.0, -358.0, 1110.0, -230.0),
                box(-365.0, 700.0, -90.0, 995.0),
                box(-805.0, 2125.0, -615.0, 2675.0),
                box(-2635.0, 825.0, -2410.0, 1125.0),
                box(-1275.0, 765.0, -1055.0, 930.0),
                box(1285.0, -375.0, 1715.0, -85.0),
                box(-235.0, -2035.0, 75.0, -1630.0),
                box(-5660.0, -1450.0, -5440.0, -1210.0),  # Qianmen Zhengyangmen Plaza
                box(1400.0, 9240.0, 1780.0, 9600.0),      # Wangjing SOHO Plaza
                box(4260.0, -13340.0, 4490.0, -13030.0),  # Yizhuang Rongjingdongjie Forecourt & SE Corner Sidewalk
            ],
            grid_size=0.04,
        ).intersection(self.detail_precinct)

        self.cbd_park_box = box(82.0, -334.0, 415.0, -30.0).difference(self.drive_surface.buffer(3.5)).difference(self.footprints_union.buffer(2.5))

        raw_green = shapely.union_all(green_polys + [self.cbd_park_box, qingfeng_green_band], grid_size=0.04)
        self.green_surface = (
            raw_green
            .difference(self.drive_surface.buffer(0.5))
            .difference(self.footprints_union.buffer(0.5))
            .difference(self.tonghui_canal_poly.buffer(0.2))
            .intersection(self.detail_precinct)
        )

        raw_water = shapely.union_all(water_polys, grid_size=0.04) if water_polys else Polygon()
        self.water_surface = (
            raw_water
            .difference(self.drive_surface)
            .difference(self.tonghui_canal_poly.buffer(8.0))
            .difference(box(-6430.0, -958.0, -6030.0, -600.0))  # Exclude NCPA custom reflecting pool!
            .intersection(self.detail_precinct)
        )

        self.sidewalk_surface = (
            sidewalk_corridors
            .difference(self.drive_surface)
            .difference(self.footprints_union)
            .difference(self.green_surface)
            .difference(self.water_surface)
            .difference(self.tonghui_canal_poly.buffer(0.2))
            .intersection(self.detail_precinct)
        )
        shapely.prepare(self.sidewalk_surface)

        # 4. Fast Per-3km-Sector Outer Ring Road, Lake/Moat & Park Unions across all 399 km²!
        self.outer_sector_roads: Dict[str, Any] = {}
        self.outer_sector_greens: Dict[str, Any] = {}
        self.outer_sector_waters: Dict[str, Any] = {}
        all_skeys = sorted(set(outer_road_buckets) | set(outer_green_buckets) | set(outer_water_buckets))
        for sx, sy in all_skeys:
            sbox = box(sx * 3000.0, sy * 3000.0, (sx + 1) * 3000.0, (sy + 1) * 3000.0).intersection(CITY_BOX).difference(self.detail_precinct).difference(R46_CUT_BOX)
            if sbox.is_empty:
                continue
            stag = f"Sec_X{sx:+02d}_Y{sy:+02d}".replace("+", "p").replace("-", "m")
            if outer_road_buckets[(sx, sy)]:
                ru = shapely.union_all(outer_road_buckets[(sx, sy)], grid_size=0.35).intersection(sbox).difference(self.primary_road_union)
                if not ru.is_empty:
                    self.outer_sector_roads[stag] = ru
            if outer_water_buckets[(sx, sy)]:
                wu = shapely.union_all(outer_water_buckets[(sx, sy)], grid_size=0.35).intersection(sbox).difference(self.primary_road_union)
                if not wu.is_empty:
                    self.outer_sector_waters[stag] = wu
            if outer_green_buckets[(sx, sy)]:
                gu = shapely.union_all(outer_green_buckets[(sx, sy)], grid_size=0.45).intersection(sbox).difference(self.primary_road_union)
                if stag in self.outer_sector_waters:
                    gu = gu.difference(self.outer_sector_waters[stag])
                if not gu.is_empty:
                    self.outer_sector_greens[stag] = gu

        # 5. O(1) 2D Spatial Hash Grid (6m cells) for Street Poles & Trees across 399 km²
        self._grid_cell = 6.0
        self._reserved_grid: Dict[Tuple[int, int], List[Tuple[float, float, float]]] = defaultdict(list)

    def can_place_pole(self, x: float, y: float, min_dist: float = 1.8) -> bool:
        if shapely.contains_xy(self.detail_precinct, x, y):
            if shapely.contains_xy(self.footprints_union, x, y) or shapely.contains_xy(self.drive_surface, x, y):
                return False
        gx = int(math.floor(x / self._grid_cell))
        gy = int(math.floor(y / self._grid_cell))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for rx, ry, rr in self._reserved_grid.get((gx + dx, gy + dy), ()):
                    if math.hypot(x - rx, y - ry) < max(min_dist, rr):
                        return False
        return True

    def reserve(self, x: float, y: float, radius: float = 1.5) -> None:
        gx = int(math.floor(x / self._grid_cell))
        gy = int(math.floor(y / self._grid_cell))
        self._reserved_grid[(gx, gy)].append((float(x), float(y), float(radius)))

    def surface_z(self, x: float, y: float) -> float:
        if shapely.contains_xy(self.sidewalk_surface, x, y):
            return 0.145
        return 0.0
