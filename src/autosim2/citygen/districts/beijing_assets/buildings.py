"""Photo-authentic Beijing Yizhuang (BDA) surrounding architecture (`buildings.py`):
- Han's Plaza (`大族广场`) interlocking twin-slab grey-blue glass + horizontal-louver skyscrapers (`bj_92237740` / `bj_92237742`)
- Han's Plaza 4-story blue-green glass commercial mall podium with white spandrel beams & arched entrance (`bj_130855485` / `bj_92237740`)
- GR Plaza (`国锐广场`) vertical white-mega-frame dark-glass skyscrapers (`bj_92237742` / `bj_95589802` / `bj_130855485`)
- NW Intersection Hero Pair: 18-story grey recessed-grid office tower on 4-story terracotta-brown podium + glass corner atrium,
  and 22-story chamfered blue-grey glass tower with crisp white vertical fins flaring into Y-shaped crown ribs (`bj_92237741` / `yizhuang_B_320326829434033`)
- Articulated mid-rise E-Town R&D/office buildings and simplified far-horizon street-block continuations.
"""

from __future__ import annotations

import hashlib
import math
import random
from pathlib import Path
from typing import Any

from autosim2.citygen.coords import bearing_right_en, bearing_unit_en
from autosim2.citygen.mesh_builder import MeshBuilder, Vec2, Vec3
from autosim2.citygen.schema import CustomMeshSpec


def _obj_rng(obj_id: str) -> random.Random:
    """Derive a deterministic per-object RNG from stable `obj_id` (never global traversal order)."""
    digest = hashlib.md5(obj_id.encode("utf-8")).hexdigest()
    return random.Random(int(digest[:12], 16))


def _line_point(origin: tuple[float, float], bearing_deg: float, s: float, offset_right: float = 0.0) -> tuple[float, float]:
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)
    return (
        origin[0] + fwd[0] * s + right[0] * offset_right,
        origin[1] + fwd[1] * s + right[1] * offset_right,
    )


def _pt_local(
    cx: float,
    cy: float,
    fwd: tuple[float, float],
    right: tuple[float, float],
    u_fwd: float,
    r_right: float,
    z: float,
) -> Vec3:
    return (
        cx + u_fwd * fwd[0] + r_right * right[0],
        cy + u_fwd * fwd[1] + r_right * right[1],
        z,
    )


def _pt_local_2d(
    cx: float,
    cy: float,
    fwd: tuple[float, float],
    right: tuple[float, float],
    u_fwd: float,
    r_right: float,
) -> Vec2:
    return (
        cx + u_fwd * fwd[0] + r_right * right[0],
        cy + u_fwd * fwd[1] + r_right * right[1],
    )


def _add_curtain_wall_3d_mullions(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    z_bot: float,
    z_top: float,
    length: float,
    width: float,
    bearing_deg: float,
    mullion_spacing_m: float = 4.4,
    spandrel_step_m: float = 8.0,
    mullion_mat: str = "metal_silver_clad",
    spandrel_mat: str = "station_body_grey",
    mullion_proj: float = 0.22,
) -> None:
    """Add crisp 3D vertical curtain-wall mullions + multi-floor horizontal spandrel ledges around a shaft
    so high-rise glass towers exhibit authentic 3D architectural relief in BOTH `--gray` clay and daylight modes."""
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)
    h = z_top - z_bot
    if h <= 1.0:
        return

    # Vertical mullions along long (+right / -right) facades
    n_u = max(3, int(round(length / mullion_spacing_m)))
    for i in range(n_u + 1):
        u = -length * 0.5 + (length * i / n_u)
        mw = 0.42 if i in (0, n_u) else 0.22
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, u, sr * (width * 0.5 + mullion_proj * 0.4))
            mb.add_box(pe, pn, z_bot, mw, mullion_proj, h, mullion_mat, bearing_deg=bearing_deg)

    # Vertical mullions along short (+fwd / -fwd) facades
    n_r = max(2, int(round(width / mullion_spacing_m)))
    for j in range(1, n_r):
        r_pos = -width * 0.5 + (width * j / n_r)
        for su in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, su * (length * 0.5 + mullion_proj * 0.4), r_pos)
            mb.add_box(pe, pn, z_bot, mullion_proj, 0.22, h, mullion_mat, bearing_deg=bearing_deg)

    # Multi-floor horizontal spandrel/transom relief bands
    z = z_bot + spandrel_step_m
    idx = 0
    while z < z_top - 1.5:
        # Alternate dark recessed-look spandrel trim and crisp silver transom ledge
        mb.add_box(
            cx,
            cy,
            z - 0.55,
            length + mullion_proj * 1.1,
            width + mullion_proj * 1.1,
            0.48,
            spandrel_mat,
            bearing_deg=bearing_deg,
        )
        mb.add_box(
            cx,
            cy,
            z - 0.08,
            length + mullion_proj * 2.1,
            width + mullion_proj * 2.1,
            0.22,
            mullion_mat if idx % 2 == 0 else spandrel_mat,
            bearing_deg=bearing_deg,
        )
        z += spandrel_step_m
        idx += 1


def _add_hans_plaza_tower(
    mb: MeshBuilder,
    obj_id: str,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    main_glass_mat: str = "bj_tower_hans_bluegrey",
    step_sign: float = 1.0,
) -> None:
    """Build a Han's Plaza (`大族广场`) interlocking offset twin-slab grey-blue skyscraper (`bj_92237740` / `bj_92237742`).
    Features:
    - Articulated 2-story lobby plinth with structural piers & overhanging metallic entrance canopy
    - Slab A (taller main sleek curtain-wall wing) with 3D vertical curtain-wall mullions (~4.4m), 8m spandrel ledges,
      mechanical refuge-floor reveal, and recessed roof crown parapet frame + angled glass skyline parapet
    - Slab B (offset stepped sunshade-louver wing, `height - 8.2m`) wrapped in continuous 3D horizontal sunshade louver blades
      across its entire facade (as in `bj_92237740.jpg`) + vertical support mullions!
    """
    rng = _obj_rng(obj_id)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    # 1. Ground double-height articulated lobby plinth + perimeter piers + sleek silver entrance canopy
    lobby_h = 8.4
    pod_l, pod_w = length + 1.6, width + 1.4
    mb.add_box(cx, cy, 0.0, pod_l, pod_w, lobby_h, "window_dark_glass", bearing_deg=bearing_deg, uv_scale_m=4.0)
    n_lp = max(4, int(round(pod_l / 6.5)))
    for i in range(n_lp + 1):
        u = -pod_l * 0.48 + (pod_l * 0.96 * i / n_lp)
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, u, sr * (pod_w * 0.5 - 0.15))
            mb.add_box(pe, pn, 0.0, 0.65, 0.65, lobby_h - 0.5, "station_body_grey", bearing_deg=bearing_deg)
    mb.add_box(cx, cy, 4.2, pod_l + 0.6, pod_w + 0.6, 0.35, "metal_silver_clad", bearing_deg=bearing_deg)
    mb.add_box(cx, cy, lobby_h - 0.55, length + 2.6, width + 2.4, 0.60, "metal_silver_clad", bearing_deg=bearing_deg)
    # Entrance cantilever marquee facing SW (+right when bearing=147.8)
    ce, cn = _pt_local_2d(cx, cy, fwd, right, 0.0, width * 0.5 + 2.0)
    mb.add_box(ce, cn, 5.1, length * 0.44, 3.2, 0.34, "bj_tower_gr_frame_white", bearing_deg=bearing_deg, bottom=True)

    # 2. Slab A: Main taller sleek curtain-wall wing
    slab_a_len = length * 0.62
    slab_a_w = width * 0.58
    u_a = -step_sign * (length * 0.14)
    r_a = +width * 0.15  # Slightly forward toward station/camera for crisp fold shadow
    ca_e, ca_n = _pt_local_2d(cx, cy, fwd, right, u_a, r_a)
    crown_slope_h = 4.8
    shaft_a_top = height - crown_slope_h
    mb.add_box(
        ca_e,
        ca_n,
        lobby_h,
        slab_a_len,
        slab_a_w,
        shaft_a_top - lobby_h,
        main_glass_mat,
        bearing_deg=bearing_deg,
        top_material="concrete_dark",
        uv_scale_m=4.0,
    )
    # 3D vertical curtain-wall mullions (~4.4m) + multi-floor horizontal spandrel ledges (~8.0m) on Slab A!
    _add_curtain_wall_3d_mullions(
        mb,
        ca_e,
        ca_n,
        lobby_h,
        shaft_a_top,
        slab_a_len,
        slab_a_w,
        bearing_deg=bearing_deg,
        mullion_spacing_m=4.3,
        spandrel_step_m=8.0,
        mullion_mat="metal_silver_clad",
        spandrel_mat="station_body_grey",
        mullion_proj=0.22,
    )
    # Mid-height & upper mechanical refuge-floor dark louver reveals on Slab A
    for r_frac in (0.52 + rng.uniform(-0.02, 0.02), 0.86):
        z_refuge = lobby_h + (shaft_a_top - lobby_h) * r_frac
        mb.add_box(ca_e, ca_n, z_refuge, slab_a_len + 0.36, slab_a_w + 0.36, 2.8, "station_body_grey", bearing_deg=bearing_deg, uv_scale_m=3.0)
        mb.add_box(ca_e, ca_n, z_refuge + 2.8, slab_a_len + 0.62, slab_a_w + 0.62, 0.34, "metal_silver_clad", bearing_deg=bearing_deg)

    # Sloped/angled glass parapet crown atop Slab A with recessed inner roof deck & proud perimeter parapet ribs (`bj_92237740.jpg`!)
    hla = slab_a_len * 0.5
    hwa = slab_a_w * 0.5
    z_high = height
    z_low = height - 2.8
    # Recessed dark crown reveal collar just below parapet
    mb.add_box(ca_e, ca_n, shaft_a_top - 0.55, slab_a_len + 0.68, slab_a_w + 0.68, 0.50, "metal_silver_clad", bearing_deg=bearing_deg)
    r_bot = [
        _pt_local(ca_e, ca_n, fwd, right, -hla, +hwa, shaft_a_top),
        _pt_local(ca_e, ca_n, fwd, right, +hla, +hwa, shaft_a_top),
        _pt_local(ca_e, ca_n, fwd, right, +hla, -hwa, shaft_a_top),
        _pt_local(ca_e, ca_n, fwd, right, -hla, -hwa, shaft_a_top),
    ]
    r_top = [
        _pt_local(ca_e, ca_n, fwd, right, -hla, +hwa, z_high if step_sign > 0 else z_low),
        _pt_local(ca_e, ca_n, fwd, right, +hla, +hwa, z_low if step_sign > 0 else z_high),
        _pt_local(ca_e, ca_n, fwd, right, +hla, -hwa, z_low if step_sign > 0 else z_high),
        _pt_local(ca_e, ca_n, fwd, right, -hla, -hwa, z_high if step_sign > 0 else z_low),
    ]
    mb.add_loft([r_bot, r_top], main_glass_mat, closed_v=True, cap_start=False, cap_end=True, uv_scale_m=4.0)
    # 3D vertical mullion fins continuing up the sloped crown parapet + proud silver coping beam
    n_cu = max(3, int(round(slab_a_len / 4.3)))
    for i in range(n_cu + 1):
        t_u = i / n_cu
        u_c = -hla + slab_a_len * t_u
        zt_c = (z_high * (1.0 - t_u) + z_low * t_u) if step_sign > 0 else (z_low * (1.0 - t_u) + z_high * t_u)
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(ca_e, ca_n, fwd, right, u_c, sr * (hwa + 0.10))
            mb.add_box(pe, pn, shaft_a_top, 0.24, 0.24, max(0.8, zt_c - shaft_a_top), "metal_silver_clad", bearing_deg=bearing_deg)
    for side_r in (-hwa, +hwa):
        p0 = _pt_local(ca_e, ca_n, fwd, right, -hla - 0.18, side_r, (z_high if step_sign > 0 else z_low) + 0.22)
        p1 = _pt_local(ca_e, ca_n, fwd, right, +hla + 0.18, side_r, (z_low if step_sign > 0 else z_high) + 0.22)
        mb.add_quad(
            (p0[0], p0[1], p0[2] - 0.42),
            (p1[0], p1[1], p1[2] - 0.42),
            p1,
            p0,
            "bj_tower_gr_frame_white",
            flip=(side_r < 0),
        )

    # 3. Slab B: Offset stepped horizontal-sunshade-louver wing (`bj_tower_hans_louver`)
    slab_b_len = length * 0.60
    slab_b_w = width * 0.56
    u_b = +step_sign * (length * 0.18)
    r_b = -width * 0.14
    cb_e, cb_n = _pt_local_2d(cx, cy, fwd, right, u_b, r_b)
    slab_b_top = height - 8.2
    mb.add_box(
        cb_e,
        cb_n,
        lobby_h,
        slab_b_len,
        slab_b_w,
        slab_b_top - lobby_h,
        "bj_tower_hans_louver",
        bearing_deg=bearing_deg,
        top_material="concrete_medium",
        uv_scale_m=4.0,
    )
    # Crisp vertical shadow-fold mullion spine where Slab A and Slab B interlock
    fold_e, fold_n = _pt_local_2d(cx, cy, fwd, right, step_sign * (length * 0.16), r_a)
    mb.add_box(fold_e, fold_n, lobby_h, 0.85, 0.95, slab_b_top - lobby_h + 0.6, "metal_silver_clad", bearing_deg=bearing_deg)

    # Continuous 3D horizontal sunshade louver blades wrapping ALL faces of Slab B + outer corner overhang (`bj_92237740.jpg`!)
    # Gives genuine horizontal louver rib shadows across the entire stepped wing in both `--gray` and `--final`!
    louver_center_u = u_b + step_sign * 0.32
    le, ln = _pt_local_2d(cx, cy, fwd, right, louver_center_u, r_b)
    z_fin = lobby_h + 1.5
    while z_fin < slab_b_top - 0.5:
        mb.add_box(
            le,
            ln,
            z_fin,
            slab_b_len + 1.35,
            slab_b_w + 0.92,
            0.20,
            "metal_silver_clad",
            bearing_deg=bearing_deg,
            bottom=True,
        )
        z_fin += 1.75
    # Vertical louver support mullions along Slab B facades + recessed Slab B roof parapet cap
    n_bu = max(3, int(round(slab_b_len / 4.6)))
    for i in range(n_bu + 1):
        ub_m = -slab_b_len * 0.5 + (slab_b_len * i / n_bu)
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cb_e, cb_n, fwd, right, ub_m, sr * (slab_b_w * 0.5 + 0.16))
            mb.add_box(pe, pn, lobby_h, 0.22, 0.30, slab_b_top - lobby_h + 0.7, "station_body_grey", bearing_deg=bearing_deg)
    mb.add_box(cb_e, cb_n, slab_b_top, slab_b_len + 0.75, slab_b_w + 0.75, 0.85, "metal_silver_clad", bearing_deg=bearing_deg, top_material="concrete_dark")

    # 4. Setback rooftop mechanical penthouse & cooling screen
    mb.add_box(
        ca_e,
        ca_n,
        shaft_a_top - 1.0,
        slab_a_len * 0.46,
        slab_a_w * 0.48,
        4.6,
        "station_body_grey",
        bearing_deg=bearing_deg,
        top_material="concrete_dark",
    )


def _add_hans_mall_podium(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    display_depth: float = 0.0,
) -> None:
    """Build Han's Plaza 4-story blue-green glass commercial mall podium (`bj_130855485.jpg` & `bj_92237740.jpg` lower-left).
    Includes:
    - Ground-floor recessed dark retail storefronts + overhanging white entrance rain canopy
    - 3 upper teal curtain-wall commercial levels (`bj_podium_mall_teal`) with crisp projecting white horizontal spandrel beams
    - Iconic white semicircular/parabolic arched glass entrance pavilion (`bj_92237740.jpg` lower-left!)
    - Rooftop concrete mechanical cube (`bj_130855485.jpg` upper corner) + dark hexagonal brand emblem accent!
    """
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    gf_h = 5.0
    # Ground-floor dark recessed retail base
    # The station-facing and street-facing shop windows need actual depth.
    base = _pt_local_2d(cx, cy, fwd, right, display_depth*.5, -display_depth*.5)
    mb.add_box(*base, 0.0, length - 1.2 - display_depth, width - 1.2 - display_depth, gf_h,
               "window_dark_glass", bearing_deg=bearing_deg, uv_scale_m=4.0)
    # Ground-floor dark charcoal structural retail pilasters
    n_p = max(4, int(round(length / 9.5)))
    for i in range(n_p + 1):
        u = -length * 0.47 + (length * 0.94 * i / n_p)
        for side in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, u, side * (width * 0.5 - 0.55))
            mb.add_box(pe, pn, 0.0, 0.85, 0.85, gf_h, "portal_metal_dark", bearing_deg=bearing_deg)

    # Continuous projecting white ground-floor cantilevered rain canopy (`bj_130855485.jpg`)
    mb.add_box(
        cx,
        cy,
        gf_h - 0.35,
        length + 2.8,
        width + 2.8,
        0.52,
        "bj_tower_gr_frame_white",
        bearing_deg=bearing_deg,
        top_material="metal_silver_clad",
        bottom=True,
    )

    # Main 3-story upper blue-green teal glass mall body (`Z = 5.15 .. height`)
    upper_h = height - (gf_h + 0.15)
    mb.add_box(
        cx,
        cy,
        gf_h + 0.15,
        length,
        width,
        upper_h,
        "bj_podium_mall_teal",
        bearing_deg=bearing_deg,
        top_material="concrete_medium",
        uv_scale_m=4.0,
    )

    # 3 crisp projecting white horizontal spandrel ribbon beams + roof parapet coping + 3D vertical mullions (`bj_130855485.jpg`)
    for z_frac in (0.33, 0.66, 0.985):
        zb = gf_h + 0.15 + upper_h * z_frac
        mb.add_box(
            cx,
            cy,
            zb - 0.24,
            length + 0.55,
            width + 0.55,
            0.46,
            "bj_tower_gr_frame_white",
            bearing_deg=bearing_deg,
        )
    n_mm = max(5, int(round(length / 4.8)))
    for i in range(n_mm + 1):
        um = -length * 0.5 + (length * i / n_mm)
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, um, sr * (width * 0.5 + 0.08))
            mb.add_box(pe, pn, gf_h + 0.15, 0.18, 0.20, upper_h, "metal_silver_clad", bearing_deg=bearing_deg)

    # Iconic projecting arched glass entrance canopy pavilion on SW/NW-SW facade (`bj_92237740.jpg` lower-left!)
    # Positioned toward the NW-SW front (`u = -length*0.18, r = +width*0.5 + 3.2`) facing Rongjing East St & View A/A-near
    pav_u = -length * 0.18
    pav_r = width * 0.5 + 2.8
    pe, pn = _pt_local_2d(cx, cy, fwd, right, pav_u, pav_r)
    pav_w = 13.6  # span along mall facade
    pav_d = 6.2   # projection outward
    pav_h = 10.4
    mb.add_box(pe, pn, 0.0, pav_w, pav_d, pav_h, "bj_podium_mall_teal", bearing_deg=bearing_deg, top_material="canopy_glass_sky", uv_scale_m=3.5)

    # Smooth 3D bright-white semicircular entrance arch rib fronting the glass atrium (`bj_92237740.jpg`!)
    arch_r = 5.4
    arch_r_outer = pav_r + pav_d * 0.5 + 0.28
    arch_segs = 16
    arch_th_u = 0.68  # thickness of white arch band
    arch_depth = 0.75
    for k in range(arch_segs):
        a0 = math.pi * k / arch_segs
        a1 = math.pi * (k + 1) / arch_segs
        # From right (+u) over top to left (-u) on the +right face
        u0_in, z0_in = math.cos(a0) * (arch_r - arch_th_u), math.sin(a0) * (arch_r - arch_th_u)
        u0_out, z0_out = math.cos(a0) * arch_r, math.sin(a0) * arch_r
        u1_in, z1_in = math.cos(a1) * (arch_r - arch_th_u), math.sin(a1) * (arch_r - arch_th_u)
        u1_out, z1_out = math.cos(a1) * arch_r, math.sin(a1) * arch_r

        ring0 = [
            _pt_local(cx, cy, fwd, right, pav_u + u0_out, arch_r_outer, 0.15 + z0_out),
            _pt_local(cx, cy, fwd, right, pav_u + u0_in, arch_r_outer, 0.15 + z0_in),
            _pt_local(cx, cy, fwd, right, pav_u + u0_in, arch_r_outer - arch_depth, 0.15 + z0_in),
            _pt_local(cx, cy, fwd, right, pav_u + u0_out, arch_r_outer - arch_depth, 0.15 + z0_out),
        ]
        ring1 = [
            _pt_local(cx, cy, fwd, right, pav_u + u1_out, arch_r_outer, 0.15 + z1_out),
            _pt_local(cx, cy, fwd, right, pav_u + u1_in, arch_r_outer, 0.15 + z1_in),
            _pt_local(cx, cy, fwd, right, pav_u + u1_in, arch_r_outer - arch_depth, 0.15 + z1_in),
            _pt_local(cx, cy, fwd, right, pav_u + u1_out, arch_r_outer - arch_depth, 0.15 + z1_out),
        ]
        mb.add_loft([ring0, ring1], "bj_tower_gr_frame_white", closed_v=True, cap_start=(k == 0), cap_end=(k == arch_segs - 1), uv_scale_m=2.0)

    # Central vertical mullion spine inside arched glass entrance (`bj_92237740.jpg`)
    am_e, am_n = _pt_local_2d(cx, cy, fwd, right, pav_u, arch_r_outer - 0.15)
    mb.add_box(am_e, am_n, 0.15, 0.36, 0.36, arch_r - 0.3, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)

    # Concrete rooftop mechanical elevator box on NW-SW corner (`bj_130855485.jpg`!)
    me_e, me_n = _pt_local_2d(cx, cy, fwd, right, -length * 0.26, width * 0.20)
    mb.add_box(
        me_e,
        me_n,
        height,
        13.5,
        11.2,
        5.2,
        "concrete_light",
        bearing_deg=bearing_deg,
        top_material="concrete_medium",
        uv_scale_m=3.0,
    )
    # Dark 3D hexagonal brand emblem accent on upper mall corner (`bj_130855485.jpg`)
    hx_e, hx_n = _pt_local_2d(cx, cy, fwd, right, -length * 0.42, width * 0.5 + 0.35)
    mb.add_cylinder(hx_e, hx_n, height - 5.2, 1.85, 1.85, 0.85, "portal_metal_dark", segments=6)


def _add_gr_plaza_tower(
    mb: MeshBuilder,
    obj_id: str,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    r13: bool = False,
) -> None:
    """Build a GR Plaza (`国锐广场`) dark-glass skyscraper framed by bold silver-white vertical perimeter mega-columns
    and a stepped white portal crown (`bj_92237742.jpg`, `bj_95589802.jpg`, `bj_130855485.jpg`)."""
    _ = _obj_rng(obj_id)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    base_h = 7.2
    crown_h = 9.0
    shaft_top = height - crown_h

    # 1. Ground lobby base
    mb.add_box(cx, cy, 0.0, length + 1.2, width + 1.2, base_h, "portal_metal_dark", bearing_deg=bearing_deg, uv_scale_m=3.5)
    mb.add_box(cx, cy, base_h - 0.5, length + 1.8, width + 1.8, 0.55, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)

    # 2. Deep blue-charcoal curtain-wall shaft (`bj_tower_gr_darkglass`)
    if r13:
        from .a1_r13_skyline import add_shaft
        add_shaft(mb, obj_id, cx, cy, length, width, base_h, shaft_top, bearing_deg)
    else:
        mb.add_box(
            cx,
            cy,
            base_h,
            length,
            width,
            shaft_top - base_h,
            "bj_tower_gr_darkglass",
            bearing_deg=bearing_deg,
            top_material="concrete_dark",
            uv_scale_m=4.0,
        )

    # Recessed dark refuge/mechanical horizontal reveals at 1/3 and 2/3 height (`bj_95589802.jpg` right!)
    for frac in (0.36, 0.70):
        zr = base_h + (shaft_top - base_h) * frac
        mb.add_box(cx, cy, zr, length + 0.25, width + 0.25, 2.8, "portal_metal_dark", bearing_deg=bearing_deg)
        mb.add_box(cx, cy, zr + 2.8, length + 0.55, width + 0.55, 0.45, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)

    # 3. Bold bright silver-white vertical perimeter mega-columns (4 corner piers + 2 intermediate mega-piers per face = 3 tall bays!)
    col_t = 1.65
    for su in (-1.0, 1.0):
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, su * (length * 0.5 - 0.35), sr * (width * 0.5 - 0.35))
            mb.add_box(pe, pn, 0.0, col_t + 0.35, col_t + 0.35, height, "bj_tower_gr_frame_white", bearing_deg=bearing_deg, uv_scale_m=3.0)

    # 2 intermediate white vertical mega-columns dividing each long & short facade into 3 crisp vertical bays (`bj_92237742.jpg`!)
    for frac in (-0.175, +0.175):
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, length * frac, sr * (width * 0.5 - 0.10))
            mb.add_box(pe, pn, base_h, 1.25, 1.15, height - base_h, "bj_tower_gr_frame_white", bearing_deg=bearing_deg, uv_scale_m=3.0)
        for su in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, su * (length * 0.5 - 0.10), width * frac)
            mb.add_box(pe, pn, base_h, 1.15, 1.25, height - base_h, "bj_tower_gr_frame_white", bearing_deg=bearing_deg, uv_scale_m=3.0)

    # 3.5 Fine 3D sub-mullions & 3-floor horizontal transoms inside GR Plaza's dark-glass bays so clay & daylight views show rich glazing scale
    _add_curtain_wall_3d_mullions(
        mb,
        cx,
        cy,
        base_h,
        shaft_top,
        length,
        width,
        bearing_deg=bearing_deg,
        mullion_spacing_m=4.0,
        spandrel_step_m=10.5,
        mullion_mat="metal_silver_clad",
        spandrel_mat="portal_metal_dark",
        mullion_proj=0.16,
    )

    # 4. Stepped white portal crown frame & recessed top dark-glass lantern (`GR PLAZA` crown!)
    mb.add_box(cx, cy, shaft_top - 0.6, length + 0.9, width + 0.9, 1.35, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)
    mb.add_box(
        cx,
        cy,
        shaft_top + 0.75,
        length - 2.4,
        width - 2.4,
        crown_h - 1.5,
        "bj_tower_gr_darkglass",
        bearing_deg=bearing_deg,
        top_material="concrete_dark",
        uv_scale_m=4.0,
    )
    # Top white perimeter crown ring beam
    for sr in (-1.0, 1.0):
        be, bn = _pt_local_2d(cx, cy, fwd, right, 0.0, sr * (width * 0.5 - 0.25))
        mb.add_box(be, bn, height - 1.45, length + 1.0, 1.45, 1.45, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)
    for su in (-1.0, 1.0):
        be, bn = _pt_local_2d(cx, cy, fwd, right, su * (length * 0.5 - 0.25), 0.0)
        mb.add_box(be, bn, height - 1.45, 1.45, width + 1.0, 1.45, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)


def _add_nw_grid_terracotta_building(
    mb: MeshBuilder,
    obj_id: str,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    atrium_corner_u: float = 1.0,
) -> None:
    """Build the iconic NW Intersection Hero #1 (`bj_92237741.jpg` left & `yizhuang_B_320326829434033.jpg` left):
    ~18-story (`66–68m`) grey recessed-grid office tower (`bj_tower_grid_grey`) sitting on a 4-story (`17.2m`)
    warm terracotta-brown commercial podium (`bj_podium_terracotta_brown`) with a projecting blue-green glass corner atrium!"""
    _ = _obj_rng(obj_id)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    podium_h = 17.2
    pod_l = length + 4.8
    pod_w = width + 4.4

    # 1. 4-story warm terracotta-brown stone commercial podium (`bj_podium_terracotta_brown`)
    mb.add_box(cx, cy, 0.0, pod_l - 1.0, pod_w - 1.0, 4.6, "window_dark_glass", bearing_deg=bearing_deg, uv_scale_m=3.5)
    mb.add_box(
        cx,
        cy,
        4.6,
        pod_l,
        pod_w,
        podium_h - 4.6,
        "bj_podium_terracotta_brown",
        bearing_deg=bearing_deg,
        top_material="concrete_medium",
        uv_scale_m=2.0,
    )
    # Terracotta ground colonnade piers + crisp light-stone fascia band (`BANK OF CHINA` style frieze!)
    n_p = 7
    for i in range(n_p + 1):
        u = -pod_l * 0.48 + (pod_l * 0.96 * i / n_p)
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, u, sr * (pod_w * 0.5 - 0.5))
            mb.add_box(pe, pn, 0.0, 1.15, 1.15, 4.6, "bj_podium_terracotta_brown", bearing_deg=bearing_deg, uv_scale_m=2.0)
    mb.add_box(cx, cy, 12.6, pod_l + 0.5, pod_w + 0.5, 1.15, "office_facade_light", bearing_deg=bearing_deg)
    mb.add_box(cx, cy, podium_h - 0.55, pod_l + 0.7, pod_w + 0.7, 0.65, "office_facade_light", bearing_deg=bearing_deg)

    # Projecting 4-story blue-green glass corner atrium facing Rongjing East St (`+right` side, `bj_92237741` & `yizhuang_B_*`!)
    at_u = atrium_corner_u * (pod_l * 0.30)
    at_r = pod_w * 0.5 - 3.6
    ae, an = _pt_local_2d(cx, cy, fwd, right, at_u, at_r)
    mb.add_box(
        ae,
        an,
        0.0,
        18.0,
        11.2,
        podium_h - 0.8,
        "bj_podium_mall_teal",
        bearing_deg=bearing_deg,
        top_material="metal_silver_clad",
        uv_scale_m=3.8,
    )
    mb.add_box(ae, an, podium_h - 1.15, 18.8, 12.0, 0.65, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)

    # 2. 18-story grey recessed-grid office tower shaft (`bj_tower_grid_grey`)
    shaft_h = height - podium_h
    mb.add_box(
        cx,
        cy,
        podium_h,
        length,
        width,
        shaft_h,
        "bj_tower_grid_grey",
        bearing_deg=bearing_deg,
        top_material="concrete_dark",
        uv_scale_m=4.0,
    )

    # 3D projecting grey structural grid piers & notched crenellated roofline (`bj_92237741.jpg`!)
    n_bays_u = 7
    n_bays_r = 4
    for i in range(n_bays_u + 1):
        u = -length * 0.5 + (length * i / n_bays_u)
        pw = 1.45 if i in (0, n_bays_u) else 0.72
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, u, sr * (width * 0.5 - 0.12))
            mb.add_box(pe, pn, podium_h, pw, 0.68, shaft_h + 1.05, "office_facade_light", bearing_deg=bearing_deg)
    for j in range(1, n_bays_r):
        r_pos = -width * 0.5 + (width * j / n_bays_r)
        for su in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, su * (length * 0.5 - 0.12), r_pos)
            mb.add_box(pe, pn, podium_h, 0.68, 0.72, shaft_h + 1.05, "office_facade_light", bearing_deg=bearing_deg)

    # Horizontal structural belt courses every 3 floors (~12m) + crown parapet
    z_belt = podium_h + 12.0
    while z_belt < height - 2.0:
        mb.add_box(cx, cy, z_belt, length + 0.55, width + 0.55, 0.52, "office_facade_light", bearing_deg=bearing_deg)
        z_belt += 12.0
    mb.add_box(cx, cy, height - 0.55, length + 0.65, width + 0.65, 0.75, "office_facade_light", bearing_deg=bearing_deg)

    # Setback rooftop mechanical penthouse
    mb.add_box(cx, cy, height + 0.2, length * 0.48, width * 0.46, 3.4, "concrete_medium", bearing_deg=bearing_deg, top_material="concrete_dark")


def _add_nw_yfin_chamfered_tower(
    mb: MeshBuilder,
    obj_id: str,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
) -> None:
    """Build the iconic NW Intersection Hero #2 (`bj_92237741.jpg` right!):
    ~22-story (`80–84m`) chamfered blue-grey glass curtain-wall tower with crisp bright-white vertical fins
    that bifurcate into graceful Y-shaped / diamond-crown ribs at the top 15m!"""
    _ = _obj_rng(obj_id)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    hl = length * 0.5
    hw = width * 0.5
    ch = 3.4  # 45-degree chamfered glass corners (`bj_92237741.jpg` right!)

    # Octagonal chamfered footprint in ENU XY
    poly_xy: list[Vec2] = [
        _pt_local_2d(cx, cy, fwd, right, -hl + ch, +hw),
        _pt_local_2d(cx, cy, fwd, right, +hl - ch, +hw),
        _pt_local_2d(cx, cy, fwd, right, +hl, +hw - ch),
        _pt_local_2d(cx, cy, fwd, right, +hl, -hw + ch),
        _pt_local_2d(cx, cy, fwd, right, +hl - ch, -hw),
        _pt_local_2d(cx, cy, fwd, right, -hl + ch, -hw),
        _pt_local_2d(cx, cy, fwd, right, -hl, -hw + ch),
        _pt_local_2d(cx, cy, fwd, right, -hl, +hw - ch),
    ]

    base_h = 6.4
    mb.add_extruded_polygon(poly_xy, 0.0, base_h, "station_body_grey", top_material="concrete_medium", uv_scale_m=3.5)
    # Deep architectural slate-blue curtain wall (`bj_tower_hans_bluegrey_deep`) so the crisp silver-white vertical fins & Y-crown ribs pop!
    mb.add_extruded_polygon(poly_xy, base_h, height, "bj_tower_hans_bluegrey_deep", top_material="concrete_dark", uv_scale_m=4.0)

    # Crisp white vertical facade fins rising to `z_fork = height - 15.0`, then bifurcating into Y-shaped crown ribs up to `height + 2.2`!
    z_fork = height - 15.0
    z_crest = height + 2.2

    def _add_y_rib_wall(n_fins: int, span_half: float, normal_offset: float, along_fwd: bool, sign_out: float) -> None:
        usable = span_half - ch - 1.2
        if usable <= 1.0 or n_fins < 2:
            return
        spacing = (2.0 * usable) / (n_fins - 1)
        for i in range(n_fins):
            pos = -usable + i * spacing
            if along_fwd:
                fe, fn = _pt_local_2d(cx, cy, fwd, right, pos, sign_out * normal_offset)
                mb.add_box(fe, fn, base_h, 0.56, 0.94, z_fork - base_h, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)
            else:
                fe, fn = _pt_local_2d(cx, cy, fwd, right, sign_out * normal_offset, pos)
                mb.add_box(fe, fn, base_h, 0.94, 0.56, z_fork - base_h, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)

            # Bifurcating left & right Y-crown branches (`z_fork -> z_crest`)
            spread = spacing * 0.52
            hw_b = 0.25
            hd_b = 0.50
            for branch_dir in (-1.0, 1.0):
                p_end = max(-usable - 1.2, min(usable + 1.2, pos + branch_dir * spread))
                if along_fwd:
                    r0 = [
                        _pt_local(cx, cy, fwd, right, pos - hw_b, sign_out * (normal_offset + hd_b), z_fork),
                        _pt_local(cx, cy, fwd, right, pos + hw_b, sign_out * (normal_offset + hd_b), z_fork),
                        _pt_local(cx, cy, fwd, right, pos + hw_b, sign_out * (normal_offset - hd_b), z_fork),
                        _pt_local(cx, cy, fwd, right, pos - hw_b, sign_out * (normal_offset - hd_b), z_fork),
                    ]
                    r1 = [
                        _pt_local(cx, cy, fwd, right, p_end - hw_b, sign_out * (normal_offset + hd_b), z_crest),
                        _pt_local(cx, cy, fwd, right, p_end + hw_b, sign_out * (normal_offset + hd_b), z_crest),
                        _pt_local(cx, cy, fwd, right, p_end + hw_b, sign_out * (normal_offset - hd_b), z_crest),
                        _pt_local(cx, cy, fwd, right, p_end - hw_b, sign_out * (normal_offset - hd_b), z_crest),
                    ]
                else:
                    r0 = [
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset + hd_b), pos - hw_b, z_fork),
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset - hd_b), pos - hw_b, z_fork),
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset - hd_b), pos + hw_b, z_fork),
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset + hd_b), pos + hw_b, z_fork),
                    ]
                    r1 = [
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset + hd_b), p_end - hw_b, z_crest),
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset - hd_b), p_end - hw_b, z_crest),
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset - hd_b), p_end + hw_b, z_crest),
                        _pt_local(cx, cy, fwd, right, sign_out * (normal_offset + hd_b), p_end + hw_b, z_crest),
                    ]
                if sign_out < 0:
                    r0 = list(reversed(r0))
                    r1 = list(reversed(r1))
                mb.add_loft([r0, r1], "bj_tower_gr_frame_white", closed_v=True, cap_start=False, cap_end=True, uv_scale_m=2.0)

    _add_y_rib_wall(n_fins=8, span_half=hl, normal_offset=hw + 0.12, along_fwd=True, sign_out=+1.0)
    _add_y_rib_wall(n_fins=8, span_half=hl, normal_offset=hw + 0.12, along_fwd=True, sign_out=-1.0)
    _add_y_rib_wall(n_fins=6, span_half=hw, normal_offset=hl + 0.12, along_fwd=False, sign_out=+1.0)
    _add_y_rib_wall(n_fins=6, span_half=hw, normal_offset=hl + 0.12, along_fwd=False, sign_out=-1.0)

    # Setback rooftop mechanical core
    mb.add_box(cx, cy, height, length * 0.44, width * 0.44, 3.2, "station_body_grey", bearing_deg=bearing_deg, top_material="concrete_dark")


def _add_etown_office(
    mb: MeshBuilder,
    obj_id: str,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    facade_mat: str = "bj_curtain_wall_blue",
    trim_mat: str = "office_facade_light",
    podium_h: float = 5.6,
) -> None:
    """Build an articulated mid-rise Beijing E-Town R&D / tech-park office building with deterministic
    per-ID variation in podium setback, entrance canopy, vertical fins vs ribbon windows, and mechanical penthouse."""
    rng = _obj_rng(obj_id)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    # 1. Ground-floor commercial/lobby podium + projecting entrance marquee
    pod_l = length + rng.uniform(2.0, 3.6)
    pod_w = width + rng.uniform(1.8, 3.2)
    mb.add_box(cx, cy, 0.0, pod_l - 0.8, pod_w - 0.8, podium_h - 0.4, "window_dark_glass", bearing_deg=bearing_deg)
    mb.add_box(cx, cy, podium_h - 0.55, pod_l + 0.5, pod_w + 0.5, 0.65, trim_mat, bearing_deg=bearing_deg, top_material="concrete_medium")

    canopy_side = 1.0 if rng.random() < 0.65 else -1.0
    ce, cn = _pt_local_2d(cx, cy, fwd, right, rng.uniform(-4.0, 4.0), canopy_side * (pod_w * 0.5 + 1.5))
    mb.add_box(ce, cn, 4.0, min(14.0, length * 0.34), 3.0, 0.38, "bj_tower_gr_frame_white", bearing_deg=bearing_deg, bottom=True)

    fin_spacing_m = rng.choice([6.8, 7.6, 8.6])
    n_cols = max(3, int(round(length / fin_spacing_m)))
    for i in range(n_cols + 1):
        u = -pod_l * 0.48 + (pod_l * 0.96 * i / n_cols)
        for side in (-1.0, 1.0):
            pe = cx + fwd[0] * u + right[0] * (side * (pod_w * 0.5 - 0.25))
            pn = cy + fwd[1] * u + right[1] * (side * (pod_w * 0.5 - 0.25))
            mb.add_box(pe, pn, 0.0, 0.75, 0.75, podium_h - 0.50, trim_mat, bearing_deg=bearing_deg)

    # 2. Main articulated shaft + optional stepped secondary wing for silhouette variety
    shaft_h = max(8.0, height - podium_h)
    mb.add_box(cx, cy, podium_h, length, width, shaft_h, facade_mat, bearing_deg=bearing_deg, top_material="concrete_medium", uv_scale_m=4.0)

    if height >= 36.0 and rng.random() < 0.65:
        wing_sign = 1.0 if rng.random() < 0.5 else -1.0
        we, wn = _pt_local_2d(cx, cy, fwd, right, wing_sign * length * 0.24, -wing_sign * 1.4)
        mb.add_box(
            we,
            wn,
            podium_h,
            length * 0.50,
            width * 0.92,
            shaft_h + rng.uniform(3.2, 5.4),
            facade_mat,
            bearing_deg=bearing_deg,
            top_material="concrete_dark",
            uv_scale_m=4.0,
        )

    # 3. Horizontal spandrel ledges + reflective window bands
    floors_step_m = 4.2
    z = podium_h + floors_step_m
    while z < height - 1.2:
        mb.add_box(cx, cy, z - 2.35, length + 0.16, width + 0.16, 1.85, "bj_office_window_glass", bearing_deg=bearing_deg)
        mb.add_box(cx, cy, z - 0.45, length + 0.62, width + 0.62, 0.46, trim_mat, bearing_deg=bearing_deg)
        z += floors_step_m

    # 4. Corner vertical cladding piers & intermediate facade fins
    for i in range(n_cols + 1):
        u = -length * 0.5 + (length * i / n_cols)
        is_corner = i in (0, n_cols)
        fin_l = 1.65 if is_corner else 0.48
        fe = cx + fwd[0] * u
        fn = cy + fwd[1] * u
        if is_corner:
            for side in (-1.0, 1.0):
                pe = fe + right[0] * (side * (width * 0.5 - 0.55))
                pn = fn + right[1] * (side * (width * 0.5 - 0.55))
                mb.add_box(pe, pn, podium_h, fin_l, 1.85, shaft_h + 0.4, trim_mat, bearing_deg=bearing_deg)
            n_end = max(2, int(round(width / fin_spacing_m)))
            for j in range(1, n_end):
                v = -width * 0.5 + (width * j / n_end)
                ee = fe + right[0] * v
                en = fn + right[1] * v
                mb.add_box(ee, en, podium_h, 0.55, 0.48, shaft_h + 0.4, trim_mat, bearing_deg=bearing_deg)
        else:
            mb.add_box(fe, fn, podium_h, fin_l, width + 0.48, shaft_h + 0.4, trim_mat, bearing_deg=bearing_deg)

    # 5. Crown parapet & offset mechanical penthouse
    mb.add_box(cx, cy, height, length + 0.85, width + 0.85, 1.15, trim_mat, bearing_deg=bearing_deg, top_material="concrete_dark")
    pe_off, pn_off = _pt_local_2d(cx, cy, fwd, right, rng.uniform(-3.0, 3.0), rng.uniform(-1.5, 1.5))
    mb.add_box(
        pe_off,
        pn_off,
        height + 1.15,
        length * rng.uniform(0.38, 0.54),
        width * rng.uniform(0.40, 0.52),
        rng.uniform(2.6, 3.8),
        "concrete_medium",
        bearing_deg=bearing_deg,
        top_material="concrete_dark",
    )


def _add_far_continuation_block(
    mb: MeshBuilder,
    obj_id: str,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    facade_mat: str,
    trim_mat: str,
) -> None:
    """Low-cost simplified distant street-block continuation (`beijing.md` §3 BJ-02 #3: '远端用简模续接下一街段')."""
    rng = _obj_rng(obj_id)
    pod_h = 5.4
    mb.add_box(cx, cy, 0.0, length + 2.0, width + 1.6, pod_h, trim_mat, bearing_deg=bearing_deg, uv_scale_m=4.0)
    mb.add_box(cx, cy, pod_h, length, width, height - pod_h, facade_mat, bearing_deg=bearing_deg, top_material="concrete_medium", uv_scale_m=4.0)
    mb.add_box(cx, cy, height, length + 0.6, width + 0.6, 1.0, trim_mat, bearing_deg=bearing_deg)
    mb.add_box(
        cx,
        cy,
        height + 1.0,
        length * rng.uniform(0.36, 0.48),
        width * 0.44,
        2.6,
        "concrete_medium",
        bearing_deg=bearing_deg,
    )


def _add_se_ronghua_corner_complex(
    mb: MeshBuilder,
    obj_id: str,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
) -> None:
    """Build the SE Ronghua x Rongjing intersection corner complex (framing View B right foreground, `yizhuang_B_320326829434033.jpg`):
    - 4-story (`16.4m`) commercial retail podium with deeply recessed ground-floor storefront bays, rhythmic light stone/metal
      colonnade piers, corner-wrapping cantilevered glass/white entrance marquee facing NW (`-right`) & SW (`-fwd`),
      and 3 upper teal-glass levels accented by projecting white horizontal spandrel beams & 3D vertical mullions.
    - Setback sleek interlocking blue-grey curtain-wall & 3D horizontal-louver office tower rising to `height`."""
    _ = _obj_rng(obj_id)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    gf_h = 5.1
    pod_h = 16.4
    pod_l = length + 3.6
    pod_w = width + 3.2

    # 1. Deeply recessed ground-floor dark retail glazing core (`1.15m` setback behind colonnade piers!)
    mb.add_box(cx, cy, 0.0, pod_l - 2.3, pod_w - 2.3, gf_h, "window_dark_glass", bearing_deg=bearing_deg, uv_scale_m=3.5)
    # Ground-floor granite knee-wall stallrisers (`z = 0..0.55m`) between piers + intermediate silver storefront mullions
    n_u = 8
    for i in range(n_u + 1):
        u = -pod_l * 0.48 + (pod_l * 0.96 * i / n_u)
        for sr in (-1.0, 1.0):
            # Bold colonnade structural pier (`office_facade_light` with bright cap)
            pe, pn = _pt_local_2d(cx, cy, fwd, right, u, sr * (pod_w * 0.5 - 0.52))
            mb.add_box(pe, pn, 0.0, 0.96, 1.04, gf_h, "office_facade_light", bearing_deg=bearing_deg)
            if i < n_u:
                u_mid = u + (pod_l * 0.96 / n_u) * 0.5
                me, mn = _pt_local_2d(cx, cy, fwd, right, u_mid, sr * (pod_w * 0.5 - 1.10))
                mb.add_box(me, mn, 0.0, (pod_l * 0.96 / n_u) - 0.9, 0.35, 0.48, "curb_granite", bearing_deg=bearing_deg)
                mb.add_box(me, mn, 0.48, 0.18, 0.24, gf_h - 0.48, "metal_silver_clad", bearing_deg=bearing_deg)
                # Horizontal storefront transom bar at `z = 3.45m`
                mb.add_box(me, mn, 3.45, (pod_l * 0.96 / n_u) - 0.9, 0.26, 0.20, "metal_silver_clad", bearing_deg=bearing_deg)

    n_r = 5
    for j in range(1, n_r):
        r_pos = -pod_w * 0.48 + (pod_w * 0.96 * j / n_r)
        for su in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, su * (pod_l * 0.5 - 0.52), r_pos)
            mb.add_box(pe, pn, 0.0, 1.04, 0.96, gf_h, "office_facade_light", bearing_deg=bearing_deg)

    # Projecting cantilevered white-and-glass entrance canopy along NW (`-right`, facing Rongjing sidewalk!) & SW (`-fwd`) corner
    can_nw_e, can_nw_n = _pt_local_2d(cx, cy, fwd, right, -pod_l * 0.08, -(pod_w * 0.5 + 1.55))
    mb.add_box(can_nw_e, can_nw_n, gf_h - 0.45, pod_l * 0.76, 3.2, 0.38, "bj_tower_gr_frame_white", bearing_deg=bearing_deg, top_material="canopy_glass_sky", bottom=True)
    can_sw_e, can_sw_n = _pt_local_2d(cx, cy, fwd, right, -(pod_l * 0.5 + 1.45), -pod_w * 0.12)
    mb.add_box(can_sw_e, can_sw_n, gf_h - 0.45, 3.0, pod_w * 0.68, 0.38, "bj_tower_gr_frame_white", bearing_deg=bearing_deg, top_material="canopy_glass_sky", bottom=True)

    # Continuous ground-floor fascia cornice
    mb.add_box(cx, cy, gf_h - 0.15, pod_l + 0.7, pod_w + 0.7, 0.52, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)

    # 2. Upper 3-story commercial podium (`Z = 5.4 .. 16.4m`) with crisp 3D horizontal spandrel beams & vertical mullions
    up_z0 = gf_h + 0.32
    up_h = pod_h - up_z0
    mb.add_box(cx, cy, up_z0, pod_l, pod_w, up_h, "bj_podium_mall_teal", bearing_deg=bearing_deg, top_material="concrete_medium", uv_scale_m=4.0)
    for z_frac in (0.33, 0.66, 0.98):
        zb = up_z0 + up_h * z_frac
        mb.add_box(cx, cy, zb - 0.24, pod_l + 0.65, pod_w + 0.65, 0.46, "bj_tower_gr_frame_white", bearing_deg=bearing_deg)
    for i in range(n_u * 2 + 1):
        um = -pod_l * 0.49 + (pod_l * 0.98 * i / (n_u * 2))
        for sr in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, um, sr * (pod_w * 0.5 + 0.10))
            mb.add_box(pe, pn, up_z0, 0.20, 0.22, up_h, "metal_silver_clad", bearing_deg=bearing_deg)
    for j in range(1, n_r * 2):
        rm = -pod_w * 0.49 + (pod_w * 0.98 * j / (n_r * 2))
        for su in (-1.0, 1.0):
            pe, pn = _pt_local_2d(cx, cy, fwd, right, su * (pod_l * 0.5 + 0.10), rm)
            mb.add_box(pe, pn, up_z0, 0.22, 0.20, up_h, "metal_silver_clad", bearing_deg=bearing_deg)

    # 3. Setback sleek interlocking blue-grey glass & 3D horizontal-louver office tower shaft (`Z = 16.4 .. height`)
    tw_e, tw_n = _pt_local_2d(cx, cy, fwd, right, 2.0, 1.2)
    shaft_h = height - pod_h
    mb.add_box(tw_e, tw_n, pod_h, length * 0.62, width * 0.82, shaft_h, "bj_tower_hans_bluegrey", bearing_deg=bearing_deg, top_material="concrete_dark", uv_scale_m=4.0)
    _add_curtain_wall_3d_mullions(
        mb,
        tw_e,
        tw_n,
        pod_h,
        height,
        length * 0.62,
        width * 0.82,
        bearing_deg=bearing_deg,
        mullion_spacing_m=4.0,
        spandrel_step_m=8.0,
    )
    # Stepped SW corner horizontal-louver wing facing Camera B (`yizhuang_B_320326829434033.jpg` right!)
    lw_e, lw_n = _pt_local_2d(cx, cy, fwd, right, -length * 0.20, -1.0)
    lw_len, lw_w = length * 0.54, width * 0.78
    lw_top = height - 4.5
    mb.add_box(lw_e, lw_n, pod_h, lw_len, lw_w, lw_top - pod_h, "bj_tower_hans_louver", bearing_deg=bearing_deg, top_material="concrete_medium", uv_scale_m=4.0)
    zf = pod_h + 1.4
    while zf < lw_top - 0.4:
        mb.add_box(lw_e, lw_n, zf, lw_len + 0.85, lw_w + 0.85, 0.20, "metal_silver_clad", bearing_deg=bearing_deg, bottom=True)
        zf += 1.65
    mb.add_box(tw_e, tw_n, height, length * 0.62 + 0.7, width * 0.82 + 0.7, 0.9, "metal_silver_clad", bearing_deg=bearing_deg, top_material="concrete_dark")


def build_etown_buildings_mesh(cfg: dict[str, Any], ir_dir: Path) -> CustomMeshSpec:
    """Build photo-grounded Beijing Yizhuang skyscrapers, commercial podiums, intersection heroes & E-Town blocks."""
    _ = cfg
    mb = MeshBuilder("beijing_etown_buildings")

    rj_origin = (-43.9, -17.3)
    rj_brg = 58.3

    def pt_rj(s_along: float, r_right: float) -> tuple[float, float]:
        return _line_point(rj_origin, rj_brg, s_along, r_right)

    # =========================================================================
    # 1. HAN'S PLAZA (`大族广场`) 4-STORY TEAL COMMERCIAL PODIUM & INTERLOCKING TWIN-SLAB TOWERS
    # Positioned cleanly East of Hongda Middle Rd (`rj_s >= 214m`) so they soar dramatically behind
    # the red-louvered station & viaduct in Views A, A-near, B, and C (`bj_92237740.jpg` & `bj_130855485.jpg`)!
    # =========================================================================
    r06 = bool(cfg.get("a1_street_r06"))
    r05 = bool(cfg.get("a1_street_r05")) or r06
    if r05:
        # P04b: the low mall sits beyond the SW end of the compound. Local offsets
        # are provisional; do not infer a measured footprint from a panorama.
        from .station_viaduct import _add_3d_channel_text
        if cfg.get("a1_street_r07"):
            from .a1_r07_mall import add_a1_r07_mall
            add_a1_r07_mall(mb, pt_rj, rj_brg, r09=bool(cfg.get("a1_street_r09")),r10=bool(cfg.get("a1_street_r10")))
            _add_3d_channel_text(mb, *pt_rj(83.3,40.46), 17.66, 328.3, "大族广场", 8.7, 1.51, .18, "white_plaster")
        else:
            _add_hans_mall_podium(mb, *pt_rj(61.,59.), length=64., width=36., height=20.6,
                                  bearing_deg=238.3, display_depth=1.3 if r06 else 0.)
            _add_3d_channel_text(mb, *pt_rj(82.,40.52), 17.7, 328.3, "大族广场", 9.2, 1.62, .18, "white_plaster")
            _add_3d_channel_text(mb, *pt_rj(93.47,48.8), 17.7, 58.3, "大族广场", 9.2, 1.62, .18, "white_plaster")
            # Deep joints and a recessed retail colonnade facing the station.
            for i in range(16):
                mb.add_box(*pt_rj(93.05,42.1+2.265*i), 5.15, .14,.08,15.45, "portal_metal_dark", bearing_deg=rj_brg)
        if not cfg.get("a1_street_r09"):
            for i in range(8):
                mb.add_box(*pt_rj(93.,43.+4.55*i), .15,.63,.52,4.52,"metal_silver_clad",bearing_deg=rj_brg)
    else:
        pm_e, pm_n = pt_rj(214.0, 74.0)
        _add_hans_mall_podium(mb, pm_e, pm_n, length=62.0, width=34.0, height=20.6, bearing_deg=147.8)

    # Secondary commercial mall podium wing extending SE behind the station body
    pm2_e, pm2_n = pt_rj(216.0, 152.0)
    _add_hans_mall_podium(mb, pm2_e, pm2_n, length=56.0, width=32.0, height=19.4, bearing_deg=147.8)

    # Hero Tower T1 (`110m`, behind NW station portal — cooler medium grey-blue curtain wall + louver wing)
    t1_e, t1_n = pt_rj(65., 103.) if r05 else pt_rj(256.0, 124.0)
    _add_hans_plaza_tower(
        mb,
        "bj_hans_plaza_t1",
        t1_e,
        t1_n,
        length=42.0,
        width=28.0,
        height=110.0,
        bearing_deg=147.8,
        main_glass_mat="bj_tower_hans_bluegrey",
        step_sign=1.0,
    )

    # Stepped North-West Han's Plaza Tower T2 (`92m`, rising behind the viaduct & mall podium — slightly brighter sky-blue-grey for tonal hierarchy!)
    t2_e, t2_n = pt_rj(10., 67.) if r05 else pt_rj(264.0, 62.0)
    _add_hans_plaza_tower(
        mb,
        "bj_hans_plaza_t2",
        t2_e,
        t2_n,
        length=38.0,
        width=26.0,
        height=92.0,
        bearing_deg=147.8,
        main_glass_mat="bj_tower_hans_bluegrey_light",
        step_sign=-1.0,
    )

    # South-East Han's Plaza Tower T3 (`116m`, deeper architectural charcoal-slate blue tier for clear 3-tower brightness hierarchy!)
    t3_e, t3_n = pt_rj(258.0, 192.0)
    _add_hans_plaza_tower(
        mb,
        "bj_hans_plaza_t3",
        t3_e,
        t3_n,
        length=42.0,
        width=28.0,
        height=116.0,
        bearing_deg=147.8,
        main_glass_mat="bj_tower_hans_bluegrey_deep",
        step_sign=1.0,
    )

    # =========================================================================
    # 2. GR PLAZA (`国锐广场`) VERTICAL WHITE-MEGA-FRAME DARK-GLASS SKYSCRAPERS (`bj_92237742` / `bj_130855485`)
    # =========================================================================
    # GR Plaza Tower 1 (`106m`, right of Han's Plaza behind SE end of station in Views A, A-near & C)
    gr1_e, gr1_n = pt_rj(272.0, 258.0)
    _add_gr_plaza_tower(mb, "bj_gr_plaza_t1", gr1_e, gr1_n, length=36.0, width=32.0, height=106.0, bearing_deg=147.8, r13=bool(cfg.get("a1_street_r13")))

    # GR Plaza Tower 2 (`114m`, peeking through the skyline gap between Han's T2 and T1 just like `bj_92237740.jpg`!)
    gr2_e, gr2_n = pt_rj(316.0, 96.0)
    _add_gr_plaza_tower(mb, "bj_gr_plaza_t2", gr2_e, gr2_n, length=36.0, width=32.0, height=114.0, bearing_deg=147.8, r13=bool(cfg.get("a1_street_r13")))

    # GR Plaza Tower 3 (`96m`, South-SW of station forecourt, framing View C's right background skyline!)
    gr3_e, gr3_n = pt_rj(102.0, 224.0)
    _add_gr_plaza_tower(mb, "bj_gr_plaza_t3", gr3_e, gr3_n, length=34.0, width=30.0, height=96.0, bearing_deg=147.8, r13=bool(cfg.get("a1_street_r13")))

    # =========================================================================
    # 3. NW INTERSECTION HERO BUILDINGS (`bj_92237741.jpg` & `yizhuang_B_320326829434033.jpg`)
    # Framing View B left & View A left along the NW side of Rongjing East St!
    # =========================================================================
    # NW Hero near Ronghua x Rongjing intersection (View B left foreground hero: 66m grey recessed-grid tower on 4-story terracotta-brown podium + glass corner atrium!)
    nwb_e, nwb_n = pt_rj(-48.0, -60.0)
    _add_nw_grid_terracotta_building(
        mb,
        "bj_nw_hero_grid_ronghua",
        nwb_e,
        nwb_n,
        length=44.0,
        width=28.0,
        height=66.0,
        bearing_deg=58.3,
        atrium_corner_u=-1.0,
    )

    # Adjacent 21-story (`80m`) chamfered blue-grey glass tower with white vertical fins flaring into Y-shaped crown ribs (`bj_92237741.jpg` right!)
    nwy1_e, nwy1_n = pt_rj(22.0, -64.0)
    _add_nw_yfin_chamfered_tower(
        mb,
        "bj_nw_hero_yfin_mid",
        nwy1_e,
        nwy1_n,
        length=36.0,
        width=30.0,
        height=80.0,
        bearing_deg=58.3,
    )

    # NW Hero just West of Viaduct crossing (frames View A left foreground & View B mid-left just like `bj_92237741` & `yizhuang_A_*`!)
    nwa_e, nwa_n = pt_rj(94.0, -62.0)
    _add_nw_grid_terracotta_building(
        mb,
        "bj_nw_hero_grid_viaduct",
        nwa_e,
        nwa_n,
        length=44.0,
        width=28.0,
        height=68.0,
        bearing_deg=58.3,
        atrium_corner_u=+1.0,
    )

    # Companion 22-story (`84m`) Y-fin crown tower East of Hongda North Rd (frames View A left background behind viaduct just like `bj_92237741.jpg`!)
    if not cfg.get("a1_street_r11"):
        nwy2_e, nwy2_n = pt_rj(222.0, -60.0)
        _add_nw_yfin_chamfered_tower(
            mb,
            "bj_nw_hero_yfin_ne",
            nwy2_e,
            nwy2_n,
            length=36.0,
            width=30.0,
            height=84.0,
            bearing_deg=58.3,
        )

    # =========================================================================
    # 4. SE CORNER OF RONGHUA x RONGJING INTERSECTION (View B right foreground, `yizhuang_B_320326829434033.jpg` right!)
    # Articulated 4F commercial retail podium (recessed storefront bays, stone colonnade, cantilevered NW/SW glass entrance canopy,
    # horizontal white spandrel beams) topped by sleek horizontal-louver & blue-grey glass office tower strictly behind Camera A!
    # =========================================================================
    serh_e, serh_n = pt_rj(-74.0, 56.0)
    _add_se_ronghua_corner_complex(
        mb,
        "bj_se_ronghua_louver_tower",
        serh_e,
        serh_n,
        length=44.0,
        width=28.0,
        height=58.0,
        bearing_deg=58.3,
    )

    # =========================================================================
    # 5. MID-RISE E-TOWN TECH-PARK BUILDINGS & SIMPLIFIED FAR-BLOCK CONTINUATIONS
    # =========================================================================
    midrise_specs = [
        ("bj_etown_nw_back_1",     18.0, -138.0, 52.0, 28.0, 48.0,  58.3, "bj_curtain_wall_blue",     "office_facade_dark",  6.0),
        ("bj_etown_ne_hongda_1",  286.0,  -64.0, 50.0, 28.0, 52.0,  58.3, "bj_tower_grid_grey",       "office_facade_light", 5.8),
        ("bj_etown_ne_hongda_2",  234.0, -136.0, 48.0, 28.0, 46.0, 147.8, "bj_office_stone_glass",    "office_facade_light", 5.4),
        ("bj_etown_se_hongda_1",  242.0,  318.0, 48.0, 28.0, 54.0, 147.8, "bj_curtain_wall_blue",     "office_facade_light", 5.6),
        ("bj_etown_se_fore_2",     44.0,  232.0, 48.0, 28.0, 42.0,  58.3, "bj_office_stone_glass",    "office_facade_warm",  5.4),
        ("bj_etown_se_fore_3",    -18.0,  214.0, 46.0, 26.0, 34.0, 147.8, "bj_curtain_wall_blue",     "office_facade_light", 5.2),
        ("bj_etown_sw_mid_1",     -58.0,  128.0, 46.0, 28.0, 38.0,  58.3, "bj_office_stone_glass",    "office_facade_warm",  5.4),
        ("bj_etown_nw_west_rh",  -196.0,  -64.0, 46.0, 28.0, 44.0, 148.0, "bj_tower_grid_grey",       "office_facade_warm",  5.6),
    ]
    for oid, s0, r0, b_len, b_wid, b_h, brg, fmat, tmat, pod_h in midrise_specs:
        be, bn = pt_rj(s0, r0)
        _add_etown_office(
            mb,
            oid,
            be,
            bn,
            b_len,
            b_wid,
            b_h,
            bearing_deg=brg,
            facade_mat=fmat,
            trim_mat=tmat,
            podium_h=pod_h,
        )

    # Simplified far-block continuations closing distant street vistas (`beijing.md` §3 BJ-02 #3)
    far_specs = [
        ("bj_far_ne_1",          352.0,  -68.0, 54.0, 30.0, 58.0,  58.3, "bj_tower_hans_bluegrey_light", "office_facade_light"),
        ("bj_far_ne_2",          358.0,   72.0, 52.0, 28.0, 64.0, 147.8, "bj_curtain_wall_blue",         "office_facade_light"),
        ("bj_far_west_1",       -204.0,   62.0, 48.0, 28.0, 40.0, 148.0, "bj_curtain_wall_blue",         "office_facade_light"),
        ("bj_far_west_2",       -268.0,   66.0, 46.0, 26.0, 34.0,  58.3, "bj_office_stone_glass",        "office_facade_warm"),
        ("bj_far_north_viad",    112.0, -216.0, 54.0, 30.0, 52.0, 147.8, "bj_curtain_wall_blue",         "office_facade_dark"),
    ]
    for oid, s0, r0, b_len, b_wid, b_h, brg, fmat, tmat in far_specs:
        be, bn = pt_rj(s0, r0)
        _add_far_continuation_block(mb, oid, be, bn, b_len, b_wid, b_h, bearing_deg=brg, facade_mat=fmat, trim_mat=tmat)

    if r06:
        from .a1_r06_buildings import add_a1_r06_buildings
        add_a1_r06_buildings(mb, pt_rj, rj_brg, r09=bool(cfg.get("a1_street_r09")), r11=bool(cfg.get("a1_street_r11")))
        if cfg.get("a1_street_r09"):
            from .a1_r09_context import add_context
            add_context(mb,pt_rj,rj_brg,winter_branches=cfg.get("a1_street_r15") and cfg.get("a1_winter"))

    obj_path = ir_dir / "meshes" / "beijing_etown_buildings.obj"
    if cfg.get("a1_street_r06"):
        from .a1_r06_surfaces import extract_windows
        if cfg.get("a1_street_r11"):
            from .a1_r11_showroom import add_showroom
            add_showroom(mb)
        extract_windows(mb, ir_dir, "mall")
    mb.export_obj(obj_path)
    return CustomMeshSpec(
        id="beijing_etown_buildings",
        obj_path="meshes/beijing_etown_buildings.obj",
        category="building",
        source="osm",
        materials=mb.materials_used,
    )
