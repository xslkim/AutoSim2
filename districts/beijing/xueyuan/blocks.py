"""Xueyuan Road CUMT campus frontage/boulevard & Qinghua East Road BJFU blocks.

Authored in local metric ENU coordinates relative to `origin = (-9389.3, 9417.2, 0.0)`:
  +X = East, +Y = North, +Z = Up (tile local bounds `x in [-610.7, +389.3], y in [-417.2, +582.8]`).

Two spatially disjoint university sectors (separated by >215 m, zero hard-gluing):
  1. Sector 1 — Xueyuan Road & CUMT Campus (`xy = root.child((0, 0, 0), radians(11.98))`):
     - North of gate (`y_xy in [+17.3, +82.0], x_xy in [-38.0, -10.6]`): 8F warm taupe-grey
       CUMT academic building (`WDK_02_axis` upper-left) with squared SE corner portal frame
       and full-height multi-pane glass window shaft, fronted at `y_xy in [+9.7, +17.1]` by
       the dark-green corrugated-roof campus bicycle shed & brick mural wall.
     - South of gate (`y_xy in [-58.0, -18.7], x_xy in [-40.0, -8.1]`): 4F cool silver-grey
       composite-panel campus gymnasium with upper clerestory ribbon window (`WDK_02_facade`
       left), fronted by a stone-pilaster campus wall with black/yellow hazard-striped plinth.
     - Inner campus behind arch (`x_xy in [-67.0, -33.0]`): 3F historic brown-brick pitched-roof
       collegiate hall (`y_xy > +1.5`) & 7F beige academic building (`y_xy < -3.5`).
     - East of Xueyuan Rd (`x_xy >= +33.4`): 4F classical light-grey pilastered teaching
       building (`WDK_02_axis` right), elevated steel pedestrian overpass at `y_xy = +116.0`
       (`Z >= 5.45 m` over road), and two 20F pale cream-peach north horizon towers.
  2. Sector 2 — Qinghua East Road (`qh = root.child((-440.3, +461.5, 0), radians(1.51))`):
     - North-left (`v_qh >= +18.6`): 12F crisp white stone vertical-fin BJFU Xueyan Center
       (`北京林业大学学研中心`, `WDK_02_bonus` left) with recessed glazed atrium notch,
       east 6F cream-yellow gable residential blocks, and two distant blue-glass towers.
     - South-right (`v_qh <= -21.2`): two 14F pale grey-white apartment towers & 6F
       terracotta-red/white residential slabs set back behind the south park strip.
"""

from math import pi, radians
from random import Random

from beijing_assets.foliage import hedge_fringe


def _palette(ir):
    def make(name, color, kind="plain", rough=0.64, metal=0.0, emit=0.0):
        return ir.mat(
            "XY_B_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Sector 1 CUMT & Xueyuan Road architectural materials
        "cumt_taupe": make("cumt_taupe", "#aca296", rough=0.68),
        "cumt_taupe_dk": make("cumt_taupe_dk", "#938a7e", rough=0.72),
        "gym_silver": make("gym_silver", "#b8bec5", "metal", 0.36, 0.42),
        "gym_joint": make("gym_joint", "#7d838b", "metal", 0.44, 0.35),
        "hist_brick": make("hist_brick", "#7b5a4b", rough=0.75),
        "hist_roof": make("hist_roof", "#5c3b33", rough=0.68),
        "classic_grey": make("classic_grey", "#c7c5be", rough=0.69),
        "classic_trim": make("classic_trim", "#d8d6cf", rough=0.64),
        "campus_beige": make("campus_beige", "#c6b9a3", rough=0.70),
        "peach_tower": make("peach_tower", "#dac8b4", rough=0.68),
        # Sector 2 BJFU Xueyan Center & Qinghua East Rd materials
        "bjfu_white": make("bjfu_white", "#dcdad2", rough=0.62),
        "bjfu_shadow": make("bjfu_shadow", "#bab8b0", rough=0.68),
        "res_cream": make("res_cream", "#d2c4a2", rough=0.71),
        "res_pale": make("res_pale", "#cfd2d4", rough=0.66),
        "res_terra": make("res_terra", "#785348", rough=0.73),
        "roof_slate": make("roof_slate", "#373c42", rough=0.66),
        # Sheds, fences, hazard stripes & murals
        "shed_green": make("shed_green", "#214232", "paint", 0.44, 0.14),
        "wall_brick": make("wall_brick", "#8a6d5b", rough=0.76),
        "granite_grey": make("granite_grey", "#7c7e7a", rough=0.74),
        "hazard_yellow": make("hazard_yellow", "#d9a326", "paint", 0.42, 0.08),
        "hazard_black": make("hazard_black", "#242629", "paint", 0.48, 0.08),
        "mural_bronze": make("mural_bronze", "#6e5c49", "metal", 0.46, 0.38),
        "mural_red": make("mural_red", "#8f342e", rough=0.55),
        "booth_blue": make("booth_blue", "#356c96", "paint", 0.38, 0.10),
        # Interior backing, slabs & metal mullions
        "interior_dark": make("interior_dark", "#20252b", rough=0.84),
        "floor_slab": make("floor_slab", "#3a3f47", rough=0.75),
        "blind_light": make("blind_light", "#b5afa2", rough=0.77),
        "mullion_white": make("mullion_white", "#dcdfd9", "paint", 0.36, 0.16),
        "mullion_dark": make("mullion_dark", "#32363c", "metal", 0.43, 0.46),
        "alloy": make("alloy", "#a5aaae", "metal", 0.33, 0.65),
        "ac_white": make("ac_white", "#d3d1c9", "paint", 0.46, 0.15),
        # Glazing
        "clear_glass": make("clear_glass", "#8fb2ba", "glass", 0.10, 0.06),
    }
    for key, tones in (
        ("shaft_sky", ("#6a889e", "#7a99af", "#7290a6", "#5e7c92")),
        ("acad_win", ("#3a4854", "#445461", "#4a5a67", "#34414c")),
        ("dist_blue", ("#516f84", "#5e7e94", "#56768c", "#49667a")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.14 + 0.018 * i, 0.34)
            for i, c in enumerate(tones)
        ]
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _generic_slab(scope, p, xc, yc, w, d, floors, wall_key, glass_key, *, base=0.15, step=3.15, pitched=False, seed=0):
    """Clean campus or residential slab with recessed dark core and non-coplanar glass."""
    rng = Random(seed)
    h = floors * step
    blk = scope.child((xc, yc, base))
    blk.box((0.0, 0.0, h * 0.5), (max(2.0, w - 0.56), max(2.0, d - 0.56), h - 0.08), p["interior_dark"])
    sides = ((0.0, -d * 0.5, w), (w * 0.5, 0.0, d), (0.0, d * 0.5, w), (-w * 0.5, 0.0, d))
    for f_i, (dx, dy, sp) in enumerate(sides):
        sd = blk.child((dx, dy, 0.0), f_i * pi * 0.5)
        nc = max(3, round(sp / 3.5))
        md = sp / nc
        win_w = md * ((.64 if seed%2 else .49) if floors >= 8 else .56)
        pw = md - win_w
        for fl in range(floors):
            zf = fl * step
            sd.box((0.0, 0.08, zf + 0.42), (sp, 0.20, 0.84), p[wall_key])
            sd.box((0.0, 0.08, zf + step - 0.28), (sp, 0.20, 0.56), p[wall_key])
            for c_i in range(nc):
                uc = (c_i + 0.5) * md - 0.5 * sp
                _pane(sd, uc, 0.15, zf + 0.84, win_w - 0.03, step - 1.40, p[glass_key][rng.randrange(4)])
        if floors >= 8:
            # Long balcony returns make the two depths read from down the avenue.
            for col in range(1 if seed % 2 else 0,nc,3):
                center = (col+.5)*md-.5*sp
                sd.box((center,-.19,h*.5), (md-.21,.48,h-.22),p["bjfu_shadow"])
                for k in range(floors):
                    z = k*step
                    _pane(sd,center,-.446,z+.76,md-.38,step-1.18,p[glass_key][rng.randrange(4)])
                    sd.box((center,-.463,z+step*.5),(.072,.056,step-.28),p["alloy"])
                    sd.box((center,-.345,z+.66),(md-.16,.51,.124),p["classic_trim"])
            for k in range(3,floors,5):
                sd.box((0.,-.023,k*step),(sp+.18,.22,.22),p["cumt_taupe_dk"])
        for c_i in range(nc + 1):
            px = -0.5 * sp + (pw * 0.25 if c_i == 0 else (sp - pw * 0.25 if c_i == nc else c_i * md))
            sd.box((px, 0.09, h * 0.5), (pw * 0.5 if c_i in (0, nc) else pw, 0.18, h - 0.02), p[wall_key])

    if pitched:
        rz = h + 2.65
        hw, hd = w * 0.5 + 0.30, d * 0.5 + 0.30
        blk.quad((-hw, -hd, h), (hw, -hd, h), (hw, 0.0, rz), (-hw, 0.0, rz), p["roof_slate"])
        blk.quad((hw, hd, h), (-hw, hd, h), (-hw, 0.0, rz), (hw, 0.0, rz), p["roof_slate"])
        for sgn in (-1.0, 1.0):
            gx = sgn * (w * 0.5 - 0.04)
            pts = ((gx, -d * 0.5, h), (gx, d * 0.5, h), (gx, 0.0, rz))
            blk.poly3d(pts if sgn > 0 else tuple(reversed(pts)), p[wall_key])
    else:
        blk.box((0.0, 0.0, h + 0.16), (w + 0.32, d + 0.32, 0.30), p["classic_trim"])
        blk.box((0.05 * w, -0.05 * d, h + 1.05), (w * 0.42, d * 0.42, 1.50), p["granite_grey"])


def _build_sector1_xueyuan(root, p):
    """Sector 1 (`xy`): CUMT Campus Frontage, Inner Campus & Xueyuan Rd Boulevard Wall."""
    xy = root.child((0.0, 0.0, 0.0), radians(11.98))
    rng = Random(601)

    # Campus ground pads north & south of gate (`Z_top = +0.15 m`, clear of `landmark.py`)
    xy.box((-38.0, 50.0, 0.075), (60.0, 80.0, 0.15), p["granite_grey"])
    xy.box((-38.0, -42.0, 0.075), (60.0, 46.0, 0.15), p["granite_grey"])
    xy.box((-52.0, -4.0, 0.075), (38.0, 56.0, 0.15), p["granite_grey"])
    xy.box((46.0, 44.0, 0.075), (25.0, 136.0, 0.15), p["granite_grey"])

    # -------------------------------------------------------------------------
    # 1. North of Gate: 8F Warm Taupe-Grey CUMT Research/Academic Building
    #    (`x_xy in [-37.0, -12.0], y_xy in [+39.5, +103.5], Z = 0.15..25.6 m`, `WDK_02_axis` upper-left!)
    # -------------------------------------------------------------------------
    bx0, bx1 = -37.0, -12.0
    by0, by1 = 39.5, 103.5
    bxm, bw = 0.5 * (bx0 + bx1), bx1 - bx0   # -24.5, 25.0 m
    bym, bd = 0.5 * (by0 + by1), by1 - by0   # +71.5, 64.0 m
    n_fl = 8
    step = 2.98
    bh = n_fl * step  # 23.84 m (corner portal rises to Z = 25.65 m, fitting cleanly with sky margin!)

    xy.box((bxm, bym, 0.15 + bh * 0.5), (bw - 0.60, bd - 0.60, bh - 0.08), p["interior_dark"])
    for fl in range(n_fl):
        xy.box((bxm, bym, 0.15 + fl * step + 0.12), (bw - 0.30, bd - 0.30, 0.22), p["floor_slab"])

    sg = xy.child((bxm, by0, 0.0), 0.0)
    sg.box((-5.5, 0.12, 0.15 + bh * 0.5), (14.0, 0.28, bh), p["cumt_taupe"])
    for fl in range(1, n_fl):
        sg.box((-5.5, -0.01, 0.15 + fl * step), (13.9, 0.04, 0.04), p["cumt_taupe_dk"])

    # Shallow precast returns and a narrow bank of stair lights on the gable.
    for x in (-10.85,-7.70,-4.55,-1.40):
        sg.box((x,-.041,12.08),(.034,.068,23.78),p["cumt_taupe_dk"])
    for fl in range(1,7):
        z=.93+fl*step
        sg.box((-2.98,-.047,z), (2.65,.10,1.67),p["cumt_taupe_dk"])
        _pane(sg,-2.98,-.105,z-.713,2.42,1.43,p["shaft_sky"][(fl//2)%4])
        sg.box((-2.98,-.119,z),(.059,.061,1.52),p["alloy"])
        sg.box((-2.98,-.154,z-.80),(2.84,.32,.088),p["classic_trim"])

    pf_u, pf_w = 7.00, 11.00
    sg.box((pf_u - pf_w * 0.5 + 0.85, -0.10, 12.90), (1.70, 0.52, 25.50), p["cumt_taupe"])
    sg.box((pf_u + pf_w * 0.5 - 0.95, -0.10, 12.90), (1.90, 0.52, 25.50), p["cumt_taupe"])
    sg.box((pf_u + pf_w * 0.5 - 1.98, 0.02, 12.90), (0.38, 0.36, 25.50), p["mullion_dark"])
    sg.box((pf_u, -0.10, 24.55), (pf_w, 0.52, 2.20), p["cumt_taupe"])
    sg.box((pf_u, 0.10, 1.20), (pf_w - 3.2, 0.24, 2.10), p["cumt_taupe_dk"])

    sh_u, sh_w = pf_u - 0.15, 6.90
    for fl in range(7):
        zb = 2.22 + fl * 3.03
        _pane(sg, sh_u, 0.14, zb, sh_w, 2.75, p["shaft_sky"][fl % 4])
        sg.box((sh_u, 0.06, zb - 0.12), (sh_w + 0.10, 0.20, 0.24), p["cumt_taupe"])
        for hz in (0.91, 1.83):
            sg.box((sh_u, 0.10, zb + hz), (sh_w, 0.08, 0.055), p["mullion_white"])
        for vc in (-0.33, 0.0, 0.33):
            sg.box((sh_u + vc * sh_w, 0.10, zb + 1.38), (0.065, 0.09, 2.75), p["mullion_white"])
    for az in (4.8, 7.9):
        sg.box((sh_u - sh_w * 0.5 - 0.48, -0.32, az), (0.76, 0.30, 0.52), p["ac_white"])

    ef = xy.child((bx1, bym, 0.0), pi * 0.5)
    ef.box((-29.6, -0.08, 12.90), (4.8, 0.48, 25.50), p["cumt_taupe"])
    n_bays_e = 14
    rem_span = bd - 4.8
    bay_we = rem_span / n_bays_e
    for b_i in range(n_bays_e):
        uc = -32.0 + 4.8 + (b_i + 0.5) * bay_we
        ef.box((uc - 0.5 * bay_we, 0.08, 0.15 + bh * 0.5), (0.85, 0.22, bh), p["cumt_taupe"])
        for fl in range(n_fl):
            zb = 0.15 + fl * step
            ef.box((uc, 0.08, zb + 0.46), (bay_we - 0.82, 0.20, 0.90), p["cumt_taupe"])
            ef.box((uc, 0.08, zb + step - 0.30), (bay_we - 0.82, 0.20, 0.60), p["cumt_taupe"])
            _pane(ef, uc, 0.15, zb + 0.90, bay_we - 0.92, step - 1.50, p["acad_win"][(b_i + fl) % 4])
            for vm in (-0.25, 0.25):
                ef.box((uc + vm * (bay_we - 0.92), 0.11, zb + 2.0), (0.055, 0.08, step - 1.50), p["mullion_white"])
            if rng.random() < 0.22:
                _pane(ef, uc, 0.21, zb + 1.65, bay_we - 1.08, step - 2.30, p["blind_light"])
    ef.box((2.4, -0.06, 0.15 + bh + 0.20), (rem_span + 0.2, 0.36, 0.40), p["cumt_taupe"])
    # West & North closing walls
    xy.box((bx0 + 0.12, bym, 0.15 + bh * 0.5), (0.24, bd, bh), p["cumt_taupe_dk"])
    xy.box((bxm, by1 - 0.12, 0.15 + bh * 0.5), (bw, 0.24, bh), p["cumt_taupe_dk"])

    # -------------------------------------------------------------------------
    shed = xy.child((0.,7.,0.))
    # 2. Dark-Green Corrugated-Roof Campus Bicycle Shed & Brick Mural Wall
    #    (`y_xy in [+11.4, +24.8], x_xy in [-14.8, -8.15]`, `WDK_02_axis` left foreground!)
    # -------------------------------------------------------------------------
    shed.box((-11.4, 11.55, 0.52), (6.4, 0.30, 0.74), p["wall_brick"])
    for px_s, py_s in ((-14.4, 11.55), (-11.2, 11.55), (-8.3, 11.55), (-8.3, 15.9), (-8.3, 20.2), (-8.3, 24.5)):
        shed.box((px_s, py_s, 1.35), (0.48, 0.48, 2.40), p["wall_brick"])
        shed.box((px_s, py_s, 2.60), (0.56, 0.56, 0.10), p["classic_trim"])
    shed.box((-12.8, 11.52, 1.62), (2.65, 0.08, 1.25), p["mural_red"])
    shed.box((-9.75, 11.52, 1.62), (2.40, 0.08, 1.25), p["mural_red"])
    for ym_sh in (13.7, 18.0, 22.3):
        shed.box((-8.32, ym_sh, 2.18), (0.10, 3.70, .43), p["shed_green"])
        shed.box((-8.32, ym_sh, 1.46), (.045, 3.70, .98), p["clear_glass"])
        for dy in (-1.64, 0., 1.64):
            shed.box((-8.27, ym_sh+dy, 1.47), (.08,.073,1.07), p["mullion_dark"])
    for sx in (-14.2, -8.45):
        for sy in (11.8, 16.0, 20.2, 24.4):
            shed.cylinder((sx, sy, 0.15), (sx, sy, 2.68), 0.055, p["shed_green"], 8)
    shed.mesh([(-14.5, 11.45, 2.65), (-8.10, 11.45, 2.65), (-11.3, 11.45, 3.22)], [(0,1,2)], p["shed_green"])
    shed.quad((-14.6, 11.40, 2.62), (-14.6, 24.80, 2.62), (-11.3, 24.80, 3.24), (-11.3, 11.40, 3.24), p["shed_green"])
    shed.quad((-8.05, 24.80, 2.62), (-8.05, 11.40, 2.62), (-11.3, 11.40, 3.24), (-11.3, 24.80, 3.24), p["shed_green"])
    for u in (-13.03,-9.78):
        for z in (1.12,1.53,2.02):
            shed.box((u,11.46,z),(1.76,.034,.062),p["classic_trim"])
    # Blue-and-white campus information kiosk just north of bike shed (`(-9.4, +27.6)`)
    shed.box((-9.4, 27.6, 1.45), (2.2, 2.6, 2.60), p["classic_trim"])
    shed.box((-9.4, 27.6, 2.52), (2.35, 2.75, 0.46), p["booth_blue"])

    # -------------------------------------------------------------------------
    # 3. South of Gate: 4F Silver-Grey Composite-Panel Gymnasium & Hazard-Plinth Wall
    #    (`y_xy in [-56.0, -17.8], x_xy in [-43.0, -12.2]`, `WDK_02_facade` left!)
    # -------------------------------------------------------------------------
    w_y0, w_y1 = -43.5, -17.8
    w_ym, w_len = 0.5 * (w_y0 + w_y1), w_y1 - w_y0
    xy.box((-12.32, w_ym, 1.72), (0.32, w_len, 2.10), p["classic_grey"])
    n_st = int(w_len / 0.34)
    ds_y = w_len / n_st
    for s_i in range(n_st):
        ys = w_y0 + (s_i + 0.5) * ds_y
        xy.box((-12.28, ys, 0.435), (0.36, ds_y, 0.57), p["hazard_yellow" if s_i % 2 == 0 else "hazard_black"])
    for py_w in (-43.2, -35.0, -26.8, -18.1):
        xy.box((-12.26, py_w, 1.58), (0.52, 0.62, 2.86), p["classic_trim"])
        xy.box((-12.26, py_w, 3.12), (0.32, 0.32, 0.24), p["mullion_dark"])
    xy.box((-12.14, -30.9, 1.78), (0.06, 6.80, 1.48), p["mural_bronze"])
    xy.box((-12.14, -22.4, 1.78), (0.06, 6.40, 1.48), p["classic_trim"])

    # 4F Cool Silver-Grey Composite-Panel Gymnasium/Auditorium (`Z = 0.15..16.55 m`)
    xy.box((-29.5, -26.0, 8.30), (27.0, 14.4, 16.30), p["gym_silver"])
    xy.box((-27.5, -44.5, 8.55), (27.0, 22.0, 16.80), p["gym_silver"])
    ge = xy.child((-16.0, -26.0, 0.0), pi * 0.5)
    for rz in (3.8, 7.2, 10.6, 14.2):
        ge.box((0.0, -0.02, rz), (14.3, 0.04, 0.05), p["gym_joint"])
    for cy in (-4.8, -1.6, 1.6, 4.8):
        ge.box((cy, -0.02, 8.30), (0.05, 0.04, 16.30), p["gym_joint"])
    _pane(ge, 0.4, -0.04, 12.55, 9.20, 1.50, p["shaft_sky"][1])
    ge.box((0.4, -0.06, 12.50), (9.40, 0.14, 0.10), p["alloy"])
    ge.box((0.4, -0.06, 14.10), (9.40, 0.14, 0.10), p["alloy"])
    for vm in (-3.0, -1.0, 1.0, 3.0):
        ge.box((0.4 + vm, -0.05, 13.30), (0.07, 0.10, 1.50), p["mullion_dark"])

    # -------------------------------------------------------------------------
    # 4. Inner Campus Seen Under the Arch (`x_xy in [-71.0, -35.0]`, `WDK_02_facade` center!)
    # -------------------------------------------------------------------------
    _generic_slab(xy, p, -47.5, 13.5, 21.0, 20.5, 3, "hist_brick", "acad_win", step=3.65, pitched=True, seed=611)
    _generic_slab(xy, p, -59.0, -14.0, 20.0, 21.0, 4, "campus_beige", "acad_win", step=3.45, seed=612)
    for z in (3.49,7.14,10.79):
        xy.box((-36.91,13.5,z),(.38,20.92,.24),p["classic_trim"])
    for y in (5.05,9.73,15.02,21.95):
        xy.box((-36.96,y,5.58),(.29,.38,10.86),p["hist_brick"])
    xy.box((-40.5,-12.2,2.35),(7.6,11.2,4.40),p["classic_grey"])
    for y in (-16.3,-14.05,-11.8,-9.55,-7.72):
        xy.box((-36.67,y,1.71),(.11,1.55,2.86),p["acad_win"][1])
    xy.box((-36.35,-12.2,3.62),(1.48,11.35,.21),p["alloy"])

    # -------------------------------------------------------------------------
    # 5. East Side 4F Classical Pilastered University Building & North Horizon
    #    (`x_xy >= +33.4`, `WDK_02_axis` right & center-north skyline!)
    # -------------------------------------------------------------------------
    # East campus hedge & brick gateposts (`x_xy = +33.55`, clear of `[-7.8, +32.5]`!)
    xy.box((33.65, 42.0, 0.72), (0.55, 118.0, 1.14), p["shed_green"])
    for gy in (-8.0, 12.0, 32.0, 52.0, 72.0, 92.0):
        xy.box((33.65, gy, 1.15), (0.64, 0.64, 2.00), p["wall_brick"])

    # 4F Classical Light-Grey Pilastered Teaching Building (`x_xy in [+36.5, +54.5], y_xy in [-14.0, +98.0]`)
    cb_w, cb_d, cb_h = 18.0, 112.0, 16.4
    xy.box((45.5, 42.0, 0.15 + cb_h * 0.5), (cb_w - 0.5, cb_d - 0.5, cb_h - 0.1), p["interior_dark"])
    cw_sc = xy.child((36.5, 42.0, 0.0), -pi * 0.5)  # faces `-X_xy` West across Xueyuan Road!
    n_pil = 30
    pil_m = cb_d / n_pil
    for k in range(n_pil):
        uc = (k + 0.5) * pil_m - 0.5 * cb_d
        # Classical full-height stone pilasters + recessed vertical academic windows
        cw_sc.box((uc - 0.5 * pil_m, -0.06, 0.15 + cb_h * 0.5), (0.78, 0.30, cb_h), p["classic_trim"])
        for fl in range(4):
            zb = 0.15 + fl * 4.05
            cw_sc.box((uc, 0.08, zb + 0.45), (pil_m - 0.74, 0.20, 0.90), p["classic_grey"])
            cw_sc.box((uc, 0.08, zb + 3.72), (pil_m - 0.74, 0.20, 0.66), p["classic_grey"])
            _pane(cw_sc, uc, 0.15, zb + 0.90, pil_m - 0.92, 2.78, p["acad_win"][(k + fl) % 4])
    cw_sc.box((0.0, -0.14, 0.15 + cb_h + 0.22), (cb_d + 0.6, 0.48, 0.44), p["classic_trim"])
    xy.box((45.5, 42.0, 0.15 + cb_h + 0.18), (cb_w + 0.4, cb_d + 0.4, 0.36), p["classic_grey"])

    # Distant Elevated Silver Steel Pedestrian Overpass (`y_xy = +116.0, Z = 5.50..7.95 m`)
    # Piers strictly at `x_xy = -8.4` and `x_xy = +33.6` (zero geometry below Z=5.45 in `[-7.8, +32.5]`!)
    xy.box((12.6, 116.0, 5.88), (42.8, 2.60, 0.84), p["alloy"])
    xy.box((12.6, 116.0, 7.82), (42.8, 2.80, 0.18), p["gym_silver"])
    for sy_b in (-1.22, 1.22):
        _pane(xy.child((12.6, 116.0 + sy_b, 0.0), 0.0 if sy_b < 0 else pi), 0.0, 0.0, 6.32, 42.2, 1.42, p["clear_glass"])
    for px_b in (-8.4, 33.6):
        xy.box((px_b, 116.0, 2.85), (1.10, 1.80, 5.40), p["classic_grey"])

    # Two 20-Story Pale Cream-Peach Residential High-Rise Towers on North-East Horizon (`x_xy >= +33.5`!)
    _generic_slab(xy, p, 42.5, 142.0, 18.0, 18.0, 16, "peach_tower", "acad_win", step=3.02, seed=621)
    _generic_slab(xy, p, 62.5, 154.0, 18.0, 18.0, 13, "res_cream", "acad_win", step=3.02, seed=622)


def _build_sector2_qinghua_east(root, p):
    """Sector 2 (`qh`): Qinghua East Rd BJFU Xueyan Center & Park-Setback Residential Towers."""
    qh = root.child((-440.3, 461.5, 0.0), radians(1.51))

    # Ground aprons north & south (`v_qh >= +18.8` and `v_qh <= -20.8`, clear of `[-18, +18]`!)
    qh.box((42.0, 37.0, 0.075), (204.0, 36.0, 0.15), p["granite_grey"])
    qh.box((68.0, -37.5, 0.075), (144.0, 33.0, 0.15), p["granite_grey"])

    # -------------------------------------------------------------------------
    # 1. North-Left Hero: 13F Crisp White Stone Vertical-Grid BJFU Xueyan Center
    #    (`北京林业大学学研中心`, `u_qh in [-19.0, +55.0], v_qh in [+19.2, +45.2], Z = 0.15..45.8 m`)
    # -------------------------------------------------------------------------
    ux0, ux1 = -19.0, 55.0
    vy0, vy1 = 19.2, 45.2
    uxm, uw = 0.5 * (ux0 + ux1), ux1 - ux0
    vym, vd = 0.5 * (vy0 + vy1), vy1 - vy0  # +32.2, 26.0 m
    fls = 13
    st = 3.76
    bh = fls * st

    qh.box((uxm, vym + 1.05, 0.15 + bh * 0.5), (uw - 0.80, vd - 2.70, bh - 0.10), p["interior_dark"])
    for fl in range(0, fls, 2):
        qh.box((uxm, vym + 1.09, 0.15 + fl * st + 0.12), (uw - 0.40, vd - 2.58, 0.22), p["floor_slab"])

    # South Street-Facing Vertical-Fin Monumental Stone Facade (`v_qh = +19.2`, facing `-V_qh` South, yaw = 0)
    sf = qh.child((uxm, vy0, 0.0), 0.0)
    n_fins = 26
    fin_m = uw / n_fins  # ~2.85 m rhythmic vertical stone colonnade!
    for c_i in range(n_fins + 1):
        uf = -0.5 * uw + c_i * fin_m
        # Skip lower-middle fins inside the recessed glazed atrium notch (`u_local in [+4.5, +15.8], Z < 34 m`)
        if 5.8 < uf < 14.3:
            sf.box((uf, -0.12, 0.15 + 34.0 + 0.5 * (bh - 34.0)), (0.82, 0.56, bh - 34.0), p["bjfu_white"])
        else:
            sf.box((uf, -0.12, 0.15 + bh * 0.5), (0.82, 0.56, bh), p["bjfu_white"])

    for c_i in range(n_fins):
        uc = (c_i + 0.5) * fin_m - 0.5 * uw
        in_atrium = 5.68 <= uc <= 14.25
        for fl in range(fls):
            zb = 0.15 + fl * st
            if in_atrium and fl < 9:
                # Deeply recessed glazed mid-facade atrium bay (`WDK_02_bonus` 20%..25% X!)
                _pane(sf, uc, 1.45, zb + 0.15, fin_m - 0.06, st - 0.20, p["shaft_sky"][(c_i + fl) % 4])
                if fl % 3 == 0:
                    sf.box((uc, 1.35, zb + 0.12), (fin_m, 0.30, 0.24), p["alloy"])
            else:
                # Crisp white spandrel + deeply recessed narrow vertical dark window slot!
                sf.box((uc, 0.06, zb + 0.42), (fin_m - 0.78, 0.24, 0.84), p["bjfu_white"])
                sf.box((uc, 0.06, zb + st - 0.24), (fin_m - 0.78, 0.24, 0.48), p["bjfu_white"])
                _pane(sf, uc, 0.28, zb + 0.84, fin_m - 0.86, st - 1.32, p["acad_win"][(c_i + fl) % 4])

    # Setback lobby opens onto the footpath through a break in the hedge.
    for u in (5.69,8.54,11.38,14.23):
        sf.box((u,1.37,17.04),(.14,.18,33.78),p["alloy"])
    sf.box((9.96,.04,3.66),(9.74,3.5,.22),p["mullion_dark"])
    for u in (5.52,14.45):
        sf.cylinder((u,-1.28,.15),(u,-1.28,3.57),.106,p["alloy"],12)
    for u in (9.02,10.87):
        sf.box((u,1.28,1.59),(1.77,.045,2.81),p["clear_glass"])
        sf.box((u,1.21,1.58),(.042,.064,1.4),p["mullion_white"])
    # Stepped stone reveals on the western jamb and head of the recessed atrium.
    for i in range(5):
        u = 5.68 - 1.52*i
        z = 33.8 + i*2.85
        front = 1.12-.40*i
        sf.box((u,front*.5-.44,z*.5+.15),(.51,1.66-front,z),p["bjfu_white"])
        span=14.18-u
        sf.box((u+.5*span,front*.5-.44,z+.15),(span+.48,1.66-front,.52),p["bjfu_shadow"])
    # East Return End-Wall of BJFU Xueyan Center (`u_qh = +38.0`, facing `+U_qh` East, yaw = +pi/2)
    be = qh.child((ux1, vym, 0.0), pi * 0.5)
    n_ef = 9
    em = vd / n_ef
    for c_i in range(n_ef + 1):
        be.box((-0.5 * vd + c_i * em, -0.10, 0.15 + bh * 0.5), (0.76, 0.48, bh), p["bjfu_white"])
    for c_i in range(n_ef):
        uc = (c_i + 0.5) * em - 0.5 * vd
        for fl in range(fls):
            zb = 0.15 + fl * st
            be.box((uc, 0.06, zb + 0.42), (em - 0.72, 0.22, 0.84), p["bjfu_white"])
            _pane(be, uc, 0.24, zb + 0.84, em - 0.80, st - 1.15, p["acad_win"][(c_i + fl) % 4])
    qh.box((uxm, vym, 0.15 + bh + 0.24), (uw + 0.60, vd + 0.60, 0.48), p["bjfu_white"])
    qh.box((ux0 + 0.15, vym, 0.15 + bh * 0.5), (0.30, vd, bh), p["bjfu_shadow"])
    qh.box((uxm, vy1 - 0.15, 0.15 + bh * 0.5), (uw, 0.30, bh), p["bjfu_shadow"])

    # Further East North-Side: 6F Cream-Yellow Pitched-Gable Residential Blocks & Distant Blue Towers
    _generic_slab(qh, p, 72.0, 29.5, 26.0, 15.0, 6, "res_cream", "acad_win", step=3.10, pitched=True, seed=701)
    _generic_slab(qh, p, 106.0, 30.0, 28.0, 15.0, 6, "res_cream", "acad_win", step=3.10, pitched=True, seed=702)
    _generic_slab(qh, p, 130.4, 45.0, 17.0, 16.0, 12, "res_pale", "dist_blue", step=3.35, seed=703)
    _generic_slab(qh, p, 137.0, 27.0, 16.0, 14.0, 8, "res_pale", "dist_blue", step=3.30, seed=704)

    # -------------------------------------------------------------------------
    # 2. South-Right Park-Setback High-Rise & Mid-Rise Apartments (`v_qh <= -36.0`)
    # -------------------------------------------------------------------------
    _generic_slab(qh, p, 54.0, -47.0, 28.0, 15.0, 6, "res_terra", "acad_win", step=3.08, pitched=True, seed=713)
    # White enclosed balcony bands on the 6F residential block facing North (`v_qh = -39.5`)
    for bx_b in (45.5, 54.0, 62.5):
        qh.box((bx_b, -39.35, 9.5), (3.4, 0.45, 15.2), p["mullion_white"])
        for k in range(5):
            qh.box((bx_b,-39.07,3.78+3.06*k),(3.18,.19,1.49),p["acad_win"][k%3])
    _generic_slab(qh, p, 86.0, -48.0, 26.0, 18.0, 10, "res_pale", "acad_win", step=3.10, seed=711)
    _generic_slab(qh, p, 116.0, -49.0, 22.0, 18.0, 12, "res_pale", "acad_win", step=3.08, seed=712)
    _generic_slab(qh, p, 140.0, -41.0, 24.0, 15.0, 7, "res_terra", "acad_win", step=3.12, pitched=True, seed=714)


def build_blocks(ir, root):
    """Assemble disjoint Xueyuan Road (CUMT) and Qinghua East Road (BJFU) campus blocks."""
    p = _palette(ir)
    _build_sector1_xueyuan(root, p)
    _build_sector2_qinghua_east(root, p)
