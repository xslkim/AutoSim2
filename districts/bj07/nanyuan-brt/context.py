"""BJ07 preview-only 80 m margin surroundings (`context.py`) for F01 `nanyuan-brt`.

Continues the Nanyuan Rd 4-carriageway corridor 76 m south across `Y = -11000` (`wy in [-11076, -11000]`) for
single-pack preview, and adds northern horizon towers (`wy in [-10160, -10008]`) closing the deep corridor skyline.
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

    # 2. Far Northern Nanyuan Rd horizon continuation (`wy in [-10160.0, -10006.0]`)
    n_ys = [-10160.0, -10006.0]
    ribbon_prism(root, lambda wy: -5219.82 - (wy - (-10160.0)) * 0.036, 3.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5208.57 - (wy - (-10160.0)) * 0.036, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5178.20 - (wy - (-10160.0)) * 0.039, 5.50, n_ys, -0.05, 0.0, asphalt)
    ribbon_prism(root, lambda wy: -5171.10 - (wy - (-10160.0)) * 0.039, 3.00, n_ys, -0.05, 0.0, asphalt)
    gap_prism(
        root,
        lambda wy: -5208.57 - (wy - (-10160.0)) * 0.036 + 5.50,
        lambda wy: -5178.20 - (wy - (-10160.0)) * 0.039 - 5.50,
        n_ys,
        -0.05,
        0.0,
        asphalt,
    )
    _box_w(root, -5300.0, -5060.0, -10160.0, -10006.0, -0.30, -0.01, apron)
    for bx0, bx1, by0, by1, bh, m_w in (
        (-5174.0, -5124.0, -10150.0, -10128.0, 26.0, wall_ivory),
        (-5178.0, -5126.0, -10085.0, -10060.0, 32.0, wall_coral),
        (-5292.0, -5236.0, -10146.0, -10124.0, 28.0, wall_coral),
        (-5296.0, -5240.0, -10082.0, -10056.0, 34.0, wall_ivory),
    ):
        _box_w(root, bx0, bx1, by0, by1, 0.0, bh, m_w)
        _box_w(root, bx0 - 0.2, bx1 + 0.2, by0 - 0.2, by1 + 0.2, bh, bh + 0.5, trim)
        _box_w(root, bx0 + 1.0, bx1 - 1.0, by0 - 0.1, by1 + 0.1, 4.0, bh - 2.0, glass)

    for idx, wy_t in enumerate(range(-10220, -10020, 28)):
        lx_t, ly_t = w2l(-5166.0, float(wy_t))
        winter_street_tree(root.child((lx_t, ly_t, 0.15)), Random(26900 + idx), bark, twig, scale=0.90)
        root.box((lx_t, ly_t, 0.08), (1.4, 1.4, 0.15), curb)
