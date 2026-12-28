"""BJ07 F04 `fengtai-abp` — Road-corridor Shapely difference cutout, exposed signalized junction & X=-15000 seam.

Fixes BJ06 `ABP_S_LotApron` overlap (`63.69% -> 0.00%`) and `waihuan-west-seam` Apron cover (`288/600 -> 0/600`):
  - Computes the exact 2D Shapely union of Waihuan West Rd (`w1193270374`), Guangchang South 2nd Rd (`w58645691`),
    Guangchang South 3rd Rd (`w58645747`), the 4-way intersection flared asphalt table, campus service drives, and
    corner pedestrian plazas before extruding `ABP_S_LotApron` (`Z = 0.135 m`) strictly outside the road/plaza union.
  - Exposes crisp ground-level (`Z = 0.00 m`) asphalt, stop lines, 4-arm faded white zebra crosswalks, manhole covers,
    curb-cut ramps, and recessed campus entrance driveway throat.
"""

from __future__ import annotations

import math
from random import Random

import shapely as sh
from shapely.geometry import Point, Polygon

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -15130.5, -9834.6

# Waihuan West Rd (`w1193270374`) exact OSM polyline from NW ABP edge to the X = -15000.000 East seam
WAIHUAN_ABP_PTS = (
    (-15562.595, -9613.499),
    (-15369.517, -9723.102),
    (-15232.300, -9803.169),
    (-15176.798, -9826.964),
    (-15103.912, -9841.632),
    (-15090.856, -9844.097),
    (-15041.570, -9853.623),
    (-15000.000, -9861.688),
)
W_WAIHUAN = 14.00

# Guangchang South 2nd Rd (`广场南二路 w58645691`, 4-lane cross street intersecting at (-15176.80, -9826.96))
GC_S2_PTS = (
    (-15218.744, -10000.000),
    (-15218.442, -9928.861),
    (-15211.226, -9896.494),
    (-15196.574, -9865.393),
    (-15176.798, -9826.964),
    (-15131.825, -9742.355),
    (-15068.834, -9635.628),
    (-15012.368, -9534.842),
)
W_GC_S2 = 15.00

# Guangchang South 3rd Rd (`广场南三路 w58645747`, deeper cross street intersecting Waihuan West Rd at (-15369.52, -9723.10))
GC_S3_PTS = (
    (-15467.224, -10000.000),
    (-15464.801, -9912.050),
    (-15453.077, -9879.117),
    (-15440.252, -9855.322),
    (-15369.517, -9723.102),
    (-15250.000, -9510.000),
)
W_GC_S3 = 13.00


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def _strip_polygon(
    pts: tuple[tuple[float, float], ...],
    off_left: float,
    off_right: float,
    *,
    clip_x_max: float | None = None,
    clip_y_min: float | None = None,
) -> Polygon:
    edge_l = []
    edge_r = []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        if clip_x_max is not None and i == n - 1 and abs(px - clip_x_max) < 1e-3:
            cos_a = dx / length
            edge_l.append(w2l(clip_x_max, py + off_left / cos_a))
            edge_r.append(w2l(clip_x_max, py + off_right / cos_a))
        elif clip_y_min is not None and i == 0 and abs(py - clip_y_min) < 1e-3:
            sin_a = dy / length
            edge_l.append(w2l(px - off_left / sin_a, clip_y_min))
            edge_r.append(w2l(px - off_right / sin_a, clip_y_min))
        else:
            edge_l.append(w2l(px + nx * off_left, py + ny * off_left))
            edge_r.append(w2l(px + nx * off_right, py + ny * off_right))
    return Polygon(edge_l + list(reversed(edge_r))).buffer(0)


def polyline_strip(
    scope,
    pts: tuple[tuple[float, float], ...],
    off_left: float,
    off_right: float,
    z0: float,
    z1: float,
    mat: int,
    *,
    clip_x_max: float | None = None,
    clip_y_min: float | None = None,
) -> Polygon:
    poly = _strip_polygon(pts, off_left, off_right, clip_x_max=clip_x_max, clip_y_min=clip_y_min)
    scope.extrude_shapely(poly, z0, z1, mat, top_mat=mat)
    return poly


def _box_poly_w(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    xa, xb = max(-15999.0, min(wx0, wx1)) - OX, min(-15000.0, max(wx0, wx1)) - OX
    ya, yb = max(-10000.0, min(wy0, wy1)) - OY, min(-9001.0, max(wy0, wy1)) - OY
    return sh.box(xa, ya, xb, yb)


def build_street(ir, root) -> None:
    rng = Random(270404)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"ABP_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#515459", rough=0.83, kind="asphalt")
    asphalt_lane = mat("AsphaltCampus", "#585b60", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#44464b", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d3f44", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#262729", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#95918a", rough=0.78)
    courtyard_paver = mat("CourtyardGranite", "#89857e", rough=0.76)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    soil_pit = mat("TreePitSoil", "#4b4237", rough=0.92)
    bollard_stone = mat("BollardStone", "#9e9b94", rough=0.72, kind="stone")
    paint_white = mat("PaintWhite", "#e0ddd3", rough=0.60, kind="paint")
    paint_faded = mat("PaintZebraFaded", "#c8c5bc", rough=0.66, kind="paint")
    paint_yellow = mat("PaintDividerYellow", "#d8a534", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d2a032", rough=0.64, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-15999.0, min(wx0, wx1)) - OX
        xb = min(-15000.0, max(wx0, wx1)) - OX
        ya = max(-10000.0, min(wy0, wy1)) - OY
        yb = min(-9001.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    # 1. Subgrade base strictly below road datum (`Z in [-0.36, -0.008]`)
    box_w(-15600.0, -15000.0, -9998.0, -9520.0, -0.36, -0.008, subgrade)

    # 2. Build ALL `Z = 0.00 m` Asphalt Carriageways, Junction Table & Campus Entrance Throats first, collecting their 2D union!
    tile_clip = _box_poly_w(-15999.0, -15000.0, -10000.0, -9001.0)
    p_waihuan = polyline_strip(root, WAIHUAN_ABP_PTS, 0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN, -0.05, 0.0, asphalt, clip_x_max=-15000.0)
    p_gcs2 = polyline_strip(root, GC_S2_PTS, 0.5 * W_GC_S2, -0.5 * W_GC_S2, -0.05, 0.0, asphalt, clip_y_min=-10000.0)
    p_gcs3 = _strip_polygon(GC_S3_PTS, 0.5 * W_GC_S3, -0.5 * W_GC_S3, clip_y_min=-10000.0).intersection(tile_clip)
    root.extrude_shapely(p_gcs3, -0.05, 0.0, asphalt, top_mat=asphalt)

    # Flared 4-way signalized intersection asphalt table around `(-15176.80, -9826.96)`
    ix_c, iy_c = w2l(-15176.80, -9826.96)
    p_junc = Point(ix_c, iy_c).buffer(22.2, quad_segs=16).intersection(tile_clip)
    root.extrude_shapely(p_junc, -0.048, 0.0, asphalt, top_mat=asphalt)

    # Deeper Guangchang S 3rd Rd junction table at `(-15369.52, -9723.10)`
    ix3_c, iy3_c = w2l(-15369.52, -9723.10)
    p_junc3 = Point(ix3_c, iy3_c).buffer(17.5, quad_segs=12).intersection(tile_clip)
    root.extrude_shapely(p_junc3, -0.048, 0.0, asphalt, top_mat=asphalt)

    # Internal ABP Campus Drives + Right-Side Compound Gate Entrance Throat (`(-15152..-15145, -9827..-9810)`)!
    p_lane1 = _box_poly_w(-15066.0, -15002.0, -9816.0, -9808.0)
    p_lane2 = _box_poly_w(-15064.0, -15056.0, -9846.0, -9735.0)
    p_gate_throat = Polygon([
        w2l(-15153.2, -9830.5),
        w2l(-15145.6, -9832.1),
        w2l(-15142.2, -9814.0),
        w2l(-15149.8, -9812.5),
    ])
    for pl in (p_lane1, p_lane2, p_gate_throat):
        root.extrude_shapely(pl.intersection(tile_clip), -0.045, 0.0, asphalt_lane, top_mat=asphalt_lane)

    road_union = sh.union_all([p_waihuan, p_gcs2, p_gcs3, p_junc, p_junc3, p_lane1, p_lane2, p_gate_throat])

    # 3. Sidewalks (`Z = 0.15 m`) & Corner Plazas — cleanly subtracted by `road_union` so ZERO sidewalk/plaza overlaps any carriageway!
    sw_polys = []
    # Split right-north sidewalk at the campus gate throat (`[-15153.2, -15145.6]`) so vehicles enter flush at Z=0!
    east_sw_a = ((-15160.0, -9830.35), (-15153.4, -9831.70))
    east_sw_b = ((-15145.4, -9833.30),) + WAIHUAN_ABP_PTS[4:]
    east_sw_full = ((-15160.0, -9830.35),) + WAIHUAN_ABP_PTS[4:]
    west_sw = WAIHUAN_ABP_PTS[:3] + ((-15193.5, -9819.65),)

    for seg_pts, clip_xm in ((east_sw_a, None), (east_sw_b, -15000.0), (west_sw, None)):
        p_n = _strip_polygon(seg_pts, 0.5 * W_WAIHUAN + 4.4, 0.5 * W_WAIHUAN, clip_x_max=clip_xm).difference(road_union).intersection(tile_clip)
        root.extrude_shapely(p_n, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)
        sw_polys.append(p_n)
        p_tac = _strip_polygon(seg_pts, 0.5 * W_WAIHUAN + 2.15, 0.5 * W_WAIHUAN + 1.80, clip_x_max=clip_xm).difference(road_union).intersection(tile_clip)
        root.extrude_shapely(p_tac, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    for seg_pts, clip_xm in ((east_sw_full, -15000.0), (west_sw, None)):
        p_s = _strip_polygon(seg_pts, -0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN - 4.2, clip_x_max=clip_xm).difference(road_union).intersection(tile_clip)
        root.extrude_shapely(p_s, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)
        sw_polys.append(p_s)

    # Guangchang S 2nd Rd sidewalks (`Z = 0.15 m`, outside `road_union`)
    for side_s in (1.0, -1.0):
        o0, o1 = (0.5 * W_GC_S2 + 3.8, 0.5 * W_GC_S2) if side_s > 0 else (-0.5 * W_GC_S2, -0.5 * W_GC_S2 - 3.8)
        p_gsw = _strip_polygon(GC_S2_PTS, o0, o1, clip_y_min=-10000.0).difference(road_union).intersection(tile_clip)
        root.extrude_shapely(p_gsw, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)
        sw_polys.append(p_gsw)

    # Corner pedestrian & entry courtyard plazas (`Z = 0.15 m`, subtracted by `road_union.buffer(0.05)`!)
    for cx_w, cy_w, rad_c in (
        (-15154.5, -9846.5, 8.5),   # SE corner (left foreground signal pole & stone bollards!)
        (-15157.5, -9814.0, 9.2),   # NE corner (in front of wooden screen wall!)
        (-15187.0, -9802.5, 13.5),  # North entry plaza (conical topiary tree & green gift plinths!)
        (-15206.0, -9834.0, 14.0),  # West service-canopy & red-totem forecourt!
    ):
        px_l, py_l = w2l(cx_w, cy_w)
        p_plz = Point(px_l, py_l).buffer(rad_c, quad_segs=14).difference(road_union.buffer(0.05)).intersection(tile_clip)
        root.extrude_shapely(p_plz, -0.01, 0.15, courtyard_paver, top_mat=courtyard_paver)
        sw_polys.append(p_plz)

    # Sloped pedestrian & driveway transition ramps (`过渡坡口`: Z = 0.01 -> 0.15 m at gate throat & crosswalk landings)
    for rx_w, ry_w, rw, rd, ryaw in (
        (-15153.8, -9831.0, 1.2, 2.8, -0.20),
        (-15145.0, -9832.8, 1.2, 2.8, -0.20),
        (-15147.8, -9830.2, 1.8, 1.2, -0.20),
        (-15150.5, -9841.6, 1.8, 1.2, -0.20),
    ):
        lx_r, ly_r = w2l(rx_w, ry_w)
        root.box((lx_r, ly_r, 0.065), (rw, rd, 0.13), curb_granite, local_yaw=ryaw)

    # 4. Raised Parcel Aprons (`ABP_S_LotApron`, `Z = 0.135 m`) — strictly DIFFERENCED against `road_union.buffer(0.18)` & sidewalks!
    raw_apron = _box_poly_w(-15550.0, -15000.4, -9995.0, -9540.0)
    clean_apron = raw_apron.difference(sh.union_all([road_union.buffer(0.18), *sw_polys])).intersection(tile_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.135, apron_conc, top_mat=apron_conc)

    # 5. Recessed Sidewalk Tree Pits (`树池`, `Z = 0.15..0.20 m`) & Corner Stone Bollards (`挡车圆石柱`)
    for tx_w, ty_w in (
        (-15135.5, -9828.2),
        (-15142.0, -9826.9),
        (-15156.2, -9823.5),
        (-15163.0, -9821.2),
        (-15142.0, -9841.8),
        (-15160.5, -9846.0),
    ):
        lx_t, ly_t = w2l(tx_w, ty_w)
        p_t = root.child((lx_t, ly_t, 0.15), -0.20)
        p_t.box((0.0, 0.0, 0.012), (1.24, 1.24, 0.024), soil_pit)
        for s in (-1.0, 1.0):
            p_t.box((s * 0.64, 0.0, 0.028), (0.08, 1.32, 0.056), curb_granite)
            p_t.box((0.0, s * 0.64, 0.028), (1.16, 0.08, 0.056), curb_granite)

    for bx_w, by_w in ((-15150.2, -9842.0), (-15151.6, -9843.0), (-15153.2, -9844.1), (-15155.0, -9845.2)):
        lx_b, ly_b = w2l(bx_w, by_w)
        root.cylinder((lx_b, ly_b, 0.15), (lx_b, ly_b, 0.72), 0.16, bollard_stone, segments=12)
    for k_b in range(7):
        lx_w, ly_w = w2l(-15198.0 - k_b * 1.9, -9830.5 + k_b * 0.5)
        root.cylinder((lx_w, ly_w, 0.15), (lx_w, ly_w, 0.58), 0.15, bollard_stone, segments=10)
    for k_n in range(6):
        lx_n, ly_n = w2l(-15181.0 - k_n * 1.8, -9809.5 + k_n * 0.85)
        root.cylinder((lx_n, ly_n, 0.15), (lx_n, ly_n, 0.56), 0.14, curb_granite, segments=10)

    # 6. Exposed Ground-Level (`Z = 0.00 m`) Road Wear, Manhole Covers, Stop Lines & 4-Arm Zebra Crosswalks (`S18_facade`!)
    wb_yaw = math.radians(90.0 - 281.38)
    road_wb = root.child((*w2l(-15130.5, -9836.28), 0.0), wb_yaw)
    worn_tracks(road_wb, -115.0, 155.0, (-3.6, -0.2, 3.4), asphalt_wear, seed=27047)
    crack_seals(
        road_wb,
        (
            (3.5, -1.2, 17.5, -1.4),
            (2.0, 2.2, 15.0, 1.9),
            (-24.0, 1.5, 12.0, 1.3),
            (30.0, -2.1, 78.0, -1.8),
        ),
        tar_seam,
        seed=27048,
    )
    for _ in range(20):
        sx = rng.uniform(-110.0, 130.0)
        sy = rng.uniform(-5.4, 5.4)
        road_wb.box((sx, sy, 0.0006), (rng.uniform(2.2, 5.8), rng.uniform(0.9, 2.0), 0.0012), asphalt_patch)

    # Foreground right-center manhole cover (`(-15137.4, -9832.8)`) clearly visible in bottom-right of `S18_facade`!
    for wx_m, wy_m in ((-15137.4, -9832.8), (-15149.2, -9837.5), (-15192.0, -9816.5)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # Immediate foreground white stop line (`s = +7.9 m`), longitudinal lane T-stem (`s = +1.5..+7.9 m`), & 10-bar East Zebra Crosswalk!
    road_wb.box((7.90, 0.35, 0.0020), (0.44, 12.4, 0.0040), paint_faded)
    road_wb.box((4.40, 0.15, 0.0020), (6.80, 0.22, 0.0040), paint_faded)
    for kz in range(10):
        zy_off = -5.5 + kz * 1.22
        road_wb.box((14.6, zy_off, 0.0020), (4.80, 0.56, 0.0040), paint_faded)

    # West, North & South intersection zebra crosswalks + stop lines (`S18_facade` midground!)
    for kz in range(10):
        off_w = -5.4 + kz * 1.20
        zx, zy = w2l(-15196.2 - off_w * 0.38, -9817.8 + off_w * 0.92)
        root.box((zx, zy, 0.0020), (4.4, 0.54, 0.0040), paint_faded, local_yaw=0.40)
    for kz in range(10):
        off_n = -5.6 + kz * 1.24
        zx, zy = w2l(-15167.8 + off_n * 0.88, -9809.8 + off_n * 0.46)
        root.box((zx, zy, 0.0020), (0.54, 4.4, 0.0040), paint_faded, local_yaw=0.48)
    for kz in range(10):
        off_s = -5.6 + kz * 1.24
        zx, zy = w2l(-15186.5 + off_s * 0.88, -9845.2 + off_s * 0.46)
        root.box((zx, zy, 0.0020), (0.54, 4.4, 0.0040), paint_faded, local_yaw=0.48)

    # Centerline yellow markings & lane dashes east to X=-15000 seam and west down Waihuan West Rd
    for k_y in range(14):
        s_e = -126.0 + k_y * 9.0
        if s_e + 4.0 < -2.0:
            road_wb.box((s_e + 2.0, -0.15, 0.0020), (4.2, 0.16, 0.0040), paint_yellow)
            road_wb.box((s_e + 2.0, 3.35, 0.0020), (3.6, 0.14, 0.0040), paint_white)
            road_wb.box((s_e + 2.0, -3.55, 0.0020), (3.6, 0.14, 0.0040), paint_white)

    ave_wnw = root.child((*w2l(-15232.30, -9803.17), 0.0), math.radians(150.5))
    for k_w in range(22):
        sw_d = -18.0 + k_w * 9.2
        ave_wnw.box((sw_d, 0.0, 0.0020), (4.2, 0.16, 0.0040), paint_yellow)
        for off_l in (-3.45, 3.45):
            ave_wnw.box((sw_d, off_l, 0.0020), (3.6, 0.14, 0.0040), paint_white)
