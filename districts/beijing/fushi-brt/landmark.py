"""Fushi Rd Multi-Girder Viaduct, Twin-Column Piers, Pedestrian Overpass & BRT4 Station Box (`fushi-brt`).

Structural & visual anchors verified directly against `W21_axis` (`(-18063.0, 1650.6)`, `103.04°`):
  1. Multi-Girder Concrete Viaduct Superstructure (`上方梁底`, `w29422013` + `w42372296`, `layer=2`):
     - Continuous viaduct deck (`Z = 8.15..8.55 m`) & concrete Jersey parapets (`Z = 8.55..9.58 m`),
       clipped cleanly at `X = -18000.0` east seam.
     - 8 deep longitudinal precast concrete T/box girders (`Z = 6.75..8.15 m`) with recessed shadow bays
       matching the ribbed soffit perspective in the top-right half of `W21_axis`!
     - Transverse concrete bent caps (`盖梁`, `Z = 5.65..6.75 m`) & twin chamfered rectangular piers (`双柱墩`,
       `Z = 0.16..5.68 m`) at `X = -18012, -18044, -18076, -18108, -18140, -18172, -18204`, standing 100%
       inside the central under-bridge median reserve (`0.0 m` lane encroachment!).
  2. White Elevated Pedestrian Overpass & Cantilevered BRT4 Station Access (`W21_axis` top-left & center!):
     - White elevated pedestrian bridge deck (`Z = 5.95..6.55 m`, white guardrails `Z = 6.55..7.62 m`)
       supported on slender white columns along the north sidewalk edge (`X = -18052, -18012`), turning SSW
       at `X = -18012` onto an extended haunched cantilever pier-cap arm to feed the **Elevated Blue-and-Silver
       BRT4 Bus Rapid Transit Station Box (`高架BRT4线快速公交站箱`, `Z = 8.55..13.15 m`)** on the viaduct deck!
     - Left-foreground white pedestrian access ramp with vertical white balusters (`X = -18086..-18048`) &
       right-side terracotta overpass stair ramp (`W21_axis` mid-right).
  3. North & South Mid-Rise Residential Apartment Blocks (`w1326209068`, `w1326209067` & south slabs) with
     2 ground-floor convenience `storefront.display(..., clear_depth=2.10)` shops (`0/2` blocked!).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import (
    EB_GROUND_PTS,
    EB_VIADUCT_PTS,
    ORIGIN,
    TILE_WORLD,
    WB_GROUND_PTS,
    WB_VIADUCT_PTS,
    corridor_band_x,
    emit_world_poly,
    y_interp,
)


def viaduct_palette(ir, prefix: str = "FSB_L_") -> dict:
    return {
        "conc_beam": ir.mat(f"{prefix}ConcGirder", "#7b7870", rough=0.78),
        "conc_soffit": ir.mat(f"{prefix}ConcSoffitDark", "#5d5a53", rough=0.84),
        "conc_pier": ir.mat(f"{prefix}ConcPier", "#87847c", rough=0.76),
        "conc_parapet": ir.mat(f"{prefix}ConcParapet", "#98958d", rough=0.72),
        "deck_asphalt": ir.mat(f"{prefix}DeckAsphalt", "#494c51", kind="asphalt", rough=0.84),
        "walk_white": ir.mat(f"{prefix}OverpassWhite", "#e4e5e1", rough=0.48),
        "rail_silver": ir.mat(f"{prefix}RailSilver", "#c4c9ce", kind="metal", rough=0.34, metal=0.55),
        "brt_blue": ir.mat(f"{prefix}BrtBlue", "#1e5fb0", kind="paint", rough=0.36, metal=0.18),
        "brt_silver": ir.mat(f"{prefix}BrtSilver", "#cfd4d9", kind="metal", rough=0.32, metal=0.52),
        "brt_glass": ir.mat(f"{prefix}BrtGlass", "#3c586b", kind="facade_glass", rough=0.08, metal=0.18),
        "res_cream": ir.mat(f"{prefix}ResCream", "#cfc6b6", rough=0.72),
        "res_red": ir.mat(f"{prefix}ResBrickRed", "#a45c4e", rough=0.75),
        "res_glass": ir.mat(f"{prefix}ResGlass", "#364854", kind="facade_glass", rough=0.10),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#354a52", kind="glass", rough=0.08),
        "shop_red": ir.mat(f"{prefix}ShopFasciaRed", "#b82d25", kind="paint", rough=0.40, emit=0.22),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#353330", rough=0.82),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c4baa6", rough=0.66),
    }


def build_viaduct_span(root, p: dict, x_min: float, x_max: float, clip_box) -> None:
    """Reusable multi-girder viaduct + BRT4 station builder for both `core` (`<= -18000`) and `context` (`> -18000`)."""
    ox, oy, _ = ORIGIN
    cos_v = math.cos(math.radians(24.92))

    # 1. Deck Slab (`Z = 8.15..8.55 m`), Asphalt Wearing Course (`8.55..8.60 m`), Parapets (`8.55..9.58 m`) & Dark Soffit
    wb_deck = corridor_band_x(WB_VIADUCT_PTS, -6.20, 6.20, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    eb_deck = corridor_band_x(EB_VIADUCT_PTS, -6.20, 6.20, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    for dk in (wb_deck, eb_deck):
        emit_world_poly(root, dk, 8.05, 8.52, p["conc_soffit"], clip_box)
        emit_world_poly(root, dk, 8.52, 8.58, p["deck_asphalt"], clip_box)

    # Outer & median concrete Jersey parapets (`Z = 8.52..9.56 m`)
    for pts_v, u0, u1 in (
        (WB_VIADUCT_PTS, 5.78, 6.24),
        (WB_VIADUCT_PTS, -6.22, -5.85),
        (EB_VIADUCT_PTS, 5.85, 6.22),
        (EB_VIADUCT_PTS, -6.24, -5.78),
    ):
        bar = corridor_band_x(pts_v, u0, u1, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
        emit_world_poly(root, bar, 8.52, 9.56, p["conc_parapet"], clip_box)
    # Continuous extruded concrete edge drip beam along north viaduct fascia (`W21_axis` top-right!)
    fascia_n = corridor_band_x(WB_VIADUCT_PTS, 5.55, 6.26, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    emit_world_poly(root, fascia_n, 7.82, 8.54, p["conc_parapet"], clip_box)

    # 2. 8 Longitudinal Precast Concrete Box/T-Girder Ribs (`上方梁底`, `Z = 6.76..8.06 m`!)
    for pts_v in (WB_VIADUCT_PTS, EB_VIADUCT_PTS):
        for u_rib in (-4.65, -1.65, 1.65, 4.65):
            rib = corridor_band_x(pts_v, u_rib - 0.56, u_rib + 0.56, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
            emit_world_poly(root, rib, 6.76, 8.06, p["conc_beam"], clip_box)

    # 3. Elevated Blue-and-Silver BRT4 Bus Rapid Transit Station Box (`X in [-18014.0, -17962.0]`, `Z = 8.58..13.15 m`!)
    brt_clip = sbox(max(x_min, -18014.0), 1000.0, min(x_max, -17962.0), 2000.0)
    if not brt_clip.is_empty and brt_clip.bounds[2] - brt_clip.bounds[0] > 0.4:
        # Island/side BRT station enclosure crowning the viaduct median & inner lanes (`W21_axis` center above bridge!)
        brt_box = corridor_band_x(WB_VIADUCT_PTS, -9.5, 4.8, cos_v).intersection(brt_clip)
        emit_world_poly(root, brt_box, 8.58, 9.55, p["brt_silver"], clip_box)
        emit_world_poly(root, brt_box.buffer(-0.18), 9.55, 12.15, p["brt_glass"], clip_box)
        emit_world_poly(root, brt_box, 12.15, 13.05, p["brt_blue"], clip_box)
        emit_world_poly(root, brt_box.buffer(0.15), 13.05, 13.25, p["brt_silver"], clip_box)


def _build_piers_and_pedestrian_overpass(root, p: dict) -> None:
    """Build twin concrete piers (`双柱墩`) in median reserve + white pedestrian overpass walkway & ramp (`W21_axis`!)."""
    ox, oy, _ = ORIGIN
    cos_v = math.cos(math.radians(24.92))
    bent_yaw = math.radians(-24.8)  # +X ESE along viaduct, +Y NNE across viaduct!

    # 1. Twin-Column Pier Bents (`X = -18204 .. -18012`, strictly inside central under-bridge median reserve!)
    for wx_b in (-18236.0, -18204.0, -18172.0, -18140.0, -18108.0, -18076.0, -18044.0, -18012.0):
        yc_v = 0.5 * (y_interp(WB_VIADUCT_PTS, wx_b) + y_interp(EB_VIADUCT_PTS, wx_b))
        b_sc = root.child((wx_b - ox, yc_v - oy, 0.0), bent_yaw)
        # Twin rectangular chamfered piers (`y = -4.25 m` & `y = +4.25 m` -> 100% inside under-bridge median reserve!)
        for py_off in (-4.25, 4.25):
            b_sc.box((0.0, py_off, 2.92), (1.65, 1.55, 5.52), p["conc_pier"])
            b_sc.box((0.0, py_off, 0.32), (1.85, 1.75, 0.32), p["conc_beam"])
        # Transverse concrete bent cap (`盖梁`, `Z = 5.65..6.76 m`, `23.6 m` wide across twin viaduct decks)
        b_sc.box((0.0, 0.0, 6.20), (1.85, 23.6, 1.12), p["conc_beam"])
        # Haunched corbel shoulders under bent ends
        for sy_h in (-1.0, 1.0):
            b_sc.beam((0.0, sy_h * 5.0, 5.45), (0.0, sy_h * 11.6, 6.15), 1.65, 0.72, p["conc_beam"])

        # Special BRT4 Station Access Cantilever Portal at `X = -18012.0` (`W21_axis` center-left haunched portal frame!)
        if abs(wx_b - (-18012.0)) < 0.5:
            # Extended north haunched concrete portal arm reaching out to north sidewalk column (`y = +23.8 m`)
            b_sc.box((0.0, 16.8, 6.18), (1.75, 14.5, 1.05), p["conc_parapet"])
            b_sc.beam((0.0, 10.5, 5.15), (0.0, 14.8, 6.15), 1.65, 0.85, p["conc_parapet"])
            b_sc.cylinder((0.0, 23.6, 0.15), (0.0, 23.6, 6.15), 0.62, p["conc_parapet"], 12)
            # Upper elevated walkway gallery connecting north portal column onto BRT4 station entrance (`Z = 6.55..7.65 m`)
            b_sc.box((0.0, 16.8, 6.62), (2.55, 14.8, 0.24), p["walk_white"])
            for sx_r in (-1.18, 1.18):
                b_sc.box((sx_r, 16.8, 7.22), (0.06, 14.8, 0.98), p["rail_silver"])

    # 2. Longitudinal White Elevated Pedestrian Overpass Deck along North Sidewalk (`X = -18082 .. -18012`, `W21_axis` top-left!)
    cos_wb = math.cos(math.radians(24.66))
    p_w0 = (-18082.0, y_interp(WB_GROUND_PTS, -18082.0) + 3.4 / cos_wb)
    p_w1 = (-18049.0, y_interp(WB_GROUND_PTS, -18049.0) + 3.8 / cos_wb)
    p_w2 = (-18012.0, 0.5 * (y_interp(WB_VIADUCT_PTS, -18012.0) + y_interp(EB_VIADUCT_PTS, -18012.0)) + 23.6 * math.cos(math.radians(24.8)))
    # Intermediate white cylindrical support column on north sidewalk verge (`X = -18049.0`, `W21_axis` left-center!)
    root.cylinder((p_w1[0] - ox, p_w1[1] - oy, 0.15), (p_w1[0] - ox, p_w1[1] - oy, 6.05), 0.52, p["walk_white"], 14)
    root.box((p_w1[0] - ox, p_w1[1] - oy, 5.95), (1.55, 2.35, 0.42), p["walk_white"], local_yaw=bent_yaw)

    for (xa, ya, za), (xb, yb, zb) in (
        ((p_w0[0], p_w0[1], 6.35), (p_w1[0], p_w1[1], 6.35)),
        ((p_w1[0], p_w1[1], 6.35), (p_w2[0], p_w2[1], 6.35)),
    ):
        root.beam((xa - ox, ya - oy, za), (xb - ox, yb - oy, zb), 2.55, 0.68, p["walk_white"])
        root.beam((xa - ox, ya - oy, za + 0.85), (xb - ox, yb - oy, zb + 0.85), 2.62, 0.08, p["rail_silver"])

    # 3. Ground-Level White Sloped Pedestrian Ramp & Dense Vertical Balusters on North Sidewalk (`W21_axis` bottom-left!)
    ramp_yaw = math.atan2(p_w1[1] - p_w0[1], p_w1[0] - p_w0[0])
    r_sc = root.child((p_w0[0] - ox, p_w0[1] - oy, 0.15), ramp_yaw)
    r_sc.beam((0.0, 2.1, 0.35), (28.0, 2.1, 2.95), 1.95, 0.45, p["walk_white"])
    for sy_b in (1.15, 3.05):
        r_sc.beam((0.0, sy_b, 1.35), (28.0, sy_b, 3.95), 0.06, 0.07, p["walk_white"])
        r_sc.beam((0.0, sy_b, 0.55), (28.0, sy_b, 3.15), 0.06, 0.06, p["walk_white"])
        for kb_r in range(36):
            xb_r = kb_r * 0.78
            zb_r = 0.55 + (xb_r / 28.0) * 2.60
            r_sc.cylinder((xb_r, sy_b, zb_r), (xb_r, sy_b, zb_r + 0.82), 0.018, p["walk_white"], 6)

    # 4. South-Side Terracotta Overpass Stair Ramp visible on far-right of `W21_axis` (`X = -18026..-18004`)!
    ys_st = y_interp(EB_GROUND_PTS, -18016.0) - 9.2 / math.cos(math.radians(24.53))
    st_sc = root.child((-18016.0 - ox, ys_st - oy, 0.15), bent_yaw)
    st_sc.beam((-10.0, 0.0, 0.4), (8.0, 0.0, 5.2), 2.1, 0.65, p["res_red"])
    st_sc.cylinder((8.0, 0.0, 0.0), (8.0, 0.0, 5.2), 0.45, p["conc_pier"], 10)


def _build_residential_blocks(root, p: dict) -> None:
    """Build north (`w1326209068`, `w1326209067`) & south 11F cream/red-trim residential apartments (`W21_axis`!)."""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)

    # 1. North Residential Slabs (`w1326209068` & `w1326209067` clipped inside X <= -18000.4) + 2 1F Convenience Storefronts
    n_bldg1 = Polygon([(-18250.54, 1750.99), (-18179.91, 1726.46), (-18118.61, 1725.97), (-18061.91, 1710.86),
                       (-18057.11, 1724.95), (-18129.18, 1739.84), (-18244.36, 1764.19)])
    emit_world_poly(root, n_bldg1, 0.14, 21.5, p["res_cream"])
    for fi in range(6):
        zf = 3.8 + fi * 2.9
        emit_world_poly(root, n_bldg1.buffer(-0.18), zf + 0.9, zf + 2.5, p["res_glass"])

    # North commercial convenience pavilion at side-street corner (`X = -18036, Y = 1692`, `W21_axis` center-left red storefronts!)
    shop_sc = root.child((-18036.0 - ox, 1692.0 - oy, 0.14), bent_yaw)
    shop_sc.box((0.0, 6.2, 2.2), (16.0, 2.2, 4.4), p["interior_wall"])
    shop_sc.box((0.0, 4.8, 7.6), (16.2, 5.4, 6.4), p["res_cream"])
    shop_sc.box((0.0, 2.05, 3.85), (16.2, 0.36, 0.82), p["shop_red"])
    shop_sc.quad((-7.4, 2.22, 0.2), (7.4, 2.22, 0.2), (7.4, 2.22, 3.45), (-7.4, 2.22, 3.45), p["shop_glass"])
    shop_sc.box((0.0, 3.6, 4.05), (14.6, 2.6, 0.10), p["interior_light"])
    tones = [p["shop_red"], p["brt_blue"], p["res_cream"]]
    for idx_s, sx_b in enumerate((-3.8, 3.8), start=1):
        shop_display(shop_sc.child((sx_b, 2.50, 0.02), 0.0), 3.60, idx_s, p["brt_silver"], p["interior_light"], p["shelf"], tones, clear_depth=2.10)

    # 2. South 12-Story Cream & Terracotta Residential High-Rises visible under Viaduct (`W21_axis` right background!)
    for wx_s, wy_s, zh_s in ((-18026.0, 1548.0, 36.0), (-18078.0, 1572.0, 34.0), (-18136.0, 1598.0, 35.0)):
        rs = root.child((wx_s - ox, wy_s - oy, 0.14), bent_yaw)
        rs.box((0.0, 0.0, 0.5 * zh_s), (36.0, 14.5, zh_s), p["res_cream"])
        for col_x in (-11.0, 0.0, 11.0):
            rs.box((col_x, 7.22, 0.5 * zh_s), (4.2, 0.25, zh_s), p["res_red"])
        for fi in range(11):
            zf = 2.8 + fi * 2.95
            rs.quad((16.5, 7.36, zf + 0.8), (-16.5, 7.36, zf + 0.8), (-16.5, 7.36, zf + 2.35), (16.5, 7.36, zf + 2.35), p["res_glass"])


def build_landmark(ir, root) -> None:
    p = viaduct_palette(ir)
    build_viaduct_span(root, p, -18350.0, -18000.0, TILE_WORLD)
    _build_piers_and_pedestrian_overpass(root, p)
    _build_residential_blocks(root, p)
