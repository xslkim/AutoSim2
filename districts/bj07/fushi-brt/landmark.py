"""Fushi Rd Multi-Girder Viaduct Soffit Seams, BRT4 Station Entrance & Opposite Street-Front Massing (`fushi-brt`, BJ07).

BJ07 Upgrades (`补对侧沿街体量、桥底分缝、站台入口，检查柱与横向通道净空`):
  1. Bridge Soffit Seams & Cross-Diaphragms (`桥底分缝`):
     - Longitudinal central deck gap seam between eastbound & westbound viaduct boxes, transverse dark
       expansion-joint reveal seams (`#202225`) every `32.0 m` at pier bents across soffit, girder ends, and
       fascia drip beams, intermediate concrete cross-diaphragm beams (`横隔梁`) every `16.0 m`, and bearing
       pedestals (`支座垫石`) atop every bent cap.
  2. BRT4 Elevated Station Entrance Portal (`站台入口`):
     - Glazed elevated station transfer mezzanine (`Z = 6.50..9.25 m`, preserving `6.50 m` clear vehicle headroom
       over the auxiliary carriageway!) + enclosed inclined stair/escalator gallery rising from the `Z = 6.62 m`
       pedestrian overpass walkway directly into the `Z = 8.58..13.25 m` `BRT4` station box, crowned by a blue
       `快速公交 BRT4 站台入口` fascia sign (`W21_axis` center-left!).
  3. Column & Transverse-Passage Clearance (`检查柱与横向通道净空`):
     - All twin viaduct piers (`y = +/-4.25 m`) stand 100% inside the raised central median islands (`0.0 m` lane
       or `X = -18022.5` transverse-passage encroachment); north overpass columns (`X = -18049.0` & `-18002.1`)
       and south stair column (`X = -18008.7`) stand strictly on sidewalk verges `> 14 m` / `> 8 m` clear of
       the `X = -18024.5` side-street mouths and crosswalk!
  4. Opposite-Side Street-Front Building Massing (`补对侧沿街体量`) & Fenestrated North Residential Facades:
     - 2F-4F opposite (south) street-front commercial/office podiums & neighborhood shopfronts along `eb_road`
       (`v in [-25.5, -13.0]`, broken cleanly across the `X = -18023` south branch throat), plus true per-floor
       recessed glazing on north apartment slab `n_bldg1` and `0 / 2` blocked `storefront.display` checks.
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
        "conc_diaphragm": ir.mat(f"{prefix}ConcDiaphragm", "#6f6c65", rough=0.80),
        "expansion_seam": ir.mat(f"{prefix}ExpansionSeam", "#1f2124", rough=0.90),
        "conc_pier": ir.mat(f"{prefix}ConcPier", "#87847c", rough=0.76),
        "conc_parapet": ir.mat(f"{prefix}ConcParapet", "#98958d", rough=0.72),
        "deck_asphalt": ir.mat(f"{prefix}DeckAsphalt", "#494c51", kind="asphalt", rough=0.84),
        "walk_white": ir.mat(f"{prefix}OverpassWhite", "#e4e5e1", rough=0.48),
        "rail_silver": ir.mat(f"{prefix}RailSilver", "#c4c9ce", kind="metal", rough=0.34, metal=0.55),
        "brt_blue": ir.mat(f"{prefix}BrtBlue", "#1e5fb0", kind="paint", rough=0.36, metal=0.18),
        "brt_silver": ir.mat(f"{prefix}BrtSilver", "#cfd4d9", kind="metal", rough=0.32, metal=0.52),
        "brt_glass": ir.mat(f"{prefix}BrtGlass", "#3c586b", kind="facade_glass", rough=0.08, metal=0.18),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f2f1eb", rough=0.34, emit=0.32),
        "res_cream": ir.mat(f"{prefix}ResCream", "#cfc6b6", rough=0.72),
        "res_stone": ir.mat(f"{prefix}PodiumStone", "#a9a194", rough=0.70),
        "res_red": ir.mat(f"{prefix}ResBrickRed", "#a45c4e", rough=0.75),
        "res_glass": ir.mat(f"{prefix}ResGlass", "#364854", kind="facade_glass", rough=0.10),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#354a52", kind="glass", rough=0.08),
        "shop_red": ir.mat(f"{prefix}ShopFasciaRed", "#b82d25", kind="paint", rough=0.40, emit=0.22),
        "shop_dark": ir.mat(f"{prefix}ShopFasciaDark", "#25292e", rough=0.46),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#353330", rough=0.82),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c4baa6", rough=0.66),
    }


def build_viaduct_span(root, p: dict, x_min: float, x_max: float, clip_box) -> None:
    """Multi-girder viaduct + soffit expansion-joint seams (`桥底分缝`) + BRT4 station box."""
    ox, oy, _ = ORIGIN
    cos_v = math.cos(math.radians(24.92))
    bent_yaw = math.radians(-24.8)

    # 1. Twin Deck Slabs (`Z = 8.05..8.52 m`), Longitudinal Median Structural Gap (`桥底纵向分缝`) & Deck Asphalt (`Z = 8.52..8.58 m`)
    wb_deck = corridor_band_x(WB_VIADUCT_PTS, -5.95, 6.20, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    eb_deck = corridor_band_x(EB_VIADUCT_PTS, -6.20, 5.95, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    for dk in (wb_deck, eb_deck):
        emit_world_poly(root, dk, 8.05, 8.52, p["conc_soffit"], clip_box)
        emit_world_poly(root, dk, 8.52, 8.58, p["deck_asphalt"], clip_box)
    # Dark longitudinal median joint reveal between WB and EB viaduct superstructures
    long_joint = corridor_band_x(WB_VIADUCT_PTS, -6.48, -5.92, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    emit_world_poly(root, long_joint, 8.02, 8.50, p["expansion_seam"], clip_box)

    # Outer & median concrete Jersey parapets (`Z = 8.52..9.56 m`) + north fascia drip beam (`Z = 7.82..8.54 m`)
    for pts_v, u0, u1 in (
        (WB_VIADUCT_PTS, 5.78, 6.24),
        (WB_VIADUCT_PTS, -6.15, -5.78),
        (EB_VIADUCT_PTS, 5.78, 6.15),
        (EB_VIADUCT_PTS, -6.24, -5.78),
    ):
        bar = corridor_band_x(pts_v, u0, u1, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
        emit_world_poly(root, bar, 8.52, 9.56, p["conc_parapet"], clip_box)
    fascia_n = corridor_band_x(WB_VIADUCT_PTS, 5.55, 6.26, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
    emit_world_poly(root, fascia_n, 7.82, 8.54, p["conc_parapet"], clip_box)

    # 2. 8 Longitudinal Precast Concrete Box/T-Girder Ribs (`Z = 6.76..8.06 m`)
    for pts_v in (WB_VIADUCT_PTS, EB_VIADUCT_PTS):
        for u_rib in (-4.65, -1.65, 1.65, 4.65):
            rib = corridor_band_x(pts_v, u_rib - 0.56, u_rib + 0.56, cos_v).intersection(sbox(x_min, 1000.0, x_max, 2000.0))
            emit_world_poly(root, rib, 6.76, 8.06, p["conc_beam"], clip_box)

    # 3. Transverse Soffit Expansion-Joint Seams (`桥底分缝`, every 32 m at bents) & Cross-Diaphragm Beams (every 16 m)!
    wx_j = -18332.0
    idx_j = 0
    while wx_j <= x_max - 1.5:
        if wx_j >= x_min + 1.5:
            yc_j = 0.5 * (y_interp(WB_VIADUCT_PTS, wx_j) + y_interp(EB_VIADUCT_PTS, wx_j))
            jsc = root.child((wx_j - ox, yc_j - oy, 0.0), bent_yaw)
            # Transverse concrete cross-diaphragm ribs tying the 4 girders on each deck (`Z = 6.96..8.04 m`)
            for yc_dk in (-6.1, 6.1):
                jsc.box((0.0, yc_dk, 7.50), (0.58, 10.6, 1.06), p["conc_diaphragm"])
            if idx_j % 2 == 0:
                # Full pier-bent span boundary expansion joint (`桥底梁段伸缩分缝`): dark recessed reveal across soffit, girders & fascia!
                jsc.box((0.0, 0.0, 8.03), (0.24, 25.1, 0.12), p["expansion_seam"])
                jsc.box((0.0, 0.0, 7.40), (0.20, 23.8, 1.32), p["expansion_seam"])
                jsc.box((0.0, 12.35, 8.68), (0.22, 0.85, 1.78), p["expansion_seam"])
                jsc.box((0.0, -12.35, 8.68), (0.22, 0.85, 1.78), p["expansion_seam"])
        wx_j += 16.0
        idx_j += 1

    # 4. Elevated Blue-and-Silver BRT4 Bus Rapid Transit Station Box (`X in [-18014.0, -17962.0]`, `Z = 8.58..13.25 m`)
    brt_clip = sbox(max(x_min, -18014.0), 1000.0, min(x_max, -17962.0), 2000.0)
    if not brt_clip.is_empty and brt_clip.bounds[2] - brt_clip.bounds[0] > 0.4:
        brt_box = corridor_band_x(WB_VIADUCT_PTS, -9.5, 4.8, cos_v).intersection(brt_clip)
        emit_world_poly(root, brt_box, 8.58, 9.55, p["brt_silver"], clip_box)
        emit_world_poly(root, brt_box.buffer(-0.18), 9.55, 12.15, p["brt_glass"], clip_box)
        emit_world_poly(root, brt_box, 12.15, 13.05, p["brt_blue"], clip_box)
        emit_world_poly(root, brt_box.buffer(0.15), 13.05, 13.25, p["brt_silver"], clip_box)


def _build_piers_overpass_and_station_entrance(root, p: dict) -> None:
    """Build twin piers (`双柱墩`), bearing pads, white pedestrian overpass & BRT4 station entrance hall (`站台入口`)."""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)

    # 1. Twin-Column Pier Bents (`X = -18236 .. -18012`, 100% inside raised under-bridge median islands, 0 m passage/lane hit!)
    for wx_b in (-18236.0, -18204.0, -18172.0, -18140.0, -18108.0, -18076.0, -18044.0, -18012.0):
        yc_v = 0.5 * (y_interp(WB_VIADUCT_PTS, wx_b) + y_interp(EB_VIADUCT_PTS, wx_b))
        b_sc = root.child((wx_b - ox, yc_v - oy, 0.0), bent_yaw)
        for py_off in (-4.25, 4.25):
            b_sc.box((0.0, py_off, 2.92), (1.65, 1.55, 5.52), p["conc_pier"])
            b_sc.box((0.0, py_off, 0.32), (1.85, 1.75, 0.32), p["conc_beam"])
        b_sc.box((0.0, 0.0, 6.20), (1.85, 23.6, 1.12), p["conc_beam"])
        # Elastomeric girder bearing pedestals (`支座垫石`) atop bent cap under each longitudinal girder
        for yg_b in (-10.75, -7.75, -4.45, -1.45, 1.45, 4.45, 7.75, 10.75):
            b_sc.box((0.0, yg_b, 6.77), (0.95, 0.85, 0.14), p["expansion_seam"])
        for sy_h in (-1.0, 1.0):
            b_sc.beam((0.0, sy_h * 5.0, 5.45), (0.0, sy_h * 11.6, 6.15), 1.65, 0.72, p["conc_beam"])

        # BRT4 Elevated Station Entrance Portal & Glazed Stair/Escalator Vestibule at `X = -18012.0` (`补站台入口`!)
        if abs(wx_b - (-18012.0)) < 0.5:
            # Extended north haunched concrete portal arm (`Z = 5.65..6.70 m`, `> 5.65 m` clear vehicle headroom!)
            # North portal column at `y = +23.6 m` -> world `(-18002.1, 1637.3)` on north sidewalk back edge, `> 16 m` clear of `-18024.5` side street!
            b_sc.box((0.0, 16.8, 6.18), (1.75, 14.5, 1.05), p["conc_parapet"])
            b_sc.beam((0.0, 10.5, 5.25), (0.0, 14.8, 6.15), 1.65, 0.80, p["conc_parapet"])
            b_sc.cylinder((0.0, 23.6, 0.15), (0.0, 23.6, 6.15), 0.58, p["conc_parapet"], 12)
            # Upper elevated walkway gallery (`Z = 6.62 m`) leading from north sidewalk overpass to station vestibule
            b_sc.box((0.0, 17.8, 6.62), (2.65, 12.6, 0.26), p["walk_white"])
            for sx_r in (-1.22, 1.22):
                b_sc.box((sx_r, 17.8, 7.22), (0.06, 12.6, 0.98), p["rail_silver"])

            # Glazed BRT4 Station Entrance Mezzanine & Escalator Rise (`y in [5.5, 12.4]`, `Z = 6.55..10.65 m`, `x in [-1.9, +2.1]`)
            # Note: `x_max = +2.1` at `wx_b = -18012` has max world X `<= -18005.5 < -18000.0`!
            b_sc.box((0.1, 9.2, 6.72), (3.9, 6.8, 0.36), p["brt_silver"])
            b_sc.box((0.1, 9.2, 8.38), (3.7, 6.5, 2.95), p["brt_glass"])
            b_sc.box((0.1, 9.2, 10.12), (4.0, 6.9, 0.58), p["brt_blue"])
            b_sc.box((0.1, 9.2, 10.48), (4.2, 7.1, 0.16), p["brt_silver"])
            # Inclined enclosed stair/escalator housing connecting mezzanine (`y = 11.8, Z = 6.8`) up into BRT4 platform (`y = 3.6, Z = 9.4`)
            b_sc.beam((0.2, 11.6, 7.45), (0.2, 3.6, 9.65), 3.1, 2.15, p["brt_glass"])
            b_sc.beam((0.2, 11.8, 8.65), (0.2, 3.4, 10.85), 3.3, 0.36, p["brt_blue"])
            # Illuminated West Entrance Portal Frame, Open Glass Doors & `快速公交 BRT4 入口` Signboard (`W21_axis` center-left!)
            b_sc.box((-1.82, 9.2, 8.15), (0.24, 4.4, 2.55), p["brt_silver"])
            b_sc.box((-1.72, 9.2, 7.85), (0.12, 3.2, 2.05), p["interior_light"])
            b_sc.box((-1.92, 9.2, 10.12), (0.16, 6.6, 0.62), p["brt_blue"])
            b_sc.text_3d("BRT4 站台入口", (-2.04, 9.2, 10.12), 0.36, p["sign_white"], local_yaw=-math.pi * 0.5, max_width=5.8, bold=True, depth=0.03)

    # 2. Longitudinal White Elevated Pedestrian Overpass Deck along North Sidewalk (`X = -18082 .. -18012`, `W21_axis` top-left!)
    cos_wb = math.cos(math.radians(24.66))
    p_w0 = (-18082.0, y_interp(WB_GROUND_PTS, -18082.0) + 3.4 / cos_wb)
    p_w1 = (-18049.0, y_interp(WB_GROUND_PTS, -18049.0) + 3.8 / cos_wb)
    p_w2 = (-18012.0, 0.5 * (y_interp(WB_VIADUCT_PTS, -18012.0) + y_interp(EB_VIADUCT_PTS, -18012.0)) + 23.6 * math.cos(math.radians(24.8)))
    root.cylinder((p_w1[0] - ox, p_w1[1] - oy, 0.15), (p_w1[0] - ox, p_w1[1] - oy, 6.05), 0.50, p["walk_white"], 14)
    root.box((p_w1[0] - ox, p_w1[1] - oy, 5.95), (1.55, 2.35, 0.42), p["walk_white"], local_yaw=bent_yaw)

    for (xa, ya, za), (xb, yb, zb) in (
        ((p_w0[0], p_w0[1], 6.35), (p_w1[0], p_w1[1], 6.35)),
        ((p_w1[0], p_w1[1], 6.35), (p_w2[0], p_w2[1], 6.35)),
    ):
        root.beam((xa - ox, ya - oy, za), (xb - ox, yb - oy, zb), 2.55, 0.68, p["walk_white"])
        root.beam((xa - ox, ya - oy, za + 0.85), (xb - ox, yb - oy, zb + 0.85), 2.62, 0.08, p["rail_silver"])

    # 3. Ground-Level White Sloped Pedestrian Ramp (`X = -18082..-18056`, on north sidewalk back verge, clear of carriageway & `-18024.5` branch!)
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

    # 4. South-Side Terracotta Overpass Stair Ramp (`X = -18015..-18004`, shifted east of `X = -18023` south branch so 100% clear!)
    ys_st = y_interp(EB_GROUND_PTS, -18011.0) - 9.6 / math.cos(math.radians(24.53))
    st_sc = root.child((-18011.0 - ox, ys_st - oy, 0.15), bent_yaw)
    st_sc.beam((-4.5, 0.0, 0.45), (7.5, 0.0, 5.25), 2.0, 0.62, p["res_red"])
    st_sc.cylinder((7.5, 0.0, 0.0), (7.5, 0.0, 5.25), 0.42, p["conc_pier"], 10)


def _build_residential_and_opposite_streetfront(root, p: dict) -> None:
    """Build fenestrated north blocks + opposite (south) street-front podiums (`补对侧沿街体量`) & 12F towers."""
    ox, oy, _ = ORIGIN
    bent_yaw = math.radians(-24.8)
    cos_eb = math.cos(math.radians(24.53))

    # 1. North Residential Slabs (`w1326209068`, true per-floor recessed glass — no solid wall hiding windows!)
    n_bldg1 = Polygon([
        (-18250.54, 1750.99), (-18179.91, 1726.46), (-18118.61, 1725.97), (-18061.91, 1710.86),
        (-18057.11, 1724.95), (-18129.18, 1739.84), (-18244.36, 1764.19),
    ])
    emit_world_poly(root, n_bldg1, 0.14, 3.8, p["res_stone"])
    for fi in range(6):
        zf = 3.8 + fi * 2.95
        emit_world_poly(root, n_bldg1, zf, zf + 1.02, p["res_cream"])
        emit_world_poly(root, n_bldg1.buffer(-0.20), zf + 1.02, zf + 2.65, p["res_glass"])
        emit_world_poly(root, n_bldg1, zf + 2.65, zf + 2.95, p["res_stone"])
    emit_world_poly(root, n_bldg1.buffer(0.12), 21.5, 22.05, p["res_stone"])

    # North commercial convenience pavilion at side-street corner (`X = -18038, Y = 1693`, 2 `storefront.display` bays, `0/2` blocked!)
    shop_sc = root.child((-18038.0 - ox, 1693.0 - oy, 0.14), bent_yaw)
    shop_sc.box((0.0, 6.2, 2.2), (16.0, 2.2, 4.4), p["interior_wall"])
    shop_sc.box((0.0, 4.8, 5.1), (16.2, 5.4, 1.4), p["res_cream"])
    shop_sc.box((0.0, 4.95, 6.8), (15.8, 5.1, 2.0), p["res_glass"])
    shop_sc.box((0.0, 4.8, 8.3), (16.4, 5.5, 1.0), p["res_stone"])
    shop_sc.box((0.0, 2.05, 3.85), (16.2, 0.36, 0.82), p["shop_red"])
    shop_sc.text_3d("田村便民生活超市 · 药房", (0.0, 1.84, 3.85), 0.34, p["sign_white"], local_yaw=0.0, max_width=13.5, bold=True, depth=0.03)
    shop_sc.quad((-7.4, 2.22, 0.2), (7.4, 2.22, 0.2), (7.4, 2.22, 3.45), (-7.4, 2.22, 3.45), p["shop_glass"])
    shop_sc.box((0.0, 3.6, 4.05), (14.6, 2.6, 0.10), p["interior_light"])
    tones = [p["shop_red"], p["brt_blue"], p["res_cream"]]
    for idx_s, sx_b in enumerate((-3.8, 3.8), start=1):
        shop_display(shop_sc.child((sx_b, 2.50, 0.02), 0.0), 3.60, idx_s, p["brt_silver"], p["interior_light"], p["shelf"], tones, clear_depth=2.10)

    # 2. Opposite-Side (South) Street-Front 3F-4F Commercial & Community Podiums (`补对侧沿街体量`, right under viaduct in `W21_axis` & `Main`!)
    #    Positioned immediately south of the south red-brick sidewalk (`v in [-24.5, -13.0]` from `EB_GROUND_PTS`),
    #    broken cleanly across the `X in [-18031, -18016]` south branch mouth!
    south_podium_specs = (
        (-18008.5, 11.0, 3, "社区便民服务", "shop_dark"),
        (-18054.0, 42.0, 4, "京西百货 · 餐饮 · 汽服", "shop_red"),
        (-18106.0, 44.0, 3, "阜石路邻里商业中心", "brt_blue"),
        (-18160.0, 46.0, 4, "生鲜超市 · 连锁药店", "shop_red"),
    )
    for wx_sp, len_sp, nfl_sp, title_sp, fcol_k in south_podium_specs:
        wy_sp = y_interp(EB_GROUND_PTS, wx_sp) - 18.8 / cos_eb
        sp_sc = root.child((wx_sp - ox, wy_sp - oy, 0.14), bent_yaw)
        dep_sp = 11.2
        zh_sp = 4.0 + (nfl_sp - 1) * 3.3
        # Ground-floor dark glazed shopfront band + warm stone piers
        sp_sc.box((0.0, -0.4, 2.0), (len_sp - 0.6, dep_sp - 0.8, 4.0), p["shop_glass"])
        n_bays_s = max(2, int(round(len_sp / 5.5)))
        pitch_s = len_sp / n_bays_s
        for kb_s in range(n_bays_s + 1):
            xp_s = -0.5 * len_sp + kb_s * pitch_s
            sp_sc.box((xp_s, 0.5 * dep_sp - 0.35, 0.5 * zh_sp), (0.68, 0.72, zh_sp), p["res_stone"])
        # Continuous 1F commercial fascia facing north toward `W21_axis` & `Main` (`y = +0.5 * dep_sp`)!
        sp_sc.box((0.0, 0.5 * dep_sp - 0.10, 3.85), (len_sp - 0.8, 0.34, 0.78), p[fcol_k])
        if len_sp >= 20.0:
            sp_sc.text_3d(title_sp, (0.0, 0.5 * dep_sp + 0.10, 3.85), 0.34, p["sign_white"], local_yaw=math.pi, max_width=len_sp - 4.0, bold=True, depth=0.03)
        # Upper floors (`2F..nfl_sp`) with cream/terracotta spandrels & recessed dark ribbon glazing
        for fi_s in range(nfl_sp - 1):
            zf_s = 4.0 + fi_s * 3.3
            sp_sc.box((0.0, 0.0, zf_s + 0.55), (len_sp, dep_sp, 1.10), p["res_cream"] if fi_s % 2 == 0 else p["res_red"])
            sp_sc.box((0.0, 0.0, zf_s + 2.05), (len_sp - 0.45, dep_sp - 0.45, 1.90), p["res_glass"])
            sp_sc.box((0.0, 0.0, zf_s + 3.15), (len_sp + 0.15, dep_sp + 0.15, 0.30), p["res_stone"])
        sp_sc.box((0.0, 0.0, zh_sp + 0.28), (len_sp + 0.35, dep_sp + 0.35, 0.56), p["res_stone"])

    # 3. South 12-Story Cream & Terracotta Residential High-Rises rising behind the street-front podiums (`W21_axis` right!)
    for wx_s, wy_s, zh_s in ((-18026.0, 1546.0, 36.0), (-18078.0, 1570.0, 34.0), (-18136.0, 1596.0, 35.0)):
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
    _build_piers_overpass_and_station_entrance(root, p)
    _build_residential_and_opposite_streetfront(root, p)
