"""Shangdi East 2nd Road west residential-retail street wall & east low rail corridor.

Authored in the rotated local metric frame (`origin = (-12205.6, 13423.0, 0.0)`,
`rotation_deg = 16.42`):
  +Y = NNW (`heading 343.58°` along Shangdi East 2nd Road toward Jingxin Bridge)
  +X = ENE (right side toward Line 13 Shangdi Station Exit A & rail corridor)
  -X = WSW (left side toward Shangdi Jiayuan & IT Park blocks)
  +Z = Up (`Z = +0.15 m` sidewalk/apron datum)

Strict spatial & sightline exclusions honored:
  1. Shangdi East 2nd Road & curbside scooter hub (`x in [-13.5, +10.5]`) kept 100%
     clear across the road continuation. Background buildings stand off the road.
  2. Line 13 Shangdi Station & Exit A plot (`x in [+7.8, +42.5], y in [-42.5, +56.5]`)
     left completely open for `landmark.py`.
  3. Telecom monopole & Jingxin cable-stayed bridge zone (`x in [+8.0, +68.5]`,
     `y in [+125.0, +256.0]`) left completely open, and all east rail enclosures in
     `y in [+57.5, +122.0]` are strictly capped at `Z <= 5.15 m` so the distant pylon
     and stay cables tower unobstructed above the winter tree crowns.
"""

from math import pi
from random import Random

from beijing_assets import storefront


def _palette(ir):
    def make(name, color, kind="plain", rough=0.64, metal=0.0, emit=0.0):
        return ir.mat(
            "SD_B_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Shangdi Jiayuan residential white/cool-grey & IT park stones
        "jiayuan_white": make("jiayuan_white", "#dfded7", rough=0.62),
        "jiayuan_grey": make("jiayuan_grey", "#9a9fa4", rough=0.68),
        "it_silver": make("it_silver", "#b6bcc1", "metal", 0.35, 0.45),
        "it_beige": make("it_beige", "#cbc0ab", rough=0.69),
        "horizon_cream": make("horizon_cream", "#dcd4c4", rough=0.70),
        "podium_terra": make("podium_terra", "#7e5548", rough=0.72),
        "granite_dark": make("granite_dark", "#484b50", rough=0.74),
        "granite_pad": make("granite_pad", "#989994", rough=0.76),
        # East rail corridor cabins, acoustic wall & track ballast
        "cabin_white": make("cabin_white", "#e3e4df", rough=0.56),
        "acoustic_grey": make("acoustic_grey", "#a8acad", rough=0.70),
        "ballast_stone": make("ballast_stone", "#686763", rough=0.88),
        "sleeper_conc": make("sleeper_conc", "#8a8984", rough=0.80),
        "rail_steel": make("rail_steel", "#5c6066", "metal", 0.38, 0.72),
        # Interior backing cavities, slabs & blinds (zero coplanar glass overlap)
        "interior_dark": make("interior_dark", "#20252c", rough=0.84),
        "floor_slab": make("floor_slab", "#3a3f47", rough=0.75),
        "wood_counter": make("wood_counter", "#785a42", rough=0.62),
        "blind_linen": make("blind_linen", "#b2aca0", rough=0.78),
        # Metals & commercial signage matching SD_04 minimap POIs
        "alloy": make("alloy", "#a4a9ad", "metal", 0.33, 0.64),
        "iron_dark": make("iron_dark", "#33373d", "metal", 0.43, 0.48),
        "sign_driving": make("sign_driving", "#186b7a", "paint", 0.36, 0.10),
        "sign_pharm": make("sign_pharm", "#1e6e43", "paint", 0.37, 0.08),
        "sign_noodle": make("sign_noodle", "#a62924", "paint", 0.36, 0.08),
        "sign_navy": make("sign_navy", "#1d3f68", "paint", 0.36, 0.12),
        "sign_white": make("sign_white", "#eceae2", "plain", 0.33, 0.0, emit=0.26),
        "sign_gold": make("sign_gold", "#e8be5e", "metal", 0.30, 0.50, emit=0.16),
        "cove_lamp": make("cove_lamp", "#f6e3b6", "plain", 0.34, 0.0, emit=0.88),
        # Glazing
        "shop_glass": make("shop_glass", "#8cb0b8", "glass", 0.10, 0.06),
    }
    for key, tones in (
        ("podium_teal", ("#2f525c", "#38606b", "#335863", "#294952")),
        ("res_win", ("#394752", "#435360", "#495966", "#33404a")),
        ("it_blue", ("#4d6b80", "#5b7a90", "#537287", "#466276")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.14 + 0.018 * i, 0.35)
            for i, c in enumerate(tones)
        ]
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _storefront_bay(bay, p, pitch, idx, label, fascia_key, *, z_base=0.15):
    """1F neighborhood retail bay with clear shop_glass, recessed dark room & signage."""
    half = pitch * 0.5
    room_h = 3.84
    bay.box((0.0, 2.75, z_base + room_h * 0.5), (pitch - 0.24, 0.20, room_h), p["interior_dark"])
    bay.box((0.0, 1.48, z_base + 0.04), (pitch - 0.24, 2.55, 0.08), p["floor_slab"])
    bay.box((0.0, 0.86, z_base + room_h - 0.12), (pitch * 0.64, 0.18, 0.05), p["cove_lamp"])

    for sgn in (-1.0, 1.0):
        px = sgn * (half - 0.16)
        bay.box((px, 1.30, z_base + room_h * 0.5), (0.30, 2.80, room_h), p["podium_terra"])
        wx = sgn * (half * 0.5 + 0.38)
        ww = max(0.84, half - 1.12)
        bay.box((wx, 0.14, z_base + 0.22), (ww, 0.28, 0.44), p["granite_dark"])
        _pane(bay, wx, 0.10, z_base + 0.46, ww, 3.14, p["shop_glass"])
        storefront.display(bay.child((wx,.19,z_base+.09)),ww,2*idx+int(sgn>0),
                           p["iron_dark"],p["cove_lamp"],p["wood_counter"],
                           (p["sign_navy"],p["it_beige"],p["sign_noodle"],
                            p["sign_pharm"],p["blind_linen"]))
        for edge in (-1,1):
            bay.box((wx+edge*(ww*.5-.07),.12,z_base+2.01),(.062,.133,3.16),p["alloy"])
        _pane(bay, sgn * 0.43, 0.58, z_base + 0.04, 0.82, 2.50, p["shop_glass"])
        bay.cylinder((sgn*.115,.50,z_base+.86),(sgn*.115,.50,z_base+1.42),
                     .019,p["alloy"],7)
        for level in (.89,1.39):
            bay.box((sgn*.115,.54,z_base+level),(.029,.09,.029),p["alloy"])
        bay.box((sgn * 0.86, 0.33, z_base + 1.78), (0.07, 0.60, 3.56), p["iron_dark"])

    _pane(bay, 0.0, 0.10, z_base + 2.60, 1.68, 0.96, p["shop_glass"])
    bay.box((0.0, -0.06, z_base + 4.25), (pitch - 0.05, 0.32, 0.90), p["iron_dark"])
    bay.box((0.0, -0.24, z_base + 4.25), (pitch - 0.10, 0.05, 0.80), p[fascia_key])
    if label:
        bay.text_3d(
            label,
            (0.0, -0.28, z_base + 4.24),
            0.45,
            p["sign_gold" if fascia_key == "sign_noodle" else "sign_white"],
            local_yaw=0.0,
            max_width=pitch * 0.80,
            depth=0.03,
        )


def _apartment_or_office_slab(
    root,
    p,
    xc,
    yc,
    w,
    d,
    floors,
    wall_key,
    glass_key,
    *,
    base=0.15,
    step=3.18,
    curtain_wall=False,
    balconies=False,
    seed=0,
):
    """Articulated residential balcony slab or IT office block with recessed dark core."""
    rng = Random(seed)
    h = floors * step
    blk = root.child((xc, yc, base))
    blk.box((0.0, 0.0, h * 0.5), (max(2.0, w - 0.60), max(2.0, d - 0.60), h - 0.08), p["interior_dark"])
    for fl in range(0, floors, 2):
        blk.box((0.0, 0.0, fl * step + 0.12), (max(2.2, w - 0.30), max(2.2, d - 0.30), 0.20), p["floor_slab"])

    sides = ((0.0, -d * 0.5, w), (w * 0.5, 0.0, d), (0.0, d * 0.5, w), (-w * 0.5, 0.0, d))
    for f_i, (dx, dy, sp) in enumerate(sides):
        sd = blk.child((dx, dy, 0.0), f_i * pi * 0.5)
        nc = max(3, round(sp / (2.4 if curtain_wall else 3.8)))
        md = sp / nc
        for fl in range(floors):
            zf = fl * step
            if curtain_wall:
                sd.box((0.0, 0.04, zf + 0.38), (sp - 0.02, 0.14, 0.76), p["iron_dark"])
                sd.box((0.0, -0.05, zf + 0.74), (sp, 0.14, 0.12), p["alloy"])
                for c_i in range(nc):
                    uc = (c_i + 0.5) * md - 0.5 * sp
                    _pane(sd, uc, 0.0, zf + 0.80, md - 0.07, step - 0.84, p[glass_key][(c_i + fl) % 4])
            else:
                sd.box((0.0, 0.08, zf + 0.42), (sp, 0.20, 0.84), p[wall_key])
                sd.box((0.0, 0.08, zf + step - 0.26), (sp, 0.20, 0.52), p[wall_key])
                for c_i in range(nc):
                    uc = (c_i + 0.5) * md - 0.5 * sp
                    if balconies and (c_i % 2 == 1) and (f_i in (1, 3)):
                        # Projecting enclosed glass balcony bay (`SD_04_axis` upper-left signature!)
                        sd.box((uc, -0.22, zf + 0.44), (md * 0.72, 0.48, 0.86), p["jiayuan_grey"])
                        _pane(sd, uc, -0.45, zf + 0.88, md * 0.68, step - 0.96, p[glass_key][(c_i + fl) % 4])
                        sd.box((uc, -0.24, zf + step - 0.05), (md * 0.76, 0.52, 0.10), p[wall_key])
                    else:
                        _pane(sd, uc, 0.15, zf + 0.84, md * 0.60, step - 1.36, p[glass_key][rng.randrange(4)])
                        if rng.random() < 0.20:
                            _pane(sd, uc, 0.21, zf + 1.50, md * 0.54, step - 2.05, p["blind_linen"])
        if curtain_wall:
            for c_i in range(nc + 1):
                sd.box((-0.5 * sp + c_i * md, -0.05, h * 0.5), (0.07, 0.16, h), p["alloy"])
        else:
            pw = md * 0.40
            for c_i in range(nc + 1):
                px = -0.5 * sp + (pw * 0.25 if c_i == 0 else (sp - pw * 0.25 if c_i == nc else c_i * md))
                sd.box((px, 0.09, h * 0.5), (pw * 0.5 if c_i in (0, nc) else pw, 0.18, h - 0.02), p[wall_key])
            # Cool-grey corner pilasters on Shangdi Jiayuan apartment slabs
            for sgn in (-1.0, 1.0):
                sd.box((sgn * (0.5 * sp - 0.42), -0.03, h * 0.5), (0.84, 0.16, h), p["jiayuan_grey"])

    blk.box((0.0, 0.0, h + 0.18), (w + 0.36, d + 0.36, 0.34), p["jiayuan_white" if not curtain_wall else "alloy"])
    blk.box((0.05 * w, -0.05 * d, h + 1.15), (w * 0.44, d * 0.42, 1.65), p["jiayuan_grey"])


def _build_west_shangdi_frontage(root, p):
    """West side (`x <= -13.8`): Shangdi Jiayuan podium/apartments, IT Park & far horizon."""
    # Continuous west urban ground apron (`x in [-61.0, -13.6], y in [-68.0, +235.0]`)
    root.box((-37.3, 83.5, 0.075), (47.4, 303.0, 0.15), p["granite_pad"])

    # -------------------------------------------------------------------------
    # 1. Foreground/Midground Shangdi Jiayuan (`上地佳园`) 1F-2F Commercial Podium
    #    (`x in [-44.0, -14.2], y in [-44.0, +76.0], Z = 0.15..9.05 m`, `SD_04_axis` left!)
    # -------------------------------------------------------------------------
    pod_y0, pod_y1 = -44.0, 76.0
    pod_ym, pod_span = 0.5 * (pod_y0 + pod_y1), pod_y1 - pod_y0  # +16.0, 120.0 m
    pod_h = 8.90
    root.box((-30.55, pod_ym, 0.15 + pod_h * 0.5), (26.5, pod_span, pod_h), p["podium_terra"])
    root.box((-15.8, pod_ym, 6.75), (2.8, pod_span - 0.5, 4.10), p["interior_dark"])

    # East-facing commercial street wall (`x = -14.25`, facing `+X` East toward road, yaw = +pi/2)
    # Note: in `wf` (`yaw = +pi/2`), local `+X` advances along `+Y` (North), local `-Y` faces `+X` (East)!
    wf = root.child((-14.25, pod_ym, 0.0), pi * 0.5)
    shops = (
        ("社区便利超市", "sign_navy"),
        ("图文快印设计", "iron_dark"),
        ("百康大药房", "sign_pharm"),
        ("生鲜果蔬汇", "sign_pharm"),
        ("海淀驾校报名中心", "sign_driving"),
        ("链家房产服务", "sign_pharm"),
        ("山西刀削面馆", "sign_noodle"),
        ("老北京家常菜", "sign_noodle"),
        ("快客24H便利", "sign_driving"),
        ("精品咖啡烘焙", "podium_terra"),
        ("通讯数码体验", "sign_navy"),
        ("麦当劳甜品站", "sign_noodle"),
        ("视光配镜中心", "iron_dark"),
        ("干洗便民服务", "sign_driving"),
    )
    pitch = pod_span / len(shops)  # ~8.57 m
    for i, (nm, fk) in enumerate(shops):
        u = (i + 0.5) * pitch - 0.5 * pod_span
        _storefront_bay(wf.child((u, 0.0, 0.0)), p, pitch, i, nm, fk)
        # 2F dark blue-teal commercial glass ribbon (`Z = 5.15..8.55 m`, visible in `SD_04_axis` left!)
        for k in range(4):
            x = u+(k-1.5)*pitch*.25
            _pane(wf, x, -0.02, 5.20, pitch * .246, 3.25, p["podium_teal"][(i*7+k//2)%4])
            wf.box((x+.125*pitch,-.045,6.82),(.059,.10,3.32),p["iron_dark"])
            if (i+k)%5==1:
                wf.box((x,.09,7.88),(.236*pitch,.026,1.12),p["blind_linen"])
        wf.box((u,-.065,7.79),(pitch,.139,.072),p["alloy"])
        wf.box((u,-.14,4.99),(pitch,.66,.106),p["granite_dark"])
        wf.box((u - 0.5 * pitch, -0.06, 6.82), (0.14, 0.20, 3.35), p["alloy"])
    wf.box((0.0, -0.14, 8.85), (pod_span + 0.4, 0.44, 0.36), p["jiayuan_white"])

    # Three staggered 8-to-11-story Shangdi Jiayuan off-white & cool-grey apartment slabs above podium!
    _apartment_or_office_slab(
        root, p, -32.0, -18.0, 22.0, 38.0, 9, "jiayuan_white", "res_win", base=9.05, balconies=True, seed=901
    )
    _apartment_or_office_slab(
        root, p, -31.0, 36.0, 22.0, 46.0, 10, "jiayuan_white", "res_win", base=9.05, balconies=True, seed=902
    )
    _apartment_or_office_slab(
        root, p, -50.0, 12.0, 18.0, 48.0, 11, "jiayuan_white", "res_win", base=0.15, balconies=True, seed=903
    )

    # -------------------------------------------------------------------------
    # 2. North-West Shangdi IT Park Office Blocks (`y in [+86.0, +220.0], x in [-54.0, -15.5]`)
    # -------------------------------------------------------------------------
    _apartment_or_office_slab(
        root, p, -32.0, 106.0, 30.0, 36.0, 8, "it_silver", "it_blue", curtain_wall=True, step=3.55, seed=911
    )
    _apartment_or_office_slab(
        root, p, -33.0, 152.0, 30.0, 38.0, 7, "it_beige", "it_blue", curtain_wall=False, step=3.50, seed=912
    )
    _apartment_or_office_slab(
        root, p, -34.0, 198.0, 30.0, 36.0, 6, "jiayuan_white", "res_win", curtain_wall=False, step=3.40, seed=913
    )

    # Keep the northern shop block west of the road. The old second slab
    # crossed the centreline and closed the view straight through the carriageway.
    _apartment_or_office_slab(
        root, p, -26.0, 243., 20., 16., 5, "horizon_cream", "res_win", base=0.142, step=2.95, seed=915
    )


def _build_east_rail_corridor_and_south_annex(root, p):
    """East low railway corridor enclosures (`Z <= 5.15 m`!) & south station ancillary block."""
    # -------------------------------------------------------------------------
    # 1. North of Shangdi Station (`x in [+11.6, +42.0], y in [+57.5, +122.0], Z <= 5.15 m!`)
    #    Preserves 100% clear sky sightline to telecom mast (+11.8,+134) & bridge (+28.5,+218)!
    # -------------------------------------------------------------------------
    ry0, ry1 = 57.5, 122.0
    rym, rlen = 0.5 * (ry0 + ry1), ry1 - ry0  # +89.75, 64.5 m
    root.box((26.5, rym, 0.075), (30.5, rlen, 0.15), p["granite_pad"])

    # Four Sunlit White Prefabricated Metro/Railway Service Cabins (`SD_04_axis` & `SD_detail_01`!)
    for cy_c, clen, ch_c in ((63.5, 7.6, 3.65), (76.5, 9.2, 3.80), (93.0, 8.4, 3.60), (109.5, 7.8, 3.55)):
        root.box((13.9, cy_c, 0.15 + ch_c * 0.5), (4.10, clen, ch_c), p["cabin_white"])
        root.box((13.9, cy_c, 0.15 + ch_c + 0.10), (4.34, clen + 0.24, 0.20), p["acoustic_grey"])
        # West service door & louver window facing road (`x = +11.84`)
        cb_w = root.child((11.84, cy_c, 0.0), -pi * 0.5)
        _pane(cb_w, -1.2, -0.02, 1.35, 1.65, 1.25, p["res_win"][1])
        cb_w.box((1.5, -0.02, 1.25), (0.95, 0.05, 2.15), p["iron_dark"])

    # Continuous Light-Grey Precast Acoustic Railway Boundary Wall (`x = +16.8, Z = 0.15..3.55 m`)
    root.box((16.8, rym, 1.75), (0.28, rlen, 3.20), p["acoustic_grey"])
    root.box((16.65, rym, 3.45), (0.52, rlen, 0.22), p["jiayuan_grey"])
    n_posts = int(rlen / 3.2)
    for k in range(n_posts + 1):
        yp = ry0 + k * (rlen / n_posts)
        root.box((16.8, yp, 1.82), (0.38, 0.16, 3.36), p["iron_dark"])

    # Line 13 / Jingbao Ground Railway Ballast Track Bed, Twin Tracks & Low Catenary Portals (`Z <= 5.10 m!`)
    root.box((27.5, rym, 0.32), (16.5, rlen, 0.34), p["ballast_stone"])
    for tx_r in (23.5, 31.5):
        for r_off in (-0.72, 0.72):
            root.box((tx_r + r_off, rym, 0.56), (0.09, rlen, 0.14), p["rail_steel"])
        n_sl = int(rlen / 0.85)
        for s_i in range(n_sl):
            ys = ry0 + 0.42 + s_i * 0.85
            root.box((tx_r, ys, 0.48), (2.35, 0.24, 0.10), p["sleeper_conc"])

    # Low Steel Catenary Portal Frames (`Z = 0.15..5.08 m`, strictly `<= 5.15 m`!)
    for py_cat in (62.0, 80.0, 98.0, 116.0):
        for px_cat in (20.2, 34.8):
            root.box((px_cat, py_cat, 2.60), (0.26, 0.26, 4.90), p["alloy"])
        root.box((27.5, py_cat, 4.96), (15.0, 0.22, 0.24), p["alloy"])

    # -------------------------------------------------------------------------
    # 2. South of Shangdi Station (`x in [+13.8, +39.0], y in [-69.5, -43.8]`, clear of `> -42.5`!)
    #    3F Silver-Grey Station Ancillary Traction-Power Building behind camera
    # -------------------------------------------------------------------------
    root.box((26.4, -56.6, 0.075), (27.0, 26.5, 0.15), p["granite_pad"])
    _apartment_or_office_slab(
        root, p, 26.4, -56.6, 24.0, 24.5, 3, "it_silver", "res_win", curtain_wall=False, step=3.30, seed=925
    )


def build_blocks(ir, root):
    """Assemble Shangdi East 2nd Rd west commercial-residential blocks & east low rail corridor."""
    p = _palette(ir)
    _build_west_shangdi_frontage(root, p)
    _build_east_rail_corridor_and_south_annex(root, p)
