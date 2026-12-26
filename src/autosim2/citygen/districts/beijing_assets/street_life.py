"""Procedural Beijing Yizhuang urban street life (`beijing_street_life.obj`):
- Parked bicycles & yellow/cyan shared bikes in stainless racks (`bj_92237740.jpg` & `bj_92237742.jpg`)
- Multi-part static modern sedans & SUVs (`bj_92237741.jpg`, `yizhuang_A_*`, `yizhuang_B_*`, `yizhuang_C_*`)
- Articulated human-scale waiting pedestrians & subway commuters (`1.68-1.76m`, `bj_92237740.jpg`, `bj_125656556.jpg`)
- Beijing bus stop shelter + route totem, dual-compartment recycling trash bins, and perimeter bollards.

All variations use deterministic MD5 seeds derived strictly from stable object IDs (`docs/parallel/README.md`).
"""

from __future__ import annotations

import hashlib
import math
import random
from pathlib import Path
from typing import Any

from autosim2.citygen.coords import bearing_right_en, bearing_unit_en
from autosim2.citygen.districts.beijing_assets.roads_streetscape import (
    HD_BRG,
    INT_HONGDA_S,
    INT_RONGHUA_S,
    RH_BRG,
    RJ_BRG,
    RJ_ORIGIN,
    ST_BRG,
    ST_CENTER,
)
from autosim2.citygen.mesh_builder import MeshBuilder, Vec2, Vec3
from autosim2.citygen.schema import CustomMeshSpec


def _stable_seed(obj_id: str) -> int:
    """Deterministic 32-bit seed derived strictly from stable object ID."""
    return int(hashlib.md5(obj_id.encode("utf-8")).hexdigest()[:8], 16)


def _line_point(origin: Vec2, bearing: float, s: float, offset_right: float = 0.0) -> Vec2:
    fwd = bearing_unit_en(bearing)
    right = bearing_right_en(bearing)
    return (
        origin[0] + fwd[0] * s + right[0] * offset_right,
        origin[1] + fwd[1] * s + right[1] * offset_right,
    )


def _st_point(u: float, r: float) -> Vec2:
    return _line_point(ST_CENTER, ST_BRG, u, r)


def _pt_local(
    cx: float,
    cy: float,
    z0: float,
    fwd: Vec2,
    right: Vec2,
    u_fwd: float,
    v_right: float,
    w_up: float,
) -> Vec3:
    return (
        cx + fwd[0] * u_fwd + right[0] * v_right,
        cy + fwd[1] * u_fwd + right[1] * v_right,
        z0 + w_up,
    )


def _add_horizontal_wheel(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    cz: float,
    axle_right: Vec2,
    fwd: Vec2,
    radius: float,
    width: float,
    tire_mat: str = "metal_dark",
    rim_mat: str = "metal_silver_clad",
    segs: int = 12,
) -> None:
    """Add a horizontal-axle vehicle or bicycle wheel centered at `(cx, cy, cz)`."""
    hw = width * 0.5
    ring_l: list[Vec3] = []
    ring_r: list[Vec3] = []
    rim_l: list[Vec3] = []
    rim_r: list[Vec3] = []
    rim_rad = radius * 0.62

    for k in range(segs):
        ang = 2.0 * math.pi * k / segs
        ca, sa = math.cos(ang), math.sin(ang)
        # Outward radial vector in (fwd, +Z) plane
        dx = fwd[0] * ca
        dy = fwd[1] * ca
        dz = sa
        ring_l.append((cx + dx * radius - axle_right[0] * hw, cy + dy * radius - axle_right[1] * hw, cz + dz * radius))
        ring_r.append((cx + dx * radius + axle_right[0] * hw, cy + dy * radius + axle_right[1] * hw, cz + dz * radius))
        rim_l.append((cx + dx * rim_rad - axle_right[0] * (hw + 0.006), cy + dy * rim_rad - axle_right[1] * (hw + 0.006), cz + dz * rim_rad))
        rim_r.append((cx + dx * rim_rad + axle_right[0] * (hw + 0.006), cy + dy * rim_rad + axle_right[1] * (hw + 0.006), cz + dz * rim_rad))

    # Tire tread + sidewalls (check winding: ring_l -> ring_r along +axle_right)
    # Wait: e1 = along ring (fwd -> +Z), e2 = +axle_right. In ENU, fwd x right = -Z, so (along ring) x (+axle_right):
    # At top (ang=90°, along_ring = -fwd): (-fwd) x (+right) = +Z (OUTWARD)!
    mb.add_loft([ring_l, ring_r], tire_mat, closed_v=True, cap_start=True, cap_end=True, uv_scale_m=0.5)
    # Alloy hubcap discs on both outer faces
    c_l = (cx - axle_right[0] * (hw + 0.008), cy - axle_right[1] * (hw + 0.008), cz)
    c_r = (cx + axle_right[0] * (hw + 0.008), cy + axle_right[1] * (hw + 0.008), cz)
    for k in range(segs):
        kn = (k + 1) % segs
        mb.add_triangle(c_l, rim_l[kn], rim_l[k], rim_mat)
        mb.add_triangle(c_r, rim_r[k], rim_r[kn], rim_mat)


def _add_tube_3d(
    mb: MeshBuilder,
    p0: Vec3,
    p1: Vec3,
    radius: float,
    material: str,
    sides: int = 5,
) -> None:
    """Add a slender 3D tubular strut between `p0` and `p1` (for bicycle frames, handlebars, and limbs)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    if L < 1e-4:
        return
    ux, uy, uz = dx / L, dy / L, dz / L
    if abs(uz) < 0.92:
        ax, ay, az = -uy, ux, 0.0
    else:
        ax, ay, az = 1.0, 0.0, 0.0
    al = math.sqrt(ax * ax + ay * ay + az * az)
    ax, ay, az = ax / al, ay / al, az / al
    bx = uy * az - uz * ay
    by = uz * ax - ux * az
    bz = ux * ay - uy * ax

    r0: list[Vec3] = []
    r1: list[Vec3] = []
    for k in range(sides):
        ang = 2.0 * math.pi * k / sides
        ca, sa = math.cos(ang), math.sin(ang)
        ox = radius * (ca * ax + sa * bx)
        oy = radius * (ca * ay + sa * by)
        oz = radius * (ca * az + sa * bz)
        r0.append((p0[0] + ox, p0[1] + oy, p0[2] + oz))
        r1.append((p1[0] + ox, p1[1] + oy, p1[2] + oz))
    mb.add_loft([r0, r1], material, closed_v=True, cap_start=True, cap_end=True, uv_scale_m=0.4)


def _add_parked_bicycle(
    mb: MeshBuilder,
    bike_id: str,
    cx: float,
    cy: float,
    z_surface: float,
    bearing_deg: float,
    frame_mat: str = "bike_yellow",
) -> None:
    """Build a detailed parked Beijing shared bike / commuter bicycle (`L=1.72m, H=1.04m`, grounded at `z_surface`)."""
    rng = random.Random(_stable_seed(bike_id))
    brg = bearing_deg + rng.uniform(-5.5, 5.5)
    fwd = bearing_unit_en(brg)
    right = bearing_right_en(brg)

    def pt(u: float, r: float, z: float) -> Vec3:
        return _pt_local(cx, cy, z_surface, fwd, right, u, r, z)

    wheel_r = 0.31
    # Rear & front wheels grounded cleanly (`cz = z_surface + wheel_r - 0.005`)
    rear_c = pt(-0.54, 0.0, wheel_r - 0.005)
    front_c = pt(+0.54, 0.0, wheel_r - 0.005)
    _add_horizontal_wheel(mb, rear_c[0], rear_c[1], rear_c[2], right, fwd, radius=wheel_r, width=0.052, segs=10)
    _add_horizontal_wheel(mb, front_c[0], front_c[1], front_c[2], right, fwd, radius=wheel_r, width=0.052, segs=10)

    # Key bicycle frame joints
    bb = pt(-0.08, 0.0, 0.30)          # bottom bracket crank
    seat_cluster = pt(-0.24, 0.0, 0.72)
    head_lo = pt(+0.38, 0.0, 0.62)
    head_hi = pt(+0.34, 0.0, 0.80)
    saddle_pt = pt(-0.28, 0.0, 0.88)
    stem_top = pt(+0.31, 0.0, 0.99)

    # Tubular diamond/step-through frame (`bike_yellow`, `bike_cyan`, or `metal_dark`)
    _add_tube_3d(mb, bb, seat_cluster, 0.024, frame_mat)
    _add_tube_3d(mb, bb, head_lo, 0.028, frame_mat)
    _add_tube_3d(mb, seat_cluster, head_hi, 0.022, frame_mat)
    _add_tube_3d(mb, head_lo, head_hi, 0.026, frame_mat)
    for side in (-1.0, 1.0):
        rear_drop = pt(-0.54, side * 0.04, wheel_r)
        front_drop = pt(+0.54, side * 0.04, wheel_r)
        _add_tube_3d(mb, bb, rear_drop, 0.016, frame_mat)
        _add_tube_3d(mb, seat_cluster, rear_drop, 0.015, frame_mat)
        _add_tube_3d(mb, head_lo, front_drop, 0.018, frame_mat)

    # Chrome seatpost, dark saddle, stem, handlebars & front commuter basket
    _add_tube_3d(mb, seat_cluster, saddle_pt, 0.016, "metal_silver_clad")
    mb.add_box(saddle_pt[0], saddle_pt[1], saddle_pt[2] - 0.02, 0.25, 0.14, 0.055, "metal_dark", bearing_deg=brg)

    _add_tube_3d(mb, head_hi, stem_top, 0.017, "metal_silver_clad")
    hb_l = pt(+0.28, -0.28, 1.01)
    hb_r = pt(+0.28, +0.28, 1.01)
    _add_tube_3d(mb, hb_l, stem_top, 0.015, "metal_silver_clad")
    _add_tube_3d(mb, stem_top, hb_r, 0.015, "metal_silver_clad")
    # Front basket (`共享单车车筐`)
    bsk = pt(+0.45, 0.0, 0.74)
    mb.add_box(bsk[0], bsk[1], bsk[2], 0.24, 0.30, 0.18, "metal_dark", bearing_deg=brg)
    # Grounded kickstand
    _add_tube_3d(mb, bb, pt(-0.14, -0.16, -0.01), 0.012, "metal_dark")


def _add_bike_parking_rack_group(
    mb: MeshBuilder,
    group_id: str,
    origin: Vec2,
    row_bearing: float,
    bike_bearing: float,
    z_surface: float,
    count: int,
    spacing: float = 0.76,
    replace_a1: bool = False,
    separate_bikes: bool = False,
) -> None:
    """Add a neat row of parked shared & commuter bicycles in a stainless wheel-slot rack + white ground box."""
    row_len = count * spacing + 0.6
    mid_e, mid_n = _line_point(origin, row_bearing, (count - 1) * spacing * 0.5)

    # White painted pavement bicycle parking zone border (`非机动车停放框`)
    fwd = bearing_unit_en(row_bearing)
    right = bearing_right_en(row_bearing)
    bw = 1.95
    if group_id == "bj:bikes:forecourt_a1_flank" and replace_a1:
        import json

        lw = 0.085
        # Non-overlapping mitered thermoplastic white parking border + subtle recessed paver-joint shadow lip
        for r_edge in (-bw * 0.5, +bw * 0.5):
            pe, pn = mid_e + right[0] * r_edge, mid_n + right[1] * r_edge
            mb.add_box(pe, pn, z_surface, row_len + lw + 0.018, lw + 0.018, 0.0010, "a1_contact_penumbra", bearing_deg=row_bearing)
            mb.add_box(pe, pn, z_surface, row_len + lw, lw, 0.0032, "a1_bike_marking_white", bearing_deg=row_bearing)
        for u_edge in (-row_len * 0.5, +row_len * 0.5):
            pe, pn = mid_e + fwd[0] * u_edge, mid_n + fwd[1] * u_edge
            mb.add_box(pe, pn, z_surface, lw + 0.018, bw - lw + 0.018, 0.0009, "a1_contact_penumbra", bearing_deg=row_bearing)
            mb.add_box(pe, pn, z_surface, lw, bw - lw, 0.0032, "a1_bike_marking_white", bearing_deg=row_bearing)
        # Inward thermoplastic corner alignment ticks inside the 4 bay corners
        for s_u in (-1.0, 1.0):
            for s_r in (-1.0, 1.0):
                ce = mid_e + fwd[0] * (s_u * (row_len * 0.5 - 0.16)) + right[0] * (s_r * (bw * 0.5 - 0.16))
                cn = mid_n + fwd[1] * (s_u * (row_len * 0.5 - 0.16)) + right[1] * (s_r * (bw * 0.5 - 0.16))
                mb.add_box(
                    ce - fwd[0] * (s_u * 0.06),
                    cn - fwd[1] * (s_u * 0.06),
                    z_surface,
                    0.18,
                    0.042,
                    0.0030,
                    "a1_bike_marking_white",
                    bearing_deg=row_bearing,
                )

        # Brushed-stainless tubular wheel-stopper rail centered at 0.81 m (leaves >= 7.4 cm front-wheel clearance)
        stop_r = 0.81
        rail_half = (row_len - 0.36) * 0.5  # 4.02 m
        rc_e, rc_n = _line_point((mid_e, mid_n), row_bearing, 0.0, stop_r)
        p_rail_a = (rc_e - fwd[0] * (rail_half - 0.04), rc_n - fwd[1] * (rail_half - 0.04), z_surface + 0.042)
        p_rail_b = (rc_e + fwd[0] * (rail_half - 0.04), rc_n + fwd[1] * (rail_half - 0.04), z_surface + 0.042)
        _add_tapered_tube_3d(mb, p_rail_a, p_rail_b, 0.022, 0.022, "a1_stopper_stainless", sides=12)
        p_tie_a = (rc_e - fwd[0] * (rail_half - 0.04), rc_n - fwd[1] * (rail_half - 0.04), z_surface + 0.020)
        p_tie_b = (rc_e + fwd[0] * (rail_half - 0.04), rc_n + fwd[1] * (rail_half - 0.04), z_surface + 0.020)
        _add_tapered_tube_3d(mb, p_tie_a, p_tie_b, 0.010, 0.010, "a1_stopper_stainless", sides=10)

        # 7 grounded vertical stanchions with dark rubber gaskets, beveled anchor flanges & 4 stainless hex bolts
        n_posts = 7
        for ip in range(n_posts):
            u_p = -rail_half + (2.0 * rail_half) * ip / (n_posts - 1)
            pe, pn = rc_e + fwd[0] * u_p, rc_n + fwd[1] * u_p
            if ip in (0, n_posts - 1):
                s_end = -1.0 if ip == 0 else 1.0
                p_in = (rc_e + fwd[0] * (s_end * (rail_half - 0.04)), rc_n + fwd[1] * (s_end * (rail_half - 0.04)), z_surface + 0.042)
                p_mid = (rc_e + fwd[0] * (s_end * (rail_half - 0.012)), rc_n + fwd[1] * (s_end * (rail_half - 0.012)), z_surface + 0.035)
                p_dn = (pe, pn, z_surface + 0.004)
                _add_tapered_tube_3d(mb, p_in, p_mid, 0.022, 0.021, "a1_stopper_stainless", sides=12)
                _add_tapered_tube_3d(mb, p_mid, p_dn, 0.021, 0.020, "a1_stopper_stainless", sides=12)
            else:
                _add_tapered_tube_3d(mb, (pe, pn, z_surface + 0.004), (pe, pn, z_surface + 0.043), 0.017, 0.017, "a1_stopper_stainless", sides=10)
            mb.add_cylinder(pe, pn, z_surface, 0.048, 0.048, 0.0012, "a1_contact_umbra", segments=12)
            mb.add_cylinder(pe, pn, z_surface + 0.0012, 0.038, 0.035, 0.0052, "a1_stopper_flange_dark", segments=12)
            for b_ang in (0.25 * math.pi, 0.75 * math.pi, 1.25 * math.pi, 1.75 * math.pi):
                bx = pe + (fwd[0] * math.cos(b_ang) + right[0] * math.sin(b_ang)) * 0.026
                by = pn + (fwd[1] * math.cos(b_ang) + right[1] * math.sin(b_ang)) * 0.026
                mb.add_cylinder(bx, by, z_surface + 0.0062, 0.0048, 0.0045, 0.0032, "a1_stopper_stainless", segments=6)

        # Grounded two-tier micro-contact occlusion pads under all 10 Group A front tires, rear tires & left kickstands
        kit_json = Path(__file__).resolve().parents[5] / "assets/street/A1-cycle-v01/group_a.json"
        if kit_json.is_file():
            grp = json.loads(kit_json.read_text(encoding="utf-8"))
            for act in grp.get("props", []):
                bx0, by0 = float(act["position_en_m"][0]), float(act["position_en_m"][1])
                b_brg = float(act["bearing_deg"])
                b_fwd = bearing_unit_en(b_brg)
                b_rgt = bearing_right_en(b_brg)
                for u_loc, r_loc, plen, pwid, ulen, uwid in (
                    (+0.5401, 0.0000, 0.165, 0.052, 0.112, 0.028),
                    (-0.5399, 0.0000, 0.165, 0.052, 0.112, 0.028),
                    (-0.3750, -0.1820, 0.074, 0.050, 0.046, 0.026),
                ):
                    ce = bx0 + b_fwd[0] * u_loc + b_rgt[0] * r_loc
                    cn = by0 + b_fwd[1] * u_loc + b_rgt[1] * r_loc
                    mb.add_cylinder(ce, cn, z_surface, 1.0, 1.0, 0.0006, "a1_contact_penumbra", segments=10) if False else None
                    # Oriented octagonal contact pads (zero square corners!)
                    for tier_mat, hl, hw_p, hz in (
                        ("a1_contact_penumbra", plen * 0.5, pwid * 0.5, 0.0006),
                        ("a1_contact_umbra", ulen * 0.5, uwid * 0.5, 0.0011),
                    ):
                        ring_top: list[Vec3] = []
                        for k_ang in range(10):
                            ang = 2.0 * math.pi * k_ang / 10.0
                            # CCW in ENU (right -> fwd) gives +Z upward normal
                            du_p = math.sin(ang) * hl
                            dr_p = math.cos(ang) * hw_p
                            ring_top.append((ce + b_fwd[0] * du_p + b_rgt[0] * dr_p, cn + b_fwd[1] * du_p + b_rgt[1] * dr_p, z_surface + hz))
                        c_top = (ce, cn, z_surface + hz)
                        for k_ang in range(10):
                            mb.add_triangle(c_top, ring_top[k_ang], ring_top[(k_ang + 1) % 10], tier_mat)
        return

    for r_edge in (-bw * 0.5, +bw * 0.5):
        pe, pn = mid_e + right[0] * r_edge, mid_n + right[1] * r_edge
        mb.add_box(pe, pn, z_surface, row_len, 0.08, 0.004, "road_marking_white", bearing_deg=row_bearing)
    for u_edge in (-row_len * 0.5, +row_len * 0.5):
        pe, pn = mid_e + fwd[0] * u_edge, mid_n + fwd[1] * u_edge
        mb.add_box(pe, pn, z_surface, 0.08, bw, 0.004, "road_marking_white", bearing_deg=row_bearing)

    if separate_bikes:
        # The reusable detailed cycle has a 0.72 m front reach.
        xy=_line_point((mid_e,mid_n),bike_bearing,.825)
        mb.add_box(*xy,z_surface,row_len-.3,.054,.045,"metal_silver_clad",bearing_deg=row_bearing)
        return
    # Low stainless-steel wheel-holder base bar along front wheel line
    bf_fwd = bearing_unit_en(bike_bearing)
    rack_e = mid_e + bf_fwd[0] * 0.52
    rack_n = mid_n + bf_fwd[1] * 0.52
    mb.add_box(rack_e, rack_n, z_surface - 0.01, row_len - 0.3, 0.08, 0.06, "metal_silver_clad", bearing_deg=row_bearing)

    palette = ("bike_yellow", "bike_yellow", "bike_cyan", "bike_cyan", "metal_dark", "bike_yellow", "bike_cyan")
    for i in range(count):
        bid = f"{group_id}:bike_{i:02d}"
        rng = random.Random(_stable_seed(bid))
        # Leave an occasional natural 1-slot gap so rack looks organically used, not soldier-cloned
        if count >= 7 and i == 4 and rng.random() < 0.65:
            continue
        be, bn = _line_point(origin, row_bearing, i * spacing + rng.uniform(-0.04, 0.04))
        fmat = palette[(i + _stable_seed(group_id)) % len(palette)]
        _add_parked_bicycle(mb, bid, be, bn, z_surface, bike_bearing, frame_mat=fmat)


def _add_static_vehicle(
    mb: MeshBuilder,
    veh_id: str,
    cx: float,
    cy: float,
    z_road: float,
    bearing_deg: float,
    paint_mat: str = "car_paint_black",
    kind: str = "sedan",
) -> None:
    """Build a sculpted multi-part modern sedan or SUV (`bj_92237741.jpg`, `yizhuang_B_*`, `yizhuang_C_*`)
    with lofted body profile, dark-glass greenhouse cabin, painted roof & pillars, 4 alloy wheels,
    radiator grille, LED headlamps, and glowing red taillights.
    """
    _ = _stable_seed(veh_id)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)
    is_suv = kind == "suv"

    L = 4.78 if not is_suv else 4.72
    W = 1.88 if not is_suv else 1.94
    hw = W * 0.5
    wheel_r = 0.34 if not is_suv else 0.37

    def pt(u: float, r: float, z: float) -> Vec3:
        return _pt_local(cx, cy, z_road, fwd, right, u, r, z)

    # 1. Four grounded rubber tires with silver alloy rims
    wb_f = L * 0.305
    wb_r = -L * 0.295
    for u_ax in (wb_r, wb_f):
        for s_side in (-1.0, 1.0):
            wc = pt(u_ax, s_side * (hw - 0.11), wheel_r - 0.005)
            _add_horizontal_wheel(mb, wc[0], wc[1], wc[2], right, fwd, radius=wheel_r, width=0.23, segs=14)

    # 2. Lofted sculpted lower car body (from rear bumper `-L/2` to front bumper `+L/2`)
    #    Notice CCW ring in (right, z) plane looking along +fwd:
    #    Earlier verified in `station_viaduct.py`: bottom-right -> bottom-left -> top-left -> top-right gives outward normals!
    def body_ring(u: float, z_lo: float, z_belt: float, w_scale: float = 1.0, taper_top: float = 0.95) -> list[Vec3]:
        hwb = hw * w_scale
        hwt = hwb * taper_top
        z_mid = (z_lo + z_belt) * 0.54
        return [
            pt(u, +hwb * 0.94, z_lo),
            pt(u, -hwb * 0.94, z_lo),
            pt(u, -hwb, z_mid),
            pt(u, -hwt, z_belt),
            pt(u, +hwt, z_belt),
            pt(u, +hwb, z_mid),
        ]

    z_under = 0.19 if not is_suv else 0.23
    z_hood = 0.80 if not is_suv else 0.92
    z_belt = 0.94 if not is_suv else 1.08
    body_stations = [
        (-L * 0.50, z_under + 0.07, z_belt - 0.10, 0.88),
        (-L * 0.44, z_under + 0.02, z_belt + 0.02, 0.98),
        (-L * 0.15, z_under, z_belt + 0.02, 1.00),
        (+L * 0.16, z_under, z_belt - 0.02, 1.00),
        (+L * 0.42, z_under + 0.02, z_hood, 0.97),
        (+L * 0.50, z_under + 0.06, z_hood - 0.14, 0.86),
    ]
    mb.add_loft(
        [body_ring(u, zlo, zhi, ws) for u, zlo, zhi, ws in body_stations],
        paint_mat,
        closed_v=True,
        cap_start=True,
        cap_end=True,
        uv_scale_m=2.0,
    )

    # 3. Tapered dark-glass greenhouse cabin (`window_dark_glass`) + body-colored roof cap
    z_roof = 1.45 if not is_suv else 1.68
    cab_rear_base = -L * 0.37 if not is_suv else -L * 0.45
    cab_rear_top = -L * 0.20 if not is_suv else -L * 0.36
    cab_front_top = +L * 0.07
    cab_front_base = +L * 0.23

    def cab_ring(u_bot: float, u_top: float, frac: float, w_fac: float) -> list[Vec3]:
        u = u_bot + (u_top - u_bot) * frac
        z = (z_belt - 0.03) + (z_roof - z_belt) * frac
        chw = hw * w_fac
        return [
            pt(u, +chw, z),
            pt(u, -chw, z),
        ]

    # Build 4-sided cabin frustum (`window_dark_glass` on sides/windshield/rear, `paint_mat` on roof!)
    cb_rl = pt(cab_rear_base, -hw * 0.86, z_belt - 0.02)
    cb_rr = pt(cab_rear_base, +hw * 0.86, z_belt - 0.02)
    cb_fl = pt(cab_front_base, -hw * 0.86, z_belt - 0.04)
    cb_fr = pt(cab_front_base, +hw * 0.86, z_belt - 0.04)

    ct_rl = pt(cab_rear_top, -hw * 0.72, z_roof - 0.03)
    ct_rr = pt(cab_rear_top, +hw * 0.72, z_roof - 0.03)
    ct_fl = pt(cab_front_top, -hw * 0.71, z_roof - 0.03)
    ct_fr = pt(cab_front_top, +hw * 0.71, z_roof - 0.03)

    # Front windshield (+fwd), rear window (-fwd), left & right side glass
    mb.add_quad(cb_fr, cb_fl, ct_fl, ct_fr, "window_dark_glass")
    mb.add_quad(cb_rl, cb_rr, ct_rr, ct_rl, "window_dark_glass")
    mb.add_quad(cb_fl, cb_rl, ct_rl, ct_fl, "window_dark_glass")
    mb.add_quad(cb_rr, cb_fr, ct_fr, ct_rr, "window_dark_glass")

    # Painted roof panel crowning the cabin + subtle B-pillar trim
    roof_len = cab_front_top - cab_rear_top + 0.08
    roof_u = (cab_front_top + cab_rear_top) * 0.5
    rc = pt(roof_u, 0.0, z_roof - 0.04)
    mb.add_box(rc[0], rc[1], rc[2], roof_len, W * 0.73, 0.055, paint_mat, bearing_deg=bearing_deg)
    _ = cab_ring

    # Side wing mirrors
    for s_side in (-1.0, 1.0):
        mc = pt(+L * 0.16, s_side * (hw + 0.06), z_belt + 0.05)
        mb.add_box(mc[0], mc[1], mc[2], 0.18, 0.13, 0.10, paint_mat, bearing_deg=bearing_deg)

    # 4. Front dark radiator grille, white LED headlamps, glowing red taillights & blue CN license plates!
    fg = pt(+L * 0.502, 0.0, z_under + 0.15)
    mb.add_box(fg[0], fg[1], fg[2], 0.04, W * 0.46, 0.24, "metal_dark", bearing_deg=bearing_deg)
    fp = pt(+L * 0.506, 0.0, z_under + 0.18)
    mb.add_box(fp[0], fp[1], fp[2], 0.02, 0.44, 0.14, "sign_blue", bearing_deg=bearing_deg)
    rp = pt(-L * 0.504, 0.0, z_under + 0.34)
    mb.add_box(rp[0], rp[1], rp[2], 0.02, 0.44, 0.14, "sign_blue", bearing_deg=bearing_deg)

    for s_side in (-1.0, 1.0):
        hl = pt(+L * 0.495, s_side * (hw * 0.62), z_hood - 0.22)
        mb.add_box(hl[0], hl[1], hl[2], 0.06, 0.34, 0.12, "guardrail_white", bearing_deg=bearing_deg)
        tl = pt(-L * 0.496, s_side * (hw * 0.60), z_belt - 0.22)
        mb.add_box(tl[0], tl[1], tl[2], 0.05, 0.38, 0.11, "traffic_light_red", bearing_deg=bearing_deg)


def _add_tapered_tube_3d(
    mb: MeshBuilder,
    p0: Vec3,
    p1: Vec3,
    r0: float,
    r1: float,
    material: str,
    sides: int = 10,
) -> None:
    """Add a smooth tapered 3D limb segment between `p0` (`r0`) and `p1` (`r1`)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    if L < 1e-4:
        return
    ux, uy, uz = dx / L, dy / L, dz / L
    if abs(uz) < 0.92:
        ax, ay, az = -uy, ux, 0.0
    else:
        ax, ay, az = 1.0, 0.0, 0.0
    al = math.sqrt(ax * ax + ay * ay + az * az)
    ax, ay, az = ax / al, ay / al, az / al
    bx = uy * az - uz * ay
    by = uz * ax - ux * az
    bz = ux * ay - uy * ax

    ring0: list[Vec3] = []
    ring1: list[Vec3] = []
    for k in range(sides):
        ang = 2.0 * math.pi * k / sides
        ca, sa = math.cos(ang), math.sin(ang)
        nx = ca * ax + sa * bx
        ny = ca * ay + sa * by
        nz = ca * az + sa * bz
        ring0.append((p0[0] + r0 * nx, p0[1] + r0 * ny, p0[2] + r0 * nz))
        ring1.append((p1[0] + r1 * nx, p1[1] + r1 * ny, p1[2] + r1 * nz))
    mb.add_loft([ring0, ring1], material, closed_v=True, cap_start=True, cap_end=True, uv_scale_m=0.5)


def _add_pedestrian_figure(
    mb: MeshBuilder,
    ped_id: str,
    cx: float,
    cy: float,
    z_surface: float,
    facing_bearing: float,
    top_mat: str = "ped_cloth_light",
    pants_mat: str = "ped_cloth_dark",
    walking: bool = True,
) -> None:
    """Build a natural, well-proportioned human-scale (`1.68-1.76m`) architectural commuter figure
    with tapered trousers (no stilt gap), 10-sided sculpted jacket/shoulders/collar, bent elbows,
    and smooth head/hair (`bj_92237740.jpg`, `bj_125656556.jpg`, `C-near` close-up safe!).
    """
    rng = random.Random(_stable_seed(ped_id))
    total_h = rng.uniform(1.68, 1.76)
    sc = total_h / 1.72
    fwd = bearing_unit_en(facing_bearing)
    right = bearing_right_en(facing_bearing)

    def pt(u: float, r: float, z: float) -> Vec3:
        return _pt_local(cx, cy, z_surface, fwd, right, u * sc, r * sc, z * sc)

    stride = rng.uniform(0.08, 0.135) if walking else 0.015
    hip_z = 0.87
    sh_z = 1.40

    # 1. Grounded sculpted shoes (`z_surface - 0.008m`) + naturally spaced tapered trouser legs (no wide stilt gap!)
    for s_side, u_step in ((-1.0, +stride), (+1.0, -stride)):
        shoe_brg = (facing_bearing + s_side * 4.5) % 360.0
        heel = pt(u_step - 0.03, s_side * 0.072, 0.025)
        toe = pt(u_step + 0.07, s_side * 0.076, 0.020)
        mb.add_box(heel[0], heel[1], z_surface - 0.008, 0.15 * sc, 0.088 * sc, 0.068 * sc, "metal_dark", bearing_deg=shoe_brg)
        mb.add_box(toe[0], toe[1], z_surface - 0.008, 0.12 * sc, 0.080 * sc, 0.048 * sc, "metal_dark", bearing_deg=shoe_brg)

        ankle = pt(u_step * 0.90, s_side * 0.072, 0.062)
        knee = pt(u_step * 0.45 + 0.02, s_side * 0.068, 0.46)
        hip = pt(0.0, s_side * 0.062, hip_z)
        _add_tapered_tube_3d(mb, ankle, knee, 0.049 * sc, 0.063 * sc, pants_mat, sides=10)
        _add_tapered_tube_3d(mb, knee, hip, 0.063 * sc, 0.079 * sc, pants_mat, sides=10)

    # 10-sided elliptical pelvis/trouser-seat bridge (`z = 0.78..0.89`) eliminating any crotch slit
    def torso_ellipse_ring(z_val: float, rx_fwd: float, ry_right: float, u_off: float = 0.0, sides: int = 12) -> list[Vec3]:
        # CCW from above in ENU (`right -> fwd -> -right -> -fwd`) gives outward normals for increasing Z!
        ring: list[Vec3] = []
        for k in range(sides):
            ang = 2.0 * math.pi * k / sides
            # k=0 -> +right, k=pi/2 -> +fwd
            r_v = math.cos(ang) * ry_right
            u_v = u_off + math.sin(ang) * rx_fwd
            ring.append(pt(u_v, r_v, z_val))
        return ring

    mb.add_loft(
        [
            torso_ellipse_ring(0.77, 0.095, 0.142),
            torso_ellipse_ring(0.86, 0.102, 0.150),
        ],
        pants_mat,
        closed_v=True,
        cap_start=True,
        cap_end=True,
        uv_scale_m=0.5,
    )

    # 2. Smooth 12-sided sculpted jacket/shirt torso (`top_mat`) with natural waist taper & rounded shoulders
    mb.add_loft(
        [
            torso_ellipse_ring(0.83, 0.108, 0.158),
            torso_ellipse_ring(1.02, 0.102, 0.152),
            torso_ellipse_ring(1.25, 0.114, 0.188),
            torso_ellipse_ring(sh_z - 0.02, 0.102, 0.194),
            torso_ellipse_ring(sh_z + 0.03, 0.072, 0.112),
        ],
        top_mat,
        closed_v=True,
        cap_start=True,
        cap_end=True,
        uv_scale_m=0.6,
    )

    # 3. Rounded shoulder caps + naturally bent tapered sleeves & ellipsoid hands
    for s_side, arm_swing in ((-1.0, -stride * 0.80), (+1.0, +stride * 0.80)):
        sh_pt = pt(0.0, s_side * 0.182, sh_z - 0.045)
        mb._add_ellipsoid(sh_pt[0], sh_pt[1], sh_pt[2], 0.058 * sc, 0.058 * sc, 0.058 * sc, top_mat, lat_segs=4, lon_segs=8)
        elbow = pt(arm_swing * 0.35 - 0.02, s_side * 0.212, 1.13)
        wrist = pt(arm_swing + 0.05, s_side * 0.198, 0.88)
        _add_tapered_tube_3d(mb, sh_pt, elbow, 0.053 * sc, 0.043 * sc, top_mat, sides=8)
        _add_tapered_tube_3d(mb, elbow, wrist, 0.043 * sc, 0.034 * sc, top_mat, sides=8)
        hand = pt(arm_swing + 0.06, s_side * 0.196, 0.845)
        mb._add_ellipsoid(hand[0], hand[1], hand[2], 0.032 * sc, 0.026 * sc, 0.042 * sc, "office_facade_warm", lat_segs=4, lon_segs=6)

    # Soft rounded commuter shoulder bag / daypack on ~30% of figures (skipped on close-up `a1_entry_02` for clean jacket contour!)
    if "a1_entry_02" not in ped_id and rng.random() < 0.32:
        bp = pt(-0.125, 0.0, 1.16)
        mb._add_ellipsoid(bp[0], bp[1], bp[2], 0.072 * sc, 0.125 * sc, 0.165 * sc, "metal_dark", lat_segs=5, lon_segs=10)

    # 4. Collar, neck, smooth head & natural hair volume
    _add_tapered_tube_3d(mb, pt(0.0, 0.0, sh_z + 0.01), pt(0.008, 0.0, 1.495), 0.050 * sc, 0.044 * sc, "office_facade_warm", sides=8)
    head_c = pt(0.012, 0.0, 1.590)
    mb._add_ellipsoid(head_c[0], head_c[1], head_c[2], 0.092 * sc, 0.086 * sc, 0.112 * sc, "office_facade_warm", lat_segs=6, lon_segs=12)
    hair_c = pt(-0.006, 0.0, 1.622)
    mb._add_ellipsoid(hair_c[0], hair_c[1], hair_c[2], 0.096 * sc, 0.091 * sc, 0.092 * sc, "metal_dark", lat_segs=5, lon_segs=12)


def _add_bus_stop_shelter_and_totem(
    mb: MeshBuilder,
    origin: Vec2,
    road_bearing: float,
    s_center: float,
    offset_right: float,
    z_surface: float = 0.160,
) -> None:
    """Build a modern Beijing Yizhuang stainless-and-glass bus shelter + route totem (`公交候车亭与站牌`)."""
    cx, cy = _line_point(origin, road_bearing, s_center, offset_right)
    fwd = bearing_unit_en(road_bearing)
    right = bearing_right_en(road_bearing)

    # 4 stainless support columns (`L=7.2m`, `H=2.75m`)
    for u in (-3.2, -1.0, +1.2, +3.2):
        pe = cx + fwd[0] * u + right[0] * 0.45
        pn = cy + fwd[1] * u + right[1] * 0.45
        mb.add_cylinder(pe, pn, z_surface - 0.03, 0.07, 0.065, 2.72, "metal_silver_clad", segments=8)

    # Cantilevered flat dark-silver roof canopy projecting toward curb
    rc_e = cx - right[0] * 0.12
    rc_n = cy - right[1] * 0.12
    mb.add_box(rc_e, rc_n, z_surface + 2.66, 7.6, 1.65, 0.14, "office_facade_dark", bearing_deg=road_bearing, top_material="metal_silver_clad", bottom=True)

    # Tempered glass back wind-screen + advertising lightbox + stainless commuter bench
    bg_e = cx + right[0] * 0.45
    bg_n = cy + right[1] * 0.45
    mb.add_box(bg_e, bg_n, z_surface + 0.30, 4.2, 0.06, 2.25, "canopy_glass_sky", bearing_deg=road_bearing)
    ad_e = cx + fwd[0] * 2.2 + right[0] * 0.45
    ad_n = cy + fwd[1] * 2.2 + right[1] * 0.45
    mb.add_box(ad_e, ad_n, z_surface + 0.25, 1.75, 0.22, 2.30, "metal_dark", bearing_deg=road_bearing)
    mb.add_box(ad_e, ad_n, z_surface + 0.42, 1.55, 0.25, 1.92, "sign_blue", bearing_deg=road_bearing)

    bn_e = cx - fwd[0] * 1.1 + right[0] * 0.12
    bn_n = cy - fwd[1] * 1.1 + right[1] * 0.12
    mb.add_box(bn_e, bn_n, z_surface + 0.44, 3.2, 0.42, 0.06, "metal_silver_clad", bearing_deg=road_bearing)
    for leg_u in (-1.2, 0.0, +1.2):
        le = bn_e + fwd[0] * leg_u
        ln = bn_n + fwd[1] * leg_u
        mb.add_box(le, ln, z_surface - 0.02, 0.08, 0.34, 0.46, "metal_dark", bearing_deg=road_bearing)

    # Freestanding Beijing red-header bus route totem (`荣京东街站 公交站牌`) beside shelter
    te, tn = _line_point(origin, road_bearing, s_center + 4.9, offset_right - 0.45)
    mb.add_box(te, tn, z_surface - 0.02, 0.16, 0.56, 2.15, "metal_silver_clad", bearing_deg=road_bearing)
    mb.add_box(te, tn, z_surface + 2.13, 0.18, 0.60, 0.32, "brick_red_panel", bearing_deg=road_bearing)


def _add_recycling_trash_bin(
    mb: MeshBuilder,
    e: float,
    n: float,
    z_surface: float,
    bearing_deg: float,
) -> None:
    """Add a Beijing dual-compartment stainless & blue/green recycling street bin (`分类垃圾桶`)."""
    fwd = bearing_unit_en(bearing_deg)
    mb.add_box(e, n, z_surface - 0.02, 0.88, 0.38, 0.08, "metal_dark", bearing_deg=bearing_deg)
    for side_u, bmat in ((-0.21, "sign_blue"), (+0.21, "foliage_dark")):
        be = e + fwd[0] * side_u
        bn = n + fwd[1] * side_u
        mb.add_box(be, bn, z_surface + 0.06, 0.36, 0.34, 0.72, bmat, bearing_deg=bearing_deg)
    mb.add_box(e, n, z_surface + 0.80, 0.96, 0.44, 0.06, "metal_dark", bearing_deg=bearing_deg, top_material="metal_silver_clad")
    for side_u in (-0.42, +0.42):
        pe = e + fwd[0] * side_u
        pn = n + fwd[1] * side_u
        mb.add_box(pe, pn, z_surface + 0.06, 0.05, 0.05, 0.76, "metal_silver_clad", bearing_deg=bearing_deg)


def _add_perimeter_bollard(mb: MeshBuilder, e: float, n: float, z_surface: float = 0.160) -> None:
    """Add a grounded granite-and-stainless reflective forecourt bollard (`阻车桩`)."""
    mb.add_cylinder(e, n, z_surface - 0.03, 0.135, 0.125, 0.12, "metal_dark", segments=10)
    mb.add_cylinder(e, n, z_surface + 0.09, 0.115, 0.108, 0.56, "curb_granite", segments=10)
    mb.add_cylinder(e, n, z_surface + 0.56, 0.113, 0.113, 0.06, "road_marking_yellow", segments=10)
    mb.add_cylinder(e, n, z_surface + 0.65, 0.110, 0.085, 0.08, "metal_silver_clad", segments=10)


def build_street_life_mesh(cfg: dict[str, Any], ir_dir: Path) -> CustomMeshSpec:
    """Build deterministic urban street life mesh (`meshes/beijing_street_life.obj`)."""
    _ = cfg
    mb = MeshBuilder("beijing_street_life")
    rh_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S)
    hd_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_HONGDA_S)

    # =========================================================================
    # 1. PARKED BICYCLES & SHARED BIKES IN RACKS (`bj_92237740.jpg` & `bj_92237742.jpg`)
    #    Positioned neatly on the sidewalk/forecourt flanks leaving Exit A1 promenade 100% open!
    # =========================================================================
    # Group A: Forecourt right/SE flank of Exit A1 wrap-around steps (`bj_92237740.jpg` bottom-right, visible in View C & `shift`!)
    _add_bike_parking_rack_group(
        mb,
        "bj:bikes:forecourt_a1_flank",
        origin=_st_point(-46.0, 22.8),
        row_bearing=ST_BRG,
        bike_bearing=(ST_BRG + 90.0) % 360.0,
        z_surface=0.160,
        count=10,
        spacing=0.78,
        replace_a1=bool(cfg.get("a1_finish") and cfg.get("a1_cycle_preview")),
    )
    # Group B: Secondary commuter e-bike/shared-bike rack further SE past the wrap-around steps (`ST(u)=-26..-18, ST(r)=17.4`)
    _add_bike_parking_rack_group(
        mb,
        "bj:bikes:forecourt_sw_mid",
        origin=_st_point(-27.0, 17.6),
        row_bearing=ST_BRG,
        bike_bearing=(ST_BRG + 90.0) % 360.0,
        z_surface=0.160,
        count=9,
        separate_bikes=bool(cfg.get("a1_street_r17")),
        spacing=0.78,
    )
    # Group C: Hongda Middle Rd × Rongjing corner sidewalk shared bikes (`bj_92237742.jpg` bottom-right!)
    _add_bike_parking_rack_group(
        mb,
        "bj:bikes:hongda_corner",
        origin=_line_point(hd_center, HD_BRG, 24.0, 13.1),
        row_bearing=HD_BRG,
        bike_bearing=(HD_BRG - 90.0) % 360.0,
        z_surface=0.160,
        count=8,
        separate_bikes=bool(cfg.get("a1_street_r17")),
        spacing=0.76,
    )
    # Group D: Rongjing East St SE sidewalk amenity zone near bus shelter (`visible in View A & A-near`)
    _add_bike_parking_rack_group(
        mb,
        "bj:bikes:rongjing_busstop",
        origin=_line_point(RJ_ORIGIN, RJ_BRG, 55.0, 18.2),
        row_bearing=RJ_BRG,
        bike_bearing=(RJ_BRG - 90.0) % 360.0,
        z_surface=0.160,
        count=7,
        separate_bikes=bool(cfg.get("a1_street_r17")),
        spacing=0.78,
    )

    # =========================================================================
    # 2. STATIC VEHICLES (MODERN SEDANS & SUVS, `bj_92237741.jpg`, `yizhuang_A_*`, `yizhuang_B_*`, `yizhuang_C_*`)
    #    Naturally spaced in driving lanes, clear of all 5 camera tripods and clear of `(145, -0.5)`!
    # =========================================================================
    wb_rj = (RJ_BRG + 180.0) % 360.0
    vehicles = [
        # --- View B foreground & midground (Ronghua intersection -> Rongjing East St) ---
        ("bj:veh:rj_eb_01", _line_point(RJ_ORIGIN, RJ_BRG, -86.0, +3.28), 0.018, RJ_BRG, "car_paint_black", "sedan"),
        ("bj:veh:rj_eb_02", _line_point(RJ_ORIGIN, RJ_BRG, -52.0, +8.98), 0.018, RJ_BRG, "car_paint_silver", "suv"),
        ("bj:veh:rj_wb_01", _line_point(RJ_ORIGIN, RJ_BRG, -90.0, -6.13), 0.018, wb_rj, "car_paint_white", "suv"),
        ("bj:veh:rj_wb_02", _line_point(RJ_ORIGIN, RJ_BRG, -62.0, -3.28), 0.018, wb_rj, "car_paint_blue", "sedan"),
        ("bj:veh:rh_sb_01", _line_point(rh_center, RH_BRG, -28.0, +5.20), 0.015, RH_BRG, "car_paint_white", "sedan"),
        # --- View A & A-near midground (Rongjing East St approaching viaduct & Hongda intersection) ---
        ("bj:veh:rj_eb_03", _line_point(RJ_ORIGIN, RJ_BRG, +38.0, +3.28), 0.018, RJ_BRG, "car_paint_black", "sedan"),
        ("bj:veh:rj_eb_04", _line_point(RJ_ORIGIN, RJ_BRG, +116.0, +6.13), 0.018, RJ_BRG, "car_paint_white", "sedan"),
        ("bj:veh:rj_eb_05", _line_point(RJ_ORIGIN, RJ_BRG, +141.0, +3.28), 0.018, RJ_BRG, "car_paint_black", "suv"),
        ("bj:veh:rj_wb_03", _line_point(RJ_ORIGIN, RJ_BRG, +24.0, -6.13), 0.018, wb_rj, "car_paint_silver", "sedan"),
        ("bj:veh:rj_wb_04", _line_point(RJ_ORIGIN, RJ_BRG, +104.0, -3.28), 0.018, wb_rj, "car_paint_blue", "suv"),
        # --- Hongda Middle Rd (well away from `(145, -0.5)` which is at `hd_s=+84.97m`) ---
        ("bj:veh:hd_nb_01", _line_point(hd_center, HD_BRG, +38.0, -3.70), 0.015, (HD_BRG + 180.0) % 360.0, "car_paint_white", "suv"),
    ]
    for vid, (ve, vn), vz, vbrg, vmat, vkind in vehicles:
        if cfg.get("a1_street_r06"):
            continue
        _add_static_vehicle(mb, vid, ve, vn, vz, vbrg, paint_mat=vmat, kind=vkind)

    # =========================================================================
    # 3. WAITING PEDESTRIANS & SUBWAY COMMUTERS (`1.68-1.76m`, `bj_92237740.jpg`, `bj_125656556.jpg`)
    # =========================================================================
    pedestrians = [
        # --- Near Station Exit A1 steps & forecourt promenade (human-scale anchors in View C, `shift`, `C-near`, A & A-near!) ---
        ("bj:ped:a1_entry_01", _st_point(-61.4, -0.85), 0.760, 147.8, "ped_cloth_dark", "ped_cloth_dark", True),
        ("bj:ped:a1_entry_02", _st_point(-66.6, +7.6), 0.160, 142.0, "ped_cloth_warm", "ped_cloth_dark", True),
        ("bj:ped:a1_totem_03", _st_point(-65.4, +11.8), 0.160, 130.0, "ped_cloth_light", "ped_cloth_dark", False),
        ("bj:ped:a1_prom_04", _st_point(-57.5, +17.8), 0.160, 322.0, "ped_cloth_light", "ped_cloth_dark", True),
        ("bj:ped:a1_prom_05", _st_point(-50.5, +16.4), 0.160, 328.0, "ped_cloth_warm", "metal_dark", True),
        ("bj:ped:a1_bikes_06", _st_point(-43.5, +21.2), 0.160, 58.0, "ped_cloth_dark", "ped_cloth_light", False),
        ("bj:ped:sw_steps_07", _st_point(-35.0, +15.6), 0.160, 57.8, "ped_cloth_light", "ped_cloth_dark", True),
        # --- SE sidewalk & bus stop waiting commuters (for View A & A-near) ---
        ("bj:ped:busstop_01", _line_point(RJ_ORIGIN, RJ_BRG, 45.2, 17.6), 0.160, (RJ_BRG - 90.0) % 360.0, "ped_cloth_warm", "ped_cloth_dark", False),
        ("bj:ped:busstop_02", _line_point(RJ_ORIGIN, RJ_BRG, 47.4, 17.8), 0.160, (RJ_BRG - 85.0) % 360.0, "ped_cloth_light", "ped_cloth_dark", False),
        ("bj:ped:sidewalk_03", _line_point(RJ_ORIGIN, RJ_BRG, 98.0, 17.2), 0.160, RJ_BRG, "ped_cloth_dark", "ped_cloth_dark", True),
        # --- Ronghua × Rongjing crosswalk corners (for View B, matching `bj_92237741.jpg`) ---
        ("bj:ped:rh_cw_se_01", _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S + 20.8, +15.6), 0.160, (RJ_BRG - 90.0) % 360.0, "ped_cloth_light", "ped_cloth_dark", False),
        ("bj:ped:rh_cw_se_02", _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S + 21.9, +16.2), 0.160, (RJ_BRG - 95.0) % 360.0, "ped_cloth_warm", "ped_cloth_dark", False),
        ("bj:ped:rh_cw_nw_01", _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S + 19.8, -15.5), 0.160, (RJ_BRG + 90.0) % 360.0, "ped_cloth_dark", "ped_cloth_light", False),
    ]
    for pid, (pe, pn), pz, pbrg, ptop, ppants, pwalk in pedestrians:
        if cfg.get("a1_finish") and pid.startswith("bj:ped:a1_"):
            continue  # Keep placeholder mannequins out of the entrance close-ups.
        if cfg.get("a1_street_r06"):
            continue
        _add_pedestrian_figure(mb, pid, pe, pn, pz, pbrg, top_mat=ptop, pants_mat=ppants, walking=pwalk)

    # =========================================================================
    # 4. BUS STOP SHELTER/TOTEM, RECYCLING TRASH BINS & FORECOURT BOLLARDS
    # =========================================================================
    if not cfg.get("a1_street_r11"):
        _add_bus_stop_shelter_and_totem(mb, RJ_ORIGIN, RJ_BRG, s_center=46.0, offset_right=18.35, z_surface=0.160)

    trash_bins = [
        (_line_point(RJ_ORIGIN, RJ_BRG, 51.8, 18.4), 0.160, RJ_BRG),
        (_line_point(RJ_ORIGIN, RJ_BRG, 106.0, 18.6), 0.160, RJ_BRG),
        (_line_point(RJ_ORIGIN, RJ_BRG, -78.0, 18.4), 0.160, RJ_BRG),
        (_st_point(-32.0, 23.2), 0.160, ST_BRG),
        (_st_point(+18.0, 23.2), 0.160, ST_BRG),
    ]
    for (be, bn), bz, bbrg in trash_bins:
        _add_recycling_trash_bin(mb, be, bn, bz, bbrg)

    # Grounded perimeter bollards along the forecourt vehicle-exclusion edge (`rj_roff = +19.55m`),
    # leaving wide pedestrian openings at the Exit A1 walkway (`s = 104..138m`)
    for bs in (-12.0, -4.0, 4.0, 12.0, 20.0, 28.0, 36.0, 68.0, 76.0, 84.0):
        be, bn = _line_point(RJ_ORIGIN, RJ_BRG, bs, 19.55)
        _add_perimeter_bollard(mb, be, bn, z_surface=0.160)

    if cfg.get("a1_street_r05"):
        if cfg.get("a1_street_r13"):
            from .a1_r13_cycles import add_forecourt
        else:
            from .a1_r05_forecourt import add_forecourt
        if cfg.get("a1_street_r20"):
            add_forecourt(mb,r07=True,offset=cfg["a1_station_offset_m"])
        else:
            add_forecourt(mb,r07=bool(cfg.get("a1_street_r07")))
    if cfg.get("a1_street_r06"):
        from .a1_r06_life import add_life
        add_life(mb,r08=bool(cfg.get('a1_street_r08')),r14=bool(cfg.get('a1_street_r14')))

    obj_path = ir_dir / "meshes" / "beijing_street_life.obj"
    mb.export_obj(obj_path)
    return CustomMeshSpec(
        id="beijing_street_life",
        obj_path="meshes/beijing_street_life.obj",
        category="prop",
        source="generated",
        materials=mb.materials_used,
    )
