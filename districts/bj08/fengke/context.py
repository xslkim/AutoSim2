"""BJ08 preview-only 80 m margin surroundings (`context.py`) for F03 `fengke`.

Strictly outside `[-15000, -10000, -14000, -9000]` and inside `±80 m` margin (`[-15080, -10080, -13920, -8920]`):
  - Extends Waihuan West Rd 76 m west across `X = -15000.0` with preview ABP villas (disabled on F04+F03 join).
  - Extends East-of-Fengke skyline (`wx in [-14000, -13924]`, including behind the T-junction `wy in [-9935, -9820]`
    for `Route_02`) and North/South Fengke Rd ends.
"""

from __future__ import annotations

from street import OX, OY, waihuan_strip


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-15078.0, min(wx0, wx1)) - OX
    xb = min(-13922.0, max(wx0, wx1)) - OX
    ya = max(-10078.0, min(wy0, wy1)) - OY
    yb = min(-8922.0, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def build_context(ir, root) -> None:
    asphalt = ir.mat("FK_Ctx_Asphalt", "#53565b", kind="asphalt", rough=0.84)
    apron = ir.mat("FK_Ctx_Apron", "#7a7771", rough=0.85)
    stone = ir.mat("FK_Ctx_Stone", "#cfc9be", rough=0.68)
    brick = ir.mat("FK_Ctx_AbpBrick", "#8b473a", rough=0.72)
    trim = ir.mat("FK_Ctx_Trim", "#9a9387", rough=0.74)
    glass = ir.mat("FK_Ctx_Glass", "#263542", kind="facade_glass", rough=0.10)

    # 1. West 76 m preview continuation of Waihuan West Rd across X = -15000.0
    w_pts = ((-15076.0, -9846.93), (-15041.57, -9853.62), (-15000.0, -9861.688))
    waihuan_strip(root, w_pts, 7.0, -7.0, -0.05, 0.0, asphalt, clip_x_min=-15076.0)
    _box_w(root, -15076.0, -15000.0, -9920.0, -9800.0, -0.35, -0.01, apron)
    _box_w(root, -15062.0, -15038.0, -9839.0, -9818.0, 0.0, 25.0, brick)
    _box_w(root, -15064.0, -15034.0, -9898.0, -9874.0, 0.0, 25.0, stone)

    # 2. North & South 76 m Fengke Rd boulevard extensions
    _box_w(root, -14136.0, -14084.0, -8999.9, -8924.0, -0.05, 0.0, asphalt)
    _box_w(root, -14240.0, -13924.0, -9000.0, -8924.0, -0.35, -0.01, apron)
    for bx0, bx1, by0, by1, bh in ((-14198.0, -14144.0, -8992.0, -8932.0, 62.0), (-14076.0, -14014.0, -8990.0, -8930.0, 58.0)):
        _box_w(root, bx0, bx1, by0, by1, 0.0, bh, stone)
        _box_w(root, bx0 - 0.2, bx1 + 0.2, by0 - 0.2, by1 + 0.2, bh, bh + 0.8, trim)
        _box_w(root, bx0 + 1.2, bx1 - 1.2, by0 + 1.2, by1 - 1.2, 4.5, bh - 2.2, glass)

    _box_w(root, -14132.0, -14072.0, -10076.0, -10000.1, -0.05, 0.0, asphalt)
    _box_w(root, -14240.0, -13924.0, -10076.0, -10000.0, -0.35, -0.01, apron)

    # 3. East margin (`wx in [-14000, -13924]`) continuation (including T-junction backdrop `-9925..-9865`!)
    _box_w(root, -14000.0, -13924.0, -9990.0, -9010.0, -0.35, 0.12, apron)
    for wy0, wy1, bh in (
        (-9930.0, -9868.0, 44.0),
        (-9555.0, -9515.0, 39.5),
        (-9496.0, -9448.0, 40.0),
        (-9430.0, -9398.0, 38.5),
        (-9265.0, -9190.0, 50.0),
        (-9120.0, -9030.0, 58.0),
    ):
        _box_w(root, -13999.5, -13932.0, wy0, wy1, 0.12, bh, stone)
        _box_w(root, -13999.7, -13931.8, wy0 - 0.2, wy1 + 0.2, bh, bh + 0.5, trim)
        _box_w(root, -13999.8, -13932.5, wy0 + 1.0, wy1 - 1.0, 4.5, bh - 2.0, glass)
