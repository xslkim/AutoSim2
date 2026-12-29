"""BJ09 C09 `taiyanggong` 80 m preview context — Fully fenestrated horizon towers & no fake cross-tile junction (`北界 Y=7000 不跨格虚接`).

BJ09 revisions:
  1. Replaces the two unfenestrated `ws.box` horizon monoliths (`(-1038, 7060)` and `(-1138, 7062)`) that appeared as
     blank grey walls in `Route_01.png` and `Main.png` with fully articulated 4-sided `_build_residential_slab` towers!
  2. Respects `北界 Y=7000 不跨格虚接` (`北邻格 [-2,7] 仍未立项`): does NOT fabricate a cross-tile intersection or fake
     signal gantries north of `Y = 7000.0`; provides only a modest preview ground apron & trees (`preview_only`) for
     `Route_01`'s 75 m ground-ray margin plus articulated distant skyline backdrop.
"""
from __future__ import annotations

from random import Random
import shapely.geometry as sg

from beijing_assets.foliage import winter_street_tree
from landmark import _build_residential_slab, _palette
from street import world_poly_to_local, world_scope

_CTX_CLIP = sg.box(-2076.0, 5924.0, -924.0, 7076.0)


def build_context(ir, root) -> None:
    p = _palette(ir)
    ws = world_scope(root)
    asphalt = ir.mat("TYG_Ctx_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("TYG_Ctx_Apron", "#75726d", rough=0.85)
    fence_w = ir.mat("TYG_Ctx_Fence", "#e5e7e9", kind="paint", rough=0.36)
    hedge = ir.mat("TYG_Ctx_Hedge", "#2f3e25", kind="leaf", rough=0.84)
    bark = ir.mat("TYG_Ctx_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("TYG_Ctx_Twig", "#706558", rough=0.84)

    # 1. Modest North Margin Ground Apron & Tree Screen (`Y in [7000.0, 7074.0]`, `preview_only`, NO fake cross-tile road junction!)
    north_apron_w = sg.box(-1225.0, 7000.0, -975.0, 7074.0)
    root.extrude_shapely(world_poly_to_local(north_apron_w, _CTX_CLIP), -0.09, 0.0, apron, top_mat=apron)
    # Soft boundary hedge & avenue trees screening the unmodeled `[-2, 7]` corridor beyond `Y = 7000`
    ws.box((-1116.0, 7014.0, 0.45), (56.0, 2.6, 0.85), hedge)
    for idx, gx_t in enumerate((-1144.0, -1130.0, -1118.0, -1104.0, -1090.0)):
        winter_street_tree(ws.child((gx_t, 7012.0 + (idx % 2) * 5.0, 0.0)), Random(81200 + idx), bark, twig, scale=0.90)

    # Fully 4-sided articulated distant residential skyline towers (`eliminates the blank grey monoliths in Route_01 & Main`!)
    _build_residential_slab(ws, p, -1156.0, -1124.0, 7044.0, 7068.0, 48.0, 15, p["res_pearl"], p["res_slate"], variant=0)
    _build_residential_slab(ws, p, -1106.0, -1072.0, 7048.0, 7070.0, 44.0, 14, p["res_cream"], p["res_warm"], variant=1)
    _build_residential_slab(ws, p, -1056.0, -1022.0, 7042.0, 7066.0, 52.0, 16, p["res_warm"], p["res_trim"], variant=2)

    # 2. Southern & Cross-Street 80 m Margin Preview (`preserved` for `Main`, `Offset`, `TYG_02`)
    sy0, sy1 = -292.0, -214.5
    sym, sspan = 0.5 * (sy0 + sy1), sy1 - sy0
    root.box((4.0, sym, -0.09), (138.0, sspan, 0.14), apron)
    root.box((-2.9, sym, -0.05), (21.4, sspan, 0.10), asphalt)
    root.box((13.8, sym, -0.05), (7.2, sspan, 0.10), asphalt)
    root.box((-19.0, sym, -0.05), (6.4, sspan, 0.10), asphalt)
    root.box((-3.24, sym, 0.52), (0.14, sspan, 1.00), fence_w)
    root.box((-168.0, 120.0, -0.05), (72.0, 36.0, 0.10), asphalt)
    root.box((192.0, 120.0, -0.05), (40.0, 36.0, 0.10), asphalt)
    _build_residential_slab(root, p, -56.0, -24.0, -268.0, -240.0, 46.0, 14, p["res_cream"], p["res_trim"], variant=0)
    _build_residential_slab(root, p, 24.0, 58.0, -266.0, -238.0, 44.0, 13, p["res_warm"], p["res_slate"], variant=1)
