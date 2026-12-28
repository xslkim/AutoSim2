"""Preview-only 80 m margin surroundings (`context.py`) for F03 `fengke`.

Strictly inside `[-15080, -10080, -13920, -8920]` (`bounds_xy_m = [-15000, -10000, -14000, -9000]` + `read_margin_m = 80`):
  - Extends Waihuan West Rd 76 m west across `X = -15000.0` (`wx in [-15076, -15000]`) for single-pack preview.
  - Extends eastern office blocks (`wx in [-14000, -13924]`) and north/south Fengke Rd boulevard ends (`wy in [-10076, -10000]` & `[-9000, -8924]`).
"""

from __future__ import annotations

from street import OX, OY, w2l, waihuan_strip


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-15078.0, min(wx0, wx1)) - OX
    xb = min(-13922.0, max(wx0, wx1)) - OX
    ya = max(-10078.0, min(wy0, wy1)) - OY
    yb = min(-8922.0, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def build_context(ir, root) -> None:
    asphalt = ir.mat("FK_Ctx_Asphalt", "#54575c", kind="asphalt", rough=0.84)
    apron = ir.mat("FK_Ctx_Apron", "#7a7771", rough=0.85)
    stone = ir.mat("FK_Ctx_Stone", "#cfc9be", rough=0.68)
    trim = ir.mat("FK_Ctx_Trim", "#9a9387", rough=0.74)
    glass = ir.mat("FK_Ctx_Glass", "#283642", kind="facade_glass", rough=0.10)

    # 1. West 76 m preview continuation of Waihuan West Rd across X = -15000.0
    w_pts = ((-15076.0, -9846.93), (-15041.57, -9853.62), (-15000.0, -9861.688))
    waihuan_strip(root, w_pts, 7.0, -7.0, -0.05, 0.0, asphalt, clip_x_min=-15076.0)
    _box_w(root, -15076.0, -15000.0, -9890.0, -9830.0, -0.35, -0.01, apron)

    # 2. North & South 76 m Fengke Rd boulevard extensions
    _box_w(root, -14142.0, -14084.0, -8999.9, -8924.0, -0.05, 0.0, asphalt)
    _box_w(root, -14240.0, -13924.0, -9000.0, -8924.0, -0.35, -0.01, apron)
    _box_w(root, -14132.0, -14072.0, -10076.0, -10000.1, -0.05, 0.0, asphalt)
    _box_w(root, -14240.0, -13924.0, -10076.0, -10000.0, -0.35, -0.01, apron)

    # 3. East margin (`wx in [-14000, -13924]`) continuation of Jinfeng / China Railway office wings (`S18_axis` right!)
    _box_w(root, -14000.0, -13924.0, -9990.0, -9010.0, -0.35, 0.12, apron)
    for wy0, wy1, bh in ((-9555.0, -9515.0, 39.0), (-9496.0, -9448.0, 39.5), (-9430.0, -9398.0, 38.0), (-9265.0, -9190.0, 48.0)):
        _box_w(root, -13999.5, -13932.0, wy0, wy1, 0.12, bh, stone)
        _box_w(root, -13999.7, -13931.8, wy0 - 0.2, wy1 + 0.2, bh, bh + 0.5, trim)
        _box_w(root, -13999.8, -13932.5, wy0 + 1.0, wy1 - 1.0, 4.5, bh - 2.0, glass)
