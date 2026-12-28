"""BJ08 preview-only 80 m margin surroundings (`context.py`) for F04 `fengtai-abp`.

Strictly outside `[-16000, -10000, -15000, -9000]` and inside `±80 m` margin (`[-16080, -10080, -14920, -8920]`):
  - Mirrors F03 `fengke`'s first 76 m east of `X = -15000.0` (`5号楼 / 6号楼`, south villas, sidewalks & trees) so
    single-pack `Route_01` (`[-15145, -9835, 101 deg]`) previews the continuous eastbound corridor seamlessly, while
    being disabled automatically during Agent 1's F04+F03 core join!
"""

from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from street import OX, OY, polyline_strip, w2l


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-16078.0, min(wx0, wx1)) - OX
    xb = min(-14922.0, max(wx0, wx1)) - OX
    ya = max(-10078.0, min(wy0, wy1)) - OY
    yb = min(-8922.0, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def build_context(ir, root) -> None:
    asphalt = ir.mat("ABP_Ctx_Asphalt", "#53565b", kind="asphalt", rough=0.84)
    paver = ir.mat("ABP_Ctx_Paver", "#96928b", rough=0.78)
    apron = ir.mat("ABP_Ctx_Apron", "#7c7973", rough=0.85)
    brick = ir.mat("ABP_Ctx_Brick", "#8b473a", rough=0.72)
    stone = ir.mat("ABP_Ctx_Stone", "#cbbda9", rough=0.66)
    glass = ir.mat("ABP_Ctx_Glass", "#29353a", kind="facade_glass", rough=0.10)
    bark = ir.mat("ABP_Ctx_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("ABP_Ctx_Twig", "#706557", rough=0.84)
    lime = ir.mat("ABP_Ctx_Lime", "#e4e2da", rough=0.82)

    # 1. East 76 m preview continuation of Waihuan West Rd + North/South Sidewalks across X = -15000.0 (`[-15000, -14924]`)
    e_pts = ((-15000.0, -9861.688), (-14924.0, -9876.43))
    polyline_strip(root, e_pts, 7.0, -7.0, -0.05, 0.0, asphalt)
    polyline_strip(root, e_pts, 11.2, 7.0, -0.01, 0.15, paver)
    polyline_strip(root, e_pts, -7.0, -11.2, -0.01, 0.15, paver)
    _box_w(root, -15000.0, -14924.0, -9940.0, -9770.0, -0.35, -0.01, apron)

    # Preview-only North & South ABP villas east of X = -15000 (`5号楼 / 6号楼` & South villas!)
    for bx0, bx1, by0, by1, bm in (
        (-14986.5, -14966.5, -9849.0, -9828.0, brick),
        (-14964.5, -14945.5, -9854.5, -9833.5, stone),
        (-14990.0, -14956.0, -9918.0, -9886.0, stone),
        (-14948.0, -14925.0, -9926.0, -9894.0, brick),
    ):
        _box_w(root, bx0, bx1, by0, by1, 0.12, 26.0, bm)
        _box_w(root, bx0 + 1.0, bx1 - 1.0, by0 - 0.1, by1 + 0.1, 4.2, 24.5, glass)

    for idx, wx_t in enumerate((-14986.0, -14968.0, -14950.0, -14934.0)):
        yc = -9861.688 + (wx_t - (-15000.0)) * (-0.194)
        for sgn in (1.0, -1.0):
            lx_t, ly_t = w2l(wx_t, yc + sgn * 8.15)
            winter_street_tree(root.child((lx_t, ly_t, 0.15)), Random(28950 + idx * 2 + (1 if sgn < 0 else 0)), bark, twig, scale=0.90, lime=lime)

    # 2. South 76 m preview continuation of Guangchang South 2nd Rd across Y = -10000.0
    _box_w(root, -15226.5, -15211.0, -10076.0, -10000.0, -0.05, 0.0, asphalt)
    _box_w(root, -15260.0, -15180.0, -10076.0, -10000.0, -0.35, -0.01, apron)
