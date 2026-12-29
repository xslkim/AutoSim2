"""One shared Shichuang model for joined roads and bounded preview. Reuses the BJ09 footprint and podium."""
from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

SHICHUANG_TOWER_OSM = [
    (-13001.47, 14043.45),
    (-12997.12, 14034.56),
    (-12998.03, 14029.76),
    (-12992.89, 14028.74),
    (-12985.43, 14027.25),
    (-12973.30, 14029.76),
    (-12956.12, 14038.20),
    (-12952.91, 14037.52),
    (-12950.17, 14034.78),
    (-12945.81, 14034.78),
    (-12942.01, 14036.49),
    (-12906.65, 14052.33),
    (-12916.95, 14075.37),
    (-12959.78, 14055.75),
    (-12962.99, 14061.92),
    (-12966.66, 14065.34),
    (-12972.38, 14062.83),
    (-12972.61, 14058.72),
    (-13000.10, 14045.95),
]

SHICHUANG_PODIUM_OSM = [
    (-12992.89, 14028.74),
    (-12980.82, 14002.95),
    (-12973.36, 14005.97),
    (-12972.15, 14003.46),
    (-12968.85, 14005.10),
    (-12964.04, 14009.77),
    (-12956.48, 14012.28),
    (-12949.03, 14013.77),
    (-12950.41, 14016.27),
    (-12934.76, 14022.95),
    (-12942.01, 14036.49),
    (-12945.81, 14034.78),
    (-12950.17, 14034.78),
    (-12952.91, 14037.52),
    (-12956.12, 14038.20),
    (-12973.30, 14029.76),
    (-12985.43, 14027.25),
]


def shichuang_palette(ir, prefix: str = "SC_W_") -> dict:
    return {
        "terra_main": ir.mat(f"{prefix}TerraMain", "#bd7662", rough=0.64),
        "terra_dark": ir.mat(f"{prefix}TerraDark", "#8c5142", rough=0.72),
        "terra_trim": ir.mat(f"{prefix}TerraTrim", "#d4aa98", rough=0.58),
        "ribbon_glass": ir.mat(f"{prefix}RibbonGlass", "#425e74", kind="facade_glass", rough=0.08, metal=0.20),
        "hinge_glass": ir.mat(f"{prefix}HingeGlass", "#587a94", kind="facade_glass", rough=0.07, metal=0.26),
        "mullion_silver": ir.mat(f"{prefix}MullionSilver", "#b8bfc6", kind="metal", rough=0.32, metal=0.58),
        "mullion_dark": ir.mat(f"{prefix}MullionDark", "#282e36", kind="metal", rough=0.38, metal=0.48),
        "podium_white": ir.mat(f"{prefix}PodiumWhite", "#eceee9", rough=0.46),
        "podium_seam": ir.mat(f"{prefix}PodiumSeam", "#c3c7cc", rough=0.54),
        "pilotis_col": ir.mat(f"{prefix}PilotisColumn", "#e2e3df", rough=0.52),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#2c404d", kind="facade_glass", rough=0.08),
        "soffit_warm": ir.mat(f"{prefix}CanopySoffit", "#efe0bf", rough=0.38, emit=0.45),
        "logo_blue": ir.mat(f"{prefix}LogoBlue", "#1c6ab5", kind="paint", rough=0.35),
        "logo_red": ir.mat(f"{prefix}LogoRed", "#c6362c", kind="paint", rough=0.35),
        "monument_stone": ir.mat(f"{prefix}MonumentGranite", "#b79e88", kind="stone", rough=0.68),
        "plinth": ir.mat(f"{prefix}Plinth", "#5a5c60", rough=0.78),
    }


def build(
    ir,
    target_scope,
    *,
    scope_origin_xy: tuple[float, float] = (0.0, 0.0),
    clip_x_max: float | None = None,
    clip_y_max: float | None = None,
) -> dict:

    p = shichuang_palette(ir)
    ox, oy = scope_origin_xy
    x_lim = 1e9 if clip_x_max is None else float(clip_x_max)
    y_lim = 1e9 if clip_y_max is None else float(clip_y_max)
    clip_rect = sbox(-1e6, -1e6, x_lim, y_lim)

    def emit_poly(poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
        c = poly.intersection(clip_rect)
        if c.is_empty:
            return
        loc = translate(c, xoff=-ox, yoff=-oy)
        target_scope.extrude_shapely(loc, z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)

    tower_poly = Polygon(SHICHUANG_TOWER_OSM)
    z_base = 8.40
    z_top = 43.60

    # 1. Deeply Recessed 1F-2F Glass Lobby (`-3.10 m` setback!) & Proud Round White Pilotis Columns (`弧楼首柱`)
    emit_poly(tower_poly.buffer(-3.10), 0.14, 7.25, p["podium_glass"])
    emit_poly(tower_poly.buffer(-0.20), 7.25, 7.55, p["mullion_dark"])
    emit_poly(tower_poly, 7.55, z_base, p["podium_white"])
    emit_poly(tower_poly.buffer(0.14), z_base - 0.18, z_base + 0.08, p["mullion_silver"])

    pilotis_pts = [
        (-13000.2, 14041.8),
        (-12997.4, 14035.0),
        (-12996.8, 14030.6),
        (-12991.5, 14029.2),
        (-12984.5, 14028.0),
        (-12975.0, 14029.8),
    ]
    for px_c, py_c in pilotis_pts:
        if px_c <= x_lim - 0.7 and py_c <= y_lim - 0.7:
            target_scope.cylinder((px_c - ox, py_c - oy, 0.14), (px_c - ox, py_c - oy, 0.55), 0.54, p["plinth"], 14)
            target_scope.cylinder((px_c - ox, py_c - oy, 0.55), (px_c - ox, py_c - oy, 7.55), 0.49, p["pilotis_col"], 14)

    # Upper-floor setback and stacked recessed loggias. Only the curved upper facade
    # extends over the original plinth. The hinge and courtyard remain in ENU.
    curve = []
    for i in range(21):
        t = i / 20.
        # Quadratic Bezier through the south-facing arc and the tangent to the east wing.
        curve.append(tuple((1-t)**2*a + 2*t*(1-t)*b + t*t*c for a,b,c in
                     [(-13000.,-12989.,-12956.12),(14028.9,14014.,14038.20)]))
    shell = Polygon([(-13003.1,14042.1),(-13000.,14034.5)]+curve+SHICHUANG_TOWER_OSM[7:])
    recess = sbox(-13004.,14027.4,-12996.,14041.8)
    inside = shell.buffer(-.47).difference(recess)
    n_upper = 8
    fh = (z_top-z_base)/n_upper
    for i in range(n_upper):
        z = z_base + i*fh
        emit_poly(shell.buffer(.065),z,z+.14,p['terra_trim'])
        emit_poly(shell,z+.14,z+1.64,p['terra_main'])
        emit_poly(inside,z+1.64,z+fh-.24,p['ribbon_glass'])
        emit_poly(shell,z+fh-.24,z+fh,p['terra_dark'])
        emit_poly(shell.buffer(-.045),z+1.64,z+1.72,p['mullion_dark'])
        for a,b in zip(curve,curve[1:]):
            angle=math.atan2(b[1]-a[1],b[0]-a[0])
            mx,my=a[0]-.42*math.sin(angle), a[1]+.42*math.cos(angle)
            target_scope.box((mx-ox,my-oy,z+(1.65+fh-.24)/2),
                             (.106,.20,fh-1.86),p['mullion_dark'],local_yaw=angle)
        # Corner floor returns and the back wall of each open balcony.
        emit_poly(shell.intersection(recess),z+1.64,z+1.73,p['terra_trim'])
    emit_poly(shell,z_top,z_top+.85,p['terra_main'])
    emit_poly(shell.buffer(.11),z_top+.85,z_top+1.05,p['terra_trim'])
    emit_poly(shell.intersection(sbox(-13005.,14018.,-12957.,14048.)),z_top+1.05,z_top+2.04,p['terra_main'])
    # Recessed lower lobby's western end, visible between the freestanding pilotis.
    emit_poly(shell.difference(tower_poly),7.64,8.4,p['podium_white'])
    for x,y in curve[1:15:4]:
        target_scope.cylinder((x-ox,y-oy,.15),(x-ox,y-oy,7.72),.44,p['pilotis_col'],16)

    hx, hy = -12951.2, 14036.2
    if hx + 3.4 <= x_lim and hy + 3.4 <= y_lim:
        target_scope.cylinder((hx - ox, hy - oy, z_base), (hx - ox, hy - oy, z_top + 2.1), 4.12, p["hinge_glass"], 32)
        for fi in range(n_upper + 1):
            hz = z_base + fi * fh
            target_scope.cylinder((hx - ox, hy - oy, hz - 0.07), (hx - ox, hy - oy, hz + 0.07), 4.18, p["mullion_silver"], 32)

    x_s0, y_s0 = -12943.5, 14035.8
    x_s1, y_s1 = -12908.0, 14051.7
    wing_yaw = math.atan2(y_s1 - y_s0, x_s1 - x_s0)
    for k in range(12):
        t = k / 11.0
        wx_p = x_s0 + t * (x_s1 - x_s0)
        wy_p = y_s0 + t * (y_s1 - y_s0)
        if wx_p <= x_lim - 1.0 and wy_p <= y_lim - 1.0:
            target_scope.box((wx_p - ox, wy_p - oy, 0.5 * (z_base + z_top)), (1.93, 0.64, z_top - z_base), p["terra_main"], local_yaw=wing_yaw)

    # 3. Strengthened 2-Story Bright White Entrance Podium (`加强弧楼裙房的可见深度`, `w915791974`!)
    podium_poly = Polygon(SHICHUANG_PODIUM_OSM)
    emit_poly(podium_poly, 0.14, 0.52, p["plinth"])
    # Deep `-2.05 m` 1F colonnade shadow recess behind white square piers!
    emit_poly(podium_poly.buffer(-2.05), 0.52, 5.15, p["podium_glass"])
    emit_poly(podium_poly, 5.15, 6.25, p["podium_white"])
    emit_poly(podium_poly.buffer(-0.28), 6.25, 7.65, p["podium_glass"])
    emit_poly(podium_poly, 7.65, 8.95, p["podium_white"])
    emit_poly(podium_poly.buffer(0.06), 7.58, 7.68, p["podium_seam"])
    emit_poly(podium_poly.buffer(0.18), 8.95, 9.22, p["mullion_silver"])

    col_pts = [
        (-12989.5, 14021.5),
        (-12984.5, 14011.0),
        (-12979.2, 14004.2),
        (-12971.0, 14004.8),
        (-12961.5, 14010.2),
        (-12951.0, 14014.2),
        (-12941.0, 14019.5),
    ]
    for cx_p, cy_p in col_pts:
        if cx_p <= x_lim - 0.6 and cy_p <= y_lim - 0.6:
            target_scope.box((cx_p - ox, cy_p - oy, 2.85), (0.86, 0.86, 4.70), p["podium_white"])

    # A pale projecting signboard over the shaded porte-cochere faces the avenue.
    west=target_scope.child((-12987.8-ox,14015.45-oy,0.),math.radians(-64.8))
    west.box((0.,-1.22,6.92),(17.35,1.54,3.83),p['podium_white'])
    west.box((0.,-1.81,5.02),(17.48,2.84,.26),p['mullion_dark'])
    west.box((0.,-1.81,4.85),(17.,2.76,.07),p['soffit_warm'])
    for i in range(12):
        west.box((i*1.46-8.03,.94,2.64),(.11,.24,4.36),p['mullion_silver'])
    for x in (-7.7,0.,7.7):
        west.box((x,-1.48,2.50),(.52,.52,4.85),p['pilotis_col'])
    for i in range(6):
        west.box((i*2.8-7.,-2.0,6.92),(.024,.023,3.7),p['podium_seam'])
    west.text_3d("实创", (0.,-2.06,6.91),1.27,p['logo_red'],local_yaw=0.,bold=True,depth=.08)
    west.text_3d("S",(-2.85,-2.06,6.91),2.10,p['logo_blue'],local_yaw=0.,bold=True,depth=.08)
    lx_s, ly_s = -12958.5, 14011.4
    if lx_s <= x_lim - 4.0 and ly_s <= y_lim - 2.0:
        sign_yaw = math.atan2(14022.95 - 14005.10, -12934.76 - (-12968.85))
        s_sc = target_scope.child((lx_s - ox, ly_s - oy, 0.0), sign_yaw)
        # Deep 3.6 m cantilevered dark entrance canopy with glowing warm downlight soffit (`雨篷落影`!)
        s_sc.box((0.0, -1.85, 4.15), (10.8, 3.60, 0.30), p["mullion_dark"])
        s_sc.box((0.0, -1.85, 3.98), (9.8, 3.10, 0.05), p["soffit_warm"])
        s_sc.text_3d("S", (3.6, -0.20, 7.95), 1.65, p["logo_blue"], local_yaw=0.0, bold=True, depth=0.08)
        s_sc.text_3d("实创", (6.1, -0.20, 8.15), 0.95, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.07)
        s_sc.text_3d("STRONG", (6.1, -0.20, 7.28), 0.42, p["logo_red"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.05)

    if -12988.0 <= x_lim - 3.0 and 14001.5 <= y_lim - 2.0:
        m_sc = target_scope.child((-12988.0 - ox, 14001.5 - oy, 0.14), math.radians(-22.0))
        m_sc.box((0.0, 0.0, 0.16), (6.0, 0.85, 0.32), p["plinth"])
        m_sc.box((0.0, 0.0, 0.82), (5.4, 0.58, 1.32), p["monument_stone"])
        for fi_p in (-2.0, 0.0, 2.0):
            m_sc.cylinder((fi_p, 1.6, 0.0), (fi_p, 1.6, 10.5), 0.045, p["mullion_silver"], 8)

    return p
