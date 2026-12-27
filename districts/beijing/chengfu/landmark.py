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


def _build_tower_a_pale_silver(root, mats):
    """Left pale-silver curtain-wall Tower A (x in [-16.2, +4.2], y in [17.8, 34.60], Z=0.15..78.0m)."""
    tx0, tx1 = -16.20, 4.20
    ty0, ty1 = 17.80, _Y_NORTH_CLIP
    z_pod = 12.60
    z_top = 77.95

    # 1. Three-story stone/aluminum podium colonnade (Z = 0.15..12.60m)
    # Recessed dark podium interior core & watertight north closure wall
    _cbox(root, tx0 + 0.55, tx1 - 0.55, ty0 + 0.65, ty1, 0.15, z_pod, mats["interior_dark"])
    _cbox(root, tx0, tx1, ty1 - 0.25, ty1, 0.15, z_top, mats["silver_stone_dk"])
    # Podium floor slabs visible behind clear glass
    for zp_f in (4.35, 8.45):
        _cbox(root, tx0 + 0.35, tx1 - 0.35, ty0 + 0.25, ty1 - 0.25, zp_f - 0.18, zp_f + 0.18, mats["silver_stone"])
    # Recessed 3F podium glass facade on South (y = 18.35) & East return (x = 3.72)
    _cbox(root, tx0 + 0.55, tx1 - 0.45, ty0 + 0.52, ty0 + 0.60, 0.15, z_pod - 0.35, mats["clear_glass"])
    _cbox(root, tx1 - 0.52, tx1 - 0.44, ty0 + 0.55, ty1 - 0.30, 0.15, z_pod - 0.35, mats["clear_glass"])
    # Dark window mullions & 2F/3F yellow/crimson commercial tenant fascia bands (right bays!)
    _cbox(root, -5.60, -0.95, ty0 + 0.46, ty0 + 0.54, 7.85, 8.55, mats["tenant_gold"])
    _cbox(root, -0.55, 3.45, ty0 + 0.46, ty0 + 0.54, 7.85, 8.55, mats["silver_stone_lt"])
    _cbox(root, -0.55, 3.45, ty0 + 0.46, ty0 + 0.54, 3.95, 4.55, mats["tenant_red"])

    # 5 monumental podium colonnade piers across South face + East return piers + bold podium cornice
    n_bays = 4
    bay_w = (tx1 - tx0 - 0.84) / n_bays
    for bi in range(n_bays + 1):
        px = tx0 + 0.42 + bi * bay_w
        _cbox(root, px - 0.42, px + 0.42, ty0 - 0.08, ty0 + 0.68, 0.15, z_pod - 0.25, mats["silver_stone"])
        if bi < n_bays:
            xm_sub = px + 0.5 * bay_w
            _cbox(root, xm_sub - 0.06, xm_sub + 0.06, ty0 + 0.44, ty0 + 0.58, 0.15, z_pod - 0.30, mats["charcoal"])
    for py in (22.6, 27.4, 32.2):
        _cbox(root, tx1 - 0.65, tx1 + 0.08, py - 0.40, py + 0.40, 0.15, z_pod - 0.25, mats["silver_stone"])
    # Bold projecting podium transition cornice (Z = 12.25..12.80m)
    _cbox(root, tx0 - 0.38, tx1 + 0.38, ty0 - 0.42, ty1, 12.25, 12.80, mats["silver_stone_lt"])
    _cbox(root, tx0 - 0.44, tx1 + 0.44, ty0 - 0.48, ty1, 12.56, 12.74, mats["silver_mullion"])

    # 2. Upper Pale-Silver Curtain-Wall Tower (Z = 12.80..77.95m) with SW 3-story sky-loggia cutouts!
    cut_x = -10.85  # SW corner cutout spans x in [-16.20, -10.85], y in [17.80, 23.10]
    cut_y = 23.10

    # Main L-shaped opaque interior core & floor slabs behind pale-silver curtain glass
    _cbox(root, cut_x + 0.35, tx1 - 0.40, ty0 + 0.45, ty1 - 0.25, z_pod, z_top - 0.3, mats["tower_a_back"])
    _cbox(root, tx0 + 0.45, cut_x + 0.40, cut_y + 0.45, ty1 - 0.25, z_pod, z_top - 0.3, mats["tower_a_back"])

    # Full-height SW corner structural column at (-15.72, 18.28) framing the 5 stacked sky-loggias!
    _cbox(root, tx0 - 0.04, tx0 + 0.94, ty0 - 0.04, ty0 + 0.94, z_pod, z_top, mats["silver_stone_lt"])
    # Framing pilasters along cutout boundary (x = cut_x on south face, y = cut_y on west face)
    _cbox(root, cut_x - 0.34, cut_x + 0.34, ty0 - 0.06, ty0 + 0.55, z_pod, z_top, mats["silver_stone_lt"])
    _cbox(root, tx0 - 0.06, tx0 + 0.55, cut_y - 0.34, cut_y + 0.34, z_pod, z_top, mats["silver_stone_lt"])

    # Outer pale-silver reflective glass planes:
    # South main wing (x in [cut_x, tx1], y = ty0), West rear wing (x = tx0, y in [cut_y, ty1]),
    # East flank (x = tx1, y in [ty0, ty1]), plus recessed inner sky-loggia glass walls!
    _cbox(root, cut_x + 0.20, tx1 - 0.05, ty0 + 0.04, ty0 + 0.14, z_pod + 0.1, z_top - 0.5, mats["pale_glass"])
    _cbox(root, tx0 + 0.04, tx0 + 0.14, cut_y + 0.20, ty1 - 0.25, z_pod + 0.1, z_top - 0.5, mats["pale_glass"])
    _cbox(root, tx1 - 0.14, tx1 - 0.04, ty0 + 0.15, ty1 - 0.25, z_pod + 0.1, z_top - 0.5, mats["pale_glass"])
    # Inner recessed glass walls inside SW sky-loggia cutouts (x = cut_x, y in [ty0, cut_y] & y = cut_y, x in [tx0, cut_x])
    _cbox(root, cut_x - 0.12, cut_x - 0.02, ty0 + 0.45, cut_y, z_pod + 0.1, z_top - 0.5, mats["pale_glass_in"])
    _cbox(root, tx0 + 0.45, cut_x, cut_y - 0.12, cut_y - 0.02, z_pod + 0.1, z_top - 0.5, mats["pale_glass_in"])

    # 17 tower stories (step = 3.80m): interior slabs, fine horizontal louver pinstripes & 3-story loggia beams!
    n_floors = 17
    fh = 3.80
    for fi in range(n_floors + 1):
        zf = z_pod + 0.20 + fi * fh
        is_major_3f = (fi % 3 == 0) or (fi == n_floors)
        if is_major_3f:
            # Thick double-beam horizontal structural band bridging across SW corner sky-loggia!
            _cbox(root, tx0 - 0.32, tx1 + 0.32, ty0 - 0.34, ty1, zf - 0.42, zf + 0.48, mats["silver_stone_lt"])
            _cbox(root, tx0 - 0.38, tx1 + 0.38, ty0 - 0.40, ty1, zf - 0.34, zf - 0.18, mats["silver_mullion"])
            _cbox(root, tx0 - 0.38, tx1 + 0.38, ty0 - 0.40, ty1, zf + 0.24, zf + 0.40, mats["silver_mullion"])
            # Sky-loggia terrace slab & soffit inside the cutout
            _cbox(root, tx0 + 0.10, cut_x + 0.10, ty0 + 0.10, cut_y + 0.10, zf - 0.38, zf + 0.42, mats["silver_stone"])
        else:
            # Standard floor spandrel band on main facades (open at SW loggia!)
            _cbox(root, cut_x - 0.10, tx1 + 0.14, ty0 - 0.14, ty0 + 0.20, zf - 0.16, zf + 0.16, mats["silver_mullion"])
            _cbox(root, tx0 - 0.14, tx0 + 0.20, cut_y - 0.10, ty1, zf - 0.16, zf + 0.16, mats["silver_mullion"])
            _cbox(root, tx1 - 0.20, tx1 + 0.14, ty0 - 0.10, ty1, zf - 0.16, zf + 0.16, mats["silver_mullion"])
            # Glass safety balustrade inside loggia only on intermediate floors if needed (keep airy!)
        if fi < n_floors:
            # 3 fine horizontal aluminum louver/frit lines per story (signature pale texture in WDK_01_facade!)
            for sub in (0.95, 1.90, 2.85):
                zs = zf + sub
                if zs < z_top - 0.6:
                    _cbox(root, cut_x + 0.05, tx1 + 0.05, ty0 - 0.04, ty0 + 0.06, zs - 0.025, zs + 0.025, mats["silver_mullion"])
                    _cbox(root, tx1 - 0.06, tx1 + 0.04, ty0 + 0.05, ty1 - 0.2, zs - 0.025, zs + 0.025, mats["silver_mullion"])
                    _cbox(root, tx0 - 0.04, tx0 + 0.06, cut_y + 0.05, ty1 - 0.2, zs - 0.025, zs + 0.025, mats["silver_mullion"])

    # Vertical silver curtain-wall mullions across South, East, and West wings
    for xv in (-9.1, -7.4, -5.75, -4.1, -2.4, -0.75, 0.9, 2.55, 4.12):
        w_m = 0.11 if xv in (-5.75, -0.75, 4.12) else 0.045
        _cbox(root, xv - w_m, xv + w_m, ty0 - 0.10, ty0 + 0.14, z_pod + 0.2, z_top - 0.2, mats["silver_mullion"])
    for yv in (19.6, 21.4, 23.2, 25.0, 26.8, 28.6, 30.4, 32.2, 34.0):
        _cbox(root, tx1 - 0.14, tx1 + 0.10, yv - 0.05, yv + 0.05, z_pod + 0.2, z_top - 0.2, mats["silver_mullion"])
        if yv > cut_y + 0.3:
            _cbox(root, tx0 - 0.10, tx0 + 0.14, yv - 0.05, yv + 0.05, z_pod + 0.2, z_top - 0.2, mats["silver_mullion"])


def _build_tower_d_sunshine(root, mats):
    """Right-center dark charcoal protruding-slab Tower D ('阳光保险', x in [15.6, 35.6], y in [21.6, 34.60])."""
    dx0, dx1 = 15.60, 35.60
    dy0, dy1 = 21.60, _Y_NORTH_CLIP
    z_base = 0.15
    z_f0 = 11.10
    z_frieze = 68.70
    z_top = 73.75

    rng = Random(404)
    # Dark interior core, watertight north closure wall at y=34.60m, and deep blue-slate curtain glass
    _cbox(root, dx0 + 0.55, dx1 - 0.55, dy0 + 0.55, dy1 - 0.20, z_base, z_top - 0.4, mats["dark_back"])
    _cbox(root, dx0, dx1, dy1 - 0.28, dy1, z_base, z_top, mats["charcoal"])
    # Podium 1F-2F dark colonnade & lobby glazing (Z = 0.15..11.10m)
    _cbox(root, dx0 + 0.20, dx1 - 0.20, dy0 + 0.20, dy1 - 0.25, z_base, z_f0, mats["dark_glass"])
    _cbox(root, dx0 - 0.55, dx1 + 0.55, dy0 - 0.55, dy1, 7.30, 7.68, mats["charcoal"])

    # Upper curtain-wall glass envelope (Z = 11.10..68.70m)
    _cbox(root, dx0 + 0.06, dx1 - 0.06, dy0 + 0.06, dy0 + 0.18, z_f0, z_frieze, mats["dark_glass"])
    _cbox(root, dx0 + 0.06, dx0 + 0.18, dy0 + 0.06, dy1 - 0.25, z_f0, z_frieze, mats["dark_glass"])
    _cbox(root, dx1 - 0.18, dx1 - 0.06, dy0 + 0.06, dy1 - 0.25, z_f0, z_frieze, mats["dark_glass"])

    # 16 tower stories with SIGNATURE 0.92m CANTILEVERED FLOOR-SLAB LEDGES (楼板边沿突出)!
    n_fl = 16
    fh = (z_frieze - z_f0) / n_fl  # 3.60 m
    cant = 0.92
    for fi in range(n_fl + 1):
        zf = z_f0 + fi * fh
        # Main cantilevered dark charcoal floor-slab eyebrow wrapping West, South & East (clipped at y<=34.60!)
        _cbox(root, dx0 - cant, dx1 + cant, dy0 - cant, dy1, zf - 0.19, zf + 0.21, mats["charcoal"])
        # Crisp metallic-anthracite leading nose trim along cantilevered slab edges
        _cbox(root, dx0 - cant - 0.03, dx1 + cant + 0.03, dy0 - cant - 0.03, dy0 - cant + 0.09, zf + 0.04, zf + 0.22, mats["charcoal_lip"])
        _cbox(root, dx0 - cant - 0.03, dx0 - cant + 0.09, dy0 - cant, dy1, zf + 0.04, zf + 0.22, mats["charcoal_lip"])
        _cbox(root, dx1 + cant - 0.09, dx1 + cant + 0.03, dy0 - cant, dy1, zf + 0.04, zf + 0.22, mats["charcoal_lip"])
        # Interior office ceiling/blind variation behind glass (cool sky-lit blinds on mid floors matching photo!)
        if fi < n_fl:
            blind_mat = mats["blind_cyan"] if (5 <= fi <= 8 and rng.random() < 0.72) else mats["dark_slab_in"]
            _cbox(root, dx0 + 0.36, dx1 - 0.36, dy0 + 0.36, dy1 - 0.35, zf + 0.22, zf + fh - 0.22, blind_mat)
            # Horizontal mid-story window transom mullion
            zm = zf + 0.52 * fh
            _cbox(root, dx0 - 0.04, dx1 + 0.04, dy0 - 0.05, dy0 + 0.08, zm - 0.035, zm + 0.035, mats["charcoal_lip"])
            _cbox(root, dx0 - 0.05, dx0 + 0.08, dy0 - 0.04, dy1 - 0.15, zm - 0.035, zm + 0.035, mats["charcoal_lip"])

    # 4-bay primary dark vertical structural columns on South face (20.0m) + intermediate mullions
    for bi in range(5):
        xc = dx0 + 0.32 + bi * ((dx1 - dx0 - 0.64) / 4.0)
        _cbox(root, xc - 0.30, xc + 0.30, dy0 - 0.32, dy0 + 0.22, z_base, z_top - 0.35, mats["charcoal"])
        if bi < 4:
            bay_s = (dx1 - dx0 - 0.64) / 4.0
            for sub in (1, 2):
                xs = xc + bay_s * sub / 3.0
                _cbox(root, xs - 0.055, xs + 0.055, dy0 - 0.10, dy0 + 0.12, z_f0, z_frieze, mats["charcoal_lip"])
    # 3-bay primary dark vertical structural columns on West face (x = 15.60) & East face (x = 35.60)
    for bj in range(4):
        yc = dy0 + 0.32 + bj * ((dy1 - dy0 - 0.64) / 3.0)
        for x_side, s_dir in ((dx0, -1), (dx1, 1)):
            _cbox(
                root,
                x_side - 0.22 if s_dir > 0 else x_side - 0.32,
                x_side + 0.32 if s_dir > 0 else x_side + 0.22,
                yc - 0.28,
                yc + 0.28,
                z_base,
                z_top - 0.35,
                mats["charcoal"],
            )
        if bj < 3:
            bay_w_y = (dy1 - dy0 - 0.64) / 3.0
            for sub in (1, 2):
                ys = yc + bay_w_y * sub / 3.0
                _cbox(root, dx0 - 0.10, dx0 + 0.12, ys - 0.055, ys + 0.055, z_f0, z_frieze, mats["charcoal_lip"])

    # Top crown spandrel frieze (Z = 68.70..73.15m) + bold cantilevered flat roof cornice (Z = 73.15..73.75m)
    _cbox(root, dx0 - 0.12, dx1 + 0.12, dy0 - 0.12, dy1, z_frieze, 73.15, mats["charcoal"])
    _cbox(root, dx0 - 1.38, dx1 + 1.38, dy0 - 1.38, dy1, 73.15, z_top, mats["charcoal"])
    _cbox(root, dx0 - 1.42, dx1 + 1.42, dy0 - 1.42, dy0 - 1.26, 73.32, z_top + 0.04, mats["charcoal_lip"])
    _cbox(root, dx0 - 1.42, dx0 - 1.26, dy0 - 1.42, dy1, 73.32, z_top + 0.04, mats["charcoal_lip"])

    # Signature South Crown Emblem & Unmirrored 3D Channel Letters: [Sun Disc] 阳光保险 (local_yaw = 0.0 -> -Y!)
    root.cylinder((21.15, dy0 - 0.12, 70.95), (21.15, dy0 - 0.28, 70.95), 0.96, mats["sun_gold"], 22)
    root.cylinder((21.15, dy0 - 0.25, 70.95), (21.15, dy0 - 0.34, 70.95), 0.64, mats["sun_core"], 18)
    root.text_3d(
        "阳光保险",
        (27.10, dy0 - 0.22, 70.92),
        1.64,
        mats["sign_white"],
        local_yaw=0.0,
        max_width=8.5,
        bold=True,
        depth=0.14,
    )


def _build_recessed_center_and_east_wings(root, mats):
    """Recessed 14F dark grid tower + open steel spire mast (Z=65m) + 12F east dark wing."""
    # 1. Center recessed 14F dark exoskeleton tower (x in [4.5, 15.3], y in [25.6, 34.60], Z = 0.15..56.6m)
    cx0, cx1 = 4.50, 15.30
    cy0, cy1 = 25.60, _Y_NORTH_CLIP
    cz_top = 56.60
    _cbox(root, cx0 + 0.3, cx1 - 0.3, cy0 + 0.3, cy1 - 0.2, 0.15, cz_top - 0.3, mats["dark_back"])
    _cbox(root, cx0, cx1, cy1 - 0.25, cy1, 0.15, cz_top, mats["charcoal"])
    _cbox(root, cx0 + 0.08, cx1 - 0.08, cy0 + 0.06, cy0 + 0.16, 3.65, cz_top - 0.3, mats["dark_glass"])
    for fi in range(15):
        zf = 3.65 + fi * 3.76
        _cbox(root, cx0 - 0.45, cx1 + 0.25, cy0 - 0.58, cy1, zf - 0.18, zf + 0.18, mats["charcoal"])
    for bx in (4.75, 8.20, 11.65, 15.05):
        _cbox(root, bx - 0.26, bx + 0.26, cy0 - 0.26, cy0 + 0.20, 3.65, cz_top, mats["charcoal"])
    _cbox(root, cx0 - 0.85, cx1 + 0.35, cy0 - 0.90, cy1, cz_top - 0.45, cz_top + 0.10, mats["charcoal"])

    # Signature tall slender open dark-steel vertical spire/frame rising to Z = 65.2m (WDK_01_facade center!)
    sx0, sx1 = 12.55, 15.10
    sy0, sy1 = 24.05, 26.55
    for px in (sx0, sx1):
        for py in (sy0, sy1):
            _cbox(root, px - 0.18, px + 0.18, py - 0.18, py + 0.18, 22.0, 65.20, mats["charcoal"])
    for z_br in range(26, 66, 3):
        _cbox(root, sx0 - 0.20, sx1 + 0.20, sy0 - 0.20, sy0 + 0.16, z_br - 0.14, z_br + 0.14, mats["charcoal_lip"])
        _cbox(root, sx0 - 0.20, sx0 + 0.16, sy0 - 0.20, sy1 + 0.20, z_br - 0.14, z_br + 0.14, mats["charcoal_lip"])

    # 2. East 12F dark sister wing with wide cantilevered flat roof hood (x in [35.8, 49.0], y in [25.8, 34.60])
    ex0, ex1 = 35.80, 49.00
    ey0, ey1 = 25.80, _Y_NORTH_CLIP
    ez_top = 48.55
    _cbox(root, ex0 + 0.3, ex1 - 0.3, ey0 + 0.3, ey1 - 0.2, 0.15, ez_top - 0.3, mats["dark_back"])
    _cbox(root, ex0, ex1, ey1 - 0.25, ey1, 0.15, ez_top, mats["charcoal"])
    _cbox(root, ex0 + 0.08, ex1 - 0.08, ey0 + 0.06, ey0 + 0.16, 0.15, ez_top - 0.4, mats["dark_glass"])
    _cbox(root, ex1 - 0.16, ex1 - 0.06, ey0 + 0.08, ey1 - 0.2, 0.15, ez_top - 0.4, mats["dark_glass"])
    for fi in range(13):
        zf = 3.60 + fi * 3.72
        _cbox(root, ex0, ex1 + 0.72, ey0 - 0.72, ey1, zf - 0.16, zf + 0.18, mats["charcoal"])
    for bx in (36.1, 40.3, 44.5, 48.7):
        _cbox(root, bx - 0.25, bx + 0.25, ey0 - 0.25, ey0 + 0.20, 0.15, ez_top, mats["charcoal"])
    # Bold projecting flat roof hood on right skyline of WDK_01_facade (clipped at y <= 34.60m!)
    _cbox(root, ex0, ex1 + 1.35, ey0 - 1.35, ey1, ez_top - 0.42, ez_top + 0.12, mats["charcoal"])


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
    _cbox(root, 4.20, 15.60, 21.80, _Y_NORTH_CLIP, 0.15, 3.65, mats["granite_step"])
    _cbox(root, 15.60, 35.60, 21.20, 21.80, 0.15, 1.25, mats["granite_dark"])

    # Ceremonial 18-step grey-granite entrance staircase ascending North (y = 16.05 -> 21.85, Z = 0.15 -> 3.65m)
    sx0, sx1 = 5.40, 19.60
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
    for cheek_x in ((4.35, 5.42), (19.58, 20.85)):
        _cbox(root, cheek_x[0], cheek_x[1], 15.95, 22.00, 0.15, 2.25, mats["granite_dark"])
        _cbox(root, cheek_x[0] + 0.12, cheek_x[1] - 0.12, 16.15, 21.80, 2.25, 2.65, mats["shrub_green"])
    for rx_rail in (5.55, 10.20, 14.85, 19.45):
        root.beam((rx_rail, sy0 + 0.1, z0 + 0.90), (rx_rail, sy1, z1 + 0.90), 0.045, 0.055, mats["silver_mullion"])
        for p_k in range(5):
            yp = sy0 + 0.25 + p_k * 1.35
            zp = z0 + (yp - sy0) / (sy1 - sy0) * (z1 - z0)
            root.cylinder((rx_rail, yp, zp), (rx_rail, yp, zp + 0.88), 0.022, mats["silver_mullion"], 6)

    # Twin cobalt-blue & white 'TusPark 启迪' entrance portal lintel signs visible through tree trunks!
    for lx_c, label_txt in ((9.45, "TusPark 启迪"), (14.65, "TusPark 科技园")):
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
    _flared_funnel_canopy(root, 7.15, 21.85, 3.65, 13.75, 2.85, mats)
    _flared_funnel_canopy(root, 12.45, 23.15, 3.65, 13.20, 2.55, mats)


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

    _build_tower_a_pale_silver(root, mats)
    _build_tower_d_sunshine(root, mats)
    _build_recessed_center_and_east_wings(root, mats)
    _build_podium_steps_and_plaza(root, mats)
