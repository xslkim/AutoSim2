"""Wudaokou Chengfu Road south commercial complex (U-CENTER), police kiosk & avenue blocks.

Authored in local metric ENU coordinates relative to `origin = (-10769.6, 8993.2, 0.0)`:
  +X = East (view axis along Chengfu Road toward Line 13 Wudaokou Metro Bridge)
  +Y = North (left of `Main`; north tile edge `Y_enu = 9000.0` is at `y_local = +6.80 m`)
  -Y = South (right of `Main`), +Z = Up (sidewalk/plaza datum = +0.15 m)

Strict spatial & exclusion invariants:
  1. All `blocks.py` geometry sits strictly on the south side (`y_local in [-104.5, -13.55]`),
     more than 20 m south of the `y_local = +6.80 m` north tile edge.
  2. Heqing Road south branch intersection mouth (`x in [+13.5, +48.5], y in [-85.0, -11.5]`)
     is completely open.
  3. Line 13 Wudaokou Station footprint (`x in [+85.0, +117.0], y in [-54.0, +6.6]`) is
     completely open for `landmark.py`.
"""

from math import pi
from random import Random
from beijing_assets.storefront import display


def _palette(ir):
    def make(name, color, kind="plain", rough=0.63, metal=0.0, emit=0.0):
        return ir.mat(
            "WDK_B_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Architectural metals, U-CENTER bronze-charcoal structural grid & stones
        "uc_charcoal": make("uc_charcoal", "#383a3e", "metal", 0.41, 0.48),
        "uc_bronze": make("uc_bronze", "#4c4640", "metal", 0.38, 0.52),
        "podium_grey": make("podium_grey", "#a8acab", rough=0.67),
        "podium_lt": make("podium_lt", "#c6c9c7", rough=0.64),
        "granite_dark": make("granite_dark", "#484b4f", rough=0.74),
        "res_offwhite": make("res_offwhite", "#dcdad2", rough=0.66),
        "res_grey": make("res_grey", "#94989c", rough=0.70),
        "warm_sand": make("warm_sand", "#c5b7a0", rough=0.69),
        "alloy": make("alloy", "#a6abaf", "metal", 0.33, 0.64),
        "cap_bright": make("cap_bright", "#cdd2d5", "metal", 0.26, 0.70),
        # Interior backing, slabs & blinds (zero coplanar overlap behind glass)
        "interior_dark": make("interior_dark", "#20252c", rough=0.84),
        "floor_slab": make("floor_slab", "#3b4048", rough=0.75),
        "wood_counter": make("wood_counter", "#785a43", rough=0.62),
        "blind_cool": make("blind_cool", "#9faab2", rough=0.76),
        # Police kiosk, billboard & retail signage
        "police_blue": make("police_blue", "#193c6e", "paint", 0.34, 0.14),
        "police_red": make("police_red", "#b52226", "paint", 0.34, 0.10, emit=0.12),
        "sign_burgundy": make("sign_burgundy", "#84252d", "paint", 0.38, 0.10),
        "sign_teal": make("sign_teal", "#1c676e", "paint", 0.38, 0.10),
        "sign_white": make("sign_white", "#eeece4", "plain", 0.33, 0.0, emit=0.28),
        "sign_gold": make("sign_gold", "#e7be64", "metal", 0.30, 0.50, emit=0.16),
        "billboard_bg": make("billboard_bg", "#dfe3e8", "plain", 0.38, 0.0, emit=0.18),
        "billboard_accent": make("billboard_accent", "#5a6e82", "plain", 0.42, 0.0, emit=0.10),
        "cove_lamp": make("cove_lamp", "#f6e3b8", "plain", 0.34, 0.0, emit=0.88),
        # Glazing
        "shop_glass": make("shop_glass", "#8bb0b8", "glass", 0.10, 0.06),
    }
    for key, tones in (
        ("uc_sky", ("#58758c", "#68879e", "#5f7e95", "#4f6c82")),
        ("slot_dark", ("#303e4a", "#374653", "#3b4b58", "#2b3843")),
        ("res_win", ("#3d4c57", "#465662", "#4d5d69", "#37454f")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.13 + 0.018 * i, 0.36)
            for i, c in enumerate(tones)
        ]
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _storefront_bay(bay, p, pitch, idx, label, fascia_key, *, z_base=0.15):
    """Detailed ground-floor commercial bay with clear glass, dark cavity & signage."""
    half = pitch * 0.5
    room_h = 3.88
    bay.box((0.0, 2.85, z_base + room_h * 0.5), (pitch - 0.24, 0.20, room_h), p["interior_dark"])
    bay.box((0.0, 1.55, z_base + 0.04), (pitch - 0.24, 2.65, 0.08), p["floor_slab"])
    bay.box((0.0, 0.90, z_base + room_h - 0.12), (pitch * 0.65, 0.18, 0.05), p["cove_lamp"])

    for sgn in (-1.0, 1.0):
        px = sgn * (half - 0.16)
        bay.box((px, 1.35, z_base + room_h * 0.5), (0.30, 2.90, room_h), p["granite_dark"])
        wx = sgn * (half * 0.5 + 0.40)
        ww = max(0.85, half - 1.16)
        bay.box((wx, 0.14, z_base + 0.22), (ww, 0.28, 0.44), p["granite_dark"])
        _pane(bay, wx, 0.10, z_base + 0.46, ww, 3.20, p["shop_glass"])
        bay.box((wx, 1.40, z_base + 0.45), (ww * 0.74, 0.48, 0.82), p["wood_counter"])
        _pane(bay, sgn * 0.44, 0.62, z_base + 0.04, 0.84, 2.55, p["shop_glass"])
        bay.box((sgn * 0.90, 0.35, z_base + 1.82), (0.07, 0.64, 3.64), p["uc_charcoal"])

    _pane(bay, 0.0, 0.10, z_base + 2.65, 1.74, 1.00, p["shop_glass"])
    bay.box((0.0, -0.06, z_base + 4.32), (pitch - 0.05, 0.34, 0.94), p["uc_charcoal"])
    bay.box((0.0, -0.25, z_base + 4.32), (pitch - 0.10, 0.05, 0.84), p[fascia_key])
    if label:
        bay.text_3d(
            label,
            (0.0, -0.29, z_base + 4.31),
            0.46,
            p["sign_gold" if idx % 2 else "sign_white"],
            local_yaw=0.0,
            max_width=pitch * 0.78,
            depth=0.03,
        )


def _build_ucenter_complex(root, p):
    """U-CENTER (`优盛大厦`) commercial podium, SE police kiosk & 3-bay open-crown tower.

    Matches `WDK_01_axis` upper-right & center-right:
      - Footprints stay strictly within `x in [+50.8, +84.85]` for `y in [-54.0, -14.2]`
        (and extend east to `x = +90.5` only south of `y = -54.5`), leaving BOTH Heqing Rd
        (`x <= +48.5`) and Wudaokou Station (`x >= +85.0, y >= -54.0`) 100% clear!
    """
    rng = Random(501)

    # -------------------------------------------------------------------------
    # 1. SE Corner Municipal Police/Service Kiosk (`便民警务站`, `x in [+51.6, +58.2], y in [-19.4, -14.6]`)
    #    Directly visible in `WDK_01_axis` right-center behind the intersection!
    # -------------------------------------------------------------------------
    pk = root.child((54.9, -17.0, 0.15), -0.32)  # angled toward NW intersection corner!
    pk.box((0.0, 0.0, 1.55), (5.40, 3.40, 3.05), p["interior_dark"])
    pk.box((0.0, 0.0, 0.42), (5.60, 3.60, 0.84), p["police_blue"])
    for sx in (-2.65, 0.0, 2.65):
        for sy in (-1.68, 1.68):
            pk.box((sx, sy, 1.58), (0.30, 0.26, 3.12), p["police_blue"])
    # Glazed dispatch walls facing intersection (`+Y` and `-X`)
    _pane(pk.child((0.0, 1.78, 0.0), pi), 0.0, -0.02, 0.86, 4.85, 1.82, p["shop_glass"])
    _pane(pk.child((-2.78, 0.0, 0.0), -pi * 0.5), 0.0, -0.02, 0.86, 3.05, 1.82, p["shop_glass"])
    # Overhanging dark-blue fascia with crimson-red & white band + `便民警务站` text
    pk.box((0.0, 0.0, 3.02), (6.10, 4.10, 0.58), p["police_blue"])
    pk.box((0.0, 0.0, 3.34), (6.20, 4.20, 0.10), p["sign_white"])
    pk.box((0.0, 0.0, 2.75), (6.16, 4.16, 0.10), p["police_red"])
    pk.text_3d("便民警务站", (0.0, 2.08, 3.02), 0.34, p["sign_white"], local_yaw=pi, max_width=4.2, depth=0.025)
    pk.text_3d("POLICE", (-3.08, 0.0, 3.02), 0.30, p["sign_white"], local_yaw=-pi * 0.5, max_width=2.4, depth=0.025)
    # Red/blue rooftop police beacon bar & flagpole
    pk.box((-1.4, 1.1, 3.48), (1.15, 0.28, 0.18), p["police_red"])
    pk.cylinder((-3.2, 1.8, 0.0), (-3.2, 1.8, 6.2), 0.04, p["alloy"], 8)
    pk.box((-2.85, 1.8, 5.75), (0.72, 0.03, 0.48), p["police_red"])

    # -------------------------------------------------------------------------
    # 2. Curved/Chamfered 2F Light-Grey Stone & Glass Commercial Podium (`Z = 0.15..8.75 m`)
    #    (`x in [+52.5, +84.7], y in [-52.0, -17.2]`, curving smoothly behind the police kiosk!)
    # -------------------------------------------------------------------------
    pod_h = 8.60
    # Back the ground-floor glazing away from the solid mass on the north and west.
    root.box((72.7, -36.5, 2.63), (23.8, 30.6, 4.96), p["interior_dark"])
    root.box((71.2, -35.0, 6.93), (26.8, 33.6, 3.64), p["podium_grey"])
    west = root.child((57.8, -42., 0.), -pi/2)
    for k, tone in enumerate(("uc_bronze", "sign_teal", "uc_charcoal", "sign_burgundy")):
        bay = west.child(((k-1.5)*4.75, 0, 0))
        _storefront_bay(bay, p, 4.75, k, "", tone)
        _pane(bay, 0., -.035, 5.37, 4.23, 2.98, p["uc_sky"][k])
        bay.box((0, -.56, 4.98), (4.745, 1.20, .14), p["uc_bronze"])
        for side in (-1., 1.):
            display(bay.child((side*1.59, .13, .3)), 1.22, k+int(side),
                    p["granite_dark"], p["cove_lamp"], p["wood_counter"],
                    (p["sign_burgundy"], p["sign_teal"], p["sign_gold"], p["blind_cool"]))
    # Chamfered NW corner commercial pavilion (`x in [+53.2, +68.0], y in [-36.0, -20.5]`)
    cham = root.child((60.2, -26.5, 0.15), -0.46)
    cham.box((1.02, 0.0, 2.40), (11.56, 10.8, 4.8), p["interior_dark"])
    cham.box((0.0, 0.0, 6.70), (13.6, 10.8, 3.80), p["podium_lt"])
    cham.box((0.0, 0.0, pod_h + 0.16), (14.2, 11.4, 0.30), p["cap_bright"])
    shops = cham.child((-6.82, 0, 0), -pi/2)
    shops.box((0, -.34, 4.41), (10.9, 1.02, .28), p["uc_bronze"])
    shops.box((0, -.842, 4.38), (10.53, .036, .048), p["cove_lamp"])
    shops.box((0, -.06, 8.06), (10.8, .16, .25), p["uc_charcoal"])
    for k in range(5):
        shops.box(((k-2)*2.67, -.075, 4.05), (.15, .25, 8.1), p["uc_charcoal"])
    for k in range(4):
        bay = shops.child(((k-1.5)*2.67, 0., 0.))
        _pane(bay, 0., 0., .18, 2.54, 4.08, p["shop_glass"])
        display(bay, 2.54, k, p["uc_charcoal"], p["cove_lamp"], p["wood_counter"],
                (p["sign_teal"], p["sign_gold"], p["sign_burgundy"], p["warm_sand"]))
        bay.box((0, -.035, 3.38), (2.6, .08, .07), p["alloy"])
    for c_i in range(4):
        uc = -4.8 + c_i * 3.2
        _pane(cham.child((0.0, 5.42, 0.0), pi), uc, -0.03, 0.65, 2.75, 3.25, p["shop_glass"])
        _pane(cham.child((0.0, 5.42, 0.0), pi), uc, -0.03, 4.65, 2.75, 3.10, p["uc_sky"][c_i % 4])
        _pane(cham.child((-6.82, 0.0, 0.0), -pi * 0.5), (c_i - 1.5) * 2.4, -0.03, 4.65, 2.05, 3.10, p["uc_sky"][(c_i + 1) % 4])

    # North podium retail bays (`y = -18.2, x in [+64.5, +84.5]`)
    pn = root.child((74.5, -18.2, 0.0), pi)
    for i, (nm, fk) in enumerate((("优盛数码生活", "police_blue"), ("精品咖啡烘焙", "uc_bronze"), ("五道口时尚汇", "sign_burgundy"))):
        u = (i - 1.0) * 6.5
        _storefront_bay(pn.child((u, 0.0, 0.0)), p, 6.5, i, nm, fk)
        _pane(pn, u, -0.04, 5.35, 5.8, 2.85, p["uc_sky"][i % 4])
    pn.box((0.0, -0.10, 8.75), (20.2, 0.36, 0.28), p["cap_bright"])

    # -------------------------------------------------------------------------
    # 3. U-CENTER. Approximate silhouette from WDK_01_axis, not surveyed.
    #    Calibrated in 3D perspective so:
    #      - Foreshortened North Billboard Wing (`y = -18.8, x in [+67.8, +84.7]`) recedes
    #        toward the wavy metro bridge with the tall white vertical billboard!
    #      - Wide 3-Bay West Structural-Grid Facade (`x = +70.8, y in [-52.2, -18.8]`) faces
    #        `-X` West directly toward `Main` & `Offset`, crowned by `U-CENTER / 优盛大厦`
    #        at the NW corner and the open rectangular-frame parapet crown (`镂空方框顶冠`)!
    # -------------------------------------------------------------------------
    tx0, tx1 = 70.8, 84.70
    ty0, ty1 = -52.2, -18.8  # width along Y = 33.4 m
    txm, tw = 0.5 * (tx0 + tx1), tx1 - tx0
    tym, td = 0.5 * (ty0 + ty1), ty1 - ty0   # -35.5, 33.4 m
    z_bot = 8.75
    n_fl = 7
    fl_h = 2.30
    z_eave = z_bot + n_fl * fl_h
    crown_h = 2.15

    # Recessed dark interior core & floor plates (zero coplanar glass overlap!)
    body_h = z_eave - z_bot
    root.box((txm, tym, z_bot + body_h * 0.5), (tw - 0.70, td - 0.70, body_h - 0.08), p["interior_dark"])
    # Rear South-East extension south of y = -54.5 (`x in [+68.0, +90.0], y in [-68.0, -54.5]`)
    root.box((79.0, -61.2, (z_eave+.15)*.5), (21.6, 13.2, z_eave - .15), p["uc_charcoal"])
    rear = root.child((68.2, -61.2, 0.), -pi*.5)
    for row in range(7):
        for col in range(5):
            _pane(rear, (col-2)*2.48, -.04, 5.3+row*2.75, 2.12, 2.05,
                  p["slot_dark" if col == 2 else "uc_sky"][(col*3+row)%4])
    rear.box((0, -.18, 4.52), (13.16, .42, .35), p["alloy"])
    for fl in range(n_fl):
        zf = z_bot + fl * fl_h + 0.10
        root.box((txm, tym, zf), (tw - 0.32, td - 0.32, 0.18), p["floor_slab"])

    # ---- A. Wide 3-Bay West Main Facade (`x = +70.8`, facing `-X` West toward camera, yaw = -pi/2) ----
    # Note: in `wf` (`yaw = -pi/2`), local `-X` is `+Y` North (LEFT on screen = NW corner!),
    #       local `+X` is `-Y` South (RIGHT on screen!), local `-Y` is `-X` West (OUTWARD!).
    wf = root.child((tx0, tym, 0.0), -pi * 0.5)
    # 3 major structural bays (4 window columns each) separated by 2 recessed dark-glass vertical slots!
    slot_w = 2.15
    bay_span = (td - 2.0 * slot_w) / 3.0  # 9.70 m per major bay
    bay_centers = (-bay_span - slot_w, 0.0, bay_span + slot_w)

    for b_idx, bc in enumerate(bay_centers):
        col_w = bay_span / 4.0
        # Bold bronze-charcoal outer structural frame piers of each major bay
        for s_edge in (-1.0, 1.0):
            wf.box((bc + s_edge * bay_span * 0.5, -0.10, z_bot + body_h * 0.5), (0.46, 0.34, body_h), p["uc_charcoal"])
        # Horizontal structural spandrel beams & 4 columns of sky-reflective double-pane glass
        for fl in range(n_fl):
            zf = z_bot + fl * fl_h
            wf.box((bc, -0.04, zf + 0.24), (bay_span - 0.10, 0.22, 0.46), p["uc_bronze"])
            for c_i in range(4):
                uc = bc - 0.5 * bay_span + (c_i + 0.5) * col_w
                _pane(wf, uc, 0.02, zf + 0.48, col_w - 0.16, fl_h - 0.52, p["uc_sky"][rng.randrange(4)])
                # Center thin vertical sub-mullion inside each double-window module
                wf.box((uc, -0.01, zf + 0.48 + 0.5 * (fl_h - 0.52)), (0.045, 0.06, fl_h - 0.52), p["alloy"])
                if rng.random() < 0.20:
                    _pane(wf, uc, 0.09, zf + 1.15, col_w - 0.26, fl_h - 1.22, p["blind_cool"])
        for c_i in range(1, 4):
            um = bc - 0.5 * bay_span + c_i * col_w
            wf.box((um, -0.06, z_bot + body_h * 0.5), (0.20, 0.24, body_h), p["uc_charcoal"])

        # Signature Open Rectangular-Frame Parapet Crown (`镂空方框顶冠`, Z = z_eave .. z_eave + crown_h)!
        wf.box((bc, -0.10, z_eave + 0.16), (bay_span + 0.36, 0.38, 0.32), p["uc_charcoal"])
        if b_idx == 0:
            # Leftmost (NW corner) crown bay carries solid dark signboard backing + `U-CENTER / 优盛大厦`!
            wf.box((bc, -0.06, z_eave + crown_h * 0.5), (bay_span + 0.20, 0.30, crown_h), p["uc_charcoal"])
            wf.box((bc, -0.11, z_eave + crown_h - 0.14), (bay_span + 0.36, 0.38, 0.28), p["uc_bronze"])
            wf.text_3d("U-CENTER", (bc - 0.4, -0.24, z_eave + 1.44), 0.62, p["sign_white"], local_yaw=0.0, max_width=7.6, depth=0.05)
            wf.text_3d("优盛大厦", (bc - 0.4, -0.24, z_eave + 0.68), 0.64, p["sign_white"], local_yaw=0.0, max_width=7.2, depth=0.05)
        else:
            # Open sky-through rectangular portal frames on Bays 2 & 3 (`WDK_01_axis` top-right signature!)
            wf.box((bc, -0.10, z_eave + crown_h - 0.15), (bay_span + 0.36, 0.38, 0.30), p["uc_charcoal"])
            for p_sub in (-0.5, 0.0, 0.5):
                wf.box((bc + p_sub * (bay_span - 0.36), -0.10, z_eave + crown_h * 0.5), (0.44, 0.36, crown_h), p["uc_charcoal"])

    # 2 Recessed Dark-Glass Vertical Hyphen Slots separating the 3 major bays
    for s_pos in (-0.5 * (bay_span + slot_w), 0.5 * (bay_span + slot_w)):
        for fl in range(n_fl):
            zf = z_bot + fl * fl_h
            _pane(wf, s_pos, 0.22, zf + 0.22, slot_w - 0.10, fl_h - 0.26, p["slot_dark"][fl % 4])
            wf.box((s_pos, 0.18, zf + 0.11), (slot_w, 0.14, 0.22), p["uc_charcoal"])

    # ---- B. Foreshortened North Facade (`y = -18.8`, facing `+Y` North onto Chengfu Rd, yaw = pi) ----
    # Carries the tall white-framed vertical commercial billboard seen on U-CENTER's left flank!
    nf = root.child((txm, ty1, 0.0), pi)
    n_cols_n = 6
    col_wn = tw / n_cols_n
    for fl in range(n_fl):
        zf = z_bot + fl * fl_h
        nf.box((0.0, -0.04, zf + 0.24), (tw, 0.22, 0.46), p["uc_bronze"])
        for c_i in range(n_cols_n):
            uc = (c_i + 0.5) * col_wn - 0.5 * tw
            _pane(nf, uc, 0.02, zf + 0.48, col_wn - 0.18, fl_h - 0.52, p["uc_sky"][(c_i + fl) % 4])
    for c_i in range(n_cols_n + 1):
        nf.box((-0.5 * tw + c_i * col_wn, -0.06, z_bot + body_h * 0.5), (0.24, 0.24, body_h), p["uc_charcoal"])
    # Open rectangular-frame crown return along North facade
    nf.box((0.0, -0.10, z_eave + 0.16), (tw + 0.20, 0.36, 0.30), p["uc_charcoal"])
    nf.box((0.0, -0.10, z_eave + crown_h - 0.15), (tw + 0.20, 0.36, 0.30), p["uc_charcoal"])
    for c_i in (-0.48, 0.0, 0.48):
        nf.box((c_i * tw, -0.10, z_eave + crown_h * 0.5), (0.44, 0.34, crown_h), p["uc_charcoal"])

    # Vertical white-framed billboard within the revised roofline.
    bb_u, bb_w, bb_z, bb_h = 1.6, 8.6, 17.1, 12.4
    nf.box((bb_u, -0.22, bb_z), (bb_w + 0.55, 0.18, bb_h + 0.55), p["cap_bright"])
    nf.box((bb_u, -0.33, bb_z), (bb_w, 0.06, bb_h), p["billboard_bg"])
    nf.box((bb_u, -0.37, bb_z - 3.2), (bb_w * 0.78, 0.04, 4.2), p["billboard_accent"])
    nf.text_3d("U-CENTER", (bb_u, -0.38, bb_z + 4.6), 0.85, p["uc_charcoal"], local_yaw=0.0, max_width=7.2, depth=0.04)

    # East & South back walls closing the tower mass watertightly
    ef = root.child((tx1, tym, 0.0), pi * 0.5)
    ef.box((0.0, 0.08, z_bot + body_h * 0.5), (td, 0.22, body_h), p["uc_charcoal"])
    sf = root.child((txm, ty0, 0.0), 0.0)
    sf.box((0.0, 0.08, z_bot + body_h * 0.5), (tw, 0.22, body_h), p["uc_charcoal"])


def _midrise_box(root, p, xc, yc, w, d, floors, wall_key, glass_key, *, base=0.15, step=3.15, seed=0):
    """Clean background residential or commercial slab with recessed dark core & windows."""
    rng = Random(seed)
    h = floors * step
    blk = root.child((xc, yc, base))
    blk.box((0.0, 0.0, h * 0.5), (max(2.0, w - 0.56), max(2.0, d - 0.56), h - 0.08), p["interior_dark"])
    sides = ((0.0, -d * 0.5, w), (w * 0.5, 0.0, d), (0.0, d * 0.5, w), (-w * 0.5, 0.0, d))
    for f_i, (dx, dy, sp) in enumerate(sides):
        sd = blk.child((dx, dy, 0.0), f_i * pi * 0.5)
        nc = max(3, round(sp / 3.5))
        md = sp / nc
        win_w = md * 0.58
        pw = md - win_w
        for fl in range(floors):
            zf = fl * step
            sd.box((0.0, 0.08, zf + 0.42), (sp, 0.20, 0.84), p[wall_key])
            sd.box((0.0, 0.08, zf + step - 0.28), (sp, 0.20, 0.56), p[wall_key])
            for c_i in range(nc):
                uc = (c_i + 0.5) * md - 0.5 * sp
                _pane(sd, uc, 0.15, zf + 0.84, win_w - 0.03, step - 1.40, p[glass_key][rng.randrange(4)])
        for c_i in range(nc + 1):
            px = -0.5 * sp + (pw * 0.25 if c_i == 0 else (sp - pw * 0.25 if c_i == nc else c_i * md))
            sd.box((px, 0.09, h * 0.5), (pw * 0.5 if c_i in (0, nc) else pw, 0.18, h - 0.02), p[wall_key])
    blk.box((0.0, 0.0, h + 0.16), (w + 0.30, d + 0.30, 0.30), p["podium_lt"])
    blk.box((0.05 * w, -0.05 * d, h + 1.05), (w * 0.42, d * 0.42, 1.50), p["res_grey"])


def _build_east_and_southwest_context(root, p):
    """Far-right pale twin-wing residential tower, post-bridge east blocks & SW approach walls."""
    # 1. Far-Right 13F Pale Off-White Twin-Wing Residential Tower (`WDK_01_axis` 86%..96% X!)
    _midrise_box(root, p, 128.0, -88.0, 18.0, 22.0, 13, "res_offwhite", "res_win", step=3.05, seed=601)
    _midrise_box(root, p, 146.2, -91.0, 18.0, 22.0, 13, "res_offwhite", "res_win", step=3.05, seed=602)
    # Grey 8F mid-rise block standing in front of the pale residential tower (`WDK_01_axis` far-right!)
    _midrise_box(root, p, 126.0, -64.0, 15.0, 16.0, 8, "res_grey", "slot_dark", step=3.15, seed=603)
    _midrise_box(root, p, 156.0, -96.0, 22.0, 15.0, 11, "warm_sand", "res_win", step=3.10, seed=604)

    # 2. Post-Bridge Chengfu Road South Commercial Frontage (`x in [+119.0, +200.0], y in [-43.0, -15.0]`)
    #    Visible through the station underpass & framing eastern road horizon!
    _midrise_box(root, p, 136.0, -28.0, 32.0, 24.0, 5, "podium_lt", "uc_sky", step=3.65, seed=611)
    _midrise_box(root, p, 178.0, -29.0, 40.0, 26.0, 7, "warm_sand", "res_win", step=3.60, seed=612)

    # 3. South-West Chengfu Road & Heqing Road Approach Street Walls
    #    (`x in [-82.0, +12.5], y in [-50.0, -14.5]` — clear of Heqing Rd `x >= +13.5`!)
    sw_podium = root.child((-34.5, -14.8, 0.0), pi)
    sw_span = 93.0  # x in [-81.0, +12.0]
    root.box((-34.5, -31.5, 5.15), (sw_span, 30.0, 10.0), p["warm_sand"])
    n_sw = 12
    sw_pitch = sw_span / n_sw
    sw_names = (
        "五道口购物汇", "精品眼镜", "环球美食", "连锁便利", "数码体验", "咖啡烘焙",
        "书店文创", "外语培训", "药妆生活", "通讯营业", "轻食茶饮", "银行支行",
    )
    for i, nm in enumerate(sw_names):
        u = (i + 0.5) * sw_pitch - 0.5 * sw_span
        fk = ("police_blue", "sign_burgundy", "uc_charcoal", "sign_teal")[i % 4]
        _storefront_bay(sw_podium.child((u, 0.0, 0.0)), p, sw_pitch, i, nm, fk)
        _pane(sw_podium, u, -0.04, 5.35, sw_pitch * 0.78, 3.10, p["uc_sky"][i % 4])
    sw_podium.box((0.0, -0.10, 9.95), (sw_span + 0.4, 0.36, 0.30), p["podium_lt"])

    _midrise_box(root, p, -12.0, -32.0, 42.0, 26.0, 5, "podium_lt", "res_win", base=10.15, step=3.55, seed=621)
    _midrise_box(root, p, -60.0, -33.0, 38.0, 26.0, 6, "warm_sand", "uc_sky", base=10.15, step=3.55, seed=622)

    # Heqing Road east-side southern block (`x in [+50.5, +64.0], y in [-84.0, -55.0]`, clear of [+13.5,+48.5]!)
    _midrise_box(root, p, 57.2, -69.5, 13.0, 27.0, 6, "podium_grey", "res_win", step=3.45, seed=623)


def build_blocks(ir, root):
    """Assemble Wudaokou south-side U-CENTER complex, police kiosk & avenue frontages."""
    p = _palette(ir)
    _build_ucenter_complex(root, p)
    _build_east_and_southwest_context(root, p)
