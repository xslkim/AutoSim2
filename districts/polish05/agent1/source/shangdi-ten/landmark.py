"""Architecture study. Reuse the campus, shops and street frame of polish01."""
from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, P10_0, YAW10, build_road_corridors

CORE_CLIP = sbox(-13999.6, 15000.3, -13000.4, 15999.6)


def landmark_palette(ir, prefix: str = "SD10_L_") -> dict:
    return {
        "stone_dark": ir.mat(f"{prefix}DarkGranite", "#32363b", kind="stone", rough=0.58),
        "stone_mid": ir.mat(f"{prefix}MidGranite", "#454a51", kind="stone", rough=0.62),
        "stone_light": ir.mat(f"{prefix}LightGranite", "#686e75", kind="stone", rough=0.60),
        "stone_warm": ir.mat(f"{prefix}WarmBeigeStone", "#b3a896", kind="stone", rough=0.66),
        "cream_trim": ir.mat(f"{prefix}CreamTrim", "#d5cec0", kind="stone", rough=0.64),
        "rongke_white": ir.mat(f"{prefix}RongkeWhite", "#dcdad3", kind="stone", rough=0.60),
        "shuma_white": ir.mat(f"{prefix}ShumaWhite", "#e4e3dc", kind="stone", rough=0.58),
        "brick_campus": ir.mat(f"{prefix}CampusTerracotta", "#8e5a49", rough=0.70),
        "brick_red_deep": ir.mat(f"{prefix}BrickDeep", "#78493c", rough=0.72),
        "alu_silver": ir.mat(f"{prefix}AluSilver", "#9ea5ad", kind="metal", rough=0.42, metal=0.42),
        "alu_dark": ir.mat(f"{prefix}AluDark", "#2b3036", kind="metal", rough=0.44, metal=0.38),
        "stone_seam": ir.mat(f"{prefix}StoneSeam", "#1b1e22", rough=0.72),
        "tower_charcoal": ir.mat(f"{prefix}TowerCharcoal", "#383c42", rough=0.62),
        "tower_rib": ir.mat(f"{prefix}TowerRib", "#4f555e", rough=0.55),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#26383f", kind="facade_glass", rough=0.07, metal=0.20),
        "tower_glass": ir.mat(f"{prefix}TowerGlass", "#2b3d4a", kind="facade_glass", rough=0.08, metal=0.22),
        "curtain_blue": ir.mat(f"{prefix}CurtainBlue", "#314857", kind="facade_glass", rough=0.07, metal=0.24),
        "shuma_glass": ir.mat(f"{prefix}ShumaGlass", "#4a6375", kind="facade_glass", rough=0.06, metal=0.26),
        "bridge_glass": ir.mat(f"{prefix}BridgeGlass", "#344e5c", kind="glass", rough=0.07, metal=0.16),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#31444b", kind="glass", rough=0.08),
        "red_fascia": ir.mat(f"{prefix}RedFascia", "#b52621", kind="paint", rough=0.38, emit=0.24),
        "dark_fascia": ir.mat(f"{prefix}DarkFascia", "#1f2226", rough=0.46),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f1f0ea", rough=0.34, emit=0.32),
        "sign_blue": ir.mat(f"{prefix}SignBlue", "#1c58a6", kind="paint", rough=0.36),
        "sign_green": ir.mat(f"{prefix}SignGreen", "#1f6b45", kind="paint", rough=0.38),
        "boom_yellow": ir.mat(f"{prefix}BoomYellow", "#dfb024", kind="paint", rough=0.40),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#1e2125", kind="metal", rough=0.40, metal=0.50),
        "mesh_green": ir.mat(f"{prefix}FenceGreen", "#274a37", kind="metal", rough=0.48, metal=0.30),
        "hedge_dark": ir.mat(f"{prefix}CampusHedge", "#2b3c27", kind="leaf", rough=0.82),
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


def _emit_poly(root, poly, z0: float, z1: float, wall_m: int, top_m: int | None = None, road_avoid=None) -> None:
    ox, oy, _ = ORIGIN
    g = poly.intersection(CORE_CLIP)
    if road_avoid is not None:
        g = g.difference(road_avoid)
    if g.is_empty:
        return
    root.extrude_shapely(translate(g, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _add_poly_pilasters(
    root,
    poly: Polygon,
    z0: float,
    z1: float,
    spacing: float,
    pw: float,
    pd: float,
    mat: int,
    road_avoid=None,
    sub_mullion_mat: int | None = None,
) -> None:
    if poly.is_empty or z1 <= z0 + 0.3:
        return
    geoms = [poly] if isinstance(poly, Polygon) else list(getattr(poly, "geoms", ()))
    ox, oy, _ = ORIGIN
    zc = 0.5 * (z0 + z1)
    hz = z1 - z0
    for gm in geoms:
        coords = list(gm.exterior.coords)
        for (x0, y0), (x1, y1) in zip(coords, coords[1:]):
            seg = math.hypot(x1 - x0, y1 - y0)
            if seg < 3.6:
                continue
            yaw = math.atan2(y1 - y0, x1 - x0)
            n_b = max(1, int(round(seg / spacing)))
            step = seg / n_b
            tx, ty = (x1 - x0) / seg, (y1 - y0) / seg
            for k in range(n_b + 1):
                s_p = k * step
                wx, wy = x0 + s_p * tx, y0 + s_p * ty
                if not (-13998.5 <= wx <= -13001.5 and 15000.6 <= wy <= 15998.5):
                    continue
                if road_avoid is not None and road_avoid.contains(Point(wx, wy)):
                    continue
                sc = root.child((wx - ox, wy - oy, 0.0), yaw)
                sc.box((0.0, 0.0, zc), (pw, pd, hz), mat)
                if sub_mullion_mat is not None and k < n_b:
                    wx_m, wy_m = x0 + (s_p + 0.5 * step) * tx, y0 + (s_p + 0.5 * step) * ty
                    if (-13998.5 <= wx_m <= -13001.5 and 15000.6 <= wy_m <= 15998.5) and (
                        road_avoid is None or not road_avoid.contains(Point(wx_m, wy_m))
                    ):
                        scm = root.child((wx_m - ox, wy_m - oy, 0.0), yaw)
                        scm.box((0.0, 0.0, zc), (0.14, 0.22, hz), sub_mullion_mat)


def _build_skybridge(s10, p: dict, pt_a: tuple[float, float], pt_b: tuple[float, float], z_bot: float = 12.2, z_top: float = 17.1, width: float = 4.6) -> None:
    dx, dy = pt_b[0] - pt_a[0], pt_b[1] - pt_a[1]
    span = math.hypot(dx, dy)
    yaw = math.atan2(dy, dx)
    br = s10.child((pt_a[0], pt_a[1], 0.0), yaw)
    mid_h = 0.5 * (z_bot + z_top)
    br.box((0.5 * span, 0.0, z_bot + 0.34), (span, width, 0.68), p["stone_dark"])
    br.box((0.5 * span, 0.0, z_top - 0.30), (span + 0.2, width + 0.28, 0.60), p["stone_mid"])
    for ks_l in range(3):
        xl = (ks_l + 0.5) * (span / 3.0)
        br.box((xl, 0.0, z_bot - 0.01), (span / 4.2, 1.1, 0.04), p["interior_light"])
    n_m = max(3, int(round(span / 3.4)))
    for sy in (-0.5 * width + 0.12, 0.5 * width - 0.12):
        br.box((0.5 * span, sy, mid_h), (span - 0.4, 0.14, z_top - z_bot - 1.15), p["bridge_glass"])
        br.box((0.5 * span, sy, 0.5 * (z_bot + z_top)), (span - 0.2, 0.22, 0.34), p["stone_dark"])
        for km in range(n_m + 1):
            xm = km * (span / n_m)
            br.box((xm, sy, mid_h), (0.34, 0.28, z_top - z_bot - 0.4), p["stone_mid"])
    for xc_p in (0.14 * span, 0.86 * span):
        for yc_p in (-0.5 * width + 0.36, 0.5 * width - 0.36):
            br.box((xc_p, yc_p, 0.5 * z_bot + 0.07), (0.64, 0.64, z_bot - 0.14), p["stone_dark"])


def _build_huihuang_podium_and_forecourt(s10, p: dict) -> None:
    bz = 0.14

    s10.box((29.0, 32.13, 11.2), (26.0, 19.72, 22.2), p["stone_dark"])
    s10.box((50.5,32.34,9.48),(18.,19.26,9.86),p['inner'])
    s10.box((49.5,27.46,2.19),(16.7,1.8,4.19),p['deep'])
    for bi in range(4):
        px = 18.5 + bi * 7.0
        s10.box((px, 21.32, 11.2), (1.10, 0.42, 22.2), p["stone_mid"])
        if bi==3:break
        _fin_grid(s10.child((px,21.5,0.)),7.,5,4.5,21.9,15,p)
    s10.box((18.42,20.94,2.52),(.34,.44,4.82),p['redtile'])
    s10.box((21.94,20.94,4.78),(7.34,.44,.37),p['redtile'])
    # The western storefront has glazed double doors facing the avenue.
    for j in range(3):
        shop=s10.child((44.95+j*5.73,21.5,0.))
        _retail(shop,5.58,p,j+1,inner=4.1)
        for i in range(5 if j!=2 else 0):
            x=-2.32+i*.61
            shop.box((x,1.43,.69),(.52,.64,1.07),p['walnut'])
            shop.box((x,1.43,1.29),(.52,.64,.13),p['chalk'])
            shop.box((x,1.47,1.55),(.36,.25,.41),p['tone'+str((i+j)%4)])
        shop.box((0.,2.24,4.03),(5.7,4.98,.73),p['alcove'])
        shop.box((0.,-1.1,4.25),(5.83,2.3,.33),p['graphite'])
        shop.box((0.,-2.31,3.91),(5.76,.24,.82),p['dark_fascia'])
        shop.box((0.,-2.44,3.54),(5.76,.053,.043),p['silk'])
        for i in range(4):
            shop.cylinder((-2.+1.32*i,-1.56,3.97),(-2.+1.32*i,-1.56,4.09),.081,p['tube'],12)
        for i in range(14):
            shop.box((-2.68+.412*i,-1.,4.055),(.047,1.97,.067),p['web'])
        if j==2:
            # The 24 h lobby has a clear entrance to the left and an inset
            # illuminated machine bay, behind the right-hand glazing.
            for x in (.52,1.72):
                shop.box((x,1.95,1.32),(1.08,1.26,2.31),p['silk'])
                shop.box((x,1.29,1.76),(.75,.12,.55),p['web'])
                shop.box((x,1.208,1.76),(.64,.034,.41),p['tint'])
                shop.box((x,1.155,1.26),(.82,.41,.12),p['graphite'])
                shop.box((x,1.27,.97),(.41,.084,.071),p['deep'])
                shop.box((x,1.31,2.28),(.96,.19,.11),p['tube'])
            shop.box((1.18,1.17,2.83),(2.57,.26,.32),p['redtile'])
            shop.text_3d('自助服务',(1.18,1.02,2.84),.214,p['chalk'],local_yaw=0.,bold=True,depth=.022)
        else:
            for jx in (-1,1):
                x=-jx*1.53
                shop.box((x,.096,1.75),(.47,.04,.66),p['menu'])
                shop.box((x,.063,1.96),(.43,.021,.091),p['redtile'])
                shop.text_3d('欢迎光临',(x,.051,1.73),.070,p['chalk'],local_yaw=0.,bold=True,depth=.008)
        shop.text_3d(('营业厅','咖啡','24H')[j],(0.,-2.47,3.94),.405,p['sign_white'],local_yaw=0.,bold=True,depth=.038)
        if j==1:
            shop.cylinder((-1.22,-2.47,3.94),(-1.22,-2.54,3.94),.243,p['red_fascia'],24)
        shop.box((-2.824,-1.23,2.03),(.23,2.45,3.74),p['graphite'])
    # Upper bay dark spandrel returns. Tenant lettering is illegible from this view.
    for i in range(4):
        s10.box((43.74+4.5*i,21.32,6.11),(3.89,.075,.39),p['spandrel'])
    ang_yaw = math.atan2(33.0 - 21.5, 74.0 - 59.5)
    ang_len = math.hypot(74.0 - 59.5, 33.0 - 21.5)
    aw = s10.child((59.5, 21.5, 0.0), ang_yaw)
    aw.box((0.5 * ang_len, 7.04, 9.36), (ang_len, 11.92, 10.12), p["stone_dark"])
    n_am=6
    bay_am=ang_len/n_am
    # Recessed garage throat. A roof, side cheeks and dark end wall give real depth.
    aw.box((ang_len/2,3.17,4.026),(ang_len,6.37,.67),p['deep'])
    aw.box((bay_am,5.02,.158),(5.86,10.14,.066),p['graphite'])
    aw.box((bay_am,9.99,1.99),(6.,.27,3.87),p['deep'])
    for x in (.29,2*bay_am-.26):
        aw.box((x,4.99,1.99),(.46,10.,3.73),p['alcove'])
        aw.box((x,-.17,1.94),(.5,.41,3.66),p['web'])
        for z in range(5):
            aw.box((x,-.4,.41+.31*z),(.405,.045,.153),p['boom_yellow' if z%2 else 'web'])
    for i in range(5):
        aw.box((bay_am,.3+i*1.91,3.57),(3.61,.089,.048),p['tube'])
        aw.box((bay_am,1.16+i*1.87,3.44),(5.36,.26,.33),p['web'])
    for k in range(2,6):
        x=(k+.5)*bay_am
        aw.box((x-bay_am*.5,-.18,1.95),(.38,.58,3.76),p['web'])
        if k==2:
            aw.box((x,.54,1.94),(2.93,.22,3.62),p['roller'])
            for i in range(28):
                aw.box((x,.392,.26+.118*i),(2.79,.064,.024),p['web'])
        else:
            _retail(aw.child((x,.38,0.)),bay_am-.36,p,k,inner=3.7)
    aw.box((3.*bay_am,-.62,3.59),(6.2,1.35,.11),p['silk'])
    aw.box((bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), p["sign_white"])
    aw.text_3d("地下车库入口", (bay_am, -0.39, 3.92), 0.34, p["red_fascia"], local_yaw=0.0, max_width=5.8, bold=True, depth=0.03)
    aw.box((3.0 * bay_am, -0.20, 3.92), (2.0 * bay_am - 0.78, 0.32, 0.72), p["red_fascia"])
    aw.text_3d("银行 · 24H 自助", (3.0 * bay_am, -0.39, 3.92), 0.32, p["sign_white"], local_yaw=0.0, max_width=5.8, bold=True, depth=0.03)
    aw.box((5.0 * bay_am, -0.20, 3.92), (2.0 * bay_am + 0.1, 0.32, 0.72), p["red_fascia"])
    aw.text_3d("自助银行", (5.0 * bay_am, -0.39, 3.92), 0.31, p["sign_white"], local_yaw=0.0, max_width=5.8, bold=True, depth=0.03)

    cw_len = 78.0
    cw = s10.child((74.0, 38.8, 0.0), 0.0)
    cw.box((0.5 * cw_len, 10.6, 7.24), (cw_len, 12.8, 14.33), p["stone_dark"])
    cw.box((0.5 * cw_len, 4.20, 2.25), (cw_len - 1.0, 0.28, 4.25), p["interior_wall"])
    cw.box((0.5 * cw_len, 2.20, 4.22), (cw_len - 1.2, 3.80, 0.12), p["chalk"])
    cw.box((0.5 * cw_len, 2.61, 9.46), (cw_len, 3.37, 9.92), p["stone_dark"])

    cw.box((0.5 * cw_len, -1.15, 4.56), (cw_len + 0.8, 2.30, 0.36), p["stone_mid"])
    cw.box((0.5 * cw_len, -2.55, 4.46), (cw_len + 0.4, 0.65, 0.10), p["bridge_glass"])

    n_cb = 13
    c_pitch = cw_len / n_cb
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_idx = 1
    # Only generic trade categories. Names and tenants are not verified.
    brand_fascias=(
        ('自助服务',p['red_fascia'],p['sign_white']),
        ('咖啡',p['dark_fascia'],p['sign_white']),
        ('便利店',p['redtile'],p['sign_white']),
        ('快餐',p['dark_fascia'],p['boom_yellow']),
        ('图文快印',p['redtile'],p['sign_white']),
        ('餐饮',p['sign_blue'],p['sign_white']))
    _arcade(cw,p)
    for kb in range(n_cb+1):
        xb=kb*c_pitch
        cw.box((xb,-.14,2.24),(.56,.42,4.43),p['web'])
        if kb%2==0:
            cw.box((xb,-1.95,2.26),(.62,.62,4.24),p['web'])
        if kb<n_cb:
            cxb=xb+.5*c_pitch
            b_txt, b_bg, b_fg = brand_fascias[kb % len(brand_fascias)]
            if kb%3!=1:
                cw.box((cxb-1.73,-2.437,4.026),(.361,.038,.337),b_fg)
                cw.box((cxb-1.73,-2.461,4.026),(.22,.038,.215),b_bg)
            if kb<2:
                cw.box((cxb,-.633,5.65),(3.32,.12,.44),p['menu'])
                cw.text_3d(('金融服务','商务服务')[kb],(cxb,-.729,5.65),.243,p['chalk'],local_yaw=0.,bold=True,depth=.022)
            cw.box((cxb, -2.26, 4.02), (c_pitch - .21, 0.26, 0.65), b_bg)
            cw.text_3d(b_txt, (cxb, -2.445, 4.02), 0.33, b_fg, local_yaw=0.0, max_width=4.2, bold=True, depth=0.03)
            if kb in (0, 1, 2, 3, 4):
                shop_display(
                    cw.child((cxb+(-.82 if kb%2==0 else .82), 0.61, bz), 0.0),
                    min(3.24, c_pitch - 1.50),
                    shop_idx,
                    p["stone_mid"],
                    p["interior_light"],
                    p["shelf"],
                    tones,
                    clear_depth=2.30,
                )
                shop_idx += 1

    for sp_pl in (84.0, 108.0, 132.0):
        s10.box((sp_pl, 34.8, bz + 0.30), (7.6, 1.35, 0.60), p["stone_mid"])
        s10.box((sp_pl, 34.8, bz + 0.78), (7.0, 0.95, 0.42), p["hedge_dark"])

    _turn_and_east_shops(s10,p)
    _build_skybridge(s10, p, (53.5, 31.0), (76.5, 42.4), z_bot=10.4, z_top=14.2, width=4.4)
    _build_skybridge(s10, p, (148.0, 35.0), (158.0, 29.5), z_bot=10.8, z_top=14.4, width=4.6)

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

    s10.box((66.8, 23.2, bz + 1.20), (2.1, 2.3, 2.40), p["stone_mid"])
    s10.box((66.8, 23.2, bz + 2.46), (2.5, 2.7, 0.14), p["stone_dark"])
    s10.box((64.2, 15.85, bz + 1.15), (0.72, 0.08, 1.18), p["sign_blue"])
    s10.text_3d("行人慢行", (64.2, 15.78, bz + 1.35), 0.16, p["sign_white"], local_yaw=0.0, max_width=0.62, bold=True, depth=0.02)
    s10.box((73.8, 16.8, bz + 0.85), (1.45, 0.08, 0.92), p["sign_blue"])
    s10.box((72.8, 16.2, bz + 1.65), (0.95, 0.08, 0.68), p["sign_blue"])
    s10.text_3d("出口", (72.8, 16.13, bz + 1.78), 0.22, p["sign_white"], local_yaw=0.0, max_width=0.80, bold=True, depth=0.02)
    s10.text_3d("EXIT", (72.8, 16.13, bz + 1.52), 0.16, p["sign_white"], local_yaw=0.0, max_width=0.80, bold=True, depth=0.02)
    s10.box((68.32, 18.2, bz + 0.55), (0.36, 0.36, 1.10), p["boom_yellow"])
    s10.cylinder((72.80,16.30,.15),(72.80,16.30,2.17),.052,p['web'],10)
    for x in (69.82,71.85):
        s10.box((x,17.13,.72),(.058,.055,1.18),p['web'])
    for j in range(4):
        x=69.94+.59*j
        s10.box((x,17.02,.74),(.559,.088,1.12),p['sign_blue'])
        s10.box((x,16.94,.75),(.537,.055,.56),p['panel_b'])
        s10.text_3d(('出','口','慢','行')[j],(x,16.878,1.1),.212,p['sign_white'],local_yaw=0.,bold=True,depth=.015)
        s10.cylinder((x,16.94,.674),(x,16.85,.674),.167,p['red_fascia'],14)
        s10.cylinder((x,16.85,.674),(x,16.835,.674),.125,p['sign_white'],14)
    for kz_b in range(11):
        zb_seg = bz + 1.10 + kz_b * 0.45
        s10.box((68.32, 18.2, zb_seg + 0.22), (0.14, 0.22, 0.44), p["boom_yellow"] if kz_b % 2 == 0 else p["dark_fascia"])


def _build_stepped_dark_highrise_tower(
    root,
    p: dict,
    osm_pts: list[tuple[float, float]],
    z_base: float,
    z_step: float,
    z_top: float,
    n_lower: int,
    n_upper: int,
    curtain_style: bool = False,
) -> None:
    poly = Polygon(osm_pts)
    west_return=z_base==18. and osm_pts[0][1]<15660
    if west_return:
        def w(x,y):
            return (P10_0[0]+x*math.cos(YAW10)-y*math.sin(YAW10),
                    P10_0[1]+x*math.sin(YAW10)+y*math.cos(YAW10))
        # Correct the projected inner edge by stepping the deep return, not by translating the tower.
        poly=Polygon([w(15.59,50.09),w(13.54,32.2),w(42.3,31.28),w(42.3,23.6),
                      w(58.55,23.6),w(58.55,27.1),w(49.0,36.4),w(37.8,44.1),w(21.52,56.55)])
    _emit_poly(root, poly, 4.42 if z_base==18. and osm_pts[0][1]<15660 else .14,z_base,p["stone_dark"])
    if z_base==18.0:
        # The near side of the courtyard has close-set dark metal window frames.
        wall_m=p['masonry']
        _emit_poly(root,poly,z_base,z_step,wall_m)
        for a,b in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
            length=math.dist(a,b)
            frame=root.child((a[0]-ORIGIN[0],a[1]-ORIGIN[1],z_base),math.atan2(b[1]-a[1],b[0]-a[0]))
            _window_wall(frame,length,n_lower,(z_step-z_base)/n_lower,max(2,round(length/1.82)),p)
        crown=poly.buffer(-1.3)
        if west_return:
            step=crown.intersection(Polygon([w(5.,39.8),w(60.,39.8),w(60.,68.),w(5.,68.)]))
            _emit_poly(root,step,z_step,z_top-7.8,p['masonry'])
            for a,b in zip(step.exterior.coords,list(step.exterior.coords)[1:]):
                if not step.exterior.is_ccw:a,b=b,a
                length=math.dist(a,b)
                if length>1.:
                    surf=root.child((a[0]-ORIGIN[0],a[1]-ORIGIN[1],z_step),math.atan2(b[1]-a[1],b[0]-a[0]))
                    _window_wall(surf,length,3,3.86,max(2,round(length/1.82)),p)
            crown=crown.intersection(Polygon([w(5.,10.),w(60.,10.),w(60.,39.8),w(5.,39.8)]))
        _emit_poly(root,crown,z_step,z_top,p['masonry'])
        for a,b in zip(crown.exterior.coords,list(crown.exterior.coords)[1:]):
            # Negative buffering returns a clockwise polygon. Orient toward the street.
            if not crown.exterior.is_ccw:a,b=b,a
            span=math.dist(a,b)
            if span>1.8:
                face=root.child((a[0]-ORIGIN[0],a[1]-ORIGIN[1],z_step),math.atan2(b[1]-a[1],b[0]-a[0]))
                _window_wall(face,span,n_upper,(z_top-z_step)/n_upper,max(2,round(span/1.82)),p)
        return
    wall_m = p["tower_rib"] if curtain_style else p["tower_charcoal"]

    fh_lo = (z_step - z_base) / max(1, n_lower)
    for fi in range(n_lower):
        zf = z_base + fi * fh_lo
        sp_h = 0.72 if curtain_style else 0.92
        _emit_poly(root, poly, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly.buffer(-0.24), zf + sp_h, zf + fh_lo - 0.16, p["tower_glass"])
        _emit_poly(root, poly, zf + fh_lo - 0.16, zf + fh_lo, p["stone_dark"])
    _add_poly_pilasters(root, poly, z_base, z_step, spacing=3.8, pw=0.56, pd=0.38, mat=p["tower_rib"], sub_mullion_mat=p["alu_dark"])
    _emit_poly(root, poly.buffer(0.18), z_step, z_step + 0.75, p["stone_light"])

    poly_up = poly.buffer(-2.2)
    if poly_up.is_empty:
        poly_up = poly.buffer(-0.8)
    fh_up = (z_top - (z_step + 0.75)) / max(1, n_upper)
    for fi in range(n_upper):
        zf = z_step + 0.75 + fi * fh_up
        sp_h = 0.68 if curtain_style else 0.85
        _emit_poly(root, poly_up, zf, zf + sp_h, wall_m)
        _emit_poly(root, poly_up.buffer(-0.22), zf + sp_h, zf + fh_up - 0.16, p["tower_glass"])
        _emit_poly(root, poly_up, zf + fh_up - 0.16, zf + fh_up, p["stone_dark"])
    _add_poly_pilasters(root, poly_up, z_step + 0.75, z_top, spacing=3.8, pw=0.48, pd=0.34, mat=p["tower_rib"], sub_mullion_mat=p["alu_dark"])

    _emit_poly(root, poly_up.buffer(0.16), z_top, z_top + 0.85, p["stone_light"])
    poly_cr = poly_up.buffer(-2.0)
    if not poly_cr.is_empty:
        _emit_poly(root, poly_cr, z_top + 0.85, z_top + 4.05, p["tower_glass"])
        _add_poly_pilasters(root, poly_cr, z_top + 0.85, z_top + 4.05, spacing=3.6, pw=0.42, pd=0.30, mat=p["stone_mid"])
        _emit_poly(root, poly_cr.buffer(0.14), z_top + 4.05, z_top + 4.75, p["stone_mid"])


def _build_campus_office_block(
    root,
    p: dict,
    pts: list[tuple[float, float]],
    floors: int,
    style: str,
    road_avoid,
) -> None:
    poly = Polygon(pts)
    if style == "warm_pilaster":
        _emit_poly(root, poly, 0.14, 0.75, p["stone_mid"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.24), 0.75, 3.45, p["shop_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.45, 4.10, p["cream_trim"], road_avoid=road_avoid)
        fh = 3.65
        for fi in range(max(1, floors - 1)):
            zf = 4.10 + fi * fh
            _emit_poly(root, poly, zf, zf + 0.95, p["stone_warm"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.22), zf + 0.95, zf + fh - 0.22, p["tower_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.22, zf + fh, p["cream_trim"], road_avoid=road_avoid)
        zt = 4.10 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=5.2, pw=0.72, pd=0.36, mat=p["cream_trim"], road_avoid=road_avoid, sub_mullion_mat=p["alu_dark"])
        _emit_poly(root, poly.buffer(0.16), zt, zt + 0.60, p["cream_trim"], road_avoid=road_avoid)
        pent = poly.buffer(-4.2)
        if not pent.is_empty:
            _emit_poly(root, pent, zt + 0.60, zt + 3.40, p["stone_warm"], road_avoid=road_avoid)
    elif style == "curtain_tech":
        _emit_poly(root, poly, 0.14, 0.65, p["stone_dark"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.28), 0.65, 3.70, p["curtain_blue"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.70, 4.15, p["alu_dark"], road_avoid=road_avoid)
        fh = 3.70
        for fi in range(max(1, floors - 1)):
            zf = 4.15 + fi * fh
            _emit_poly(root, poly, zf, zf + 0.48, p["alu_silver"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.14), zf + 0.48, zf + fh - 0.12, p["curtain_blue"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.12, zf + fh, p["alu_dark"], road_avoid=road_avoid)
        zt = 4.15 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=4.0, pw=0.28, pd=0.24, mat=p["alu_silver"], road_avoid=road_avoid, sub_mullion_mat=p["alu_dark"])
        _emit_poly(root, poly.buffer(0.12), zt, zt + 0.85, p["alu_silver"], road_avoid=road_avoid)
    elif style == "brick_campus":
        _emit_poly(root, poly, 0.14, 0.95, p["stone_mid"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.20), 0.95, 3.25, p["shop_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.25, 3.85, p["cream_trim"], road_avoid=road_avoid)
        fh = 3.55
        for fi in range(max(1, floors - 1)):
            zf = 3.85 + fi * fh
            _emit_poly(root, poly, zf, zf + 1.08, p["brick_campus"], road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.22), zf + 1.08, zf + fh - 0.24, p["podium_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.24, zf + fh, p["brick_red_deep"], road_avoid=road_avoid)
        zt = 3.85 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=4.6, pw=0.84, pd=0.34, mat=p["cream_trim"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(0.18), zt, zt + 0.65, p["cream_trim"], road_avoid=road_avoid)
    else:
        _emit_poly(root, poly, 0.14, 0.70, p["stone_dark"], road_avoid=road_avoid)
        _emit_poly(root, poly.buffer(-0.30), 0.70, 3.75, p["podium_glass"], road_avoid=road_avoid)
        _emit_poly(root, poly, 3.75, 4.25, p["stone_mid"], road_avoid=road_avoid)
        fh = 3.75
        wall_m = p["tower_charcoal"] if floors >= 12 else p["baidu_grey"]
        for fi in range(max(1, floors - 1)):
            zf = 4.25 + fi * fh
            _emit_poly(root, poly, zf, zf + 0.85, wall_m, road_avoid=road_avoid)
            _emit_poly(root, poly.buffer(-0.20), zf + 0.85, zf + fh - 0.18, p["tower_glass"], road_avoid=road_avoid)
            _emit_poly(root, poly, zf + fh - 0.18, zf + fh, p["stone_mid"], road_avoid=road_avoid)
        zt = 4.25 + max(1, floors - 1) * fh
        _add_poly_pilasters(root, poly, 0.14, zt, spacing=5.8, pw=0.66, pd=0.34, mat=p["stone_light"], road_avoid=road_avoid, sub_mullion_mat=p["alu_dark"])
        _emit_poly(root, poly.buffer(0.15), zt, zt + 0.65, p["stone_light"], road_avoid=road_avoid)


def _build_shangdi_9th_t_junction_landmarks(root, p: dict, road_avoid) -> None:
    """Attested Shangdi 9th St × Chuangye North Rd T-junction architectural framing (`BD_010 H03-JJ-F` & `H03-JJ-R`!)."""
    ox, oy, _ = ORIGIN

    # 1. South-of-9th-St `融科融智` Horizontal 5F Off-White Modern R&D Building (`H03-JJ-F` center behind pine belt!)
    rk_poly = Polygon([
        (-13545.5, 15291.0), (-13433.5, 15326.2), (-13439.0, 15308.8), (-13551.0, 15273.6),
    ])
    _emit_poly(root, rk_poly, 0.14, 4.10, p["rongke_white"], road_avoid=road_avoid)
    for fi_r in range(4):
        zf_r = 4.10 + fi_r * 3.70
        _emit_poly(root, rk_poly, zf_r, zf_r + 1.15, p["rongke_white"], road_avoid=road_avoid)
        _emit_poly(root, rk_poly.buffer(-0.22), zf_r + 1.15, zf_r + 3.35, p["podium_glass"], road_avoid=road_avoid)
        _emit_poly(root, rk_poly, zf_r + 3.35, zf_r + 3.70, p["rongke_white"], road_avoid=road_avoid)
    _emit_poly(root, rk_poly, 18.90, 20.65, p["rongke_white"], road_avoid=road_avoid)
    _add_poly_pilasters(root, rk_poly, 0.14, 20.65, spacing=7.2, pw=0.68, pd=0.28, mat=p["rongke_white"], road_avoid=road_avoid)
    # Rooftop chiller screen + attested upper-left `融科融智` facade characters facing north (`H03-JJ-F` center!)
    rk_yaw = math.atan2(15333.2 - 15298.0, -13436.0 - (-13548.0))
    rk_sc = root.child((-13501.5 - ox, 15304.8 - oy, 0.0), rk_yaw)
    rk_sc.box((6.0, -4.5, 21.35), (11.5, 4.2, 1.45), p["stone_light"])
    rk_sc.text_3d("融科融智", (-2.5, 0.32, 19.65), 0.78, p["brick_red_deep"], local_yaw=math.pi, max_width=7.5, bold=True, depth=0.05)

    # 2. NW Corner `数码科技广场` (`w366766942`) White-Stone Frame, Curtain-Wall Glazing & Dark-Roofed SE Corner Canopy (`H03-JJ-R` left!)
    sm_pts = [(-13680.5, 15573.5), (-13644.4, 15469.6), (-13605.0, 15356.3), (-13540.3, 15380.4), (-13580.5, 15493.7), (-13616.5, 15595.2)]
    sm_poly = Polygon(sm_pts)
    _emit_poly(root, sm_poly, 0.14, 0.80, p["stone_mid"], road_avoid=road_avoid)
    _emit_poly(root, sm_poly.buffer(-0.26), 0.80, 4.00, p["shuma_glass"], road_avoid=road_avoid)
    _emit_poly(root, sm_poly, 4.00, 4.55, p["shuma_white"], road_avoid=road_avoid)
    for fi_s in range(7):
        zf_s = 4.55 + fi_s * 3.70
        _emit_poly(root, sm_poly, zf_s, zf_s + 0.72, p["shuma_white"], road_avoid=road_avoid)
        _emit_poly(root, sm_poly.buffer(-0.20), zf_s + 0.72, zf_s + 3.52, p["shuma_glass"], road_avoid=road_avoid)
        _emit_poly(root, sm_poly, zf_s + 3.52, zf_s + 3.70, p["shuma_white"], road_avoid=road_avoid)
    _add_poly_pilasters(root, sm_poly, 0.14, 30.45, spacing=5.4, pw=0.76, pd=0.36, mat=p["shuma_white"], road_avoid=road_avoid, sub_mullion_mat=p["alu_silver"])
    _emit_poly(root, sm_poly.buffer(0.18), 30.45, 31.10, p["shuma_white"], road_avoid=road_avoid)
    # Iconic SE corner projecting white-stone frame & dark-charcoal cantilevered roof (`(-13540.3, 15380.4)`, `H03-JJ-R` upper-left!)
    sm_c_yaw = math.atan2(15380.4 - 15356.3, -13540.3 - (-13605.0))
    sm_c = root.child((-13542.5 - ox, 15381.2 - oy, 0.14), sm_c_yaw)
    sm_c.box((0.0, 2.5, 16.4), (7.6, 6.2, 32.8), p["shuma_glass"])
    for sx_f in (-3.6, 3.6):
        sm_c.box((sx_f, 2.5, 16.8), (1.15, 6.5, 33.6), p["shuma_white"])
    sm_c.box((0.0, 2.2, 33.4), (8.6, 7.2, 0.55), p["alu_dark"])

    # 3. NE Corner `京蒙高科` 2F Dark-Grey Granite SW Podium Corner + 9F Light-Beige Main Office Building (`H03-JJ-F` left & `H03-JJ-R` right!)
    jm_podium = Polygon([(-13480.5, 15372.5), (-13447.0, 15383.5), (-13454.0, 15403.5), (-13487.5, 15392.5)])
    _emit_poly(root, jm_podium, 0.14, 0.85, p["stone_dark"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium.buffer(-0.22), 0.85, 3.95, p["podium_glass"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium, 3.95, 4.75, p["stone_mid"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium.buffer(-0.22), 4.75, 7.95, p["podium_glass"], road_avoid=road_avoid)
    _emit_poly(root, jm_podium.buffer(0.10), 7.95, 8.70, p["stone_dark"], road_avoid=road_avoid)
    _add_poly_pilasters(root, jm_podium, 0.14, 8.70, spacing=4.6, pw=0.64, pd=0.30, mat=p["stone_mid"], road_avoid=road_avoid)

    jm_main = Polygon([(-13476.0, 15389.0), (-13426.0, 15405.5), (-13435.0, 15430.5), (-13485.0, 15414.0)])
    _build_campus_office_block(root, p, list(jm_main.exterior.coords)[:-1], 9, "warm_pilaster", road_avoid)

    # Evergreen hedge along NE `京蒙高科` sidewalk of Shangdi 9th St (`H03-JJ-R` right!)
    ne9_hedge = Polygon([(-13476.0, 15368.8), (-13420.0, 15386.4), (-13420.5, 15387.8), (-13476.5, 15370.2)]).difference(road_avoid)
    _emit_poly(root, ne9_hedge, 0.15, 1.05, p["hedge_dark"])


def _lobby_canopy_world(root, p: dict, wx: float, wy: float, facing_deg: float, title: str, width: float = 6.8) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(facing_deg)
    sc = root.child((wx - ox, wy - oy, 0.14), yaw)
    sc.box((0.85, 0.0, 0.06), (2.2, width + 1.2, 0.12), p["cream_trim"])
    sc.box((0.35, 0.0, 1.82), (0.85, width, 3.52), p["alu_dark"])
    sc.box((1.15, 0.0, 3.58), (2.40, width + 1.2, 0.22), p["alu_dark"])
    sc.box((1.15, 0.0, 3.71), (2.24, width + 1.0, 0.06), p["alu_silver"])
    sc.box((0.95, 0.0, 3.44), (1.70, width - 0.8, 0.06), p["interior_light"])
    for dy_c in (-0.5 * width + 0.24, 0.5 * width - 0.24):
        sc.box((2.05, dy_c, 1.72), (0.22, 0.22, 3.44), p["alu_dark"])
    for dy_g in (-0.27 * width, 0.0, 0.27 * width):
        sc.quad((0.78, dy_g - 0.11 * width, 0.14), (0.78, dy_g + 0.11 * width, 0.14),
                (0.78, dy_g + 0.11 * width, 3.25), (0.78, dy_g - 0.11 * width, 3.25), p["shop_glass"])
    sc.text_3d(title, (2.37, 0.0, 3.58), 0.26, p["sign_white"], local_yaw=0.5 * math.pi, max_width=width - 0.8, bold=True, depth=0.02)


def _masonry_iron_fence_world(root, p: dict, pts: list[tuple[float, float]], road_avoid, gate_gap: tuple[float, float] | None = None) -> None:
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 2.2:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        n_b = max(1, int(round(seg / 4.8)))
        step = seg / n_b
        tx, ty = (x1 - x0) / seg, (y1 - y0) / seg
        nx, ny = -ty, tx
        for kb in range(n_b + 1):
            s_h = kb * step
            if gate_gap is not None and (gate_gap[0] + 0.2 < s_h < gate_gap[1] - 0.2):
                continue
            wx, wy = x0 + s_h * tx, y0 + s_h * ty
            if not (-13998.0 <= wx <= -13002.0 and 15000.8 <= wy <= 15998.0) or road_avoid.contains(Point(wx, wy)):
                continue
            sc = root.child((wx - ox, wy - oy, 0.14), yaw)
            sc.box((0.0, 0.0, 0.88), (0.44, 0.44, 1.76), p["cream_trim"])
            sc.box((0.0, 0.0, 1.79), (0.52, 0.52, 0.07), p["stone_mid"])
            if kb < n_b:
                if gate_gap is not None and not (s_h + step <= gate_gap[0] + 0.1 or s_h >= gate_gap[1] - 0.1):
                    continue
                wx_m, wy_m = x0 + (s_h + 0.5 * step) * tx, y0 + (s_h + 0.5 * step) * ty
                if road_avoid.contains(Point(wx_m, wy_m)):
                    continue
                sc.box((0.5 * step, 0.0, 0.20), (step - 0.40, 0.26, 0.40), p["stone_light"])
                sc.box((0.5 * step, 0.0, 1.54), (step - 0.40, 0.05, 0.05), p["iron_fence"])
                sc.box((0.5 * step, 0.0, 0.46), (step - 0.40, 0.05, 0.05), p["iron_fence"])
                for kp in range(1, 7):
                    sc.box((kp * (step / 7.0), 0.0, 1.00), (0.035, 0.035, 1.08), p["iron_fence"])
                hx_m, hy_m = wx_m + 0.65 * nx, wy_m + 0.65 * ny
                if not road_avoid.contains(Point(hx_m, hy_m)):
                    sc.box((0.5 * step, 0.65, 0.56), (step - 0.15, 0.72, 1.12), p["hedge_dark"])


def _campus_gatehouse_world(root, p: dict, wx: float, wy: float, facing_deg: float, title: str) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(facing_deg)
    sc = root.child((wx - ox, wy - oy, 0.14), yaw)
    for dy_p in (-4.1, 4.1):
        sc.box((0.0, dy_p, 1.08), (0.68, 0.68, 2.16), p["stone_dark"])
        sc.box((0.0, dy_p, 2.20), (0.80, 0.80, 0.09), p["cream_trim"])
    sc.box((-1.15, -5.35, 1.18), (2.1, 1.9, 2.36), p["stone_mid"])
    sc.box((-1.15, -5.35, 2.42), (2.5, 2.3, 0.14), p["stone_dark"])
    sc.quad((0.01, -5.95, 0.92), (0.01, -4.75, 0.92), (0.01, -4.75, 2.02), (0.01, -5.95, 2.02), p["shop_glass"])
    sc.box((0.15, 5.85, 0.88), (0.46, 2.95, 1.76), p["stone_dark"])
    sc.box((0.15, 5.85, 1.80), (0.56, 3.10, 0.08), p["cream_trim"])
    sc.text_3d(title, (0.40, 5.85, 0.96), 0.25, p["sign_white"], local_yaw=0.5 * math.pi, max_width=2.65, bold=True, depth=0.02)
    sc.box((-0.45, -3.35, 0.56), (0.32, 0.32, 1.12), p["boom_yellow"])
    for ks in range(6):
        yc = -3.0 + (ks + 0.5) * 1.05
        sc.box((-0.45, yc, 1.02), (0.06, 1.05, 0.08), p["red_fascia"] if ks % 2 == 0 else p["sign_white"])


def _street_sign_world(root, p: dict, wx: float, wy: float, facing_deg: float, top_txt: str, bot_txt: str, bg_mat: int) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(facing_deg)
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.85), 0.048, p["alu_silver"], 8)
    sc.box((0.0, 0.0, 2.65), (0.08, 1.45, 0.58), bg_mat)
    sc.text_3d(top_txt, (0.055, 0.0, 2.78), 0.19, p["sign_white"], local_yaw=0.5 * math.pi, max_width=1.28, bold=True, depth=0.02)
    sc.text_3d(bot_txt, (0.055, 0.0, 2.50), 0.14, p["sign_white"], local_yaw=0.5 * math.pi, max_width=1.28, bold=False, depth=0.02)


def _window_wall(face, width, floors, fh, bays, p, base=0., solid=False):
    """Independent masonry openings on the long and return elevations."""
    step=width/bays
    for j in range(bays):
        x=step*(j+.5)
        if solid and j!=bays-3:
            continue
        for i in range(floors):
            z=base+fh*i+.55*fh
            pane=p[('window_cold','window_light','window_dim','window_mid')[(j*37+i*11+j*i)%4]]
            w=step*(.38 if solid else .57)
            face.box((x,-.045,z),(w+.16,.11,fh*.66),p['stone_seam'])
            face.box((x,-.11,z),(w,.035,fh*.61),pane)
            face.box((x,-.155,z),(.057,.08,fh*.67),p['alu_dark'])
            if not solid:
                face.box((x,-.21,z+.32*fh),(w+.24,.48,.092),p['graphite'])
                for d in (-1,1):
                    face.box((x+d*w*.51,-.158,z),(.065,.28,fh*.65),p['masonry'])
                if (i+3*j)%5==2:
                    face.box((x,-.142,z+.18*fh),(w-.11,.02,.2*fh),p['inner'])
            face.box((x,-.155,z+fh*.13),(w,.08,.062),p['alu_dark'])
            face.box((x,-.177,z-fh*.34),(w+.16,.26,.086),p['tower_rib'])
        if j%3==0:
            face.box((step*j,-.086,base+fh*floors/2),(.26,.24,fh*floors),p['stone_mid'])


def _fin_grid(frame,length,bays,z0,z1,rows,p,tower=False):
    """Individual insulated panes. Recessed cavity at the street levels, opaque floor bands."""
    pitch=length/bays
    dz=(z1-z0)/rows
    step=4 if tower else 5
    floors=rows//3
    for i in range(bays):
        x=pitch*(i+.5)
        frame.box((x-.5*pitch,-.092,(z0+z1)*.5),(.037,.15,z1-z0),p['web'])
        for k in range(rows):
            z=z0+k*dz
            daylight=(i//2*43+k//3*13+i//7*9)%15
            color=('panel_b','panel_a','panel_c','panel_d')[daylight%4]
            if tower:
                frame.box((x,-.052,z+dz*.5),(pitch-.022,.044,dz-.022),p[color])
            else:
                # Narrow laminated pane ahead of the spandrel or interior shade.
                frame.quad((x-pitch/2,-.06,z),(x+pitch/2,-.06,z),
                           (x+pitch/2,-.06,z+dz),(x-pitch/2,-.06,z+dz),p['reflect'])
                if k%3==0:
                    frame.box((x,.068,z+.33),(pitch,.145,.66),p['spandrel'])
                    frame.box((x,.05,z+.72),(pitch,.16,.032),p['silk'])
                if k%3==2:
                    depth=.23+.11*(daylight%3)
                    shade=.44+.28*(daylight%7)
                    frame.box((x,depth,z+dz-shade/2),(pitch-.036,.034,shade),
                              p['shade' if daylight%5<2 else 'inner'])
                    frame.box((x,depth-.05,z+dz-shade),(pitch-.03,.038,.041),p['web'])
                    frame.box((x,.17,z+dz-.064),(pitch-.01,.47,.11),p['web'])
                if k%3==1 and daylight in (0,2,7):
                    for sign in (-1,1):
                        frame.box((x+sign*(pitch*.5-.063),-.093,z+dz*.5),(.051,.117,dz),p['alu_dark'])
                        frame.box((x,-.117,z+dz/2+sign*(dz*.5-.024)),(pitch-.067,.13,.042),p['alu_dark'])
        if not tower:
            frame.box((x-.5*pitch,.23,(z1+z0)/2),(.06,.55,z1-z0),p['alu_dark'])
    for k in range(rows+1):
        z=z0+dz*k
        frame.box((length/2,-.102,z),(length,.133,.041),p['web'])
        if k%3==0 and k<rows and tower:
            frame.box((length/2,-.082,z+.244),(length,.031,.41),p['spandrel'])
    for i in range(0,bays+1,step):
        x=pitch*i
        height=z1-z0+(.56 if tower and i%8==0 else 0.)
        w=.65 if tower else .43
        frame.box((x,-.23,z0+height*.5),(w,.57,height),p['graphite' if tower else 'stone_mid'])
        frame.box((x-w/2,-.517,z0+height*.5),(.032,.041,height),p['silk'])
        for k in range(floors*2):
            frame.box((x,-.523,z0+1.5*dz*k),(w,.028,.026),p['stone_seam'])
        if tower:
            frame.box((x+.27,-.28,z0+height/2),(.06,.47,height),p['alu_dark'])
    if not tower:
        frame.box((length/2,-.12,z1),(length,.7,.15),p['alu_dark'])
        for i in range(bays//step):
            x=pitch*(step*i+step/2)
            frame.box((x,.62,z0+.19),(pitch*step,.14,.38),p['alcove'])
            if i%3==2:
                frame.box((x,.23,z0+2.81),(pitch*2,.17,.069),p['tube'])
                frame.box((x,.66,z0+1.55),(pitch*2.6,.14,2.64),p['shade'])


def _retail(frame,width,p,style,*,inner=3.81):
    """Glass shop with separate door leaves, recessed reveal, counters and lighting."""
    door=-1 if style%2 else 1
    for x in (-width/2,width/2):
        frame.box((x,inner/2,1.98),(.177,inner,3.78),p['web'])
        frame.box((x,-.15,1.98),(.21,.42,3.82),p['graphite'])
    frame.box((0.,inner/2,.164),(width,inner,.051),p['limestone'])
    frame.box((0.,inner,1.92),(width,.089,3.54),p['walnut' if style%3 else 'chalk'])
    frame.box((0.,inner/2,3.66),(width,inner,.14),p['chalk'])
    # Transoms and anodised framing stand in front of the clear glass.
    for i in range(5):
        x=width*(-.4+.2*i)*door
        d=.17 if i<3 else .33
        for h,H in ((1.41,2.39),(3.1,.93)):
            frame.quad((x-width*.1,d,h-H/2),(x+width*.1,d,h-H/2),
                       (x+width*.1,d,h+H/2),(x-width*.1,d,h+H/2),p['clear'])
        frame.box((x,d-.06,2.607),(width*.2,.16,.086),p['alu_dark'])
        frame.box((x,d-.06,.271),(width*.2,.14,.145),p['graphite'])
        frame.box((x-width*.1*door,d-.06,1.89),(.06,.115,3.42),p['web'])
        if i>=3:
            handle=x+(1 if i==3 else -1)*width*.069*door
            frame.box((handle,d-.17,1.38),(.048,.055,.79),p['silk'])
            for h in (1.07,1.71):
                frame.box((handle,d-.104,h),(.038,.15,.044),p['silk'])
            for h in (1.16,1.22):
                frame.box((x,d-.024,h),(width*.18,.027,.041),p['chalk'])
    frame.box((door*.297*width,.083,2.71),(width*.396,.31,.21),p['alu_dark'])
    frame.box((door*.297*width,-.19,.187),(width*.386,.65,.06),p['limestone'])
    for j in range(4):
        x=width*(j*.23-.35)
        frame.cylinder((x,.82,3.53),(x,.82,3.60),.089,p['tube'],12)
    frame.box((0.,inner-1.08,3.51),(width*.84,.11,.057),p['tube'])
    frame.box((-.11*width*door,inner-.78,.68),(width*.52,.75,1.04),p['walnut'])
    frame.box((-.11*width*door,inner-.78,1.24),(width*.54,.82,.093),p['limestone'])
    for j in range(3):
        x=width*(-.295+j*.17)*door
        frame.box((x,inner-.115,2.41),(width*.162,.075,.98),p['menu'])
        for k in range(5):
            frame.box((x,inner-.16,2.72-.131*k),(width*(.122 if k==0 else .09),.026,.033),
                      p['tube' if k==0 else 'chalk'])
    # A few different door operating modes across the row of shops.
    for i in range(2):
        x=door*(width*.27+.19*i)
        frame.box((x,.185,1.82),(.115,.027,.155),p['redtile' if i==0 else 'chalk'])
    if style%3==0:
        for k in range(6):
            frame.box((-.22*width*door,.065,3.38-.087*k),(width*.43,.07,.039),p['silk'])
    # Counter lights sit well behind the reserved display volume.
    if style%3==1:
        for j in (-1,0,1):
            x=j*width*.215
            frame.cylinder((x,inner-1.,2.74),(x,inner-1.,3.56),.015,p['web'],8)
            frame.cylinder((x,inner-1.,2.54),(x,inner-1.,2.78),.165,p['brass'],14,r2=.041)
            frame.cylinder((x,inner-1.,2.5),(x,inner-1.,2.55),.078,p['tube'],12)


def _arcade(cw,p):
    for k in range(13):
        bay=cw.child((3.+6.*k,0.,0.))
        _retail(bay,5.43,p,k)
        bay.box((0.,-1.24,3.64),(5.87,2.82,.123),p['silk'])
        for j in range(13):
            bay.box((0.,-2.57+j*.199,3.546),(5.75,.089,.099),p['web'])
        for j in (-1,1):
            bay.box((j*1.31,-1.58,3.471),(1.26,.17,.056),p['tube'])
            bay.box((2.83*j,-2.38,4.02),(.098,.23,.78),p['web'])
        if k>=5:
            for i in range(3):
                x=-1.14+.69*i
                bay.box((x,1.43,.58),(.59,.65,.85),p['walnut'])
                bay.box((x,1.43,1.06),(.6,.68,.13),p['chalk'])
                for j in range(3):
                    bay.box((x+(j-1)*.159,1.46,1.31),(.116,.18,.36),p['tone'+str((j+k)%4)])
        if k%2:
            for z in (.36,1.18,1.97,2.76,3.51):
                bay.box((3.,-2.281,z),(.61,.025,.022),p['stone_seam'])
    cw.box((39.,-2.42,4.52),(78.,.28,.091),p['silk'])
    cw.box((39.,-2.59,3.69),(78.,.19,.092),p['web'])


def _turn_and_east_shops(s10,p):
    """Estimate the sheltered returns using the two end views, in the 10th St frame."""
    # The east tower has a shop base, a recessed mezzanine, then three
    # floors of mullions. The opaque tower starts ABOVE this screen.
    for start,length,count in [(157.,34.,6)]:
        mall=s10.child((start,21.45,0.))
        mall.box((17.,11.1,8.71),(34.,13.2,17.16),p['alcove'])
        mall.box((17.,2.68,12.42),(34.,4.23,9.52),p['inner'])
        mall.box((17.,2.28,4.39),(34.,5.31,.38),p['graphite'])
        _fin_grid(mall,34.,36,7.72,17.19,9,p)
        _fin_grid(mall.child((0.,17.5,0.),-math.pi/2),17.5,16,7.72,17.19,9,p)
        for j in range(count):
            w=length/count
            bay=mall.child((w*(j+.5),0.,0.))
            # Q36-HE-F, Q26-HH-R. One blind bay and five shopfronts.
            if j==0:
                bay.box((0.,.20,2.32),(w,.55,4.36),p['clinker'])
                for n in range(20):
                    bay.box((0.,-.086,.28+n*.212),(w,.018,.012),p['rust'])
                for n in range(1,10):
                    bay.box((-w/2+n*w/10.,-.085,2.33),(.011,.016,4.27),p['rust'])
                for xx in (-1.09,1.09):
                    bay.box((xx,-.135,2.77),(1.95,.12,2.25),p['alcove'])
                    for dx in (-.97,0.,.97):
                        bay.box((xx+dx,-.22,2.77),(.075,.13,2.29),p['cream_trim'])
                    for m in range(17):
                        bay.box((xx,-.237,1.716+.131*m),(1.90,.132,.085),p['cream_trim'])
                bay.box((0.,-.51,.242),(w-.23,.95,.18),p['stone_light'])
                for n in range(4):
                    xx=(n-1.5)*1.245
                    bay.box((xx,-.52,.842),(1.17,.58,.98),p['porcelain'])
                    bay.cylinder((xx-.11,-.82,.83),(xx-.11,-.851,.83),.407,p['web'],24)
                    for dx in range(-6,7):
                        dy=math.sqrt(.39**2-(dx*.06)**2)
                        bay.box((xx-.11+dx*.06,-.875,.83),(.022,.029,dy*2),p['chalk'])
                    for dy in (-.28,-.14,.0,.14,.28):
                        bay.box((xx-.11,-.88,.83+dy),(2*math.sqrt(.39**2-dy**2),.021,.019),p['silk'])
                    bay.box((xx+.396,-.85,1.103),(.19,.055,.101),p['stone_mid'])
            else:
                setback=2.64 if j==4 else .08
                if j==4:
                    bay.box((0.,1.35,.173),(w,2.85,.056),p['limestone'])
                    bay.box((0.,1.25,3.605),(w,3.11,.14),p['graphite'])
                    for xx in (-w/2+.09,w/2-.09):
                        bay.box((xx,1.32,1.97),(.18,2.70,3.55),p['stone_mid'])
                        for y in (.43,1.23,2.03):
                            bay.box((xx,y,1.96),(.204,.033,3.53),p['silk'])
                    for x in (-1.48,0.,1.48):
                        bay.box((x,.96,3.51),(1.0,.099,.042),p['tube'])
                _retail(bay.child((0.,setback,0.)),w-.4,p,7+j,inner=1.69 if j==4 else 3.67)
                bay.box((0.,-.36,3.63),(w-.16,1.16,.145),p['silk'])
                bay.box((0.,-.66,4.078),(w-.15,.28,.79),p[['','red_fascia','dark_fascia','chalk','oak','graphite'][j]])
                # Muted bands and projecting dividers, no invented business names.
                for k in range(1,5):
                    bay.box((w*(-.5+.2*k),-.817,4.078),(.027,.034,.79),p['web'])
                for x in (-1.7,1.7):bay.box((x,-.69,3.535),(1.24,.09,.034),p['tube'])
            if j<2:
                _fin_grid(bay.child((-w/2.,0.,0.)),w,6,4.57,7.73,3,p)
                bay.box((0.,.75,6.145),(w,.28,3.16),p['inner'])
            elif j<4:
                bay.box((0.,.53,6.07),(w,.31,3.25),p['stone_mid'])
                for level in (4.98,7.26):
                    bay.box((0.,.07,level),(w,.54,.885),p['graphite'])
                for k in range(5):
                    x=(k-2)*w/5
                    bay.box((x,.14,6.12),(w/5-.078,.1,1.36),p['tint'])
                    bay.box((x-w/10,.016,6.12),(.076,.28,1.47),p['web'])
            else:
                bay.box((0.,.88,6.12),(w,.15,3.18),p['alcove'])
                for n in range(8):
                    bay.box((0.,-.347,4.56+.129*n),(w,.29,.119),p['oak' if n%3 else 'walnut'])
                for k in (-1,0,1):
                    bay.box((w*k/3,.11,6.49),(w/3-.08,.086,1.9),p['tint'])
                    bay.box((w*k/3-w/6,-.02,6.49),(.068,.16,1.98),p['silk'])
            for x in (-w/2,w/2):
                bay.box((x,-.052,2.34),(.175,.58,4.4),p['stone_mid'])
        mall.box((28.31,-.49,7.58),(11.63,.56,.33),p['porcelain'])
        mall.box((33.84,-.49,3.88),(.34,.56,7.51),p['porcelain'])
        mall.box((22.65,-.49,6.0),(.16,.56,3.12),p['porcelain'])
        mall.box((28.59,-.286,7.28),(10.23,.19,.072),p['web'])
        # Deep return under the white end frame; dark glass and vertical sealing joint.
        for x in (22.76,28.34,33.67):
            mall.box((x,-.232,5.94),(.087,.166,2.53),p['web'])
        for h in (4.68,7.364):
            mall.box((28.23,-.40,h),(10.82,.389,.073),p['alu_dark'])
        # Reveals on the existing opaque east wall rather than new shop openings.
        side=mall.child((34.03,4.52,.16),math.pi/2)
        for j in range(9):
            side.box((.72+1.46*j,-.016,8.47),(1.446,.086,16.88),p['stone_mid' if j%4 else 'graphite'])
            side.box((1.442+1.46*j,-.081,8.47),(.039,.075,16.88),p['web'])
        for i in range(1,5):
            side.box((6.58,-.08,i*3.44),(13.16,.114,.045),p['alu_dark'])
        # West-facing return at the end of the parking court.
        end=mall.child((0.,17.5,0.),-math.pi/2)
        for j in range(3):
            b=end.child((2.92+5.83*j,0.,0.))
            _retail(b,5.53,p,j,inner=3.55) if j<2 else b.box((0.,.20,2.06),(5.8,.38,3.87),p['graphite'])
            b.box((0.,-.15,4.13),(5.82,.48,.69),p['redtile' if j<2 else 'graphite'])
            b.box((0.,.15,6.10),(5.82,.28,3.19),p['panel_b'])
            for r in range(5):b.box((-2.86+1.165*r,-.04,6.1),(.067,.13,3.17),p['web'])
    # Close the short return after the ramp and the setback between wings.
    ret=s10.child((74.,33.,0.),math.pi/2)
    ret.box((2.9,1.57,7.2),(5.8,3.0,14.24),p['inner'])
    _fin_grid(ret,5.8,5,4.53,14.42,9,p)
    ret.box((2.9,-.07,2.01),(5.8,.15,3.72),p['panel_a'])
    ret.box((2.9,-.24,4.09),(5.8,.55,.63),p['redtile'])
    for i in range(6):ret.box((1.16*i,-.19,2.04),(.096,.15,3.78),p['web'])
    edge=s10.child((152.,38.8,0.))
    edge.box((2.5,3.8,7.25),(5.,7.58,14.24),p['inner'])
    _fin_grid(edge,5.,5,4.5,14.42,9,p)
    edge.box((2.5,-.11,1.91),(4.38,.21,3.65),p['tint'])
    edge.box((2.5,-.14,4.12),(4.98,.52,.72),p['graphite'])
    for i in range(5):edge.box((.32+i*1.08,-.23,1.98),(.1,.17,3.71),p['silk'])
    # Segmented paving joints, stone coping and wheel stops, behind fence.
    for j in range(28):
        for direction in (-1,1):
            s10.box((78.3+2.6*j+.73*direction,24.04,.24),(.71,.135,.18),p['web'])
            s10.box((78.3+2.6*j+.73*direction,24.04,.336),(.28,.136,.018),p['boom_yellow'])
    for j in range(13):
        x=77.+6*j
        s10.box((x,33.68,.159),(5.98,4.22,.048),p['limestone'])
        for jx in range(8):
            s10.box((x-3.+jx*.75,33.68,.185),(.012,4.2,.005),p['graphite'])
        s10.box((x,31.49,.213),(5.98,.17,.155),p['stone_mid'])
        for side in (-1,1):
            s10.cylinder((x+side*2.32,31.91,.17),(x+side*2.32,31.91,.78),.084,p['web'],10)
            s10.cylinder((x+side*2.32,31.91,.65),(x+side*2.32,31.91,.72),.088,p['silk'],10)
    # End bay, low granite landing and pedestrian approach to the upper shops.
    for j in range(6):
        lane=s10.child((159.84+5.66*j,19.1,0.))
        lane.box((0.,0.,.141),(5.646,4.68,.109),p['limestone'])
        for k in range(6):
            lane.box((k*.94-2.8,0.,.199),(.019,4.68,.008),p['stone_mid'])
        for x in (-2.42,2.42):
            lane.cylinder((x,-1.91,.19),(x,-1.91,.82),.077,p['graphite'],10)
            lane.cylinder((x,-1.91,.69),(x,-1.91,.743),.082,p['chalk'],10)
        if j%2==0:
            lane.box((1.76,-.93,.59),(1.32,.84,.82),p['web'])
            for r in range(6):
                lane.cylinder((1.3+r*.19,-.93,.97),(1.3+r*.19,-.93,1.38+.07*(r%3)),.22,p['hedge_dark'],9,r2=.16)
    # Finish the existing gate edges in the two directions. Keep the access clear.
    for x in (63.74,75.29,175.94):
        s10.box((x,16.0,.87),(.147,.145,1.43),p['iron_fence'])
        s10.box((x,16.,.271),(.259,.245,.242),p['stone_mid'])
        s10.box((x,16.,1.602),(.186,.175,.052),p['silk'])
    # The thin fence has narrow vertical pickets and a lower cross rail.
    for i in range(330):
        x=75.32+.30*i
        s10.box((x,16.022,.81),(.022,.023,1.16),p['iron_fence'])
    for x in (95.,135.,159.,168.,173.):
        s10.box((x,15.953,.81),(4.12,.033,.78),p['shade'])
        s10.box((x,15.927,.53),(4.12,.018,.16),p['panel_a'])
        s10.text_3d('文明出行   有序停车',(x,15.918,.88),.179,p['chalk'],local_yaw=0.,depth=.008)

def _glass_corner(s10, p):
    # The rear glazed bar has an opaque west gable and distinct skyline fins.
    glass=s10.child((84.55,62.,.15))
    glass.box((21.7,7.65,26.58),(43.4,15.3,53.16),p['stone_mid'])
    _fin_grid(glass,43.4,44,.1,53.16,45,p,True)
    side=glass.child((0.,15.3,0.),-math.pi/2)
    for j in range(14):
        side.box((1.07*j,-.025,26.57),(.028,.06,53.1),p['tower_charcoal'])
    for i in range(15):
        side.box((7.65,-.046,3.54*i),(15.3,.108,.055),p['tower_charcoal'])
        side.box((5.1,-.073,3.54*i+1.8),(.64,.12,2.85),p['stone_seam'])
    # Oblique bay and set-back dark tower, narrow window groups, open crown.
    high=s10.child((129.6,56.7,.15),math.atan2(-11.4,18.6))
    width=math.hypot(18.6,11.4)
    high.box((width/2,10.,28.20),(width,20.,56.4),p['masonry'])
    _window_wall(high,width,17,3.31,12,p)
    for j in (0,3,6,9,12):
        high.box((width*j/12,-.23,28.2),(.46,.52,56.4),p['masonry'])
    _window_wall(high.child((0.,20.,0.),-math.pi/2),20.,17,3.31,9,p)
    _window_wall(high.child((width,0.,0.),math.pi/2),20.,17,3.31,9,p)
    crown=high.child((1.5,1.28,56.4))
    crown.box(((width-3.)/2,8.,3.35),(width-3.,16.,6.7),p['masonry'])
    _window_wall(crown,width-3.,2,3.35,11,p)
    _window_wall(crown.child((0.,16.,0.),-math.pi/2),16.,2,3.35,7,p)
    for i in range(10):
        crown.box(((width-3.)*i/9,0.,7.95),(.31,.4,2.5),p['masonry'])
    crown.box(((width-3.)/2,0.,9.06),(width-2.8,.45,.38),p['masonry'])
    for i in (0.,width-3.):
        crown.beam((i,.09,9.06),(i,3.75,6.25),.36,.36,p['masonry'])
    # Eastern slab reads end-on in the boulevard view.
    slab=s10.child((157.,23.3,17.23))
    slab.box((17.,7.95,23.55),(34.,15.9,47.1),p['masonry'])
    _window_wall(slab,34.,13,3.62,17,p)
    _window_wall(slab.child((0.,15.9,0.),-math.pi/2),15.9,13,3.62,9,p,solid=True)
    # Shallow panel seams on the otherwise blank west return.
    for z in range(1,13):
        slab.box((-.035,7.95,3.62*z),(.095,15.9,.033),p['stone_seam'])
    for j in range(1,10):
        slab.box((-.025,j*1.59,23.55),(.075,.033,47.1),p['stone_seam'])
    # The high east return has vertical steps visible from the gate (HT-R).
    for segment,(w,y0,length) in enumerate(((.42,.2,5.8),(.22,6.,4.8),(.075,10.8,5.1))):
        slab.box((34.+w/2,y0+length/2,23.5),(w,length,47.),p['masonry'])
        for level in range(13):
            z=1.76+level*3.62
            slab.box((34.01+w,y0+length/2,z+1.76),(.04,length,.047),p['stone_seam'])
            if segment==1:
                slab.box((34.02+w,y0+1.36,z),(.069,.86,2.36),p['window_dim'])
                slab.box((34.067+w,y0+1.36,z+.58),(.044,.88,.045),p['silk'])
    # The podium turns away from the avenue above the existing shops.
    start=59.5
    theta=math.atan2(11.5,74.-start)
    diag=s10.child((start,21.5,0.),theta)
    _fin_grid(diag,math.hypot(74.-start,11.5),20,4.44,14.42,9,p)
    _fin_grid(s10.child((74.,38.8,0.)),78.,65,4.78,14.42,9,p)
    _fin_grid(s10.child((41.5,21.5,0.)),18.,20,4.59,14.42,12,p)
    diag.box((11.5,-.61,3.65),(4.84,.88,.095),p['alu_silver'])
    # Back of the guard post and overhead threshold with narrow supports.
    kiosk=s10.child((66.8,23.2,.15))
    kiosk.box((0.,-1.22,1.52),(1.92,.16,1.24),p['curtain_blue'])
    kiosk.box((0.,-1.42,2.29),(2.74,1.85,.15),p['alu_silver'])
    kiosk.box((0.,-2.35,2.23),(2.82,.114,.22),p['chalk'])
    for j in range(8):
        kiosk.box((0.,-2.21+j*.111,2.18),(2.53,.036,.09),p['web'])
    for j in (-1,1):
        kiosk.box((j*1.066,0.,1.55),(.057,1.82,1.14),p['tint'])
        kiosk.box((j*1.118,0.,1.55),(.05,.055,1.17),p['silk'])
    kiosk.box((0.,-1.26,.84),(2.06,.23,.071),p['silk'])
    for x in (-.87,0.,.87):
        kiosk.box((x,-1.34,1.52),(.055,.08,1.24),p['alu_dark'])
    for x in (63.95,73.7):
        s10.box((x,16.12,.8),(.095,.095,1.48),p['iron_fence'])
    for x in (73.4,74.2):
        s10.box((x,16.72,.97),(.04,.05,.89),p['alu_silver'])
    s10.box((73.79,16.69,1.21),(2.08,.05,.085),p['web'])
    for i in range(7):
        s10.box((72.88+.31*i,16.64,1.21),(.16,.05,.085),p['sign_white'])


def build_landmark(ir, root) -> None:
    ox, oy, _ = ORIGIN
    p = landmark_palette(ir)
    _, _, road_union, _ = build_road_corridors()
    road_avoid = road_union.buffer(0.35)
    fence_avoid = road_union.buffer(3.35)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    for name,color in [('window_cold','#566372'),('window_light','#6c7576'),('window_dim','#333c49'),
                       ('window_mid','#4f5966'),('panel_a','#455765'),('panel_b','#475563'),
                       ('panel_c','#3d515e'),('panel_d','#374652')]:
        p[name]=ir.mat('StudyHH_'+name,color,kind='facade_glass',rough=.08,metal=.21)
    for key,color,kind,r,metal in [
        ('reflect','#658290','glass',.082,.29),('clear','#91a5a4','glass',.08,.05),
        ('inner','#28404a','paint',.54,.09),('spandrel','#233337','metal',.32,.32),
        ('shade','#495c68','paint',.65,.08),('silk','#91999a','metal',.38,.61),
        ('graphite','#343739','stone',.57,.08),('limestone','#928b7e','stone',.54,.04),
        ('chalk','#ccc9bc','paint',.74,0.),('walnut','#83533a','paint',.67,0.),
        ('menu','#293539','paint',.76,.07),('brass','#c3a474','metal',.36,.65),
        ('deep','#111519','paint',.85,0.),('roller','#5e615f','metal',.44,.41),
        ('redtile','#9c2128','paint',.29,.15),('tint','#314550','facade_glass',.06,.58)]:
        p[key]=ir.mat('HH_Detail_'+key,color,kind=kind,rough=r,metal=metal)
    p['clinker']=ir.mat('HH04_FiredBrick','#c16c43',kind='stone',rough=.69)
    p['rust']=ir.mat('HH04_DarkJoints','#80462e',kind='stone',rough=.74)
    p['oak']=ir.mat('HH04_Oak','#986039',rough=.55)
    p['porcelain']=ir.mat('HH04_GlazedFrame','#deded7',kind='metal',rough=.36,metal=.21)
    p['tube']=ir.mat('HH_Detail_Tube','#ffebca',rough=.26,emit=3.4)
    p['web']=ir.mat('StudyHHWeb','#252a30',kind='metal',rough=.43,metal=.32)
    p['masonry']=ir.mat('StudyHHMasonry','#202126',kind='stone',rough=.70,metal=.11)
    p['alcove']=ir.mat('StudyHHAlcove','#23292e',rough=.47)
    # 1. Stepped Dark-Granite Commercial Podium, Skybridges, Refined Shopfronts & Plinth-Separated Flagpoles
    _build_huihuang_podium_and_forecourt(s10, p)

    # 2. Huihuang International Stepped Dark-Granite High-Rise Towers with Vertical Pilasters & Mullions
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13866.30, 15648.87), (-13862.99, 15631.17), (-13820.12, 15643.05), (-13822.90, 15655.01), (-13862.54, 15656.79)],
        z_base=18.0, z_step=53.0, z_top=72.5, n_lower=10, n_upper=5, curtain_style=False,
    )
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13855.05, 15688.45), (-13855.05, 15662.95), (-13846.71, 15668.78), (-13843.94, 15685.33), (-13831.22, 15675.29),
         (-13822.9, 15697.4), (-13827.7, 15710.3), (-13825.4, 15718.84), (-13826.28, 15727.02)],
        z_base=18.0, z_step=55.5, z_top=74.5, n_lower=11, n_upper=5, curtain_style=True,
    )
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13795.71, 15725.74), (-13790.78, 15707.50), (-13741.27, 15720.85), (-13746.79, 15740.41), (-13786.05, 15736.96)],
        z_base=0.15, z_step=42.0, z_top=52., n_lower=11, n_upper=3, curtain_style=True,
    )
    _glass_corner(s10,p)

    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13701.76, 15701.63), (-13693.24, 15685.84), (-13650.12, 15699.18), (-13653.41, 15709.20), (-13671.39, 15720.27)],
        z_base=14.0, z_step=46.0, z_top=63.0, n_lower=9, n_upper=5, curtain_style=True,
    )
    _build_stepped_dark_highrise_tower(
        root, p,
        [(-13964.52, 15636.67), (-13944.14, 15634.62), (-13924.40, 15696.33), (-13878.41, 15763.83), (-13894.32, 15783.60), (-13950.0, 15710.0)],
        z_base=8.0, z_step=25.5, z_top=36.0, n_lower=5, n_upper=3, curtain_style=False,
    )

    # 3. Shangdi 9th St × Chuangye North Rd T-Junction Landmarks (`融科融智`, `数码科技广场` SE corner, `京蒙高科`)!
    _build_shangdi_9th_t_junction_landmarks(root, p, road_avoid)

    # 4. Diversified Campus & Office Blocks around 8th/9th/10th St (`数码科技广场 w366766942` handled above!)
    osm_campus_blocks = (
        ([(-13827.8, 15535.3), (-13761.3, 15320.3), (-13700.6, 15338.9), (-13728.1, 15427.7), (-13741.2, 15470.2), (-13767.1, 15553.9)], 8, "grid_modern"),
        ([(-13521.1, 15497.8), (-13519.0, 15491.5), (-13483.0, 15475.9), (-13438.0, 15492.4), (-13449.8, 15523.1)], 14, "grid_modern"),
        ([(-13493.3, 15431.9), (-13487.0, 15416.0), (-13424.7, 15438.0), (-13425.6, 15445.5), (-13448.6, 15457.5)], 14, "grid_modern"),
        ([(-13922.0, 15397.9), (-13907.9, 15348.3), (-13896.0, 15351.7), (-13910.1, 15401.3)], 6, "warm_pilaster"),
        ([(-13478.1, 15045.7), (-13466.0, 15019.4), (-13408.9, 15045.3), (-13420.9, 15071.6)], 7, "warm_pilaster"),
        ([(-13410.0, 15072.4), (-13385.6, 15020.4), (-13361.7, 15031.6), (-13386.1, 15083.5)], 6, "curtain_tech"),
        ([(-13336.7, 15100.9), (-13328.0, 15081.0), (-13291.8, 15085.8), (-13285.4, 15051.4), (-13250.6, 15065.8), (-13267.1, 15114.3), (-13276.7, 15128.5)], 8, "curtain_tech"),
        ([(-13270.7, 15021.8), (-13258.4, 14992.3), (-13221.9, 15007.3), (-13234.2, 15036.9)], 9, "warm_pilaster"),
        ([(-13603.9, 14984.4), (-13593.4, 14960.8), (-13538.6, 14985.5), (-13549.4, 15009.8), (-13563.5, 15003.7), (-13590.7, 14988.1)], 9, "curtain_tech"),
        ([(-13550.7, 15278.6), (-13478.7, 15118.0), (-13437.2, 15136.9), (-13395.7, 15155.9), (-13467.0, 15315.8), (-13497.8, 15302.1)], 4, "brick_campus"),
        ([(-13589.3, 15262.0), (-13566.4, 15215.2), (-13554.4, 15221.2), (-13577.3, 15268.0)], 4, "warm_pilaster"),
        ([(-13562.8, 15210.1), (-13545.7, 15173.9), (-13533.7, 15180.4), (-13550.9, 15216.1)], 4, "warm_pilaster"),
        ([(-13752.1, 15210.1), (-13673.1, 15030.5), (-13607.3, 15059.4), (-13688.8, 15238.4)], 4, "brick_campus"),
        ([(-13779.0, 15016.9), (-13766.3, 14988.6), (-13702.2, 15018.4), (-13714.6, 15045.5)], 4, "warm_pilaster"),
        ([(-13845.5, 15167.4), (-13783.4, 15029.3), (-13719.6, 15059.1), (-13780.2, 15196.0)], 4, "brick_campus"),
        ([(-13429.3, 15324.8), (-13386.8, 15227.6), (-13375.4, 15233.0), (-13417.1, 15330.1)], 6, "curtain_tech"),
        ([(-13386.9, 15342.0), (-13355.5, 15269.6), (-13342.1, 15276.1), (-13373.5, 15347.6)], 6, "curtain_tech"),
    )
    for b_pts, b_fl, b_style in osm_campus_blocks:
        _build_campus_office_block(root, p, b_pts, b_fl, b_style, road_avoid)

    _lobby_canopy_world(root, p, -13472.0, 15032.5, 246.5, "上地国际创业园 C座", width=6.6)
    _lobby_canopy_world(root, p, -13448.0, 15059.2, 336.2, "创业园 C座 北门", width=6.2)

    # 5. UNBROKEN South-of-9th-St `融科融智` Campus Fence (`南侧融科融智围栏不断开`, `gate_gap=None`!) + 8th St Walls
    # Note: reversing vertex order so `nx, ny` (+left) points SOUTH into the `融科融智` campus garden!
    _masonry_iron_fence_world(
        root, p,
        [(-13376.0, 15372.6), (-13490.0, 15336.9), (-13616.0, 15297.6)],
        fence_avoid,
        gate_gap=None,
    )

    _masonry_iron_fence_world(
        root, p,
        [(-13588.0, 15019.0), (-13514.0, 15052.8), (-13395.0, 15106.5)],
        road_union.buffer(3.65),
        gate_gap=(67.5, 79.5),
    )
    _campus_gatehouse_world(root, p, -13447.8, 15085.5, 156.2, "上地创业园北院")

    for side_pts in (
        [(-13473.6, 15001.2), (-13485.0, 15027.0)],
        [(-13516.2, 15001.2), (-13529.0, 15030.2)],
    ):
        _masonry_iron_fence_world(root, p, side_pts, road_union.buffer(3.65))

    _street_sign_world(root, p, -13510.8, 15052.2, 156.5, "上地八街 单行→", "←西 东→ 创业路/上地东路", p["sign_blue"])
    _street_sign_world(root, p, -13493.8, 15043.8, 156.5, "信息路 终点", "右转上地八街 →", p["sign_green"])
    _street_sign_world(root, p, -13521.6, 15006.5, 336.6, "信息路", "上地七街 / 上地五街 ↓", p["sign_green"])
    _street_sign_world(root, p, -13883.8, 15584.5, 343.0, "信息北路 单行↓", "仅准南行至上地九街", p["sign_blue"])
    _street_sign_world(root, p, -13618.2, 15656.5, 339.0, "创业北路 单行↓", "南行至上地九街丁字口", p["sign_blue"])

    # 6. Opposite-Side (10th St South) Campus Plinth, Wrought-Iron Fence, Evergreen Hedge & Blue Vaulted Bike Shelter
    for sf0, sf1 in ((8.0, 115.5), (131.5, 232.0)):
        flen = sf1 - sf0
        fmid = 0.5 * (sf0 + sf1)
        s10.box((fmid, -16.15, 0.34), (flen, 0.36, 0.42), p["stone_light"])
        s10.box((fmid, -16.75, 0.62), (flen - 0.4, 0.85, 0.96), p["hedge_dark"])
        s10.box((fmid, -16.15, 1.56), (flen, 0.06, 0.06), p["iron_fence"])
        n_sp = max(3, int(round(flen / 4.8)))
        for ks_p in range(n_sp + 1):
            xsp = sf0 + ks_p * (flen / n_sp)
            s10.box((xsp, -16.15, 0.92), (0.42, 0.42, 1.58), p["stone_mid"])
            if ks_p < n_sp:
                for kr_s in range(1, 7):
                    s10.box((xsp + kr_s * ((flen / n_sp) / 7.0), -16.15, 1.04), (0.04, 0.04, 1.02), p["iron_fence"])

    arch_pts = []
    n_arc = 10
    for ka in range(n_arc + 1):
        th = math.pi * (0.12 + 0.76 * ka / n_arc)
        arch_pts.append((-15.0 + 1.55 * math.cos(th), 2.15 + 0.72 * math.sin(th)))
    for ka in range(n_arc):
        y0_a, z0_a = arch_pts[ka]
        y1_a, z1_a = arch_pts[ka + 1]
        s10.quad((74.0, y0_a, z0_a), (98.0, y0_a, z0_a), (98.0, y1_a, z1_a), (74.0, y1_a, z1_a), p["shed_blue"])
        s10.quad((74.0, y1_a, z1_a + 0.05), (98.0, y1_a, z1_a + 0.05), (98.0, y0_a, z0_a + 0.05), (74.0, y0_a, z0_a + 0.05), p["shed_blue"])
    for kp_sh in range(6):
        xs_p = 74.5 + kp_sh * 4.6
        s10.cylinder((xs_p, -13.62, 0.15), (xs_p, -13.62, 2.40), 0.055, p["iron_fence"], 8)
        s10.cylinder((xs_p, -16.38, 0.15), (xs_p, -16.38, 2.40), 0.055, p["iron_fence"], 8)
        s10.box((xs_p, -15.0, 2.40), (0.07, 2.78, 0.07), p["iron_fence"])