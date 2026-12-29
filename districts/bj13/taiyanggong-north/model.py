"""BJ13 C15 `taiyanggong-north` cell `[-2, 7]` (`[-2000, 7000, -1000, 8000]`, World ENU metres).

Built directly on top of the BJ13 pre-staged trial-fix `model.py` (preserving CCW polygon orientation before
`_window_grid_on_seg` and the 3 realigned cars on `太阳宫北街` NW arm) and expanded against `BD_010 C09-NE-F/R`
(`2022-12`), `BD_007 C09-BY-F/R`, and `BD_008 C09-HK-F/R`:
1. Extends `太阳宫中路` northeast of `太阳宫北街` up to each carriageway's last complete evidenced cross-section strictly
   before `X = -1000.0` (without fabricating branches inside neighbor `syq-ikea` `[-1, 7]`):
   - Bilateral motor main road (`主路各两股`, `2 × 3.75 m = 7.50 m` per direction on unified asphalt) divided by
     double-amber centerlines and narrow brick-curbed central white U-shaped guardrail (`骑双黄线白栏`).
   - Bilateral raised granite-curbed shrub-and-tree main-aux green divider belts (`两侧主辅绿化分隔带`) with symmetric
     white twin-arm streetlamps (`绿带双挑灯`), separating the two independent auxiliary roads (`tyg-e-aux`, `tyg-w-aux`).
   - Signalized street-corner & median opening (`街角开口`, `u = 67.0..79.5 m` NE of `太阳宫北街` NE crosswalk):
     synchronous bullnose break in central white guardrail (topped by blue `靠右行驶` sign) and NW green divider belt,
     silver horizontal cantilever signal mast + grey utility pole, and yellow-red water-filled barrier drums.
2. Replaces misplaced high-rises inside the NW school plot with the evidenced `人朝分实验学校` frontage (`C09-NE-F/R`):
   - Grey-tile-capped white courtyard perimeter wall (`灰瓦压顶白院墙`) wrapping the `太阳宫北街 × 太阳宫中路` NW block and
     chamfered at the NE street-corner opening;
   - 2-story blue-and-white street-side school building (`二层蓝白临街楼东南外角`) behind the white wall;
   - 4-5F red-brick & white-trim pitched-roof campus teaching wings (`红砖坡顶校舍`), while keeping the `太阳公元 / 新纪家园`
     high-rise residential skyline on the SW side of `太阳宫北街` and South Corner.
3. Adds the SE `太阳宫公园` surface parking lot apron (`P` sign, bay markings, parked cars behind park hedge) and
   verifies `Main`, `BJ11_C15_03`, `BJ11_C15_04`, `BJ12_C15_01`, and new `BJ13_C15_01`.
"""
from __future__ import annotations

import math
from math import pi
from random import Random
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

_CORE_CLIP = sg.box(-1999.5, 7000.0, -1000.05, 7999.5)
_SAFE_OBJ_CLIP = sg.box(-1998.0, 7000.6, -1000.8, 7998.0)
_WALK_Z = 0.14

# NE Corridor Local Frame (`太阳宫北街` NE crosswalk `M_ne0` -> `X = -1000` east boundary, bearing `35.41°` matching OSM)
_NE_M0 = (-1079.55, 7053.06)
_NE_BRG = 35.41
_NE_RAD = math.radians(_NE_BRG)
_NE_UX, _NE_UY = math.sin(_NE_RAD), math.cos(_NE_RAD)   # `(0.579424, 0.815026)`
_NE_RX, _NE_RY = _NE_UY, -_NE_UX                         # `(0.815026, -0.579424)` (SE normal)

# Respective last evidenced perpendicular cross-section stations strictly inside `X < -1000.0`:
_U_END_E_AUX = 113.50   # `tyg-e-aux` center `(-1003.27, 7138.09)`, outer SE edge `X = -1000.74`
_U_END_NE_MAIN = 125.50 # `tyg-ne` center `(-1003.78, 7153.17)`, outer SE edge `X = -1000.72`
_U_END_SW_MAIN = 135.50 # `tyg-sw` center `(-1004.09, 7165.67)`, median edge `X = -1001.04`
_U_END_W_AUX = 148.50   # `tyg-w-aux` center `(-1003.82, 7181.42)`, inner SE edge `X = -1001.45`

# Signalized median & NW divider opening (`街角开口`, `BD_010 C09-NE-F/R`)
_U_OPEN_0 = 67.00
_U_OPEN_1 = 79.50


def _ne_pt(u: float, lat: float) -> tuple[float, float]:
    return (_NE_M0[0] + u * _NE_UX + lat * _NE_RX, _NE_M0[1] + u * _NE_UY + lat * _NE_RY)


def _ne_rect(u0: float, u1: float, lat0: float, lat1: float) -> sg.Polygon:
    return sg.Polygon([_ne_pt(u0, lat0), _ne_pt(u1, lat0), _ne_pt(u1, lat1), _ne_pt(u0, lat1)])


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
        if not isinstance(poly, sg.Polygon) or poly.area < 0.04:
            continue
        if len(poly.interiors) == 0:
            pts = [(float(x), float(y)) for x, y in list(poly.exterior.coords)[:-1]]
            if len(pts) >= 3:
                root.prism(pts, z0, z1, mat)
        else:
            minx, miny, maxx, maxy = poly.bounds
            nx = max(2, int((maxx - minx) // 28.0) + 1)
            ny = max(2, int((maxy - miny) // 28.0) + 1)
            dx, dy = (maxx - minx) / nx, (maxy - miny) / ny
            for ix in range(nx):
                for iy in range(ny):
                    cell = poly.intersection(sg.box(minx + ix * dx, miny + iy * dy, minx + (ix + 1) * dx, miny + (iy + 1) * dy))
                    sub_polys = [cell] if isinstance(cell, sg.Polygon) else [g for g in getattr(cell, "geoms", []) if isinstance(g, sg.Polygon)]
                    for sp in sub_polys:
                        if sp.area < 0.04:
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
                                        if isinstance(g2, sg.Polygon) and len(g2.interiors) == 0 and g2.area >= 0.03:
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
    if seg_len < bay_w * 0.85 or z_top - z_bot < floor_h * 0.7:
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
    line = sg.LineString([p0, p1]).intersection(sg.box(-1998.5, 7000.42, -1000.55, 7998.5))
    if line.is_empty or not isinstance(line, sg.LineString):
        return
    (ax, ay), (bx, by) = line.coords[0], line.coords[-1]
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 1.2:
        return
    ux, uy = dx / L, dy / L
    yaw = math.atan2(dy, dx) - 0.5 * pi
    nb = max(1, int(L // 2.6))
    step = L / nb
    for bi in range(nb + 1):
        px, py = ax + ux * (bi * step), ay + uy * (bi * step)
        sc = root.child((px, py, z0), yaw)
        sc.box((0.0, 0.0, 0.032), (0.28, 0.18, 0.064), fence_base)
        sc.box((0.0, 0.0, 0.50), (0.072, 0.072, 0.90), fence_white)
        if bi < nb:
            qx, qy = ax + ux * ((bi + 1) * step), ay + uy * ((bi + 1) * step)
            root.beam((px, py, z0 + 0.92), (qx, qy, z0 + 0.92), 0.046, 0.046, fence_white)
            root.beam((px, py, z0 + 0.20), (qx, qy, z0 + 0.20), 0.038, 0.038, fence_white)
            for pk in (1, 2, 3, 4, 5):
                vp = pk / 6.0
                root.cylinder(
                    (px + (qx - px) * vp, py + (qy - py) * vp, z0 + 0.20),
                    (px + (qx - px) * vp, py + (qy - py) * vp, z0 + 0.92),
                    0.018, fence_white, segments=6,
                )


def _paint_strip(root, x0: float, y0: float, x1: float, y1: float, w: float, z: float, mat: int) -> None:
    line = sg.LineString([(x0, y0), (x1, y1)]).intersection(sg.box(-1999.0, 7000.18, -1000.15, 7999.0))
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


def _paint_arrow_straight(root, cx: float, cy: float, heading_deg: float, z: float, mat: int, turn: int = 0) -> None:
    rad = math.radians(heading_deg)
    fx, fy = math.sin(rad), math.cos(rad)
    rx, ry = fy, -fx
    _paint_strip(root, cx - fx * 2.2, cy - fy * 2.2, cx + fx * 0.8, cy + fy * 0.8, 0.22, z, mat)
    tip = (cx + fx * 2.4, cy + fy * 2.4, z)
    bl = (cx + fx * 0.7 - rx * 0.55, cy + fy * 0.7 - ry * 0.55, z)
    br = (cx + fx * 0.7 + rx * 0.55, cy + fy * 0.7 + ry * 0.55, z)
    root.mesh([tip, br, bl], [(0, 1, 2)], mat)
    if turn != 0:
        sgn = float(turn)
        _paint_strip(root, cx, cy, cx + rx * (0.95 * sgn) + fx * 0.35, cy + ry * (0.95 * sgn) + fy * 0.35, 0.20, z, mat)
        tt = (cx + rx * (1.55 * sgn) + fx * 0.55, cy + ry * (1.55 * sgn) + fy * 0.55, z)
        t1 = (cx + rx * (0.88 * sgn) + fx * 0.85, cy + ry * (0.88 * sgn) + fy * 0.85, z)
        t2 = (cx + rx * (0.88 * sgn) - fx * 0.05, cy + ry * (0.88 * sgn) - fy * 0.05, z)
        root.mesh([tt, t2, t1] if sgn > 0 else [tt, t1, t2], [(0, 1, 2)], mat)


def _ne_green_islands():
    """Raised granite-curbed main-aux green divider belts along `太阳宫中路` NE section (`BD_010 C09-NE-F/R`)."""
    se_belt = _ne_rect(3.0, _U_END_E_AUX, 7.50, 9.80)
    nw_belt_a = _ne_rect(3.5, _U_OPEN_0, -9.75, -7.50)
    nw_belt_b = _ne_rect(_U_OPEN_1, _U_END_SW_MAIN, -9.75, -7.50)
    return se_belt, so.unary_union([nw_belt_a, nw_belt_b])


def _road_geometries():
    """4-carriageway `太阳宫中路` (SW seam + NE `BD_010 C09-NE` cross-section to last evidenced stations) + `太阳宫北街`."""
    # 1. SW approach (`Y = 7000` seam -> `太阳宫北街` intersection)
    sw_ne_main = _lane_poly([
        _seam_pt_7000(-1111.269, 35.89, -10.0),
        (-1111.269, 7000.00),
        _seam_pt_7000(-1111.269, 35.89, +14.0),
        (-1079.72, 7043.59),
        _ne_pt(4.0, 4.10),
    ], 11.04)

    sw_sw_main = _lane_poly([
        _ne_pt(4.0, -4.10),
        (-1087.07, 7051.79),
        _seam_pt_7000(-1124.427, 215.80, +14.0),
        (-1124.427, 7000.00),
        _seam_pt_7000(-1124.427, 215.80, -10.0),
    ], 10.36)

    sw_e_aux = _lane_poly([
        _seam_pt_7000(-1099.259, 35.46, -10.0),
        (-1099.259, 7000.00),
        _seam_pt_7000(-1099.259, 35.46, +14.0),
        (-1072.84, 7037.10),
        _ne_pt(4.0, 12.90),
    ], 7.20)

    sw_w_aux = _lane_poly([
        _ne_pt(4.5, -12.65),
        (-1092.68, 7061.15),
        _seam_pt_7000(-1136.382, 215.55, +14.0),
        (-1136.382, 7000.00),
        _seam_pt_7000(-1136.382, 215.55, -10.0),
    ], 6.40)

    # 2. NE corridor (`太阳宫北街` -> respective last evidenced cross-sections strictly west of `X = -1000.0`, `C09-NE-F/R`!)
    ne_main_eb = _ne_rect(-2.0, _U_END_NE_MAIN, 0.00, 7.50)   # 2 NE-bound motor lanes (`7.50 m`)
    ne_main_wb = _ne_rect(-2.0, _U_END_SW_MAIN, -7.50, 0.00)  # 2 SW-bound motor lanes (`7.50 m`)
    ne_e_aux = _ne_rect(0.0, _U_END_E_AUX, 9.80, 16.00)       # Independent SE aux road (`6.20 m`)
    ne_w_aux = _ne_rect(0.0, _U_END_W_AUX, -15.55, -9.75)     # Independent NW aux road (`5.80 m`)

    # Signalized street-corner opening asphalt throat (`街角开口`, `u in [67.0, 79.5]`, `C09-NE-F` left-center)
    nw_corner_opening = _ne_rect(_U_OPEN_0, _U_OPEN_1, -18.20, -7.40)

    # SE `太阳宫公园` surface parking lot & driveway connection (`C09-NE-F` right!)
    park_lot_asphalt = so.unary_union([
        _ne_rect(55.0, 62.5, 15.80, 18.80),   # Park lot driveway entrance off `tyg-e-aux`
        _ne_rect(54.0, 92.0, 18.20, 25.00),   # Surface parking bays behind park hedge
    ])

    # 3. `太阳宫北街` main 4-lane carriageway + NE-side outer service lanes (`C09-HK-F/R`)
    tyg_north_st = _lane_poly([
        (-1026.50, 7000.00),
        (-1072.84, 7037.10),
        (-1079.72, 7043.59),
        (-1087.07, 7051.79),
        (-1092.68, 7061.15),
        (-1182.43, 7211.20),
        (-1199.95, 7238.93),
    ], 15.8)

    nw_arm_service = _lane_poly([(-1090.5, 7076.5), (-1171.2, 7211.5)], 4.8)
    se_arm_service = _lane_poly([(-1056.2, 7035.2), (-1014.5, 7001.8)], 4.8)

    corner_fillets = so.unary_union([
        sg.Polygon([(-1080.5, 7025.8), (-1062.0, 7026.5), (-1072.84, 7037.10)]),
        sg.Polygon([(-1062.0, 7031.5), (-1058.5, 7049.5), _ne_pt(3.0, 10.5), (-1072.84, 7037.10)]),
        sg.Polygon([(-1098.5, 7074.5), _ne_pt(3.5, -10.5), (-1092.68, 7061.15)]),
        sg.Polygon([(-1106.5, 7044.5), (-1104.5, 7066.0), (-1092.68, 7061.15)]),
    ])

    se_belt, nw_belts = _ne_green_islands()
    green_keepout = so.unary_union([se_belt, nw_belts])

    main_poly = (
        so.unary_union([sw_ne_main, sw_sw_main, ne_main_eb, ne_main_wb, tyg_north_st])
        .difference(green_keepout)
        .intersection(_CORE_CLIP)
    )
    aux_poly = (
        so.unary_union([
            sw_e_aux, sw_w_aux, ne_e_aux, ne_w_aux,
            nw_corner_opening, park_lot_asphalt,
            nw_arm_service, se_arm_service, corner_fillets,
        ])
        .difference(green_keepout)
        .intersection(_CORE_CLIP)
        .difference(main_poly)
    )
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
    island_brick = mat("IslandBrick", "#927260", rough=0.78)
    curb_stone = mat("CurbGranite", "#9c988f", rough=0.72)
    median_brick = mat("MedianBrick", "#7c655a", rough=0.78)
    park_turf = mat("ParkTurf", "#4a573b", rough=0.88)
    island_soil = mat("IslandSoil", "#455138", rough=0.90)

    white_line = mat("WhiteLine", "#e6e3da", rough=0.58, kind="paint")
    amber_line = mat("AmberLine", "#d9a22e", rough=0.58, kind="paint")
    fence_white = mat("GuardrailWhite", "#e8eaec", rough=0.34, metal=0.18, kind="paint")
    fence_base = mat("GuardrailBase", "#52555a", rough=0.76)
    pole_silver = mat("PoleSilver", "#b5bcc4", rough=0.36, metal=0.62, kind="metal")
    pole_dark = mat("PoleDark", "#333840", rough=0.48, metal=0.48, kind="metal")
    util_concrete = mat("UtilPoleGrey", "#888c90", rough=0.72)
    lamp_glow = mat("LampEmit", "#f4ecd6", rough=0.28, emit=0.70)
    sign_blue = mat("SignBlue", "#1b549c", rough=0.40, kind="paint")
    sign_green = mat("SignRoadGreen", "#1f6a42", rough=0.42, kind="paint")
    sign_white = mat("SignWhite", "#f2f4f6", rough=0.38, kind="paint", emit=0.18)
    sig_red = mat("SigRed", "#d63229", rough=0.32, emit=0.65)
    sig_grn = mat("SigGreen", "#2ebc66", rough=0.32, emit=0.65)
    drum_yel = mat("BarrierYellow", "#e2a922", rough=0.48, kind="paint")
    drum_red = mat("BarrierRed", "#c9382b", rough=0.48, kind="paint")
    cast_iron = mat("CastIron", "#464340", rough=0.60, metal=0.52, kind="metal")

    main_poly, aux_poly, road_union = _road_geometries()
    se_belt, nw_belts = _ne_green_islands()

    root.box((-1130.0, 7128.0, -0.20), (260.0, 256.0, 0.38), subgrade)

    _emit_shapely_prisms(root, main_poly, -0.05, 0.0, asphalt_main)
    _emit_shapely_prisms(root, aux_poly, -0.05, 0.0, asphalt_aux)

    # Raised granite-curbed main-aux green divider islands along NE `太阳宫中路` (`BD_010 C09-NE-F/R`)
    green_belts = so.unary_union([se_belt, nw_belts]).intersection(_CORE_CLIP)
    green_soil = so.unary_union([se_belt.buffer(-0.22), nw_belts.buffer(-0.22)]).intersection(_CORE_CLIP)
    _emit_shapely_prisms(root, green_belts, 0.0, _WALK_Z + 0.02, curb_stone)
    _emit_shapely_prisms(root, green_soil, _WALK_Z + 0.02, _WALK_Z + 0.05, island_soil)

    road_keepout = road_union.buffer(0.06)
    park_ne_poly = sg.Polygon([
        (-1058.0, 7048.0), (-1000.1, 7004.0), (-1000.1, 7152.0),
    ]).difference(road_keepout).difference(green_belts.buffer(0.02)).intersection(_CORE_CLIP)
    nw_brick_island = _lane_poly([(-1093.8, 7074.5), (-1174.5, 7209.5)], 1.9).difference(road_keepout).intersection(_CORE_CLIP)
    aprons = (
        sg.box(-1258.0, 7000.0, -1000.08, 7255.0)
        .difference(road_keepout)
        .difference(green_belts.buffer(0.02))
        .difference(park_ne_poly.buffer(0.02))
        .difference(nw_brick_island.buffer(0.02))
        .intersection(_CORE_CLIP)
    )

    _emit_shapely_prisms(root, park_ne_poly, 0.0, _WALK_Z + 0.04, park_turf)
    _emit_shapely_prisms(root, nw_brick_island, 0.0, _WALK_Z + 0.01, island_brick)
    _emit_shapely_prisms(root, aprons, 0.0, _WALK_Z, sidewalk_lt)

    for mx, my in ((-1102.0, 7014.0), (-1084.0, 7046.0), (-1062.0, 7070.0), (-1038.0, 7102.0), (-1116.0, 7098.0)):
        iron_cover(root, mx, my, cast_iron, asphalt_wear)
    crack_seals(
        root,
        [(-1108.0, 7006.0, -1096.0, 7022.0), (-1066.0, 7066.0, -1052.0, 7084.0), (-1106.0, 7082.0, -1124.0, 7112.0)],
        tar_seam,
        seed=91502,
    )

    # 4. Channelized Lane Markings, Stop Lines, Arrows & Crosswalks (`Z = 0.005 m`)
    z_mk = 0.005
    rad_av = math.radians(35.89)
    ux, uy = math.sin(rad_av), math.cos(rad_av)
    rx, ry = uy, -ux

    # 4a. SW approach (`Y = 7000` -> `太阳宫北街` stop line)
    sw_med0 = (-1117.95, 7000.0)
    sw_med1 = (sw_med0[0] + ux * 29.0, sw_med0[1] + uy * 29.0)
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
    sl_sw0 = (sw_med0[0] + ux * 29.5 + rx * 0.25, sw_med0[1] + uy * 29.5 + ry * 0.25)
    sl_sw1 = (sw_med0[0] + ux * 29.5 + rx * 5.45, sw_med0[1] + uy * 29.5 + ry * 5.45)
    _paint_strip(root, sl_sw0[0], sl_sw0[1], sl_sw1[0], sl_sw1[1], 0.42, z_mk, white_line)
    for lat_a, trn in ((1.05, -1), (2.75, 0), (4.55, 0)):
        _paint_arrow_straight(root, sw_med0[0] + ux * 22.0 + rx * lat_a, sw_med0[1] + uy * 22.0 + ry * lat_a, 35.89, z_mk, white_line, turn=trn)

    # 4b. NE corridor (`BD_010 C09-NE-F/R`: `主路各两股`, narrow brick-curbed white U-guardrail on double-amber lines, broken at `街角开口`!)
    for seg_u0, seg_u1 in ((0.0, _U_OPEN_0), (_U_OPEN_1, _U_END_NE_MAIN)):
        for s_m in (-0.18, +0.18):
            p0_a, p1_a = _ne_pt(seg_u0, s_m), _ne_pt(seg_u1, s_m)
            _paint_strip(root, p0_a[0], p0_a[1], p1_a[0], p1_a[1], 0.13, z_mk, amber_line)
        # Narrow brick-curb base beneath central white U-guardrail (`骑双黄线窄缘石白栏`, `C09-NE-F/R`!)
        brick_base = _ne_rect(seg_u0 + 0.3, seg_u1 - 0.3, -0.15, +0.15).intersection(_CORE_CLIP)
        _emit_shapely_prisms(root, brick_base, 0.0, 0.075, median_brick)
        _white_u_fence(root, fence_white, fence_base, _ne_pt(seg_u0 + 0.6, 0.0), _ne_pt(seg_u1 - 0.6, 0.0), z0=0.075)

    # Continue SW-bound double-amber edge from `_U_END_NE_MAIN` to `_U_END_SW_MAIN`
    for s_m in (-0.16, +0.02):
        p0_a, p1_a = _ne_pt(_U_END_NE_MAIN, s_m), _ne_pt(_U_END_SW_MAIN - 0.4, s_m)
        _paint_strip(root, p0_a[0], p0_a[1], p1_a[0], p1_a[1], 0.12, z_mk, amber_line)

    # NE-bound 2 motor lanes (`lat in [0.0, +7.50]`, single lane divider at `lat = +3.75 m`, curb edge line at `+7.32 m`)
    _paint_dashed(root, [_ne_pt(2.0, 3.75), _ne_pt(_U_OPEN_0 - 2.0, 3.75)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_dashed(root, [_ne_pt(_U_OPEN_1 + 2.0, 3.75), _ne_pt(_U_END_NE_MAIN - 1.5, 3.75)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_strip(root, *_ne_pt(3.2, 7.32), *_ne_pt(_U_END_NE_MAIN - 0.8, 7.32), 0.14, z_mk, white_line)

    # SW-bound 2 motor lanes (`lat in [-7.50, 0.0]`, single lane divider at `lat = -3.75 m`, solid near stop line)
    _paint_strip(root, *_ne_pt(0.2, -3.75), *_ne_pt(16.0, -3.75), 0.15, z_mk, white_line)
    _paint_dashed(root, [_ne_pt(16.0, -3.75), _ne_pt(_U_OPEN_0 - 2.5, -3.75)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_dashed(root, [_ne_pt(_U_OPEN_1 + 1.5, -3.75), _ne_pt(_U_END_SW_MAIN - 1.5, -3.75)], 4.0, 5.0, 0.15, z_mk, white_line)
    _paint_strip(root, *_ne_pt(3.6, -7.32), *_ne_pt(_U_OPEN_0 - 0.5, -7.32), 0.14, z_mk, white_line)
    _paint_strip(root, *_ne_pt(_U_OPEN_1 + 0.5, -7.32), *_ne_pt(_U_END_SW_MAIN - 0.8, -7.32), 0.14, z_mk, white_line)

    # Stop lines & directional arrows on SW-bound approach to `太阳宫北街` (`u = 0.0`) and at `街角开口` (`u = _U_OPEN_1`)
    _paint_strip(root, *_ne_pt(0.0, -0.30), *_ne_pt(0.0, -7.25), 0.42, z_mk, white_line)
    for lat_a, trn in ((-1.90, -1), (-5.55, 0)):
        ax_c, ay_c = _ne_pt(8.5, lat_a)
        _paint_arrow_straight(root, ax_c, ay_c, _NE_BRG + 180.0, z_mk, white_line, turn=trn)

    # Stop line & pedestrian zebra across the `街角开口` (`u = 67.0..79.5`, `C09-NE-F`!)
    _paint_strip(root, *_ne_pt(_U_OPEN_1 + 0.4, -0.35), *_ne_pt(_U_OPEN_1 + 0.4, -7.25), 0.38, z_mk, white_line)
    _paint_strip(root, *_ne_pt(_U_OPEN_0 - 0.6, 0.35), *_ne_pt(_U_OPEN_0 - 0.6, 7.25), 0.38, z_mk, white_line)
    for k_oz in range(-7, 8):
        p0_z = _ne_pt(_U_OPEN_0 + 2.2, k_oz * 0.96)
        p1_z = _ne_pt(_U_OPEN_0 + 5.4, k_oz * 0.96)
        _paint_strip(root, p0_z[0], p0_z[1], p1_z[0], p1_z[1], 0.44, z_mk, white_line)

    # Auxiliary road edge lines & SE `太阳宫公园` surface parking lot bay lines (`C09-NE-F` right!)
    _paint_strip(root, *_ne_pt(3.5, 10.02), *_ne_pt(_U_END_E_AUX - 1.0, 10.02), 0.12, z_mk, white_line)
    _paint_strip(root, *_ne_pt(4.0, -9.95), *_ne_pt(_U_OPEN_0 - 0.5, -9.95), 0.12, z_mk, white_line)
    _paint_strip(root, *_ne_pt(_U_OPEN_1 + 0.5, -9.95), *_ne_pt(_U_END_W_AUX - 1.0, -9.95), 0.12, z_mk, white_line)
    for u_pk in range(58, 91, 3):
        _paint_strip(root, *_ne_pt(float(u_pk), 19.2), *_ne_pt(float(u_pk), 24.4), 0.12, z_mk, white_line)
    _paint_strip(root, *_ne_pt(58.0, 24.4), *_ne_pt(90.0, 24.4), 0.14, z_mk, white_line)

    # 4c. 4-Arm Zebra Crosswalks across `太阳宫北街 × 太阳宫中路`
    for s_zb in (33.2, 61.2):
        zc_x, zc_y = sw_med0[0] + ux * s_zb, sw_med0[1] + uy * s_zb
        for k_z in range(-12, 14):
            lat_z = k_z * 0.95
            p0_z = (zc_x + rx * lat_z - ux * 1.9, zc_y + ry * lat_z - uy * 1.9)
            p1_z = (zc_x + rx * lat_z + ux * 1.9, zc_y + ry * lat_z + uy * 1.9)
            _paint_strip(root, p0_z[0], p0_z[1], p1_z[0], p1_z[1], 0.48, z_mk, white_line)
    jc_x, jc_y = sw_med0[0] + ux * 47.2, sw_med0[1] + uy * 47.2
    for lat_arm in (-13.2, +13.6):
        ac_x, ac_y = jc_x + rx * lat_arm, jc_y + ry * lat_arm
        for k_z in range(-8, 9):
            off_u = k_z * 1.05
            p0_z = (ac_x + ux * off_u - rx * 1.8, ac_y + uy * off_u - ry * 1.8)
            p1_z = (ac_x + ux * off_u + rx * 1.8, ac_y + uy * off_u + ry * 1.8)
            _paint_strip(root, p0_z[0], p0_z[1], p1_z[0], p1_z[1], 0.46, z_mk, white_line)

    # 4d. `太阳宫北街` NW & SE Arms Markings (`BD_008 C09-HK-F/R`)
    nw_u = (-0.5133, 0.8582)
    nw_sw = (-0.8582, -0.5133)
    nw_c0 = (-1092.68, 7061.15)
    nw_med_a = (nw_c0[0] + nw_u[0] * 13.5, nw_c0[1] + nw_u[1] * 13.5)
    nw_med_b = (nw_c0[0] + nw_u[0] * 155.0, nw_c0[1] + nw_u[1] * 155.0)
    for d_am in (-0.13, +0.13):
        _paint_strip(
            root,
            nw_med_a[0] + nw_sw[0] * d_am, nw_med_a[1] + nw_sw[1] * d_am,
            nw_med_b[0] + nw_sw[0] * d_am, nw_med_b[1] + nw_sw[1] * d_am,
            0.12, z_mk, amber_line,
        )
    for lat_nw_l in (-3.6, +3.6):
        _paint_dashed(
            root,
            [
                (nw_c0[0] + nw_u[0] * 26.0 + nw_sw[0] * lat_nw_l, nw_c0[1] + nw_u[1] * 26.0 + nw_sw[1] * lat_nw_l),
                (nw_c0[0] + nw_u[0] * 150.0 + nw_sw[0] * lat_nw_l, nw_c0[1] + nw_u[1] * 150.0 + nw_sw[1] * lat_nw_l),
            ],
            3.8, 4.6, 0.14, z_mk, white_line,
        )
    _paint_strip(
        root,
        nw_c0[0] + nw_u[0] * 13.2 + nw_sw[0] * (-7.2), nw_c0[1] + nw_u[1] * 13.2 + nw_sw[1] * (-7.2),
        nw_c0[0] + nw_u[0] * 13.2, nw_c0[1] + nw_u[1] * 13.2,
        0.40, z_mk, white_line,
    )
    for lat_arr, trn in ((-1.8, -1), (-5.2, 0)):
        _paint_arrow_straight(
            root,
            nw_c0[0] + nw_u[0] * 21.0 + nw_sw[0] * lat_arr,
            nw_c0[1] + nw_u[1] * 21.0 + nw_sw[1] * lat_arr,
            149.11, z_mk, white_line, turn=trn,
        )

    se_u = (0.7807, -0.6250)
    se_ne = (0.6250, 0.7807)
    se_c0 = (-1072.84, 7037.10)
    se_med_a = (se_c0[0] + se_u[0] * 11.2, se_c0[1] + se_u[1] * 11.2)
    se_med_b = (se_c0[0] + se_u[0] * 55.0, se_c0[1] + se_u[1] * 55.0)
    for d_am in (-0.13, +0.13):
        _paint_strip(
            root,
            se_med_a[0] + se_ne[0] * d_am, se_med_a[1] + se_ne[1] * d_am,
            se_med_b[0] + se_ne[0] * d_am, se_med_b[1] + se_ne[1] * d_am,
            0.12, z_mk, amber_line,
        )
    _paint_strip(
        root,
        se_c0[0] + se_u[0] * 10.8, se_c0[1] + se_u[1] * 10.8,
        se_c0[0] + se_u[0] * 10.8 + se_ne[0] * 7.2, se_c0[1] + se_u[1] * 10.8 + se_ne[1] * 7.2,
        0.40, z_mk, white_line,
    )
    for lat_arr, trn in ((1.8, -1), (5.2, +1)):
        _paint_arrow_straight(
            root,
            se_c0[0] + se_u[0] * 18.5 + se_ne[0] * lat_arr,
            se_c0[1] + se_u[1] * 18.5 + se_ne[1] * lat_arr,
            308.67, z_mk, white_line, turn=trn,
        )

    # 5. Guardrails on SW Approach (`C09-BY`) & `太阳宫北街` (`C09-HK`)
    _white_u_fence(root, fence_white, fence_base, (-1117.65, 7000.45), sw_med1, z0=0.0)
    se_sw_0 = (-1111.269 + ux * 1.2 + rx * 5.75, 7000.0 + uy * 1.2 + ry * 5.75)
    se_sw_1 = (-1111.269 + ux * 28.0 + rx * 5.75, 7000.0 + uy * 28.0 + ry * 5.75)
    _white_u_fence(root, fence_white, fence_base, se_sw_0, se_sw_1, z0=_WALK_Z)
    nw_sw_0 = (-1124.427 + ux * 1.0 - rx * 5.85, 7000.0 + uy * 1.0 - ry * 5.85)
    nw_sw_1 = (-1124.427 + ux * 27.5 - rx * 5.85, 7000.0 + uy * 27.5 - ry * 5.85)
    _white_u_fence(root, fence_white, fence_base, nw_sw_0, nw_sw_1, z0=_WALK_Z)

    _white_u_fence(root, fence_white, fence_base, (nw_c0[0] + nw_u[0] * 14.0, nw_c0[1] + nw_u[1] * 14.0), nw_med_b, z0=0.0)
    _white_u_fence(root, fence_white, fence_base, (se_c0[0] + se_u[0] * 11.6, se_c0[1] + se_u[1] * 11.6), se_med_b, z0=0.0)

    # Blue `靠右行驶` circular signs at all 4 intersection bullnoses + the `C09-NE` `街角开口` median bullnoses!
    for nose_pt, yaw_s in (
        (sw_med1, math.radians(-36.0)),
        (_ne_pt(0.2, 0.0), math.radians(144.0)),
        (_ne_pt(_U_OPEN_0 - 0.3, 0.0), math.radians(-35.4)),
        (_ne_pt(_U_OPEN_1 + 0.3, 0.0), math.radians(144.6)),
        ((nw_c0[0] + nw_u[0] * 13.4, nw_c0[1] + nw_u[1] * 13.4), math.radians(-121.0)),
        ((se_c0[0] + se_u[0] * 11.0, se_c0[1] + se_u[1] * 11.0), math.radians(59.0)),
    ):
        n_sc = root.child((nose_pt[0], nose_pt[1], 0.0), yaw_s)
        n_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.85), 0.045, pole_silver, segments=8)
        n_sc.box((0.0, 0.0, 1.62), (0.58, 0.08, 0.58), sign_blue)
        n_sc.box((0.0, 0.0, 1.62), (0.34, 0.10, 0.10), sign_white)

    # Yellow-and-red water-filled barrier drums (`防撞水马桶`, `C09-NE-F` left at `街角开口` NW nose!)
    for d_idx, (du, dlat) in enumerate(((_U_OPEN_0 - 0.5, -9.35), (_U_OPEN_0 + 0.6, -15.85), (_U_OPEN_1 - 0.4, -15.85))):
        dx_b, dy_b = _ne_pt(du, dlat)
        d_sc = root.child((dx_b, dy_b, _WALK_Z if d_idx == 0 else 0.0))
        d_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.82), 0.28, drum_yel if d_idx % 2 == 0 else drum_red, segments=10)
        d_sc.cylinder((0.0, 0.0, 0.28), (0.0, 0.0, 0.54), 0.288, drum_red if d_idx % 2 == 0 else drum_yel, segments=10)

    # 6. Signalized Intersection Mast Arms + NE `街角开口` Signal Mast & Utility Pole (`BD_010 C09-NE-F`)
    def add_signal_mast(px: float, py: float, yaw_deg: float, arm_len: float, with_road_sign: bool = False, dark_frame: bool = False) -> None:
        pm = pole_dark if dark_frame else pole_silver
        s_sc = root.child((px, py, _WALK_Z), math.radians(yaw_deg))
        s_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.7), 0.14, pm, segments=10)
        s_sc.beam((0.0, 0.0, 6.25), (arm_len, 0.0, 6.25), 0.12, 0.14, pm)
        for u_s in (0.46, 0.78):
            hx = arm_len * u_s
            s_sc.box((hx, 0.0, 6.20), (0.92, 0.26, 0.36), pole_dark)
            s_sc.box((hx - 0.24, -0.14, 6.20), (0.16, 0.06, 0.16), sig_red)
            s_sc.box((hx + 0.24, -0.14, 6.20), (0.16, 0.06, 0.16), sig_grn)
        if with_road_sign:
            s_sc.box((arm_len * 0.30, -0.12, 6.22), (1.85, 0.08, 0.68), sign_white if dark_frame else sign_blue)
            s_sc.box((arm_len * 0.30, -0.14, 6.22), (1.45, 0.08, 0.16), pole_dark if dark_frame else sign_white)

    add_signal_mast(-1082.8, 7025.8, 144.0, 9.2, with_road_sign=True)
    add_signal_mast(-1096.2, 7066.5, -36.0, 9.2, with_road_sign=True)
    add_signal_mast(-1094.2, 7075.2, -149.0, 8.2, with_road_sign=True, dark_frame=True)
    add_signal_mast(-1061.2, 7047.5, -126.0, 7.8, with_road_sign=False)
    add_signal_mast(-1109.5, 7042.0, 54.0, 7.8, with_road_sign=False)

    # NE `街角开口` silver cantilever signal mast & tall grey concrete utility pole (`C09-NE-F` center-left!)
    om_x, om_y = _ne_pt(_U_OPEN_0 - 1.2, -8.62)
    add_signal_mast(om_x, om_y, -35.4, 8.2, with_road_sign=False)
    om2_x, om2_y = _ne_pt(_U_OPEN_0 - 1.2, 8.65)
    add_signal_mast(om2_x, om2_y, 144.6, 8.2, with_road_sign=False)
    up_x, up_y = _ne_pt(_U_OPEN_0 - 2.6, -15.95)
    root.cylinder((up_x, up_y, _WALK_Z), (up_x, up_y, 9.6), 0.17, util_concrete, segments=10, r2=0.12)

    # Green `太阳宫北街` municipal road-name sign on NW outer sidewalk (`C09-HK-F` left)
    rn_sc = root.child((-1096.8, 7086.5, _WALK_Z), math.radians(-149.0))
    rn_sc.cylinder((-0.65, 0.0, 0.0), (-0.65, 0.0, 2.55), 0.045, pole_silver, segments=8)
    rn_sc.cylinder((0.65, 0.0, 0.0), (0.65, 0.0, 2.55), 0.045, pole_silver, segments=8)
    rn_sc.box((0.0, 0.0, 2.25), (1.65, 0.08, 0.52), sign_green)
    rn_sc.box((0.0, -0.05, 2.25), (1.35, 0.04, 0.14), sign_white)

    # 7. Symmetric White Twin-Arm Streetlamps inside Bilateral Main-Aux Green Divider Belts (`绿带双挑灯`, `C09-NE-F/R`!)
    ne_lamp_yaw = math.radians(54.59 - 90.0)
    for u_lp in (12.0, 36.0, 58.0, 88.0, 110.0):
        for lat_lp in (+8.65, -8.62):
            if lat_lp > 0 and u_lp > _U_END_E_AUX - 2.0:
                continue
            lx_l, ly_l = _ne_pt(u_lp, lat_lp)
            if _SAFE_OBJ_CLIP.contains(sg.Point(lx_l, ly_l)):
                p = root.child((lx_l, ly_l, _WALK_Z + 0.04), ne_lamp_yaw)
                p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.4), 0.12, fence_white, segments=10, r2=0.075)
                for sgn in (-1.0, 1.0):
                    p.beam((0.0, 0.0, 9.5), (sgn * 2.15, 0.0, 11.05), 0.055, 0.055, fence_white)
                    p.box((sgn * 2.25, 0.0, 11.02), (0.46, 0.18, 0.08), lamp_glow)

    # SW approach lamps
    lamp_yaw = math.radians(54.0 - 90.0)
    for s_l, lat_l in ((16.0, 5.75), (16.0, -16.5)):
        lx_l = -1111.269 + ux * s_l + rx * lat_l
        ly_l = 7000.0 + uy * s_l + ry * lat_l
        p = root.child((lx_l, ly_l, _WALK_Z), lamp_yaw)
        p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_silver, segments=10, r2=0.075)
        for sgn in (-1.0, 1.0):
            p.beam((0.0, 0.0, 9.6), (sgn * 2.1, 0.0, 11.0), 0.05, 0.05, pole_silver)
            p.box((sgn * 2.2, 0.0, 10.98), (0.44, 0.18, 0.08), lamp_glow)

    # `太阳宫北街` streetlamps
    st_lamp_yaw = math.radians(120.9 - 90.0)
    for s_nw_l in (28.0, 56.0, 84.0, 112.0):
        for lat_st in (-8.2, +10.2):
            px_l = nw_c0[0] + nw_u[0] * s_nw_l + nw_sw[0] * lat_st
            py_l = nw_c0[1] + nw_u[1] * s_nw_l + nw_sw[1] * lat_st
            if _SAFE_OBJ_CLIP.contains(sg.Point(px_l, py_l)):
                p = root.child((px_l, py_l, _WALK_Z), st_lamp_yaw)
                p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.4), 0.11, pole_silver, segments=10, r2=0.07)
                p.beam((0.0, 0.0, 8.9), (1.8 if lat_st < 0 else -1.8, 0.0, 9.8), 0.05, 0.05, pole_silver)

    # East Auxiliary Sidewalk Bus Stop Shelter (`u = 44.0, lat = +17.6 m`, well outside `tyg-e-aux` SE curb `+16.0 m`!)
    bx_s, by_s = _ne_pt(44.0, 17.6)
    bus_sc = root.child((bx_s, by_s, _WALK_Z), math.radians(54.59))
    bus_sc.box((0.0, 0.0, 2.75), (8.4, 1.6, 0.16), pole_dark)
    for bx_p in (-3.6, 0.0, 3.6):
        bus_sc.cylinder((bx_p, 0.55, 0.0), (bx_p, 0.55, 2.70), 0.06, pole_dark, segments=8)
    bus_sc.box((0.0, 0.62, 1.45), (7.4, 0.12, 2.10), sign_blue)
    bus_sc.box((0.0, 0.62, 1.45), (6.8, 0.14, 1.65), sign_white)

    # SE `太阳宫公园` surface parking lot blue `P` post & entrance boom gate (`C09-NE-F` right!)
    pk_x, pk_y = _ne_pt(54.4, 17.6)
    pk_sc = root.child((pk_x, pk_y, _WALK_Z), math.radians(54.59))
    pk_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.50), 0.05, pole_silver, segments=8)
    pk_sc.box((0.0, 0.0, 2.25), (0.64, 0.08, 0.76), sign_blue)
    pk_sc.box((0.0, 0.0, 2.25), (0.42, 0.10, 0.42), sign_white)


def build_blocks(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.70, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TYGN_B_{name}", color, kind=kind, rough=rough, metal=metal)

    res_orange = mat("XinjiOrange", "#b96846", rough=0.67)
    res_ochre = mat("NorthOchre", "#b48a64", rough=0.68)
    res_cream = mat("ResCream", "#ded8cb", rough=0.66)
    res_trim = mat("ResTrim", "#efece4", rough=0.56)
    podium_grey = mat("CornerPodiumGrey", "#7a8088", rough=0.68)
    podium_lt = mat("CornerPodiumLt", "#969ba2", rough=0.66)

    wall_white = mat("SchoolWallWhite", "#ebe9e2", rough=0.64)
    wall_tile = mat("SchoolWallGreyTile", "#464b52", rough=0.70)
    sch_blue = mat("SchoolBluePanel", "#2c6cb0", rough=0.48)
    sch_white = mat("SchoolWhiteBand", "#f1f2f4", rough=0.52)
    school_brick = mat("SchoolRedBrick", "#9b4a3e", rough=0.70)
    school_roof = mat("SchoolPitchRoof", "#7b392c", rough=0.72)

    base_dark = mat("BaseGranite", "#2a2e35", rough=0.60)
    win_glass = mat("ResWindow", "#273e52", rough=0.10, metal=0.20, kind="facade_glass")
    shop_glass = mat("ShopGlass", "#2f4454", rough=0.12, metal=0.18, kind="facade_glass")
    park_stone = mat("ParkGateStone", "#c6beb0", rough=0.72)
    park_iron = mat("ParkFenceIron", "#2d3530", rough=0.48, metal=0.45, kind="metal")
    hoard_grn = mat("MetroHoardGreen", "#335229", rough=0.84, kind="leaf")
    mod_white = mat("ModularWhite", "#e8eaed", rough=0.54)
    roof_deck = mat("RoofConcrete", "#787a7e", rough=0.84)

    _, _, road_union = _road_geometries()
    bldg_keepout = road_union.buffer(2.6)

    def add_tower(cx: float, cy: float, wx: float, wy: float, z_top: float, yaw_deg: float, wall_m: int, acc_m: int) -> None:
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        hw, hd = 0.5 * wx, 0.5 * wy
        ring = [(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]]
        poly = sg.Polygon(ring).intersection(_SAFE_OBJ_CLIP).difference(bldg_keepout)
        if not isinstance(poly, sg.Polygon) or poly.area < 40.0:
            return
        poly = sg.polygon.orient(poly, sign=1.0)
        ring = list(poly.exterior.coords)[:-1]
        _extrude_poly(root, ring, _WALK_Z, 4.0, base_dark, None)
        _extrude_poly(root, ring, 4.0, z_top, wall_m, roof_deck)
        crown = poly.buffer(-1.4, join_style=2)
        if isinstance(crown, sg.Polygon) and not crown.is_empty:
            _extrude_poly(root, list(crown.exterior.coords)[:-1], z_top, z_top + 2.6, acc_m, roof_deck)
        closed = list(poly.exterior.coords)
        for i in range(len(ring)):
            _window_grid_on_seg(root, *closed[i], *closed[i + 1], 4.6, z_top - 0.8, 3.1, 3.8, 0.62, 0.64, 0.06, win_glass, res_trim)

    # 1. South Corner (`南转角浅灰退台商业裙房 + 橙白塔楼`, `BD_008 C09-HK-F/R`)
    pod_lower = sg.Polygon([
        (-1086.5, 7001.0), (-1052.0, 7001.0), (-1063.5, 7016.5), (-1077.5, 7023.0), (-1091.5, 7007.5),
    ]).intersection(_SAFE_OBJ_CLIP).difference(bldg_keepout)
    if isinstance(pod_lower, sg.Polygon) and pod_lower.area > 30.0:
        pod_lower = sg.polygon.orient(pod_lower, sign=1.0)
        ring_pl = list(pod_lower.exterior.coords)[:-1]
        _extrude_poly(root, ring_pl, _WALK_Z, 12.6, podium_grey, roof_deck)
        closed_pl = list(pod_lower.exterior.coords)
        for i in range(len(ring_pl)):
            _window_grid_on_seg(root, *closed_pl[i], *closed_pl[i + 1], 0.8, 11.8, 3.8, 3.6, 0.64, 0.66, 0.06, shop_glass, podium_lt)
        pod_step = pod_lower.buffer(-2.6, join_style=2)
        if isinstance(pod_step, sg.Polygon) and pod_step.area > 15.0:
            pod_step = sg.polygon.orient(pod_step, sign=1.0)
            ring_ps = list(pod_step.exterior.coords)[:-1]
            _extrude_poly(root, ring_ps, 12.6, 17.8, podium_lt, roof_deck)
            closed_ps = list(pod_step.exterior.coords)
            for i in range(len(ring_ps)):
                _window_grid_on_seg(root, *closed_ps[i], *closed_ps[i + 1], 13.0, 17.2, 3.8, 3.6, 0.62, 0.62, 0.06, shop_glass, res_trim)
    add_tower(-1059.0, 7004.5, 28.0, 16.0, 76.0, 39.0, res_orange, res_trim)

    # 2. West Quadrant (`SW of 太阳宫北街`, `太阳公元` high-rise residential skyline seen in `C09-NE-R` left & `BJ12_C15_01` left!)
    w_sc = root.child((-1132.0, 7024.0, _WALK_Z), math.radians(54.0 + 180.0))
    w_sc.box((0.0, 4.2, 1.45), (34.0, 0.36, 2.90), hoard_grn)
    w_sc.box((2.0, -3.6, 3.80), (24.0, 11.0, 7.60), mod_white)
    for wx_m in (-8, -2, 4, 10):
        _quad_v(w_sc, float(wx_m) + 3.0, 1.96, float(wx_m), 1.96, 0.6, 3.1, shop_glass)
        _quad_v(w_sc, float(wx_m) + 3.0, 1.96, float(wx_m), 1.96, 4.4, 6.8, shop_glass)
    add_tower(-1176.0, 7034.0, 38.0, 22.0, 68.0, 54.0, res_cream, res_trim)
    add_tower(-1164.0, 7086.0, 34.0, 20.0, 72.0, 39.0, res_orange, res_trim)
    add_tower(-1196.0, 7134.0, 36.0, 20.0, 76.0, 39.0, res_ochre, res_trim)
    add_tower(-1228.0, 7180.0, 34.0, 20.0, 72.0, 39.0, res_cream, res_trim)

    # 3. NW Quadrant (`人朝分实验学校` Campus — `BD_010 C09-NE-F/R` & `BD_008 C09-HK-R`!)
    # 3a. Grey-tile-capped white courtyard perimeter wall (`灰瓦压顶白院墙`) wrapping `太阳宫北街` NE edge -> `太阳宫中路` NW edge -> `街角开口`!
    def emit_courtyard_wall(pts: list[tuple[float, float]]) -> None:
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            L = math.hypot(bx - ax, by - ay)
            if L < 1.2:
                continue
            root.beam((ax, ay, _WALK_Z + 0.18), (bx, by, _WALK_Z + 0.18), 0.36, 0.36, base_dark)
            root.beam((ax, ay, _WALK_Z + 1.38), (bx, by, _WALK_Z + 1.38), 0.28, 2.10, wall_white)
            root.beam((ax, ay, _WALK_Z + 2.54), (bx, by, _WALK_Z + 2.54), 0.48, 0.24, wall_tile)
            np_w = max(1, int(L // 4.8))
            for k in range(np_w + 1):
                u_p = k / np_w
                px, py = ax + (bx - ax) * u_p, ay + (by - ay) * u_p
                root.box((px, py, _WALK_Z + 1.36), (0.42, 0.42, 2.42), wall_white)
                root.box((px, py, _WALK_Z + 2.62), (0.56, 0.56, 0.22), wall_tile)

    nw_u = (-0.5133, 0.8582)
    nw_sw = (-0.8582, -0.5133)
    st_wall_0 = (-1092.68 + nw_u[0] * 136.0 - nw_sw[0] * 17.6, 7061.15 + nw_u[1] * 136.0 - nw_sw[1] * 17.6)
    st_wall_1 = (-1092.68 + nw_u[0] * 22.0 - nw_sw[0] * 17.6, 7061.15 + nw_u[1] * 22.0 - nw_sw[1] * 17.6)
    emit_courtyard_wall([
        st_wall_0,
        st_wall_1,
        _ne_pt(10.0, -17.8),
        _ne_pt(_U_OPEN_0 - 2.4, -17.8),
        _ne_pt(_U_OPEN_0 - 0.8, -21.0),
        _ne_pt(_U_OPEN_0 - 0.8, -29.0),
    ])
    # Continuation wall north of `街角开口` up to east boundary (`C09-NE-F` far left!)
    emit_courtyard_wall([
        _ne_pt(_U_OPEN_1 + 2.0, -28.0),
        _ne_pt(_U_OPEN_1 + 2.0, -18.0),
        _ne_pt(_U_END_W_AUX - 4.0, -18.0),
    ])

    # 3b. 2-story blue-and-white street-side school building (`二层蓝白临街建筑东南外角`, `BD_010 C09-NE-F` left & `C09-NE-R` right!)
    bw_poly = sg.polygon.orient(_ne_rect(26.0, _U_OPEN_0 - 3.6, -27.2, -18.8).intersection(_SAFE_OBJ_CLIP), sign=1.0)
    bw_ring = list(bw_poly.exterior.coords)[:-1]
    _extrude_poly(root, bw_ring, _WALK_Z, 1.05, sch_white, None)
    _extrude_poly(root, bw_ring, 1.05, 4.45, sch_blue, None)
    _extrude_poly(root, bw_ring, 4.45, 5.25, sch_white, None)
    _extrude_poly(root, bw_ring, 5.25, 8.65, sch_blue, None)
    _extrude_poly(root, bw_ring, 8.65, 9.55, sch_white, roof_deck)
    bw_closed = list(bw_poly.exterior.coords)
    for i in range(len(bw_ring)):
        _window_grid_on_seg(root, *bw_closed[i], *bw_closed[i + 1], 1.30, 4.30, 3.0, 3.4, 0.72, 0.74, 0.06, shop_glass, sch_white)
        _window_grid_on_seg(root, *bw_closed[i], *bw_closed[i + 1], 5.45, 8.45, 3.0, 3.4, 0.72, 0.74, 0.06, shop_glass, sch_white)

    # 3c. 4-5F red-brick & white-trim pitched-roof `人朝分实验学校` campus wings (`红砖坡顶校舍`, visible in `BJ13_C15_01` & `BJ12_C15_01`!)
    def add_school_wing(cx: float, cy: float, wx: float, wy: float, z_eave: float, yaw_deg: float) -> None:
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        hw, hd = 0.5 * wx, 0.5 * wy
        ring = [(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]]
        poly = sg.Polygon(ring).intersection(_SAFE_OBJ_CLIP).difference(bldg_keepout)
        if not isinstance(poly, sg.Polygon) or poly.area < 30.0:
            return
        poly = sg.polygon.orient(poly, sign=1.0)
        ring = list(poly.exterior.coords)[:-1]
        _extrude_poly(root, ring, _WALK_Z, 1.2, res_trim, None)
        _extrude_poly(root, ring, 1.2, z_eave, school_brick, res_trim)
        roof_in = poly.buffer(-2.0, join_style=2)
        if isinstance(roof_in, sg.Polygon) and not roof_in.is_empty:
            _extrude_poly(root, list(roof_in.exterior.coords)[:-1], z_eave, z_eave + 2.4, school_roof, school_roof)
        closed = list(poly.exterior.coords)
        for i in range(len(ring)):
            _window_grid_on_seg(root, *closed[i], *closed[i + 1], 1.6, z_eave - 0.5, 3.5, 3.4, 0.65, 0.65, 0.06, win_glass, res_trim)

    p_sw1 = _ne_pt(38.0, -42.0)
    p_sw2 = _ne_pt(86.0, -40.0)
    p_sw3 = _ne_pt(116.0, -34.0)
    add_school_wing(p_sw1[0], p_sw1[1], 48.0, 15.5, 17.5, 54.59)
    add_school_wing(p_sw2[0], p_sw2[1], 46.0, 15.5, 17.5, 54.59)
    add_school_wing(p_sw3[0], p_sw3[1], 40.0, 15.0, 16.5, 54.59)
    add_school_wing(-1136.0, 7164.0, 52.0, 15.5, 17.5, 120.9)
    add_school_wing(-1168.0, 7212.0, 48.0, 15.5, 17.5, 120.9)

    # 4. SE Quadrant (`太阳宫公园` stone-pier iron fence & park pavilion/gatehouse behind parking lot, `C09-NE-F` right!)
    x0_p, y0_p = _ne_pt(8.0, 19.2)
    x1_p, y1_p = _ne_pt(52.0, 19.2)
    seg_p = math.hypot(x1_p - x0_p, y1_p - y0_p)
    np_p = max(2, int(seg_p // 5.5))
    for k in range(np_p):
        u0, u1 = k / np_p, (k + 1) / np_p
        px, py = x0_p + (x1_p - x0_p) * u0, y0_p + (y1_p - y0_p) * u0
        qx, qy = x0_p + (x1_p - x0_p) * u1, y0_p + (y1_p - y0_p) * u1
        root.box((px, py, _WALK_Z + 0.95), (0.55, 0.55, 1.90), park_stone)
        if k != 3:
            root.beam((px, py, _WALK_Z + 0.25), (qx, qy, _WALK_Z + 0.25), 0.30, 0.35, park_stone)
            root.beam((px, py, _WALK_Z + 1.65), (qx, qy, _WALK_Z + 1.65), 0.06, 0.06, park_iron)
            root.beam((px, py, _WALK_Z + 0.65), (qx, qy, _WALK_Z + 0.65), 0.05, 0.05, park_iron)
    gate_poly = sg.polygon.orient(_ne_rect(26.0, 36.0, 21.5, 28.5).intersection(_SAFE_OBJ_CLIP), sign=1.0)
    gate_ring = list(gate_poly.exterior.coords)[:-1]
    _extrude_poly(root, gate_ring, _WALK_Z + 0.04, 4.4, park_stone, roof_deck)
    gate_cl = list(gate_poly.exterior.coords)
    for i in range(len(gate_ring)):
        _window_grid_on_seg(root, *gate_cl[i], *gate_cl[i + 1], 0.9, 3.8, 2.8, 2.8, 0.55, 0.60, 0.05, shop_glass, res_trim)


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

    _, _, road_union = _road_geometries()
    road_clear = road_union.buffer(0.65)
    sidewalk_tree_keepout = road_union.buffer(1.45)

    # 1. Bilateral Main-Aux Green Divider Belts (`两侧乔灌木主辅分隔带`, `BD_010 C09-NE-F/R`!)
    # Note: `hedge_fringe` runs along local `+X` from `0` to `length`, centered on local `Y = 0`!
    ne_hedge_yaw = math.radians(54.59)
    for u_h0, h_len, h_lat, h_w, h_h, h_seed in (
        (4.5, 104.0, +8.65, 1.35, 0.72, 92310),     # SE green belt (`u = 4.5..108.5 m`)
        (5.0, 60.5, -8.62, 1.30, 0.72, 92311),      # NW green belt segment A (`u = 5.0..65.5 m`)
        (81.0, 50.0, -8.62, 1.30, 0.72, 92312),     # NW green belt segment B (`u = 81.0..131.0 m`)
        (64.0, 26.0, +17.10, 1.15, 0.78, 92315),    # SE park parking-lot outer hedge screen (`u = 64..90 m`)
    ):
        hx0, hy0 = _ne_pt(u_h0, h_lat)
        hz0 = _WALK_Z + (0.04 if abs(h_lat) < 12.0 else 0.0)
        h_sc = root.child((hx0, hy0, hz0), ne_hedge_yaw)
        h_sc.box((0.5 * h_len, 0.0, 0.45 * h_h), (h_len - 0.16, 0.80 * h_w, 0.86 * h_h), hedge_mats[0])
        hedge_fringe(h_sc, Random(h_seed), twig, hedge_mats, h_len, h_w, h_h)

    # Deciduous winter street trees inside the bilateral green divider belts (alternating cleanly with twin-arm lamps!)
    for idx_d, u_dt in enumerate((24.0, 47.0, 72.0, 96.0)):
        tx_se, ty_se = _ne_pt(u_dt, 8.65)
        if not road_clear.contains(sg.Point(tx_se, ty_se)) and tx_se <= -1004.5 and ty_se >= 7004.5:
            winter_street_tree(root.child((tx_se, ty_se, _WALK_Z + 0.05)), Random(92400 + idx_d), bark, twig, scale=0.86, fine_branches=True, trunk_sides=10)
    for idx_d, u_dt in enumerate((24.0, 47.0, 99.0, 120.0)):
        tx_nw, ty_nw = _ne_pt(u_dt, -8.62)
        if not road_clear.contains(sg.Point(tx_nw, ty_nw)) and tx_nw <= -1004.5 and ty_nw >= 7004.5:
            winter_street_tree(root.child((tx_nw, ty_nw, _WALK_Z + 0.05)), Random(92420 + idx_d), bark, twig, scale=0.86, fine_branches=True, trunk_sides=10)

    # 2. `太阳宫公园` Woodland Belt
    park_trees = [
        _ne_pt(16.0, 22.5), _ne_pt(24.0, 31.0), _ne_pt(42.0, 23.0),
        _ne_pt(50.0, 28.5), _ne_pt(66.0, 28.0), _ne_pt(78.0, 28.5),
        _ne_pt(88.0, 26.5), _ne_pt(95.0, 21.5), (-1018.0, 7038.0),
    ]
    for idx, (tx, ty) in enumerate(park_trees):
        if sidewalk_tree_keepout.contains(sg.Point(tx, ty)) or tx > -1004.5 or ty < 7004.5:
            continue
        if idx % 2 == 0:
            evergreen_cypress(root.child((tx, ty, _WALK_Z + 0.04)), Random(92100 + idx), bark, pine_mats, height=7.6 + (idx % 3) * 0.7, radius=1.7)
        else:
            winter_street_tree(root.child((tx, ty, _WALK_Z + 0.04)), Random(92150 + idx), bark, twig, scale=0.95, fine_branches=True, trunk_sides=10)

    # 3. Outer Sidewalk & School Courtyard Trees (`C09-NE-F/R` & `C09-HK-F`)
    nw_u, nw_sw = (-0.5133, 0.8582), (-0.8582, -0.5133)
    candidate_trees: list[tuple[float, float]] = [
        (-1095.5, 7011.0), (-1141.5, 7014.0),
    ]
    for u_tr in (16.0, 34.0, 52.0, 96.0, 118.0):
        candidate_trees.append(_ne_pt(u_tr, -16.7))   # NW outer sidewalk in front of white school wall
    for u_tr in (18.0, 38.0, 94.0):
        candidate_trees.append(_ne_pt(u_tr, 17.3))    # SE outer sidewalk along `太阳宫公园`
    for s_st in (24.0, 42.0, 60.0, 78.0, 96.0, 114.0):
        candidate_trees.append((-1092.68 + nw_u[0] * s_st + nw_sw[0] * 9.8, 7061.15 + nw_u[1] * s_st + nw_sw[1] * 9.8))
        candidate_trees.append((-1092.68 + nw_u[0] * s_st - nw_sw[0] * 15.4, 7061.15 + nw_u[1] * s_st - nw_sw[1] * 15.4))

    for idx, (tx, ty) in enumerate(candidate_trees):
        if sidewalk_tree_keepout.contains(sg.Point(tx, ty)) or tx > -1004.5 or ty < 7005.0:
            continue
        winter_street_tree(root.child((tx, ty, _WALK_Z)), Random(92200 + idx), bark, twig, scale=0.88, fine_branches=(idx < 14), trunk_sides=10)


def build_traffic(ir, root) -> None:
    """19 lane-aligned vehicles (`>= 15` baseline) — 0 collisions, 0 overlaps, clear of all cameras & paths!"""
    m = traffic_palette(ir, prefix="TYGN_T_")
    ne_sw_yaw = math.radians(90.0 - 35.89)
    ne_cor_yaw = math.radians(90.0 - _NE_BRG)
    sw_cor_yaw = ne_cor_yaw + pi
    se_st_yaw = math.radians(90.0 - 149.11)
    nw_st_yaw = math.radians(90.0 - 308.67)

    ux, uy = math.sin(math.radians(35.89)), math.cos(math.radians(35.89))
    rx, ry = uy, -ux
    nw_u, nw_sw = (-0.5133, 0.8582), (-0.8582, -0.5133)
    se_u, se_ne = (0.7807, -0.6250), (0.6250, 0.7807)

    # 1. `太阳宫中路` NE-bound main & east aux vehicles (`path-1` ends at `u = 42.15, lat = +5.44`, `BJ13_C15_01` at `u=11.8, lat=+4.58`, `BJ11_C15_04` at `u=34.4, lat=+5.44`)
    for u_ne, lat_ne, col_k, is_suv in (
        (36.0, 1.95, "pearl", False),          # Inner NE lane (`3.5 m` NW of `path-1`)
        (60.0, 1.95, "charcoal_car", False),   # Inner NE lane approaching `街角开口`
        (86.0, 5.55, "silver_warm", True),     # Outer NE lane (`44 m` beyond `path-1` end!)
        (98.0, 1.95, "slate", False),          # Inner NE lane past `街角开口`
        (26.0, 12.90, "bone", False),          # Centered on `tyg-e-aux`
        (88.0, 12.90, "blue", False),          # Centered on `tyg-e-aux`
    ):
        vx, vy = _ne_pt(u_ne, lat_ne)
        car(root.child((vx, vy, 0.0), ne_cor_yaw), m, m[col_k], tall=is_suv)

    # Bus on `tyg-e-aux` at bus stop (`u = 45.0, lat = +12.90 m`, `3.1 m` clear of SE green belt & `4.7 m` clear of shelter!)
    bus_x, bus_y = _ne_pt(45.0, 12.90)
    bus(root.child((bus_x, bus_y, 0.0), ne_cor_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)

    # 2 parked cars inside SE `太阳宫公园` surface parking lot (`Z = 0.0` asphalt bays, `C09-NE-F` right!)
    park_bay_yaw = ne_cor_yaw - 0.5 * pi
    for u_pk, col_pk, suv_pk in ((65.5, "silver_warm", True), (74.5, "charcoal_car", False)):
        px_k, py_k = _ne_pt(u_pk, 21.8)
        car(root.child((px_k, py_k, 0.0), park_bay_yaw), m, m[col_pk], tall=suv_pk)

    # 2. `太阳宫中路` SW-bound vehicles (`BJ11_C15_03` is at `u = 24.4, lat = -5.26` looking SW — keep outer lane ahead clear!)
    # SW-approach car south of `太阳宫北街`
    sw0_x = -1124.427 + 22.5 * ux - 3.45 * rx
    sw0_y = 7000.0 + 22.5 * uy - 3.45 * ry
    car(root.child((sw0_x, sw0_y, 0.0), ne_sw_yaw + pi), m, m["charcoal_car"], tall=False)

    for u_sw, lat_sw, col_k, is_suv in (
        (10.0, -1.95, "pearl", False),         # Inner SW lane (`3.3 m` SE of `BJ11_C15_03` sightline)
        (44.0, -5.55, "slate", True),          # Outer SW lane (`20 m` behind `BJ11_C15_03`)
        (58.0, -1.95, "silver_warm", False),   # Inner SW lane waiting before `太阳宫北街`
        (92.0, -5.55, "pearl", False),         # Outer SW lane NE of `街角开口`
        (36.0, -12.65, "bone", False),         # Centered on `tyg-w-aux`
    ):
        vx, vy = _ne_pt(u_sw, lat_sw)
        car(root.child((vx, vy, 0.0), sw_cor_yaw), m, m[col_k], tall=is_suv)

    # 3. Pre-staged 3 aligned cars on `太阳宫北街` NW arm (`lat_sw_v = ±1.86`) + 1 car on SE arm
    for s_nw_v, lat_sw_v, yaw_v, col_v, suv_v in (
        (38.0, +1.86, se_st_yaw, "blue", False),
        (54.0, +1.86, se_st_yaw, "pearl", True),
        (46.0, -1.86, se_st_yaw + pi, "charcoal_car", False),
    ):
        vx = -1092.68 + nw_u[0] * s_nw_v + nw_sw[0] * lat_sw_v
        vy = 7061.15 + nw_u[1] * s_nw_v + nw_sw[1] * lat_sw_v
        car(root.child((vx, vy, 0.0), yaw_v), m, m[col_v], tall=suv_v)

    se_vx = -1072.84 + se_u[0] * 22.0 + se_ne[0] * 3.45
    se_vy = 7037.10 + se_u[1] * 22.0 + se_ne[1] * 3.45
    car(root.child((se_vx, se_vy, 0.0), nw_st_yaw), m, m["silver_warm"], tall=False)

    # 4. Cyclists on dedicated aux lanes & Pedestrians on sidewalks
    c1_x, c1_y = _ne_pt(18.0, 12.90)
    c2_x, c2_y = _ne_pt(22.0, -12.65)
    cycle(root.child((c1_x, c1_y, 0.0), ne_cor_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((c2_x, c2_y, 0.0), sw_cor_yaw), m, m["blue"], electric=False, rider=m["denim"], summer=False)

    p_ne1 = _ne_pt(28.0, -16.4)
    p_ne2 = _ne_pt(32.0, 17.0)
    for idx_p, (px, py, pyaw) in enumerate((
        (-1080.5, 7024.0, ne_sw_yaw),
        (-1096.5, 7070.5, sw_cor_yaw),
        (-1103.5, 7094.0, se_st_yaw),
        (p_ne1[0], p_ne1[1], ne_cor_yaw),
        (p_ne2[0], p_ne2[1], sw_cor_yaw),
    )):
        pedestrian(root.child((px, py, _WALK_Z), pyaw), m, m["ink" if idx_p % 2 == 0 else "clay"], m["denim"], index=idx_p, winter=True)


def build_context(ir, root) -> None:
    """80 m preview-only context with CCW-oriented window grids (`消除无窗白楼`) and NO fake branches inside `syq-ikea`."""
    ctx_asphalt = ir.mat("TYGN_C_Asphalt", "#4c4f55", rough=0.84, kind="asphalt")
    ctx_apron = ir.mat("TYGN_C_Apron", "#7a7770", rough=0.84)
    ctx_turf = ir.mat("TYGN_C_ParkTurf", "#48543a", rough=0.88)
    ctx_fence = ir.mat("TYGN_C_Fence", "#e6e8ea", rough=0.36, kind="paint")
    ctx_orange = ir.mat("TYGN_C_ResOrange", "#b96846", rough=0.68)
    ctx_ochre = ir.mat("TYGN_C_ResOchre", "#b48a64", rough=0.68)
    ctx_stone = ir.mat("TYGN_C_UnicomGrey", "#767b82", rough=0.70)
    ctx_trim = ir.mat("TYGN_C_Trim", "#efece4", rough=0.56)
    ctx_glass = ir.mat("TYGN_C_Glass", "#283e52", rough=0.14, metal=0.20, kind="facade_glass")
    ctx_roof = ir.mat("TYGN_C_Roof", "#787a7e", rough=0.85)

    def add_ctx_tower(cx: float, cy: float, wx: float, wy: float, zt: float, yaw_deg: float, wm: int) -> None:
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        hw, hd = 0.5 * wx, 0.5 * wy
        poly = sg.polygon.orient(
            sg.Polygon([(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]]),
            sign=1.0,
        )
        ring = list(poly.exterior.coords)[:-1]
        _extrude_poly(root, ring, _WALK_Z, zt, wm, ctx_roof)
        closed = list(poly.exterior.coords)
        for i in range(len(ring)):
            _window_grid_on_seg(root, *closed[i], *closed[i + 1], 3.8, zt - 1.0, 3.2, 4.0, 0.62, 0.64, 0.06, ctx_glass, ctx_trim)

    # 1. South Seam Preview (`Y in [6924.0, 6999.98]`) — fenestrated Unicom building + `新纪家园` towers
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

    unicom_poly = sg.polygon.orient(sg.Polygon([(-1112.0, 6961.0), (-1094.0, 6985.0), (-1083.0, 6977.0), (-1101.0, 6953.0)]), sign=1.0)
    unicom_ring = list(unicom_poly.exterior.coords)[:-1]
    _extrude_poly(root, unicom_ring, _WALK_Z, 12.6, ctx_stone, ctx_roof)
    closed_u = list(unicom_poly.exterior.coords)
    for i in range(4):
        _window_grid_on_seg(root, *closed_u[i], *closed_u[i + 1], 0.8, 11.8, 3.6, 3.8, 0.64, 0.66, 0.06, ctx_glass, ctx_trim)
    add_ctx_tower(-1069.0, 6964.0, 44.0, 20.0, 78.0, 0.0, ctx_orange)
    add_ctx_tower(-1096.0, 6936.0, 32.0, 24.0, 74.0, 0.0, ctx_orange)

    # 2. East Margin Horizon Ground & Distant Backdrop (`X in [-999.95, -924.0]`) — NO fake branches built inside `syq-ikea`!
    e_park = sg.box(-999.95, 6960.0, -924.0, 7250.0)
    _emit_shapely_prisms(root, e_park, 0.0, _WALK_Z, ctx_turf)
    add_ctx_tower(-966.0, 7226.0, 34.0, 20.0, 68.0, 54.0, ctx_orange)
    add_ctx_tower(-946.0, 7156.0, 34.0, 20.0, 64.0, 54.0, ctx_ochre)
