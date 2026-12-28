"""Preview-only 80 m margin surroundings for BJ06 C12 `guangqu`.

Strictly obeys `[2920, -3080, 4080, -1920]` (`lx, ly in [-580, +580]`).
Completes the south-of-`Y=-3000` (`ly in [-576.0, -499.85]`) sidewalk, Guanghua Ave south leg,
pedestrian overpass ramp landing, and southern half of the white high-rise office building at Sub-Site A
so `Ref_E13_axis`, `Main`, and `Offset` have zero 75 m ground-ray misses and unbroken left-side architecture.
"""
from __future__ import annotations

from landmark import _palette


def build_context(ir, root) -> None:
    p = _palette(ir)
    asphalt = ir.mat("GQ_Ctx_Asphalt", "#4d5056", kind="asphalt", rough=0.84)
    paver = ir.mat("GQ_Ctx_Paver", "#8d8982", rough=0.78)
    apron = ir.mat("GQ_Ctx_Apron", "#75726c", rough=0.85)

    # 1. South-of-`Y=-3000` (`ly in [-575.0, -499.85]`) Margin Seal for Sub-Site A (`E13_axis`)
    x0, x1 = -250.0, 135.0
    xm, xspan = 0.5 * (x0 + x1), x1 - x0
    root.box((xm, -537.5, -0.06), (xspan, 75.3, 0.12), apron)
    # South sidewalk continuation (`ly in [-506.0, -499.85]`) + Guanghua Ave south leg (`lx in [-15.5, +11.5]`)
    root.box((xm, -503.0, 0.07), (xspan, 6.3, 0.15), paver)
    root.box((-2.0, -537.5, -0.04), (27.0, 75.3, 0.09), asphalt)
    # Yue'an St (`悦安街`, `w1363190165` at `Y ≈ -3010` -> `ly ≈ -510`)
    root.box((75.0, -510.0, -0.04), (118.0, 10.0, 0.09), asphalt)

    # South pedestrian overpass stair/ramp landing (`lx in [19.5, 32.0], ly in [-508.0, -498.1]`)
    root.beam((19.5, -498.1, 7.45), (30.0, -505.5, 4.20), 2.4, 0.55, p["via_conc_lt"])
    root.box((19.5, -498.3, 3.60), (1.5, 1.5, 7.20), p["via_conc_mid"])

    # Southern half of the white high-rise gridded office building (`lx in [-76.0, -28.0], ly in [-526.0, -499.80], Z = 0..56.0 m`)
    root.box((-52.0, -512.9, 28.0), (48.0, 26.2, 56.0), p["office_white"])
    root.box((-136.0, -512.0, 23.0), (48.0, 24.4, 46.0), p["res_beige"])

    # 2. Westward Viaduct Horizon Continuation (`lx in [-330.0, -248.0]`)
    root.box((-289.0, -478.0, -0.05), (82.0, 56.0, 0.10), asphalt)
    root.box((-289.0, -466.0, 8.40), (82.0, 20.6, 2.20), p["via_conc_lt"])
    for px_w in (-270.0, -304.0):
        root.box((px_w, -470.2, 3.6), (2.1, 2.4, 7.2), p["via_conc_mid"])
