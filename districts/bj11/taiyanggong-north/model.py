"""BJ11 C15 `taiyanggong-north` new cell `[-2, 7]` (`[-2000, 7000, -1000, 8000]`, World ENU metres).

Connects C09's 4 carriageways at `Y = 7000.0` (`tyg-ne -1111.269/35.89/11.04`, `tyg-sw -1124.427/215.80/10.36`,
`tyg-e-aux -1099.259/35.46/7.2`, `tyg-w-aux -1136.382/215.55/6.4`) into the divided signalized `太阳宫北街`
intersection (`(-1079.72, 7043.59)`, `(-1087.07, 7051.79)`, `(-1072.84, 7037.10)`, `(-1092.68, 7061.15)`),
preserving physical main-aux separation islands on both SW and NE approaches (`不以整块平面吞掉分隔`) and continuous
central main asphalt (`原两幅主道共用沥青面，按方向核通行，不人为切断`), then extends northeast along OSM `w1131694654`,
`w1131694647`, `w1131694651`, `w1131694650` past `(-1016.10, 7132.73)` to the `X = -1000.0` east cell boundary.

Cross-checked against `BD_007 C09-BY-F` & `C09-BY-R` (`2019-02`) and `outputs/beijing_city/source.sqlite`.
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

_CORE_CLIP = sg.box(-1999.5, 7000.0, -1000.05, 7999.5)
_WALK_Z = 0.14


def _seam_pt_7000(cx_7000: float, bearing_deg: float, dy_from_7000: float) -> tuple[float, float]:
    rad = math.radians(bearing_deg)
    t = dy_from_7000 / math.cos(rad)
    return (cx_7000 + t * math.sin(rad), 7000.0 + dy_from_7000)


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


def _emit_shapely_prisms(root, geom, z0: float, z1: float, mat: int) -> None:
    if geom.is_empty:
        return
    polys = [geom] if isinstance(geom, sg.Polygon) else list(getattr(geom, "geoms", []))
    for poly in polys:
        if not isinstance(poly, sg.Polygon) or poly.area < 0.05:
            continue
        if len(poly.interiors) == 0:
            pts = [(float(x), float(y)) for x, y in list(poly.exterior.coords)[:-1]]
            if len(pts) >= 3:
                root.prism(pts, z0, z1, mat)
        else:
            minx, miny, maxx, maxy = poly.bounds
            nx = max(2, int((maxx - minx) // 30.0) + 1)
            ny = max(2, int((maxy - miny) // 30.0) + 1)
            dx, dy = (maxx - minx) / nx, (maxy - miny) / ny
            for ix in range(nx):
                for iy in range(ny):
                    cell = poly.intersection(sg.box(minx + ix * dx, miny + iy * dy, minx + (ix + 1) * dx, miny + (iy + 1) * dy))
                    sub_polys = [cell] if isinstance(cell, sg.Polygon) else [g for g in getattr(cell, "geoms", []) if isinstance(g, sg.Polygon)]
                    for sp in sub_polys:
                        if sp.area < 0.05:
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
                                        if isinstance(g2, sg.Polygon) and len(g2.interiors) == 0 and g2.area >= 0.04:
                                            pts = [(float(x), float(y)) for x, y in list(g2.exterior.coords)[:-1]]
                                            root.prism(pts, z0, z1, mat)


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


def _white_u_fence(root, fence_white: int, fence_base: int, p0: tuple[float, float], p1: tuple[float, float], z0: float = 0.0) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.2:
        return
    ux, uy = dx / L, dy / L
    yaw = math.atan2(dy, dx) - 0.5 * pi
    nb = max(1, int(L // 2.6))
    step = L / nb
    for bi in range(nb + 1):
        px, py = p0[0] + ux * (bi * step), p0[1] + uy * (bi * step)
        sc = root.child((px, py, z0), yaw)
        sc.box((0.0, 0.0, 0.032), (0.30, 0.20, 0.064), fence_base)
        sc.box((0.0, 0.0, 0.50), (0.075, 0.075, 0.90), fence_white)
        if bi < nb:
            qx, qy = p0[0] + ux * ((bi + 1) * step), p0[1] + uy * ((bi + 1) * step)
            root.beam((px, py, z0 + 0.92), (qx, qy, z0 + 0.92), 0.048, 0.048, fence_white)
            root.beam((px, py, z0 + 0.20), (qx, qy, z0 + 0.20), 0.040, 0.040, fence_white)
            for pk in (1, 2, 3, 4, 5):
                vp = pk / 6.0
                root.cylinder(
                    (px + (qx - px) * vp, py + (qy - py) * vp, z0 + 0.20),
                    (px + (qx - px) * vp, py + (qy - py) * vp, z0 + 0.92),
                    0.018, fence_white, segments=6,
                )


def _paint_strip(root, x0: float, y0: float, x1: float, y1: float, w: float, z: float, mat: int) -> None:
    line = sg.LineString([(x0, y0), (x1, y1)]).intersection(sg.box(-1999.0, 7000.18, -1000.20, 7999.0))
    if line.is_empty or not isinstance(line, sg.LineString):
        return
    (ax0, ay0), (ax1, ay1) = line.coords[0], line.coords[-1]
    L = math.hypot(ax1 - ax0, ay1 - ay0)
    if L < 0.08:
        return
    nx, ny = -(ay1 - ay0) / L * (w * 0.5), (ax1 - ax0) / L * (w * 0.5)
    root.quad((ax0 - nx, ay0 - ny, z), (ax1 - nx, ay1 - ny, z), (ax1 + nx, ay1 + ny, z), (ax0 + nx, ay0 + ny, z), mat)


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


def _road_geometries():
    """Divided 4-carriageway `太阳宫中路` + `太阳宫北街` junction without swallowing approach dividers (`不以整块平面吞掉分隔`)."""
    # 1. `tyg-ne` (`11.04 m`): exact seam at `Y = 7000` -> `(-1079.72, 7043.59)` -> `(-1016.10, 7132.73)` -> `(-1008.46, 7143.44)`
    ne_main = _lane_poly([
        _seam_pt_7000(-1111.269, 35.89, -10.0),
        (-1111.269, 7000.00),
        _seam_pt_7000(-1111.269, 35.89, +14.0),
        (-1079.72, 7043.59),
        (-1016.10, 7132.73),
        (-1008.46, 7143.44),
        (-994.00, 7163.70),
    ], 11.04)

    # 2. `tyg-sw` (`10.36 m`): OSM `w1131694647` `(-947.23, 7249.19) -> (-1087.07, 7051.79)` -> exact seam at `Y = 7000`
    sw_main = _lane_poly([
        (-996.00, 7180.50),
        (-1024.50, 7140.20),
        (-1087.07, 7051.79),
        _seam_pt_7000(-1124.427, 215.80, +14.0),
        (-1124.427, 7000.00),
        _seam_pt_7000(-1124.427, 215.80, -10.0),
    ], 10.36)

    # 3. `tyg-e-aux` (`7.20 m`): exact seam at `Y = 7000` -> `(-1072.84, 7037.10)` -> OSM `w1131694651` `(-1009.81, 7125.58)`
    e_aux = _lane_poly([
        _seam_pt_7000(-1099.259, 35.46, -10.0),
        (-1099.259, 7000.00),
        _seam_pt_7000(-1099.259, 35.46, +14.0),
        (-1072.84, 7037.10),
        (-1009.81, 7125.58),
        (-993.50, 7148.20),
    ], 7.20)

    # 4. `tyg-w-aux` (`6.40 m`): OSM `w1131694650` `(-1046.23, 7126.42) -> (-1092.68, 7061.15)` -> exact seam at `Y = 7000`
    w_aux = _lane_poly([
        (-1003.00, 7187.10),
        (-1046.23, 7126.42),
        (-1092.68, 7061.15),
        _seam_pt_7000(-1136.382, 215.55, +14.0),
        (-1136.382, 7000.00),
        _seam_pt_7000(-1136.382, 215.55, -10.0),
    ], 6.40)

    # 5. `太阳宫北街` Transverse Cross-Street (`w1131694653` SE -> `w1131694652/49/48` -> `w23892323` NW)
    #    Scoped strictly to the real 17.5 m transverse street + compact corner turning radii so the SW (`Y = 7000..7027`)
    #    and NE (`Y = 7062..7150`) main-aux divider islands remain 100% preserved!
    tyg_north_st = _lane_poly([
        (-1026.50, 7000.00),
        (-1072.84, 7037.10),
        (-1079.72, 7043.59),
        (-1087.07, 7051.79),
        (-1092.68, 7061.15),
        (-1182.43, 7211.20),
        (-1199.95, 7238.93),
    ], 17.6)

    # Compact right-turn corner fillets strictly at the 4 intersection corners (well north of `Y = 7024`!)
    corner_fillets = so.unary_union([
        sg.Polygon([(-1080.5, 7025.8), (-1061.5, 7026.5), (-1072.84, 7037.10)]),  # South corner (`SE aux -> SE arm`)
        sg.Polygon([(-1062.0, 7031.5), (-1058.5, 7049.5), (-1072.84, 7037.10)]),  # East corner (`SE arm -> NE aux`)
        sg.Polygon([(-1099.5, 7073.5), (-1080.5, 7074.0), (-1092.68, 7061.15)]),  # North corner (`NE aux -> NW arm`)
        sg.Polygon([(-1106.5, 7044.5), (-1104.5, 7066.0), (-1092.68, 7061.15)]),  # West corner (`NW arm -> SW aux`)
    ])

    # Shared central main carriageway (`tyg-ne` + `tyg-sw` NOT artificially severed!) + cross-street main box
    main_poly = so.unary_union([ne_main, sw_main, tyg_north_st]).intersection(_CORE_CLIP)
    aux_poly = so.unary_union([e_aux, w_aux, corner_fillets]).intersection(_CORE_CLIP).difference(main_poly)
    road_union = so.unary_union([main_poly, aux_poly])
    return main_poly, aux_poly, road_union


def build_road(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.82, metal: float = 0.0, kind: str = "plain", emit: float = 0.0) -> int:
        return ir.mat(f"TYGN_R_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    subgrade = mat("Subgrade", "#413f3b", rough=0.92)
    asphalt_main = mat("AsphaltMain", "#4b4e54", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltAux", "#53565c", rough=0.82, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3f45", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#282a2d", rough=0.56)

    sidewalk_lt = mat("SidewalkLt", "#9b978f", rough=0.76)
    sidewalk_dk = mat("SidewalkDk", "#86827a", rough=0.79)
    curb_stone = mat("CurbGranite", "#939088", rough=0.74)
    park_turf = mat("ParkTurf", "#4a573b", rough=0.88)

    white_line = mat("WhiteLine", "#e6e3da", rough=0.58, kind="paint")
    amber_line = mat("AmberLine", "#d9a22e", rough=0.58, kind="paint")
    fence_white = mat("GuardrailWhite", "#e8eaec", rough=0.34, metal=0.18, kind="paint")
    fence_base = mat("GuardrailBase", "#52555a", rough=0.76)
    pole_silver = mat("PoleSilver", "#b5bcc4", rough=0.36, metal=0.62, kind="metal")
    pole_dark = mat("PoleDark", "#333840", rough=0.48, metal=0.48, kind="metal")
    lamp_glow = mat("LampEmit", "#f4ecd6", rough=0.28, emit=0.70)
    sign_blue = mat("SignBlue", "#1b549c", rough=0.40, kind="paint")
    sign_white = mat("SignWhite", "#f2f4f6", rough=0.38, kind="paint", emit=0.18)
    sig_red = mat("SigRed", "#d63229", rough=0.32, emit=0.65)
    sig_grn = mat("SigGreen", "#2ebc66", rough=0.32, emit=0.65)
    cast_iron = mat("CastIron", "#464340", rough=0.60, metal=0.52, kind="metal")

    main_poly, aux_poly, road_union = _road_geometries()

    # 1. Subgrade strictly inside `_CORE_CLIP` below `Z = 0`
    root.box((-1125.0, 7125.0, -0.20), (248.0, 248.0, 0.38), subgrade)

    # 2. Ground-level (`Z = 0.000 m`) carriageways (`0.0 m2` non-asphalt overlap)
    _emit_shapely_prisms(root, main_poly, -0.05, 0.0, asphalt_main)
    _emit_shapely_prisms(root, aux_poly, -0.05, 0.0, asphalt_aux)

    # 3. Non-overlapping approach divider islands, `太阳宫公园` NE park lawn & sidewalks
    road_keepout = road_union.buffer(0.06)
    park_ne_poly = sg.Polygon([
        (-1062.0, 7048.0), (-1000.2, 7000.2), (-1000.2, 7142.0),
    ]).difference(road_keepout).intersection(_CORE_CLIP)
    aprons = sg.box(-1248.0, 7000.0, -1000.1, 7248.0).difference(road_keepout).difference(park_ne_poly.buffer(0.02)).intersection(_CORE_CLIP)

    _emit_shapely_prisms(root, park_ne_poly, 0.0, _WALK_Z + 0.04, park_turf)
    _emit_shapely_prisms(root, aprons, 0.0, _WALK_Z, sidewalk_lt)

    # Subtle wear & manhole covers along `太阳宫中路`
    for mx, my in ((-1102.0, 7014.0), (-1084.0, 7046.0), (-1062.0, 7070.0), (-1038.0, 7102.0)):
        iron_cover(root, mx, my, cast_iron, asphalt_wear)
    crack_seals(
        root,
        [(-1108.0, 7006.0, -1096.0, 7022.0), (-1066.0, 7066.0, -1052.0, 7084.0)],
        tar_seam,
        seed=91502,
    )

    # 4. Channelized Lane Markings, Stop Lines, Arrows & 4-Arm Zebra Crosswalks (`Z = 0.005 m`)
    z_mk = 0.005
    rad_av = math.radians(35.85)
    ux, uy = math.sin(rad_av), math.cos(rad_av)   # NE unit vector `(0.5857, 0.8106)`
    rx, ry = uy, -ux                               # SE normal `(0.8106, -0.5857)`

    # 4a. SW Approach (`Y = 7000.0 -> SW stop line`, `s = 0..29.5 m` from `(-1117.95, 7000.0)`)
    sw_med0 = (-1117.95, 7000.0)
    sw_med1 = (sw_med0[0] + ux * 29.0, sw_med0[1] + uy * 29.0)  # `(-1100.96, 7023.51)` bullnose (`隔离带端头`)!
    for s_m in (-0.14, +0.14):
        _paint_strip(root, sw_med0[0] + rx * s_m, sw_med0[1] + ry * s_m, sw_med1[0] + rx * s_m, sw_med1[1] + ry * s_m, 0.13, z_mk, amber_line)
    for lat_d in (-3.45, -1.72, 1.84, 3.68):
        _paint_dashed(
            root,
            [(sw_med0[0] + rx * lat_d, sw_med0[1] + ry * lat_d), (sw_med0[0] + ux * 16.0 + rx * lat_d, sw_med0[1] + uy * 16.0 + ry * lat_d)],
            3.6, 4.4, 0.14, z_mk, white_line,
        )
        if lat_d > 0:
            _paint_strip(
                root,
                sw_med0[0] + ux * 16.0 + rx * lat_d, sw_med0[1] + uy * 16.0 + ry * lat_d,
                sw_med0[0] + ux * 29.2 + rx * lat_d, sw_med0[1] + uy * 29.2 + ry * lat_d,
                0.15, z_mk, white_line,
            )
    # SW approach stop line (`s = 29.5 m`, perpendicular across `tyg-ne`!) + 3 approach arrows
    sl_sw0 = (sw_med0[0] + ux * 29.5 + rx * 0.25, sw_med0[1] + uy * 29.5 + ry * 0.25)
    sl_sw1 = (sw_med0[0] + ux * 29.5 + rx * 5.45, sw_med0[1] + uy * 29.5 + ry * 5.45)
    _paint_strip(root, sl_sw0[0], sl_sw0[1], sl_sw1[0], sl_sw1[1], 0.42, z_mk, white_line)
    for lat_a in (1.05, 2.75, 4.55):
        _paint_arrow_straight(root, sw_med0[0] + ux * 22.0 + rx * lat_a, sw_med0[1] + uy * 22.0 + ry * lat_a, 35.89, z_mk, white_line)

    # 4b. NE Approach (`s = 64.5..168.0 m` from `sw_med0`, i.e., `(-1080.2, 7052.3) -> (-1019.5, 7136.2)`)
    ne_med0 = (sw_med0[0] + ux * 65.5, sw_med0[1] + uy * 65.5)  # `(-1079.59, 7053.09)` NE bullnose!
    ne_med1 = (sw_med0[0] + ux * 165.0, sw_med0[1] + uy * 165.0)
    for s_m in (-0.14, +0.14):
        _paint_strip(root, ne_med0[0] + rx * s_m, ne_med0[1] + ry * s_m, ne_med1[0] + rx * s_m, ne_med1[1] + ry * s_m, 0.13, z_mk, amber_line)
    for lat_d in (-3.45, -1.72, 1.84, 3.68):
        p_start = (ne_med0[0] + rx * lat_d, ne_med0[1] + ry * lat_d)
        p_mid = (ne_med0[0] + ux * 16.0 + rx * lat_d, ne_med0[1] + uy * 16.0 + ry * lat_d)
        p_far = (ne_med0[0] + ux * 96.0 + rx * lat_d, ne_med0[1] + uy * 96.0 + ry * lat_d)
        if lat_d < 0:
            _paint_strip(root, p_start[0], p_start[1], p_mid[0], p_mid[1], 0.15, z_mk, white_line)
            _paint_dashed(root, [p_mid, p_far], 4.0, 5.0, 0.14, z_mk, white_line)
        else:
            _paint_dashed(root, [p_start, p_far], 4.0, 5.0, 0.14, z_mk, white_line)
    # NE approach SW-bound stop line (`s = 65.0 m` across `tyg-sw`!) + arrows (`BJ11_C15_03` foreground!)
    sl_ne0 = (sw_med0[0] + ux * 65.0 - rx * 0.25, sw_med0[1] + uy * 65.0 - ry * 0.25)
    sl_ne1 = (sw_med0[0] + ux * 65.0 - rx * 5.15, sw_med0[1] + uy * 65.0 - ry * 5.15)
    _paint_strip(root, sl_ne0[0], sl_ne0[1], sl_ne1[0], sl_ne1[1], 0.42, z_mk, white_line)
    for lat_a in (-1.05, -2.65, -4.30):
        _paint_arrow_straight(root, sw_med0[0] + ux * 72.5 + rx * lat_a, sw_med0[1] + uy * 72.5 + ry * lat_a, 215.80, z_mk, white_line)

    # 4c. 4-Arm Zebra Crosswalks across `太阳宫北街 × 太阳宫中路` (`BD_007 C09-BY-R` foreground & mid-ground!)
    #     - SW & NE crosswalks across `太阳宫中路` (`s = 33.2 m` and `s = 61.2 m`)
    for s_zb in (33.2, 61.2):
        zc_x, zc_y = sw_med0[0] + ux * s_zb, sw_med0[1] + uy * s_zb
        for k_z in range(-12, 14):
            lat_z = k_z * 0.95
            p0_z = (zc_x + rx * lat_z - ux * 1.9, zc_y + ry * lat_z - uy * 1.9)
            p1_z = (zc_x + rx * lat_z + ux * 1.9, zc_y + ry * lat_z + uy * 1.9)
            _paint_strip(root, p0_z[0], p0_z[1], p1_z[0], p1_z[1], 0.48, z_mk, white_line)
    #     - SE & NW crosswalks across `太阳宫北街` (`lat = +12.5 m` and `lat = -12.5 m` around `s = 47.2 m`)
    jc_x, jc_y = sw_med0[0] + ux * 47.2, sw_med0[1] + uy * 47.2
    for lat_arm in (-13.2, +13.6):
        ac_x, ac_y = jc_x + rx * lat_arm, jc_y + ry * lat_arm
        for k_z in range(-7, 8):
            off_u = k_z * 1.05
            p0_z = (ac_x + ux * off_u - rx * 1.8, ac_y + uy * off_u - ry * 1.8)
            p1_z = (ac_x + ux * off_u + rx * 1.8, ac_y + uy * off_u + ry * 1.8)
            _paint_strip(root, p0_z[0], p0_z[1], p1_z[0], p1_z[1], 0.46, z_mk, white_line)
    # `太阳宫北街` NW & SE stop lines & double-amber centerlines
    _paint_strip(root, -1096.5, 7067.5, -1138.0, 7136.5, 0.22, z_mk, amber_line)
    _paint_strip(root, -1066.5, 7031.8, -1028.0, 7001.0, 0.22, z_mk, amber_line)

    # 5. Central & Bilateral White U-Shaped Guardrails + Bullnose Keep-Right Blue Disc Signs (`隔离带端头`, `C09-BY-R`!)
    _white_u_fence(root, fence_white, fence_base, (-1117.65, 7000.42), sw_med1, z0=0.0)
    _white_u_fence(root, fence_white, fence_base, ne_med0, (-1020.5, 7134.8), z0=0.0)
    # SW approach bilateral main-aux separation white guardrails (`Y = 7000.4 -> s = 27.5 m`, matching C09 seam!)
    _white_u_fence(root, fence_white, fence_base, (-1103.90, 7000.42), (-1087.8, 7022.6), z0=_WALK_Z)
    _white_u_fence(root, fence_white, fence_base, (-1129.75, 7000.42), (-1113.8, 7022.6), z0=_WALK_Z)
    # NE approach bilateral main-aux separation white guardrails (`s = 67 m -> X = -1005`)
    _white_u_fence(root, fence_white, fence_base, (-1073.4, 7050.2), (-1013.2, 7129.0), z0=_WALK_Z)
    _white_u_fence(root, fence_white, fence_base, (-1086.2, 7058.2), (-1031.0, 7134.5), z0=_WALK_Z)

    # Blue `靠右行驶` circular signs at BOTH median guardrail noses (`隔离带端头`, `anchor1` in `BD_007 C09-BY-F` & `C09-BY-R`!)
    for nose_pt, yaw_s in ((sw_med1, math.radians(-36.0)), (ne_med0, math.radians(144.0))):
        n_sc = root.child((nose_pt[0], nose_pt[1], 0.0), yaw_s)
        n_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.85), 0.045, pole_silver, segments=8)
        n_sc.box((0.0, 0.0, 1.62), (0.58, 0.08, 0.58), sign_blue)
        n_sc.box((0.0, 0.0, 1.62), (0.34, 0.10, 0.10), sign_white)

    # 6. Signalized Intersection Mast Arms (`↑太阳宫中路` blue sign on NW signal arm in `C09-BY-R`!) & Y-Arm Avenue Lamps
    def add_signal_mast(px: float, py: float, yaw_deg: float, arm_len: float, with_road_sign: bool = False) -> None:
        s_sc = root.child((px, py, _WALK_Z), math.radians(yaw_deg))
        s_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.7), 0.14, pole_silver, segments=10)
        s_sc.beam((0.0, 0.0, 6.25), (arm_len, 0.0, 6.25), 0.12, 0.14, pole_silver)
        for u_s in (0.46, 0.78):
            hx = arm_len * u_s
            s_sc.box((hx, 0.0, 6.20), (0.92, 0.26, 0.36), pole_dark)
            s_sc.box((hx - 0.24, -0.14, 6.20), (0.16, 0.06, 0.16), sig_red)
            s_sc.box((hx + 0.24, -0.14, 6.20), (0.16, 0.06, 0.16), sig_grn)
        if with_road_sign:
            s_sc.box((arm_len * 0.30, -0.12, 6.22), (1.85, 0.08, 0.68), sign_blue)
            s_sc.box((arm_len * 0.30, -0.14, 6.22), (1.45, 0.08, 0.16), sign_white)

    add_signal_mast(-1082.8, 7025.8, 144.0, 9.2, with_road_sign=True)   # SE corner arm over NE-bound approach
    add_signal_mast(-1096.2, 7066.5, -36.0, 9.2, with_road_sign=True)   # NW corner arm (`↑太阳宫中路` in `C09-BY-R` right!)
    add_signal_mast(-1062.8, 7045.8, -126.0, 7.8, with_road_sign=False)
    add_signal_mast(-1108.5, 7041.2, 54.0, 7.8, with_road_sign=False)

    # Dual Y-arm avenue streetlamps along both approaches
    lamp_yaw = math.radians(54.0 - 90.0)
    for lx_l, ly_l in (
        (-1091.0, 7014.0), (-1126.0, 7016.0),
        (-1066.0, 7060.0), (-1048.0, 7084.0), (-1030.0, 7108.0),
        (-1081.0, 7068.0), (-1063.0, 7092.0), (-1045.0, 7116.0),
    ):
        p = root.child((lx_l, ly_l, _WALK_Z), lamp_yaw)
        p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_silver, segments=10, r2=0.075)
        for sgn in (-1.0, 1.0):
            p.beam((0.0, 0.0, 9.6), (sgn * 2.1, 0.0, 11.0), 0.05, 0.05, pole_silver)
            p.box((sgn * 2.2, 0.0, 10.98), (0.44, 0.18, 0.08), lamp_glow)

    # East Auxiliary Sidewalk Bus Stop Shelter (`公交站亭位于本口东北约85m辅路侧`, `BD_007/manifest.csv` `C09-BY-R`!)
    bus_sc = root.child((-1018.5, 7106.5, _WALK_Z), math.radians(54.2))
    bus_sc.box((0.0, 0.0, 2.75), (8.4, 1.8, 0.16), pole_dark)
    for bx_p in (-3.6, 0.0, 3.6):
        bus_sc.cylinder((bx_p, 0.65, 0.0), (bx_p, 0.65, 2.70), 0.06, pole_dark, segments=8)
    bus_sc.box((0.0, 0.72, 1.45), (7.4, 0.12, 2.10), sign_blue)
    bus_sc.box((0.0, 0.72, 1.45), (6.8, 0.14, 1.65), sign_white)


def build_blocks(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.70, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TYGN_B_{name}", color, kind=kind, rough=rough, metal=metal)

    res_orange = mat("XinjiOrange", "#b96a4a", rough=0.68)
    res_ochre = mat("NorthOchre", "#b48a64", rough=0.68)
    res_cream = mat("ResCream", "#ded8cb", rough=0.66)
    res_pearl = mat("ResPearl", "#cfd4d9", rough=0.65)
    res_trim = mat("ResTrim", "#efece4", rough=0.56)
    base_dark = mat("BaseGranite", "#2a2e35", rough=0.60)
    win_glass = mat("ResWindow", "#273e52", rough=0.10, metal=0.20, kind="facade_glass")
    shop_glass = mat("ShopGlass", "#2f4454", rough=0.12, metal=0.18, kind="facade_glass")
    shop_warm = mat("ShopWarm", "#dca962", rough=0.48)
    park_stone = mat("ParkGateStone", "#c6beb0", rough=0.72)
    park_iron = mat("ParkFenceIron", "#2d3530", rough=0.48, metal=0.45, kind="metal")
    hoard_grn = mat("MetroHoardGreen", "#335229", rough=0.84, kind="leaf")
    mod_white = mat("ModularWhite", "#e8eaed", rough=0.54)
    roof_deck = mat("RoofConcrete", "#787a7e", rough=0.84)

    def add_tower(cx: float, cy: float, wx: float, wy: float, z_top: float, yaw_deg: float, wall_m: int, acc_m: int) -> None:
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        hw, hd = 0.5 * wx, 0.5 * wy
        local_pts = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
        ring = [(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in local_pts]
        # Clip safety check: ensure 100% inside `_CORE_CLIP`
        poly = sg.Polygon(ring)
        if not _CORE_CLIP.contains(poly):
            poly = poly.intersection(sg.box(-1998.0, 7000.6, -1001.2, 7998.0))
            if not isinstance(poly, sg.Polygon) or poly.is_empty:
                return
            ring = list(poly.exterior.coords)[:-1]
        _extrude_poly(root, ring, _WALK_Z, 4.0, base_dark, None)
        _extrude_poly(root, ring, 4.0, z_top, wall_m, roof_deck)
        crown = sg.Polygon(ring).buffer(-1.6, join_style=2)
        if isinstance(crown, sg.Polygon) and not crown.is_empty:
            _extrude_poly(root, list(crown.exterior.coords)[:-1], z_top, z_top + 2.4, acc_m, roof_deck)
        closed = ring + [ring[0]]
        for i in range(len(ring)):
            _window_grid_on_seg(root, *closed[i], *closed[i + 1], 4.6, z_top - 0.8, 3.1, 4.0, 0.60, 0.62, 0.06, win_glass, res_trim)

    # 1. South Quadrant (`Y in [7001, 7030]` SE of `太阳宫中路`, SW of `太阳宫北街`):
    #    High-rise orange-and-white `新纪家园` residential tower backing C09's Unicom corner building (`C09-BY-R` left!)
    add_tower(-1054.0, 7014.0, 32.0, 18.0, 74.0, 54.0, res_orange, res_trim)

    # 2. West Quadrant (`SW of 太阳宫北街`, `NW of 太阳宫中路`, `Y in [7001, 7045]`):
    #    Continuation of NW green construction enclosure + white 2F modular building up to the SW corner of `太阳宫北街` (`C09-BY-R` right!)
    w_sc = root.child((-1132.0, 7024.0, _WALK_Z), math.radians(54.0 + 180.0))
    w_sc.box((0.0, 4.2, 1.45), (34.0, 0.36, 2.90), hoard_grn)
    w_sc.box((2.0, -3.6, 3.80), (24.0, 11.0, 7.60), mod_white)
    for wx_m in (-8, -2, 4, 10):
        _quad_v(w_sc, float(wx_m) + 3.0, 1.96, float(wx_m), 1.96, 0.6, 3.1, shop_glass)
        _quad_v(w_sc, float(wx_m) + 3.0, 1.96, float(wx_m), 1.96, 4.4, 6.8, shop_glass)
    add_tower(-1176.0, 7034.0, 38.0, 22.0, 68.0, 54.0, res_cream, res_trim)

    # 3. North-West Quadrant (`NE of 太阳宫北街`, `NW of 太阳宫中路`, `C09-BY-R` right background & `BJ11_C15_04` left!):
    #    2F streetfront commercial podium + 4 stepped warm ochre/brown high-rise residential towers (`太阳公元北区`)
    nw_pod = [(-1098.0, 7084.0), (-1086.0, 7075.0), (-1042.0, 7135.0), (-1054.0, 7144.0)]
    _extrude_poly(root, nw_pod, _WALK_Z, 8.6, base_dark, roof_deck)
    _window_grid_on_seg(root, -1086.0, 7075.0, -1042.0, 7135.0, 0.4, 4.0, 3.6, 4.5, 0.80, 0.82, 0.06, shop_warm, res_trim)
    _window_grid_on_seg(root, -1086.0, 7075.0, -1042.0, 7135.0, 4.6, 7.9, 3.2, 4.5, 0.72, 0.68, 0.06, shop_glass)

    add_tower(-1122.0, 7104.0, 36.0, 20.0, 76.0, 54.0, res_ochre, res_trim)
    add_tower(-1094.0, 7144.0, 36.0, 20.0, 80.0, 54.0, res_orange, res_trim)
    add_tower(-1158.0, 7146.0, 38.0, 22.0, 72.0, 54.0, res_ochre, res_trim)
    add_tower(-1064.0, 7184.0, 34.0, 20.0, 78.0, 54.0, res_pearl, res_trim)

    # 4. North-East / East Quadrant (`NE of 太阳宫北街`, `SE of 太阳宫中路` — **`太阳宫公园`**, `BJ11_C15_04` right!):
    #    Stone-pilaster & black wrought-iron open park perimeter fence + park entrance pavilion (open green parkland, NOT fake towers!)
    park_fence_pts = [(-1056.0, 7050.0), (-1004.0, 7121.0)]
    x0_p, y0_p = park_fence_pts[0]
    x1_p, y1_p = park_fence_pts[1]
    seg_p = math.hypot(x1_p - x0_p, y1_p - y0_p)
    np_p = int(seg_p // 5.5)
    for k in range(np_p):
        u0, u1 = k / np_p, (k + 1) / np_p
        px, py = x0_p + (x1_p - x0_p) * u0, y0_p + (y1_p - y0_p) * u0
        qx, qy = x0_p + (x1_p - x0_p) * u1, y0_p + (y1_p - y0_p) * u1
        root.box((px, py, _WALK_Z + 0.95), (0.55, 0.55, 1.90), park_stone)
        if k != 5:  # Leave open park entrance gate at bay 5!
            root.beam((px, py, _WALK_Z + 0.25), (qx, qy, _WALK_Z + 0.25), 0.30, 0.35, park_stone)
            root.beam((px, py, _WALK_Z + 1.65), (qx, qy, _WALK_Z + 1.65), 0.06, 0.06, park_iron)
            root.beam((px, py, _WALK_Z + 0.65), (qx, qy, _WALK_Z + 0.65), 0.05, 0.05, park_iron)
    # Modest 1F stone-and-timber park gatehouse inside `太阳宫公园` (`(-1026.0, 7076.0)`)
    gate_ring = [(-1032.0, 7072.0), (-1020.0, 7072.0), (-1020.0, 7081.0), (-1032.0, 7081.0)]
    _extrude_poly(root, gate_ring, _WALK_Z + 0.04, 4.4, park_stone, roof_deck)


def build_greenery(ir, root) -> None:
    bark = ir.mat("TYGN_G_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("TYGN_G_Twig", "#706558", rough=0.84)
    pine_mats = (
        ir.mat("TYGN_G_Pine0", "#1f3223", kind="leaf", rough=0.82),
        ir.mat("TYGN_G_Pine1", "#2b432f", kind="leaf", rough=0.79),
        ir.mat("TYGN_G_Pine2", "#37533b", kind="leaf", rough=0.76),
    )
    hedge_mats = (
        ir.mat("TYGN_G_Hedge0", "#2b3c23", kind="leaf", rough=0.84),
        ir.mat("TYGN_G_Hedge1", "#384c2e", kind="leaf", rough=0.81),
        ir.mat("TYGN_G_Hedge2", "#465d3a", kind="leaf", rough=0.79),
    )

    # 1. `太阳宫公园` Woodland Belt (SE of `太阳宫中路`, NE of `太阳宫北街`, `BJ11_C15_04` right!)
    park_trees = [
        (-1048.0, 7054.0, True), (-1038.0, 7046.0, False), (-1036.0, 7066.0, True),
        (-1024.0, 7058.0, False), (-1022.0, 7088.0, True), (-1014.0, 7072.0, False),
        (-1012.0, 7098.0, True), (-1008.0, 7112.0, False), (-1018.0, 7038.0, True),
    ]
    for idx, (tx, ty, is_pine) in enumerate(park_trees):
        if is_pine:
            evergreen_cypress(root.child((tx, ty, _WALK_Z + 0.04)), Random(92100 + idx), bark, pine_mats, height=7.6 + (idx % 3) * 0.7, radius=1.7)
        else:
            winter_street_tree(root.child((tx, ty, _WALK_Z + 0.04)), Random(92150 + idx), bark, twig, scale=0.95, fine_branches=True, trunk_sides=10)

    # 2. Street Trees along `太阳宫中路` NE Corridor & `太阳宫北街` Sidewalks
    sidewalk_trees = [
        (-1082.0, 7011.0), (-1141.0, 7014.0),
        (-1062.0, 7054.0), (-1048.0, 7073.0), (-1034.0, 7092.0), (-1020.0, 7112.0),
        (-1092.0, 7074.0), (-1078.0, 7093.0), (-1064.0, 7112.0), (-1050.0, 7131.0),
        (-1112.0, 7086.0), (-1126.0, 7108.0), (-1140.0, 7130.0),
    ]
    for idx, (tx, ty) in enumerate(sidewalk_trees):
        winter_street_tree(root.child((tx, ty, _WALK_Z)), Random(92200 + idx), bark, twig, scale=0.90, fine_branches=(idx < 10), trunk_sides=10)

    # Clipped hedge bank inside `太阳宫公园` perimeter
    hedge_fringe(root.child((-1052.0, 7053.0, _WALK_Z + 0.04), math.radians(54.0)), Random(92300), twig, hedge_mats, 58.0, 1.6, 0.75)


def build_traffic(ir, root) -> None:
    """Realistic signalized intersection traffic — 100% clear of `path-1`, `path-2`, 4 cameras, and `15 m` `Y=7000` seam zone!"""
    m = traffic_palette(ir, prefix="TYGN_T_")
    ne_yaw = math.radians(90.0 - 35.89)
    sw_yaw = ne_yaw + pi
    nw_st_yaw = math.radians(90.0 - 329.5)
    se_st_yaw = nw_st_yaw + pi

    # Unit vectors along `太阳宫中路` (`35.89°`)
    ux, uy = math.sin(math.radians(35.89)), math.cos(math.radians(35.89))
    rx, ry = uy, -ux

    # 1. Outer NE-bound vehicles (`+3.55 m` SE of `path-1` centerline, `Y >= 7020`, clear of `Main [-1104,7010]` & `Offset [-1098.3,7018]`!)
    for s_ne, lat_se, col_k, is_suv in (
        (52.0, 3.60, "pearl", False),         # Crossing junction in outer right lane (`C09-BY-R` silver sedan!)
        (88.0, 3.55, "charcoal_car", False),  # North of `BJ11_C15_04 [-1055.2, 7078]`!
        (106.0, 3.55, "silver_warm", True),
        (94.0, 9.60, "bone", False),          # East auxiliary road near bus shelter
    ):
        vx = -1111.269 + s_ne * ux + lat_se * rx
        vy = 7000.0 + s_ne * uy + lat_se * ry
        if vx <= -1003.5 and vy >= 7016.0:
            car(root.child((vx, vy, 0.0), ne_yaw), m, m[col_k], tall=is_suv)

    # 2. Outer SW-bound vehicles (`-3.55 m` NW of `path-2` centerline, `Y >= 7018`, clear of `BJ11_C15_03 [-1069.7, 7076]`!)
    for s_sw, lat_nw, col_k, is_suv in (
        (24.0, -3.55, "charcoal_car", False),
        (72.0, -3.55, "pearl", True),         # Waiting behind NE stop line in outer lane (`C09-BY-R`!)
        (84.0, -3.55, "slate", False),
        (78.0, -9.40, "silver_warm", False),  # West auxiliary road
    ):
        vx = -1124.427 + s_sw * ux + lat_nw * rx
        vy = 7000.0 + s_sw * uy + lat_nw * ry
        if vx <= -1003.5 and vy >= 7016.0:
            car(root.child((vx, vy, 0.0), sw_yaw), m, m[col_k], tall=is_suv)

    # 3. `太阳宫北街` Cross-Street Vehicles (waiting behind NW & SE stop lines, completely clear of `太阳宫中路` through-paths!)
    car(root.child((-1105.5, 7076.0, 0.0), se_st_yaw), m, m["blue"], tall=False)
    car(root.child((-1112.5, 7087.5, 0.0), se_st_yaw), m, m["pearl"], tall=True)
    car(root.child((-1056.0, 7023.5, 0.0), nw_st_yaw), m, m["silver_warm"], tall=False)
    bus(root.child((-1023.0, 7112.0, 0.0), ne_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)

    # 4. Auxiliary Cyclists & Crosswalk/Sidewalk Pedestrians (strictly outside motor lanes!)
    cycle(root.child((-1058.5, 7062.0, 0.0), ne_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((-1101.0, 7073.0, 0.0), sw_yaw), m, m["blue"], electric=False, rider=m["denim"], summer=False)

    for idx_p, (px, py, pyaw) in enumerate((
        (-1080.5, 7024.0, ne_yaw),
        (-1062.5, 7049.5, ne_yaw),
        (-1096.5, 7070.5, sw_yaw),
        (-1020.5, 7105.0, sw_yaw),
    )):
        pedestrian(root.child((px, py, _WALK_Z), pyaw), m, m["ink" if idx_p % 2 == 0 else "clay"], m["denim"], index=idx_p, winter=True)


def build_context(ir, root) -> None:
    """80 m preview-only context: South `Y in [6924, 6999.98]` (`C09` preview for `BJ11_C15_03`) & East `X in [-999.95, -924]` (`[-1, 7]` continuation)."""
    ctx_asphalt = ir.mat("TYGN_C_Asphalt", "#4c4f55", rough=0.84, kind="asphalt")
    ctx_apron = ir.mat("TYGN_C_Apron", "#7a7770", rough=0.84)
    ctx_fence = ir.mat("TYGN_C_Fence", "#e6e8ea", rough=0.36, kind="paint")
    ctx_orange = ir.mat("TYGN_C_ResOrange", "#b96a4a", rough=0.68)
    ctx_stone = ir.mat("TYGN_C_UnicomGrey", "#767b82", rough=0.70)
    ctx_cream = ir.mat("TYGN_C_ResCream", "#ded8cb", rough=0.68)
    ctx_glass = ir.mat("TYGN_C_Glass", "#283e52", rough=0.14, metal=0.20, kind="facade_glass")
    ctx_roof = ir.mat("TYGN_C_Roof", "#787a7e", rough=0.85)

    # 1. South Seam Preview (`Y in [6924.0, 6999.98]`, `preview_only` — turned OFF when combined with `C09`!)
    s_clip = sg.box(-1240.0, 6924.0, -1000.1, 6999.98)
    s_road = so.unary_union([
        _lane_poly([(-1173.0, 6924.0), (-1117.8, 6999.98)], 21.4),
        _lane_poly([(-1154.0, 6924.0), (-1099.26, 6999.98)], 7.2),
        _lane_poly([(-1191.0, 6924.0), (-1136.38, 6999.98)], 6.4),
    ]).intersection(s_clip)
    s_apron = s_clip.difference(s_road.buffer(0.06))
    _emit_shapely_prisms(root, s_road, -0.05, 0.0, ctx_asphalt)
    _emit_shapely_prisms(root, s_apron, 0.0, _WALK_Z, ctx_apron)
    root.beam((-1173.0, 6924.5, 0.92), (-1118.0, 6999.5, 0.92), 0.08, 0.08, ctx_fence)

    # Preview of C09's 3F grey Unicom corner building & `新纪家园` orange residential towers for single-tile `BJ11_C15_03`!
    unicom_ring = [(-1112.0, 6961.0), (-1094.0, 6985.0), (-1083.0, 6977.0), (-1101.0, 6953.0)]
    _extrude_poly(root, unicom_ring, _WALK_Z, 12.6, ctx_stone, ctx_roof)
    for tx0, ty0, tx1, ty1, th in ((-1092.0, 6954.0, -1046.0, 6974.0, 80.0), (-1112.0, 6925.0, -1080.0, 6950.0, 76.0)):
        ring = [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)]
        _extrude_poly(root, ring, _WALK_Z, th, ctx_orange, ctx_roof)
        for i in range(4):
            _window_grid_on_seg(root, *ring[i], *ring[(i + 1) % 4], 4.5, th - 1.0, 3.2, 4.2, 0.60, 0.62, 0.06, ctx_glass)

    # 2. East Margin Continuation (`X in [-999.95, -924.0]`, `preview_only` for `BJ11_C15_04` looking NE toward `(-1016, 7133)`!)
    e_clip = sg.box(-999.95, 6960.0, -924.0, 7250.0)
    e_road = so.unary_union([
        _lane_poly([(-1000.0, 7148.0), (-940.0, 7231.0)], 38.0),
        _lane_poly([(-1000.0, 6978.0), (-926.0, 6916.0)], 18.0),
    ]).intersection(e_clip)
    e_apron = e_clip.difference(e_road.buffer(0.06))
    _emit_shapely_prisms(root, e_road, -0.05, 0.0, ctx_asphalt)
    _emit_shapely_prisms(root, e_apron, 0.0, _WALK_Z, ctx_apron)
    for ex0, ey0, ex1, ey1, eh in ((-992.0, 7195.0, -956.0, 7238.0, 68.0), (-968.0, 7130.0, -932.0, 7172.0, 62.0)):
        ring = [(ex0, ey0), (ex1, ey0), (ex1, ey1), (ex0, ey1)]
        _extrude_poly(root, ring, _WALK_Z, eh, ctx_cream, ctx_roof)
