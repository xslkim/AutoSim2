#!/usr/bin/env python3
r"""
Reusable Modular Architectural, Bridge, Waterfront, Street-Furniture & Botanical Mesh Kit
for AutoSim2 BL (Suzhou Pingjiang Road & Sipo Bridge).

Every mesh is authored in Metric 1.0 around its own clean local pivot `(0, 0, 0)` without
baking world translation, triangulated with explicit UVMap and deterministic material slots,
and exported once as `SM_*.fbx`.

Facade / aperture module local axes convention:
  - Origin `(0, 0, 0)` at bottom-center on the exterior wall plane
  - `+X`: Right along facade (when viewed from outside)
  - `-Y`: Outward (facing street / canal)
  - `+Y`: Inward (recessing into wall / interior room)
  - `+Z`: Up
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

import bpy
from mathutils import Euler, Matrix, Vector

from geo_utils import BMeshBuilder, derive_rng


def sign_atlas_uv_rect(slot_index: int) -> Tuple[float, float, float, float]:
    """
    Map `slot_index` in 0..7 to UV rect `(u0, v0, u1, v1)` in `T_ShopSignAtlas_BC.png` (2 cols x 4 rows).
    Note: Image row 0 is at top -> Blender V in [0.75, 1.00].
      0: 建新巷       1: 平江茶室
      2: 苑桥别馆     3: 荷言旗袍
      4: 姑苏书坊     5: 听雨轩
      6: 江南糕团     7: 思婆桥
    """
    col = slot_index % 2
    row_from_top = slot_index // 2
    u0 = col * 0.5 + 0.008
    u1 = (col + 1) * 0.5 - 0.008
    v1 = 1.0 - row_from_top * 0.25 - 0.010
    v0 = 1.0 - (row_from_top + 1) * 0.25 + 0.010
    return (u0, v0, u1, v1)


def build_sipo_bridge_mesh(cfg: Dict[str, Any], mat_pool: Dict[str, bpy.types.Material]) -> Tuple[bpy.types.Mesh, Dict[str, Any]]:
    """
    Build `SM_Bridge_Sipo` from resolved `landmarks.sipo_bridge` and `datum`:
      - Single-span flat granite slab bridge (`单孔石板平桥`)
      - `deck_width_m = 2.5`, `clear_span_m = 4.2`, `deck_top_z_m = 2.82`, `parapet_height_m = 0.42`
      - `steps_east = 10`, `steps_west = 9`, connecting down to `street_z_m = 1.35`
      - Local pivot `(0, 0, 0)` at `[mid_E, mid_N, 0.0]`, local `+X` from West anchor -> East anchor!
    """
    sipo = cfg["landmarks"]["sipo_bridge"]
    datum = cfg["datum"]

    east_xy = Vector((float(sipo["east_en_m"][0]), float(sipo["east_en_m"][1])))
    west_xy = Vector((float(sipo["west_en_m"][0]), float(sipo["west_en_m"][1])))
    mid_xy = 0.5 * (east_xy + west_xy)
    span_vec = east_xy - west_xy
    total_len = span_vec.length  # ~11.7154 m
    half_len = 0.5 * total_len   # ~5.8577 m
    axis_ang = math.atan2(span_vec.y, span_vec.x)

    deck_w = float(sipo["deck_width_m"])         # 2.50 m
    clear_span = float(sipo["clear_span_m"])     # 4.20 m
    half_clear = 0.5 * clear_span                # 2.10 m
    deck_top_z = float(sipo["deck_top_z_m"])     # 2.82 m
    parapet_h = float(sipo["parapet_height_m"])  # 0.42 m
    steps_e = int(sipo["steps_east"])            # 10
    steps_w = int(sipo["steps_west"])            # 9

    bed_z = float(datum["canal_bed_z_m"])        # -0.32 m
    wet_top_z = float(datum["wet_band_top_z_m"]) # +0.52 m
    street_z = float(datum["street_z_m"])        # +1.35 m

    b = BMeshBuilder(mat_pool)
    rng = derive_rng(int(cfg["seed"]), "suzhou:sipo_bridge:hero_mesh")

    # Flat central span extends slightly onto abutments: [-2.36, +2.36] m
    flat_half = half_clear + 0.26
    slab_thick = 0.30
    soffit_z = deck_top_z - slab_thick  # 2.52 m (leaves 2.42 m clear air above +0.10m water!)

    # 1. Four massive longitudinal granite bridge beams (`石梁底`) across [-flat_half-0.12, +flat_half+0.12]
    n_beams = 4
    beam_gap = 0.025
    beam_w = (deck_w - 0.14 - (n_beams - 1) * beam_gap) / n_beams
    beam_len = 2.0 * (flat_half + 0.12)
    for bi in range(n_beams):
        yc = -0.5 * (deck_w - 0.14) + beam_w * (bi + 0.5) + beam_gap * bi
        b.add_beveled_block(
            (0.0, yc, soffit_z + 0.5 * (slab_thick - 0.07)),
            (beam_len, beam_w, slab_thick - 0.07),
            bevel_m=0.018,
            mat_name="MI_GraniteBridge",
            uv_scale_m=1.2,
        )

    # Transverse granite top deck paving slabs + molded side fascia stones (`桥面石板与侧石`)
    n_deck_slabs = 9
    slab_dx = (2.0 * flat_half) / n_deck_slabs
    for si in range(n_deck_slabs):
        xc = -flat_half + slab_dx * (si + 0.5)
        jit_z = rng.uniform(-0.003, 0.003)
        b.add_beveled_block(
            (xc, 0.0, deck_top_z - 0.04 + jit_z),
            (slab_dx - 0.012, deck_w - 0.04, 0.08),
            bevel_m=0.012,
            mat_name="MI_GraniteBridge",
            uv_scale_m=1.1,
        )
    # Overhanging side fascia string-courses (`侧石`) + engraved `思婆桥` stone tablet on south face (-Y)
    for side_s in (-1.0, +1.0):
        b.add_beveled_block(
            (0.0, side_s * (0.5 * deck_w + 0.025), deck_top_z - 0.14),
            (beam_len, 0.11, 0.28),
            bevel_m=0.016,
            mat_name="MI_GraniteBridge",
            uv_scale_m=1.2,
        )
    b.add_box(
        (0.0, -0.5 * deck_w - 0.085, deck_top_z - 0.14),
        (0.86, 0.035, 0.22),
        "MI_ShopSignAtlas",
        uv_rect=sign_atlas_uv_rect(7),
    )

    # 2. East & West Projecting Coursed Stone Abutments (`石砌桥台收窄局部河宽`)
    # Canal normal half-width is 3.40 m -> abutments occupy x in [2.10 .. 3.72] and [-3.72 .. -2.10]
    abut_inner = half_clear        # 2.10 m (exact 4.20 m clear span!)
    abut_outer = 3.74              # ties cleanly past normal 3.40 m quay line!
    abut_w = deck_w + 0.76         # flared wider than bridge deck for structural mass
    for side_sign in (-1.0, +1.0):
        ax_mid = side_sign * 0.5 * (abut_inner + abut_outer)
        ax_len = abut_outer - abut_inner
        # Lower wet stone masonry (bed_z - 0.12 .. wet_top_z)
        wet_h = wet_top_z - (bed_z - 0.12)
        b.add_beveled_block(
            (ax_mid, 0.0, (bed_z - 0.12) + 0.5 * wet_h),
            (ax_len, abut_w, wet_h),
            bevel_m=0.025,
            mat_name="MI_QuayStoneWet",
            uv_scale_m=1.5,
        )
        # Upper dry coursed stone courses (4 staggered courses from wet_top_z .. soffit_z - 0.18)
        dry_bot = wet_top_z
        dry_top = soffit_z - 0.18
        n_courses = 5
        ch = (dry_top - dry_bot) / n_courses
        for ci in range(n_courses):
            cz = dry_bot + ch * (ci + 0.5)
            inset = ci * 0.018
            b.add_beveled_block(
                (ax_mid + side_sign * inset * 0.5, 0.0, cz),
                (ax_len - inset, abut_w - inset * 1.4, ch - 0.008),
                bevel_m=0.018,
                mat_name="MI_QuayStoneDry",
                uv_scale_m=1.5,
            )
        # Massive granite bearing cap-beam (`桥台帽石`) right under bridge longitudinal beams
        b.add_beveled_block(
            (side_sign * (abut_inner + 0.52), 0.0, soffit_z - 0.09),
            (1.08, deck_w + 0.36, 0.18),
            bevel_m=0.02,
            mat_name="MI_GraniteBridge",
            uv_scale_m=1.2,
        )
        # Flared stone wing-walls (`八字翼墙`) tying abutment back to main river embankment
        for wy_sign in (-1.0, +1.0):
            b.add_beveled_block(
                (side_sign * (abut_outer - 0.25), wy_sign * (0.5 * abut_w + 0.42), 0.5 * (bed_z + street_z + 0.10)),
                (0.75, 0.92, street_z + 0.10 - bed_z),
                bevel_m=0.02,
                mat_name="MI_QuayStoneDry",
                uv_scale_m=1.5,
            )

    # 3. Approach Steps & Solid Supporting Cheek Masonry (East = 10 steps, West = 9 steps)
    total_drop = deck_top_z - street_z  # 2.82 - 1.35 = 1.47 m
    for side_sign, n_steps in [(+1.0, steps_e), (-1.0, steps_w)]:
        run_start = flat_half           # 2.36 m
        run_end = half_len              # 5.8577 m
        run_total = run_end - run_start # 3.4977 m
        tread_d = run_total / n_steps
        riser_h = total_drop / n_steps

        for si in range(n_steps):
            # Step 0 is highest (adjacent to flat deck), step n_steps-1 lands at street_z + riser_h
            step_top_z = deck_top_z - (si + 1) * riser_h + riser_h * 0.98
            if si == n_steps - 1:
                step_top_z = street_z + riser_h
            x_inner = run_start + si * tread_d
            x_outer = run_start + (si + 1) * tread_d
            xc = side_sign * (0.5 * (x_inner + x_outer))

            # Solid stone substructure beneath each step down to ground/quay (no floating steps!)
            sub_bot_z = street_z - 0.22 if x_inner > 3.2 else wet_top_z
            sub_h = max(0.18, (step_top_z - 0.14) - sub_bot_z)
            b.add_box(
                (xc, 0.0, sub_bot_z + 0.5 * sub_h),
                (tread_d + 0.03, deck_w - 0.06, sub_h),
                "MI_QuayStoneDry",
                uv_scale_m=1.5,
            )

            # 3 staggered beveled granite tread blocks across width `deck_w - 0.34`
            inner_tread_w = deck_w - 0.36
            splits = [-0.5 * inner_tread_w, -0.14 * inner_tread_w + (si % 2) * 0.18, 0.22 * inner_tread_w, 0.5 * inner_tread_w]
            for bi in range(len(splits) - 1):
                y0, y1 = splits[bi], splits[bi + 1]
                b.add_beveled_block(
                    (xc, 0.5 * (y0 + y1), step_top_z - 0.075),
                    (tread_d + 0.025, (y1 - y0) - 0.010, 0.15),
                    bevel_m=0.014,
                    mat_name="MI_GraniteBridge",
                    uv_scale_m=1.1,
                )

        # Flush stone landing threshold apron (`桥头接路抱鼓压石`) at street_z = 1.35 m
        b.add_beveled_block(
            (side_sign * (run_end + 0.18), 0.0, street_z - 0.05),
            (0.42, deck_w + 0.16, 0.11),
            bevel_m=0.015,
            mat_name="MI_GraniteBridge",
            uv_scale_m=1.1,
        )

    # 4. Low Granite Parapets (`栏板`, height 0.42 m) & Square Chamfered Corner Posts (`方首望柱`, matching gs_55870178.jpg!)
    parapet_thick = 0.17
    parapet_y = 0.5 * deck_w - 0.5 * parapet_thick
    for wy_sign in (-1.0, +1.0):
        py = wy_sign * parapet_y
        # Central flat parapet slab (split into 2 granite slabs between central & corner posts)
        for seg_s in (-1.0, +1.0):
            b.add_beveled_block(
                (seg_s * (0.5 * flat_half), py, deck_top_z + 0.5 * parapet_h),
                (flat_half - 0.24, parapet_thick, parapet_h),
                bevel_m=0.016,
                mat_name="MI_GraniteBridge",
                uv_scale_m=1.1,
            )

        # Stepped/sloped cheek parapet blocks descending along East & West flights (matching gs_55870178.jpg!)
        for side_sign in (-1.0, +1.0):
            n_cheek = 3
            run_total = half_len - flat_half
            for ci in range(n_cheek):
                t0 = ci / n_cheek
                t1 = (ci + 1) / n_cheek
                tm = 0.5 * (t0 + t1)
                xm = side_sign * (flat_half + run_total * tm)
                seg_l = (run_total / n_cheek) - 0.06
                z_base = deck_top_z - total_drop * t1 - 0.12
                z_top = deck_top_z - total_drop * tm + parapet_h * (1.0 - 0.18 * tm)
                ch_h = max(0.32, z_top - z_base)
                b.add_beveled_block(
                    (xm, py, z_base + 0.5 * ch_h),
                    (seg_l, parapet_thick, ch_h),
                    bevel_m=0.018,
                    mat_name="MI_GraniteBridge",
                    uv_scale_m=1.1,
                )

        # Square granite posts (`方首望柱`) with neck groove & chamfered cap at center, deck corners, and landing ends
        post_specs = [
            (0.0, deck_top_z, parapet_h + 0.12),
            (-flat_half, deck_top_z, parapet_h + 0.16),
            (+flat_half, deck_top_z, parapet_h + 0.16),
            (-(half_len - 0.14), street_z + 0.12, parapet_h + 0.14),
            (+(half_len - 0.14), street_z + 0.12, parapet_h + 0.14),
        ]
        for px, pz_base, ph in post_specs:
            b.add_beveled_block(
                (px, py, pz_base + 0.5 * (ph - 0.09)),
                (0.24, 0.24, ph - 0.09),
                bevel_m=0.016,
                mat_name="MI_GraniteBridge",
                uv_scale_m=0.9,
            )
            # Chamfered cap block (`望柱柱头`, exact visual cue in gs_55870178.jpg!)
            b.add_beveled_block(
                (px, py, pz_base + ph - 0.045),
                (0.265, 0.265, 0.095),
                bevel_m=0.026,
                mat_name="MI_GraniteBridge",
                uv_scale_m=0.9,
            )

    mesh = b.finalize_to_mesh("SM_Bridge_Sipo")
    placement_meta = {
        "center_enu_m": [round(float(mid_xy.x), 4), round(float(mid_xy.y), 4), 0.0],
        "rot_z_rad": round(axis_ang, 8),
        "rot_z_deg": round(math.degrees(axis_ang), 5),
        "total_length_m": round(total_len, 4),
    }
    return mesh, placement_meta


def build_distant_bridge_mesh(cfg: Dict[str, Any], mat_pool: Dict[str, bpy.types.Material]) -> Tuple[bpy.types.Mesh, Dict[str, Any]]:
    """Build `SM_Bridge_ShouAn` for `landmarks.niujia_bridge` (north background bridge closing View A/shift)."""
    nb = cfg["landmarks"]["niujia_bridge"]
    datum = cfg["datum"]
    east_xy = Vector((float(nb["east_en_m"][0]), float(nb["east_en_m"][1])))
    west_xy = Vector((float(nb["west_en_m"][0]), float(nb["west_en_m"][1])))
    mid_xy = 0.5 * (east_xy + west_xy)
    span_vec = east_xy - west_xy
    total_len = span_vec.length
    axis_ang = math.atan2(span_vec.y, span_vec.x)

    w = float(nb["deck_width_m"])
    clear = float(nb["clear_span_m"])
    top_z = float(nb["deck_top_z_m"])
    par_h = float(nb["parapet_height_m"])
    street_z = float(datum["street_z_m"])
    bed_z = float(datum["canal_bed_z_m"])

    b = BMeshBuilder(mat_pool)
    b.add_beveled_block((0.0, 0.0, top_z - 0.16), (clear + 0.6, w, 0.32), 0.02, "MI_GraniteBridge", uv_scale_m=1.4)
    for s in (-1.0, 1.0):
        b.add_box((s * (0.5 * clear + 0.7), 0.0, 0.5 * (bed_z + top_z - 0.3)), (1.4, w + 0.6, top_z - 0.3 - bed_z), "MI_QuayStoneDry")
        # Approach ramps
        run = 0.5 * total_len - (0.5 * clear + 0.3)
        for k in range(5):
            t = (k + 0.5) / 5.0
            zk = top_z - (top_z - street_z) * t
            xk = s * (0.5 * clear + 0.3 + run * t)
            b.add_box((xk, 0.0, 0.5 * (street_z - 0.2 + zk)), (run / 5.0 + 0.05, w, zk - (street_z - 0.2)), "MI_GraniteBridge")
        for py_s in (-1.0, 1.0):
            b.add_box((0.0, py_s * (0.5 * w - 0.09), top_z + 0.5 * par_h), (clear + 0.6, 0.18, par_h), "MI_GraniteBridge")

    mesh = b.finalize_to_mesh("SM_Bridge_ShouAn")
    return mesh, {
        "center_enu_m": [round(float(mid_xy.x), 4), round(float(mid_xy.y), 4), 0.0],
        "rot_z_rad": round(axis_ang, 8),
    }


def build_window_lattice_2panel(mat_pool: Dict[str, bpy.types.Material], hooded: bool = False) -> bpy.types.Mesh:
    """
    2-casement traditional Jiangnan wooden lattice window (`1.12m x 1.32m`).
    Recessed `0.15m` into wall (`+Y` inward, `-Y` outward).
    If `hooded=True`, adds traditional projecting tiled drip-eave (`窗楣滴水瓦`, matching gs_31690104.jpg!).
    """
    b = BMeshBuilder(mat_pool)
    w, h = 1.12, 1.32
    recess = 0.14
    # Projecting granite stone sill at bottom (`y in [-0.06 .. +0.22]`)
    b.add_beveled_block((0.0, 0.08, 0.035), (w + 0.12, 0.28, 0.07), 0.01, "MI_GraniteBridge", uv_scale_m=1.0)

    # Outer wooden frame (`MI_AgedWoodDark`)
    ft = 0.065
    b.add_box((-0.5 * w + 0.5 * ft, recess, 0.5 * h + 0.03), (ft, 0.08, h - 0.06), "MI_AgedWoodDark")
    b.add_box((+0.5 * w - 0.5 * ft, recess, 0.5 * h + 0.03), (ft, 0.08, h - 0.06), "MI_AgedWoodDark")
    b.add_box((0.0, recess, h - 0.5 * ft), (w, 0.08, ft), "MI_AgedWoodDark")
    b.add_box((0.0, recess, 0.07 + 0.5 * ft), (w, 0.08, ft), "MI_AgedWoodDark")
    # Center mullion
    b.add_box((0.0, recess, 0.5 * h + 0.02), (0.05, 0.07, h - 0.12), "MI_WarmTimber")

    # Delicate 3D wooden lattice grid (`花格棂条`)
    for xs in (-0.33, -0.18, +0.18, +0.33):
        b.add_box((xs, recess - 0.005, 0.5 * h + 0.02), (0.022, 0.035, h - 0.16), "MI_WarmTimber")
    for zs in (0.34, 0.58, 0.82, 1.04):
        b.add_box((0.0, recess - 0.005, zs), (w - 0.12, 0.035, 0.022), "MI_WarmTimber")

    # Tinted semi-reflective glass pane + recessed warm room interior backing (`+0.36m` inward, no dead-black!)
    b.add_quad(
        (-0.5 * w + 0.05, recess + 0.02, 0.09),
        (+0.5 * w - 0.05, recess + 0.02, 0.09),
        (+0.5 * w - 0.05, recess + 0.02, h - 0.05),
        (-0.5 * w + 0.05, recess + 0.02, h - 0.05),
        "MI_WindowGlass",
        uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    b.add_box((0.0, recess + 0.34, 0.5 * h), (w + 0.06, 0.06, h + 0.04), "MI_ShopInteriorWarm", uv_rect=(0.05, 0.10, 0.95, 0.90))

    if hooded:
        # Projecting waterside window mini tile hood (`y in [-0.26 .. +0.04]`, matching gs_31690104.jpg!)
        for side_x in (-0.5 * w - 0.02, +0.5 * w + 0.02):
            b.add_box((side_x, -0.09, h - 0.02), (0.05, 0.22, 0.14), "MI_AgedWoodDark")
        # Sloped tile hood
        p_bl = Vector((-0.5 * w - 0.10, -0.26, h + 0.03))
        p_br = Vector((+0.5 * w + 0.10, -0.26, h + 0.03))
        p_tr = Vector((+0.5 * w + 0.10, +0.03, h + 0.20))
        p_tl = Vector((-0.5 * w - 0.10, +0.03, h + 0.20))
        b.add_quad(p_bl, p_br, p_tr, p_tl, "MI_DarkClayTiles", uvs=[(0, 0), (1.2, 0), (1.2, 0.5), (0, 0.5)], two_sided=True)
        b.add_box((0.0, -0.25, h + 0.02), (w + 0.22, 0.05, 0.06), "MI_AgedWoodDark")

    name = "SM_Win_WatersideHooded" if hooded else "SM_Win_Lattice2Panel"
    return b.finalize_to_mesh(name)


def build_window_lattice_4panel(mat_pool: Dict[str, bpy.types.Material]) -> bpy.types.Mesh:
    """
    Wide 4-casement second-story Jiangnan timber ribbon window (`2.20m x 1.52m`, matching gs_31690114.jpg!).
    Includes carved lower wooden skirt (`腰华板/裙板`), lattice casements (one slightly ajar!), glass & warm backing.
    """
    b = BMeshBuilder(mat_pool)
    w, h = 2.20, 1.52
    recess = 0.08
    # Outer frame & lower timber apron panel (z in [0..0.42])
    b.add_box((0.0, recess, 0.21), (w, 0.09, 0.42), "MI_AgedWoodDark", uv_scale_m=1.2)
    b.add_box((0.0, recess - 0.02, 0.42), (w + 0.06, 0.11, 0.055), "MI_AgedWoodDark")
    b.add_box((0.0, recess - 0.02, h - 0.03), (w + 0.06, 0.11, 0.06), "MI_AgedWoodDark")

    panel_w = (w - 0.12) / 4.0
    for pi in range(4):
        xc = -0.5 * (w - 0.12) + panel_w * (pi + 0.5)
        ajar_rad = math.radians(-16.0) if pi == 2 else 0.0
        # Panel stiles & rails
        b.add_box((xc - 0.44 * panel_w, recess, 0.96), (0.045, 0.05, h - 0.48), "MI_WarmTimber", rot_z_rad=ajar_rad)
        b.add_box((xc + 0.44 * panel_w, recess, 0.96), (0.045, 0.05, h - 0.48), "MI_WarmTimber", rot_z_rad=ajar_rad)
        for xs_off in (-0.15 * panel_w, +0.15 * panel_w):
            b.add_box((xc + xs_off, recess, 0.96), (0.02, 0.03, h - 0.50), "MI_WarmTimber", rot_z_rad=ajar_rad)
        for zs in (0.64, 0.86, 1.08, 1.28):
            b.add_box((xc, recess, zs), (panel_w - 0.04, 0.03, 0.02), "MI_WarmTimber", rot_z_rad=ajar_rad)

    b.add_quad(
        (-0.5 * w + 0.05, recess + 0.04, 0.44),
        (+0.5 * w - 0.05, recess + 0.04, 0.44),
        (+0.5 * w - 0.05, recess + 0.04, h - 0.05),
        (-0.5 * w + 0.05, recess + 0.04, h - 0.05),
        "MI_WindowGlass",
        uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    b.add_box((0.0, recess + 0.42, 0.5 * h), (w + 0.08, 0.06, h + 0.04), "MI_ShopInteriorWarm", uv_rect=(0.05, 0.08, 0.95, 0.92))
    return b.finalize_to_mesh("SM_Win_Lattice4Panel")


def build_door_plank_half_open(mat_pool: Dict[str, bpy.types.Material]) -> bpy.types.Mesh:
    """
    Traditional Pingjiang Road timber plank doorway (`1.84m x 2.38m`, matching gs_31690114.jpg!):
      - Granite threshold block (`石门槛`)
      - Heavy dark timber posts & lintel beam
      - Left half closed aged vertical wooden planks (`MI_AgedWoodDark`)
      - Right leaf swung open inward into a real 1.55m-deep 3D warm interior room (real parallax from A -> shift!)
    """
    b = BMeshBuilder(mat_pool)
    w, h = 1.84, 2.38
    room_d = 1.55
    recess = 0.22

    # Granite step & threshold
    b.add_beveled_block((0.0, 0.04, 0.06), (w + 0.14, 0.34, 0.12), 0.014, "MI_GraniteBridge", uv_scale_m=1.1)

    # Timber doorjamb posts & top lintel beam
    b.add_box((-0.5 * w + 0.06, recess, 0.5 * h), (0.12, 0.16, h), "MI_AgedWoodDark")
    b.add_box((+0.5 * w - 0.06, recess, 0.5 * h), (0.12, 0.16, h), "MI_AgedWoodDark")
    b.add_box((0.0, recess, h - 0.08), (w, 0.18, 0.16), "MI_AgedWoodDark")

    # Left closed plank shutter (x in [-0.80 .. 0.0])
    b.add_box((-0.40, recess + 0.02, 0.5 * (h - 0.14) + 0.08), (0.80, 0.055, h - 0.22), "MI_AgedWoodDark", uv_scale_m=1.3)
    # Cross-batten bar
    b.add_box((-0.40, recess - 0.015, 1.15), (0.78, 0.03, 0.08), "MI_AgedWoodDark")

    # Right door leaf swung inward at 68 deg into the room!
    b.add_box((+0.64, recess + 0.36, 0.5 * (h - 0.14) + 0.08), (0.76, 0.055, h - 0.22), "MI_AgedWoodDark", rot_z_rad=math.radians(68.0))

    # 3D Recessed Interior Room (`y in [recess .. recess + room_d]`)
    # Floor, ceiling, left/right interior walls, back display wall, and 3D wooden counter!
    b.add_box((0.0, recess + 0.5 * room_d, 0.04), (w + 0.20, room_d, 0.08), "MI_AlleyBrick")
    b.add_box((0.0, recess + 0.5 * room_d, h + 0.04), (w + 0.20, room_d, 0.08), "MI_AgedWoodDark")
    b.add_box((-0.5 * w - 0.04, recess + 0.5 * room_d, 0.5 * h), (0.08, room_d, h), "MI_PlasterClean")
    b.add_box((+0.5 * w + 0.04, recess + 0.5 * room_d, 0.5 * h), (0.08, room_d, h), "MI_PlasterClean")
    b.add_box((0.0, recess + room_d, 0.5 * h), (w + 0.16, 0.08, h), "MI_ShopInteriorWarm", uv_rect=(0.04, 0.04, 0.96, 0.96))
    # Interior wooden tea/craft counter inside doorway
    b.add_box((0.18, recess + 1.05, 0.46), (1.05, 0.44, 0.84), "MI_WarmTimber")

    return b.finalize_to_mesh("SM_Door_PlankHalfOpen")


def build_shop_bay_recessed(mat_pool: Dict[str, bpy.types.Material], variant: str = "A") -> bpy.types.Mesh:
    """
    Pingjiang Road Heritage Shopfront Bay (`3.00m x 2.56m`, matching gs_60613554.jpg & gs_60631504.jpg!):
      - `0.42m` exterior recessed porch reveal (so moving from A -> shift reveals deep side jambs & columns!)
      - `1.30m` deep 3D interior room with wooden counter, display pedestals, and warm shelf mural
      - Variant A: Open center double glass-wood doors + flanked multi-pane lattice display windows
      - Variant B: Projecting warm-timber mullioned bay display window over low stone planter apron (`gs_60631504.jpg`) + side entrance door!
    """
    b = BMeshBuilder(mat_pool)
    w, h = 3.00, 2.56
    porch_d = 0.44
    room_d = 1.32

    # Exterior stone step apron (`y in [-0.10 .. porch_d]`)
    b.add_beveled_block((0.0, 0.5 * porch_d - 0.04, 0.055), (w + 0.12, porch_d + 0.12, 0.11), 0.014, "MI_StreetFlagstone", uv_scale_m=1.8)

    # Heavy corner timber columns framing the shop bay
    for sx in (-1.0, +1.0):
        b.add_box((sx * (0.5 * w - 0.07), 0.10, 0.5 * h), (0.14, 0.18, h), "MI_AgedWoodDark")
    b.add_box((0.0, 0.12, h - 0.09), (w, 0.22, 0.18), "MI_AgedWoodDark")

    # 3D Interior Room (`y in [porch_d .. porch_d + room_d]`)
    tot_d = porch_d + room_d
    b.add_box((0.0, 0.5 * tot_d, 0.03), (w + 0.16, tot_d, 0.06), "MI_StreetFlagstone")
    b.add_box((0.0, 0.5 * tot_d, h + 0.04), (w + 0.16, tot_d, 0.08), "MI_AgedWoodDark")
    b.add_box((-0.5 * w - 0.04, 0.5 * tot_d, 0.5 * h), (0.08, tot_d, h), "MI_PlasterClean")
    b.add_box((+0.5 * w + 0.04, 0.5 * tot_d, 0.5 * h), (0.08, tot_d, h), "MI_PlasterClean")
    b.add_box((0.0, tot_d, 0.5 * h), (w + 0.16, 0.08, h), "MI_ShopInteriorWarm", uv_rect=(0.02, 0.04, 0.98, 0.96))

    if variant == "A":
        # Open central doorway (`x in [-0.52..+0.52]`) + flanking timber-framed lattice display windows at `y = porch_d`
        for side_s in (-1.0, +1.0):
            wx = side_s * 0.96
            b.add_box((wx, porch_d, 0.34), (0.88, 0.10, 0.52), "MI_AgedWoodDark")
            b.add_box((wx, porch_d, 0.62), (0.92, 0.14, 0.05), "MI_GraniteBridge")
            # Mullions
            for mx in (-0.42, -0.14, +0.14, +0.42):
                b.add_box((wx + mx, porch_d, 1.48), (0.038, 0.06, 1.70), "MI_WarmTimber")
            for mz in (0.98, 1.36, 1.74, 2.12):
                b.add_box((wx, porch_d, mz), (0.88, 0.06, 0.035), "MI_WarmTimber")
            b.add_quad(
                (wx - 0.42, porch_d + 0.02, 0.64),
                (wx + 0.42, porch_d + 0.02, 0.64),
                (wx + 0.42, porch_d + 0.02, 2.30),
                (wx - 0.42, porch_d + 0.02, 2.30),
                "MI_WindowGlass",
                uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
            )
        # Open timber-glass door leaves swung inward + interior counter & display pedestals
        for side_s in (-1.0, +1.0):
            b.add_box((side_s * 0.48, porch_d + 0.24, 1.22), (0.48, 0.05, 2.22), "MI_WarmTimber", rot_z_rad=side_s * math.radians(72.0))
        b.add_box((0.0, porch_d + 0.92, 0.48), (1.75, 0.46, 0.86), "MI_WarmTimber")
        b.add_box((-0.55, porch_d + 0.92, 1.06), (0.28, 0.28, 0.34), "MI_GlazedCeramic")
        b.add_box((+0.48, porch_d + 0.92, 1.04), (0.26, 0.26, 0.30), "MI_TerracottaPot")
    else:
        # Variant B: Wide warm-wood grid display window on left (`x in [-1.36..+0.44]`, matching gs_60613554.jpg) + recessed door on right
        win_cx = -0.46
        win_w = 1.76
        # Low plastered sill wall with granite cap (`gs_60631504.jpg`)
        b.add_box((win_cx, porch_d - 0.14, 0.32), (win_w, 0.24, 0.54), "MI_PlasterDampBase")
        b.add_beveled_block((win_cx, porch_d - 0.15, 0.62), (win_w + 0.08, 0.30, 0.065), 0.01, "MI_GraniteBridge")
        for mi in range(6):
            mx = win_cx - 0.5 * win_w + win_w * (mi / 5.0)
            b.add_box((mx, porch_d - 0.12, 1.48), (0.045, 0.07, 1.68), "MI_WarmTimber")
        for mz in (0.98, 1.38, 1.78, 2.18):
            b.add_box((win_cx, porch_d - 0.12, mz), (win_w, 0.07, 0.038), "MI_WarmTimber")
        b.add_quad(
            (win_cx - 0.5 * win_w + 0.03, porch_d - 0.10, 0.65),
            (win_cx + 0.5 * win_w - 0.03, porch_d - 0.10, 0.65),
            (win_cx + 0.5 * win_w - 0.03, porch_d - 0.10, 2.30),
            (win_cx - 0.5 * win_w + 0.03, porch_d - 0.10, 2.30),
            "MI_WindowGlass",
            uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        # Interior window display blocks & vases (`gs_60631504.jpg`!)
        for dx, col_m in [(-0.98, "MI_GlazedCeramic"), (-0.48, "MI_LanternRed"), (+0.02, "MI_TerracottaPot")]:
            b.add_box((dx, porch_d + 0.18, 0.80), (0.24, 0.24, 0.32), "MI_WarmTimber")
            b.add_cylinder((dx, porch_d + 0.18, 0.96), (dx, porch_d + 0.18, 1.32), 0.09, 0.07, 10, col_m)
        # Right recessed doorway (`x in [0.46 .. 1.36]`)
        b.add_box((0.50, porch_d, 1.22), (0.09, 0.14, 2.32), "MI_AgedWoodDark")
        b.add_box((1.22, porch_d + 0.28, 1.18), (0.76, 0.05, 2.20), "MI_WarmTimber", rot_z_rad=math.radians(65.0))
        b.add_box((0.15, porch_d + 0.96, 0.46), (1.85, 0.42, 0.82), "MI_AgedWoodDark")

    return b.finalize_to_mesh(f"SM_ShopBay_Recessed{variant}")


def build_waterside_steps_hebu(mat_pool: Dict[str, bpy.types.Material]) -> bpy.types.Mesh:
    """
    Authentic Suzhou `河埠` weathered stone water-steps (`gs_31690103.jpg` & `gs_144986638.jpg`):
      - Local pivot `(0, 0, 0)` at quay top edge `(z=0 -> placed at street_z = 1.35m)`.
      - `-Y` projects outward into the canal (`0 .. -0.95 m`), `+Y` notches slightly into quay (`0 .. +0.45 m`).
      - Descends 8 irregular beveled stone steps from `z = 0.0` (`1.35m`) down to `z = -1.48m` (`-0.13m`, below `+0.10m` water!).
      - Lower steps (`z_world <= 0.54m`, i.e. `z_local <= -0.81m`) use `MI_QuayStoneWet` for dark wet sheen!
    """
    b = BMeshBuilder(mat_pool)
    rng = derive_rng(108, "suzhou:pingjiang_river:hebu_steps")
    w = 1.76
    n_steps = 8
    top_z = 0.0
    bot_z = -1.48
    y_back = +0.42
    y_front = -0.98
    dz = (top_z - bot_z) / n_steps
    dy = (y_back - y_front) / n_steps

    for si in range(n_steps):
        zt = top_z - si * dz
        yc = y_back - (si + 0.5) * dy
        is_wet = zt < -0.78
        mat = "MI_QuayStoneWet" if is_wet else "MI_QuayStoneDry"
        # Two staggered beveled granite blocks per tread + solid backing down to bot_z
        split_x = rng.uniform(-0.18, 0.18)
        for x0, x1 in [(-0.5 * w, split_x), (split_x, +0.5 * w)]:
            jit = rng.uniform(-0.008, 0.008)
            b.add_beveled_block(
                (0.5 * (x0 + x1), yc, zt - 0.09 + jit),
                ((x1 - x0) - 0.014, dy + 0.06, 0.18),
                bevel_m=0.018,
                mat_name=mat,
                uv_scale_m=1.2,
            )
        sub_h = max(0.12, (zt - 0.16) - bot_z)
        b.add_box((0.0, yc + 0.08, bot_z + 0.5 * sub_h), (w - 0.04, dy + 0.12, sub_h), mat, uv_scale_m=1.4)

    # Stepped side cheek stones (`河埠侧护石`) & carved mooring bollard (`系船石柱`)
    for sx in (-1.0, +1.0):
        cx = sx * (0.5 * w + 0.11)
        b.add_beveled_block((cx, -0.05, -0.35), (0.22, 0.95, 0.86), 0.02, "MI_QuayStoneDry", uv_scale_m=1.2)
        b.add_beveled_block((cx, -0.58, -0.96), (0.22, 0.78, 1.04), 0.02, "MI_QuayStoneWet", uv_scale_m=1.2)
    b.add_beveled_block((-0.5 * w - 0.11, +0.24, 0.16), (0.20, 0.20, 0.34), 0.022, "MI_GraniteBridge", uv_scale_m=0.8)
    return b.finalize_to_mesh("SM_WatersideSteps_Hebu")


def build_quay_balustrade_seg(mat_pool: Dict[str, bpy.types.Material]) -> bpy.types.Mesh:
    """Low Suzhou granite waterside railing & sitting bench (`2.40m` span x `0.50m` high, matching gs_60631496.jpg!)."""
    b = BMeshBuilder(mat_pool)
    span = 2.40
    # End posts (`x = -1.20, +1.20` -> make one left post + rail so chained segments don't double-overlap posts, OR full self-contained 2.34m bay)
    for sx in (-1.08, +1.08):
        b.add_beveled_block((sx, 0.0, 0.25), (0.18, 0.18, 0.50), 0.016, "MI_GraniteBridge", uv_scale_m=1.0)
        b.add_beveled_block((sx, 0.0, 0.53), (0.21, 0.21, 0.07), 0.02, "MI_GraniteBridge", uv_scale_m=1.0)
    # Top sitting rail (`美人靠/石坐槛`) & lower curb bar + center short support block
    b.add_beveled_block((0.0, 0.0, 0.42), (span - 0.04, 0.22, 0.10), 0.014, "MI_GraniteBridge", uv_scale_m=1.1)
    b.add_beveled_block((0.0, 0.0, 0.11), (span - 0.08, 0.15, 0.10), 0.012, "MI_GraniteBridge", uv_scale_m=1.1)
    b.add_beveled_block((0.0, 0.0, 0.26), (0.16, 0.14, 0.22), 0.012, "MI_GraniteBridge", uv_scale_m=1.0)
    return b.finalize_to_mesh("SM_QuayBalustrade_Seg")


def build_canvas_awning(mat_pool: Dict[str, bpy.types.Material]) -> bpy.types.Mesh:
    """Projecting cream-canvas shopfront awning (`2.76m` wide x `0.84m` projection, matching gs_60613554.jpg)."""
    b = BMeshBuilder(mat_pool)
    w = 2.76
    proj = 0.84
    drop = 0.34
    # Wall mounting bar at y=0, z=0.34; front roller bar at y=-proj, z=0.0
    b.add_box((0.0, -0.02, drop), (w, 0.05, 0.06), "MI_DarkIron")
    b.add_cylinder((-0.5 * w, -proj, 0.0), (+0.5 * w, -proj, 0.0), 0.025, 0.025, 8, "MI_DarkIron")
    # Sloped fabric canopy + front vertical valance flap
    p0 = Vector((-0.5 * w, -proj, 0.02))
    p1 = Vector((+0.5 * w, -proj, 0.02))
    p2 = Vector((+0.5 * w, 0.0, drop))
    p3 = Vector((-0.5 * w, 0.0, drop))
    b.add_quad(p0, p1, p2, p3, "MI_AwningFabric", uvs=[(0, 0), (2.4, 0), (2.4, 1.0), (0, 1.0)], two_sided=True)
    # Front hanging valance (`y = -proj, z in [-0.15 .. +0.02]`)
    b.add_quad(
        (-0.5 * w, -proj, -0.15),
        (+0.5 * w, -proj, -0.15),
        (+0.5 * w, -proj, +0.02),
        (-0.5 * w, -proj, +0.02),
        "MI_AwningFabric",
        uvs=[(0, 0), (2.4, 0), (2.4, 0.22), (0, 0.22)],
        two_sided=True,
    )
    # Iron folding support arms
    for sx in (-0.5 * w + 0.14, +0.5 * w - 0.14):
        b.add_cylinder((sx, 0.0, -0.12), (sx, -proj + 0.04, 0.0), 0.014, 0.014, 6, "MI_DarkIron")
    return b.finalize_to_mesh("SM_Awning_Canvas")


def build_sign_plaques_and_hangers(mat_pool: Dict[str, bpy.types.Material]) -> Dict[str, bpy.types.Mesh]:
    """
    Create distinct sign meshes referencing the authentic Suzhou plaques in `T_ShopSignAtlas_BC.png`:
      - `SM_Sign_AlleyStone`: Engraved stone wall plaque `建新巷` (`slot 0`, matching gs_55870178.jpg!)
      - `SM_Sign_WallLodge`: Warm yellow/dark-framed inn wall plaque `苑桥别馆` (`slot 2`, matching gs_55870178.jpg!)
      - `SM_Sign_WallHorizontal_1`, `_3`, `_4`, `_5`, `_6`: Carved over-door shop lintel plaques
      - `SM_Sign_Projecting_1`, `_3`, `_4`, `_5`: Projecting perpendicular iron-bracket street flags/signs!
    """
    out: Dict[str, bpy.types.Mesh] = {}

    # Alley stone wall plaque (`建新巷`, slot 0, 0.64m x 0.32m)
    b0 = BMeshBuilder(mat_pool)
    b0.add_beveled_block((0.0, -0.02, 0.16), (0.68, 0.06, 0.36), 0.01, "MI_GraniteBridge")
    b0.add_box((0.0, -0.035, 0.16), (0.62, 0.04, 0.30), "MI_ShopSignAtlas", uv_rect=sign_atlas_uv_rect(0))
    out["SM_Sign_AlleyStone"] = b0.finalize_to_mesh("SM_Sign_AlleyStone")

    # Yellow/black lodge wall plaque (`苑桥别馆`, slot 2, 0.88m x 0.54m)
    b2 = BMeshBuilder(mat_pool)
    b2.add_box((0.0, -0.03, 0.27), (0.88, 0.06, 0.48), "MI_ShopSignAtlas", uv_rect=sign_atlas_uv_rect(2))
    out["SM_Sign_WallLodge"] = b2.finalize_to_mesh("SM_Sign_WallLodge")

    # Over-door horizontal wooden shop plaques (1.46m x 0.48m)
    for slot_id in (1, 3, 4, 5, 6):
        bw = BMeshBuilder(mat_pool)
        bw.add_box((0.0, -0.05, 0.24), (1.52, 0.08, 0.52), "MI_AgedWoodDark")
        bw.add_box((0.0, -0.075, 0.24), (1.44, 0.05, 0.44), "MI_ShopSignAtlas", uv_rect=sign_atlas_uv_rect(slot_id))
        # Iron mounting hooks
        for sx in (-0.55, +0.55):
            bw.add_cylinder((sx, 0.0, 0.50), (sx, -0.08, 0.46), 0.014, 0.014, 6, "MI_DarkIron")
        mname = f"SM_Sign_Horiz_{slot_id}"
        out[mname] = bw.finalize_to_mesh(mname)

    # Projecting perpendicular iron-bracket shop signs (`y in [0 .. -0.86m]`, visible right down Pingjiang Rd in View A & shift!)
    for slot_id in (1, 3, 4, 5, 6):
        bp = BMeshBuilder(mat_pool)
        # Iron wall plate + horizontal cantilever arm (`y: 0 -> -0.92`) + diagonal scroll brace
        bp.add_box((0.0, -0.015, 0.36), (0.08, 0.03, 0.56), "MI_DarkIron")
        bp.add_cylinder((0.0, 0.0, 0.56), (0.0, -0.94, 0.56), 0.018, 0.016, 8, "MI_DarkIron")
        bp.add_cylinder((0.0, 0.0, 0.16), (0.0, -0.62, 0.56), 0.013, 0.013, 6, "MI_DarkIron")
        # Hanging chain links
        for sy in (-0.24, -0.80):
            bp.add_cylinder((0.0, sy, 0.56), (0.0, sy, 0.44), 0.010, 0.010, 6, "MI_DarkIron")
        # Signboard panel oriented in YZ plane (facing +X and -X along the street!!)
        # Use rot_z = 90 deg so add_box front/back faces (-Y/+Y before rot) face +X/-X (north/south along street)!
        bp.add_box((0.0, -0.52, 0.24), (0.76, 0.06, 0.40), "MI_AgedWoodDark", rot_z_rad=math.pi * 0.5)
        bp.add_box((0.0, -0.52, 0.24), (0.70, 0.072, 0.35), "MI_ShopSignAtlas", rot_z_rad=math.pi * 0.5, uv_rect=sign_atlas_uv_rect(slot_id))
        mname = f"SM_Sign_Proj_{slot_id}"
        out[mname] = bp.finalize_to_mesh(mname)

    return out


def build_red_lantern(mat_pool: Dict[str, bpy.types.Material], double_stack: bool = False) -> bpy.types.Mesh:
    """
    Traditional Suzhou vermilion ribbed silk lantern (`红灯笼`, matching gs_55870178.jpg & gs_144986638.jpg).
    Local pivot `(0, 0, 0)` at wall bracket mount (`y = 0`), lantern hangs at `y = -0.32m`.
    """
    b = BMeshBuilder(mat_pool)
    # Wall bracket arm
    b.add_box((0.0, -0.015, 0.0), (0.06, 0.03, 0.22), "MI_DarkIron")
    b.add_cylinder((0.0, 0.0, 0.06), (0.0, -0.34, 0.06), 0.012, 0.010, 6, "MI_DarkIron")
    b.add_cylinder((0.0, 0.0, -0.08), (0.0, -0.22, 0.06), 0.009, 0.009, 6, "MI_DarkIron")

    z_centers = [-0.26, -0.84] if double_stack else [-0.28]
    hy = -0.32
    segs = 12
    for idx, zc in enumerate(z_centers):
        # Hanging cord
        z_cord_top = 0.06 if idx == 0 else z_centers[idx - 1] - 0.22
        b.add_cylinder((0.0, hy, z_cord_top), (0.0, hy, zc + 0.22), 0.007, 0.007, 6, "MI_DarkIron")
        # Top & bottom dark wood collars
        b.add_cylinder((0.0, hy, zc + 0.19), (0.0, hy, zc + 0.23), 0.095, 0.085, 10, "MI_AgedWoodDark")
        b.add_cylinder((0.0, hy, zc - 0.23), (0.0, hy, zc - 0.19), 0.085, 0.095, 10, "MI_AgedWoodDark")
        # Curved 4-ring ovoid lantern body with clean cylindrical UV [0..1]
        profile = [(-0.19, 0.095), (-0.11, 0.165), (0.0, 0.185), (+0.11, 0.165), (+0.19, 0.095)]
        for pi in range(len(profile) - 1):
            z0, r0 = zc + profile[pi][0], profile[pi][1]
            z1, r1 = zc + profile[pi + 1][0], profile[pi + 1][1]
            v0 = (pi) / (len(profile) - 1) * 0.76 + 0.12
            v1 = (pi + 1) / (len(profile) - 1) * 0.76 + 0.12
            for si in range(segs):
                a0 = 2.0 * math.pi * (si / segs)
                a1 = 2.0 * math.pi * ((si + 1) / segs)
                u0, u1 = si / segs, (si + 1) / segs
                q0 = (hy * 0.0 + r0 * math.cos(a0), hy + r0 * math.sin(a0), z0)
                q1 = (r0 * math.cos(a1), hy + r0 * math.sin(a1), z0)
                q2 = (r1 * math.cos(a1), hy + r1 * math.sin(a1), z1)
                q3 = (r1 * math.cos(a0), hy + r1 * math.sin(a0), z1)
                b.add_quad(q0, q1, q2, q3, "MI_LanternRed", uvs=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        # Bottom crimson silk tassel
        if idx == len(z_centers) - 1:
            b.add_cylinder((0.0, hy, zc - 0.42), (0.0, hy, zc - 0.23), 0.016, 0.028, 8, "MI_LanternRed")

    name = "SM_Lantern_Pair" if double_stack else "SM_Lantern_Red"
    return b.finalize_to_mesh(name)


def _add_foliage_card(
    b: BMeshBuilder,
    base_pos: Vector,
    rot_euler: Tuple[float, float, float],
    width: float,
    length: float,
    mat_name: str,
    bend_z: float = 0.08,
) -> None:
    """Add a slightly arched 2-segment botanical twig card (two-sided, alpha-masked!) for rich 3D volume."""
    xf = Matrix.Translation(base_pos) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    hw = 0.5 * width
    # Segment 1: [0 .. 0.5*L], Segment 2: [0.5*L .. L] drooping slightly
    pts_mid = 0.5 * length
    p00 = xf @ Vector((-hw, 0.0, 0.0))
    p10 = xf @ Vector((+hw, 0.0, 0.0))
    p01 = xf @ Vector((-hw, pts_mid, bend_z))
    p11 = xf @ Vector((+hw, pts_mid, bend_z))
    p02 = xf @ Vector((-hw * 0.92, length, -bend_z * 0.4))
    p12 = xf @ Vector((+hw * 0.92, length, -bend_z * 0.4))
    # Note: In T_FoliageCamphor_BC.png, stem base is at bottom of image (Blender V=0) and tip at top (V=1)
    b.add_quad(p00, p10, p11, p01, mat_name, uvs=[(0.02, 0.02), (0.98, 0.02), (0.98, 0.52), (0.02, 0.52)], two_sided=True)
    b.add_quad(p01, p11, p12, p02, mat_name, uvs=[(0.02, 0.52), (0.98, 0.52), (0.98, 0.98), (0.02, 0.98)], two_sided=True)


def build_planter_group(mat_pool: Dict[str, bpy.types.Material], variant: str = "A") -> bpy.types.Mesh:
    """
    Clustered terracotta & cobalt-blue glazed ceramic flower tubs (`gs_60631504.jpg` & `gs_144986638.jpg`)
    filled with lush multi-directional foliage cards. Grounded cleanly at `z = 0`.
    """
    b = BMeshBuilder(mat_pool)
    rng = derive_rng(108, f"suzhou:planter_group:{variant}")
    if variant == "A":
        pots = [
            (-0.34, -0.06, 0.18, 0.23, 0.36, "MI_TerracottaPot", 7),
            (+0.08, +0.05, 0.22, 0.27, 0.42, "MI_GlazedCeramic", 9),
            (+0.46, -0.08, 0.14, 0.18, 0.28, "MI_TerracottaPot", 6),
        ]
    else:
        pots = [
            (-0.26, 0.0, 0.24, 0.29, 0.44, "MI_TerracottaPot", 9),
            (+0.28, -0.04, 0.17, 0.22, 0.34, "MI_GlazedCeramic", 7),
        ]

    for px, py, rb, rt, ph, pmat, n_leaves in pots:
        b.add_cylinder((px, py, 0.0), (px, py, ph - 0.04), rb, rt, 12, pmat, uv_scale_m=0.6)
        # Rolled ceramic rim + dark soil disk
        b.add_cylinder((px, py, ph - 0.045), (px, py, ph), rt * 1.06, rt * 1.05, 12, pmat, uv_scale_m=0.6)
        b.add_cylinder((px, py, ph - 0.05), (px, py, ph - 0.02), rt * 0.92, rt * 0.92, 10, "MI_QuayStoneWet")
        for li in range(n_leaves):
            az = 2.0 * math.pi * (li / n_leaves) + rng.uniform(-0.25, 0.25)
            tilt = math.radians(rng.uniform(18.0, 56.0))
            _add_foliage_card(
                b,
                Vector((px, py, ph - 0.03)),
                (tilt, rng.uniform(-0.18, 0.18), az),
                width=rng.uniform(0.32, 0.46),
                length=rng.uniform(0.38, 0.56),
                mat_name="MI_FoliageCamphor",
                bend_z=0.06,
            )

    return b.finalize_to_mesh(f"SM_Planter_Group{variant}")


def build_stone_bench_and_lamp(mat_pool: Dict[str, bpy.types.Material]) -> Tuple[bpy.types.Mesh, bpy.types.Mesh]:
    """
    1. `SM_StoneBench`: Granite alley slab bench (`gs_55870178.jpg` left foreground!).
    2. `SM_StreetLamp_Suzhou`: Traditional Suzhou black-iron palace-lantern streetlamp (`gs_60631496.jpg` right foreground!).
    """
    bb = BMeshBuilder(mat_pool)
    for sx in (-0.52, +0.52):
        bb.add_beveled_block((sx, 0.0, 0.20), (0.16, 0.36, 0.40), 0.014, "MI_GraniteBridge")
    bb.add_beveled_block((0.0, 0.0, 0.44), (1.38, 0.42, 0.09), 0.016, "MI_GraniteBridge")
    bench_mesh = bb.finalize_to_mesh("SM_StoneBench")

    bl = BMeshBuilder(mat_pool)
    # Stone plinth + tapered black iron post (z: 0 .. 3.55m) + Jiangnan fretwork cantilever arm + lantern cage
    bl.add_beveled_block((0.0, 0.0, 0.09), (0.28, 0.28, 0.18), 0.016, "MI_GraniteBridge")
    bl.add_cylinder((0.0, 0.0, 0.18), (0.0, 0.0, 3.55), 0.065, 0.045, 10, "MI_DarkIron")
    bl.add_cylinder((0.0, 0.0, 3.35), (0.0, -0.68, 3.35), 0.024, 0.020, 8, "MI_DarkIron")
    bl.add_box((0.0, -0.28, 3.20), (0.03, 0.46, 0.24), "MI_DarkIron")
    # Palace lantern cage at (0, -0.64, 3.02)
    bl.add_box((0.0, -0.64, 3.24), (0.34, 0.34, 0.05), "MI_DarkIron")
    bl.add_box((0.0, -0.64, 3.02), (0.24, 0.24, 0.36), "MI_ShopInteriorWarm")
    for cx in (-0.13, +0.13):
        for cy in (-0.77, -0.51):
            bl.add_box((cx, cy, 3.02), (0.025, 0.025, 0.38), "MI_DarkIron")
    bl.add_box((0.0, -0.64, 2.82), (0.30, 0.30, 0.04), "MI_DarkIron")
    lamp_mesh = bl.finalize_to_mesh("SM_StreetLamp_Suzhou")
    return bench_mesh, lamp_mesh


def build_wupeng_boat(mat_pool: Dict[str, bpy.types.Material]) -> bpy.types.Mesh:
    """
    Authentic Suzhou Pingjiang wooden sculling boat (`摇橹游船`, `5.6m x 1.52m`, matching gs_100995197.jpg & gs_31690099.jpg!):
      - Local `z = 0.0` is canal waterline (`+0.10m` ENU): hull settles down to `z = -0.22m` (`压入水线`)!
      - Open wooden cabin canopy (`船篷`) with two-sided roof & **real 3D interior curved wooden ribs** (`船篷正反面和肋条都应可见`)!
    """
    b = BMeshBuilder(mat_pool)
    # 7-station symmetric wooden hull loft along X in [-2.85 .. +2.85]
    stations = [
        (-2.85, 0.22, 0.14, 0.04, 0.44),
        (-2.10, 0.56, 0.42, -0.16, 0.34),
        (-1.05, 0.76, 0.60, -0.22, 0.28),
        (0.00, 0.78, 0.62, -0.22, 0.28),
        (+1.05, 0.76, 0.60, -0.22, 0.28),
        (+2.10, 0.54, 0.40, -0.16, 0.34),
        (+2.85, 0.20, 0.12, 0.06, 0.46),
    ]
    rings = []
    for x, hw_top, hw_bot, z_bot, z_top in stations:
        # Cross-section: port gunwale -> port chine -> keel -> stbd chine -> stbd gunwale
        rings.append(
            [
                Vector((x, +hw_top, z_top)),
                Vector((x, +hw_bot, z_bot)),
                Vector((x, -hw_bot, z_bot)),
                Vector((x, -hw_top, z_top)),
            ]
        )
    for i in range(len(rings) - 1):
        for k in range(3):
            b.add_quad(rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k], "MI_AgedWoodDark", uv_scale_m=1.4, two_sided=True)

    # Thick timber gunwale rails (`船舷`), bow/stern decks, floor planks & benches
    for sy in (-1.0, +1.0):
        for i in range(len(stations) - 1):
            p0 = Vector((stations[i][0], sy * stations[i][1], stations[i][4]))
            p1 = Vector((stations[i + 1][0], sy * stations[i + 1][1], stations[i + 1][4]))
            mid = 0.5 * (p0 + p1)
            ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
            b.add_box(mid, ((p1 - p0).length + 0.04, 0.08, 0.07), "MI_WarmTimber", rot_z_rad=ang)

    b.add_box((0.0, 0.0, -0.08), (3.8, 1.12, 0.05), "MI_AgedWoodDark")
    b.add_box((-2.25, 0.0, 0.24), (1.10, 0.72, 0.05), "MI_WarmTimber")
    b.add_box((+2.25, 0.0, 0.24), (1.10, 0.70, 0.05), "MI_WarmTimber")
    for bx in (-0.85, 0.0, +0.85):
        b.add_box((bx, 0.0, 0.14), (0.32, 1.16, 0.05), "MI_WarmTimber")

    # Cabin canopy posts (`x in [-1.25 .. +1.25]`), arched roof (`two_sided=True`), and visible interior ribs!
    can_x0, can_x1 = -1.28, +1.28
    for px in (can_x0 + 0.08, 0.0, can_x1 - 0.08):
        for sy in (-0.64, +0.64):
            b.add_box((px, sy, 0.62), (0.06, 0.06, 0.74), "MI_AgedWoodDark")
    for sy in (-0.64, +0.64):
        b.add_box((0.0, sy, 0.98), (2.62, 0.07, 0.07), "MI_AgedWoodDark")

    # Arched canopy shell (6 segments across Y in [-0.74 .. +0.74])
    n_arch = 6
    arch_pts = []
    for k in range(n_arch + 1):
        u = -1.0 + 2.0 * (k / n_arch)
        ay = u * 0.74
        az = 0.98 + 0.24 * (1.0 - u * u)
        arch_pts.append((ay, az))
    for k in range(n_arch):
        y0, z0 = arch_pts[k]
        y1, z1 = arch_pts[k + 1]
        b.add_quad(
            (can_x0, y0, z0),
            (can_x1, y0, z0),
            (can_x1, y1, z1),
            (can_x0, y1, z1),
            "MI_WarmTimber",
            uv_scale_m=1.1,
            two_sided=True,
        )
    # 5 interior & exterior transverse curved timber/bamboo ribs (`船篷正反面和肋条都应可见`, matching gs_83226726.jpg!)
    for rx in (-1.22, -0.61, 0.0, +0.61, +1.22):
        for k in range(n_arch):
            y0, z0 = arch_pts[k]
            y1, z1 = arch_pts[k + 1]
            ym, zm_in = 0.5 * (y0 + y1), 0.5 * (z0 + z1) - 0.026
            zm_out = 0.5 * (z0 + z1) + 0.022
            seg_l = math.hypot(y1 - y0, z1 - z0)
            tilt = math.atan2(z1 - z0, y1 - y0)
            b.add_box((rx, ym, zm_in), (0.055, seg_l + 0.02, 0.045), "MI_AgedWoodDark", rot_euler=(tilt, 0.0, 0.0))
            b.add_box((rx, ym, zm_out), (0.052, seg_l + 0.02, 0.036), "MI_AgedWoodDark", rot_euler=(tilt, 0.0, 0.0))

    # Long wooden sculling oar (`摇橹`) resting off the stern
    b.add_cylinder((-2.30, 0.18, 0.36), (-4.15, 0.42, 0.02), 0.032, 0.048, 8, "MI_WarmTimber")
    return b.finalize_to_mesh("SM_Boat_WuPeng")


def _add_branch_chain(b: BMeshBuilder, pts: List[Vector], radii: List[float], mat_name: str) -> None:
    for i in range(len(pts) - 1):
        segs = 14 if radii[i] > 0.13 else 9
        b.add_cylinder(pts[i], pts[i + 1], radii[i], radii[i + 1], segs, mat_name, uv_scale_m=0.85, cap_ends=(i == len(pts) - 2))


def build_trees_and_shrubs(mat_pool: Dict[str, bpy.types.Material]) -> Dict[str, bpy.types.Mesh]:
    """
    Build grounded riverside trees & shrubs (`tree root grounded to z = -0.15m`, stone tree-pit `SM_TreePit_Stone`,
    airy alpha-masked canopies casting dappled leaf shadows without opaque blobs!):
      - `SM_TreePit_Stone`: Raised square granite curb + dark soil (`1.15 x 1.15 x 0.18m`)
      - `SM_Tree_Camphor_A`: Tall riverside camphor (`香樟`, 6.8m high, leaning slightly over canal, lower branches >= 2.35m!)
      - `SM_Tree_Camphor_B`: Spreading courtyard/alley camphor (`6.2m` high)
      - `SM_Tree_Willow_A`: Waterside weeping willow (`垂柳`, 5.8m high with pendulous willow leaf curtains!)
      - `SM_Shrub_Waterside`: Low riverside & wall-foot greenery (`0.85m` high, matching gs_31690103.jpg & gs_60631496.jpg!)
    """
    out: Dict[str, bpy.types.Mesh] = {}

    # 1. Granite tree pit curb
    bp = BMeshBuilder(mat_pool)
    for sx, sy, w, d in [(0.0, -0.50, 1.14, 0.14), (0.0, +0.50, 1.14, 0.14), (-0.50, 0.0, 0.14, 0.86), (+0.50, 0.0, 0.14, 0.86)]:
        bp.add_beveled_block((sx, sy, 0.08), (w, d, 0.18), 0.016, "MI_GraniteBridge")
    bp.add_box((0.0, 0.0, 0.05), (0.90, 0.90, 0.12), "MI_QuayStoneWet")
    out["SM_TreePit_Stone"] = bp.finalize_to_mesh("SM_TreePit_Stone")

    # 2. Camphor Tree A & B
    for variant, lean_y, h_scale in [("A", -0.55, 1.0), ("B", -0.20, 0.92)]:
        bt = BMeshBuilder(mat_pool)
        rng = derive_rng(108, f"suzhou:tree_camphor:{variant}")
        # Flared root collar grounded down to z = -0.18m (`消除树根离地`!)
        trunk_pts = [
            Vector((0.0, 0.0, -0.18)),
            Vector((0.02, lean_y * 0.18, 0.65 * h_scale)),
            Vector((0.05, lean_y * 0.45, 1.55 * h_scale)),
            Vector((0.04, lean_y * 0.72, 2.35 * h_scale)),
        ]
        _add_branch_chain(bt, trunk_pts, [0.27, 0.20, 0.17, 0.15], "MI_TreeBark")
        # Root buttresses
        for ri in range(4):
            ra = ri * math.pi * 0.5 + 0.35
            bt.add_cylinder(
                (math.cos(ra) * 0.28, math.sin(ra) * 0.28, -0.14),
                (math.cos(ra) * 0.08, math.sin(ra) * 0.08, 0.36),
                0.08,
                0.05,
                6,
                "MI_TreeBark",
            )

        fork = trunk_pts[-1]
        limb_targets = [
            Vector((-1.35, lean_y - 1.10, 4.15 * h_scale)),
            Vector((+1.25, lean_y - 0.95, 4.35 * h_scale)),
            Vector((-0.95, lean_y + 1.05, 4.55 * h_scale)),
            Vector((+1.10, lean_y + 0.90, 4.40 * h_scale)),
            Vector((+0.08, lean_y - 0.25, 5.15 * h_scale)),
        ]
        canopy_centers: List[Vector] = []
        for lt in limb_targets:
            mid = 0.5 * (fork + lt) + Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), 0.22))
            _add_branch_chain(bt, [fork, mid, lt], [0.12, 0.085, 0.045], "MI_TreeBark")
            canopy_centers.append(lt)
            # Sub-branches
            for _ in range(2):
                sub = lt + Vector((rng.uniform(-0.85, 0.85), rng.uniform(-0.85, 0.85), rng.uniform(0.35, 0.95)))
                _add_branch_chain(bt, [lt, sub], [0.045, 0.022], "MI_TreeBark")
                canopy_centers.append(sub)

        # Airy leaf clusters (`dappled shade with genuine gaps between clusters!`)
        for cc in canopy_centers:
            n_cards = 18
            for ci in range(n_cards):
                az = 2.0 * math.pi * (ci / n_cards) + rng.uniform(-0.3, 0.3)
                pitch = math.radians(rng.uniform(14.0, 74.0))
                roll = rng.uniform(-0.45, 0.45)
                off = Vector((rng.uniform(-0.48, 0.48), rng.uniform(-0.48, 0.48), rng.uniform(-0.32, 0.38)))
                _add_foliage_card(
                    bt,
                    cc + off,
                    (pitch, roll, az),
                    width=rng.uniform(0.80, 1.16),
                    length=rng.uniform(0.88, 1.28),
                    mat_name="MI_FoliageCamphor",
                    bend_z=0.11,
                )

        mname = f"SM_Tree_Camphor_{variant}"
        out[mname] = bt.finalize_to_mesh(mname)

    # 3. Weeping Willow (`SM_Tree_Willow_A`, matching gs_31690099.jpg & gs_72168817.jpg!)
    bw = BMeshBuilder(mat_pool)
    wrng = derive_rng(108, "suzhou:tree_willow:A")
    w_trunk = [
        Vector((0.0, 0.0, -0.18)),
        Vector((0.04, -0.25, 0.75)),
        Vector((0.06, -0.62, 1.65)),
        Vector((0.05, -0.95, 2.35)),
    ]
    _add_branch_chain(bw, w_trunk, [0.25, 0.19, 0.16, 0.13], "MI_TreeBark")
    w_fork = w_trunk[-1]
    w_crowns = [
        Vector((-1.15, -1.55, 3.85)),
        Vector((+1.05, -1.45, 3.95)),
        Vector((-0.80, -0.35, 4.25)),
        Vector((+0.88, -0.40, 4.15)),
        Vector((0.0, -1.10, 4.55)),
    ]
    for wc in w_crowns:
        wmid = 0.5 * (w_fork + wc) + Vector((0.0, 0.0, 0.28))
        _add_branch_chain(bw, [w_fork, wmid, wc], [0.11, 0.07, 0.035], "MI_TreeBark")
        # Hanging vertical weeping willow curtains (pointing downward from crown tips!)
        for si in range(11):
            ang = 2.0 * math.pi * (si / 11) + wrng.uniform(-0.2, 0.2)
            rad = wrng.uniform(0.22, 0.78)
            anchor = wc + Vector((math.cos(ang) * rad, math.sin(ang) * rad, wrng.uniform(-0.15, 0.35)))
            card_w = wrng.uniform(0.75, 1.05)
            card_h = wrng.uniform(1.55, 2.25)
            # Vertical hanging quad rotated around Z by `ang` (and crossed pair for all-angle visibility)
            for rot_add in (0.0, 1.15):
                ca, sa = math.cos(ang + rot_add), math.sin(ang + rot_add)
                hw = 0.5 * card_w
                p_tl = anchor + Vector((-hw * ca, -hw * sa, 0.0))
                p_tr = anchor + Vector((+hw * ca, +hw * sa, 0.0))
                p_br = p_tr + Vector((0.0, -0.10, -card_h))
                p_bl = p_tl + Vector((0.0, -0.10, -card_h))
                bw.add_quad(
                    p_bl,
                    p_br,
                    p_tr,
                    p_tl,
                    "MI_FoliageWillow",
                    uvs=[(0.02, 0.02), (0.98, 0.02), (0.98, 0.98), (0.02, 0.98)],
                    two_sided=True,
                )
    out["SM_Tree_Willow_A"] = bw.finalize_to_mesh("SM_Tree_Willow_A")

    # 4. Low Waterside Shrub (`SM_Shrub_Waterside`, matching low bridge-foot bush in gs_31690103.jpg & gs_60631496.jpg)
    bs = BMeshBuilder(mat_pool)
    srng = derive_rng(108, "suzhou:shrub_waterside")
    for ci in range(22):
        az = 2.0 * math.pi * (ci / 22) + srng.uniform(-0.2, 0.2)
        tilt = math.radians(srng.uniform(16.0, 66.0))
        off = Vector((srng.uniform(-0.32, 0.32), srng.uniform(-0.25, 0.25), srng.uniform(-0.04, 0.16)))
        _add_foliage_card(
            bs,
            off,
            (tilt, srng.uniform(-0.3, 0.3), az),
            width=srng.uniform(0.45, 0.68),
            length=srng.uniform(0.50, 0.76),
            mat_name="MI_FoliageCamphor",
            bend_z=0.07,
        )
    out["SM_Shrub_Waterside"] = bs.finalize_to_mesh("SM_Shrub_Waterside")

    return out


def build_all_kit_meshes(cfg: Dict[str, Any], mat_pool: Dict[str, bpy.types.Material]) -> Tuple[Dict[str, bpy.types.Mesh], Dict[str, Any]]:
    """Build all reusable kit meshes and return `(meshes_by_id, bridge_meta)`."""
    meshes: Dict[str, bpy.types.Mesh] = {}
    meta: Dict[str, Any] = {}

    sipo_mesh, sipo_meta = build_sipo_bridge_mesh(cfg, mat_pool)
    meshes[sipo_mesh.name] = sipo_mesh
    meta["sipo_bridge"] = sipo_meta

    shou_mesh, shou_meta = build_distant_bridge_mesh(cfg, mat_pool)
    meshes[shou_mesh.name] = shou_mesh
    meta["shouan_bridge"] = shou_meta

    for m in [
        build_window_lattice_2panel(mat_pool, hooded=False),
        build_window_lattice_2panel(mat_pool, hooded=True),
        build_window_lattice_4panel(mat_pool),
        build_door_plank_half_open(mat_pool),
        build_shop_bay_recessed(mat_pool, "A"),
        build_shop_bay_recessed(mat_pool, "B"),
        build_waterside_steps_hebu(mat_pool),
        build_quay_balustrade_seg(mat_pool),
        build_canvas_awning(mat_pool),
        build_red_lantern(mat_pool, double_stack=False),
        build_red_lantern(mat_pool, double_stack=True),
        build_planter_group(mat_pool, "A"),
        build_planter_group(mat_pool, "B"),
        build_wupeng_boat(mat_pool),
    ]:
        meshes[m.name] = m

    bench_m, lamp_m = build_stone_bench_and_lamp(mat_pool)
    meshes[bench_m.name] = bench_m
    meshes[lamp_m.name] = lamp_m

    for k, m in build_sign_plaques_and_hangers(mat_pool).items():
        meshes[k] = m
    for k, m in build_trees_and_shrubs(mat_pool).items():
        meshes[k] = m

    return meshes, meta
