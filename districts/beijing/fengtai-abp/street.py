"""Waihuan West Road (外环西路) & Guangchang South 2nd Road (广场南二路) ABP Campus Intersection (`fengtai-abp`).

World / local coordinate frame (`origin = (-15130.5, -9834.6, 0.0)`, `rotation_deg = 0.0`):
  wx = -15130.5 + lx,  wy = -9834.6 + ly
  Tile bounds `bounds_xy_m = [-16000, -10000, -15000, -9000]` ->
    `lx in [-869.5, +130.5]`,  `ly in [-165.4, +834.6]`.

Exact 1:1 East Seam at `X = -15000.0, Y = -9861.688` (`bearing = 100.98 deg` EB / `280.98 deg` WB), paired with F03 `fengke`:
  - Waihuan West Rd (`w1193270374`, 14.0 m two-way carriageway, `Z = 0.00 m`):
    North curb `[-15000.0, -9854.557]`, Centerline `[-15000.0, -9861.688]`, South curb `[-15000.0, -9868.819]`.
  - Follows real OSM geometry westward through `S18_facade` `(-15130.5, -9834.6)` into the 4-way signalized intersection
    with Guangchang South 2nd Rd (`广场南二路 w58645691`) at `(-15176.798, -9826.964)`, then continues WNW through
    `(-15232.30, -9803.17)` and Guangchang South 3rd Rd (`广场南三路 w58645747`) at `(-15369.52, -9723.10)` to `(-15562.60, -9613.50)`.
"""

from __future__ import annotations

import math
from random import Random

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


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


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
) -> None:
    """Build offset strip along a 2D polyline; supports exact vertical seam cut at `X = clip_x_max` or `Y = clip_y_min`."""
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
        nx, ny = -dy / length, dx / length  # Left-hand unit normal (+Y North for Eastbound +X)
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
    scope.prism(edge_l + list(reversed(edge_r)), z0, z1, mat, cap_bottom=False, cap_top=True)


def build_street(ir, root) -> None:
    rng = Random(260404)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"ABP_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#53565b", rough=0.83, kind="asphalt")
    asphalt_lane = mat("AsphaltCampus", "#5a5d62", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#46484d", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3f4146", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7c7973", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#95918a", rough=0.78)
    courtyard_paver = mat("CourtyardGranite", "#89857e", rough=0.76)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    bollard_stone = mat("BollardStone", "#9e9b94", rough=0.72, kind="stone")
    paint_white = mat("PaintWhite", "#dcd9cf", rough=0.62, kind="paint")
    paint_faded = mat("PaintZebraFaded", "#b8b5ac", rough=0.70, kind="paint")
    paint_yellow = mat("PaintDividerYellow", "#d6a434", rough=0.60, kind="paint")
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

    # 1. Ground subgrade & ABP campus lot aprons strictly inside [-16000, -10000, -15000, -9000]
    box_w(-15580.0, -15000.0, -9998.0, -9530.0, -0.36, -0.008, subgrade)
    box_w(-15380.0, -15000.4, -9940.0, -9690.0, -0.006, 0.135, apron_conc)

    # 2. Waihuan West Rd (`w1193270374`, 14.0 m wide, exact East seam cut at X = -15000.0, Y = -9861.688!)
    polyline_strip(root, WAIHUAN_ABP_PTS, 0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN, -0.05, 0.0, asphalt, clip_x_max=-15000.0)
    # North & South sidewalks (`Z = 0.15 m`, exact seam match `[-9854.557, -9851.0]` & `[-9872.3, -9868.819]`)
    # Split sidewalks into East-of-intersection & West-of-intersection segments so Guangchang S 2nd Rd throat stays flush at Z=0!
    east_seg = WAIHUAN_ABP_PTS[3:]
    west_seg = WAIHUAN_ABP_PTS[:4]
    # Trim 11 m back from intersection center `(-15176.80, -9826.96)` so the 4-way junction table is completely clear at Z=0!
    east_sw = ((-15159.0, -9830.55),) + WAIHUAN_ABP_PTS[4:]
    west_sw = WAIHUAN_ABP_PTS[:3] + ((-15193.0, -9819.85),)
    for seg_pts, clip_xm in ((east_sw, -15000.0), (west_sw, None)):
        polyline_strip(root, seg_pts, 0.5 * W_WAIHUAN + 4.0, 0.5 * W_WAIHUAN, -0.01, 0.15, sidewalk_paver, clip_x_max=clip_xm)
        polyline_strip(root, seg_pts, -0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN - 4.0, -0.01, 0.15, sidewalk_paver, clip_x_max=clip_xm)
        polyline_strip(root, seg_pts, 0.5 * W_WAIHUAN + 1.8, 0.5 * W_WAIHUAN + 1.45, 0.15, 0.154, tactile_yellow, clip_x_max=clip_xm)

    # 3. Cross Avenue: Guangchang South 2nd Rd (`广场南二路 w58645691`, 15.0 m wide) & 4-Way Signalized Intersection Table
    polyline_strip(root, GC_S2_PTS, 0.5 * W_GC_S2, -0.5 * W_GC_S2, -0.05, 0.0, asphalt, clip_y_min=-10000.0)
    # Flared 4-way intersection asphalt table around `(-15176.80, -9826.96)` (`S18_facade` center midground!)
    ix_c, iy_c = w2l(-15176.80, -9826.96)
    root.cylinder((ix_c, iy_c, -0.048), (ix_c, iy_c, 0.0), 21.5, asphalt, segments=24)
    # Rounded corner pedestrian plazas & entry courtyards at the 4 corners of the intersection (`Z = 0.15 m`)
    for cx_w, cy_w, rad_c in (
        (-15153.5, -9843.2, 6.2),   # SE corner (left foreground signal pole & stone bollards in `S18_facade`!)
        (-15153.0, -9816.8, 7.5),   # NE corner (right wooden entrance wall & street trees in `S18_facade`!)
        (-15186.5, -9804.5, 9.5),   # North/NW entry plaza (conical topiary tree & green gift plinths in `S18_facade`!)
        (-15201.5, -9833.5, 8.5),   # West/SW plaza (in front of red monolith & canopy pavilion in `S18_facade`!)
    ):
        px_l, py_l = w2l(cx_w, cy_w)
        root.cylinder((px_l, py_l, -0.01), (px_l, py_l, 0.15), rad_c, courtyard_paver, segments=18)

    # Internal ABP Campus Courtyard Drives (`w365300124` East matrix & West courtyard access lanes)
    box_w(-15066.0, -15002.0, -9816.0, -9808.0, -0.04, 0.0, asphalt_lane)
    box_w(-15064.0, -15056.0, -9842.0, -9735.0, -0.04, 0.0, asphalt_lane)

    # 4. Corner Stone Bollards (`路口挡车圆石柱`, `S18_facade` left foreground & north courtyard & west plaza!)
    # Left foreground SE corner cylindrical granite bollards (`(-15150.5, -9839.8)`..`(-15155.0, -9843.0)`)
    for bx_w, by_w in ((-15149.8, -9839.4), (-15151.0, -9840.3), (-15152.4, -9841.3), (-15154.0, -9842.4)):
        lx_b, ly_b = w2l(bx_w, by_w)
        root.cylinder((lx_b, ly_b, 0.15), (lx_b, ly_b, 0.72), 0.16, bollard_stone, segments=12)
    # West corner bollards (`S18_facade` center-left in front of red totem!) & North courtyard bollards
    for k_b in range(7):
        lx_w, ly_w = w2l(-15195.0 - k_b * 1.9, -9828.5 + k_b * 0.6)
        root.cylinder((lx_w, ly_w, 0.15), (lx_w, ly_w, 0.58), 0.15, bollard_stone, segments=10)
    for k_n in range(6):
        lx_n, ly_n = w2l(-15180.0 - k_n * 1.8, -9810.8 + k_n * 0.8)
        root.cylinder((lx_n, ly_n, 0.15), (lx_n, ly_n, 0.56), 0.14, curb_granite, segments=10)

    # 5. Shared `beijing_assets.road` Wear, Foreground Manhole Cover, Stop Line & Faded Zebra Crosswalks (`S18_facade`!)
    # Waihuan West Rd heading at `S18_facade` is ~281.38 deg -> `yaw = math.radians(90.0 - 281.38) = -3.3402 rad` (+X along WB!)
    wb_yaw = math.radians(90.0 - 281.38)
    road_wb = root.child((*w2l(-15130.5, -9836.28), 0.0), wb_yaw)
    worn_tracks(road_wb, -95.0, 145.0, (-3.6, -0.2, 3.4), asphalt_wear, seed=26047)
    crack_seals(
        road_wb,
        (
            (4.0, -0.8, 18.0, -0.9),
            (-22.0, 1.5, 14.0, 1.3),
            (32.0, -2.1, 74.0, -1.8),
        ),
        tar_seam,
        seed=26048,
    )
    for _ in range(16):
        sx = rng.uniform(-80.0, 120.0)
        sy = rng.uniform(-5.5, 5.5)
        road_wb.box((sx, sy, 0.0006), (rng.uniform(2.2, 5.8), rng.uniform(0.9, 2.0), 0.0012), asphalt_patch)

    # Prominent cast-iron manhole cover in immediate right-center foreground of `S18_facade` (`(-15137.4, -9832.4)`)!
    for wx_m, wy_m in ((-15137.4, -9832.4), (-15149.0, -9835.0), (-15192.0, -9816.5)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # Immediate foreground faded white stop line (`s = +7.8 m`), lane-divider stem (`s = +2..+7.8 m`), & wide zebra crosswalk (`s = +13..+18.2 m`)!
    road_wb.box((7.85, 0.6, 0.0018), (0.42, 11.8, 0.0036), paint_faded)
    road_wb.box((4.60, 0.25, 0.0018), (6.40, 0.22, 0.0036), paint_faded)
    for kz in range(10):
        zy_off = -5.4 + kz * 1.22
        road_wb.box((15.8, zy_off, 0.0018), (4.60, 0.56, 0.0036), paint_faded)
    # West-side & North-side intersection zebra crosswalks (`S18_facade` midground!)
    for kz in range(9):
        off_w = -5.0 + kz * 1.25
        zx, zy = w2l(-15195.5 - off_w * 0.22, -9818.5 + off_w * 0.96)
        root.box((zx, zy, 0.0018), (4.2, 0.54, 0.0036), paint_faded, local_yaw=0.22)
    for kz in range(9):
        off_n = -5.2 + kz * 1.30
        zx, zy = w2l(-15169.5 + off_n * 0.88, -9812.5 + off_n * 0.46)
        root.box((zx, zy, 0.0018), (0.54, 4.2, 0.0036), paint_faded, local_yaw=0.48)

    # Yellow centerline markings east of stop line (`X in [-15120, -15001]`) & west of intersection (`X in [-15365, -15205]`)
    for k_y in range(13):
        s_e = -118.0 + k_y * 9.0
        if s_e + 4.0 < -4.0:
            road_wb.box((s_e + 2.0, -1.55, 0.0018), (4.0, 0.15, 0.0036), paint_yellow)
            road_wb.box((s_e + 2.0, 2.05, 0.0018), (3.6, 0.14, 0.0036), paint_white)
