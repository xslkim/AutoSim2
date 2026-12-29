"""BJ10 C10 `joy-pilot` isolated placement study in cell `[4, 1]` (`[4000, 1000, 5000, 2000]`, World ENU metres).

Strict isolation rules:
- Does NOT touch `[3, 0]`, old `E11` cameras, or the city registry; strictly isolated under `districts/bj10/joy-pilot/model.py`.
- Implements World ENU `build_road`, `build_blocks`, `build_greenery`, `build_traffic`, `build_context` with `(ir, root)`.
- Core geometry stays strictly inside `[4000.5, 1000.5, 4999.5, 1999.5]`; east-neighbor (`X in [5000, 5076]`) stays in `context`.
- Uses read-only OSM footprints `w220911627` (`朝阳大悦城`), `w674381005` (`大悦公寓`, 28F / `103.55 m`), `w1203382477` (`小悦集`),
  and OSM road centerlines (`朝阳北路`, `青年路`, `甘露园中街 / 四季星河西路`, `四季星河南街`), cross-checked visually against
  `BD_004 C10-DY-F/R` (`2022-12`), `BD_006 C10-QN-F/R` (`2022-12`), and `BD_006 C10-DM-F/R` (`2022-12`).
"""
from __future__ import annotations

import math
from math import pi
from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

_CORE_CLIP = sg.box(4000.5, 1000.5, 4999.95, 1999.5)
_PLAZA_Z = 0.15

# Exact OSM exterior ring of `w220911627` (`朝阳大悦城`) in World ENU metres (CCW)
W220911627_RING = [
    (4726.04, 1484.65), (4730.42, 1468.85), (4738.72, 1466.02), (4750.93, 1466.28),
    (4747.73, 1431.72), (4758.09, 1407.49), (4759.05, 1396.07), (4763.84, 1386.18),
    (4811.58, 1339.46), (4833.74, 1324.66), (4855.12, 1324.66), (4874.39, 1327.13),
    (4874.99, 1334.67), (4896.43, 1336.01), (4905.21, 1346.53), (4905.37, 1370.75),
    (4905.10, 1384.92), (4895.44, 1395.12), (4885.64, 1394.97), (4886.68, 1417.28),
    (4873.99, 1428.30), (4869.55, 1426.10), (4860.44, 1429.13), (4849.18, 1441.20),
    (4846.36, 1450.02), (4849.32, 1454.28), (4838.32, 1465.75), (4826.36, 1467.13),
    (4817.77, 1531.64), (4763.20, 1532.39), (4749.51, 1527.84), (4737.29, 1520.42),
    (4729.08, 1509.19), (4726.22, 1497.77),
]

# Exact OSM exterior ring of `w674381005` (`大悦公寓`, independent 28F / `103.55 m` tower)
W674381005_RING = [
    (4868.97, 1401.25), (4879.53, 1391.31), (4915.09, 1391.11), (4914.95, 1363.97),
    (4923.79, 1354.96), (4943.45, 1354.93), (4943.53, 1401.12), (4914.43, 1401.17),
    (4914.45, 1419.26), (4869.15, 1419.34),
]

# Exact OSM exterior ring of `w1203382477` (`小悦集`, 1F north pavilion)
W1203382477_RING = [
    (4846.32, 1570.00), (4957.29, 1574.76), (4955.69, 1657.76),
    (4850.14, 1658.74), (4848.23, 1603.39),
]


def _lane_poly(pts: list[tuple[float, float]], width: float):
    return sg.LineString(pts).buffer(width * 0.5, cap_style=2, join_style=2)


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _extrude_poly(scope, ring: list[tuple[float, float]], z0: float, z1: float, wall_mat: int, roof_mat: int | None = None) -> None:
    poly = sg.Polygon(ring)
    if not poly.is_valid:
        poly = poly.buffer(0)
    if poly.is_empty:
        return
    if not poly.exterior.is_ccw:
        poly = sg.polygon.orient(poly, sign=1.0)
    coords = list(poly.exterior.coords)
    for i in range(len(coords) - 1):
        x0, y0 = coords[i]
        x1, y1 = coords[i + 1]
        if math.hypot(x1 - x0, y1 - y0) > 0.05:
            _quad_v(scope, x0, y0, x1, y1, z0, z1, wall_mat)
    if roof_mat is not None:
        scope.prism([(x, y) for x, y in coords[:-1]], z1 - 0.12, z1, roof_mat)


def _window_grid_on_seg(
    scope,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    z_bot: float,
    z_top: float,
    floor_h: float,
    bay_w: float,
    win_w_ratio: float,
    win_h_ratio: float,
    offset_out: float,
    glass_mat: int,
    sill_mat: int | None = None,
) -> None:
    seg_len = math.hypot(x1 - x0, y1 - y0)
    if seg_len < bay_w * 0.9 or z_top - z_bot < floor_h * 0.7:
        return
    ux, uy = (x1 - x0) / seg_len, (y1 - y0) / seg_len
    # Outward normal for CCW exterior ring is `(uy, -ux)`
    nx, ny = uy, -ux
    nb = max(1, int(seg_len // bay_w))
    nf = max(1, int((z_top - z_bot) // floor_h))
    step = seg_len / nb
    ww = step * win_w_ratio
    wh = floor_h * win_h_ratio
    for bi in range(nb):
        sc = (bi + 0.5) * step
        sa0, sa1 = sc - 0.5 * ww, sc + 0.5 * ww
        px0, py0 = x0 + ux * sa0 + nx * offset_out, y0 + uy * sa0 + ny * offset_out
        px1, py1 = x0 + ux * sa1 + nx * offset_out, y0 + uy * sa1 + ny * offset_out
        for fi in range(nf):
            zc = z_bot + (fi + 0.52) * floor_h
            za, zb = zc - 0.5 * wh, min(z_top - 0.15, zc + 0.5 * wh)
            if zb - za > 0.25:
                _quad_v(scope, px0, py0, px1, py1, za, zb, glass_mat)
                if sill_mat is not None and fi % 2 == 0:
                    _quad_v(scope, px0, py0, px1, py1, za - 0.10, za, sill_mat)


def _white_arched_guardrail(root, fence_white: int, base_dark: int, x0: float, y0: float, x1: float, y1: float, z_base: float = 0.02) -> None:
    flen = math.hypot(x1 - x0, y1 - y0)
    if flen < 1.2:
        return
    nb = max(1, int(flen // 2.4))
    for bi in range(nb + 1):
        u = bi / nb
        px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        root.box((px, py, z_base + 0.03), (0.16, 0.20, 0.06), base_dark)
        root.box((px, py, z_base + 0.48), (0.062, 0.062, 0.88), fence_white)
        if bi < nb:
            u1 = (bi + 1) / nb
            qx, qy = x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1
            root.beam((px, py, z_base + 0.88), (qx, qy, z_base + 0.88), 0.045, 0.045, fence_white)
            root.beam((px, py, z_base + 0.20), (qx, qy, z_base + 0.20), 0.038, 0.038, fence_white)
            for pk in (1, 2, 3, 4):
                vp = pk / 5.0
                root.box((px + (qx - px) * vp, py + (qy - py) * vp, z_base + 0.53), (0.024, 0.024, 0.64), fence_white)


def _road_geometries():
    """World ENU `Z = 0.000 m` carriageway polygons inside `[4001, 1001, 4999, 1999]`."""
    # 1. Chaoyang North Rd (`朝阳北路`) West of Qingnian Rd (`X in [4450, 4695]`)
    cyn_eb_w = _lane_poly([(4450.0, 1264.6), (4578.34, 1265.06), (4645.19, 1264.44), (4692.74, 1264.67)], 12.6)
    cyn_wb_w = _lane_poly([(4691.41, 1279.50), (4646.20, 1278.71), (4579.66, 1277.74), (4450.0, 1276.60)], 11.8)
    cyn_s_aux_w = _lane_poly([(4450.0, 1251.2), (4573.69, 1251.4), (4656.0, 1251.5), (4688.0, 1256.8)], 7.2)
    cyn_n_aux_w = _lane_poly([(4691.41, 1288.2), (4602.83, 1288.65), (4450.0, 1287.6)], 7.0)

    # 2. Chaoyang North Rd (`朝阳北路`) East of Qingnian Rd (`X in [4705, 4999]`, `80.27°` ENE bend)
    cyn_eb_e = _lane_poly([
        (4706.93, 1264.73), (4808.91, 1264.46), (4844.19, 1267.76),
        (4885.80, 1277.09), (4914.60, 1288.18), (4983.23, 1312.11), (4999.0, 1317.3),
    ], 11.8)
    cyn_wb_e = _lane_poly([
        (4999.0, 1330.6), (4983.25, 1325.26), (4909.84, 1299.48),
        (4865.29, 1287.15), (4827.37, 1280.97), (4705.00, 1279.89),
    ], 11.8)
    # Inferred eastbound south auxiliary road (`朝阳北路南辅路`, where `Audit_DM [4951, 1287]` & `C10-DY-R` sit!)
    cyn_s_aux_e = _lane_poly([
        (4708.0, 1254.9), (4809.0, 1254.7), (4844.8, 1258.0),
        (4886.4, 1267.3), (4915.2, 1278.4), (4951.0, 1289.8), (4983.2, 1301.0), (4999.0, 1306.4),
    ], 7.8)
    # Westbound north auxiliary / non-motorized lane along Joy City south frontage
    cyn_n_aux_e = _lane_poly([
        (4999.0, 1340.6), (4983.2, 1335.2), (4909.5, 1309.5),
        (4865.0, 1297.2), (4827.0, 1290.8), (4716.0, 1289.8),
    ], 6.8)

    # 3. Qingnian Rd (`青年路`) South & North Arms (`Y in [1090, 1660]`)
    qn_sb_s = _lane_poly([(4692.74, 1264.67), (4698.24, 1220.27), (4705.04, 1175.92), (4715.2, 1095.0)], 10.6)
    qn_nb_s = _lane_poly([(4729.4, 1095.0), (4720.90, 1157.30), (4711.37, 1225.90), (4706.93, 1264.73)], 10.6)
    qn_w_aux_s = _lane_poly([(4683.2, 1258.0), (4689.2, 1219.0), (4706.0, 1095.0)], 5.4)
    qn_e_aux_s = _lane_poly([(4738.4, 1095.0), (4720.4, 1225.0), (4716.2, 1258.0)], 5.4)

    qn_sb_n = _lane_poly([
        (4669.5, 1650.0), (4669.66, 1560.21), (4670.33, 1478.75),
        (4672.48, 1447.52), (4675.68, 1410.60), (4691.41, 1279.50),
    ], 11.2)
    qn_nb_n = _lane_poly([
        (4705.00, 1279.89), (4688.69, 1411.83), (4686.03, 1449.17),
        (4682.88, 1480.84), (4681.74, 1558.55), (4682.8, 1650.0),
    ], 11.2)
    qn_w_aux_n = _lane_poly([
        (4660.5, 1650.0), (4660.8, 1560.0), (4663.6, 1447.5), (4666.8, 1410.6), (4682.2, 1288.0),
    ], 5.4)
    qn_e_aux_n = _lane_poly([
        (4714.2, 1288.0), (4697.6, 1411.8), (4694.8, 1449.2), (4690.6, 1558.5), (4691.6, 1650.0),
    ], 5.6)

    # 4. Main `朝阳北路 × 青年路` 4-way Intersection Table & Corner Turning Flares
    jct_main = sg.Polygon([
        (4674.0, 1250.0), (4724.0, 1250.5), (4726.0, 1294.5), (4673.0, 1293.5),
    ]).buffer(4.0, join_style=1)

    # 5. East Branch (`甘露园中街` South + `四季星河西路` North at `X ≈ 4976..4999`) & North `四季星河南街`
    ganluyuan_s = _lane_poly([(4988.5, 1318.0), (4989.2, 1272.0), (4991.5, 1215.0), (4995.0, 1110.0)], 16.5)
    xinghe_w_n = _lane_poly([(4986.5, 1320.0), (4986.0, 1350.0), (4982.5, 1445.0), (4979.3, 1569.8), (4977.0, 1650.0)], 15.6)
    jct_east = sg.box(4968.0, 1294.0, 4999.0, 1346.0)
    xinghe_s_st = _lane_poly([
        (4998.0, 1569.8), (4865.1, 1565.4), (4769.3, 1561.6), (4681.7, 1558.6), (4460.0, 1562.0),
    ], 12.0)

    main_poly = so.unary_union([
        cyn_eb_w, cyn_wb_w, cyn_eb_e, cyn_wb_e, qn_sb_s, qn_nb_s, qn_sb_n, qn_nb_n, jct_main, jct_east,
    ]).intersection(_CORE_CLIP)
    aux_poly = so.unary_union([
        cyn_s_aux_w, cyn_n_aux_w, cyn_s_aux_e, cyn_n_aux_e,
        qn_w_aux_s, qn_e_aux_s, qn_w_aux_n, qn_e_aux_n,
        ganluyuan_s, xinghe_w_n, xinghe_s_st,
    ]).intersection(_CORE_CLIP).difference(main_poly)
    road_union = so.unary_union([main_poly, aux_poly])
    return main_poly, aux_poly, road_union


def _emit_shapely_prisms(root, geom, z0: float, z1: float, mat: int) -> None:
    if geom.is_empty:
        return
    polys = [geom] if isinstance(geom, sg.Polygon) else list(getattr(geom, "geoms", []))
    for poly in polys:
        if not isinstance(poly, sg.Polygon) or poly.area < 0.08:
            continue
        # Subdivide if interior holes exist so `prism` receives simple outer rings
        if len(poly.interiors) == 0:
            pts = [(float(x), float(y)) for x, y in list(poly.exterior.coords)[:-1]]
            if len(pts) >= 3:
                root.prism(pts, z0, z1, mat)
        else:
            minx, miny, maxx, maxy = poly.bounds
            nx = max(2, int((maxx - minx) // 35.0) + 1)
            ny = max(2, int((maxy - miny) // 35.0) + 1)
            dx, dy = (maxx - minx) / nx, (maxy - miny) / ny
            for ix in range(nx):
                for iy in range(ny):
                    cell = poly.intersection(sg.box(minx + ix * dx, miny + iy * dy, minx + (ix + 1) * dx, miny + (iy + 1) * dy))
                    sub_polys = [cell] if isinstance(cell, sg.Polygon) else [g for g in getattr(cell, "geoms", []) if isinstance(g, sg.Polygon)]
                    for sp in sub_polys:
                        if sp.area < 0.08:
                            continue
                        if len(sp.interiors) == 0:
                            pts = [(float(x), float(y)) for x, y in list(sp.exterior.coords)[:-1]]
                            if len(pts) >= 3:
                                root.prism(pts, z0, z1, mat)
                        else:
                            # Fallback triangulation via further 4x4 split
                            bx0, by0, bx1, by1 = sp.bounds
                            for sx in range(4):
                                for sy in range(4):
                                    c2 = sp.intersection(sg.box(
                                        bx0 + sx * (bx1 - bx0) / 4.0, by0 + sy * (by1 - by0) / 4.0,
                                        bx0 + (sx + 1) * (bx1 - bx0) / 4.0, by0 + (sy + 1) * (by1 - by0) / 4.0,
                                    ))
                                    for g2 in ([c2] if isinstance(c2, sg.Polygon) else getattr(c2, "geoms", [])):
                                        if isinstance(g2, sg.Polygon) and len(g2.interiors) == 0 and g2.area >= 0.05:
                                            pts = [(float(x), float(y)) for x, y in list(g2.exterior.coords)[:-1]]
                                            root.prism(pts, z0, z1, mat)


def _paint_strip(root, x0: float, y0: float, x1: float, y1: float, w: float, z: float, mat: int) -> None:
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 0.08:
        return
    nx, ny = -(y1 - y0) / L * (w * 0.5), (x1 - x0) / L * (w * 0.5)
    root.quad((x0 - nx, y0 - ny, z), (x1 - nx, y1 - ny, z), (x1 + nx, y1 + ny, z), (x0 + nx, y0 + ny, z), mat)


def _paint_dashed(root, pts: list[tuple[float, float]], dash: float, gap: float, w: float, z: float, mat: int) -> None:
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1.0:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        s = 0.0
        while s + dash <= L:
            _paint_strip(root, x0 + ux * s, y0 + uy * s, x0 + ux * (s + dash), y0 + uy * (s + dash), w, z, mat)
            s += dash + gap


def _paint_arrow_straight(root, cx: float, cy: float, heading_deg: float, z: float, mat: int) -> None:
    rad = math.radians(heading_deg)
    fx, fy = math.sin(rad), math.cos(rad)
    rx, ry = fy, -fx
    # Stem
    _paint_strip(root, cx - fx * 2.2, cy - fy * 2.2, cx + fx * 0.8, cy + fy * 0.8, 0.22, z, mat)
    # Arrowhead triangle
    tip = (cx + fx * 2.4, cy + fy * 2.4, z)
    bl = (cx + fx * 0.7 - rx * 0.55, cy + fy * 0.7 - ry * 0.55, z)
    br = (cx + fx * 0.7 + rx * 0.55, cy + fy * 0.7 + ry * 0.55, z)
    root.mesh([tip, br, bl], [(0, 1, 2)], mat)


def build_road(ir, root) -> None:
    rng = Random(91041)

    def mat(name: str, color: str, rough: float = 0.82, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JP_R_{name}", color, kind=kind, rough=rough, metal=metal)

    subgrade = mat("Subgrade", "#413f3b", rough=0.92)
    asphalt_main = mat("AsphaltMain", "#4b4e54", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltAux", "#53565d", rough=0.82, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3f45", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#282a2d", rough=0.56)

    plaza_granite = mat("PlazaGranite", "#a29d93", rough=0.75)
    plaza_warm = mat("PlazaWarm", "#afa493", rough=0.74)
    sidewalk_brick = mat("SidewalkBrick", "#8d8981", rough=0.79)
    curb_stone = mat("CurbStone", "#9a968d", rough=0.74)
    tactile_yel = mat("TactileYellow", "#cfa035", rough=0.65, kind="paint")
    white_line = mat("WhiteLine", "#e7e4db", rough=0.58, kind="paint")
    amber_line = mat("AmberLine", "#d99b2e", rough=0.58, kind="paint")
    fence_white = mat("GuardrailWhite", "#e4e6e8", rough=0.38, metal=0.20, kind="paint")
    fence_base = mat("GuardrailBase", "#3b3e42", rough=0.72, metal=0.30, kind="metal")
    pole_grey = mat("SignalPoleDarkGrey", "#4a4e54", rough=0.46, metal=0.55, kind="metal")
    lamp_silver = mat("LampSilver", "#aeb4bc", rough=0.38, metal=0.65, kind="metal")
    lamp_glow = mat("LampHead", "#dcdad2", rough=0.35)
    sign_blue = mat("TrafficSignBlue", "#1f4e8c", rough=0.42, kind="paint")
    sign_white = mat("TrafficSignWhite", "#eceef0", rough=0.42, kind="paint")
    cast_iron = mat("CastIron", "#464340", rough=0.62, metal=0.50, kind="metal")
    sig_black = mat("SignalHousing", "#222428", rough=0.55)
    sig_red = mat("SignalRed", "#c9332b", rough=0.35, kind="paint")
    sig_green = mat("SignalGreen", "#2e9e5b", rough=0.35, kind="paint")

    main_poly, aux_poly, road_union = _road_geometries()

    # 1. Subgrade strictly below `Z = 0` (`z1 = -0.010`)
    root.box((4725.0, 1380.0, -0.20), (546.0, 620.0, 0.38), subgrade)

    # 2. Ground-level (`Z = 0.000 m`) carriageways (`0.0 m2` non-asphalt overlap!)
    _emit_shapely_prisms(root, main_poly, -0.04, 0.0, asphalt_main)
    _emit_shapely_prisms(root, aux_poly, -0.04, 0.0, asphalt_aux)

    # 3. Non-overlapping granite plazas, sidewalks & divider islands (`difference(road_union.buffer(0.06))`)
    road_keepout = road_union.buffer(0.06)
    ne_joy_plaza = sg.Polygon([
        (4695.0, 1291.0), (4830.0, 1292.0), (4912.0, 1312.0), (4976.0, 1336.0),
        (4972.0, 1564.0), (4692.0, 1554.0),
    ]).difference(road_keepout).intersection(_CORE_CLIP)
    other_aprons = sg.box(4452.0, 1085.0, 4998.5, 1685.0).difference(road_keepout).difference(ne_joy_plaza.buffer(0.02)).intersection(_CORE_CLIP)

    _emit_shapely_prisms(root, ne_joy_plaza, 0.0, _PLAZA_Z, plaza_granite)
    _emit_shapely_prisms(root, other_aprons, 0.0, 0.13, sidewalk_brick)

    # Warm decorative granite paving bands on Joy City's SW & West plaza (`C10-QN-F/R`)
    sw_arc_band = sg.Point(4742.0, 1318.0).buffer(32.0).difference(sg.Point(4742.0, 1318.0).buffer(24.0)).intersection(ne_joy_plaza)
    _emit_shapely_prisms(root, sw_arc_band, _PLAZA_Z, _PLAZA_Z + 0.008, plaza_warm)

    # 4. Subtle tire wear tracks, tar crack seals & cast-iron manhole covers
    worn_tracks(root, 4510.0, 4672.0, (1260.4, 1264.5, 1268.6, 1276.4, 1280.4), asphalt_wear, seed=91041)
    for mx, my in ((4676.0, 1264.2), (4712.0, 1278.5), (4685.2, 1396.0), (4932.0, 1285.0), (4902.0, 1295.0)):
        iron_cover(root, mx, my, cast_iron, asphalt_wear)
    crack_seals(
        root,
        [(4652.0, 1260.3, 4670.0, 1261.6), (4730.0, 1264.8, 4748.0, 1265.3), (4924.0, 1291.0, 4942.0, 1296.8)],
        tar_seam,
        seed=91042,
    )

    # 5. Lane Markings, Stop Lines, Arrows & 4-Arm Zebra Crosswalks (`Z = 0.006 m`)
    z_mk = 0.006
    # West approach (`朝阳北路` eastbound main `X = 4500..4675`, `Main` & `Offset` foreground)
    for ly in (1262.4, 1266.6):
        _paint_dashed(root, [(4500.0, ly), (4648.0, ly)], 4.0, 5.0, 0.15, z_mk, white_line)
        _paint_strip(root, 4648.0, ly, 4674.5, ly, 0.16, z_mk, white_line)
    _paint_strip(root, 4674.8, 1258.6, 4674.8, 1270.6, 0.42, z_mk, white_line)  # West stop line
    for ly in (1260.4, 1264.5, 1268.6):
        _paint_arrow_straight(root, 4666.5, ly, 90.0, z_mk, white_line)

    # Westbound departure west of `青年路`
    for ly in (1276.4, 1280.4):
        _paint_dashed(root, [(4500.0, ly), (4672.0, ly)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_strip(root, 4500.0, 1271.5, 4674.0, 1271.5, 0.18, z_mk, amber_line)

    # East arm (`朝阳北路` east of `青年路`, `80.27°` bend up to `X = 4972`, seen in `Audit_DM`)
    eb_e_spine = [(4725.0, 1264.7), (4808.9, 1264.5), (4844.2, 1267.8), (4885.8, 1277.1), (4914.6, 1288.2), (4972.0, 1308.2)]
    wb_e_spine = [(4972.0, 1321.4), (4909.8, 1299.5), (4865.3, 1287.2), (4827.4, 1281.0), (4725.0, 1279.9)]
    for shf in (-2.0, +2.0):
        _paint_dashed(root, [(x, y + shf) for x, y in eb_e_spine], 4.0, 5.0, 0.15, z_mk, white_line)
        _paint_dashed(root, [(x, y + shf) for x, y in wb_e_spine], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_strip(root, 4725.0, 1273.6, 4725.0, 1285.6, 0.42, z_mk, white_line)  # Eastbound/westbound stop line at junction
    # Stop line & arrows near `甘露园中街 / 四季星河西路` (`C10-DM-R` foreground zebra & stop lines!)
    _paint_strip(root, 4969.5, 1302.5, 4972.8, 1313.6, 0.40, z_mk, white_line)
    for ay in (1288.5, 1292.3):
        _paint_arrow_straight(root, 4932.0, ay + 6.0, 72.0, z_mk, white_line)

    # `青年路` North arm (`Audit_QN` foreground `Y = 1295..1545`)
    _paint_dashed(root, [(4688.5, 1412.0), (4682.9, 1480.8), (4681.8, 1545.0)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_dashed(root, [(4670.3, 1478.8), (4675.7, 1410.6), (4689.5, 1296.0)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_strip(root, 4681.5, 1295.0, 4695.0, 1295.4, 0.42, z_mk, white_line)  # North approach stop line
    _paint_strip(root, 4699.5, 1250.2, 4712.5, 1250.4, 0.42, z_mk, white_line)  # South approach stop line

    # 4-Arm Zebra Crosswalks at `朝阳北路 × 青年路` (`C10-QN-F/R`) + East Zebra at `四季星河西路` (`C10-DM-R`)
    for zy in range(1252, 1291, 2):
        if zy % 2 == 0:
            _paint_strip(root, 4676.2, float(zy), 4680.8, float(zy), 0.55, z_mk, white_line)  # West zebra
            _paint_strip(root, 4717.5, float(zy), 4722.2, float(zy), 0.55, z_mk, white_line)  # East zebra
    for zx in range(4682, 4716, 2):
        _paint_strip(root, float(zx), 1290.2, float(zx), 1294.6, 0.55, z_mk, white_line)  # North zebra
        _paint_strip(root, float(zx), 1250.8, float(zx), 1255.0, 0.55, z_mk, white_line)  # South zebra
    # East junction (`四季星河西路` west zebra right in `C10-DM-R` foreground, kept west of `[4951, 1287]` or east at `4973`)
    for k in range(14):
        u = k / 13.0
        zx = 4969.0 - u * 4.2
        zy = 1300.5 + u * 26.5
        _paint_strip(root, zx, zy, zx + 3.8, zy + 1.3, 0.58, z_mk, white_line)

    # 6. White Arched Main-Auxiliary & Bike-Lane Guardrails (`C10-QN-R`, `C10-DM-F`, `C10-DM-R`, `C10-DY-R`)
    #    - `朝阳北路` south main-aux divider east of `青年路` (`Audit_DM` foreground guardrail!)
    s_guard_pts = [(4726.0, 1258.7), (4809.0, 1258.6), (4844.5, 1261.9), (4886.1, 1271.2), (4914.9, 1282.3), (4966.0, 1299.8)]
    for i in range(len(s_guard_pts) - 1):
        _white_arched_guardrail(root, fence_white, fence_base, *s_guard_pts[i], *s_guard_pts[i + 1], z_base=0.02)
    #    - `朝阳北路` central median guardrail east of `青年路`
    c_guard_pts = [(4726.0, 1272.3), (4818.0, 1272.8), (4855.0, 1277.6), (4898.0, 1288.6), (4966.0, 1312.6)]
    for i in range(len(c_guard_pts) - 1):
        _white_arched_guardrail(root, fence_white, fence_base, *c_guard_pts[i], *c_guard_pts[i + 1], z_base=0.02)
    #    - `朝阳北路` north main-aux guardrail along Joy City south frontage (`C10-DM-F`)
    n_guard_pts = [(4730.0, 1286.0), (4827.0, 1287.0), (4865.0, 1293.2), (4909.5, 1305.5), (4965.0, 1324.8)]
    for i in range(len(n_guard_pts) - 1):
        _white_arched_guardrail(root, fence_white, fence_base, *n_guard_pts[i], *n_guard_pts[i + 1], z_base=0.02)
    #    - `青年路` east bike-lane guardrail (`Audit_QN` foreground!) & central guardrail
    _white_arched_guardrail(root, fence_white, fence_base, 4711.0, 1297.0, 4694.4, 1411.8, z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4694.4, 1411.8, 4687.6, 1545.0, z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4698.2, 1297.0, 4682.2, 1411.2, z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4682.2, 1411.2, 4676.0, 1545.0, z_base=0.02)
    #    - `朝阳北路` west north-aux guardrail (`C10-DY-F` left)
    _white_arched_guardrail(root, fence_white, fence_base, 4520.0, 1285.0, 4672.0, 1285.2, z_base=0.02)

    # 7. Street Furniture, Corner Traffic Signal Poles (`街角固定杆`), Dual-Arm Streetlamps & Mid-Block Blue Guide Sign
    def add_cantilever_signal(px: float, py: float, arm_dx: float, arm_dy: float) -> None:
        root.cylinder((px, py, 0.0), (px, py, 6.8), 0.14, pole_grey, segments=10)
        ex, ey = px + arm_dx, py + arm_dy
        root.beam((px, py, 6.35), (ex, ey, 6.35), 0.11, 0.11, pole_grey)
        for u in (0.42, 0.70, 0.94):
            hx, hy = px + arm_dx * u, py + arm_dy * u
            root.box((hx, hy, 6.15), (0.36, 0.36, 0.92), sig_black)
            root.box((hx, hy, 6.42), (0.40, 0.40, 0.20), sig_red)
            root.box((hx, hy, 5.88), (0.40, 0.40, 0.20), sig_green)

    # NE corner signal pole & Metro Line 6 directional post (`街角固定杆` verified in `C10-QN-F` & `C10-QN-R`!)
    add_cantilever_signal(4725.5, 1297.2, -9.5, 0.2)
    add_cantilever_signal(4673.2, 1294.2, 0.4, -9.2)
    add_cantilever_signal(4724.8, 1249.5, 0.2, 9.2)
    add_cantilever_signal(4914.5, 1311.5, -5.8, -1.8)  # Signal arm in front of SE black screen (`C10-DM-R`!)

    # Blue Metro Line 6 `青年路站` directional post on NE corner (`C10-QN-R`)
    root.cylinder((4718.5, 1303.5, _PLAZA_Z), (4718.5, 1303.5, _PLAZA_Z + 3.4), 0.055, lamp_silver, segments=8)
    root.box((4718.5, 1303.5, _PLAZA_Z + 3.1), (0.95, 0.14, 0.52), sign_blue)
    root.box((4718.5, 1303.5, _PLAZA_Z + 3.1), (0.76, 0.16, 0.16), sign_white)

    # Mid-corridor blue cantilever traffic direction sign (`X = 4852`, NOT at east branch mouth per `C10-DM-F/R`!)
    root.cylinder((4852.0, 1263.4, 0.0), (4852.0, 1263.4, 6.9), 0.16, lamp_silver, segments=10)
    root.beam((4852.0, 1263.4, 6.5), (4851.2, 1272.2, 6.5), 0.12, 0.12, lamp_silver)
    root.box((4851.6, 1268.2, 6.5), (0.18, 4.6, 2.3), sign_blue)
    root.box((4851.6, 1268.2, 6.7), (0.20, 3.8, 0.30), sign_white)
    root.box((4851.6, 1268.2, 6.1), (0.20, 3.2, 0.24), sign_white)

    # Dual-arm silver streetlamps along `朝阳北路` & `青年路`
    def add_dual_lamp(lx: float, ly: float, yaw_deg: float) -> None:
        rad = math.radians(yaw_deg)
        nx, ny = -math.sin(rad), math.cos(rad)
        root.cylinder((lx, ly, 0.0), (lx, ly, 10.2), 0.11, lamp_silver, segments=8)
        for sgn in (-1.0, 1.0):
            tx, ty = lx + nx * 2.1 * sgn, ly + ny * 2.1 * sgn
            root.beam((lx, ly, 9.6), (tx, ty, 10.35), 0.06, 0.06, lamp_silver)
            root.box((tx, ty, 10.30), (0.45, 0.24, 0.10), lamp_glow)

    for lx, ly in ((4565.0, 1257.6), (4612.0, 1257.6), (4652.0, 1257.6), (4755.0, 1258.6), (4805.0, 1258.6), (4868.0, 1267.0), (4926.0, 1286.2)):
        add_dual_lamp(lx, ly, 8.0)
    for lx, ly in ((4694.8, 1335.0), (4691.5, 1385.0), (4688.2, 1445.0), (4685.5, 1505.0)):
        add_dual_lamp(lx, ly, 95.0)


def build_blocks(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.72, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JP_B_{name}", color, kind=kind, rough=rough, metal=metal)

    # Core architectural palette tuned to `BD_006 C10-QN` / `C10-DM` & `BD_004 C10-DY`
    terra_main = mat("JoyTerracottaMain", "#b96548", rough=0.66)
    terra_warm = mat("JoyTerracottaWarm", "#c87455", rough=0.64)
    terra_dark = mat("JoyTerracottaShadow", "#8f4a35", rough=0.70)
    end_tower_stone = mat("JoyEndTowerBeige", "#d8d3c8", rough=0.68)
    crown_silver = mat("JoyCrownSilver", "#cfd5dc", rough=0.46, metal=0.28, kind="metal")
    crown_glass = mat("JoyCrownSkyGlass", "#7a9ab2", rough=0.24, metal=0.35, kind="glass")
    dark_glass = mat("RetailDarkGlass", "#25313c", rough=0.20, metal=0.45, kind="glass")
    atrium_glass = mat("AtriumBlueGreenGlass", "#4d6e78", rough=0.20, metal=0.42, kind="glass")
    warm_display = mat("ShopWarmDisplay", "#d8b27c", rough=0.48)
    pink_display = mat("ShopAccentPink", "#b84a68", rough=0.52)
    mullion_dark = mat("DarkMullion", "#2e3238", rough=0.45, metal=0.55, kind="metal")
    mullion_silver = mat("SilverMullion", "#b8bfc7", rough=0.36, metal=0.65, kind="metal")

    led_white_frame = mat("SWLedWhiteFrame", "#edeae2", rough=0.44)
    led_sw_canvas = mat("SWLedBrightCanvas", "#d9cdb8", rough=0.38)
    led_black_panel = mat("SEBlackScreen", "#1c1f23", rough=0.32, metal=0.20)
    led_black_bevel = mat("SEBlackBevel", "#2d3137", rough=0.48, metal=0.25)
    cyan_banner = mat("CyanVerticalBanner", "#6eb2cc", rough=0.48, kind="paint")
    sign_orange = mat("JoyLogoOrange", "#dc6b2f", rough=0.42, kind="paint")
    sign_white = mat("JoyLogoWhite", "#f0eee9", rough=0.40, kind="paint")
    roof_deck = mat("RoofConcrete", "#787a7e", rough=0.84)

    apt_brick = mat("JoyAptOrangeBrick", "#b56144", rough=0.68)
    apt_brick_lt = mat("JoyAptBrickPilaster", "#ca7859", rough=0.66)
    apt_podium_white = mat("JoyAptWhiteFascia", "#e5e3dc", rough=0.58)
    apt_bank_blue = mat("JoyAptBankBlue", "#28588e", rough=0.44, kind="paint")

    nw_stone = mat("NWClassicalBeigeStone", "#cfc4ae", rough=0.70)
    nw_stone_dk = mat("NWStoneCornice", "#afa28b", rough=0.74)
    se_retail_dk = mat("SERetailDarkGrey", "#3b3e44", rough=0.66)
    campus_wall_beige = mat("CampusWallBeige", "#d6ccb8", rough=0.74)
    slab_red = mat("ResSlabRed", "#8e483d", rough=0.74)
    slab_white = mat("ResSlabWhite", "#dcd9d0", rough=0.72)
    qnh_tower = mat("QingnianhuiBeige", "#c8bfb0", rough=0.72)

    # =========================================================================
    # 1. CHAOYANG JOY CITY (`朝阳大悦城`, exact OSM footprint `w220911627`)
    # =========================================================================
    # 1a. Ground-to-2F recessed dark-glazed retail base (`Z = 0.15..9.20 m`) inset slightly so upper terracotta overhangs
    joy_poly = sg.Polygon(W220911627_RING)
    joy_base_poly = joy_poly.buffer(-1.1, join_style=2)
    _extrude_poly(root, list(joy_base_poly.exterior.coords)[:-1], _PLAZA_Z, 9.20, dark_glass, roof_deck)

    # 1b. Main Terracotta Commercial Podium (`Z = 9.20..41.50 m`) on exact `w220911627` footprint,
    #     with horizontal warm/main terracotta banding & stepped skylight crown (`Z = 41.50..49.80 m`)
    bands = [
        (9.20, 16.50, terra_main),
        (16.50, 23.80, terra_warm),
        (23.80, 31.20, terra_main),
        (31.20, 41.50, terra_warm),
    ]
    for z0, z1, bmat in bands:
        _extrude_poly(root, W220911627_RING, z0, z1, bmat, roof_deck if z1 > 41.0 else None)

    # Stepped silver-louver & blue-skylight upper crown (`Z = 41.50..49.80 m`, seen in `C10-QN-F`, `C10-DY-F`, `C10-DM-R`)
    joy_crown_1 = joy_poly.buffer(-4.5, join_style=2)
    joy_crown_2 = joy_poly.buffer(-12.0, join_style=2)
    if isinstance(joy_crown_1, sg.Polygon) and not joy_crown_1.is_empty:
        _extrude_poly(root, list(joy_crown_1.exterior.coords)[:-1], 41.50, 46.20, crown_silver, roof_deck)
        ring_c1 = list(joy_crown_1.exterior.coords)
        for i in range(len(ring_c1) - 1):
            _window_grid_on_seg(root, *ring_c1[i], *ring_c1[i + 1], 42.0, 45.8, 3.6, 4.2, 0.78, 0.68, 0.06, crown_glass)
    if isinstance(joy_crown_2, sg.Polygon) and not joy_crown_2.is_empty:
        _extrude_poly(root, list(joy_crown_2.exterior.coords)[:-1], 46.20, 50.40, crown_glass, roof_deck)

    # 1c. SW `45°` Chamfered Corner (`(4763.84, 1386.18) -> (4811.58, 1339.46)`, `67.1 m` long, facing `224.3°` SW!)
    #     Verified in `C10-QN-F` & `C10-QN-R`:
    #     - Twin symmetrical beige vertical-strip-window end towers (`米白竖条窗端塔`, `Z = 0.15..51.8 m`) at NW & SE ends;
    #     - Vertical cyan advertising banners (`竖向浅蓝广告幅`, `Z = 9.5..33.5 m`) next to each tower;
    #     - Central double-height glazed entrance hall (`Z = 0.15..12.8 m`) + Giant White-Framed LED Screen (`Z = 15.2..36.2 m`).
    sw_p0 = (4763.84, 1386.18)
    sw_p1 = (4811.58, 1339.46)
    sw_len = math.hypot(sw_p1[0] - sw_p0[0], sw_p1[1] - sw_p0[1])
    sw_ux, sw_uy = (sw_p1[0] - sw_p0[0]) / sw_len, (sw_p1[1] - sw_p0[1]) / sw_len
    sw_nx, sw_ny = sw_uy, -sw_ux  # Outward SW normal `(-0.699, -0.715)`

    def sw_box(s_mid: float, n_off: float, z_mid: float, w_s: float, d_n: float, h_z: float, m: int) -> None:
        cx = sw_p0[0] + sw_ux * s_mid + sw_nx * n_off
        cy = sw_p0[1] + sw_uy * s_mid + sw_ny * n_off
        hw, hd = 0.5 * w_s, 0.5 * d_n
        pts = [
            (cx - sw_ux * hw - sw_nx * hd, cy - sw_uy * hw - sw_ny * hd),
            (cx + sw_ux * hw - sw_nx * hd, cy + sw_uy * hw - sw_ny * hd),
            (cx + sw_ux * hw + sw_nx * hd, cy + sw_uy * hw + sw_ny * hd),
            (cx - sw_ux * hw + sw_nx * hd, cy - sw_uy * hw + sw_ny * hd),
        ]
        _extrude_poly(root, pts, z_mid - 0.5 * h_z, z_mid + 0.5 * h_z, m, m)

    # Twin beige vertical-window end towers (`s = 3.5 m` NW & `s = 63.6 m` SE)
    for s_tw in (3.6, sw_len - 3.6):
        sw_box(s_tw, 0.9, 26.0, 7.6, 5.2, 51.7, end_tower_stone)
        # Vertical glass strip windows on SW face of end tower
        tx0 = sw_p0[0] + sw_ux * (s_tw - 2.6) + sw_nx * 3.55
        ty0 = sw_p0[1] + sw_uy * (s_tw - 2.6) + sw_ny * 3.55
        tx1 = sw_p0[0] + sw_ux * (s_tw + 2.6) + sw_nx * 3.55
        ty1 = sw_p0[1] + sw_uy * (s_tw + 2.6) + sw_ny * 3.55
        _window_grid_on_seg(root, tx0, ty0, tx1, ty1, 4.0, 49.5, 4.2, 1.7, 0.65, 0.80, 0.02, dark_glass)

    # Twin vertical cyan banners (`teamLab` / Joy City event banners in `C10-QN-F` & `E11_facade`)
    for s_bn in (10.5, sw_len - 10.5):
        sw_box(s_bn, 0.65, 21.5, 5.2, 0.5, 23.5, cyan_banner)

    # Central double-height glazed main entrance (`s in [19..48]`, `Z = 0.15..13.6 m`) + canopy & `大悦城` sign
    sw_box(0.5 * sw_len, 0.35, 6.9, 27.0, 1.6, 13.5, dark_glass)
    sw_box(0.5 * sw_len, 1.85, 6.4, 24.0, 2.4, 0.55, crown_silver)  # Entrance canopy
    sw_box(0.5 * sw_len, 1.45, 8.2, 9.5, 0.35, 1.5, sign_white)

    # Giant SW White-Framed LED Screen (`Z = 15.2..36.2 m`, `26.5 m` wide)
    sw_box(0.5 * sw_len, 1.10, 25.7, 27.4, 1.5, 21.2, led_white_frame)
    sw_box(0.5 * sw_len, 1.90, 25.7, 23.6, 0.25, 17.6, led_sw_canvas)

    # `JoyUp` white spire holiday light-frame sculpture + dandelion light spheres on SW/West plaza (`C10-QN-R`)
    root.cylinder((4746.0, 1352.0, _PLAZA_Z), (4746.0, 1352.0, _PLAZA_Z + 11.2), 0.18, sign_white, segments=8)
    for ang_i in range(6):
        a = ang_i * pi / 3.0
        root.beam(
            (4746.0 + 2.8 * math.cos(a), 1352.0 + 2.8 * math.sin(a), _PLAZA_Z),
            (4746.0, 1352.0, _PLAZA_Z + 10.8), 0.08, 0.08, sign_white,
        )
    for gx, gy in ((4726.0, 1384.0), (4729.5, 1380.0), (4723.5, 1396.0), (4726.5, 1400.5)):
        root.cylinder((gx, gy, _PLAZA_Z), (gx, gy, _PLAZA_Z + 2.6), 0.05, mullion_silver, segments=6)
        root.box((gx, gy, _PLAZA_Z + 2.9), (0.85, 0.85, 0.85), sign_white)

    # 1d. West Elevation along `青年路` (`(4726.04, 1484.65) -> (4758.09, 1407.49)`, `Audit_QN` / `C10-QN-R` left!)
    #     - Projecting upper dark-glass cinema/event volume (`Z = 18.0..43.5 m`) + cyan `10F` poster glass + folded ribs
    w_box_ring = [(4736.5, 1465.0), (4744.2, 1426.0), (4755.5, 1428.0), (4748.5, 1466.5)]
    _extrude_poly(root, w_box_ring, 17.5, 43.8, dark_glass, crown_silver)
    _quad_v(root, 4736.2, 1463.5, 4743.8, 1427.5, 18.5, 33.5, cyan_banner)
    # Angled terracotta vertical fold fins along `(4747.73, 1431.72) -> (4758.09, 1407.49)`
    for k in range(5):
        u = (k + 0.5) / 5.0
        fx = 4747.73 + (4758.09 - 4747.73) * u - 0.9
        fy = 1431.72 + (1407.49 - 1431.72) * u - 0.4
        root.box((fx, fy, 25.0), (1.4, 2.8, 31.0), terra_dark)
    # Ground-floor glass storefronts along west plaza
    _window_grid_on_seg(root, 4747.73, 1431.72, 4758.09, 1407.49, 0.4, 8.8, 4.2, 3.8, 0.84, 0.82, -0.95, warm_display, mullion_dark)

    # 1e. South Facade Glazed Atrium Shaft (`(4855.12, 1324.66) -> (4874.39, 1327.13)`) + Metro Line 6 Exit B
    atrium_ring = [(4855.5, 1323.8), (4874.2, 1326.3), (4873.5, 1333.5), (4854.8, 1331.5)]
    _extrude_poly(root, atrium_ring, _PLAZA_Z, 42.2, atrium_glass, crown_silver)
    for hz in range(5, 42, 5):
        root.beam((4855.4, 1323.7, float(hz)), (4874.2, 1326.2, float(hz)), 0.28, 0.28, mullion_silver)
    # Metro Line 6 `青年路站 B口` pavilion along south plaza (`C10-QN-R` & `C10-DM-R` verified!)
    metro_b = [(4818.0, 1306.5), (4831.5, 1306.8), (4831.5, 1313.2), (4818.0, 1312.9)]
    _extrude_poly(root, metro_b, _PLAZA_Z, 4.15, atrium_glass, crown_silver)
    root.box((4824.8, 1306.4, 3.75), (13.6, 0.30, 0.65), apt_bank_blue)

    # 1f. SE Projecting Black-Screen Volume (`(4874.99, 1334.67) -> (4896.43, 1336.01) -> (4905.21, 1346.53) -> (4905.37, 1370.75)`)
    #     Verified in `C10-DM-F` & `C10-DM-R` (`Audit_DM` primary focal landmark!):
    #     - 1–2F full-height corner glass storefront (`VICTORIA'S SECRET` + pink/warm display, `同一东端角窗`)
    #     - Recessed SE structural corner column (`端柱` at `(4903.6, 1346.8)`, `Z = 0.15..9.30 m`)
    #     - Deeply recessed Giant Black LED Screen (`Z = 16.4..29.6 m`), Square Silver Emblem (`Z = 11.4..14.6 m`),
    #       and rooftop orange-star + white `大悦城 JOY CITY` sign (`Z = 33.6..37.2 m`)!
    se_store_ring = [(4875.5, 1335.4), (4895.6, 1336.7), (4903.8, 1346.5), (4903.9, 1368.5), (4880.0, 1368.0)]
    _extrude_poly(root, se_store_ring, _PLAZA_Z, 9.20, dark_glass, None)
    # Recessed SE structural corner column (`端柱`) & mullion grid (`同一东端角窗`)
    root.box((4895.9, 1336.9, 4.68), (1.15, 1.15, 9.05), mullion_dark)
    root.box((4903.9, 1346.6, 4.68), (1.25, 1.25, 9.05), terra_dark)
    # Warm & pink interior display windows visible at 1F/2F (`C10-DM-F` bottom left!)
    _quad_v(root, 4877.5, 1335.3, 4885.5, 1335.8, 0.35, 4.10, pink_display)
    _quad_v(root, 4886.8, 1335.9, 4894.8, 1336.4, 0.35, 4.10, warm_display)
    _quad_v(root, 4877.5, 1335.3, 4894.8, 1336.4, 4.80, 8.60, warm_display)
    _quad_v(root, 4896.2, 1337.3, 4903.5, 1346.0, 0.35, 8.60, warm_display)
    for k in range(7):
        u = k / 6.0
        mx = 4876.5 + (4895.4 - 4876.5) * u
        my = 1335.3 + (1336.5 - 1335.3) * u
        root.box((mx, my, 4.65), (0.18, 0.25, 8.9), mullion_dark)
    root.beam((4876.0, 1335.2, 4.45), (4895.6, 1336.6, 4.45), 0.35, 0.55, mullion_dark)
    root.beam((4895.6, 1336.6, 4.45), (4903.8, 1346.4, 4.45), 0.35, 0.55, mullion_dark)

    # Recessed Giant Black LED Screen on SE face (`(4875.0, 1334.7) -> (4896.4, 1336.0)` + chamfer `(4896.4, 1336.0) -> (4905.2, 1346.5)`)
    # Outer dark bevel frame + recessed matte black LED screen face along `(4876.4, 1334.8) -> (4895.6, 1336.0)` AND `(4896.6, 1336.3) -> (4904.8, 1346.0)`
    se_p0, se_p1 = (4875.0, 1334.67), (4896.43, 1336.01)
    se_L = math.hypot(se_p1[0] - se_p0[0], se_p1[1] - se_p0[1])
    se_ux, se_uy = (se_p1[0] - se_p0[0]) / se_L, (se_p1[1] - se_p0[1]) / se_L
    se_nx, se_ny = se_uy, -se_ux  # Outward south normal `(0.062, -0.998)`

    def se_frame_and_screen(p_a, p_b, z_lo: float, z_hi: float) -> None:
        L = math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1])
        ux, uy = (p_b[0] - p_a[0]) / L, (p_b[1] - p_a[1]) / L
        nx, ny = uy, -ux
        # Projecting terracotta hood around screen (`+0.85 m` outward) so screen reads deeply recessed!
        q0 = (p_a[0] + ux * 1.2 + nx * 0.85, p_a[1] + uy * 1.2 + ny * 0.85)
        q1 = (p_b[0] - ux * 1.2 + nx * 0.85, p_b[1] - uy * 1.2 + ny * 0.85)
        # Top, bottom, left, right projecting bezel bars
        _extrude_poly(root, [p_a, p_b, (p_b[0] + nx * 0.9, p_b[1] + ny * 0.9), (p_a[0] + nx * 0.9, p_a[1] + ny * 0.9)], z_hi, z_hi + 1.6, terra_warm, terra_warm)
        _extrude_poly(root, [p_a, p_b, (p_b[0] + nx * 0.9, p_b[1] + ny * 0.9), (p_a[0] + nx * 0.9, p_a[1] + ny * 0.9)], z_lo - 1.4, z_lo, terra_warm, terra_warm)
        _quad_v(root, q0[0] - nx * 0.75, q0[1] - ny * 0.75, q1[0] - nx * 0.75, q1[1] - ny * 0.75, z_lo, z_hi, led_black_panel)
        _quad_v(root, q0[0], q0[1], q1[0], q1[1], z_lo - 0.35, z_lo, led_black_bevel)
        _quad_v(root, q0[0], q0[1], q1[0], q1[1], z_hi, z_hi + 0.35, led_black_bevel)

    # Place the primary black LED screen across the SE south-facing wall & SE bevel (`visible in BOTH C10-DM-F & C10-DM-R / Audit_DM!`)
    se_frame_and_screen((4875.4, 1334.7), (4896.2, 1336.0), 16.6, 29.4)
    se_frame_and_screen((4896.5, 1336.1), (4905.1, 1346.4), 16.6, 29.4)

    # Square Silver Relief Badge (`方形银标`) below black screen on BOTH south & SE chamfer (`Z = 11.4..14.6 m`)
    root.box((4885.8, 1334.9, 12.9), (3.4, 0.55, 3.2), crown_silver)
    root.box((4901.2, 1340.8, 12.9), (2.6, 2.6, 3.2), crown_silver)

    # Orange-star + White `大悦城 JOY CITY` upper facade sign (`Z = 34.2..37.6 m`)
    root.box((4884.0, 1335.0, 35.8), (2.6, 0.6, 2.8), sign_orange)
    root.box((4888.5, 1335.3, 35.6), (5.4, 0.6, 1.9), sign_white)
    root.box((4900.2, 1340.2, 35.8), (2.2, 2.2, 2.8), sign_orange)
    root.box((4902.6, 1343.0, 35.6), (2.6, 2.6, 1.9), sign_white)

    # =========================================================================
    # 2. EAST-END 1–2F CURVED GLASS CONNECTOR (`东端弧形玻璃连接体`, `Z = 0.15..7.80 m`)
    #    Bridges Joy City's east ground floor (`X ≈ 4903`) to `大悦公寓` west podium (`X ≈ 4916`),
    #    preserving 100% OPEN SKY SEPARATION above `Z = 7.80 m` (`C10-DM-F` & `C10-DM-R`!)
    # =========================================================================
    arc_pts = []
    for k in range(9):
        ang = -0.55 * pi + (k / 8.0) * (0.52 * pi)
        arc_pts.append((4910.5 + 7.2 * math.cos(ang), 1361.5 + 7.2 * math.sin(ang)))
    conn_poly = sg.LineString(arc_pts).buffer(3.2, cap_style=2, join_style=1)
    conn_ring = list(conn_poly.exterior.coords)[:-1]
    _extrude_poly(root, conn_ring, _PLAZA_Z, 7.15, atrium_glass, None)
    _extrude_poly(root, list(conn_poly.buffer(0.35).exterior.coords)[:-1], 7.15, 7.85, apt_podium_white, roof_deck)
    for k in range(len(arc_pts)):
        ax, ay = arc_pts[k]
        root.cylinder((ax, ay - 3.0, _PLAZA_Z), (ax, ay - 3.0, 7.15), 0.12, mullion_silver, segments=8)

    # =========================================================================
    # 3. INDEPENDENT 28F `大悦公寓` (`w674381005`, exact OSM 10-vertex L-footprint, `103.55 m`)
    #    Completely detached from `w220911627` above the 7.85 m glass connector!
    # =========================================================================
    # 3a. 1–2F White-fascia bank/commercial lobby podium (`首二层白檐银行底商`, `Z = 0.15..8.60 m`)
    _extrude_poly(root, W674381005_RING, _PLAZA_Z, 8.60, dark_glass, None)
    apt_fascia = sg.Polygon(W674381005_RING).buffer(0.28, join_style=2)
    _extrude_poly(root, list(apt_fascia.exterior.coords)[:-1], 4.10, 5.10, apt_podium_white, None)
    _extrude_poly(root, list(apt_fascia.exterior.coords)[:-1], 7.75, 8.65, apt_podium_white, roof_deck)
    # Blue bank signage band on south & west podium faces (`C10-DM-F` center)
    _quad_v(root, 4923.6, 1354.62, 4943.2, 1354.60, 4.25, 4.95, apt_bank_blue)
    _quad_v(root, 4914.62, 1389.0, 4914.62, 1364.2, 4.25, 4.95, apt_bank_blue)

    # 3b. 3–28F Warm Orange-Brick Gridded Residential Shaft (`Z = 8.65..100.80 m`) + `103.55 m` crown
    _extrude_poly(root, W674381005_RING, 8.65, 100.80, apt_brick, roof_deck)
    apt_crown = sg.Polygon(W674381005_RING).buffer(-1.8, join_style=2)
    if isinstance(apt_crown, sg.Polygon) and not apt_crown.is_empty:
        _extrude_poly(root, list(apt_crown.exterior.coords)[:-1], 100.80, 103.55, apt_podium_white, roof_deck)
    apt_closed = W674381005_RING + [W674381005_RING[0]]
    for i in range(len(W674381005_RING)):
        _window_grid_on_seg(
            root, *apt_closed[i], *apt_closed[i + 1],
            z_bot=9.4, z_top=99.8, floor_h=3.35, bay_w=3.6,
            win_w_ratio=0.66, win_h_ratio=0.68, offset_out=0.07,
            glass_mat=dark_glass, sill_mat=apt_brick_lt,
        )

    # 3c. North 1F commercial pavilion `小悦集` (`w1203382477`, `Z = 0.15..6.20 m`)
    _extrude_poly(root, W1203382477_RING, _PLAZA_Z, 6.20, terra_warm, roof_deck)

    # =========================================================================
    # 4. SURROUNDING QUADRANT CONTROL & INFERRED STREET-WALL BUILDINGS (inside `[4, 1]`)
    # =========================================================================
    # 4a. NW Quadrant: 18F Classical Beige Stone Tower (`珠江罗马嘉园 / 中国银行大厦`, `C10-DY-F` left & `C10-DY-R` far center)
    nw_podium = [(4608.0, 1296.5), (4661.0, 1296.5), (4661.0, 1344.0), (4608.0, 1344.0)]
    nw_tower = [(4616.0, 1300.0), (4657.0, 1300.0), (4657.0, 1339.0), (4616.0, 1339.0)]
    _extrude_poly(root, nw_podium, 0.13, 10.2, nw_stone_dk, roof_deck)
    _extrude_poly(root, nw_tower, 10.2, 68.5, nw_stone, roof_deck)
    for i in range(4):
        p0, p1 = nw_tower[i], nw_tower[(i + 1) % 4]
        _window_grid_on_seg(root, p0[0], p0[1], p1[0], p1[1], 11.2, 66.8, 3.6, 4.2, 0.58, 0.64, 0.07, dark_glass, nw_stone_dk)
    # NW further north residential towers along `青年路` west side (`C10-QN-R` distant background)
    for bx0, by0, bx1, by1, bh in ((4605.0, 1368.0, 4648.0, 1412.0, 62.0), (4602.0, 1435.0, 4645.0, 1488.0, 65.0)):
        ring = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]
        _extrude_poly(root, ring, 0.13, bh, qnh_tower, roof_deck)
        for i in range(4):
            _window_grid_on_seg(root, *ring[i], *ring[(i + 1) % 4], 4.0, bh - 1.5, 3.2, 3.8, 0.58, 0.62, 0.06, dark_glass)

    # 4b. SE Quadrant West (`X in [4735, 4836]`): 2F dark dining podium (`小辣妹烤鱼`, `E11_axis`) + `青年汇` 22F residential towers
    se_shop = [(4736.0, 1236.0), (4832.0, 1236.5), (4832.0, 1248.2), (4736.0, 1247.8)]
    _extrude_poly(root, se_shop, 0.13, 8.4, se_retail_dk, roof_deck)
    _window_grid_on_seg(root, 4832.0, 1248.2, 4736.0, 1247.8, 0.4, 7.8, 3.8, 4.6, 0.78, 0.76, 0.06, warm_display)
    for tx0, ty0, tx1, ty1, th in (
        (4742.0, 1182.0, 4784.0, 1214.0, 74.0),
        (4798.0, 1176.0, 4842.0, 1208.0, 78.0),
        (4748.0, 1126.0, 4796.0, 1156.0, 72.0),
    ):
        ring = [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)]
        _extrude_poly(root, ring, 0.13, th, qnh_tower, roof_deck)
        for i in range(4):
            _window_grid_on_seg(root, *ring[i], *ring[(i + 1) % 4], 4.0, th - 1.5, 3.1, 3.8, 0.60, 0.62, 0.06, dark_glass)

    # 4c. SE Quadrant East (`X in [4850, 4968]`): `星河实验学校（南校区）` beige stone-pilaster campus wall + 6F red/white residential slabs (`C10-DM-R` left!)
    wall_pts = [(4848.0, 1250.5), (4888.0, 1260.0), (4918.0, 1271.2), (4964.0, 1286.6)]
    for i in range(len(wall_pts) - 1):
        x0, y0 = wall_pts[i]
        x1, y1 = wall_pts[i + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        npil = max(2, int(seg_l // 5.5))
        for p in range(npil):
            u0, u1 = p / npil, (p + 1) / npil
            px, py = x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0
            qx, qy = x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1
            root.box((px, py, 1.55), (0.65, 0.65, 2.9), campus_wall_beige)
            root.beam((px, py, 0.75), (qx, qy, 0.75), 0.35, 1.3, campus_wall_beige)
            root.beam((px, py, 2.05), (qx, qy, 2.05), 0.22, 1.1, nw_stone_dk)

    # 6F red-and-white residential slab buildings behind the campus wall (`C10-DM-R` left skyline!)
    for sx0, sy0, sx1, sy1 in ((4858.0, 1222.0, 4908.0, 1238.0), (4916.0, 1236.0, 4964.0, 1254.0)):
        ring = [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)]
        _extrude_poly(root, ring, 0.13, 19.8, slab_red, roof_deck)
        # White vertical stair/balcony bays
        for k in range(3):
            bx = sx0 + (k + 0.5) * (sx1 - sx0) / 3.0
            root.box((bx, 0.5 * (sy0 + sy1), 10.1), (4.2, (sy1 - sy0) + 0.3, 19.6), slab_white)
        for i in range(4):
            _window_grid_on_seg(root, *ring[i], *ring[(i + 1) % 4], 1.5, 18.8, 3.0, 3.4, 0.56, 0.60, 0.06, dark_glass)

    # 4d. SW Quadrant OSM Setback Residential Towers (`w1243657420`, `w1344486055` — `青年汇 3期`)
    w1243 = [
        (4654.81, 1099.51), (4655.04, 1063.43), (4697.41, 1056.12), (4699.02, 1062.28),
        (4686.42, 1159.36), (4655.04, 1155.47), (4654.81, 1119.39), (4669.24, 1117.10), (4671.31, 1102.26),
    ]
    w1344 = [(4537.29, 1135.31), (4544.50, 1119.04), (4627.34, 1139.31), (4625.52, 1150.08)]
    _extrude_poly(root, w1243, 0.13, 66.0, qnh_tower, roof_deck)
    _extrude_poly(root, w1344, 0.13, 62.0, qnh_tower, roof_deck)


def build_greenery(ir, root) -> None:
    bark = ir.mat("JP_G_Bark", "#574c41", rough=0.88)
    twig = ir.mat("JP_G_Twig", "#685b4e", rough=0.86)
    planter_stone = ir.mat("JP_G_PlanterStone", "#9a958c", rough=0.76)
    pine_mats = (
        ir.mat("JP_G_Pine0", "#223826", kind="leaf", rough=0.82),
        ir.mat("JP_G_Pine1", "#2f4733", kind="leaf", rough=0.79),
        ir.mat("JP_G_Pine2", "#3b563f", kind="leaf", rough=0.76),
    )
    hedge_dk = (
        ir.mat("JP_G_Hedge0", "#2b3d26", kind="leaf", rough=0.85),
        ir.mat("JP_G_Hedge1", "#3c4e32", kind="leaf", rough=0.82),
        ir.mat("JP_G_Hedge2", "#4a5e3e", kind="leaf", rough=0.80),
    )
    hedge_winter = (
        ir.mat("JP_G_WinterHedge0", "#5b4d3b", kind="leaf", rough=0.88),
        ir.mat("JP_G_WinterHedge1", "#6e5d47", kind="leaf", rough=0.86),
        ir.mat("JP_G_WinterHedge2", "#7c6a52", kind="leaf", rough=0.84),
    )

    # 1. Winter hedge divider between eastbound main & south auxiliary west of `青年路` (`C10-DY-F` foreground!)
    root.box((4596.0, 1257.6, 0.42), (124.0, 0.95, 0.72), hedge_winter[1])
    hedge_fringe(root.child((4534.0, 1257.6, 0.08), 0.0), Random(91042), twig, hedge_winter, 124.0, 0.95, 0.74)

    # 2. Circular granite planter beds & winter ornamental trees on Joy City's West & South plazas (`C10-QN-R`, `C10-DM-F/R`)
    for idx, (px, py) in enumerate(((4722.0, 1368.0), (4719.0, 1392.0), (4716.0, 1422.0), (4713.0, 1452.0))):
        root.cylinder((px, py, _PLAZA_Z), (px, py, _PLAZA_Z + 0.48), 2.4, planter_stone, segments=14)
        root.cylinder((px, py, _PLAZA_Z + 0.48), (px, py, _PLAZA_Z + 0.54), 2.0, hedge_dk[1], segments=14)
        winter_street_tree(root.child((px, py, _PLAZA_Z + 0.50)), Random(91100 + idx), bark, twig, scale=0.90, fine_branches=True, trunk_sides=10)

    # 3. Deciduous winter street trees along Joy City south frontage, `大悦公寓` sidewalk, SW/SE sidewalks & NW corner
    south_plaza_trees = [
        (4756.0, 1301.0), (4778.0, 1301.5), (4802.0, 1302.5), (4842.0, 1305.5),
        (4868.0, 1312.0), (4912.0, 1325.5), (4932.0, 1332.5), (4948.0, 1338.0),
    ]
    for idx, (tx, ty) in enumerate(south_plaza_trees):
        winter_street_tree(root.child((tx, ty, _PLAZA_Z)), Random(91200 + idx), bark, twig, scale=0.94, fine_branches=True, trunk_sides=10)

    sw_se_trees = [
        (4560.0, 1246.2), (4588.0, 1246.2), (4616.0, 1246.2), (4644.0, 1246.2),
        (4745.0, 1249.2), (4775.0, 1249.2), (4808.0, 1249.2),
        (4656.0, 1318.0), (4654.0, 1352.0), (4651.0, 1388.0), (4648.0, 1428.0),
    ]
    for idx, (tx, ty) in enumerate(sw_se_trees):
        winter_street_tree(root.child((tx, ty, 0.13)), Random(91300 + idx), bark, twig, scale=0.92, fine_branches=(idx >= 4), trunk_sides=9)

    # Evergreen cypress cluster on NW corner behind traffic signs (`C10-QN-F` far left!)
    for idx, (cx, cy) in enumerate(((4661.5, 1302.0), (4664.2, 1306.5), (4659.0, 1308.0))):
        evergreen_cypress(root.child((cx, cy, 0.13)), Random(91400 + idx), bark, pine_mats, height=6.6, radius=1.55)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="JP_T_")

    # Keep immediate camera cones clear (`Main [4660,1260]`, `Offset [4668,1261]`, `Audit_QN [4683,1415]`, `Audit_DM [4951,1287]`)
    # while populating realistic intersection, main-road, auxiliary-road, e-bike, and plaza pedestrian life!
    cars_spec = [
        # Crossing / turning through `朝阳北路 × 青年路` (`C10-QN-F` mid-ground white & silver cars, kept ahead of `Offset`!)
        (4691.0, 1266.2, 0.0, 0.06, "pearl", False, False),
        (4706.5, 1265.2, 0.0, 0.02, "silver_warm", False, False),
        (4698.0, 1278.8, 0.0, pi, "charcoal_car", True, False),
        # `朝阳北路` east arm (`Audit_DM` / `C10-DM-R` westbound waiting cars at left & eastbound cars mid-corridor)
        (4938.0, 1311.5, 0.0, pi + 0.30, "pearl", True, False),
        (4926.0, 1307.2, 0.0, pi + 0.30, "charcoal_car", False, False),
        (4946.0, 1318.2, 0.0, pi + 0.30, "slate", False, False),
        (4842.0, 1267.5, 0.0, 0.14, "pearl", False, False),
        (4876.0, 1274.8, 0.0, 0.24, "sun", False, True),
        # `青年路` north arm (`Audit_QN` / `C10-QN-R` southbound & northbound vehicles, clear of `[4683, 1415]->116°` ray!)
        (4676.8, 1388.0, 0.0, -0.45 * pi, "pearl", True, False),
        (4686.8, 1368.0, 0.0, 0.54 * pi, "silver_warm", False, False),
        (4673.2, 1452.0, 0.0, -0.48 * pi, "charcoal_car", False, False),
        # West approach upstream of `Main`
        (4628.0, 1264.6, 0.0, 0.0, "charcoal_car", False, False),
        (4636.0, 1278.5, 0.0, pi, "bone", False, False),
    ]
    for cx, cy, cz, yaw, col, is_tall, is_taxi in cars_spec:
        if is_taxi:
            car(root.child((cx, cy, cz), yaw), m, m[col], tall=is_tall, taxi_gold=m["blue"])
        else:
            car(root.child((cx, cy, cz), yaw), m, m[col], tall=is_tall)

    # Transit bus on westbound `朝阳北路` (`C10-DM-R` left-center bus!)
    bus(root.child((4914.0, 1302.5, 0.0), pi + 0.30), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)

    # Parked & moving e-bikes/bicycles along Joy City south non-motorized strip & SW corner (`C10-DM-F/R`, `C10-QN-F`)
    for k in range(10):
        bx = 4872.0 + k * 2.8
        by = 1311.5 + k * 0.92
        cycle(root.child((bx, by, _PLAZA_Z), 0.45 * pi), m, m["sun" if k % 2 == 0 else "blue"], electric=(k % 3 != 0), rider=None)
    for k in range(6):
        cycle(root.child((4664.0 + k * 1.9, 1291.8, _PLAZA_Z), -0.4 * pi), m, m["blue" if k % 2 == 0 else "pearl"], electric=True, rider=None)
    cycle(root.child((4684.6, 1396.0, 0.0), -0.45 * pi), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((4936.0, 1298.5, 0.0), pi + 0.30), m, m["blue"], electric=False, rider=m["denim"], summer=False)

    # Pedestrians on Joy City SW corner plaza, west plaza & SE corner (`C10-QN-F/R`, `C10-DM-F`)
    ped_pts = [
        (4736.0, 1316.0), (4748.0, 1326.0), (4768.0, 1348.0), (4782.0, 1338.0),
        (4726.0, 1375.0), (4732.0, 1402.0), (4884.0, 1326.0), (4908.0, 1336.0),
    ]
    tops = ("ink", "clay", "sage", "sand")
    for i, (px, py) in enumerate(ped_pts):
        pedestrian(
            root.child((px, py, _PLAZA_Z), (i * 1.1) % (2.0 * pi)),
            m,
            m[tops[i % len(tops)]],
            m["denim" if i % 2 == 0 else "ink"],
            index=i % 5,
            winter=True,
        )


def build_context(ir, root) -> None:
    """80 m preview-only neighbor context (`X in [5000, 5076]` east across `四季星河西路` — `世丰国际大厦` & road continuation)."""
    ctx_asphalt = ir.mat("JP_C_Asphalt", "#4d5057", rough=0.84, kind="asphalt")
    ctx_apron = ir.mat("JP_C_Apron", "#89857d", rough=0.82)
    ctx_office = ir.mat("JP_C_ShifengOffice", "#b8bdc4", rough=0.58)
    ctx_glass = ir.mat("JP_C_OfficeGlass", "#3f5566", rough=0.26, metal=0.35, kind="glass")
    ctx_res = ir.mat("JP_C_EastRes", "#c5baa9", rough=0.74)
    ctx_roof = ir.mat("JP_C_Roof", "#76787c", rough=0.85)

    # East neighbor ground & road continuation (`X in [5000.05, 5076.0]`, strictly outside `core` `[4000, 1000, 5000, 2000]`)
    ctx_clip = sg.box(5000.05, 1160.0, 5076.0, 1520.0)
    e_road = _lane_poly([(5000.05, 1323.8), (5038.0, 1335.0), (5075.0, 1344.5)], 36.0).intersection(ctx_clip)
    e_branch = _lane_poly([(5002.0, 1160.0), (5000.6, 1316.0)], 10.0).intersection(ctx_clip)
    e_union = so.unary_union([e_road, e_branch])
    e_apron = ctx_clip.difference(e_union.buffer(0.05))
    _emit_shapely_prisms(root, e_union, -0.04, 0.0, ctx_asphalt)
    _emit_shapely_prisms(root, e_apron, 0.0, 0.13, ctx_apron)

    # `世丰国际大厦` (`C10-DM-F` right background across `四季星河西路`, `X in [5014, 5066], Y in [1356, 1404]`)
    shifeng = [(5014.0, 1356.0), (5064.0, 1362.0), (5062.0, 1402.0), (5012.0, 1396.0)]
    _extrude_poly(root, shifeng, 0.13, 58.0, ctx_office, ctx_roof)
    for i in range(4):
        _window_grid_on_seg(root, *shifeng[i], *shifeng[(i + 1) % 4], 4.5, 56.0, 3.8, 4.4, 0.72, 0.70, 0.06, ctx_glass)

    # SE east-neighbor residential block (`X in [5016, 5068], Y in [1258, 1296]`)
    se_ctx = [(5016.0, 1258.0), (5068.0, 1266.0), (5065.0, 1296.0), (5013.0, 1288.0)]
    _extrude_poly(root, se_ctx, 0.13, 44.0, ctx_res, ctx_roof)
