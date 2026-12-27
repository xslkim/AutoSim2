"""G6 Expressway East Service Rd Home-Furnishing Mall District (g6-east) urban blocks.

Clean-room procedural DistrictIR architecture in local axis-aligned ENU metres:
  origin = (-7940.0, 10032.0, 0.0), rotation_deg = 0.0
  +X = East (m), +Y = North (m), +Z = Up (m, building parcel datum = +0.14 m).
  Hard tile [-8, 10] bounds in local XY: x in [-58.8, +210.0], y in [-30.8, +260.0].

Diagonal corridor frame (`corridor = root.child((0, 0, 0), radians(24.0))`):
  +Y_c (s) = NNW along G6 East Service Road (azimuth 336 deg)
  +X_c (u) = ENE into the East commercial/residential parcels (u >= +24.5; canopy to +21.5).

Key landmarks (matching QH_02_facade):
  1. Red Star Macalline Global Home Furnishing Exhibition Center (红星美凯龙全球家居博览中心 · MACALLINE):
     - Main volume u in [+25.5, +82.0], s in [-12.0, +86.0], z0 = +0.14 m to Z = +27.8 m.
     - Ground-floor setback retail colonnade (u_front = +27.2) with dark charcoal brand signband
       (KOHLER 科勒, 国际家居馆, 睡眠中心, 智能卫浴), clear-glass showrooms with lit interiors,
       bright white/blue main mall entrance portal, projecting steel-and-glass canopy (u in
       [+21.5, +27.2], s in [+10.0, +46.0]) with sky-blue 3D canopy fascia characters, and
       projecting dark OPPEIN showroom wing on the SE end.
     - True 3D sculptural faceted pearl-white diamond-quilted upper facade (approx. 1.86 m
       diagonal diamond grid of folded off-centre rhombuses projecting 0.28 m
       outward + recessed diamond apertures + serrated diamond-tip parapet crest), with
       royal-blue & champagne-bronze upper-frieze 3D signage.
  2. NNW Background Residential High-Rise Skyline (s in [+92, +174]):
     - 2-story red/charcoal retail street podium (s in [+92, +138], u in [+25.5, +36.0]).
     - Tower 1 (21F, Z = +0.14..+63.5 m, cream-beige with terracotta vertical stripes).
     - Tower 2 (19F, Z = +0.14..+57.5 m, warm sand-ochre high-rise apartment slab) + avenue closure.
     - East second-row mid-rise backdrop blocks (u in [+92, +126], Z = +0.14..+42.0 m).
"""

from __future__ import annotations

import math
from beijing_assets.storefront import display
from random import Random

from shapely.geometry import Polygon, box as shapely_box


Z0 = 0.14


def _palette(ir):
    def m(name, color, kind="plain", rough=0.58, metal=0.0, emit=0.0):
        return ir.mat("G6E_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Ground & sitework
        "parcel_pave": m("parcel_pave", "#8e8d87", "stone", 0.76),
        "parcel_dark": m("parcel_dark", "#6b6c67", "stone", 0.74),
        "service_lane": m("service_lane", "#46494d", "asphalt", 0.84),
        "curb": m("curb_stone", "#9e9d96", "stone", 0.70),
        "hedge": m("winter_hedge", "#46543b", "leaf", 0.82),
        # Red Star Macalline 3D diamond-quilted facade
        "dia_lit": m("diamond_pearl_lit", "#f0efe9", "metal", 0.40, 0.18),
        "dia_mid": m("diamond_pearl_mid", "#e7e5dd", "metal", 0.42, 0.18),
        "dia_shade": m("diamond_warm_shade", "#dfddd5", "metal", 0.44, 0.18),
        "dia_vent": m("diamond_vent_dark", "#8596a2", "metal", 0.48, 0.36),
        "dia_frame": m("diamond_trim_frame", "#d5d4cc", "metal", 0.36, 0.28),
        # Macalline podium, travertine wing, canopy & showrooms
        "travertine": m("tan_travertine", "#c8b89e", "stone", 0.64),
        "travertine_trim": m("travertine_trim", "#d6c8b0", "stone", 0.58),
        "arcade_dark": m("arcade_signband", "#262a30", "metal", 0.40, 0.45),
        "bronze_mullion": m("bronze_mullion", "#3a3632", "metal", 0.42, 0.50),
        "portal_white": m("portal_white", "#f2f3f5", "paint", 0.28, 0.06, 0.14),
        "portal_blue": m("portal_blue", "#2d6cb4", "paint", 0.30, 0.08, 0.08),
        "canopy_steel": m("canopy_steel", "#c4cbd0", "metal", 0.30, 0.68),
        "canopy_glass": m("canopy_glass", "#9fc4be", "glass", 0.08, 0.05),
        "clear_glass": m("showroom_glass", "#9ab7c4", "glass", 0.07, 0.05),
        "interior_dark": m("interior_dark", "#1e2329", "plain", 0.84),
        "interior_warm": m("interior_warm", "#dfd2ba", "plain", 0.56, 0.0, 0.22),
        "interior_wood": m("interior_wood", "#967252", "plain", 0.66),
        # Upper & lower signage
        "sign_royal_blue": m("sign_royal_blue", "#2c4e86", "paint", 0.28, 0.10, 0.06),
        "sign_sky_blue": m("sign_sky_blue", "#3382c8", "paint", 0.28, 0.08, 0.10),
        "sign_champagne": m("sign_champagne", "#9a7d52", "metal", 0.30, 0.58, 0.05),
        "sign_gold": m("sign_gold", "#d4a84f", "metal", 0.28, 0.64, 0.08),
        "sign_white": m("sign_white", "#f4f5f7", "paint", 0.25, 0.04, 0.16),
        "retail_red": m("retail_red", "#a83330", "paint", 0.34, 0.08, 0.06),
        # Background residential high-rises & second-row blocks
        "t1_cream": m("t1_cream", "#dfd6c7", "concrete", 0.70),
        "t1_stripe": m("t1_terracotta", "#8f5d48", "stone", 0.74),
        "t1_trim": m("t1_trim", "#ece6da", "concrete", 0.64),
        "t2_sand": m("t2_sand_ochre", "#cbb295", "concrete", 0.72),
        "t2_accent": m("t2_ochre_deep", "#9e7356", "stone", 0.74),
        "bg_stone": m("bg_stone", "#c5c0b4", "stone", 0.68),
        "bg_grey": m("bg_grey", "#94979a", "concrete", 0.74),
        "concrete": m("roof_concrete", "#949590", "concrete", 0.78),
        "win_dark": m("win_dark", "#354552", "facade_glass", 0.12, 0.36),
        "win_slate": m("win_slate", "#465b6b", "facade_glass", 0.10, 0.38),
    }
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _build_clipped_parcel_ground(root, corridor, p):
    """Ground parcel slab at Z = +0.14 m strictly clipped inside tile [-57.5..208] x [-29.5..258]."""
    # The clipping rectangle is in local ENU, not transformed world coordinates.
    a=math.radians(24.)
    raw_corners=[(u*math.cos(a)-v*math.sin(a),u*math.sin(a)+v*math.cos(a))
                 for u,v in ((27.5,-16.),(134.,-16.),(134.,198.),(42.5,198.),(27.5,142.))]
    clipped = Polygon(raw_corners).intersection(shapely_box(-57.5, -29.5, 208.0, 258.0))
    root.extrude_shapely(clipped, -0.22, Z0, wall_mat=p["parcel_dark"], top_mat=p["parcel_pave"])

    # Internal service lanes between Macalline (u=25.5..82, s=-12..86), second row, and north towers
    corridor.box((54.0, 89.0, Z0 + 0.01), (56.0, 4.6, 0.02), p["service_lane"])
    corridor.box((87.0, 42.0, Z0 + 0.01), (6.5, 108.0, 0.02), p["service_lane"])
    corridor.box((36.5, 141.0, Z0 + 0.01), (20.0, 4.4, 0.02), p["service_lane"])


def _sculpted_diamond_wall(scope, x0, x1, z0, z1, p, *, crest_peaks=False):
    """True 3D faceted diamond-pyramid lattice on a -Y-facing scope over [x0, x1] x [z0, z1].

    Each approx. 1.86 m diagonal diamond cell is an asymmetric 4-triangle pyramid with apex
    projecting 0.34 m outward (-Y) plus a small recessed dark triangular shadow vent,
    reproducing the sparkling sunlit diamond matrix of Red Star Macalline in QH_02_facade.
    """
    hw, hh = (.93, .93) if crest_peaks else (1.2,1.2)  # 2.40 m x 2.40 m full diamond diagonal span
    span_x = x1 - x0
    span_z = z1 - z0
    n_half_x = max(2, round(span_x / hw))
    n_half_z = max(2, round(span_z / hh))
    hw = span_x / n_half_x
    hh = span_z / n_half_z

    verts_lit, faces_lit = [], []
    verts_mid, faces_mid = [], []
    verts_shd, faces_shd = [], []
    verts_vnt, faces_vnt = [], []

    def add_tri(vlist, flist, p_a, p_b, p_c):
        base = len(vlist)
        vlist.extend((p_a, p_b, p_c))
        flist.append((base, base + 1, base + 2))

    eps = 1e-4
    for r in range(n_half_z + 1):
        zc = z0 + r * hh
        for c in range(n_half_x + 1):
            if (r + c) % 2 != 0:
                continue
            xc = x0 + c * hw
            on_edge = (c == 0 or c == n_half_x or r == 0 or r == n_half_z)
            # Off-center outward pyramid apex (-Y is outward)
            ax = min(x1 - 0.05, max(x0 + 0.05, xc - (0.0 if on_edge else 0.18 * hw)))
            az = min(z1 - 0.05, max(z0 + 0.05, zc + (0.0 if on_edge else 0.20 * hh)))
            ay = -0.20 if on_edge else -0.34
            pt_a = (ax, ay, az)

            pt_l = (xc - hw, 0.0, zc)
            pt_r = (xc + hw, 0.0, zc)
            pt_b = (xc, 0.0, zc - hh)
            pt_t = (xc, 0.0, zc + hh)

            # Four folded pearl panels frame a recessed blue-grey diamond.
            # Keep the seam at the crest; only edge cells taper to a flat point.
            corners = (pt_t,pt_l,pt_b,pt_r)
            finishes = ((verts_lit,faces_lit),(verts_mid,faces_mid),
                        (verts_shd,faces_shd),(verts_mid,faces_mid))
            rim = [(xc+.34*(x-xc)+.12*hw, -.28, zc+.34*(z-zc)-.066*hh)
                   for x,y,z in corners]
            for i,(verts,faces) in enumerate(finishes):
                j=(i+1)%4
                a,b = corners[i],corners[j]
                if on_edge:
                    if all(x0-eps<=x<=x1+eps and z0-eps<=z<=z1+eps for x,y,z in (a,b)):
                        add_tri(verts,faces,a,b,pt_a)
                    continue
                add_tri(verts,faces,a,b,rim[j])
                add_tri(verts,faces,a,rim[j],rim[i])
                add_tri(verts_vnt,faces_vnt,rim[i],rim[j],(xc+.09*hw,-.018,zc-.045*hh))

            # Serrated diamond-tip parapet peaks rising above z1 against the sky (seen in QH_02_facade!)
            if crest_peaks and r == n_half_z and (x0 + 0.5 * hw <= xc <= x1 - 0.5 * hw):
                pl = (xc - hw, 0.0, z1)
                pr = (xc + hw, 0.0, z1)
                pt_pk = (xc, -0.08, z1 + 0.72)
                pb_l = (xc - hw, 0.36, z1)
                pb_r = (xc + hw, 0.36, z1)
                add_tri(verts_lit, faces_lit, pl, pr, pt_pk)
                add_tri(verts_shd, faces_shd, pb_r, pb_l, pt_pk)

    if faces_lit:
        scope.mesh(verts_lit, faces_lit, p["dia_lit"])
    if faces_mid:
        scope.mesh(verts_mid, faces_mid, p["dia_mid"])
    if faces_shd:
        scope.mesh(verts_shd, faces_shd, p["dia_shade"])
    if faces_vnt:
        scope.mesh(verts_vnt, faces_vnt, p["dia_vent"])

    # Perimeter anodized border moldings framing the diamond matrix
    scope.box((0.5 * (x0 + x1), -0.12, z0 + 0.10), (span_x + 0.24, 0.28, 0.22), p["dia_frame"])
    scope.box((0.5 * (x0 + x1), -0.10, z1 - 0.08), (span_x + 0.24, 0.22, 0.18), p["dia_frame"])
    for ex in (x0, x1):
        scope.box((ex, -0.12, 0.5 * (z0 + z1)), (0.24, 0.28, span_z), p["dia_frame"])


def _build_red_star_macalline(corridor, p):
    """1. Red Star Macalline Global Home Furnishing Exhibition Center (红星美凯龙全球家居博览中心)."""
    u0, u1 = 25.5, 82.0  # depth 56.5 m
    s0_upper, s1 = -10.0, 86.0  # upper diamond box 96.0 m long (total w/ SE wing 98-100 m)
    uc, sc = 0.5 * (u0 + u1), 0.5 * (s0_upper + s1)  # (53.75, 38.0)
    w_u, l_s = u1 - u0, s1 - s0_upper  # 56.5 x 96.0 m
    z_arcade_top = 6.20
    z_roof = 27.65

    # Upper main commercial volume backing core (Z = +6.20 .. +27.65 m)
    up_h = z_roof - z_arcade_top
    corridor.box((uc, sc, z_arcade_top + 0.5 * up_h), (w_u, l_s, up_h), p["dia_mid"])
    # Ground-level rear commercial hall behind setback arcade (u in [+30.5, +82.0], s in [-10.0, +86.0])
    corridor.box((56.25, sc, Z0 + 0.5 * (z_arcade_top - Z0)), (51.5, l_s, z_arcade_top - Z0), p["interior_dark"])

    # --- Ground-Floor Setback Arcade, Brand Showrooms & Main Portal (Z = +0.14 .. +6.20 m) ---
    # Arcade soffit ceiling & structural colonnade piers along u = +25.85
    corridor.box((28.0, 44.0, 5.75), (5.0, 82.0, 0.90), p["dia_frame"])
    for sp in range(6, 87, 8):
        if 21 <= sp <= 35:
            continue  # Open span across bright main mall entrance portal
        corridor.box((25.95, float(sp), Z0 + 2.65), (0.78, 0.78, 5.30), p["dia_frame"])

    # Recessed showroom facade at u_front = +27.2, s in [+4.0, +84.5] facing -X_c
    # Note: local_yaw = -pi/2 aligns -Y outward toward -X_c and +X from large s (left) to small s (right)!
    arcade_s = corridor.child((27.2, 44.0, 0.0), -0.5 * math.pi)
    # Rack faces remain well ahead of the rear hall at u=30.5.
    for i,bx in enumerate((-35.,-26.,-17.,-8.,1.6,28.,35.6)):
        bay = arcade_s.child((bx,.14,Z0))
        bay.box((0.,2.36,1.99),(7.47,.12,3.98),p["interior_warm"])
        display(bay,6.1,i,p["arcade_dark"],p["sign_white"],p["interior_wood"],
                [p["sign_gold"],p["retail_red"],p["travertine"],p["sign_royal_blue"]],
                clear_depth=2.15)

    # Showroom clear glass panes (s in [4..20] -> x_local in [+24..+40]; s in [36..84] -> x_local in [-40..+8])
    for seg_x0, seg_x1 in ((-40.0, 8.0), (24.0, 39.5)):
        seg_cx, seg_w = 0.5 * (seg_x0 + seg_x1), seg_x1 - seg_x0
        _quad_face(arcade_s, seg_cx, 0.0, Z0 + 0.18, seg_w, 4.02, p["clear_glass"])
        n_m = max(3, round(seg_w / 3.2))
        for k in range(n_m + 1):
            mx = seg_x0 + k * (seg_w / n_m)
            arcade_s.box((mx, -0.05, Z0 + 2.18), (0.09, 0.14, 4.06), p["arcade_dark"])
        # Dark charcoal aluminum showroom brand signband (Z = 4.20 .. 5.38 m)
        arcade_s.box((seg_cx, -0.18, 4.79), (seg_w + 0.2, 0.42, 1.18), p["arcade_dark"])

    # Illuminated ground-floor brand showroom fascias (reading left-to-right!)
    brand_fascias = (
        (-30.0, "国际家居馆"),  # s = 74.0
        (-17.5, "睡眠中心"),    # s = 61.5
        (-4.5, "KOHLER 科勒"),  # s = 48.5 (prominent in QH_02_facade!)
        (31.5, "智能卫浴"),     # s = 12.5
    )
    for bx, label in brand_fascias:
        arcade_s.text_3d(label, (bx, -0.41, 4.78), 0.62, p["sign_white"], max_width=9.5, depth=0.06)

    # Bright White & Sky-Blue Main Mall Entrance Portal at s in [+20.0, +36.0] (x_local in [+8.0, +24.0])
    portal_cx = 16.0  # s = 28.0
    arcade_s.box((portal_cx, -1.05, 4.78), (16.2, 2.20, 1.38), p["portal_white"])
    arcade_s.box((portal_cx, -2.16, 5.42), (16.4, 0.16, 0.16), p["portal_blue"])
    for px in (8.3, 12.2, 19.8, 23.7):
        arcade_s.box((px, -1.05, Z0 + 2.02), (0.55, 2.15, 4.04), p["portal_white"])
    # Three bays of recessed sliding doors behind the broad white surround.
    for x0,x1 in ((8.6,11.91),(12.49,19.51),(20.09,23.4)):
        wc=.5*(x0+x1)
        _quad_face(arcade_s,wc,-.13,Z0+.015,x1-x0,3.99,p["clear_glass"])
        for k in range(5):
            arcade_s.box((x0+k*(x1-x0)/4,-.174,2.06),(.062,.09,3.81),p["bronze_mullion"])
        for z in (.25,1.23,3.18):
            arcade_s.box((wc,-.192,z),(x1-x0,.115,.074),p["canopy_steel"])
        arcade_s.box((wc,.92,3.48),(x1-x0,.29,.06),p["interior_warm"])
        arcade_s.box((wc,2.47,1.88),(x1-x0,.09,3.34),p["win_slate"])
    for v in (8.69,23.33):
        arcade_s.box((v,-2.18,2.13),(.53,.09,2.56),p["portal_blue"])

    # Projecting Steel-and-Glass Entrance Canopy (雨棚: u in [+21.5, +27.2], s in [+10.0, +46.0], Z = 5.35..5.95 m)
    can_u0, can_u1 = 21.5, 27.2
    can_s0, can_s1 = 10.0, 46.0
    can_uc, can_sc = 0.5 * (can_u0 + can_u1), 0.5 * (can_s0 + can_s1)  # (24.35, 28.0)
    corridor.box((can_uc, can_sc, 5.66), (can_u1 - can_u0, can_s1 - can_s0, 0.14), p["canopy_glass"])
    for station in range(11,46,2):
        corridor.box((can_uc,station,5.765),(5.72,.045,.067),p["canopy_steel"])
    for u in (22.87,24.27,25.75):
        corridor.box((u,can_sc,5.76),(.049,36.,.065),p["canopy_steel"])
    for station in range(13,44,5):
        corridor.box((21.64,station,6.42),(.079,.075,1.31),p["canopy_steel"])
    # Transverse structural steel ribs & inclined stainless tension rods
    for rs in range(10, 47, 4):
        corridor.box((can_uc, float(rs), 5.52), (can_u1 - can_u0 + 0.15, 0.18, 0.24), p["canopy_steel"])
        if rs % 8 == 2:
            corridor.beam((22.0, float(rs), 5.72), (25.5, float(rs), 8.55), 0.07, 0.07, p["canopy_steel"])
    # Front canopy fascia beam & open sign rail carrying sky-blue 3D characters "红星美凯龙全球家居博览中心"
    corridor.box((can_u0 + 0.10, can_sc, 5.62), (0.24, can_s1 - can_s0 + 0.2, 0.48), p["canopy_steel"])
    corridor.box((can_u0 + 0.14, can_sc, 6.45), (0.10, 31.0, 0.08), p["canopy_steel"])
    corridor.box((can_u0 + 0.14, can_sc, 7.05), (0.10, 31.0, 0.08), p["canopy_steel"])
    canopy_sign = corridor.child((can_u0 + 0.02, can_sc, 0.0), -0.5 * math.pi)
    canopy_sign.text_3d(
        "红星美凯龙全球家居博览中心",
        (0.0, 0.0, 6.72),
        1.08,
        p["sign_sky_blue"],
        max_width=29.5,
        depth=0.10,
    )

    # Dark OPPEIN return projects forward below the straight lower edge.
    # Its glazing is detached from the backing rather than pressed into a solid.
    tw_front = corridor.child((23.8,-2.,0.),-.5*math.pi)
    tw_front.box((0.,11.37,3.10),(24.,17.7,5.92),p["arcade_dark"])
    tw_front.box((0.,.76,5.67),(24.4,3.88,.99),p["bronze_mullion"])
    tw_front.box((0.,-1.23,5.15),(24.42,.16,.12),p["sign_champagne"])
    tw_front.box((0.,-1.2,6.16),(24.39,.20,.079),p["arcade_dark"])
    tw_front.text_3d("OPPEIN  欧派",(-4.,-1.27,5.67),.60,p["sign_white"],
                     max_width=7.8,depth=.05)
    for i in range(6):
        u=-10.+4.*i
        tw_front.box((u-1.93,.94,2.64),(.14,2.77,4.98),p["bronze_mullion"])
        if i in (1,2,4):
            _quad_face(tw_front,u,.035,.21,3.87,4.99,p["clear_glass"])
            tw_front.box((u,-.025,2.64),(.076,.144,4.93),p["bronze_mullion"])
            tw_front.box((u,.76,3.98),(3.36,.41,.074),p["interior_warm"])
            tw_front.box((u,1.28,.68),(2.73,.75,1.04),p["interior_wood"])
        else:
            tw_front.box((u,1.21,2.65),(3.84,2.66,5.),p["arcade_dark"])
            for z in (1.23,2.63,4.03):
                tw_front.box((u,-.143,z),(3.85,.064,.037),p["bronze_mullion"])
    tw_front.box((11.94,.98,2.65),(.14,3.,5.),p["arcade_dark"])

    # --- Signature Upper 3D White Diamond-Quilted Facade (Z = +6.20 .. +27.65 m) ---
    mac_front = corridor.child((u0, sc, 0.0), -0.5 * math.pi)
    _sculpted_diamond_wall(mac_front, -0.5 * l_s, 0.5 * l_s, z_arcade_top, z_roof, p, crest_peaks=True)

    # South return wall (s = -10.0, u in [+25.5, +82.0], Z = +6.80 .. +27.65 m)
    mac_south = corridor.child((uc, s0_upper, 0.0), 0.0)
    _sculpted_diamond_wall(mac_south, -0.5 * w_u, 0.5 * w_u, 6.80, z_roof, p, crest_peaks=True)

    # North return wall upper diamond band (s = +86.0, u in [+25.5, +56.0], Z = +8.60 .. +27.65 m)
    mac_north = corridor.child((40.75, s1, 0.0), math.pi)
    _sculpted_diamond_wall(mac_north, -15.25, 15.25, 8.60, z_roof, p, crest_peaks=False)

    # Upper Frieze 3D Signage along front diamond wall (u = +25.02, Z = +20.8 .. +24.8 m, facing -X_c)
    # In mac_front (center s = 38.0, +X goes toward smaller s):
    #   s in [+46.5, +80.5] -> x_local in [-42.5, -8.5] (center -25.5)
    #   emblem at s = +44.5 -> x_local = -6.5
    #   s in [+12.5, +42.5] -> x_local in [-4.5, +25.5] (center +10.5)
    mac_front.text_3d(
        "红星美凯龙全球家居博览中心",
        (-25.5, -0.44, 25.09),
        2.10,
        p["sign_royal_blue"],
        max_width=33.5,
        depth=0.22,
    )
    # Faceted royal-blue & gold diamond emblem between Chinese & English titles
    mac_front.box((-6.5, -0.48, 25.12), (1.75, 0.22, 1.75), p["sign_royal_blue"], local_yaw=0.0)
    mac_front.box((-6.5, -0.58, 25.12), (0.95, 0.14, 0.95), p["sign_gold"], local_yaw=0.0)
    mac_front.text_3d(
        "MACALLINE",
        (10.5, -0.46, 25.42),
        2.50,
        p["sign_champagne"],
        max_width=28.5,
        depth=0.24,
    )
    mac_front.text_3d(
        "Furnishing Exhibition Center",
        (10.5, -0.42, 23.5),
        0.92,
        p["sign_champagne"],
        max_width=27.0,
        depth=0.14,
    )

    # Stepped mechanical roof screen (Z = +27.65 .. +29.05 m)
    corridor.box((52.0, 39.0, 28.35), (36.0, 68.0, 1.40), p["concrete"])
    corridor.box((52.0, 39.0, 29.10), (36.6, 68.6, 0.18), p["dia_frame"])


def _residential_highrise(corridor, p, u0, u1, s0, s1, floors, z_base, z_top, body_key, accent_key, trim_key, seed=0):
    """Beijing modern residential high-rise slab tower in corridor (u, s) coordinates."""
    rng = Random(seed)
    uc, sc = 0.5 * (u0 + u1), 0.5 * (s0 + s1)
    wu, ls = u1 - u0, s1 - s0
    h = z_top - z_base
    f_h = h / floors

    corridor.box((uc, sc, z_base + 0.5 * h), (wu, ls, h), p[body_key])
    # Crisp stepped roof crown & elevator overrun headhouse
    corridor.box((uc, sc, z_top + 0.28), (wu + 0.65, ls + 0.65, 0.56), p[trim_key])
    corridor.box((uc, sc, z_top + 1.55), (0.46 * wu, 0.36 * ls, 2.00), p[body_key])
    corridor.box((uc, sc, z_top + 2.65), (0.50 * wu, 0.40 * ls, 0.24), p[trim_key])

    faces = (
        (u0, sc, ls, -0.5 * math.pi),
        (uc, s0, wu, 0.0),
        (u1, sc, ls, 0.5 * math.pi),
        (uc, s1, wu, math.pi),
    )
    for fu, fs, span, yaw in faces:
        f_scope = corridor.child((fu, fs, 0.0), yaw)
        n_bays = max(3, round((span - 2.2) / 3.8))
        pitch = (span - 2.2) / n_bays
        # Vertical accent stripes & corner pilasters (matching Tower 1 & Tower 2 in QH_02_facade!)
        for sgn in (-1.0, 1.0):
            f_scope.box((sgn * (0.5 * span - 0.55), -0.10, z_base + 0.5 * h), (1.10, 0.20, h), p[trim_key])
        for j in range(n_bays):
            bx = -0.5 * (span - 2.2) + (j + 0.5) * pitch
            is_balc = (j % 2 == 1)
            if is_balc:
                # Projecting enclosed balcony bay with terracotta/ochre vertical spandrel stripe
                f_scope.box((bx, -0.26, z_base + 0.5 * h), (pitch * 0.68, 0.52, h - 0.4), p[accent_key])
                for f in range(floors):
                    zf = z_base + f * f_h
                    f_scope.box((bx, -0.28, zf + 0.10), (pitch * 0.72, 0.56, 0.18), p[trim_key])
                    _quad_face(f_scope, bx, -0.53, zf + 0.92, pitch * 0.58, f_h - 1.12, p["win_slate"])
            else:
                for f in range(floors):
                    zf = z_base + f * f_h
                    gmat = p["win_dark"] if rng.random() > 0.25 else p["win_slate"]
                    _quad_face(f_scope, bx, -0.04, zf + 0.88, pitch * 0.52, f_h - 1.15, gmat)
                    f_scope.box((bx, -0.08, zf + 0.80), (pitch * 0.58, 0.14, 0.12), p[trim_key])
        # Horizontal belt courses every 6 floors
        for bf in range(6, floors, 6):
            f_scope.box((0.0, -0.14, z_base + bf * f_h), (span + 0.20, 0.28, 0.22), p[trim_key])


def _build_nnw_and_east_backdrop(corridor, p):
    """2. NNW Background Residential High-Rise Towers (s in [+92, +174]) & East Second-Row Blocks."""
    # 2-Story Red/Dark Street-Level Retail Podium (s in [+92.0, +138.0], u in [+25.5, +36.0], Z = 0.14..8.5 m)
    pod_h = 8.36
    corridor.box((30.75, 115.0, Z0 + 0.5 * pod_h), (10.5, 46.0, pod_h), p["bg_stone"])
    corridor.box((30.75, 115.0, Z0 + pod_h + 0.18), (10.9, 46.4, 0.36), p["t1_trim"])
    pod_front = corridor.child((25.5, 115.0, 0.0), -0.5 * math.pi)
    for idx, bx in enumerate(range(-18, 20, 8)):
        _quad_face(pod_front, float(bx), -0.04, Z0 + 0.20, 6.8, 3.35, p["clear_glass"])
        pod_front.box((float(bx), -0.14, Z0 + 4.10), (7.4, 0.28, 1.10), p["retail_red" if idx % 2 == 0 else "arcade_dark"])
        _quad_face(pod_front, float(bx), -0.04, Z0 + 5.40, 6.6, 2.30, p["win_dark"])

    # Tower 1 (21 floors, Z = 0.14 .. 63.5 m): s in [+104.0, +136.0], u in [+28.0, +48.0]
    _residential_highrise(
        corridor,
        p,
        28.0,
        48.0,
        104.0,
        136.0,
        floors=19,
        z_base=8.50,
        z_top=63.50,
        body_key="t1_cream",
        accent_key="t1_stripe",
        trim_key="t1_trim",
        seed=3101,
    )

    # Tower 2 (19 floors, Z = 0.14 .. 57.5 m): s in [+146.0, +174.0], u in [+38.0, +58.0]
    # Base plinth + 19-story warm sand-ochre high-rise slab closing the NNW avenue vista
    corridor.box((48.0, 160.0, Z0 + 2.10), (20.4, 28.4, 4.20), p["t2_accent"])
    _residential_highrise(
        corridor,
        p,
        38.0,
        58.0,
        146.0,
        174.0,
        floors=18,
        z_base=4.34,
        z_top=57.50,
        body_key="t2_sand",
        accent_key="t2_accent",
        trim_key="t1_trim",
        seed=3102,
    )

    # Distant low NNW horizon block (s in [+178, +194], u in [+46, +64], Z = 0.14..31.0 m; x >= -36.5)
    _residential_highrise(
        corridor,
        p,
        46.0,
        64.0,
        178.0,
        194.0,
        floors=10,
        z_base=Z0,
        z_top=31.0,
        body_key="bg_stone",
        accent_key="bg_grey",
        trim_key="t1_trim",
        seed=3103,
    )

    # East Second-Row Backdrop Blocks behind Macalline: s in [+35.0, +95.0], u in [+92.0, +126.0], Z = 0.14..42.0 m
    _residential_highrise(
        corridor,
        p,
        92.0,
        122.0,
        35.0,
        63.0,
        floors=13,
        z_base=Z0,
        z_top=42.0,
        body_key="bg_stone",
        accent_key="t1_stripe",
        trim_key="t1_trim",
        seed=3201,
    )
    _residential_highrise(
        corridor,
        p,
        94.0,
        126.0,
        68.0,
        95.0,
        floors=12,
        z_base=Z0,
        z_top=38.5,
        body_key="t1_cream",
        accent_key="bg_grey",
        trim_key="t1_trim",
        seed=3202,
    )


def build_blocks(ir, root):
    """Assemble all urban blocks and Red Star Macalline diamond facade for g6-east."""
    p = _palette(ir)
    corridor = root.child((0.0, 0.0, 0.0), math.radians(24.0))
    _build_clipped_parcel_ground(root, corridor, p)
    _build_red_star_macalline(corridor, p)
    _build_nnw_and_east_backdrop(corridor, p)


build = build_blocks
