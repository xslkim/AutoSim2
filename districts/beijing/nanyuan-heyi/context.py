"""Preview-only 80 m margin surroundings (`context.py`) for F02 `nanyuan-heyi`.

Strictly inside `[-6080, -12080, -4920, -10920]` (`bounds_xy_m = [-6000, -12000, -5000, -11000]` + `read_margin_m = 80`):
  - Extends the 4-carriageway Nanyuan Road corridor 78 m northward across `Y = -11000.0` (`wy in [-11000.0, -10922.0]`)
    so the left edge of `S16_facade` (`azimuth 59.19 deg`, 45.2 m south of `Y = -11000`) has 100% ground-ray hit coverage
    during single-pack preview, while remaining `preview_only=True` so Agent 1 disables it cleanly during F01+F02 core join!
"""

from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from street import OX, OY, gap_prism, ribbon_prism, w2l


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa, xb = min(wx0, wx1) - OX, max(wx0, wx1) - OX
    ya, yb = min(wy0, wy1) - OY, max(wy0, wy1) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def build_context(ir, root) -> None:
    asphalt = ir.mat("NYH_Ctx_Asphalt", "#4d5055", kind="asphalt", rough=0.84)
    apron = ir.mat("NYH_Ctx_Apron", "#78756f", rough=0.85)
    paver = ir.mat("NYH_Ctx_Paver", "#918d86", rough=0.79)
    wall_white = ir.mat("NYH_Ctx_WallWhite", "#dfdCD3", rough=0.73)
    wall_red = ir.mat("NYH_Ctx_WallRed", "#7d3c34", rough=0.78)
    trim = ir.mat("NYH_Ctx_Trim", "#afa99e", rough=0.78)
    bark = ir.mat("NYH_Ctx_Bark", "#5a5146", rough=0.88)
    twig = ir.mat("NYH_Ctx_Twig", "#6f6456", rough=0.84)

    # 1. Northward 78 m single-pack preview continuation (`wy in [-11000.0, -10922.0]`, strictly <= -10920.0!)
    n_ys = [-11000.0, -10922.0]
    ribbon_prism(root, lambda wy: -5188.217 - (wy - (-11000.0)) * 0.0343, 3.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5177.229 - (wy - (-11000.0)) * 0.0378, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5145.643 - (wy - (-11000.0)) * 0.0387, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5136.207 - (wy - (-11000.0)) * 0.0348, 3.00, n_ys, -0.05, 0.0, asphalt)
    gap_prism(
        root,
        lambda wy: -5177.229 - (wy - (-11000.0)) * 0.0378 + 5.50,
        lambda wy: -5145.643 - (wy - (-11000.0)) * 0.0387 - 5.50,
        n_ys,
        -0.05,
        0.0,
        asphalt,
    )
    _box_w(root, -5280.0, -5005.0, -11000.0, -10922.0, -0.35, -0.01, apron)
    _box_w(root, -5135.0, -5126.0, -11000.0, -10922.0, -0.01, 0.15, paver)

    # Preview-only neighbor massing north of Y = -11000 (including w882311976 envelope at [-5114.8, -5070, -10984.7, -10924])
    _box_w(root, -5114.8, -5070.5, -10984.7, -10924.0, 0.15, 14.5, wall_white)
    _box_w(root, -5115.0, -5070.3, -10984.9, -10923.8, 14.5, 14.85, trim)
    _box_w(root, -5255.0, -5205.0, -10982.0, -10955.0, 0.15, 17.8, wall_red)

    for idx, wy_t in enumerate((-10988.0, -10964.0, -10940.0)):
        lx_t, ly_t = w2l(-5130.5, wy_t)
        winter_street_tree(root.child((lx_t, ly_t, 0.15)), Random(26800 + idx), bark, twig, scale=0.92)

    # 2. Southern corridor continuation inside tile (`wy in [-11400.0, -11320.0]`)
    s_ys = [-11400.0, -11320.0]
    ribbon_prism(root, lambda wy: -5176.42 + (-11320.0 - wy) * 0.036, 3.50, s_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5165.15 + (-11320.0 - wy) * 0.036, 5.50, s_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5133.40 + (-11320.0 - wy) * 0.036, 5.50, s_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5126.10 + (-11320.0 - wy) * 0.034, 3.00, s_ys, -0.05, 0.0, asphalt)
    _box_w(root, -5260.0, -5040.0, -11400.0, -11320.0, -0.35, -0.01, apron)
