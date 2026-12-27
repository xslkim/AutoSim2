"""Estimated local-review surroundings for 751 D-Park (`art751`).

Extends the western 751 North Road corridor across the shared `X = 3000 m` tile border
(`lx in [-220, -145]`, toward `art798`) and fills distant eastern/northern industrial
skyline massing within the 80 m preview margin (`lx in [-225, +935]`, `ly in [-358, +802]`)
without blocking roads or duplicating hero landmarks.
"""

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree


def _ctx_factory_slab(scope, xc, yc, w, d, h, wall_mat, trim_mat, glass_mats, seed=1):
    rng = Random(seed)
    scope.box((xc, yc, 0.5 * h), (w, d, h), wall_mat)
    scope.box((xc, yc, h + 0.16), (w + 0.34, d + 0.34, 0.30), trim_mat)
    n_fl = max(2, int(h // 3.7))
    n_bx = max(3, int(w // 5.5))
    step_x = w / n_bx
    for face_s, fy, sgn in ((True, yc - 0.5 * d, -1.0), (False, yc + 0.5 * d, 1.0)):
        for k in range(n_bx):
            wx = xc - 0.5 * w + (k + 0.5) * step_x
            ww = step_x * 0.56
            for fl in range(n_fl):
                z0 = 1.05 + fl * 3.60
                if z0 + 1.85 < h - 0.35:
                    gm = glass_mats[(k + fl + rng.randrange(2)) % len(glass_mats)]
                    if face_s:
                        scope.quad((wx - 0.5 * ww, fy - 0.06, z0), (wx + 0.5 * ww, fy - 0.06, z0),
                                   (wx + 0.5 * ww, fy - 0.06, z0 + 1.75), (wx - 0.5 * ww, fy - 0.06, z0 + 1.75), gm)
                    else:
                        scope.quad((wx + 0.5 * ww, fy + 0.06, z0), (wx - 0.5 * ww, fy + 0.06, z0),
                                   (wx - 0.5 * ww, fy + 0.06, z0 + 1.75), (wx + 0.5 * ww, fy + 0.06, z0 + 1.75), gm)


def build_context(ir, root) -> None:
    asphalt = ir.mat("A751_Ctx_Asphalt", "#515254", kind="asphalt", rough=0.84)
    paver = ir.mat("A751_Ctx_Paver", "#848079", rough=0.80)
    brick_red = ir.mat("A751_Ctx_BrickRed", "#96503e", rough=0.83)
    brick_buff = ir.mat("A751_Ctx_BrickBuff", "#9f725d", rough=0.83)
    brick_grey = ir.mat("A751_Ctx_BrickGrey", "#74716b", rough=0.85)
    trim = ir.mat("A751_Ctx_Trim", "#b8b0a3", rough=0.76)
    bark = ir.mat("A751_Ctx_Bark", "#52483e", rough=0.90)
    twig = ir.mat("A751_Ctx_Twig", "#63574a", rough=0.87)
    glass_mats = [
        ir.mat(f"A751_Ctx_Glass{i}", c, kind="facade_glass", rough=0.14 + 0.02 * i, metal=0.34)
        for i, c in enumerate(("#3c4b55", "#475965", "#35434c"))
    ]
    pines = [
        ir.mat(f"A751_Ctx_Pine{i}", c, kind="leaf", rough=0.77)
        for i, c in enumerate(("#243b2c", "#304833", "#3c5638"))
    ]
    rng = Random(751901)

    # 1. Western continuation across X = 3000 m (`lx in [-218.0, -145.2]`) toward 798 Art Zone
    #    Keeps the E-W 751 North Rd corridor open (`ly in [-3.4, +3.4]`) for C02-F west-looking checks!
    root.box((-181.5, 0.0, -0.08), (73.0, 6.8, 0.16), asphalt)
    root.box((-181.5, 38.0, -0.05), (73.0, 69.2, 0.36), paver)
    root.box((-181.5, -42.0, -0.05), (73.0, 77.2, 0.36), paver)

    for idx, (bx, by, bw, bd, bh, wm) in enumerate((
        (-178.0, 24.0, 44.0, 24.0, 11.6, brick_red),
        (-184.0, -26.0, 48.0, 26.0, 12.8, brick_grey),
        (-176.0, -66.0, 46.0, 24.0, 10.8, brick_buff),
    )):
        _ctx_factory_slab(root, bx, by, bw, bd, bh, wm, trim, glass_mats, seed=910 + idx)

    for tx in (-208.0, -188.0, -168.0, -152.0):
        winter_street_tree(root.child((tx, 4.6, 0.15)), rng, bark, twig, rng.uniform(0.95, 1.15))
        winter_street_tree(root.child((tx, -4.8, 0.15)), rng, bark, twig, rng.uniform(0.95, 1.15))

    # 2. Distant East & North 751 D-Park plant massing (`lx in [+232.0, +310.0]`, still inside tile/context)
    root.box((270.0, 0.0, -0.05), (76.0, 180.0, 0.32), paver)
    for idx, (bx, by, bw, bd, bh, wm) in enumerate((
        (258.0, 28.0, 42.0, 32.0, 16.5, brick_grey),
        (264.0, -24.0, 44.0, 30.0, 14.8, brick_buff),
        (95.0, 118.0, 62.0, 28.0, 18.0, brick_grey),
    )):
        _ctx_factory_slab(root, bx, by, bw, bd, bh, wm, trim, glass_mats, seed=930 + idx)

    for cx, cy in ((-162.0, 10.5), (238.0, 12.0)):
        evergreen_cypress(root.child((cx, cy, 0.15), rng.random() * pi), rng, bark, pines, 7.8, 1.55)
