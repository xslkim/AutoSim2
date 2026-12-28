"""Preview-only 80 m margin surroundings (`context.py`) for F04 `fengtai-abp`.

Strictly inside `[-16080, -10080, -14920, -8920]` (`bounds_xy_m = [-16000, -10000, -15000, -9000]` + `read_margin_m = 80`):
  - Extends Waihuan West Rd 76 m east across `X = -15000.0` (`wx in [-15000, -14924]`) for single-pack preview.
  - Extends Guangchang South 2nd Rd 76 m south across `Y = -10000.0` (`wy in [-10076, -10000]`).
"""

from __future__ import annotations

from street import OX, OY, polyline_strip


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
    apron = ir.mat("ABP_Ctx_Apron", "#7c7973", rough=0.85)
    brown = ir.mat("ABP_Ctx_Brown", "#5a4a42", rough=0.58)
    glass = ir.mat("ABP_Ctx_Glass", "#48585a", kind="facade_glass", rough=0.10)

    # 1. East 76 m preview continuation of Waihuan West Rd across X = -15000.0 (`[-15000, -14924]`)
    e_pts = ((-15000.0, -9861.688), (-14924.0, -9876.43))
    polyline_strip(root, e_pts, 7.0, -7.0, -0.05, 0.0, asphalt)
    _box_w(root, -15000.0, -14924.0, -9898.0, -9740.0, -0.35, -0.01, apron)

    # Neighboring ABP villas just east of X = -15000 (`OSM w365222471 / w365300128 / w365300119`)
    for bx0, bx1, by0, by1 in ((-14992.0, -14969.0, -9798.0, -9775.0), (-14986.0, -14966.0, -9855.0, -9834.0)):
        _box_w(root, bx0, bx1, by0, by1, 0.12, 26.0, brown)
        _box_w(root, bx0 - 0.1, bx1 + 0.1, by0 + 1.0, by1 - 1.0, 4.2, 24.5, glass)

    # 2. South 76 m preview continuation of Guangchang South 2nd Rd across Y = -10000.0
    _box_w(root, -15226.5, -15211.0, -10076.0, -10000.0, -0.05, 0.0, asphalt)
    _box_w(root, -15260.0, -15180.0, -10076.0, -10000.0, -0.35, -0.01, apron)
