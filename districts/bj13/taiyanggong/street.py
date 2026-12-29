"""BJ13 C09 `taiyanggong` street — Distinguishes south (`太阳宫南街 / 凯德`) vs north (`太阳宫北街`, in `C15`) junctions,
adds greenbelt bullnose curb breaks (`绿带断口`), fore/aft bus-stop bay markings (`公交站前后`), and sloped/reflective
white guardrail end-post terminations (`白栏收头`), while keeping unified directional main asphalt (`合幅路面不伪造物理分隔缝`),
double-amber lines, and bilateral auxiliary roads continuous to `Y = 7000.0`.
"""
from __future__ import annotations

import math
from random import Random
import shapely.affinity as sa
import shapely.geometry as sg
import shapely.ops as so

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_OX, _OY = -1370.8, 6653.1
_ROT_DEG = -38.60
_TH_INV = math.radians(38.60)
_CI, _SI = math.cos(_TH_INV), math.sin(_TH_INV)

_LX_MIN, _LX_MAX = -132.0, 172.0
_LY_MIN, _LY_MAX = -215.0, 306.0
MALL_TERRACE_Z = 0.65

TILE_WORLD = sg.box(-1999.2, 6000.8, -1000.8, 7000.0)


def world_to_local_xy(wx: float, wy: float) -> tuple[float, float]:
    dx, dy = wx - _OX, wy - _OY
    return (_CI * dx - _SI * dy, _SI * dx + _CI * dy)


def world_scope(root):
    lx0, ly0 = world_to_local_xy(0.0, 0.0)
    return root.child((lx0, ly0, 0.0), _TH_INV)


def world_poly_to_local(poly_world, clip_box=TILE_WORLD):
    clipped = poly_world.intersection(clip_box) if clip_box is not None else poly_world
    shifted = sa.translate(clipped, xoff=-_OX, yoff=-_OY)
    return sa.rotate(shifted, -_ROT_DEG, origin=(0.0, 0.0), use_radians=False)


def local_poly_clipped(poly_local):
    p_rot = sa.rotate(poly_local, _ROT_DEG, origin=(0.0, 0.0), use_radians=False)
    p_w = sa.translate(p_rot, xoff=_OX, yoff=_OY)
    return world_poly_to_local(p_w, TILE_WORLD)


def _w_lane(pts: list[tuple[float, float]], width: float):
    return sg.LineString(pts).buffer(width * 0.5, cap_style=2, join_style=2)


def _seam_pt_7000(cx_7000: float, bearing_deg: float, dy_from_7000: float) -> tuple[float, float]:
    rad = math.radians(bearing_deg)
    t = dy_from_7000 / math.cos(rad)
    return (cx_7000 + t * math.sin(rad), 7000.0 + dy_from_7000)


def northern_osm_corridor_world():
    ne_main = _w_lane([
        (-1285.5, 6752.0),
        (-1282.09, 6763.93),
        (-1230.82, 6835.73),
        (-1178.02, 6907.75),
        _seam_pt_7000(-1111.269, 35.89, -15.0),
        (-1111.269, 7000.00),
        _seam_pt_7000(-1111.269, 35.89, +10.0),
    ], 11.04)

    sw_main = _w_lane([
        _seam_pt_7000(-1124.427, 215.80, +10.0),
        (-1124.427, 7000.00),
        _seam_pt_7000(-1124.427, 215.80, -15.0),
        (-1182.09, 6920.06),
        (-1289.54, 6771.07),
        (-1294.5, 6764.0),
    ], 10.36)

    se_aux = _w_lane([
        (-1278.0, 6751.0),
        (-1274.32, 6756.48),
        (-1217.44, 6833.72),
        (-1187.29, 6876.39),
        _seam_pt_7000(-1099.259, 35.46, -15.0),
        (-1099.259, 7000.00),
        _seam_pt_7000(-1099.259, 35.46, +10.0),
    ], 7.20)

    nw_aux = _w_lane([
        _seam_pt_7000(-1136.382, 215.55, +10.0),
        (-1136.382, 7000.00),
        _seam_pt_7000(-1136.382, 215.55, -15.0),
        (-1210.64, 6896.11),
        (-1295.75, 6777.02),
        (-1301.0, 6769.5),
    ], 6.40)

    slip_se = _w_lane([(-1187.29, 6876.39), (-1178.02, 6907.75)], 5.2)
    slip_nw = _w_lane([(-1182.09, 6920.06), (-1210.64, 6896.11)], 5.2)
    branch_se = _w_lane([(-1217.44, 6833.72), (-1177.80, 6797.34), (-1110.81, 6836.20), (-1049.43, 6840.77)], 9.5)

    # Unified central main carriageway asphalt (`合幅路面不伪造物理分隔缝`)
    n_main = so.unary_union([ne_main, sw_main])
    n_aux = so.unary_union([se_aux, nw_aux, slip_se, slip_nw, branch_se]).difference(n_main)
    return n_main, n_aux


def _guardrail_end_cap_world(
    ws,
    fence_white: int,
    fence_base: int,
    warn_amber: int,
    warn_red: int,
    pt: tuple[float, float],
    dir_ux: float,
    dir_uy: float,
    z0: float = 0.0,
) -> None:
    """Sloped end-ramp & thickened reflective terminal bullnose post (`白栏收头`)."""
    if pt[1] > 6999.2:
        return
    yaw = math.atan2(dir_uy, dir_ux) - 0.5 * math.pi
    sc = ws.child((pt[0], pt[1], z0), yaw)
    sc.box((0.0, -0.35, 0.045), (0.34, 0.90, 0.090), fence_base)
    sc.box((0.0, 0.0, 0.52), (0.11, 0.11, 0.96), fence_white)
    sc.box((0.0, 0.0, 0.82), (0.125, 0.125, 0.14), warn_red)
    sc.box((0.0, 0.0, 0.64), (0.125, 0.125, 0.12), warn_amber)
    # Sloped safety end-rail dipping to base block
    sc.beam((0.0, 0.0, 0.92), (0.0, -0.72, 0.24), 0.052, 0.052, fence_white)
    sc.box((0.0, -0.72, 0.14), (0.09, 0.09, 0.24), fence_white)


def _white_u_fence_world(
    ws,
    fence_white: int,
    fence_base: int,
    p0: tuple[float, float],
    p1: tuple[float, float],
    z0: float = 0.0,
    warn_amber: int | None = None,
    warn_red: int | None = None,
    cap_start: bool = False,
    cap_end: bool = False,
) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1.2:
        return
    ux, uy = dx / L, dy / L
    yaw = math.atan2(dy, dx) - 0.5 * math.pi
    nb = max(1, int(L // 2.6))
    step = L / nb
    for bi in range(nb + 1):
        px, py = p0[0] + ux * (bi * step), p0[1] + uy * (bi * step)
        sc = ws.child((px, py, z0), yaw)
        sc.box((0.0, 0.0, 0.032), (0.28, 0.18, 0.064), fence_base)
        sc.box((0.0, 0.0, 0.50), (0.072, 0.072, 0.90), fence_white)
        if bi < nb:
            qx, qy = p0[0] + ux * ((bi + 1) * step), p0[1] + uy * ((bi + 1) * step)
            ws.beam((px, py, z0 + 0.92), (qx, qy, z0 + 0.92), 0.046, 0.046, fence_white)
            ws.beam((px, py, z0 + 0.20), (qx, qy, z0 + 0.20), 0.038, 0.038, fence_white)
            for pk in (1, 2, 3, 4, 5):
                vp = pk / 6.0
                ws.cylinder(
                    (px + (qx - px) * vp, py + (qy - py) * vp, z0 + 0.20),
                    (px + (qx - px) * vp, py + (qy - py) * vp, z0 + 0.92),
                    0.018, fence_white, 6,
                )
    if warn_amber is not None and warn_red is not None:
        if cap_start:
            _guardrail_end_cap_world(ws, fence_white, fence_base, warn_amber, warn_red, p0, ux, uy, z0=z0)
        if cap_end:
            _guardrail_end_cap_world(ws, fence_white, fence_base, warn_amber, warn_red, p1, -ux, -uy, z0=z0)


def _paint_world_strip(ws, x0: float, y0: float, x1: float, y1: float, w: float, z: float, mat: int) -> None:
    line = sg.LineString([(x0, y0), (x1, y1)]).intersection(sg.box(-1998.5, 6001.5, -1001.5, 6999.65))
    if line.is_empty or not isinstance(line, sg.LineString):
        return
    (ax0, ay0), (ax1, ay1) = line.coords[0], line.coords[-1]
    L = math.hypot(ax1 - ax0, ay1 - ay0)
    if L < 0.08:
        return
    nx, ny = -(ay1 - ay0) / L * (w * 0.5), (ax1 - ax0) / L * (w * 0.5)
    ws.quad((ax0 - nx, ay0 - ny, z), (ax1 - nx, ay1 - ny, z), (ax1 + nx, ay1 + ny, z), (ax0 + nx, ay0 + ny, z), mat)


def _paint_bus_bay_world(ws, cx: float, cy: float, ux: float, uy: float, nx_out: float, ny_out: float, z: float, amber_m: int, white_m: int) -> None:
    """Fore-and-aft bus-stop bay markings (`公交站前后标线`: dashed entry/exit tapers + stop-box border)."""
    # Stop box (`14.0 m` long × `2.45 m` wide from outer curb inward)
    b_fl = (cx + ux * 7.0, cy + uy * 7.0)
    b_rl = (cx - ux * 7.0, cy - uy * 7.0)
    b_fr = (b_fl[0] - nx_out * 2.45, b_fl[1] - ny_out * 2.45)
    b_rr = (b_rl[0] - nx_out * 2.45, b_rl[1] - ny_out * 2.45)
    _paint_world_strip(ws, b_rl[0], b_rl[1], b_rr[0], b_rr[1], 0.16, z, amber_m)
    _paint_world_strip(ws, b_fl[0], b_fl[1], b_fr[0], b_fr[1], 0.16, z, amber_m)
    for k_d in range(5):
        s0 = -6.4 + k_d * 2.8
        s1 = s0 + 1.7
        _paint_world_strip(
            ws,
            cx + ux * s0 - nx_out * 2.45, cy + uy * s0 - ny_out * 2.45,
            cx + ux * s1 - nx_out * 2.45, cy + uy * s1 - ny_out * 2.45,
            0.16, z, amber_m,
        )
    # Fore & aft dashed approach/departure guide tapers (`公交站前后导流虚线`)
    for sgn in (-1.0, 1.0):
        for kt in range(3):
            u0 = sgn * (7.8 + kt * 2.6)
            u1 = sgn * (9.3 + kt * 2.6)
            lat0 = 2.45 * (1.0 - kt * 0.28)
            lat1 = 2.45 * (1.0 - (kt + 0.6) * 0.28)
            _paint_world_strip(
                ws,
                cx + ux * u0 - nx_out * lat0, cy + uy * u0 - ny_out * lat0,
                cx + ux * u1 - nx_out * lat1, cy + uy * u1 - ny_out * lat1,
                0.14, z, white_m,
            )


def build_street(ir, root) -> None:
    rng = Random(70901)
    ws = world_scope(root)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TYG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4b4e54", rough=0.83, kind="asphalt")
    asphalt_aux = mat("AsphaltService", "#53565c", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3b3e43", rough=0.72, kind="asphalt")
    asphalt_salt = mat("AsphaltWinterDust", "#63625f", rough=0.87, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)
    gutter_conc = mat("GutterConc", "#7d7a74", rough=0.83)
    subgrade = mat("Subgrade", "#413f3b", rough=0.92)
    lot_apron = mat("LotApron", "#74716c", rough=0.85)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)

    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    curb_alt = mat("CurbGraniteAlt", "#7e7b74", rough=0.79)
    sidewalk_lt = mat("SidewalkGraniteLt", "#9e9a92", rough=0.75)
    sidewalk_dk = mat("SidewalkGraniteDk", "#89857e", rough=0.78)
    terrace_warm = mat("TerraceWarmGranite", "#a8a196", rough=0.73)
    retaining_white = mat("RetainingWallWhite", "#dcdad3", rough=0.64)
    retaining_cap = mat("RetainingWallCap", "#8d8a83", rough=0.70)

    white_line = mat("WhiteLine", "#e4e1d8", rough=0.62, kind="paint")
    faded_line = mat("FadedArrow", "#c5c2b9", rough=0.67, kind="paint")
    amber_line = mat("AmberLine", "#d9a22e", rough=0.60, kind="paint")
    tactile_yel = mat("TactileYellow", "#d4a132", rough=0.64, kind="paint")
    banner_red = mat("BannerRed", "#b8322c", rough=0.52, kind="paint")

    fence_white = mat("MedianFenceWhite", "#e8eaec", rough=0.34, metal=0.18, kind="paint")
    fence_base = mat("MedianFenceBase", "#52555a", rough=0.78)
    inox_rail = mat("StairInoxRail", "#b6bcc2", rough=0.28, metal=0.75, kind="metal")
    cast_iron = mat("CastIron", "#464340", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f21", rough=0.90)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(142.0, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def flat_quad(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(142.0, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    subgrade_poly = so.unary_union([
        local_poly_clipped(sg.box(_LX_MIN, _LY_MIN, _LX_MAX, 160.0)),
        world_poly_to_local(sg.box(-1420.0, 6720.0, -1002.0, 7000.0)),
    ])
    root.extrude_shapely(subgrade_poly, -0.36, -0.008, subgrade, top_mat=subgrade)

    n_main_w, n_aux_w = northern_osm_corridor_world()
    south_main_local = so.unary_union([
        sg.box(-13.60, -214.5, 7.80, 142.5),
        sg.box(-131.5, 102.0, 171.5, 138.0),
    ])
    south_aux_local = so.unary_union([
        sg.box(-22.20, -214.5, -15.80, 142.5),
        sg.box(10.20, -214.5, 17.40, 142.5),
        sg.box(17.40, -102.0, 171.5, -90.0),
        sg.box(7.70, 68.0, 10.30, 77.0),
        sg.box(-15.90, -64.0, -13.50, -55.0),
    ]).difference(south_main_local)

    main_road_local = so.unary_union([local_poly_clipped(south_main_local), world_poly_to_local(n_main_w)])
    aux_road_local = so.unary_union([local_poly_clipped(south_aux_local), world_poly_to_local(n_aux_w)]).difference(main_road_local)
    road_union = so.unary_union([main_road_local, aux_road_local])

    root.extrude_shapely(main_road_local, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(aux_road_local, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    apron_south = so.unary_union([
        local_poly_clipped(sg.box(21.0, -214.0, 171.5, 101.8)),
        local_poly_clipped(sg.box(-131.5, -214.0, -22.4, 101.8)),
    ])
    apron_north = world_poly_to_local(sg.box(-1415.0, 6740.0, -1002.0, 7000.0))
    mall_corner_plaza = local_poly_clipped(sg.box(20.0, 54.0, 96.0, 101.5)).difference(road_union.buffer(0.08))
    apron_all = so.unary_union([apron_south, apron_north]).difference(
        so.unary_union([road_union.buffer(0.08), mall_corner_plaza])
    )
    root.extrude_shapely(apron_all, -0.007, 0.145, lot_apron, top_mat=lot_apron)
    root.extrude_shapely(mall_corner_plaza, -0.006, 0.160, curb_granite, top_mat=terrace_warm)

    box_xy(5.15, 7.65, -45.0, 96.0, 0.0, 0.0008, asphalt_salt)
    road_along = root.child((0.0, 0.0, 0.0), 1.5707963)
    worn_tracks(road_along, -210.0, 136.0, (-6.0, -2.35, 1.25, 5.1, 8.6, 11.9), asphalt_wear, seed=70902)
    worn_tracks(road_along, -205.0, 136.0, (-12.2, 18.8), asphalt_wear, seed=70903)
    crack_seals(
        root,
        ((-1.2, -16.0, -0.9, 14.0), (2.8, 6.0, 3.1, 34.0), (-6.5, -8.0, -6.2, 24.0), (12.2, -14.0, 12.4, 24.0)),
        tar_seam,
        seed=70904,
    )
    for _ in range(18):
        px = rng.choice((rng.uniform(-12.8, 7.2), rng.uniform(10.8, 16.8)))
        py = rng.uniform(-195.0, 94.0)
        pw, pl = rng.uniform(0.9, 2.3), rng.uniform(2.8, 8.5)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0010, asphalt_patch)
    for mx, my in ((-1.4, 8.5), (4.6, -5.2), (12.6, 4.0), (-8.4, 19.0), (2.2, 48.0)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Southern `太阳宫南街 / 凯德` Avenue & Signalized Cross-Junction Markings (`ly = -212..142`)
    flat_quad(-3.44, -3.30, -212.0, 97.5, 0.0035, amber_line)
    flat_quad(-3.18, -3.04, -212.0, 97.5, 0.0035, amber_line)
    for sx_edge in (-13.38, 7.56):
        flat_quad(sx_edge - 0.07, sx_edge + 0.07, -212.0, 97.5, 0.0034, white_line)
    for sx_nw in (-21.95, -16.05):
        flat_quad(sx_nw - 0.06, sx_nw + 0.06, -212.0, 97.5, 0.0034, faded_line)
    for sy0, sy1 in ((-212.0, 67.5), (77.5, 97.5)):
        flat_quad(10.39, 10.51, sy0, sy1, 0.0035, white_line)
    for sy0, sy1 in ((-212.0, -102.5), (-89.5, 97.5)):
        flat_quad(17.10, 17.22, sy0, sy1, 0.0034, white_line)
    for kd_s in range(24):
        yds = -90.0 + kd_s * 6.8
        if yds + 2.8 <= 66.5:
            flat_quad(12.59, 12.71, yds, yds + 2.8, 0.0035, white_line)
    for lx_d in (-10.15, -6.75, 0.52, 4.16):
        for kd in range(33):
            yd = -208.0 + kd * 9.5
            if yd + 3.8 <= 95.0:
                flat_quad(lx_d - 0.07, lx_d + 0.07, yd, yd + 3.8, 0.0034, white_line)
    # Bidirectional directional arrows on southern avenue (`保持东北与西南方向的导向贯通`)
    for ay_arr in (8.0, 62.0, 86.0):
        for ax_arr in (-1.25, 2.35, 5.85):
            flat_quad(ax_arr - 0.14, ax_arr + 0.14, ay_arr, ay_arr + 3.2, 0.0035, faded_line)
            root.poly3d([(ax_arr - 0.42, ay_arr + 3.2, 0.0035), (ax_arr + 0.42, ay_arr + 3.2, 0.0035), (ax_arr, ay_arr + 4.6, 0.0035)], faded_line)
        for ax_sw in (-5.05, -8.45, -11.80):
            flat_quad(ax_sw - 0.14, ax_sw + 0.14, ay_arr + 1.4, ay_arr + 4.6, 0.0035, faded_line)
            root.poly3d([(ax_sw - 0.42, ay_arr + 1.4, 0.0035), (ax_sw + 0.42, ay_arr + 1.4, 0.0035), (ax_sw, ay_arr, 0.0035)], faded_line)

    flat_quad(14.50, 14.62, -86.0, 65.0, 0.0035, white_line)
    for kp in range(25):
        yp = -84.0 + kp * 6.0
        if yp + 5.8 <= 65.0 and not (16.5 <= yp <= 23.0):
            flat_quad(14.55, 17.18, yp - 0.06, yp + 0.06, 0.0035, white_line)
    for kz_sv in range(4):
        xz_s = 10.7 + kz_sv * 1.65
        flat_quad(xz_s, xz_s + 0.85, 17.6, 21.8, 0.0035, faded_line)

    # Southern `太阳宫南街` stop lines & 4-arm crosswalks (distinct from north `太阳宫北街` in `C15`!)
    flat_quad(-3.04, 7.60, 97.4, 97.85, 0.0036, white_line)
    for kz in range(16):
        xz = -12.8 + kz * 1.28
        if xz + 0.58 <= 7.4:
            flat_quad(xz, xz + 0.58, 98.4, 101.8, 0.0035, white_line)
            flat_quad(xz, xz + 0.58, 138.2, 141.6, 0.0035, white_line)
    for kz_ew in range(18):
        yz = 104.2 + kz_ew * 1.85
        if yz + 0.65 <= 136.2:
            flat_quad(-24.5, -20.8, yz, yz + 0.65, 0.0035, faded_line)
            flat_quad(19.5, 23.2, yz, yz + 0.65, 0.0035, faded_line)
    flat_quad(-128.0, -25.0, 119.8, 120.2, 0.0035, amber_line)
    flat_quad(24.0, 168.0, 119.8, 120.2, 0.0035, amber_line)

    def build_median_fence_local(y_start: float, y_end: float, detailed_near: bool) -> None:
        bay_len = 3.0
        n_bays = int((y_end - y_start) // bay_len)
        for bi in range(n_bays):
            yb0 = y_start + bi * bay_len
            yb1 = yb0 + bay_len
            box_xy(-3.48, -3.00, yb0 - 0.18, yb0 + 0.18, 0.0, 0.075, fence_base)
            box_xy(-3.31, -3.17, yb0 - 0.07, yb0 + 0.07, 0.075, 1.08, fence_white)
            box_xy(-3.28, -3.20, yb0 + 0.06, yb1 - 0.06, 0.96, 1.02, fence_white)
            box_xy(-3.28, -3.20, yb0 + 0.06, yb1 - 0.06, 0.19, 0.24, fence_white)
            n_pickets = 9 if (detailed_near and -36.0 <= yb0 <= 72.0) else 4
            step_p = (bay_len - 0.22) / n_pickets
            for pi in range(n_pickets):
                yp_c = yb0 + 0.15 + (pi + 0.5) * step_p
                box_xy(-3.27, -3.21, yp_c - 0.02, yp_c + 0.02, 0.22, 0.98, fence_white)
                if detailed_near and -30.0 <= yb0 <= 45.0:
                    box_xy(-3.27, -3.21, yp_c - 0.11, yp_c + 0.11, 1.02, 1.055, fence_white)
        # Thickened reflective north bullnose post (`白栏收头` before `太阳宫南街` south crosswalk!)
        box_xy(-3.54, -2.94, y_end - 0.26, y_end + 0.44, 0.0, 0.095, fence_base)
        box_xy(-3.33, -3.15, y_end - 0.10, y_end + 0.10, 0.095, 1.12, fence_white)
        box_xy(-3.34, -3.14, y_end - 0.11, y_end + 0.11, 0.80, 0.94, banner_red)
        box_xy(-3.34, -3.14, y_end - 0.11, y_end + 0.11, 0.62, 0.74, amber_line)

    build_median_fence_local(-96.0, 96.0, detailed_near=True)
    build_median_fence_local(-210.0, -96.0, detailed_near=False)

    # Southern Greenbelts & Articulated Stone Bullnose Breaks (`绿带断口`)
    for gx_c in (-13.47, 7.67, -15.93, 10.33, 17.27, -22.07):
        box_xy(gx_c - 0.12, gx_c + 0.12, -214.0, 67.5, 0.0, 0.0014, gutter_conc)
    for ry0, ry1 in ((-212.0, -1.25), (0.85, 68.0), (77.0, 96.5)):
        box_xy(7.80, 8.06, ry0, ry1, -0.01, 0.180, curb_granite)
        box_xy(9.94, 10.20, ry0, ry1, -0.01, 0.180, curb_granite)
        box_xy(7.80, 10.20, ry0, ry0 + 0.36, -0.01, 0.195, curb_alt)
        box_xy(7.80, 10.20, ry1 - 0.36, ry1, -0.01, 0.195, curb_alt)
        box_xy(8.06, 9.94, ry0 + 0.36, ry1 - 0.36, -0.01, 0.155, hedge_soil)

    box_xy(7.82, 10.18, -1.25, 0.85, -0.01, 0.045, sidewalk_lt)
    box_xy(8.15, 9.85, -1.18, 0.78, 0.045, 0.085, terrace_warm)
    flat_quad(7.92, 8.22, -0.85, 0.45, 0.049, tactile_yel)
    flat_quad(9.78, 10.08, -0.85, 0.45, 0.049, tactile_yel)
    box_xy(7.52, 7.78, -0.55, 0.15, 0.0, 0.006, cast_iron)

    for ly0, ly1 in ((-212.0, -64.0), (-55.0, 96.5)):
        box_xy(-15.80, -15.56, ly0, ly1, -0.01, 0.175, curb_granite)
        box_xy(-13.84, -13.60, ly0, ly1, -0.01, 0.175, curb_granite)
        box_xy(-15.80, -13.60, ly0, ly0 + 0.34, -0.01, 0.190, curb_alt)
        box_xy(-15.80, -13.60, ly1 - 0.34, ly1, -0.01, 0.190, curb_alt)
        box_xy(-15.56, -13.84, ly0 + 0.34, ly1 - 0.34, -0.01, 0.155, hedge_soil)

    for sy0, sy1 in ((-212.0, -102.2), (-89.8, 101.5)):
        box_xy(17.40, 17.66, sy0, sy1, -0.01, 0.156, curb_granite)
        box_xy(17.66, 20.15, sy0, sy1, -0.01, 0.150, sidewalk_lt)
        flat_quad(18.55, 18.91, sy0 + 0.8, sy1 - 0.8, 0.153, tactile_yel)
    box_xy(-22.45, -22.20, -212.0, 101.5, -0.01, 0.156, curb_granite)
    box_xy(-27.50, -22.45, -212.0, 101.5, -0.01, 0.150, sidewalk_dk)
    flat_quad(-24.60, -24.24, -211.2, 100.7, 0.153, tactile_yel)

    for wy0, wy1 in ((-86.0, 13.4), (26.6, 54.0)):
        box_xy(19.85, 20.24, wy0, wy1, 0.14, 0.84, retaining_white)
        box_xy(19.78, 20.32, wy0, wy1, 0.84, 0.91, retaining_cap)
        box_xy(20.24, 21.30, wy0, wy1, 0.14, 0.78, hedge_soil)
    for si in range(4):
        sx0 = 19.60 + si * 0.42
        sz1 = 0.15 + (si + 1) * ((MALL_TERRACE_Z - 0.15) / 4.0)
        box_xy(sx0, 21.40, 13.4, 26.6, 0.14, sz1, terrace_warm if si % 2 == 0 else curb_granite)
    for hy_r in (13.8, 20.0, 26.2):
        root.beam((19.65, hy_r, 0.98), (21.35, hy_r, MALL_TERRACE_Z + 0.86), 0.045, 0.045, inox_rail)
        root.cylinder((19.65, hy_r, 0.15), (19.65, hy_r, 0.98), 0.025, inox_rail, 6)
        root.cylinder((21.35, hy_r, MALL_TERRACE_Z), (21.35, hy_r, MALL_TERRACE_Z + 0.86), 0.025, inox_rail, 6)
    box_xy(21.30, 28.50, -88.0, 62.0, 0.0, MALL_TERRACE_Z - 0.015, subgrade)
    for ci in range(30):
        cy0 = -88.0 + ci * 5.0
        box_xy(21.30, 28.50, cy0, cy0 + 4.95, MALL_TERRACE_Z - 0.015, MALL_TERRACE_Z,
               terrace_warm if ci % 3 == 0 else (sidewalk_lt if ci % 2 == 0 else sidewalk_dk))
    flat_quad(22.15, 22.51, -85.0, 58.0, MALL_TERRACE_Z + 0.003, tactile_yel)

    # 5. Northern Segment (`Y = 6765 -> 7000.0`): Articulated Greenbelt Breaks (`绿带断口`), Bus Bays (`公交站前后`) & Guardrail Caps (`白栏收头`)!
    # Split mid-corridor greenbelts into clean stone-curbed segments with a pedestrian/maintenance break around `Y ≈ 6846`
    # and clean bullnose terminations at the `Y ≈ 6883 / 6885` main-aux slip openings (`Route_01` background/flanks!)
    se_div_s1 = _w_lane([(-1278.0, 6761.0), (-1224.0, 6834.7)], 2.2)
    se_div_s2 = _w_lane([(-1219.8, 6840.5), (-1188.5, 6883.8)], 2.2)
    nw_div_s1 = _w_lane([(-1292.6, 6774.0), (-1241.0, 6845.4)], 2.1)
    nw_div_s2 = _w_lane([(-1236.8, 6851.2), (-1212.5, 6884.8)], 2.1)
    se_div_n = _w_lane([(-1170.9, 6907.8), (-1104.1, 6999.6)], 1.1)
    nw_div_n = _w_lane([(-1188.9, 6921.8), (-1131.9, 6999.6)], 1.3)

    div_s_world = so.unary_union([se_div_s1, se_div_s2, nw_div_s1, nw_div_s2])
    div_s_local = world_poly_to_local(div_s_world).difference(road_union.buffer(0.08))
    div_n_local = world_poly_to_local(so.unary_union([se_div_n, nw_div_n])).difference(road_union.buffer(0.08))
    root.extrude_shapely(div_s_local, -0.01, 0.175, curb_granite, top_mat=hedge_soil)
    root.extrude_shapely(div_n_local, -0.01, 0.130, curb_granite, top_mat=sidewalk_dk)

    # Granite bullnose end-blocks & yellow tactile dropped aprons at every northern greenbelt break (`绿带断口`)
    bullnose_yaw = math.radians(54.1 - 90.0)
    for bx_n, by_n, bw_n in (
        (-1224.0, 6834.7, 2.2), (-1219.8, 6840.5, 2.2), (-1188.5, 6883.8, 2.2), (-1170.9, 6907.8, 1.15),
        (-1241.0, 6845.4, 2.1), (-1236.8, 6851.2, 2.1), (-1212.5, 6884.8, 2.1), (-1188.9, 6921.8, 1.30),
    ):
        bn = ws.child((bx_n, by_n, 0.0), bullnose_yaw)
        bn.box((0.0, 0.0, 0.095), (bw_n, 0.75, 0.19), curb_alt)
        bn.box((0.0, 0.0, 0.198), (bw_n * 0.70, 0.42, 0.02), tactile_yel)

    # Dropped pedestrian apron slabs across the two mid-corridor greenbelt breaks
    for p_br_a, p_br_b in (((-1223.4, 6835.5), (-1220.4, 6839.7)), ((-1240.4, 6846.2), (-1237.4, 6850.4))):
        br_poly = world_poly_to_local(_w_lane([p_br_a, p_br_b], 2.1)).difference(road_union.buffer(0.06))
        root.extrude_shapely(br_poly, -0.005, 0.055, curb_granite, top_mat=terrace_warm)

    # Bilateral white U-shaped main-aux separation guardrails with sloped reflective south bullnose terminations (`白栏收头`)!
    _white_u_fence_world(
        ws, fence_white, fence_base, (-1170.4, 6908.8), (-1104.4, 6999.1), z0=0.12,
        warn_amber=amber_line, warn_red=banner_red, cap_start=True, cap_end=False,
    )
    _white_u_fence_world(
        ws, fence_white, fence_base, (-1188.4, 6922.6), (-1132.2, 6999.1), z0=0.12,
        warn_amber=amber_line, warn_red=banner_red, cap_start=True, cap_end=False,
    )

    # Extended SE & NW outer sidewalks + forecourt entrance aprons (`前场沿街入口铺装衔接`)
    se_walk_w = _w_lane([(-1270.0, 6753.0), (-1212.5, 6830.5), (-1182.4, 6872.8), (-1093.8, 6996.0), (-1084.0, 7009.5)], 4.2)
    nw_walk_w = _w_lane([(-1299.8, 6780.0), (-1215.2, 6899.2), (-1141.6, 7002.0), (-1132.0, 7015.5)], 4.2)
    walk_north_local = world_poly_to_local(so.unary_union([se_walk_w, nw_walk_w])).difference(road_union.buffer(0.06))
    root.extrude_shapely(walk_north_local, -0.006, 0.152, curb_granite, top_mat=sidewalk_lt)

    med_p0 = (-1285.8, 6768.2)
    med_p1 = (-1118.10, 6999.55)
    dx_m, dy_m = med_p1[0] - med_p0[0], med_p1[1] - med_p0[1]
    len_m = math.hypot(dx_m, dy_m)
    ux, uy = dx_m / len_m, dy_m / len_m
    nx, ny = uy, -ux

    def _s_limit(lat_min: float) -> float:
        return min(len_m, (6999.70 - med_p0[1] - ny * lat_min) / uy)

    for lat_off, w_str, m_str in ((-0.13, 0.13, amber_line), (0.13, 0.13, amber_line), (-5.05, 0.13, white_line), (5.38, 0.13, white_line)):
        hw = 0.5 * w_str
        s_end = _s_limit(lat_off - hw)
        e_pt = (med_p0[0] + ux * s_end, med_p0[1] + uy * s_end)
        q0 = (med_p0[0] + nx * (lat_off - hw), med_p0[1] + ny * (lat_off - hw), 0.0035)
        q1 = (med_p0[0] + nx * (lat_off + hw), med_p0[1] + ny * (lat_off + hw), 0.0035)
        q2 = (e_pt[0] + nx * (lat_off + hw), e_pt[1] + ny * (lat_off + hw), 0.0035)
        q3 = (e_pt[0] + nx * (lat_off - hw), e_pt[1] + ny * (lat_off - hw), 0.0035)
        ws.quad(q0, q1, q2, q3, m_str)

    n_dashes = int(len_m // 9.5)
    for lat_d in (-3.45, -1.72, 1.82, 3.62):
        s_cap = _s_limit(lat_d - 0.07)
        for kd in range(n_dashes):
            s0 = 3.0 + kd * 9.5
            s1 = min(s_cap - 0.3, s0 + 3.8)
            if s1 - s0 < 1.0:
                continue
            a0 = (med_p0[0] + ux * s0 + nx * (lat_d - 0.065), med_p0[1] + uy * s0 + ny * (lat_d - 0.065), 0.0034)
            a1 = (med_p0[0] + ux * s0 + nx * (lat_d + 0.065), med_p0[1] + uy * s0 + ny * (lat_d + 0.065), 0.0034)
            a2 = (med_p0[0] + ux * s1 + nx * (lat_d + 0.065), med_p0[1] + uy * s1 + ny * (lat_d + 0.065), 0.0034)
            a3 = (med_p0[0] + ux * s1 + nx * (lat_d - 0.065), med_p0[1] + uy * s1 + ny * (lat_d - 0.065), 0.0034)
            ws.quad(a0, a1, a2, a3, white_line)

    # Bilateral Auxiliary Lane Edge Lines & Fore/Aft Bus-Stop Bay Markings (`公交站前后`)!
    # 1) NW Auxiliary Bus Stop Bay (`s = 218.0 m` along `med_p0->med_p1`, around `(-1168, 6956)` on NW aux lane, visible in `Route_01` & `BJ12_C09_01` left!)
    nw_bus_cx = med_p0[0] + ux * 218.0 - nx * 13.65
    nw_bus_cy = med_p0[1] + uy * 218.0 - ny * 13.65
    _paint_bus_bay_world(ws, nw_bus_cx, nw_bus_cy, -ux, -uy, -nx, -ny, 0.0038, amber_line, white_line)

    # 2) SE Auxiliary Bus Stop Bay (`s = 152.0 m` along `med_p0->med_p1`, around `(-1182, 6880)` south of parallel parking row!)
    se_bus_cx = med_p0[0] + ux * 152.0 + nx * 13.65
    se_bus_cy = med_p0[1] + uy * 152.0 + ny * 13.65
    _paint_bus_bay_world(ws, se_bus_cx, se_bus_cy, ux, uy, nx, ny, 0.0038, amber_line, white_line)

    # White parallel curbside parking stall markings along SE outer auxiliary lane (`s = 182..246 m`, `C09-BY-F/R`)
    for kp_n in range(9):
        s_pk = 182.0 + kp_n * 7.2
        if s_pk + 6.4 < _s_limit(11.6):
            for ds_t in (0.0, 6.2):
                px0 = med_p0[0] + ux * (s_pk + ds_t) + nx * 9.3
                py0 = med_p0[1] + uy * (s_pk + ds_t) + ny * 9.3
                px1 = px0 + nx * 2.3
                py1 = py0 + ny * 2.3
                ws.quad((px0 - ux * 0.06, py0 - uy * 0.06, 0.0035), (px1 - ux * 0.06, py1 - uy * 0.06, 0.0035),
                        (px1 + ux * 0.06, py1 + uy * 0.06, 0.0035), (px0 + ux * 0.06, py0 + uy * 0.06, 0.0035), white_line)
            lx0 = med_p0[0] + ux * s_pk + nx * 9.3
            ly0 = med_p0[1] + uy * s_pk + ny * 9.3
            lx1 = med_p0[0] + ux * (s_pk + 6.2) + nx * 9.3
            ly1 = med_p0[1] + uy * (s_pk + 6.2) + ny * 9.3
            ws.quad((lx0 - nx * 0.06, ly0 - ny * 0.06, 0.0035), (lx0 + nx * 0.06, ly0 + ny * 0.06, 0.0035),
                    (lx1 + nx * 0.06, ly1 + ny * 0.06, 0.0035), (lx1 - nx * 0.06, ly1 - ny * 0.06, 0.0035), white_line)

    # NE-bound & SW-bound directional lane arrows along northern avenue (`保持东北与西南方向的导向贯通`)
    for s_ar in (96.0, 152.0, 188.0, 226.0, 256.0):
        for lat_ar in (0.95, 2.72, 4.45):
            b0 = (med_p0[0] + ux * s_ar + nx * lat_ar, med_p0[1] + uy * s_ar + ny * lat_ar)
            b1 = (b0[0] + ux * 3.4, b0[1] + uy * 3.4)
            b2 = (b0[0] + ux * 5.0, b0[1] + uy * 5.0)
            ws.quad((b0[0] - nx * 0.14, b0[1] - ny * 0.14, 0.0036), (b0[0] + nx * 0.14, b0[1] + ny * 0.14, 0.0036),
                    (b1[0] + nx * 0.14, b1[1] + ny * 0.14, 0.0036), (b1[0] - nx * 0.14, b1[1] - ny * 0.14, 0.0036), faded_line)
            ws.poly3d([(b1[0] - nx * 0.42, b1[1] - ny * 0.42, 0.0036), (b1[0] + nx * 0.42, b1[1] + ny * 0.42, 0.0036), (b2[0], b2[1], 0.0036)], faded_line)
        for lat_sw_a in (-0.95, -2.58, -4.25):
            b0 = (med_p0[0] + ux * (s_ar + 4.0) + nx * lat_sw_a, med_p0[1] + uy * (s_ar + 4.0) + ny * lat_sw_a)
            b1 = (b0[0] - ux * 3.4, b0[1] - uy * 3.4)
            b2 = (b0[0] - ux * 5.0, b0[1] - uy * 5.0)
            ws.quad((b0[0] - nx * 0.14, b0[1] - ny * 0.14, 0.0036), (b0[0] + nx * 0.14, b0[1] + ny * 0.14, 0.0036),
                    (b1[0] + nx * 0.14, b1[1] + ny * 0.14, 0.0036), (b1[0] - nx * 0.14, b1[1] - ny * 0.14, 0.0036), faded_line)
            ws.poly3d([(b1[0] - nx * 0.42, b1[1] - ny * 0.42, 0.0036), (b1[0] + nx * 0.42, b1[1] + ny * 0.42, 0.0036), (b2[0], b2[1], 0.0036)], faded_line)

    # Central white U-shaped guardrail with sloped south bullnose termination at `太阳宫南街` north exit (`白栏收头`)!
    _white_u_fence_world(
        ws, fence_white, fence_base, med_p0, med_p1, z0=0.0,
        warn_amber=amber_line, warn_red=banner_red, cap_start=True, cap_end=False,
    )
    ban_yaw = math.atan2(dy_m, dx_m)
    bx_c, by_c = med_p0[0] + ux * 228.0, med_p0[1] + uy * 228.0
    ban_sc = ws.child((bx_c, by_c, 0.0), ban_yaw)
    ban_sc.box((0.0, 0.0, 0.56), (9.6, 0.10, 0.58), banner_red)
    ban_sc.box((0.0, 0.0, 0.56), (8.8, 0.12, 0.16), white_line)
