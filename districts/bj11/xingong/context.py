"""BJ11 preview-only 80 m margin surroundings (`context.py`) for F05 `xingong`.

Strictly stays inside the 80 m preview margin outside `[-9000..-8000, -11000..-10000]` (does NOT duplicate Huaifang
Wanda Mall, which is loaded once by the coordinator from `wanda_proposal.py`), extending Huaifang West Rd 76 m south
into `[-9,-12]` with the east-side light-blue-grey Exit B pavilion preview indicator and Huaifang South Rd 76 m east.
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
    exit_b_panel = ir.mat("XG_Ctx_ExitBBlueGrey", "#9db4be", rough=0.52)
    station_navy = ir.mat("XG_Ctx_SubwayNavy", "#1b3f78", kind="paint", rough=0.38)
    res_sand = ir.mat("XG_Ctx_ResSand", "#d3c8b6", rough=0.72)
    res_trim = ir.mat("XG_Ctx_ResTrim", "#9c9589", rough=0.76)

    # 1. South 76 m preview continuation across Y = -11000.0 (`[-11076, -11000]`, matching F07 `xg-sb` & `xg-nb`)
    root.prism([w2l(-8315.2, -11000.0), w2l(-8302.1, -11000.0), w2l(-8292.9, -11075.0), w2l(-8306.0, -11075.0)], -0.05, 0.0, asphalt)
    root.prism([w2l(-8292.5, -11000.0), w2l(-8279.4, -11000.0), w2l(-8271.3, -11075.0), w2l(-8284.4, -11075.0)], -0.05, 0.0, asphalt)
    _box_w(root, -8420.0, -8160.0, -11076.0, -11000.0, -0.35, -0.01, apron)
    # East-side light-blue-grey Subway Exit B pavilion indicator in south preview margin (`preview_only=True`)
    _box_w(root, -8261.0, -8244.5, -11044.0, -11022.0, 0.15, 4.35, exit_b_panel)
    _box_w(root, -8256.5, -8250.5, -11043.8, -11043.2, 4.35, 5.05, station_navy)

    # 2. East 76 m preview continuation of Huaifang South Rd across X = -8000.0 (`[-8000, -7924]`)
    _box_w(root, -8000.0, -7924.0, -10723.2, -10709.6, -0.05, 0.0, asphalt)
    _box_w(root, -8000.0, -7924.0, -10975.0, -10680.0, -0.35, -0.01, apron)

    # 3. North 76 m preview continuation across Y = -10000.0
    _box_w(root, -8549.0, -8536.0, -10000.0, -9924.0, -0.05, 0.0, asphalt)
    _box_w(root, -8580.0, -8510.0, -10000.0, -9924.0, -0.35, -0.01, apron)
    for bx0, bx1, by0, by1, bh in (
        (-8388.0, -8332.0, -10422.0, -10402.0, 46.0),
        (-8320.0, -8265.0, -10425.0, -10405.0, 44.0),
    ):
        _box_w(root, bx0, bx1, by0, by1, 0.0, bh, res_sand)
        _box_w(root, bx0 - 0.2, bx1 + 0.2, by0 - 0.2, by1 + 0.2, bh, bh + 0.6, res_trim)
