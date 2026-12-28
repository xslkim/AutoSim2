"""Nanyuan Road (南苑路 / 南中轴路) 4-carriageway corridor, Y=-11000 seam & BRT median (`nanyuan-brt`).

World / local coordinate frame (`origin = (-5164.4, -10587.4, 0.0)`, `rotation_deg = 0.0`):
  wx = -5164.4 + lx,  wy = -10587.4 + ly
  Tile bounds `bounds_xy_m = [-6000, -11000, -5000, -10000]` ->
    `lx in [-835.6, +164.4]`,  `ly in [-412.6, +587.4]`.

Four-carriageway south seam at `Y = -11000.0` (`ly = -412.600`), shared 1:1 with F02 `nanyuan-heyi`:
  1. `nanyuan-west-service` (`w241796385`, SB): center `X = -5188.217`, width `7.00 m` -> `[-5191.717, -5184.717]`, bearing `178.07 deg`
  2. `nanyuan-west-main`    (`w241796384`, SB): center `X = -5177.229`, width `11.00 m` -> `[-5182.729, -5171.729]`, bearing `177.84 deg`
  3. `nanyuan-east-main`    (`w1302654949`, NB): center `X = -5145.643`, width `11.00 m` -> `[-5151.143, -5140.143]`, bearing `357.79 deg`
  4. `nanyuan-east-service` (`w1302654950`, NB): center `X = -5136.207`, width `6.00 m` -> `[-5139.207, -5133.207]`, bearing `358.37 deg`
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -5164.4, -10587.4

# Piecewise-linear world-X centerlines at world-Y stations from Y = -11000.0 to Y = -10380.0
WY_STATIONS = (-11000.0, -10909.0, -10738.9, -10732.0, -10638.9, -10587.4, -10566.0, -10493.5, -10380.0)

CX_WEST_SERVICE = (-5188.217, -5191.337, -5198.970, -5199.280, -5203.524, -5204.728, -5204.950, -5205.902, -5211.900)
CX_WEST_MAIN    = (-5177.229, -5180.665, -5187.087, -5187.348, -5190.869, -5192.819, -5193.620, -5196.362, -5200.650)
CX_EAST_MAIN    = (-5145.643, -5149.162, -5155.836, -5156.106, -5159.667, -5161.637, -5162.456, -5165.232, -5169.625)
# East service merges around (-5156.11, -10732.02) and diverges north of (-5159.67, -10638.91) with nose at Y=-10566
CX_EAST_SERVICE = (-5136.207, -5139.370, -5146.944, -5148.200, -5151.600, -5152.950, -5153.200, -5157.729, -5162.520)

W_WEST_SERVICE = 7.00
W_WEST_MAIN = 11.00
W_EAST_MAIN = 11.00
W_EAST_SERVICE = 6.00


def interp_cx(table: tuple[float, ...], wy: float) -> float:
    if wy <= WY_STATIONS[0]:
        return table[0]
    if wy >= WY_STATIONS[-1]:
        return table[-1]
    for i in range(len(WY_STATIONS) - 1):
        y0, y1 = WY_STATIONS[i], WY_STATIONS[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def ribbon_prism(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_prism(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def build_street(ir, root) -> None:
    rng = Random(260401)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYB_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4c4f54", rough=0.83, kind="asphalt")
    asphalt_brt = mat("AsphaltBRT", "#474b51", rough=0.81, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#53565b", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414348", rough=0.78, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#27282a", rough=0.56)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    apron_conc = mat("LotApron", "#77746e", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#949089", rough=0.78)
    sidewalk_alt = mat("SidewalkAlt", "#86827b", rough=0.80)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)
    paint_white = mat("PaintWhite", "#e2dfd5", rough=0.60, kind="paint")
    paint_faded = mat("PaintWhiteFaded", "#bfbcb2", rough=0.68, kind="paint")
    paint_gore = mat("PaintGoreYellow", "#d8a532", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    rail_white = mat("ArchRailWhite", "#ebecee", rough=0.34, metal=0.18, kind="paint")
    rail_base = mat("ArchRailBase", "#4f5256", rough=0.72, metal=0.20)
    barrel_yellow = mat("CrashBarrelYellow", "#e6b122", rough=0.45, kind="paint")
    barrel_black = mat("CrashBarrelBlack", "#25272a", rough=0.65)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f20", rough=0.90)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa, xb = min(wx0, wx1) - OX, max(wx0, wx1) - OX
        ya, yb = min(wy0, wy1) - OY, max(wy0, wy1) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa, xb = min(wx0, wx1) - OX, max(wx0, wx1) - OX
        ya, yb = min(wy0, wy1) - OY, max(wy0, wy1) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade ground seal strictly inside [-6000, -11000, -5000, -10000] covering entire corridor & camera 85m zone
    box_w(-5380.0, -5002.0, -11000.0, -10360.0, -0.36, -0.008, subgrade)
    # Lot aprons east and west of the 4-carriageway corridor
    gap_prism(
        root,
        lambda wy: -5365.0,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.6,
        list(WY_STATIONS),
        -0.006,
        0.140,
        apron_conc,
    )
    gap_prism(
        root,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.2,
        lambda wy: -5004.0,
        list(WY_STATIONS),
        -0.006,
        0.140,
        apron_conc,
    )

    # 2. Four Nanyuan Road Carriageways (continuous from Y = -11000.000 seam to Y = -10380.0)
    ys = list(WY_STATIONS)
    ribbon_prism(root, lambda wy: interp_cx(CX_WEST_SERVICE, wy), 0.5 * W_WEST_SERVICE, ys, -0.05, 0.0, asphalt_service)
    ribbon_prism(root, lambda wy: interp_cx(CX_WEST_MAIN, wy), 0.5 * W_WEST_MAIN, ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: interp_cx(CX_EAST_MAIN, wy), 0.5 * W_EAST_MAIN, ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: interp_cx(CX_EAST_SERVICE, wy), 0.5 * W_EAST_SERVICE, ys, -0.05, 0.0, asphalt_service)

    # Dedicated Central BRT / Bus Corridor Asphalt between West Main east curb & East Main west curb
    gap_prism(
        root,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
        lambda wy: interp_cx(CX_EAST_MAIN, wy) - 0.5 * W_EAST_MAIN,
        ys,
        -0.05,
        0.0,
        asphalt_brt,
    )
    # Main-to-service transitional asphalt throat between -10738.9 and -10566.0
    gap_prism(
        root,
        lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN - 0.2,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE + 0.2,
        [-10738.9, -10638.9, -10587.4, -10566.0],
        -0.048,
        0.0,
        asphalt_service,
    )

    # Cross residential branch streets (Heyi Xili / Dongli Y=-10909, middle branch Y=-10730, north Y=-10494)
    for wy_br in (-10909.0, -10494.0):
        box_w(-5360.0, interp_cx(CX_WEST_SERVICE, wy_br) - 3.4, wy_br - 4.2, wy_br + 4.2, -0.04, 0.0, asphalt_service)
    for wy_ebr in (-10908.8, -10730.0, -10493.6):
        box_w(interp_cx(CX_EAST_SERVICE, wy_ebr) + 2.9, -5004.0, wy_ebr - 4.0, wy_ebr + 4.0, -0.04, 0.0, asphalt_service)

    # 3. Outer Sidewalks (`Z = 0.15 m`) & Main-Service Planted Dividers (`Z = 0.15 m`, exact match at Y = -11000.0)
    # West outer sidewalk
    gap_prism(
        root,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.8,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE,
        ys,
        -0.01,
        0.15,
        sidewalk_paver,
    )
    # West main-service divider island (continuous across Y = -11000.0: [-5184.717, -5182.729])
    for seg_ys in ([-11000.0, -10914.5], [-10903.5, -10500.0], [-10488.0, -10380.0]):
        gap_prism(
            root,
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN,
            seg_ys,
            -0.01,
            0.15,
            curb_granite,
        )
        gap_prism(
            root,
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE + 0.24,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN - 0.24,
            seg_ys,
            0.0,
            0.175,
            hedge_soil,
        )

    # Central median planted strip south of BRT zone (Y in [-11000.0, -10665.0]) so seam Y=-11000 matches F02!
    gap_prism(
        root,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 2.10,
        [-11000.0, -10915.0],
        -0.01,
        0.15,
        curb_granite,
    )
    gap_prism(
        root,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 0.22,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 1.88,
        [-11000.0, -10915.0],
        0.0,
        0.175,
        hedge_soil,
    )
    gap_prism(
        root,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 2.10,
        [-10903.0, -10665.0],
        -0.01,
        0.15,
        curb_granite,
    )

    # East main-service divider island:
    #   - Segment A at south seam: Y in [-11000.0, -10914.5] (`[-5140.143, -5139.207]` at Y=-11000.0!)
    #   - Segment B south of merge: Y in [-10903.5, -10742.0]
    #   - Segment C north of diverge nose (`S16_axis` right foreground!): Y in [-10566.0, -10499.0] & [-10488.0, -10380.0]
    for seg_ys in ([-11000.0, -10914.5], [-10903.5, -10742.0], [-10566.0, -10499.0], [-10488.0, -10380.0]):
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN,
            lambda wy: max(interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.75, interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE),
            seg_ys,
            -0.01,
            0.15,
            curb_granite,
        )
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.20,
            lambda wy: max(interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.55, interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE - 0.20),
            seg_ys,
            0.0,
            0.175,
            hedge_soil,
        )

    # East outer sidewalk (`Z = 0.15 m`) with continuous yellow tactile strip
    for seg_ys in ([-11000.0, -10913.0], [-10904.5, -10734.5], [-10725.5, -10498.0], [-10489.0, -10380.0]):
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.4,
            seg_ys,
            -0.01,
            0.15,
            sidewalk_alt,
        )
        gap_prism(
            root,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.55,
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.90,
            seg_ys,
            0.15,
            0.154,
            tactile_yellow,
        )

    # 4. Shared `beijing_assets.road` Wear, Crack Seals, Asphalt Patches & Manhole Covers around `S16_axis`
    # Heading ~357.8 deg -> yaw = +pi/2 + 0.039 rad aligns local +X of `road_scope` northward along East Main!
    nb_yaw = math.pi * 0.5 + 0.039
    road_nb = root.child((*w2l(-5161.64, -10587.4), 0.0), nb_yaw)
    worn_tracks(road_nb, -135.0, 165.0, (-3.65, 0.0, 3.65, 8.3), asphalt_wear, seed=26041)
    crack_seals(
        road_nb,
        (
            (-36.0, -2.1, 14.0, -1.8),
            (6.0, 1.4, 48.0, 1.7),
            (-18.0, 4.2, 26.0, 3.9),
            (28.0, -3.4, 72.0, -3.1),
        ),
        tar_seam,
        seed=26042,
    )
    for _ in range(26):
        wy_p = rng.uniform(-10720.0, -10440.0)
        wx_p = interp_cx(CX_EAST_MAIN, wy_p) + rng.uniform(-4.8, 8.5)
        pw, pl = rng.uniform(1.1, 2.4), rng.uniform(2.8, 8.2)
        box_w(wx_p - 0.5 * pw, wx_p + 0.5 * pw, wy_p - 0.5 * pl, wy_p + 0.5 * pl, 0.0, 0.0012, asphalt_patch)

    for wx_m, wy_m in ((-5160.2, -10574.0), (-5157.8, -10561.5), (-5165.4, -10552.0), (-5153.2, -10578.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # 5. Lane Markings, V-Gore Diverge Nose & Yellow Crash Barrel (`S16_axis` foreground & right!)
    # Solid white edge lines & dashed lane dividers along East Main & West Main from -10998 to -10390
    for k_seg in range(67):
        wy_a = -10996.0 + k_seg * 9.0
        wy_b = wy_a + 3.8
        if wy_b > -10390.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        em_c = interp_cx(CX_EAST_MAIN, ym)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        for off in (-1.83, 1.83):
            quad_w(em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
            quad_w(wm_c + off - 0.075, wm_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)

    for k_ed in range(30):
        wy0 = -10998.0 + k_ed * 20.3
        wy1 = min(-10390.0, wy0 + 20.3)
        ym = 0.5 * (wy0 + wy1)
        wx_l = interp_cx(CX_EAST_MAIN, ym) - 5.30
        quad_w(wx_l - 0.075, wx_l + 0.075, wy0, wy1, 0.0034, paint_white)

    # Painted white V-gore diverge triangle south of the Y = -10566.0 divider nose (`S16_axis` right!)
    gore_tip_y = -10583.0
    gore_base_y = -10566.2
    x_in0 = interp_cx(CX_EAST_MAIN, gore_tip_y) + 5.35
    x_in1 = interp_cx(CX_EAST_MAIN, gore_base_y) + 5.45
    x_out1 = interp_cx(CX_EAST_SERVICE, gore_base_y) - 2.95
    root.prism([w2l(x_in0, gore_tip_y), w2l(x_in0 + 0.16, gore_tip_y), w2l(x_in1 + 0.16, gore_base_y), w2l(x_in1, gore_base_y)], 0.0, 0.0036, paint_white)
    root.prism([w2l(x_in0, gore_tip_y), w2l(x_in0 + 0.16, gore_tip_y), w2l(x_out1, gore_base_y), w2l(x_out1 - 0.16, gore_base_y)], 0.0, 0.0036, paint_white)
    for kv in range(4):
        yv = gore_tip_y + 3.8 + kv * 3.2
        u = (yv - gore_tip_y) / (gore_base_y - gore_tip_y)
        xa_v = x_in0 + u * (x_in1 - x_in0) + 0.18
        xb_v = x_in0 + u * (x_out1 - x_in0) - 0.18
        if xb_v > xa_v + 0.25:
            quad_w(xa_v, xb_v, yv, yv + 0.22, 0.0036, paint_white)

    # Corrugated yellow crash-attenuator barrel (`黄色防撞桶`) at divider nose `(-5156.55, -10566.6)`
    bx_l, by_l = w2l(-5156.55, -10566.6)
    for ring_i in range(4):
        z_r0 = ring_i * 0.23
        root.cylinder((bx_l, by_l, z_r0), (bx_l, by_l, z_r0 + 0.21), 0.43, barrel_yellow, segments=14)
        root.cylinder((bx_l, by_l, z_r0 + 0.21), (bx_l, by_l, z_r0 + 0.23), 0.40, barrel_black, segments=14)
    root.cylinder((bx_l, by_l, 0.42), (bx_l, by_l, 0.56), 0.436, paint_gore, segments=14)

    # 6. Continuous White Round-Arch Median Guardrail (`白色圆拱护栏`) separating NB Main & BRT lane (`S16_axis` left!)
    # Runs from Y = -10645.0 past `S16_axis` (-10587.4) and under the pedestrian overpass to Y = -10465.0
    panel_len = 3.00
    n_panels = int((-10465.0 - (-10645.0)) / panel_len)
    for p_idx in range(n_panels):
        wy0 = -10645.0 + p_idx * panel_len
        wy1 = wy0 + panel_len
        wx0 = interp_cx(CX_EAST_MAIN, wy0) - 5.56
        wx1 = interp_cx(CX_EAST_MAIN, wy1) - 5.56
        p0x, p0y = w2l(wx0, wy0)
        p1x, p1y = w2l(wx1, wy1)
        # Cast-iron / concrete foot block + vertical end post + white reflective bollard sleeve on every 2nd post
        root.box((p0x, p0y, 0.045), (0.34, 0.22, 0.09), rail_base)
        root.cylinder((p0x, p0y, 0.09), (p0x, p0y, 1.06), 0.036, rail_white, segments=8)
        if p_idx % 2 == 0:
            root.box((p0x + 0.14, p0y, 0.36), (0.07, 0.09, 0.68), rail_white)
            root.box((p0x + 0.145, p0y, 0.58), (0.074, 0.094, 0.10), paint_gore)
        # Lower & upper horizontal white rails
        root.beam((p0x, p0y, 0.18), (p1x, p1y, 0.18), 0.045, 0.045, rail_white)
        root.beam((p0x, p0y, 0.98), (p1x, p1y, 0.98), 0.050, 0.050, rail_white)
        # 7 round-topped vertical arch hoops per 3.0 m panel (`白色圆拱栏片` unmistakable in `S16_axis`!)
        n_hoops = 7
        for h_i in range(n_hoops):
            t_a = (h_i + 0.18) / n_hoops
            t_b = (h_i + 0.82) / n_hoops
            tm = 0.5 * (t_a + t_b)
            ax, ay = p0x + t_a * (p1x - p0x), p0y + t_a * (p1y - p0y)
            bx, by = p0x + t_b * (p1x - p0x), p0y + t_b * (p1y - p0y)
            mx, my = p0x + tm * (p1x - p0x), p0y + tm * (p1y - p0y)
            if wy0 >= -10618.0 and wy1 <= -10515.0:
                root.cylinder((ax, ay, 0.18), (ax, ay, 0.88), 0.015, rail_white, segments=6)
                root.cylinder((bx, by, 0.18), (bx, by, 0.88), 0.015, rail_white, segments=6)
                root.cylinder((ax, ay, 0.88), (mx, my, 0.95), 0.015, rail_white, segments=6)
                root.cylinder((mx, my, 0.95), (bx, by, 0.88), 0.015, rail_white, segments=6)
            else:
                root.box((mx, my, 0.56), (0.026, 0.24, 0.74), rail_white)
