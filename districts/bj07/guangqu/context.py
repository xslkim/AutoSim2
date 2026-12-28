"""BJ07 C12 `guangqu` isolated 80 m preview context (`独立预览，禁向南格硬接`).

Provides ground-ray seal south of `Y = -3000` (`ly in [-575, -499.85]`) and completes the articulated
east/north curtain-wall facade of the left white office high-rise without extending fake cross-cell mainlines.
"""
from __future__ import annotations

from landmark import _palette, _quad_v


def build_context(ir, root) -> None:
    p = _palette(ir)
    asphalt = ir.mat("GQ_Ctx_Asphalt", "#4d5056", kind="asphalt", rough=0.84)
    paver = ir.mat("GQ_Ctx_Paver", "#8d8982", rough=0.78)
    apron = ir.mat("GQ_Ctx_Apron", "#75726c", rough=0.85)

    # 1. Local preview ground seal south of `Y = -3000` (`ly in [-575.0, -499.85]`, isolated preview only!)
    x0, x1 = -250.0, 135.0
    xm, xspan = 0.5 * (x0 + x1), x1 - x0
    root.box((xm, -537.5, -0.06), (xspan, 75.3, 0.12), apron)
    root.box((xm, -503.0, 0.07), (xspan, 6.3, 0.15), paver)
    root.box((-2.0, -518.0, -0.04), (27.0, 36.3, 0.09), asphalt)

    # 2. Complete the articulated modular East curtain-wall facade of the white office tower (`lx in [-76, -28], ly in [-526, -499.8]`)
    wx0, wx1 = -76.0, -28.0
    wy0, wy1 = -526.0, -499.55
    root.box((-52.0, -512.78, 3.4), (47.4, 26.0, 6.8), p["office_base"])
    root.box((-52.0, -512.78, 31.4), (48.0, 26.45, 49.2), p["office_white"])
    root.box((-52.0, -512.78, 56.35), (48.5, 26.85, 0.70), p["office_fin"])
    for by_e in range(10):
        fy_e = wy0 + 1.2 + by_e * 2.5
        root.box((wx1 + 0.10, fy_e, 31.4), (0.24, 0.42, 49.2), p["office_fin"])
    for fz in range(7, 55, 3):
        root.box((wx1 + 0.06, -512.9, float(fz) - 0.2), (0.14, 26.2, 0.35), p["office_white"])
        for by_e in range(9):
            by_c = wy0 + 2.45 + by_e * 2.5
            _quad_v(root, wx1 + 0.04, by_c - 0.88, wx1 + 0.04, by_c + 0.88, float(fz) + 0.15, float(fz) + 2.35, p["office_glass"])

    root.box((-136.0, -512.0, 23.0), (48.0, 24.4, 46.0), p["res_beige"])

    # 3. Westward local preview horizon (`lx in [-330.0, -248.0]`)
    root.box((-289.0, -478.0, -0.05), (82.0, 56.0, 0.10), asphalt)
    root.box((-289.0, -466.0, 8.40), (82.0, 20.6, 2.20), p["via_conc_lt"])
    for px_w in (-270.0, -304.0):
        root.box((px_w, -470.2, 3.6), (2.1, 2.4, 7.2), p["via_conc_mid"])
