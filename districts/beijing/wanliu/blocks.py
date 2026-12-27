"""Bagou Road transit hub surroundings & Wanliu Middle Road residential/utility blocks.

Authored in local metric ENU coordinates relative to `origin = (-14298.1, 6932.9, 0.0)`:
  +X = East, +Y = North, +Z = Up (north tile limit 7000.0 m -> y_local <= +60.0 m!)

Strictly separated into two disjoint urban zones (leaving `y in [-195, -100]` open):
  1. Zone 1 — Bagou Road & West BHG Context (`WL_01_axis` & `WL_01_facade`):
     - North-left Bagou Bus Hub dark-stone dispatch gatehouse (`x in [+16.3, +29.7]`,
       `y in [+10.8, +17.6]`) with crimson-red fascia signboard, blue traffic plaque,
       stone gate pillars, octagonal white shade parasol, 3 parked
       yellow-and-white Beijing city buses inside the depot yard, cream terminal
       building (`y <= +53.0`), lattice tower, and low service wings.
     - West of BHG Mall (`x in [-118.0, -79.0], y in [-86.0, -30.0]`): two 6-story
       warm brown-brick pitched-roof residential buildings (`WL_01_facade` far right).
  2. Zone 2 — Wanliu Middle Road (`WL_02_axis` & `WL_02_facade`, child scope `wl2` at
     `(111.7, -358.5, 0.0)`, `radians(-7.43)`):
     - East side (`x_wl2 in [+12.0, +82.0]`): 4 staggered 6-7F red-brick & projecting
       white sun-bay apartment slabs (`万泉新新家园`) with steep dark-slate pitched
       gable roofs and rows of white triangular dormer windows (`老虎窗`), classical
       grey-brick pitched-roof community gatehouse (`y_wl2 = +13.5`), vehicle barrier
       with two red Chinese lanterns (`y_wl2 = +21.5`), two festive red sidewalk
       spheres (`x_wl2 = +12.1`), and dark planter wall + wrought-iron fence.
     - West side (`x_wl2 in [-70.0, -14.5]`): 2-3F sky-blue municipal heating plant
       (`#6ba0bf`) with rusticated beige gate piers, cantilevered beige gate canopy,
       sliding iron gate, 17.8 m silver flagpole, and 4 tall brushed-silver stainless
       flue chimneys (`Z = 10.2..25.8 m`), plus northern residential gable blocks.
"""

from math import cos, pi, radians, sin
from random import Random

from beijing_assets import traffic
from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree


def _palette(ir):
    def make(name, color, kind="plain", rough=0.64, metal=0.0, emit=0.0):
        return ir.mat(
            "WL_B_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Stones, bricks & masonry
        "gate_charcoal": make("gate_charcoal", "#3d4146", rough=0.72),
        "grey_brick": make("grey_brick", "#8d9194", rough=0.73),
        "wanquan_red": make("wanquan_red", "#8f4539", rough=0.72),
        "wanquan_red_dk": make("wanquan_red_dk", "#71352b", rough=0.76),
        "gable_slate": make("gable_slate", "#3d4248", rough=0.70),
        "roof_slate": make("roof_slate", "#31363c", rough=0.64),
        "west_brown": make("west_brown", "#6b4f42", rough=0.73),
        "west_tan": make("west_tan", "#9b7f6b", rough=0.70),
        "depot_cream": make("depot_cream", "#d8ccb2", rough=0.70),
        "beige_stone": make("beige_stone", "#cfc3ab", rough=0.67),
        "granite_lt": make("granite_lt", "#b8b8b2", rough=0.72),
        "planter_dark": make("planter_dark", "#2d3532", rough=0.76),
        "hedge_green": make("hedge_green", "#2e4b2b", kind="leaf", rough=0.74),
        # White architectural bay frames, dormers & parasol
        "bay_white": make("bay_white", "#dedfd9", rough=0.48),
        "parasol_white": make("parasol_white", "#e8e7e0", rough=0.56),
        "interior_dark": make("interior_dark", "#21262c", rough=0.84),
        "floor_slab": make("floor_slab", "#3a3f46", rough=0.76),
        "curtain_linen": make("curtain_linen", "#b2ab9c", rough=0.78),
        # Sky-blue heating plant & tall silver chimneys
        "plant_blue": make("plant_blue", "#6ba0bf", "paint", 0.48, 0.06),
        "plant_blue_dk": make("plant_blue_dk", "#5689a8", "paint", 0.52, 0.06),
        "chimney_silver": make("chimney_silver", "#c5cbd0", "metal", 0.23, 0.78),
        "alloy": make("alloy", "#a4aaae", "metal", 0.33, 0.64),
        "iron_black": make("iron_black", "#2a2e33", "metal", 0.45, 0.46),
        "ac_white": make("ac_white", "#d4d2ca", "paint", 0.46, 0.16),
        # Signage, festive lanterns, red spheres & transit buses
        "hub_red": make("hub_red", "#a32328", "paint", 0.36, 0.08),
        "festive_red": make("festive_red", "#c62224", "paint", 0.28, 0.10, emit=0.12),
        "festive_gold": make("festive_gold", "#e8be52", "metal", 0.28, 0.52, emit=0.14),
        "traffic_blue": make("traffic_blue", "#1e4d88", "paint", 0.37, 0.10),
        "sign_white": make("sign_white", "#eceae2", "plain", 0.34, 0.0, emit=0.25),
        "bus_yellow": make("bus_yellow", "#dfa626", "paint", 0.33, 0.16),
        "bus_white": make("bus_white", "#e4e3dc", "paint", 0.34, 0.14),
        "tire_dark": make("tire_dark", "#232528", rough=0.82),
        # Distant skyline tones
        "dist_pink": make("dist_pink", "#b98478", rough=0.70),
        "dist_ivory": make("dist_ivory", "#cfc9bc", rough=0.68),
        # Glazing
        "shop_glass": make("shop_glass", "#89acb4", "glass", 0.11, 0.06),
        "bus_glass": make("bus_glass", "#2c3e48", "glass", 0.09, 0.08),
    }
    for key, tones in (
        ("win_res", ("#37454f", "#42525e", "#495965", "#323f48")),
        ("sky_glass", ("#506e84", "#5d7d94", "#55758b", "#48657a")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.15 + 0.02 * i, 0.33)
            for i, c in enumerate(tones)
        ]
    p["summer"] = [make(f"hedge_{i}", c, "leaf", .72)
                   for i,c in enumerate(("#293e1d","#3c5823","#537832","#739745"))]
    p["winter"] = [make(f"yew_{i}",c,"leaf",.78)
                   for i,c in enumerate(("#172d21","#233a23","#354729","#43572e"))]
    p["fleet"] = traffic.palette(ir, "WL_T_")
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _privet(road, p):
    """Clipped privet with rounded, uneven ends and gaps in the hedge line."""
    rng = Random(927)
    for start,end,h in ((17.42,21.03,.44),(22.13,29.03,.56),(30.49,37.85,.48),
                        (39.02,47.43,.62),(48.56,58.78,.53),(60.1,63.6,.47)):
        b = road.child((start,8.29,.18))
        span = end-start
        points, faces = [], []
        # Rounded cross section, drawn in the YZ plane from bottom to crown.
        profile = ((-.36,0.),(.36,0.),(.47,.31),(.45,.74),(.28,1.),
                   (-.26,1.),(-.45,.84),(-.48,.37))
        n = len(profile)
        m = round(span/.6)
        sections = [(0.,.46),(.13,.85)]
        sections.extend((.32+(span-.64)*i/m, rng.uniform(.93,1.07)) for i in range(m+1))
        sections.extend(((span-.15,.83),(span,.42)))
        for j,(x,s) in enumerate(sections):
            k = len(points)
            points.extend((x, y*s, z*h*(.65+.35*s)) for y,z in profile)
            if j:
                for i in range(n):
                    a, c = k+i,k+(i+1)%n
                    faces.append((a-n,c-n,c,a))
        faces.extend((tuple(reversed(range(n))),tuple(range(k,k+n))))
        b.mesh(points,faces,p["hedge_green"])
        hedge_fringe(b,rng,p["planter_dark"],p["summer"],span,.93,h)


def _depot_edge(root, p):
    """A clipped verge, inner dispatch fence and open parking lanes."""
    road = root.child((0., 0., 0.), radians(-2.43))
    _privet(road,p)
    # Two broken planting pockets behind the frontage, clear of the dispatch exit.
    for x, width in ((36.8,10.3), (51.7,14.1)):
        root.box((x,10.86,.117), (width,1.03,.314), p["planter_dark"])
        root.box((x,10.86,.392), (width-.10,.88,.29), p["hedge_green"])
        hedge_fringe(root.child((x-width*.5+.05,10.86,.247)), Random(int(10*x)),
                     p["planter_dark"], p["summer"], width-.10,.88,.29)
    # Pale entrance markings, low sliding gate folded to the eastern stone pier.
    for x in (10.68, 15.52):
        root.box((x,14.15,.153), (.09,6.4,.006), p["bay_white"])
    for i in range(9):
        x = 14.25+.148*i
        root.box((x,10.49,.745),(.045,.045,1.19),p["alloy"])
        root.beam((x,10.47,.28),(x+.148,10.47,1.32),.024,.023,p["alloy"])
        root.beam((x,10.51,1.32),(x+.148,10.51,.28),.024,.023,p["alloy"])
    for k in range(3):
        root.box((38.,12.75+k*3.68,.153),(12.7,.095,.006),p["bay_white"])
    # The last forecourt tree stands beyond the edge of the raised plaza.
    road.box((64.5,-31.,.06),(1.92,2.24,.20),p["planter_dark"])
    for u,v in ((62.,-8.5),(78.,-8.5),(96.,-8.5),(114.,-8.4),
                (132.,-8.2),(148.,-8.45),(150.,8.2)):
        road.box((u,v,.154),(1.30,1.22,.012),p["planter_dark"])
    # Cut a service lane between the depot perimeter and the tree row.
    for i in range(13):
        x = 48.2 + i*3.84
        root.box((x,13.2,.70),(.132,.16,1.48),p["iron_black"])
        if i<12:
            for z in (.32,1.37):
                root.box((x+1.92,13.2,z),(3.84,.08,.066),p["iron_black"])
            for k in range(1,13):
                root.box((x+k*.295,13.2,.845),(.043,.043,1.05),p["iron_black"])
    # Low workshop wings take the place of the former towers immediately
    # behind the gate. The skyline is part of the independent preview.
    for x,y,w,d,h in ((68.,30.,35.,13.,6.4),(100.,31.,21.,22.,8.4),
                      (129.,28.,29.,16.,6.1)):
        b = root.child((x,y,-.04))
        b.box((0.,0.,h/2),(w,d,h),p["depot_cream"])
        b.box((0.,0.,h+.13),(w+.38,d+.38,.26),p["plant_blue_dk"])
        for a, side, depth in ((0,w,d),(-pi/2,d,w)):
            wall = b.child((0.,0.,0.),a)
            for j in range(int(side/3.6)):
                u = j*3.6 - (int(side/3.6)-1)*1.8
                _pane(wall,u,-depth/2-.024,h-2.36,2.72,1.42,p["win_res"][j%4])
                wall.box((u,-depth/2-.045,h-1.7),(.065,.092,1.52),p["alloy"])


def _build_zone1_bagou(root, p):
    """Zone 1 (`WL_01`): Bagou Bus Hub Gatehouse, Depot Buses & West Pitched-Roof Blocks.

    Strict bounds check:
      - North of Bagou Rd: `y in [+9.6, +55.5]` (strictly `<= +60.0 m` north tile guard!).
      - West of BHG Mall: `x in [-117.5, -79.5], y in [-85.5, -30.5]` (clear of `landmark.py`).
    """
    # -------------------------------------------------------------------------
    # 1. Bagou Bus Hub Dispatch/Security Gatehouse (`x in [+16.4, +29.6], y in [+10.8, +17.6]`)
    # -------------------------------------------------------------------------
    # Meet the rotated back of the footway without a coplanar overlap.
    a = radians(-2.43)
    root.prism([(x,(11.+x*sin(a))/cos(a)) for x in (-6.,48.)]+
               [(48.,53.5),(-6.,53.5)],-.04,.15,p["granite_lt"])
    _depot_edge(root,p)

    gh = root.child((23.0, 14.2, 0.15), 0.0)
    # Recessed dark interior dispatch room + dark-grey stone exterior walls
    gh.box((0.0, 0.0, 1.62), (12.4, 5.8, 3.20), p["interior_dark"])
    gh.box((0.0, 2.95, 1.65), (13.0, 0.45, 3.30), p["gate_charcoal"])
    gh.box((-6.35, 0.0, 1.65), (0.48, 6.30, 3.30), p["gate_charcoal"])
    gh.box((6.35, 0.0, 1.65), (0.48, 6.30, 3.30), p["gate_charcoal"])
    # South road-facing stone piers & dispatch windows (`local y = -3.10`, facing -Y South!)
    gh.box((0.0, -3.05, 0.42), (13.0, 0.36, 0.84), p["gate_charcoal"])
    for px in (-6.2, -2.1, 2.1, 6.2):
        gh.box((px, -3.02, 1.65), (0.55, 0.42, 3.30), p["gate_charcoal"])
    for wx in (-4.15, 0.0, 4.15):
        _pane(gh, wx, -2.96, 0.86, 3.45, 2.15, p["shop_glass"])
        gh.box((wx, -3.00, 1.94), (0.07, 0.10, 2.15), p["bay_white"])

    # Bold Crimson-Red Fascia Signboard (`Z = 3.30..4.22 m` above Z=0.15) with white border!
    gh.box((0.0, 0.0, 3.68), (13.36, 6.66, 0.92), p["gate_charcoal"])
    gh.box((0.0, -3.35, 3.68), (8.62, 0.08, 0.84), p["hub_red"])
    for z_tr in (3.24, 4.12):
        gh.box((0.0, -3.36, z_tr), (13.44, 0.14, 0.07), p["sign_white"])
        gh.box((-6.71, 0.0, z_tr), (0.14, 6.72, 0.07), p["sign_white"])
    # White circular bus logo badge + non-mirrored South-facing (`yaw = 0.0`) 3D text!
    gh.cylinder((-3.6, -3.37, 3.68), (-3.6, -3.42, 3.68), 0.30, p["sign_white"], 16)
    gh.text_3d("北京公交巴沟场站", (0.85, -3.41, 3.68), 0.46, p["sign_white"], local_yaw=0.0, max_width=7.4, depth=0.03)

    # Blue municipal traffic/station sign plaque at SW gatehouse corner (`WL_01_axis` left!)
    root.cylinder((17.4, 10.55, 0.15), (17.4, 10.55, 2.75), 0.045, p["alloy"], 8)
    root.box((17.4, 10.52, 2.38), (1.08, 0.05, 0.68), p["traffic_blue"])
    root.box((17.4, 10.49, 2.38), (1.00, 0.02, 0.60), p["sign_white"])
    root.box((17.4, 10.48, 2.38), (0.94, 0.02, 0.54), p["traffic_blue"])

    # Stone depot entrance pillars (`x = +10.2` and `+16.0`, `y = +10.8`) & low bamboo/wicker screen
    for gx in (10.2, 16.0):
        root.box((gx, 10.85, 1.05), (0.68, 0.68, 1.80), p["granite_lt"])
        root.box((gx, 10.85, 2.00), (0.80, 0.80, 0.12), p["bay_white"])
    root.box((14.8, 10.92, 0.62), (1.43, 0.60, 0.94), p["west_tan"])

    # Keep the shade and folded gate clear of the first bus windscreen.
    px_u, py_u = 15.2, 10.56
    root.cylinder((px_u, py_u, 0.15), (px_u, py_u, 2.72), 0.04, p["alloy"], 10)
    n_seg = 8
    r_um = 1.21
    apex = (px_u, py_u, 2.78)
    for k in range(n_seg):
        a0, a1 = k * 2.0 * pi / n_seg, (k + 1) * 2.0 * pi / n_seg
        p0 = (px_u + r_um * cos(a0), py_u + r_um * sin(a0), 2.18)
        p1 = (px_u + r_um * cos(a1), py_u + r_um * sin(a1), 2.18)
        root.poly3d((apex, p0, p1), p["parasol_white"])
        root.beam(apex,p0,.023,.023,p["alloy"])
        root.quad(p1,p0,(p0[0],p0[1],2.024),(p1[0],p1[1],2.024),p["parasol_white"])

    # 3 Parked Yellow-and-White Beijing City Buses inside Depot Yard (visible at left of `Main`!)
    for bx, by, byaw in ((13.46,18.02,-pi*.497),(37.8,14.59,pi),(38.3,18.27,pi)):
        traffic.bus(root.child((bx,by,.15),byaw), p["fleet"],
                    p["bus_yellow"],p["bus_white"],p["bus_yellow"],length=11.64)

    # Cream 2-Story Bus Terminal Building (`y in [+28.5, +45.5]`, strictly `<= +58.0`!) & perimeter wall
    tb = root.child((25.0, 37.0, 0.15), 0.0)
    tb.box((0.0, 0.0, 4.10), (42.0, 17.0, 8.20), p["depot_cream"])
    tb.box((0.0, -8.55, 8.32), (42.6, 0.45, 0.28), p["beige_stone"])
    for c_i in range(9):
        xc = -17.6 + c_i * 4.4
        _pane(tb, xc, -8.52, 1.35, 2.55, 1.95, p["win_res"][c_i % 4])
        _pane(tb, xc, -8.52, 4.85, 2.55, 1.95, p["win_res"][(c_i + 1) % 4])
    # Depot perimeter wall & far-left steel lattice tower (`(28.5, 25.0)` -> inside left edge of Main!)
    root.box((38.0, 22.0, 1.35), (20.0, 0.32, 2.40), p["depot_cream"])
    lt_x, lt_y = 28.5, 25.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            root.beam((lt_x + sx * 1.35, lt_y + sy * 1.35, 0.15), (lt_x + sx * 0.38, lt_y + sy * 0.38, 21.5), 0.10, 0.10, p["alloy"])
    for hz in (4.5, 9.0, 13.5, 18.0, 21.4):
        w_hz = 2.7 - 1.8 * (hz / 22.0)
        root.box((lt_x, lt_y, hz), (w_hz, w_hz, 0.10), p["alloy"])


    # -------------------------------------------------------------------------
    # 2. West of BHG Mall: Two 6F Warm Brown-Brick Pitched-Roof Residential Blocks
    #    (`x in [-118.0, -79.0], y in [-86.0, -30.0]`, visible on far right of `WL_01_facade`!)
    # -------------------------------------------------------------------------
    for idx_w, (wx, wy, ww, wd, wyaw) in enumerate((
        (-99.0, -74.0, 22.0, 15.5, 0.08),
        (-100.0, -45.5, 24.0, 15.5, -0.10),
    )):
        wb = root.child((wx, wy, 0.15), wyaw)
        bh = 6 * 3.15  # 18.90 m
        wb.box((0.0, 0.0, bh * 0.5), (ww - 0.4, wd - 0.4, bh), p["interior_dark"])
        # Four brick facades with recessed dark window bays & tan vertical framing pilasters
        for f_idx, (fx, fy, fspan) in enumerate(((0.0, -wd * 0.5, ww), (ww * 0.5, 0.0, wd), (0.0, wd * 0.5, ww), (-ww * 0.5, 0.0, wd))):
            fs = wb.child((fx, fy, 0.0), f_idx * pi * 0.5)
            fs.box((0.0, 0.10, bh * 0.5), (fspan, 0.22, bh), p["west_brown"])
            nb = max(3, round(fspan / 3.8))
            bm = fspan / nb
            for b_i in range(nb):
                ub = (b_i + 0.5) * bm - 0.5 * fspan
                fs.box((ub - 0.5 * bm, -0.04, bh * 0.5), (0.48, 0.16, bh), p["west_tan"])
                for fl in range(6):
                    _pane(fs, ub, -0.02, 0.85 + fl * 3.15, bm * 0.56, 1.95, p["win_res"][(b_i + fl) % 4])
            fs.box((0.0, -0.08, bh + 0.12), (fspan + 0.5, 0.28, 0.24), p["west_tan"])

        # Steep pitched gable roof + attic clerestory monitor (`Z = 18.9..22.1 m`)
        ridge_z = bh + 2.85
        hw, hd = ww * 0.5 + 0.35, wd * 0.5 + 0.35
        wb.quad((-hw, -hd, bh), (hw, -hd, bh), (hw, 0.0, ridge_z), (-hw, 0.0, ridge_z), p["roof_slate"])
        wb.quad((hw, hd, bh), (-hw, hd, bh), (-hw, 0.0, ridge_z), (hw, 0.0, ridge_z), p["roof_slate"])
        for sgn in (-1.0, 1.0):
            gx = sgn * (ww * 0.5 - 0.05)
            pts = ((gx, -wd * 0.5, bh), (gx, wd * 0.5, bh), (gx, 0.0, ridge_z))
            wb.poly3d(pts if sgn > 0 else tuple(reversed(pts)), p["west_brown"])
        wb.box((0.0, 0.0, bh + 1.45), (ww * 0.55, 4.2, 2.2), p["west_brown"])
        wb.box((0.0, 0.0, bh + 2.62), (ww * 0.58, 4.6, 0.18), p["roof_slate"])


def _wanquan_dormer_slab(wl2, p, xc, yc, length_x, depth_y, floors, seed):
    """Wanquan Xinxin Jiayuan 6-7F red-brick, white-sun-bay & pitched dormer-roof slab (`老虎窗板楼`).

    Long axis runs East-West (`X_wl2`), so:
      - West Gable End-Wall (`x_wl2 = xc - length_x/2`) faces `-X_wl2` toward Wanliu Middle Rd!
      - Long South Facade (`y_wl2 = yc - depth_y/2`) faces `-Y_wl2` toward the `WanliuAve` camera,
        displaying full-height projecting white enclosed sun-bay balconies & triangular roof dormers!
    """
    rng = Random(seed)
    step = 3.05
    eave_z = floors * step  # 18.30 m for 6F, 21.35 m for 7F
    ridge_z = eave_z + 3.95
    blk = wl2.child((xc, yc, 0.15))

    # Recessed dark interior core & floor slabs
    blk.box((0.0, 0.0, eave_z * 0.5), (length_x - 0.5, depth_y - 0.5, eave_z - 0.08), p["interior_dark"])
    for fl in range(floors):
        blk.box((0.0, 0.0, fl * step + 0.12), (length_x - 0.25, depth_y - 0.25, 0.20), p["floor_slab"])

    # West & East Dark-Slate Insulated Gable End-Walls (`WL_02_axis` & `WL_02_facade` signature!)
    hx, hy = length_x * 0.5, depth_y * 0.5
    for sgn in (-1.0, 1.0):
        xw = sgn * hx
        blk.box((xw - sgn * 0.12, 0.0, eave_z * 0.5), (0.24, depth_y, eave_z), p["gable_slate"])
        # Symmetrical triangular gable peak up to `ridge_z`
        p_a = (xw, -hy, eave_z)
        p_b = (xw, hy, eave_z)
        p_top = (xw, 0.0, ridge_z)
        blk.poly3d((p_a, p_b, p_top) if sgn > 0 else (p_b, p_a, p_top), p["gable_slate"])
        # Crisp white raking gable cornice & horizontal eave return trim!
        blk.beam((xw - sgn * 0.04, -hy - 0.35, eave_z - 0.05), (xw - sgn * 0.04, 0.0, ridge_z + 0.12), 0.26, 0.22, p["bay_white"])
        blk.beam((xw - sgn * 0.04, hy + 0.35, eave_z - 0.05), (xw - sgn * 0.04, 0.0, ridge_z + 0.12), 0.26, 0.22, p["bay_white"])
        # Corner terracotta-red brick pilaster transition at SW & NW corners
        for sy_c in (-1.0, 1.0):
            blk.box((xw - sgn * 0.35, sy_c * (hy - 0.42), eave_z * 0.5), (0.72, 0.86, eave_z), p["wanquan_red"])

    # Steep Dark-Slate Double-Pitched Roof (`Z = eave_z .. ridge_z`)
    oh_x, oh_y = hx + 0.38, hy + 0.45
    blk.quad((-oh_x, -oh_y, eave_z - 0.08), (oh_x, -oh_y, eave_z - 0.08), (oh_x, 0.0, ridge_z), (-oh_x, 0.0, ridge_z), p["roof_slate"])
    blk.quad((oh_x, oh_y, eave_z - 0.08), (-oh_x, oh_y, eave_z - 0.08), (-oh_x, 0.0, ridge_z), (oh_x, 0.0, ridge_z), p["roof_slate"])
    blk.box((0.0, 0.0, ridge_z + 0.06), (length_x + 0.80, 0.28, 0.16), p["bay_white"])

    # South & North Long Facades: Terracotta Red-Brick Piers + Projecting White Sun-Bay Balconies + Dormers!
    n_units = max(4, round(length_x / 9.2))
    unit_w = length_x / n_units
    for f_sgn, f_yaw in ((-1.0, 0.0), (1.0, pi)):
        f_sc = blk.child((0.0, f_sgn * hy, 0.0), f_yaw)
        f_sc.box((0.0, -0.10, eave_z - 0.06), (length_x + 0.76, 0.36, 0.20), p["bay_white"])

        for u_i in range(n_units):
            uc = (u_i + 0.5) * unit_w - 0.5 * length_x
            bay_w = unit_w * 0.54
            side_w = (unit_w - bay_w) * 0.5

            # Flanking terracotta-red brick wall strips + recessed side casement windows + AC units
            for s_side in (-1.0, 1.0):
                us = uc + s_side * (bay_w * 0.5 + side_w * 0.5)
                f_sc.box((us, 0.10, eave_z * 0.5), (side_w, 0.22, eave_z), p["wanquan_red"])
                for fl in range(floors):
                    zb = fl * step
                    _pane(f_sc, us, -0.02, zb + 0.92, side_w * 0.62, 1.58, p["win_res"][(u_i + fl) % 4])
                    f_sc.box((us, -0.06, zb + 0.86), (side_w * 0.70, 0.14, 0.10), p["bay_white"])
                    # Exterior white split-AC condenser box below side windows
                    if fl >= 1 and (fl + u_i + (s_side > 0)) % 2 == 0:
                        f_sc.box((us, -0.20, zb + 0.45), (0.76, 0.30, 0.50), p["ac_white"])

            # Full-Height Projecting White Multi-Pane Enclosed Sun-Bay Balcony (`白色凸窗阳台`)!
            bay_d = 0.88
            for fl in range(floors):
                zb = fl * step
                # White spandrel apron & white corner/center mullions
                f_sc.box((uc, -bay_d * 0.5, zb + 0.44), (bay_w, bay_d, 0.86), p["bay_white" if fl % 2 == 0 else "wanquan_red_dk"])
                f_sc.box((uc, -bay_d * 0.5, zb + step - 0.06), (bay_w + 0.08, bay_d + 0.08, 0.12), p["bay_white"])
                _pane(f_sc, uc, -bay_d - 0.01, zb + 0.88, bay_w - 0.12, step - 0.96, p["win_res"][(fl + u_i) % 4])
                # Side return glass of projecting sun-bay
                for sb in (-1.0, 1.0):
                    xb = uc + sb * (bay_w * 0.5 - 0.04)
                    f_sc.box((xb, -bay_d + 0.04, zb + 1.92), (0.09, 0.10, step - 0.94), p["bay_white"])
                    ret_sc = f_sc.child((uc + sb * bay_w * 0.5, -bay_d * 0.5, 0.0), sb * pi * 0.5)
                    _pane(ret_sc, 0.0, -0.01, zb + 0.88, bay_d - 0.08, step - 0.96, p["win_res"][fl % 4])
                for m_k in (-0.33, 0.0, 0.33):
                    f_sc.box((uc + m_k * bay_w, -bay_d - 0.03, zb + 1.92), (0.07, 0.07, step - 0.94), p["bay_white"])
                if rng.random() < 0.28:
                    _pane(f_sc, uc, -bay_d + 0.06, zb + 0.92, bay_w - 0.26, step - 1.06, p["curtain_linen"])

            # Crown of sun-bay: crisp white polygonal/pitched attic bay cap above eave (`Z = eave_z..eave_z+1.35 m`)!
            f_sc.box((uc, -bay_d * 0.45, eave_z + 0.42), (bay_w, bay_d * 0.9, 0.84), p["bay_white"])
            _pane(f_sc, uc, -bay_d * 0.90 - 0.02, eave_z + 0.12, bay_w - 0.36, 0.62, p["win_res"][0])
            f_sc.beam((uc - bay_w * 0.52, -bay_d * 0.92, eave_z + 0.82), (uc, -bay_d * 0.92, eave_z + 1.38), 0.16, 0.16, p["bay_white"])
            f_sc.beam((uc + bay_w * 0.52, -bay_d * 0.92, eave_z + 0.82), (uc, -bay_d * 0.92, eave_z + 1.38), 0.16, 0.16, p["bay_white"])

            # White Triangular Gable Dormer Window (`老虎窗`) set higher up on the dark pitched roof!
            for d_off in (-unit_w * 0.36, unit_w * 0.36) if u_i % 2 == 0 else (unit_w * 0.46,):
                ud = uc + d_off
                if abs(ud) > hx - 2.2:
                    continue
                yd = 1.85  # recessed onto the roof slope (+Y in f_sc)
                zd = eave_z + 1.15
                f_sc.box((ud, yd + 0.65, zd + 0.52), (1.62, 1.55, 1.04), p["bay_white"])
                _pane(f_sc, ud, yd - 0.14, zd + 0.12, 1.10, 0.78, p["win_res"][2])
                # Mini dark-slate pitched dormer roof + white triangular gable rakes
                p_dl = (ud - 0.92, yd - 0.16, zd + 1.02)
                p_dr = (ud + 0.92, yd - 0.16, zd + 1.02)
                p_dt = (ud, yd - 0.16, zd + 1.66)
                f_sc.poly3d((p_dr, p_dl, p_dt), p["bay_white"])
                f_sc.beam(p_dl, p_dt, 0.14, 0.13, p["bay_white"])
                f_sc.beam(p_dr, p_dt, 0.14, 0.13, p["bay_white"])
                f_sc.quad(p_dl, (ud - 0.92, yd + 1.6, zd + 1.02), (ud, yd + 1.6, zd + 1.66), p_dt, p["roof_slate"])
                f_sc.quad((ud + 0.92, yd + 1.6, zd + 1.02), p_dr, p_dt, (ud, yd + 1.6, zd + 1.66), p["roof_slate"])


def _chinese_lantern(scope, p, x, y, z):
    """Festive crimson-red Chinese palace lantern (`红灯笼`) with gold caps & tassel."""
    scope.cylinder((x, y, z + 0.34), (x, y, z + 0.62), 0.02, p["festive_gold"], 6)
    scope.cylinder((x, y, z + 0.25), (x, y, z + 0.34), 0.24, p["festive_gold"], 14)
    # Rounded red lantern body via 3 stacked rings
    scope.cylinder((x, y, z + 0.12), (x, y, z + 0.25), 0.44, p["festive_red"], 16, r2=0.32)
    scope.cylinder((x, y, z - 0.12), (x, y, z + 0.12), 0.50, p["festive_red"], 16)
    scope.cylinder((x, y, z - 0.25), (x, y, z - 0.12), 0.32, p["festive_red"], 16, r2=0.44)
    scope.cylinder((x, y, z - 0.33), (x, y, z - 0.25), 0.24, p["festive_gold"], 14)
    scope.cylinder((x, y, z - 0.56), (x, y, z - 0.33), 0.055, p["festive_red"], 8)


def _build_zone2_wanliu_ave(root, p):
    """Zone 2 (`WL_02`): Wanliu Middle Rd East Red-Brick Dormer Slabs & West Sky-Blue Plant."""
    wl2 = root.child((111.7, -358.5, 0.0), radians(-7.43))

    # Ground aprons behind East & West sidewalks (`Z_top = +0.15 m`, clear of `x_wl2 in [-14, +14]`)
    wl2.box((49.0, 56.0, 0.075), (68.0, 184.0, 0.15), p["granite_lt"])
    wl2.box((-43.0, 56.0, 0.075), (56.0, 184.0, 0.15), p["granite_lt"])

    # -------------------------------------------------------------------------
    # 1. East Side: 4 Staggered Wanquan Xinxin Jiayuan Red-Brick Pitched-Roof Dormer Slabs
    #    (`x_wl2 in [+19.0, +76.0], y_wl2 in [-20.0, +142.0]`)
    # -------------------------------------------------------------------------
    _wanquan_dormer_slab(wl2, p, 41.5, -10.5, 42.0, 14.4, 6, seed=301)
    _wanquan_dormer_slab(wl2, p, 44.5, 45.2, 48.0, 14.8, 7, seed=302)
    _wanquan_dormer_slab(wl2, p, 42.0, 88.5, 45.0, 14.4, 6, seed=303)
    _wanquan_dormer_slab(wl2, p, 41.0, 131.0, 43.0, 14.4, 6, seed=304)

    # Deep winter planting inside the courtyard, behind the roadside rail.
    # Leave a continuous driveway from the barrier (y=17.5..23.2).
    rng = Random(581)
    wl2.box((27.6,6.15,.166),(17.6,16.2,.032),p["planter_dark"])
    for x,y,h,w in ((19.4,.1,5.7,1.82),(20.2,3.7,7.4,2.02),
                    (19.1,8.1,6.9,1.86),(22.9,10.2,8.4,2.21),
                    (25.6,2.9,6.2,2.17),(26.1,6.1,9.8,2.03),
                    (29.3,10.8,5.7,2.4),(32.3,2.1,7.6,2.22)):
        evergreen_cypress(wl2.child((x,y,.15)),rng,p["west_brown"],p["winter"],h,w)
    for x,y,s in ((21.6,13.4,1.19),(24.7,.2,1.11),(34.4,8.1,1.23),
                  (42.7,3.2,1.03),(48.3,7.4,1.12),(54.6,12.8,1.0)):
        winter_street_tree(wl2.child((x,y,.15)),rng,p["west_brown"],p["gate_charcoal"],s)

    # Classical Grey-Brick Pitched-Roof Community Gatehouse (`x_wl2 = +16.1, y_wl2 = +13.4`)
    # Gable pediment faces `-X_wl2` toward Wanliu Middle Road (`WL_02_axis` right & `WL_02_facade` center!)
    cgh = wl2.child((16.1, 13.4, 0.15), -pi * 0.5)  # local -Y faces -X_wl2 (West toward road!)
    cgh.box((0.0, 0.0, 1.48), (3.90, 3.80, 2.92), p["grey_brick"])
    cgh.box((0.0, 0.0, 1.45), (3.40, 3.30, 2.80), p["interior_dark"])
    for sx in (-1.82, 1.82):
        for sy in (-1.78, 1.78):
            cgh.box((sx, sy, 1.48), (0.32, 0.32, 2.94), p["bay_white"])
    # Wide white-framed guardhouse sliding windows facing road (`local y = -1.91`) & driveway (`local x = +1.96`)
    cgh.box((0.,-1.928,1.725),(2.61,.052,1.78),p["interior_dark"])
    _pane(cgh, 0.0, -1.976, 0.85, 2.55, 1.75, p["shop_glass"])
    for u in (-1.30,0.,1.30):
        cgh.box((u,-1.987,1.72),(.079,.096,1.79),p["bay_white"])
    for z in (.82,2.64):
        cgh.box((0.,-1.98,z),(2.75,.18,.10),p["bay_white"])
    # Double-pitched dark-slate roof with crisp white triangular gable pediment facing the avenue!
    e_z, r_z = 2.94, 3.98
    cgh.poly3d(((2.10, -2.12, e_z), (-2.10, -2.12, e_z), (0.0, -2.12, r_z)), p["grey_brick"])
    cgh.beam((-2.25, -2.15, e_z - 0.04), (0.0, -2.15, r_z + 0.08), 0.22, 0.18, p["bay_white"])
    cgh.beam((2.25, -2.15, e_z - 0.04), (0.0, -2.15, r_z + 0.08), 0.22, 0.18, p["bay_white"])
    cgh.box((0.0, -2.14, e_z - 0.02), (4.40, 0.18, 0.14), p["bay_white"])
    cgh.quad((-2.25, -2.22, e_z - 0.04), (-2.25, 2.22, e_z - 0.04), (0.0, 2.22, r_z + 0.06), (0.0, -2.22, r_z + 0.06), p["roof_slate"])
    cgh.quad((2.25, 2.22, e_z - 0.04), (2.25, -2.22, e_z - 0.04), (0.0, -2.22, r_z + 0.06), (0.0, 2.22, r_z + 0.06), p["roof_slate"])

    # Vehicle Entrance Barrier, Gate Posts & Two Red Chinese Lanterns (`y_wl2 in [+17.2, +23.6]`)
    for gy in (17.5, 23.2):
        wl2.box((15.0, gy, 1.55), (0.58, 0.58, 2.80), p["gate_charcoal"])
        wl2.box((15.0, gy, 3.02), (0.70, 0.70, 0.12), p["bay_white"])
        wl2.beam((15.0, gy, 3.08), (14.45, gy, 3.62), 0.06, 0.06, p["iron_black"])
        _chinese_lantern(wl2, p, 14.42, gy, 3.28)
    # Yellow automatic boom-gate cabinet & barrier arm + blue residential entry plaque
    wl2.box((15.35, 18.25, 0.68), (0.38, 0.42, 1.06), p["bus_yellow"])
    wl2.beam((15.35, 18.35, 1.05), (15.35, 22.4, 1.12), 0.07, 0.09, p["sign_white"])
    wl2.box((14.65, 24.4, 1.55), (0.08, 1.15, 0.72), p["traffic_blue"])

    # Two Festive Red Sphere/Drum Ornaments on East Sidewalk (`x_wl2 = +12.1, y_wl2 in (+9.8, +12.2)`)
    for sy_orb, tilt in ((9.8, 0.18), (12.2, -0.14)):
        orb = wl2.child((12.1, sy_orb, 0.15), tilt)
        orb.cylinder((-0.26, 0.0, 0.44), (0.26, 0.0, 0.44), 0.44, p["festive_red"], 18)
        orb.cylinder((-0.31, 0.0, 0.44), (-0.25, 0.0, 0.44), 0.36, p["festive_gold"], 16)
        orb.cylinder((0.25, 0.0, 0.44), (0.31, 0.0, 0.44), 0.36, p["festive_gold"], 16)
        orb.box((0.0, 0.0, 0.08), (0.48, 0.54, 0.16), p["festive_gold"])

    # Low Dark Planter Retaining Wall (`y_wl2 in [-25.0, +8.8]`) & Wrought-Iron Perimeter Fence
    wl2.box((14.35, -8.1, 0.52), (0.68, 33.8, 0.74), p["planter_dark"])
    wl2.box((14.35, -8.1, 0.94), (0.58, 33.4, 0.14), p["hedge_green"])
    hedge_fringe(wl2.child((14.35,8.58,.87),-pi/2),rng,p["planter_dark"],
                 p["winter"],33.36,.58,.14)
    for fy_a, fy_b in ((-25.0, 10.5), (24.5, 95.0)):
        n_f = int((fy_b - fy_a) / 2.2)
        for k in range(n_f):
            ya = fy_a + k * 2.2
            ym = ya + 1.1
            wl2.box((15.2, ya, 1.15), (0.10, 0.10, 2.00), p["iron_black"])
            wl2.box((15.2, ym, 1.98), (0.05, 2.16, 0.05), p["iron_black"])
            for p_i in range(7):
                wl2.box((15.2, ya + 0.28 + p_i * 0.27, 1.12), (0.025, 0.025, 1.72), p["iron_black"])

    # -------------------------------------------------------------------------
    # 2. West Side: Sky-Blue Municipal Heating Plant & 4 Tall Silver Flue Chimneys
    #    (`x_wl2 in [-66.0, -14.5], y_wl2 in [+8.0, +68.0]`, `WL_02_axis` left!)
    # -------------------------------------------------------------------------
    # Main 2-3F Sky-Blue Boiler & Utility Plant Hall (`x_wl2 in [-56.0, -18.5], y_wl2 in [+14.0, +54.0]`)
    wl2.box((-37.25, 34.0, 5.20), (37.5, 40.0, 10.10), p["plant_blue"])
    wl2.box((-37.25, 34.0, 10.35), (38.1, 40.6, 0.30), p["alloy"])
    # Upper cylindrical grey equipment drum / monitor skylight on roof (`WL_02_axis` below chimneys!)
    wl2.cylinder((-25.5, 45.0, 10.45), (-25.5, 45.0, 12.65), 5.6, p["grey_brick"], 20)
    wl2.box((-34.5, 26.0, 11.45), (12.0, 10.0, 2.10), p["sky_glass"][1])

    # East & South industrial window grids on the sky-blue heating plant
    pe = wl2.child((-18.5, 34.0, 0.0), pi * 0.5)  # local -Y faces +X_wl2 East toward road
    ps = wl2.child((-29.5, 14.0, 0.0), 0.0)       # local -Y faces -Y_wl2 South toward camera!
    for c_i in range(6):
        uc = -14.0 + c_i * 5.6
        _pane(pe, uc, -0.04, 6.45, 2.45, 1.75, p["win_res"][c_i % 4])
        _pane(pe, uc, -0.04, 2.35, 2.45, 1.75, p["win_res"][(c_i + 1) % 4])
    for c_i in range(4):
        uc = -8.5 + c_i * 5.6
        _pane(ps, uc, -0.04, 6.45, 2.25, 1.65, p["win_res"][c_i % 4])
        _pane(ps, uc, -0.04, 2.35, 2.25, 1.65, p["win_res"][(c_i + 2) % 4])

    # North 2-3F Sky-Blue Auxiliary Office Wing (`x_wl2 in [-36.0, -16.5], y_wl2 in [+56.5, +69.5]`)
    wl2.box((-26.25, 63.0, 4.75), (19.5, 13.0, 9.20), p["plant_blue_dk"])
    wl2.box((-26.25, 63.0, 9.45), (19.9, 13.4, 0.24), p["alloy"])
    aux_s = wl2.child((-26.25, 56.5, 0.0), 0.0)
    for ux in (-5.0, 0.0, 5.0):
        _pane(aux_s, ux, -0.04, 5.85, 2.1, 1.55, p["win_res"][1])
        _pane(aux_s, ux, -0.04, 2.25, 2.1, 1.55, p["win_res"][2])

    # 4 Tall Slender Brushed-Silver Stainless-Steel Flue Chimneys (`Z = 10.2..25.8 m`)!
    # Aligned inside `WanliuAve` left sky frustum (`|x_wl2|/y_wl2 = 0.44..0.69 < 0.9325`)!
    for idx_c, (cx, cy) in enumerate((
        (-28.5, 41.5),
        (-26.4, 44.2),
        (-24.3, 47.0),
        (-22.2, 50.0),
    )):
        top_z = 25.85 - idx_c * 0.15
        wl2.cylinder((cx, cy, 10.20), (cx, cy, top_z), 0.62, p["chimney_silver"], 18)
        for rz in (13.8, 17.8, 21.8, top_z - 0.18):
            wl2.cylinder((cx, cy, rz - 0.08), (cx, cy, rz + 0.08), 0.69, p["iron_black"], 18)
        wl2.cylinder((cx, cy, top_z - 0.05), (cx, cy, top_z + 0.22), 0.54, p["iron_black"], 16)

    # Compound Entrance: Rusticated Beige Stone Gate Piers, Sliding Iron Gate & Cantilevered Beige Canopy
    for gy in (20.8, 29.8):
        wl2.box((-14.85, gy, 1.75), (0.92, 0.92, 3.20), p["beige_stone"])
        wl2.box((-14.85, gy, 3.44), (1.08, 1.08, 0.18), p["depot_cream"])
        wl2.cylinder((-14.85, gy, 3.55), (-14.85, gy, 3.85), 0.20, p["sign_white"], 12)
    # Sliding black wrought-iron vehicle gate (`y_wl2 in [+21.4, +29.2], x_wl2 = -14.9`)
    wl2.box((-14.92, 25.3, 0.28), (0.10, 7.8, 0.14), p["iron_black"])
    wl2.box((-14.92, 25.3, 1.82), (0.10, 7.8, 0.10), p["iron_black"])
    for b_i in range(23):
        wl2.box((-14.92, 21.55 + b_i * 0.34, 1.06), (0.04, 0.04, 1.52), p["iron_black"])
    # Compound south wrought-iron fence & low stone wall (`y_wl2 in [-16.0, +20.2]`)
    wl2.box((-14.85, 2.1, 0.52), (0.44, 36.2, 0.74), p["beige_stone"])
    for b_i in range(44):
        wl2.box((-14.85, -15.6 + b_i * 0.80, 1.45), (0.04, 0.04, 1.15), p["iron_black"])
    wl2.box((-14.85, 2.1, 2.02), (0.06, 36.2, 0.06), p["iron_black"])

    # Cantilevered Flat Warm-Beige Gatehouse Canopy (`x_wl2 in [-22.6, -15.1], y_wl2 in [+29.8, +37.4]`)
    wl2.box((-19.2, 33.6, 1.95), (7.2, 7.0, 3.60), p["interior_dark"])
    wl2.box((-19.2, 33.6, 1.95), (7.0, 6.8, 3.55), p["beige_stone"])
    _pane(wl2.child((-19.2, 30.15, 0.0), 0.0), 0.5, -0.04, 0.95, 4.2, 2.2, p["shop_glass"])
    _pane(wl2.child((-15.65, 33.6, 0.0), pi * 0.5), 0.0, -0.04, 0.95, 4.4, 2.2, p["shop_glass"])
    wl2.box((-18.7, 33.0, 4.02), (7.2, 8.2, 0.76), p["depot_cream"])
    wl2.box((-18.7, 33.0, 4.44), (7.4, 8.4, 0.12), p["beige_stone"])

    # Tall Tapered Brushed-Silver Flagpole (`x_wl2 = -14.8, y_wl2 = +19.5, Z = 0.15..17.8 m`)!
    wl2.box((-14.8, 19.5, 0.35), (0.55, 0.55, 0.40), p["granite_lt"])
    wl2.cylinder((-14.8, 19.5, 0.55), (-14.8, 19.5, 17.85), 0.11, p["chimney_silver"], 12, r2=0.045)
    wl2.cylinder((-14.8, 19.5, 17.85), (-14.8, 19.5, 18.02), 0.09, p["festive_gold"], 10)

    # Northern West-Side Residential Pitched-Roof Gable Blocks (`y_wl2 in [+78.0, +140.0]`)
    _wanquan_dormer_slab(wl2, p, -41.0, 86.0, 42.0, 14.2, 6, seed=311)
    _wanquan_dormer_slab(wl2, p, -42.0, 128.0, 42.0, 14.2, 6, seed=312)


def build_blocks(ir, root):
    """Assemble disjoint Bagou Rd and Wanliu Middle Rd urban blocks."""
    p = _palette(ir)
    _build_zone1_bagou(root, p)
    _build_zone2_wanliu_ave(root, p)
