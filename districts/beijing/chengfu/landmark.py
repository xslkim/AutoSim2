"""TusPark Qidi Science & Technology Towers (启迪科技大厦) on Chengfu Road (A04 chengfu).

Local ENU coordinate contract (`origin = (-11293.0, 8965.1, 0.0)`, `rotation_deg = 0.0`):
  +X = East, +Y = North, +Z = Up.
  CRITICAL NEAR-BOUNDARY NORTH CLIP: North tile boundary Y_enu = 9000.0 is at y_local = +34.90 m.
  Every single vertex in this module is strictly clamped to y_local in [+15.80, +34.60] m
  and x_local in [-18.50, +50.50] m, with watertight rear closure walls at y_local = +34.60 m.
"""

from math import cos, pi, sin, tau
from random import Random

_Y_NORTH_CLIP = 34.60


def _cbox(root, x0, x1, y0, y1, z0, z1, mat):
    """Axis-aligned box helper with hard northern tile-boundary clamp at y <= 34.60 m."""
    yb = min(float(y1), _Y_NORTH_CLIP)
    ya = float(y0)
    if yb - ya < 0.008 or x1 - x0 < 0.008 or z1 - z0 < 0.008:
        return
    root.box(
        (0.5 * (x0 + x1), 0.5 * (ya + yb), 0.5 * (z0 + z1)),
        (x1 - x0, yb - ya, z1 - z0),
        mat,
    )


def _curtain(root, m, x0, x1, front, base, levels, pitch, bays, *, pale=False, seed):
    """Three closed returns. Office-sized groups of shades alternate with open lights."""
    north = _Y_NORTH_CLIP
    top = base + levels * pitch
    rng = Random(seed)
    edge = m["silver_stone_dk" if pale else "charcoal"]
    trim = m["silver_mullion" if pale else "charcoal_lip"]
    core = m["tower_a_back" if pale else "dark_back"]
    _cbox(root, x0 + .12, x1 - .12, front + .12, north, base, top, core)
    _cbox(root, x0, x1, north - .12, north, base, top, edge)
    if base > .16:
        _cbox(root, x0, x1, front + .22, north, .15, base, m["interior_dark"])
    for side, (x, y, yaw, length, count) in enumerate((
        (x0, front, 0., x1-x0, bays),
        (x0, north, -pi/2, north-front, max(2, round((north-front)/1.5))),
        (x1, front, pi/2, north-front, max(2, round((north-front)/1.5))),
    )):
        face = root.child((x,y,0.),yaw)
        # The north-facing ends are flush to the tile cut, including the coping.
        step = length / count
        tones = m["pearl" if pale else ("sky" if side == 0 else "shade")]
        for j in range(count + 1):
            major = j % 3 == 0 or j == count
            width = .125 if major else .042
            u = max(width/2, min(length-width/2, step*j))
            face.box((u,-.042, (top+base)/2), (width, .19 if major else .092, top-base),
                     edge if major else trim)
        for f in range(levels):
            z = base + pitch*f
            for j in range(count):
                if j % 3 == 0 or rng.random() < .12:
                    tone = rng.choice(tones[:3])
                    drop = rng.choice((0., 0., 0., .22, .42, .65))
                u = step*(j+.5)
                face.box((u,.042,z+pitch/2),(step-.016,.064,pitch-.06),tone)
                if drop:
                    h = drop*pitch
                    face.box((u,-.005,z+pitch-h*.5),(step-.067,.018,h),tones[3])
                    face.box((u,-.022,z+pitch-h),(step-.072,.025,.037),trim)
            for frac in (.26, .54, .80):
                face.box((length/2,-.029,z+frac*pitch),
                         (length,.06,.048 if frac == .54 else .022),trim)
        for f in range(levels+1):
            z = base + pitch*f
            strong = f % 3 == 0 or f == levels
            depth = (.36 if pale else .56) if strong else (.15 if side != 1 else .29)
            face.box((length/2,-depth/2+.07,z),(length,depth,.205 if strong else .105),edge)
            face.box((length/2,.067-depth,z+.041),(length,.04,.047),trim)
            if strong:
                face.box((length/2,.01-depth*.5,z-.124),(length-.05,depth*.65,.048),edge)
    _cbox(root,x0-.30,x1+.30,front-.40,north,top+.1,top+.24,edge)
    return top


def _silver(root,m):
    """Southwest recessed glazing and stacked three-storey terraces."""
    front, start, pitch = 25.8, 8.25, 2.88
    top = _curtain(root,m,-.54,7.37,front,start,13,pitch,6,pale=True,seed=315)
    _cbox(root,-3.22,-.55,front+2.16,34.6,start,top,m["pale_glass_in"])
    for x in (-3.16,-2.15,-1.13,-.58):
        _cbox(root,x-.032,x+.032,27.88,28.03,start,top,m["silver_stone_dk"])
    for j in range(13):
        z = start+j*pitch
        for dz in (.0, .9, 1.8):
            _cbox(root,-3.15,-.55,27.91,28.02,z+dz,z+dz+.047,m["silver_mullion"])
        if j % 3 == 0:
            _cbox(root,-3.5,-.54,front-.29,28.05,z-.105,z+.105,m["silver_stone_dk"])
            _cbox(root,-3.52,-.54,front-.31,front-.26,z+.02,z+.08,m["silver_mullion"])
    _cbox(root,-3.56,-.54,25.43,28.03,top-.09,top+.21,m["silver_stone_dk"])
    for x in (-3.15,-.53):
        _cbox(root,x-.16,x+.16,25.64,25.98,start,top,m["silver_stone_lt"])
    # Double-height stone piers, tenant bands and recessed light boxes at foot level.
    _cbox(root,-3.25,-.53,26.51,34.6,.15,start,m["interior_dark"])
    _cbox(root,-3.53,7.65,25.35,34.6,8.03,8.3,m["silver_stone_dk"])
    for j in range(5):
        x = -3.07+j*2.56
        _cbox(root,x-.19,x+.19,25.50,26.46,.15,8.05,m["silver_stone"])
        for h in (1.18,2.38,3.58,4.78,5.98,7.18):
            _cbox(root,x-.19,x+.19,25.48,25.51,h,h+.023,m["silver_stone_dk"])
        if j == 4:
            break
        scope = root.child((x+1.28,25.99,0.))
        for i in range(3):
            scope.box(((i-1)*.73,.001,4.12),(.707,.048,7.7),m["shade"][i])
            scope.box(((i-1.5)*.73,-.046,4.12),(.04,.10,7.7),m["charcoal_lip"])
        for z in (2.32,3.02,5.11,5.62,7.43):
            scope.box((0,-.036,z),(2.24,.12,.068),m["charcoal_lip"])
        scope.box((0,-.04,.66),(2.26,.16,1.0),m["granite_dark"])
        if j > 1:
            scope.box((0,-.082,5.32),(2.23,.15,.38),m["tenant_gold" if j==2 else "silver_stone_lt"])
            scope.text_3d(("园区","启迪")[j-2],(0,-.168,5.32),.246,m["charcoal"],depth=.016)
        if j == 3:
            scope.box((0,-.08,2.68),(2.22,.13,.54),m["tenant_red"])
            scope.text_3d("园区服务",(0,-.162,2.68),.24,m["sign_white"],depth=.018)


def _east_group(root,m):
    # Approximate silhouettes from WDK_01_facade. The single panorama constrains
    # directions and relative setbacks, not measured roof heights or floor counts.
    crown = _curtain(root,m,20.9,30.3,26.2,3.65,10,2.69,9,seed=404)
    _cbox(root,20.82,30.38,26.03,34.6,crown+.2,crown+1.97,m["charcoal"])
    _cbox(root,20.32,30.96,25.47,34.6,crown+1.95,crown+2.2,m["charcoal_lip"])
    for x in (21.,29.34,30.23):
        _cbox(root,x-.09,x+.09,25.8,26.51,.15,crown+1.96,m["charcoal"])
    root.cylinder((22.46,26.04,crown+1.12),(22.46,25.88,crown+1.12),.53,m["sun_gold"],24)
    root.cylinder((22.46,25.9,crown+1.12),(22.46,25.78,crown+1.12),.37,m["sun_core"],20)
    root.text_3d("阳光保险",(26.03,25.89,crown+1.1),1.02,m["sign_white"],max_width=5.4,bold=True,depth=.100)
    # A recessed two-leaf entrance with a capped canopy below the crown tower.
    for j in range(8):
        x=21.62+j*1.17
        _cbox(root,x-.548,x+.548,26.26,26.33,.22,3.53,m["shade"][(j//2)%3])
        _cbox(root,x-.595,x-.534,26.21,26.45,.15,3.55,m["charcoal_lip"])
        if j in (3,4):
            u=x+(.45 if j==3 else -.45)
            root.cylinder((u,26.19,1.05),(u,26.19,1.79),.028,m["silver_mullion"],7)
    _cbox(root,23.24,28.21,24.59,26.38,3.08,3.23,m["charcoal_lip"])
    for z in (3.65,11.72,19.79,27.86):
        _cbox(root,29.41,31.39,25.36,28.61,z-.125,z+.097,m["charcoal"])
    _curtain(root,m,9.6,19.42,31.88,3.65,6,3.0,6,seed=631)
    _curtain(root,m,31.85,37.91,29.32,.15,6,2.8,5,seed=273)
    _cbox(root,31.02,39.32,28.24,34.6,17.17,17.40,m["charcoal"])
    # Projecting smoke stair with a recessed glazed core. Short returns tie the
    # silver louvre blades to the occupied tower on every landing.
    _cbox(root,13.58,15.07,30.21,32.04,3.65,26.62,m["charcoal_lip"])
    _cbox(root,13.63,15.02,30.11,30.23,3.71,26.54,m["shade"][1])
    for h in range(22):
        z=4.11+h*1.03
        _cbox(root,13.62,15.06,30.03,30.15,z,z+.043,m["silver_stone_dk"])
        _cbox(root,13.47,13.62,30.05,31.91,z,z+.067,m["silver_stone_dk"])
    for x in (9.73,12.8,16.12,19.28):
        _cbox(root,x-.145,x+.145,31.44,31.99,3.65,21.82,m["charcoal"])
    for j in range(6):
        z=3.64+j*3
        _cbox(root,9.42,19.57,31.28,31.78,z+.15,z+.44,m["charcoal_lip"])
    _cbox(root,13.17,15.44,29.35,32.29,26.63,26.87,m["charcoal"])
    for x in (13.55,15.13):
        for y in (29.92,32.16):
            _cbox(root,x-.097,x+.097,y-.097,y+.097,3.65,26.76,m["charcoal"])
    for j in range(8):
        z=5.52+3*j
        _cbox(root,13.38,15.31,29.71,30.14,z-.12,z+.12,m["charcoal_lip"])
        _cbox(root,13.38,13.69,29.76,32.28,z-.12,z+.12,m["charcoal_lip"])


def _flared_funnel_canopy(root, cx, cy, z_base, z_top, r_top, mats):
    """Sculptural silver-grey flared hyperbolic lattice funnel/umbrella column (Z = 3.65..13.8m)."""
    n_ribs = 12
    levels = (
        (0.00, 0.26),
        (0.28, 0.34),
        (0.54, 0.62),
        (0.76, 1.34),
        (0.91, 2.25),
        (1.00, r_top),
    )
    rings = []
    for t, rad in levels:
        zl = z_base + t * (z_top - z_base)
        ring = []
        for k in range(n_ribs):
            ang = tau * k / n_ribs + 0.18 * t
            ring.append((cx + rad * cos(ang), min(_Y_NORTH_CLIP - 0.05, cy + rad * sin(ang)), zl))
        rings.append(ring)

    # Diagonal lattice ribs + horizontal ring hoops + translucent glass crown
    for li in range(len(rings) - 1):
        r_a, r_b = rings[li], rings[li + 1]
        tube_r = 0.052 if li < 3 else 0.042
        for k in range(n_ribs):
            kn = (k + 1) % n_ribs
            kp = (k - 1) % n_ribs
            root.cylinder(r_a[k], r_b[k], tube_r, mats["silver_mullion"], 7)
            if li >= 2:
                root.cylinder(r_a[k], r_b[kn], 0.026, mats["silver_stone"], 6)
                root.cylinder(r_a[k], r_b[kp], 0.026, mats["silver_stone"], 6)
        for k in range(n_ribs):
            kn = (k + 1) % n_ribs
            root.cylinder(r_b[k], r_b[kn], 0.036, mats["silver_mullion"], 6)

    # Translucent glass segments across the upper funnel rim
    top_ring = rings[-1]
    mid_ring = rings[-2]
    verts, faces = [], []
    for k in range(n_ribs):
        kn = (k + 1) % n_ribs
        base_v = len(verts)
        verts.extend((mid_ring[k], top_ring[k], top_ring[kn], mid_ring[kn]))
        faces.append((base_v, base_v + 1, base_v + 2, base_v + 3))
    root.mesh(verts, faces, mats["clear_glass"], smooth=False)


def _build_podium_steps_and_plaza(root, mats):
    """TusPark grand podium entrance staircase, portal lintel signs & sculptural funnel canopies."""
    # Elevated plaza terrace deck between Tower A, Center Tower, and Tower D (Z = 0.15..3.65m)
    _cbox(root, 7.48, 20.85, 21.80, 31.95, 0.15, 3.65, mats["granite_step"])
    _cbox(root, 20.85, 30.32, 25.22, 26.75, 0.15, 0.22, mats["granite_dark"])

    # Ceremonial 18-step grey-granite entrance staircase ascending North (y = 16.05 -> 21.85, Z = 0.15 -> 3.65m)
    sx0, sx1 = 7.68, 19.60
    sy0, sy1 = 16.05, 21.85
    z0, z1 = 0.15, 3.65
    n_steps = 18
    dy_s = (sy1 - sy0) / n_steps
    dz_s = (z1 - z0) / n_steps
    for i in range(n_steps):
        ya = sy0 + i * dy_s
        yb = sy1 + 0.05
        zt = z0 + (i + 1) * dz_s
        _cbox(root, sx0, sx1, ya, yb, zt - dz_s - 0.04, zt, mats["granite_step"])
        _cbox(root, sx0, sx1, ya, ya + 0.06, zt - 0.03, zt + 0.005, mats["silver_stone_lt"])

    # Stepped granite planter cheek walls flanking staircase + stainless balustrade handrails
    for cheek_x in ((6.72, 7.7), (19.58, 20.85)):
        _cbox(root, cheek_x[0], cheek_x[1], 15.95, 22.00, 0.15, 2.25, mats["granite_dark"])
        _cbox(root, cheek_x[0] + 0.12, cheek_x[1] - 0.12, 16.15, 21.80, 2.25, 2.65, mats["shrub_green"])
    for rx_rail in (7.85, 11.45, 15.4, 19.45):
        root.beam((rx_rail, sy0 + 0.1, z0 + 0.90), (rx_rail, sy1, z1 + 0.90), 0.045, 0.055, mats["silver_mullion"])
        for p_k in range(5):
            yp = sy0 + 0.25 + p_k * 1.35
            zp = z0 + (yp - sy0) / (sy1 - sy0) * (z1 - z0)
            root.cylinder((rx_rail, yp, zp), (rx_rail, yp, zp + 0.88), 0.022, mats["silver_mullion"], 6)

    # Twin cobalt-blue & white 'TusPark 启迪' entrance portal lintel signs visible through tree trunks!
    for lx_c, label_txt in ((10.18, "TusPark 启迪"), (15.63, "TusPark 科技园")):
        for post_dx in (-1.65, 1.65):
            _cbox(root, lx_c + post_dx - 0.14, lx_c + post_dx + 0.14, 18.25, 18.55, 1.20, 3.45, mats["charcoal"])
        _cbox(root, lx_c - 2.05, lx_c + 2.05, 18.12, 18.62, 2.92, 3.56, mats["tuspark_blue"])
        # local_yaw = 0.0 faces South (-Y) cleanly without mirroring!
        root.text_3d(
            label_txt,
            (lx_c, 18.08, 3.24),
            0.34,
            mats["sign_white"],
            local_yaw=0.0,
            max_width=3.65,
            bold=True,
            depth=0.035,
        )

    # Two sculptural silver-grey flared lattice funnel/umbrella canopy columns in TusPark court!
    _flared_funnel_canopy(root, 9.55, 24.01, 3.65, 7.62, 2.28, mats)
    _flared_funnel_canopy(root, 14.55, 25.15, 3.65, 7.25, 2.33, mats)


def build_landmark(ir, root):
    """Build TusPark Qidi Towers (Tower A, Tower D '阳光保险', recessed grid tower, steps & funnels)."""
    mats = {
        "pale_glass": ir.mat("CF_L_PaleGlass", "#93a7b5", kind="facade_glass", rough=0.085, metal=0.45),
        "pale_glass_in": ir.mat("CF_L_PaleGlassIn", "#7c92a2", kind="facade_glass", rough=0.10, metal=0.38),
        "clear_glass": ir.mat("CF_L_ClearGlass", "#7a939e", kind="glass", rough=0.08, metal=0.08),
        "dark_glass": ir.mat("CF_L_DarkSlateGlass", "#364958", kind="facade_glass", rough=0.085, metal=0.46),
        "silver_stone": ir.mat("CF_L_SilverStone", "#9ea4a9", kind="metal", rough=0.42, metal=0.28),
        "silver_stone_lt": ir.mat("CF_L_SilverStoneLt", "#b5bcc1", kind="metal", rough=0.38, metal=0.34),
        "silver_stone_dk": ir.mat("CF_L_SilverStoneDk", "#70777d", kind="metal", rough=0.48, metal=0.24),
        "silver_mullion": ir.mat("CF_L_SilverMullion", "#c5ccd1", kind="metal", rough=0.28, metal=0.68),
        "tower_a_back": ir.mat("CF_L_TowerABack", "#66747f", kind="plain", rough=0.68, metal=0.05),
        "charcoal": ir.mat("CF_L_CharcoalSlab", "#292e35", kind="metal", rough=0.38, metal=0.36),
        "charcoal_lip": ir.mat("CF_L_CharcoalLip", "#464f59", kind="metal", rough=0.34, metal=0.46),
        "dark_back": ir.mat("CF_L_DarkBack", "#1e242b", kind="plain", rough=0.72, metal=0.04),
        "dark_slab_in": ir.mat("CF_L_DarkSlabIn", "#2c3844", kind="plain", rough=0.64, metal=0.06),
        "blind_cyan": ir.mat("CF_L_BlindCyan", "#7596a6", kind="paint", rough=0.42, metal=0.08),
        "interior_dark": ir.mat("CF_L_PodiumIn", "#22272d", kind="plain", rough=0.74, metal=0.03),
        "granite_step": ir.mat("CF_L_GraniteStep", "#8e9192", kind="plain", rough=0.74, metal=0.0),
        "granite_dark": ir.mat("CF_L_GraniteDk", "#585c60", kind="plain", rough=0.76, metal=0.0),
        "tuspark_blue": ir.mat("CF_L_TusParkBlue", "#173e7c", kind="paint", rough=0.30, metal=0.10, emit=0.18),
        "sign_white": ir.mat("CF_L_SignWhite", "#eaeae5", kind="paint", rough=0.26, metal=0.10, emit=0.15),
        "sun_gold": ir.mat("CF_L_SunGold", "#dfb042", kind="paint", rough=0.28, metal=0.34, emit=0.16),
        "sun_core": ir.mat("CF_L_SunCore", "#eed07c", kind="paint", rough=0.26, metal=0.24, emit=0.22),
        "tenant_gold": ir.mat("CF_L_TenantGold", "#d8ab34", kind="paint", rough=0.34, metal=0.08),
        "tenant_red": ir.mat("CF_L_TenantRed", "#9e2c2b", kind="paint", rough=0.36, metal=0.08),
        "shrub_green": ir.mat("CF_L_PlanterShrub", "#4c6a30", kind="leaf", rough=0.74, metal=0.0),
    }

    for name, colors in (
        ("pearl", ("#a1aeba", "#acb8bf", "#93a2b1", "#bbc2c3")),
        ("sky", ("#8999ac", "#788ba2", "#8594a5", "#aab4bf")),
        ("shade", ("#465563", "#384a5b", "#526373", "#79868a")),
    ):
        mats[name] = [ir.mat(f"CF_L_{name}_{i}", color, kind="facade_glass",
                             rough=.17+.027*i, metal=.27) for i, color in enumerate(colors)]
    # Low western retail gallery between the annex and silver tower. Its recess
    # keeps the office loggias freestanding from the third level up.
    _curtain(root, mats, -17.42, -4.36, 26.65, 3.65, 2, 3.06, 9, seed=401)
    _cbox(root,-17.58,-4.12,25.05,27.01,3.26,3.49,mats["silver_stone_dk"])
    for j in range(4):
        x=-15.79+3.26*j
        _cbox(root,x-1.56,x+1.56,26.34,26.54,.15,3.23,mats["shade"][j%3])
        _cbox(root,x-1.63,x-1.48,25.40,26.58,.15,3.28,mats["silver_stone"])
        _cbox(root,x-1.50,x+1.53,26.12,26.48,2.57,3.19,
              mats["charcoal_lip" if j != 1 else "tenant_red"])
        for dx in (-.68,0.,.68):
            _cbox(root,x+dx-.03,x+dx+.03,26.25,26.68,.15,2.57,mats["silver_stone_dk"])
        root.text_3d(("书店","咖啡","园区","服务")[j],(x,26.07,2.89),.31,
                     mats["sign_white"],depth=.028)
    for x in (-14.53,-8.63):
        _cbox(root,x-2.14,x+2.14,20.3,21.62,.15,.52,mats["granite_dark"])
        _cbox(root,x-2.03,x+2.03,20.4,21.5,.51,.94,mats["shrub_green"])
    _silver(root, mats)
    _east_group(root, mats)
    _build_podium_steps_and_plaza(root, mats)
