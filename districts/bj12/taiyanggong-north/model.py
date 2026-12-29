"""BJ12 C15 `taiyanggong-north` cell `[-2, 7]` (`[-2000, 7000, -1000, 8000]`, World ENU metres).

BJ12 revisions against `BD_008 C09-HK-F/R`, `BD_007 C09-BY-F/R` & `outputs/beijing_local/BJ12/taiyanggong-north/baseline.json`:
1. Resolves ALL 6 vehicle collisions (`baseline.json` -> `0 issues, 0 warnings` across 14 vehicles, preserving traffic density):
   - Realigns SW & NE bilateral main-aux white U-shaped guardrails onto the true physical main-aux divider islands
     (`+5.70 m` SE of `tyg-ne` and `-5.85 m` NW of `tyg-sw`), eliminating the 3 guardrail crossings at
     `(-1113.23, 7021.52)`, `(-1085.09, 7060.41)`, `(-1078.06, 7070.13)` (`BJ11_C15_03` & `BJ11_C15_04`).
   - Relocates the misplaced `tyg-e-aux` and `太阳宫北街` trees strictly onto sidewalks outside `road_union.buffer(1.45)`,
     eliminating the 2 trunk (`TYGN_G_Bark`) collisions at `(-1048.39, 7070.53)` and `(-1112.5, 7087.5)`.
   - Sets back the South Corner building footprint cleanly outside `太阳宫北街` SW sidewalk and aligns `太阳宫北街` vehicles
     with exact lane tangents, eliminating the `TYGN_B_BaseGranite` wall-base collision at `(-1056.0, 7023.5)`.
2. Incorporates `BD_008 C09-HK-F/R` transverse `太阳宫北街` evidence (also verified from new camera `BJ12_C15_01`):
   - Adds `太阳宫北街` NW & SE central white U-shaped guardrails riding double-amber centerlines with pre-crosswalk
     bullnose blue `靠右行驶` signs, NW-approach brick-paved main-aux divider island with dark-grey L-shaped signal mast
     & green `太阳宫北街` road sign, and SE-approach NW-bound left/straight-right arrows & green-hedge main-aux divider.
   - Replaces windowless/boxy placeholders with the real South-Corner 3-4F stepped light-grey stone commercial podium +
     orange-and-white `新纪家园 / 太阳公元` high-rise tower (`街角楼`) and the NW `人朝分实验学校` 4-5F red-brick & white-trim
     pitched-roof school complex (`远侧红砖校舍`), plus full fenestration on all `context` background towers (`消除无窗白楼`).
3. Preserves `Y = 7000.0` 4-carriageway seam (`tyg-ne`, `tyg-sw`, `tyg-e-aux`, `tyg-w-aux`) and continuous central main
   asphalt divided directionally by double-amber lines & central white U-shaped guardrail.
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
_SAFE_OBJ_CLIP = sg.box(-1998.0, 7000.6, -1001.2, 7998.0)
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
    line = sg.LineString([p0, p1]).intersection(sg.box(-1998.5, 7000.42, -1000.85, 7998.5))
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


def _road_geometries():
    """Divided 4-carriageway `太阳宫中路` + `太阳宫北街` (with `C09-HK-F/R` NE outer service bays) preserving all divider islands."""
    ne_main = _lane_poly([
        _seam_pt_7000(-1111.269, 35.89, -10.0),
        (-1111.269, 7000.00),
        _seam_pt_7000(-1111.269, 35.89, +14.0),
        (-1079.72, 7043.59),
        (-1016.10, 7132.73),
        (-1008.46, 7143.44),
        (-994.00, 7163.70),
    ], 11.04)

    sw_main = _lane_poly([
        (-996.00, 7180.50),
        (-1024.50, 7140.20),
        (-1087.07, 7051.79),
        _seam_pt_7000(-1124.427, 215.80, +14.0),
        (-1124.427, 7000.00),
        _seam_pt_7000(-1124.427, 215.80, -10.0),
    ], 10.36)

    e_aux = _lane_poly([
        _seam_pt_7000(-1099.259, 35.46, -10.0),
        (-1099.259, 7000.00),
        _seam_pt_7000(-1099.259, 35.46, +14.0),
        (-1072.84, 7037.10),
        (-1009.81, 7125.58),
        (-993.50, 7148.20),
    ], 7.20)

    w_aux = _lane_poly([
        (-1003.00, 7187.10),
        (-1046.23, 7126.42),
        (-1092.68, 7061.15),
        _seam_pt_7000(-1136.382, 215.55, +14.0),
        (-1136.382, 7000.00),
        _seam_pt_7000(-1136.382, 215.55, -10.0),
    ], 6.40)

    # `太阳宫北街` main 4-lane carriageway (`15.6 m` wide) + NE-side outer service lane separated by brick/hedge divider (`C09-HK-F/R`!)
    tyg_north_st = _lane_poly([
        (-1026.50, 7000.00),
        (-1072.84, 7037.10),
        (-1079.72, 7043.59),
        (-1087.07, 7051.79),
        (-1092.68, 7061.15),
        (-1182.43, 7211.20),
        (-1199.95, 7238.93),
    ], 15.8)

    # NE-side outer service/parking lane along `太阳宫北街` NW arm (`C09-HK-F` left!) & SE arm (`C09-HK-R` right!)
    nw_arm_service = _lane_poly([(-1090.5, 7076.5), (-1171.2, 7211.5)], 4.8)
    se_arm_service = _lane_poly([(-1056.2, 7035.2), (-1014.5, 7001.8)], 4.8)

    corner_fillets = so.unary_union([
        sg.Polygon([(-1080.5, 7025.8), (-1062.0, 7026.5), (-1072.84, 7037.10)]),
        sg.Polygon([(-1062.0, 7031.5), (-1058.5, 7049.5), (-1072.84, 7037.10)]),
        sg.Polygon([(-1098.5, 7074.5), (-1081.0, 7073.5), (-1092.68, 7061.15)]),
        sg.Polygon([(-1106.5, 7044.5), (-1104.5, 7066.0), (-1092.68, 7061.15)]),
    ])

    main_poly = so.unary_union([ne_main, sw_main, tyg_north_st]).intersection(_CORE_CLIP)
    aux_poly = so.unary_union([e_aux, w_aux, nw_arm_service, se_arm_service, corner_fillets]).intersection(_CORE_CLIP).difference(main_poly)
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
    sign_green = mat("SignRoadGreen", "#1f6a42", rough=0.42, kind="paint")
    sign_white = mat("SignWhite", "#f2f4f6", rough=0.38, kind="paint", emit=0.18)
    sig_red = mat("SigRed", "#d63229", rough=0.32, emit=0.65)
    sig_grn = mat("SigGreen", "#2ebc66", rough=0.32, emit=0.65)
    cast_iron = mat("CastIron", "#464340", rough=0.60, metal=0.52, kind="metal")

    main_poly, aux_poly, road_union = _road_geometries()

    root.box((-1130.0, 7128.0, -0.20), (256.0, 254.0, 0.38), subgrade)

    _emit_shapely_prisms(root, main_poly, -0.05, 0.0, asphalt_main)
    _emit_shapely_prisms(root, aux_poly, -0.05, 0.0, asphalt_aux)

    road_keepout = road_union.buffer(0.06)
    park_ne_poly = sg.Polygon([
        (-1058.0, 7048.0), (-1000.2, 7004.0), (-1000.2, 7142.0),
    ]).difference(road_keepout).intersection(_CORE_CLIP)
    # Brick-paved main-aux divider island on `太阳宫北街` NW arm (`C09-HK-F` left foreground!)
    nw_brick_island = _lane_poly([(-1093.8, 7074.5), (-1174.5, 7209.5)], 1.9).difference(road_keepout).intersection(_CORE_CLIP)
    aprons = (
        sg.box(-1256.0, 7000.0, -1000.1, 7254.0)
        .difference(road_keepout)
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

    # 4. Channelized Lane Markings, Stop Lines, Arrows & 4-Arm Zebra Crosswalks (`Z = 0.005 m`)
    z_mk = 0.005
    rad_av = math.radians(35.89)
    ux, uy = math.sin(rad_av), math.cos(rad_av)   # NE `(0.5862, 0.8101)`
    rx, ry = uy, -ux                               # SE `(0.8101, -0.5862)`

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

    ne_med0 = (sw_med0[0] + ux * 65.5, sw_med0[1] + uy * 65.5)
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
    sl_ne0 = (sw_med0[0] + ux * 65.0 - rx * 0.25, sw_med0[1] + uy * 65.0 - ry * 0.25)
    sl_ne1 = (sw_med0[0] + ux * 65.0 - rx * 5.15, sw_med0[1] + uy * 65.0 - ry * 5.15)
    _paint_strip(root, sl_ne0[0], sl_ne0[1], sl_ne1[0], sl_ne1[1], 0.42, z_mk, white_line)
    for lat_a, trn in ((-1.05, -1), (-2.65, 0), (-4.30, 0)):
        _paint_arrow_straight(root, sw_med0[0] + ux * 72.5 + rx * lat_a, sw_med0[1] + uy * 72.5 + ry * lat_a, 215.80, z_mk, white_line, turn=trn)

    # 4-Arm Zebra Crosswalks across `太阳宫北街 × 太阳宫中路`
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

    # `太阳宫北街` NW & SE Arms: Double-Amber Centerlines, Stop Lines & Approach Arrows (`BD_008 C09-HK-F/R`!)
    # NW arm unit vector (`(-1092.68, 7061.15) -> (-1182.43, 7211.20)`, bearing `329.11°` NW / `149.11°` SE)
    nw_u = (-0.5133, 0.8582)
    nw_sw = (-0.8582, -0.5133)  # SW normal (right side when facing SE)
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

    # SE arm unit vector (`(-1072.84, 7037.10) -> (-1026.50, 7000.00)`, bearing `128.67°` SE / `308.67°` NW)
    se_u = (0.7807, -0.6250)
    se_ne = (0.6250, 0.7807)  # NE normal (right side when facing NW)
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

    # 5. True-Island-Aligned White U-Shaped Guardrails (`太阳宫中路` + `太阳宫北街` `C09-HK-F/R`!)
    # 5a. `太阳宫中路` central guardrails
    _white_u_fence(root, fence_white, fence_base, (-1117.65, 7000.45), sw_med1, z0=0.0)
    _white_u_fence(root, fence_white, fence_base, ne_med0, (-1020.5, 7134.8), z0=0.0)
    # 5b. `太阳宫中路` SE main-aux guardrails strictly on the `+5.70 m` SE divider island (`> 2.2 m` clear of outer NE lane!)
    se_sw_0 = (-1111.269 + ux * 1.2 + rx * 5.75, 7000.0 + uy * 1.2 + ry * 5.75)
    se_sw_1 = (-1111.269 + ux * 28.0 + rx * 5.75, 7000.0 + uy * 28.0 + ry * 5.75)
    _white_u_fence(root, fence_white, fence_base, se_sw_0, se_sw_1, z0=_WALK_Z)
    se_ne_0 = (-1111.269 + ux * 68.0 + rx * 5.68, 7000.0 + uy * 68.0 + ry * 5.68)
    se_ne_1 = (-1111.269 + ux * 168.0 + rx * 5.68, 7000.0 + uy * 168.0 + ry * 5.68)
    _white_u_fence(root, fence_white, fence_base, se_ne_0, se_ne_1, z0=_WALK_Z)
    # 5c. `太阳宫中路` NW main-aux guardrails strictly on the `-5.85 m` NW divider island (`> 2.35 m` clear of outer SW lane!)
    nw_sw_0 = (-1124.427 + ux * 1.0 - rx * 5.85, 7000.0 + uy * 1.0 - ry * 5.85)
    nw_sw_1 = (-1124.427 + ux * 27.5 - rx * 5.85, 7000.0 + uy * 27.5 - ry * 5.85)
    _white_u_fence(root, fence_white, fence_base, nw_sw_0, nw_sw_1, z0=_WALK_Z)
    nw_ne_0 = (-1124.427 + ux * 68.5 - rx * 5.85, 7000.0 + uy * 68.5 - ry * 5.85)
    nw_ne_1 = (-1124.427 + ux * 162.0 - rx * 5.85, 7000.0 + uy * 162.0 - ry * 5.85)
    _white_u_fence(root, fence_white, fence_base, nw_ne_0, nw_ne_1, z0=_WALK_Z)

    # 5d. `太阳宫北街` NW & SE central white U-shaped guardrails (`BD_008 C09-HK-F` right & `C09-HK-R` left!)
    _white_u_fence(root, fence_white, fence_base, (nw_c0[0] + nw_u[0] * 14.0, nw_c0[1] + nw_u[1] * 14.0), nw_med_b, z0=0.0)
    _white_u_fence(root, fence_white, fence_base, (se_c0[0] + se_u[0] * 11.6, se_c0[1] + se_u[1] * 11.6), se_med_b, z0=0.0)

    # Blue `靠右行驶` circular signs at all 4 pre-crosswalk median guardrail bullnoses (`C09-BY-F/R` & `C09-HK-F/R`!)
    for nose_pt, yaw_s in (
        (sw_med1, math.radians(-36.0)),
        (ne_med0, math.radians(144.0)),
        ((nw_c0[0] + nw_u[0] * 13.4, nw_c0[1] + nw_u[1] * 13.4), math.radians(-121.0)),
        ((se_c0[0] + se_u[0] * 11.0, se_c0[1] + se_u[1] * 11.0), math.radians(59.0)),
    ):
        n_sc = root.child((nose_pt[0], nose_pt[1], 0.0), yaw_s)
        n_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.85), 0.045, pole_silver, segments=8)
        n_sc.box((0.0, 0.0, 1.62), (0.58, 0.08, 0.58), sign_blue)
        n_sc.box((0.0, 0.0, 1.62), (0.34, 0.10, 0.10), sign_white)

    # 6. Signalized Intersection Mast Arms (including dark-grey L-shaped signal mast on NW brick island nose `C09-HK-F`!)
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
    add_signal_mast(-1094.2, 7075.2, -149.0, 8.2, with_road_sign=True, dark_frame=True)  # `C09-HK-F` NW brick island L-signal!
    add_signal_mast(-1061.2, 7047.5, -126.0, 7.8, with_road_sign=False)
    add_signal_mast(-1109.5, 7042.0, 54.0, 7.8, with_road_sign=False)

    # Green `太阳宫北街` municipal road-name sign on NW outer sidewalk (`C09-HK-F` left!)
    rn_sc = root.child((-1096.8, 7086.5, _WALK_Z), math.radians(-149.0))
    rn_sc.cylinder((-0.65, 0.0, 0.0), (-0.65, 0.0, 2.55), 0.045, pole_silver, segments=8)
    rn_sc.cylinder((0.65, 0.0, 0.0), (0.65, 0.0, 2.55), 0.045, pole_silver, segments=8)
    rn_sc.box((0.0, 0.0, 2.25), (1.65, 0.08, 0.52), sign_green)
    rn_sc.box((0.0, -0.05, 2.25), (1.35, 0.04, 0.14), sign_white)

    # Dual Y-arm avenue streetlamps strictly on the divider islands (never on carriageways!)
    lamp_yaw = math.radians(54.0 - 90.0)
    for s_l, lat_l in ((16.0, 5.75), (16.0, -16.5), (76.0, 5.68), (104.0, 5.68), (132.0, 5.68), (82.0, -16.5), (112.0, -16.5)):
        lx_l = -1111.269 + ux * s_l + rx * lat_l
        ly_l = 7000.0 + uy * s_l + ry * lat_l
        if _SAFE_OBJ_CLIP.contains(sg.Point(lx_l, ly_l)):
            p = root.child((lx_l, ly_l, _WALK_Z), lamp_yaw)
            p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_silver, segments=10, r2=0.075)
            for sgn in (-1.0, 1.0):
                p.beam((0.0, 0.0, 9.6), (sgn * 2.1, 0.0, 11.0), 0.05, 0.05, pole_silver)
                p.box((sgn * 2.2, 0.0, 10.98), (0.44, 0.18, 0.08), lamp_glow)
    # `太阳宫北街` streetlamps on NE brick divider & SW sidewalk (`C09-HK-F/R` & `BJ12_C15_01`!)
    st_lamp_yaw = math.radians(120.9 - 90.0)
    for s_nw_l in (28.0, 56.0, 84.0, 112.0):
        for lat_st in (-8.2, +10.2):
            px_l = nw_c0[0] + nw_u[0] * s_nw_l + nw_sw[0] * lat_st
            py_l = nw_c0[1] + nw_u[1] * s_nw_l + nw_sw[1] * lat_st
            if _SAFE_OBJ_CLIP.contains(sg.Point(px_l, py_l)):
                p = root.child((px_l, py_l, _WALK_Z), st_lamp_yaw)
                p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.4), 0.11, pole_silver, segments=10, r2=0.07)
                p.beam((0.0, 0.0, 8.9), (1.8 if lat_st < 0 else -1.8, 0.0, 9.8), 0.05, 0.05, pole_silver)

    # East Auxiliary Sidewalk Bus Stop Shelter (`+14.8 m` SE of `tyg-ne`, well onto the SE sidewalk clear of `tyg-e-aux`!)
    bx_s = -1111.269 + ux * 102.0 + rx * 14.8
    by_s = 7000.0 + uy * 102.0 + ry * 14.8
    bus_sc = root.child((bx_s, by_s, _WALK_Z), math.radians(54.1))
    bus_sc.box((0.0, 0.0, 2.75), (8.4, 1.8, 0.16), pole_dark)
    for bx_p in (-3.6, 0.0, 3.6):
        bus_sc.cylinder((bx_p, 0.65, 0.0), (bx_p, 0.65, 2.70), 0.06, pole_dark, segments=8)
    bus_sc.box((0.0, 0.72, 1.45), (7.4, 0.12, 2.10), sign_blue)
    bus_sc.box((0.0, 0.72, 1.45), (6.8, 0.14, 1.65), sign_white)


def build_blocks(ir, root) -> None:
    def mat(name: str, color: str, rough: float = 0.70, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TYGN_B_{name}", color, kind=kind, rough=rough, metal=metal)

    res_orange = mat("XinjiOrange", "#b96846", rough=0.67)
    res_ochre = mat("NorthOchre", "#b48a64", rough=0.68)
    res_cream = mat("ResCream", "#ded8cb", rough=0.66)
    res_pearl = mat("ResPearl", "#cfd4d9", rough=0.65)
    res_trim = mat("ResTrim", "#efece4", rough=0.56)
    podium_grey = mat("CornerPodiumGrey", "#7a8088", rough=0.68)
    podium_lt = mat("CornerPodiumLt", "#969ba2", rough=0.66)
    school_brick = mat("SchoolRedBrick", "#9b4a3e", rough=0.70)
    school_roof = mat("SchoolPitchRoof", "#7b392c", rough=0.72)
    base_dark = mat("BaseGranite", "#2a2e35", rough=0.60)
    win_glass = mat("ResWindow", "#273e52", rough=0.10, metal=0.20, kind="facade_glass")
    shop_glass = mat("ShopGlass", "#2f4454", rough=0.12, metal=0.18, kind="facade_glass")
    shop_warm = mat("ShopWarm", "#dca962", rough=0.48)
    park_stone = mat("ParkGateStone", "#c6beb0", rough=0.72)
    park_iron = mat("ParkFenceIron", "#2d3530", rough=0.48, metal=0.45, kind="metal")
    hoard_grn = mat("MetroHoardGreen", "#335229", rough=0.84, kind="leaf")
    mod_white = mat("ModularWhite", "#e8eaed", rough=0.54)
    roof_deck = mat("RoofConcrete", "#787a7e", rough=0.84)

    _, _, road_union = _road_geometries()
    bldg_keepout = road_union.buffer(3.2)

    def add_tower(cx: float, cy: float, wx: float, wy: float, z_top: float, yaw_deg: float, wall_m: int, acc_m: int) -> None:
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        hw, hd = 0.5 * wx, 0.5 * wy
        ring = [(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]]
        poly = sg.Polygon(ring).intersection(_SAFE_OBJ_CLIP).difference(bldg_keepout)
        if not isinstance(poly, sg.Polygon) or poly.area < 40.0:
            return
        ring = list(poly.exterior.coords)[:-1]
        _extrude_poly(root, ring, _WALK_Z, 4.0, base_dark, None)
        _extrude_poly(root, ring, 4.0, z_top, wall_m, roof_deck)
        # White vertical corner frame bands & roof crown (`橙白相间高层塔楼`, `BD_008 C09-HK-F/R`!)
        crown = poly.buffer(-1.4, join_style=2)
        if isinstance(crown, sg.Polygon) and not crown.is_empty:
            _extrude_poly(root, list(crown.exterior.coords)[:-1], z_top, z_top + 2.6, acc_m, roof_deck)
        closed = ring + [ring[0]]
        for i in range(len(ring)):
            _window_grid_on_seg(root, *closed[i], *closed[i + 1], 4.6, z_top - 0.8, 3.1, 3.8, 0.62, 0.64, 0.06, win_glass, res_trim)

    # 1. South Corner (`南转角浅灰退台商业裙房 + 橙白塔楼`, `BD_008 C09-HK-F` right & `C09-HK-R` left!):
    #    Strictly SW of `太阳宫北街` SE arm & SE of `太阳宫中路` (`> 4 m` outside `road_union`, ZERO conflict with any car!)
    pod_lower = sg.Polygon([
        (-1086.5, 7001.0), (-1052.0, 7001.0), (-1063.5, 7016.5), (-1077.5, 7023.0), (-1091.5, 7007.5),
    ]).intersection(_SAFE_OBJ_CLIP).difference(bldg_keepout)
    if isinstance(pod_lower, sg.Polygon) and pod_lower.area > 30.0:
        ring_pl = list(pod_lower.exterior.coords)[:-1]
        _extrude_poly(root, ring_pl, _WALK_Z, 12.6, podium_grey, roof_deck)
        closed_pl = ring_pl + [ring_pl[0]]
        for i in range(len(ring_pl)):
            _window_grid_on_seg(root, *closed_pl[i], *closed_pl[i + 1], 0.8, 11.8, 3.8, 3.6, 0.64, 0.66, 0.06, shop_glass, podium_lt)
        pod_step = pod_lower.buffer(-2.6, join_style=2)
        if isinstance(pod_step, sg.Polygon) and pod_step.area > 15.0:
            ring_ps = list(pod_step.exterior.coords)[:-1]
            _extrude_poly(root, ring_ps, 12.6, 17.8, podium_lt, roof_deck)
            closed_ps = ring_ps + [ring_ps[0]]
            for i in range(len(ring_ps)):
                _window_grid_on_seg(root, *closed_ps[i], *closed_ps[i + 1], 13.0, 17.2, 3.8, 3.6, 0.62, 0.62, 0.06, shop_glass, res_trim)
    add_tower(-1059.0, 7004.5, 28.0, 16.0, 76.0, 39.0, res_orange, res_trim)

    # 2. West Quadrant (`SW of 太阳宫北街`, `NW of 太阳宫中路`)
    w_sc = root.child((-1132.0, 7024.0, _WALK_Z), math.radians(54.0 + 180.0))
    w_sc.box((0.0, 4.2, 1.45), (34.0, 0.36, 2.90), hoard_grn)
    w_sc.box((2.0, -3.6, 3.80), (24.0, 11.0, 7.60), mod_white)
    for wx_m in (-8, -2, 4, 10):
        _quad_v(w_sc, float(wx_m) + 3.0, 1.96, float(wx_m), 1.96, 0.6, 3.1, shop_glass)
        _quad_v(w_sc, float(wx_m) + 3.0, 1.96, float(wx_m), 1.96, 4.4, 6.8, shop_glass)
    add_tower(-1176.0, 7034.0, 38.0, 22.0, 68.0, 54.0, res_cream, res_trim)
    add_tower(-1164.0, 7086.0, 34.0, 20.0, 64.0, 31.0, res_cream, res_trim)

    # 3. North-West Quadrant (`太阳公元北区` stepped orange-and-white towers + 2F podium, `C09-HK-F` & `BJ12_C15_01` right!)
    nw_pod = [(-1096.0, 7085.0), (-1084.5, 7076.5), (-1042.0, 7135.0), (-1053.5, 7143.5)]
    _extrude_poly(root, nw_pod, _WALK_Z, 8.6, podium_grey, roof_deck)
    _window_grid_on_seg(root, -1084.5, 7076.5, -1042.0, 7135.0, 0.4, 4.0, 3.6, 4.5, 0.80, 0.82, 0.06, shop_warm, res_trim)
    _window_grid_on_seg(root, -1084.5, 7076.5, -1042.0, 7135.0, 4.6, 7.9, 3.2, 4.5, 0.72, 0.68, 0.06, shop_glass)

    add_tower(-1112.0, 7116.0, 34.0, 19.0, 78.0, 54.0, res_orange, res_trim)
    add_tower(-1088.0, 7150.0, 36.0, 20.0, 82.0, 54.0, res_ochre, res_trim)
    add_tower(-1062.0, 7186.0, 34.0, 20.0, 78.0, 54.0, res_orange, res_trim)

    # 4. Far NW `人朝分实验学校` Red-Brick & White-Trim School Campus (`远侧红砖校舍`, `BD_008 C09-HK-R` & `BJ12_C15_01` vista!)
    def add_school_wing(cx: float, cy: float, wx: float, wy: float, z_eave: float, yaw_deg: float) -> None:
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        hw, hd = 0.5 * wx, 0.5 * wy
        ring = [(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]]
        poly = sg.Polygon(ring).intersection(_SAFE_OBJ_CLIP).difference(bldg_keepout)
        if not isinstance(poly, sg.Polygon) or poly.area < 30.0:
            return
        ring = list(poly.exterior.coords)[:-1]
        _extrude_poly(root, ring, _WALK_Z, 1.2, res_trim, None)
        _extrude_poly(root, ring, 1.2, z_eave, school_brick, res_trim)
        # Pitched terracotta school roof ridge (`C09-HK-R` center-north!)
        roof_in = poly.buffer(-2.2, join_style=2)
        if isinstance(roof_in, sg.Polygon) and not roof_in.is_empty:
            _extrude_poly(root, list(roof_in.exterior.coords)[:-1], z_eave, z_eave + 2.4, school_roof, school_roof)
        closed = ring + [ring[0]]
        for i in range(len(ring)):
            _window_grid_on_seg(root, *closed[i], *closed[i + 1], 1.6, z_eave - 0.5, 3.5, 3.4, 0.65, 0.65, 0.06, win_glass, res_trim)

    add_school_wing(-1192.0, 7184.0, 56.0, 15.0, 16.5, 39.0)
    add_school_wing(-1152.0, 7208.0, 48.0, 15.0, 16.5, 129.0)
    add_school_wing(-1226.0, 7216.0, 52.0, 16.0, 18.0, 39.0)

    # 5. North-East Quadrant (`太阳宫公园` open parkland fence & stone gatehouse)
    x0_p, y0_p = -1054.0, 7051.0
    x1_p, y1_p = -1004.0, 7120.0
    seg_p = math.hypot(x1_p - x0_p, y1_p - y0_p)
    np_p = int(seg_p // 5.5)
    for k in range(np_p):
        u0, u1 = k / np_p, (k + 1) / np_p
        px, py = x0_p + (x1_p - x0_p) * u0, y0_p + (y1_p - y0_p) * u0
        qx, qy = x0_p + (x1_p - x0_p) * u1, y0_p + (y1_p - y0_p) * u1
        root.box((px, py, _WALK_Z + 0.95), (0.55, 0.55, 1.90), park_stone)
        if k != 5:
            root.beam((px, py, _WALK_Z + 0.25), (qx, qy, _WALK_Z + 0.25), 0.30, 0.35, park_stone)
            root.beam((px, py, _WALK_Z + 1.65), (qx, qy, _WALK_Z + 1.65), 0.06, 0.06, park_iron)
            root.beam((px, py, _WALK_Z + 0.65), (qx, qy, _WALK_Z + 0.65), 0.05, 0.05, park_iron)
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

    _, _, road_union = _road_geometries()
    tree_keepout = road_union.buffer(1.45)

    # 1. `太阳宫公园` Woodland Belt
    park_trees = [
        (-1046.0, 7054.0, True), (-1036.0, 7046.0, False), (-1035.0, 7066.0, True),
        (-1024.0, 7058.0, False), (-1022.0, 7088.0, True), (-1014.0, 7072.0, False),
        (-1012.0, 7098.0, True), (-1008.0, 7110.0, False), (-1018.0, 7038.0, True),
    ]
    for idx, (tx, ty, is_pine) in enumerate(park_trees):
        if tree_keepout.contains(sg.Point(tx, ty)) or not _SAFE_OBJ_CLIP.contains(sg.Point(tx, ty)):
            continue
        if is_pine:
            evergreen_cypress(root.child((tx, ty, _WALK_Z + 0.04)), Random(92100 + idx), bark, pine_mats, height=7.6 + (idx % 3) * 0.7, radius=1.7)
        else:
            winter_street_tree(root.child((tx, ty, _WALK_Z + 0.04)), Random(92150 + idx), bark, twig, scale=0.95, fine_branches=True, trunk_sides=10)

    # 2. Street Trees strictly on true sidewalks outside `road_union.buffer(1.45)` (ZERO trees in `tyg-e-aux` or `太阳宫北街`!)
    ux, uy = math.sin(math.radians(35.89)), math.cos(math.radians(35.89))
    rx, ry = uy, -ux
    nw_u, nw_sw = (-0.5133, 0.8582), (-0.8582, -0.5133)

    candidate_trees: list[tuple[float, float]] = [
        (-1095.5, 7011.0), (-1141.5, 7014.0),
    ]
    # SE sidewalk of `太阳宫中路` NE approach (`+14.6 m` SE of `tyg-ne` centerline -> `1.7 m` outside `tyg-e-aux` SE curb!)
    for s_tr in (68.0, 86.0, 116.0, 134.0):
        candidate_trees.append((-1111.269 + ux * s_tr + rx * 14.6, 7000.0 + uy * s_tr + ry * 14.6))
    # NW sidewalk of `太阳宫中路` NE approach (`-14.6 m` NW of `tyg-sw` centerline -> `1.8 m` outside `tyg-w-aux` NW curb!)
    for s_tr in (74.0, 92.0, 110.0, 128.0):
        candidate_trees.append((-1124.427 + ux * s_tr - rx * 14.6, 7000.0 + uy * s_tr - ry * 14.6))
    # `太阳宫北街` NW arm bilateral sidewalk trees (`+9.8 m` SW sidewalk & `-15.4 m` NE outer sidewalk, `C09-HK-F` & `BJ12_C15_01`!)
    for s_st in (24.0, 42.0, 60.0, 78.0, 96.0, 114.0):
        candidate_trees.append((-1092.68 + nw_u[0] * s_st + nw_sw[0] * 9.8, 7061.15 + nw_u[1] * s_st + nw_sw[1] * 9.8))
        candidate_trees.append((-1092.68 + nw_u[0] * s_st - nw_sw[0] * 15.4, 7061.15 + nw_u[1] * s_st - nw_sw[1] * 15.4))

    for idx, (tx, ty) in enumerate(candidate_trees):
        if tree_keepout.contains(sg.Point(tx, ty)) or tx > -1005.0 or ty < 7005.0:
            continue
        winter_street_tree(root.child((tx, ty, _WALK_Z)), Random(92200 + idx), bark, twig, scale=0.88, fine_branches=(idx < 14), trunk_sides=10)

    hedge_fringe(root.child((-1050.0, 7053.0, _WALK_Z + 0.04), math.radians(54.0)), Random(92300), twig, hedge_mats, 54.0, 1.5, 0.75)


def build_traffic(ir, root) -> None:
    """14 lane-aligned vehicles (`>= 12` baseline density) — 100% clear of guardrails, trees, walls, paths & cameras!"""
    m = traffic_palette(ir, prefix="TYGN_T_")
    ne_yaw = math.radians(90.0 - 35.89)
    sw_yaw = ne_yaw + pi
    se_st_yaw = math.radians(90.0 - 149.11)
    nw_st_yaw = math.radians(90.0 - 308.67)

    ux, uy = math.sin(math.radians(35.89)), math.cos(math.radians(35.89))
    rx, ry = uy, -ux
    nw_u, nw_sw = (-0.5133, 0.8582), (-0.8582, -0.5133)
    se_u, se_ne = (0.7807, -0.6250), (0.6250, 0.7807)

    # 1. `太阳宫中路` NE-bound vehicles (`lat_se = +3.45 m` is `2.23 m` clear of `+5.68 m` SE guardrail & `3.45 m` clear of `path-1`!)
    for s_ne, lat_se, col_k, is_suv in (
        (50.0, 3.45, "pearl", False),
        (88.0, 3.45, "charcoal_car", False),
        (108.0, 3.45, "silver_warm", True),
        (124.0, 0.00, "slate", False),        # North of `path-1` end (`s = 103.5 m`)!
        (82.0, 9.35, "bone", False),          # Centered on `tyg-e-aux` (`3.67 m` clear of guardrail, `5.25 m` clear of trees!)
    ):
        vx = -1111.269 + s_ne * ux + lat_se * rx
        vy = 7000.0 + s_ne * uy + lat_se * ry
        if vx <= -1004.0 and vy >= 7016.0:
            car(root.child((vx, vy, 0.0), ne_yaw), m, m[col_k], tall=is_suv)

    # Bus on `tyg-e-aux` near bus shelter (`s = 103.0, lat_se = +9.35 m`, `3.67 m` clear of SE guardrail & `5.45 m` clear of shelter!)
    bus_x = -1111.269 + 103.0 * ux + 9.35 * rx
    bus_y = 7000.0 + 103.0 * uy + 9.35 * ry
    bus(root.child((bus_x, bus_y, 0.0), ne_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)

    # 2. `太阳宫中路` SW-bound vehicles (`lat_nw = -3.45 m` is `2.40 m` clear of `-5.85 m` NW guardrail — fixes `BJ11_C15_03`!)
    for s_sw, lat_nw, col_k, is_suv in (
        (22.5, -3.45, "charcoal_car", False),
        (73.5, -3.45, "pearl", True),
        (86.5, -3.45, "slate", False),
        (102.0, -0.20, "silver_warm", False),  # North of `path-2` end (`s = 64.0 m`) and north of `BJ11_C15_03`!
        (80.0, -9.65, "bone", False),          # Centered on `tyg-w-aux` (`3.80 m` clear of NW guardrail!)
    ):
        vx = -1124.427 + s_sw * ux + lat_nw * rx
        vy = 7000.0 + s_sw * uy + lat_nw * ry
        if vx <= -1004.0 and vy >= 7016.0:
            car(root.child((vx, vy, 0.0), sw_yaw), m, m[col_k], tall=is_suv)

    # 3. `太阳宫北街` NW & SE Arm Vehicles (aligned strictly to `149.11°` / `308.67°` tangents, `> 3.2 m` from guardrails, trees & walls!)
    for s_nw_v, lat_sw_v, yaw_v, col_v, suv_v in (
        (38.0, +3.45, se_st_yaw, "blue", False),       # SE-bound lane on NW arm (`clear of BJ12_C15_01` at `s=21.8`)
        (54.0, +3.45, se_st_yaw, "pearl", True),
        (46.0, -3.45, se_st_yaw + pi, "charcoal_car", False),  # NW-bound lane on NW arm
    ):
        vx = -1092.68 + nw_u[0] * s_nw_v + nw_sw[0] * lat_sw_v
        vy = 7061.15 + nw_u[1] * s_nw_v + nw_sw[1] * lat_sw_v
        car(root.child((vx, vy, 0.0), yaw_v), m, m[col_v], tall=suv_v)

    # NW-bound sedan on `太阳宫北街` SE arm (`+3.45 m` NE of central guardrail, `> 12 m` away from South Corner podium!)
    se_vx = -1072.84 + se_u[0] * 22.0 + se_ne[0] * 3.45
    se_vy = 7037.10 + se_u[1] * 22.0 + se_ne[1] * 3.45
    car(root.child((se_vx, se_vy, 0.0), nw_st_yaw), m, m["silver_warm"], tall=False)

    # 4. Cyclists & Pedestrians
    cycle(root.child((-1058.5, 7062.0, 0.0), ne_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((-1101.0, 7073.0, 0.0), sw_yaw), m, m["blue"], electric=False, rider=m["denim"], summer=False)

    for idx_p, (px, py, pyaw) in enumerate((
        (-1080.5, 7024.0, ne_yaw),
        (-1061.5, 7049.5, ne_yaw),
        (-1096.5, 7070.5, sw_yaw),
        (-1103.5, 7094.0, se_st_yaw),
    )):
        pedestrian(root.child((px, py, _WALK_Z), pyaw), m, m["ink" if idx_p % 2 == 0 else "clay"], m["denim"], index=idx_p, winter=True)


def build_context(ir, root) -> None:
    """80 m preview-only context with full window grids & road-aligned articulation (`消除无窗白楼`)."""
    ctx_asphalt = ir.mat("TYGN_C_Asphalt", "#4c4f55", rough=0.84, kind="asphalt")
    ctx_apron = ir.mat("TYGN_C_Apron", "#7a7770", rough=0.84)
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
        ring = [(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]]
        _extrude_poly(root, ring, _WALK_Z, zt, wm, ctx_roof)
        closed = ring + [ring[0]]
        for i in range(4):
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

    unicom_ring = [(-1112.0, 6961.0), (-1094.0, 6985.0), (-1083.0, 6977.0), (-1101.0, 6953.0)]
    _extrude_poly(root, unicom_ring, _WALK_Z, 12.6, ctx_stone, ctx_roof)
    closed_u = unicom_ring + [unicom_ring[0]]
    for i in range(4):
        _window_grid_on_seg(root, *closed_u[i], *closed_u[i + 1], 0.8, 11.8, 3.6, 3.8, 0.64, 0.66, 0.06, ctx_glass, ctx_trim)
    add_ctx_tower(-1069.0, 6964.0, 44.0, 20.0, 78.0, 0.0, ctx_orange)
    add_ctx_tower(-1096.0, 6936.0, 32.0, 24.0, 74.0, 0.0, ctx_orange)

    # 2. East Margin Continuation (`X in [-999.95, -924.0]`) — fenestrated `54°` road-aligned towers (NO windowless white blocks!)
    e_clip = sg.box(-999.95, 6960.0, -924.0, 7250.0)
    e_road = so.unary_union([
        _lane_poly([(-1000.0, 7148.0), (-940.0, 7231.0)], 38.0),
        _lane_poly([(-1026.5, 7000.0), (-935.0, 6924.0)], 16.0),
    ]).intersection(e_clip)
    e_apron = e_clip.difference(e_road.buffer(0.06))
    _emit_shapely_prisms(root, e_road, -0.05, 0.0, ctx_asphalt)
    _emit_shapely_prisms(root, e_apron, 0.0, _WALK_Z, ctx_apron)
    add_ctx_tower(-972.0, 7214.0, 34.0, 20.0, 72.0, 54.0, ctx_orange)
    add_ctx_tower(-948.0, 7152.0, 34.0, 20.0, 66.0, 54.0, ctx_ochre)
