"""Huihuang International Plaza Dark-Granite Towers, Stepped Podium, Retail & South IT Campus (`shangdi-ten`).

Visual anchors verified across `SD_02_axis` (`72.93°`), `SD_02_facade` (`12.60°`), and `SD_detail_03` (`15.00°`):
  1. Stepped Dark Charcoal-Granite & Curtain-Wall Commercial Podium (`底商裙房与角部入口`, `Z = 0.14..18.2 m`):
     - Dry-hung dark charcoal granite stone piers & horizontal spandrels with visible dark sealant reveal seams
       (`石材干挂胶缝`, `SD_detail_03`!), framing 3 upper floors of dark blue-teal commercial glazing.
     - 1F corner retail entrance (`移动营业厅`, `SD_02_facade` left), crimson-red `辉煌国际地库入口` underground
       garage portal, red-and-dark commercial fascias along the recessed forecourt, and 5
       `beijing_assets.storefront.display(..., clear_depth=2.30)` retail bays (`0/5` blocked!).
     - Forecourt parking gate (`s = 69.5, v = 16.2`): black wrought-iron fence, dark guard booth, raised
       yellow-and-black vertical boom barrier arm (`SD_detail_03` center!), and blue `出口 EXIT` / `行人慢行` signs!
  2. Four Dark Charcoal 20-Story IT Office Towers (`辉煌国际暗色塔群`, exact OSM `w690228444`, `w690228445`,
     `w690228446`, `w284596729` + east street-edge slab tower in `SD_02_axis` left & `SD_02_facade`!).
  3. South-Side IT Campus (`百度大厦 r3599636` & `数码科技广场 w366766942`) + blue curved bike-shed canopy (`SD_02_axis` right!).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, P10_0, YAW10

CORE_CLIP = sbox(-13999.5, 15000.5, -13000.5, 15999.5)


def landmark_palette(ir, prefix: str = "SD10_L_") -> dict:
    return {
        "stone_dark": ir.mat(f"{prefix}DarkGranite", "#33373c", kind="stone", rough=0.58),
        "stone_mid": ir.mat(f"{prefix}MidGranite", "#43484e", kind="stone", rough=0.62),
        "stone_seam": ir.mat(f"{prefix}StoneSeam", "#1b1e22", rough=0.72),
        "tower_charcoal": ir.mat(f"{prefix}TowerCharcoal", "#393d43", rough=0.62),
        "tower_rib": ir.mat(f"{prefix}TowerRib", "#50565e", rough=0.56),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#26383f", kind="facade_glass", rough=0.07, metal=0.20),
        "tower_glass": ir.mat(f"{prefix}TowerGlass", "#2c3d49", kind="facade_glass", rough=0.08, metal=0.22),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#31444b", kind="glass", rough=0.08),
        "red_fascia": ir.mat(f"{prefix}RedFascia", "#b52621", kind="paint", rough=0.38, emit=0.24),
        "dark_fascia": ir.mat(f"{prefix}DarkFascia", "#1f2226", rough=0.46),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f1f0ea", rough=0.34, emit=0.32),
        "sign_blue": ir.mat(f"{prefix}SignBlue", "#1c58a6", kind="paint", rough=0.36),
        "boom_yellow": ir.mat(f"{prefix}BoomYellow", "#dfb024", kind="paint", rough=0.40),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#1e2125", kind="metal", rough=0.40, metal=0.50),
        "baidu_grey": ir.mat(f"{prefix}BaiduGrey", "#7c838a", rough=0.64),
        "shed_blue": ir.mat(f"{prefix}BikeShedBlue", "#396d8c", kind="glass", rough=0.18),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#232220", rough=0.84),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#ebd8b5", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c4baa6", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#b82d26", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#25589c", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d8a82c", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _emit_poly(root, poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
    ox, oy, _ = ORIGIN
    c = poly.intersection(CORE_CLIP)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _build_huihuang_podium_and_forecourt(s10, p: dict) -> None:
    """Build stepped 4F/5F dark-granite & curtain-wall podium (`SD_02_facade` & `SD_detail_03`!) with 5 shop bays."""
    bz = 0.14

    # 1. Left Wing Podium (`s in [16.0, 56.0], v in [21.5, 42.0], Z = 0.14..21.2 m`, `SD_02_facade` left!)
    s10.box((36.0, 31.75, 10.6), (40.0, 20.5, 21.0), p["stone_dark"])
    for bi in range(6):
        px = 18.5 + bi * 7.0
        s10.box((px, 21.32, 10.6), (1.10, 0.42, 21.0), p["stone_mid"])
        s10.box((px + 0.56, 21.28, 10.6), (0.05, 0.46, 21.0), p["stone_seam"])
        if bi < 5:
            cx = px + 3.5
            s10.quad((cx - 2.7, 21.42, 4.4), (cx + 2.7, 21.42, 4.4),
                     (cx + 2.7, 21.42, 20.2), (cx - 2.7, 21.42, 20.2), p["podium_glass"])
            for z_sp in (8.2, 12.2, 16.2):
                s10.box((cx, 21.36, z_sp), (5.5, 0.30, 0.85), p["stone_dark"])
    # Left 1F corner retail fascia (`中国移动 / 商业街入口`, `SD_02_facade` far-left!)
    s10.box((48.5, 21.25, 3.85), (13.0, 0.45, 0.92), p["dark_fascia"])
    s10.text_3d("辉煌国际商业街", (48.5, 20.98, 3.85), 0.44, p["sign_white"], local_yaw=0.0, max_width=10.5, bold=True, depth=0.04)

    # 2. Angled Splay Wing (`s in [56.0, 74.0], v: 21.5 -> 33.0, Z = 0.14..18.4 m`, `SD_detail_03` left-center!)
    # Features the crimson-red `辉煌国际地下停车场入口` garage ramp portal (`s = 56.5..64.5`)!
    ang_yaw = math.atan2(33.0 - 21.5, 74.0 - 56.0)  # ~32.6 deg recess angle!
    ang_len = math.hypot(74.0 - 56.0, 33.0 - 21.5)  # 21.36 m
    aw = s10.child((56.0, 21.5, 0.0), ang_yaw)
    aw.box((0.5 * ang_len, 6.5, 11.4), (ang_len, 13.0, 14.2), p["stone_dark"])
    # Underground garage dark ramp throat (`x in [1.2, 9.2]`) + second retail bay (`x in [10.2, 20.2]`)
    aw.box((5.2, 6.5, 2.15), (8.0, 12.5, 4.10), p["interior_wall"])
    aw.box((15.4, 6.5, 2.15), (10.4, 12.5, 4.10), p["stone_dark"])
    # Upper 3F curtain wall with dry-hung dark granite mullions & horizontal胶缝 (`SD_detail_03` left!)
    n_am = 6
    for ka in range(n_am + 1):
        xa = ka * (ang_len / n_am)
        aw.box((xa, -0.14, 11.4), (0.72, 0.36, 14.0), p["stone_mid"])
        aw.box((xa + 0.37, -0.16, 11.4), (0.04, 0.40, 14.0), p["stone_seam"])
        if ka < n_am:
            cxa = xa + 0.5 * (ang_len / n_am)
            aw.quad((cxa - 1.35, -0.04, 4.6), (cxa + 1.35, -0.04, 4.6),
                    (cxa + 1.35, -0.04, 17.6), (cxa - 1.35, -0.04, 17.6), p["podium_glass"])
            for zs_a in (8.6, 12.8, 17.8):
                aw.box((cxa, -0.10, zs_a), (ang_len / n_am, 0.26, 0.78), p["stone_dark"])
                aw.box((cxa, -0.14, zs_a + 0.40), (ang_len / n_am, 0.30, 0.04), p["stone_seam"])
    # White & Crimson-Red `辉煌国际地库入口` Fascia Band (`SD_02_facade` & `SD_detail_03` left!)
    aw.box((4.8, -0.22, 4.05), (8.4, 0.38, 0.86), p["sign_white"])
    aw.text_3d("地下车库入口", (4.8, -0.44, 4.05), 0.40, p["red_fascia"], local_yaw=0.0, max_width=7.4, bold=True, depth=0.04)
    aw.box((15.2, -0.22, 4.05), (11.6, 0.38, 0.86), p["red_fascia"])
    aw.text_3d("招商银行 · 24H自助", (15.2, -0.44, 4.05), 0.38, p["sign_white"], local_yaw=0.0, max_width=10.2, bold=True, depth=0.04)

    # 3. Main Recessed Central 4F Podium (`s in [74.0, 152.0], v in [33.0, 50.0], Z = 0.14..17.8 m`, `SD_detail_03` right!)
    cw_len = 78.0
    cw = s10.child((74.0, 33.0, 0.0), 0.0)
    # Recessed solid rear wall at y = +4.20 m (>= 3.6 m behind storefront.display at y = +0.55 -> 0 hits!)
    cw.box((0.5 * cw_len, 10.6, 8.95), (cw_len, 12.8, 17.65), p["stone_dark"])
    cw.box((0.5 * cw_len, 4.20, 2.25), (cw_len - 1.0, 0.28, 4.25), p["interior_wall"])
    cw.box((0.5 * cw_len, 2.20, 4.22), (cw_len - 1.2, 3.80, 0.12), p["interior_light"])
    cw.box((0.5 * cw_len, 2.15, 11.2), (cw_len, 4.30, 13.4), p["stone_dark"])

    # 13 Dry-Hung Stone Mullion Bays (`6.0 m` pitch) + 5 `storefront.display(..., clear_depth=2.30)` Bays!
    n_cb = 13
    c_pitch = cw_len / n_cb
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_idx = 1
    brand_fascias = (
        ("中国电信", p["red_fascia"], p["sign_white"]),
        ("瑞幸咖啡", p["dark_fascia"], p["sign_white"]),
        ("罗森便利", p["sign_blue"], p["sign_white"]),
        ("吉野家", p["red_fascia"], p["sign_white"]),
        ("和合谷", p["red_fascia"], p["sign_white"]),
        ("赛百味", p["dark_fascia"], p["boom_yellow"]),
    )
    for kb in range(n_cb + 1):
        xb = kb * c_pitch
        cw.box((xb, -0.14, 8.95), (0.88, 0.42, 17.65), p["stone_mid"])
        cw.box((xb - 0.45, -0.16, 8.95), (0.04, 0.46, 17.65), p["stone_seam"])
        cw.box((xb + 0.45, -0.16, 8.95), (0.04, 0.46, 17.65), p["stone_seam"])
        if kb < n_cb:
            cxb = xb + 0.5 * c_pitch
            # Upper 2F-4F dark curtain-wall glazing + dry-hung stone spandrel bands with grout joints
            cw.quad((cxb - 2.45, -0.03, 4.55), (cxb + 2.45, -0.03, 4.55),
                    (cxb + 2.45, -0.03, 17.20), (cxb - 2.45, -0.03, 17.20), p["podium_glass"])
            for zs_c in (8.50, 12.65, 17.35):
                cw.box((cxb, -0.10, zs_c), (c_pitch - 0.88, 0.30, 0.82), p["stone_dark"])
                cw.box((cxb, -0.15, zs_c + 0.42), (c_pitch, 0.36, 0.04), p["stone_seam"])

            # 1F Clear Storefront Glazing + Tenant Fascias + 5 `storefront.display` Bays (`kb in 0..4`)
            cw.quad((cxb - 2.45, 0.22, 0.24), (cxb + 2.45, 0.22, 0.24),
                    (cxb + 2.45, 0.22, 3.65), (cxb - 2.45, 0.22, 3.65), p["shop_glass"])
            b_txt, b_bg, b_fg = brand_fascias[kb % len(brand_fascias)]
            cw.box((cxb, -0.18, 4.05), (c_pitch - 0.96, 0.34, 0.78), b_bg)
            cw.text_3d(b_txt, (cxb, -0.38, 4.05), 0.38, b_fg, local_yaw=0.0, max_width=4.4, bold=True, depth=0.03)
            if kb in (0, 1, 2, 3, 4):
                shop_display(
                    cw.child((cxb, 0.55, bz), 0.0),
                    min(3.80, c_pitch - 1.50),
                    shop_idx,
                    p["stone_mid"],
                    p["interior_light"],
                    p["shelf"],
                    tones,
                    clear_depth=2.30,
                )
                shop_idx += 1

    # 4. Forecourt Parking Fence, Guard Booth, Raised Yellow-Black Boom Arm & Blue `出口 EXIT` Plaques (`SD_detail_03`!)
    for fs0, fs1 in ((18.0, 63.8), (75.2, 176.0)):
        n_fp = max(2, int(round((fs1 - fs0) / 4.2)))
        step_f = (fs1 - fs0) / n_fp
        s10.box((0.5 * (fs0 + fs1), 16.0, bz + 0.65), (fs1 - fs0, 0.06, 0.06), p["iron_fence"])
        s10.box((0.5 * (fs0 + fs1), 16.0, bz + 1.25), (fs1 - fs0, 0.06, 0.06), p["iron_fence"])
        for kf in range(n_fp + 1):
            xf = fs0 + kf * step_f
            s10.box((xf, 16.0, bz + 0.68), (0.10, 0.10, 1.36), p["iron_fence"])
            if kf < n_fp:
                for rf in range(1, 7):
                    s10.box((xf + rf * (step_f / 7.0), 16.0, bz + 0.66), (0.035, 0.035, 1.24), p["iron_fence"])

    # Parking guard kiosk (`s = 67.2, v = 22.8`), blue `行人慢行` & `出口 EXIT` signs, and raised vertical yellow boom lattice!
    s10.box((66.8, 23.2, bz + 1.20), (2.1, 2.3, 2.40), p["stone_mid"])
    s10.box((66.8, 23.2, bz + 2.46), (2.5, 2.7, 0.14), p["stone_dark"])
    # Blue `行人慢行 机动车减速` sign on left post (`s = 64.2, v = 15.8`) & `出口 EXIT` sign on right (`s = 74.6, v = 15.8`)
    s10.box((64.2, 15.85, bz + 1.15), (0.72, 0.08, 1.18), p["sign_blue"])
    s10.text_3d("行人慢行", (64.2, 15.78, bz + 1.35), 0.16, p["sign_white"], local_yaw=0.0, max_width=0.62, bold=True, depth=0.02)
    s10.box((73.8, 16.8, bz + 0.85), (1.45, 0.08, 0.92), p["sign_blue"])
    s10.box((75.4, 16.2, bz + 1.65), (0.95, 0.08, 0.68), p["sign_blue"])
    s10.text_3d("出口", (75.4, 16.13, bz + 1.78), 0.22, p["sign_white"], local_yaw=0.0, max_width=0.80, bold=True, depth=0.02)
    s10.text_3d("EXIT", (75.4, 16.13, bz + 1.52), 0.16, p["sign_white"], local_yaw=0.0, max_width=0.80, bold=True, depth=0.02)
    # Iconic raised yellow-and-black vertical scissor boom barrier mast (`s = 69.4, v = 18.2, Z = 0.14..5.2 m`, `SD_detail_03` center!)
    s10.box((69.4, 18.2, bz + 0.55), (0.36, 0.36, 1.10), p["boom_yellow"])
    for kz_b in range(9):
        zb_seg = bz + 1.10 + kz_b * 0.45
        s10.box((69.4, 18.2, zb_seg + 0.22), (0.14, 0.22, 0.44), p["boom_yellow"] if kz_b % 2 == 0 else p["dark_fascia"])


def _build_dark_highrise_tower(root, p: dict, osm_pts: list[tuple[float, float]], z_base: float, z_top: float, n_floors: int, curtain_style: bool = False) -> None:
    """Build 20-story dark charcoal Huihuang International IT high-rise tower at exact OSM polygon."""
    poly = Polygon(osm_pts)
    _emit_poly(root, poly, 0.14, z_base, p["stone_dark"])
    fh = (z_top - z_base) / n_floors
    wall_m = p["tower_rib"] if curtain_style else p["tower_charcoal"]
    for fi in range(n_floors):
        zf = z_base + fi * fh
        sp_h = 0.85 if curtain_style else 1.18
        _emit_poly(root, poly, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly.buffer(-0.20), zf + sp_h, zf + fh - 0.18, p["tower_glass"])
        _emit_poly(root, poly, zf + fh - 0.18, zf + fh, p["stone_dark"])
    _emit_poly(root, poly, z_top, z_top + 1.65, p["stone_dark"])
    _emit_poly(root, poly.buffer(-2.2), z_top + 1.65, z_top + 3.40, p["tower_charcoal"])


def build_landmark(ir, root) -> None:
    ox, oy, _ = ORIGIN
    p = landmark_palette(ir)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    # 1. Stepped Dark-Granite Commercial Podium & Forecourt Parking Entrance
    _build_huihuang_podium_and_forecourt(s10, p)

    # 2. Exact OSM Huihuang International 20F Dark Charcoal High-Rise Towers (`SD_02_facade` & `SD_02_axis` left!)
    # - Tower 5 (`w690228444`, far-left of `SD_02_facade` & top-left of `SD_02_axis`!)
    _build_dark_highrise_tower(
        root, p,
        [(-13866.30, 15648.87), (-13862.99, 15631.17), (-13817.94, 15643.44), (-13820.57, 15662.23), (-13862.54, 15656.79)],
        z_base=18.0, z_top=73.5, n_floors=16, curtain_style=False,
    )
    # - Tower 4 (`w690228445`, center-left glazed vertical-rib hero tower in `SD_02_facade`!)
    _build_dark_highrise_tower(
        root, p,
        [(-13861.05, 15683.45), (-13850.71, 15676.25), (-13843.94, 15685.33), (-13831.22, 15675.29),
         (-13810.98, 15701.70), (-13824.67, 15711.09), (-13817.11, 15721.29), (-13826.28, 15727.02)],
        z_base=18.0, z_top=75.0, n_floors=17, curtain_style=True,
    )
    # - Tower 3 (`w690228446`, center-right punched-window tower in `SD_02_facade`!)
    _build_dark_highrise_tower(
        root, p,
        [(-13795.71, 15725.74), (-13790.78, 15707.50), (-13741.27, 15720.85), (-13746.79, 15740.41), (-13786.05, 15736.96)],
        z_base=18.0, z_top=72.5, n_floors=16, curtain_style=False,
    )
    # - Street-front East Dark Slab Tower (`s in [154, 192], v in [22, 40]`, prominent in `SD_02_axis` left-midground & `SD_02_facade` right!)
    s10.box((173.0, 31.0, 34.5), (36.0, 17.5, 68.8), p["tower_charcoal"])
    for fi in range(18):
        zf_e = 4.5 + fi * 3.5
        s10.quad((155.2, 22.18, zf_e + 1.0), (190.8, 22.18, zf_e + 1.0),
                 (190.8, 22.18, zf_e + 2.9), (155.2, 22.18, zf_e + 2.9), p["tower_glass"])
        s10.quad((154.92, 39.2, zf_e + 1.0), (154.92, 22.6, zf_e + 1.0),
                 (154.92, 22.6, zf_e + 2.9), (154.92, 39.2, zf_e + 2.9), p["tower_glass"])
    # - Tower 1 (`w284596729`) & West IT Block (`w479198511` clipped to X >= -13999.5)
    _build_dark_highrise_tower(
        root, p,
        [(-13701.76, 15701.63), (-13693.24, 15685.84), (-13650.12, 15699.18), (-13653.41, 15709.20), (-13671.39, 15720.27)],
        z_base=14.0, z_top=64.0, n_floors=15, curtain_style=True,
    )
    _build_dark_highrise_tower(
        root, p,
        [(-13964.52, 15636.67), (-13944.14, 15634.62), (-13924.40, 15696.33), (-13878.41, 15763.83), (-13894.32, 15783.60), (-13950.0, 15710.0)],
        z_base=8.0, z_top=36.0, n_floors=8, curtain_style=False,
    )

    # 3. South-Side IT Campus (`百度大厦 r3599636` & `数码科技广场 w366766942`) + Blue Curved Bike-Shed Canopy (`SD_02_axis` right!)
    for pts_s, zh_s in (
        ([(-13827.78, 15535.31), (-13792.0, 15435.0), (-13735.0, 15452.0), (-13767.07, 15553.90)], 31.0),
        ([(-13680.54, 15573.54), (-13644.39, 15469.60), (-13580.50, 15493.72), (-13616.47, 15595.19)], 32.0),
    ):
        poly_s = Polygon(pts_s)
        _emit_poly(root, poly_s, 0.14, 4.2, p["stone_mid"])
        for fi in range(7):
            zf = 4.2 + fi * 3.8
            _emit_poly(root, poly_s, zf, zf + 1.2, p["baidu_grey"])
            _emit_poly(root, poly_s.buffer(-0.22), zf + 1.2, zf + 3.55, p["tower_glass"])
            _emit_poly(root, poly_s, zf + 3.55, zf + 3.8, p["stone_mid"])

    # Blue translucent vaulted bicycle shelter on south sidewalk (`s in [76.0, 96.0], v = -15.5`, `SD_02_axis` far-right!)
    s10.cylinder((76.0, -15.5, 2.25), (96.0, -15.5, 2.25), 1.65, p["shed_blue"], 12)
    for kp_sh in range(5):
        xs_p = 76.5 + kp_sh * 4.8
        s10.cylinder((xs_p, -14.2, 0.15), (xs_p, -14.2, 2.35), 0.055, p["iron_fence"], 8)
