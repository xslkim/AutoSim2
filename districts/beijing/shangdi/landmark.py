"""Shangdi Line 13 Metro Station, Exit A black arched glass canopy & Jingxin G7 cable-stayed bridge (A08).

Shared rotated coordinate contract (`origin = (-12205.6, 13423.0, 0.0)`, `rotation_deg = 16.42`):
  +Y = heading 343.58 deg NNW up Shangdi East 2nd Rd (`SD_04_axis`),
  +X = ENE right toward Shangdi Station & Exit A (`SD_04_facade`),
  -X = WSW left toward carriageway.
  All local geometry stays strictly inside x in [+7.8, +68.0], y in [-42.0, +255.0],
  with station zone in x in [+7.8, +42.0], y in [-41.0, +52.0] and mast/bridge in y in [+126.0, +254.5].
"""

from math import asin, cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import winter_street_tree


def _winter_border(root, mats):
    """Tufted amber grasses among the low evergreen leaves in the station planter."""
    rng = Random(1304)
    root.box((10.15,-13.6,.901),(.67,40.56,.026),mats["soil"])
    verts, faces, tones = [], [], []
    for i in range(98):
        x = rng.uniform(9.96,10.32)
        y = -33.62+i*.411+rng.uniform(-.08,.08)
        h = rng.uniform(.42,.85)
        for j in range(36):
            a = j*2.4+rng.random()*.42
            u,v = cos(a),sin(a)
            lean = rng.uniform(.12,.52)
            w = rng.uniform(.012,.039)
            z = h*rng.uniform(.61,1.11)
            k = len(verts)
            for advance, width, height in ((.1,-w,0),(.1,w,0),(.54,-w,.76),(.54,w,.76),
                                           (.83,-w*.56,1.),(.83,w*.56,1.),(1.,0.,rng.uniform(.71,1.15))):
                verts.append((x+u*advance*lean-v*width,y+v*advance*lean+u*width,.91+height*z))
            faces.extend(((k,k+2,k+3,k+1),(k+2,k+4,k+5,k+3),(k+4,k+6,k+5)))
            leaf = rng.choice(("winter_shrub","winter_shrub","dry","moss","reed"))
            tones.extend((mats["moss"],mats[leaf],mats["dry" if j%6==2 else leaf]))
    root.mesh(verts,faces,tones)


def _build_exit_a_canopy(root, mats):
    """Exit A black-framed barrel-arched polycarbonate/glass canopy, sign box & security fence."""
    x0, x1 = 8.12, 14.68
    xc = 0.5 * (x0 + x1)          # 11.40 m
    half_w = 0.5 * (x1 - x0)      # 3.28 m
    y0, y1 = 9.20, 25.00
    z_eave = 3.16
    rise = 1.47

    # Exact circular segmental barrel-vault geometry across x in [8.12, 14.68]
    rad = (half_w * half_w + rise * rise) / (2.0 * rise)
    zc = z_eave - (rad - rise)
    alpha = asin(min(0.999, half_w / rad))

    # Concrete sidewalk apron under Exit A & north security kiosk (Z_top = +0.16m)
    root.box((11.6, 19.5, 0.06), (7.4, 22.8, 0.20), mats["plaza_stone"])

    # 6 pairs of matte charcoal-black structural steel H-columns & horizontal eave portal beams
    n_bays = 6
    dy_b = (y1 - y0) / n_bays
    rib_ys = [y0 + i * dy_b for i in range(n_bays + 1)]
    for yr in rib_ys:
        for xp in (x0 + 0.14, x1 - 0.14):
            root.box((xp, yr, 1.65), (0.20, 0.20, 3.00), mats["black_steel"])
            root.box((xp, yr, 0.22), (0.30, 0.30, 0.14), mats["conc_dark"])
        # Transverse tie-beam across springline on end & alternate bays
        if yr in (rib_ys[0], rib_ys[-2], rib_ys[-1]):
            root.beam((x0 + 0.1, yr, z_eave - 0.04), (x1 - 0.1, yr, z_eave - 0.04), 0.14, 0.16, mats["black_steel"])
    for xp_b in (x0 + 0.12, x1 - 0.12):
        root.box((xp_b, 0.5 * (y0 + y1), z_eave - 0.02), (0.24, y1 - y0 + 0.24, 0.22), mats["black_steel"])

    # 20-segment curved black steel arch ribs + longitudinal purlins + warm-amber translucent vault!
    n_arc = 20
    # Longitudinal purlins running full length y0..y1 (visible through open NW structural bay!)
    for p_ang in (-0.75, -0.38, 0.0, 0.38, 0.75):
        th_p = alpha * p_ang
        px = xc + rad * sin(th_p)
        pz = zc + rad * cos(th_p) - 0.03
        root.beam((px, y0, pz), (px, y1, pz), 0.075, 0.085, mats["black_steel"])

    # Curved black transverse arch ribs at all 7 bay stations
    for yr in rib_ys:
        pts_rib = [
            (xc + (rad + 0.035) * sin(alpha * (-1.0 + 2.0 * k / n_arc)), yr, zc + (rad + 0.035) * cos(alpha * (-1.0 + 2.0 * k / n_arc)))
            for k in range(n_arc + 1)
        ]
        for a, b in zip(pts_rib, pts_rib[1:]):
            root.beam(a, b, 0.15, 0.13, mats["black_steel"])

    # Open the penultimate approach bay, retaining the independent end arch.
    for b_i in range(n_bays):
        ya = rib_ys[b_i] + 0.05
        yb = rib_ys[b_i + 1] - 0.05
        for k in range(n_arc):
            if b_i == n_bays - 2 and k <= 9:
                continue
            th0 = alpha * (-1.0 + 2.0 * k / n_arc)
            th1 = alpha * (-1.0 + 2.0 * (k + 1) / n_arc)
            x_a, z_a = xc + rad * sin(th0), zc + rad * cos(th0)
            x_b, z_b = xc + rad * sin(th1), zc + rad * cos(th1)
            tint = "canopy_weather" if (b_i*13+k//4)%5 == 2 else "canopy_amber"
            root.quad((x_a, ya, z_a + 0.02), (x_b, ya, z_b + 0.02), (x_b, yb, z_b + 0.02), (x_a, yb, z_a + 0.02), mats[tint])
            if k%4 == 0:
                root.box((x_a,(ya+yb)/2,z_a+.04),(.034,yb-ya,.045),mats["canopy_underside"])
    # The exposed portion of the end rib is deeper than the intermediate ribs.
    for y in (rib_ys[-1],rib_ys[-2]):
        edge = [(xc+rad*sin(alpha*(k/10-1)),y,zc+rad*cos(alpha*(k/10-1))) for k in range(21)]
        for p,q in zip(edge,edge[1:]):
            root.beam(p,q,.20,.204,mats["black_steel"])
    # Short knee braces, post plates and a thin drip edge round the shell.
    for x,side in ((x0+.14,1),(x1-.14,-1)):
        for y in rib_ys:
            root.beam((x,y,2.51),(x+side*.71,y,3.92),.079,.105,mats["black_steel"])
            root.box((x,y,.296),(.255,.254,.032),mats["alu_silver"])
        root.box((x-side*.109,(y0+y1)/2,3.25),(.128,y1-y0+.28,.108),mats["black_steel"])

    # Enclosed dark-grey Exit A stairwell wall (x in [8.26, 11.65], y in [10.0, 16.9], Z = 0.15..2.66m)
    root.box((10.23, 12.80, 1.40), (2.82, 5.60, 2.50), mats["stair_wall"])
    root.box((10.23, 12.80, 2.68), (2.96, 5.76, 0.08), mats["alu_silver"])
    # Entry flight, intermediate landing and handrails facing the open bay.
    for st_i in range(12):
        h = (st_i+1)*.155
        root.box((13.05, 10.15 + st_i * 0.30, .16+h/2), (2.25, .30, h), mats["conc_dark"])
    root.box((13.05,14.30,1.09),(2.25,1.4,1.86),mats["stair_wall"])
    for x in (11.99,14.11):
        for k in (0,3,6,9,11):
            y,z = 10.15+k*.30,.315+k*.155
            root.cylinder((x,y,z),(x,y,z+.94),.032,mats["alu_silver"],8)
        root.cylinder((x,10.15,1.255),(x,13.45,2.96),.048,mats["alu_silver"],10)
    # Cobalt-blue security X-ray screen/tarp visible inside north half of Exit A canopy (SD_detail_01!)
    root.box((11.6,21.4,.33),(2.16,3.16,.34),mats["conc_dark"])
    root.box((11.6, 21.4, 1.42), (2.1, 3.1, 1.85), mats["security_blue"])
    for j in range(4):
        root.box((10.53,19.90+j,.99),(.06,.069,1.69),mats["alu_silver"])
    root.box((10.53,21.4,1.86),(.08,3.18,.08),mats["alu_silver"])

    # BLACK FASCIA SIGN BOX: '[B] 地铁上地站   [A] 出入口' facing -X (local_yaw = -pi/2 -> unmirrored!)
    sx = 8.03
    root.box((sx + 0.22, 13.80, 2.96), (0.44, 7.05, 0.56), mats["sign_black"])
    # Left (+Y, y=16.55) Beijing Subway white circular [B] emblem
    root.cylinder((sx + 0.02, 16.55, 2.96), (sx - 0.025, 16.55, 2.96), 0.21, mats["sign_white"], 20)
    root.cylinder((sx - 0.01, 16.55, 2.96), (sx - 0.035, 16.55, 2.96), 0.15, mats["sign_black"], 18)
    root.text_3d("B", (sx - 0.042, 16.55, 2.96), 0.16, mats["sign_white"], local_yaw=-pi * 0.5, bold=True, depth=0.015)
    # Station Name ('地铁上地站' / 'Shangdi Station') advancing from +Y (left) to -Y (right)
    root.text_3d(
        "地铁上地站",
        (sx - 0.02, 14.85, 3.03),
        0.266,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=2.55,
        bold=True,
        depth=0.02,
    )
    root.text_3d(
        "SHANGDI STATION",
        (sx - 0.02, 14.85, 2.81),
        0.095,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=2.40,
        bold=False,
        depth=0.014,
    )
    # Framed '[A]' badge at y = 12.45 + '出入口 / Entrance' at y = 11.35
    root.box((sx - 0.015, 12.45, 2.96), (0.025, 0.42, 0.40), mats["sign_white"])
    root.box((sx - 0.024, 12.45, 2.96), (0.022, 0.35, 0.33), mats["sign_black"])
    root.text_3d("A", (sx - 0.038, 12.45, 2.96), 0.23, mats["sign_white"], local_yaw=-pi * 0.5, bold=True, depth=0.018)
    root.text_3d("出入口", (sx - 0.02, 11.35, 3.03), 0.18, mats["sign_white"], local_yaw=-pi * 0.5, max_width=1.3, bold=True, depth=0.018)
    root.text_3d("ENTRANCE", (sx - 0.02, 11.35, 2.81), 0.102, mats["sign_white"], local_yaw=-pi * 0.5, max_width=1.3, bold=True, depth=0.014)

    # Perimeter black wrought-iron security queuing fence (x = 7.94, y in [9.4, 23.6], Z = 0.15..1.72m)
    fx = 7.94
    for rail_z in (0.28, 1.56, 1.70):
        for lo,hi in ((9.4,17.62),(20.27,23.6)):
            root.box((fx,(lo+hi)/2,rail_z),(.045,hi-lo,.045),mats["black_steel"])
    for y in (17.62,20.27):
        root.box((fx,y,.94),(.076,.076,1.59),mats["alu_silver"])
        root.box((9.07,y,1.56),(2.25,.052,.054),mats["alu_silver"])
        root.box((10.17,y,.86),(.049,.049,1.43),mats["alu_silver"])
    n_pickets = 76
    for pk in range(n_pickets + 1):
        yp = 9.40 + 14.20 * pk / n_pickets
        if 17.60 < yp < 20.29:
            continue
        is_post = (pk % 12 == 0)
        pw = 0.065 if is_post else 0.022
        p_mat = mats["alu_silver"] if is_post else mats["black_steel"]
        root.box((fx, yp, 0.94), (pw, pw, 1.58 if is_post else 1.42), p_mat)

    # Colorful purple/coral/amber public-service banner mounted on fence (x=7.88, y in [11.0, 15.8], SD_detail_01!)
    bx = 7.88
    root.box((bx, 13.40, 1.02), (0.035, 4.75, 1.14), mats["banner_coral"])
    root.box((bx - 0.012, 13.65, 0.96), (0.02, 2.65, 0.88), mats["banner_purple"])
    root.box((bx - 0.018, 14.85, 1.25), (0.018, 1.65, 0.44), mats["banner_blush"])
    root.text_3d(
        "文明乘车  平安出行",
        (bx - 0.03, 13.55, 1.05),
        0.135,
        mats["sign_white"],
        local_yaw=-pi * 0.5,
        max_width=3.6,
        bold=False,
        depth=0.014,
    )

    # Small grey-stone auxiliary security/ticket kiosk north of Exit A canopy (x in [8.6, 12.6], y in [25.8, 29.6])
    root.box((10.60, 27.70, 1.52), (3.90, 3.70, 2.74), mats["station_panel_dk"])
    root.box((10.60, 27.70, 2.94), (4.12, 3.92, 0.12), mats["alu_silver"])
    root.box((8.62, 27.70, 1.55), (0.08, 1.65, 1.45), mats["clerestory_glass"])
    root.box((10.40, 27.50, 3.22), (0.85, 0.65, 0.46), mats["conc_dark"])


def _build_station_hall(root, mats):
    """Line 13 Shangdi Station 2-story silver-grey hall & Z=6.15..8.15m horizontal clerestory ribbon."""
    # 1. South Wing (x in [16.4, 34.5], y in [-40.5, +8.0], Z = 0.15..9.75m)
    sx0, sx1 = 16.40, 34.50
    sy0, sy1 = -40.50, 8.00
    scx, scy = 0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1)
    z_south_top = 9.75

    # Recessed dark seam core + modular silver-grey aluminum cladding panels
    # The opaque core must stop behind the windows. Return walls close the
    # two ends of the reveal without filling the street-facing window band.
    root.box((scx+.65, scy, 0.5 * (0.15 + z_south_top)), (sx1 - sx0 - 1.36, sy1 - sy0 - 0.06, z_south_top - 0.15), mats["panel_seam"])
    for y in (sy0+.05,sy1-.05):
        root.box((sx0+.68,y,4.89),(1.35,.10,9.45),mats["station_panel"])
    for z in (6.12,8.18):
        root.box((sx0+.51,scy,z),(1.36,sy1-sy0,.092),mats["alu_silver"])
    root.box((scx - 0.10, scy, z_south_top - 0.12), (sx1 - sx0 + 0.24, sy1 - sy0 + 0.20, 0.24), mats["alu_silver"])

    n_sbays = 16
    sb_dy = (sy1 - sy0) / n_sbays  # ~3.03 m per structural bay
    for bi in range(n_sbays):
        ym = sy0 + (bi + 0.5) * sb_dy
        # Lower solid silver-grey composite panel courses (Z = 0.15..6.10m) & upper frieze (Z = 8.20..9.62m)
        for za, zb in ((0.18, 2.15), (2.20, 4.15), (4.20, 6.10), (8.20, 9.60)):
            root.box((sx0 - 0.02, ym, 0.5 * (za + zb)), (0.08, sb_dy - 0.04, zb - za - 0.03), mats["station_panel"])
        # SIGNATURE HORIZONTAL GREEN-TINTED CLERESTORY RIBBON WINDOW BAND (Z = 6.15..8.15m, ~2m above 4.18m arch!)
        pane = "clerestory_glass" if bi%4 else "clerestory_pale"
        root.box((sx0 + 0.14, ym, 7.15), (0.024, sb_dy - 0.26, 1.96), mats[pane])
        root.box((sx0 + 0.95, ym, 7.15), (0.25, sb_dy - 0.35, 2.00), mats["interior_dark"])
        # Crisp white/silver casement window muntins (3 panes wide + upper hopper transom per bay, SD_04_facade!)
        root.box((sx0 + 0.09, ym, 7.62), (0.06, sb_dy - 0.22, 0.055), mats["sign_white"])
        for sub_m in (-0.23, 0.23):
            root.box((sx0 + 0.09, ym + sub_m * (sb_dy - 0.24), 7.15), (0.06, 0.055, 1.96), mats["sign_white"])
        # Vertical silver-grey pilaster strips between window bays
        root.box((sx0 - 0.03, sy0 + bi * sb_dy, 7.15), (0.12, 0.26, 2.06), mats["station_panel"])

    # Projecting dark-steel louvered walkway canopy below clerestory windows (x in [11.4, 16.4], Z = 4.68m)
    wy0, wy1 = -38.0, 7.40
    wcy, wdy = 0.5 * (wy0 + wy1), wy1 - wy0
    for lx_s in range(12):
        root.box((11.51 + lx_s * 0.425, wcy, 4.68), (0.24, wdy, 0.13), mats["black_steel"])
    # Upper dark balustrade railing above walkway canopy (Z = 4.75..5.55m) & slender support columns
    root.box((11.48, wcy, 5.52), (0.06, wdy, 0.05), mats["black_steel"])
    for py_c in range(-36, 8, 4):
        root.box((13.9,float(py_c),4.54),(5.08,.16,.16),mats["black_steel"])
        root.box((11.62, float(py_c), 2.42), (0.16, 0.16, 4.52), mats["black_steel"])
        root.box((11.48, float(py_c), 5.12), (0.05, 0.05, 0.80), mats["black_steel"])
    for k in range(249):
        root.box((11.48,wy0+.18*k,5.13),(.019,.018,.77),mats["black_steel"])

    # Raised weathered concrete shrub planter wall (Z = 0.15..0.85m) & dark charcoal security screen fence (SD_04_facade!)
    fy0, fy1 = -34.0, 6.80
    fcy, fdy = 0.5 * (fy0 + fy1), fy1 - fy0
    root.box((10.15, fcy, 0.50), (0.86, fdy, 0.70), mats["conc_planter"])
    root.box((10.15, fcy, 0.87), (0.94, fdy + 0.1, 0.06), mats["plaza_stone"])
    # Winter ornamental grasses/shrubs along planter top + matte dark charcoal security panels behind!
    _winter_border(root,mats)
    root.box((10.68, fcy, 2.02), (0.08, fdy - 0.3, 2.34), mats["screen_charcoal"])
    for py_p in range(-33, 8, 3):
        root.box((10.64, float(py_p), 2.04), (0.14, 0.12, 2.42), mats["rust_post"])

    # The high lobby ends behind the stair landing. Beyond it the waiting
    # area steps down and back, opening sky through the independent end rib.
    nx0, nx1 = 16.12, 35.00
    ny0, ny1 = 8.00, 19.60
    root.box((17.75,17.08,.15),(4.9,17.4,.02),mats["plaza_stone"])
    root.box((27.85,31.9,1.52),(13.10,24.6,2.76),mats["station_panel_dk"])
    root.box((27.85,31.9,3.03),(13.58,24.9,.26),mats["alu_silver"])
    for k in range(7):
        y = 20.02+3.79*k
        root.box((19.97,y,1.67),(.17,.18,3.06),mats["black_steel"])
        root.box((20.66,y,3.09),(1.56,.20,.16),mats["black_steel"])
    root.box((19.96,31.43,3.14),(.28,23.2,.22),mats["black_steel"])
    # The trees on the station side break the white outline of the rail yard.
    rng = Random(204)
    for x,y,s in ((16.7,29.2,1.09),(18.3,36.6,1.22),(15.7,44.4,1.03),
                  (22.7,50.5,1.18),(34.4,51.4,1.33)):
        winter_street_tree(root.child((x,y,.14)),rng,mats["soil"],mats["rust_post"],s)
    ncx, ncy = 0.5 * (nx0 + nx1), 0.5 * (ny0 + ny1)
    z_north_top = 10.48

    root.box((ncx+1.37, ncy, 0.5 * (0.15 + z_north_top)), (nx1 - nx0 - 2.80, ny1 - ny0 - 0.06, z_north_top - 0.15), mats["panel_seam"])
    for y in (ny0+.08,ny1-.08):
        root.box((nx0+1.4,y,5.23),(2.8,.16,10.16),mats["station_panel"])
    root.box((ncx - 0.12, ncy, z_north_top - 0.12), (nx1 - nx0 + 0.26, ny1 - ny0 + 0.24, 0.24), mats["alu_silver"])

    # Signature angled vertical silver-grey architectural fin wall at y = +8.0m transition (SD_04_facade center!)
    root.beam((16.24,8.,.15),(14.59,8.,10.51),.42,.46,mats["alu_silver"])

    # Multi-bay 2-story glazed concourse curtain wall & silver-grey spandrel grid along x = 15.30
    n_nbays = 3
    nb_dy = (ny1 - ny0) / n_nbays
    for nj in range(n_nbays):
        yn = ny0 + (nj + 0.5) * nb_dy
        root.box((nx0 - 0.02, yn, 9.35), (0.08, nb_dy - 0.04, 2.15), mats["station_panel"])
        root.box((nx0 - 0.02, yn, 0.85), (0.08, nb_dy - 0.04, 1.35), mats["station_panel_dk"])
        # Tall 2-story concourse hall windows (Z = 1.55..8.25m) + interior floor slab
        root.box((nx0 + 0.12, yn, 4.90), (0.031, nb_dy - 0.36, 6.65), mats["concourse_glass"])
        for side in (-1,1):
            root.box((nx0+.04,yn+side*.64,4.9),(.139,.081,6.69),mats["alu_silver"])
        for z in (2.7,6.98):
            root.box((nx0+1.54,yn,z),(.40,.39,3.64),mats["station_panel_dk"])
            root.box((nx0+1.,yn,z+1.55),(.12,2.94,.07),mats["lamp"])
        if nj%3:
            root.box((nx0+.53,yn,7.91),(.02,nb_dy-.41,.64),mats["station_panel_dk"])
        root.box((nx0 + 1.45, yn, 4.85), (2.20, nb_dy - 0.2, 0.32), mats["station_panel"])
        root.box((nx0 + 2.50, yn, 4.90), (0.30, nb_dy - 0.3, 6.60), mats["interior_dark"])
        root.box((nx0 - 0.03, ny0 + nj * nb_dy, 5.30), (0.16, 0.34, 10.25), mats["station_panel"])
        for zm_c in (3.20, 4.85, 6.55):
            root.box((nx0 + 0.08, yn, zm_c), (0.09, nb_dy - 0.32, 0.08), mats["black_steel"])


def _build_telecom_mast_and_cable_bridge(root, mats):
    """Tall silver-white telecom monopole (Z=43.8m) & Jingxin G7 white A-frame cable-stayed bridge (Z=56.0m)."""
    # 1. Tall Silver-White Telecom Monopole Mast at (x = +11.8, y = +134.0, Z = 0.0..43.8m)
    mx, my = 11.80, 134.00
    root.box((mx, my, 0.35), (1.85, 1.85, 0.70), mats["conc_dark"])
    seg_zs = (0.65, 9.0, 17.5, 26.0, 34.0, 41.2)
    seg_rs = (0.48, 0.40, 0.33, 0.27, 0.22, 0.17)
    for (z0, z1), (r0, r1) in zip(zip(seg_zs, seg_zs[1:]), zip(seg_rs, seg_rs[1:])):
        root.cylinder((mx, my, z0), (mx, my, z1), r0, mats["mast_white"], 16, r2=r1)
        root.cylinder((mx, my, z1 - 0.08), (mx, my, z1 + 0.08), r1 + 0.045, mats["alu_silver"], 16)
    # 3 stacked circular rings of 6 vertical cellular sector panel antennas (Z = 31.2m, 35.6m, 39.8m)
    for z_ant in (31.20, 35.60, 39.80):
        root.cylinder((mx, my, z_ant - 0.06), (mx, my, z_ant + 0.06), 0.78, mats["alu_silver"], 14)
        for k in range(6):
            ang = tau * k / 6
            ax = mx + 0.82 * cos(ang)
            ay = my + 0.82 * sin(ang)
            root.beam((mx, my, z_ant), (ax, ay, z_ant), 0.06, 0.06, mats["alu_silver"])
            root.box((ax, ay, z_ant), (0.22, 0.22, 2.08), mats["bridge_white"])
    # Lightning-rod finial spire up to Z = 43.8m
    root.cylinder((mx, my, 41.2), (mx, my, 43.8), 0.055, mats["alu_silver"], 8, r2=0.015)

    # 2. Jingxin Expressway (G7) White Inverted-Y / A-Frame Cable-Stayed Bridge Pylon (x=+28.5, y=+218.0, Z=0..56.0m)
    px, py = 28.50, 218.00
    # Elevated bridge box-girder deck spanning y in [164.0, 254.0] at Z = 11.4..13.0m
    dy0, dy1 = 164.0, 254.0
    dcy, dlen = 0.5 * (dy0 + dy1), dy1 - dy0
    root.box((px, dcy, 12.15), (12.8, dlen, 1.55), mats["bridge_deck"])
    root.box((px - 6.55, dcy, 13.15), (0.35, dlen, 0.85), mats["bridge_white_dk"])
    root.box((px + 6.55, dcy, 13.15), (0.35, dlen, 0.85), mats["bridge_white_dk"])
    # Supporting approach piers at y = 172.0 and y = 250.0
    for yp_sub in (172.0, 250.0):
        root.box((px, yp_sub, 5.70), (4.6, 2.2, 11.4), mats["bridge_deck"])

    # Twin inclined white concrete A-frame pylon legs (Z = 0.0..34.5m) merging into vertical upper spire (Z = 34.5..56.0m)
    for s_leg in (-1, 1):
        root.beam(
            (px + s_leg * 7.40, py, 0.0),
            (px + s_leg * 1.15, py, 34.60),
            2.45,
            3.10,
            mats["bridge_white"],
        )
    # Lower deck crossbeam (Z = 10.9m) & mid A-frame cross-strut (Z = 24.8m)
    root.box((px, py, 10.85), (13.6, 3.30, 1.85), mats["bridge_white_dk"])
    root.box((px, py, 24.80), (6.40, 2.80, 1.55), mats["bridge_white_dk"])

    # Upper vertical white concrete spire (Z = 34.0..56.0m) with central vertical architectural shadow groove!
    for s_sp in (-0.92, 0.92):
        root.beam((px + s_sp, py, 33.8), (px + s_sp * 0.82, py, 55.6), 1.45, 3.25, mats["bridge_white"])
    root.box((px, py, 44.8), (1.15, 2.65, 21.4), mats["bridge_white_dk"])
    root.box((px, py, 55.80), (3.10, 3.45, 0.55), mats["bridge_white"])

    # 14 Pairs of taut silver-white inclined stay cables fanning South & North to the bridge deck!
    n_cables = 14
    for ci in range(n_cables):
        z_anc = 36.2 + ci * 1.34
        # South stay cable fan (y = 205 -> 166, clearly visible against blue sky in SD_04_axis!)
        y_s_deck = 205.5 - ci * 2.95
        # North stay cable fan (y = 230.5 -> 253.9, strictly <= 255.0m!)
        y_n_deck = min(253.8, 229.5 + ci * 1.85)
        for s_plane, x_off in ((-1, -5.8), (1, 5.8)):
            x_top = px + s_plane * 0.95
            x_bot = px + x_off * 0.85
            root.cylinder((x_top, py - 0.8, z_anc), (x_bot, y_s_deck, 12.85), 0.082, mats["stay_cable"], 8)
            root.cylinder((x_top, py + 0.8, z_anc), (x_bot, y_n_deck, 12.85), 0.082, mats["stay_cable"], 8)


def build_landmark(ir, root):
    """Build Shangdi Metro Station Exit A canopy, horizontal-window hall & G7 cable-stayed bridge."""
    mats = {
        "black_steel": ir.mat("SD_L_BlackSteel", "#23262b", kind="metal", rough=0.38, metal=0.46),
        "sign_black": ir.mat("SD_L_SignBlack", "#1c1f24", kind="paint", rough=0.32, metal=0.12),
        "stair_wall": ir.mat("SD_L_StairWall", "#373a3e", kind="plain", rough=0.58, metal=0.08),
        "canopy_amber": ir.mat("SD_L_CanopyAmber", "#c4aa77", kind="plain", rough=.48,emit=.11),
        "canopy_weather": ir.mat("SD_L_CanopyWeather", "#ae9c75", rough=.50,emit=.095),
        "clerestory_pale": ir.mat("SD_L_Pale", "#6e8981", kind="facade_glass",rough=.15,metal=.26),
        "reed": ir.mat("SD_L_Reed","#a18a57",kind="leaf",rough=.72),
        "moss": ir.mat("SD_L_Moss","#414432",kind="leaf",rough=.84),
        "dry": ir.mat("SD_L_Dry","#836d46",kind="leaf",rough=.8),
        "soil": ir.mat("SD_L_Soil","#493d32",rough=.82),
        "lamp": ir.mat("SD_L_Lamp","#ffe6c4",emit=1.55),
        "canopy_underside": ir.mat("SD_L_CanopyShade", "#8e7c56", kind="plain", rough=0.44, metal=0.08),
        "station_panel": ir.mat("SD_L_StationAlu", "#9ea4aa", kind="metal", rough=0.40, metal=0.46),
        "station_panel_dk": ir.mat("SD_L_StationAluDk", "#7a8086", kind="metal", rough=0.45, metal=0.40),
        "alu_silver": ir.mat("SD_L_AluSilver", "#bcc2c8", kind="metal", rough=0.32, metal=0.62),
        "panel_seam": ir.mat("SD_L_PanelSeam", "#41464c", kind="metal", rough=0.52, metal=0.30),
        "clerestory_glass": ir.mat("SD_L_ClerestoryGlass", "#4d6b66", kind="facade_glass", rough=0.09, metal=0.42),
        "concourse_glass": ir.mat("SD_L_ConcourseGlass", "#58727c", kind="glass", rough=0.08, metal=0.10),
        "interior_dark": ir.mat("SD_L_InteriorDark", "#21262b", kind="plain", rough=0.72, metal=0.04),
        "screen_charcoal": ir.mat("SD_L_ScreenCharcoal", "#2d3237", kind="metal", rough=0.48, metal=0.32),
        "rust_post": ir.mat("SD_L_RustPost", "#7d5b3c", kind="metal", rough=0.52, metal=0.36),
        "conc_planter": ir.mat("SD_L_PlanterConc", "#7d7a72", kind="plain", rough=0.82, metal=0.0),
        "winter_shrub": ir.mat("SD_L_WinterShrub", "#555a34", kind="leaf", rough=0.78, metal=0.0),
        "plaza_stone": ir.mat("SD_L_PlazaStone", "#989995", kind="plain", rough=0.76, metal=0.0),
        "conc_dark": ir.mat("SD_L_ConcDark", "#525558", kind="plain", rough=0.80, metal=0.0),
        "sign_white": ir.mat("SD_L_SignWhite", "#eaeae5", kind="paint", rough=0.28, metal=0.06),
        "security_blue": ir.mat("SD_L_SecurityBlue", "#1c52b4", kind="paint", rough=0.42, metal=0.04),
        "banner_coral": ir.mat("SD_L_BannerCoral", "#c45b43", kind="paint", rough=0.40, metal=0.04),
        "banner_purple": ir.mat("SD_L_BannerPurple", "#4c3e76", kind="paint", rough=0.42, metal=0.04),
        "banner_blush": ir.mat("SD_L_BannerBlush", "#d8b8c4", kind="paint", rough=0.40, metal=0.04),
        "bridge_white": ir.mat("SD_L_PylonWhite", "#e3e6e8", kind="paint", rough=0.42, metal=0.06),
        "bridge_white_dk": ir.mat("SD_L_PylonShade", "#c2c7cc", kind="plain", rough=0.56, metal=0.04),
        "bridge_deck": ir.mat("SD_L_BridgeDeck", "#989ea4", kind="plain", rough=0.72, metal=0.0),
        "mast_white": ir.mat("SD_L_MastWhite", "#d8dde2", kind="metal", rough=0.32, metal=0.44),
        "stay_cable": ir.mat("SD_L_StayCable", "#cfd5dc", kind="metal", rough=0.28, metal=0.58),
    }

    _build_exit_a_canopy(root, mats)
    _build_station_hall(root, mats)
    _build_telecom_mast_and_cable_bridge(root, mats)
