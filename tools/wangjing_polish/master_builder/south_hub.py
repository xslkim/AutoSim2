"""South & East Greater Wangjing Unified Hub (`wangjing-south-hub`, `E in [-500..3800], N in [6900..8850]`).

Unifies all 4 outer Greater Wangjing districts onto ONE seamless Guomao ENU coordinate frame
with zero cross-tile truncation or 106m offset:
  1. `syq-ikea` (四元桥 · 宜家家居):
     - True OSM `w996319871` cross-tile IKEA megabox (`88.7 x 171.8 x 23.2 m` at `(59.3015, 7219.1515)`,
       `rot = -39.96 deg`) via `ikea_mall.build_ikea_complex_world`!
     - True OSM Siyuan West Bridge (`四元西桥`, `17116/17117` at world `(41.2, 7065.0)`) + 3 folded-beam
       pedestrian stairways (`圆柱墩+矩形牛腿+PVC排水管`) + sweeping intermediate vehicular ramp +
       continuous 4-carriageway North 4th Ring Rd East (`西北 / 东北` pavement directional arrows,
       crash barrels, galvanized W-beam median, curved twin highway lamps, `四元桥 / 京密路 G101` exit gantry)!
  2. `jingmi` (京密路 G101 · 首都机场线曲线双箱梁高架):
     - Full handcrafted `districts/beijing/jingmi/` (`street`, `landmark`, `env`, `context`) in exact
       georeferenced Guomao ENU (`origin = (859.2, 7035.6, 0.0)`, `rot = -40.23 deg`).
  3. `art798` (798 艺术区 — 706北一街包豪斯折拱厂房 / 798路 UCCA / 酒仙桥北路北门):
     - Full handcrafted `districts/beijing/art798/` (`street`, `landmark`, `env`, `context`) at
       `origin = (2894.0, 8257.0, 0.0)`.
  4. `art751` (751 D·Park — 751北路架空蒸汽主管与格构支座 / 79煤气罐双烟囱 / 751中街四层管廊):
     - Full handcrafted `districts/beijing/art751/` (`street`, `landmark`, `env`, `context`) at
       `origin = (3145.0, 8278.0, 0.0)`.
  5. Seamless `4.3 x 1.95 km` GIS Background Fabric & Multi-Level Siyuanqiao Interchange Ramps:
     - Continuous asphalt roads, elevated concrete interchange ramps (`motorway_link` / `trunk_link` / `bridge=yes`),
       green parks, and ~1,050 fenestrated OSM urban & industrial brick buildings filling all gaps!
"""

from __future__ import annotations

import importlib.util
import math
from pathlib import Path
from random import Random
import sys
from typing import Any, Dict, List, Sequence, Tuple

import shapely as s
from shapely.geometry import LineString, Polygon, box as sbox

REPO_ROOT = Path(__file__).resolve().parents[3]
DISTRICTS_BJ = REPO_ROOT / "districts" / "beijing"

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree  # noqa: E402
from beijing_assets.road import crack_seals, iron_cover, worn_tracks  # noqa: E402

from .bev_plan import SOUTH_BOUNDS  # noqa: E402
from .fabric_and_roads import _extrude_architectural_building, _paint_arterial_markings  # noqa: E402


def _load_district_modules(parcel_name: str, mod_names: Sequence[str]) -> Dict[str, Any]:
    """Safely load `districts/beijing/<parcel>/<mod>.py` under isolated `sys.modules` keys."""
    pdir = DISTRICTS_BJ / parcel_name
    saved: Dict[str, Any] = {}
    alias_keys = list(mod_names) + ["ikea_mall"]
    for k in alias_keys:
        if k in sys.modules:
            saved[k] = sys.modules.pop(k)
    sys.path.insert(0, str(pdir))
    loaded: Dict[str, Any] = {}
    try:
        for mname in mod_names:
            fpath = pdir / f"{mname}.py"
            if not fpath.is_file():
                continue
            unique_name = f"_as2_dist_{parcel_name.replace('-', '_')}_{mname}"
            spec = importlib.util.spec_from_file_location(unique_name, fpath)
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[unique_name] = mod
            sys.modules[mname] = mod
            spec.loader.exec_module(mod)
            loaded[mname] = mod
    finally:
        if str(pdir) in sys.path:
            sys.path.remove(str(pdir))
        for k in alias_keys:
            sys.modules.pop(k, None)
        sys.modules.update(saved)
    return loaded


def _build_true_world_siyuanqiao_ikea(ir: Any, syq_mods: Dict[str, Any]) -> Tuple[s.Polygon, s.Polygon]:
    """Build true-coordinate IKEA (`w996319871`) + true-coordinate Siyuan West Bridge (`四元西桥`)
    and continuous 4-carriageway North 4th Ring Rd East corridor (`E in [-320..260], N in [6920..7460]`).

    Returns `(street_keepout_poly, building_keepout_poly)` in world Guomao ENU.
    """
    ikea_mod = syq_mods["ikea_mall"]
    st_mod = syq_mods["street"]
    lm_mod = syq_mods["landmark"]
    env_mod = syq_mods["env_traffic"]

    world_sc = ir.batch("south_hub_syq_ikea_world", category="core")

    # 1. TRUE OSM `w996319871` IKEA Beijing Siyuanqiao Megabox (`88.70 x 171.78 x 23.20 m`!)
    #    SE Golden-Yellow Corner at exact Guomao ENU `(59.3015, 7219.1515)`, rotation `-39.96 deg`!
    ikea_mod.build_ikea_complex_world(
        ir,
        world_sc,
        world_anchor_xy=(59.3015, 7219.1515),
        world_rotation_deg=-39.96,
        sw_width=88.70,
        se_depth=171.78,
        wall_height=23.20,
        include_vehicles=False,  # High-poly wheeled GLB vehicles spawned via pinned_traffic.json!
        shop_index_base=40,
    )
    # Tone IKEA's blue metal panels to natural winter atmospheric blue (`SYQ_01_facade` & `C04-R`)
    for m_entry in getattr(ir, "materials", []):
        m_nm = str(m_entry.get("name", "")).lower()
        if "ikea_blue" in m_nm:
            m_entry["color"] = [0.175, 0.380, 0.615]
            m_entry["rough"] = 0.48

    # 2. TRUE WORLD SIYUAN WEST BRIDGE & NORTH 4TH RING RD EAST 4-CARRIAGEWAY CORRIDOR
    #    Shifted +151.4 m SE along the -42.0 deg ring road from (-135.0, 7191.0) -> (-22.49, 7089.69)
    #    so `x_center = 64.0` lands at exact OSM `17116/17117` Siyuan West Bridge `(41.2, 7065.0)`!
    #    In this frame:
    #      - `C04-R (-83.18, 7142.63)` is at `lx = -80.5, ly = -1.2`
    #      - `Ref_SYQ_01_facade (-56.8, 7120.2)` is at `lx = -45.9, ly = -1.0`
    #      - `C04-F & C04-D (-3.83, 7075.70)` is at `lx = +23.3, ly = -0.3`
    #      - Pedestrian folded stairway is at `lx = +33.5 -> +55.5, ly = +5.40` (right in front of C04-F/D!)
    #      - Siyuan West Bridge box-girder overpass is at `lx = +55.5 .. +72.5` (`x_center = 64.0`)!
    ring_origin = (-22.49, 7089.69, 0.0)
    ring_rot_rad = math.radians(-42.0)
    root = world_sc.child(ring_origin, ring_rot_rad)

    bm = st_mod.bridge_palette(ir, prefix="SYQ_WB_")
    lp = lm_mod._palette(ir)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SYQ_WS_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4d5054", rough=0.83, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#43464a", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3e4044", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#2a2b2c", rough=0.55)
    gutter_conc = mat("GutterConc", "#7f7c76", rough=0.82)
    subgrade = mat("Subgrade", "#45423d", rough=0.92)
    lot_apron = mat("LotApron", "#838079", rough=0.84)
    tree_earth = mat("TreeBeltEarth", "#595246", rough=0.90)
    winter_turf = mat("WinterTurf", "#60664a", rough=0.88)
    island_top = mat("IslandConcTop", "#a39f96", rough=0.76)
    curb_conc = mat("CurbConc", "#949088", rough=0.77)
    sw_paver = mat("SidewalkPaver", "#96928b", rough=0.80)
    paint_white = mat("PaintWhiteLine", "#e6e3d8", rough=0.55, kind="paint")
    paint_faded = mat("PaintFaded", "#c8c5bb", rough=0.66, kind="paint")
    tactile_yellow = mat("TactilePaving", "#d6a435", rough=0.64, kind="paint")
    galv_wbeam = mat("GalvWBeam", "#9aa0a6", rough=0.40, metal=0.65, kind="metal")
    galv_post = mat("GalvPost", "#7a7f84", rough=0.46, metal=0.60, kind="metal")
    white_rail = mat("WhiteGuardrail", "#eaedf0", rough=0.35, metal=0.16, kind="paint")
    barrel_yellow = mat("CrashBarrelYellow", "#e5b524", rough=0.42, kind="paint")
    barrel_red = mat("CrashBarrelRed", "#c9352c", rough=0.42, kind="paint")
    cast_iron = mat("CastIron", "#484441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#202123", rough=0.90)
    steel_galv = ir.mat("SYQ_WE_Galv", "#bcc2c7", kind="metal", rough=0.32, metal=0.72)
    dark_back = ir.mat("SYQ_WE_DarkSteel", "#2f343a", kind="metal", rough=0.45, metal=0.45)
    sign_blue = ir.mat("SYQ_WE_SignBlue", "#1953a0", kind="paint", rough=0.32)
    sign_white = ir.mat("SYQ_WE_SignWhite", "#f3f4f0", kind="paint", rough=0.34)
    lamp_emit = ir.mat("SYQ_WE_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    bark = ir.mat("SYQ_WE_Bark", "#5f584e", rough=0.88)
    twig = ir.mat("SYQ_WE_Twig", "#655c50", rough=0.85)
    hedge_core = ir.mat("SYQ_WE_HedgeCore", "#445236", kind="leaf", rough=0.80)
    hedge_leaves = [
        ir.mat("SYQ_WE_Hedge0", "#4d5c3c", kind="leaf", rough=0.78),
        ir.mat("SYQ_WE_Hedge1", "#5f6845", kind="leaf", rough=0.80),
    ]
    pines = [
        ir.mat("SYQ_WE_Pine0", "#294028", kind="leaf", rough=0.76),
        ir.mat("SYQ_WE_Pine1", "#385233", kind="leaf", rough=0.74),
        ir.mat("SYQ_WE_Pine2", "#223621", kind="leaf", rough=0.78),
    ]

    x_lo, x_hi = -195.0, 175.0  # Full 370m unbroken 4-carriageway corridor!

    # Subgrade, flanks, greenbelt verge (`ly in [44.2..126.0]` between ring road and Yiju South Rd / IKEA!)
    root.extrude_shapely(sbox(x_lo - 5.0, -45.0, x_hi + 5.0, 145.0), -0.36, -0.045, wall_mat=subgrade, top_mat=subgrade)
    root.extrude_shapely(sbox(x_lo, 48.2, x_hi, 124.0), -0.04, 0.125, wall_mat=winter_turf, top_mat=winter_turf)
    root.extrude_shapely(sbox(x_lo, 124.0, x_hi, 138.0), -0.04, 0.01, wall_mat=asphalt, top_mat=asphalt)  # Yiju South Rd (`宜居南路`)
    root.extrude_shapely(sbox(x_lo, -42.0, x_hi, -11.5), -0.04, 0.135, wall_mat=lot_apron, top_mat=lot_apron)
    root.extrude_shapely(sbox(x_lo, 44.2, x_hi, 48.2), -0.04, 0.150, wall_mat=tree_earth, top_mat=tree_earth)

    # 4 Carriageways of North 4th Ring Rd East at Z = 0.000 m
    for cy0, cy1 in ((-5.50, 4.20), (6.60, 18.20), (20.40, 31.80), (33.60, 41.50)):
        root.extrude_shapely(sbox(x_lo, cy0, x_hi, cy1), -0.045, 0.0, wall_mat=asphalt, top_mat=asphalt)
    root.extrude_shapely(sbox(54.0, -34.0, 74.0, 95.0), -0.044, -0.002, wall_mat=asphalt_patch, top_mat=asphalt_patch)

    for gy in (-5.36, 4.06, 6.74, 18.06, 20.54, 31.66, 33.74, 41.36):
        root.paint_shapely(sbox(x_lo, gy - 0.13, x_hi, gy + 0.13), 0.0012, gutter_conc)

    worn_tracks(root, x_lo + 10.0, x_hi - 10.0, (-3.1, 1.6, 8.6, 12.3, 16.0, 22.5, 26.1, 29.7, 35.6, 39.4), asphalt_wear, seed=20402)
    crack_seals(root, [(-56.0, 0.9, -28.0, 1.4), (-42.0, -1.8, -18.0, -2.1), (8.0, 0.8, 32.0, 1.3)], tar_seam, seed=20403)
    for mx, my in ((-62.0, 1.8), (-38.0, -1.7), (-12.0, 1.5), (14.0, 1.9), (34.0, -1.8)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Edge lines & dashed lane markings
    for sy_line in (-5.20, 3.88, 6.90, 17.90, 20.70, 31.50, 33.90, 41.20):
        root.paint_shapely(sbox(x_lo, sy_line - 0.075, x_hi, sy_line + 0.075), 0.0032, paint_white)
    xd = x_lo + 5.0
    while xd + 3.8 <= x_hi - 5.0:
        root.paint_shapely(sbox(xd, -0.73, xd + 3.8, -0.57), 0.0032, paint_faded)
        xd += 9.4
    for dy_dash in (10.45, 14.15, 24.30, 27.95, 37.55):
        xd = x_lo + 5.0 + (2.5 if dy_dash > 20.0 else 0.0)
        while xd + 4.0 <= x_hi - 5.0:
            root.paint_shapely(sbox(xd, dy_dash - 0.075, xd + 4.0, dy_dash + 0.075), 0.0032, paint_white)
            xd += 10.0

    # Foreground directional pavement arrows (`Ref_SYQ_01_facade` @ `lx=-45.9, ly=-1.0` looking `67 deg`!)
    for ax_p, ay_p in ((-38.5, -1.2), (-38.5, 0.6), (-22.0, -1.6), (4.0, -1.6)):
        root.paint_shapely(sbox(ax_p - 1.8, ay_p - 0.18, ax_p + 1.4, ay_p + 0.18), 0.016, paint_white)
        root.poly3d(
            [(ax_p + 1.4, ay_p - 0.48, 0.016), (ax_p + 2.5, ay_p, 0.016), (ax_p + 1.4, ay_p + 0.48, 0.016)],
            paint_white,
        )

    # Gore chevron markings & yellow-red crash cushion barrel on SW separator island nose (`C04-R` & `Ref_SYQ_01_facade`!)
    for gx_b in (-58.0, 18.0):
        for ci in range(4):
            cx_g = gx_b - 5.2 + ci * 1.35
            root.poly3d(
                [(cx_g, 4.10, 0.0035), (cx_g + 0.45, 4.10, 0.0035), (cx_g + 1.15, 3.35, 0.0035), (cx_g + 0.70, 3.35, 0.0035)],
                paint_white,
            )
        for ring_i in range(5):
            zb0 = 0.22 + ring_i * 0.17
            root.cylinder((gx_b, 4.90, zb0), (gx_b, 4.90, zb0 + 0.17), 0.42, barrel_red if ring_i % 2 == 1 else barrel_yellow, segments=16)

    # Separator islands, sidewalks, galvanized W-beam central crash barrier & NE white modular guardrail
    root.extrude_shapely(sbox(x_lo, 4.20, x_hi, 6.60), -0.01, 0.220, wall_mat=curb_conc, top_mat=island_top)
    fx = 31.0
    while fx + 2.5 <= 73.0:
        root.box((fx, 4.42, 0.76), (0.04, 0.04, 1.08), bm["mesh_fence"])
        root.cylinder((fx, 4.42, 1.28), (fx + 2.5, 4.42, 1.28), 0.018, bm["mesh_fence"], segments=6)
        root.cylinder((fx, 4.42, 0.36), (fx + 2.5, 4.42, 0.36), 0.015, bm["mesh_fence"], segments=6)
        fx += 2.5

    root.extrude_shapely(sbox(x_lo, 18.20, x_hi, 20.40), -0.01, 0.180, wall_mat=curb_conc, top_mat=island_top)
    xp = x_lo + 4.0
    while xp <= x_hi - 4.0:
        root.box((xp, 19.30, 0.49), (0.09, 0.14, 0.62), galv_post)
        root.box((xp, 19.30, 0.63), (0.11, 0.42, 0.12), galv_post)
        xp += 2.50
    for side_s in (-1.0, 1.0):
        wy = 19.30 + side_s * 0.23
        root.extrude_shapely(sbox(x_lo + 2.0, wy - 0.024, x_hi - 2.0, wy + 0.024), 0.68, 0.77, wall_mat=galv_wbeam, top_mat=galv_wbeam)
        root.extrude_shapely(sbox(x_lo + 2.0, wy - 0.024, x_hi - 2.0, wy + 0.024), 0.51, 0.60, wall_mat=galv_wbeam, top_mat=galv_wbeam)

    root.extrude_shapely(sbox(x_lo, 31.80, x_hi, 33.60), -0.01, 0.180, wall_mat=curb_conc, top_mat=island_top)
    for gx_range in ((x_lo + 8.0, 54.0), (74.0, x_hi - 8.0)):
        gx = gx_range[0]
        while gx + 2.40 <= gx_range[1]:
            root.box((gx, 32.70, 0.21), (0.14, 0.22, 0.06), cast_iron)
            root.box((gx, 32.70, 0.49), (0.06, 0.06, 0.58), white_rail)
            root.cylinder((gx + 0.04, 32.70, 0.28), (gx + 2.36, 32.70, 0.28), 0.018, white_rail, segments=8)
            root.cylinder((gx + 0.04, 32.70, 0.74), (gx + 2.36, 32.70, 0.74), 0.022, white_rail, segments=8)
            for pk in range(5):
                px_k = gx + 0.26 + pk * 0.47
                root.cylinder((px_k, 32.70, 0.28), (px_k, 32.70, 0.73), 0.013, white_rail, segments=6)
            gx += 2.40

    root.extrude_shapely(sbox(x_lo, -11.50, x_hi, -5.50), -0.01, 0.150, wall_mat=curb_conc, top_mat=sw_paver)
    root.extrude_shapely(sbox(x_lo + 2.0, -7.38, x_hi - 2.0, -7.02), 0.148, 0.155, wall_mat=tactile_yellow, top_mat=tactile_yellow)
    root.extrude_shapely(sbox(x_lo, 41.50, x_hi, 44.20), -0.01, 0.150, wall_mat=curb_conc, top_mat=sw_paver)
    root.extrude_shapely(sbox(x_lo + 2.0, 42.68, x_hi - 2.0, 43.02), 0.148, 0.155, wall_mat=tactile_yellow, top_mat=tactile_yellow)

    # 3. SIYUAN WEST BRIDGE OVERPASS (`x_center = 64.0`), 3 FOLDED PEDESTRIAN STAIRWAYS & SWEEPING CURVED RAMP
    island_pier_ys = (-8.20, 5.40, 19.30, 32.70, 45.20, 60.50, 75.20)
    st_mod.build_overpass_span(root, bm, x_center=64.0, half_w=8.50, y_min=-28.5, y_max=92.0, pier_ys=island_pier_ys)
    st_mod.build_pedestrian_folded_stairway(root, bm, y_center=42.95, x_foot=24.50, x_bridge=55.50, corbel_dir_y=1.0)
    st_mod.build_pedestrian_folded_stairway(root, bm, y_center=5.40, x_foot=33.50, x_bridge=55.50, corbel_dir_y=1.0)
    st_mod.build_pedestrian_folded_stairway(root, bm, y_center=42.95, x_foot=96.00, x_bridge=72.50, corbel_dir_y=1.0)

    # Sweeping curved vehicular interchange ramp passing smoothly underneath Siyuan West Bridge
    p0, p1, p2 = (18.0, 88.0, 3.95), (60.0, 56.0, 5.15), (108.0, 44.5, 6.45)

    def bezier_ramp(t: float) -> Tuple[float, float, float, float, float]:
        u = 1.0 - t
        bx = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        by = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        bz = u * u * p0[2] + 2.0 * u * t * p1[2] + t * t * p2[2]
        tx = 2.0 * u * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * u * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tl = max(1e-6, math.hypot(tx, ty))
        return bx, by, bz, -ty / tl, tx / tl

    ramp_ring = (
        (-2.10, 0.00), (2.10, 0.00), (3.15, 0.92), (3.55, 0.98),
        (3.55, 1.56), (3.26, 1.56), (3.26, 1.02), (-3.26, 1.02),
        (-3.26, 1.56), (-3.55, 1.56), (-3.55, 0.98), (-3.15, 0.92),
    )
    ramp_rmats = (
        bm["soffit"], bm["web"], bm["soffit"], bm["fascia"], bm["fascia"], bm["web"],
        bm["asphalt"], bm["web"], bm["fascia"], bm["fascia"], bm["soffit"], bm["web"],
    )
    nr = len(ramp_ring)
    n_rt = 24
    r_verts = []
    for k in range(n_rt + 1):
        bx, by, bz, nx, ny = bezier_ramp(k / n_rt)
        for u_off, dz_off in ramp_ring:
            r_verts.append((bx + nx * u_off, by + ny * u_off, bz + dz_off))
    r_faces, r_fmats = [], []
    for k in range(n_rt):
        ba, bb = k * nr, (k + 1) * nr
        for i in range(nr):
            j = (i + 1) % nr
            r_faces.append((ba + i, ba + j, bb + j, bb + i))
            r_fmats.append(ramp_rmats[i])
    root.mesh(r_verts, r_faces, r_fmats)
    for t_pier in (0.12, 0.30, 0.50, 0.76, 0.94):
        bx, by, bz, nx, ny = bezier_ramp(t_pier)
        if 54.5 <= bx <= 73.5 and any(abs(by - py_u) < 3.5 for py_u in island_pier_ys):
            continue
        yaw_p = math.atan2(ny, nx)
        root.cylinder((bx, by, 0.14), (bx, by, bz - 0.68), 0.56, bm["pier"], segments=16)
        root.box((bx, by, bz - 0.36), (4.30, 1.30, 0.66), bm["cap"], local_yaw=yaw_p)

    # 4. CURVED TWIN HIGHWAY LAMPS, BLUE `四元桥 / 京密路` SIGN & WINTER GREENBELT TREES (`Ref_SYQ_01_facade`!)
    #    Note: `Ref_SYQ_01_facade` is at `lx = -45.9, ly = -1.0` looking `67 deg`:
    #    - Right foreground curved twin lamppost in Screenshot 1 Left is on the SW separator island at `lx = -31.5, ly = 5.4`!
    #    - Right-edge blue exit directional sign in Screenshot 1 Left is at `lx = -18.5, ly = 5.4` (or central median `lx = -12.0, ly = 19.3`)!
    for lx_l in (-145.0, -106.0, -68.0, -31.5, 6.0, 44.0, 92.0, 134.0):
        env_mod.curved_twin_lamp(root, steel_galv, lamp_emit, lx_l, 5.4, z0=0.22, yaw=0.0, height=11.8)
    for lx_r in (-125.0, -86.0, -48.0, -10.0, 28.0, 84.0, 122.0):
        env_mod.curved_twin_lamp(root, steel_galv, lamp_emit, lx_r, 32.7, z0=0.18, yaw=0.0, height=11.5)
    for ly_b in (-8.0, 24.0, 56.0):
        env_mod.curved_twin_lamp(root, steel_galv, lamp_emit, 57.2, ly_b, z0=9.60, yaw=math.pi * 0.5, height=8.6)

    # Blue highway exit directional sign visible on right edge of `Ref_SYQ_01_facade` & `C04-R`!
    env_mod._exit_sign_gantry(root, steel_galv, sign_blue, sign_white, dark_back, x_pos=-2.5)
    env_mod._exit_sign_gantry(root, steel_galv, sign_blue, sign_white, dark_back, x_pos=42.0)

    # Clipped winter hedge + natural deciduous winter trees & scattered conifers in the greenbelt between ring road & IKEA
    # (Spaced naturally so IKEA's blue facade & golden-yellow `IKEA / 宜家家居` letters read clearly through the bare winter branches!)
    for hx0, hx1, sh in ((-150.0, -12.0, 71101), (82.0, 155.0, 71102)):
        hlen = hx1 - hx0
        root.box((0.5 * (hx0 + hx1), 32.70, 0.52), (hlen, 0.86, 0.68), hedge_core)
        hedge_fringe(root.child((hx0, 32.70, 0.18)), Random(sh), twig, hedge_leaves, hlen, 0.86, 0.68)

    rng_t = Random(71099)
    for idx_t, tx in enumerate(range(-155, 150, 9)):
        if 20 <= tx <= 74:
            continue
        ty = 46.5 + (idx_t % 4) * 5.2
        fine = -110 <= tx <= 25
        winter_street_tree(
            root.child((float(tx), float(ty), 0.15)),
            Random(71200 + idx_t),
            bark,
            twig,
            scale=rng_t.uniform(0.96, 1.22),
            fine_branches=fine,
            trunk_sides=10 if fine else 8,
        )
        if idx_t % 5 == 2 and tx < 15:
            evergreen_cypress(
                root.child((float(tx) + 4.5, float(ty) + 12.0, 0.13)),
                Random(71400 + idx_t),
                bark,
                pines,
                height=rng_t.uniform(5.6, 7.4),
                radius=1.55,
            )

    # Distant dark charcoal modernist office high-rise behind Siyuan West Bridge (`Ref_SYQ_01_facade` center-right skyline!)
    tx0, tx1, ty0, ty1, th = 96.0, 114.0, 74.0, 94.0, 34.0
    tcx, tcy, tw, td = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), tx1 - tx0, ty1 - ty0
    root.box((tcx, tcy, 0.5 * th), (tw, td, th), lp["charcoal_tower"])
    root.box((tcx, tcy, th + 0.25), (tw + 0.3, td + 0.3, 0.50), lp["charcoal_rib"])
    for fl in range(12):
        zf0 = 1.2 + fl * 2.65
        lm_mod._quad_x(root, tx0 - 0.06, ty0 + 0.4, ty1 - 0.4, zf0, zf0 + 1.85, lp["fglass_dark"][fl % 4], face_east=False)
        lm_mod._quad_y(root, tx0 + 0.4, tx1 - 0.4, ty0 - 0.06, zf0, zf0 + 1.85, lp["fglass_dark"][(fl + 1) % 4], face_south=True)

    # Compute world keepout polygons so GIS background roads/buildings merge cleanly without Z-fighting
    cr, sr = math.cos(ring_rot_rad), math.sin(ring_rot_rad)

    def l2w(lx: float, ly: float) -> Tuple[float, float]:
        return (ring_origin[0] + cr * lx - sr * ly, ring_origin[1] + sr * lx + cr * ly)

    street_ko = Polygon([l2w(x_lo, -38.0), l2w(x_hi, -38.0), l2w(x_hi, 136.0), l2w(x_lo, 136.0)])
    ikea_ko = Polygon([(-24.0, 7265.0), (68.0, 7198.0), (192.0, 7352.0), (96.0, 7428.0)])
    bldg_ko = street_ko.union(ikea_ko)
    return street_ko, bldg_ko


def _build_elevated_osm_ramps(scope: Any, p: Dict[str, Any], bridge_roads: Sequence[Dict[str, Any]], skip_zone: s.Polygon) -> int:
    """Extrude elevated concrete interchange ramps (`motorway_link`, `trunk`, `bridge=yes`) across Siyuanqiao & Airport Expwy."""
    conc_m = p["curb_granite"]
    asph_m = p["asphalt_main"]
    rail_m = p["galv_steel"]
    count = 0
    for r in bridge_roads:
        geom = r["geom"].difference(skip_zone)
        if geom.is_empty:
            continue
        hw = max(4.2, float(r["half_width_m"]) * 0.82)
        z_deck = 7.8 if r["subtype"] in ("motorway", "trunk") else 6.4
        z_sof = z_deck - 1.15
        for line in getattr(geom, "geoms", [geom]):
            if not isinstance(line, LineString) or line.length < 18.0:
                continue
            deck_poly = line.buffer(hw, cap_style=2, join_style=1).simplify(0.25, preserve_topology=True)
            parapet_poly = deck_poly.exterior.buffer(0.28, join_style=1)
            scope.extrude_shapely(deck_poly, z_sof, z_deck, wall_mat=conc_m, top_mat=asph_m)
            scope.extrude_shapely(parapet_poly, z_deck, z_deck + 0.72, wall_mat=conc_m, top_mat=rail_m)
            n_piers = max(1, int(line.length // 34.0))
            for kp in range(1, n_piers + 1):
                pt = line.interpolate((kp / (n_piers + 1)) * line.length)
                scope.cylinder((pt.x, pt.y, 0.0), (pt.x, pt.y, z_sof + 0.05), 0.62, conc_m, segments=12)
            count += 1
    return count


def build_wangjing_south_hub(
    ir: Any,
    f_pal: Dict[str, Any],
    south_buildings: Sequence[Dict[str, Any]],
    south_roads: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Assemble `wangjing-south-hub` (`syq-ikea` + `jingmi` + `art798` + `art751` + 4.3x1.95km GIS fabric)."""
    # 1. True-world Siyuanqiao & IKEA (`syq-ikea`)
    syq_mods = _load_district_modules("syq-ikea", ["ikea_mall", "street", "landmark", "env_traffic"])
    syq_street_ko, syq_bldg_ko = _build_true_world_siyuanqiao_ikea(ir, syq_mods)

    # 2. Jingmi Rd G101 & Curved Capital Airport Express Viaduct (`jingmi`)
    jm_mods = _load_district_modules("jingmi", ["street", "landmark", "env_traffic", "context"])
    jm_origin = (859.2, 7035.6, 0.0)
    jm_rot = math.radians(-40.23)
    for key in ("street", "landmark", "env", "context"):
        mod_k = "env_traffic" if key == "env" else key
        fn_k = f"build_{key}"
        sc = ir.batch(f"south_hub_jingmi_{key}", category="core").child(jm_origin, jm_rot)
        getattr(jm_mods[mod_k], fn_k)(ir, sc)
    jm_ko = LineString([(740.0, 6895.0), (1120.0, 7345.0)]).buffer(105.0, cap_style=2)

    # 3. 798 Art Zone — All 3 Sectors (`art798`: 706 North 1st St, 798 Rd UCCA, Jiuxianqiao North Rd)
    a798_mods = _load_district_modules("art798", ["street", "landmark", "env_traffic", "context"])
    a798_origin = (2894.0, 8257.0, 0.0)
    for key in ("street", "landmark", "env", "context"):
        mod_k = "env_traffic" if key == "env" else key
        fn_k = f"build_{key}"
        sc = ir.batch(f"south_hub_art798_{key}", category="core").child(a798_origin, 0.0)
        getattr(a798_mods[mod_k], fn_k)(ir, sc)
    a798_ko = s.union_all(
        [
            sbox(2740.0, 8185.0, 3032.0, 8485.0),  # Sector A: 706 North 1st St & Enjoy Art Museum
            sbox(2675.0, 7995.0, 2905.0, 8120.0),  # Sector B: 798 Rd UCCA
            sbox(2520.0, 8405.0, 2785.0, 8520.0),  # Sector C: Jiuxianqiao North Rd gate
        ]
    )

    # 4. 751 D·Park — Overhead Steam Mains, 79 Gasometer, Twin Smokestacks & 751 Middle St (`art751`)
    a751_mods = _load_district_modules("art751", ["street", "landmark", "env_traffic", "context"])
    a751_origin = (3145.0, 8278.0, 0.0)
    for key in ("street", "landmark", "env", "context"):
        mod_k = "env_traffic" if key == "env" else key
        fn_k = f"build_{key}"
        sc = ir.batch(f"south_hub_art751_{key}", category="core").child(a751_origin, 0.0)
        getattr(a751_mods[mod_k], fn_k)(ir, sc)
    a751_ko = sbox(3002.0, 8162.0, 3380.0, 8392.0)

    # 5. Seamless 4.3 x 1.95 km GIS Ground, Surface Roads, Elevated Interchange Ramps & Background OSM Fabric
    street_keepout = s.union_all([syq_street_ko, jm_ko, a798_ko, a751_ko])
    bldg_keepout = s.union_all([syq_bldg_ko, jm_ko, a798_ko, a751_ko])

    g_sc = ir.batch("south_hub_gis_ground_and_roads", category="core")
    x0, y0, x1, y1 = SOUTH_BOUNDS
    pad_s = 70.0
    # South border pad=70, North border flush at y1=8850.0 so it meets wangjing-north-core cleanly!
    world_box = sbox(x0 - pad_s, y0 - pad_s, x1 + pad_s, y1)
    g_sc.box((0.5 * (x0 + x1), 0.5 * (y0 - pad_s + y1), -0.26), (x1 - x0 + 2 * pad_s + 10.0, y1 - (y0 - pad_s), 0.36), f_pal["subgrade"])

    surface_bufs = []
    bridge_roads = []
    for r in south_roads:
        if r.get("bridge"):
            bridge_roads.append(r)
        else:
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    if surface_bufs:
        road_union = s.union_all(surface_bufs).intersection(world_box).difference(street_keepout).simplify(0.25, preserve_topology=True)
        g_sc.paint_shapely(road_union, z=-0.012, mat=f_pal["asphalt_main"])
    else:
        road_union = Polygon()

    sidewalk_blocks = world_box.difference(road_union).difference(street_keepout).simplify(0.35, preserve_topology=True)
    g_sc.paint_shapely(sidewalk_blocks, z=0.11, mat=f_pal["sidewalk_paver"], skirt_z=-0.012, skirt_mat=f_pal["curb_granite"])

    # Paint arterial markings on non-keepout primary/secondary roads (麗都花园路 / 酒仙桥路 / 花家地街 / 望京西路 / 广顺南大街)
    filtered_roads = []
    for r in south_roads:
        if not r.get("bridge") and r["subtype"] in ("primary", "secondary"):
            g_diff = r["geom"].intersection(world_box).difference(street_keepout.buffer(4.0))
            if not g_diff.is_empty:
                rc = dict(r)
                rc["geom"] = g_diff
                filtered_roads.append(rc)
    _paint_arterial_markings(g_sc, f_pal, filtered_roads)

    # Elevated Siyuanqiao & Airport Expressway concrete interchange ramps
    n_ramps = _build_elevated_osm_ramps(g_sc, f_pal, bridge_roads, street_keepout)

    # Extrude all non-overlapping South/East OSM buildings (Huajiadi, Lido, Jiuxianqiao, 798/751 industrial periphery, Siyuanqiao towers)
    b_sc = ir.batch("south_hub_gis_buildings", category="core")
    n_south_bldg = 0
    for b in south_buildings:
        if b["tier"] == "hero":
            continue
        c = b["poly"].centroid
        if c.y >= y1:
            continue
        if b["poly"].intersects(bldg_keepout):
            continue
        _extrude_architectural_building(b_sc, f_pal, b, detailed=(b["tier"] == "corridor"))
        n_south_bldg += 1

    return {
        "south_gis_buildings": n_south_bldg,
        "south_elevated_ramps": n_ramps,
        "south_gis_faces": g_sc.buf.num_faces + b_sc.buf.num_faces,
    }
