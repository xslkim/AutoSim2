"""Estimated local-review surroundings for Zhongguancun Ave & Danleng St (`zgc`).

Respects the strict north tile boundary (`origin_Y = 7926.6`, tile north `Y = 8000.0`
-> core `y_local <= +73.4 m`, preview margin `+80 m` -> `y_local <= +153.4 m`) and
closes distant avenues for realistic glazing reflections and horizon depth.
"""
from random import Random

from beijing_assets.foliage import summer_sophora, winter_street_tree
from blocks import _office_tower, _palette


def build_context(ir, root):
    p = _palette(ir)
    asphalt = ir.mat("ZGC_Ctx_Asphalt", "#45484e", kind="asphalt", rough=0.85)
    pad = ir.mat("ZGC_Ctx_Pad", "#8e8e8a", rough=0.78)
    line = ir.mat("ZGC_Ctx_Line", "#dad6c8", rough=0.63)
    bark = ir.mat("ZGC_Ctx_Bark", "#554c41", rough=0.90)
    twig = ir.mat("ZGC_Ctx_Twig", "#695f52", rough=0.85)
    leaves = tuple(
        ir.mat(f"ZGC_Ctx_Leaf_{i}", c, kind="leaf", rough=0.71)
        for i, c in enumerate(("#314d27", "#46662f", "#5a7938"))
    )
    rng = Random(202601)

    # 1. Northern Zhongguancun Ave continuation behind Main/Offset (y in [42.0, 148.0] <= 153.4!)
    root.box((4.5, 95.0, -0.09), (31.0, 106.0, 0.18), asphalt)
    for lx in (-7.0, -3.5, 0.0, 7.0, 10.5, 14.0):
        root.box((lx, 95.0, 0.003), (0.14, 104.0, 0.003), line)
    root.box((-48.0, 95.0, 0.0), (74.0, 106.0, 0.28), pad)
    root.box((62.0, 95.0, 0.0), (84.0, 106.0, 0.28), pad)
    for ty in range(48, 142, 16):
        summer_sophora(root.child((-18.0, float(ty), 0.15)), rng, bark, twig, leaves,
                       scale=0.92, distant=True)
        summer_sophora(root.child((22.2, float(ty), 0.15)), rng, bark, twig, leaves,
                       scale=0.92, distant=True)
    _office_tower(root, p, -50.0, 82.0, 34.0, 34.0, 12, "ocean", stone="ivory_stone", coarse=True, seed=901)
    _office_tower(root, p, 52.0, 78.0, 36.0, 36.0, 13, "cyan", coarse=True, seed=902)
    _office_tower(root, p, -52.0, 126.0, 34.0, 30.0, 15, "slate", coarse=True, seed=903)
    _office_tower(root, p, 54.0, 124.0, 36.0, 30.0, 14, "jade", stone="sand_warm", coarse=True, seed=904)

    # 2. Far-West Haidian Street continuation (x in [-335.0, -245.0], y in [-102.0, +40.0])
    root.box((-290.0, -75.5, -0.08), (90.0, 25.0, 0.16), asphalt)
    root.box((-290.0, -24.0, 0.0), (90.0, 78.0, 0.28), pad)
    _office_tower(root, p, -272.0, -34.0, 38.0, 30.0, 10, "slate", stone="ivory_stone", coarse=True, seed=911)
    _office_tower(root, p, -316.0, -26.0, 36.0, 32.0, 13, "cyan", coarse=True, seed=912)

    # 3. Far-East Huangzhuang / Danleng horizon continuation (x in [120.0, 235.0], y in [-545.0, -430.0])
    root.box((178.0, -482.0, -0.08), (116.0, 24.0, 0.16), asphalt)
    root.box((178.0, -446.0, 0.0), (116.0, 46.0, 0.28), pad)
    root.box((178.0, -520.0, 0.0), (116.0, 48.0, 0.28), pad)
    for tx_e in range(126, 224, 18):
        winter_street_tree(root.child((float(tx_e), -469.0, 0.15)), rng, bark, twig, scale=0.92)
    _office_tower(root, p, 152.0, -424.0, 36.0, 28.0, 10, "slate", stone="sand_warm", coarse=True, seed=921)
    _office_tower(root, p, 162.0, -526.0, 38.0, 28.0, 12, "ocean", stone="ivory_stone", coarse=True, seed=922)
