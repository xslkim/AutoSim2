"""BJ12 F05 `xingong` landmarks — Station-front bus island, bike shelters, open walkway & `BD_009 F05-DM` Wanda NE garage ramp forecourt.

Key BJ12 Upgrades (`docs/parallel/BJ12-work.md`, `BD_009 F05-DM-F/R`, `BD_004 F05-XG-F/R`, `BD_006 F05-XL-F/R`):
  1. Preserves all BJ11 East station-front bus-island shelters, three curved white-roofed non-motorized bicycle shelters (`停车棚`),
     and open ground-level pedestrian walkway furniture (`通往万达西南入口的地面开敞步道`), with ZERO duplicate Wanda Mall building
     or `XG_Wanda_*` materials in `core` (loaded once by the coordinator via `wanda_proposal.py`).
  2. Adds the verified `BD_009 F05-DM` north-east exterior forecourt elements along the south side of Huaifang South Rd
     (`X ∈ [-8054, -8001], Y ∈ [-10730.0, -10723.5]`, strictly outside `w705955724`):
     - Sunken underground parking ramp slot (`下沉车库坡道`), warm light-beige stone ramp retaining wall (`浅米色石材坡道挡墙`)
       with stainless tubular top rail, blue `"地下停车场 → 入口"` wall plaque, and silver-white vertical parking pylon crowned
       with a blue `"P"` header (`蓝顶停车牌`).
     - Dark-teal stepped landscape planter curb (`阶梯矮花池墙`), stainless-handrail accessible ramp & forecourt steps, and
       cantilever blue road-guide gantry (`"槐房南路 | ← 住总万科 · 槐房 →"`) on Huaifang South Rd.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import HF_EAST_CX, HF_WEST_CX, OX, OY, W_CARRIAGE, interp_hf, w2l


def _palette(ir):
    return {
        "res_cream": ir.mat("XG_L_ResCream", "#ded8cc", kind="plain", rough=0.70),
        "res_sand": ir.mat("XG_L_ResWarmSand", "#cfc3b0", kind="plain", rough=0.72),
        "res_stone_lt": ir.mat("XG_L_ResCoolStone", "#d5d6d8", kind="stone", rough=0.68),
        "res_terracotta": ir.mat("XG_L_ResTerracotta", "#8e5144", kind="plain", rough=0.74),
        "res_charcoal": ir.mat("XG_L_ResCharcoal", "#464b52", kind="stone", rough=0.72),
        "res_trim": ir.mat("XG_L_ResTrim", "#b2aca0", kind="plain", rough=0.76),
        "res_plinth": ir.mat("XG_L_ResPlinth", "#585652", kind="stone", rough=0.80),
        "res_glass": ir.mat("XG_L_ResGlass", "#344756", kind="facade_glass", rough=0.09),
        "balc_glass": ir.mat("XG_L_BalconyGlass", "#556e7e", kind="glass", rough=0.08),
        "wall_white": ir.mat("XG_L_CompoundWhite", "#e5e3dc", kind="plain", rough=0.68),
        "wall_cap": ir.mat("XG_L_CompoundGreyCap", "#4a4e54", kind="stone", rough=0.72),
        "shelter_inox": ir.mat("XG_L_ShelterInox", "#a3aab2", kind="metal", rough=0.30, metal=0.74),
        "shelter_roof": ir.mat("XG_L_ShelterDarkRoof", "#3d4248", kind="metal", rough=0.38, metal=0.55),
        "shelter_poster": ir.mat("XG_L_ShelterPoster", "#dedad0", kind="plain", rough=0.42, emit=0.20),
        "shed_roof_white": ir.mat("XG_L_BikeShedWhiteRoof", "#eceee9", kind="paint", rough=0.36, metal=0.18),
        "shed_frame_steel": ir.mat("XG_L_BikeShedFrame", "#343940", kind="metal", rough=0.42, metal=0.58),
        "locker_orange": ir.mat("XG_L_ParcelOrange", "#d4632a", kind="paint", rough=0.44),
        "locker_blue": ir.mat("XG_L_ParcelBlue", "#2d7ec4", kind="paint", rough=0.42),
        "ramp_beige_stone": ir.mat("XG_L_GarageRampBeigeStone", "#cbbda6", kind="stone", rough=0.70),
        "ramp_dark_pit": ir.mat("XG_L_GarageRampDark", "#2b2e33", kind="plain", rough=0.84),
        "ramp_rib_conc": ir.mat("XG_L_GarageRampGroove", "#5c6066", kind="stone", rough=0.82),
        "ramp_shutter": ir.mat("XG_L_GarageShutter", "#3d434b", kind="metal", rough=0.46, metal=0.52),
        "warn_yellow": ir.mat("XG_L_HazardYellow", "#e2b129", kind="paint", rough=0.48),
        "warn_black": ir.mat("XG_L_HazardBlack", "#202327", kind="paint", rough=0.58),
        "planter_teal": ir.mat("XG_L_ForecourtPlanterTeal", "#1f474d", kind="stone", rough=0.68),
        "bench_wood": ir.mat("XG_L_BenchTimber", "#8a5c38", kind="plain", rough=0.66),
        "route_red": ir.mat("XG_L_RouteBoardRed", "#b83228", kind="paint", rough=0.42),
        "kiosk_green": ir.mat("XG_L_BusKioskGreen", "#35784f", kind="paint", rough=0.44),
        "metro_navy": ir.mat("XG_L_MetroNavy", "#1b3f78", kind="paint", rough=0.36, metal=0.20),
        "metro_steel": ir.mat("XG_L_MetroDarkSteel", "#2c3138", kind="metal", rough=0.36, metal=0.62),
        "metro_glass": ir.mat("XG_L_MetroCanopyGlass", "#567587", kind="glass", rough=0.06),
        "pav_terracotta": ir.mat("XG_L_EastPavTerracotta", "#9b5642", kind="plain", rough=0.62),
        "pav_silver": ir.mat("XG_L_EastPavSilver", "#bbc2ca", kind="metal", rough=0.36, metal=0.55),
        "pav_glass": ir.mat("XG_L_EastPavGlass", "#4a6272", kind="facade_glass", rough=0.09),
        "shop_glass": ir.mat("XG_L_ShopClearGlass", "#3f5664", kind="glass", rough=0.07),
        "shop_wall": ir.mat("XG_L_ShopRearWall", "#37332f", kind="plain", rough=0.80),
        "shop_light": ir.mat("XG_L_ShopWarmLight", "#f4e3c4", kind="plain", rough=0.36, emit=0.56),
        "shop_shelf": ir.mat("XG_L_ShopShelf", "#c8beb0", kind="plain", rough=0.64),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-8999.0, min(wx0, wx1)) - OX
    xb = min(-8000.5, max(wx0, wx1)) - OX
    ya = max(-10999.4, min(wy0, wy1)) - OY
    yb = min(-10000.5, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_v_w(scope, wx0: float, wy0: float, wx1: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    x0, y0 = w2l(wx0, wy0)
    x1, y1 = w2l(wx1, wy1)
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_station_transfer_canopy(root, p, wx_c: float, wy_c: float, yaw: float, label: str):
    lx, ly = w2l(wx_c, wy_c)
    c = root.child((lx, ly, 0.15), yaw)
    c.box((0.0, 0.0, 0.09), (11.6, 6.4, 0.18), p["res_plinth"])
    c.box((0.0, 0.0, 0.22), (11.0, 5.8, 0.12), p["res_trim"])
    c.box((2.2, 0.0, 1.85), (5.2, 5.0, 3.10), p["metro_glass"])
    c.box((4.65, 0.0, 1.85), (0.30, 5.1, 3.15), p["metro_steel"])
    for sy in (-2.48, 2.48):
        c.box((-0.4, sy, 1.85), (9.4, 0.14, 3.10), p["metro_glass"])
    for rx in (-4.8, -2.4, 0.0, 2.4, 4.8):
        for sy in (-2.52, 2.52):
            c.box((rx, sy, 1.88), (0.22, 0.22, 3.25 + (0.35 if rx < 0 else 0.0)), p["metro_steel"])
        c.beam((rx, -2.85, 3.55 + (-rx / 9.6) * 0.45), (rx, 2.85, 3.55 + (-rx / 9.6) * 0.45), 0.20, 0.22, p["metro_steel"])
    c.beam((-5.6, 0.0, 3.92), (5.2, 0.0, 3.42), 5.95, 0.12, p["metro_glass"])
    for sy_f in (-2.96, 2.96):
        c.beam((-5.6, sy_f, 3.96), (5.2, sy_f, 3.46), 0.14, 0.26, p["pav_silver"])
    c.box((-5.58, 0.0, 3.98), (0.18, 6.02, 0.36), p["pav_silver"])
    c.box((-1.5, 0.0, 3.48), (6.4, 3.6, 0.06), p["shop_light"])
    c.box((-5.66, 0.0, 3.52), (0.14, 5.40, 0.56), p["metro_navy"])
    c.text_3d(label, (-5.76, 0.0, 3.52), 0.30, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=4.8, bold=True, depth=0.025)
    for sy_h in (-1.65, 0.0, 1.65):
        c.beam((-4.6, sy_h, 1.12), (1.2, sy_h, 0.92), 0.045, 0.045, p["shelter_inox"])


def _build_stainless_bus_shelter(root, p, wx: float, wy: float, face_west: bool = True, with_totem: bool = True):
    lx, ly = w2l(wx, wy)
    yaw = (-math.pi * 0.5 + 0.115) if face_west else (math.pi * 0.5 + 0.115)
    s = root.child((lx, ly, 0.16), yaw)
    s.box((0.0, 0.0, 2.76), (10.8, 1.65, 0.12), p["shelter_roof"])
    s.box((0.0, -0.16, 2.84), (10.6, 1.24, 0.08), p["shelter_inox"])
    s.box((0.0, -0.72, 2.66), (4.2, 0.08, 0.14), p["metro_navy"])
    for px in (-4.9, -1.65, 1.65, 4.9):
        s.cylinder((px, 0.42, 0.0), (px, 0.42, 2.74), 0.068, p["shelter_inox"], 10)
        s.cylinder((px, -0.46, 2.54), (px, 0.42, 2.70), 0.038, p["shelter_inox"], 8)
    for bx, bw in ((-3.25, 2.80), (0.0, 2.20), (3.25, 2.80)):
        s.box((bx, 0.42, 1.44), (bw, 0.14, 1.78), p["shelter_inox"])
        s.box((bx, 0.33, 1.44), (bw - 0.22, 0.03, 1.56), p["shelter_poster"])
        s.box((bx, -0.05, 0.46), (1.65, 0.38, 0.05), p["shelter_inox"])
        for lx_b in (bx - 0.62, bx + 0.62):
            s.cylinder((lx_b, -0.05, 0.0), (lx_b, -0.05, 0.45), 0.032, p["metro_steel"], 6)
    s.box((5.85, 0.22, 0.48), (0.78, 0.38, 0.92), p["metro_steel"])
    s.box((5.85, 0.22, 0.96), (0.84, 0.42, 0.06), p["shelter_inox"])
    if with_totem:
        s.box((-7.4, 0.18, 1.34), (1.08, 0.26, 2.46), p["kiosk_green"])
        s.box((-7.4, 0.18, 2.36), (1.16, 0.32, 0.38), p["wall_white"])
        for fx in (-6.1, -5.5):
            s.cylinder((fx, -0.15, 0.0), (fx, -0.15, 2.55), 0.035, p["shelter_inox"], 8)
        s.box((-5.8, -0.15, 1.88), (0.68, 0.06, 1.24), p["wall_white"])
        s.box((-5.8, -0.15, 2.34), (0.68, 0.07, 0.28), p["route_red"])


def _build_bicycle_parking_shelter(root, p, wx_c: float, wy_c: float, length_m: float, width_m: float = 3.8, yaw: float = 0.115):
    lx, ly = w2l(wx_c, wy_c)
    sh = root.child((lx, ly, 0.15), yaw)
    n_bays = max(3, int(round(length_m / 4.2)))
    dy_b = length_m / n_bays
    for bi in range(n_bays + 1):
        yb = -0.5 * length_m + bi * dy_b
        sh.cylinder((-0.34 * width_m, yb, 0.0), (-0.34 * width_m, yb, 2.32), 0.055, p["shed_frame_steel"], 8)
        sh.cylinder((0.34 * width_m, yb, 0.0), (0.34 * width_m, yb, 2.12), 0.055, p["shed_frame_steel"], 8)
        sh.beam((-0.50 * width_m, yb, 2.42), (0.02 * width_m, yb, 2.54), 0.07, 0.08, p["shed_frame_steel"])
        sh.beam((0.02 * width_m, yb, 2.54), (0.50 * width_m, yb, 2.16), 0.07, 0.08, p["shed_frame_steel"])
    sh.beam((-0.24 * width_m, -0.5 * length_m, 2.48), (-0.24 * width_m, 0.5 * length_m, 2.48), 0.52 * width_m, 0.06, p["shed_roof_white"])
    sh.beam((0.26 * width_m, -0.5 * length_m, 2.35), (0.26 * width_m, 0.5 * length_m, 2.35), 0.52 * width_m, 0.06, p["shed_roof_white"])
    sh.box((0.36 * width_m, 0.0, 1.25), (0.04, length_m - 0.3, 1.45), p["metro_glass"])
    sh.beam((0.05 * width_m, -0.48 * length_m, 0.24), (0.05 * width_m, 0.48 * length_m, 0.24), 0.05, 0.05, p["shelter_inox"])
    sh.box((-0.50 * width_m, -0.5 * length_m + 1.1, 2.32), (0.08, 1.85, 0.36), p["locker_blue"])
    sh.text_3d("P 非机动车车棚", (-0.55 * width_m, -0.5 * length_m + 1.1, 2.32), 0.18, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=1.65, bold=True, depth=0.015)


def _build_walkway_and_wanda_forecourt_furniture(root, p) -> None:
    """Open ground-level pedestrian walkway furniture (`通往万达西南入口的地面开敞步道`), `F05-XG` north entrance plaza, AND
    `BD_009 F05-DM` north-east sunken underground garage ramp & stepped forecourt walls (strictly outside `w705955724`!)."""
    # 1. Three bicycle/e-bike parking shelters (`停车棚`) flanking the south & north sides of the open walkway (`Y = -10933` kept wide open!)
    _build_bicycle_parking_shelter(root, p, -8263.5, -10976.0, length_m=18.0, width_m=3.8, yaw=0.115)
    _build_bicycle_parking_shelter(root, p, -8266.0, -10953.0, length_m=16.5, width_m=3.8, yaw=0.115)
    _build_bicycle_parking_shelter(root, p, -8268.5, -10911.0, length_m=15.0, width_m=3.6, yaw=0.115)

    # 2. Wayfinding totems, raised granite landscape planters & low light bollards along the open East-West walkway (`Y ≈ -10939 .. -10926`)
    for wx_t, wy_t, l1, l2 in (
        (-8273.5, -10925.2, "万达广场 西南入口 →", "← 地铁新宫站 · 公交岛"),
        (-8198.0, -10925.0, "万达广场 100m →", "← 槐房西路公交站"),
        (-8118.0, -10925.0, "西南门入口 ↑", "← 新宫地铁站 B口"),
    ):
        tx, ty = w2l(wx_t, wy_t)
        root.box((tx, ty, 0.25), (0.92, 0.42, 0.20), p["res_plinth"])
        root.box((tx, ty, 1.55), (0.76, 0.18, 2.42), p["res_charcoal"])
        root.box((tx, ty, 2.42), (0.78, 0.20, 0.46), p["pav_terracotta"])
        root.text_3d(l1, (tx, ty - 0.11, 2.42), 0.14, p["wall_white"], local_yaw=0.0, max_width=0.70, bold=True, depth=0.015)
        root.text_3d(l2, (tx, ty - 0.11, 1.95), 0.12, p["wall_white"], local_yaw=0.0, max_width=0.70, bold=False, depth=0.015)

    for k_pl in range(5):
        wx_pl = -8208.0 + k_pl * 19.0
        for wy_pl, sgn_b in ((-10941.5, -1.0), (-10923.8, 1.0)):
            _box_w(root, wx_pl - 3.2, wx_pl + 3.2, wy_pl - 0.95, wy_pl + 0.95, 0.15, 0.56, p["res_stone_lt"])
            _box_w(root, wx_pl - 3.35, wx_pl + 3.35, wy_pl - 1.05, wy_pl + 1.05, 0.56, 0.63, p["res_charcoal"])
            _box_w(root, wx_pl + 4.4, wx_pl + 6.8, wy_pl - 0.30, wy_pl + 0.30, 0.15, 0.54, p["pav_terracotta"])
            _box_w(root, wx_pl + 4.35, wx_pl + 6.85, wy_pl - 0.34, wy_pl + 0.34, 0.54, 0.59, p["bench_wood"])
            lx_b, ly_b = w2l(wx_pl - 4.4, wy_pl - sgn_b * 0.4)
            root.cylinder((lx_b, ly_b, 0.15), (lx_b, ly_b, 0.98), 0.08, p["res_charcoal"], 8)
            root.cylinder((lx_b, ly_b, 0.80), (lx_b, ly_b, 0.94), 0.084, p["shop_light"], 8)

    # 2b. Wanda West & SW Entrance Exterior Forecourt Portal, Drop-off Signage & Golden-Street Corner Furniture
    #     (Strictly exterior to `w705955724`: `X <= -8103.4` at SW wing & `X <= -8215.2` / `Y <= -10852.4` at NW wing!)
    #     i) Freestanding Exterior SW Entrance Portal Gateway (`X = -8104.8..-8103.6, Y = -10938.6..-10927.4`, visible down `BJ11_F05_02`)
    for wy_col in (-10938.2, -10927.8):
        _box_w(root, -8105.0, -8103.6, wy_col - 0.55, wy_col + 0.55, 0.15, 0.45, p["res_plinth"])
        _box_w(root, -8104.85, -8103.75, wy_col - 0.42, wy_col + 0.42, 0.45, 4.45, p["res_charcoal"])
        _box_w(root, -8104.92, -8103.68, wy_col - 0.14, wy_col + 0.14, 0.65, 4.10, p["pav_silver"])
    _box_w(root, -8105.6, -8103.4, -10939.4, -10926.6, 4.45, 5.18, p["pav_terracotta"])
    _box_w(root, -8105.8, -8103.3, -10939.6, -10926.4, 5.18, 5.42, p["pav_silver"])
    _box_w(root, -8105.3, -8103.7, -10937.2, -10928.8, 4.38, 4.45, p["shop_light"])
    sw_lbl_x, sw_lbl_y = w2l(-8105.68, -10933.0)
    root.text_3d("万达广场 · 西门", (sw_lbl_x, sw_lbl_y, 4.82), 0.34, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=7.8, bold=True, depth=0.025)

    #     ii) Symmetrical SW Entry Court Feature Planters & Timber Benches (`X = -8117.5..-8110.5`)
    for wy_fp in (-10944.6, -10921.4):
        _box_w(root, -8117.6, -8110.4, wy_fp - 1.35, wy_fp + 1.35, 0.15, 0.60, p["res_stone_lt"])
        _box_w(root, -8117.8, -8110.2, wy_fp - 1.48, wy_fp + 1.48, 0.60, 0.68, p["res_charcoal"])
        by_s = wy_fp + (1.72 if wy_fp < -10933.0 else -1.72)
        _box_w(root, -8116.8, -8111.2, by_s - 0.28, by_s + 0.28, 0.15, 0.48, p["res_plinth"])
        _box_w(root, -8117.0, -8111.0, by_s - 0.32, by_s + 0.32, 0.48, 0.54, p["bench_wood"])

    #     iii) Drop-Off Lay-By Guide Signs & Waiting Shelter Benches beside `p_ny_west` (`车行落客区标识`)
    ny_dx, ny_dy = -8190.21 - (-8303.53), -10983.18 - (-10864.79)
    ny_l = math.hypot(ny_dx, ny_dy)
    ny_ux, ny_uy = ny_dx / ny_l, ny_dy / ny_l
    ny_nx, ny_ny = -ny_uy, ny_ux
    ny_yaw = math.atan2(ny_dy, ny_dx)
    for s_sg, title_sg in ((58.5, "P 即停即走 · 落客区"), (121.5, "P 西门落客港湾")):
        sx_w = -8303.53 + s_sg * ny_ux + 10.15 * ny_nx
        sy_w = -10864.79 + s_sg * ny_uy + 10.15 * ny_ny
        sx_l, sy_l = w2l(sx_w, sy_w)
        sg_c = root.child((sx_l, sy_l, 0.15), ny_yaw)
        sg_c.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.55), 0.045, p["shelter_inox"], 8)
        sg_c.box((0.0, 0.0, 2.25), (0.10, 1.35, 0.62), p["metro_navy"])
        sg_c.text_3d(title_sg, (-0.07, 0.0, 2.25), 0.15, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=1.22, bold=True, depth=0.015)
        # Companion waiting bench & light bollard on the drop-off apron (`n = 11.4 m`)
        sg_c.box((2.4, 1.25, 0.18), (2.2, 0.48, 0.34), p["res_plinth"])
        sg_c.box((2.4, 1.25, 0.37), (2.3, 0.54, 0.06), p["bench_wood"])
        sg_c.cylinder((-2.2, 0.85, 0.0), (-2.2, 0.85, 0.92), 0.075, p["res_charcoal"], 8)
        sg_c.cylinder((-2.2, 0.85, 0.76), (-2.2, 0.85, 0.88), 0.080, p["shop_light"], 8)

    #     iv) Golden-Street West-Corner Commercial Directory Totem & Planter Benches (`(-8219.5, -10855.5)` & `Y = -10857.5`)
    gs_x, gs_y = w2l(-8219.5, -10855.5)
    root.box((gs_x, gs_y, 0.28), (1.35, 0.72, 0.26), p["res_plinth"])
    root.box((gs_x, gs_y, 2.45), (1.12, 0.44, 4.10), p["res_charcoal"])
    root.box((gs_x, gs_y, 4.82), (1.18, 0.48, 0.72), p["pav_terracotta"])
    root.text_3d("槐房金街", (gs_x - 0.61, gs_y, 4.82), 0.22, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=1.0, bold=True, depth=0.02)
    for wx_gp in (-8196.0, -8172.0, -8148.0):
        _box_w(root, wx_gp - 3.0, wx_gp + 3.0, -10858.6, -10856.6, 0.15, 0.56, p["res_stone_lt"])
        _box_w(root, wx_gp - 3.15, wx_gp + 3.15, -10858.7, -10856.5, 0.56, 0.63, p["res_charcoal"])
        _box_w(root, wx_gp - 2.2, wx_gp + 2.2, -10859.25, -10858.75, 0.15, 0.48, p["bench_wood"])

    # 3. Huaifang South Rd North Main Plaza Forecourt (`F05-XG-F/R` & `S17_facade` & `BJ11_F05_01`, `Y = -10729.8 .. -10724.5`)
    hm_x, hm_y = w2l(-8073.5, -10727.6)
    root.cylinder((hm_x, hm_y, 0.15), (hm_x, hm_y, 22.4), 0.24, p["pav_silver"], 12, r2=0.12)
    for ang_i in range(8):
        a0 = ang_i * (math.pi * 0.25)
        a1 = (ang_i + 1) * (math.pi * 0.25)
        rx0, ry0 = hm_x + 2.15 * math.cos(a0), hm_y + 2.15 * math.sin(a0)
        rx1, ry1 = hm_x + 2.15 * math.cos(a1), hm_y + 2.15 * math.sin(a1)
        root.beam((hm_x, hm_y, 21.8), (rx0, ry0, 22.2), 0.05, 0.05, p["shelter_inox"])
        root.beam((rx0, ry0, 22.2), (rx1, ry1, 22.2), 0.06, 0.06, p["shelter_inox"])
        root.box((rx0, ry0, 22.1), (0.34, 0.24, 0.14), p["shop_light"])

    _box_w(root, -8064.5, -8057.2, -10728.0, -10726.7, 0.15, 2.28, p["pav_silver"])
    _box_w(root, -8064.7, -8057.0, -10728.2, -10726.5, 2.28, 2.38, p["res_charcoal"])
    _box_w(root, -8072.2, -8067.6, -10728.2, -10727.2, 0.15, 2.05, p["locker_orange"])
    _box_w(root, -8075.2, -8072.6, -10728.2, -10727.2, 0.15, 2.12, p["locker_blue"])

    pt_x, pt_y = w2l(-8218.5, -10738.0)
    root.box((pt_x, pt_y, 4.2), (1.35, 0.65, 8.1), p["pav_silver"])
    root.box((pt_x, pt_y, 6.8), (1.42, 0.70, 2.4), p["res_charcoal"])

    # 4. `BD_009 F05-DM` & `F05-XG` North Retaining Walls, Parking Signs & NE Sunken Garage Ramp (`BJ13_F05_01`, strictly outside `w705955724`!):
    #    a) North Dark-Teal Landscape Retaining Wall & Iron Picket Fence west of North Main Plaza (`X = -8143.5..-8103.5`) & west of NE Ramp (`X = -8056.5..-8047.4`)
    for wx_rw0, wx_rw1 in ((-8143.5, -8103.5), (-8056.5, -8047.4)):
        _box_w(root, wx_rw0, wx_rw1, -10729.65, -10727.85, 0.15, 0.68, p["planter_teal"])
        _box_w(root, wx_rw0 - 0.08, wx_rw1 + 0.08, -10729.70, -10727.78, 0.68, 0.75, p["res_stone_lt"])
        rx_a, ry_f = w2l(wx_rw0 + 0.25, -10727.95)
        rx_b, _ = w2l(wx_rw1 - 0.25, -10727.95)
        root.beam((rx_a, ry_f, 1.24), (rx_b, ry_f, 1.24), 0.036, 0.036, p["metro_steel"])
        root.beam((rx_a, ry_f, 0.84), (rx_b, ry_f, 0.84), 0.028, 0.028, p["metro_steel"])
        n_pk = max(3, int((wx_rw1 - wx_rw0) / 1.6))
        for kp_f in range(n_pk + 1):
            px_f = rx_a + kp_f * ((rx_b - rx_a) / n_pk)
            root.cylinder((px_f, ry_f, 0.75), (px_f, ry_f, 1.25), 0.018, p["metro_steel"], 6)

    #    b) Sunken Underground Parking Ramp (`下沉车库坡道`, descending East from `X = -8045.6, Z = 0.00 m` to `X = -8027.2, Z = -1.68 m`)
    rx0_l, ry_s = w2l(-8045.6, -10729.1)
    rx1_l, ry_n = w2l(-8027.2, -10725.5)
    ry_mid = 0.5 * (ry_s + ry_n)
    root.beam((rx0_l, ry_mid, 0.0), (rx1_l, ry_mid, -1.68), 3.48, 0.14, p["ramp_dark_pit"])
    # Anti-skid grooved concrete transverse ribs, side wheel-guard curbs & inclined yellow guide dashes along the ramp
    for kr in range(15):
        t_r = (kr + 0.5) / 15.0
        xr_l = rx0_l + t_r * (rx1_l - rx0_l)
        zr_l = -1.68 * t_r + 0.075
        root.box((xr_l, ry_mid, zr_l), (0.36, 3.04, 0.016), p["ramp_rib_conc"])
        if kr % 2 == 0 and 1 <= kr <= 12:
            root.box((xr_l, ry_mid, zr_l + 0.005), (0.95, 0.12, 0.014), p["warn_yellow"])
    for ry_curb in (ry_n - 0.18, ry_s + 0.18):
        root.beam((rx0_l, ry_curb, 0.10), (rx1_l, ry_curb, -1.58), 0.22, 0.18, p["res_stone_lt"])
    # Top & bottom cast-iron transverse drainage trench grates (`坡口与坡底截水沟篦子`, strictly inside ramp slot east of `-8045.85`)
    _box_w(root, -8045.75, -8045.30, -10729.02, -10725.58, -0.04, 0.008, p["metro_steel"])
    _box_w(root, -8028.45, -8027.95, -10729.00, -10725.60, -1.66, -1.56, p["metro_steel"])
    # Ground edging apron & yellow-black throat warning bollards (`地面收边`, strictly outside `p_hf_garage_throat`)
    _box_w(root, -8046.8, -8045.82, -10725.55, -10725.02, 0.0, 0.165, p["res_stone_lt"])
    _box_w(root, -8046.8, -8045.82, -10729.65, -10729.06, 0.0, 0.165, p["res_stone_lt"])
    for wy_tb in (-10725.18, -10729.34):
        tb_x, tb_y = w2l(-8046.30, wy_tb)
        root.cylinder((tb_x, tb_y, 0.16), (tb_x, tb_y, 0.92), 0.055, p["warn_yellow"], 8)
        root.cylinder((tb_x, tb_y, 0.42), (tb_x, tb_y, 0.58), 0.057, p["warn_black"], 8)
        root.cylinder((tb_x, tb_y, 0.72), (tb_x, tb_y, 0.86), 0.057, p["warn_black"], 8)

    #    c) Light-beige stone sunken ramp sidewalls, south facade-gap stone seal & inner yellow-black hazard bands (`坡道入口侧壁`)
    _box_w(root, -8045.8, -8026.75, -10725.55, -10725.12, -1.65, 1.18, p["ramp_beige_stone"])
    _box_w(root, -8045.95, -8026.65, -10725.62, -10725.06, 1.18, 1.26, p["res_trim"])
    # South sidewall widened to `-10729.96` with stone coping cap so it cleanly seals the ground gap beside Wanda's north facade!
    _box_w(root, -8045.8, -8026.75, -10729.96, -10729.08, -1.65, 1.16, p["ramp_beige_stone"])
    _box_w(root, -8045.95, -8026.65, -10729.98, -10729.02, 1.16, 1.24, p["res_trim"])
    for kh_w in range(12):
        t_hw = (kh_w + 0.4) / 12.0
        wx_hw = -8044.8 + t_hw * 16.4
        z_hw = 0.36 - 1.48 * t_hw
        wm = p["warn_yellow"] if (kh_w % 2 == 0) else p["warn_black"]
        _box_w(root, wx_hw - 0.55, wx_hw + 0.55, -10725.60, -10725.54, z_hw - 0.11, z_hw + 0.11, wm)
        _box_w(root, wx_hw - 0.55, wx_hw + 0.55, -10729.10, -10729.04, z_hw - 0.11, z_hw + 0.11, wm)

    # Recessed Portal Lintel, `"限高 2.2m"` Clearance Bar, Convex Mirror & Honest Closed End Shutter at `X ≈ -8027.2` (`未核实地下结构尽端`)
    _box_w(root, -8029.2, -8026.70, -10729.96, -10725.08, 0.62, 1.24, p["ramp_beige_stone"])
    _box_w(root, -8029.3, -8026.65, -10729.98, -10725.06, 1.18, 1.26, p["res_trim"])
    _box_w(root, -8029.25, -8029.05, -10729.08, -10725.55, 0.46, 0.62, p["warn_yellow"])
    for kb_h in (-1.25, -0.45, 0.35, 1.15):
        _box_w(root, -8029.27, -8029.03, -10727.3 + kb_h - 0.18, -10727.3 + kb_h + 0.18, 0.46, 0.62, p["warn_black"])
    lh_x, lh_y = w2l(-8029.30, -10727.3)
    root.text_3d("限高 2.2m", (lh_x, lh_y, 0.88), 0.22, p["metro_navy"], local_yaw=-math.pi * 0.5, max_width=2.4, bold=True, depth=0.02)
    # Convex traffic mirror on north inner sidewall
    mv_x, mv_y = w2l(-8029.55, -10725.68)
    root.cylinder((mv_x, mv_y, 0.08), (mv_x, mv_y - 0.08, 0.08), 0.26, p["locker_orange"], 12)
    root.cylinder((mv_x, mv_y - 0.03, 0.08), (mv_x, mv_y - 0.10, 0.08), 0.22, p["pav_silver"], 12)
    # Recessed closed metallic roller-shutter & backing wall at `X = -8027.35..-8026.75`
    _box_w(root, -8027.45, -8027.25, -10729.10, -10725.52, -1.68, 0.62, p["ramp_shutter"])
    for zs_r in (-1.40, -1.05, -0.70, -0.35, 0.0, 0.32):
        _box_w(root, -8027.49, -8027.43, -10729.04, -10725.58, zs_r - 0.03, zs_r + 0.03, p["metro_steel"])
    _box_w(root, -8027.15, -8026.75, -10729.96, -10725.12, -1.68, 0.62, p["ramp_beige_stone"])

    rl_x0, rl_y = w2l(-8045.6, -10725.35)
    rl_x1, _ = w2l(-8026.9, -10725.35)
    root.beam((rl_x0, rl_y, 1.66), (rl_x1, rl_y, 1.66), 0.045, 0.045, p["shelter_inox"])
    root.beam((rl_x0, rl_y, 1.44), (rl_x1, rl_y, 1.44), 0.032, 0.032, p["shelter_inox"])
    for kp_r in range(8):
        px_r = rl_x0 + kp_r * ((rl_x1 - rl_x0) / 7.0)
        root.cylinder((px_r, rl_y, 1.24), (px_r, rl_y, 1.66), 0.024, p["shelter_inox"], 6)
    # Blue `"地下停车场 → 入口"` plaque mounted on the sunken ramp wall (`F05-DM-F` right!)
    _box_w(root, -8043.8, -8038.6, -10725.11, -10725.03, 0.52, 1.04, p["metro_navy"])
    sg_x, sg_y = w2l(-8041.2, -10725.00)
    root.text_3d("地下停车场 → 入口", (sg_x, sg_y, 0.78), 0.20, p["wall_white"], local_yaw=math.pi, max_width=4.6, bold=True, depth=0.015)

    #    d) Blue-crowned vertical `"P"` parking pylon (`蓝顶停车牌` at `(-8046.6, -10725.1)` + advance `"P"` sign at `(-8098.5, -10725.0)`)
    py_x, py_y = w2l(-8046.6, -10725.1)
    root.box((py_x, py_y, 0.24), (0.64, 0.42, 0.18), p["res_plinth"])
    root.box((py_x, py_y, 1.56), (0.52, 0.26, 2.46), p["wall_white"])
    root.box((py_x, py_y, 3.06), (0.58, 0.30, 0.58), p["metro_navy"])
    root.box((py_x, py_y, 1.85), (0.54, 0.28, 1.15), p["metro_navy"])
    root.text_3d("P", (py_x, py_y + 0.17, 3.06), 0.34, p["wall_white"], local_yaw=math.pi, max_width=0.44, bold=True, depth=0.02)
    root.text_3d("P", (py_x - 0.31, py_y, 3.06), 0.32, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=0.26, bold=True, depth=0.02)
    root.text_3d("车库↓", (py_x, py_y + 0.16, 1.88), 0.15, p["wall_white"], local_yaw=math.pi, max_width=0.46, bold=True, depth=0.015)

    ap_x, ap_y = w2l(-8098.5, -10725.0)
    root.cylinder((ap_x, ap_y, 0.15), (ap_x, ap_y, 2.65), 0.045, p["shelter_inox"], 8)
    root.box((ap_x, ap_y, 2.38), (0.10, 0.86, 0.72), p["metro_navy"])
    root.text_3d("P 停车场 →", (ap_x - 0.07, ap_y, 2.38), 0.16, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=0.78, bold=True, depth=0.015)

    #    e) Stepped Dark-Teal Forecourt Planter Retaining Curb, Iron Picket Fence & Accessible Ramp (`X = -8026.2 .. -8000.8`, `F05-DM-F/R`!)
    _box_w(root, -8026.2, -8014.0, -10729.6, -10726.6, 0.15, 0.72, p["planter_teal"])
    _box_w(root, -8026.25, -8013.95, -10729.65, -10726.55, 0.72, 0.78, p["res_stone_lt"])
    _box_w(root, -8014.0, -8006.2, -10729.6, -10727.0, 0.15, 0.92, p["planter_teal"])
    _box_w(root, -8014.05, -8006.15, -10729.65, -10726.95, 0.92, 0.98, p["res_stone_lt"])
    _box_w(root, -8006.2, -8000.8, -10729.7, -10726.8, 0.15, 0.68, p["res_stone_lt"])
    ef_x0, ef_y = w2l(-8025.8, -10726.72)
    ef_x1, _ = w2l(-8006.5, -10726.72)
    root.beam((ef_x0, ef_y, 1.38), (ef_x1, ef_y, 1.38), 0.035, 0.035, p["metro_steel"])
    for ke_p in range(13):
        px_e = ef_x0 + ke_p * ((ef_x1 - ef_x0) / 12.0)
        root.cylinder((px_e, ef_y, 0.80), (px_e, ef_y, 1.38), 0.018, p["metro_steel"], 6)
    ar_x0, ar_y = w2l(-8006.0, -10726.7)
    ar_x1, _ = w2l(-8001.0, -10726.7)
    root.beam((ar_x0, ar_y, 1.05), (ar_x1, ar_y, 1.48), 0.04, 0.04, p["shelter_inox"])
    root.beam((ar_x0, ar_y, 0.75), (ar_x1, ar_y, 1.18), 0.03, 0.03, p["shelter_inox"])

    #    e) Huaifang South Rd Overhead Blue Cantilever Road-Guide Sign Gantry (`F05-DM-F` center-left at `X = -8036.0`)
    gt_x, gt_y = w2l(-8036.0, -10708.8)
    root.cylinder((gt_x, gt_y, 0.15), (gt_x, gt_y, 6.45), 0.14, p["metro_steel"], 10, r2=0.11)
    root.beam((gt_x, gt_y, 6.05), (gt_x, gt_y - 6.8, 6.05), 0.14, 0.14, p["metro_steel"])
    root.box((gt_x, gt_y - 3.9, 5.85), (0.10, 4.40, 2.05), p["metro_navy"])
    root.text_3d("槐房南路", (gt_x - 0.08, gt_y - 3.9, 6.32), 0.34, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=3.8, bold=True, depth=0.02)
    root.text_3d("← 槐房西路   槐房 →", (gt_x - 0.08, gt_y - 3.9, 5.52), 0.26, p["wall_white"], local_yaw=-math.pi * 0.5, max_width=4.0, bold=True, depth=0.02)


def _build_varied_residential_tower(root, p, wx0: float, wx1: float, wy0: float, wy1: float, n_floors: int = 18, variant: int = 0):
    fh = 2.92
    z_base = 3.40
    z_top = z_base + n_floors * fh
    body_mats = (p["res_cream"], p["res_sand"], p["res_stone_lt"])
    accent_mats = (p["res_terracotta"], p["res_charcoal"], p["res_terracotta"])
    body_m = body_mats[variant % 3]
    acc_m = accent_mats[variant % 3]

    _box_w(root, wx0, wx1, wy0, wy1, 0.14, z_base, p["res_plinth"])
    _box_w(root, wx0, wx1, wy0, wy1, z_base, z_top, body_m)

    xm, ym = 0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1)
    face_east = wx1 < -8320.0
    gable_x = wx1 if face_east else wx0
    g_sgn = 1.0 if face_east else -1.0

    if variant % 3 == 0:
        _box_w(root, gable_x - (1.4 if face_east else 0.1), gable_x + (0.1 if face_east else 1.4), wy0 + 3.0, wy1 - 3.0, z_base, z_top - 0.3, acc_m)
        _box_w(root, xm - 3.8, xm + 3.8, wy0 - 0.10, wy0 + 1.2, z_base, z_top - 0.3, acc_m)
        _box_w(root, wx0 - 0.25, wx1 + 0.25, wy0 - 0.25, wy1 + 0.25, z_top, z_top + 0.70, p["res_trim"])
        _box_w(root, xm - 5.5, xm + 5.5, ym - 3.5, ym + 3.5, z_top + 0.70, z_top + 3.40, body_m)
    elif variant % 3 == 1:
        _box_w(root, wx0 - 0.12, wx1 + 0.12, wy0 - 0.12, wy1 + 0.12, z_base, z_base + 2 * fh, p["res_charcoal"])
        _box_w(root, gable_x - (2.8 if face_east else 0.25), gable_x + (0.25 if face_east else 2.8), wy0 - 0.35, wy0 + 4.4, z_base + 2 * fh, z_top + 0.8, p["balc_glass"])
        _box_w(root, wx0 - 0.30, wx1 + 0.30, wy0 - 0.30, wy1 + 0.30, z_top, z_top + 0.55, p["res_charcoal"])
        _box_w(root, wx0 + 2.5, wx1 - 2.5, wy0 + 2.0, wy1 - 2.0, z_top + 0.55, z_top + 2.60, p["res_charcoal"])
    else:
        _box_w(root, gable_x - (1.2 if face_east else 0.12), gable_x + (0.12 if face_east else 1.2), ym - 2.2, ym + 2.2, z_base, z_top + 1.2, p["balc_glass"])
        _box_w(root, wx0 - 0.22, wx1 + 0.22, wy0 - 0.22, wy1 + 0.22, z_top, z_top + 0.90, acc_m)

    n_cx = max(5, int((wx1 - wx0) / 4.2))
    dx_c = (wx1 - wx0 - 3.2) / n_cx
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        if fi % 3 == 0:
            _box_w(root, wx0 - 0.08, wx1 + 0.08, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.16, fz0 + fh, p["res_trim"])
        for ci in range(n_cx):
            cx_w = wx0 + 1.6 + (ci + 0.5) * dx_c
            if ci % 2 == 0:
                _box_w(root, cx_w - 1.35, cx_w + 1.35, wy0 - 0.48, wy0, fz0 + 0.05, fz0 + 1.05, body_m if variant != 1 else p["balc_glass"])
                _quad_v_w(root, cx_w - 1.25, wy0 - 0.50, cx_w + 1.25, wy0 - 0.50, fz0 + 1.05, fz0 + 2.42, p["res_glass"])
            else:
                _quad_v_w(root, cx_w - 0.95, wy0 - 0.08, cx_w + 0.95, wy0 - 0.08, fz0 + 0.72, fz0 + 2.25, p["res_glass"])
            _quad_v_w(root, cx_w + 1.05, wy1 + 0.08, cx_w - 1.05, wy1 + 0.08, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
        for wy_e in (wy0 + 2.2, ym, wy1 - 2.2):
            if wy0 + 1.2 < wy_e < wy1 - 1.2:
                gx_f = gable_x + g_sgn * 0.12
                if face_east:
                    _quad_v_w(root, gx_f, wy_e - 0.92, gx_f, wy_e + 0.92, fz0 + 0.68, fz0 + 2.28, p["res_glass"])
                else:
                    _quad_v_w(root, gx_f, wy_e + 0.92, gx_f, wy_e - 0.92, fz0 + 0.68, fz0 + 2.28, p["res_glass"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # 1. West Side (`X < -8355`): White-grey compound wall with residential Gatehouse (`Y = -10824`) + Varied `14–20F` Towers
    for wy_w0, wy_w1 in ((-10996.0, -10829.0), (-10819.0, -10735.0), (-10712.0, -10520.0)):
        n_seg = max(2, int((wy_w1 - wy_w0) / 15.0))
        for ks in range(n_seg):
            ya = wy_w0 + ks * ((wy_w1 - wy_w0) / n_seg)
            yb = wy_w0 + (ks + 1) * ((wy_w1 - wy_w0) / n_seg) - 0.2
            wx_wall = interp_hf(HF_WEST_CX, 0.5 * (ya + yb)) - 0.5 * W_CARRIAGE - 6.2
            _box_w(root, wx_wall - 0.36, wx_wall, ya, yb, 0.14, 2.85, p["wall_white"])
            _box_w(root, wx_wall - 0.48, wx_wall + 0.12, ya - 0.08, yb + 0.08, 2.85, 3.12, p["wall_cap"])
            for kp in (0.25, 0.75):
                yp = ya + kp * (yb - ya)
                _box_w(root, wx_wall + 0.02, wx_wall + 0.10, yp - 1.5, yp + 1.5, 1.05, 2.35, p["wall_cap"])

    gx_w = interp_hf(HF_WEST_CX, -10824.0) - 0.5 * W_CARRIAGE - 6.8
    _box_w(root, gx_w - 3.5, gx_w + 0.4, -10831.2, -10828.4, 0.14, 4.20, p["res_charcoal"])
    _box_w(root, gx_w - 3.5, gx_w + 0.4, -10819.6, -10816.8, 0.14, 4.20, p["res_charcoal"])
    _box_w(root, gx_w - 3.8, gx_w + 0.8, -10831.8, -10816.2, 4.20, 4.85, p["res_trim"])

    west_towers = (
        (-8446.0, -8390.0, -10968.0, -10950.0, 15, 1),
        (-8452.0, -8396.0, -10912.0, -10894.0, 17, 2),
        (-8448.0, -8391.0, -10852.0, -10834.0, 20, 0),
        (-8460.0, -8399.0, -10796.0, -10778.0, 16, 1),
        (-8454.0, -8398.0, -10754.0, -10737.0, 19, 2),
        (-8466.0, -8406.0, -10698.0, -10680.0, 18, 0),
        (-8474.0, -8412.0, -10638.0, -10620.0, 15, 1),
        (-8480.0, -8418.0, -10578.0, -10560.0, 17, 2),
        (-8525.0, -8472.0, -10826.0, -10808.0, 20, 2),
    )
    for wx0, wx1, wy0, wy1, n_fl, var in west_towers:
        _build_varied_residential_tower(root, p, wx0, wx1, wy0, wy1, n_floors=n_fl, variant=var)

    # 2. East Station-Front Bus Island Shelters, Northern Tandem Bus Shelters & Canopy
    for wy_isl_sh, has_tot in ((-10970.0, True), (-10913.5, True)):
        wx_isl = interp_hf(HF_EAST_CX, wy_isl_sh) + 0.5 * W_CARRIAGE + 1.68
        _build_stainless_bus_shelter(root, p, wx_isl, wy_isl_sh, face_west=True, with_totem=has_tot)

    wx_sh_e1 = interp_hf(HF_EAST_CX, -10850.0) + 0.5 * W_CARRIAGE + 1.55
    wx_sh_e2 = interp_hf(HF_EAST_CX, -10832.0) + 0.5 * W_CARRIAGE + 1.55
    _build_stainless_bus_shelter(root, p, wx_sh_e1, -10850.0, face_west=True, with_totem=True)
    _build_stainless_bus_shelter(root, p, wx_sh_e2, -10832.0, face_west=True, with_totem=False)
    wx_sh_w = interp_hf(HF_WEST_CX, -10845.0) - 0.5 * W_CARRIAGE - 1.55
    _build_stainless_bus_shelter(root, p, wx_sh_w, -10845.0, face_west=False, with_totem=True)

    _build_station_transfer_canopy(root, p, -8283.2, -10855.5, yaw=0.115, label="地铁接驳 · 站口通道")

    # 3. Bicycle Parking Shelters, Open Walkway Furniture & `F05-XG / F05-DM` Huaifang South Rd Forecourt!
    _build_walkway_and_wanda_forecourt_furniture(root, p)

    # 4. East Roadside Convenience Service Pavilion — 3 registered `storefront_display` bays (`0 / 3` blocked)!
    px0, px1 = -8276.0, -8254.0
    py0, py1 = -10845.0, -10807.0
    _box_w(root, px0 + 3.20, px1, py0, py1, 0.15, 4.40, p["shop_wall"])
    _box_w(root, px0, px1, py0, py1, 4.40, 9.80, p["pav_terracotta"])
    _box_w(root, px0 - 0.22, px1 + 0.22, py0 - 0.22, py1 + 0.22, 9.80, 11.50, p["pav_silver"])
    _quad_v_w(root, px0 + 0.28, py1 - 1.0, px0 + 0.28, py0 + 1.0, 0.20, 4.20, p["shop_glass"])
    _quad_v_w(root, px0 - 0.04, py1 - 2.0, px0 - 0.04, py0 + 2.0, 5.10, 9.20, p["pav_glass"])

    tones = (p["pav_terracotta"], p["pav_silver"], p["kiosk_green"], p["wall_white"])
    for bi in range(3):
        by_c = py0 + 7.0 + bi * 11.5
        dx_l, dy_l = w2l(px0 + 0.56, by_c)
        storefront_display(
            root.child((dx_l, dy_l, 0.16), -math.pi * 0.5),
            3.20,
            bi + 1,
            p["shelter_roof"],
            p["shop_light"],
            p["shop_shelf"],
            tones,
            clear_depth=2.15,
        )

    # 5. North-East Residential Towers & Roadside Retail Podiums (`wy in [-10704, -10475]`)
    _box_w(root, -8312.0, -8286.0, -10703.0, -10645.0, 0.15, 7.6, p["res_sand"])
    _box_w(root, -8312.3, -8285.7, -10703.3, -10644.7, 7.6, 8.1, p["res_charcoal"])
    _quad_v_w(root, -8312.08, -10646.5, -8312.08, -10701.5, 0.35, 3.6, p["shop_glass"])

    ne_towers = (
        (-8298.0, -8244.0, -10688.0, -10670.0, 14, 1),
        (-8308.0, -8252.0, -10628.0, -10610.0, 17, 0),
        (-8316.0, -8260.0, -10566.0, -10548.0, 16, 2),
        (-8324.0, -8268.0, -10506.0, -10488.0, 18, 1),
        (-8215.0, -8160.0, -10695.0, -10677.0, 16, 0),
        (-8148.0, -8102.0, -10698.0, -10681.0, 16, 0),
        (-8085.0, -8042.0, -10700.5, -10685.0, 14, 0),
        (-8084.0, -8054.5, -10636.5, -10622.0, 14, 1),
        (-8084.0, -8054.8, -10583.4, -10569.0, 13, 2),
        (-8053.0, -8023.6, -10611.9, -10597.0, 12, 0),
    )
    for bx0, bx1, by0, by1, nfl, var in ne_towers:
        _build_varied_residential_tower(root, p, bx0, bx1, wy0=by0, wy1=by1, n_floors=nfl, variant=var)
