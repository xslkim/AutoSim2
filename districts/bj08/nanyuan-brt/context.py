"""BJ08 preview-only 80 m margin surroundings (`context.py`) for F01 `nanyuan-brt`.

Strictly obeys `BJ08.md`:
  - Never duplicates `core` inside `[-6000, -11000, -5000, -10000]`.
  - Extends 76 m SOUTH (`wy in [-11076, -11000]`) and 76 m NORTH (`wy in [-10000, -9924]`) for single-pack preview
    (especially `Route_01` looking north across `Y = -10000.0`), disabled automatically during F01+F06 core join.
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
    asphalt = ir.mat("NYB_Ctx_Asphalt", "#4c4f54", kind="asphalt", rough=0.84)
    apron = ir.mat("NYB_Ctx_Apron", "#77746e", rough=0.85)
    curb = ir.mat("NYB_Ctx_Curb", "#8f8c85", rough=0.78)
    wall_ivory = ir.mat("NYB_Ctx_Ivory", "#dfd9ce", rough=0.74)
    wall_coral = ir.mat("NYB_Ctx_Coral", "#c37b69", rough=0.75)
    glass = ir.mat("NYB_Ctx_Glass", "#374b5a", kind="facade_glass", rough=0.11)
    trim = ir.mat("NYB_Ctx_Trim", "#b3aea3", rough=0.78)
    bark = ir.mat("NYB_Ctx_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("NYB_Ctx_Twig", "#6f6456", rough=0.84)

    # 1. South 76 m preview continuation across Y = -11000 (`wy in [-11076.0, -11000.0]`)
    s_ys = [-11076.0, -11000.0]
    ribbon_prism(root, lambda wy: -5188.217 + (-11000.0 - wy) * 0.0337, 3.50, s_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5177.229 + (-11000.0 - wy) * 0.0377, 5.50, s_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5145.643 + (-11000.0 - wy) * 0.0386, 5.50, s_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5136.207 + (-11000.0 - wy) * 0.0284, 3.00, s_ys, -0.05, 0.0, asphalt)
    _box_w(root, -5280.0, -5060.0, -11076.0, -11000.0, -0.35, -0.01, apron)

    # 2. North 76 m preview continuation across Y = -10000 (`wy in [-10000.0, -9924.0]`, strictly <= -9920.0!)
    n_ys = [-10000.0, -9924.0]
    ribbon_prism(root, lambda wy: -5226.331 - (wy - (-10000.0)) * 0.0377, 3.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5214.996 - (wy - (-10000.0)) * 0.0377, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5184.319 - (wy - (-10000.0)) * 0.0388, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5174.800 - (wy - (-10000.0)) * 0.0500, 3.00, n_ys, -0.05, 0.0, asphalt)
    gap_prism(
        root,
        lambda wy: -5214.996 - (wy - (-10000.0)) * 0.0377 + 5.50,
        lambda wy: -5184.319 - (wy - (-10000.0)) * 0.0388 - 5.50,
        n_ys,
        -0.05,
        0.0,
        asphalt,
    )
    _box_w(root, -5310.0, -5080.0, -10000.0, -9924.0, -0.30, -0.01, apron)
    for bx0, bx1, by0, by1, bh, m_w in (
        (-5169.5, -5124.0, -9992.0, -9962.0, 22.0, wall_ivory),
        (-5172.0, -5126.0, -9952.0, -9926.0, 24.0, wall_coral),
        (-5298.0, -5243.0, -9992.0, -9960.0, 22.0, wall_coral),
        (-5300.0, -5245.0, -9952.0, -9926.0, 25.0, wall_ivory),
    ):
        _box_w(root, bx0, bx1, by0, by1, 0.0, bh, m_w)
        _box_w(root, bx0 - 0.2, bx1 + 0.2, by0 - 0.2, by1 + 0.2, bh, bh + 0.5, trim)
        _box_w(root, bx0 + 1.0, bx1 - 1.0, by0 - 0.1, by1 + 0.1, 4.0, bh - 2.0, glass)

    for idx, wy_t in enumerate((-9986.0, -9962.0, -9938.0)):
        lx_t, ly_t = w2l(-5171.5, wy_t)
        winter_street_tree(root.child((lx_t, ly_t, 0.15)), Random(28900 + idx), bark, twig, scale=0.90)
        root.box((lx_t, ly_t, 0.08), (1.4, 1.4, 0.15), curb)
