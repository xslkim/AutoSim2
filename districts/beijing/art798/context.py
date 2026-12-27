"""Estimated local-review surroundings for 798 Art Zone (`art798`).

Extends cut-off perimeter road corridors and distant industrial/residential massing
within the 80 m preview margin outside `bounds_xy_m = [2000, 8000, 3000, 9000]`
(local `lx in [-974, +186]`, `ly in [-337, +823]`) without blocking roads or
duplicating hero landmarks.
"""

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, summer_sophora, winter_street_tree
from street import SECTOR_B_ORIGIN, SECTOR_B_YAW, SECTOR_C_ORIGIN, SECTOR_C_YAW


def _simple_context_slab(scope, xc, yc, w, d, h, wall_mat, trim_mat, glass_mats, seed=1):
    """Clean distant urban/industrial massing block for horizon & glass reflections."""
    rng = Random(seed)
    scope.box((xc, yc, 0.5 * h), (w, d, h), wall_mat)
    scope.box((xc, yc, h + 0.16), (w + 0.36, d + 0.36, 0.30), trim_mat)
    n_fl = max(2, int(h // 3.5))
    n_bx = max(3, int(w // 5.2))
    step_x = w / n_bx
    for face_s, fy, sgn in ((True, yc - 0.5 * d, -1.0), (False, yc + 0.5 * d, 1.0)):
        for k in range(n_bx):
            wx = xc - 0.5 * w + (k + 0.5) * step_x
            ww = step_x * 0.56
            for fl in range(n_fl):
                z0 = 1.0 + fl * 3.45
                if z0 + 1.85 < h - 0.35:
                    gm = glass_mats[(k + fl + rng.randrange(2)) % len(glass_mats)]
                    if face_s:
                        scope.quad((wx - 0.5 * ww, fy - 0.06, z0), (wx + 0.5 * ww, fy - 0.06, z0),
                                   (wx + 0.5 * ww, fy - 0.06, z0 + 1.75), (wx - 0.5 * ww, fy - 0.06, z0 + 1.75), gm)
                    else:
                        scope.quad((wx + 0.5 * ww, fy + 0.06, z0), (wx - 0.5 * ww, fy + 0.06, z0),
                                   (wx - 0.5 * ww, fy + 0.06, z0 + 1.75), (wx + 0.5 * ww, fy + 0.06, z0 + 1.75), gm)


def build_context(ir, root) -> None:
    asphalt = ir.mat("A798_Ctx_Asphalt", "#4d5055", kind="asphalt", rough=0.85)
    paver = ir.mat("A798_Ctx_Paver", "#8f8d86", rough=0.78)
    line_w = ir.mat("A798_Ctx_White", "#d5d1c6", rough=0.64)
    brick_red = ir.mat("A798_Ctx_BrickRed", "#8e5140", rough=0.82)
    brick_grey = ir.mat("A798_Ctx_BrickGrey", "#787570", rough=0.84)
    res_beige = ir.mat("A798_Ctx_ResBeige", "#c8bfae", rough=0.72)
    res_pale = ir.mat("A798_Ctx_ResPale", "#c6cbd0", rough=0.70)
    trim = ir.mat("A798_Ctx_Trim", "#afa99e", rough=0.76)
    bark = ir.mat("A798_Ctx_Bark", "#4f463c", rough=0.89)
    twig = ir.mat("A798_Ctx_Twig", "#65584b", rough=0.88)
    glass_mats = [
        ir.mat(f"A798_Ctx_Glass{i}", c, kind="facade_glass", rough=0.14 + 0.02 * i, metal=0.34)
        for i, c in enumerate(("#3e4f5c", "#4b5e6c", "#374752"))
    ]
    summer_leaves = [
        ir.mat(f"A798_Ctx_Leaf{i}", c, kind="leaf", rough=0.72)
        for i, c in enumerate(("#2d4a26", "#3d5e31", "#4f723b"))
    ]
    pines = [
        ir.mat(f"A798_Ctx_Pine{i}", c, kind="leaf", rough=0.78)
        for i, c in enumerate(("#233a2b", "#2f4733", "#3b5437"))
    ]
    rng = Random(798901)

    # 1. East continuation beyond X = 3000 m (`lx in [+106.0, +174.0]`) toward 751 D-Park
    root.box((140.0, -5.1, -0.08), (68.0, 13.8, 0.16), asphalt)
    root.box((140.0, -5.1, 0.003), (66.0, 0.13, 0.003), line_w)
    root.box((140.0, 42.0, -0.05), (68.0, 80.0, 0.36), paver)
    root.box((140.0, -38.0, -0.05), (68.0, 52.0, 0.36), paver)
    for idx, (bx, by, bw, bd, bh, wm) in enumerate((
        (128.0, 26.0, 34.0, 28.0, 11.5, brick_red),
        (160.0, 32.0, 24.0, 30.0, 14.0, brick_grey),
        (134.0, -34.0, 40.0, 26.0, 10.8, brick_grey),
    )):
        _simple_context_slab(root, bx, by, bw, bd, bh, wm, trim, glass_mats, seed=810 + idx)
    for tx in range(112, 170, 16):
        winter_street_tree(root.child((tx, 3.0, 0.15)), rng, bark, twig, rng.uniform(0.9, 1.1))
        winter_street_tree(root.child((tx, -13.4, 0.15)), rng, bark, twig, rng.uniform(0.9, 1.1))

    # 2. Distant North skyline behind Sector A north alley termination (`ly in [+232.0, +288.0]`)
    for idx, (bx, by, bw, bd, bh, wm) in enumerate((
        (-52.0, 256.0, 38.0, 24.0, 24.0, res_beige),
        (6.0, 268.0, 42.0, 24.0, 28.5, res_pale),
        (58.0, 254.0, 36.0, 24.0, 21.0, brick_grey),
    )):
        _simple_context_slab(root, bx, by, bw, bd, bh, wm, trim, glass_mats, seed=820 + idx)

    # 3. South continuation behind Sector B UCCA (`ly in [-322.0, -257.5]`, `lx in [-310.0, -70.0]`)
    root.box((-190.0, -288.0, -0.05), (236.0, 60.0, 0.36), paver)
    for idx, (bx, by, bw, bd, bh, wm) in enumerate((
        (-135.0, -284.0, 52.0, 26.0, 13.5, brick_red),
        (-205.0, -288.0, 56.0, 28.0, 15.0, brick_grey),
        (-274.0, -284.0, 46.0, 26.0, 18.5, res_beige),
    )):
        _simple_context_slab(root, bx, by, bw, bd, bh, wm, trim, glass_mats, seed=830 + idx)
    for tx in range(-280, -90, 24):
        summer_sophora(root.child((tx, -264.0, 0.15)), rng, bark, twig, summer_leaves,
                       scale=rng.uniform(0.95, 1.15), distant=True)

    # 4. Far Western Horizon along Jiuxianqiao North Rd beyond X = 2000 m (`lx in [-962.0, -894.5]`)
    # At lx = -928, Jiuxianqiao N Rd axis (from (-235.2, 204.6) at 181.40 deg) sits near ly = +187.7
    root.box((-928.0, 184.0, -0.08), (66.0, 20.0, 0.16), asphalt)
    root.box((-928.0, 220.0, -0.05), (66.0, 50.0, 0.36), paver)
    root.box((-928.0, 148.0, -0.05), (66.0, 50.0, 0.36), paver)
    for idx, (bx, by, bw, bd, bh, wm) in enumerate((
        (-926.0, 224.0, 34.0, 24.0, 42.0, res_pale),
        (-932.0, 148.0, 36.0, 24.0, 36.0, res_beige),
    )):
        _simple_context_slab(root, bx, by, bw, bd, bh, wm, trim, glass_mats, seed=840 + idx)
    for tx in (-950.0, -926.0, -904.0):
        winter_street_tree(root.child((tx, 195.5, 0.15)), rng, bark, twig, 1.05)
        evergreen_cypress(root.child((tx + 6.0, 197.0, 0.15), rng.random() * pi), rng, bark, pines, 7.6, 1.5)
