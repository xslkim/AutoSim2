"""Beiyuan Rd Parallel Metro Line 5 Viaduct & Sunshine Express Residential District (beiyuan).

Clean-room procedural DistrictIR architecture in local axis-aligned ENU metres:
  origin = (-3875.3, 9715.3, 0.0), rotation_deg = 0.0
  +X = East (m), +Y = North (m), +Z = Up (m, parcel ground datum = +0.15 m).
  HARD TILE [-4, 9] BOUNDS: x in [-122.0, +160.0], y in [-145.0, +282.0] (Y=10000 is y=+284.7!).
  Keep entire Beiyuan Rd + Line 5 Viaduct corridor x in [-24.8, +36.5] 100% free of geometry.

West block dimensions below are in parcel coordinates. The street-level
reference puts the brick stair tower at about one third of the 86° façade
frame, not at the left edge. Apply WEST_SHIFT once to the full west group.
Landmarks & Architectural Signatures (calibrated to TYG_01_axis & TYG_01_facade):
  1. West Side — Signature 2: 阳光新干线 (Sunshine Express) 18-20F Slab Residential Complex
     (x in [-64.0, -24.92], y in [+4.0, +262.0]):
     - 1-2F street-level dark-charcoal stone retail podium base (Z = +0.15..+6.65 m) featuring
       SE corner white-trimmed octagonal Chinese ornamental lattice windows & teahouse entry,
       plus rhythmic 1F colorful neighborhood retail storefronts (fascia Z = +3.15..+4.22 m).
     - Upper 16-18 residential stories in cool medium-grey plaster (#a09d97) accented with
       full-height warm apricot-ochre vertical wall bands (#b2a596), a 16-story 6-facet rounded
       panoramic curved-glass SE corner drum on Block 1, 7 full-height 3D trapezoidal projecting
       white-mullioned bay-window stacks per slab, and staggered 3D white AC condenser boxes.
     - Block 4 (x in [-54,-25.2], y in [+222,+262], 20F) oriented E-W at the north bend so its
       multi-column white-mullioned & ochre-banded South facade closes the TYG_01_axis horizon.
  2. South-West Foreground (y in [-54.0, -2.5], TYG_01_facade left third):
     - 2-3F warm terracotta-brown brick commercial pavilion (美中宜和妇儿医院 / 游泳健身会所,
       x in [-54.0, -25.15], y in [-46.0, -2.5], Z = +0.15..+12.4 m) with curved overhanging
       white concrete clinic roof, 14 crisp vertical white concrete sun-shading fins over blue-green
       glass, and 3F brown-brick gym corner tower with yellow/red "游泳健身会所 / 活动进行中" sign.
     - Rear 22F pale-beige & crisp white-grid residential slab (x in [-104,-66], y in [-54,-8],
       Z = +0.15..+71.5 m) + secondary western & southern residential blocks.
  3. East-of-Viaduct Park & Residential Backdrop (x in [+36.6, +150.0]):
     - Park lawn, dark wrought-iron park fence, and staggered 16-20F grey-and-cream apartment
       slabs peeking behind the east trees through the Line 5 viaduct spans.
"""

from __future__ import annotations

import math
from random import Random
from beijing_assets.storefront import display


Z0 = 0.15
WEST_SHIFT = 12.4


def _palette(ir):
    def m(name, color, kind="plain", rough=0.58, metal=0.0, emit=0.0):
        return ir.mat("BY_B_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        # Parcel ground, entry lane & park lawn
        "parcel_pave": m("parcel_pave", "#91908a", "stone", 0.76),
        "parcel_dark": m("parcel_dark", "#6b6c67", "stone", 0.78),
        "entry_asphalt": m("entry_asphalt", "#45484c", "asphalt", 0.84),
        "park_lawn": m("east_park_lawn", "#506838", "leaf", 0.84),
        # Sunshine Express (阳光新干线) residential tower & retail base materials
        "podium_charcoal": m("podium_charcoal_stone", "#4c4f54", "stone", 0.68),
        "podium_trim": m("podium_stone_trim", "#b8b9b5", "stone", 0.64),
        "wall_grey": m("sunshine_cool_grey", "#a09d97", "concrete", 0.70),
        "wall_ochre": m("sunshine_apricot_ochre", "#b2a596", "concrete", 0.68),
        "trim_white": m("sunshine_white_trim", "#cfcdc5", "concrete", 0.56),
        "bay_glass": m("sunshine_bay_glass", "#4d6473", "facade_glass", 0.088, 0.40),
        "bay_glass_alt": m("sunshine_bay_glass2", "#3e5361", "facade_glass", 0.110, 0.38),
        "ac_white": m("ac_condenser_white", "#dfdfd9", "metal", 0.44, 0.24),
        "ac_cage": m("ac_louver_cage", "#383c42", "metal", 0.50, 0.42),
        # Colorful ground-floor neighborhood retail signboards
        "shop_blue": m("shop_fascia_blue", "#1d4b8f", "paint", 0.28, 0.08, 0.05),
        "shop_green": m("shop_fascia_green", "#1e6e45", "paint", 0.28, 0.08, 0.05),
        "shop_red": m("shop_fascia_red", "#a82824", "paint", 0.28, 0.08, 0.06),
        "shop_dark": m("shop_fascia_dark", "#24282f", "metal", 0.38, 0.40),
        "tea_mahogany": m("teahouse_mahogany", "#5b2824", "stone", 0.62),
        "clear_glass": m("showroom_clear_glass", "#9bb7c3", "glass", 0.07, 0.05),
        "interior_warm": m("shop_interior_warm", "#dcd0b8", "plain", 0.56, 0.0, 0.20),
        "interior_dark": m("shop_interior_dark", "#1e2329", "plain", 0.84),
        # SW Terracotta-Brown Brick Vertical-Fin Pavilion & Rear 22F Beige Slab
        "clinic_brick": m("clinic_terracotta_brick", "#65423a", "stone", 0.78),
        "clinic_fin": m("clinic_white_concrete_fin", "#e7e5de", "concrete", 0.58),
        "clinic_glass": m("clinic_teal_glass", "#425c63", "facade_glass", 0.095, 0.38),
        "gym_board": m("gym_black_board", "#1c1e22", "plain", 0.58),
        "sign_yellow": m("gym_yellow_text", "#e8bb28", "paint", 0.26, 0.08, 0.12),
        "sign_red": m("gym_red_text", "#d62922", "paint", 0.26, 0.08, 0.14),
        "sign_blue": m("clinic_blue_text", "#2659a6", "paint", 0.28, 0.08, 0.08),
        "sign_white": m("sign_white_text", "#f3f5f7", "paint", 0.25, 0.04, 0.14),
        "rear_beige": m("rear_22f_beige", "#cfc5b4", "concrete", 0.70),
        # East-of-Viaduct residential backdrop
        "east_grey": m("east_apt_grey", "#969a9e", "concrete", 0.72),
        "east_cream": m("east_apt_cream", "#dcd8ce", "concrete", 0.68),
        "fence_iron": m("park_fence_iron", "#25292e", "metal", 0.42, 0.52),
    }
    return p


def _quad_face(scope, x, y, z, w, h, mat):
    """Vertical quad in local XZ plane at Y=y facing -Y (CCW from -Y)."""
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _build_parcel_grounds(root, p):
    """West (x <= -24.86) and East (x >= +36.60) grounded aprons keeping [-24.8, +36.5] empty."""
    # West parcel apron: x in [-120.0, -24.86], y in [-140.0, +280.0]
    w_cx, w_w = 0.5 * (-120.0 + (-26.5)), -26.5 - (-120.0)
    cy, tot_l = 0.5 * (-140.0 + 280.0), 280.0 - (-140.0)
    root.box((w_cx, cy, -0.04), (w_w, tot_l, 0.38), p["parcel_pave"])
    root.box((-25.10, cy, -0.13), (0.46, tot_l, 0.22), p["parcel_dark"])

    for dy in (76.0,146.,216.):
        root.box((-73.25,dy+WEST_SHIFT,Z0+.009),(93.5,3.85,.018),p["entry_asphalt"])

    # East parcel apron: x in [+36.60, +150.0], y in [-140.0, +278.0]
    e_cx, e_w = 0.5 * (36.5 + 150.0), 150.0 - 36.5
    e_cy, e_l = 0.5 * (-140.0 + 278.0), 278.0 - (-140.0)
    root.box((e_cx, e_cy, -0.04), (e_w, e_l, 0.38), p["parcel_pave"])
    root.box((36.85, e_cy, -0.13), (0.46, e_l, 0.22), p["parcel_dark"])
    root.box((43.5, 70.0, Z0 + 0.02), (12.5, 390.0, 0.04), p["park_lawn"])

    # East park dark wrought-iron perimeter railing along x = +37.2 (visible under viaduct on right of TYG_01_axis!)
    for py in range(-56, 260, 6):
        root.box((37.2, float(py), Z0 + 0.72), (0.28, 0.28, 1.44), p["podium_trim"])
        if py + 6 <= 260:
            root.beam((37.2, float(py), Z0 + 1.25), (37.2, float(py + 6), Z0 + 1.25), 0.07, 0.07, p["fence_iron"])
            root.beam((37.2, float(py), Z0 + 0.38), (37.2, float(py + 6), Z0 + 0.38), 0.07, 0.07, p["fence_iron"])


def _octagonal_chinese_window(scope, u_c, z_c, radius, frame_mat, glass_mat):
    """Octagonal white-trimmed Chinese ornamental lattice window on a -Y-facing scope."""
    n = 8
    pts_out = [
        (u_c + radius * math.cos(math.pi / 8.0 + 2.0 * math.pi * i / n), z_c + radius * math.sin(math.pi / 8.0 + 2.0 * math.pi * i / n))
        for i in range(n)
    ]
    pts_in = [
        (u_c + 0.78 * radius * math.cos(math.pi / 8.0 + 2.0 * math.pi * i / n), z_c + 0.78 * radius * math.sin(math.pi / 8.0 + 2.0 * math.pi * i / n))
        for i in range(n)
    ]
    # Recessed dark glass octagon + proud white stone octagonal bezel & traditional cross-lattice bars
    v_gl = [(u, -0.02, z) for u, z in pts_in]
    scope.mesh(v_gl, [tuple(range(n))], glass_mat)
    for i in range(n):
        j = (i + 1) % n
        scope.beam((pts_out[i][0], -0.08, pts_out[i][1]), (pts_out[j][0], -0.08, pts_out[j][1]), 0.16, 0.16, frame_mat)
    for du in (-0.32 * radius, 0.32 * radius):
        scope.box((u_c + du, -0.06, z_c), (0.06, 0.08, 1.48 * radius), frame_mat)
        scope.box((u_c, -0.06, z_c + du), (1.48 * radius, 0.08, 0.06), frame_mat)


def _trapezoidal_bay_stack(scope, u_center, z_base, floors, f_h, width, proj_d, spandrel_mat, trim_mat, glass_mats, rng):
    """Full-height vertical stack of 3D 3-facet trapezoidal projecting bay windows on a -Y-facing scope."""
    hw = 0.5 * width
    hw_front = hw * .79
    pts_2d = [
        (u_center - hw, 0.0),
        (u_center - hw_front, -proj_d),
        (u_center + hw_front, -proj_d),
        (u_center + hw, 0.0),
    ]
    for f in range(floors):
        zf = z_base + f * f_h
        sp_h = 0.94
        win_h = f_h - sp_h - 0.10
        # Projecting solid spandrel apron + crisp white sill/cornice ledge
        scope.prism(pts_2d, zf, zf + sp_h - .10, spandrel_mat)
        scope.prism(pts_2d, zf + sp_h - 0.10, zf + sp_h, trim_mat)
        scope.prism(pts_2d, zf + f_h - 0.10, zf + f_h, trim_mat)

        # 3 glazed facets (left 45-deg cheek, wide front pane, right 45-deg cheek) + white PVC muntins
        gmat = glass_mats[0 if rng.random() > .34 else 1]
        if f in (0,1):
            # Local security bars at just the low bays.
            for j in range(8):
                scope.box((u_center,-proj_d-.095,zf+1.11+j*.25),(2*hw_front,.046,.029),trim_mat)
        for i in range(3):
            ax, ay = pts_2d[i]
            bx, by = pts_2d[i + 1]
            # Outward normal from -Y scope: pts_2d goes Left(-X) -> Front(-Y) -> Right(+X), so (a -> b) extruded +Z faces outward!
            scope.quad((ax, ay, zf + sp_h), (bx, by, zf + sp_h), (bx, by, zf + f_h - .10), (ax, ay, zf + f_h - .10), gmat)
            scope.box((ax, ay - 0.02, zf + sp_h + 0.5 * win_h), (0.09, 0.09, win_h), trim_mat)
            # Upper horizontal white transom bar
            scope.beam((ax, ay - 0.02, zf + f_h - 0.62), (bx, by - 0.02, zf + f_h - 0.62), 0.07, 0.07, trim_mat)
        scope.box((pts_2d[3][0], pts_2d[3][1] - 0.02, zf + sp_h + 0.5 * win_h), (0.09, 0.09, win_h), trim_mat)
        # Central vertical white casement mullion on front facet
        scope.box((u_center, -proj_d - 0.02, zf + sp_h + 0.5 * win_h), (0.08, 0.08, win_h), trim_mat)


def _sunshine_slab_block(root, p, x0, x1, y0, y1, upper_floors, *, se_corner_drum=False, shops=(), seed=0):
    """Articulated `阳光新干线` high-rise slab with 1-2F retail storefronts & 3D bay-window stacks."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w_x, l_y = x1 - x0, y1 - y0
    z_pod_top = 6.65
    pod_h = z_pod_top - Z0
    f_h = 3.34
    up_h = upper_floors * f_h
    z_top = z_pod_top + up_h

    # --- 1) 1-2F Dark Charcoal Stone Retail & Community Podium Base (projecting 0.48 m East to x1 + 0.48) ---
    pod_x1 = min(-25.25, x1 + 0.48)
    pod_cx = 0.5 * (x0 + pod_x1)
    pod_w = pod_x1 - x0
    if se_corner_drum:
        # Open the first row of shop windows. Far slab glazing stays reflective.
        root.box((pod_cx,cy,5.125),(pod_w,l_y,3.05),p["podium_charcoal"])
        root.box((pod_cx-1.51,cy,1.875),(pod_w-3.02,l_y,3.45),p["interior_dark"])
        for u,run in ((y0+5.1,10.2),(y1-.6,1.2)):
            root.box((pod_x1-1.51,u,1.875),(3.02,run,3.45),p["podium_charcoal"])
    else:
        root.box((pod_cx,cy,Z0+.5*pod_h),(pod_w,l_y,pod_h),p["podium_charcoal"])
    root.box((pod_cx + 0.05, cy, z_pod_top - 0.14), (pod_w + 0.24, l_y + 0.28, 0.28), p["podium_trim"])

    pod_east = root.child((pod_x1, 0.0, 0.0), 0.5 * math.pi)
    y_shop_start = y0 + (10.2 if se_corner_drum else 1.5)

    # SE Corner Chinese Ornamental Octagonal Windows & Teahouse Entrance on Block 1 (TYG_01_facade center!)
    if se_corner_drum:
        pod_south = root.child((pod_cx, y0, 0.0), 0.0)
        for ox in (4.5, 9.2):
            _octagonal_chinese_window(pod_south, ox, Z0 + 2.25, 0.96, p["podium_trim"], p["bay_glass_alt"])
        _octagonal_chinese_window(pod_east, y0 + 2.9, Z0 + 2.25, 0.94, p["podium_trim"], p["bay_glass_alt"])
        # Recessed crimson-mahogany teahouse/restaurant doorway at y in [8.5, 13.5]
        _quad_face(pod_east, y0 + 6.8, -0.03, Z0 + 0.08, 4.1, 3.32, p["tea_mahogany"])
        _quad_face(pod_east, y0 + 6.8, -0.06, Z0 + 0.14, 3.2, 2.95, p["bay_glass_alt"])
        for dm in (-0.8, 0.0, 0.8):
            pod_east.box((y0 + 6.8 + dm, -0.08, Z0 + 1.60), (0.08, 0.08, 2.95), p["podium_trim"])


        # B08-D shows a deep charcoal ledge above the shaded entrance and
        # barred white-framed lights immediately above, before the upper bays.
        pod_east.box((y0+5.4,-.29,3.69),(11.37,.84,.39),p["shop_dark"])
        pod_east.box((y0+5.4,-.35,3.94),(11.43,.86,.095),p["podium_charcoal"])
        pod_east.box((y0+5.1,-.075,5.28),(10.45,.19,2.56),p["wall_grey"])
        for u,w in ((1.52,1.94),(4.53,2.8),(8.02,2.45)):
            _quad_face(pod_east,y0+u,-.195,4.21,w,2.1,p["bay_glass_alt"])
            for j in range(10):
                pod_east.box((y0+u,-.291,4.29+j*.213),(w+.06,.04,.043),p["podium_trim"])
            for j in (-1,0,1):
                pod_east.box((y0+u+w*j*.5,-.27,5.23),(.078,.15,2.15),p["trim_white"])
        for u in (3.05,6.33):
            pod_east.box((y0+u,-.333,4.48),(.72,.37,.52),p["ac_white"])
            pod_east.box((y0+u,-.528,4.49),(.56,.04,.37),p["ac_cage"])

    # Rhythmic 1F Colorful Neighborhood Retail Storefronts + 2F Mezzanine Windows
    shop_span = (y1 - 1.2) - y_shop_start
    n_shops = max(4, len(shops) if shops else round(shop_span / 6.8))
    s_pitch = shop_span / n_shops
    fascia_cycle = ("shop_blue", "shop_dark", "shop_red", "shop_green", "shop_blue", "shop_red")
    default_names = ("链家地产", "便利超市", "口腔诊所", "兰州拉面", "阳光药房", "干洗护理", "鲜果生活", "烘焙工坊", "图文快印")

    for s_i in range(n_shops):
        sy = y_shop_start + (s_i + 0.5) * s_pitch
        sw = s_pitch - 0.65
        reveal=.68 if se_corner_drum else -.046
        _quad_face(pod_east,sy,reveal,Z0+.08,sw,3.1,p["clear_glass" if se_corner_drum else "bay_glass_alt"])
        pod_east.box((sy,reveal-.057,Z0+2.38),(sw,.08,.083),p["ac_cage"])
        for dm in (-.49*sw,-.18*sw,.0,.18*sw,.49*sw):
            pod_east.box((sy+dm,reveal-.07,Z0+1.58),(.08,.09,3.1),p["ac_cage"])
        if se_corner_drum:
            bay=pod_east.child((sy,0.,Z0))
            bay.box((-.5*s_pitch,1.42,1.72),(.65,3.14,3.43),p["podium_charcoal"])
            bay.box((0.,.31,.052),(sw,.84,.104),p["podium_trim"])
            bay.box((0.,.35,3.16),(sw,.89,.17),p["shop_dark"])
            for side in (-1,1):
                bay.box((.12*side,.54,1.19),(.045,.089,.71),p["ac_white"])
                if s_i<6:
                    display(bay.child((side*sw*.34,.88,0.)),sw*.296,s_i*2+int(side>0),
                            p["ac_cage"],p["interior_warm"],p["rear_beige"],
                            (p["shop_green"],p["shop_red"],p["shop_dark"],p["clinic_fin"]),clear_depth=2.14)
        # 1F Colored Retail Signboard Fascia (Z = +3.18 .. +4.22 m; max X = pod_x1 + 0.26 <= -24.99 < -24.80!)
        f_mat = p[fascia_cycle[(s_i + seed) % len(fascia_cycle)]]
        pod_east.box((sy, -0.10, 3.70), (sw + 0.12, 0.20, 1.02), f_mat)
        label = shops[s_i] if s_i < len(shops) else default_names[(s_i + seed) % len(default_names)]
        pod_east.text_3d(label, (sy, -0.22, 3.70), 0.52, p["sign_white"], max_width=sw * 0.84, depth=0.04)
        # 2F Mezzanine Window above shop fascia (Z = +4.55 .. +6.05 m)
        _quad_face(pod_east, sy, -0.03, 4.55, sw * 0.82, 1.48, p["bay_glass_alt"])
        pod_east.box((sy, -0.06, 5.29), (0.09, 0.08, 1.48), p["trim_white"])

    # --- 2) Upper 16-19 Residential Stories: Cool Grey Plaster + Apricot-Ochre Vertical Bands + 3D Bay Stacks ---
    root.box((cx, cy, z_pod_top + 0.5 * up_h), (w_x, l_y, up_h), p["wall_grey"])
    root.box((cx, cy, z_top + 0.24), (w_x + 0.65, l_y + 0.65, 0.48), p["trim_white"])
    root.box((cx - 1.5, cy, z_top + 1.55), (0.48 * w_x, 0.34 * l_y, 2.15), p["wall_grey"])

    # Optional Block 1 Sunlit 6-Facet Semi-Cylindrical Panoramic Curved-Glass SE Corner Drum!
    if se_corner_drum:
        dr_cx, dr_cy, dr_r = x1 - 2.05, y0 + 1.86, 3.02  # Max X = -25.90 - 2.05 + 3.02 = -24.93 < -24.80!
        n_df = 6
        arc_d = [
            (dr_cx + dr_r * math.cos(-0.55 * math.pi + (0.82 * math.pi) * i / n_df),
             dr_cy + dr_r * math.sin(-0.55 * math.pi + (0.82 * math.pi) * i / n_df))
            for i in range(n_df + 1)
        ]
        drum_poly = [(dr_cx, dr_cy)] + arc_d
        for f in range(upper_floors):
            zf = z_pod_top + f * f_h
            root.prism(drum_poly, zf, zf + 0.84, p["wall_grey" if f % 3 else "trim_white"])
            root.prism(drum_poly, zf + 0.84, zf + 0.96, p["trim_white"])
            root.prism(drum_poly,zf+f_h-.06,zf+f_h,p["podium_trim"])
            for i in range(n_df):
                ax, ay = arc_d[i]
                bx, by = arc_d[i + 1]
                root.quad((ax, ay, zf + 0.96), (bx, by, zf + 0.96), (bx, by, zf + f_h - 0.06), (ax, ay, zf + f_h - 0.06), p["bay_glass"])
                root.box((ax, ay, zf + 0.96 + 0.5 * (f_h - 1.02)), (0.10, 0.10, f_h - 1.02), p["trim_white"])
                root.beam((ax, ay, zf + f_h - 0.58), (bx, by, zf + f_h - 0.58), 0.07, 0.07, p["trim_white"])
        root.prism(drum_poly, z_top, z_top + 0.85, p["trim_white"])

    # East Facade: 7 Rhythmic Full-Height Projecting 3D Trapezoidal Bay-Window Stacks (proj = 0.88 m -> x <= -24.97!)
    east_up = root.child((x1, 0.0, 0.0), 0.5 * math.pi)
    y_bay_lo = y0 + (8.4 if se_corner_drum else 2.2)
    y_bay_hi = y1 - 2.2
    n_stacks = max(5, round((y_bay_hi - y_bay_lo) / 8.3))
    st_pitch = (y_bay_hi - y_bay_lo) / n_stacks

    for k in range(n_stacks):
        by_c = y_bay_lo + (k + 0.5) * st_pitch
        use_ochre = k in (1,4,5)
        if use_ochre:
            # Full-height warm apricot-ochre vertical wall band framing this bay column!
            east_up.box((by_c, -0.06, z_pod_top + 0.5 * up_h), (4.45, 0.12, up_h), p["wall_ochre"])
        _trapezoidal_bay_stack(
            east_up,
            by_c,
            z_pod_top,
            upper_floors,
            f_h,
            width=(3.96 if k in (0,3,4) else 3.32),
            proj_d=0.88,
            spandrel_mat=p["wall_ochre" if use_ochre else "trim_white"],
            trim_mat=p["trim_white"],
            glass_mats=(p["bay_glass"], p["bay_glass_alt"]),
            rng=rng,
        )

        # Recessed grey wall gap between bay stacks: casement windows + dense staggered 3D AC boxes & louver cages!
        if k < n_stacks - 1:
            gap_y = by_c + 0.5 * st_pitch
            for f in range(upper_floors):
                zf = z_pod_top + f * f_h
                _quad_face(east_up, gap_y, -0.03, zf + 0.96, 1.85, 1.62, p["bay_glass_alt"])
                east_up.box((gap_y, -0.06, zf + 0.88), (2.02, 0.12, 0.11), p["trim_white"])
                if rng.random()<.21:
                    continue
                ac_side = 1.32 if k%3 or rng.random()<.3 else -1.32
                east_up.box((gap_y + ac_side, -0.20, zf + 1.15), (0.80, 0.36, 0.54), p["ac_white"])
                east_up.box((gap_y - ac_side, -0.18, zf + 1.55), (0.72, 0.34, 0.92), p["ac_cage"])

    # South & North Gable Faces: 2 projecting bay stacks + punched windows (visible on Block 1 South face in TYG_01_facade!)
    for fy_end, fyaw in ((y0, 0.0), (y1, math.pi)):
        gs = root.child((cx, fy_end, 0.0), fyaw)
        for ux_b, ochre_b in ((-4.8, True), (2.2, False)):
            if se_corner_drum and fyaw < 0.5 and ux_b > 0.0:
                continue
            if ochre_b:
                gs.box((ux_b, -0.06, z_pod_top + 0.5 * up_h), (4.2, 0.12, up_h), p["wall_ochre"])
            _trapezoidal_bay_stack(
                gs, ux_b, z_pod_top, upper_floors, f_h,
                width=3.25, proj_d=0.78,
                spandrel_mat=p["wall_ochre" if ochre_b else "trim_white"],
                trim_mat=p["trim_white"],
                glass_mats=(p["bay_glass"], p["bay_glass_alt"]),
                rng=rng,
            )


def _build_sunshine_express_west(root, p):
    """1. West Side 4 Articulated High-Rise Slabs of `阳光新干线` (Sunshine Express)."""
    # Block 1: Hero Foreground Slab (x in [-48.0, -25.90], y in [+4.0, +74.0], 16 upper + 2F podium = 18F, Z_top = 60.1 m)
    _sunshine_slab_block(
        root, p, -48.0, -25.90, 4.0, 74.0, upper_floors=16, se_corner_drum=True,
        shops=("链家地产", "便利超市", "口腔诊所", "兰州拉面", "阳光药店", "干洗护理", "鲜果生活", "图文快印"),
        seed=8101,
    )
    # Block 2: Midground Slab (x in [-50.0, -26.20], y in [+78.5, +144.0], 17 upper + 2F = 19F, Z_top = 63.4 m)
    _sunshine_slab_block(
        root, p, -50.0, -26.20, 78.5, 144.0, upper_floors=17, se_corner_drum=False,
        shops=("房产经纪", "社区生鲜", "美发沙龙", "家常菜馆", "便利店", "宠物医院", "烘焙坊", "药房"),
        seed=8102,
    )
    # Block 3: North-Mid Slab (x in [-49.0, -26.00], y in [+148.5, +210.0], 16 upper + 2F = 18F, Z_top = 60.1 m)
    _sunshine_slab_block(
        root, p, -49.0, -26.00, 148.5, 210.0, upper_floors=16, se_corner_drum=False,
        seed=8103,
    )

    # Block 4: Northern E-W Oriented Horizon Slab (x in [-58.0, -25.4], y in [+222.0, +260.0], 20F Z = +0.15..+65.5 m)
    # Presents its broad white-mullioned & ochre-banded South facade toward Main (closing left horizon of TYG_01_axis!)
    b4_x0, b4_x1, b4_y0, b4_y1 = -58.0, -25.4, 222.0, 260.0
    b4_cx, b4_cy = 0.5 * (b4_x0 + b4_x1), 0.5 * (b4_y0 + b4_y1)
    b4_w, b4_l, b4_h = b4_x1 - b4_x0, b4_y1 - b4_y0, 65.35
    root.box((b4_cx, b4_cy, Z0 + 0.5 * b4_h), (b4_w, b4_l, b4_h), p["wall_grey"])
    root.box((b4_cx, b4_cy, Z0 + b4_h + 0.25), (b4_w + 0.7, b4_l + 0.7, 0.50), p["trim_white"])
    b4_south = root.child((b4_cx, b4_y0, 0.0), 0.0)
    rng4 = Random(8104)
    for idx_c, ux_c in enumerate((-11.5, -4.0, 3.5, 11.0)):
        if idx_c % 2 == 1:
            b4_south.box((ux_c, -0.06, 6.0 + 0.5 * (b4_h - 6.0)), (4.5, 0.12, b4_h - 6.0), p["wall_ochre"])
        _trapezoidal_bay_stack(
            b4_south, ux_c, 6.0, 18, 3.28, width=3.5, proj_d=0.80,
            spandrel_mat=p["wall_ochre" if idx_c % 2 == 1 else "trim_white"],
            trim_mat=p["trim_white"],
            glass_mats=(p["bay_glass"], p["bay_glass_alt"]),
            rng=rng4,
        )


def _build_southwest_brick_pavilion_and_rear(root, p):
    """2A-2B. SW 2-3F Terracotta-Brown Brick Vertical-Fin Pavilion + Rear 22F Beige Residential Slab."""
    # --- 2A) Left Clinic Wing (`美中宜和妇儿医院`, x in [-54.0,-26.1], y in [-46.0,-12.4], Z = +0.15..+9.8 m) ---
    cl_x0, cl_x1 = -54.0, -26.1
    cl_y0, cl_y1 = -46.0, -12.4
    cl_cx, cl_cy = 0.5 * (cl_x0 + cl_x1), 0.5 * (cl_y0 + cl_y1)
    cl_w, cl_l, cl_h = cl_x1 - cl_x0, cl_y1 - cl_y0, 9.65

    root.box((cl_cx-1.6,cl_cy,Z0+.5*cl_h),(cl_w-3.2,cl_l,cl_h),p["clinic_brick"])
    for u,l in ((-44.45,3.10),(-13.47,2.14)):
        root.box((cl_x1-1.6,u,Z0+.5*cl_h),(3.2,l,cl_h),p["clinic_brick"])
    root.box((cl_x1-1.6,cl_cy,9.53),(3.21,cl_l,.54),p["clinic_brick"])
    root.box((cl_x1-1.6,cl_cy,3.63),(3.21,cl_l,.49),p["clinic_brick"])
    cl_east = root.child((cl_x1, cl_cy, 0.0), 0.5 * math.pi)
    # Ground-floor recessed glass clinic lobby & blue 3D title "美中宜和"
    _quad_face(cl_east,.48,.35,Z0,cl_l-5.15,3.32,p["clear_glass"])
    for k in range(16):
        cl_east.box((-13.63+1.878*k,.29,1.82),(.081,.16,3.34),p["ac_cage"])
    for k in range(6):
        cl_east.box((-11.+4.38*k,1.69,3.26),(2.7,.3,.095),p["interior_warm"])
    cl_east.text_3d("美中宜和", (6.5, -0.14, 3.65), 0.86, p["sign_blue"], max_width=8.5, depth=0.08)

    # Double-height recessed blue-green glass + 15 crisp vertical white concrete sun-shading fins (Z = 3.7..9.3 m)!
    _quad_face(cl_east,.48,.30,3.75,cl_l-5.15,5.54,p["clinic_glass"])
    for fy_fin in [y for y in (-38.5 + 1.80 * k for k in range(15)) if y <= -13.0]:
        root.box((-25.72, fy_fin, 6.48), (0.86, 0.20, 5.55), p["clinic_fin"])

    # Gently curved overhanging white concrete clinic roof slab (Z = +9.25..+9.65 m, max X = -25.10 < -24.80!)
    n_rc = 10
    for i in range(n_rc):
        ya = cl_y0 + 1.0 + i * ((cl_l - 1.5) / n_rc)
        yb = cl_y0 + 1.0 + (i + 1) * ((cl_l - 1.5) / n_rc)
        za = 9.30 + 0.38 * math.sin(math.pi * (i / n_rc))
        zb = 9.30 + 0.38 * math.sin(math.pi * ((i + 1) / n_rc))
        root.beam((-25.55, ya, za), (-25.55, yb, zb), 1.05, 0.28, p["clinic_fin"])

    # Right Stepped 3-Story Brown-Brick Gym Corner Tower & Signboard (y in [-12.4, -2.5], Z = +0.15..+12.4 m)
    # Recessed gym entrance & bright yellow/red signboard bay (y in [-12.4, -6.2])
    root.box((-42.,-9.3,1.37),(24.,6.2,2.44),p["interior_dark"])
    root.box((-40.5,-9.3,6.47),(27.,6.2,7.76),p["clinic_brick"])
    for u in (-12.2,-6.4):
        root.box((-28.5,u,1.37),(3.,.4,2.44),p["clinic_brick"])
    gym_s = root.child((-27.0, -9.3, 0.0), 0.5 * math.pi)
    _quad_face(gym_s, 0.0, 0.20, Z0 + 0.12, 5.4, 2.35, p["clear_glass"])
    for q in (-2.64,-1.31,0.,1.31,2.64):
        gym_s.box((q,.16,1.42),(.072,.12,2.49),p["ac_cage"])
    gym_s.box((0.,.11,.195),(5.62,.68,.09),p["podium_trim"])
    gym_s.box((0.0, -0.10, 3.85), (5.8, 0.22, 2.55), p["gym_board"])
    gym_s.text_3d("游龙阳光 游泳健身会所", (0.0, -0.24, 4.35), 0.56, p["sign_yellow"], max_width=5.2, depth=0.05)
    gym_s.text_3d("活动进行中", (0.0, -0.24, 3.28), 0.66, p["sign_red"], max_width=5.0, depth=0.05)

    # Projecting 3-story brown-brick corner stair tower (x in [-36.0, -25.6], y in [-6.2, -2.5], Z = +0.15..+12.4 m)
    root.box((-30.8, -4.35, Z0 + 6.125), (10.4, 3.7, 12.25), p["clinic_brick"])
    tw_east = root.child((-25.6, -4.35, 0.0), 0.5 * math.pi)
    _quad_face(tw_east, 0.0, -0.04, 2.1, 1.35, 8.9, p["bay_glass"])
    for zbar in (4.8, 7.6, 10.4):
        tw_east.box((0.0, -0.08, zbar), (1.45, 0.12, 0.16), p["clinic_fin"])

    # Recessed white connector between the red-brick stair and the cool
    # residential corner, with a folded rain cap. The old gate hut here
    # blocked this transition in both directions.
    root.box((-35.5,.75,3.86),(13.,6.5,7.42),p["trim_white"])
    root.box((-35.5,.75,7.63),(13.35,6.64,.14),p["podium_trim"])
    for edge in (-1,1):
        tw_east.box((1.52*edge,-.21,6.29),(.66,.46,12.23),p["clinic_brick"])
    tw_east.box((0.,-.203,12.07),(3.57,.45,.65),p["clinic_brick"])
    for i in range(1,64):
        z=.18+.181*i
        for edge in (-1,1):
            tw_east.box((edge*1.52,-.443,z),(.636,.022,.012),p["tea_mahogany"])
    _quad_face(gym_s,0.,-.066,5.49,4.92,1.9,p["bay_glass"])
    for dx in (-1.24,0.,1.24):
        gym_s.box((dx,-.099,6.44),(.073,.126,1.95),p["ac_cage"])
    gym_s.box((0.,-.3,5.21),(6.16,.72,.14),p["shop_dark"])

    # --- 2B) Rear 22-Story Pale-Beige & White-Grid Residential Slab (x in [-104,-66], y in [-54,-8], H=71.5 m) ---
    for rx0, rx1, ry0, ry1, flrs, r_top in (
        (-104.0, -66.0, -54.0, -8.0, 22, 71.5),
        (-102.0, -68.0, 20.0, 82.0, 20, 66.0),
        (-54.0, -26.2, -115.0, -52.0, 15, 48.0),
    ):
        rcx, rcy = 0.5 * (rx0 + rx1), 0.5 * (ry0 + ry1)
        rw, rl, rh = rx1 - rx0, ry1 - ry0, r_top - Z0
        rfh = (rh - 2.5) / flrs
        root.box((rcx, rcy, Z0 + 0.5 * rh), (rw, rl, rh), p["rear_beige"])
        root.box((rcx, rcy, r_top + 0.25), (rw + 0.7, rl + 0.7, 0.50), p["trim_white"])
        for fx, fy, span, fyaw in (
            (rx1, rcy, rl, 0.5 * math.pi),
            (rcx, ry1, rw, math.pi),
            (rcx, ry0, rw, 0.0),
        ):
            rs = root.child((fx, fy, 0.0), fyaw)
            nc = max(4, round((span - 3.0) / 4.6))
            dc = (span - 3.0) / nc
            for c_i in range(nc):
                uc = -0.5 * (span - 3.0) + (c_i + 0.5) * dc
                for f in range(1, flrs + 1):
                    zf = Z0 + 2.0 + (f - 1) * rfh
                    rs.box((uc, -0.04, zf + 0.5 * (rfh - 0.55)), (dc * 0.68, 0.10, rfh - 0.55), p["trim_white"])
                    _quad_face(rs, uc, -0.10, zf + 0.10, dc * 0.58, rfh - 0.75, p["bay_glass_alt"])
                    if (f + c_i) % 3 == 0:
                        rs.box((uc + 0.38 * dc, -0.18, zf + 0.45), (0.72, 0.32, 0.50), p["ac_white"])


def _build_east_viaduct_backdrop(root, p):
    """3. East-of-Viaduct set-back residential blocks (x in [+104,+142]) leaving open sky behind piers."""
    east_blocks = (
        (106.0, 140.0, 18.0, 72.0, 11, 36.5),
        (104.0, 138.0, 96.0, 158.0, 13, 42.0),
        (108.0, 142.0, 182.0, 248.0, 12, 39.0),
    )
    for x0, x1, y0, y1, flrs, zt in east_blocks:
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        w, l, h = x1 - x0, y1 - y0, zt - Z0
        fh = (h - 3.0) / flrs
        root.box((cx, cy, Z0 + 0.5 * h), (w, l, h), p["east_grey"])
        root.box((cx, cy, zt + 0.25), (w + 0.6, l + 0.6, 0.50), p["east_cream"])
        ws = root.child((x0, cy, 0.0), -0.5 * math.pi)
        nc = max(5, round((l - 4.0) / 5.5))
        dc = (l - 4.0) / nc
        for j in range(nc):
            uc = -0.5 * (l - 4.0) + (j + 0.5) * dc
            if j % 2 == 1:
                ws.box((uc, -0.22, Z0 + 0.5 * h), (dc * 0.65, 0.44, h - 0.8), p["east_cream"])
            for f in range(1, flrs + 1):
                zf = Z0 + 2.5 + (f - 1) * fh
                _quad_face(ws, uc, -0.46 if j % 2 == 1 else -0.04, zf + 0.65, dc * 0.52, fh - 0.95, p["bay_glass_alt"])


def build_blocks(ir, root):
    """Assemble Sunshine Express bay-window slabs, SW brick pavilion & East backdrop for BJ03 B08 beiyuan."""
    p = _palette(ir)
    _build_parcel_grounds(root, p)
    west=root.child((0.,WEST_SHIFT,0.))
    _build_sunshine_express_west(west,p)
    _build_southwest_brick_pavilion_and_rear(west,p)
    _build_east_viaduct_backdrop(root, p)


build = build_blocks
