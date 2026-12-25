"""
Clean-Room Guomao CBD Geospatial Siteplan, Surveyed Road Axes & Shapely 2D Boolean Ground Partitioner.

Reads `outputs/beijing_guomao/geo/guomao_osm.json` and constructs:
  - Surveyed multi-lane primary Beijing avenues (`RoadAxis`) with chainage & lateral coordinates
  - 2D Boolean non-overlapping polygons for carriageways, continuous curbed sidewalks (+0.145 m),
    medians, CBD Central Park landscaped lawns/plazas/reflecting pools, and minor OSM streets
  - Deduplicated OSM building footprints (`HD` custom landmark suppression at >14% area overlap)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box

from ir_model import OUT_ROOT

TILE_SIZE_M = 1000.0
HD_BOX = box(-2750.0, -2350.0, 2150.0, 2880.0)
MID_BOX = box(-3020.0, -3020.0, 3020.0, 3020.0)
SITE_BOX = box(-6200.0, -6200.0, 6200.0, 6200.0)

TONGHUI_RIVER_KNOTS: List[Tuple[float, float]] = [
    (-2850.0, -1085.0),
    (-950.0, -945.0),
    (0.0, -878.0),
    (274.2, -853.1),
    (603.3, -817.9),
    (1050.0, -772.0),
    (2950.0, -612.0),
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
    ):
        self.axis_id = axis_id
        self.name_zh = name_zh
        self.name_en = name_en
        self.orientation = orientation  # e.g. ('西', '东') or ('南', '北')
        self.knots = [tuple(map(float, k)) for k in knots]  # (x, y, kerb_half_w, motor_half_w)
        self.lanes_per_side = lanes_per_side
        self.has_center_guardrail = has_center_guardrail
        self.has_bike_guardrail = has_bike_guardrail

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


# Surveyed primary road corridors anchored directly to 36 km² Beijing Tiled OSM coordinates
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
        (2100.0, -392.0, 27.0, 19.0),
        (2960.0, -396.0, 26.5, 18.5),
    ],
    lanes_per_side=4,
)

AX_GUANGHUA_RD = RoadAxis(
    "guanghua_rd",
    "光华路",
    "GUANGHUA LU",
    ("西", "东"),
    [
        (-1420.0, 168.0, 14.5, 10.5),
        (-412.0, 174.0, 15.0, 10.8),
        (-67.0, 184.0, 16.0, 11.5),
        (242.0, 190.0, 15.5, 11.0),
        (594.0, 196.0, 15.0, 10.8),
        (1380.0, 206.0, 14.5, 10.5),
    ],
    lanes_per_side=2,
)

AX_JINGHUI_ST = RoadAxis(
    "jinghui_st",
    "景辉街",
    "JINGHUI JIE",
    ("西", "东"),
    [
        (-620.0, -14.0, 12.5, 8.8),
        (-412.0, -12.0, 13.0, 9.2),
        (-68.0, -10.0, 13.5, 9.5),
        (242.0, -12.0, 13.5, 9.5),
        (594.0, -14.0, 13.0, 9.2),
        (980.0, -16.0, 12.0, 8.5),
    ],
    lanes_per_side=2,
    has_center_guardrail=False,
)

AX_JINHE_EAST = RoadAxis(
    "jinhe_east_rd",
    "金和东路",
    "JINHE DONGLU",
    ("南", "北"),
    [
        (244.0, -382.0, 12.5, 8.8),
        (242.0, -12.0, 13.0, 9.0),
        (242.0, 190.0, 13.0, 9.0),
        (240.0, 520.0, 12.0, 8.5),
    ],
    lanes_per_side=2,
    has_center_guardrail=False,
)

AX_JINTONG_EAST = RoadAxis(
    "jintong_east_rd",
    "金桐东路",
    "JINTONG DONGLU",
    ("南", "北"),
    [
        (-414.0, -383.0, 12.0, 8.5),
        (-412.0, -12.0, 12.5, 8.8),
        (-412.0, 174.0, 12.5, 8.8),
        (-412.0, 518.0, 12.5, 8.8),
        (-415.0, 980.0, 12.0, 8.5),
    ],
    lanes_per_side=2,
    has_center_guardrail=False,
)

AX_ZHENZHI_RD = RoadAxis(
    "zhenzhi_rd",
    "针织路",
    "ZHENZHI LU",
    ("南", "北"),
    [
        (594.0, -760.0, 13.0, 9.2),
        (594.0, -380.0, 13.5, 9.5),
        (594.0, -14.0, 13.5, 9.5),
        (594.0, 196.0, 13.5, 9.5),
        (592.0, 680.0, 13.0, 9.2),
    ],
    lanes_per_side=2,
)

AX_JINGHUA_ST = RoadAxis(
    "jinghua_st",
    "景华街",
    "JINGHUA JIE",
    ("西", "东"),
    [
        (-752.0, 517.0, 11.5, 8.0),
        (-412.0, 518.0, 12.0, 8.4),
        (-71.0, 520.0, 12.5, 8.6),
        (240.0, 520.0, 12.0, 8.4),
        (593.0, 520.0, 11.5, 8.0),
    ],
    lanes_per_side=2,
    has_center_guardrail=False,
)

AX_JINTONG_WEST = RoadAxis(
    "jintong_west_rd",
    "金桐西路",
    "JINTONG XILU",
    ("南", "北"),
    [
        (-765.0, 172.0, 13.0, 9.0),
        (-768.0, 520.0, 13.5, 9.2),
        (-774.0, 1080.0, 13.0, 9.0),
    ],
    lanes_per_side=2,
    has_center_guardrail=False,
)

AX_ZHAOFENG_ST = RoadAxis(
    "zhaofeng_st",
    "兆丰街",
    "ZHAOFENG JIE",
    ("西", "东"),
    [
        (-414.0, 704.0, 10.5, 7.5),
        (-72.0, 706.0, 11.0, 7.8),
    ],
    lanes_per_side=2,
    has_center_guardrail=False,
)

AX_TONGHUI_NORTH = RoadAxis(
    "tonghui_north_rd",
    "通惠河北路",
    "TONGHUIHE BEILU",
    ("西", "东"),
    [
        (-2400.0, -1005.0, 16.5, 12.5),
        (-950.0, -899.0, 16.5, 12.5),
        (0.0, -832.0, 16.5, 12.5),
        (274.2, -807.1, 16.5, 12.5),
        (603.3, -771.9, 16.5, 12.5),
        (1050.0, -726.0, 16.5, 12.5),
        (2600.0, -592.0, 16.5, 12.5),
    ],
    lanes_per_side=3,
    has_center_guardrail=True,
)

AX_EAST_2ND_RING = RoadAxis(
    "east_2nd_ring",
    "东二环主辅路",
    "DONG ERHUAN",
    ("南", "北"),
    [
        (-2260.0, -1250.0, 26.5, 19.0),
        (-2305.0, -374.0, 27.5, 19.5),
        (-2395.0, 980.0, 27.5, 19.5),
        (-2445.0, 2420.0, 27.0, 19.0),
        (-2465.0, 2960.0, 26.5, 18.5),
    ],
    lanes_per_side=4,
)

AX_CHAOYANGMENWAI = RoadAxis(
    "chaoyangmenwai_ave",
    "朝阳门外大街",
    "CHAOYANGMENWAI DAJIE",
    ("西", "东"),
    [
        (-2850.0, 1130.0, 18.5, 13.5),
        (-2405.0, 1128.0, 19.5, 14.0),
        (-1055.0, 1085.0, 18.5, 13.5),
        (-74.0, 960.0, 18.0, 13.0),
    ],
    lanes_per_side=3,
)

AX_DONGDAQIAO_RD = RoadAxis(
    "dongdaqiao_rd",
    "东大桥路",
    "DONGDAQIAO LU",
    ("南", "北"),
    [
        (-1058.0, -380.0, 16.0, 11.5),
        (-1055.0, 845.0, 16.5, 12.0),
        (-1052.0, 1380.0, 16.0, 11.5),
    ],
    lanes_per_side=3,
)

AX_SANLITUN_RD = RoadAxis(
    "sanlitun_rd",
    "三里屯路",
    "SANLITUN LU",
    ("南", "北"),
    [
        (-634.0, 1680.0, 12.5, 8.8),
        (-632.0, 2425.0, 13.5, 9.2),
        (-630.0, 2940.0, 12.5, 8.8),
    ],
    lanes_per_side=2,
)

AX_GONGTI_NORTH = RoadAxis(
    "gongti_north_rd",
    "工人体育场北路",
    "GONGTI BEILU",
    ("西", "东"),
    [
        (-2445.0, 2420.0, 19.0, 13.5),
        (-1150.0, 2424.0, 19.5, 14.0),
        (-632.0, 2426.0, 20.0, 14.2),
        (-80.0, 2425.0, 19.5, 14.0),
        (650.0, 2422.0, 17.5, 12.5),
    ],
    lanes_per_side=3,
)

AX_XI_DAWANG_RD = RoadAxis(
    "xi_dawang_rd",
    "西大望路",
    "XI DAWANG LU",
    ("南", "北"),
    [
        (1286.0, -2850.0, 17.5, 12.5),
        (1282.0, -2035.0, 18.0, 13.0),
        (1280.0, -386.0, 19.5, 14.0),
        (1276.0, 580.0, 17.5, 12.5),
    ],
    lanes_per_side=3,
)

AX_GUANGQU_RD = RoadAxis(
    "guangqu_rd",
    "广渠门外大街",
    "GUANGQU LU",
    ("西", "东"),
    [
        (-2150.0, -2030.0, 19.0, 13.5),
        (-95.0, -2035.0, 20.5, 14.5),
        (1282.0, -2036.0, 19.5, 14.0),
        (2850.0, -2040.0, 19.0, 13.5),
    ],
    lanes_per_side=3,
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
]


class GuomaoSitePlan:
    """Compiled 2D geospatial layers across the 36 km² (6km x 6km) Tiled Beijing Metropolitan Grid."""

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

        way_dict = {w["id"]: w for w in raw["ways"]}
        self.osm_buildings: List[Tuple[Dict[str, Any], Polygon]] = []
        minor_road_buffers: List[Polygon] = []
        green_polys: List[Polygon] = []
        water_polys: List[Polygon] = []

        # 1. Extract OSM ways
        for w in raw["ways"]:
            wid = int(w["id"])
            tags = w.get("tags", {})
            pts = [to_xy(n) for n in w.get("nodes", [])]
            pts = [p for p in pts if p is not None]
            if len(pts) < 2:
                continue

            is_closed = len(pts) >= 4 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.25

            if "building" in tags and is_closed:
                if wid in self.skip_ids:
                    continue
                poly = Polygon(pts).buffer(0)
                if poly.is_empty or poly.area < 12.0 or not MID_BOX.intersects(poly):
                    continue
                if not self.custom_union.is_empty and self.custom_union.intersects(poly):
                    if self.custom_union.intersection(poly).area > 0.14 * poly.area:
                        continue
                for part in shapely.get_parts(poly):
                    if isinstance(part, Polygon) and part.area >= 12.0:
                        self.osm_buildings.append((w, part))

            elif "highway" in tags and tags.get("bridge", "no") == "no" and tags.get("tunnel", "no") == "no":
                hw = tags["highway"]
                if hw in ("secondary", "tertiary", "residential", "unclassified", "service"):
                    ls = LineString(pts)
                    if not MID_BOX.intersects(ls):
                        continue
                    half_w = {"secondary": 7.5, "tertiary": 5.5, "residential": 4.5, "unclassified": 4.5, "service": 3.2}[hw]
                    minor_road_buffers.append(ls.buffer(half_w, cap_style="round", join_style="round", quad_segs=3))

            elif is_closed and (
                tags.get("leisure") in ("park", "garden", "pitch")
                or tags.get("landuse") in ("grass", "meadow", "forest", "village_green", "recreation_ground")
            ):
                poly = Polygon(pts).buffer(0)
                if not poly.is_empty and poly.area > 15.0 and MID_BOX.intersects(poly):
                    green_polys.append(poly)

            elif is_closed and (tags.get("natural") == "water" or "water" in tags or tags.get("waterway") == "riverbank"):
                poly = Polygon(pts).buffer(0)
                if not poly.is_empty and poly.area > 15.0 and MID_BOX.intersects(poly):
                    water_polys.append(poly)

        # 2. Extract multipolygon building relations (excluding custom landmarks)
        for rel in raw.get("relations", []):
            tags = rel.get("tags", {})
            if "building" not in tags:
                continue
            outers = []
            inners = []
            skip_rel = False
            for m in rel.get("members", []):
                if m["type"] == "way" and m["ref"] in way_dict:
                    if int(m["ref"]) in self.skip_ids:
                        skip_rel = True
                        break
                    pts = [to_xy(n) for n in way_dict[m["ref"]].get("nodes", [])]
                    pts = [p for p in pts if p is not None]
                    if len(pts) >= 4 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.35:
                        p = Polygon(pts).buffer(0)
                        if not p.is_empty:
                            (inners if m.get("role") == "inner" else outers).append(p)
            if skip_rel or not outers:
                continue
            merged = shapely.union_all(outers)
            if inners:
                merged = merged.difference(shapely.union_all(inners))
            if merged.is_empty or not MID_BOX.intersects(merged):
                continue
            if not self.custom_union.is_empty and self.custom_union.intersects(merged):
                if self.custom_union.intersection(merged).area > 0.14 * merged.area:
                    continue
            for part in shapely.get_parts(merged):
                if isinstance(part, Polygon) and part.area >= 20.0:
                    self.osm_buildings.append(({"id": int(rel["id"]) + 10_000_000, "tags": tags}, part))

        # 3. Assemble 2D Boolean road, sidewalk, park & building masks
        all_footprints = [p for _, p in self.osm_buildings] + custom_blocks
        self.footprints_union = shapely.union_all(all_footprints, grid_size=0.02) if all_footprints else Polygon()
        shapely.prepare(self.footprints_union)

        # Surveyed Tonghui River 34m canal & Qingfeng Park riverside greenway (South Zone sv_15 & sv_16)
        river_ls = LineString(TONGHUI_RIVER_KNOTS)
        self.tonghui_canal_poly = river_ls.buffer(17.0, cap_style="flat", join_style="mitre")
        river_crossings = shapely.union_all([
            AX_EAST_3RD_RING.polygon(pad_m=5.5),
            AX_EAST_2ND_RING.polygon(pad_m=5.5),
            AX_XI_DAWANG_RD.polygon(pad_m=5.5),
        ])
        self.tonghui_canal_cut = self.tonghui_canal_poly.difference(river_crossings)
        qingfeng_green_band = river_ls.buffer(47.0, cap_style="flat", join_style="mitre").difference(
            river_ls.buffer(17.2, cap_style="flat", join_style="mitre")
        )

        self.primary_road_union = shapely.union_all([ax.polygon() for ax in PRIMARY_AXES], grid_size=0.01)
        minor_union = shapely.union_all(minor_road_buffers, grid_size=0.02) if minor_road_buffers else Polygon()
        if not minor_union.is_empty:
            minor_union = minor_union.difference(self.footprints_union.buffer(0.6)).difference(self.tonghui_canal_poly.buffer(3.0))

        self.drive_surface = (
            shapely.union_all([self.primary_road_union, minor_union], grid_size=0.01)
            .difference(self.tonghui_canal_cut)
            .intersection(MID_BOX)
        )
        shapely.prepare(self.drive_surface)

        # Continuous curbed sidewalks wrapping all primary avenues, core CBD blocks & outer expansion hubs
        sidewalk_corridors = shapely.union_all(
            [ax.polygon(pad_m=8.2) for ax in PRIMARY_AXES]
            + [
                box(-550.0, -680.0, 580.0, 620.0),      # Core Guomao CBD
                box(-1030.0, 440.0, -755.0, 585.0),     # The Place Sky-Screen Plaza
                box(625.0, -358.0, 1110.0, -230.0),     # Wanda Plaza & Gemdale Forecourt
                box(-365.0, 700.0, -90.0, 995.0),       # WFC & Jingguang Center Plaza
                box(-805.0, 2125.0, -615.0, 2675.0),    # Sanlitun Taikoo Li & Sanlitun SOHO Piazzas
                box(-2635.0, 825.0, -2410.0, 1125.0),   # Chaoyangmen Galaxy SOHO Canyon Plaza
                box(-1275.0, 765.0, -1055.0, 930.0),    # Parkview Green Forecourt
                box(1285.0, -375.0, 1715.0, -85.0),     # Dawanglu Beijing SKP & China Central Place Plaza
                box(-235.0, -2035.0, 75.0, -1630.0),    # Shuangjing R&F Plaza & Landgent Center Forecourt
            ],
            grid_size=0.02,
        )
        # CBD Central Green Park (between Jinhe Rd / Samsung-Zun and Jianguo Ave: x in [75, 420], y in [-338, -28])
        self.cbd_park_box = box(82.0, -334.0, 415.0, -30.0).difference(self.drive_surface.buffer(3.5)).difference(self.footprints_union.buffer(2.5))

        raw_green = shapely.union_all(green_polys + [self.cbd_park_box, qingfeng_green_band], grid_size=0.02)
        self.green_surface = (
            raw_green
            .difference(self.drive_surface.buffer(0.5))
            .difference(self.footprints_union.buffer(0.5))
            .difference(self.tonghui_canal_poly.buffer(0.2))
            .intersection(MID_BOX)
        )

        # Note: Tonghui River itself is built at recessed z = -1.15m in expanded_districts.py, so exclude it from flat z=-0.01 water_surface!
        raw_water = shapely.union_all(water_polys, grid_size=0.02) if water_polys else Polygon()
        self.water_surface = raw_water.difference(self.drive_surface).difference(self.tonghui_canal_poly.buffer(8.0)).intersection(MID_BOX)

        self.sidewalk_surface = (
            sidewalk_corridors
            .difference(self.drive_surface)
            .difference(self.footprints_union)
            .difference(self.green_surface)
            .difference(self.water_surface)
            .difference(self.tonghui_canal_poly.buffer(0.2))
            .intersection(MID_BOX)
        )
        shapely.prepare(self.sidewalk_surface)

        # Spatial reservation points for street poles/trees to prevent overlap
        self.reserved_points: List[Tuple[float, float, float]] = []

    def can_place_pole(self, x: float, y: float, min_dist: float = 1.8) -> bool:
        if shapely.contains_xy(self.footprints_union, x, y) or shapely.contains_xy(self.drive_surface, x, y):
            return False
        for rx, ry, rr in self.reserved_points:
            if math.hypot(x - rx, y - ry) < max(min_dist, rr):
                return False
        return True

    def reserve(self, x: float, y: float, radius: float = 1.5) -> None:
        self.reserved_points.append((float(x), float(y), float(radius)))

    def surface_z(self, x: float, y: float) -> float:
        if shapely.contains_xy(self.sidewalk_surface, x, y):
            return 0.145
        if shapely.contains_xy(self.drive_surface, x, y):
            return 0.0
        return 0.0
