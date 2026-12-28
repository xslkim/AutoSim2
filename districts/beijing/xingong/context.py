"""Preview-only 80 m margin surroundings (`context.py`) for F05 `xingong`.

Strictly inside `[-9080, -11080, -7920, -9920]` (`bounds_xy_m = [-9000, -11000, -8000, -10000]` + `read_margin_m = 80`):
  - Extends Huaifang West Rd 76 m south across `Y = -11000.0` (`wy in [-11076, -11000]`) toward the Xingong Subway
    Station intersection (`n1080681418` at `(-8293.07, -11029.94)` in south cell `[-9, -12]`).
  - Extends Huaifang South Rd 76 m east across `X = -8000.0` (`wx in [-8000, -7924]`) and NW connector 76 m north across `Y = -10000.0`.
"""

from __future__ import annotations

from street import OX, OY, w2l


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-9078.0, min(wx0, wx1)) - OX
    xb = min(-7922.0, max(wx0, wx1)) - OX
    ya = max(-11078.0, min(wy0, wy1)) - OY
    yb = min(-9922.0, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def build_context(ir, root) -> None:
    asphalt = ir.mat("XG_Ctx_Asphalt", "#56595e", kind="asphalt", rough=0.84)
    apron = ir.mat("XG_Ctx_Apron", "#7c7973", rough=0.85)
    station_stone = ir.mat("XG_Ctx_SubwayStone", "#8f949a", rough=0.68)
    station_glass = ir.mat("XG_Ctx_SubwayGlass", "#4d6778", kind="facade_glass", rough=0.10)

    # 1. South 76 m preview continuation across Y = -11000.0 (`[-11076, -11000]`) around Xingong Station node (-8293.07, -11029.94)
    root.prism([w2l(-8315.2, -11000.0), w2l(-8302.2, -11000.0), w2l(-8293.0, -11075.0), w2l(-8306.0, -11075.0)], -0.05, 0.0, asphalt)
    root.prism([w2l(-8292.5, -11000.0), w2l(-8279.5, -11000.0), w2l(-8271.5, -11075.0), w2l(-8284.5, -11075.0)], -0.05, 0.0, asphalt)
    _box_w(root, -8420.0, -8160.0, -11076.0, -11000.0, -0.35, -0.01, apron)
    # South-cell (`[-9,-12]`) low subway entrance canopy indicator near OSM `w1595516977` / `n1080681418` (`preview_only=True`!)
    _box_w(root, -8276.0, -8262.0, -11036.0, -11022.0, 0.12, 3.8, station_stone)
    _box_w(root, -8276.2, -8261.8, -11036.2, -11021.8, 1.0, 3.4, station_glass)

    # 2. East 76 m preview continuation of Huaifang South Rd across X = -8000.0 (`[-8000, -7924]`)
    _box_w(root, -8000.0, -7924.0, -10723.0, -10711.0, -0.05, 0.0, asphalt)
    _box_w(root, -8000.0, -7924.0, -10975.0, -10680.0, -0.35, -0.01, apron)

    # 3. North 76 m preview continuation of `w887754735` across Y = -10000.0 (`[-10000, -9924]`)
    _box_w(root, -8549.0, -8536.0, -10000.0, -9924.0, -0.05, 0.0, asphalt)
    _box_w(root, -8580.0, -8510.0, -10000.0, -9924.0, -0.35, -0.01, apron)
