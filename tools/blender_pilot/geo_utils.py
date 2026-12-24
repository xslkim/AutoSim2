#!/usr/bin/env python3
r"""
Deterministic Geometry, Polyline Frenet Frame, and BMesh Architectural Primitives
for AutoSim2 BL (Suzhou Pingjiang Road & Sipo Bridge).
"""

from __future__ import annotations

import hashlib
import math
import random
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


def derive_rng(base_seed: int, stable_id: str) -> random.Random:
    """Derive an order-independent deterministic PRNG from (base_seed, stable_id)."""
    digest = hashlib.sha256(f"{base_seed}:{stable_id}".encode("utf-8")).digest()
    seed_int = int.from_bytes(digest[:8], "big")
    return random.Random(seed_int)


def round_polyline_corners(pts: Sequence[Tuple[float, float]], radius: float = 4.0, arc_segs: int = 4) -> List[Tuple[float, float]]:
    """Smooth interior polyline vertices with quadratic Bezier fillets while preserving endpoints."""
    if len(pts) <= 2 or radius <= 0.0:
        return [(float(p[0]), float(p[1])) for p in pts]
    out: List[Tuple[float, float]] = [(float(pts[0][0]), float(pts[0][1]))]
    for i in range(1, len(pts) - 1):
        p_prev = Vector((pts[i - 1][0], pts[i - 1][1]))
        p_cur = Vector((pts[i][0], pts[i][1]))
        p_next = Vector((pts[i + 1][0], pts[i + 1][1]))
        v_in = p_cur - p_prev
        v_out = p_next - p_cur
        len_in = v_in.length
        len_out = v_out.length
        if len_in < 1e-4 or len_out < 1e-4:
            continue
        r = min(radius, 0.42 * len_in, 0.42 * len_out)
        a = p_cur - v_in.normalized() * r
        b = p_cur + v_out.normalized() * r
        for k in range(arc_segs + 1):
            t = k / arc_segs
            one_t = 1.0 - t
            p = one_t * one_t * a + 2.0 * one_t * t * p_cur + t * t * b
            out.append((float(p.x), float(p.y)))
    out.append((float(pts[-1][0]), float(pts[-1][1])))
    return out


class Polyline2D:
    """Arc-length parameterized 2D polyline in ENU (E, N) meters."""

    def __init__(self, pts: Sequence[Sequence[float]], corner_radius: float = 0.0, corner_segs: int = 4):
        raw = [(float(p[0]), float(p[1])) for p in pts]
        if corner_radius > 0.0:
            raw = round_polyline_corners(raw, radius=corner_radius, arc_segs=corner_segs)
        # Filter near-duplicate consecutive vertices
        filtered: List[Vector] = [Vector(raw[0])]
        for p in raw[1:]:
            vp = Vector(p)
            if (vp - filtered[-1]).length > 1e-4:
                filtered.append(vp)
        self.pts: List[Vector] = filtered
        self.cum_s: List[float] = [0.0]
        for i in range(1, len(self.pts)):
            self.cum_s.append(self.cum_s[-1] + (self.pts[i] - self.pts[i - 1]).length)
        self.total_length: float = self.cum_s[-1]

    def eval_at_s(self, s: float) -> Tuple[Vector, Vector, Vector]:
        """
        Evaluate (position_xy, forward_tangent_xy, right_normal_xy) at arc-length `s`.
        When polyline runs South -> North (+Y), `right_normal_xy` points East (+X).
        """
        if len(self.pts) == 1:
            return self.pts[0].copy(), Vector((0.0, 1.0)), Vector((1.0, 0.0))
        s_clamped = max(0.0, min(self.total_length, s))
        idx = 0
        for i in range(len(self.cum_s) - 1):
            if self.cum_s[i + 1] >= s_clamped or i == len(self.cum_s) - 2:
                idx = i
                break
        s0, s1 = self.cum_s[idx], self.cum_s[idx + 1]
        seg = self.pts[idx + 1] - self.pts[idx]
        seg_len = max(s1 - s0, 1e-6)
        t = (s_clamped - s0) / seg_len
        pos = self.pts[idx] + seg * t
        tang = seg.normalized()
        # Smooth tangent slightly across interior vertices
        if 0 < idx < len(self.pts) - 2 and (t < 0.15 or t > 0.85):
            if t < 0.15:
                prev_t = (self.pts[idx] - self.pts[idx - 1]).normalized()
                w = (0.15 - t) / 0.15 * 0.5
                tang = (tang * (1.0 - w) + prev_t * w).normalized()
            elif t > 0.85 and idx + 2 < len(self.pts):
                next_t = (self.pts[idx + 2] - self.pts[idx + 1]).normalized()
                w = (t - 0.85) / 0.15 * 0.5
                tang = (tang * (1.0 - w) + next_t * w).normalized()
        right = Vector((tang.y, -tang.x))
        return pos, tang, right

    def sample_uniform(self, step_m: float, s_start: float = 0.0, s_end: Optional[float] = None) -> List[Tuple[float, Vector, Vector, Vector]]:
        end = self.total_length if s_end is None else min(self.total_length, s_end)
        start = max(0.0, s_start)
        length = max(end - start, 1e-4)
        n_steps = max(2, int(math.ceil(length / step_m)) + 1)
        samples = []
        for i in range(n_steps):
            s = start + length * (i / (n_steps - 1))
            p, t, r = self.eval_at_s(s)
            samples.append((s, p, t, r))
        return samples

    def project_point(self, x: float, y: float) -> Tuple[float, float, Vector]:
        """Return (best_s, signed_right_offset_m, closest_pt_xy)."""
        q = Vector((x, y))
        best_dist2 = 1e30
        best_s = 0.0
        best_off = 0.0
        best_c = self.pts[0].copy()
        for i in range(len(self.pts) - 1):
            a = self.pts[i]
            b = self.pts[i + 1]
            ab = b - a
            ab2 = max(ab.length_squared, 1e-8)
            t = max(0.0, min(1.0, (q - a).dot(ab) / ab2))
            c = a + ab * t
            d2 = (q - c).length_squared
            if d2 < best_dist2:
                best_dist2 = d2
                seg_len = math.sqrt(ab2)
                best_s = self.cum_s[i] + t * seg_len
                tang = ab / seg_len
                right = Vector((tang.y, -tang.x))
                best_off = (q - c).dot(right)
                best_c = c
        return best_s, best_off, best_c


class BMeshBuilder:
    """Helper for constructing multi-material triangulated architectural meshes with clean UVs."""

    def __init__(self, material_pool: Dict[str, bpy.types.Material]):
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.material_pool = material_pool
        self.slot_map: Dict[str, int] = {}
        self.slot_list: List[str] = []

    def get_mat_index(self, mat_name: str) -> int:
        if mat_name not in self.slot_map:
            self.slot_map[mat_name] = len(self.slot_list)
            self.slot_list.append(mat_name)
        return self.slot_map[mat_name]

    def add_quad(
        self,
        p0: Tuple[float, float, float] | Vector,
        p1: Tuple[float, float, float] | Vector,
        p2: Tuple[float, float, float] | Vector,
        p3: Tuple[float, float, float] | Vector,
        mat_name: str,
        uvs: Optional[Sequence[Tuple[float, float]]] = None,
        uv_scale_m: float = 2.0,
        two_sided: bool = False,
    ) -> Optional[bmesh.types.BMFace]:
        v0 = Vector(p0)
        v1 = Vector(p1)
        v2 = Vector(p2)
        v3 = Vector(p3)
        if (v1 - v0).cross(v2 - v0).length < 1e-7 and (v2 - v0).cross(v3 - v0).length < 1e-7:
            return None

        bv = [self.bm.verts.new(v0), self.bm.verts.new(v1), self.bm.verts.new(v2), self.bm.verts.new(v3)]
        face = self.bm.faces.new(bv)
        face.material_index = self.get_mat_index(mat_name)

        if uvs is None:
            # Project onto face local tangent plane for distortion-free metric UVs
            e_u = v1 - v0
            if e_u.length < 1e-5:
                e_u = v2 - v1
            u_axis = e_u.normalized()
            nrm = face.normal.normalized() if face.normal.length > 1e-6 else Vector((0.0, 0.0, 1.0))
            v_axis = nrm.cross(u_axis).normalized()
            inv_s = 1.0 / max(uv_scale_m, 1e-4)
            comp_uvs = [((v.dot(u_axis)) * inv_s, (v.dot(v_axis)) * inv_s) for v in (v0, v1, v2, v3)]
        else:
            comp_uvs = list(uvs)

        for loop, uv in zip(face.loops, comp_uvs):
            loop[self.uv_layer].uv = uv

        if two_sided:
            bv_b = [self.bm.verts.new(v1), self.bm.verts.new(v0), self.bm.verts.new(v3), self.bm.verts.new(v2)]
            face_b = self.bm.faces.new(bv_b)
            face_b.material_index = face.material_index
            uvs_b = [comp_uvs[1], comp_uvs[0], comp_uvs[3], comp_uvs[2]]
            for loop, uv in zip(face_b.loops, uvs_b):
                loop[self.uv_layer].uv = uv

        return face

    def add_ngon(
        self,
        pts: Sequence[Tuple[float, float, float] | Vector],
        mat_name: str,
        uv_scale_m: float = 2.0,
    ) -> Optional[bmesh.types.BMFace]:
        if len(pts) < 3:
            return None
        vecs = [Vector(p) for p in pts]
        bv = [self.bm.verts.new(v) for v in vecs]
        try:
            face = self.bm.faces.new(bv)
        except ValueError:
            return None
        face.material_index = self.get_mat_index(mat_name)
        nrm = face.normal.normalized() if face.normal.length > 1e-6 else Vector((0.0, 0.0, 1.0))
        if abs(nrm.z) > 0.9:
            u_axis = Vector((1.0, 0.0, 0.0))
        else:
            u_axis = Vector((0.0, 0.0, 1.0)).cross(nrm).normalized()
        v_axis = nrm.cross(u_axis).normalized()
        inv_s = 1.0 / max(uv_scale_m, 1e-4)
        for loop, v in zip(face.loops, vecs):
            loop[self.uv_layer].uv = (v.dot(u_axis) * inv_s, v.dot(v_axis) * inv_s)
        return face

    def add_box(
        self,
        center: Tuple[float, float, float] | Vector,
        size: Tuple[float, float, float],
        mat_name: str,
        rot_z_rad: float = 0.0,
        rot_euler: Optional[Tuple[float, float, float]] = None,
        uv_scale_m: float = 1.6,
        skip_bottom: bool = False,
        uv_rect: Optional[Tuple[float, float, float, float]] = None,
    ) -> None:
        hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        if rot_euler is not None:
            rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
        else:
            rot_m = Matrix.Rotation(rot_z_rad, 4, "Z")
        xf = Matrix.Translation(Vector(center)) @ rot_m

        local_corners = [
            Vector((-hx, -hy, -hz)),  # 0: ---
            Vector((+hx, -hy, -hz)),  # 1: +--
            Vector((+hx, +hy, -hz)),  # 2: ++-
            Vector((-hx, +hy, -hz)),  # 3: -+-
            Vector((-hx, -hy, +hz)),  # 4: --+
            Vector((+hx, -hy, +hz)),  # 5: +-+
            Vector((+hx, +hy, +hz)),  # 6: +++
            Vector((-hx, +hy, +hz)),  # 7: -++
        ]
        wc = [xf @ p for p in local_corners]
        rect_uvs = None
        if uv_rect is not None:
            u0, v0, u1, v1 = uv_rect
            rect_uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

        # Front (-Y), Back (+Y), Right (+X), Left (-X), Top (+Z), Bottom (-Z)
        self.add_quad(wc[0], wc[1], wc[5], wc[4], mat_name, uvs=rect_uvs, uv_scale_m=uv_scale_m)
        self.add_quad(wc[2], wc[3], wc[7], wc[6], mat_name, uvs=rect_uvs, uv_scale_m=uv_scale_m)
        self.add_quad(wc[1], wc[2], wc[6], wc[5], mat_name, uvs=None, uv_scale_m=uv_scale_m)
        self.add_quad(wc[3], wc[0], wc[4], wc[7], mat_name, uvs=None, uv_scale_m=uv_scale_m)
        self.add_quad(wc[4], wc[5], wc[6], wc[7], mat_name, uvs=None, uv_scale_m=uv_scale_m)
        if not skip_bottom:
            self.add_quad(wc[3], wc[2], wc[1], wc[0], mat_name, uvs=None, uv_scale_m=uv_scale_m)

    def add_beveled_block(
        self,
        center: Tuple[float, float, float] | Vector,
        size: Tuple[float, float, float],
        bevel_m: float,
        mat_name: str,
        rot_z_rad: float = 0.0,
        uv_scale_m: float = 1.4,
    ) -> None:
        """Create a real 3D chamfered granite/stone block with continuous world-projected UVs."""
        sub = bmesh.new()
        bmesh.ops.create_cube(sub, size=1.0)
        sx, sy, sz = size
        for v in sub.verts:
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
        if bevel_m > 1e-4:
            bmesh.ops.bevel(
                sub,
                geom=list(sub.edges),
                offset=min(bevel_m, min(sx, sy, sz) * 0.28),
                segments=1,
                affect="EDGES",
            )
        xf = Matrix.Translation(Vector(center)) @ Matrix.Rotation(rot_z_rad, 4, "Z")
        for v in sub.verts:
            v.co = xf @ v.co
        sub.normal_update()

        mat_idx = self.get_mat_index(mat_name)
        vert_map = {v: self.bm.verts.new(v.co) for v in sub.verts}
        inv_s = 1.0 / max(uv_scale_m, 1e-4)
        for f in sub.faces:
            nf = self.bm.faces.new([vert_map[v] for v in f.verts])
            nf.material_index = mat_idx
            nrm = f.normal.normalized() if f.normal.length > 1e-6 else Vector((0, 0, 1))
            if abs(nrm.z) > 0.75:
                u_ax = Vector((1.0, 0.0, 0.0))
            else:
                u_ax = Vector((0.0, 0.0, 1.0)).cross(nrm).normalized()
            v_ax = nrm.cross(u_ax).normalized()
            for loop in nf.loops:
                p = loop.vert.co
                loop[self.uv_layer].uv = (p.dot(u_ax) * inv_s, p.dot(v_ax) * inv_s)
        sub.free()

    def add_cylinder(
        self,
        p_bottom: Tuple[float, float, float] | Vector,
        p_top: Tuple[float, float, float] | Vector,
        r_bottom: float,
        r_top: float,
        segs: int,
        mat_name: str,
        uv_scale_m: float = 0.8,
        cap_ends: bool = True,
    ) -> None:
        pb = Vector(p_bottom)
        pt = Vector(p_top)
        axis = pt - pb
        length = axis.length
        if length < 1e-5:
            return
        w_dir = axis / length
        ref = Vector((1.0, 0.0, 0.0)) if abs(w_dir.x) < 0.85 else Vector((0.0, 1.0, 0.0))
        u_dir = w_dir.cross(ref).normalized()
        v_dir = w_dir.cross(u_dir).normalized()

        ring_b: List[Vector] = []
        ring_t: List[Vector] = []
        for i in range(segs):
            ang = 2.0 * math.pi * (i / segs)
            ca, sa = math.cos(ang), math.sin(ang)
            radial = u_dir * ca + v_dir * sa
            ring_b.append(pb + radial * r_bottom)
            ring_t.append(pt + radial * r_top)

        circum = 2.0 * math.pi * max(0.5 * (r_bottom + r_top), 0.05)
        for i in range(segs):
            j = (i + 1) % segs
            u0 = (i / segs) * (circum / uv_scale_m)
            u1 = ((i + 1) / segs) * (circum / uv_scale_m)
            v0 = 0.0
            v1 = length / uv_scale_m
            self.add_quad(
                ring_b[i],
                ring_b[j],
                ring_t[j],
                ring_t[i],
                mat_name,
                uvs=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
            )
        if cap_ends:
            if r_top > 1e-4:
                self.add_ngon(ring_t, mat_name, uv_scale_m=uv_scale_m)
            if r_bottom > 1e-4:
                self.add_ngon(list(reversed(ring_b)), mat_name, uv_scale_m=uv_scale_m)

    def add_sweep_strip(
        self,
        samples: Sequence[Tuple[float, Vector, Vector, Vector]],
        profile: Sequence[Tuple[float, float]],
        mat_name: str,
        u_coords: Optional[Sequence[float]] = None,
        v_scale_m: float = 2.0,
        cap_ends: bool = False,
        swap_uv: bool = False,
    ) -> None:
        """
        Sweep a 2D cross-section `profile = [(right_offset_m, z_m), ...]` along `samples`.
        Set `swap_uv=True` for vertical masonry walls so `U` runs horizontally along path mileage
        and `V` runs vertically up stone courses!
        """
        if len(samples) < 2 or len(profile) < 2:
            return
        if u_coords is None:
            acc = [0.0]
            for k in range(1, len(profile)):
                do = profile[k][0] - profile[k - 1][0]
                dz = profile[k][1] - profile[k - 1][1]
                acc.append(acc[-1] + math.hypot(do, dz) / max(v_scale_m, 1e-4))
            u_list = acc
        else:
            u_list = list(u_coords)

        rings: List[List[Vector]] = []
        s_vals: List[float] = []
        for s, pos, _tang, right in samples:
            s_vals.append(s)
            ring = []
            for off_r, z_m in profile:
                p2 = pos + right * off_r
                ring.append(Vector((p2.x, p2.y, z_m)))
            rings.append(ring)

        for i in range(len(rings) - 1):
            v0 = s_vals[i] / max(v_scale_m, 1e-4)
            v1 = s_vals[i + 1] / max(v_scale_m, 1e-4)
            for k in range(len(profile) - 1):
                if swap_uv:
                    quad_uvs = [(v0, u_list[k]), (v0, u_list[k + 1]), (v1, u_list[k + 1]), (v1, u_list[k])]
                else:
                    quad_uvs = [(u_list[k], v0), (u_list[k + 1], v0), (u_list[k + 1], v1), (u_list[k], v1)]
                self.add_quad(
                    rings[i][k],
                    rings[i][k + 1],
                    rings[i + 1][k + 1],
                    rings[i + 1][k],
                    mat_name,
                    uvs=quad_uvs,
                )
        if cap_ends and len(profile) >= 3:
            self.add_ngon(list(reversed(rings[0])), mat_name, uv_scale_m=v_scale_m)
            self.add_ngon(rings[-1], mat_name, uv_scale_m=v_scale_m)

    def add_wall_panel_with_openings(
        self,
        origin_bl: Vector,
        u_dir: Vector,
        inward_dir: Vector,
        width: float,
        z_bottom: float,
        z_top: float,
        thickness: float,
        openings: Sequence[Tuple[float, float, float, float]],
        mat_upper: str,
        mat_damp: Optional[str] = None,
        damp_height: float = 0.90,
        uv_scale_m: float = 2.6,
    ) -> None:
        """
        Build a true 3D thick architectural wall from `origin_bl` along `u_dir` (length `width`),
        extruded inward along `inward_dir` by `thickness`, with exact rectangular cut openings
        `[(x0, x1, oz0, oz1), ...]` and proper 3D window/door jamb, sill, and lintel reveals!
        Zero overlapping polygons and zero Z-fighting!
        """
        xs = {0.0, round(width, 5)}
        zs = {round(z_bottom, 5), round(z_top, 5)}
        if mat_damp and (z_bottom + damp_height < z_top - 0.05):
            zs.add(round(z_bottom + damp_height, 5))
        for ox0, ox1, oz0, oz1 in openings:
            xs.add(round(max(0.0, min(width, ox0)), 5))
            xs.add(round(max(0.0, min(width, ox1)), 5))
            zs.add(round(max(z_bottom, min(z_top, oz0)), 5))
            zs.add(round(max(z_bottom, min(z_top, oz1)), 5))

        x_list = sorted(xs)
        z_list = sorted(zs)

        def is_inside_opening(xc: float, zc: float) -> bool:
            for ox0, ox1, oz0, oz1 in openings:
                if (ox0 + 1e-4) < xc < (ox1 - 1e-4) and (oz0 + 1e-4) < zc < (oz1 - 1e-4):
                    return True
            return False

        def pt(x_val: float, in_val: float, z_val: float) -> Vector:
            p = origin_bl + u_dir * x_val + inward_dir * in_val
            return Vector((p.x, p.y, z_val))

        # Front & back faces of every solid cell
        for ix in range(len(x_list) - 1):
            x0, x1 = x_list[ix], x_list[ix + 1]
            if x1 - x0 < 1e-4:
                continue
            xc = 0.5 * (x0 + x1)
            for iz in range(len(z_list) - 1):
                z0, z1 = z_list[iz], z_list[iz + 1]
                if z1 - z0 < 1e-4:
                    continue
                zc = 0.5 * (z0 + z1)
                if is_inside_opening(xc, zc):
                    continue
                use_damp = bool(mat_damp and zc < (z_bottom + damp_height + 1e-3))
                m_use = mat_damp if use_damp else mat_upper
                if use_damp:
                    # Map damp texture V from 0 (bottom plinth) to 1 (top of damp band)
                    v_b = max(0.02, min(0.98, (z0 - z_bottom) / max(damp_height, 0.2)))
                    v_t = max(0.02, min(0.98, (z1 - z_bottom) / max(damp_height, 0.2)))
                    u_l = x0 / 2.0
                    u_r = x1 / 2.0
                    uv_f = [(u_l, v_b), (u_r, v_b), (u_r, v_t), (u_l, v_t)]
                else:
                    uv_f = [
                        (x0 / uv_scale_m, (z0 - z_bottom) / uv_scale_m),
                        (x1 / uv_scale_m, (z0 - z_bottom) / uv_scale_m),
                        (x1 / uv_scale_m, (z1 - z_bottom) / uv_scale_m),
                        (x0 / uv_scale_m, (z1 - z_bottom) / uv_scale_m),
                    ]
                # Front face (outward normal = -inward_dir, assuming u_dir x (+Z) points outward!)
                # Wait: check handedness! If outward = -inward_dir:
                # (p(x1,0,z0) - p(x0,0,z0)) x (p(x1,0,z1) - p(x1,0,z0)) = u_dir x (+Z) = (u_y, -u_x, 0).
                # Ensure winding matches -inward_dir!
                cross_out = u_dir.cross(Vector((0.0, 0.0, 1.0)))
                if cross_out.dot(-inward_dir) >= 0.0:
                    self.add_quad(pt(x0, 0.0, z0), pt(x1, 0.0, z0), pt(x1, 0.0, z1), pt(x0, 0.0, z1), m_use, uvs=uv_f)
                    self.add_quad(
                        pt(x1, thickness, z0),
                        pt(x0, thickness, z0),
                        pt(x0, thickness, z1),
                        pt(x1, thickness, z1),
                        mat_upper,
                        uv_scale_m=uv_scale_m,
                    )
                else:
                    self.add_quad(
                        pt(x1, 0.0, z0),
                        pt(x0, 0.0, z0),
                        pt(x0, 0.0, z1),
                        pt(x1, 0.0, z1),
                        m_use,
                        uvs=[uv_f[1], uv_f[0], uv_f[3], uv_f[2]],
                    )
                    self.add_quad(
                        pt(x0, thickness, z0),
                        pt(x1, thickness, z0),
                        pt(x1, thickness, z1),
                        pt(x0, thickness, z1),
                        mat_upper,
                        uv_scale_m=uv_scale_m,
                    )

        # Opening reveals (left jamb, right jamb, sill, lintel) for real 3D thickness!
        cross_out = u_dir.cross(Vector((0.0, 0.0, 1.0)))
        flip = cross_out.dot(-inward_dir) < 0.0
        for ox0, ox1, oz0, oz1 in openings:
            x0 = max(0.0, min(width, ox0))
            x1 = max(0.0, min(width, ox1))
            z0 = max(z_bottom, min(z_top, oz0))
            z1 = max(z_bottom, min(z_top, oz1))
            if x1 - x0 < 1e-3 or z1 - z0 < 1e-3:
                continue
            # Left jamb (normal +u_dir), Right jamb (normal -u_dir), Sill (normal +Z), Lintel (normal -Z)
            q_left = [pt(x0, 0.0, z0), pt(x0, thickness, z0), pt(x0, thickness, z1), pt(x0, 0.0, z1)]
            q_right = [pt(x1, thickness, z0), pt(x1, 0.0, z0), pt(x1, 0.0, z1), pt(x1, thickness, z1)]
            q_sill = [pt(x0, 0.0, z0), pt(x1, 0.0, z0), pt(x1, thickness, z0), pt(x0, thickness, z0)]
            q_lintel = [pt(x0, thickness, z1), pt(x1, thickness, z1), pt(x1, 0.0, z1), pt(x0, 0.0, z1)]
            if flip:
                q_left.reverse()
                q_right.reverse()
                q_sill.reverse()
                q_lintel.reverse()
            if z0 > z_bottom + 0.05:
                self.add_quad(*q_sill, mat_upper, uv_scale_m=uv_scale_m)
            self.add_quad(*q_left, mat_upper, uv_scale_m=uv_scale_m)
            self.add_quad(*q_right, mat_upper, uv_scale_m=uv_scale_m)
            self.add_quad(*q_lintel, mat_upper, uv_scale_m=uv_scale_m)

    def add_jiangnan_pitched_roof(
        self,
        origin_bl: Vector,
        u_dir: Vector,
        inward_dir: Vector,
        width: float,
        depth: float,
        eave_z: float,
        ridge_rise: float,
        eave_overhang_front: float,
        eave_overhang_back: float,
        gable_overhang: float,
        mat_tiles: str,
        mat_wood: str,
        mat_plaster: str,
        detailed_ribs: bool = True,
        horse_head_gable: str = "both",
    ) -> None:
        """
        Build an authentic concave-curved (`举折/反宇`) Jiangnan double-pitched tiled roof:
          - Front slope (facing -inward_dir, e.g. toward river or Pingjiang Road)
          - Back slope (facing +inward_dir)
          - Real timber eave fascia, rafters (`椽子`), and 3D corrugated `小青瓦` cover ribs + eave drip-tiles
          - Main ridge beam (`正脊`) with upturned end ornaments (`哺鸡脊/吻兽`)
          - Triangular plaster gable infill + stepped `马头墙 / 硬山墀头` fire-gable walls with dark tile coping!
        """
        cross_out = u_dir.cross(Vector((0.0, 0.0, 1.0)))
        flip = cross_out.dot(-inward_dir) < 0.0

        def pt(x_v: float, y_in: float, z_v: float) -> Vector:
            p = origin_bl + u_dir * x_v + inward_dir * y_in
            return Vector((p.x, p.y, z_v))

        y_front = -eave_overhang_front
        y_mid = depth * 0.5
        y_back = depth + eave_overhang_back
        x_l = -gable_overhang
        x_r = width + gable_overhang

        # Concave Jiangnan roof curve profile (5 subdivisions per slope)
        n_slope = 5

        def front_z(t: float) -> float:
            # t=0 at front eave, t=1 at ridge; slight concave sag `t^1.28`
            return eave_z + ridge_rise * (t ** 1.26)

        def back_z(t: float) -> float:
            return eave_z + ridge_rise * (t ** 1.26)

        thick = 0.09
        for side_idx in range(n_slope):
            t0 = side_idx / n_slope
            t1 = (side_idx + 1) / n_slope
            # Front slope (y_front -> y_mid)
            yf0 = y_front + (y_mid - y_front) * t0
            yf1 = y_front + (y_mid - y_front) * t1
            zf0, zf1 = front_z(t0), front_z(t1)
            qf_top = [pt(x_l, yf0, zf0), pt(x_r, yf0, zf0), pt(x_r, yf1, zf1), pt(x_l, yf1, zf1)]
            qf_bot = [pt(x_l, yf1, zf1 - thick), pt(x_r, yf1, zf1 - thick), pt(x_r, yf0, zf0 - thick), pt(x_l, yf0, zf0 - thick)]
            # Wait: check normal of qf_top! (x_r-x_l)*u_dir x ((yf1-yf0)*inward_dir + dz*Z)
            # If flip is False, u_dir x Z = -inward_dir, so u_dir x inward_dir = +Z!
            # Wait: let's double check! Suppose u_dir = (0, 1, 0) [North], inward_dir = (1, 0, 0) [East]:
            # u_dir x (+Z) = (0,1,0) x (0,0,1) = (+1, 0, 0) = +inward_dir (flip = True!).
            # Then u_dir x inward_dir = (0,1,0) x (1,0,0) = (0, 0, -1) = -Z!
            if flip:
                qf_top = [qf_top[1], qf_top[0], qf_top[3], qf_top[2]]
                qf_bot = [qf_bot[1], qf_bot[0], qf_bot[3], qf_bot[2]]
            u_span = (x_r - x_l) / 1.4
            v0_uv = (t0 * math.hypot(y_mid - y_front, ridge_rise)) / 1.4
            v1_uv = (t1 * math.hypot(y_mid - y_front, ridge_rise)) / 1.4
            uv_top = [(0.0, v0_uv), (u_span, v0_uv), (u_span, v1_uv), (0.0, v1_uv)]
            if flip:
                uv_top = [uv_top[1], uv_top[0], uv_top[3], uv_top[2]]
            self.add_quad(*qf_top, mat_tiles, uvs=uv_top)
            self.add_quad(*qf_bot, mat_wood, uv_scale_m=1.4)

            # Back slope (y_back -> y_mid)
            yb0 = y_back + (y_mid - y_back) * t0
            yb1 = y_back + (y_mid - y_back) * t1
            zb0, zb1 = back_z(t0), back_z(t1)
            qb_top = [pt(x_r, yb0, zb0), pt(x_l, yb0, zb0), pt(x_l, yb1, zb1), pt(x_r, yb1, zb1)]
            qb_bot = [pt(x_r, yb1, zb1 - thick), pt(x_l, yb1, zb1 - thick), pt(x_l, yb0, zb0 - thick), pt(x_r, yb0, zb0 - thick)]
            if flip:
                qb_top = [qb_top[1], qb_top[0], qb_top[3], qb_top[2]]
                qb_bot = [qb_bot[1], qb_bot[0], qb_bot[3], qb_bot[2]]
            self.add_quad(*qb_top, mat_tiles, uvs=uv_top)
            self.add_quad(*qb_bot, mat_wood, uv_scale_m=1.4)

        # Front & back eave timber fascia boards + rafter tails (`飞椽`)
        rot_z = math.atan2(u_dir.y, u_dir.x)
        fascia_front_c = pt(0.5 * (x_l + x_r), y_front + 0.03, eave_z - 0.055)
        fascia_back_c = pt(0.5 * (x_l + x_r), y_back - 0.03, eave_z - 0.055)
        self.add_box(fascia_front_c, (x_r - x_l, 0.06, 0.11), mat_wood, rot_z_rad=rot_z)
        self.add_box(fascia_back_c, (x_r - x_l, 0.06, 0.11), mat_wood, rot_z_rad=rot_z)

        # Main ridge beam (`正脊`) + upturned end finials (`脊吻`)
        ridge_z = eave_z + ridge_rise
        ridge_c = pt(0.5 * (x_l + x_r), y_mid, ridge_z + 0.11)
        self.add_box(ridge_c, (x_r - x_l + 0.08, 0.22, 0.24), mat_tiles, rot_z_rad=rot_z, uv_scale_m=1.2)
        for end_x in (x_l + 0.06, x_r - 0.06):
            finial_c = pt(end_x, y_mid, ridge_z + 0.28)
            self.add_box(finial_c, (0.20, 0.24, 0.22), mat_tiles, rot_z_rad=rot_z, uv_scale_m=1.0)

        # Detailed 3D cover-tile ribs & eave drip-tiles (`滴水瓦当`) on foreground roofs!
        if detailed_ribs:
            rib_pitch = 0.22
            n_ribs = max(4, int((x_r - x_l - 0.16) / rib_pitch))
            slope_len_f = math.hypot(y_mid - y_front, ridge_rise)
            slope_ang_f = math.atan2(ridge_rise, max(y_mid - y_front, 0.2))
            for ri in range(n_ribs + 1):
                rx = x_l + 0.08 + (x_r - x_l - 0.16) * (ri / max(n_ribs, 1))
                # Eave round tile cap + triangular drip lip (`瓦当滴水`) at front eave
                cap_c = pt(rx, y_front + 0.02, eave_z + 0.025)
                self.add_box(cap_c, (0.085, 0.10, 0.075), mat_tiles, rot_z_rad=rot_z, uv_scale_m=0.8)
                # 2 chorded 3D cover-tile ribs up front slope for crisp grazing-sun shadow flutes!
                for seg_k, (ta, tb) in enumerate([(0.02, 0.48), (0.48, 0.96)]):
                    tm = 0.5 * (ta + tb)
                    ym = y_front + (y_mid - y_front) * tm
                    zm = front_z(tm) + 0.032
                    za, zb = front_z(ta), front_z(tb)
                    dy = (y_mid - y_front) * (tb - ta)
                    dz = zb - za
                    seg_len = math.hypot(dy, dz)
                    # Build oriented rib quad box along slope direction
                    s_dir = (inward_dir * dy + Vector((0.0, 0.0, dz))).normalized()
                    n_dir = (u_dir.cross(s_dir)).normalized()
                    if n_dir.z < 0:
                        n_dir = -n_dir
                    p_mid = pt(rx, ym, zm)
                    half_w = u_dir * 0.036
                    half_l = s_dir * (seg_len * 0.5)
                    half_h = n_dir * 0.034
                    # Top & two side strips of rib
                    a0 = p_mid - half_l - half_w
                    a1 = p_mid - half_l + half_w
                    b0 = p_mid + half_l - half_w
                    b1 = p_mid + half_l + half_w
                    at0, at1 = a0 + half_h, a1 + half_h
                    bt0, bt1 = b0 + half_h, b1 + half_h
                    if flip:
                        self.add_quad(at1, at0, bt0, bt1, mat_tiles, uv_scale_m=0.8)
                        self.add_quad(a0, at0, bt0, b0, mat_tiles, uv_scale_m=0.8)
                        self.add_quad(at1, a1, b1, bt1, mat_tiles, uv_scale_m=0.8)
                    else:
                        self.add_quad(at0, at1, bt1, bt0, mat_tiles, uv_scale_m=0.8)
                        self.add_quad(at0, a0, b0, bt0, mat_tiles, uv_scale_m=0.8)
                        self.add_quad(a1, at1, bt1, b1, mat_tiles, uv_scale_m=0.8)

            # Wooden rafter tails under front eave
            n_rafters = max(4, int((x_r - x_l - 0.2) / 0.34))
            for rfi in range(n_rafters + 1):
                rx = x_l + 0.10 + (x_r - x_l - 0.20) * (rfi / max(n_rafters, 1))
                rc = pt(rx, y_front * 0.5, eave_z - 0.04)
                self.add_box(rc, (0.055, max(eave_overhang_front, 0.25), 0.055), mat_wood, rot_z_rad=rot_z)

        # Triangular gable plaster walls at x = 0 and x = width + optional stepped `马头墙` fire-gables!
        for side_name, gx, sign_out in [("left", 0.0, -1.0), ("right", width, +1.0)]:
            # Build triangular gable polygon across y in [0..depth]
            poly_pts = [pt(gx, 0.0, eave_z - 0.05)]
            for k in range(n_slope + 1):
                t = k / n_slope
                poly_pts.append(pt(gx, y_mid * t, front_z(t)))
            for k in range(1, n_slope + 1):
                t = 1.0 - (k / n_slope)
                poly_pts.append(pt(gx, depth - (depth - y_mid) * t, back_z(t)))
            poly_pts.append(pt(gx, depth, eave_z - 0.05))

            # Ensure outward normal points along sign_out * u_dir
            test_f = self.add_ngon(poly_pts, mat_plaster, uv_scale_m=2.6)
            if test_f is not None and test_f.normal.dot(u_dir * sign_out) < 0.0:
                bmesh.ops.reverse_faces(self.bm, faces=[test_f])

            # Stepped Jiangnan `马头墙` (horse-head fire-gable) rising subtly above the roof slope with weathered plaster!
            want_gable = (horse_head_gable == "both") or (horse_head_gable == side_name)
            if want_gable:
                steps_spec = [
                    (-0.08, y_mid * 0.54, eave_z + ridge_rise * 0.42 + 0.16),
                    (y_mid * 0.48, y_mid * 1.52, ridge_z + 0.22),
                    (y_mid * 1.46, depth + 0.08, eave_z + ridge_rise * 0.42 + 0.16),
                ]
                gx_center = gx - sign_out * 0.11
                for sy0, sy1, sz_top in steps_spec:
                    ym_s = 0.5 * (sy0 + sy1)
                    slen = abs(sy1 - sy0)
                    sz_bot = eave_z - 0.08
                    sh = sz_top - sz_bot
                    if sh > 0.1 and slen > 0.15:
                        c_wall = pt(gx_center, ym_s, sz_bot + 0.5 * sh)
                        self.add_box(c_wall, (0.24, slen, sh), "MI_PlasterWeathered", rot_z_rad=rot_z, uv_scale_m=2.4)
                        # Dark clay tile coping cap (`马头墙瓦顶`) with upturned corner lip!
                        c_cap = pt(gx_center, ym_s, sz_top + 0.045)
                        self.add_box(c_cap, (0.34, slen + 0.12, 0.09), mat_tiles, rot_z_rad=rot_z, uv_scale_m=1.0)

    def finalize_to_mesh(self, mesh_name: str, auto_smooth_sharp_deg: float = 52.0) -> bpy.types.Mesh:
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts[:], dist=1e-4)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        self.bm.normal_update()

        mesh = bpy.data.meshes.new(mesh_name)
        self.bm.to_mesh(mesh)
        self.bm.free()

        for mname in self.slot_list:
            if mname in self.material_pool:
                mesh.materials.append(self.material_pool[mname])
            else:
                raise KeyError(f"Material '{mname}' missing from material_pool")
        return mesh
