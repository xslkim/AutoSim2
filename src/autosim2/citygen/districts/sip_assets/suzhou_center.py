"""Procedural 3D mesh generator for Suzhou Center Mall & 'Wings of the Future' (未来之翼) canopy.

Architectural fidelity priorities (matching OSM way/480395603 & way/540697972):
- Expansive low-rise curved commercial podium wings (16-20m tall) wrapping South, West, and North
  around Gate of the Orient, with recessed glazed shopfronts, cantilevered horizontal fascia bands,
  vertical storefront fins, and stepped entrance terraces.
- Iconic free-form double-curved 'Wings of the Future' undulating steel-ribbed & glass wing canopy
  spanning gracefully over the commercial mall and swooping dramatically downward over the open-air
  Suzhou Center Entrance Plaza, supported by sculpted branching steel Y/tree-columns.
- Strict height discipline in Gate of the Orient's central west portal corridor (<= 28m) so
  View A's 228m portal opening remains 100% open to sky!
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from autosim2.citygen.mesh_builder import MeshBuilder, Vec2, Vec3, _add, _cross, _length, _norm, _sub
from autosim2.citygen.schema import CustomMeshSpec


def _add_tube_segment(
    mb: MeshBuilder,
    p0: Vec3,
    p1: Vec3,
    radius: float,
    material: str,
    sides: int = 6,
) -> None:
    """Add a sleek cylindrical/hexagonal structural steel strut between two 3D points."""
    d = _sub(p1, p0)
    seg_len = _length(d)
    if seg_len < 1e-4:
        return
    axis = (d[0] / seg_len, d[1] / seg_len, d[2] / seg_len)
    ref = (0.0, 0.0, 1.0) if abs(axis[2]) < 0.92 else (1.0, 0.0, 0.0)
    u = _norm(_cross(ref, axis))
    v = _norm(_cross(axis, u))

    r0: list[Vec3] = []
    r1: list[Vec3] = []
    for k in range(sides):
        ang = 2.0 * math.pi * k / sides
        ca, sa = math.cos(ang) * radius, math.sin(ang) * radius
        off = (u[0] * ca + v[0] * sa, u[1] * ca + v[1] * sa, u[2] * ca + v[2] * sa)
        r0.append(_add(p0, off))
        r1.append(_add(p1, off))
    mb.add_loft([r0, r1], material, closed_v=True, cap_start=True, cap_end=True, uv_scale_m=4.0)


def _add_rect_beam(
    mb: MeshBuilder,
    p0: Vec3,
    p1: Vec3,
    half_w: float,
    half_h: float,
    material: str,
) -> None:
    """Add a crisp rectangular structural steel rib beam between p0 and p1."""
    d = _sub(p1, p0)
    seg_len = _length(d)
    if seg_len < 1e-4:
        return
    axis = (d[0] / seg_len, d[1] / seg_len, d[2] / seg_len)
    # Keep rib vertical axis roughly aligned to +Z
    side = _norm(_cross((0.0, 0.0, 1.0), axis))
    if _length(side) < 1e-4:
        side = (1.0, 0.0, 0.0)
    up = _norm(_cross(axis, side))

    def ring_at(pt: Vec3) -> list[Vec3]:
        corners = [(-half_w, -half_h), (+half_w, -half_h), (+half_w, +half_h), (-half_w, +half_h)]
        res: list[Vec3] = []
        for sw, sh in corners:
            res.append(
                (
                    pt[0] + side[0] * sw + up[0] * sh,
                    pt[1] + side[1] * sw + up[1] * sh,
                    pt[2] + side[2] * sw + up[2] * sh,
                )
            )
        return res

    mb.add_loft([ring_at(p0), ring_at(p1)], material, closed_v=True, cap_start=False, cap_end=False, uv_scale_m=4.0)


def _add_articulated_podium_block(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    floors: int = 4,
    base_z: float = 0.0,
) -> None:
    """Build a multi-story curved/terraced Suzhou Center retail podium block with
    recessed glass shopfronts, crisp stone/aluminum cornice bands, and vertical pilasters."""
    # Recessed dark retail glass core
    mb.add_box(
        cx,
        cy,
        base_z,
        length - 0.8,
        width - 0.8,
        height - 0.6,
        "window_dark_glass",
        bearing_deg=bearing_deg,
        top_material="concrete_medium",
        uv_scale_m=6.0,
    )
    # Stone plinth base
    mb.add_box(
        cx,
        cy,
        base_z,
        length + 0.6,
        width + 0.6,
        0.9,
        "sip_podium_stone",
        bearing_deg=bearing_deg,
        uv_scale_m=4.0,
    )
    # Horizontal floor fascia cornice bands (signature Suzhou Center terraced horizontal rhythm)
    floor_h = height / max(floors, 1)
    for f in range(1, floors + 1):
        zf = base_z + f * floor_h
        is_roof = f == floors
        band_h = 1.45 if is_roof else 1.05
        overhang = 1.8 if is_roof else (1.1 if f % 2 == 0 else 0.75)
        mb.add_box(
            cx,
            cy,
            zf - band_h,
            length + overhang,
            width + overhang,
            band_h,
            "sip_podium_stone" if f % 2 == 1 else "steel_rib_light",
            bearing_deg=bearing_deg,
            top_material="concrete_light" if is_roof else "sip_podium_stone",
            uv_scale_m=6.0,
        )

    # Vertical architectural mullions/fins around long facades
    rad = math.radians(bearing_deg)
    fwd = (math.sin(rad), math.cos(rad))
    num_bays = max(4, int(length / 9.5))
    for i in range(num_bays + 1):
        u = -length * 0.5 + (length * i / num_bays)
        px = cx + fwd[0] * u
        py = cy + fwd[1] * u
        fin_l = 1.1 if i in (0, num_bays) else 0.42
        mb.add_box(
            px,
            py,
            base_z + 0.9,
            fin_l,
            width + 0.35,
            height - 1.5,
            "sip_podium_stone" if i in (0, num_bays) else "metal_silver_clad",
            bearing_deg=bearing_deg,
            uv_scale_m=5.0,
        )


def _eval_wings_canopy_surface(s: float, t: float) -> Vec3:
    """Evaluate parametric double-curved 'Wings of the Future' (未来之翼) shell surface.

    - `s` in [0, 1]: sweeps along the crescent spine from South-East entrance wing (s=0)
      around the West Mall & Central Plaza (s=0.25..0.65) to North Mall Wing (s=1.0).
    - `t` in [-1, 1]: spans across the wing width from inner (east/plaza-facing, t=+1)
      cantilevered swooping tip to outer (west, t=-1) mall roof edge.
    """
    # Spine path following OSM way/540697972 crescent curve cleanly over West Mall & swooping over open Entrance Plaza
    spine_pts: list[Vec2] = [
        (-166.0, -54.0),
        (-178.0, -10.0),
        (-190.0, 42.0),
        (-198.0, 104.0),
        (-192.0, 170.0),
        (-158.0, 232.0),
        (-110.0, 266.0),
    ]
    n_seg = len(spine_pts) - 1
    u = max(0.0, min(1.0, s)) * n_seg
    idx = min(int(u), n_seg - 1)
    frac = u - idx

    # Catmull-Rom smooth interpolation along spine
    p0 = spine_pts[max(0, idx - 1)]
    p1 = spine_pts[idx]
    p2 = spine_pts[min(n_seg, idx + 1)]
    p3 = spine_pts[min(n_seg, idx + 2)]

    def cr(a: float, b: float, c: float, d: float, f: float) -> float:
        f2 = f * f
        f3 = f2 * f
        return 0.5 * (
            (2.0 * b)
            + (-a + c) * f
            + (2.0 * a - 5.0 * b + 4.0 * c - d) * f2
            + (-a + 3.0 * b - 3.0 * c + d) * f3
        )

    cx = cr(p0[0], p1[0], p2[0], p3[0], frac)
    cy = cr(p0[1], p1[1], p2[1], p3[1], frac)

    # Tangent along spine via finite difference
    eps = 0.004
    u_p = min(float(n_seg), u + eps)
    u_m = max(0.0, u - eps)
    ip, fp = min(int(u_p), n_seg - 1), u_p - min(int(u_p), n_seg - 1)
    im, fm = min(int(u_m), n_seg - 1), u_m - min(int(u_m), n_seg - 1)
    tx = cr(spine_pts[max(0, ip - 1)][0], spine_pts[ip][0], spine_pts[min(n_seg, ip + 1)][0], spine_pts[min(n_seg, ip + 2)][0], fp) - cr(
        spine_pts[max(0, im - 1)][0], spine_pts[im][0], spine_pts[min(n_seg, im + 1)][0], spine_pts[min(n_seg, im + 2)][0], fm
    )
    ty = cr(spine_pts[max(0, ip - 1)][1], spine_pts[ip][1], spine_pts[min(n_seg, ip + 1)][1], spine_pts[min(n_seg, ip + 2)][1], fp) - cr(
        spine_pts[max(0, im - 1)][1], spine_pts[im][1], spine_pts[min(n_seg, im + 1)][1], spine_pts[min(n_seg, im + 2)][1], fm
    )
    tl = max(math.hypot(tx, ty), 1e-6)
    tx /= tl
    ty /= tl
    # Right normal points roughly EAST (toward Gate of the Orient & Entrance Plaza!)
    rx, ry = ty, -tx

    # Wing half-width widens gracefully in the South-Central entrance plaza and North wing, tapers at tips
    tip_taper = math.sin(math.pi * (0.08 + 0.84 * s)) ** 0.55
    half_w = (26.0 + 24.0 * tip_taper) * (1.0 + 0.16 * math.sin(s * math.pi * 2.0))
    # Asymmetric extra cantilever toward the East entrance plaza (t > 0) for dramatic swooping wing overhang!
    east_cantilever = 1.28 if t > 0 else 0.92
    offset = t * half_w * east_cantilever
    px = cx + rx * offset
    py = cy + ry * offset

    # Iconic undulating phoenix-wing elevation profile (z in [13.2m .. 31.2m]):
    # - Stays strictly >= 20.5m over the West Mall podiums (t <= 0.25) so ZERO podium-vs-canopy clipping!
    # - Undulates in graceful organic phoenix-wing waves along length s
    # - Swoops dramatically low (down to ~13.2-15.5m) ONLY along the eastern cantilevered plaza wing edge (t > 0.35),
    #   cantilevering over the completely open granite entrance plaza in View C!
    ridge_arch = 1.0 - 0.32 * (t + 0.20) ** 2
    longitudinal_wave = 2.4 * math.sin(s * math.pi * 2.4 - 0.3) + 1.5 * math.cos(s * math.pi * 4.0)
    # Swooping entrance wing dip over open plaza (t > 0.30, especially dramatic around s=0.12..0.48 in front of View C!)
    swoop_s = math.exp(-((s - 0.26) / 0.26) ** 2)
    swoop_tip = max(0.0, (t - 0.28) / 0.72) ** 1.25
    entrance_swoop = -9.6 * swoop_s * swoop_tip

    # Gentle phoenix wing-tip flutter at mid-north span
    tip_curl = 2.4 * (max(0.0, t - 0.55) / 0.45) ** 2 * math.sin(s * math.pi)
    z = 22.8 + 5.8 * ridge_arch + longitudinal_wave + entrance_swoop + tip_curl
    z = max(13.2, min(31.5, z))
    return (px, py, z)


def _add_branching_tree_column(
    mb: MeshBuilder,
    base_e: float,
    base_n: float,
    base_z: float,
    canopy_pts: list[Vec3],
) -> None:
    """Build an architectural Suzhou Center branching steel tree-column supporting the wing canopy."""
    avg_z = sum(p[2] for p in canopy_pts) / len(canopy_pts)
    fork_z = base_z + (avg_z - base_z) * 0.56
    # Tapered circular steel trunk + granite base collar
    mb.add_cylinder(base_e, base_n, base_z, 0.95, 0.78, 0.85, "sip_podium_stone", segments=12)
    mb.add_cylinder(base_e, base_n, base_z + 0.85, 0.62, 0.46, fork_z - (base_z + 0.85), "steel_rib_light", segments=10)
    # Hub node ring
    mb.add_cylinder(base_e, base_n, fork_z - 0.25, 0.58, 0.58, 0.55, "metal_silver_clad", segments=10)
    fork_pt: Vec3 = (base_e, base_n, fork_z)
    for target in canopy_pts:
        _add_tube_segment(mb, fork_pt, target, radius=0.26, material="steel_rib_light", sides=6)


def build_suzhou_center_meshes(cfg: dict[str, Any], ir_dir: Path) -> tuple[CustomMeshSpec, CustomMeshSpec]:
    """Build (1) Suzhou Center commercial podiums mesh and (2) 'Wings of the Future' canopy mesh."""
    # --- 1. Suzhou Center Mall Curved Commercial Podiums ---
    pmb = MeshBuilder("suzhou_center_podiums")

    # South Mall Wing (cleanly south of N=-78m so the Suzhou Center Entrance Plaza ahead of View C is wide open & sunlit!)
    south_blocks = [
        # (cx, cy, length, width, height, bearing_deg, floors)
        (16.0, -86.0, 56.0, 32.0, 17.5, 108.0, 4),
        (-38.0, -88.0, 56.0, 32.0, 18.0, 96.0, 4),
        (-102.0, -112.0, 58.0, 34.0, 18.5, 68.0, 4),
        (-172.0, -84.0, 48.0, 32.0, 16.5, 34.0, 4),
    ]
    for cx, cy, l, w, h, brg, fl in south_blocks:
        _add_articulated_podium_block(pmb, cx, cy, l, w, h, brg, floors=fl, base_z=0.08)

    # Central-West Mall Spine (strictly <= 16.5m tall beneath canopy >= 20.5m -> ZERO clipping!)
    west_blocks = [
        (-196.0, 16.0, 74.0, 34.0, 16.5, 8.0, 4),
        (-206.0, 92.0, 82.0, 36.0, 16.5, 356.0, 4),
        (-196.0, 168.0, 74.0, 34.0, 16.5, 342.0, 4),
        # Lower stepped 2-story glazed entrance lobby pavilions (h=9.6m, strictly below swooping canopy >= 13.2m!)
        (-168.0, 20.0, 48.0, 18.0, 9.6, 10.0, 2),
        (-174.0, 86.0, 58.0, 18.0, 9.8, 356.0, 2),
    ]
    for cx, cy, l, w, h, brg, fl in west_blocks:
        _add_articulated_podium_block(pmb, cx, cy, l, w, h, brg, floors=fl, base_z=0.08)

    # North Mall Wing (flanking north of Gate of the Orient & framing View A lower-right)
    north_blocks = [
        (-152.0, 232.0, 62.0, 32.0, 17.0, 318.0, 4),
        (-86.0, 260.0, 66.0, 34.0, 17.5, 294.0, 4),
        (-18.0, 248.0, 58.0, 32.0, 18.0, 274.0, 4),
        (30.0, 212.0, 44.0, 26.0, 15.5, 248.0, 3),
    ]
    for cx, cy, l, w, h, brg, fl in north_blocks:
        _add_articulated_podium_block(pmb, cx, cy, l, w, h, brg, floors=fl, base_z=0.08)

    # Wide granite entrance grand steps & landscaped planters in sunlit Suzhou Center Plaza (View C foreground!)
    pmb.add_box(-134.0, 20.0, 0.08, 22.0, 44.0, 0.55, "plaza_granite_light", bearing_deg=10.0)
    pmb.add_staircase(-120.0, 18.0, 0.08, 4.5, 34.0, 0.55, bearing_deg=280.0, steps=4, step_material="curb_granite")
    # Curved sleek planter benches framing the open sunlit entrance plaza promenade
    for px, py, brg in [(-112.0, -24.0, 352.0), (-82.0, -14.0, 352.0), (-114.0, 48.0, 356.0), (-86.0, 42.0, 356.0)]:
        pmb.add_box(px, py, 0.10, 11.0, 3.0, 0.62, "sip_podium_stone", bearing_deg=brg, top_material="median_grass")

    # Grounded Suzhou Center Entrance Portal Monument & Signboard (twin stone-steel columns + lintel + crisp signage!)
    # Sits right at the main plaza entry (-136, -6) facing SSE (bearing 145 deg) toward Cam C (-92, -56)!
    sign_cx, sign_cy, sign_facing = -136.0, -4.0, 145.0
    srad = math.radians(sign_facing)
    # Left/right along sign face (perp to facing normal)
    slx, sly = -math.cos(srad), math.sin(srad)
    for col_off in (-6.6, +6.6):
        pmb.add_box(
            sign_cx + slx * col_off,
            sign_cy + sly * col_off,
            0.10,
            1.1,
            1.1,
            8.8,
            "sip_podium_stone",
            bearing_deg=sign_facing,
        )
    # Horizontal architectural fascia lintel beam tying the two grounded columns together
    pmb.add_box(sign_cx, sign_cy, 6.2, 1.0, 14.8, 0.55, "steel_rib_light", bearing_deg=sign_facing)
    pmb.add_textured_panel(
        sign_cx,
        sign_cy,
        7.85,
        12.4,
        2.7,
        facing_bearing_deg=sign_facing,
        front_material="sign_suzhou_center_mat",
        back_material="metal_dark",
        thickness=0.32,
    )

    podium_obj = ir_dir / "meshes" / "suzhou_center_podiums.obj"
    pmb.export_obj(podium_obj)
    podium_spec = CustomMeshSpec(
        id="suzhou_center_podiums",
        obj_path="meshes/suzhou_center_podiums.obj",
        category="landmark",
        source="osm/way/480395603",
        materials=pmb.materials_used,
    )

    # --- 2. 'Wings of the Future' (未来之翼) Free-Form Ribbed Steel & Glass Canopy ---
    cmb = MeshBuilder("suzhou_center_wings_canopy")
    ns_segs = 28
    nt_segs = 10
    grid: list[list[Vec3]] = []
    for i in range(ns_segs + 1):
        s = i / ns_segs
        row: list[Vec3] = []
        for j in range(nt_segs + 1):
            t = -1.0 + 2.0 * (j / nt_segs)
            row.append(_eval_wings_canopy_surface(s, t))
        grid.append(row)

    # Glass skylight shell panels (two-sided sky-reflective glass)
    for i in range(ns_segs):
        for j in range(nt_segs):
            p00 = grid[i][j]
            p10 = grid[i + 1][j]
            p11 = grid[i + 1][j + 1]
            p01 = grid[i][j + 1]
            # Subtle slight upward offset (+0.12m) so structural ribs sit cleanly proud below & flush above
            q00 = (p00[0], p00[1], p00[2] + 0.14)
            q10 = (p10[0], p10[1], p10[2] + 0.14)
            q11 = (p11[0], p11[1], p11[2] + 0.14)
            q01 = (p01[0], p01[1], p01[2] + 0.14)
            # Outward top normal (CCW looking down): check p00 -> p01 (east) x p00 -> p10 (north) => +Z!
            cmb.add_quad(q00, q01, q11, q10, "sip_canopy_glass", uv_scale_m=6.0)

    # Longitudinal structural steel spine ribs (every 2 t-lines + outer sculpted edge fascia beams!)
    for j in range(0, nt_segs + 1):
        is_edge = j in (0, nt_segs)
        is_spine = j == nt_segs // 2
        if not (is_edge or is_spine or j % 2 == 0):
            continue
        hw = 0.48 if is_edge else (0.40 if is_spine else 0.24)
        hh = 0.72 if is_edge else (0.58 if is_spine else 0.36)
        for i in range(ns_segs):
            _add_rect_beam(cmb, grid[i][j], grid[i + 1][j], hw, hh, "sip_canopy_rib")

    # Transverse swooping wing ribs (every station along s!) + diagonal diagrid lattice on hero entrance section
    for i in range(ns_segs + 1):
        is_major = (i % 2 == 0)
        hw = 0.34 if is_major else 0.18
        hh = 0.52 if is_major else 0.28
        for j in range(nt_segs):
            _add_rect_beam(cmb, grid[i][j], grid[i][j + 1], hw, hh, "sip_canopy_rib")

    # Diagonal diagrid bracing ribs on the hero swooping wing overhanging View C (s in 0..0.60, eastern half)
    for i in range(0, min(ns_segs, 18)):
        for j in range(nt_segs // 2, nt_segs):
            _add_rect_beam(cmb, grid[i][j], grid[i + 1][j + 1], 0.14, 0.24, "sip_canopy_rib")

    # Sculpted branching steel tree-columns supporting the cantilevered eastern plaza wing overhang!
    for idx_i in (2, 5, 8, 11, 14, 17, 21, 25):
        j_col = nt_segs - 2  # near cantilevered plaza edge over open granite plaza (zero podium collision!)
        c_pt = grid[idx_i][j_col]
        targets = [
            grid[max(0, idx_i - 1)][max(0, j_col - 1)],
            grid[min(ns_segs, idx_i + 1)][max(0, j_col - 1)],
            grid[max(0, idx_i - 1)][min(nt_segs, j_col + 1)],
            grid[min(ns_segs, idx_i + 1)][min(nt_segs, j_col + 1)],
        ]
        _add_branching_tree_column(cmb, c_pt[0], c_pt[1], 0.10, targets)

    canopy_obj = ir_dir / "meshes" / "suzhou_center_wings_canopy.obj"
    cmb.export_obj(canopy_obj)
    canopy_spec = CustomMeshSpec(
        id="suzhou_center_wings_canopy",
        obj_path="meshes/suzhou_center_wings_canopy.obj",
        category="landmark",
        source="osm/way/540697972",
        materials=cmb.materials_used,
    )
    return podium_spec, canopy_spec
