"""Preview-only 80 m margin surroundings (`context.py`) for F01 `nanyuan-brt`.

Strictly inside `[-6080, -11080, -4920, -9920]` (`bounds_xy_m = [-6000, -11000, -5000, -10000]` + `read_margin_m = 80`):
  - Extends Nanyuan Rd 4-carriageway corridor 76 m south across `Y = -11000` (`wy in [-11076, -11000]`) for single-pack preview.
  - Extends northern Nanyuan Rd horizon & distant residential blocks (`wy in [-10380, -10220]`) visible under the pedestrian overpass in `S16_axis`, `Main`, and `Offset`.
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

    # 2. Northern Nanyuan Rd horizon continuation (`wy in [-10380.0, -10220.0]`, still inside core Y <= -10000!)
    n_ys = [-10380.0, -10220.0]
    ribbon_prism(root, lambda wy: -5211.90 - (wy - (-10380.0)) * 0.036, 3.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5200.65 - (wy - (-10380.0)) * 0.036, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5169.62 - (wy - (-10380.0)) * 0.039, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5162.52 - (wy - (-10380.0)) * 0.039, 3.00, n_ys, -0.05, 0.0, asphalt)
    gap_prism(
        root,
        lambda wy: -5200.65 - (wy - (-10380.0)) * 0.036 + 5.50,
        lambda wy: -5169.62 - (wy - (-10380.0)) * 0.039 - 5.50,
        n_ys,
        -0.05,
        0.0,
        asphalt,
    )
    _box_w(root, -5290.0, -5060.0, -10380.0, -10220.0, -0.30, -0.01, apron)
    _box_w(root, -5156.0, -5110.0, -10372.0, -10354.0, 0.0, 18.2, wall_ivory)
    _box_w(root, -5156.2, -5109.8, -10372.2, -10353.8, 18.2, 18.6, trim)
    _box_w(root, -5162.0, -5115.0, -10315.0, -10296.0, 0.0, 18.5, wall_coral)
    _box_w(root, -5258.0, -5218.0, -10365.0, -10345.0, 0.0, 19.0, wall_ivory)

    for idx, wy_t in enumerate(range(-10370, -10230, 24)):
        lx_t, ly_t = w2l(-5158.0, float(wy_t))
        winter_street_tree(root.child((lx_t, ly_t, 0.15)), Random(26900 + idx), bark, twig, scale=0.90)
        root.box((lx_t, ly_t, 0.08), (1.4, 1.4, 0.15), curb)
