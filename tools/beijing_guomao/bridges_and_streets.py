"""
Clean-Room Guomao CBD Ground Surfaces, 3-Level Guomao Interchange Overpass,
CBD Central Park, Beijing Municipal Kit, Trees & Multi-Level Vehicle Fleet.
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import List, Sequence, Tuple

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

from ir_model import DistrictIR, TransformScope
from siteplan_osm import (
    AX_EAST_3RD_RING,
    AX_GUANGHUA_RD,
    AX_JIANGUO_AVE,
    AX_JINGHUA_ST,
    AX_JINGHUI_ST,
    AX_JINHE_EAST,
    AX_JINTONG_EAST,
    AX_ZHENZHI_RD,
    GuomaoSitePlan,
    MID_BOX,
    PRIMARY_AXES,
    RoadAxis,
)


def create_street_palette(ir: DistrictIR) -> SimpleNamespace:
    return SimpleNamespace(
        asphalt=ir.mat("市政·主路沥青", "#4c4e53", kind="asphalt", rough=0.68, tile_m=4.6),
        asphalt_sub=ir.mat("市政·次路沥青", "#53555a", kind="oldroad", rough=0.72, tile_m=5.2),
        bike_red=ir.mat("市政·非机动车道彩铺", "#8e433c", kind="asphalt", rough=0.71, tile_m=4.0),
        sidewalk=ir.mat("市政·花岗岩步道砖", "#b3aea5", kind="sidewalk", rough=0.74, tile_m=2.2),
        plaza_light=ir.mat("市政·广场浅灰石材", "#c7c2b8", kind="stone", rough=0.56, tile_m=2.4),
        plaza_dark=ir.mat("市政·广场深灰花岗岩", "#6d6f72", kind="stone", rough=0.48, tile_m=2.4),
        curb=ir.mat("市政·路缘花岗岩", "#a8a59d", kind="cast", rough=0.66, tile_m=2.5),
        tactile=ir.mat("市政·盲道黄砖", "#c8a964", kind="stone", rough=0.64, tile_m=1.2),
        ground_base=ir.mat("市政·远景地表", "#87847c", kind="court", rough=0.84, tile_m=8.0),
        grass=ir.mat("景观·草坪", "#62753d", kind="grass", rough=0.86, tile_m=3.8),
        hedge=ir.mat("景观·修剪冬青", "#3f5728", kind="grass", rough=0.80, tile_m=2.0),
        soil=ir.mat("景观·树池土", "#5d503c", kind="soil", rough=0.90, tile_m=2.5),
        water=ir.mat("景观·镜面水景", "#2d424b", kind="water", rough=0.06, metal=0.18, tile_m=4.0),
        mark_white=ir.mat("市政·热熔白线", "#e8e5d8", kind="paint", rough=0.50, tile_m=2.0),
        mark_yellow=ir.mat("市政·热熔黄线", "#efb93c", kind="paint", rough=0.52, tile_m=2.0),
        mark_black=ir.mat("市政·警示黑漆", "#232427", kind="paint", rough=0.56, tile_m=2.0),
        bridge_conc=ir.mat("桥梁·清水混凝土箱梁", "#9ea09c", kind="concrete", rough=0.72, tile_m=4.2),
        bridge_pier=ir.mat("桥梁·桥墩混凝土", "#8c8e8a", kind="concrete", rough=0.76, tile_m=3.6),
        bridge_rail=ir.mat("桥梁·防撞钢栏", "#666b70", kind="metal", rough=0.42, metal=0.68),
        guard_white=ir.mat("市政·京式护栏白烤漆", "#e5e4dc", kind="paint", rough=0.38, metal=0.15),
        steel_galv=ir.mat("市政·镀锌钢杆", "#969998", kind="metal", rough=0.44, metal=0.65),
        steel_dark=ir.mat("市政·深灰钢构", "#363a3e", kind="metal", rough=0.48, metal=0.58),
        sign_blue=ir.mat("市政·交通指路蓝", "#13529e", kind="paint", rough=0.36, metal=0.08),
        sign_green=ir.mat("市政·高速指路绿", "#136847", kind="paint", rough=0.36, metal=0.08),
        sign_white=ir.mat("市政·反光白字", "#fbf7e8", kind="paint", rough=0.34, emit=0.18),
        amber_refl=ir.mat("市政·反光橙黄", "#f6a924", kind="paint", rough=0.32, emit=0.12),
        lamp_warm=ir.mat("照明·高压钠灯发光面", "#ffd28e", kind="streetlamp", rough=0.2, emit=42.0),
        lamp_led=ir.mat("照明·LED路灯发光面", "#fff2dc", kind="streetlamp", rough=0.18, emit=46.0),
        sig_red=ir.mat("信号·红灯", "#ff2b1c", kind="signal", rough=0.18, emit=9.0),
        sig_green=ir.mat("信号·绿灯", "#18f0c8", kind="signal", rough=0.18, emit=7.5),
        bus_red=ir.mat("公交·北京红", "#a62424", kind="paint", rough=0.28, metal=0.22),
        glass_clear=ir.mat("市政·钢化清玻", "#9ab6be", kind="clear_glass", rough=0.08, metal=0.05),
        bark=ir.mat("植被·树皮", "#615344", kind="bark", rough=0.88, tile_m=1.4),
        leaf_green=ir.mat("植被·深绿国槐叶", "#46622f", kind="foliage", rough=0.68),
        leaf_olive=ir.mat("植被·翠绿白蜡叶", "#5e7a37", kind="foliage", rough=0.66),
        leaf_ginkgo=ir.mat("植被·秋意银杏黄绿", "#9da338", kind="foliage", rough=0.64),
        car_black=ir.mat("车辆·曜石黑金属漆", "#1b1d21", kind="car_paint", rough=0.18, metal=0.55),
        car_white=ir.mat("车辆·珍珠白车漆", "#e6e7e4", kind="car_paint", rough=0.20, metal=0.30),
        car_silver=ir.mat("车辆·星河银车漆", "#9aa0a6", kind="car_paint", rough=0.22, metal=0.72),
        car_blue=ir.mat("车辆·深海蓝车漆", "#243b5c", kind="car_paint", rough=0.20, metal=0.52),
        car_taxi_gold=ir.mat("车辆·北京出租金黄", "#dca328", kind="car_paint", rough=0.22, metal=0.35),
        car_glass=ir.mat("车辆·深色车窗", "#1e272e", kind="car_paint", rough=0.09, metal=0.35),
        car_tire=ir.mat("车辆·橡胶轮胎", "#212224", kind="plain", rough=0.85),
        headlight=ir.mat("车辆·前照大灯", "#fff6e5", kind="streetlamp", rough=0.12, emit=18.0),
        taillight=ir.mat("车辆·贯穿尾灯", "#ff1e16", kind="streetlamp", rough=0.15, emit=12.0),
        bike_yellow=ir.mat("单车·美团黄", "#f5be23", kind="paint", rough=0.32, metal=0.2),
        bike_blue=ir.mat("单车·哈啰蓝", "#1d7dfa", kind="paint", rough=0.32, metal=0.2),
        bike_cyan=ir.mat("单车·青桔青", "#16b89a", kind="paint", rough=0.32, metal=0.2),
    )


def _strip_2d(scope: TransformScope, p0: Tuple[float, float], p1: Tuple[float, float], width: float, z: float, mat: int, offset: float = 0.0) -> None:
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 0.02:
        return
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    e0, e1 = offset - 0.5 * width, offset + 0.5 * width
    scope.quad(
        (x0 + nx * e0, y0 + ny * e0, z),
        (x1 + nx * e0, y1 + ny * e0, z),
        (x1 + nx * e1, y1 + ny * e1, z),
        (x0 + nx * e1, y0 + ny * e1, z),
        mat,
    )


def _axis_line(scope: TransformScope, ax: RoadAxis, s0: float, s1: float, lat0: float, lat1: float, width: float, z: float, mat: int) -> None:
    a = ax.point_at(s0, lat0)
    b = ax.point_at(s1, lat1)
    _strip_2d(scope, (a[0], a[1]), (b[0], b[1]), width, z, mat)


def _draw_lane_arrow(scope: TransformScope, pos: Tuple[float, float, float], yaw: float, kind: str, mat: int) -> None:
    loc = scope.child(pos, yaw)
    z = 0.008
    if "S" in kind:
        pts = [(-2.4, -0.09), (1.1, -0.09), (0.5, -0.46), (2.7, 0.0), (0.5, 0.46), (1.1, 0.09), (-2.4, 0.09)]
        loc.poly3d([(x, y, z) for x, y in pts], mat)
    if "L" in kind or "R" in kind:
        sgn = 1.0 if "L" in kind else -1.0
        pts = [
            (-2.4, -0.09 * sgn),
            (0.3, -0.09 * sgn),
            (0.6, 0.55 * sgn),
            (1.2, 0.55 * sgn),
            (0.35, 1.32 * sgn),
            (-0.5, 0.55 * sgn),
            (0.05, 0.55 * sgn),
            (-0.15, 0.09 * sgn),
            (-2.4, 0.09 * sgn),
        ]
        if sgn < 0:
            pts.reverse()
        loc.poly3d([(x, y, z) for x, y in pts], mat)


def build_ground_and_avenues(ir: DistrictIR, sp: GuomaoSitePlan, m: SimpleNamespace) -> None:
    ir.category = "01_Ground_And_Streets"

    # 1. Datum slabs (no coplanar Z-fighting)
    datum = ir.batch("城市基底面_Datum")
    datum.quad((-6500, -6500, -0.045), (6500, -6500, -0.045), (6500, 6500, -0.045), (-6500, 6500, -0.045), m.ground_base)
    datum.quad((-3150, -2950, -0.024), (3150, -2950, -0.024), (3150, 2950, -0.024), (-3150, 2950, -0.024), m.ground_base)

    # 2. Surveyed primary avenues with road_profile vertex attribute for procedural tyre wear
    claimed = Polygon()
    for ax in PRIMARY_AXES:
        rb = ir.batch(f"主干道沥青_{ax.name_zh}")
        profile_attr: List[float] = []
        for idx, (s0, s1) in enumerate(zip(ax.s, ax.s[1:])):
            n_sub = max(1, int(math.ceil((s1 - s0) / 36.0)))
            for sub in range(n_sub):
                sa = s0 + (s1 - s0) * sub / n_sub
                sb = s0 + (s1 - s0) * (sub + 1) / n_sub
                wa, ea = ax.kerbs_at(sa)
                wb, eb = ax.kerbs_at(sb)
                pa_l = ax.point_at(sa, wa)[:2]
                pa_r = ax.point_at(sa, -wa)[:2]
                pb_l = ax.point_at(sb, wb)[:2]
                pb_r = ax.point_at(sb, -wb)[:2]
                sector = Polygon([pa_r, pb_r, pb_l, pa_l]).buffer(0).difference(claimed).intersection(MID_BOX)
                if sector.is_empty or sector.area < 0.1:
                    continue
                v_before = rb.buf.num_verts
                rb.paint_shapely(sector, 0.0, m.asphalt, seed_val=0.55)
                v_after = rb.buf.num_verts
                if v_after > v_before:
                    raw_v = np.asarray(rb.buf.verts[v_before * 3 : v_after * 3], dtype=np.float32).reshape(-1, 3)
                    ang = ax.angles[idx]
                    x0, y0 = ax.knots[idx][:2]
                    ca, sna = math.cos(ang), math.sin(ang)
                    u_chain = (raw_v[:, 0] - x0) * ca + (raw_v[:, 1] - y0) * sna + s0
                    lat_d = -(raw_v[:, 0] - x0) * sna + (raw_v[:, 1] - y0) * ca
                    e_interp = np.interp(u_chain, ax.s, [k[3] for k in ax.knots])
                    profile_attr.extend(np.column_stack((lat_d, e_interp, u_chain)).ravel().tolist())
        if profile_attr:
            rb.buf.point_attrs["road_profile"] = profile_attr
        claimed = shapely.union_all([claimed, ax.polygon()], grid_size=0.01)

    # 3. Residual minor OSM streets, green lawns, water, and curbed sidewalks (+0.145 m)
    minor_roads = sp.drive_surface.difference(claimed)
    ir.batch("街坊次干道_MinorRoads").paint_shapely(minor_roads, -0.003, m.asphalt_sub)
    ir.batch("城市绿地_GreenBelts").paint_shapely(sp.green_surface, -0.012, m.grass)
    ir.batch("水系河道_Water").paint_shapely(sp.water_surface, -0.010, m.water)

    sw_batch = ir.batch("人行步道与路缘石_Sidewalks")
    sw_batch.paint_shapely(sp.sidewalk_surface, 0.145, m.sidewalk, skirt_z=-0.025, skirt_mat=m.curb)
    curb_cap = sp.sidewalk_surface.intersection(sp.drive_surface.buffer(0.24, quad_segs=2))
    ir.batch("花岗岩路缘压顶_CurbTops").paint_shapely(curb_cap, 0.150, m.curb)

    # 4. Crisp road markings, red bicycle lanes, crosswalks & speed-bump checkerboards
    mk = ir.batch("道路热熔标线_Markings")
    for ax in PRIMARY_AXES:
        spans = ax.non_junction_spans(PRIMARY_AXES, margin_m=3.5)
        for sa, sb in spans:
            if sb - sa < 14.0:
                continue
            # Central dual yellow stripe
            for sgn in (-1.0, 1.0):
                _axis_line(mk, ax, sa + 2.0, sb - 2.0, sgn * 0.24, sgn * 0.24, 0.13, 0.007, m.mark_yellow)
                # Motor carriageway edge solid white line + bike lane red oxide strip on major avenues
                _, ea = ax.kerbs_at(sa)
                _, eb = ax.kerbs_at(sb)
                _axis_line(mk, ax, sa + 2.0, sb - 2.0, sgn * ea, sgn * eb, 0.16, 0.007, m.mark_white)
                wa, _ = ax.kerbs_at(sa)
                if wa - ea >= 2.6:
                    bike_lat = sgn * (ea + 0.52 * (wa - ea))
                    _axis_line(mk, ax, sa + 2.5, sb - 2.5, bike_lat, bike_lat, min(2.8, (wa - ea) * 0.78), 0.004, m.bike_red)

                # Dashed lane dividers
                n_lanes = ax.lanes_per_side
                for lane in range(1, n_lanes):
                    frac = lane / n_lanes
                    for t in np.arange(sa + 4.0, sb - 7.0, 9.0):
                        t_end = min(t + 3.6, sb - 3.0)
                        _, e0 = ax.kerbs_at(t)
                        _, e1 = ax.kerbs_at(t_end)
                        _axis_line(mk, ax, t, t_end, sgn * e0 * frac, sgn * e1 * frac, 0.14, 0.007, m.mark_white)

                # Stop bars, zebra crosswalks, and approach lane arrows at both ends of each span
                for end_s, dir_yaw in ((sa + 1.8, ax.angle_at(sa) + math.pi), (sb - 1.8, ax.angle_at(sb))):
                    if (sgn > 0 and end_s < sa + 3.0) or (sgn < 0 and end_s > sb - 3.0):
                        # Zebra bars across half-width
                        w_here, e_here = ax.kerbs_at(end_s)
                        for lat in np.arange(0.8, w_here - 0.6, 0.95):
                            p_z = ax.point_at(end_s, sgn * lat)
                            mk.child(p_z, ax.angle_at(end_s)).box((0, 0, 0.007), (3.4, 0.45, 0.004), m.mark_white)
                        # Stop line 4.2m behind zebra
                        stop_s = end_s + (4.2 if end_s < sa + 3.0 else -4.2)
                        p_a = ax.point_at(stop_s, sgn * 0.45)
                        p_b = ax.point_at(stop_s, sgn * e_here)
                        _strip_2d(mk, (p_a[0], p_a[1]), (p_b[0], p_b[1]), 0.36, 0.007, m.mark_white)
                        # Approach arrows 11m behind zebra
                        arr_s = end_s + (11.5 if end_s < sa + 3.0 else -11.5)
                        if sa + 6.0 < arr_s < sb - 6.0:
                            for lane in range(n_lanes):
                                lat_c = sgn * e_here * ((lane + 0.5) / n_lanes)
                                kind = "L" if lane == 0 else ("SR" if lane == n_lanes - 1 else "S")
                                _draw_lane_arrow(mk, ax.point_at(arr_s, lat_c), dir_yaw, kind, m.mark_white)

    # Foreground yellow-black checkerboard speed-bump crosswalk on East 3rd Ring service road near Guanghua Rd (matching photo 03_skyline.jpg!)
    for y_chk in (148.0, 218.0):
        for side_x in (-92.5, -43.5):
            chk = mk.child((side_x, y_chk, 0.008), 0.0)
            for ix in range(-7, 8):
                for iy in range(-2, 3):
                    mat_c = m.mark_yellow if (ix + iy) % 2 == 0 else m.mark_black
                    chk.box((ix * 0.48, iy * 0.48, 0.0), (0.46, 0.46, 0.006), mat_c)


def build_cbd_central_park(ir: DistrictIR, sp: GuomaoSitePlan, m: SimpleNamespace) -> None:
    """Manicured CBD Central Green Park & axial reflecting pools south of Samsung Tower & CITIC China Zun."""
    ir.category = "02_CBD_Central_Park"
    pk = ir.batch("CBD中央绿地广场与水景_CBDPark")

    # Grand axial stone promenade running N-S from Jianguo Rd (y=-328) toward Samsung/China Zun (y=-28)
    prom = box(145.0, -326.0, 355.0, -26.0).difference(sp.drive_surface.buffer(2.0)).difference(sp.footprints_union.buffer(2.0))
    pk.paint_shapely(prom, 0.165, m.plaza_light, skirt_z=-0.01, skirt_mat=m.curb)

    # Twin long dark-granite reflecting pools mirroring China Zun & CCTV
    for x0, x1, y0, y1 in ((272.0, 336.0, -275.0, -72.0), (168.0, 218.0, -265.0, -82.0)):
        pool_outer = box(x0, y0, x1, y1)
        if pool_outer.intersects(sp.drive_surface) or pool_outer.intersects(sp.footprints_union):
            continue
        pool_inner = box(x0 + 1.2, y0 + 1.2, x1 - 1.2, y1 - 1.2)
        rim = pool_outer.difference(pool_inner)
        pk.extrude_shapely(rim, 0.16, 0.46, wall_mat=m.plaza_dark, top_mat=m.plaza_dark)
        pk.paint_shapely(pool_inner, 0.36, m.water)
        pk.paint_shapely(pool_inner, 0.17, m.plaza_dark)

    # Stepped geometric boxwood hedge parterres & granite seating walls (seen in photo 03_skyline.jpg!)
    for row_y in np.arange(-305.0, -45.0, 34.0):
        for bx0, bx1 in ((98.0, 140.0), (226.0, 264.0), (360.0, 404.0)):
            bed = box(bx0, row_y, bx1, row_y + 22.0)
            if bed.intersects(sp.drive_surface.buffer(2.5)) or bed.intersects(sp.footprints_union.buffer(2.0)):
                continue
            pk.extrude_shapely(bed, 0.15, 0.48, wall_mat=m.plaza_dark, top_mat=m.grass)
            inner_hedge = bed.buffer(-1.8)
            if not inner_hedge.is_empty:
                pk.extrude_shapely(inner_hedge, 0.48, 0.92, wall_mat=m.hedge, top_mat=m.hedge)


def _extrude_viaduct_ribbon(
    ir: DistrictIR,
    name: str,
    center_pts_3d: Sequence[Tuple[float, float, float]],
    deck_width: float,
    girder_depth: float,
    m: SimpleNamespace,
    pier_every_m: float = 34.0,
    twin_piers: bool = True,
    lanes_each_way: int = 3,
    is_oneway_ramp: bool = False,
) -> List[Tuple[float, float, float, float]]:
    """Extrudes a smooth 3D elevated highway bridge deck, box-girder soffit, parapets, lane markings, and piers.
    Returns sampled vehicle spawn poses (x, y, z_deck, yaw) along the deck.
    """
    vb = ir.batch(name)
    hw = deck_width * 0.5
    bw = hw * 0.74
    n_pts = len(center_pts_3d)
    if n_pts < 2:
        return []

    tangents: List[Tuple[float, float]] = []
    cum_s: List[float] = [0.0]
    for i in range(n_pts):
        p_prev = center_pts_3d[max(0, i - 1)]
        p_next = center_pts_3d[min(n_pts - 1, i + 1)]
        dx, dy = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        L = max(1e-6, math.hypot(dx, dy))
        tangents.append((dx / L, dy / L))
        if i > 0:
            cum_s.append(cum_s[-1] + math.hypot(center_pts_3d[i][0] - center_pts_3d[i - 1][0], center_pts_3d[i][1] - center_pts_3d[i - 1][1]))

    # Cross-section profile points (lateral, dz):
    # 0: left parapet outer top (+hw, +1.05)
    # 1: left parapet inner top (+hw-0.42, +1.05)
    # 2: left deck edge (+hw-0.42, 0.0)
    # 3: right deck edge (-hw+0.42, 0.0)
    # 4: right parapet inner top (-hw+0.42, +1.05)
    # 5: right parapet outer top (-hw, +1.05)
    # 6: right overhang soffit (-hw, -0.38)
    # 7: right box-girder bottom (-bw, -girder_depth)
    # 8: left box-girder bottom (+bw, -girder_depth)
    # 9: left overhang soffit (+hw, -0.38)
    sec_mats = [
        m.bridge_conc,  # 0-1 left parapet cap
        m.bridge_conc,  # 1-2 left parapet inner wall
        m.asphalt,      # 2-3 asphalt road deck
        m.bridge_conc,  # 3-4 right parapet inner wall
        m.bridge_conc,  # 4-5 right parapet cap
        m.bridge_conc,  # 5-6 right parapet outer fascia
        m.bridge_conc,  # 6-7 right soffit haunch
        m.bridge_conc,  # 7-8 girder bottom soffit
        m.bridge_conc,  # 8-9 left soffit haunch
        m.bridge_conc,  # 9-0 left parapet outer fascia
    ]

    rings_3d: List[List[Tuple[float, float, float]]] = []
    for (cx, cy, cz), (tx, ty) in zip(center_pts_3d, tangents):
        nx, ny = -ty, tx
        gd = min(girder_depth, max(0.25, cz + 0.02))
        oh = min(0.38, gd * 0.45)
        prof = [
            (hw, 1.02),
            (hw - 0.42, 1.02),
            (hw - 0.42, 0.0),
            (-hw + 0.42, 0.0),
            (-hw + 0.42, 1.02),
            (-hw, 1.02),
            (-hw, -oh),
            (-bw, -gd),
            (bw, -gd),
            (hw, -oh),
        ]
        rings_3d.append([(cx + nx * lat, cy + ny * lat, cz + dz) for lat, dz in prof])

    all_verts = [pt for ring in rings_3d for pt in ring]
    all_faces = []
    face_mats = []
    k = 10
    for i in range(n_pts - 1):
        b0 = i * k
        b1 = (i + 1) * k
        for j in range(k):
            jn = (j + 1) % k
            all_faces.append((b0 + j, b1 + j, b1 + jn, b0 + jn))
            face_mats.append(sec_mats[j])
    vb.mesh(all_verts, all_faces, face_mats, smooth=False)

    # Central Jersey divider barrier (for 2-way viaducts), steel handrail top bars, markings & piers
    car_poses: List[Tuple[float, float, float, float]] = []
    next_pier_s = pier_every_m * 0.6
    next_lamp_s = 14.0

    for i in range(n_pts - 1):
        x0, y0, z0 = center_pts_3d[i]
        x1, y1, z1 = center_pts_3d[i + 1]
        s0, s1 = cum_s[i], cum_s[i + 1]
        seg_len = max(1e-5, s1 - s0)
        yaw = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(yaw), math.cos(yaw)
        xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)

        # Steel top handrail along both parapets
        for sgn in (-1.0, 1.0):
            lat = sgn * (hw - 0.21)
            vb.beam(
                (x0 + nx * lat, y0 + ny * lat, z0 + 1.24),
                (x1 + nx * lat, y1 + ny * lat, z1 + 1.24),
                0.09,
                0.08,
                m.bridge_rail,
            )

        if not is_oneway_ramp:
            # Central concrete divider barrier
            vb.beam((x0, y0, z0 + 0.42), (x1, y1, z1 + 0.42), 0.56, 0.84, m.bridge_conc)
            for sgn in (-1.0, 1.0):
                usable = hw - 0.85
                for ln in range(1, lanes_each_way):
                    lat = sgn * (0.45 + usable * (ln / lanes_each_way))
                    if i % 2 == 0:
                        vb.beam(
                            (x0 + nx * lat, y0 + ny * lat, z0 + 0.012),
                            (x1 + nx * lat, y1 + ny * lat, z1 + 0.012),
                            0.14,
                            0.015,
                            m.mark_white,
                        )
                if seg_len >= 6.0 and i % 3 == 1:
                    lane_idx = (i // 3) % lanes_each_way
                    lat_c = sgn * (0.45 + usable * ((lane_idx + 0.5) / lanes_each_way))
                    car_yaw = yaw if sgn < 0 else yaw + math.pi
                    # Right-hand traffic: -ny/+nx right side is sgn = -1 along +tangent
                    car_poses.append((xm + nx * lat_c, ym + ny * lat_c, zm + 0.01, car_yaw))
        else:
            if i % 2 == 0:
                vb.beam((x0, y0, z0 + 0.012), (x1, y1, z1 + 0.012), 0.13, 0.015, m.mark_white)
            if seg_len >= 5.0 and i % 4 == 2:
                car_poses.append((xm - nx * 1.6, ym - ny * 1.6, zm + 0.01, yaw))

        # Sculpted bridge piers where soffit clears ground (z >= 3.2 m)
        while next_pier_s <= s1:
            frac = (next_pier_s - s0) / seg_len
            px = x0 + (x1 - x0) * frac
            py = y0 + (y1 - y0) * frac
            pz = z0 + (z1 - z0) * frac
            soffit_z = pz - girder_depth
            if soffit_z >= 2.8:
                # Avoid dropping piers directly in the exact center of the cross-road deck
                if not (abs(px - (-70.0)) < 14.0 and abs(py - (-385.0)) < 15.0 and pz > 10.0):
                    p_scope = vb.child((px, py, 0.0), yaw)
                    # Hammerhead cross-beam cap
                    p_scope.box((0.0, 0.0, soffit_z - 0.55), (2.4, bw * 1.88, 1.15), m.bridge_pier)
                    if twin_piers and deck_width >= 15.0:
                        for sgn in (-1.0, 1.0):
                            off_y = sgn * bw * 0.58
                            p_scope.cylinder((0.0, off_y, -0.05), (0.0, off_y, soffit_z - 1.05), 1.02, m.bridge_pier, segments=16, r2=1.14)
                    else:
                        p_scope.cylinder((0.0, 0.0, -0.05), (0.0, 0.0, soffit_z - 1.05), 1.15, m.bridge_pier, segments=16, r2=1.32)
            next_pier_s += pier_every_m

        # Bridge deck streetlamps
        while next_lamp_s <= s1:
            frac = (next_lamp_s - s0) / seg_len
            lx = x0 + (x1 - x0) * frac
            ly = y0 + (y1 - y0) * frac
            lz = z0 + (z1 - z0) * frac
            if lz >= 2.2:
                for sgn in (-1.0, 1.0) if not is_oneway_ramp else (1.0,):
                    lat = sgn * (hw - 0.22)
                    lamp_yaw = yaw + (0.0 if sgn > 0 else math.pi)
                    ir.add_instance("bj_bridge_lamp", (lx + nx * lat, ly + ny * lat, lz + 1.02), lamp_yaw, 1.0, category="03_Guomao_Overpass")
            next_lamp_s += 36.0

    return car_poses


def _ramp_profile_points(
    xy_ctrl: Sequence[Tuple[float, float]],
    z_start: float,
    z_end: float,
    n_samples: int = 24,
) -> List[Tuple[float, float, float]]:
    """Generates smooth Chaikin-subdivided 2D curve with smoothstep S-curve vertical transition."""
    pts = [(float(x), float(y)) for x, y in xy_ctrl]
    for _ in range(3):
        nxt = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            nxt.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            nxt.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        nxt.append(pts[-1])
        pts = nxt
    ls = LineString(pts)
    out: List[Tuple[float, float, float]] = []
    for i in range(n_samples + 1):
        t = i / n_samples
        pt = ls.interpolate(t, normalized=True)
        smooth_t = t * t * (3.0 - 2.0 * t)
        out.append((pt.x, pt.y, z_start + (z_end - z_start) * smooth_t))
    return out


def _height_span_samples(
    ax_pts: Sequence[Tuple[float, float]],
    s_up0: float,
    s_up1: float,
    s_dn0: float,
    s_dn1: float,
    z_peak: float,
    step_m: float = 12.0,
) -> List[Tuple[float, float, float]]:
    ls = LineString(ax_pts)
    total = ls.length
    out: List[Tuple[float, float, float]] = []
    for s in np.arange(0.0, total + 0.1, step_m):
        s_c = min(total, float(s))
        p = ls.interpolate(s_c)
        if s_c <= s_up0 or s_c >= s_dn1:
            z = 0.05
        elif s_c < s_up1:
            t = (s_c - s_up0) / max(1e-5, s_up1 - s_up0)
            z = z_peak * (t * t * (3.0 - 2.0 * t))
        elif s_c <= s_dn0:
            z = z_peak
        else:
            t = (s_c - s_dn0) / max(1e-5, s_dn1 - s_dn0)
            z = z_peak * (1.0 - t * t * (3.0 - 2.0 * t))
        if z >= 0.08:
            out.append((p.x, p.y, z))
    return out


def build_guomao_overpass(ir: DistrictIR, m: SimpleNamespace) -> List[Tuple[float, float, float, float]]:
    """Constructs the multi-level Guomao Bridge Interchange, East 3rd Ring Elevated Viaduct, and Pedestrian Skybridges."""
    ir.category = "03_Guomao_Overpass"
    bridge_cars: List[Tuple[float, float, float, float]] = []

    # Bridge deck streetlamp prototype
    bl = ir.batch("桥梁路灯原型_BridgeLamp", proto_id="bj_bridge_lamp")
    bl.cylinder((0, 0, 0), (0, 0, 7.6), 0.085, m.steel_galv, segments=10, r2=0.06)
    bl.beam((0, 0, 7.55), (0, -1.85, 8.05), 0.08, 0.08, m.steel_galv)
    bl.box((0, -2.05, 8.08), (0.32, 0.62, 0.12), m.steel_dark)
    bl.box((0, -2.05, 8.01), (0.26, 0.50, 0.04), m.lamp_led)

    # 1. Layer 1A (z = +6.2 m): Jianguomenwai Ave / Jianguo Rd East-West Flyover across Guomao Bridge
    ew_pts = _height_span_samples([(-510.0, -384.0), (-70.0, -385.0), (370.0, -382.0)], 0.0, 155.0, 725.0, 880.0, z_peak=6.2, step_m=11.0)
    bridge_cars.extend(_extrude_viaduct_ribbon(ir, "国贸桥东西向跨线主桥_JianguoFlyover", ew_pts, deck_width=23.0, girder_depth=1.65, m=m, pier_every_m=34.0, lanes_each_way=3))

    # 2. Layer 2 (z = +12.4 m): East 3rd Ring Road High-Level North-South Viaduct over Guomao Bridge
    ns_south_pts = _height_span_samples([(-88.0, -920.0), (-76.0, -640.0), (-70.0, -385.0), (-68.5, -135.0), (-68.0, -18.0)], 0.0, 185.0, 745.0, 902.0, z_peak=12.4, step_m=11.0)
    bridge_cars.extend(_extrude_viaduct_ribbon(ir, "东三环国贸三层主高架_3rdRingHighViaduct", ns_south_pts, deck_width=23.5, girder_depth=1.85, m=m, pier_every_m=36.0, lanes_each_way=3))

    # 3. Layer 1B (z = +6.1 m): East 3rd Ring Road Viaduct over Guanghua Rd (prominent in foreground of ref photo 03_skyline.jpg!)
    ns_north_pts = _height_span_samples([(-68.0, -12.0), (-67.5, 90.0), (-67.0, 184.0), (-69.0, 315.0), (-71.5, 445.0)], 0.0, 105.0, 345.0, 457.0, z_peak=6.1, step_m=10.0)
    bridge_cars.extend(_extrude_viaduct_ribbon(ir, "东三环跨光华路高架桥_3rdRingGuanghuaViaduct", ns_north_pts, deck_width=22.5, girder_depth=1.55, m=m, pier_every_m=32.0, lanes_each_way=3))

    # 4. Four sweeping directional interchange ramps around Guomao Bridge (-70, -385)
    ramps = [
        ("国贸桥东北匝道_RampNE", [(-56.0, -195.0), (-42.0, -295.0), (18.0, -352.0), (145.0, -369.0)], 9.8, 6.2),
        ("国贸桥西北匝道_RampNW", [(-245.0, -371.0), (-145.0, -352.0), (-96.0, -295.0), (-83.0, -195.0)], 6.2, 9.8),
        ("国贸桥东南匝道_RampSE", [(145.0, -399.0), (22.0, -418.0), (-42.0, -478.0), (-57.0, -585.0)], 6.2, 10.2),
        ("国贸桥西南匝道_RampSW", [(-86.0, -585.0), (-102.0, -478.0), (-152.0, -418.0), (-255.0, -398.0)], 10.2, 6.2),
    ]
    for rname, rctrl, z0, z1 in ramps:
        rpts = _ramp_profile_points(rctrl, z0, z1, n_samples=22)
        bridge_cars.extend(_extrude_viaduct_ribbon(ir, rname, rpts, deck_width=8.2, girder_depth=1.25, m=m, pier_every_m=28.0, twin_piers=False, is_oneway_ramp=True))

    # 5. Modern Glass-and-Steel Beijing Pedestrian Skybridges across Jianguomenwai Ave & East 3rd Ring
    sb = ir.batch("国贸人行过街天桥_PedestrianSkybridges")
    for (bx, by, span_len, yaw, label) in [
        (-442.0, -382.0, 56.0, math.pi * 0.5, "国贸商城 · 银泰连廊"),
        (-68.0, -12.0, 54.0, 0.0, "景辉街 · 国贸CBD"),
    ]:
        loc = sb.child((bx, by, 0.0), yaw)
        z_walk = 5.65
        loc.box((0, 0, z_walk - 0.32), (span_len, 4.6, 0.65), m.bridge_conc)
        loc.box((0, 0, z_walk + 0.04), (span_len - 0.4, 4.2, 0.08), m.plaza_dark)
        # Glass side balustrades + silver steel portal frames + canopy roof
        for side in (-1.0, 1.0):
            loc.box((0, side * 2.12, z_walk + 0.62), (span_len, 0.08, 1.18), m.glass_clear)
            loc.box((0, side * 2.14, z_walk + 1.24), (span_len, 0.14, 0.09), m.steel_galv)
        loc.box((0, 0, z_walk + 2.85), (span_len + 1.2, 5.1, 0.18), m.steel_galv)
        for sx in np.arange(-span_len * 0.46, span_len * 0.47, 5.2):
            for side in (-1.0, 1.0):
                loc.beam((sx, side * 2.15, z_walk), (sx, side * 2.35, z_walk + 2.82), 0.16, 0.16, m.steel_dark)
        # End support columns & staircases
        for end_s in (-1.0, 1.0):
            ex = end_s * (span_len * 0.5 - 2.2)
            for side in (-1.3, 1.3):
                loc.cylinder((ex, side, 0.0), (ex, side, z_walk - 0.6), 0.48, m.bridge_pier, segments=12)
            # Stair flight descending along avenue sidewalk
            for step_i in range(18):
                frac = step_i / 18.0
                loc.box((ex + end_s * 2.0, 3.6 + frac * 9.5, (1.0 - frac) * (z_walk - 0.2)), (2.4, 0.62, 0.28), m.bridge_conc)
        # Bridge fascia blue directional plaque with 3D text
        for face_s, tyaw in ((-1.0, 0.0), (1.0, math.pi)):
            pl = loc.child((0.0, face_s * 2.42, z_walk - 0.28), tyaw if face_s < 0 else math.pi)
            pl.box((0, 0, 0), (8.6, 0.12, 0.92), m.sign_blue)
            pl.text_3d(label, (0, -0.08, 0.0), 0.42, m.sign_white, max_width=7.6, depth=0.04)

    return bridge_cars


def _register_municipal_prototypes(ir: DistrictIR, m: SimpleNamespace) -> None:
    ir.category = "04_Prototypes"

    # 1. Beijing signature white arched median guardrail (3.2m bay, 13 U-top arches)
    gr = ir.batch("京式白色圆拱护栏_Guardrail", proto_id="bj_guardrail")
    bay = 3.2
    gr.box((bay * 0.5, 0.0, 0.16), (bay - 0.04, 0.045, 0.042), m.guard_white)
    gr.box((bay * 0.5, 0.0, 0.92), (bay - 0.04, 0.040, 0.036), m.guard_white)
    for i in range(13):
        cx = (i + 0.5) * (bay / 13.0)
        r = 0.095
        gr.cylinder((cx - r, 0, 0.16), (cx - r, 0, 0.98), 0.016, m.guard_white, segments=6)
        gr.cylinder((cx + r, 0, 0.16), (cx + r, 0, 0.98), 0.016, m.guard_white, segments=6)
        for a_i in range(4):
            a0 = math.pi * a_i / 4.0
            a1 = math.pi * (a_i + 1) / 4.0
            gr.cylinder(
                (cx + math.cos(a0) * r, 0, 0.98 + math.sin(a0) * r),
                (cx + math.cos(a1) * r, 0, 0.98 + math.sin(a1) * r),
                0.016,
                m.guard_white,
                segments=6,
            )
    # Post & cast-iron base foot + reflective band
    gr.box((0.0, 0.0, 0.04), (0.22, 0.38, 0.08), m.steel_dark)
    gr.box((0.0, 0.0, 0.58), (0.06, 0.06, 1.08), m.guard_white)
    gr.box((0.0, 0.0, 0.96), (0.066, 0.066, 0.12), m.amber_refl)

    # Crash end-bollard
    eb = ir.batch("防撞黄黑端头桶_EndBollard", proto_id="bj_endbollard")
    eb.cylinder((0, 0, 0), (0, 0, 0.12), 0.22, m.car_tire, segments=12)
    eb.cylinder((0, 0, 0.12), (0, 0, 0.88), 0.16, m.amber_refl, segments=12, r2=0.14)
    for hz in (0.28, 0.58):
        eb.cylinder((0, 0, hz), (0, 0, hz + 0.13), 0.163, m.mark_black, segments=12)

    # 2. Double & Single Swan-Neck Beijing Avenue Streetlamps
    for pid, h_pole, arms in (("bj_lamp_double", 11.8, (-1.0, 1.0)), ("bj_lamp_single", 9.6, (1.0,))):
        lp = ir.batch(f"北京弯臂路灯_{pid}", proto_id=pid)
        lp.cylinder((0, 0, 0), (0, 0, 0.95), 0.16, m.steel_dark, segments=12, r2=0.13)
        lp.cylinder((0, 0, 0.95), (0, 0, h_pole - 0.8), 0.12, m.steel_galv, segments=12, r2=0.075)
        for side in arms:
            arm_pts = [(0.0, 0.0, h_pole - 1.3), (0.0, side * 0.45, h_pole - 0.45), (0.0, side * 1.45, h_pole + 0.22), (0.0, side * 2.55, h_pole + 0.48)]
            for p0, p1 in zip(arm_pts, arm_pts[1:]):
                lp.cylinder(p0, p1, 0.048, m.steel_galv, segments=8)
            lp.box((0.0, side * 2.75, h_pole + 0.52), (0.34, 0.68, 0.12), m.steel_dark)
            lp.box((0.0, side * 2.75, h_pole + 0.45), (0.28, 0.54, 0.045), m.lamp_warm if len(arms) == 2 else m.lamp_led)

    # 3. Cantilever Traffic Signal Gantry
    sg = ir.batch("八角悬臂信号灯_SignalGantry", proto_id="bj_signal_gantry")
    sg.cylinder((0, 0, 0), (0, 0, 6.8), 0.15, m.steel_galv, segments=8, r2=0.12)
    sg.cylinder((0, 0, 6.1), (0, 7.2, 6.1), 0.095, m.steel_galv, segments=8, r2=0.075)
    sg.cylinder((0, 0, 6.55), (0, 7.2, 6.55), 0.055, m.steel_galv, segments=8)
    for y_sig in (3.6, 6.5):
        sg.box((-0.18, y_sig, 6.12), (0.14, 0.44, 1.18), m.steel_dark)
        sg.cylinder((-0.26, y_sig, 6.46), (-0.29, y_sig, 6.46), 0.13, m.sig_red, segments=14)
        sg.cylinder((-0.26, y_sig, 5.78), (-0.29, y_sig, 5.78), 0.13, m.sig_green, segments=14)

    # 4. Beijing Modern Bus Shelter & Green Hedge Planter Trough
    bs = ir.batch("北京公交候车亭_BusShelter", proto_id="bj_bus_shelter")
    bs.box((0, 0, 2.76), (7.6, 1.85, 0.14), m.steel_dark)
    bs.box((0, 0, 2.84), (7.7, 1.92, 0.05), m.bus_red)
    for x_col in (-3.3, 0.0, 3.3):
        bs.cylinder((x_col, 0.65, 0), (x_col, 0.65, 2.72), 0.075, m.steel_galv, segments=10)
    bs.box((-1.65, 0.65, 1.38), (2.9, 0.14, 2.15), m.sign_white)
    bs.box((1.65, 0.65, 1.38), (2.9, 0.06, 2.15), m.glass_clear)
    bs.box((1.65, 0.22, 0.46), (2.4, 0.42, 0.07), m.steel_galv)

    ht = ir.batch("沿街冬青绿篱箱_HedgeTrough", proto_id="bj_hedge_trough")
    ht.box((0, 0, 0.22), (2.95, 0.96, 0.44), m.steel_dark)
    ht.box((0, 0, 0.62), (2.82, 0.84, 0.48), m.hedge)

    # 5. Procedural 3D Beijing Street Trees (Ash, Scholar Tree, Golden-Green Ginkgo) — Organic multi-ring leaf puffs
    rng = random.Random(202608)

    def _organic_leaf_puff(scope: TransformScope, cx: float, cy: float, cz: float, rx: float, rz: float, mat: int) -> None:
        # 3-latitude-band 26-vertex perturbed organic foliage cluster (48 triangles, smooth shading)
        n_az = 8
        verts = []
        for lat_deg in (-38.0, 0.0, 38.0):
            lat = math.radians(lat_deg)
            cl, sl = math.cos(lat), math.sin(lat)
            for k in range(n_az):
                az = 2.0 * math.pi * k / n_az + (0.2 if lat_deg != 0 else 0.0)
                jit = rng.uniform(0.82, 1.18)
                verts.append((cx + rx * cl * math.cos(az) * jit, cy + rx * cl * math.sin(az) * jit, cz + rz * sl * jit))
        top_idx = len(verts)
        verts.append((cx + rng.uniform(-0.1, 0.1), cy + rng.uniform(-0.1, 0.1), cz + rz * rng.uniform(0.92, 1.08)))
        bot_idx = len(verts)
        verts.append((cx, cy, cz - rz * 0.78))
        faces = []
        for k in range(n_az):
            kn = (k + 1) % n_az
            # Bottom cap to band 0
            faces.append((kn, k, bot_idx))
            # Band 0 to band 1
            faces.append((k, kn, n_az + kn, n_az + k))
            # Band 1 to band 2
            faces.append((n_az + k, n_az + kn, 2 * n_az + kn, 2 * n_az + k))
            # Band 2 to top cap
            faces.append((2 * n_az + k, 2 * n_az + kn, top_idx))
        scope.mesh(verts, faces, mat, smooth=True)

    for _t_idx, (pid, h_tree, leaf_mats) in enumerate([
        ("tree_ash", 8.8, [m.leaf_green, m.leaf_olive]),
        ("tree_scholar", 10.6, [m.leaf_green, m.leaf_green, m.leaf_olive]),
        ("tree_ginkgo", 9.6, [m.leaf_ginkgo, m.leaf_olive, m.leaf_ginkgo]),
    ]):
        tb = ir.batch(f"北京行道树_{pid}", proto_id=pid)
        trunk_top = h_tree * 0.36
        tb.cylinder((0, 0, -0.05), (0.06, -0.04, trunk_top), 0.21, m.bark, segments=10, r2=0.13)
        n_boughs = 7
        for b_i in range(n_boughs):
            ang = 2.0 * math.pi * b_i / n_boughs + rng.uniform(-0.20, 0.20)
            rad = h_tree * rng.uniform(0.16, 0.27)
            bz = trunk_top + h_tree * rng.uniform(0.24, 0.44)
            bx, by = math.cos(ang) * rad, math.sin(ang) * rad
            tb.cylinder((0.04, -0.02, trunk_top - 0.25), (bx * 0.80, by * 0.80, bz * 0.90), 0.085, m.bark, segments=7, r2=0.032)
            for _sub in range(6):
                px = bx + rng.uniform(-0.85, 0.85)
                py = by + rng.uniform(-0.85, 0.85)
                pz = bz + rng.uniform(-0.55, 1.05)
                rx = rng.uniform(0.62, 1.12)
                rz = rx * rng.uniform(0.68, 0.92)
                _organic_leaf_puff(tb, px, py, pz, rx, rz, rng.choice(leaf_mats))
        _organic_leaf_puff(tb, 0.0, 0.0, h_tree * 0.86, 1.15, 0.95, leaf_mats[0])

    # 6. Shared Bicycles (Meituan Yellow, Hello Blue, Qingju Cyan)
    for pid, bmat in (("bike_yellow", m.bike_yellow), ("bike_blue", m.bike_blue), ("bike_cyan", m.bike_cyan)):
        bk = ir.batch(f"共享单车_{pid}", proto_id=pid)
        for wx in (-0.54, 0.54):
            bk.cylinder((wx, -0.03, 0.32), (wx, 0.03, 0.32), 0.31, m.car_tire, segments=14)
            bk.cylinder((wx, -0.035, 0.32), (wx, 0.035, 0.32), 0.23, m.steel_galv, segments=12)
        bk.beam((-0.54, 0, 0.32), (-0.05, 0, 0.56), 0.04, 0.04, bmat)
        bk.beam((-0.05, 0, 0.56), (0.44, 0, 0.68), 0.045, 0.045, bmat)
        bk.beam((0.54, 0, 0.32), (0.38, 0, 0.96), 0.04, 0.04, bmat)
        bk.beam((0.38, -0.26, 0.96), (0.38, 0.26, 0.96), 0.035, 0.035, m.steel_dark)
        bk.box((-0.12, 0, 0.76), (0.24, 0.15, 0.07), m.car_tire)
        bk.box((0.50, 0, 0.78), (0.24, 0.32, 0.20), bmat)

    # 7. Beijing Traffic Fleet Prototypes (Sedans, SUVs, Beijing Taxi, Beijing Articulated Public Bus)
    # Local +X = forward travel direction, wheels contact z = 0.00
    def _build_car(pid: str, body_mat: int, roof_mat: int, length: float, width: float, h_hood: float, h_roof: float, is_suv: bool = False) -> None:
        cb = ir.batch(f"机动车原型_{pid}", proto_id=pid)
        hw = width * 0.5
        hl = length * 0.5
        # Lofted longitudinal side-profile extruded laterally for realistic automotive greenhouse silhouette
        if is_suv:
            prof_xz = [
                (-hl, 0.24), (-hl + 0.08, h_hood + 0.12), (-hl + 0.32, h_roof - 0.04),
                (hl * 0.22, h_roof), (hl * 0.52, h_hood + 0.04), (hl - 0.06, h_hood - 0.08),
                (hl, 0.22), (-hl, 0.22),
            ]
        else:
            prof_xz = [
                (-hl, 0.20), (-hl + 0.12, h_hood + 0.06), (-hl * 0.56, h_hood + 0.10),
                (-hl * 0.28, h_roof), (hl * 0.18, h_roof), (hl * 0.50, h_hood + 0.04),
                (hl - 0.06, h_hood - 0.10), (hl, 0.19),
            ]
        n = len(prof_xz)
        verts = [(x, -hw, z) for x, z in prof_xz] + [(x, hw, z) for x, z in prof_xz]
        faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        cb.mesh(verts, faces, body_mat, smooth=False)
        # Cabin glass block slightly proud on sides/windshield
        cb.box((-hl * 0.06, 0.0, (h_hood + h_roof) * 0.52), (length * 0.50, width * 0.89, (h_roof - h_hood) * 0.84), m.car_glass)
        cb.box((-hl * 0.05, 0.0, h_roof - 0.02), (length * 0.36, width * 0.84, 0.05), roof_mat)
        # 4 wheels touching z = 0.0
        wb = length * 0.31
        r_w = 0.34 if is_suv else 0.31
        for wx in (-wb, wb):
            for sgn in (-1.0, 1.0):
                wy0 = sgn * (hw - 0.18)
                wy1 = sgn * (hw + 0.02)
                cb.cylinder((wx, wy0, r_w), (wx, wy1, r_w), r_w, m.car_tire, segments=16)
                cb.cylinder((wx, wy1 - sgn * 0.01, r_w), (wx, wy1 + sgn * 0.008, r_w), r_w * 0.62, m.car_silver, segments=12)
        # Headlights (+X front) & Taillight bar (-X rear)
        for sgn in (-1.0, 1.0):
            cb.box((hl - 0.03, sgn * hw * 0.66, h_hood - 0.16), (0.08, 0.36, 0.14), m.headlight)
        cb.box((-hl + 0.02, 0.0, h_hood - 0.04), (0.07, width * 0.84, 0.12), m.taillight)

    _build_car("car_sedan_black", m.car_black, m.car_black, 4.78, 1.86, 0.88, 1.44)
    _build_car("car_sedan_white", m.car_white, m.car_glass, 4.72, 1.84, 0.86, 1.43)
    _build_car("car_sedan_silver", m.car_silver, m.car_silver, 4.82, 1.86, 0.88, 1.45)
    _build_car("car_suv_blue", m.car_blue, m.car_blue, 4.88, 1.94, 1.02, 1.72, is_suv=True)
    _build_car("car_taxi_bj", m.car_taxi_gold, m.car_blue, 4.68, 1.82, 0.86, 1.44)

    # Beijing Public Transport Crimson-Red & White Bus (12.0 m)
    bus = ir.batch("北京公交车_BusBJ", proto_id="bus_bj")
    bus.box((0.0, 0.0, 1.72), (11.8, 2.52, 2.76), m.car_white)
    bus.box((0.0, 0.0, 0.82), (11.84, 2.54, 0.96), m.bus_red)
    bus.box((0.0, 0.0, 2.94), (11.82, 2.53, 0.32), m.bus_red)
    bus.box((0.1, 0.0, 2.02), (11.2, 2.55, 1.24), m.car_glass)
    bus.box((0.4, 0.0, 3.20), (4.6, 1.65, 0.24), m.car_white)
    for wx in (-3.4, 3.5):
        for sgn in (-1.0, 1.0):
            bus.cylinder((wx, sgn * 1.05, 0.48), (wx, sgn * 1.28, 0.48), 0.48, m.car_tire, segments=16)
            bus.cylinder((wx, sgn * 1.26, 0.48), (wx, sgn * 1.29, 0.48), 0.28, m.car_silver, segments=12)
    for sgn in (-1.0, 1.0):
        bus.box((5.89, sgn * 0.88, 0.76), (0.09, 0.42, 0.22), m.headlight)
        bus.box((-5.89, sgn * 0.92, 0.88), (0.09, 0.36, 0.34), m.taillight)
    bus.box((5.91, 0.0, 2.86), (0.06, 1.62, 0.26), m.amber_refl)


def _build_highway_gantry_sign(
    scope: TransformScope,
    pos: Tuple[float, float, float],
    yaw: float,
    span_w: float,
    lines_zh: Tuple[str, str],
    m: SimpleNamespace,
    green_highway: bool = False,
) -> None:
    """Overhead steel truss portal/cantilever directional sign with 3D extruded Beijing highway lettering."""
    g = scope.child(pos, yaw)
    # Twin vertical steel support posts + horizontal truss
    g.cylinder((0, 0, 0), (0, 0, 7.6), 0.19, m.steel_galv, segments=12, r2=0.16)
    g.cylinder((0, span_w, 0), (0, span_w, 7.6), 0.19, m.steel_galv, segments=12, r2=0.16)
    for hz in (6.1, 7.3):
        g.cylinder((0, -0.3, hz), (0, span_w + 0.3, hz), 0.10, m.steel_galv, segments=10)
    for y_tr in np.arange(0.6, span_w - 0.3, 1.4):
        g.cylinder((0, y_tr, 6.1), (0, y_tr + 0.7, 7.3), 0.045, m.steel_galv, segments=6)

    board_w = min(span_w - 2.2, 9.6)
    board_h = 2.45
    board_mat = m.sign_green if green_highway else m.sign_blue
    yc = span_w * 0.5
    # Sign board faces -X (approaching drivers travel +X? Let's face -Y in local child rotated -pi/2)
    b_loc = g.child((-0.18, yc, 6.72), -math.pi * 0.5)
    b_loc.box((0, 0, 0), (board_w + 0.18, 0.12, board_h + 0.18), m.sign_white)
    b_loc.box((0, -0.02, 0), (board_w, 0.13, board_h), board_mat)
    b_loc.text_3d(lines_zh[0], (0, -0.10, 0.48), 0.48, m.sign_white, max_width=board_w - 0.8, depth=0.045)
    b_loc.text_3d(lines_zh[1], (0, -0.10, -0.38), 0.36, m.sign_white, max_width=board_w - 1.0, depth=0.040)


def build_municipal_and_streetlife(
    ir: DistrictIR,
    sp: GuomaoSitePlan,
    m: SimpleNamespace,
    bridge_car_poses: Sequence[Tuple[float, float, float, float]],
) -> None:
    _register_municipal_prototypes(ir, m)
    ir.category = "05_Beijing_StreetLife"
    rng = random.Random(202612)

    sign_batch = ir.batch("北京市政路名牌与指路龙门架_RoadSigns")
    car_fleet = [
        "car_sedan_black", "car_sedan_white", "car_sedan_silver",
        "car_suv_blue", "car_taxi_bj", "car_sedan_black", "car_sedan_white",
    ]
    tree_types = ["tree_ash", "tree_scholar", "tree_ginkgo"]
    ground_car_records: List[List[float]] = []

    # 1. Overhead Highway Directional Gantries on Major Approaches
    gantries = [
        ((-88.0, -245.0, 0.0), 0.0, 17.5, ("↑ 光华路   呼家楼   三元桥", "↗ 国贸桥   建国路   京通快速"), False),
        ((-50.0, 265.0, 0.0), math.pi, 17.5, ("↑ 国贸桥   双井   劲松", "↗ 建国门   长安街   CBD核心区"), False),
        ((155.0, -365.0, 0.0), math.pi * 0.5, 18.0, ("↑ 建国门   东单   天安门", "↗ 东三环北   光华路   央视总部"), False),
        ((-275.0, -403.0, 0.0), -math.pi * 0.5, 18.0, ("↑ 大望路   四惠   京通快速", "↗ 国贸三期   中国尊   银泰中心"), True),
    ]
    for gpos, gyaw, gspan, glines, is_green in gantries:
        _build_highway_gantry_sign(sign_batch, gpos, gyaw, gspan, glines, m, green_highway=is_green)

    # 2. Populate Guardrails, Lamps, Street Name Signs, Bus Shelters, Trees, Bikes & Ground Traffic along Primary Axes
    for ax in PRIMARY_AXES:
        spans = ax.non_junction_spans(PRIMARY_AXES, margin_m=4.5)
        for sa, sb in spans:
            if sb - sa < 18.0:
                continue
            # Skip central ground guardrail directly beneath low viaduct approach ramps
            is_3rd = ax is AX_EAST_3RD_RING
            is_jg = ax is AX_JIANGUO_AVE

            # Center Beijing white arched guardrail
            if ax.has_center_guardrail and not is_3rd:
                s_cur = sa + 4.0
                if not (is_jg and -500.0 < ax.point_at(s_cur)[0] < 360.0):
                    ir.add_instance("bj_endbollard", ax.point_at(s_cur - 0.5, 0.0, 0.0), ax.angle_at(s_cur), 1.0)
                while s_cur + 3.2 <= sb - 4.0:
                    px, py, _ = ax.point_at(s_cur, 0.0)
                    if not (is_jg and -505.0 < px < 365.0):
                        ir.add_instance("bj_guardrail", (px, py, 0.0), ax.angle_at(s_cur), 1.0)
                    s_cur += 3.2

            # Bike-lane separator Beijing white guardrails on both sides
            if ax.has_bike_guardrail:
                for sgn in (-1.0, 1.0):
                    s_cur = sa + 5.0
                    while s_cur + 3.2 <= sb - 5.0:
                        _, e_here = ax.kerbs_at(s_cur)
                        w_here, _ = ax.kerbs_at(s_cur)
                        if w_here - e_here >= 2.5:
                            px, py, _ = ax.point_at(s_cur, sgn * (e_here + 0.12))
                            ir.add_instance("bj_guardrail", (px, py, 0.0), ax.angle_at(s_cur), 1.0)
                        s_cur += 3.2

            # Sidewalk Streetlamps, Trees, Hedge Planters, Street Name Signs, Signal Gantries & Bus Shelters
            for sgn in (-1.0, 1.0):
                ang_base = ax.angle_at(0.5 * (sa + sb))
                # Signal gantry near intersection stop bar
                sig_s = sa + 4.5 if sgn < 0 else sb - 4.5
                w_sig, _ = ax.kerbs_at(sig_s)
                sx, sy, _ = ax.point_at(sig_s, sgn * (w_sig + 0.9))
                if sp.can_place_pole(sx, sy, 2.5) and -900 < sx < 900 and -900 < sy < 900:
                    sig_yaw = ax.angle_at(sig_s) + (math.pi if sgn > 0 else 0.0)
                    ir.add_instance("bj_signal_gantry", (sx, sy, 0.145), sig_yaw, 1.0)
                    sp.reserve(sx, sy, 2.5)

                # Blue/White Beijing Street Name Sign near intersection corners
                sn_s = sa + 8.5 if sgn < 0 else sb - 8.5
                w_sn, _ = ax.kerbs_at(sn_s)
                nx_p, ny_p, _ = ax.point_at(sn_s, sgn * (w_sn + 0.75))
                if sp.can_place_pole(nx_p, ny_p, 2.0) and -850 < nx_p < 850 and -850 < ny_p < 850:
                    sp.reserve(nx_p, ny_p, 1.8)
                    sn = sign_batch.child((nx_p, ny_p, 0.145), ax.angle_at(sn_s))
                    sn.cylinder((0, 0, 0), (0, 0, 3.25), 0.052, m.steel_galv, segments=10)
                    sn.box((0, 0, 3.05), (2.15, 0.07, 0.58), m.sign_white)
                    sn.box((0, 0, 3.05), (2.06, 0.08, 0.50), m.sign_blue)
                    for face_s, fyaw in ((-1.0, 0.0), (1.0, math.pi)):
                        fc = sn.child((0, face_s * 0.05, 3.05), fyaw if face_s < 0 else math.pi)
                        fc.text_3d(ax.name_zh, (0, 0, 0.08), 0.22, m.sign_white, max_width=1.42, depth=0.02)
                        fc.text_3d(ax.name_en, (0, 0, -0.14), 0.085, m.sign_white, max_width=1.46, bold=False, depth=0.015)
                        for d_sgn, d_char in ((-1.0, ax.orientation[0]), (1.0, ax.orientation[1])):
                            fc.box((d_sgn * 0.86, 0.005, 0.0), (0.24, 0.01, 0.44), m.sign_white)
                            fc.text_3d(d_char, (d_sgn * 0.86, -0.01, 0.02), 0.16, m.sign_blue, depth=0.015)

                # Avenue Streetlamps every 34m
                for t_lamp in np.arange(sa + 14.0, sb - 10.0, 34.0):
                    wl, _ = ax.kerbs_at(t_lamp)
                    lx, ly, _ = ax.point_at(t_lamp, sgn * (wl + 0.85))
                    if sp.can_place_pole(lx, ly, 2.2):
                        sp.reserve(lx, ly, 2.0)
                        lyaw = ax.angle_at(t_lamp) + (math.pi if sgn > 0 else 0.0)
                        lproto = "bj_lamp_double" if wl >= 20.0 else "bj_lamp_single"
                        ir.add_instance(lproto, (lx, ly, 0.145), lyaw, 1.0)

                # Street Trees every 11.5m along sidewalk kerb
                tree_proto = "tree_ginkgo" if ax in (AX_JINGHUI_ST, AX_JINHE_EAST, AX_GUANGHUA_RD) else ("tree_scholar" if ax is AX_JIANGUO_AVE else "tree_ash")
                for t_tr in np.arange(sa + 9.0, sb - 9.0, 11.5):
                    wt, _ = ax.kerbs_at(t_tr)
                    tx, ty, _ = ax.point_at(t_tr, sgn * (wt + 2.15))
                    if sp.can_place_pole(tx, ty, 3.4) and shapely.contains_xy(sp.sidewalk_surface, tx, ty):
                        sp.reserve(tx, ty, 3.2)
                        ir.add_instance(tree_proto, (tx, ty, 0.145), rng.uniform(0, math.tau), rng.uniform(0.84, 1.18))

                # Bus Shelter + Shared Bicycle Row once on long major spans
                if sb - sa > 95.0 and wl >= 14.0:
                    mid_s = sa + 0.42 * (sb - sa)
                    wb, _ = ax.kerbs_at(mid_s)
                    bx, by, _ = ax.point_at(mid_s, sgn * (wb + 1.9))
                    if sp.can_place_pole(bx, by, 4.5) and -750 < bx < 750 and -750 < by < 750:
                        sp.reserve(bx, by, 5.0)
                        byaw = ax.angle_at(mid_s) + (math.pi if sgn > 0 else 0.0)
                        ir.add_instance("bj_bus_shelter", (bx, by, 0.145), byaw, 1.0)
                        # Neat row of 7 shared bikes next to bus stop
                        for bi in range(7):
                            bkx, bky, _ = ax.point_at(mid_s + 6.5 + bi * 0.72, sgn * (wb + 1.35))
                            if shapely.contains_xy(sp.sidewalk_surface, bkx, bky):
                                bproto = rng.choice(["bike_yellow", "bike_blue", "bike_cyan"])
                                ir.add_instance(bproto, (bkx, bky, 0.145), byaw + math.pi * 0.5 + rng.uniform(-0.12, 0.12), 1.0)

                # Ground Motor Traffic along Carriageway Lanes (z = 0.000 m)
                for lane in range(ax.lanes_per_side):
                    spacing = rng.uniform(22.0, 38.0)
                    t_car = sa + rng.uniform(8.0, 22.0)
                    while t_car < sb - 10.0:
                        _, ec = ax.kerbs_at(t_car)
                        lat_c = sgn * ec * ((lane + 0.5) / ax.lanes_per_side)
                        cx, cy, _ = ax.point_at(t_car, lat_c)
                        # Skip ground spots directly occupied by low viaduct embankment ramps
                        on_ramp_footprint = (
                            (abs(cy - (-384.0)) < 13.0 and (-515.0 < cx < -315.0 or 180.0 < cx < 375.0))
                            or (abs(cx - (-68.0)) < 13.0 and (-925.0 < cy < -620.0 or -155.0 < cy < 110.0 or 300.0 < cy < 455.0))
                        )
                        if not on_ramp_footprint and -1150 < cx < 1150 and -1150 < cy < 1150:
                            cyaw = ax.angle_at(t_car) + (math.pi if sgn > 0 else 0.0)
                            if lane == ax.lanes_per_side - 1 and rng.random() < 0.13:
                                cproto = "bus_bj"
                                t_car += 16.0
                            else:
                                cproto = rng.choice(car_fleet)
                            ir.add_instance(cproto, (cx, cy, 0.0), cyaw, 1.0, tag="ground_traffic")
                            ground_car_records.append([round(cx, 3), round(cy, 3), 0.0, round(cyaw, 4)])
                        t_car += rng.uniform(20.0, 42.0)

    # 3. CBD Central Park Trees
    for px in np.arange(92.0, 410.0, 15.5):
        for py in np.arange(-322.0, -36.0, 16.5):
            jx = px + rng.uniform(-2.2, 2.2)
            jy = py + rng.uniform(-2.2, 2.2)
            if shapely.contains_xy(sp.green_surface, jx, jy) and sp.can_place_pole(jx, jy, 4.2):
                # Keep central reflecting-pool axis open so China Zun & CCTV stay unobstructed!
                if 266.0 < jx < 342.0 or 162.0 < jx < 224.0:
                    continue
                sp.reserve(jx, jy, 4.0)
                ir.add_instance(rng.choice(tree_types), (jx, jy, -0.01), rng.uniform(0, math.tau), rng.uniform(0.9, 1.32))

    # 4. Elevated Bridge Deck Vehicles
    for bx, by, bz, byaw in bridge_car_poses:
        cproto = "bus_bj" if rng.random() < 0.07 else rng.choice(car_fleet)
        ir.add_instance(cproto, (bx, by, bz), byaw, 1.0, tag="bridge_traffic")

    ir.stats["ground_cars"] = len(ground_car_records)
    ir.stats["bridge_cars"] = len(bridge_car_poses)
    ir.stats["ground_car_poses"] = ground_car_records
