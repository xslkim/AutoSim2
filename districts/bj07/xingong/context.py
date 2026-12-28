"""BJ07 preview-only 80 m margin surroundings (`context.py`) for F05 `xingong`.

Extends Huaifang West Rd 76 m south across `Y = -11000.0` toward Xingong Subway Station (`n1080681418` in `[-9,-12]`)
with an upgraded glazed south-cell subway entrance canopy indicator, extends Huaifang South Rd 76 m east across
`X = -8000.0`, and closes the northern boulevard horizon (`wy in [-10440, -10320]`) for single-pack preview.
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
    asphalt = ir.mat("XG_Ctx_Asphalt", "#54575c", kind="asphalt", rough=0.84)
    apron = ir.mat("XG_Ctx_Apron", "#7c7973", rough=0.85)
    station_stone = ir.mat("XG_Ctx_SubwayStone", "#8f949a", rough=0.68)
    station_navy = ir.mat("XG_Ctx_SubwayNavy", "#1b3f78", kind="paint", rough=0.38)
    station_glass = ir.mat("XG_Ctx_SubwayGlass", "#4d6778", kind="facade_glass", rough=0.10)
    res_sand = ir.mat("XG_Ctx_ResSand", "#d3c8b6", rough=0.72)
    res_trim = ir.mat("XG_Ctx_ResTrim", "#9c9589", rough=0.76)

    # 1. South 76 m preview continuation across Y = -11000.0 (`[-11076, -11000]`) around Xingong Station node (-8293.07, -11029.94)
    root.prism([w2l(-8315.2, -11000.0), w2l(-8302.2, -11000.0), w2l(-8293.0, -11075.0), w2l(-8306.0, -11075.0)], -0.05, 0.0, asphalt)
    root.prism([w2l(-8292.5, -11000.0), w2l(-8279.5, -11000.0), w2l(-8271.5, -11075.0), w2l(-8284.5, -11075.0)], -0.05, 0.0, asphalt)
    _box_w(root, -8420.0, -8160.0, -11076.0, -11000.0, -0.35, -0.01, apron)
    # South-cell (`[-9,-12]`) glazed subway entrance canopy indicator near OSM `w1595516977` / `n1080681418` (`preview_only=True`)
    _box_w(root, -8276.5, -8261.5, -11036.5, -11021.5, 0.12, 0.45, station_stone)
    _box_w(root, -8276.0, -8262.0, -11036.0, -11022.0, 0.45, 3.65, station_glass)
    _box_w(root, -8277.0, -8261.0, -11037.0, -11021.0, 3.65, 4.10, station_navy)

    # 2. East 76 m preview continuation of Huaifang South Rd across X = -8000.0 (`[-8000, -7924]`)
    _box_w(root, -8000.0, -7924.0, -10723.0, -10711.0, -0.05, 0.0, asphalt)
    _box_w(root, -8000.0, -7924.0, -10975.0, -10680.0, -0.35, -0.01, apron)

    # 3. North 76 m preview continuation across Y = -10000.0 + distant Huaifang West Rd skyline blocks (`wy in [-10435, -10340]`)
    _box_w(root, -8549.0, -8536.0, -10000.0, -9924.0, -0.05, 0.0, asphalt)
    _box_w(root, -8580.0, -8510.0, -10000.0, -9924.0, -0.35, -0.01, apron)
    for bx0, bx1, by0, by1, bh in (
        (-8388.0, -8332.0, -10422.0, -10402.0, 46.0),
        (-8320.0, -8265.0, -10425.0, -10405.0, 44.0),
    ):
        _box_w(root, bx0, bx1, by0, by1, 0.0, bh, res_sand)
        _box_w(root, bx0 - 0.2, bx1 + 0.2, by0 - 0.2, by1 + 0.2, bh, bh + 0.6, res_trim)
