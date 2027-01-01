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
from beijing_assets.traffic import cycle as shared_cycle  # noqa: E402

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
    # Calibrate IKEA's corrugated metal panels to authentic cobalt blue (`#23529c`) & bold golden-yellow (`#f7c816`)
    for m_entry in getattr(ir, "materials", []):
        m_nm = str(m_entry.get("name", "")).lower()
        if m_nm.endswith("ikea_blue"):
            m_entry["color"] = [0.137, 0.322, 0.612]  # #23529c authentic IKEA corrugated cobalt blue
            m_entry["rough"] = 0.44
            m_entry["metal"] = 0.16
            m_entry["tile_m"] = 2.2
        elif "ikea_blue_dk" in m_nm:
            m_entry["color"] = [0.094, 0.231, 0.467]  # #183b77 deep corrugation shadow rib
            m_entry["rough"] = 0.48
            m_entry["metal"] = 0.18
        elif "ikea_blue_lt" in m_nm:
            m_entry["color"] = [0.173, 0.380, 0.690]  # #2c61b0 sunlit cobalt cassette highlight
            m_entry["rough"] = 0.42
            m_entry["metal"] = 0.15
        elif m_nm.endswith("ikea_yellow"):
            m_entry["color"] = [0.969, 0.784, 0.086]  # #f7c816 bold IKEA golden-yellow
            m_entry["rough"] = 0.36
            m_entry["emit"] = 0.06

    # Reinforce corrugated vertical rib relief, bold golden-yellow `IKEA 宜家家居` lettering & yellow entrance accent
    ik_rib = ir.mat("SYQ_IK_CorrugRib", "#173972", kind="metal", rough=0.46, metal=0.20)
    ik_yel = ir.mat("SYQ_IK_BoldYellow", "#f7c816", kind="paint", rough=0.34, emit=0.08)
    ik_yel_dk = ir.mat("SYQ_IK_BoldYellowDk", "#c49808", kind="paint", rough=0.48)
    ik_sc = world_sc.child((59.3015, 7219.1515, 0.0), math.radians(-39.96))
    for u_rib in range(-88, -16, 2):
        ik_sc.box((float(u_rib) + 0.35, -0.045, 13.7), (0.075, 0.07, 18.8), ik_rib)
    # Proud high-legibility golden-yellow `IKEA` + `宜家家居` channel letters + yellow entrance portal fascia accent
    ik_sc.text_3d("IKEA", (-54.95, -0.16, 19.28), 3.32, ik_yel_dk, local_yaw=0.0, max_width=14.6, bold=True, depth=0.14)
    ik_sc.text_3d("IKEA", (-55.00, -0.24, 19.32), 3.32, ik_yel, local_yaw=0.0, max_width=14.6, bold=True, depth=0.16)
    ik_sc.text_3d("宜家家居", (-54.95, -0.15, 15.18), 2.74, ik_yel_dk, local_yaw=0.0, max_width=14.1, bold=True, depth=0.12)
    ik_sc.text_3d("宜家家居", (-55.00, -0.22, 15.22), 2.74, ik_yel, local_yaw=0.0, max_width=14.1, bold=True, depth=0.14)
    ik_sc.box((-28.0, -1.32, 4.14), (24.4, 0.16, 0.44), ik_yel)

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
    # White steel bridge parapet railings atop the sweeping interchange ramp & main Siyuan West Bridge deck
    for k in range(n_rt):
        bx0, by0, bz0, nx0, ny0 = bezier_ramp(k / n_rt)
        bx1, by1, bz1, nx1, ny1 = bezier_ramp((k + 1) / n_rt)
        for s_side in (-3.40, 3.40):
            ra = (bx0 + nx0 * s_side, by0 + ny0 * s_side, bz0 + 1.56)
            rb = (bx1 + nx1 * s_side, by1 + ny1 * s_side, bz1 + 1.56)
            root.cylinder((ra[0], ra[1], ra[2]), (ra[0], ra[1], ra[2] + 0.56), 0.032, white_rail, segments=6)
            root.cylinder((ra[0], ra[1], ra[2] + 0.28), (rb[0], rb[1], rb[2] + 0.28), 0.022, white_rail, segments=6)
            root.cylinder((ra[0], ra[1], ra[2] + 0.54), (rb[0], rb[1], rb[2] + 0.54), 0.026, white_rail, segments=6)
    for bx_br in (55.62, 72.38):
        by_s = -27.5
        while by_s + 2.5 <= 90.0:
            root.cylinder((bx_br, by_s, 9.62), (bx_br, by_s, 10.22), 0.035, white_rail, segments=6)
            root.cylinder((bx_br, by_s, 9.92), (bx_br, by_s + 2.5, 9.92), 0.022, white_rail, segments=6)
            root.cylinder((bx_br, by_s, 10.20), (bx_br, by_s + 2.5, 10.20), 0.028, white_rail, segments=6)
            by_s += 2.5

    for t_pier in (0.12, 0.30, 0.50, 0.76, 0.94):
        bx, by, bz, nx, ny = bezier_ramp(t_pier)
        if 54.5 <= bx <= 73.5 and any(abs(by - py_u) < 3.5 for py_u in island_pier_ys):
            continue
        yaw_p = math.atan2(ny, nx)
        root.cylinder((bx, by, 0.14), (bx, by, bz - 0.68), 0.56, bm["pier"], segments=16)
        root.box((bx, by, bz - 0.36), (4.30, 1.30, 0.66), bm["cap"], local_yaw=yaw_p)

    # Outer NE roadside white modular guardrail (`ly = 41.55`) & low grey auxiliary concrete wall (`ly = 44.55`, `h = 1.48m`)
    aux_wall = ir.mat("SYQ_WE_AuxWallGrey", "#8c8982", rough=0.78)
    aux_coping = ir.mat("SYQ_WE_AuxWallCoping", "#6d6b64", rough=0.74)
    lime_wash = ir.mat("SYQ_WE_TreeLime", "#e2dfd6", rough=0.82)
    bark_poplar = ir.mat("SYQ_WE_PoplarPale", "#8b887e", rough=0.84)
    for gx_range in ((x_lo + 8.0, 21.5), (75.0, x_hi - 8.0)):
        gx = gx_range[0]
        while gx + 2.40 <= gx_range[1]:
            root.box((gx, 41.58, 0.18), (0.14, 0.22, 0.06), cast_iron)
            root.box((gx, 41.58, 0.52), (0.06, 0.06, 0.68), white_rail)
            root.cylinder((gx + 0.04, 41.58, 0.30), (gx + 2.36, 41.58, 0.30), 0.018, white_rail, segments=8)
            root.cylinder((gx + 0.04, 41.58, 0.82), (gx + 2.36, 41.58, 0.82), 0.024, white_rail, segments=8)
            for pk in range(4):
                px_k = gx + 0.32 + pk * 0.58
                root.cylinder((px_k, 41.58, 0.30), (px_k, 41.58, 0.81), 0.013, white_rail, segments=6)
            gx += 2.40

    # Continuous low grey auxiliary concrete wall (`h = 1.48 m`) along roadside in front of IKEA (`SYQ_01_facade` & `C04-R`!)
    aw_x0, aw_x1 = -168.0, 18.5
    aw_span = aw_x1 - aw_x0
    aw_mid = 0.5 * (aw_x0 + aw_x1)
    root.box((aw_mid, 44.55, 0.24), (aw_span, 0.44, 0.24), curb_conc)
    root.box((aw_mid, 44.55, 0.88), (aw_span, 0.34, 1.08), aux_wall)
    root.box((aw_mid, 44.55, 1.46), (aw_span + 0.12, 0.46, 0.10), aux_coping)
    for px_w in range(-164, 18, 6):
        root.box((float(px_w), 44.55, 0.86), (0.44, 0.44, 1.24), aux_coping)

    # 4. CURVED TWIN HIGHWAY LAMPS, AUXILIARY LAMP POLES, BLUE `四元桥 / 京密路` SIGN & TALL WINTER POPLAR/WILLOW SCREEN!
    for lx_l in (-145.0, -106.0, -68.0, -31.5, 6.0, 44.0, 92.0, 134.0):
        env_mod.curved_twin_lamp(root, steel_galv, lamp_emit, lx_l, 5.4, z0=0.22, yaw=0.0, height=11.8)
    for lx_r in (-148.0, -118.0, -88.0, -58.0, -28.0, 2.0, 28.0, 84.0, 122.0):
        env_mod.curved_twin_lamp(root, steel_galv, lamp_emit, lx_r, 32.7, z0=0.18, yaw=0.0, height=11.5)
    for lx_aux in (-140.0, -106.0, -72.0, -38.0, -6.0, 17.5):
        env_mod.curved_twin_lamp(root, white_rail, lamp_emit, lx_aux, 43.6, z0=0.16, yaw=0.0, height=10.6)
    for ly_b in (-8.0, 24.0, 56.0):
        env_mod.curved_twin_lamp(root, steel_galv, lamp_emit, 57.2, ly_b, z0=9.60, yaw=math.pi * 0.5, height=8.6)

    # Blue highway exit directional sign visible on right edge of `Ref_SYQ_01_facade` & `C04-R`!
    env_mod._exit_sign_gantry(root, steel_galv, sign_blue, sign_white, dark_back, x_pos=-2.5)
    env_mod._exit_sign_gantry(root, steel_galv, sign_blue, sign_white, dark_back, x_pos=42.0)

    # Clipped winter hedge along separator island (`ly = 32.7`) & auxiliary wall base (`ly = 43.9`)
    for hx0, hx1, sh in ((-156.0, -6.0, 71101), (80.0, 158.0, 71102)):
        hlen = hx1 - hx0
        root.box((0.5 * (hx0 + hx1), 32.70, 0.52), (hlen, 0.86, 0.68), hedge_core)
        hedge_fringe(root.child((hx0, 32.70, 0.18)), Random(sh), twig, hedge_leaves, hlen, 0.86, 0.68)
    root.box((aw_mid, 43.85, 0.46), (aw_span - 2.0, 0.88, 0.62), hedge_core)

    # Dense double-staggered row of tall `11–14.5m` bare winter poplar/willow trees along the roadside in front of IKEA!
    # Screens IKEA's lower wall in `Ref_SYQ_01_facade` & `Pano_C04_R` while letting upper cobalt blue & yellow `IKEA 宜家家居` shine through!
    def _tall_ikea_poplar(tsc: Any, trng: Random, h_m: float) -> None:
        lx_t = trng.uniform(-0.18, 0.18)
        ly_t = trng.uniform(-0.18, 0.18)
        tsc.cylinder((0.0, 0.0, 0.0), (0.08 * lx_t, 0.08 * ly_t, 1.35), 0.21, lime_wash, segments=9, r2=0.185)
        tsc.cylinder((0.08 * lx_t, 0.08 * ly_t, 1.35), (0.3 * lx_t, 0.3 * ly_t, 3.0), 0.185, bark, segments=9, r2=0.15)
        tsc.cylinder((0.3 * lx_t, 0.3 * ly_t, 3.0), (lx_t, ly_t, h_m * 0.78), 0.15, bark_poplar, segments=8, r2=0.062)
        tsc.cylinder((lx_t, ly_t, h_m * 0.78), (1.25 * lx_t, 1.25 * ly_t, h_m), 0.062, twig, segments=6, r2=0.015)
        for bi in range(16):
            tf = (bi + 0.35) / 16.0
            zb = h_m * (0.24 + 0.64 * tf)
            bx_i = lx_t * (0.2 + 0.8 * tf)
            by_i = ly_t * (0.2 + 0.8 * tf)
            az = bi * 2.399 + trng.uniform(-0.20, 0.20)
            reach = (2.45 - 1.15 * tf) * trng.uniform(0.88, 1.16)
            dz = trng.uniform(1.55, 2.45) * (1.06 - 0.34 * tf)
            j1 = (bx_i + reach * math.cos(az), by_i + reach * math.sin(az), zb + dz)
            tsc.cylinder((bx_i, by_i, zb), j1, 0.048 * (1.1 - 0.55 * tf), bark_poplar if tf < 0.45 else twig, segments=6, r2=0.015)
            for s_br in (-1, 0, 1):
                a2 = az + s_br * trng.uniform(0.30, 0.58)
                r2_b = reach * trng.uniform(0.45, 0.75)
                tip = (j1[0] + r2_b * math.cos(a2), j1[1] + r2_b * math.sin(a2), j1[2] + trng.uniform(0.75, 1.45))
                tsc.cylinder(j1, tip, 0.015, twig, segments=4, r2=0.005)

    rng_t = Random(71099)
    tx_f = -164.0
    idx_t = 0
    while tx_f <= 16.5:
        ty_front = 46.2 + (idx_t % 2) * 1.35
        if idx_t % 3 != 2:
            _tall_ikea_poplar(root.child((tx_f, ty_front, 0.14)), Random(71200 + idx_t), rng_t.uniform(11.6, 14.4))
        else:
            winter_street_tree(
                root.child((tx_f, ty_front + 0.6, 0.14)),
                Random(71200 + idx_t),
                bark,
                twig,
                scale=rng_t.uniform(1.18, 1.36),
                fine_branches=(-115.0 <= tx_f <= 16.5),
                trunk_sides=10,
                lime=lime_wash,
            )
        if idx_t % 2 == 0 and tx_f <= 12.0:
            _tall_ikea_poplar(root.child((tx_f + 2.3, 58.5 + (idx_t % 3) * 3.5, 0.13)), Random(71600 + idx_t), rng_t.uniform(11.2, 13.8))
        if idx_t % 4 == 1 and tx_f < 14.0:
            evergreen_cypress(
                root.child((tx_f + 1.8, 52.0 + (idx_t % 2) * 4.5, 0.13)),
                Random(71400 + idx_t),
                bark,
                pines,
                height=rng_t.uniform(5.8, 7.6),
                radius=1.65,
            )
        tx_f += 4.6
        idx_t += 1
    for idx_e, tx_e in enumerate(range(78, 152, 7)):
        winter_street_tree(
            root.child((float(tx_e), 47.0 + (idx_e % 3) * 3.5, 0.14)),
            Random(71800 + idx_e),
            bark,
            twig,
            scale=1.15,
            fine_branches=False,
            lime=lime_wash,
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
    _polish_jingmi_corridor(ir, f_pal, jm_mods, jm_origin, jm_rot)
    jm_ko = LineString([(740.0, 6895.0), (1185.0, 7420.0)]).buffer(105.0, cap_style=2)

    # 3. 798 Art Zone — All 3 Sectors (`art798`: 706 North 1st St, 798 Rd UCCA, Jiuxianqiao North Rd)
    a798_mods = _load_district_modules("art798", ["street", "landmark", "env_traffic", "context"])
    a798_origin = (2894.0, 8257.0, 0.0)
    for key in ("street", "landmark", "env", "context"):
        mod_k = "env_traffic" if key == "env" else key
        fn_k = f"build_{key}"
        sc = ir.batch(f"south_hub_art798_{key}", category="core").child(a798_origin, 0.0)
        getattr(a798_mods[mod_k], fn_k)(ir, sc)
    _polish_art798_sectors(ir, f_pal, a798_origin)
    a798_ko = s.union_all(
        [
            sbox(2740.0, 8185.0, 3032.0, 8485.0),  # Sector A: 706 North 1st St & Enjoy Art Museum
            sbox(2675.0, 7995.0, 2905.0, 8120.0),  # Sector B: 798 Rd UCCA
            sbox(2465.0, 8405.0, 2790.0, 8558.0),  # Sector C: Jiuxianqiao North Rd gate & north winter tree belt
        ]
    )

    # 4. 751 D·Park — Overhead Steam Mains, 79 Spiral Gasometer, Twin Smokestacks & 751 Middle St (`art751`)
    a751_mods = _load_district_modules("art751", ["street", "landmark", "env_traffic", "context"])
    a751_origin = (3145.0, 8278.0, 0.0)
    for key in ("street", "landmark", "env", "context"):
        mod_k = "env_traffic" if key == "env" else key
        fn_k = f"build_{key}"
        sc = ir.batch(f"south_hub_art751_{key}", category="core").child(a751_origin, 0.0)
        getattr(a751_mods[mod_k], fn_k)(ir, sc)
    _polish_art751_gasholder_and_vehicles(ir, f_pal, a751_mods, a751_origin)
    a751_ko = sbox(3002.0, 8162.0, 3385.0, 8392.0)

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


def _polish_jingmi_corridor(
    ir: Any,
    f_pal: Dict[str, Any],
    jm_mods: Dict[str, Any],
    jm_origin: Tuple[float, float, float],
    jm_rot: float,
) -> None:
    """Extend Jingmi Rd G101 viaduct, hoardings, road & dense winter poplars past the old X=1080 single-tile cut (`SYQ_01_axis`, `C03-R`)!"""
    sc = ir.batch("south_hub_jingmi_polish", category="core").child(jm_origin, jm_rot)
    st_mod = jm_mods["street"]
    env_mod = jm_mods["env_traffic"]
    vm = st_mod.viaduct_palette(ir, prefix="JM_PLV_")
    hm = st_mod.hoarding_palette(ir, prefix="JM_PLH_")
    bark_pale = ir.mat("JM_PL_PoplarPale", "#8e8b81", rough=0.84)
    bark_dark = ir.mat("JM_PL_PoplarBase", "#524d45", rough=0.89)
    twig = ir.mat("JM_PL_Twig", "#60594f", rough=0.86)
    median_mesh = ir.mat("JM_PL_MedianMesh", "#62867b", rough=0.86)
    dry_grass = ir.mat("JM_PL_DryGrass", "#9a8663", kind="leaf", rough=0.85)

    z_top_ext = 2.26  # Matches `CREST_RISE = 2.26` at `ly >= 354`
    y_a, y_b = 330.0, 442.0
    span_ext = y_b - y_a
    mid_y = 0.5 * (y_a + y_b)
    sc.box((-4.0, mid_y, 0.5 * z_top_ext - 0.12), (48.0, span_ext, z_top_ext + 0.24), f_pal["subgrade"])
    sc.box((1.6, mid_y, z_top_ext - 0.01), (14.0, span_ext, 0.04), f_pal["asphalt_main"])
    sc.box((-13.7, mid_y, z_top_ext - 0.01), (12.2, span_ext, 0.04), f_pal["asphalt_main"])
    sc.box((-6.5, mid_y, z_top_ext + 0.19), (2.2, span_ext, 0.38), f_pal["curb_granite"])
    sc.quad((-7.2, y_a, z_top_ext + 0.385), (-5.8, y_a, z_top_ext + 0.385), (-5.8, y_b, z_top_ext + 0.385), (-7.2, y_b, z_top_ext + 0.385), median_mesh)
    for solid_x in (-5.14, 5.26, -7.86, -16.95):
        sc.quad((solid_x - 0.075, y_a, z_top_ext + 0.015), (solid_x + 0.075, y_a, z_top_ext + 0.015), (solid_x + 0.075, y_b, z_top_ext + 0.015), (solid_x - 0.075, y_b, z_top_ext + 0.015), f_pal["paint_white"])
    for yd in range(332, 438, 10):
        for dx_l in (-1.70, 1.75, -10.90, -13.95):
            sc.quad((dx_l - 0.075, float(yd), z_top_ext + 0.016), (dx_l + 0.075, float(yd), z_top_ext + 0.016), (dx_l + 0.075, float(yd + 4.0), z_top_ext + 0.016), (dx_l - 0.075, float(yd + 4.0), z_top_ext + 0.016), f_pal["paint_white"])

    # Continue Airport Express twin-box girder & T-piers (`ly = 330.2 .. 438.0`) + green corrugated hoardings + winter poplars!
    ext_piers = (343.4, 367.4, 391.4, 415.4)
    ext_cuts = [330.2, *ext_piers, 438.0]
    ext_spans = [(sa + (0.0 if i == 0 else 0.06), sb - (0.0 if i == len(ext_cuts) - 2 else 0.06)) for i, (sa, sb) in enumerate(zip(ext_cuts, ext_cuts[1:]))]
    st_mod.build_viaduct_spans_and_piers(sc, vm, ext_spans, ext_piers, max_wx=None, ground_z_fn=lambda _y: z_top_ext)

    hsc = sc.child((0.0, 0.0, z_top_ext))
    xv_far = st_mod.x_viaduct(335.0) - 2.55
    st_mod.build_hoarding_run(hsc, hm, [(xv_far, 327.2), (xv_far, 435.0)], face_sign=-1.0, start_idx=95, allow_red=True)
    st_mod.build_hoarding_run(hsc, hm, [(-20.60, 364.2), (-20.60, 435.0)], face_sign=1.0, start_idx=115, allow_red=True)

    # Enrich bare winter poplars & whitewashed winter street trees along both NE & mid-corridor (`SYQ_01_axis` & `C03-F/R`!)
    rng_jm = Random(70888)
    for idx_p, yp in enumerate(range(196, 434, 8)):
        z_g = z_top_ext if yp >= 332 else float(jm_mods["context"].z_grade(float(yp)))
        px_r = st_mod.x_viaduct(float(yp)) + 4.4 + (idx_p % 2) * 1.4
        if not (253 <= yp <= 264):
            env_mod.winter_poplar(sc.child((px_r, float(yp), z_g + 0.12)), Random(70900 + idx_p), bark_pale, bark_dark, twig, scale=rng_jm.uniform(0.96, 1.16))
        winter_street_tree(
            sc.child((-24.2 - (idx_p % 2) * 1.5, float(yp), z_g + 0.15)),
            Random(70960 + idx_p),
            f_pal["bark"],
            f_pal["twig_winter"],
            scale=rng_jm.uniform(1.04, 1.20),
            fine_branches=(yp <= 265),
            lime=f_pal["lime_wash"],
        )
        for _ in range(3):
            sa = rng_jm.random() * math.tau
            sc.cylinder((-6.5, float(yp), z_g + 0.39), (-6.5 + 0.24 * math.cos(sa), float(yp) + 0.24 * math.sin(sa), z_g + 0.82), 0.016, dry_grass, segments=4, r2=0.006)


def _polish_art798_sectors(ir: Any, f_pal: Dict[str, Any], a798_origin: Tuple[float, float, float]) -> None:
    """Enrich 798 Rd UCCA (`C01-UC-F`) with outdoor café parasols/tables/posters & Jiuxianqiao North Rd (`ART_01_axis`) with winter trees & bike corral!"""
    root = ir.batch("south_hub_art798_polish", category="core").child(a798_origin, 0.0)
    pk_pal = f_pal["parked_car_pal"]

    para_yellow = ir.mat("A798_PL_ParasolYellow", "#f2be22", kind="paint", rough=0.58)
    para_cream = ir.mat("A798_PL_ParasolCream", "#ebe3cf", rough=0.64)
    para_brown = ir.mat("A798_PL_ParasolBrown", "#4a382e", rough=0.68)
    cafe_wood = ir.mat("A798_PL_CafeWood", "#7c583a", rough=0.72)
    poster_cyan = ir.mat("A798_PL_PosterCyan", "#2ea8df", kind="paint", rough=0.38, emit=0.14)
    poster_red = ir.mat("A798_PL_PosterRed", "#c9322b", kind="paint", rough=0.40, emit=0.10)
    poster_white = ir.mat("A798_PL_PosterWhite", "#f4f2ec", rough=0.42, emit=0.08)

    # 1. Sector B: 798 Rd UCCA (`uc` scope: `(-100.3, -200.1, 0.0)`, `yaw = radians(178.37)`)
    #    Note: `Pano_C01_UC_F` is at `(u=38.9, v=-0.55)` looking ESE `-U`; `Ref_ART_04` is at `(u=0, v=0)` looking `+U`.
    #    All parasols/posters sit at `|v| >= 4.05m` and `u in [12..33]`, >= 7.0m clear of every camera!
    uc = root.child((-100.3, -200.1, 0.0), math.radians(178.37))

    def _cafe_parasol_set(psc: Any, u_p: float, v_p: float, z_p: float, canopy_mat: int, r_can: float = 1.48) -> None:
        c = psc.child((u_p, v_p, z_p))
        c.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.05), 0.26, f_pal["dark_steel"], segments=10)
        c.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 2.38), 0.032, f_pal["dark_steel"], segments=8)
        c.cylinder((0.0, 0.0, 1.98), (0.0, 0.0, 2.42), r_can, canopy_mat, segments=8, r2=0.08)
        c.cylinder((0.0, 0.0, 1.90), (0.0, 0.0, 1.99), r_can, canopy_mat, segments=8)
        # Round wooden café table + 2 bistro chairs
        c.cylinder((0.0, 0.0, 0.72), (0.0, 0.0, 0.76), 0.46, cafe_wood, segments=10)
        c.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.72), 0.04, f_pal["dark_steel"], segments=6)
        for s_ch in (-0.68, 0.68):
            c.box((s_ch, 0.0, 0.44), (0.38, 0.38, 0.04), cafe_wood)
            c.box((s_ch + (0.17 if s_ch > 0 else -0.17), 0.0, 0.66), (0.04, 0.38, 0.44), cafe_wood)
            c.cylinder((s_ch, 0.0, 0.0), (s_ch, 0.0, 0.44), 0.03, f_pal["dark_steel"], segments=6)

    for u_umb, v_umb, cm_umb in (
        (32.6, -5.95, para_yellow),
        (29.4, -6.10, para_yellow),
        (26.0, -5.90, para_cream),
        (22.4, -6.05, para_yellow),
        (16.8, -5.85, para_brown),
        (13.2, -5.85, para_brown),
    ):
        _cafe_parasol_set(uc, u_umb, v_umb, 0.66, cm_umb)

    # Signature tilted bright cyan/sky-blue A-frame exhibition poster board on left sidewalk of `Pano_C01_UC_F`!
    af = uc.child((31.6, -4.15, 0.16), 0.18)
    af.box((0.0, 0.0, 0.68), (0.10, 0.86, 1.32), f_pal["dark_steel"])
    af.box((0.06, 0.0, 0.70), (0.025, 0.78, 1.18), poster_cyan)
    af.box((0.075, 0.0, 1.02), (0.015, 0.62, 0.24), poster_white)
    af.box((-0.06, 0.0, 0.70), (0.025, 0.78, 1.18), poster_cyan)

    # Second chalkboard / exhibition easel at `(u = 25.0, v = -4.18)` & vertical UCCA exhibition poster vitrines on south brick walk (`v = +4.65`)
    ea = uc.child((25.0, -4.18, 0.16), -0.12)
    ea.box((0.0, 0.0, 0.62), (0.08, 0.68, 1.18), cafe_wood)
    ea.box((0.05, 0.0, 0.66), (0.02, 0.58, 0.96), poster_red)
    for u_vit, pm_v in ((28.5, poster_red), (21.0, poster_cyan), (14.2, poster_white)):
        vt = uc.child((u_vit, 4.68, 0.16))
        vt.box((0.0, 0.0, 1.12), (0.14, 0.92, 2.16), f_pal["dark_steel"])
        vt.box((0.08, 0.0, 1.22), (0.02, 0.78, 1.56), pm_v)
        vt.box((-0.08, 0.0, 1.22), (0.02, 0.78, 1.56), pm_v)

    # 2. Sector C: Jiuxianqiao North Rd (`jx` scope: `(-235.2, 204.6, 0.0)`, `yaw = radians(181.40)`)
    #    Dense winter tree canopy + conifers along north park verge (`v in [-14.2..-21.0]`, `ART_01_axis` right!) & shared bikes in south corral!
    jx = root.child((-235.2, 204.6, 0.0), math.radians(181.40))
    pines = (f_pal["pine0"], f_pal["pine1"])
    jx_rng = Random(79855)
    jx.box((62.0, -23.0, 1.10), (186.0, 0.42, 2.10), f_pal["brick_trim"])
    for kt_j, u_j in enumerate(range(-20, 152, 7)):
        winter_street_tree(
            jx.child((float(u_j), -14.2 - (kt_j % 2) * 3.2, 0.15)),
            Random(79860 + kt_j),
            f_pal["bark"],
            f_pal["twig_winter"],
            scale=jx_rng.uniform(1.12, 1.32),
            fine_branches=(-8 <= u_j <= 88),
            trunk_sides=10,
            lime=f_pal["lime_wash"],
        )
        if kt_j % 3 == 1:
            evergreen_cypress(
                jx.child((float(u_j) + 2.5, -20.2, 0.15)),
                Random(79920 + kt_j),
                f_pal["bark"],
                pines,
                height=jx_rng.uniform(6.4, 8.6),
                radius=1.80,
            )
    bike_cols = (pk_pal["sun"], pk_pal["bike_cyan"], pk_pal["blue"])
    for kb_c in range(9):
        shared_cycle(
            jx.child((6.8 + kb_c * 0.92, 9.35, 0.14), 1.45 + 0.06 * ((kb_c % 3) - 1)),
            pk_pal,
            bike_cols[kb_c % 3],
            electric=(kb_c % 3 == 0),
        )


def _polish_art751_gasholder_and_vehicles(
    ir: Any,
    f_pal: Dict[str, Any],
    a751_mods: Dict[str, Any],
    a751_origin: Tuple[float, float, float],
) -> None:
    """Add the iconic distant spiral-guided steel gasholder (`螺旋煤气罐`) on the ENE skyline of `Ref_ART_01_facade`,
    upgrade `79罐` with helical spiral rails & X-bracing, and place the parked white Wuling microvan & yellow cargo tricycle!
    """
    sc = ir.batch("south_hub_art751_polish", category="core").child(a751_origin, 0.0)
    pk_pal = f_pal["parked_car_pal"]
    env_mod = a751_mods["env_traffic"]

    tank_iron = ir.mat("A751_PL_GasholderIron", "#3a454f", kind="metal", rough=0.48, metal=0.54)
    tank_lift = ir.mat("A751_PL_GasholderLift", "#465460", kind="metal", rough=0.46, metal=0.50)
    frame_steel = ir.mat("A751_PL_FrameSteel", "#2a2f35", kind="metal", rough=0.42, metal=0.58)
    spiral_rail = ir.mat("A751_PL_SpiralRail", "#58626c", kind="metal", rough=0.38, metal=0.64)

    def _build_spiral_gasholder(
        cx: float,
        cy: float,
        r_tank: float,
        r_frame: float,
        h_frame: float,
        *,
        include_tank_body: bool = True,
    ) -> None:
        h_bell = h_frame * 0.84
        if include_tank_body:
            # 3-lift telescoping cylindrical steel gasholder bell + shallow conical crown
            sc.cylinder((cx, cy, 0.0), (cx, cy, h_bell * 0.38), r_tank, tank_iron, segments=28)
            sc.cylinder((cx, cy, h_bell * 0.38), (cx, cy, h_bell * 0.72), r_tank * 0.965, tank_lift, segments=28)
            sc.cylinder((cx, cy, h_bell * 0.72), (cx, cy, h_bell), r_tank * 0.93, tank_iron, segments=28)
            sc.cylinder((cx, cy, h_bell), (cx, cy, h_bell + 2.4), r_tank * 0.92, tank_lift, segments=28, r2=2.6)
        # Signature 45-degree helical spiral guide rails (`螺旋导轨`) wrapping all telescoping lifts!
        n_helices = 10
        n_hsteps = 12
        for hk in range(n_helices):
            a_base = math.tau * hk / n_helices
            for hs in range(n_hsteps):
                t0, t1 = hs / n_hsteps, (hs + 1) / n_hsteps
                z0, z1 = 1.2 + t0 * (h_bell - 1.6), 1.2 + t1 * (h_bell - 1.6)
                rr0 = (r_tank * (1.01 - 0.07 * t0))
                rr1 = (r_tank * (1.01 - 0.07 * t1))
                ang0 = a_base + t0 * 1.65
                ang1 = a_base + t1 * 1.65
                sc.beam(
                    (cx + rr0 * math.cos(ang0), cy + rr0 * math.sin(ang0), z0),
                    (cx + rr1 * math.cos(ang1), cy + rr1 * math.sin(ang1), z1),
                    0.16,
                    0.22,
                    spiral_rail,
                )
        # Outer steel guide frame columns, multi-tier ring girders, diagonal X-bracing & crown railing
        n_cols = 16
        ring_zs = [h_frame * f for f in (0.20, 0.40, 0.60, 0.80, 1.00)]
        pts = [(cx + r_frame * math.cos(math.tau * i / n_cols), cy + r_frame * math.sin(math.tau * i / n_cols)) for i in range(n_cols)]
        for i in range(n_cols):
            xa, ya = pts[i]
            xb, yb = pts[(i + 1) % n_cols]
            if include_tank_body:
                sc.beam((xa, ya, 0.0), (xa, ya, h_frame), 0.44, 0.44, frame_steel)
            z_prev = 0.4
            for rz in ring_zs:
                if include_tank_body:
                    sc.beam((xa, ya, rz), (xb, yb, rz), 0.34, 0.38, frame_steel)
                # Criss-cross X-bracing lattice in every bay
                sc.beam((xa, ya, z_prev), (xb, yb, rz), 0.11, 0.11, frame_steel)
                sc.beam((xb, yb, z_prev), (xa, ya, rz), 0.11, 0.11, frame_steel)
                z_prev = rz

    # 1. Distant ENE Spiral Steel Gasholder (`螺旋煤气罐`) rising above the east terracotta roof in `Ref_ART_01_facade`!
    _build_spiral_gasholder(176.0, 5.5, r_tank=15.4, r_frame=16.9, h_frame=37.6, include_tank_body=True)
    # 2. Add helical spiral guide rails & diagonal X-bracing onto `79罐` (`(158.0, 56.0)`, `BEV_06`!)
    _build_spiral_gasholder(158.0, 56.0, r_tank=16.0, r_frame=17.3, h_frame=28.5, include_tank_body=False)

    # 3. Signature parked white/silver Wuling microvan (`lx=19.65, ly=5.45`) & yellow 3-wheel cargo tricycle (`lx=29.6, ly=2.45`)
    #    using `WJM_PK_` materials (NO `_T_` substring -> preserved as crisp Nanite meshes in UE 5.9 for `ART_01_facade`, `C02-F`, `C02-D`!)
    env_mod._microvan(sc.child((19.65, 5.45, 0.15), -math.pi * 0.5 - 0.28), pk_pal, pk_pal["pearl"])
    env_mod._cargo_tricycle(sc.child((29.6, 2.45, 0.0), math.pi * 0.5), pk_pal)
    shared_cycle(sc.child((18.2, -4.15, 0.16), math.pi * 0.5), pk_pal, pk_pal["blue"], basket=True)
    shared_cycle(sc.child((19.1, -4.15, 0.16), math.pi * 0.5 + 0.08), pk_pal, pk_pal["ink"], basket=True)
