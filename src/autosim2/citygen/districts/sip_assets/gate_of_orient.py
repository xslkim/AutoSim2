"""Procedural 3D mesh generator for Gate of the Orient (东方之门, 301.8m), Suzhou SIP.

Architectural fidelity priorities:
- TWO separate sculpted tapering twin tower legs (North & South) rising from ground plaza
  to z=228m, leaving a 100% OPEN tall soaring pointed-parabolic central portal (~67m base span,
  ~228m clear height) so sky/background is unmistakably visible from front and oblique views.
- Separate curved upper connecting bridge (z=228..280m) with luminous sky-garden atrium glass
  and bold structural mullion/diagrid ribs.
- Sculpted tapered arch-crest crown/finial cap (z=280..301.8m).
- East & West curtain-wall facades with horizontal structural refuge/spandrel rhythm and subtle
  vertical mullion ribs; North & South narrow end faces with deep dark-louvered "Yin-Yang"
  horizontal sunshade fins for dramatic 3/4 oblique silhouette richness.
- Sculpted low flanking ground podium plinths outside the two legs (keeping portal completely open).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from autosim2.citygen.mesh_builder import MeshBuilder, Vec3
from autosim2.citygen.schema import CustomMeshSpec


def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _outer_half_span(z: float, base_half: float = 88.0, total_h: float = 301.8) -> float:
    """Outer North/South profile half-width from tower centerline (meters)."""
    if z <= 16.0:
        # Subtle outward skirt flare at ground base
        return base_half + 1.8 * (1.0 - z / 16.0)
    if z <= 228.0:
        t = (z - 16.0) / (228.0 - 16.0)
        return base_half - 20.5 * (t ** 1.32)
    if z <= 280.0:
        t = (z - 228.0) / (280.0 - 228.0)
        return 67.5 - 21.5 * (t ** 1.48)
    # Tapered arch-crest crown cap rising to 301.8m
    t = min(1.0, (z - 280.0) / max(total_h - 280.0, 1.0))
    return 46.0 * math.cos(t * math.pi * 0.43)


def _inner_portal_half_span(z: float, portal_half: float = 33.5, portal_h: float = 228.0) -> float:
    """Inner portal opening half-width (meters); smooth rounded-arch curve meeting horizontally at apex."""
    if z >= portal_h:
        return 0.0
    if z <= 96.0:
        # Tall monumental lower legs with gentle inward taper
        t = z / 96.0
        return portal_half - 2.5 * t
    # Graceful Suzhou moon-gate / tall elliptical-parabolic arch with smooth rounded crown at z=portal_h
    u = (z - 96.0) / (portal_h - 96.0)
    span = (portal_half - 2.5) * math.sqrt(max(0.0, 1.0 - (u ** 2.15)))
    return max(0.0, span)


def _half_depth_ew(z: float, base_half_d: float = 27.0, total_h: float = 301.8) -> float:
    """East-West half-thickness of the tower body (meters)."""
    if z <= 228.0:
        t = z / 228.0
        return base_half_d - 6.8 * (t ** 1.15)
    if z <= 280.0:
        t = (z - 228.0) / 52.0
        return 20.2 - 4.4 * t
    t = min(1.0, (z - 280.0) / max(total_h - 280.0, 1.0))
    return 15.8 - 7.8 * (t ** 1.25)


class _GateFrame:
    """Local-to-world ENU transform for Gate of the Orient.

    Local coordinates:
    - `u`: East-West (positive = East toward Jinji Lake, along east_normal)
    - `v`: South-North along tower span axis (positive = North along axis_bearing_deg)
    - `z`: Up in meters
    """

    def __init__(self, center_e: float, center_n: float, axis_bearing_deg: float) -> None:
        self.ce = center_e
        self.cn = center_n
        rad = math.radians(axis_bearing_deg)
        # +v along axis_bearing_deg (~348.5 deg NNW)
        self.vx = math.sin(rad)
        self.vy = math.cos(rad)
        # +u perpendicular to the right (East normal ~78.5 deg ENE)
        # Check right-handedness: u x v = +Z => ux*vy - uy*vx = +1
        # Wait: if v = (sin b, cos b) and u = (cos b, -sin b), then:
        # ux*vy - uy*vx = cos^2 + sin^2 = +1! YES! (u, v, z) is right-handed!
        self.ux = math.cos(rad)
        self.uy = -math.sin(rad)
        self.axis_bearing = axis_bearing_deg
        self.east_bearing = (axis_bearing_deg + 90.0) % 360.0

    def to_enu(self, u: float, v: float, z: float) -> Vec3:
        return (
            self.ce + u * self.ux + v * self.vx,
            self.cn + u * self.uy + v * self.vy,
            z,
        )


def _leg_ring_ccw(
    frame: _GateFrame,
    v_south: float,
    v_north: float,
    half_d: float,
    z: float,
    inset_u: float = 0.0,
    inset_v: float = 0.0,
) -> list[Vec3]:
    """Return an 8-vertex sculpted chamfered-lenticular cross-section ring (CCW from above).

    Index layout (8 segments around perimeter):
    0->1: East lower-south chamfer
    1->2: East main curved curtain wall (+u)
    2->3: East upper-north chamfer
    3->4: North end face (+v)
    4->5: West upper-north chamfer
    5->6: West main curved curtain wall (-u)
    6->7: West lower-south chamfer
    7->0: South end face (-v)
    """
    hd = max(2.0, half_d - inset_u)
    vs = v_south + inset_v
    vn = v_north - inset_v
    span = max(1.0, vn - vs)
    chamf_v = min(span * 0.16, 6.2)
    chamf_u = min(hd * 0.22, 4.6)

    # Slight lenticular belly on East & West main faces for crisp specular catch
    u_face = hd
    u_edge = hd - chamf_u
    pts_uv = [
        (+u_edge, vs),
        (+u_face, vs + chamf_v),
        (+u_face, vn - chamf_v),
        (+u_edge, vn),
        (-u_edge, vn),
        (-u_face, vn - chamf_v),
        (-u_face, vs + chamf_v),
        (-u_edge, vs),
    ]
    return [frame.to_enu(u, v, z) for u, v in pts_uv]


def _add_loft_band(
    mb: MeshBuilder,
    r0: list[Vec3],
    r1: list[Vec3],
    seg_materials: list[str],
    uv_scale_m: float = 12.0,
) -> None:
    """Connect two 8-vertex CCW rings with per-segment materials."""
    m = len(r0)
    for j in range(m):
        jn = (j + 1) % m
        mat = seg_materials[j]
        mb.add_quad(r0[j], r0[jn], r1[jn], r1[j], mat, uv_scale_m=uv_scale_m)


def _add_leg_geometry(
    mb: MeshBuilder,
    frame: _GateFrame,
    side: float,  # +1.0 = North leg, -1.0 = South leg
    base_half: float,
    portal_half: float,
    portal_h: float,
    base_half_d: float,
    total_h: float,
) -> None:
    """Build one sculpted tapering tower leg from z=0 to z=portal_h with curtain-wall relief."""
    # Vertical stations (denser around curved upper arch crown for silky-smooth rounded arch!)
    zs = [
        0.0, 14.0, 28.0, 44.0, 48.0,
        62.0, 76.0, 88.0, 92.0,
        106.0, 120.0, 132.0, 136.0,
        150.0, 164.0, 176.0, 180.0,
        192.0, 202.0, 210.0, 216.0, 220.5, 223.8, 226.2, 227.4, 228.0,
    ]
    refuge_bands = {(44.0, 48.0), (88.0, 92.0), (132.0, 136.0), (176.0, 180.0)}

    def get_bounds(z: float) -> tuple[float, float, float]:
        vo = _outer_half_span(z, base_half, total_h)
        vi = _inner_portal_half_span(z, portal_half, portal_h)
        hd = _half_depth_ew(z, base_half_d, total_h)
        if side > 0:
            return vi, vo, hd
        return -vo, -vi, hd

    # Assign per-segment materials around the 8-segment perimeter:
    # For North leg (side > 0): seg 3 (North) is OUTER end face, seg 7 (South) is INNER portal reveal
    # For South leg (side < 0): seg 7 (South) is OUTER end face, seg 3 (North) is INNER portal reveal
    if side > 0:
        normal_mats = [
            "sip_gate_glass_ew",      # 0: E chamfer
            "sip_gate_glass_ew",      # 1: E main curtain wall
            "sip_gate_glass_ew",      # 2: E chamfer
            "sip_gate_louver_ns",     # 3: North outer recessed facade
            "sip_gate_glass_ew",      # 4: W chamfer
            "sip_gate_glass_ew",      # 5: W main curtain wall
            "sip_gate_glass_ew",      # 6: W chamfer
            "sip_gate_portal_frame",  # 7: Inner portal soffit/reveal
        ]
    else:
        normal_mats = [
            "sip_gate_glass_ew",      # 0: E chamfer
            "sip_gate_glass_ew",      # 1: E main curtain wall
            "sip_gate_glass_ew",      # 2: E chamfer
            "sip_gate_portal_frame",  # 3: Inner portal soffit/reveal
            "sip_gate_glass_ew",      # 4: W chamfer
            "sip_gate_glass_ew",      # 5: W main curtain wall
            "sip_gate_glass_ew",      # 6: W chamfer
            "sip_gate_louver_ns",     # 7: South outer recessed facade
        ]
    refuge_mats = ["sip_gate_spandrel"] * 8

    for i in range(len(zs) - 1):
        z0, z1 = zs[i], zs[i + 1]
        is_refuge = (z0, z1) in refuge_bands
        vs0, vn0, hd0 = get_bounds(z0)
        vs1, vn1, hd1 = get_bounds(z1)
        inset = 0.65 if is_refuge else 0.0
        r0 = _leg_ring_ccw(frame, vs0, vn0, hd0, z0, inset_u=inset, inset_v=0.0)
        r1 = _leg_ring_ccw(frame, vs1, vn1, hd1, z1, inset_u=inset, inset_v=0.0)
        mats = refuge_mats if is_refuge else normal_mats
        _add_loft_band(mb, r0, r1, mats, uv_scale_m=14.0)

        # Horizontal cornice lip above & below recessed refuge bands for crisp shadow lines
        if is_refuge:
            for z_lip, vs_l, vn_l, hd_l in ((z0, vs0, vn0, hd0), (z1, vs1, vn1, hd1)):
                r_a = _leg_ring_ccw(frame, vs_l, vn_l, hd_l + 0.55, z_lip - 0.35)
                r_b = _leg_ring_ccw(frame, vs_l, vn_l, hd_l + 0.55, z_lip + 0.35)
                _add_loft_band(mb, r_a, r_b, ["sip_gate_mullion"] * 8, uv_scale_m=8.0)

    # --- Architectural Relief 1: Horizontal Floor-Group Spandrel Ribs on East & West Facades ---
    # Offset cleanly proud (+0.25m..+0.80m) of the curved curtain-wall surface symmetrically on both legs!
    z_rib = 18.0
    while z_rib < portal_h - 6.0:
        # Skip inside recessed dark refuge bands
        if any(z0 - 1.5 <= z_rib <= z1 + 1.5 for z0, z1 in refuge_bands):
            z_rib += 11.0
            continue
        vs, vn, hd = get_bounds(z_rib)
        chamf_v = min((vn - vs) * 0.16, 6.2)
        v_a = vs + chamf_v * 0.92
        v_b = vn - chamf_v * 0.92
        if v_b - v_a > 5.0:
            for ew_sign in (1.0, -1.0):
                u_in = ew_sign * (hd + 0.12)
                u_out = ew_sign * (hd + 0.78)
                zb, zt = z_rib - 0.34, z_rib + 0.34
                p0 = frame.to_enu(u_out, v_a, zb)
                p1 = frame.to_enu(u_out, v_b, zb)
                p2 = frame.to_enu(u_out, v_b, zt)
                p3 = frame.to_enu(u_out, v_a, zt)
                q0 = frame.to_enu(u_in, v_a, zb)
                q1 = frame.to_enu(u_in, v_b, zb)
                q2 = frame.to_enu(u_in, v_b, zt)
                q3 = frame.to_enu(u_in, v_a, zt)
                if ew_sign > 0:
                    mb.add_quad(p0, p1, p2, p3, "sip_gate_mullion", uv_scale_m=6.0)
                    mb.add_quad(p3, p2, q2, q3, "sip_gate_mullion", uv_scale_m=6.0)
                    mb.add_quad(q0, q1, p1, p0, "sip_gate_mullion", uv_scale_m=6.0)
                else:
                    mb.add_quad(p1, p0, p3, p2, "sip_gate_mullion", uv_scale_m=6.0)
                    mb.add_quad(q3, q2, p2, p3, "sip_gate_mullion", uv_scale_m=6.0)
                    mb.add_quad(p0, p1, q1, q0, "sip_gate_mullion", uv_scale_m=6.0)
        z_rib += 11.0

    # --- Architectural Relief 2: Curved Sweeping Vertical Curtain-Wall Mullion Ribs (E & W faces) ---
    # Built per glazed tier between refuge bands, using exact surface stations + clean +0.85m outward offset
    # so BOTH North and South legs display crisp, symmetrical, zero-clipping mullions!
    fin_fracs = (0.18, 0.34, 0.50, 0.66, 0.82)
    glazed_tiers = [
        [14.0, 28.0, 44.0],
        [48.0, 62.0, 76.0, 88.0],
        [92.0, 106.0, 120.0, 132.0],
        [136.0, 150.0, 164.0, 176.0],
        [180.0, 192.0, 202.0, 210.0, 216.0, 220.5, 223.8, 228.0],
    ]
    for tier_zs in glazed_tiers:
        for frac in fin_fracs:
            for ew_sign in (1.0, -1.0):
                rib_rings: list[list[Vec3]] = []
                for zf in tier_zs:
                    vs, vn, hd = get_bounds(zf)
                    chamf_v = min((vn - vs) * 0.16, 6.2)
                    v_c = (vs + chamf_v) + frac * max(2.0, (vn - vs) - 2.0 * chamf_v)
                    # Cleanly proud of the curved East/West curtain-wall face (never clipping!)
                    u_in = ew_sign * (hd + 0.08)
                    u_out = ew_sign * (hd + 0.88)
                    hw = 0.44
                    if ew_sign > 0:
                        ring = [
                            frame.to_enu(u_in, v_c - hw, zf),
                            frame.to_enu(u_out, v_c - hw, zf),
                            frame.to_enu(u_out, v_c + hw, zf),
                            frame.to_enu(u_in, v_c + hw, zf),
                        ]
                    else:
                        ring = [
                            frame.to_enu(u_in, v_c + hw, zf),
                            frame.to_enu(u_out, v_c + hw, zf),
                            frame.to_enu(u_out, v_c - hw, zf),
                            frame.to_enu(u_in, v_c - hw, zf),
                        ]
                    rib_rings.append(ring)
                mb.add_loft(rib_rings, "sip_gate_mullion", closed_v=True, cap_start=True, cap_end=True, uv_scale_m=8.0)

    # --- Architectural Relief 3: Bold Inner Portal Arch Frame Ribs (frames the giant open arch!) ---
    arch_zs = [0.0, 28.0, 56.0, 84.0, 96.0, 114.0, 132.0, 150.0, 168.0, 184.0, 198.0, 208.0, 216.0, 221.5, 225.2, 227.4, 228.0]
    for ew_sign in (1.0, -1.0):
        arch_rings: list[list[Vec3]] = []
        for za in arch_zs:
            vs, vn, hd = get_bounds(za)
            v_edge = vs if side > 0 else vn
            u_center = ew_sign * (hd - 1.2)
            du = 2.4
            dv = 1.25
            ring = [
                frame.to_enu(u_center - du, v_edge - dv, za),
                frame.to_enu(u_center + du, v_edge - dv, za),
                frame.to_enu(u_center + du, v_edge + dv, za),
                frame.to_enu(u_center - du, v_edge + dv, za),
            ]
            arch_rings.append(ring)
        mb.add_loft(arch_rings, "sip_gate_portal_frame", closed_v=True, cap_start=True, cap_end=True, uv_scale_m=8.0)

    # --- Architectural Relief 4: Deep Horizontal "Yin-Yang" Sunshade Louver Fins on Outer N/S Face ---
    z_louver = 16.0
    while z_louver < portal_h - 6.0:
        vs, vn, hd = get_bounds(z_louver)
        v_outer = vn if side > 0 else vs
        # Protruding horizontal balcony/sunshade shelf on the narrow N/S end facade
        u_span = max(8.0, (hd - 4.2) * 2.0)
        out_depth = 1.85
        v_mid = v_outer + side * (out_depth * 0.45)
        pe, pn, pz = frame.to_enu(0.0, v_mid, z_louver)
        mb.add_box(
            pe,
            pn,
            pz - 0.45,
            out_depth,
            u_span,
            0.90,
            "sip_gate_spandrel",
            bearing_deg=frame.axis_bearing if side > 0 else (frame.axis_bearing + 180.0) % 360.0,
            uv_scale_m=6.0,
        )
        z_louver += 9.5


def _add_upper_bridge_and_crown(
    mb: MeshBuilder,
    frame: _GateFrame,
    base_half: float,
    portal_h: float,
    base_half_d: float,
    total_h: float,
) -> None:
    """Build the merged curved upper connecting bridge (z=228..280m) and sculpted crown cap (z=280..301.8m)."""
    # 1. Underside arch soffit cap closing the top of the portal cleanly at z=228m
    hd_228 = _half_depth_ew(portal_h, base_half_d, total_h)
    r_arch_bot = _leg_ring_ccw(frame, -6.5, +6.5, hd_228 - 0.5, portal_h)
    c_bot = frame.to_enu(0.0, 0.0, portal_h)
    for j in range(len(r_arch_bot)):
        jn = (j + 1) % len(r_arch_bot)
        # Downward normal (visible looking up through the open portal!)
        mb.add_triangle(c_bot, r_arch_bot[jn], r_arch_bot[j], "sip_gate_portal_frame")

    # 2. Upper Connecting Bridge Body (z=228..280m) with sky-garden glazed atrium & cornice bands
    bridge_zs = [228.0, 234.0, 244.0, 254.0, 264.0, 273.0, 280.0]
    for i in range(len(bridge_zs) - 1):
        z0, z1 = bridge_zs[i], bridge_zs[i + 1]
        vo0 = _outer_half_span(z0, base_half, total_h)
        vo1 = _outer_half_span(z1, base_half, total_h)
        hd0 = _half_depth_ew(z0, base_half_d, total_h)
        hd1 = _half_depth_ew(z1, base_half_d, total_h)
        # Central sky-garden atrium band (234..273m) uses brighter sky-reflecting atrium glass
        is_atrium = (234.0 <= z0 < 273.0)
        ew_mat = "sip_gate_glass_crown" if is_atrium else "sip_gate_spandrel"
        ns_mat = "sip_gate_louver_ns" if is_atrium else "sip_gate_spandrel"
        mats = [ew_mat, ew_mat, ew_mat, ns_mat, ew_mat, ew_mat, ew_mat, ns_mat]
        inset = 0.45 if not is_atrium else 0.0
        r0 = _leg_ring_ccw(frame, -vo0, +vo0, hd0, z0, inset_u=inset)
        r1 = _leg_ring_ccw(frame, -vo1, +vo1, hd1, z1, inset_u=inset)
        _add_loft_band(mb, r0, r1, mats, uv_scale_m=14.0)

    # Bold horizontal crown belt ribs framing the upper connecting bridge
    for zb in (228.5, 234.0, 254.0, 273.0, 280.0):
        vo = _outer_half_span(zb, base_half, total_h)
        hd = _half_depth_ew(zb, base_half_d, total_h)
        ra = _leg_ring_ccw(frame, -vo - 0.6, +vo + 0.6, hd + 0.75, zb - 0.55)
        rb = _leg_ring_ccw(frame, -vo - 0.6, +vo + 0.6, hd + 0.75, zb + 0.55)
        _add_loft_band(mb, ra, rb, ["sip_gate_mullion"] * 8, uv_scale_m=8.0)

    # Bold vertical structural atrium mullions spanning across the East & West bridge faces
    for v_frac in (-0.75, -0.50, -0.25, 0.0, 0.25, 0.50, 0.75):
        for ew_sign in (1.0, -1.0):
            rib_rings: list[list[Vec3]] = []
            for zf in bridge_zs:
                vo = _outer_half_span(zf, base_half, total_h)
                hd = _half_depth_ew(zf, base_half_d, total_h)
                vc = v_frac * (vo - 6.0)
                u_in = ew_sign * (hd - 0.2)
                u_out = ew_sign * (hd + 0.85)
                hw = 0.55
                if ew_sign > 0:
                    ring = [
                        frame.to_enu(u_in, vc - hw, zf),
                        frame.to_enu(u_out, vc - hw, zf),
                        frame.to_enu(u_out, vc + hw, zf),
                        frame.to_enu(u_in, vc + hw, zf),
                    ]
                else:
                    ring = [
                        frame.to_enu(u_in, vc + hw, zf),
                        frame.to_enu(u_out, vc + hw, zf),
                        frame.to_enu(u_out, vc - hw, zf),
                        frame.to_enu(u_in, vc - hw, zf),
                    ]
                rib_rings.append(ring)
            mb.add_loft(rib_rings, "sip_gate_mullion", closed_v=True, cap_start=True, cap_end=True, uv_scale_m=8.0)

    # 3. Sculpted Tapered Arch-Crest Crown Cap (z=280..301.8m)
    crown_zs = [280.0, 284.5, 289.5, 294.5, 298.8, total_h]
    crown_rings: list[list[Vec3]] = []
    for zc in crown_zs:
        vo = _outer_half_span(zc, base_half, total_h)
        hd = _half_depth_ew(zc, base_half_d, total_h)
        crown_rings.append(_leg_ring_ccw(frame, -vo, +vo, hd, zc))

    for i in range(len(crown_rings) - 1):
        # Alternate metallic cap collar and recessed crown skylight bands
        if i in (0, 2, 4):
            mats = ["sip_gate_crown_cap"] * 8
        else:
            mats = [
                "sip_gate_glass_crown",
                "sip_gate_glass_crown",
                "sip_gate_glass_crown",
                "sip_gate_crown_cap",
                "sip_gate_glass_crown",
                "sip_gate_glass_crown",
                "sip_gate_glass_crown",
                "sip_gate_crown_cap",
            ]
        _add_loft_band(mb, crown_rings[i], crown_rings[i + 1], mats, uv_scale_m=10.0)

    # Top roof cap closing cleanly at z=301.8m
    top_ring = crown_rings[-1]
    c_top = frame.to_enu(0.0, 0.0, total_h + 0.3)
    for j in range(len(top_ring)):
        jn = (j + 1) % len(top_ring)
        mb.add_triangle(c_top, top_ring[j], top_ring[jn], "sip_gate_crown_cap")


def _add_flanking_podium_skirts(
    mb: MeshBuilder,
    frame: _GateFrame,
    base_half: float,
    portal_half: float,
    base_half_d: float,
) -> None:
    """Add low terraced architectural plinth skirts around the North & South leg bases.

    Strictly keeps the central portal (|v| < portal_half) 100% open down to plaza level!
    """
    for side in (-1.0, 1.0):
        # Ground plinth wrapping outer flanks of each leg (z=0..11.5m), inset back from portal opening
        v_in = side * (portal_half + 2.5)
        v_out = side * (base_half + 10.5)
        v_mid = 0.5 * (v_in + v_out)
        v_len = abs(v_out - v_in)

        # Tier 1 lower glazed retail plinth (z=0..6.5m)
        pe, pn, _ = frame.to_enu(0.0, v_mid, 0.0)
        mb.add_box(
            pe,
            pn,
            0.0,
            v_len,
            base_half_d * 2.0 + 16.0,
            6.5,
            "sip_gate_glass_ew",
            bearing_deg=frame.axis_bearing,
            top_material="sip_podium_stone",
            uv_scale_m=8.0,
        )
        # Tier 1 overhanging stone/aluminum canopy slab
        mb.add_box(
            pe,
            pn,
            6.5,
            v_len + 2.4,
            base_half_d * 2.0 + 19.0,
            1.1,
            "sip_podium_stone",
            bearing_deg=frame.axis_bearing,
            uv_scale_m=6.0,
        )
        # Tier 2 upper terraced setback podium (z=7.6..13.5m)
        mb.add_box(
            pe,
            pn,
            7.6,
            v_len - 4.0,
            base_half_d * 2.0 + 10.0,
            5.8,
            "sip_gate_spandrel",
            bearing_deg=frame.axis_bearing,
            top_material="sip_podium_stone",
            uv_scale_m=8.0,
        )
        # Tier 2 coping cornice
        mb.add_box(
            pe,
            pn,
            13.4,
            v_len - 2.6,
            base_half_d * 2.0 + 12.0,
            0.9,
            "sip_gate_mullion",
            bearing_deg=frame.axis_bearing,
            uv_scale_m=6.0,
        )


def build_gate_of_the_orient_mesh(cfg: dict[str, Any], ir_dir: Path) -> CustomMeshSpec:
    """Generate multi-material OBJ mesh for Gate of the Orient in world ENU meters."""
    lcfg = {}
    for item in cfg.get("landmarks", []):
        if item.get("id") == "gate_of_the_orient":
            lcfg = item
            break

    ce, cn = [float(v) for v in lcfg.get("center_en_m", [-25.0, 101.0])]
    axis_b = float(lcfg.get("axis_bearing_deg", 348.5))
    total_h = float(lcfg.get("total_height_m", 301.8))
    portal_h = float(lcfg.get("portal_height_m", 228.0))
    portal_half = float(lcfg.get("portal_span_m", 67.0)) * 0.5
    base_half = float(lcfg.get("base_span_m", 176.0)) * 0.5
    base_half_d = float(lcfg.get("base_depth_ew_m", 54.0)) * 0.5

    frame = _GateFrame(ce, cn, axis_b)
    mb = MeshBuilder("gate_of_the_orient")

    # 1. Flanking ground podium skirts (portal completely open!)
    _add_flanking_podium_skirts(mb, frame, base_half, portal_half, base_half_d)

    # 2. TWO separate sculpted tapering tower legs (North & South)
    _add_leg_geometry(mb, frame, +1.0, base_half, portal_half, portal_h, base_half_d, total_h)
    _add_leg_geometry(mb, frame, -1.0, base_half, portal_half, portal_h, base_half_d, total_h)

    # 3. Curved upper connecting bridge + sculpted tapered arch-crest crown cap
    _add_upper_bridge_and_crown(mb, frame, base_half, portal_h, base_half_d, total_h)

    obj_path = ir_dir / "meshes" / "gate_of_the_orient.obj"
    mb.export_obj(obj_path)
    return CustomMeshSpec(
        id="gate_of_the_orient",
        obj_path="meshes/gate_of_the_orient.obj",
        category="landmark",
        source="osm/way/933819302+933819303",
        materials=mb.materials_used,
    )
