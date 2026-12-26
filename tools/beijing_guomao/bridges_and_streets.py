"""
Clean-Room Guomao CBD Ground Surfaces, Weathered Road/Sidewalk Micro-Details,
Multi-Rib 3-Level Guomao Interchange Overpass (with PVC Downpipes, Bearing Plinths & Enforcement Booth),
CBD Central Park, Beijing Municipal Kit, Botanical Street Trees + Cast-Iron Tree Pits,
and CC0 Scanned 3D Vehicle & Double-Decker Bus Traffic (`bridges_and_streets.py` v2.1).
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import Dict, List, Sequence, Tuple

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box

from graphic_textures import ensure_commercial_graphic_textures
from ir_model import DistrictIR, TransformScope
from siteplan_osm import (
    AX_EAST_3RD_RING,
    AX_GUANGHUA_RD,
    AX_JIANGUO_AVE,
    AX_JINGHUA_ST,
    AX_JINGHUI_ST,
    AX_JINHE_EAST,
    AX_JINTONG_EAST,
    AX_JINTONG_WEST,
    AX_TONGHUI_NORTH,
    AX_ZHAOFENG_ST,
    AX_ZHENZHI_RD,
    CITY_BOX,
    GuomaoSitePlan,
    MID_BOX,
    PRIMARY_AXES,
    R46_CUT_BOX,
    RoadAxis,
)


def create_street_palette(ir: DistrictIR) -> SimpleNamespace:
    return SimpleNamespace(
        asphalt=ir.mat("市政·主路磨损沥青", "#474a4f", kind="asphalt_damaged", rough=0.66, tile_m=4.4),
        asphalt_sub=ir.mat("市政·次路老化沥青", "#505257", kind="worn_asphalt", rough=0.72, tile_m=4.8),
        asphalt_patch=ir.mat("市政·道路开挖冷补沥青", "#33363b", kind="asphalt", rough=0.58, tile_m=2.6),
        tar_seal=ir.mat("市政·沥青灌缝黑亮胶条", "#1b1c1f", kind="paint", rough=0.17, metal=0.05),
        bike_red=ir.mat("市政·非机动车道暗红彩铺", "#8b3f38", kind="asphalt", rough=0.70, tile_m=3.8),
        sidewalk=ir.mat("市政·方形花岗岩步道砖", "#b1aca3", kind="square_pavers", rough=0.70, tile_m=1.6),
        plaza_light=ir.mat("市政·广场浅灰花岗岩", "#c6c1b7", kind="granite_02", rough=0.52, tile_m=2.0),
        plaza_dark=ir.mat("市政·广场深灰花岗岩", "#65686c", kind="stone", rough=0.46, tile_m=2.0),
        curb=ir.mat("市政·花岗岩路缘石", "#a4a199", kind="cast", rough=0.64, tile_m=2.2),
        curb_ochre=ir.mat("市政·橙黄隔离路缘台", "#d6942c", kind="concrete", rough=0.62, tile_m=2.0),
        tactile=ir.mat("市政·三维凸起黄盲道砖", "#cca652", kind="stone", rough=0.58, tile_m=0.8),
        ground_base=ir.mat("市政·远景地表", "#87847c", kind="court", rough=0.84, tile_m=8.0),
        grass=ir.mat("景观·草坪", "#5d7238", kind="grass", rough=0.86, tile_m=3.4),
        hedge=ir.mat("景观·修剪冬青绿篱", "#395223", kind="grass", rough=0.80, tile_m=1.8),
        soil=ir.mat("景观·树池湿土", "#4e4232", kind="leaf_soil", rough=0.90, tile_m=1.8),
        water=ir.mat("景观·镜面水景", "#263b44", kind="water", rough=0.04, metal=0.18, tile_m=4.0),
        mark_white=ir.mat("市政·热熔反光白线", "#ebe8dc", kind="paint", rough=0.48, tile_m=2.0),
        mark_yellow=ir.mat("市政·热熔反光黄线", "#efb838", kind="paint", rough=0.50, tile_m=2.0),
        mark_black=ir.mat("市政·警示黑漆", "#212226", kind="paint", rough=0.56, tile_m=2.0),
        bridge_conc=ir.mat("桥梁·清水混凝土箱梁", "#989a96", kind="concrete", rough=0.72, tile_m=3.8),
        bridge_soffit=ir.mat("桥梁·桥底暗部肋梁混凝土", "#7c7e7a", kind="concrete", rough=0.78, tile_m=3.4),
        bridge_pier=ir.mat("桥梁·桥墩混凝土", "#8a8c88", kind="concrete", rough=0.76, tile_m=3.2),
        pvc_pipe=ir.mat("桥梁·灰白PVC排水落水管", "#d4d6d2", kind="paint", rough=0.34, metal=0.06),
        bridge_rail=ir.mat("桥梁·深灰防撞钢栏", "#585d63", kind="metal", rough=0.40, metal=0.72),
        guard_white=ir.mat("市政·京式莲花护栏白烤漆", "#ecebe4", kind="paint", rough=0.32, metal=0.16),
        bronze_rail=ir.mat("市政·深棕铁艺非机动车围栏", "#4a382c", kind="metal", rough=0.44, metal=0.65),
        stainless=ir.mat("市政·拉丝不锈钢排队护栏", "#ced3d7", kind="metal", rough=0.22, metal=0.90),
        cast_iron=ir.mat("市政·铸铁雨水箅子与支座", "#2d3035", kind="metal", rough=0.56, metal=0.76),
        steel_galv=ir.mat("市政·镀锌八角钢杆", "#969a9c", kind="metal", rough=0.42, metal=0.68),
        steel_dark=ir.mat("市政·深灰钢构", "#34383d", kind="metal", rough=0.46, metal=0.62),
        sign_blue=ir.mat("市政·交通指路蓝牌", "#124e9a", kind="paint", rough=0.34, metal=0.08),
        sign_green=ir.mat("市政·公交与高速绿牌", "#146845", kind="paint", rough=0.36, metal=0.08),
        sign_white=ir.mat("市政·反光白字", "#fbf8ec", kind="paint", rough=0.32, emit=0.18),
        amber_refl=ir.mat("市政·反光警示橙黄", "#f5a620", kind="paint", rough=0.30, emit=0.14),
        lamp_warm=ir.mat("照明·高压钠灯发光面", "#ffd28e", kind="streetlamp", rough=0.20, emit=42.0),
        lamp_led=ir.mat("照明·LED路灯发光面", "#fff2dc", kind="streetlamp", rough=0.18, emit=46.0),
        sig_red=ir.mat("信号·红灯", "#ff2818", kind="signal", rough=0.18, emit=9.5),
        sig_green=ir.mat("信号·绿灯", "#16f0c4", kind="signal", rough=0.18, emit=8.0),
        bus_red=ir.mat("公交·站台北京红", "#a62424", kind="paint", rough=0.28, metal=0.22),
        glass_clear=ir.mat("市政·候车亭通透清玻", "#9ebac2", kind="storefront_glass", rough=0.05, metal=0.06),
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
            (-2.4, -0.09 * sgn), (0.3, -0.09 * sgn), (0.6, 0.55 * sgn), (1.2, 0.55 * sgn),
            (0.35, 1.32 * sgn), (-0.5, 0.55 * sgn), (0.05, 0.55 * sgn), (-0.15, 0.09 * sgn), (-2.4, 0.09 * sgn),
        ]
        if sgn < 0:
            pts.reverse()
        loc.poly3d([(x, y, z) for x, y in pts], mat)


def _draw_diamond_warning(scope: TransformScope, pos: Tuple[float, float, float], yaw: float, mat: int) -> None:
    """Draws Beijing crosswalk approach `◇` white diamond slow-down road marking (seen in 03_skyline.jpg!)."""
    loc = scope.child(pos, yaw)
    z = 0.008
    outer = [(1.65, 0.0), (0.0, 0.62), (-1.65, 0.0), (0.0, -0.62)]
    inner = [(1.18, 0.0), (0.0, 0.40), (-1.18, 0.0), (0.0, -0.40)]
    for k in range(4):
        kn = (k + 1) % 4
        loc.quad((*inner[k], z), (*outer[k], z), (*outer[kn], z), (*inner[kn], z), mat)


def build_ground_and_avenues(ir: DistrictIR, sp: GuomaoSitePlan, m: SimpleNamespace) -> None:
    ir.category = "01_Ground_And_Streets"
    rng = random.Random(202605)

    # 1. Datum slabs (150km-radius planetary horizon disc for 2,862 km² 6th-Ring aerial views with zero slab corners,
    #    cutting Tonghui River, Forbidden City Moat, Yongding River, Colleague R46 Tile, North Grand Canal & Wenyu River!)
    datum = ir.batch("城市基底面_Datum")
    moat_cut = box(-6046.0, 122.0, -5174.0, 1208.0).difference(box(-5994.0, 174.0, -5226.0, 1156.0))
    yongding_cut = box(-26960.0, -2200.0, -26450.0, 1450.0).difference(box(-27080.0, -522.0, -26280.0, -432.0))
    bmc_canal_cut = affinity.rotate(box(22095.0 - 835.0, -2515.0 - 112.0, 22095.0 + 835.0, -2515.0 + 112.0), -38.0, origin=(22095.0, -2515.0))
    lugou_river_cut = affinity.rotate(box(-20327.0 - 172.0, -7000.0 - 720.0, -20327.0 + 172.0, -7000.0 + 720.0), 5.08, origin=(-20295.0, -7000.0))
    wenyu_fsc_cut = affinity.rotate(box(-3303.2 - 720.0, 20187.6 - 108.0, -3303.2 + 720.0, 20187.6 + 108.0), 8.0, origin=(-3303.2, 20187.6))
    water_recess_cut = shapely.union_all([sp.tonghui_canal_cut, moat_cut, yongding_cut, bmc_canal_cut, lugou_river_cut, wenyu_fsc_cut, R46_CUT_BOX])
    outer_datum = Point(-3500.0, 2000.0).buffer(145000.0, quad_segs=24).difference(water_recess_cut)
    inner_datum = box(-3400.0, -3400.0, 3400.0, 3400.0).difference(sp.tonghui_canal_cut)
    datum.paint_shapely(outer_datum, -0.045, m.ground_base)
    datum.paint_shapely(inner_datum, -0.024, m.ground_base)

    # 2. Surveyed primary avenues with road_profile vertex attribute (excluding Colleague R46 tile & 6th-Ring river basins!)
    claimed = shapely.union_all([R46_CUT_BOX, bmc_canal_cut, lugou_river_cut, wenyu_fsc_cut])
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
                sector = Polygon([pa_r, pb_r, pb_l, pa_l]).buffer(0).difference(claimed).intersection(CITY_BOX)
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

    # 3. Minor streets, lawns, water, and curbed sidewalks (+0.145 m)
    minor_roads = sp.drive_surface.difference(claimed)
    ir.batch("街坊次干道_MinorRoads").paint_shapely(minor_roads, -0.003, m.asphalt_sub)
    ir.batch("城市绿地_GreenBelts").paint_shapely(sp.green_surface, -0.012, m.grass)
    ir.batch("水系河道_Water").paint_shapely(sp.water_surface, -0.010, m.water)

    sw_batch = ir.batch("人行步道与路缘石_Sidewalks")
    sw_batch.paint_shapely(sp.sidewalk_surface, 0.145, m.sidewalk, skirt_z=-0.025, skirt_mat=m.curb)
    curb_cap = sp.sidewalk_surface.intersection(sp.drive_surface.buffer(0.24, quad_segs=2))
    ir.batch("花岗岩路缘压顶_CurbTops").paint_shapely(curb_cap, 0.150, m.curb)

    # 3B. City-Wide 3km-Sector OSM Roads, Imperial/Modern Lakes & Parks across Outer 2nd/3rd/4th Ring Sectors (399 km²)
    if getattr(sp, "outer_sector_roads", None):
        b_osr = ir.batch("全城环线次干道网_OuterRingRoads")
        for geom_r in sp.outer_sector_roads.values():
            b_osr.paint_shapely(geom_r, -0.004, m.asphalt_sub)
    if getattr(sp, "outer_sector_greens", None):
        b_osg = ir.batch("全城环线公园绿地_OuterRingParks")
        for geom_g in sp.outer_sector_greens.values():
            b_osg.paint_shapely(geom_g, -0.012, m.grass)
    if getattr(sp, "outer_sector_waters", None):
        b_osw = ir.batch("全城环线皇家湖泊河系_OuterRingLakes")
        for geom_w in sp.outer_sector_waters.values():
            b_osw.paint_shapely(geom_w, -0.008, m.water)

    # 4. Road Markings, "Dirty-Clean" Tar Crack-Seal Ribbons, Utility Patches, Storm Drains & 3D Yellow Tactile Blind Paths!
    mk = ir.batch("道路热熔标线_Markings")
    wear = ir.batch("路面沥青灌缝修补与三维盲道_RoadWearAndTactile")

    for ax in PRIMARY_AXES:
        spans = ax.non_junction_spans(PRIMARY_AXES, margin_m=3.5)
        for sa, sb in spans:
            if sb - sa < 14.0:
                continue

            # Raised ochre median island on Guanghua Rd (`sv_07` double-guardrail median curb!)
            if ax is AX_GUANGHUA_RD:
                p0_m = ax.point_at(sa + 2.5, 0.0)
                p1_m = ax.point_at(sb - 2.5, 0.0)
                wear.beam((p0_m[0], p0_m[1], 0.06), (p1_m[0], p1_m[1], 0.06), 1.32, 0.12, m.curb_ochre)

            for sgn in (-1.0, 1.0):
                if ax is not AX_GUANGHUA_RD:
                    _axis_line(mk, ax, sa + 2.0, sb - 2.0, sgn * 0.24, sgn * 0.24, 0.13, 0.007, m.mark_yellow)
                _, ea = ax.kerbs_at(sa)
                _, eb = ax.kerbs_at(sb)
                _axis_line(mk, ax, sa + 2.0, sb - 2.0, sgn * ea, sgn * eb, 0.16, 0.007, m.mark_white)
                wa, _ = ax.kerbs_at(sa)
                if wa - ea >= 2.6:
                    bike_lat = sgn * (ea + 0.52 * (wa - ea))
                    _axis_line(mk, ax, sa + 2.5, sb - 2.5, bike_lat, bike_lat, min(2.8, (wa - ea) * 0.78), 0.004, m.bike_red)

                # Continuous 3D Beveled Modular Granite Curb Blocks (0.88m pitch with dark mortar joints) along street-view corridors!
                if -1020.0 < ax.point_at(0.5 * (sa + sb))[0] < 1020.0 and ax in (
                    AX_JINGHUI_ST, AX_JIANGUO_AVE, AX_EAST_3RD_RING, AX_GUANGHUA_RD, AX_JINHE_EAST, AX_JINTONG_WEST, AX_ZHAOFENG_ST
                ):
                    for t_cb in np.arange(sa + 2.5, sb - 2.5, 0.92):
                        wk_c, _ = ax.kerbs_at(t_cb)
                        pc = ax.point_at(t_cb, sgn * (wk_c + 0.11))
                        if -960.0 < pc[0] < 960.0 and -920.0 < pc[1] < 1020.0:
                            wear.child(pc, ax.angle_at(t_cb)).box((0.0, 0.0, 0.078), (0.86, 0.22, 0.152), m.curb)

                # Continuous 3D Raised Ribbed Yellow Tactile Blind-Path Strip along Sidewalk (`st_03_dabeiyao.jpg`!)
                if -1020.0 < ax.point_at(0.5 * (sa + sb))[0] < 1020.0:
                    for t_tac in np.arange(sa + 4.0, sb - 4.5, 6.0):
                        t_tac2 = min(t_tac + 5.92, sb - 3.5)
                        wk0, _ = ax.kerbs_at(t_tac)
                        wk1, _ = ax.kerbs_at(t_tac2)
                        pa_t = ax.point_at(t_tac, sgn * (wk0 + 3.15))
                        pb_t = ax.point_at(t_tac2, sgn * (wk1 + 3.15))
                        if shapely.contains_xy(sp.sidewalk_surface, pa_t[0], pa_t[1]) and shapely.contains_xy(sp.sidewalk_surface, pb_t[0], pb_t[1]):
                            wear.beam((pa_t[0], pa_t[1], 0.150), (pb_t[0], pb_t[1], 0.150), 0.44, 0.012, m.tactile)
                            # 4 tactile longitudinal raised ribs on top of blind-path bricks!
                            for rib_off in (-0.14, -0.045, 0.045, 0.14):
                                pr0 = ax.point_at(t_tac, sgn * (wk0 + 3.15) + rib_off)
                                pr1 = ax.point_at(t_tac2, sgn * (wk1 + 3.15) + rib_off)
                                wear.beam((pr0[0], pr0[1], 0.157), (pr1[0], pr1[1], 0.157), 0.026, 0.006, m.tactile)

                # Glossy Black Bitumen Tar Crack-Seal Ribbons & Dark Utility Trench Repair Patches (`z = 0.0045 m`)
                if -750.0 < ax.point_at(0.5 * (sa + sb))[0] < 750.0:
                    for t_cr in np.arange(sa + 11.0, sb - 12.0, 17.5):
                        if rng.random() < 0.72:
                            _, ec = ax.kerbs_at(t_cr)
                            lat0 = sgn * rng.uniform(1.2, max(2.0, ec - 1.0))
                            # Zig-zag 3-segment bitumen crack-seal ribbon
                            pts_cr = [ax.point_at(t_cr, lat0)]
                            cur_s, cur_l = t_cr, lat0
                            for _seg in range(3):
                                cur_s += rng.uniform(1.8, 4.2)
                                cur_l += rng.uniform(-1.1, 1.1)
                                pts_cr.append(ax.point_at(cur_s, cur_l))
                            for p_a, p_b in zip(pts_cr, pts_cr[1:]):
                                _strip_2d(wear, (p_a[0], p_a[1]), (p_b[0], p_b[1]), rng.uniform(0.045, 0.075), 0.0045, m.tar_seal)
                        if rng.random() < 0.26:
                            # Rectangular cold-patch utility trench repair
                            _, ec = ax.kerbs_at(t_cr)
                            pp = ax.point_at(t_cr + 4.0, sgn * rng.uniform(1.8, max(2.5, ec - 1.4)))
                            wear.child(pp, ax.angle_at(t_cr)).box((0, 0, 0.0025), (rng.uniform(2.2, 5.4), rng.uniform(1.1, 2.1), 0.004), m.asphalt_patch)

                    # Kerbside Cast-Iron Gutter Storm-Drain Grates (`雨水口箅子`) every 26m
                    for t_dr in np.arange(sa + 13.0, sb - 13.0, 26.0):
                        wk_d, _ = ax.kerbs_at(t_dr)
                        pd = ax.point_at(t_dr, sgn * (wk_d - 0.24))
                        dr_loc = wear.child(pd, ax.angle_at(t_dr))
                        dr_loc.box((0, 0, 0.005), (0.78, 0.42, 0.010), m.cast_iron)
                        for sl_x in np.linspace(-0.30, 0.30, 7):
                            dr_loc.box((sl_x, 0, 0.011), (0.032, 0.34, 0.006), m.mark_black)

                # Dashed lane dividers
                n_lanes = ax.lanes_per_side
                for lane in range(1, n_lanes):
                    frac = lane / n_lanes
                    for t in np.arange(sa + 4.0, sb - 7.0, 9.0):
                        t_end = min(t + 3.6, sb - 3.0)
                        _, e0 = ax.kerbs_at(t)
                        _, e1 = ax.kerbs_at(t_end)
                        _axis_line(mk, ax, t, t_end, sgn * e0 * frac, sgn * e1 * frac, 0.14, 0.007, m.mark_white)

                # Stop bars, zebra crosswalks, approach lane arrows & `◇` diamond warning symbols
                for end_s, dir_yaw in ((sa + 1.8, ax.angle_at(sa) + math.pi), (sb - 1.8, ax.angle_at(sb))):
                    if (sgn > 0 and end_s < sa + 3.0) or (sgn < 0 and end_s > sb - 3.0):
                        w_here, e_here = ax.kerbs_at(end_s)
                        for lat in np.arange(0.8, w_here - 0.6, 0.95):
                            p_z = ax.point_at(end_s, sgn * lat)
                            mk.child(p_z, ax.angle_at(end_s)).box((0, 0, 0.007), (3.4, 0.45, 0.004), m.mark_white)
                        stop_s = end_s + (4.2 if end_s < sa + 3.0 else -4.2)
                        p_a = ax.point_at(stop_s, sgn * 0.45)
                        p_b = ax.point_at(stop_s, sgn * e_here)
                        _strip_2d(mk, (p_a[0], p_a[1]), (p_b[0], p_b[1]), 0.36, 0.007, m.mark_white)
                        arr_s = end_s + (11.5 if end_s < sa + 3.0 else -11.5)
                        dia_s = end_s + (21.0 if end_s < sa + 3.0 else -21.0)
                        if sa + 6.0 < arr_s < sb - 6.0:
                            for lane in range(n_lanes):
                                lat_c = sgn * e_here * ((lane + 0.5) / n_lanes)
                                kind = "L" if lane == 0 else ("SR" if lane == n_lanes - 1 else "S")
                                _draw_lane_arrow(mk, ax.point_at(arr_s, lat_c), dir_yaw, kind, m.mark_white)
                                if sa + 10.0 < dia_s < sb - 10.0 and lane == n_lanes - 1:
                                    _draw_diamond_warning(mk, ax.point_at(dia_s, lat_c), dir_yaw, m.mark_white)

    # Yellow-black checkerboard raised speed-table crosswalks on East 3rd Ring service road (matching sv_05 & 03_skyline.jpg!)
    for y_chk in (-136.0, 148.0, 218.0):
        for side_x in (-92.5, -43.5):
            chk = mk.child((side_x, y_chk, 0.008), 0.0)
            for ix in range(-7, 8):
                for iy in range(-2, 3):
                    mat_c = m.mark_yellow if (ix + iy) % 2 == 0 else m.mark_black
                    chk.box((ix * 0.48, iy * 0.48, 0.0), (0.46, 0.46, 0.008), mat_c)


def build_cbd_central_park(ir: DistrictIR, sp: GuomaoSitePlan, m: SimpleNamespace) -> None:
    """Manicured CBD Central Green Park & axial dark-granite reflecting pools mirroring China Zun & CCTV."""
    ir.category = "02_CBD_Central_Park"
    pk = ir.batch("CBD中央绿地广场与水景_CBDPark")

    prom = box(145.0, -326.0, 355.0, -26.0).difference(sp.drive_surface.buffer(2.0)).difference(sp.footprints_union.buffer(2.0))
    pk.paint_shapely(prom, 0.165, m.plaza_light, skirt_z=-0.01, skirt_mat=m.curb)

    # Multi-tone dark-basalt architectural paving grid bands & cast-iron linear slot drains across CBD Park Promenade (fixes plain floor in PANO_S3!)
    grid_strips = []
    for gx_p in np.arange(152.0, 352.0, 12.0):
        grid_strips.append(box(float(gx_p) - 0.22, -325.0, float(gx_p) + 0.22, -27.0))
    for gy_p in np.arange(-318.0, -30.0, 12.0):
        grid_strips.append(box(146.0, float(gy_p) - 0.22, 354.0, float(gy_p) + 0.22))
    pool_cut = shapely.union_all([box(271.5, -275.5, 336.5, -71.5), box(167.5, -265.5, 218.5, -81.5)])
    grid_geom = shapely.union_all(grid_strips).intersection(prom).difference(pool_cut)
    pk.paint_shapely(grid_geom, 0.168, m.plaza_dark)
    for dx_gr in (246.0, 270.2, 337.8):
        drain_line = box(dx_gr - 0.16, -280.0, dx_gr + 0.16, -68.0).intersection(prom).difference(pool_cut)
        pk.paint_shapely(drain_line, 0.169, m.cast_iron)

    for x0, x1, y0, y1 in ((272.0, 336.0, -275.0, -72.0), (168.0, 218.0, -265.0, -82.0)):
        pool_outer = box(x0, y0, x1, y1)
        if pool_outer.intersects(sp.drive_surface) or pool_outer.intersects(sp.footprints_union):
            continue
        pool_inner = box(x0 + 1.2, y0 + 1.2, x1 - 1.2, y1 - 1.2)
        rim = pool_outer.difference(pool_inner)
        pk.extrude_shapely(rim, 0.16, 0.46, wall_mat=m.plaza_dark, top_mat=m.plaza_dark)
        pk.paint_shapely(pool_inner, 0.36, m.water)
        pk.paint_shapely(pool_inner, 0.17, m.plaza_dark)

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
    """Extrudes elevated highway viaduct with multi-rib underside box/T-girders, bearing pads, PVC downpipes & pier hazard boards."""
    vb = ir.batch(name)
    hw = deck_width * 0.5
    bw = hw * 0.76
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

    sec_mats = [
        m.bridge_conc, m.bridge_conc, m.asphalt, m.bridge_conc, m.bridge_conc,
        m.bridge_conc, m.bridge_soffit, m.bridge_soffit, m.bridge_soffit, m.bridge_conc,
    ]
    rings_3d: List[List[Tuple[float, float, float]]] = []
    for (cx, cy, cz), (tx, ty) in zip(center_pts_3d, tangents):
        nx, ny = -ty, tx
        gd = min(girder_depth, max(0.25, cz + 0.02))
        oh = min(0.38, gd * 0.36)
        prof = [
            (hw, 1.02), (hw - 0.42, 1.02), (hw - 0.42, 0.0), (-hw + 0.42, 0.0), (-hw + 0.42, 1.02),
            (-hw, 1.02), (-hw, -oh), (-bw, -gd * 0.72), (bw, -gd * 0.72), (hw, -oh),
        ]
        rings_3d.append([(cx + nx * lat, cy + ny * lat, cz + dz) for lat, dz in prof])

    all_verts = [pt for ring in rings_3d for pt in ring]
    all_faces = []
    face_mats = []
    k = 10
    for i in range(n_pts - 1):
        b0, b1 = i * k, (i + 1) * k
        for j in range(k):
            jn = (j + 1) % k
            all_faces.append((b0 + j, b1 + j, b1 + jn, b0 + jn))
            face_mats.append(sec_mats[j])
    vb.mesh(all_verts, all_faces, face_mats, smooth=False)

    car_poses: List[Tuple[float, float, float, float]] = []
    next_pier_s = pier_every_m * 0.6
    next_lamp_s = 14.0

    n_ribs = 4 if deck_width >= 18.0 else 2
    rib_lats = np.linspace(-bw * 0.78, bw * 0.78, n_ribs)

    for i in range(n_pts - 1):
        x0, y0, z0 = center_pts_3d[i]
        x1, y1, z1 = center_pts_3d[i + 1]
        s0, s1 = cum_s[i], cum_s[i + 1]
        seg_len = max(1e-5, s1 - s0)
        yaw = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(yaw), math.cos(yaw)
        xm, ym, zm = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)

        # Longitudinal underside concrete T-girder ribs (`sv_01` & `sv_03` coffered bridge soffit!)
        if zm >= 3.4:
            rib_z0 = z0 - girder_depth * 0.86
            rib_z1 = z1 - girder_depth * 0.86
            rib_h = girder_depth * 0.34
            for r_lat in rib_lats:
                vb.beam(
                    (x0 + nx * r_lat, y0 + ny * r_lat, rib_z0),
                    (x1 + nx * r_lat, y1 + ny * r_lat, rib_z1),
                    0.78, rib_h, m.bridge_conc,
                )

        # Steel top handrail along both parapets
        for sgn in (-1.0, 1.0):
            lat = sgn * (hw - 0.21)
            vb.beam((x0 + nx * lat, y0 + ny * lat, z0 + 1.24), (x1 + nx * lat, y1 + ny * lat, z1 + 1.24), 0.09, 0.08, m.bridge_rail)

        if not is_oneway_ramp:
            vb.beam((x0, y0, z0 + 0.42), (x1, y1, z1 + 0.42), 0.56, 0.84, m.bridge_conc)
            for sgn in (-1.0, 1.0):
                usable = hw - 0.85
                for ln in range(1, lanes_each_way):
                    lat = sgn * (0.45 + usable * (ln / lanes_each_way))
                    if i % 2 == 0:
                        vb.beam((x0 + nx * lat, y0 + ny * lat, z0 + 0.012), (x1 + nx * lat, y1 + ny * lat, z1 + 0.012), 0.14, 0.015, m.mark_white)
                if seg_len >= 6.0 and i % 3 == 1:
                    lane_idx = (i // 3) % lanes_each_way
                    lat_c = sgn * (0.45 + usable * ((lane_idx + 0.5) / lanes_each_way))
                    car_yaw = yaw if sgn < 0 else yaw + math.pi
                    car_poses.append((xm + nx * lat_c, ym + ny * lat_c, zm + 0.01, car_yaw))
        else:
            if i % 2 == 0:
                vb.beam((x0, y0, z0 + 0.012), (x1, y1, z1 + 0.012), 0.13, 0.015, m.mark_white)
            if seg_len >= 5.0 and i % 4 == 2:
                car_poses.append((xm - nx * 1.6, ym - ny * 1.6, zm + 0.01, yaw))

        # Sculpted bridge piers + Elastomeric Bearing Plinths + White PVC Drainage Downpipes (`sv_03`!) + Hazard Boards (`st_04`!)
        while next_pier_s <= s1:
            frac = (next_pier_s - s0) / seg_len
            px = x0 + (x1 - x0) * frac
            py = y0 + (y1 - y0) * frac
            pz = z0 + (z1 - z0) * frac
            soffit_z = pz - girder_depth
            if soffit_z >= 2.8:
                if not (abs(px - (-70.0)) < 14.0 and abs(py - (-385.0)) < 15.0 and pz > 10.0):
                    p_scope = vb.child((px, py, 0.0), yaw)
                    # Chamfered hammerhead cross-beam cap (`sv_03`!)
                    cap_w = bw * 1.92
                    p_scope.box((0.0, 0.0, soffit_z - 0.52), (2.35, cap_w, 1.08), m.bridge_pier)
                    # Elastomeric rubber bearing plinth pads under each girder rib!
                    for r_lat in rib_lats:
                        p_scope.box((0.0, float(r_lat), soffit_z + 0.08), (0.86, 0.86, 0.18), m.cast_iron)
                    # Under-bridge LED floodlight fixture illuminating intersection below
                    p_scope.box((0.95, 0.0, soffit_z - 1.08), (0.36, 0.52, 0.08), m.lamp_led)

                    if twin_piers and deck_width >= 15.0:
                        for idx_p, sgn in enumerate((-1.0, 1.0)):
                            off_y = sgn * bw * 0.58
                            # Chamfered rectangular concrete pier column (`sv_03`!)
                            p_scope.box((0.0, off_y, (soffit_z - 1.02) * 0.5), (1.76, 1.88, soffit_z - 0.98), m.bridge_pier)
                            # Vertical White/Grey PVC Rainwater Drainage Downpipe + Steel Clamps (`sv_03` 1:1!)
                            if idx_p == 0:
                                pipe_x = 0.96
                                p_scope.cylinder((pipe_x, off_y, 0.0), (pipe_x, off_y, soffit_z - 0.25), 0.085, m.pvc_pipe, segments=10)
                                p_scope.cylinder((pipe_x, off_y, soffit_z - 0.25), (pipe_x, off_y + sgn * 1.6, soffit_z + 0.15), 0.080, m.pvc_pipe, segments=10)
                                for cz_clamp in np.arange(0.9, soffit_z - 0.5, 1.6):
                                    p_scope.box((pipe_x - 0.04, off_y, float(cz_clamp)), (0.14, 0.24, 0.04), m.steel_dark)
                            # Blue-and-White Pier Collision Warning Sign (`st_04_dabeiyao.jpg`!)
                            p_scope.box((0.92, off_y, 1.15), (0.04, 0.44, 1.10), m.sign_blue)
                            for hz_s in (0.75, 1.05, 1.35, 1.60):
                                p_scope.box((0.945, off_y, hz_s), (0.02, 0.40, 0.11), m.sign_white)
                    else:
                        p_scope.box((0.0, 0.0, (soffit_z - 1.02) * 0.5), (1.85, 1.95, soffit_z - 0.98), m.bridge_pier)
                        p_scope.cylinder((0.98, 0.0, 0.0), (0.98, 0.0, soffit_z - 0.2), 0.08, m.pvc_pipe, segments=10)
            next_pier_s += pier_every_m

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


def _ramp_profile_points(xy_ctrl: Sequence[Tuple[float, float]], z_start: float, z_end: float, n_samples: int = 24) -> List[Tuple[float, float, float]]:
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


def _height_span_samples(ax_pts: Sequence[Tuple[float, float]], s_up0: float, s_up1: float, s_dn0: float, s_dn1: float, z_peak: float, step_m: float = 12.0) -> List[Tuple[float, float, float]]:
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


def build_guomao_overpass(ir: DistrictIR, m: SimpleNamespace, cc0_props: Dict[str, str]) -> List[Tuple[float, float, float, float]]:
    """Constructs the 3-level Guomao Bridge Interchange, clearance signs, enforcement booth & Pedestrian Skybridges."""
    ir.category = "03_Guomao_Overpass"
    bridge_cars: List[Tuple[float, float, float, float]] = []

    bl = ir.batch("桥梁路灯原型_BridgeLamp", proto_id="bj_bridge_lamp")
    bl.cylinder((0, 0, 0), (0, 0, 7.6), 0.085, m.steel_galv, segments=10, r2=0.06)
    bl.beam((0, 0, 7.55), (0, -1.85, 8.05), 0.08, 0.08, m.steel_galv)
    bl.box((0, -2.05, 8.08), (0.32, 0.62, 0.12), m.steel_dark)
    bl.box((0, -2.05, 8.01), (0.26, 0.50, 0.04), m.lamp_led)

    ew_pts = _height_span_samples([(-510.0, -384.0), (-70.0, -385.0), (370.0, -382.0)], 0.0, 155.0, 725.0, 880.0, z_peak=6.2, step_m=11.0)
    bridge_cars.extend(_extrude_viaduct_ribbon(ir, "国贸桥东西向跨线主桥_JianguoFlyover", ew_pts, deck_width=23.0, girder_depth=1.65, m=m, pier_every_m=34.0, lanes_each_way=3))

    ns_south_pts = _height_span_samples([(-88.0, -920.0), (-76.0, -640.0), (-70.0, -385.0), (-68.5, -135.0), (-68.0, -18.0)], 0.0, 185.0, 745.0, 902.0, z_peak=12.4, step_m=11.0)
    bridge_cars.extend(_extrude_viaduct_ribbon(ir, "东三环国贸三层主高架_3rdRingHighViaduct", ns_south_pts, deck_width=23.5, girder_depth=1.85, m=m, pier_every_m=36.0, lanes_each_way=3))

    ns_north_pts = _height_span_samples([(-68.0, -12.0), (-67.5, 90.0), (-67.0, 184.0), (-69.0, 315.0), (-71.5, 445.0)], 0.0, 105.0, 345.0, 457.0, z_peak=6.1, step_m=10.0)
    bridge_cars.extend(_extrude_viaduct_ribbon(ir, "东三环跨光华路高架桥_3rdRingGuanghuaViaduct", ns_north_pts, deck_width=22.5, girder_depth=1.55, m=m, pier_every_m=32.0, lanes_each_way=3))

    ramps = [
        ("国贸桥东北匝道_RampNE", [(-56.0, -195.0), (-42.0, -295.0), (18.0, -352.0), (145.0, -369.0)], 9.8, 6.2),
        ("国贸桥西北匝道_RampNW", [(-245.0, -371.0), (-145.0, -352.0), (-96.0, -295.0), (-83.0, -195.0)], 6.2, 9.8),
        ("国贸桥东南匝道_RampSE", [(145.0, -399.0), (22.0, -418.0), (-42.0, -478.0), (-57.0, -585.0)], 6.2, 10.2),
        ("国贸桥西南匝道_RampSW", [(-86.0, -585.0), (-102.0, -478.0), (-152.0, -418.0), (-255.0, -398.0)], 10.2, 6.2),
    ]
    for rname, rctrl, z0, z1 in ramps:
        rpts = _ramp_profile_points(rctrl, z0, z1, n_samples=22)
        bridge_cars.extend(_extrude_viaduct_ribbon(ir, rname, rpts, deck_width=8.2, girder_depth=1.25, m=m, pier_every_m=28.0, twin_piers=False, is_oneway_ramp=True))

    # Under-Bridge Fascia Road Signs (`东三环中路` / `建国门外大街` + `限高 4.5m` clearance warning + `国贸桥综合执法站` booth from `sv_02` & `sv_03`!)
    ub = ir.batch("国贸桥下限高牌与综合执法岗亭_UnderBridgeDetails")
    for (sx, sy, sz, syaw, label_top) in [
        (-70.0, -397.0, 5.45, 0.0, "建国门外大街  限高 4.5m"),
        (-70.0, -373.0, 5.45, math.pi, "国贸桥  东三环中路"),
        (-56.0, -385.0, 11.45, math.pi * 0.5, "东三环中路  大北窑"),
        (-84.0, -385.0, 11.45, -math.pi * 0.5, "东三环中路  国贸桥"),
    ]:
        pl = ub.child((sx, sy, sz), syaw)
        pl.box((0, 0, 0), (5.8, 0.14, 1.05), m.sign_blue)
        pl.text_3d(label_top, (0, -0.09, 0.0), 0.42, m.sign_white, max_width=5.2, depth=0.04)

    # `国贸桥综合执法站` Blue-and-White Roadside Municipal Booth on SW/SE Corner (`sv_02_3rd_ring_under_guomao_south.png`!)
    enf = ub.child((-108.0, -426.0, 0.145), math.pi * 0.5)
    enf.box((0, 0, 1.55), (6.4, 3.6, 3.10), m.guard_white)
    enf.box((0, 0, 2.86), (6.55, 3.75, 0.56), m.sign_blue)
    enf.text_3d("国贸桥综合执法站", (0, -1.92, 2.86), 0.28, m.sign_white, max_width=5.6, depth=0.03)
    enf.box((0, -1.82, 1.25), (4.6, 0.06, 1.95), m.glass_clear)

    # CC0 Concrete Jersey Road Barriers at Viaduct Ramp Noses!
    if "concrete_road_barrier" in cc0_props:
        for bx_r, by_r, byaw_r in [(-68.0, -155.0, math.pi * 0.5), (-68.0, 92.0, math.pi * 0.5), (-355.0, -384.0, 0.0), (215.0, -383.0, 0.0)]:
            for k_b in range(3):
                dx = math.cos(byaw_r) * k_b * 2.1
                dy = math.sin(byaw_r) * k_b * 2.1
                ir.add_instance(cc0_props["concrete_road_barrier"], (bx_r + dx, by_r + dy, 0.0), byaw_r, 1.0)

    # Pedestrian Skybridges
    sb = ir.batch("国贸人行过街天桥_PedestrianSkybridges")
    for (bx, by, span_len, yaw, label) in [
        (-442.0, -382.0, 56.0, math.pi * 0.5, "国贸商城 · 银泰连廊"),
        (-68.0, -12.0, 54.0, 0.0, "景辉街 · 国贸CBD"),
    ]:
        loc = sb.child((bx, by, 0.0), yaw)
        z_walk = 5.65
        loc.box((0, 0, z_walk - 0.32), (span_len, 4.6, 0.65), m.bridge_conc)
        loc.box((0, 0, z_walk + 0.04), (span_len - 0.4, 4.2, 0.08), m.plaza_dark)
        for side in (-1.0, 1.0):
            loc.box((0, side * 2.12, z_walk + 0.62), (span_len, 0.08, 1.18), m.glass_clear)
            loc.box((0, side * 2.14, z_walk + 1.24), (span_len, 0.14, 0.09), m.steel_galv)
        loc.box((0, 0, z_walk + 2.85), (span_len + 1.2, 5.1, 0.18), m.steel_galv)
        for sx in np.arange(-span_len * 0.46, span_len * 0.47, 5.2):
            for side in (-1.0, 1.0):
                loc.beam((sx, side * 2.15, z_walk), (sx, side * 2.35, z_walk + 2.82), 0.16, 0.16, m.steel_dark)
        for end_s in (-1.0, 1.0):
            ex = end_s * (span_len * 0.5 - 2.2)
            for side in (-1.3, 1.3):
                loc.cylinder((ex, side, 0.0), (ex, side, z_walk - 0.6), 0.48, m.bridge_pier, segments=12)
            for step_i in range(18):
                frac = step_i / 18.0
                loc.box((ex + end_s * 2.0, 3.6 + frac * 9.5, (1.0 - frac) * (z_walk - 0.2)), (2.4, 0.62, 0.28), m.bridge_conc)
        for face_s, tyaw in ((-1.0, 0.0), (1.0, math.pi)):
            pl = loc.child((0.0, face_s * 2.42, z_walk - 0.28), tyaw if face_s < 0 else math.pi)
            pl.box((0, 0, 0), (8.6, 0.12, 0.92), m.sign_blue)
            pl.text_3d(label, (0, -0.08, 0.0), 0.42, m.sign_white, max_width=7.6, depth=0.04)

    return bridge_cars


def _register_municipal_prototypes(ir: DistrictIR, m: SimpleNamespace) -> None:
    ir.category = "04_Prototypes"

    # 1. Beijing White Arched Guardrail (`京式白色莲花圆拱护栏`) + Concrete Base Foot (`sv_03` & `sv_07`!)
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
            gr.cylinder((cx + math.cos(a0) * r, 0, 0.98 + math.sin(a0) * r), (cx + math.cos(a1) * r, 0, 0.98 + math.sin(a1) * r), 0.016, m.guard_white, segments=6)
    gr.box((0.0, 0.0, 0.04), (0.28, 0.44, 0.08), m.curb)
    gr.box((0.0, 0.0, 0.58), (0.06, 0.06, 1.08), m.guard_white)
    gr.box((0.0, 0.0, 0.96), (0.066, 0.066, 0.12), m.amber_refl)

    # Dark-Bronze Sidewalk Bike Corral Railing (`sv_04` & `st_04`!)
    br = ir.batch("深棕铁艺非机动车围栏_BikeCorral", proto_id="bj_bike_corral")
    br.box((1.2, 0.0, 0.88), (2.4, 0.045, 0.045), m.bronze_rail)
    br.box((1.2, 0.0, 0.18), (2.4, 0.040, 0.040), m.bronze_rail)
    for px in np.linspace(0.0, 2.4, 9):
        br.cylinder((float(px), 0.0, 0.0), (float(px), 0.0, 0.90), 0.018 if px in (0.0, 2.4) else 0.012, m.bronze_rail, segments=6)

    # Crash end-bollard & Sidewalk Crosswalk Granite Bollard
    eb = ir.batch("防撞黄黑端头桶_EndBollard", proto_id="bj_endbollard")
    eb.cylinder((0, 0, 0), (0, 0, 0.12), 0.22, m.cast_iron, segments=12)
    eb.cylinder((0, 0, 0.12), (0, 0, 0.88), 0.16, m.amber_refl, segments=12, r2=0.14)
    for hz in (0.28, 0.58):
        eb.cylinder((0, 0, hz), (0, 0, hz + 0.13), 0.163, m.mark_black, segments=12)

    cb_bol = ir.batch("花岗岩无障碍路口挡车柱_CrosswalkBollard", proto_id="bj_crosswalk_bollard")
    cb_bol.cylinder((0, 0, 0), (0, 0, 0.72), 0.11, m.plaza_dark, segments=14, r2=0.10)
    cb_bol.cylinder((0, 0, 0.54), (0, 0, 0.60), 0.106, m.amber_refl, segments=14)
    cb_bol.cylinder((0, 0, 0.72), (0, 0, 0.78), 0.10, m.stainless, segments=14, r2=0.04)

    # 2. Avenue Streetlamps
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

    # 3. Signal Gantry & Beijing White Electronic-Police Camera Gantry (`电子警察违章抓拍杆`)
    sg = ir.batch("八角悬臂信号灯_SignalGantry", proto_id="bj_signal_gantry")
    sg.cylinder((0, 0, 0), (0, 0, 6.8), 0.15, m.steel_galv, segments=8, r2=0.12)
    sg.cylinder((0, 0, 6.1), (0, 7.2, 6.1), 0.095, m.steel_galv, segments=8, r2=0.075)
    sg.cylinder((0, 0, 6.55), (0, 7.2, 6.55), 0.055, m.steel_galv, segments=8)
    for y_sig in (3.6, 6.5):
        sg.box((-0.18, y_sig, 6.12), (0.14, 0.44, 1.18), m.steel_dark)
        sg.cylinder((-0.26, y_sig, 6.46), (-0.29, y_sig, 6.46), 0.13, m.sig_red, segments=14)
        sg.cylinder((-0.26, y_sig, 5.78), (-0.29, y_sig, 5.78), 0.13, m.sig_green, segments=14)

    ep = ir.batch("北京电子警察抓拍杆_EPoliceGantry", proto_id="bj_epolice_gantry")
    ep.cylinder((0, 0, 0), (0, 0, 6.45), 0.14, m.guard_white, segments=8, r2=0.11)
    ep.cylinder((0, 0, 6.15), (0, 8.2, 6.15), 0.095, m.guard_white, segments=8, r2=0.075)
    for yc_cam in (2.8, 5.2, 7.4):
        # Camera housing + strobe flash box
        ep.box((-0.22, yc_cam, 6.26), (0.38, 0.18, 0.16), m.guard_white)
        ep.cylinder((-0.41, yc_cam, 6.25), (-0.45, yc_cam, 6.25), 0.055, m.cast_iron, segments=10)
        ep.box((-0.18, yc_cam + 0.36, 6.10), (0.12, 0.24, 0.28), m.guard_white)
        ep.box((-0.25, yc_cam + 0.36, 6.10), (0.02, 0.20, 0.24), m.lamp_led)

    # 4. Beijing Bus Harbor (`st_03_dabeiyao.jpg` 1:1: Stainless Shelter + Real Commercial Ad Lightbox + Green Route Schedule Board + Queue Railings!)
    gfx_bus = ensure_commercial_graphic_textures()
    m_bus_ad_watch = ir.mat(
        "公交·候车亭重奢腕表广告灯箱",
        "#ffffff",
        kind="authored_emissive",
        rough=0.16,
        metal=0.0,
        emit=2.35,
        tile_m=1.0,
        authored_uv=True,
        bc_path=gfx_bus["gfx_luxury_watch"],
    )
    m_bus_ad_fash = ir.mat(
        "公交·候车亭时装艺术广告灯箱",
        "#ffffff",
        kind="authored_emissive",
        rough=0.16,
        metal=0.0,
        emit=2.35,
        tile_m=1.0,
        authored_uv=True,
        bc_path=gfx_bus["gfx_luxury_fashion"],
    )
    bs = ir.batch("北京大北窑不锈钢公交港湾亭_BusShelter", proto_id="bj_bus_shelter")
    bs.box((0, 0, 2.76), (8.2, 1.85, 0.16), m.stainless)
    bs.box((0, 0, 2.86), (8.3, 1.92, 0.05), m.bus_red)
    for x_col in (-3.6, 0.0, 3.6):
        bs.cylinder((x_col, 0.65, 0), (x_col, 0.65, 2.70), 0.072, m.stainless, segments=12)
        bs.cylinder((x_col, -0.65, 2.68), (x_col, 0.65, 2.68), 0.055, m.stainless, segments=10)
    # Illuminated textured ad lightbox (both front & rear faces!) + green-and-white Beijing Bus route schedule board + clear glass back
    bs.box((-1.8, 0.65, 1.38), (3.16, 0.16, 2.16), m.steel_dark)
    bs.poster_quad((-1.8, 0.565, 1.38), 2.96, 1.96, m_bus_ad_watch)
    bs.child((-1.8, 0.735, 1.38), math.pi).poster_quad((0.0, 0.0, 0.0), 2.96, 1.96, m_bus_ad_fash)
    bs.box((1.8, 0.65, 1.38), (3.1, 0.05, 2.12), m.glass_clear)
    bs.box((3.85, 0.35, 1.48), (0.10, 0.72, 2.18), m.sign_green)
    bs.box((3.85, 0.35, 2.32), (0.11, 0.70, 0.38), m.bus_red)
    bs.box((1.8, 0.22, 0.46), (2.5, 0.40, 0.06), m.stainless)
    # Brushed Stainless-Steel Tubular Bus Passenger Queue Railings (`st_03_dabeiyao.jpg` foreground!)
    for q_y in (-0.82, -0.18):
        bs.cylinder((-3.6, q_y, 0.96), (2.8, q_y, 0.96), 0.026, m.stainless, segments=10)
        bs.cylinder((-3.6, q_y, 0.18), (2.8, q_y, 0.18), 0.020, m.stainless, segments=8)
        for q_x in np.linspace(-3.6, 2.8, 6):
            bs.cylinder((float(q_x), q_y, 0.0), (float(q_x), q_y, 0.98), 0.024, m.stainless, segments=10)
        for b_x in np.linspace(-3.4, 2.6, 28):
            bs.cylinder((float(b_x), q_y, 0.18), (float(b_x), q_y, 0.95), 0.011, m.stainless, segments=6)


def _build_highway_gantry_sign(
    scope: TransformScope,
    pos: Tuple[float, float, float],
    yaw: float,
    span_w: float,
    lines_zh: Tuple[str, str],
    m: SimpleNamespace,
    green_highway: bool = False,
) -> None:
    g = scope.child(pos, yaw)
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
    tree_groups: Dict[str, List[str]],
    veh_groups: Dict[str, List[str]],
    cc0_props: Dict[str, str],
    camera_eyes_xy: Sequence[Tuple[float, float]],
) -> None:
    _register_municipal_prototypes(ir, m)
    ir.category = "05_Beijing_StreetLife"
    rng = random.Random(202612)

    sign_batch = ir.batch("北京市政路名牌与指路龙门架_RoadSigns")
    car_fleet = veh_groups["cars"]
    bus_fleet = veh_groups["buses"]
    bike_fleet = veh_groups["bikes"]
    ground_car_records: List[List[float]] = []

    def _safe_from_cams(x: float, y: float, min_r: float = 7.2) -> bool:
        return all(math.hypot(x - cx, y - cy) >= min_r for cx, cy in camera_eyes_xy)

    # 1. Overhead Highway Directional Gantries
    gantries = [
        ((-88.0, -245.0, 0.0), 0.0, 17.5, ("↑ 光华路   呼家楼   三元桥", "↗ 国贸桥   建国路   京通快速"), False),
        ((-50.0, 265.0, 0.0), math.pi, 17.5, ("↑ 国贸桥   双井   劲松", "↗ 建国门   长安街   CBD核心区"), False),
        ((155.0, -365.0, 0.0), math.pi * 0.5, 18.0, ("↑ 建国门   东单   天安门", "↗ 东三环北   光华路   央视总部"), False),
        ((-275.0, -403.0, 0.0), -math.pi * 0.5, 18.0, ("↑ 大望路   四惠   京通快速", "↗ 国贸三期   中国尊   银泰中心"), True),
    ]
    for gpos, gyaw, gspan, glines, is_green in gantries:
        _build_highway_gantry_sign(sign_batch, gpos, gyaw, gspan, glines, m, green_highway=is_green)

    # 2. Guardrails, Lamps, E-Police Cameras, Botanical Trees + Cast-Iron Tree Pits, CC0 Props & Traffic along Primary Axes
    for ax in PRIMARY_AXES:
        spans = ax.non_junction_spans(PRIMARY_AXES, margin_m=4.5)
        for sa, sb in spans:
            if sb - sa < 18.0:
                continue
            is_3rd = ax is AX_EAST_3RD_RING
            is_jg = ax is AX_JIANGUO_AVE
            is_gh = ax is AX_GUANGHUA_RD
            mid_pt = ax.point_at(0.5 * (sa + sb))
            near_cam_span = (not ax.is_outer_ring) or any(math.hypot(mid_pt[0] - cx, mid_pt[1] - cy) < 1250.0 for cx, cy in camera_eyes_xy)
            guard_step = 3.2 if near_cam_span else 9.6
            lamp_step = 34.0 if near_cam_span else 76.0
            tree_step = 12.5 if not ax.is_outer_ring else (18.0 if near_cam_span else 38.0)

            # Center Beijing white arched guardrail (DOUBLE row on Guanghua Rd ochre median island per `sv_07`!)
            if ax.has_center_guardrail and not is_3rd:
                s_cur = sa + 4.0
                if near_cam_span and not (is_jg and -500.0 < ax.point_at(s_cur)[0] < 360.0):
                    ir.add_instance("bj_endbollard", ax.point_at(s_cur - 0.5, 0.0, 0.12 if is_gh else 0.0), ax.angle_at(s_cur), 1.0)
                while s_cur + 3.2 <= sb - 4.0:
                    px0, py0, _ = ax.point_at(s_cur, 0.0)
                    if not (is_jg and -505.0 < px0 < 365.0):
                        if is_gh:
                            for lat_g in (-0.38, 0.38):
                                pg = ax.point_at(s_cur, lat_g, 0.12)
                                ir.add_instance("bj_guardrail", pg, ax.angle_at(s_cur), 1.0)
                        else:
                            ir.add_instance("bj_guardrail", (px0, py0, 0.0), ax.angle_at(s_cur), 1.0)
                    s_cur += guard_step

            # Bike-lane separator Beijing white guardrails
            if ax.has_bike_guardrail and near_cam_span:
                for sgn in (-1.0, 1.0):
                    s_cur = sa + 5.0
                    while s_cur + 3.2 <= sb - 5.0:
                        w_here, e_here = ax.kerbs_at(s_cur)
                        if w_here - e_here >= 2.5:
                            px, py, _ = ax.point_at(s_cur, sgn * (e_here + 0.12))
                            ir.add_instance("bj_guardrail", (px, py, 0.0), ax.angle_at(s_cur), 1.0)
                        s_cur += 3.2 if not ax.is_outer_ring else 6.4

            for sgn in (-1.0, 1.0):
                # Signal gantry + Electronic Police Camera Gantry + Crosswalk Bollards at corners!
                sig_s = sa + 4.5 if sgn < 0 else sb - 4.5
                w_sig, _ = ax.kerbs_at(sig_s)
                sx, sy, _ = ax.point_at(sig_s, sgn * (w_sig + 0.9))
                if sp.can_place_pole(sx, sy, 2.5) and -2880 < sx < 2880 and -2880 < sy < 2880 and _safe_from_cams(sx, sy, 4.0):
                    sig_yaw = ax.angle_at(sig_s) + (math.pi if sgn > 0 else 0.0)
                    ir.add_instance("bj_signal_gantry", (sx, sy, 0.145), sig_yaw, 1.0)
                    sp.reserve(sx, sy, 2.5)
                    # Electronic police gantry 14m upstream of stop bar
                    ep_s = sig_s + (14.5 if sgn < 0 else -14.5)
                    if sa + 8.0 < ep_s < sb - 8.0:
                        ex_p, ey_p, _ = ax.point_at(ep_s, sgn * (w_sig + 0.85))
                        if sp.can_place_pole(ex_p, ey_p, 2.4) and _safe_from_cams(ex_p, ey_p, 4.0):
                            ir.add_instance("bj_epolice_gantry", (ex_p, ey_p, 0.145), sig_yaw, 1.0)
                            sp.reserve(ex_p, ey_p, 2.2)
                    # 3 Granite crosswalk bollards at zebra curb ramp
                    for bol_k in (-1.2, 0.0, 1.2):
                        bx_c, by_c, _ = ax.point_at(sig_s - (2.6 if sgn < 0 else -2.6) + bol_k, sgn * (w_sig + 0.48))
                        if shapely.contains_xy(sp.sidewalk_surface, bx_c, by_c) and _safe_from_cams(bx_c, by_c, 3.0):
                            ir.add_instance("bj_crosswalk_bollard", (bx_c, by_c, 0.145), ax.angle_at(sig_s), 1.0)

                # Blue/White Beijing Street Name Sign
                sn_s = sa + 8.5 if sgn < 0 else sb - 8.5
                w_sn, _ = ax.kerbs_at(sn_s)
                nx_p, ny_p, _ = ax.point_at(sn_s, sgn * (w_sn + 0.75))
                if sp.can_place_pole(nx_p, ny_p, 2.0) and -2850 < nx_p < 2850 and -2850 < ny_p < 2850 and _safe_from_cams(nx_p, ny_p, 4.0):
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

                # Avenue Streetlamps
                wl_mid, _ = ax.kerbs_at(0.5 * (sa + sb))
                for t_lamp in np.arange(sa + 14.0, sb - 10.0, lamp_step):
                    wl, _ = ax.kerbs_at(t_lamp)
                    lx, ly, _ = ax.point_at(t_lamp, sgn * (wl + 0.85))
                    if ax.axis_id == "changan_ave" and -6420.0 < lx < -4720.0:
                        continue  # Tiananmen frontage uses 9-globe Magnolia Boulevard lamps!
                    if sp.can_place_pole(lx, ly, 2.2) and _safe_from_cams(lx, ly, 4.5):
                        sp.reserve(lx, ly, 2.0)
                        lyaw = ax.angle_at(t_lamp) + (math.pi if sgn > 0 else 0.0)
                        lproto = "bj_lamp_double" if wl >= 20.0 else "bj_lamp_single"
                        lz_base = sp.surface_z(lx, ly)
                        ir.add_instance(lproto, (lx, ly, lz_base), lyaw, 1.0)

                # 5-Order Botanical Street Trees + Cast-Iron Slotted Tree Pits (`st_03_dabeiyao.jpg` 1:1!)
                is_ginkgo_ave = ax in (AX_JINGHUI_ST, AX_JINHE_EAST)
                species_list = tree_groups["ginkgo"] if is_ginkgo_ave else (tree_groups["sophora"] if ax in (AX_JIANGUO_AVE, AX_EAST_3RD_RING) else tree_groups["ash"] + tree_groups["sophora"])
                pit_proto = "bj_tree_pit_ginkgo" if is_ginkgo_ave else "bj_tree_pit_sophora"

                for t_tr in np.arange(sa + 9.5, sb - 9.5, tree_step):
                    wt, _ = ax.kerbs_at(t_tr)
                    tx, ty, _ = ax.point_at(t_tr, sgn * (wt + 1.85))
                    if ax.axis_id == "changan_ave" and -6050.0 < tx < -5080.0:
                        continue  # Keep Tiananmen Rostrum & Square open monumental frontage!
                    if 3640.0 <= tx <= 4828.0 and -13682.0 <= ty <= -12494.0:
                        continue  # Inside Colleague R46 Yizhuang 1.18km x 1.18km integrated tile!
                    on_sw = shapely.contains_xy(sp.sidewalk_surface, tx, ty)
                    if sp.can_place_pole(tx, ty, 3.2) and (on_sw or ax.is_outer_ring) and _safe_from_cams(tx, ty, 4.5):
                        sp.reserve(tx, ty, 3.0)
                        tz_base = 0.145 if on_sw else 0.0
                        ir.add_instance(rng.choice(species_list), (tx, ty, tz_base), rng.uniform(0, math.tau), rng.uniform(0.88, 1.15))
                        if on_sw and -2650.0 < tx < 2650.0 and -2650.0 < ty < 2750.0:
                            ir.add_instance(pit_proto, (tx, ty, 0.145), ax.angle_at(t_tr), 1.0)

                # Poly Haven CC0 Sidewalk Municipal Clutter (Utility Boxes, Fire Hydrants, Trash Cans, Benches, Bike Corrals!)
                if -720.0 < ax.point_at(0.5 * (sa + sb))[0] < 720.0:
                    for t_prop in np.arange(sa + 15.0, sb - 15.0, 29.0):
                        wp, ep = ax.kerbs_at(t_prop)
                        px_p, py_p, _ = ax.point_at(t_prop, sgn * (wp + 1.25))
                        if not (shapely.contains_xy(sp.sidewalk_surface, px_p, py_p) and sp.can_place_pole(px_p, py_p, 1.6) and _safe_from_cams(px_p, py_p, 4.5)):
                            continue
                        pyaw_p = ax.angle_at(t_prop) + (math.pi if sgn > 0 else 0.0)
                        roll = rng.random()
                        chosen = None
                        if roll < 0.24 and "fire_hydrant" in cc0_props:
                            chosen = cc0_props["fire_hydrant"]
                        elif roll < 0.48 and "metal_trash_can" in cc0_props:
                            chosen = cc0_props["metal_trash_can"]
                        elif roll < 0.72 and "utility_box_01" in cc0_props:
                            chosen = cc0_props["utility_box_01" if rng.random() < 0.5 else "utility_box_02"]
                        elif "modular_street_seating" in cc0_props:
                            chosen = cc0_props["modular_street_seating"]
                        if chosen:
                            sp.reserve(px_p, py_p, 1.5)
                            ir.add_instance(chosen, (px_p, py_p, 0.145), pyaw_p, 1.0)

                    # CC0 Photogrammetry Manhole Covers along outer traffic lane!
                    if "water_manhole_cover" in cc0_props:
                        for t_mh in np.arange(sa + 18.0, sb - 18.0, 38.0):
                            _, emh = ax.kerbs_at(t_mh)
                            mx_p, my_p, _ = ax.point_at(t_mh, sgn * (emh * 0.65))
                            ir.add_instance(cc0_props["water_manhole_cover"], (mx_p, my_p, 0.004), rng.uniform(0, math.tau), 1.0)

                # Bus Harbor + Queue Railings + Dark-Bronze Bike Corral + Shared Bicycles!
                if sb - sa > 85.0 and wl_mid >= 14.0:
                    mid_s = sa + 0.42 * (sb - sa)
                    wb, _ = ax.kerbs_at(mid_s)
                    bx, by, _ = ax.point_at(mid_s, sgn * (wb + 2.05))
                    if sp.can_place_pole(bx, by, 4.5) and -750 < bx < 750 and -750 < by < 750 and _safe_from_cams(bx, by, 5.5):
                        sp.reserve(bx, by, 5.0)
                        byaw = ax.angle_at(mid_s) + (math.pi if sgn > 0 else 0.0)
                        ir.add_instance("bj_bus_shelter", (bx, by, 0.145), byaw, 1.0)
                        # Dark-bronze bicycle corral railing (`sv_04`!) + 8 spoked shared bikes
                        cx_cor, cy_cor, _ = ax.point_at(mid_s + 6.2, sgn * (wb + 0.72))
                        if shapely.contains_xy(sp.sidewalk_surface, cx_cor, cy_cor):
                            ir.add_instance("bj_bike_corral", (cx_cor, cy_cor, 0.145), ax.angle_at(mid_s), 1.0)
                        for bi in range(8):
                            bkx, bky, _ = ax.point_at(mid_s + 6.4 + bi * 0.68, sgn * (wb + 1.38))
                            if shapely.contains_xy(sp.sidewalk_surface, bkx, bky) and _safe_from_cams(bkx, bky, 3.5):
                                ir.add_instance(rng.choice(bike_fleet), (bkx, bky, 0.145), byaw + math.pi * 0.5 + rng.uniform(-0.12, 0.12), 1.0)

                # Ground Motor Traffic along Carriageway Lanes (`z = 0.000 m` across all 399 km² Ring Roads!)
                car_step_lo, car_step_hi = (19.0, 38.0) if near_cam_span else (68.0, 125.0)
                for lane in range(ax.lanes_per_side):
                    t_car = sa + rng.uniform(10.0, 26.0)
                    while t_car < sb - 12.0:
                        _, ec = ax.kerbs_at(t_car)
                        lat_c = sgn * ec * ((lane + 0.5) / ax.lanes_per_side)
                        cx, cy, _ = ax.point_at(t_car, lat_c)
                        on_ramp_footprint = (
                            (abs(cy - (-384.0)) < 13.0 and (-515.0 < cx < -315.0 or 180.0 < cx < 375.0))
                            or (abs(cx - (-68.0)) < 13.0 and (-925.0 < cy < -620.0 or -155.0 < cy < 110.0 or 300.0 < cy < 455.0))
                            or (abs(cx - (-73.5)) < 13.0 and (660.0 < cy < 810.0 or 1160.0 < cy < 1320.0))
                            or (abs(cx - (-95.0)) < 13.5 and (-2390.0 < cy < -2230.0 or -1840.0 < cy < -1680.0))
                            or (abs(cx - (-80.0)) < 13.5 and (2090.0 < cy < 2245.0 or 2600.0 < cy < 2760.0))
                            or (abs(cx - (-2395.0)) < 14.0 and (660.0 < cy < 815.0 or 1140.0 < cy < 1300.0))
                            or (abs(cx - (-2305.0)) < 14.0 and (-690.0 < cy < -535.0 or -215.0 < cy < -60.0))
                            or (abs(cx - (-9300.0)) < 15.0 and -920.0 < cy < -120.0)
                            or (abs(cx - (-9270.0)) < 65.0 and 3400.0 < cy < 4140.0)
                            or (abs(cx - (-2480.0)) < 35.0 and 2930.0 < cy < 3740.0)
                            or (abs(cx - (-92.0)) < 16.0 and 5200.0 < cy < 6000.0)
                            or (abs(cy - 6345.0) < 16.0 and (-6870.0 < cx < -6030.0 or -11470.0 < cx < -10630.0))
                            or (abs(cx - (-12840.0)) < 25.0 and (1230.0 < cy < 2040.0 or -910.0 < cy < -110.0))
                            or (abs(cx - (-12680.0)) < 18.0 and -5380.0 < cy < -4560.0)
                            or (abs(cx - 2410.0) < 16.0 and -800.0 < cy < 10.0)
                            or (1900.0 < cx < 2240.0 and 7900.0 < cy < 8640.0)
                            or (abs(cy - 8395.0) < 16.0 and -6300.0 < cx < -5460.0)
                            or (abs(cy - 8340.0) < 16.0 and -12970.0 < cx < -12130.0)
                            or (abs(cx - (-15420.0)) < 16.0 and -910.0 < cy < -110.0)
                            or (abs(cx - 7210.0) < 22.0 and -840.0 < cy < 0.0)
                            or (6750.0 < cx < 6880.0 and 1430.0 < cy < 2270.0)
                            or (2790.0 < cx < 3350.0 and 9490.0 < cy < 10210.0)
                            or (abs(cy - 12310.0) < 22.0 and -6300.0 < cx < -5460.0)
                            or (abs(cy - 12270.0) < 28.0 and -9670.0 < cx < -8830.0)
                            or (-18970.0 < cx < -18330.0 and 9630.0 < cy < 10170.0)
                            or (abs(cx - (-21390.0)) < 22.0 and 1300.0 < cy < 2140.0)
                            or (abs(cx - (-21460.0)) < 22.0 and -900.0 < cy < -60.0)
                            or (-20470.0 < cx < -20130.0 and -7700.0 < cy < -7000.0)
                            or (abs(cy - (-14880.0)) < 22.0 and -10170.0 < cx < -9330.0)
                            or (1300.0 < cx < 2060.0 and -11500.0 < cy < -10900.0)
                            or (cx < -26330.0 and abs(cy - (-477.0)) < 35.0)
                            or (3640.0 < cx < 4828.0 and -13682.0 < cy < -12494.0)
                            or (20540.0 < cx < 20720.0 and -560.0 < cy < 420.0)
                            or (19810.0 < cx < 20290.0 and -6390.0 < cy < -5410.0)
                            or (16610.0 < cx < 17190.0 and 14060.0 < cy < 14990.0)
                            or (13780.0 < cx < 14420.0 and 20440.0 < cy < 21360.0)
                            or (1710.0 < cx < 2690.0 and 26780.0 < cy < 26960.0)
                            or (-11560.0 < cx < -10580.0 and 28680.0 < cy < 28820.0)
                            or (-29800.0 < cx < -29610.0 and 3380.0 < cy < 4360.0)
                            or (-28890.0 < cx < -28510.0 and -15790.0 < cy < -14810.0)
                            or (-5160.0 < cx < -4180.0 and -21360.0 < cy < -21120.0)
                            or (7340.0 < cx < 8300.0 and -18360.0 < cy < -17940.0)
                            or (12340.0 < cx < 13200.0 and -15600.0 < cy < -14940.0)
                        )
                        in_city_road = -29950.0 < cx < 22950.0 and -24950.0 < cy < 28950.0
                        if not on_ramp_footprint and in_city_road and _safe_from_cams(cx, cy, 8.5):
                            cyaw = ax.angle_at(t_car) + (math.pi if sgn > 0 else 0.0)
                            if lane == ax.lanes_per_side - 1 and rng.random() < 0.15:
                                cproto = rng.choice(bus_fleet)
                                t_car += 18.0
                            else:
                                cproto = rng.choice(car_fleet)
                            ir.add_instance(cproto, (cx, cy, 0.0), cyaw, 1.0, tag="ground_traffic")
                            ground_car_records.append([round(cx, 3), round(cy, 3), 0.0, round(cyaw, 4)])
                        t_car += rng.uniform(car_step_lo, car_step_hi)

    # 3. Curated Hero Foreground Street-View Vehicles (1:1 matching our Baidu Street-View & 4K DSLR shots!)
    hero_vehicles = [
        # CAM_S01 GTA 3rd-person chase cam on East 3rd Ring Northbound (sunlit stretch approaching Jinghui St, CCTV & China Zun!):
        ("car_cc0_black_sedan", (-50.4, -71.5, 0.0), math.pi * 0.502),
        ("car_cc0_beijing_taxi", (-55.0, -61.0, 0.0), math.pi * 0.502),
        ("car_cc0_white_suv", (-46.5, -54.0, 0.0), math.pi * 0.502),
        ("bus_bj_double_ev", (-46.2, -26.0, 0.0), math.pi * 0.502),
        # CAM_S02 / CAM_S08 Jinghui St CBD canyon: Luxury Sedan, Taxi & NEV SUV cruising toward China Zun!
        ("car_cc0_navy_luxury", (18.0, -14.8, 0.0), 0.0),
        ("car_cc0_beijing_taxi", (36.0, -6.2, 0.0), math.pi),
        ("car_cc0_red_suv", (52.0, -14.5, 0.0), 0.0),
        # CAM_S04 Guanghua Rd beside double Beijing white guardrail (`sv_07` 1:1!): Beijing Gold-Blue Taxi & White SUV!
        ("car_cc0_beijing_taxi", (5.5, 182.2, 0.0), 0.02),
        ("car_cc0_white_suv", (24.0, 178.6, 0.0), 0.02),
        # CAM_S05 Under Guomao Bridge intersection (`sv_03` & `st_04` 1:1!): `9路` Blue-White-Black Double-Decker EV Bus + Black Sedan + White SUV!
        ("bus_bj_double_ev", (-78.0, -372.0, 0.0), -0.62),
        ("car_cc0_black_sedan", (-58.0, -398.0, 0.0), 2.25),
        ("car_cc0_white_suv", (-66.5, -392.0, 0.0), 2.22),
        # CAM_S06 Dabeiyao Bus Stop (`st_03` & `01_yintai`!): `1路` Crimson Bus + Luxury Sedan!
        ("bus_bj_crimson", (-222.0, -404.5, 0.0), math.pi),
        ("car_cc0_silver_sedan", (-205.0, -398.0, 0.0), math.pi),
        # CAM_E02 Jianguo Rd Wanda Plaza Corridor (`sv_11` & `sv_12`): Beijing Taxi + Black Luxury Sedan + 1路 Bus!
        ("car_cc0_beijing_taxi", (666.0, -356.5, 0.0), math.pi),
        ("car_cc0_black_sedan", (688.0, -360.5, 0.0), math.pi),
        ("bus_bj_crimson", (728.0, -356.5, 0.0), math.pi),
        # CAM_E03 WFC & Jingguang Zhaofeng St (`final_step_502.png`): Luxury Sedan + White SUV!
        ("car_cc0_navy_luxury", (-284.0, 708.2, 0.0), math.pi),
        ("car_cc0_white_suv", (-258.0, 701.5, 0.0), 0.0),
    ]
    for h_proto, h_pos, h_yaw in hero_vehicles:
        if _safe_from_cams(h_pos[0], h_pos[1], 7.0):
            ir.add_instance(h_proto, h_pos, h_yaw, 1.0, tag="ground_traffic")
            ground_car_records.append([round(h_pos[0], 3), round(h_pos[1], 3), 0.0, round(h_yaw, 4)])

    #Dedicated Bus Stop right at Dabeiyao South Sidewalk (`CAM_S06`, matching `st_03_dabeiyao.jpg`!)
    ir.add_instance("bj_bus_shelter", (-214.0, -415.6, 0.145), 0.0, 1.0)
    ir.add_instance("bj_bike_corral", (-198.0, -415.0, 0.145), 0.0, 1.0)
    for k_ts in (-191.0, -203.0, -226.0, -238.0):
        ir.add_instance("tree_sophora_v1", (k_ts, -415.4, 0.145), 0.8 * k_ts, 1.05)
        ir.add_instance("bj_tree_pit_sophora", (k_ts, -415.4, 0.145), 0.0, 1.0)

    # 4. CBD Central Park Botanical Trees, Wooden Benches & CC0 Shrubs (`CAM_S07`, eliminating v1 fake trees!)
    park_trees = tree_groups["ginkgo"] + tree_groups["sophora"] + tree_groups["ash"]
    for px in np.arange(92.0, 410.0, 14.5):
        for py in np.arange(-322.0, -36.0, 15.5):
            jx = px + rng.uniform(-1.8, 1.8)
            jy = py + rng.uniform(-1.8, 1.8)
            if 266.0 < jx < 342.0 or 162.0 < jx < 224.0:
                continue
            if (shapely.contains_xy(sp.green_surface, jx, jy) or (146.0 < jx < 354.0 and -318.0 < jy < -34.0)) and sp.can_place_pole(jx, jy, 4.0) and _safe_from_cams(jx, jy, 5.0):
                if shapely.contains_xy(sp.drive_surface, jx, jy) or shapely.contains_xy(sp.footprints_union, jx, jy):
                    continue
                sp.reserve(jx, jy, 3.8)
                # Ginkgo promenade flanking the main reflecting pool (`242 < jx < 266` & `342 < jx < 362`)!
                is_pool_prom = (238.0 < jx < 266.0) or (342.0 < jx < 365.0)
                t_choice = rng.choice(tree_groups["ginkgo"]) if is_pool_prom else rng.choice(park_trees)
                z_tree = 0.165 if (145.0 < jx < 355.0 and not shapely.contains_xy(sp.green_surface, jx, jy)) else -0.01
                ir.add_instance(t_choice, (jx, jy, z_tree), rng.uniform(0, math.tau), rng.uniform(0.94, 1.26))
                if is_pool_prom and z_tree > 0.10:
                    ir.add_instance("bj_tree_pit_ginkgo", (jx, jy, z_tree), math.pi * 0.5, 1.0)
                elif "shrub_01" in cc0_props and rng.random() < 0.45:
                    s_id = cc0_props[rng.choice(["shrub_01", "shrub_02", "shrub_03"])]
                    ir.add_instance(s_id, (jx + rng.uniform(-1.6, 1.6), jy + rng.uniform(-1.6, 1.6), max(-0.01, z_tree)), rng.uniform(0, math.tau), rng.uniform(0.9, 1.25))

    # Park Wooden Benches along the reflecting pool promenade (`CAM_S07`)
    if "painted_wooden_bench" in cc0_props:
        for by_bench in np.arange(-260.0, -85.0, 28.0):
            if _safe_from_cams(264.5, float(by_bench), 4.5):
                ir.add_instance(cc0_props["painted_wooden_bench"], (264.5, float(by_bench), 0.165), 0.0, 1.0)

    # 5. Elevated Bridge Deck Vehicles
    for bx, by, bz, byaw in bridge_car_poses:
        cproto = rng.choice(bus_fleet) if rng.random() < 0.08 else rng.choice(car_fleet)
        ir.add_instance(cproto, (bx, by, bz), byaw, 1.0, tag="bridge_traffic")

    ir.stats["ground_cars"] = len(ground_car_records)
    ir.stats["bridge_cars"] = len(bridge_car_poses)
    ir.stats["ground_car_poses"] = ground_car_records
