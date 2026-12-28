"""Winter broadleaf trees, median shrubs (`beijing_assets.foliage`), sign gantries & traffic (`beijing_assets.traffic`) for `jinchan`."""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import PLAZA_Z


def _cantilever_sign_back(root, pole_mat, panel_mat, x: float, y: float) -> None:
    """Silver twin-arm cantilevered traffic sign pole seen in `E14_axis` left foreground & `E14_facade` right edge!"""
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.14, pole_mat, 12)
    s.beam((0.0, 0.0, 6.15), (4.6, 0.0, 6.15), 0.12, 0.14, pole_mat)
    s.beam((0.0, 0.0, 5.15), (4.6, 0.0, 5.15), 0.12, 0.14, pole_mat)
    s.box((2.95, 0.08, 5.65), (3.15, 0.06, 1.55), panel_mat)


def _twin_arm_avenue_lamp(root, pole_mat, emit_mat, x: float, y: float) -> None:
    p = root.child((x, y, 0.20))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_mat, 10, r2=0.07)
    for sx in (-1.0, 1.0):
        p.beam((0.0, 0.0, 9.7), (sx * 2.1, 0.0, 10.8), 0.05, 0.06, pole_mat)
        p.box((sx * 2.2, 0.0, 10.78), (0.42, 0.18, 0.05), emit_mat)


def build_env(ir, root) -> None:
    bark = ir.mat("JC_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JC_E_Twig", "#706558", rough=0.84)
    pole_silver = ir.mat("JC_E_PoleSilver", "#b8bec4", kind="metal", rough=0.34, metal=0.62)
    panel_grey = ir.mat("JC_E_SignBack", "#8d949b", kind="metal", rough=0.45, metal=0.48)
    lamp_emit = ir.mat("JC_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    shrub_mats = (
        ir.mat("JC_E_WinterShrub0", "#4d4332", kind="leaf", rough=0.86),
        ir.mat("JC_E_WinterShrub1", "#5f533e", kind="leaf", rough=0.83),
        ir.mat("JC_E_WinterShrub2", "#6e6149", kind="leaf", rough=0.80),
    )

    # 1. Wide Central Median Dormant Winter Shrub Belt (`lx = -291.8, ly in [245, 490]`, `E14_axis` right foreground!)
    root.box((-291.8, 367.5, 0.62), (5.4, 245.0, 0.88), shrub_mats[0])
    root.box((-291.8, 367.5, 1.02), (4.6, 244.0, 0.24), shrub_mats[1])
    hedge_fringe(root.child((-291.8, 420.0, 0.20), pi * 0.5), Random(61311), twig, shrub_mats, 68.0, 5.4, 0.96)

    # 2. West Grass Verge Winter Broadleaf Trees (`lx = -309.4`), including the exact `E14_facade` hero tree at `ly = 414.2`!
    west_tree_ys = (374.0, 392.0, 414.2, 434.0, 456.5, 474.0, 487.5)
    for idx, ty in enumerate(west_tree_ys):
        near = 405.0 <= ty <= 478.0
        winter_street_tree(
            root.child((-309.4, ty, 0.16)),
            Random(61320 + idx),
            bark,
            twig,
            scale=1.18 if abs(ty - 414.2) < 1.0 else (0.94 if near else 0.88),
            fine_branches=near,
            trunk_sides=16 if abs(ty - 414.2) < 1.0 else (12 if near else 9),
        )

    # Sparse young winter trees across Happy Valley Entrance Plaza (`E14_facade` midground!) & East sidewalk
    for idx, (px, py, sc) in enumerate((
        (-344.0, 422.0, 0.82),
        (-342.0, 441.0, 0.84),
        (-336.0, 478.0, 0.88),
        (-326.0, 485.0, 0.86),
        (-291.8, 442.0, 0.78),
        (-291.8, 468.0, 0.78),
        (-266.0, 432.0, 0.90),
        (-266.0, 462.0, 0.90),
    )):
        winter_street_tree(root.child((px, py, PLAZA_Z)), Random(61350 + idx), bark, twig, scale=sc, fine_branches=True, trunk_sides=12)

    # 3. Cantilevered Silver Sign Poles & Streetlights (`E14_axis` left foreground & `E14_facade` left/right edges!)
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 463.2)
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 421.4)
    root.cylinder((-307.5, 408.6, 0.16), (-307.5, 408.6, 8.8), 0.11, pole_silver, 10)
    for ly_l in (368.0, 408.0, 448.0, 486.0):
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -291.8, ly_l)


def _white_minivan(scope, m) -> None:
    """White commercial minivan approaching camera in `E14_axis` right-center (`(-299.2, 464.5)`)!"""
    scope.box((0.0, 0.0, 0.62), (4.35, 1.68, 0.60), m["pearl"])
    scope.box((0.0, 0.0, 1.38), (4.22, 1.64, 0.98), m["pearl"])
    scope.box((0.05, 0.0, 1.44), (3.78, 1.68, 0.62), m["windshield"])
    for ax in (-1.35, 1.35):
        for sy in (-0.78, 0.78):
            scope.cylinder((ax, sy - 0.10, 0.32), (ax, sy + 0.10, 0.32), 0.32, m["rubber"], 12)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="JC_T_")
    north_yaw = pi * 0.5
    south_yaw = -pi * 0.5
    west_yaw = pi

    # 1. `E14_axis` Foreground Oncoming White Minivan (`(-298.8, 465.2)`, clear of overpass!) & Sidecar / Avenue Cars
    _white_minivan(root.child((-298.8, 465.2, 0.0), south_yaw), m)
    cycle(root.child((-296.8, 469.5, 0.0), south_yaw), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    car(root.child((-300.8, 486.0, 0.0), south_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-315.2, 484.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    # East carriageway cars
    car(root.child((-284.2, 466.0, 0.0), north_yaw), m, m["pearl"], tall=True)
    car(root.child((-280.8, 482.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)

    # 2. `E14_facade` Row of Parked E-Bikes, Scooters & Yellow Shared Bikes along West Bike-Lane / Plaza Edge (`lx = -318.4`)!
    ebike_rows = (
        (398.5, "pearl"), (400.2, "ink"), (402.0, "clay"), (404.2, "pearl"),
        (407.5, "ink"), (410.0, "pearl"), (413.2, "clay"), (415.6, "pearl"),
        (420.5, "ink"), (426.8, "sun"), (428.5, "sun"), (433.5, "pearl"),
    )
    for ey_b, col_b in ebike_rows:
        cycle(root.child((-318.4, ey_b, 0.0), west_yaw + 0.18), m, m[col_b], electric=(col_b != "sun"), rider=None)

    # 3. Grounded Winter Pedestrians along West Plaza & Bikeway (`E14_axis` left & `E14_facade` plaza!)
    pedestrian(root.child((-314.8, 461.5, 0.0), south_yaw), m, m["ink"], m["ink"], index=0, winter=True)
    pedestrian(root.child((-336.0, 424.0, PLAZA_Z), west_yaw), m, m["ink"], m["denim"], index=1, winter=True)
    pedestrian(root.child((-338.5, 426.5, PLAZA_Z), west_yaw), m, m["clay"], m["ink"], index=2, winter=True)
    pedestrian(root.child((-352.0, 444.0, PLAZA_Z), north_yaw), m, m["sage"], m["denim"], index=3, winter=True)
