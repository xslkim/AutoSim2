"""BJ12 C10 `joy-pilot` isolated placement & streetscape refinement in `[4, 1]` (`[4000, 1000, 5000, 2000]`, World ENU).

BJ12 upgrades over BJ11 baseline (`districts/bj11/joy-pilot/model.py`):
1. Traffic & Guardrail Clearance (`baseline.json` `vehicle [4946.0, 1318.2]: JP_R_GuardrailWhite` & `BJ12_C10_01` sightline):
   - Repositions the WB `slate` sedan from `(4946.0, 1318.2)` (on top of `n_guard_pts`) cleanly into the WB middle lane center
     `(4955.0, 1315.0)` aligned to exact carriageway tangent (`pi + 0.336`, `> 5.8 m` clear of both central & north guardrails),
     moves `(4938.0, 1311.5)` west of new camera `BJ12_C10_01 [4934.0, 1309.0]` to `(4888.0, 1293.8)` so the `51°` view is
     unobstructed, and adds lane-centered traffic on `四季星河西路` (`16 -> 18` vehicles, `0` deletions).
2. West Gate (`青年路西门`, `BD_008 C10-XM-F / C10-XM-R`, `Audit_QN` / `Main` / `Offset`):
   - Adds ground-floor dark charcoal-stone structural end piers (`首层深色石材端柱`), `3.0 m` recessed double-bay glass wind
     vestibule doors (`内退风斗门`), cantilevered steel-and-glass flat entrance canopy with crisp outer corner (`悬挑雨篷外角`),
     pink origami star emblem + `大悦城 JOY CITY` 3D letters, north 3-vertical-lightbox black-stone plinth, south giant royal-blue
     vertical billboard bay + horizontal-mullion glass facade, yellow-black striped warning bollards (`门前阻车桩`), and `青年路`
     east-curb white-fenced bike lane stencil & organized bicycle strip (`自行车带`).
3. Architectural Louvers & Under-Glass Interior Backing (`百叶、玻璃后景`):
   - Adds metallic horizontal spandrel & transom louver bands (`7.9..9.2 m` & behind 2F glass) and multi-depth warm lit retail
     partitions, ceiling light troughs, and mezzanine slabs behind SW, West, South, SE, and East storefront glass.
4. East Side (`四季星河西路` & `大悦公寓` East Base, `BD_009 C10-DB-F / C10-DB-R`, `BJ12_C10_01` & `Audit_DM`):
   - Refines `四季星河西路` (`w220911622`) with 2 dashed lanes, west white U-shaped motor/bike guardrail with a clean break
     (`Y in [1440.5, 1453.5]`) & yellow reflective end posts at the garage driveway throat, curbside stone bollards, winter trees,
     and silver curved-arm streetlamps.
   - Adds the 2-story grey-metal & glass retail annex (`INSTYLE` 底商附楼, `X in [4943.5, 4956.0], Y in [1360.0, 1418.0]`) at
     `大悦公寓` NE base, the sloped green buffer mound & trimmed hedge (`缓坡绿篱`, `Y in [1419.5, 1439.8]`), and the curved-top
     white colonnade underground parking ramp portal wall-end (`白色弧顶门廊墙端`, `Y in [1441.8, 1452.2]`) + blue `P` sign &
     dark-grey `大悦城 → P` wayfinding totem (strictly external visible parts only; zero fabricated underground ramp tunnels).
5. Strictly preserves `[3, 0]`, old `E11` cameras,北侧开放绿地 (`BD_007 C10-HC`), and city registries untouched.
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

# Refined commercial podium ring of `w220911627` (`朝阳大悦城`), with a `3.0 m` recessed vestibule pocket at the `青年路` West Gate
# (`Y ≈ 1410.5..1424.5`, `BD_008 C10-XM-F/R`) and northern open park setback (`Y ≈ 1484..1486`, `BD_007 C10-HC-F/R`).
JOY_MALL_PODIUM_RING = [
    (4726.04, 1484.65), (4730.42, 1468.85), (4738.72, 1466.02), (4750.93, 1466.28),
    (4747.73, 1431.72), (4750.45, 1425.35), (4753.30, 1426.45), (4758.15, 1415.10),
    (4755.30, 1413.98), (4758.09, 1407.49), (4759.05, 1396.07), (4763.84, 1386.18),
    (4811.58, 1339.46), (4833.74, 1324.66), (4855.12, 1324.66), (4874.39, 1327.13),
    (4874.99, 1334.67), (4896.43, 1336.01), (4905.21, 1346.53), (4905.37, 1370.75),
    (4905.10, 1384.92), (4895.44, 1395.12), (4885.64, 1394.97), (4886.68, 1417.28),
    (4873.99, 1428.30), (4869.55, 1426.10), (4860.44, 1429.13), (4849.18, 1441.20),
    (4846.36, 1450.02), (4849.32, 1454.28), (4838.32, 1465.75), (4826.36, 1467.13),
    (4822.50, 1482.40), (4804.00, 1484.80), (4784.00, 1485.60), (4762.00, 1484.40),
    (4746.00, 1483.80),
]

# Upper podium ring (3F+, bridges smoothly across the 1–2F recessed West Gate vestibule)
JOY_MALL_UPPER_RING = [
    (4726.04, 1484.65), (4730.42, 1468.85), (4738.72, 1466.02), (4750.93, 1466.28),
    (4747.73, 1431.72), (4758.09, 1407.49), (4759.05, 1396.07), (4763.84, 1386.18),
    (4811.58, 1339.46), (4833.74, 1324.66), (4855.12, 1324.66), (4874.39, 1327.13),
    (4874.99, 1334.67), (4896.43, 1336.01), (4905.21, 1346.53), (4905.37, 1370.75),
    (4905.10, 1384.92), (4895.44, 1395.12), (4885.64, 1394.97), (4886.68, 1417.28),
    (4873.99, 1428.30), (4869.55, 1426.10), (4860.44, 1429.13), (4849.18, 1441.20),
    (4846.36, 1450.02), (4849.32, 1454.28), (4838.32, 1465.75), (4826.36, 1467.13),
    (4822.50, 1482.40), (4804.00, 1484.80), (4784.00, 1485.60), (4762.00, 1484.40),
    (4746.00, 1483.80),
]

# Exact OSM exterior ring of `w674381005` (`大悦公寓` South Tower, independent 28F / `103.55 m`)
W674381005_RING = [
    (4868.97, 1401.25), (4879.53, 1391.31), (4915.09, 1391.11), (4914.95, 1363.97),
    (4923.79, 1354.96), (4943.45, 1354.93), (4943.53, 1401.12), (4914.43, 1401.17),
    (4914.45, 1419.26), (4869.15, 1419.34),
]

# Visually corroborated North Apartment Block (`大悦公寓北楼`, `BD_007 C10-HC-F/R` & `BD_009 C10-DB-R`)
JOY_APT_NORTH_RING = [
    (4836.0, 1462.0), (4876.0, 1461.5), (4876.5, 1502.5), (4836.2, 1503.0),
]

# Exact OSM exterior ring of `w1203382477` (`小悦集`, 1F north pavilion across `四季星河南街`)
W1203382477_RING = [
    (4846.32, 1570.00), (4957.29, 1574.76), (4955.69, 1657.76),
    (4850.14, 1658.74), (4848.23, 1603.39),
]


def _north_st_center_y(x: float) -> float:
    """Centerline Y of `四季星河南街` (`X in [4682, 4980]`), placing `BJ11_C10_01` in south lane & `BJ11_C10_02` in north lane."""
    if x <= 4703.0:
        return 1557.8
    if x <= 4860.0:
        u = (x - 4703.0) / (4860.0 - 4703.0)
        return 1557.8 + u * (1559.2 - 1557.8)
    u = min(1.0, (x - 4860.0) / (4980.0 - 4860.0))
    return 1559.2 + u * (1564.2 - 1559.2)


def _east_st_center_x(y: float) -> float:
    """Centerline X of `四季星河西路` (`Y in [1320, 1564.2]`)."""
    if y <= 1350.0:
        u = max(0.0, (y - 1320.0) / 30.0)
        return 4986.5 + u * (4986.0 - 4986.5)
    if y <= 1445.0:
        u = (y - 1350.0) / (1445.0 - 1350.0)
        return 4986.0 + u * (4982.5 - 4986.0)
    u = min(1.0, (y - 1445.0) / (1564.2 - 1445.0))
    return 4982.5 + u * (4979.3 - 4982.5)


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


def _louver_band_on_seg(
    scope,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    z_bot: float,
    z_top: float,
    step_z: float,
    offset_out: float,
    blade_mat: int,
) -> None:
    """Horizontal architectural louver blades (`百叶带`) along an exterior or behind-glass segment."""
    seg_len = math.hypot(x1 - x0, y1 - y0)
    if seg_len < 0.4 or z_top - z_bot < step_z:
        return
    ux, uy = (x1 - x0) / seg_len, (y1 - y0) / seg_len
    nx, ny = uy, -ux
    ax, ay = x0 + nx * offset_out, y0 + ny * offset_out
    bx, by = x1 + nx * offset_out, y1 + ny * offset_out
    z = z_bot
    while z <= z_top + 1e-4:
        scope.beam((ax, ay, z), (bx, by, z), 0.08, 0.07, blade_mat)
        z += step_z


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
    """World ENU `Z = 0.000 m` carriageway polygons inside `[4000.5, 1000.5, 4999.95, 1999.5]`."""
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
    cyn_s_aux_e = _lane_poly([
        (4708.0, 1254.9), (4809.0, 1254.7), (4844.8, 1258.0),
        (4886.4, 1267.3), (4915.2, 1278.4), (4951.0, 1289.8), (4983.2, 1301.0), (4999.0, 1306.4),
    ], 7.8)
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

    # 4. Main `朝阳北路 × 青年路` 4-way Intersection Table
    jct_main = sg.Polygon([
        (4674.0, 1250.0), (4724.0, 1250.5), (4726.0, 1294.5), (4673.0, 1293.5),
    ]).buffer(4.0, join_style=1)

    # 5. East Branch (`甘露园中街 / 四季星河西路`, `BD_009 C10-DB-F/R`) & North `四季星河南街` (`BD_007 C10-HC-F/R`)
    ganluyuan_s = _lane_poly([(4988.5, 1318.0), (4989.2, 1272.0), (4991.5, 1215.0), (4995.0, 1110.0)], 16.5)
    xinghe_w_n = _lane_poly([(4986.5, 1320.0), (4986.0, 1350.0), (4982.5, 1445.0), (4979.3, 1564.2), (4977.0, 1650.0)], 15.6)
    jct_east = sg.box(4968.0, 1294.0, 4999.0, 1346.0)
    # Visible curbside garage driveway throat off `四季星河西路` (`BD_009 C10-DB-F/R`, external apron only — no underground ramp!)
    east_garage_throat = sg.box(4954.6, 1441.8, 4978.0, 1452.2)

    xinghe_s_pts = [(4460.0, 1561.5), (4681.7, 1558.2), (4703.0, 1557.8), (4770.0, 1558.4), (4860.0, 1559.2), (4980.0, 1564.2), (4998.5, 1565.0)]
    xinghe_s_st = _lane_poly(xinghe_s_pts, 14.2)
    north_service_throat = sg.box(4816.5, 1545.0, 4824.5, 1553.5)

    main_poly = so.unary_union([
        cyn_eb_w, cyn_wb_w, cyn_eb_e, cyn_wb_e, qn_sb_s, qn_nb_s, qn_sb_n, qn_nb_n, jct_main, jct_east,
    ]).intersection(_CORE_CLIP)
    aux_poly = so.unary_union([
        cyn_s_aux_w, cyn_n_aux_w, cyn_s_aux_e, cyn_n_aux_e,
        qn_w_aux_s, qn_e_aux_s, qn_w_aux_n, qn_e_aux_n,
        ganluyuan_s, xinghe_w_n, east_garage_throat, xinghe_s_st, north_service_throat,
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
    _paint_strip(root, cx - fx * 2.2, cy - fy * 2.2, cx + fx * 0.8, cy + fy * 0.8, 0.22, z, mat)
    tip = (cx + fx * 2.4, cy + fy * 2.4, z)
    bl = (cx + fx * 0.7 - rx * 0.55, cy + fy * 0.7 - ry * 0.55, z)
    br = (cx + fx * 0.7 + rx * 0.55, cy + fy * 0.7 + ry * 0.55, z)
    root.mesh([tip, br, bl], [(0, 1, 2)], mat)


def build_road(ir, root) -> None:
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
    park_turf = mat("NorthParkTurf", "#4d593d", rough=0.88)
    park_soil = mat("NorthParkSoil", "#4a4339", rough=0.90)
    curb_stone = mat("CurbStone", "#9a968d", rough=0.74)
    bollard_granite = mat("StoneBollard", "#848179", rough=0.70)
    warn_yellow = mat("WarnBollardYellow", "#e0ab26", rough=0.45, kind="paint")
    warn_black = mat("WarnBollardBlack", "#25272b", rough=0.52, kind="paint")
    white_line = mat("WhiteLine", "#e7e4db", rough=0.58, kind="paint")
    amber_line = mat("AmberLine", "#d99b2e", rough=0.58, kind="paint")
    fence_white = mat("GuardrailWhite", "#e4e6e8", rough=0.38, metal=0.20, kind="paint")
    fence_base = mat("GuardrailBase", "#3b3e42", rough=0.72, metal=0.30, kind="metal")
    pole_grey = mat("SignalPoleDarkGrey", "#4a4e54", rough=0.46, metal=0.55, kind="metal")
    lamp_silver = mat("LampSilver", "#aeb4bc", rough=0.38, metal=0.65, kind="metal")
    lamp_glow = mat("LampHead", "#dcdad2", rough=0.35)
    sign_blue = mat("TrafficSignBlue", "#1f4e8c", rough=0.42, kind="paint")
    sign_white = mat("TrafficSignWhite", "#eceef0", rough=0.42, kind="paint")
    sign_red = mat("TrafficSignRed", "#c2352b", rough=0.42, kind="paint")
    totem_black = mat("WayfindingTotemBlack", "#23262b", rough=0.48, metal=0.18)
    totem_orange = mat("WayfindingOrange", "#dc6b2f", rough=0.42, kind="paint")
    cast_iron = mat("CastIron", "#464340", rough=0.62, metal=0.50, kind="metal")
    sig_black = mat("SignalHousing", "#222428", rough=0.55)
    sig_red = mat("SignalRed", "#c9332b", rough=0.35, kind="paint")
    sig_green = mat("SignalGreen", "#2e9e5b", rough=0.35, kind="paint")

    main_poly, aux_poly, road_union = _road_geometries()

    # 1. Subgrade strictly below `Z = 0`
    root.box((4725.0, 1380.0, -0.20), (546.0, 620.0, 0.38), subgrade)

    # 2. Ground-level (`Z = 0.000 m`) carriageways (`0.0 m2` non-asphalt overlap)
    _emit_shapely_prisms(root, main_poly, -0.04, 0.0, asphalt_main)
    _emit_shapely_prisms(root, aux_poly, -0.04, 0.0, asphalt_aux)

    # 3. Non-overlapping granite plazas, north open green park (`北侧开放绿地`), east buffer green slope (`缓冲绿坡`), and sidewalks
    road_keepout = road_union.buffer(0.06)
    north_green_park = sg.Polygon([
        (4703.0, 1485.0), (4816.0, 1484.5), (4816.0, 1545.2), (4701.5, 1544.0),
    ]).difference(road_keepout).intersection(_CORE_CLIP)
    north_east_slope = sg.Polygon([
        (4825.0, 1504.0), (4938.0, 1506.0), (4938.0, 1547.5), (4825.0, 1545.5),
    ]).difference(road_keepout).intersection(_CORE_CLIP)
    # `BD_009 C10-DB-F/R` East buffer green slope (`缓坡绿篱`) between 2F `INSTYLE` retail annex (`Y <= 1418`) and garage throat (`Y >= 1441.8`)
    east_buffer_slope = sg.Polygon([
        (4941.5, 1419.5), (4965.5, 1419.5), (4965.2, 1440.2), (4941.5, 1440.2),
    ]).difference(road_keepout).intersection(_CORE_CLIP)

    ne_joy_plaza = sg.Polygon([
        (4695.0, 1291.0), (4830.0, 1292.0), (4912.0, 1312.0), (4976.0, 1336.0),
        (4972.0, 1554.0), (4692.0, 1551.0),
    ]).difference(road_keepout).difference(north_green_park.buffer(0.02)).difference(north_east_slope.buffer(0.02)).difference(east_buffer_slope.buffer(0.02)).intersection(_CORE_CLIP)

    other_aprons = (
        sg.box(4452.0, 1085.0, 4998.5, 1685.0)
        .difference(road_keepout)
        .difference(ne_joy_plaza.buffer(0.02))
        .difference(north_green_park.buffer(0.02))
        .difference(north_east_slope.buffer(0.02))
        .difference(east_buffer_slope.buffer(0.02))
        .intersection(_CORE_CLIP)
    )

    _emit_shapely_prisms(root, ne_joy_plaza, 0.0, _PLAZA_Z, plaza_granite)
    _emit_shapely_prisms(root, north_green_park, 0.0, _PLAZA_Z + 0.08, park_turf)
    _emit_shapely_prisms(root, north_east_slope, 0.0, _PLAZA_Z + 0.12, park_turf)
    _emit_shapely_prisms(root, east_buffer_slope, 0.0, _PLAZA_Z + 0.14, park_turf)
    _emit_shapely_prisms(root, other_aprons, 0.0, 0.13, sidewalk_brick)

    # Gentle micro-topography green mounds (`微地形绿坡` on North & East green slopes)
    mound_w = sg.Polygon([(4710.0, 1496.0), (4808.0, 1495.0), (4806.0, 1541.0), (4708.0, 1540.0)]).intersection(north_green_park)
    mound_e = sg.Polygon([(4830.0, 1514.0), (4924.0, 1516.0), (4922.0, 1544.0), (4830.0, 1542.5)]).intersection(north_east_slope)
    mound_db = sg.Polygon([(4943.0, 1421.0), (4963.5, 1421.0), (4963.2, 1438.8), (4943.0, 1438.8)]).intersection(east_buffer_slope)
    _emit_shapely_prisms(root, mound_w, _PLAZA_Z + 0.08, 0.62, park_turf)
    _emit_shapely_prisms(root, mound_e, _PLAZA_Z + 0.12, 0.58, park_turf)
    _emit_shapely_prisms(root, mound_db, _PLAZA_Z + 0.14, 0.78, park_turf)

    # Granite curb band & square tree pits along south edge of `四季星河南街` (`Y ≈ 1544..1551.8`, `C10-HC-F/R`)
    for tx in range(4708, 4932, 11):
        cy_rd = _north_st_center_y(float(tx))
        sy_curb = cy_rd - 7.18
        root.box((float(tx) + 3.0, sy_curb - 0.16, 0.10), (10.8, 0.24, 0.20), curb_stone)
        pit_y = sy_curb - 1.35
        root.box((float(tx), pit_y, _PLAZA_Z + 0.03), (1.70, 1.70, 0.06), park_soil)
        for dx_f, dy_f, wx_f, wy_f in (
            (0.0, 0.88, 1.92, 0.16), (0.0, -0.88, 1.92, 0.16),
            (-0.88, 0.0, 0.16, 1.60), (0.88, 0.0, 0.16, 1.60),
        ):
            root.box((float(tx) + dx_f, pit_y + dy_f, _PLAZA_Z + 0.06), (wx_f, wy_f, 0.12), curb_stone)

        if tx < 4920 and not (4813 <= tx <= 4824):
            bx0, bx1 = float(tx) + 1.55, float(tx) + 9.35
            by0 = _north_st_center_y(0.5 * (bx0 + bx1)) - 9.45
            by1 = by0 + 2.05
            z_b = _PLAZA_Z + 0.012
            _paint_strip(root, bx0, by0, bx1, by0, 0.11, z_b, white_line)
            _paint_strip(root, bx0, by1, bx1, by1, 0.11, z_b, white_line)
            _paint_strip(root, bx0, by0, bx0, by1, 0.11, z_b, white_line)
            _paint_strip(root, bx1, by0, bx1, by1, 0.11, z_b, white_line)

    # Warm decorative granite paving bands on Joy City's SW & West Gate forecourt (`C10-QN-F/R`, `C10-XM-F/R`)
    sw_arc_band = sg.Point(4742.0, 1318.0).buffer(32.0).difference(sg.Point(4742.0, 1318.0).buffer(24.0)).intersection(ne_joy_plaza)
    xm_forecourt = sg.box(4734.0, 1404.0, 4756.0, 1433.0).intersection(ne_joy_plaza)
    _emit_shapely_prisms(root, sw_arc_band, _PLAZA_Z, _PLAZA_Z + 0.008, plaza_warm)
    _emit_shapely_prisms(root, xm_forecourt, _PLAZA_Z, _PLAZA_Z + 0.009, plaza_warm)

    # `BD_008 C10-XM-F/R` West Gate Forecourt Yellow-Black Warning Bollards & Stone Bollards (`门前阻车桩`) + Bike-Bay Markings (`自行车带`)
    for k_b in range(9):
        by_b = 1405.5 + k_b * 3.1
        bx_b = 4741.8 - (by_b - 1405.5) * 0.24
        root.cylinder((bx_b, by_b, _PLAZA_Z), (bx_b, by_b, _PLAZA_Z + 0.78), 0.075, warn_yellow, segments=8)
        for zs in (0.22, 0.48, 0.70):
            root.cylinder((bx_b, by_b, _PLAZA_Z + zs), (bx_b, by_b, _PLAZA_Z + zs + 0.09), 0.079, warn_black, segments=8)
    for k_sb in range(8):
        sy_b = 1392.0 + k_sb * 6.5
        sx_b = 4708.2 - (sy_b - 1392.0) * 0.075
        root.cylinder((sx_b, sy_b, _PLAZA_Z), (sx_b, sy_b, _PLAZA_Z + 0.58), 0.14, bollard_granite, segments=10)
    # West plaza curbside white-outlined non-motorized bike parking strip (`青年路西门自行车带`, `C10-XM-F/R`)
    z_plz_mk = _PLAZA_Z + 0.012
    _paint_strip(root, 4706.5, 1394.0, 4703.4, 1442.0, 0.11, z_plz_mk, white_line)
    _paint_strip(root, 4708.6, 1394.2, 4705.5, 1442.2, 0.11, z_plz_mk, white_line)
    _paint_strip(root, 4706.5, 1394.0, 4708.6, 1394.2, 0.11, z_plz_mk, white_line)
    _paint_strip(root, 4703.4, 1442.0, 4705.5, 1442.2, 0.11, z_plz_mk, white_line)

    # `BD_009 C10-DB-F/R` East Sidewalk Curb, Stone Bollards (`东侧阻车桩步道`) & Curved-Arm Lamps along `四季星河西路`
    for ey_b in range(1352, 1542, 6):
        if 1440 <= ey_b <= 1454:
            continue
        cx_e = _east_st_center_x(float(ey_b))
        curb_x = cx_e - 8.05
        root.box((curb_x, float(ey_b), 0.10), (0.24, 5.6, 0.20), curb_stone)
        root.cylinder((curb_x - 0.65, float(ey_b), _PLAZA_Z), (curb_x - 0.65, float(ey_b), _PLAZA_Z + 0.62), 0.13, bollard_granite, segments=10)
    for ely in (1358.0, 1388.0, 1418.0, 1460.0, 1492.0, 1524.0):
        elx = _east_st_center_x(ely) - 9.10
        root.cylinder((elx, ely, _PLAZA_Z), (elx, ely, _PLAZA_Z + 8.6), 0.10, lamp_silver, segments=8)
        root.beam((elx, ely, _PLAZA_Z + 8.2), (elx + 2.0, ely, _PLAZA_Z + 8.9), 0.055, 0.055, lamp_silver)
        root.box((elx + 2.05, ely, _PLAZA_Z + 8.86), (0.42, 0.22, 0.09), lamp_glow)

    # 4. Subtle tire wear tracks, tar crack seals & cast-iron manhole covers
    worn_tracks(root, 4510.0, 4672.0, (1260.4, 1264.5, 1268.6, 1276.4, 1280.4), asphalt_wear, seed=91041)
    worn_tracks(root, 4705.0, 4940.0, (1555.0, 1561.8), asphalt_wear, seed=91049)
    for mx, my in (
        (4676.0, 1264.2), (4712.0, 1278.5), (4685.2, 1396.0), (4932.0, 1285.0),
        (4902.0, 1295.0), (4722.0, 1555.2), (4846.0, 1560.8), (4982.5, 1372.0), (4980.8, 1435.0),
    ):
        iron_cover(root, mx, my, cast_iron, asphalt_wear)
    crack_seals(
        root,
        [
            (4652.0, 1260.3, 4670.0, 1261.6),
            (4730.0, 1264.8, 4748.0, 1265.3),
            (4924.0, 1291.0, 4942.0, 1296.8),
            (4836.0, 1556.0, 4854.0, 1557.2),
            (4982.0, 1364.0, 4981.2, 1384.0),
        ],
        tar_seam,
        seed=91042,
    )

    # 5. Lane Markings, Stop Lines, Arrows & Zebra Crosswalks (`Z = 0.006 m`)
    z_mk = 0.006
    for ly in (1262.4, 1266.6):
        _paint_dashed(root, [(4500.0, ly), (4648.0, ly)], 4.0, 5.0, 0.15, z_mk, white_line)
        _paint_strip(root, 4648.0, ly, 4674.5, ly, 0.16, z_mk, white_line)
    _paint_strip(root, 4674.8, 1258.6, 4674.8, 1270.6, 0.42, z_mk, white_line)
    for ly in (1260.4, 1264.5, 1268.6):
        _paint_arrow_straight(root, 4666.5, ly, 90.0, z_mk, white_line)

    for ly in (1276.4, 1280.4):
        _paint_dashed(root, [(4500.0, ly), (4672.0, ly)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_strip(root, 4500.0, 1271.5, 4674.0, 1271.5, 0.18, z_mk, amber_line)

    eb_e_spine = [(4725.0, 1264.7), (4808.9, 1264.5), (4844.2, 1267.8), (4885.8, 1277.1), (4914.6, 1288.2), (4972.0, 1308.2)]
    wb_e_spine = [(4972.0, 1321.4), (4909.8, 1299.5), (4865.3, 1287.2), (4827.4, 1281.0), (4725.0, 1279.9)]
    for shf in (-2.0, +2.0):
        _paint_dashed(root, [(x, y + shf) for x, y in eb_e_spine], 4.0, 5.0, 0.15, z_mk, white_line)
        _paint_dashed(root, [(x, y + shf) for x, y in wb_e_spine], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_strip(root, 4725.0, 1273.6, 4725.0, 1285.6, 0.42, z_mk, white_line)
    _paint_strip(root, 4969.5, 1302.5, 4972.8, 1313.6, 0.40, z_mk, white_line)
    for ay in (1288.5, 1292.3):
        _paint_arrow_straight(root, 4932.0, ay + 6.0, 72.0, z_mk, white_line)

    _paint_dashed(root, [(4688.5, 1412.0), (4682.9, 1480.8), (4681.8, 1545.0)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_dashed(root, [(4670.3, 1478.8), (4675.7, 1410.6), (4689.5, 1296.0)], 4.0, 5.0, 0.15, z_mk, white_line)
    # `青年路` east bike-lane edge stripe & white bicycle lane symbol (`C10-XM-F/R`)
    _paint_strip(root, 4699.8, 1345.0, 4695.8, 1455.0, 0.14, z_mk, white_line)
    _paint_arrow_straight(root, 4696.4, 1408.0, 355.0, z_mk, white_line)
    _paint_strip(root, 4681.5, 1295.0, 4695.0, 1295.4, 0.42, z_mk, white_line)
    _paint_strip(root, 4699.5, 1250.2, 4712.5, 1250.4, 0.42, z_mk, white_line)

    # `四季星河西路` (`xinghe_w_n`) two-lane dashed centerline, outer bike-lane stripe & south zebra crosswalk (`BD_009 C10-DB-F/R`)
    _paint_dashed(
        root,
        [(_east_st_center_x(1348.0) + 1.15, 1348.0), (_east_st_center_x(1445.0) + 1.15, 1445.0), (_east_st_center_x(1548.0) + 1.15, 1548.0)],
        4.0, 5.0, 0.15, z_mk, white_line,
    )
    _paint_strip(root, _east_st_center_x(1348.0) - 5.35, 1348.0, _east_st_center_x(1440.0) - 5.35, 1440.0, 0.15, z_mk, white_line)
    _paint_strip(root, _east_st_center_x(1454.0) - 5.35, 1454.0, _east_st_center_x(1548.0) - 5.35, 1548.0, 0.15, z_mk, white_line)
    for k_ez in range(8):
        z_x = 4979.2 + k_ez * 1.85
        _paint_strip(root, z_x, 1339.0, z_x, 1343.2, 0.52, z_mk, white_line)

    for zy in range(1252, 1291, 2):
        _paint_strip(root, 4676.2, float(zy), 4680.8, float(zy), 0.55, z_mk, white_line)
        _paint_strip(root, 4717.5, float(zy), 4722.2, float(zy), 0.55, z_mk, white_line)
    for zx in range(4682, 4716, 2):
        _paint_strip(root, float(zx), 1290.2, float(zx), 1294.6, 0.55, z_mk, white_line)
        _paint_strip(root, float(zx), 1250.8, float(zx), 1255.0, 0.55, z_mk, white_line)
    for k in range(14):
        u = k / 13.0
        zx = 4969.0 - u * 4.2
        zy = 1300.5 + u * 26.5
        _paint_strip(root, zx, zy, zx + 3.8, zy + 1.3, 0.58, z_mk, white_line)

    # 6. White Arched Guardrails — including `四季星河南街` central guardrail & `四季星河西路` west guardrail with garage break!
    s_guard_pts = [(4726.0, 1258.7), (4809.0, 1258.6), (4844.5, 1261.9), (4886.1, 1271.2), (4914.9, 1282.3), (4966.0, 1299.8)]
    for i in range(len(s_guard_pts) - 1):
        _white_arched_guardrail(root, fence_white, fence_base, *s_guard_pts[i], *s_guard_pts[i + 1], z_base=0.02)
    c_guard_pts = [(4726.0, 1272.3), (4818.0, 1272.8), (4855.0, 1277.6), (4898.0, 1288.6), (4966.0, 1312.6)]
    for i in range(len(c_guard_pts) - 1):
        _white_arched_guardrail(root, fence_white, fence_base, *c_guard_pts[i], *c_guard_pts[i + 1], z_base=0.02)
    n_guard_pts = [(4730.0, 1286.0), (4827.0, 1287.0), (4865.0, 1293.2), (4909.5, 1305.5), (4965.0, 1324.8)]
    for i in range(len(n_guard_pts) - 1):
        _white_arched_guardrail(root, fence_white, fence_base, *n_guard_pts[i], *n_guard_pts[i + 1], z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4711.0, 1297.0, 4694.4, 1411.8, z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4694.4, 1411.8, 4687.6, 1545.0, z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4698.2, 1297.0, 4682.2, 1411.2, z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4682.2, 1411.2, 4676.0, 1545.0, z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4520.0, 1285.0, 4672.0, 1285.2, z_base=0.02)

    # `四季星河南街` central white U-shaped guardrail (`X = 4712..4965`, break at `4816..4824.5`)
    _white_arched_guardrail(root, fence_white, fence_base, 4712.0, _north_st_center_y(4712.0), 4816.0, _north_st_center_y(4816.0), z_base=0.02)
    _white_arched_guardrail(root, fence_white, fence_base, 4824.5, _north_st_center_y(4824.5), 4966.0, _north_st_center_y(4966.0), z_base=0.02)
    _paint_strip(root, 4708.0, _north_st_center_y(4708.0) - 0.25, 4966.0, _north_st_center_y(4966.0) - 0.25, 0.14, z_mk, amber_line)

    # `BD_009 C10-DB-F/R` `四季星河西路` west motor-bike white guardrail with clean break (`Y = 1440.2..1453.8`) at garage throat!
    _white_arched_guardrail(
        root, fence_white, fence_base,
        _east_st_center_x(1346.0) - 5.20, 1346.0,
        _east_st_center_x(1440.2) - 5.20, 1440.2, z_base=0.02,
    )
    _white_arched_guardrail(
        root, fence_white, fence_base,
        _east_st_center_x(1453.8) - 5.20, 1453.8,
        _east_st_center_x(1548.0) - 5.20, 1548.0, z_base=0.02,
    )
    for y_end in (1440.2, 1453.8):
        xe = _east_st_center_x(y_end) - 5.20
        root.cylinder((xe, y_end, 0.02), (xe, y_end, 0.96), 0.075, warn_yellow, segments=8)
        root.cylinder((xe, y_end, 0.42), (xe, y_end, 0.56), 0.079, warn_black, segments=8)

    # 7. North & East Street Wayfinding Totems (`导视碑`), Blue `P` Signs & Curved-Arm Streetlamps (`C10-HC`, `C10-XM`, `C10-DB`)
    root.cylinder((4712.8, 1549.4, _PLAZA_Z), (4712.8, 1549.4, _PLAZA_Z + 3.15), 0.048, lamp_silver, segments=8)
    root.mesh(
        [(4712.45, 1549.70, _PLAZA_Z + 3.08), (4713.15, 1549.10, _PLAZA_Z + 3.08), (4712.80, 1549.40, _PLAZA_Z + 2.48)],
        [(0, 1, 2)], sign_red,
    )
    root.mesh(
        [(4712.54, 1549.64, _PLAZA_Z + 3.01), (4713.06, 1549.16, _PLAZA_Z + 3.01), (4712.80, 1549.41, _PLAZA_Z + 2.60)],
        [(0, 1, 2)], sign_white,
    )
    root.box((4712.8, 1549.42, _PLAZA_Z + 2.15), (0.62, 0.08, 0.54), sign_blue, -0.65)
    root.box((4712.8, 1549.44, _PLAZA_Z + 2.24), (0.44, 0.10, 0.12), sign_white, -0.65)

    totem_sc = root.child((4715.8, 1547.8, _PLAZA_Z), -0.62)
    totem_sc.box((0.0, 0.0, 1.72), (0.86, 0.24, 3.44), totem_black)
    totem_sc.box((0.0, 0.13, 3.08), (0.26, 0.03, 0.26), totem_orange)
    totem_sc.box((0.0, 0.13, 2.28), (0.48, 0.03, 0.48), sign_white)
    totem_sc.box((0.0, 0.145, 2.28), (0.38, 0.03, 0.38), totem_black)
    totem_sc.text_3d("大悦城", (0.0, 0.14, 2.82), 0.15, sign_white, local_yaw=0.0, max_width=0.72, bold=True, depth=0.02)
    totem_sc.text_3d("P", (0.0, 0.16, 2.28), 0.26, sign_white, local_yaw=0.0, max_width=0.35, bold=True, depth=0.02)
    totem_sc.text_3d("停车场 卸货区", (0.0, 0.14, 1.65), 0.11, sign_white, local_yaw=0.0, max_width=0.74, bold=True, depth=0.02)

    # East Garage Entrance Blue `P` Sign & Dark-Grey Wayfinding Totem (`BD_009 C10-DB-F/R`, `(4966.2, 1439.8)` & `(4965.8, 1454.2)`)
    root.cylinder((4966.2, 1439.8, _PLAZA_Z), (4966.2, 1439.8, _PLAZA_Z + 2.95), 0.052, lamp_silver, segments=8)
    root.box((4966.2, 1439.8, _PLAZA_Z + 2.55), (0.10, 0.72, 0.86), sign_blue)
    root.text_3d("P", (4966.27, 1439.8, _PLAZA_Z + 2.60), 0.42, sign_white, local_yaw=0.5 * pi, max_width=0.50, bold=True, depth=0.02)
    db_totem = root.child((4965.6, 1454.4, _PLAZA_Z), -0.5 * pi)
    db_totem.box((0.0, 0.0, 1.68), (0.82, 0.24, 3.36), totem_black)
    db_totem.box((0.0, 0.13, 3.00), (0.24, 0.03, 0.24), totem_orange)
    db_totem.text_3d("大悦城", (0.0, 0.14, 2.72), 0.15, sign_white, local_yaw=0.0, max_width=0.68, bold=True, depth=0.02)
    db_totem.text_3d("P 地下车库", (0.0, 0.14, 2.12), 0.13, sign_white, local_yaw=0.0, max_width=0.70, bold=True, depth=0.02)

    # West Gate roadside blue bike-parking sign (`C10-XM-F`)
    root.cylinder((4705.2, 1403.5, _PLAZA_Z), (4705.2, 1403.5, _PLAZA_Z + 2.65), 0.048, lamp_silver, segments=8)
    root.box((4705.2, 1403.5, _PLAZA_Z + 2.35), (0.10, 0.58, 0.68), sign_blue)
    root.box((4705.13, 1403.5, _PLAZA_Z + 2.35), (0.02, 0.42, 0.18), sign_white)

    for nlx in (4709.8, 4742.0, 4775.0, 4808.0, 4844.2, 4877.0, 4910.0):
        nly = _north_st_center_y(nlx) - 8.15
        root.cylinder((nlx, nly, _PLAZA_Z), (nlx, nly, _PLAZA_Z + 8.8), 0.10, pole_grey, segments=8)
        root.beam((nlx, nly, _PLAZA_Z + 8.4), (nlx, nly + 2.1, _PLAZA_Z + 9.1), 0.055, 0.055, pole_grey)
        root.box((nlx, nly + 2.15, _PLAZA_Z + 9.06), (0.42, 0.22, 0.09), lamp_glow)

    # 8. Main Intersection Signals, Metro Line 6 Post & Dual-Arm Avenue Lamps
    def add_cantilever_signal(px: float, py: float, arm_dx: float, arm_dy: float) -> None:
        root.cylinder((px, py, 0.0), (px, py, 6.8), 0.14, pole_grey, segments=10)
        ex, ey = px + arm_dx, py + arm_dy
        root.beam((px, py, 6.35), (ex, ey, 6.35), 0.11, 0.11, pole_grey)
        for u in (0.42, 0.70, 0.94):
            hx, hy = px + arm_dx * u, py + arm_dy * u
            root.box((hx, hy, 6.15), (0.36, 0.36, 0.92), sig_black)
            root.box((hx, hy, 6.42), (0.40, 0.40, 0.20), sig_red)
            root.box((hx, hy, 5.88), (0.40, 0.40, 0.20), sig_green)

    add_cantilever_signal(4725.5, 1297.2, -9.5, 0.2)
    add_cantilever_signal(4673.2, 1294.2, 0.4, -9.2)
    add_cantilever_signal(4724.8, 1249.5, 0.2, 9.2)
    add_cantilever_signal(4914.5, 1311.5, -5.8, -1.8)
    add_cantilever_signal(4974.8, 1343.2, 6.4, 0.2)

    root.cylinder((4718.5, 1303.5, _PLAZA_Z), (4718.5, 1303.5, _PLAZA_Z + 3.4), 0.055, lamp_silver, segments=8)
    root.box((4718.5, 1303.5, _PLAZA_Z + 3.1), (0.95, 0.14, 0.52), sign_blue)
    root.box((4718.5, 1303.5, _PLAZA_Z + 3.1), (0.76, 0.16, 0.16), sign_white)

    root.cylinder((4852.0, 1263.4, 0.0), (4852.0, 1263.4, 6.9), 0.16, lamp_silver, segments=10)
    root.beam((4852.0, 1263.4, 6.5), (4851.2, 1272.2, 6.5), 0.12, 0.12, lamp_silver)
    root.box((4851.6, 1268.2, 6.5), (0.18, 4.6, 2.3), sign_blue)
    root.box((4851.6, 1268.2, 6.7), (0.20, 3.8, 0.30), sign_white)
    root.box((4851.6, 1268.2, 6.1), (0.20, 3.2, 0.24), sign_white)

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
    def mat(name: str, color: str, rough: float = 0.72, metal: float = 0.0, kind: str = "plain", emit: float = 0.0) -> int:
        return ir.mat(f"JP_B_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    terra_main = mat("JoyTerracottaMain", "#b96548", rough=0.66)
    terra_warm = mat("JoyTerracottaWarm", "#c87455", rough=0.64)
    terra_dark = mat("JoyTerracottaShadow", "#8f4a35", rough=0.70)
    end_tower_stone = mat("JoyEndTowerBeige", "#d8d3c8", rough=0.68)
    west_pier_dark = mat("WestGateDarkGranite", "#2a2d33", rough=0.50, metal=0.12)
    crown_silver = mat("JoyCrownSilver", "#cfd5dc", rough=0.42, metal=0.32, kind="metal")
    louver_metal = mat("ArchitecturalLouverGrey", "#78808a", rough=0.44, metal=0.58, kind="metal")
    instyle_grey = mat("EastAnnexMetalGrey", "#595e66", rough=0.48, metal=0.42, kind="metal")
    crown_glass = mat("JoyCrownSkyGlass", "#7a9ab2", rough=0.20, metal=0.28, kind="facade_glass")
    clear_glass = mat("StorefrontClearGlass", "#34495a", rough=0.10, metal=0.12, kind="facade_glass")
    dark_glass = mat("RetailDarkGlass", "#253340", rough=0.16, metal=0.25, kind="facade_glass")
    atrium_glass = mat("AtriumBlueGreenGlass", "#4d717d", rough=0.14, metal=0.25, kind="facade_glass")

    # Multi-layer lit interior materials (`屏幕下玻璃与室内`, `西南门厅`, `青年路西门`, `东侧 INSTYLE 底商`)
    interior_floor = mat("InteriorStoneFloor", "#b9b0a0", rough=0.62)
    interior_wall = mat("InteriorTravertine", "#d9ccb4", rough=0.65, emit=0.16)
    interior_glow = mat("InteriorCeilingGlow", "#f4e6c8", rough=0.35, emit=0.58)
    interior_pink = mat("InteriorPinkDisplay", "#c45272", rough=0.45, emit=0.28)
    interior_gold = mat("InteriorWarmDisplay", "#e2ba7e", rough=0.45, emit=0.32)
    mullion_dark = mat("DarkMullion", "#2a2e34", rough=0.42, metal=0.58, kind="metal")
    mullion_silver = mat("SilverMullion", "#bcc3cb", rough=0.34, metal=0.68, kind="metal")

    led_white_frame = mat("SWLedWhiteFrame", "#edeae2", rough=0.44)
    led_sw_canvas = mat("SWLedBrightCanvas", "#d9cdb8", rough=0.38)
    led_black_panel = mat("SEBlackScreen", "#1a1d21", rough=0.30, metal=0.20)
    led_black_bevel = mat("SEBlackBevel", "#2d3137", rough=0.48, metal=0.25)
    cyan_banner = mat("CyanVerticalBanner", "#6eb2cc", rough=0.48, kind="paint")
    xm_royal_blue = mat("WestGateRoyalBluePoster", "#1e56a0", rough=0.44, kind="paint", emit=0.12)
    sign_pink_star = mat("JoyOrigamiStarPink", "#d94f7a", rough=0.38, kind="paint", emit=0.20)
    sign_orange = mat("JoyLogoOrange", "#dc6b2f", rough=0.42, kind="paint")
    sign_white = mat("JoyLogoWhite", "#f0eee9", rough=0.40, kind="paint", emit=0.22)
    roof_deck = mat("RoofConcrete", "#787a7e", rough=0.84)
    portal_shadow = mat("GaragePortalShadow", "#1c1f24", rough=0.88)

    monolith_black = mat("NorthMonolithBlack", "#22252a", rough=0.52, metal=0.15)
    pavilion_wood = mat("NorthPavilionDarkWood", "#3a322d", rough=0.72)
    facility_blue = mat("NorthFacilityBlue", "#1f6a9c", rough=0.52, metal=0.28, kind="paint")
    facility_trim = mat("NorthFacilityDarkBlue", "#16496e", rough=0.56, metal=0.32)
    elec_box_grey = mat("NorthElecCabinetGrey", "#7d8288", rough=0.60, metal=0.35, kind="metal")
    plinth_conc = mat("NorthConcretePlinth", "#93918a", rough=0.82)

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
    # 1. CHAOYANG JOY CITY (`朝阳大悦城`, 1–2F recessed West Gate + North open park setback)
    # =========================================================================
    joy_poly = sg.Polygon(JOY_MALL_PODIUM_RING)
    joy_upper_poly = sg.Polygon(JOY_MALL_UPPER_RING)
    joy_inner_core = joy_poly.buffer(-4.2, join_style=2)
    if isinstance(joy_inner_core, sg.Polygon) and not joy_inner_core.is_empty:
        _extrude_poly(root, list(joy_inner_core.exterior.coords)[:-1], _PLAZA_Z, 9.15, interior_wall, interior_floor)
    joy_glass_ring_poly = joy_poly.buffer(-1.15, join_style=2)
    _emit_shapely_prisms(root, joy_glass_ring_poly, 4.45, 4.75, interior_floor)
    _emit_shapely_prisms(root, joy_glass_ring_poly, 8.85, 9.18, interior_glow)
    _extrude_poly(root, list(joy_glass_ring_poly.exterior.coords)[:-1], _PLAZA_Z, 9.20, clear_glass, None)

    # Architectural horizontal louver bands (`百叶带`, `Z = 8.05..9.05 m` mechanical transom & `Z = 5.0..7.2 m` behind 2F glass)
    for seg_a, seg_b in (
        ((4763.84, 1386.18), (4811.58, 1339.46)),
        ((4811.58, 1339.46), (4855.12, 1324.66)),
        ((4874.99, 1334.67), (4896.43, 1336.01)),
        ((4896.43, 1336.01), (4905.21, 1346.53)),
        ((4905.37, 1370.75), (4905.10, 1384.92)),
    ):
        _louver_band_on_seg(root, *seg_a, *seg_b, 8.15, 9.05, 0.22, -0.85, louver_metal)
        _louver_band_on_seg(root, *seg_a, *seg_b, 6.10, 7.30, 0.30, -1.65, louver_metal)

    # Upper Terracotta Commercial Podium (`Z = 9.20..41.50 m`)
    for z0, z1, bmat in (
        (9.20, 16.50, terra_main),
        (16.50, 23.80, terra_warm),
        (23.80, 31.20, terra_main),
        (31.20, 41.50, terra_warm),
    ):
        _extrude_poly(root, JOY_MALL_UPPER_RING, z0, z1, bmat, roof_deck if z1 > 41.0 else None)

    joy_crown_1 = joy_upper_poly.buffer(-4.5, join_style=2)
    joy_crown_2 = joy_upper_poly.buffer(-12.0, join_style=2)
    if isinstance(joy_crown_1, sg.Polygon) and not joy_crown_1.is_empty:
        _extrude_poly(root, list(joy_crown_1.exterior.coords)[:-1], 41.50, 46.20, crown_silver, roof_deck)
        ring_c1 = list(joy_crown_1.exterior.coords)
        for i in range(len(ring_c1) - 1):
            _window_grid_on_seg(root, *ring_c1[i], *ring_c1[i + 1], 42.0, 45.8, 3.6, 4.2, 0.78, 0.68, 0.06, crown_glass)
            _louver_band_on_seg(root, *ring_c1[i], *ring_c1[i + 1], 42.2, 45.6, 0.35, 0.08, louver_metal)
    if isinstance(joy_crown_2, sg.Polygon) and not joy_crown_2.is_empty:
        _extrude_poly(root, list(joy_crown_2.exterior.coords)[:-1], 46.20, 50.40, crown_glass, roof_deck)

    # 1b. North Facade Curved Star-Logo Curtain Wall & Vertical Terracotta End-Pier (`BD_007 C10-HC-F/R`)
    root.box((4750.5, 1484.2, 22.8), (6.4, 5.2, 45.3), terra_dark)
    _window_grid_on_seg(root, 4753.7, 1486.9, 4747.3, 1486.9, 10.5, 43.0, 4.2, 2.0, 0.65, 0.75, 0.05, dark_glass)
    n_arc = [
        (4760.0, 1484.3), (4774.0, 1486.6), (4789.0, 1487.5), (4804.0, 1486.4), (4818.0, 1483.6),
        (4818.0, 1479.0), (4760.0, 1479.0),
    ]
    _extrude_poly(root, n_arc, 9.25, 41.8, atrium_glass, crown_silver)
    for k in range(4):
        p_a, p_b = n_arc[k], n_arc[k + 1]
        for hz in (15.5, 22.0, 28.5, 35.0):
            root.beam((p_a[0], p_a[1], hz), (p_b[0], p_b[1], hz), 0.22, 0.22, mullion_silver)
    root.box((4788.0, 1487.7, 36.8), (2.4, 0.5, 2.4), sign_orange)
    root.box((4793.2, 1487.4, 36.6), (5.2, 0.5, 1.7), sign_white)

    # 1c. North Open Green Park Landmarks (`BD_007 C10-HC-F/R`)
    mon_sc = root.child((4755.5, 1522.0, 0.22), 0.36)
    mon_sc.box((0.0, 0.0, 4.75), (7.6, 3.6, 9.5), monolith_black)
    mon_sc.text_3d("大悦城", (0.0, 1.84, 7.35), 1.05, sign_white, local_yaw=pi, max_width=6.2, bold=True, depth=0.08)
    mon_sc.text_3d("JOY CITY 朝阳", (0.0, 1.84, 5.95), 0.48, sign_white, local_yaw=pi, max_width=6.2, bold=True, depth=0.05)
    mon_sc.text_3d("大悦城", (-3.84, 0.0, 7.35), 0.72, sign_white, local_yaw=0.5 * pi, max_width=3.1, bold=True, depth=0.06)

    pav_cx, pav_cy, pav_r = 4741.0, 1524.5, 3.2
    pav_ring = [(pav_cx + pav_r * math.cos(i * pi / 4.0), pav_cy + pav_r * math.sin(i * pi / 4.0)) for i in range(8)]
    root.prism(pav_ring, 0.45, 0.75, plinth_conc)
    for px, py in pav_ring:
        root.cylinder((px * 0.88 + pav_cx * 0.12, py * 0.88 + pav_cy * 0.12, 0.75), (px * 0.88 + pav_cx * 0.12, py * 0.88 + pav_cy * 0.12, 3.55), 0.11, pavilion_wood, segments=8)
    apex = (pav_cx, pav_cy, 5.15)
    eave_pts = [(pav_cx + (pav_r + 0.65) * math.cos(i * pi / 4.0), pav_cy + (pav_r + 0.65) * math.sin(i * pi / 4.0), 3.55) for i in range(8)]
    for i in range(8):
        root.mesh([eave_pts[i], eave_pts[(i + 1) % 8], apex], [(0, 1, 2)], pavilion_wood)

    fac_sc = root.child((4840.5, 1536.2, 0.42), 0.04)
    fac_sc.box((0.0, 0.0, 0.25), (14.6, 4.4, 0.50), plinth_conc)
    fac_sc.box((0.0, 0.0, 2.15), (14.2, 4.0, 3.30), facility_blue)
    fac_sc.box((0.0, 0.0, 3.85), (14.4, 4.2, 0.14), facility_trim)
    for rx in range(-6, 7):
        fac_sc.box((float(rx) * 1.08, 2.03, 2.15), (0.10, 0.08, 3.20), facility_trim)
    fac_sc.box((-2.8, 2.04, 2.85), (5.2, 0.08, 0.92), dark_glass)
    fac_sc.box((4.2, 2.04, 2.85), (2.8, 0.08, 0.92), dark_glass)
    for ex_c, ey_c, ew, ed, eh in ((4836.8, 1542.6, 2.4, 1.7, 1.85), (4843.6, 1542.8, 2.1, 1.5, 1.65), (4850.5, 1543.0, 2.8, 1.8, 1.95)):
        root.box((ex_c, ey_c, 0.45), (ew + 0.6, ed + 0.6, 0.55), plinth_conc)
        root.box((ex_c, ey_c, 0.72 + 0.5 * eh), (ew, ed, eh), elec_box_grey)

    # 1d. SW `45°` Chamfered Main Entrance Portal, Deep Canopy & Under-Screen Lit Foyer
    sw_p0 = (4763.84, 1386.18)
    sw_p1 = (4811.58, 1339.46)
    sw_len = math.hypot(sw_p1[0] - sw_p0[0], sw_p1[1] - sw_p0[1])
    sw_ux, sw_uy = (sw_p1[0] - sw_p0[0]) / sw_len, (sw_p1[1] - sw_p0[1]) / sw_len
    sw_nx, sw_ny = sw_uy, -sw_ux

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

    for s_tw in (3.6, sw_len - 3.6):
        sw_box(s_tw, 0.9, 26.0, 7.6, 5.2, 51.7, end_tower_stone)
        tx0 = sw_p0[0] + sw_ux * (s_tw - 2.6) + sw_nx * 3.55
        ty0 = sw_p0[1] + sw_uy * (s_tw - 2.6) + sw_ny * 3.55
        tx1 = sw_p0[0] + sw_ux * (s_tw + 2.6) + sw_nx * 3.55
        ty1 = sw_p0[1] + sw_uy * (s_tw + 2.6) + sw_ny * 3.55
        _window_grid_on_seg(root, tx0, ty0, tx1, ty1, 4.0, 49.5, 4.2, 1.7, 0.65, 0.80, 0.02, dark_glass)
    for s_bn in (10.5, sw_len - 10.5):
        sw_box(s_bn, 0.65, 21.5, 5.2, 0.5, 23.5, cyan_banner)

    for s_jamb in (0.5 * sw_len - 13.8, 0.5 * sw_len + 13.8):
        sw_box(s_jamb, 1.15, 7.2, 1.8, 2.6, 14.1, crown_silver)
    sw_box(0.5 * sw_len, 1.15, 13.9, 29.4, 2.6, 1.1, crown_silver)
    sw_box(0.5 * sw_len, -4.2, 7.0, 26.0, 0.5, 13.6, interior_wall)
    sw_box(0.5 * sw_len, -2.0, 13.1, 25.6, 4.2, 0.35, interior_glow)
    sw_box(0.5 * sw_len, -2.2, 6.2, 25.6, 3.6, 0.35, interior_floor)
    for s_col in (-8.5, -2.8, 2.8, 8.5):
        sw_box(0.5 * sw_len + s_col, -1.8, 6.8, 0.75, 0.75, 13.2, interior_wall)
    for s_disp, d_mat in ((-6.0, interior_gold), (0.0, interior_pink), (6.0, interior_gold)):
        sw_box(0.5 * sw_len + s_disp, -3.6, 3.0, 4.2, 0.4, 4.6, d_mat)
    sw_box(0.5 * sw_len, 0.30, 6.95, 25.8, 0.16, 13.4, clear_glass)
    for k_m in range(9):
        sm = 0.5 * sw_len - 12.0 + k_m * 3.0
        sw_box(sm, 0.42, 6.95, 0.18, 0.32, 13.4, mullion_dark)
    sw_box(0.5 * sw_len, 0.44, 4.35, 25.8, 0.34, 0.28, mullion_dark)
    sw_box(0.5 * sw_len, 0.44, 9.45, 25.8, 0.34, 0.28, mullion_dark)
    for s_door in (-6.5, 0.0, 6.5):
        sw_box(0.5 * sw_len + s_door, 1.15, 1.95, 3.8, 1.5, 3.6, clear_glass)
        sw_box(0.5 * sw_len + s_door, 1.15, 3.80, 4.0, 1.7, 0.18, crown_silver)
    sw_box(0.5 * sw_len, 2.45, 5.95, 25.4, 4.2, 0.48, crown_silver)
    sw_box(0.5 * sw_len, 2.40, 5.68, 23.8, 3.6, 0.08, interior_glow)
    for s_rod in (-9.5, -3.2, 3.2, 9.5):
        p_hi = (
            sw_p0[0] + sw_ux * (0.5 * sw_len + s_rod) + sw_nx * 0.55,
            sw_p0[1] + sw_uy * (0.5 * sw_len + s_rod) + sw_ny * 0.55,
            9.20,
        )
        p_lo = (
            sw_p0[0] + sw_ux * (0.5 * sw_len + s_rod) + sw_nx * 4.10,
            sw_p0[1] + sw_uy * (0.5 * sw_len + s_rod) + sw_ny * 4.10,
            6.15,
        )
        root.beam(p_hi, p_lo, 0.07, 0.07, mullion_silver)
    sw_box(0.5 * sw_len - 3.6, 1.35, 7.75, 1.8, 0.35, 1.8, sign_orange)
    sw_box(0.5 * sw_len + 1.4, 1.35, 7.70, 7.6, 0.35, 1.4, sign_white)
    sw_box(0.5 * sw_len, 1.10, 25.7, 27.4, 1.5, 21.2, led_white_frame)
    sw_box(0.5 * sw_len, 1.90, 25.7, 23.6, 0.25, 17.6, led_sw_canvas)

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

    # =========================================================================
    # 1e. `BD_008 C10-XM-F/R` WEST GATE (`青年路西门`, `Audit_QN`, `Main`, `Offset`)
    # =========================================================================
    xm_p0 = (4747.73, 1431.72)
    xm_p1 = (4758.09, 1407.49)
    xm_len = math.hypot(xm_p1[0] - xm_p0[0], xm_p1[1] - xm_p0[1])  # 26.35 m
    xm_ux, xm_uy = (xm_p1[0] - xm_p0[0]) / xm_len, (xm_p1[1] - xm_p0[1]) / xm_len
    xm_nx, xm_ny = xm_uy, -xm_ux  # outward WSW normal (-0.919, -0.393) toward `青年路`!

    def xm_box(s_mid: float, n_off: float, z_mid: float, w_s: float, d_n: float, h_z: float, m: int) -> None:
        cx = xm_p0[0] + xm_ux * s_mid + xm_nx * n_off
        cy = xm_p0[1] + xm_uy * s_mid + xm_ny * n_off
        hw, hd = 0.5 * w_s, 0.5 * d_n
        pts = [
            (cx - xm_ux * hw - xm_nx * hd, cy - xm_uy * hw - xm_ny * hd),
            (cx + xm_ux * hw - xm_nx * hd, cy + xm_uy * hw - xm_ny * hd),
            (cx + xm_ux * hw + xm_nx * hd, cy + xm_uy * hw + xm_ny * hd),
            (cx - xm_ux * hw + xm_nx * hd, cy - xm_uy * hw + xm_ny * hd),
        ]
        _extrude_poly(root, pts, z_mid - 0.5 * h_z, z_mid + 0.5 * h_z, m, m)

    # - Ground-floor dark charcoal-stone structural end piers (`首层深色石材端柱`, `s = 6.2 m` & `s = 20.2 m`, `Z = 0.15..9.35 m`) + dark stone lintel
    for s_pier in (6.2, 20.2):
        xm_box(s_pier, 0.45, 4.75, 2.35, 2.45, 9.20, west_pier_dark)
    xm_box(13.2, 0.45, 8.65, 16.3, 2.35, 1.40, west_pier_dark)
    # - Deeply recessed (`3.0 m` inset, `n_off = -2.85 m`) double-bay glass wind vestibule (`内退双跨玻璃风斗门`) + lit interior foyer
    xm_box(13.2, -5.20, 4.55, 12.6, 0.45, 8.80, interior_wall)
    xm_box(13.2, -3.50, 7.65, 12.4, 3.60, 0.25, interior_glow)
    xm_box(13.2, -3.50, 4.35, 12.4, 3.20, 0.26, interior_floor)
    for s_vest in (10.1, 16.3):
        xm_box(s_vest, -2.15, 2.05, 4.8, 1.75, 3.80, clear_glass)
        xm_box(s_vest, -2.15, 3.98, 5.0, 1.90, 0.16, west_pier_dark)
        for ds_d in (-2.3, 0.0, 2.3):
            xm_box(s_vest + ds_d, -1.26, 2.05, 0.14, 0.20, 3.80, mullion_dark)
    # - Behind-glass 2F horizontal louver transom (`Z = 4.6..7.4 m`) above recessed West Gate vestibule
    xm_g0 = (xm_p0[0] + xm_ux * 7.4 - xm_nx * 2.4, xm_p0[1] + xm_uy * 7.4 - xm_ny * 2.4)
    xm_g1 = (xm_p0[0] + xm_ux * 19.0 - xm_nx * 2.4, xm_p0[1] + xm_uy * 19.0 - xm_ny * 2.4)
    _louver_band_on_seg(root, xm_g0[0], xm_g0[1], xm_g1[0], xm_g1[1], 4.85, 7.35, 0.28, 0.0, louver_metal)

    # - Cantilevered steel-and-glass flat entrance canopy with crisp outer corner (`悬挑钢玻平雨篷外角`, `4.4 m` overhang at `Z = 5.45..5.88 m`)!
    xm_box(13.2, 2.35, 5.66, 15.8, 4.45, 0.42, west_pier_dark)         # Crisp dark steel outer perimeter fascia frame (`雨篷外角`)
    xm_box(13.2, 2.30, 5.90, 15.0, 3.95, 0.08, crown_glass)            # Steel-framed glass canopy top deck
    xm_box(13.2, 2.25, 5.43, 14.4, 3.65, 0.07, interior_glow)          # Warm lit canopy soffit
    for s_tr in (7.8, 11.4, 15.0, 18.6):
        p_top = (xm_p0[0] + xm_ux * s_tr + xm_nx * 0.35, xm_p0[1] + xm_uy * s_tr + xm_ny * 0.35, 8.55)
        p_tip = (xm_p0[0] + xm_ux * s_tr + xm_nx * 4.35, xm_p0[1] + xm_uy * s_tr + xm_ny * 4.35, 5.86)
        root.beam(p_top, p_tip, 0.065, 0.065, mullion_silver)
    # - Pink Origami Star emblem + `大悦城 JOY CITY` 3D canopy header sign (`BD_008 C10-XM-F/R`)
    xm_yaw = math.atan2(xm_ny, xm_nx) + 0.5 * pi
    star_cx = xm_p0[0] + xm_ux * 9.8 + xm_nx * 4.62
    star_cy = xm_p0[1] + xm_uy * 9.8 + xm_ny * 4.62
    xm_box(9.8, 4.62, 6.72, 1.55, 0.22, 1.55, sign_pink_star)
    txt_cx = xm_p0[0] + xm_ux * 14.5 + xm_nx * 4.62
    txt_cy = xm_p0[1] + xm_uy * 14.5 + xm_ny * 4.62
    root.text_3d("大悦城 JOY CITY", (txt_cx, txt_cy, 6.52), 0.72, sign_white, local_yaw=xm_yaw, max_width=6.8, bold=True, depth=0.10)
    _ = (star_cx, star_cy)

    # - North of West Gate (`(4747.73, 1431.72) -> (4750.93, 1466.28)`): Dark-stone 1F plinth + 3 vertical backlit lightboxes (`C10-XM-F` left)
    n_xm_ring = [(4746.9, 1431.8), (4749.9, 1466.1), (4752.2, 1465.9), (4749.2, 1431.6)]
    _extrude_poly(root, n_xm_ring, _PLAZA_Z, 6.20, west_pier_dark, west_pier_dark)
    for k_lb in range(3):
        u_lb = 0.22 + k_lb * 0.26
        lx0 = 4746.85 + (4749.85 - 4746.85) * (u_lb - 0.08)
        ly0 = 1431.8 + (1466.1 - 1431.8) * (u_lb - 0.08)
        lx1 = 4746.85 + (4749.85 - 4746.85) * (u_lb + 0.08)
        ly1 = 1431.8 + (1466.1 - 1431.8) * (u_lb + 0.08)
        _quad_v(root, lx1, ly1, lx0, ly0, 1.15, 5.25, interior_glow if k_lb == 1 else cyan_banner)

    # - South of West Gate (`(4758.09, 1407.49) -> (4763.84, 1386.18)`): Giant vertical royal-blue billboard (`C10-XM-F/R` right) + horizontal-mullion glass
    _quad_v(root, 4757.85, 1406.8, 4760.85, 1395.8, 9.5, 29.2, xm_royal_blue)
    _louver_band_on_seg(root, 4758.0, 1407.2, 4763.7, 1386.4, 2.2, 8.8, 0.85, 0.12, mullion_silver)

    # Upper West projecting glass box (`Z = 17.5..43.8 m`)
    w_box_ring = [(4736.5, 1465.0), (4744.2, 1426.0), (4755.5, 1428.0), (4748.5, 1466.5)]
    _extrude_poly(root, w_box_ring, 17.5, 43.8, dark_glass, crown_silver)
    _quad_v(root, 4736.2, 1463.5, 4743.8, 1427.5, 18.5, 33.5, cyan_banner)

    # 1f. South Facade Glazed Atrium Shaft + Metro Line 6 Exit B
    atrium_ring = [(4855.5, 1323.8), (4874.2, 1326.3), (4873.5, 1333.5), (4854.8, 1331.5)]
    _extrude_poly(root, atrium_ring, _PLAZA_Z, 42.2, atrium_glass, crown_silver)
    for hz in range(5, 42, 5):
        root.beam((4855.4, 1323.7, float(hz)), (4874.2, 1326.2, float(hz)), 0.28, 0.28, mullion_silver)
        root.box((4864.5, 1329.2, float(hz) - 0.35), (16.5, 3.2, 0.30), interior_floor)
    metro_b = [(4818.0, 1306.5), (4831.5, 1306.8), (4831.5, 1313.2), (4818.0, 1312.9)]
    _extrude_poly(root, metro_b, _PLAZA_Z, 4.15, atrium_glass, crown_silver)
    root.box((4824.8, 1306.4, 3.75), (13.6, 0.30, 0.65), apt_bank_blue)

    # 1g. SE Projecting Black-Screen Volume + Under-Screen 1–2F Transparent Corner Storefront & Lit Interior (`Audit_DM`)
    se_glass_ring = [(4875.6, 1335.6), (4895.5, 1336.9), (4903.7, 1346.6), (4903.8, 1368.5), (4879.5, 1368.0)]
    _extrude_poly(root, se_glass_ring, _PLAZA_Z, 9.20, clear_glass, None)
    _quad_v(root, 4877.2, 1338.2, 4885.8, 1338.8, 0.30, 4.15, interior_pink)
    _quad_v(root, 4886.6, 1338.9, 4894.5, 1339.4, 0.30, 4.15, interior_gold)
    _quad_v(root, 4877.2, 1338.2, 4894.5, 1339.4, 4.85, 8.65, interior_wall)
    _quad_v(root, 4894.8, 1339.6, 4901.2, 1347.2, 0.30, 8.65, interior_gold)
    root.box((4886.2, 1337.2, 4.32), (17.5, 3.0, 0.26), interior_floor)
    root.box((4886.2, 1337.2, 8.92), (17.5, 3.0, 0.16), interior_glow)
    for icx, icy in ((4881.5, 1337.3), (4889.5, 1337.8), (4898.2, 1342.4)):
        root.box((icx, icy, 4.60), (0.62, 0.62, 8.8), interior_wall)
    root.box((4895.7, 1337.0, 4.68), (1.05, 1.05, 9.05), mullion_dark)
    root.box((4903.8, 1346.6, 4.68), (1.25, 1.25, 9.05), terra_dark)
    for k in range(8):
        u = k / 7.0
        mx = 4876.2 + (4895.4 - 4876.2) * u
        my = 1335.6 + (1336.9 - 1335.6) * u
        root.box((mx, my, 4.65), (0.16, 0.24, 8.95), mullion_dark)
    for k in range(4):
        u = (k + 1) / 4.0
        mx = 4895.6 + (4903.6 - 4895.6) * u
        my = 1337.0 + (1346.5 - 1337.0) * u
        root.box((mx, my, 4.65), (0.22, 0.22, 8.95), mullion_dark)
    root.beam((4875.8, 1335.5, 4.42), (4895.6, 1336.9, 4.42), 0.32, 0.68, mullion_dark)
    root.beam((4895.6, 1336.9, 4.42), (4903.8, 1346.6, 4.42), 0.32, 0.68, mullion_dark)

    p_a, p_b = (4875.4, 1334.7), (4896.2, 1336.0)
    se_L = math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1])
    ux, uy = (p_b[0] - p_a[0]) / se_L, (p_b[1] - p_a[1]) / se_L
    nx, ny = uy, -ux
    q0 = (p_a[0] + ux * 1.1 + nx * 0.90, p_a[1] + uy * 1.1 + ny * 0.90)
    q1 = (p_b[0] - ux * 1.1 + nx * 0.90, p_b[1] - uy * 1.1 + ny * 0.90)
    _extrude_poly(root, [p_a, p_b, (p_b[0] + nx * 0.95, p_b[1] + ny * 0.95), (p_a[0] + nx * 0.95, p_a[1] + ny * 0.95)], 29.4, 31.0, terra_warm, terra_warm)
    _extrude_poly(root, [p_a, p_b, (p_b[0] + nx * 0.95, p_b[1] + ny * 0.95), (p_a[0] + nx * 0.95, p_a[1] + ny * 0.95)], 15.1, 16.6, terra_warm, terra_warm)
    _quad_v(root, q0[0] - nx * 0.80, q0[1] - ny * 0.80, q1[0] - nx * 0.80, q1[1] - ny * 0.80, 16.6, 29.4, led_black_panel)
    _quad_v(root, q0[0], q0[1], q1[0], q1[1], 16.25, 16.6, led_black_bevel)
    _quad_v(root, q0[0], q0[1], q1[0], q1[1], 29.4, 29.75, led_black_bevel)
    root.box((4885.8, 1334.85, 12.8), (3.3, 0.55, 3.1), crown_silver)
    root.box((4883.6, 1334.95, 35.8), (2.5, 0.55, 2.7), sign_orange)
    root.box((4888.4, 1335.25, 35.6), (5.6, 0.55, 1.8), sign_white)

    # =========================================================================
    # 2. EAST-END 1–2F CURVED GLASS CONNECTOR (`Z = 0.15..7.85 m`) & SKY GAP
    # =========================================================================
    arc_pts = []
    for k in range(11):
        ang = -0.56 * pi + (k / 10.0) * (0.52 * pi)
        arc_pts.append((4910.4 + 7.4 * math.cos(ang), 1361.4 + 7.4 * math.sin(ang)))
    conn_poly = sg.LineString(arc_pts).buffer(3.0, cap_style=2, join_style=1)
    conn_inner = conn_poly.buffer(-1.2, join_style=1)
    if isinstance(conn_inner, sg.Polygon) and not conn_inner.is_empty:
        _extrude_poly(root, list(conn_inner.exterior.coords)[:-1], _PLAZA_Z, 7.05, interior_wall, interior_floor)
    _emit_shapely_prisms(root, conn_poly, 3.85, 4.10, interior_floor)
    _emit_shapely_prisms(root, conn_poly, 6.95, 7.15, interior_glow)
    _extrude_poly(root, list(conn_poly.exterior.coords)[:-1], _PLAZA_Z, 7.15, clear_glass, None)
    _extrude_poly(root, list(conn_poly.buffer(0.45).exterior.coords)[:-1], 7.15, 7.85, apt_podium_white, roof_deck)
    for ax, ay in arc_pts:
        root.cylinder((ax, ay - 2.95, _PLAZA_Z), (ax, ay - 2.95, 7.15), 0.11, mullion_silver, segments=8)

    # =========================================================================
    # 3. INDEPENDENT 28F `大悦公寓`, `BD_009 C10-DB` 2F `INSTYLE` RETAIL ANNEX & CURVED WHITE GARAGE PORTAL WALL-END
    # =========================================================================
    _extrude_poly(root, W674381005_RING, _PLAZA_Z, 8.60, clear_glass, None)
    apt_inner = sg.Polygon(W674381005_RING).buffer(-2.2, join_style=2)
    if isinstance(apt_inner, sg.Polygon) and not apt_inner.is_empty:
        _extrude_poly(root, list(apt_inner.exterior.coords)[:-1], _PLAZA_Z, 8.50, interior_wall, interior_floor)
    apt_fascia = sg.Polygon(W674381005_RING).buffer(0.28, join_style=2)
    _extrude_poly(root, list(apt_fascia.exterior.coords)[:-1], 4.10, 5.10, apt_podium_white, None)
    _extrude_poly(root, list(apt_fascia.exterior.coords)[:-1], 7.75, 8.65, apt_podium_white, roof_deck)
    _quad_v(root, 4923.6, 1354.62, 4943.2, 1354.60, 4.25, 4.95, apt_bank_blue)
    _quad_v(root, 4914.62, 1389.0, 4914.62, 1364.2, 4.25, 4.95, apt_bank_blue)

    # `BD_009 C10-DB-F/R` Projecting 2F Grey-Metal & Glass Retail Annex (`INSTYLE` 二层灰金属玻璃底商, `BJ12_C10_01` left-center!)
    east_annex_ring = [(4943.45, 1358.5), (4956.0, 1358.5), (4955.8, 1418.2), (4943.45, 1418.2)]
    _extrude_poly(root, [(4944.0, 1360.2), (4953.4, 1360.2), (4953.2, 1416.5), (4944.0, 1416.5)], _PLAZA_Z, 8.55, interior_wall, interior_floor)
    root.box((4951.2, 1388.4, 4.35), (8.8, 56.5, 0.28), interior_floor)
    root.box((4951.2, 1388.4, 8.38), (8.8, 56.5, 0.16), interior_glow)
    for k_d in range(5):
        dy_disp = 1365.5 + k_d * 11.2
        _quad_v(root, 4953.6, dy_disp - 3.6, 4953.6, dy_disp + 3.6, 0.35, 3.95, interior_gold if k_d % 2 == 0 else interior_pink)
    _extrude_poly(root, east_annex_ring, _PLAZA_Z, 8.85, clear_glass, roof_deck)
    # Grey-metal spandrels, vertical piers, mechanical louver band & `INSTYLE` 3D sign (`BD_009 C10-DB-F/R`)
    _extrude_poly(root, [(4943.45, 1358.3), (4956.25, 1358.3), (4956.05, 1418.4), (4943.45, 1418.4)], 4.05, 4.95, instyle_grey, None)
    _extrude_poly(root, [(4943.45, 1358.3), (4956.25, 1358.3), (4956.05, 1418.4), (4943.45, 1418.4)], 7.95, 8.95, instyle_grey, roof_deck)
    _louver_band_on_seg(root, 4956.1, 1359.0, 4955.9, 1417.8, 8.05, 8.80, 0.20, 0.08, louver_metal)
    _louver_band_on_seg(root, 4955.6, 1359.5, 4955.4, 1417.5, 5.50, 7.60, 0.32, -0.45, louver_metal)
    for k_p in range(8):
        py_p = 1358.6 + k_p * 8.5
        root.box((4956.05, py_p, 4.55), (0.55, 0.65, 8.80), instyle_grey)
    root.text_3d("INSTYLE", (4956.34, 1396.0, 4.32), 0.56, sign_white, local_yaw=0.5 * pi, max_width=6.4, bold=True, depth=0.06)
    root.text_3d("JOY LIFE", (4956.34, 1372.5, 4.32), 0.50, sign_white, local_yaw=0.5 * pi, max_width=5.8, bold=True, depth=0.06)

    # `BD_009 C10-DB-F/R` Curved-Top White Colonnade Underground Garage Ramp Portal Wall-End (`白色弧顶门廊墙端`, `X in [4938.0, 4954.2], Y in [1441.8, 1452.2]`)
    # Strictly external visible portal hood & wall-end only — does NOT fabricate unseen underground ramp tunnels!
    for side_y in (1442.1, 1451.9):
        for seg_i in range(6):
            x_a = 4938.0 + seg_i * 2.7
            x_b = x_a + 2.7
            # Arched/curved white top profile stepping smoothly from `Z = 3.95 m` (inner) down to `Z = 2.15 m` (outer curb wall-end)
            h_mid = 3.95 - 1.55 * ((seg_i + 0.5) / 6.0) ** 1.35
            root.box((0.5 * (x_a + x_b), side_y, _PLAZA_Z + 0.5 * h_mid), (2.78, 0.52, h_mid), apt_podium_white)
            root.cylinder((x_b, side_y, _PLAZA_Z), (x_b, side_y, _PLAZA_Z + h_mid + 0.15), 0.24, apt_podium_white, segments=10)
    # Curved white portal header arch & translucent rain hood across the visible entrance mouth (`X in [4938.0, 4948.8]`)
    root.box((4943.4, 1447.0, 3.95), (10.8, 10.4, 0.42), apt_podium_white)
    root.box((4943.6, 1447.0, 4.20), (10.2, 9.6, 0.10), crown_glass)
    root.box((4948.85, 1447.0, 3.95), (0.35, 10.4, 0.58), apt_bank_blue)
    root.text_3d("P 地下停车场入口", (4949.08, 1447.0, 3.82), 0.42, sign_white, local_yaw=0.5 * pi, max_width=7.5, bold=True, depth=0.04)
    # Recessed dark shadow baffle `4.8 m` inside the portal mouth (`X = 4939.2`) so the throat reads cleanly without fake tunnels
    _quad_v(root, 4939.4, 1451.6, 4939.4, 1442.4, _PLAZA_Z, 3.85, portal_shadow)

    # Upper 28F `大悦公寓` South Tower (`Z = 8.65..103.55 m`)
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

    # `大悦公寓北楼` (`JOY_APT_NORTH_RING`, `Z = 0.15..83.8 m`)
    _extrude_poly(root, JOY_APT_NORTH_RING, _PLAZA_Z, 81.2, apt_brick, roof_deck)
    _extrude_poly(root, [(4838.0, 1464.0), (4874.0, 1463.5), (4874.5, 1500.5), (4838.2, 1501.0)], 81.2, 83.8, apt_podium_white, roof_deck)
    n_apt_closed = JOY_APT_NORTH_RING + [JOY_APT_NORTH_RING[0]]
    for i in range(len(JOY_APT_NORTH_RING)):
        _window_grid_on_seg(
            root, *n_apt_closed[i], *n_apt_closed[i + 1],
            z_bot=6.5, z_top=80.2, floor_h=3.25, bay_w=3.5,
            win_w_ratio=0.66, win_h_ratio=0.68, offset_out=0.07,
            glass_mat=dark_glass, sill_mat=apt_brick_lt,
        )
    _quad_v(root, 4842.0, 1503.10, 4836.12, 1503.12, 6.5, 80.2, atrium_glass)
    _quad_v(root, 4836.10, 1503.10, 4836.05, 1497.0, 6.5, 80.2, atrium_glass)

    _extrude_poly(root, W1203382477_RING, _PLAZA_Z, 6.20, terra_warm, roof_deck)

    # =========================================================================
    # 4. SURROUNDING QUADRANT CONTROL & INFERRED STREET-WALL BUILDINGS (inside `[4, 1]`)
    # =========================================================================
    nw_podium = [(4608.0, 1296.5), (4661.0, 1296.5), (4661.0, 1344.0), (4608.0, 1344.0)]
    nw_tower = [(4616.0, 1300.0), (4657.0, 1300.0), (4657.0, 1339.0), (4616.0, 1339.0)]
    _extrude_poly(root, nw_podium, 0.13, 10.2, nw_stone_dk, roof_deck)
    _extrude_poly(root, nw_tower, 10.2, 68.5, nw_stone, roof_deck)
    for i in range(4):
        p0, p1 = nw_tower[i], nw_tower[(i + 1) % 4]
        _window_grid_on_seg(root, p0[0], p0[1], p1[0], p1[1], 11.2, 66.8, 3.6, 4.2, 0.58, 0.64, 0.07, dark_glass, nw_stone_dk)
    for bx0, by0, bx1, by1, bh in (
        (4605.0, 1368.0, 4648.0, 1412.0, 62.0),
        (4602.0, 1435.0, 4645.0, 1488.0, 65.0),
        (4698.0, 1576.0, 4768.0, 1608.0, 56.0),
    ):
        ring = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]
        _extrude_poly(root, ring, 0.13, bh, qnh_tower, roof_deck)
        for i in range(4):
            _window_grid_on_seg(root, *ring[i], *ring[(i + 1) % 4], 4.0, bh - 1.5, 3.2, 3.8, 0.58, 0.62, 0.06, dark_glass)

    se_shop = [(4736.0, 1236.0), (4832.0, 1236.5), (4832.0, 1248.2), (4736.0, 1247.8)]
    _extrude_poly(root, se_shop, 0.13, 8.4, se_retail_dk, roof_deck)
    _window_grid_on_seg(root, 4832.0, 1248.2, 4736.0, 1247.8, 0.4, 7.8, 3.8, 4.6, 0.78, 0.76, 0.06, interior_gold)
    for tx0, ty0, tx1, ty1, th in (
        (4742.0, 1182.0, 4784.0, 1214.0, 74.0),
        (4798.0, 1176.0, 4842.0, 1208.0, 78.0),
        (4748.0, 1126.0, 4796.0, 1156.0, 72.0),
    ):
        ring = [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)]
        _extrude_poly(root, ring, 0.13, th, qnh_tower, roof_deck)
        for i in range(4):
            _window_grid_on_seg(root, *ring[i], *ring[(i + 1) % 4], 4.0, th - 1.5, 3.1, 3.8, 0.60, 0.62, 0.06, dark_glass)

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

    for sx0, sy0, sx1, sy1 in ((4858.0, 1222.0, 4908.0, 1238.0), (4916.0, 1236.0, 4964.0, 1254.0)):
        ring = [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)]
        _extrude_poly(root, ring, 0.13, 19.8, slab_red, roof_deck)
        for k in range(3):
            bx = sx0 + (k + 0.5) * (sx1 - sx0) / 3.0
            root.box((bx, 0.5 * (sy0 + sy1), 10.1), (4.2, (sy1 - sy0) + 0.3, 19.6), slab_white)
        for i in range(4):
            _window_grid_on_seg(root, *ring[i], *ring[(i + 1) % 4], 1.5, 18.8, 3.0, 3.4, 0.56, 0.60, 0.06, dark_glass)

    w1243 = [
        (4654.81, 1099.51), (4655.04, 1063.43), (4697.41, 1056.12), (4699.02, 1062.28),
        (4686.42, 1159.36), (4655.04, 1155.47), (4654.81, 1119.39), (4669.24, 1117.10), (4671.31, 1102.26),
    ]
    w1344 = [(4537.29, 1135.31), (4544.50, 1119.04), (4627.34, 1139.31), (4625.52, 1150.08)]
    _extrude_poly(root, w1243, 0.13, 66.0, qnh_tower, roof_deck)
    _extrude_poly(root, w1344, 0.13, 62.0, qnh_tower, roof_deck)


def build_greenery(ir, root) -> None:
    bark = ir.mat("JP_G_Bark", "#5e5347", rough=0.88)
    lime = ir.mat("JP_G_TrunkLime", "#dbd7ce", rough=0.84)
    twig = ir.mat("JP_G_Twig", "#6e6153", rough=0.86)
    planter_stone = ir.mat("JP_G_PlanterStone", "#9a958c", rough=0.76)
    pine_mats = (
        ir.mat("JP_G_Pine0", "#223826", kind="leaf", rough=0.82),
        ir.mat("JP_G_Pine1", "#2f4733", kind="leaf", rough=0.79),
        ir.mat("JP_G_Pine2", "#3b563f", kind="leaf", rough=0.76),
    )
    hedge_dk = (
        ir.mat("JP_G_Hedge0", "#263922", kind="leaf", rough=0.85),
        ir.mat("JP_G_Hedge1", "#354a2e", kind="leaf", rough=0.82),
        ir.mat("JP_G_Hedge2", "#455b3b", kind="leaf", rough=0.80),
    )
    hedge_winter = (
        ir.mat("JP_G_WinterHedge0", "#5b4d3b", kind="leaf", rough=0.88),
        ir.mat("JP_G_WinterHedge1", "#6e5d47", kind="leaf", rough=0.86),
        ir.mat("JP_G_WinterHedge2", "#7c6a52", kind="leaf", rough=0.84),
    )

    # 1. North Street (`四季星河南街`) Square-Pit Plane Trees & Open Park Woodland (`C10-HC-F/R`)
    for idx, tx in enumerate(range(4708, 4932, 11)):
        pit_y = _north_st_center_y(float(tx)) - 8.53
        near_hc = (4706 <= tx <= 4765) or (4818 <= tx <= 4885)
        winter_street_tree(
            root.child((float(tx), pit_y, _PLAZA_Z + 0.06)),
            Random(91500 + idx),
            bark,
            twig,
            scale=1.02 if near_hc else 0.92,
            fine_branches=near_hc,
            trunk_sides=11 if near_hc else 9,
            lime=lime,
        )

    root.box((4758.0, 1543.4, 0.72), (102.0, 2.2, 0.92), hedge_dk[0])
    hedge_fringe(root.child((4708.0, 1543.4, 0.25), 0.0), Random(91560), twig, hedge_dk, 100.0, 2.2, 0.92)
    root.box((4884.0, 1545.2, 0.68), (82.0, 1.8, 0.84), hedge_dk[1])

    park_trees = [
        (4718.0, 1532.0, True), (4728.0, 1518.0, False), (4734.0, 1536.0, False),
        (4748.0, 1534.0, True), (4766.0, 1532.0, True), (4778.0, 1516.0, False),
        (4792.0, 1528.0, True), (4804.0, 1512.0, False), (4828.0, 1534.0, True),
        (4856.0, 1532.0, False), (4872.0, 1528.0, True), (4894.0, 1534.0, False),
    ]
    for idx, (ptx, pty, is_evergreen) in enumerate(park_trees):
        if is_evergreen:
            evergreen_cypress(root.child((ptx, pty, 0.58)), Random(91600 + idx), bark, pine_mats, height=6.8 + (idx % 3) * 0.7, radius=1.65)
        else:
            winter_street_tree(root.child((ptx, pty, 0.58)), Random(91650 + idx), bark, twig, scale=0.98, fine_branches=True, trunk_sides=10)

    # 2. `BD_009 C10-DB-F/R` East Buffer Green Slope Hedges (`缓坡绿篱`) & `四季星河西路` Curbside Street Trees (`BJ12_C10_01`)
    root.box((4963.6, 1430.0, 0.88), (2.4, 18.2, 0.82), hedge_dk[0])
    hedge_fringe(root.child((4963.6, 1421.0, 0.45), 0.5 * pi), Random(91710), twig, hedge_dk, 18.0, 2.2, 0.82)
    root.box((4951.5, 1422.5, 1.05), (14.5, 2.4, 0.86), hedge_dk[1])
    for idx, (etx, ety, is_ev) in enumerate(((4948.5, 1431.5, True), (4957.0, 1428.0, False), (4953.0, 1436.2, True))):
        if is_ev:
            evergreen_cypress(root.child((etx, ety, 0.72)), Random(91730 + idx), bark, pine_mats, height=6.4, radius=1.55)
        else:
            winter_street_tree(root.child((etx, ety, 0.72)), Random(91740 + idx), bark, twig, scale=0.94, fine_branches=True, trunk_sides=10, lime=lime)
    for idx, ey_t in enumerate((1354.0, 1370.0, 1386.0, 1402.0, 1416.0, 1462.0, 1482.0, 1504.0, 1526.0)):
        ex_t = _east_st_center_x(ey_t) - 9.35
        winter_street_tree(
            root.child((ex_t, ey_t, _PLAZA_Z)),
            Random(91760 + idx),
            bark,
            twig,
            scale=0.95,
            fine_branches=(ey_t <= 1470.0),
            trunk_sides=10,
            lime=lime,
        )

    # 3. Winter hedge divider west of `青年路` (`C10-DY-F` foreground)
    root.box((4596.0, 1257.6, 0.42), (124.0, 0.95, 0.72), hedge_winter[1])
    hedge_fringe(root.child((4534.0, 1257.6, 0.08), 0.0), Random(91042), twig, hedge_winter, 124.0, 0.95, 0.74)

    # 4. Circular granite planter beds & winter ornamental trees on Joy City's West & South plazas
    for idx, (px, py) in enumerate(((4722.0, 1368.0), (4719.0, 1392.0), (4716.0, 1422.0), (4713.0, 1452.0))):
        root.cylinder((px, py, _PLAZA_Z), (px, py, _PLAZA_Z + 0.48), 2.4, planter_stone, segments=14)
        root.cylinder((px, py, _PLAZA_Z + 0.48), (px, py, _PLAZA_Z + 0.54), 2.0, hedge_dk[1], segments=14)
        winter_street_tree(root.child((px, py, _PLAZA_Z + 0.50)), Random(91100 + idx), bark, twig, scale=0.90, fine_branches=True, trunk_sides=10)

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

    for idx, (cx, cy) in enumerate(((4661.5, 1302.0), (4664.2, 1306.5), (4659.0, 1308.0))):
        evergreen_cypress(root.child((cx, cy, 0.13)), Random(91400 + idx), bark, pine_mats, height=6.6, radius=1.55)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="JP_T_")
    quilt_m = ir.mat("JP_T_WindQuilt", "#5b4852", rough=0.78)

    # 1. Cars & Transit Bus across `朝阳北路`, `青年路`, `四季星河南街`, and `四季星河西路`
    #    - Fixed `vehicle [4946.0, 1318.2]: JP_R_GuardrailWhite` -> `(4955.0, 1315.0, 0.0, pi + 0.336)` (`> 5.8 m` clear of guardrails)
    #    - Moved `(4938.0, 1311.5)` west of `BJ12_C10_01 [4934.0, 1309.0]` to `(4888.0, 1293.8)` so camera sightline is 100% open
    #    - Added 2 lane-centered vehicles on `四季星河西路` (`16 -> 18` total vehicles, `0` deletions)
    cars_spec = [
        (4691.0, 1266.2, 0.0, 0.06, "pearl", False, False),
        (4706.5, 1265.2, 0.0, 0.02, "silver_warm", False, False),
        (4698.0, 1278.8, 0.0, pi, "charcoal_car", True, False),
        (4888.0, 1293.8, 0.0, pi + 0.28, "pearl", True, False),
        (4926.0, 1307.2, 0.0, pi + 0.336, "charcoal_car", False, False),
        (4955.0, 1315.0, 0.0, pi + 0.336, "slate", False, False),
        (4842.0, 1267.5, 0.0, 0.14, "pearl", False, False),
        (4876.0, 1274.8, 0.0, 0.24, "sun", False, True),
        (4676.8, 1388.0, 0.0, -0.45 * pi, "pearl", True, False),
        (4686.8, 1368.0, 0.0, 0.54 * pi, "silver_warm", False, False),
        (4673.2, 1452.0, 0.0, -0.48 * pi, "charcoal_car", False, False),
        (4628.0, 1264.6, 0.0, 0.0, "charcoal_car", False, False),
        (4636.0, 1278.5, 0.0, pi, "bone", False, False),
        (4762.0, 1561.6, 0.0, pi + 0.01, "pearl", False, False),
        (4898.0, 1557.2, 0.0, 0.04, "silver_warm", False, False),
        # `四季星河西路` (`BD_009 C10-DB-F/R`) lane-centered vehicles (`> 3.6 m` clear of west white guardrail & east curb)
        (4982.4, 1396.0, 0.0, -0.512 * pi, "bone", False, False),
        (4986.8, 1428.0, 0.0, 0.488 * pi, "charcoal_car", True, False),
    ]
    for cx, cy, cz, yaw, col, is_tall, is_taxi in cars_spec:
        if is_taxi:
            car(root.child((cx, cy, cz), yaw), m, m[col], tall=is_tall, taxi_gold=m["blue"])
        else:
            car(root.child((cx, cy, cz), yaw), m, m[col], tall=is_tall)

    bus(root.child((4914.0, 1302.5, 0.0), pi + 0.336), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)

    # 2. North Street (`四季星河南街`) Non-Motorized White-Bay Parked Bicycles & E-Scooters (`C10-HC-F/R`)
    north_bike_cols = ("blue", "sun", "pearl", "charcoal_car")
    for idx_pit, tx in enumerate(range(4708, 4896, 11)):
        if 4813 <= tx <= 4824:
            continue
        slots = (2.3, 4.0, 5.7, 7.5) if tx <= 4735 else ((3.2, 6.8) if idx_pit % 2 == 0 else (4.8,))
        for j, dx_s in enumerate(slots):
            bx = float(tx) + dx_s
            by = _north_st_center_y(bx) - 8.45
            is_ebike = (j + idx_pit) % 2 == 1
            c_sc = root.child((bx, by, _PLAZA_Z), 0.46 * pi + ((j % 3) - 1) * 0.14)
            cycle(c_sc, m, m[north_bike_cols[(idx_pit + j) % 4]], electric=is_ebike, rider=None)
            if is_ebike and tx <= 4730 and j == 3:
                c_sc.box((0.22, 0.0, 0.64), (0.38, 0.48, 0.48), quilt_m)

    # 3. `BD_008 C10-XM-F/R` West Gate Bicycle Strip (`青年路西门自行车带`) + East Sidewalk Bikes (`C10-DB-F`)
    for k_wb in range(14):
        by_w = 1396.0 + k_wb * 3.3
        bx_w = 4707.2 - (by_w - 1396.0) * 0.066
        cycle(root.child((bx_w, by_w, _PLAZA_Z), 0.04 * pi + ((k_wb % 3) - 1) * 0.12), m, m[north_bike_cols[k_wb % 4]], electric=(k_wb % 2 == 1), rider=None)
    for k_eb in range(5):
        ey_c = 1378.0 + k_eb * 4.2
        ex_c = _east_st_center_x(ey_c) - 10.6
        cycle(root.child((ex_c, ey_c, _PLAZA_Z), -0.05 * pi), m, m["sun" if k_eb % 2 == 0 else "blue"], electric=(k_eb % 2 == 0), rider=None)

    # 4. South & West Frontage Cycles & Plaza Pedestrians
    for k in range(10):
        bx = 4872.0 + k * 2.8
        by = 1311.5 + k * 0.92
        cycle(root.child((bx, by, _PLAZA_Z), 0.45 * pi), m, m["sun" if k % 2 == 0 else "blue"], electric=(k % 3 != 0), rider=None)
    for k in range(6):
        cycle(root.child((4664.0 + k * 1.9, 1291.8, _PLAZA_Z), -0.4 * pi), m, m["blue" if k % 2 == 0 else "pearl"], electric=True, rider=None)
    cycle(root.child((4697.8, 1412.0, 0.0), -0.46 * pi), m, m["blue"], electric=True, rider=m["denim"], summer=False)
    cycle(root.child((4684.6, 1396.0, 0.0), -0.45 * pi), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((4936.0, 1298.5, 0.0), pi + 0.30), m, m["blue"], electric=False, rider=m["denim"], summer=False)
    cycle(root.child((4979.2, 1384.0, 0.0), -0.51 * pi), m, m["sun"], electric=True, rider=m["clay"], summer=False)

    ped_pts = [
        (4736.0, 1316.0), (4748.0, 1326.0), (4768.0, 1348.0), (4782.0, 1338.0),
        (4726.0, 1375.0), (4744.5, 1414.0), (4747.0, 1421.5), (4884.0, 1326.0),
        (4908.0, 1336.0), (4961.5, 1376.0), (4960.5, 1406.0), (4734.0, 1548.2), (4828.0, 1549.5),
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
    """80 m preview-only neighbor context (`X in [5000.05, 5076]` east across `四季星河西路` — `世丰国际大厦` & street-wall)."""
    ctx_asphalt = ir.mat("JP_C_Asphalt", "#4d5057", rough=0.84, kind="asphalt")
    ctx_apron = ir.mat("JP_C_Apron", "#89857d", rough=0.82)
    ctx_office = ir.mat("JP_C_ShifengOffice", "#b8bdc4", rough=0.58)
    ctx_podium = ir.mat("JP_C_ShifengPodium", "#626770", rough=0.55)
    ctx_glass = ir.mat("JP_C_OfficeGlass", "#3f5566", rough=0.26, metal=0.35, kind="glass")
    ctx_glow = ir.mat("JP_C_ShopGlow", "#d8c49e", rough=0.45, emit=0.24)
    ctx_res = ir.mat("JP_C_EastRes", "#c5baa9", rough=0.74)
    ctx_roof = ir.mat("JP_C_Roof", "#76787c", rough=0.85)

    ctx_clip = sg.box(5000.05, 1160.0, 5076.0, 1590.0)
    e_road = _lane_poly([(5000.05, 1323.8), (5038.0, 1335.0), (5075.0, 1344.5)], 36.0).intersection(ctx_clip)
    e_branch = _lane_poly([(5002.0, 1160.0), (5000.6, 1316.0)], 10.0).intersection(ctx_clip)
    e_north_st = _lane_poly([(5000.05, 1565.0), (5075.0, 1568.5)], 14.0).intersection(ctx_clip)
    e_union = so.unary_union([e_road, e_branch, e_north_st])
    e_apron = ctx_clip.difference(e_union.buffer(0.05))
    _emit_shapely_prisms(root, e_union, -0.04, 0.0, ctx_asphalt)
    _emit_shapely_prisms(root, e_apron, 0.0, 0.13, ctx_apron)

    shifeng_podium = [(5009.0, 1353.0), (5066.0, 1360.0), (5063.0, 1456.0), (5006.0, 1449.0)]
    _extrude_poly(root, shifeng_podium, 0.13, 8.8, ctx_podium, ctx_roof)
    _window_grid_on_seg(root, 5006.0, 1449.0, 5009.0, 1353.0, 0.5, 8.0, 3.8, 4.8, 0.78, 0.75, 0.06, ctx_glow)
    shifeng = [(5014.0, 1356.0), (5064.0, 1362.0), (5062.0, 1402.0), (5012.0, 1396.0)]
    _extrude_poly(root, shifeng, 8.8, 58.0, ctx_office, ctx_roof)
    for i in range(4):
        _window_grid_on_seg(root, *shifeng[i], *shifeng[(i + 1) % 4], 10.0, 56.0, 3.8, 4.4, 0.72, 0.70, 0.06, ctx_glass)

    east_north_res = [(5008.0, 1470.0), (5062.0, 1474.0), (5060.0, 1546.0), (5006.0, 1542.0)]
    _extrude_poly(root, east_north_res, 0.13, 52.0, ctx_res, ctx_roof)
    for i in range(4):
        _window_grid_on_seg(root, *east_north_res[i], *east_north_res[(i + 1) % 4], 4.0, 50.0, 3.2, 4.0, 0.60, 0.64, 0.06, ctx_glass)

    se_ctx = [(5016.0, 1258.0), (5068.0, 1266.0), (5065.0, 1296.0), (5013.0, 1288.0)]
    _extrude_poly(root, se_ctx, 0.13, 44.0, ctx_res, ctx_roof)
    for i in range(4):
        _window_grid_on_seg(root, *se_ctx[i], *se_ctx[(i + 1) % 4], 4.0, 42.0, 3.2, 4.0, 0.60, 0.64, 0.06, ctx_glass)
