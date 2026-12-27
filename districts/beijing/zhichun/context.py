"""Estimated local-review surroundings for Zhichun Road (`zhichun`).

Provides distant eastern and western Zhichun Road corridor continuations and
north-side urban skyline massing without closing roads or duplicating landmarks.
All coordinates are in the local frame at `origin = (-10519.5, 7159.9, 0.0)`.
"""
from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from blocks import _midrise_block, _palette


def _distant_east_corridor(root, p, asphalt, line, gold):
    """Continue the rising eastern Zhichun Road beyond x = +164 m to the horizon."""
    z_e = 0.68
    # Continuation of main & service road decks from x = 164 to x = 420
    root.box((292.0, 9.7, z_e - 0.12), (256.0, 28.2, 0.24), asphalt)
    root.box((292.0, 13.2, z_e + 0.004), (254.0, 0.14, 0.004), gold)
    for ly in (-3.8, 3.2, 8.2, 18.4, 23.2):
        root.box((292.0, ly, z_e + 0.003), (254.0, 0.12, 0.004), line)
    # Flanking sidewalks & ground pads
    root.box((292.0, -32.0, z_e - 0.10), (256.0, 55.2, 0.44), p["precast_mid"])
    root.box((292.0, 54.0, z_e - 0.10), (256.0, 60.4, 0.44), p["precast_mid"])

    # Varied distant skyline framing the sunlit eastern portal opening (never blocking Line 13 sky!)
    east_blocks = (
        (192.0, -26.0, 38.0, 24.0, 9, "office_blue", "inst_stone", z_e + 0.12, 3.60),
        (246.0, -28.0, 44.0, 26.0, 13, "win_dark", "portal_sunlit", z_e + 0.12, 3.65),
        (308.0, -27.0, 48.0, 25.0, 11, "office_blue", "res_cream", z_e + 0.12, 3.55),
        (372.0, -29.0, 46.0, 28.0, 15, "office_blue", "inst_stone", z_e + 0.12, 3.70),
        (196.0, 43.0, 42.0, 25.0, 11, "office_blue", "portal_sunlit", z_e + 0.12, 3.65),
        (254.0, 45.0, 46.0, 26.0, 14, "win_dark", "inst_stone", z_e + 0.12, 3.68),
        (318.0, 44.0, 50.0, 26.0, 10, "office_blue", "res_cream", z_e + 0.12, 3.55),
        (380.0, 46.0, 44.0, 28.0, 16, "office_blue", "portal_sunlit", z_e + 0.12, 3.72),
    )
    for idx, (bx, by, bw, bd, fl, sk, wk, bz, st) in enumerate(east_blocks):
        _midrise_block(root, p, bx, by, bw, bd, fl, sk, wk, base=bz, step=st, seed=810 + idx)


def _west_and_north_surroundings(root, p, asphalt, line):
    """Continue west of x = -354 m and add north-side urban massing for reflections & side angles."""
    # Western road continuation (x in [-450, -354])
    root.box((-402.0, 18.1, -0.09), (96.0, 39.8, 0.18), asphalt)
    root.box((-402.0, -1.52, 0.003), (95.0, 0.11, 0.003), line)
    root.box((-402.0, -38.0, 0.0), (96.0, 72.4, 0.30), p["precast_mid"])
    root.box((-402.0, 56.0, 0.0), (96.0, 36.0, 0.30), p["precast_mid"])

    # North-side Zhichun Road office/residential blocks across from West sector (y in [+42, +88])
    north_west_blocks = (
        (-388.0, -28.0, 46.0, 26.0, 9, "win_dark", "res_cream", 0.15, 3.30),
        (-336.0, 62.0, 52.0, 26.0, 12, "office_blue", "inst_stone", 0.15, 3.65),
        (-272.0, 64.0, 56.0, 28.0, 15, "office_blue", "portal_sunlit", 0.15, 3.70),
        (-206.0, 62.0, 48.0, 26.0, 11, "win_dark", "inst_stone", 0.15, 3.55),
        (-138.0, 60.0, 50.0, 26.0, 10, "office_blue", "res_cream", 0.15, 3.50),
    )
    for idx, (bx, by, bw, bd, fl, sk, wk, bz, st) in enumerate(north_west_blocks):
        _midrise_block(root, p, bx, by, bw, bd, fl, sk, wk, base=bz, step=st, seed=920 + idx)


def build_context(ir, root):
    p = _palette(ir)
    asphalt = ir.mat("ZC_Ctx_Asphalt", "#45494f", kind="asphalt", rough=0.85)
    line = ir.mat("ZC_Ctx_Line", "#d5d2c8", rough=0.62)
    gold = ir.mat("ZC_Ctx_Gold", "#cfa14a", rough=0.66)
    bark = ir.mat("ZC_Ctx_Bark", "#4f463c", rough=0.88)
    twig = ir.mat("ZC_Ctx_Twig", "#65584a", rough=0.90)
    pines = [
        ir.mat(f"ZC_Ctx_Pine_{i}", c, kind="leaf", rough=0.78)
        for i, c in enumerate(("#243b2d", "#2e4532", "#3a5234"))
    ]

    _distant_east_corridor(root, p, asphalt, line, gold)
    _west_and_north_surroundings(root, p, asphalt, line)

    rng = Random(202602)
    # Roadside winter trees along distant eastern corridor
    for x in range(172, 396, 18):
        xx = x + rng.uniform(-2.0, 2.0)
        winter_street_tree(root.child((xx, -6.2, 0.80)), rng, bark, twig, rng.uniform(0.85, 1.15))
        winter_street_tree(root.child((xx, 25.8, 0.80)), rng, bark, twig, rng.uniform(0.85, 1.15))

    # Background winter trees further west behind the South retaining wall (keep x > -6 clear of evergreen cones!)
    for i in range(6):
        tx = -32.0 + i * 5.2 + rng.uniform(-0.9, 0.9)
        ty = rng.uniform(-15.5, -12.5)
        if i == 1:
            evergreen_cypress(root.child((tx, ty, 4.95), rng.random() * pi), rng, bark, pines,
                              rng.uniform(5.4, 6.8), 1.55)
        else:
            winter_street_tree(root.child((tx, ty, 4.95)), rng, bark, twig, rng.uniform(0.82, 1.05))
