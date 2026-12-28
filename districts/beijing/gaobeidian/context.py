"""Preview-only 80 m margin surroundings for BJ06 C11 `gaobeidian`.

Strictly obeys `[4920, -2080, 6080, -920]` (`lx, ly in [-580, +580]`).
Continues Sub-Site A (`E12_axis` Jingtong Expressway + Batong Line elevated viaduct) eastward to `xa = +395 m`
and Sub-Site B (`E12_facade` Classical Furniture Street) westward/southward within the 80 m preview margin.
"""
from __future__ import annotations

from random import Random

from beijing_assets.foliage import winter_street_tree
from street import site_a_scope, site_b_scope


def build_context(ir, root) -> None:
    asphalt = ir.mat("GBD_Ctx_Asphalt", "#4d5056", kind="asphalt", rough=0.84)
    apron = ir.mat("GBD_Ctx_Apron", "#7a7770", rough=0.85)
    via_conc = ir.mat("GBD_Ctx_ViaConc", "#9b9890", rough=0.78)
    acoustic = ir.mat("GBD_Ctx_Acoustic", "#dcd9d0", rough=0.54)
    grass = ir.mat("GBD_Ctx_Grass", "#6d684f", rough=0.90)
    brick = ir.mat("GBD_Ctx_Brick", "#827e78", rough=0.80)
    bark = ir.mat("GBD_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("GBD_Ctx_Twig", "#706558", rough=0.84)
    lime = ir.mat("GBD_Ctx_Lime", "#ecebe6", kind="paint", rough=0.76)

    # 1. Sub-Site A Eastward Continuation (`xa in [238.0, 392.0], ya in [-40.0, +52.0]`)
    # At `xa = +392, ya = +52`: lx = 136.5 + 389.7 - 5.6 = 520.6 <= 580; ly = 397.9 + 42.3 + 51.7 = 491.9 <= 580!
    sa = site_a_scope(root)
    x0, x1 = 238.0, 392.0
    xm, span = 0.5 * (x0 + x1), x1 - x0
    sa.box((xm, -1.6, -0.05), (span, 7.2, 0.10), asphalt)
    sa.box((xm, 15.0, 0.02), (span, 21.3, 0.12), asphalt)
    sa.box((xm, -22.0, 0.25), (span, 34.0, 0.60), grass)
    sa.box((xm, 38.0, 0.0), (span, 26.0, 0.16), apron)
    # Continuation of Batong Line elevated girder & cream acoustic barrier toward distant horizon
    sa.box((xm, 31.5, 7.3), (span, 9.2, 1.8), via_conc)
    sa.box((xm, 26.8, 9.8), (span, 0.3, 3.2), acoustic)
    sa.box((xm, 36.2, 9.8), (span, 0.3, 3.2), acoustic)
    for px in range(252, 390, 24):
        sa.box((float(px), 31.5, 3.2), (1.9, 2.6, 6.2), via_conc)
    for idx, tx in enumerate(range(244, 386, 14)):
        winter_street_tree(sa.child((float(tx), -5.85, 0.16)), Random(61400 + idx), bark, twig, scale=1.02, lime=lime)

    # Distant horizon towers framing the vanishing point of `E12_axis`
    sa.box((365.0, 14.0, 22.0), (26.0, 18.0, 44.0), acoustic)
    sa.box((378.0, -18.0, 19.0), (24.0, 18.0, 38.0), brick)

    # 2. Sub-Site B Outer Forecourt & Cross-Road Margin (`xb in [-152.0, -92.0], yb in [-80.0, +80.0]`)
    # At `xb = -152, yb = -80`: lx = -317.0 - 151.8 - 3.6 = -472.4 >= -580; ly = -393.5 + 6.9 - 79.9 = -466.5 >= -580!
    sb = site_b_scope(root)
    sb.box((-122.0, 0.0, -0.05), (60.0, 160.0, 0.12), apron)
    sb.box((-128.0, 18.0, 6.5), (28.0, 42.0, 13.0), brick)
