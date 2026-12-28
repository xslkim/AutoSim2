"""White-limed winter street trees (`beijing_assets.foliage`) & grounded vehicles (`beijing_assets.traffic`) for C11 `gaobeidian`."""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, palette as traffic_palette, pedestrian
from street import site_a_scope, site_b_scope


def _silver_service_lamp(scope, pole_mat, emit_mat, x: float, y: float) -> None:
    p = scope.child((x, y, 0.16))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 8.8), 0.11, pole_mat, 10, r2=0.065)
    p.beam((0.0, 0.0, 8.55), (0.0, 1.85, 8.85), 0.07, 0.08, pole_mat)
    p.box((0.0, 1.95, 8.84), (0.24, 0.48, 0.08), pole_mat)
    p.box((0.0, 1.95, 8.79), (0.18, 0.40, 0.025), emit_mat)


def build_env(ir, root) -> None:
    bark = ir.mat("GBD_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("GBD_E_Twig", "#706558", rough=0.84)
    lime_white = ir.mat("GBD_E_TrunkLime", "#ecebe6", kind="paint", rough=0.76)
    pole_silver = ir.mat("GBD_E_PoleSilver", "#b8bec4", kind="metal", rough=0.36, metal=0.58)
    lamp_emit = ir.mat("GBD_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    pine_mats = (
        ir.mat("GBD_E_Pine0", "#223424", kind="leaf", rough=0.82),
        ir.mat("GBD_E_Pine1", "#2e4430", kind="leaf", rough=0.79),
        ir.mat("GBD_E_Pine2", "#3a543b", kind="leaf", rough=0.76),
    )

    # -------------------------------------------------------------------------
    # Sub-Site A (`E12_axis`): Double Colonnade of White-Limed Winter Trees & Park Conifers!
    # -------------------------------------------------------------------------
    sa = site_a_scope(root)
    for idx, tx in enumerate(range(-60, 226, 9)):
        near = -14 <= tx <= 58
        # Curbside white-limed winter broadleaf colonnade (`ya = -5.85`, signature foreground of `E12_axis`!)
        winter_street_tree(
            sa.child((float(tx), -5.85, 0.16)),
            Random(61130 + idx),
            bark,
            twig,
            scale=1.16 if near else 1.06,
            fine_branches=near,
            trunk_sides=16 if near else 9,
            lime=lime_white,
        )
        # Second park-edge white-limed tree row (`ya = -10.8`)
        if idx % 2 == 0:
            winter_street_tree(
                sa.child((float(tx) + 3.5, -10.8, 0.25)),
                Random(61180 + idx),
                bark,
                twig,
                scale=1.02,
                trunk_sides=12 if near else 9,
                lime=lime_white,
            )

    # Dark-green evergreen pines/cypresses along the right park berm (`ya in [-21, -13]`, `E12_axis` right!)
    for idx, px in enumerate(range(-32, 210, 14)):
        evergreen_cypress(
            sa.child((float(px), -15.5 - (idx % 3) * 2.4, 0.65)),
            Random(61230 + idx),
            bark,
            pine_mats,
            height=8.4,
            radius=1.75,
        )

    for lx_s in (-36.0, 4.0, 44.0, 84.0, 124.0, 164.0, 204.0):
        _silver_service_lamp(sa, pole_silver, lamp_emit, lx_s, -6.10)

    # -------------------------------------------------------------------------
    # Sub-Site B (`E12_facade`): Sparse Young Winter Saplings & Stone Courtyard Accents
    # -------------------------------------------------------------------------
    sb = site_b_scope(root)
    for idx, (tx, ty, sc) in enumerate((
        (19.2, 20.5, 0.78),
        (20.0, -14.8, 0.76),
        (20.2, -24.5, 0.76),
        (20.5, -34.8, 0.82),
        (48.0, 8.2, 0.74),
        (68.0, -8.2, 0.74),
    )):
        winter_street_tree(
            sb.child((tx, ty, 0.14)),
            Random(61280 + idx),
            bark,
            twig,
            scale=sc,
            fine_branches=(tx < 25.0),
            trunk_sides=12,
        )


def _expressway_coach_bus(scope, m, gold_mat, roof_mat) -> None:
    """Golden-champagne intercity coach bus on Jingtong Expressway (`E12_axis` center-left!)."""
    scope.box((0.0, 0.0, 1.85), (11.6, 2.48, 2.75), gold_mat)
    scope.box((0.0, 0.0, 3.30), (11.2, 2.34, 0.24), roof_mat)
    scope.box((0.0, 0.0, 2.25), (10.9, 2.52, 1.05), m["windshield"])
    for ax in (-3.4, 3.2):
        for sy in (-1.12, 1.12):
            scope.cylinder((ax, sy - 0.14, 0.48), (ax, sy + 0.14, 0.48), 0.48, m["rubber"], 16)


def _classical_forecourt_minivan(scope, m) -> None:
    """Two-tone white-and-blue-grey passenger van on far left of `E12_facade` forecourt (angled clear of archway!)."""
    scope.box((0.0, 0.0, 0.65), (5.05, 1.88, 0.62), m["slate"])
    scope.box((0.0, 0.0, 1.48), (4.96, 1.84, 1.12), m["pearl"])
    scope.box((0.1, 0.0, 1.54), (4.45, 1.88, 0.66), m["windshield"])
    for ax in (-1.55, 1.55):
        for sy in (-0.86, 0.86):
            scope.cylinder((ax, sy - 0.11, 0.36), (ax, sy + 0.11, 0.36), 0.36, m["rubber"], 14)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="GBD_T_")
    coach_gold = ir.mat("GBD_T_CoachGold", "#baa472", kind="paint", rough=0.30, metal=0.32)

    # 1. Sub-Site A (`E12_axis`): Golden coach bus & cars on Jingtong Expressway + pedestrian by white-limed trees!
    sa = site_a_scope(root)
    _expressway_coach_bus(sa.child((42.0, 7.8, 0.08), 0.0), m, coach_gold, m["bone"])
    car(sa.child((64.0, 11.2, 0.08), 0.0), m, m["pearl"], tall=False)
    car(sa.child((88.0, 7.8, 0.08), 0.0), m, m["charcoal_car"], tall=True)
    car(sa.child((56.0, 18.8, 0.08), pi), m, m["silver_warm"], tall=False)
    car(sa.child((108.0, -0.2, 0.0), 0.0), m, m["pearl"], tall=False)
    # Dark-coated winter pedestrian walking east along the tree-lined right sidewalk (`xa = 26.5, ya = -7.3`, `E12_axis` right!)
    pedestrian(sa.child((26.5, -7.3, 0.16), 0.0), m, m["ink"], m["ink"], index=0, winter=True)

    # 2. Sub-Site B (`E12_facade`): Forecourt white sedan, left minivan & right parked dark SUV!
    sb = site_b_scope(root)
    # White sedan turning gently across forecourt (`(14.5, 0.8)` — keeps all 3 portals & inner vista visible!)
    car(sb.child((14.5, 0.8, 0.0), 0.28), m, m["pearl"], tall=False)
    # Left white-over-slate van (`(8.8, 6.2)` angled SW)
    _classical_forecourt_minivan(sb.child((8.8, 6.2, 0.0), -2.35), m)
    # Right dark charcoal SUV parked before right 2F wing (`(20.6, -15.2)` matching `E12_facade` right!)
    car(sb.child((20.6, -15.2, 0.0), 0.72), m, m["charcoal_car"], tall=True)
    # Distant cars & pedestrians inside the antique street beyond the archway
    car(sb.child((56.0, -1.5, 0.0), 0.0), m, m["bone"], tall=False)
    pedestrian(sb.child((35.0, 6.6, 0.15), 0.0), m, m["clay"], m["denim"], index=1, winter=True)
