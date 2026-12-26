"""Reusable procedural 3D mesh builder exporting multi-material OBJ files for UE 5.9.

Coordinate convention (empirically verified on UE 5.9):
- MeshBuilder accepts coordinates in METERS in right-handed space:
    (x, y, z) = (East_m, North_m, Up_m) when placed at bearing_deg=90.0 (UE yaw=0),
    OR local (Forward_m, Left_m, Up_m) when placed at any desired compass bearing_deg.
- On export, vertices are scaled by 100.0 (meters -> cm).
- UE 5.9's OBJ importer natively transforms right-handed (X, Y, Z) -> UE left-handed (X, -Y, Z)
  and preserves outward CCW face winding, so standard right-handed CCW faces face outward in UE.
- Multi-material slots are emitted via `usemtl <material_id>` and bound automatically by UE script.
"""

from __future__ import annotations

import math
import os
import random
from pathlib import Path
from typing import Iterable, Sequence

Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]


def _sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _length(v: Vec3) -> float:
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def _norm(v: Vec3) -> Vec3:
    l = _length(v)
    if l < 1e-9:
        return (0.0, 0.0, 1.0)
    return (v[0] / l, v[1] / l, v[2] / l)


def _bearing_basis(bearing_deg: float) -> tuple[Vec2, Vec2]:
    """Return (forward_en, left_en) unit vectors in ENU XY for a compass bearing.

    Right-handed in ENU (East=+X, North=+Y, Up=+Z):
    - forward = (sin(b), cos(b))
    - left    = (-cos(b), sin(b))  so forward x left = +Z (Up)
    - right   = (cos(b), -sin(b)) = -left
    """
    rad = math.radians(bearing_deg)
    fwd = (math.sin(rad), math.cos(rad))
    left = (-math.cos(rad), math.sin(rad))
    return fwd, left


def _local_to_enu(
    cx: float,
    cy: float,
    z0: float,
    fwd: Vec2,
    left: Vec2,
    u_fwd: float,
    v_left: float,
    w_up: float,
) -> Vec3:
    return (
        cx + u_fwd * fwd[0] + v_left * left[0],
        cy + u_fwd * fwd[1] + v_left * left[1],
        z0 + w_up,
    )


def _polygon_signed_area(pts: Sequence[Vec2]) -> float:
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return 0.5 * area


def _point_in_tri(p: Vec2, a: Vec2, b: Vec2, c: Vec2) -> bool:
    def sign(p1: Vec2, p2: Vec2, p3: Vec2) -> float:
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])

    d1 = sign(p, a, b)
    d2 = sign(p, b, c)
    d3 = sign(p, c, a)
    has_neg = (d1 < -1e-9) or (d2 < -1e-9) or (d3 < -1e-9)
    has_pos = (d1 > 1e-9) or (d2 > 1e-9) or (d3 > 1e-9)
    return not (has_neg and has_pos)


def triangulate_polygon_2d(pts: Sequence[Vec2]) -> list[tuple[int, int, int]]:
    """Ear-clipping triangulation for a simple 2D polygon (returns CCW index triples)."""
    n = len(pts)
    if n < 3:
        return []
    indices = list(range(n))
    if _polygon_signed_area(pts) < 0:
        indices.reverse()

    tris: list[tuple[int, int, int]] = []
    guard = 0
    while len(indices) > 3 and guard < n * n + 10:
        guard += 1
        ear_found = False
        m = len(indices)
        for i in range(m):
            i_prev = indices[(i - 1) % m]
            i_curr = indices[i]
            i_next = indices[(i + 1) % m]
            a, b, c = pts[i_prev], pts[i_curr], pts[i_next]
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cross <= 1e-9:
                continue
            inside = False
            for j in range(m):
                idx = indices[j]
                if idx in (i_prev, i_curr, i_next):
                    continue
                if _point_in_tri(pts[idx], a, b, c):
                    inside = True
                    break
            if not inside:
                tris.append((i_prev, i_curr, i_next))
                indices.pop(i)
                ear_found = True
                break
        if not ear_found:
            # Fallback fan if polygon is nearly degenerate
            for k in range(1, len(indices) - 1):
                tris.append((indices[0], indices[k], indices[k + 1]))
            return tris
    if len(indices) == 3:
        tris.append((indices[0], indices[1], indices[2]))
    return tris


class MeshBuilder:
    """Builds multi-material 3D meshes in ENU meters and exports to OBJ in UE centimeters."""

    def __init__(self, name: str = "CityMesh") -> None:
        self.name = name
        self._verts: list[Vec3] = []
        self._uvs: list[Vec2] = []
        self._normals: list[Vec3] = []
        # material_name -> list of face tuples ((v_idx, vt_idx, vn_idx), ...) 1-based
        self._faces_by_mat: dict[str, list[tuple[tuple[int, int, int], ...]]] = {}

    @property
    def materials_used(self) -> list[str]:
        return list(self._faces_by_mat.keys())

    @property
    def triangle_count(self) -> int:
        return sum(len(f) - 2 for faces in self._faces_by_mat.values() for f in faces)

    def _add_v(self, p: Vec3) -> int:
        self._verts.append(p)
        return len(self._verts)

    def _add_vt(self, uv: Vec2) -> int:
        self._uvs.append(uv)
        return len(self._uvs)

    def _add_vn(self, n: Vec3) -> int:
        self._normals.append(n)
        return len(self._normals)

    def add_triangle(
        self,
        p0: Vec3,
        p1: Vec3,
        p2: Vec3,
        material: str,
        uvs: tuple[Vec2, Vec2, Vec2] | None = None,
        uv_scale_m: float = 1.0,
        flip: bool = False,
    ) -> None:
        if flip:
            p1, p2 = p2, p1
            if uvs is not None:
                uvs = (uvs[0], uvs[2], uvs[1])
        e1 = _sub(p1, p0)
        e2 = _sub(p2, p0)
        n = _cross(e1, e2)
        if _length(n) < 1e-10:
            return
        n = _norm(n)
        if uvs is None:
            t_axis = _norm(e1)
            b_axis = _norm(_cross(n, t_axis))
            s = max(uv_scale_m, 1e-4)
            uv0 = (0.0, 0.0)
            uv1 = (_dot(e1, t_axis) / s, _dot(e1, b_axis) / s)
            uv2 = (_dot(e2, t_axis) / s, _dot(e2, b_axis) / s)
            uvs = (uv0, uv1, uv2)
        ni = self._add_vn(n)
        tri = (
            (self._add_v(p0), self._add_vt(uvs[0]), ni),
            (self._add_v(p1), self._add_vt(uvs[1]), ni),
            (self._add_v(p2), self._add_vt(uvs[2]), ni),
        )
        self._faces_by_mat.setdefault(material, []).append(tri)

    def add_quad(
        self,
        p0: Vec3,
        p1: Vec3,
        p2: Vec3,
        p3: Vec3,
        material: str,
        uvs: tuple[Vec2, Vec2, Vec2, Vec2] | None = None,
        uv_scale_m: float = 1.0,
        flip: bool = False,
    ) -> None:
        """Add a flat quad (p0->p1->p2->p3 CCW looking at front face)."""
        if flip:
            p0, p1, p2, p3 = p0, p3, p2, p1
            if uvs is not None:
                uvs = (uvs[0], uvs[3], uvs[2], uvs[1])
        if uvs is None:
            w = _length(_sub(p1, p0)) / max(uv_scale_m, 1e-4)
            h = _length(_sub(p3, p0)) / max(uv_scale_m, 1e-4)
            uvs = ((0.0, 0.0), (w, 0.0), (w, h), (0.0, h))
        self.add_triangle(p0, p1, p2, material, (uvs[0], uvs[1], uvs[2]))
        self.add_triangle(p0, p2, p3, material, (uvs[0], uvs[2], uvs[3]))

    def add_box(
        self,
        cx: float,
        cy: float,
        z0: float,
        length: float,
        width: float,
        height: float,
        material: str,
        bearing_deg: float = 90.0,
        top_material: str | None = None,
        side_material: str | None = None,
        front_material: str | None = None,
        back_material: str | None = None,
        bottom: bool = False,
        uv_scale_m: float = 2.0,
    ) -> None:
        """Add an oriented box with bottom face at z0, `length` along bearing_deg, `width` perpendicular."""
        fwd, left = _bearing_basis(bearing_deg)
        hl = length * 0.5
        hw = width * 0.5
        z1 = z0 + height

        def pt(u: float, v: float, w: float) -> Vec3:
            return _local_to_enu(cx, cy, 0.0, fwd, left, u, v, w)

        # Bottom corners (CCW from above: back-right, front-right, front-left, back-left)
        b0 = pt(-hl, -hw, z0)
        b1 = pt(+hl, -hw, z0)
        b2 = pt(+hl, +hw, z0)
        b3 = pt(-hl, +hw, z0)
        t0 = pt(-hl, -hw, z1)
        t1 = pt(+hl, -hw, z1)
        t2 = pt(+hl, +hw, z1)
        t3 = pt(-hl, +hw, z1)

        m_side = side_material or material
        m_front = front_material or m_side
        m_back = back_material or m_side
        m_top = top_material or material

        # Right side (-left): b0 -> b1 -> t1 -> t0 (outward normal = right)
        self.add_quad(b0, b1, t1, t0, m_side, uv_scale_m=uv_scale_m)
        # Front (+fwd): b1 -> b2 -> t2 -> t1
        self.add_quad(b1, b2, t2, t1, m_front, uv_scale_m=uv_scale_m)
        # Left side (+left): b2 -> b3 -> t3 -> t2
        self.add_quad(b2, b3, t3, t2, m_side, uv_scale_m=uv_scale_m)
        # Back (-fwd): b3 -> b0 -> t0 -> t3
        self.add_quad(b3, b0, t0, t3, m_back, uv_scale_m=uv_scale_m)
        # Top (+Z): t0 -> t1 -> t2 -> t3
        self.add_quad(t0, t1, t2, t3, m_top, uv_scale_m=uv_scale_m)
        if bottom:
            self.add_quad(b3, b2, b1, b0, m_side, uv_scale_m=uv_scale_m)

    def add_extruded_polygon(
        self,
        polygon_xy: Sequence[Vec2],
        z0: float,
        z1: float,
        material: str,
        top_material: str | None = None,
        side_material: str | None = None,
        bottom: bool = False,
        uv_scale_m: float = 2.0,
    ) -> None:
        """Extrude any simple 2D polygon in ENU XY from z0 to z1."""
        pts = list(polygon_xy)
        if len(pts) < 3:
            return
        if _polygon_signed_area(pts) < 0:
            pts.reverse()
        m_side = side_material or material
        m_top = top_material or material
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.add_quad(
                (x0, y0, z0),
                (x1, y1, z0),
                (x1, y1, z1),
                (x0, y0, z1),
                m_side,
                uv_scale_m=uv_scale_m,
            )
        tris = triangulate_polygon_2d(pts)
        s = max(uv_scale_m, 1e-4)
        for ia, ib, ic in tris:
            a, b, c = pts[ia], pts[ib], pts[ic]
            self.add_triangle(
                (a[0], a[1], z1),
                (b[0], b[1], z1),
                (c[0], c[1], z1),
                m_top,
                uvs=((a[0] / s, a[1] / s), (b[0] / s, b[1] / s), (c[0] / s, c[1] / s)),
            )
            if bottom:
                self.add_triangle(
                    (a[0], a[1], z0),
                    (c[0], c[1], z0),
                    (b[0], b[1], z0),
                    m_side,
                    uvs=((a[0] / s, a[1] / s), (c[0] / s, c[1] / s), (b[0] / s, b[1] / s)),
                )

    def add_pitched_roof(
        self,
        cx: float,
        cy: float,
        z_eave: float,
        length: float,
        width: float,
        ridge_height: float,
        bearing_deg: float = 90.0,
        eave_overhang: float = 0.5,
        gable_overhang: float = 0.35,
        roof_thickness: float = 0.16,
        roof_material: str = "clay_tile_dark",
        gable_material: str = "white_plaster",
        soffit_material: str = "dark_wood",
        ridge_cap: bool = True,
        uv_scale_m: float = 1.5,
    ) -> None:
        """Add a double-pitched roof whose ridge runs along `bearing_deg` (`length`),
        sloping down on left and right sides (`width`). Includes deep overhanging eaves,
        thickness/soffit, gable triangles, and ridge beam."""
        fwd, left = _bearing_basis(bearing_deg)
        hl_wall = length * 0.5
        hw_wall = width * 0.5
        hl = hl_wall + gable_overhang
        hw = hw_wall + eave_overhang

        def pt(u: float, v: float, w: float) -> Vec3:
            return _local_to_enu(cx, cy, z_eave, fwd, left, u, v, w)

        # Calculate drop at overhang so slope stays continuous
        slope = ridge_height / max(hw_wall, 0.1)
        z_drop = -eave_overhang * slope
        th = roof_thickness

        # Top roof planes
        r_back_top = pt(-hl, 0.0, ridge_height + th)
        r_fwd_top = pt(+hl, 0.0, ridge_height + th)
        e_rb_top = pt(-hl, -hw, z_drop + th)
        e_rf_top = pt(+hl, -hw, z_drop + th)
        e_lb_top = pt(-hl, +hw, z_drop + th)
        e_lf_top = pt(+hl, +hw, z_drop + th)

        # Bottom soffit planes
        r_back_bot = pt(-hl, 0.0, ridge_height)
        r_fwd_bot = pt(+hl, 0.0, ridge_height)
        e_rb_bot = pt(-hl, -hw, z_drop)
        e_rf_bot = pt(+hl, -hw, z_drop)
        e_lb_bot = pt(-hl, +hw, z_drop)
        e_lf_bot = pt(+hl, +hw, z_drop)

        # Right slope top (outward normal: +right, +up)
        self.add_quad(e_rb_top, e_rf_top, r_fwd_top, r_back_top, roof_material, uv_scale_m=uv_scale_m)
        # Left slope top (outward normal: +left, +up)
        self.add_quad(r_back_top, r_fwd_top, e_lf_top, e_lb_top, roof_material, uv_scale_m=uv_scale_m)

        # Soffits (underside of eaves)
        self.add_quad(e_rf_bot, e_rb_bot, r_back_bot, r_fwd_bot, soffit_material, uv_scale_m=uv_scale_m)
        self.add_quad(r_fwd_bot, r_back_bot, e_lb_bot, e_lf_bot, soffit_material, uv_scale_m=uv_scale_m)

        # Fascia edges along eaves and gables
        self.add_quad(e_rb_bot, e_rf_bot, e_rf_top, e_rb_top, soffit_material, uv_scale_m=uv_scale_m)
        self.add_quad(e_lf_bot, e_lb_bot, e_lb_top, e_lf_top, soffit_material, uv_scale_m=uv_scale_m)
        # Front gable bargeboards
        self.add_quad(e_rf_bot, r_fwd_bot, r_fwd_top, e_rf_top, soffit_material, uv_scale_m=uv_scale_m)
        self.add_quad(r_fwd_bot, e_lf_bot, e_lf_top, r_fwd_top, soffit_material, uv_scale_m=uv_scale_m)
        # Back gable bargeboards
        self.add_quad(r_back_bot, e_rb_bot, e_rb_top, r_back_top, soffit_material, uv_scale_m=uv_scale_m)
        self.add_quad(e_lb_bot, r_back_bot, r_back_top, e_lb_top, soffit_material, uv_scale_m=uv_scale_m)

        # Gable end wall triangles (at +-hl_wall)
        gf_r = pt(+hl_wall, -hw_wall, 0.0)
        gf_l = pt(+hl_wall, +hw_wall, 0.0)
        gf_t = pt(+hl_wall, 0.0, ridge_height)
        self.add_triangle(gf_r, gf_l, gf_t, gable_material, uv_scale_m=uv_scale_m)

        gb_r = pt(-hl_wall, -hw_wall, 0.0)
        gb_l = pt(-hl_wall, +hw_wall, 0.0)
        gb_t = pt(-hl_wall, 0.0, ridge_height)
        self.add_triangle(gb_l, gb_r, gb_t, gable_material, uv_scale_m=uv_scale_m)

        if ridge_cap:
            self.add_box(
                cx,
                cy,
                z_eave + ridge_height + th * 0.6,
                length + gable_overhang * 2.0 + 0.1,
                0.26,
                0.24,
                roof_material,
                bearing_deg=bearing_deg,
                uv_scale_m=1.0,
            )

    def add_matouqiang_gable(
        self,
        cx: float,
        cy: float,
        z_base: float,
        width: float,
        base_height: float,
        step_height: float = 0.75,
        steps: int = 3,
        wall_thickness: float = 0.36,
        bearing_deg: float = 90.0,
        wall_material: str = "white_plaster",
        cap_material: str = "clay_tile_dark",
    ) -> None:
        """Add a stepped Jiangnan horse-head gable wall (马头墙).
        `bearing_deg` is normal to the gable face; `width` spans perpendicular to `bearing_deg`."""
        for s in range(steps):
            frac = 1.0 - (s / max(steps, 1)) * 0.62
            w_tier = width * frac
            z0 = z_base + s * step_height
            h_tier = base_height if s == 0 else step_height
            tier_z0 = z_base if s == 0 else z_base + base_height + (s - 1) * step_height
            self.add_box(
                cx,
                cy,
                tier_z0,
                wall_thickness,
                w_tier,
                h_tier,
                wall_material,
                bearing_deg=bearing_deg,
                top_material=cap_material,
            )
            # Dark overhanging tile coping cap
            self.add_box(
                cx,
                cy,
                tier_z0 + h_tier,
                wall_thickness + 0.24,
                w_tier + 0.22,
                0.14,
                cap_material,
                bearing_deg=bearing_deg,
            )

    def add_ribbon_strip(
        self,
        path_xy: Sequence[Vec2],
        width: float,
        z0: float,
        z1: float,
        material: str,
        side_material: str | None = None,
        uv_scale_m: float = 4.0,
        offset_right_m: float = 0.0,
    ) -> None:
        """Extrude a 2D polyline in ENU into a 3D road/curb/viaduct/embankment strip."""
        pts = list(path_xy)
        if len(pts) < 2:
            return
        m_side = side_material or material
        half_w = width * 0.5
        left_pts: list[Vec2] = []
        right_pts: list[Vec2] = []
        cum_dist: list[float] = [0.0]

        for i in range(1, len(pts)):
            dx = pts[i][0] - pts[i - 1][0]
            dy = pts[i][1] - pts[i - 1][1]
            cum_dist.append(cum_dist[-1] + math.hypot(dx, dy))

        for i, (px, py) in enumerate(pts):
            if i == 0:
                tx = pts[1][0] - pts[0][0]
                ty = pts[1][1] - pts[0][1]
            elif i == len(pts) - 1:
                tx = pts[-1][0] - pts[-2][0]
                ty = pts[-1][1] - pts[-2][1]
            else:
                t1x, t1y = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
                l1 = max(math.hypot(t1x, t1y), 1e-6)
                t2x, t2y = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
                l2 = max(math.hypot(t2x, t2y), 1e-6)
                tx = t1x / l1 + t2x / l2
                ty = t1y / l1 + t2y / l2
            tl = max(math.hypot(tx, ty), 1e-6)
            tx /= tl
            ty /= tl
            # Left normal in ENU (+X=E, +Y=N): (-ty, tx); Right normal: (ty, -tx)
            lx, ly = -ty, tx
            rx, ry = ty, -tx
            cx = px + rx * offset_right_m
            cy = py + ry * offset_right_m
            left_pts.append((cx + lx * half_w, cy + ly * half_w))
            right_pts.append((cx + rx * half_w, cy + ry * half_w))

        s = max(uv_scale_m, 1e-4)
        for i in range(len(pts) - 1):
            u0 = cum_dist[i] / s
            u1 = cum_dist[i + 1] / s
            v_w = width / s
            r0, r1 = right_pts[i], right_pts[i + 1]
            l0, l1 = left_pts[i], left_pts[i + 1]
            # Top face (CCW from above: r0 -> r1 -> l1 -> l0)
            self.add_quad(
                (r0[0], r0[1], z1),
                (r1[0], r1[1], z1),
                (l1[0], l1[1], z1),
                (l0[0], l0[1], z1),
                material,
                uvs=((u0, 0.0), (u1, 0.0), (u1, v_w), (u0, v_w)),
            )
            if abs(z1 - z0) > 1e-4:
                # Right side
                self.add_quad(
                    (r0[0], r0[1], z0),
                    (r1[0], r1[1], z0),
                    (r1[0], r1[1], z1),
                    (r0[0], r0[1], z1),
                    m_side,
                    uv_scale_m=uv_scale_m,
                )
                # Left side
                self.add_quad(
                    (l1[0], l1[1], z0),
                    (l0[0], l0[1], z0),
                    (l0[0], l0[1], z1),
                    (l1[0], l1[1], z1),
                    m_side,
                    uv_scale_m=uv_scale_m,
                )
                # Bottom soffit (important for elevated viaducts!)
                self.add_quad(
                    (l0[0], l0[1], z0),
                    (l1[0], l1[1], z0),
                    (r1[0], r1[1], z0),
                    (r0[0], r0[1], z0),
                    m_side,
                    uv_scale_m=uv_scale_m,
                )
        # End caps
        if abs(z1 - z0) > 1e-4:
            self.add_quad(
                (left_pts[0][0], left_pts[0][1], z0),
                (right_pts[0][0], right_pts[0][1], z0),
                (right_pts[0][0], right_pts[0][1], z1),
                (left_pts[0][0], left_pts[0][1], z1),
                m_side,
                uv_scale_m=uv_scale_m,
            )
            self.add_quad(
                (right_pts[-1][0], right_pts[-1][1], z0),
                (left_pts[-1][0], left_pts[-1][1], z0),
                (left_pts[-1][0], left_pts[-1][1], z1),
                (right_pts[-1][0], right_pts[-1][1], z1),
                m_side,
                uv_scale_m=uv_scale_m,
            )

    def add_cylinder(
        self,
        cx: float,
        cy: float,
        z0: float,
        radius_bottom: float,
        radius_top: float,
        height: float,
        material: str,
        segments: int = 16,
        cap_top: bool = True,
        cap_bottom: bool = False,
        uv_scale_m: float = 2.0,
    ) -> None:
        """Add a vertical cylinder or tapered frustum/cone."""
        z1 = z0 + height
        s = max(uv_scale_m, 1e-4)
        circ = max(2.0 * math.pi * max(radius_bottom, radius_top), 0.1)
        for i in range(segments):
            a0 = (2.0 * math.pi * i) / segments
            a1 = (2.0 * math.pi * (i + 1)) / segments
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            b0 = (cx + radius_bottom * c0, cy + radius_bottom * s0, z0)
            b1 = (cx + radius_bottom * c1, cy + radius_bottom * s1, z0)
            t1 = (cx + radius_top * c1, cy + radius_top * s1, z1)
            t0 = (cx + radius_top * c0, cy + radius_top * s0, z1)
            u0 = (i / segments) * circ / s
            u1 = ((i + 1) / segments) * circ / s
            v1 = height / s
            if radius_top > 1e-5:
                self.add_quad(b0, b1, t1, t0, material, uvs=((u0, 0.0), (u1, 0.0), (u1, v1), (u0, v1)))
            else:
                self.add_triangle(b0, b1, (cx, cy, z1), material)
            if cap_top and radius_top > 1e-5:
                self.add_triangle((cx, cy, z1), t0, t1, material)
            if cap_bottom and radius_bottom > 1e-5:
                self.add_triangle((cx, cy, z0), b1, b0, material)

    def add_staircase(
        self,
        cx: float,
        cy: float,
        z0: float,
        length: float,
        width: float,
        height: float,
        bearing_deg: float = 90.0,
        steps: int = 12,
        step_material: str = "concrete_light",
        rail_material: str | None = None,
        rail_height: float = 1.0,
    ) -> None:
        """Add a stepped staircase ascending along `bearing_deg` from (cx, cy, z0) forward by `length`."""
        fwd, left = _bearing_basis(bearing_deg)
        step_l = length / max(steps, 1)
        step_h = height / max(steps, 1)
        for i in range(steps):
            u_center = (i + 0.5) * step_l
            px = cx + u_center * fwd[0]
            py = cy + u_center * fwd[1]
            # Solid riser under each tread for clean shadow & zero gaps
            self.add_box(
                px,
                py,
                z0,
                step_l + 0.02,
                width,
                (i + 1) * step_h,
                step_material,
                bearing_deg=bearing_deg,
            )
        if rail_material:
            for side in (-1.0, 1.0):
                off = side * (width * 0.5 - 0.08)
                # Sloped rail using lofted rail beam
                p_start = _local_to_enu(cx, cy, z0, fwd, left, 0.0, off, 0.0)
                p_end = _local_to_enu(cx, cy, z0, fwd, left, length, off, height)
                w_r = 0.08
                r0 = [
                    _local_to_enu(cx, cy, z0, fwd, left, 0.0, off - w_r, 0.0),
                    _local_to_enu(cx, cy, z0, fwd, left, 0.0, off + w_r, 0.0),
                    _local_to_enu(cx, cy, z0, fwd, left, 0.0, off + w_r, rail_height),
                    _local_to_enu(cx, cy, z0, fwd, left, 0.0, off - w_r, rail_height),
                ]
                r1 = [
                    _local_to_enu(cx, cy, z0, fwd, left, length, off - w_r, height),
                    _local_to_enu(cx, cy, z0, fwd, left, length, off + w_r, height),
                    _local_to_enu(cx, cy, z0, fwd, left, length, off + w_r, height + rail_height),
                    _local_to_enu(cx, cy, z0, fwd, left, length, off - w_r, height + rail_height),
                ]
                self.add_loft([r0, r1], rail_material, closed_v=True, cap_start=True, cap_end=True)

    def add_loft(
        self,
        rings: Sequence[Sequence[Vec3]],
        material: str,
        closed_u: bool = False,
        closed_v: bool = True,
        cap_start: bool = False,
        cap_end: bool = False,
        uv_scale_m: float = 3.0,
        flip: bool = False,
    ) -> None:
        """Loft a smooth multi-quad mesh across a sequence of cross-section rings.
        Each ring must have the same number of vertices >= 2."""
        if len(rings) < 2:
            return
        m = len(rings[0])
        n_rings = len(rings)
        seg_u = n_rings if closed_u else n_rings - 1
        seg_v = m if closed_v else m - 1
        s = max(uv_scale_m, 1e-4)

        for i in range(seg_u):
            r0 = rings[i]
            r1 = rings[(i + 1) % n_rings]
            for j in range(seg_v):
                jn = (j + 1) % m
                p00, p01 = r0[j], r0[jn]
                p10, p11 = r1[j], r1[jn]
                self.add_quad(p00, p01, p11, p10, material, uv_scale_m=s, flip=flip)

        if cap_start and m >= 3:
            c = tuple(sum(p[k] for p in rings[0]) / m for k in range(3))
            for j in range(m):
                p0 = rings[0][j]
                p1 = rings[0][(j + 1) % m]
                self.add_triangle(c, p1, p0, material, flip=flip)
        if cap_end and m >= 3:
            c = tuple(sum(p[k] for p in rings[-1]) / m for k in range(3))
            for j in range(m):
                p0 = rings[-1][j]
                p1 = rings[-1][(j + 1) % m]
                self.add_triangle(c, p0, p1, material, flip=flip)

    def add_textured_panel(
        self,
        cx: float,
        cy: float,
        cz: float,
        width: float,
        height: float,
        facing_bearing_deg: float,
        front_material: str,
        back_material: str = "metal_dark",
        thickness: float = 0.08,
    ) -> None:
        """Add a vertical signage panel whose front face points toward `facing_bearing_deg`
        with exact [0..1]x[0..1] upright non-mirrored UVs for readable Chinese text."""
        fwd, left = _bearing_basis(facing_bearing_deg)
        hw = width * 0.5
        hh = height * 0.5
        ht = thickness * 0.5

        def pt(u: float, v: float, w: float) -> Vec3:
            return _local_to_enu(cx, cy, cz, fwd, left, u, v, w)

        # Viewer faces -fwd (looking at front face). From viewer's perspective:
        # viewer's LEFT is +left? Wait: viewer looks opposite to fwd!
        # If front faces South (180), fwd=(0,-1), left=(1,0)=East.
        # Viewer looking North (0) sees West (-left) on viewer's LEFT and East (+left) on viewer's RIGHT!
        # So left-to-right across the sign as read by viewer is: +left -> -left?
        # Wait: let's check carefully!
        # Front face faces `fwd`. Viewer stands at +fwd looking toward -fwd.
        # Viewer's forward = -fwd. Viewer's UP = +Z.
        # Viewer's RIGHT = (-fwd) x (+Z) = -(fwd x Z) = -right = +left!
        # YES! Viewer's LEFT = -left, Viewer's RIGHT = +left!
        # Let's check with example: front faces South (180°). fwd=(0,-1), left=(+1,0)=East.
        # Viewer stands South looking North. Viewer's LEFT is West (-1, 0) = -left! Viewer's RIGHT is East (+1,0) = +left!
        # Outward front quad CCW from viewer: bottom-left (-left,-hh) -> bottom-right (+left,-hh) -> top-right (+left,+hh) -> top-left (-left,+hh)!
        f_bl = pt(+ht, -hw, -hh)
        f_br = pt(+ht, +hw, -hh)
        f_tr = pt(+ht, +hw, +hh)
        f_tl = pt(+ht, -hw, +hh)

        # Standard OBJ/UE UVs: u=0 left, u=1 right; v=0 bottom, v=1 top (UE flips V on image load -> v=1 is top of PNG!)
        self.add_quad(
            f_bl,
            f_br,
            f_tr,
            f_tl,
            front_material,
            uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
        )

        # Back and sides of sign box
        b_bl = pt(-ht, -hw, -hh)
        b_br = pt(-ht, +hw, -hh)
        b_tr = pt(-ht, +hw, +hh)
        b_tl = pt(-ht, -hw, +hh)
        self.add_quad(b_br, b_bl, b_tl, b_tr, back_material)
        self.add_quad(b_bl, f_bl, f_tl, b_tl, back_material)
        self.add_quad(f_br, b_br, b_tr, f_tr, back_material)
        self.add_quad(f_tl, f_tr, b_tr, b_tl, back_material)
        self.add_quad(b_bl, b_br, f_br, f_bl, back_material)

    def add_tree(
        self,
        cx: float,
        cy: float,
        z0: float,
        height: float = 8.0,
        canopy_radius: float = 2.6,
        trunk_material: str = "tree_bark",
        foliage_material: str = "foliage_green",
        style: str = "deciduous",
        seed: int = 0,
    ) -> None:
        """Add an organic multi-cluster stylized tree (deciduous / poplar / willow / camphor)."""
        rng = random.Random(seed)
        trunk_h = height * (0.42 if style != "willow" else 0.36)
        trunk_r = max(0.12, min(0.28, height * 0.024))
        self.add_cylinder(cx, cy, z0, trunk_r * 1.25, trunk_r * 0.72, trunk_h, trunk_material, segments=8)

        # Add 2-3 small branches
        for b in range(3):
            ang = (2.0 * math.pi * b / 3.0) + rng.uniform(-0.3, 0.3)
            bx = cx + math.cos(ang) * canopy_radius * 0.28
            by = cy + math.sin(ang) * canopy_radius * 0.28
            self.add_cylinder(bx, by, z0 + trunk_h * 0.78, trunk_r * 0.45, trunk_r * 0.25, height * 0.22, trunk_material, segments=6)

        # Multi-lobe icosphere/faceted foliage clusters
        canopy_base_z = z0 + trunk_h * 0.85
        canopy_h = height - trunk_h * 0.78
        if style == "poplar":
            lobes = [
                (0.0, 0.0, canopy_h * 0.45, canopy_radius * 0.78, canopy_h * 0.55),
                (0.25, 0.15, canopy_h * 0.28, canopy_radius * 0.65, canopy_h * 0.38),
                (-0.22, -0.18, canopy_h * 0.68, canopy_radius * 0.62, canopy_h * 0.38),
            ]
        elif style == "willow":
            lobes = [
                (0.0, 0.0, canopy_h * 0.58, canopy_radius * 0.95, canopy_h * 0.48),
                (0.45, 0.2, canopy_h * 0.25, canopy_radius * 0.68, canopy_h * 0.55),
                (-0.42, 0.28, canopy_h * 0.22, canopy_radius * 0.65, canopy_h * 0.55),
                (0.1, -0.45, canopy_h * 0.26, canopy_radius * 0.65, canopy_h * 0.52),
            ]
        else:
            lobes = [
                (0.0, 0.0, canopy_h * 0.52, canopy_radius * 0.88, canopy_h * 0.50),
                (0.42, 0.18, canopy_h * 0.38, canopy_radius * 0.66, canopy_h * 0.40),
                (-0.38, 0.25, canopy_h * 0.42, canopy_radius * 0.64, canopy_h * 0.38),
                (0.12, -0.40, canopy_h * 0.36, canopy_radius * 0.65, canopy_h * 0.38),
                (-0.18, -0.22, canopy_h * 0.66, canopy_radius * 0.58, canopy_h * 0.36),
            ]

        for ox, oy, oz, rx, rz in lobes:
            jx = cx + ox * canopy_radius + rng.uniform(-0.18, 0.18)
            jy = cy + oy * canopy_radius + rng.uniform(-0.18, 0.18)
            jz = canopy_base_z + oz
            self._add_ellipsoid(jx, jy, jz, rx, rx, rz, foliage_material, lat_segs=5, lon_segs=8, jitter=0.08, rng=rng)

    def _add_ellipsoid(
        self,
        cx: float,
        cy: float,
        cz: float,
        rx: float,
        ry: float,
        rz: float,
        material: str,
        lat_segs: int = 5,
        lon_segs: int = 8,
        jitter: float = 0.0,
        rng: random.Random | None = None,
    ) -> None:
        rings: list[list[Vec3]] = []
        for i in range(1, lat_segs):
            phi = -math.pi * 0.5 + math.pi * (i / lat_segs)
            cp, sp = math.cos(phi), math.sin(phi)
            ring: list[Vec3] = []
            for j in range(lon_segs):
                theta = 2.0 * math.pi * j / lon_segs
                j_fac = 1.0 + (rng.uniform(-jitter, jitter) if (rng and jitter > 0) else 0.0)
                x = cx + rx * cp * math.cos(theta) * j_fac
                y = cy + ry * cp * math.sin(theta) * j_fac
                z = cz + rz * sp * j_fac
                ring.append((x, y, z))
            rings.append(ring)

        south = (cx, cy, cz - rz)
        north = (cx, cy, cz + rz)
        for j in range(lon_segs):
            jn = (j + 1) % lon_segs
            self.add_triangle(south, rings[0][jn], rings[0][j], material)
            self.add_triangle(north, rings[-1][j], rings[-1][jn], material)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for j in range(lon_segs):
                jn = (j + 1) % lon_segs
                self.add_quad(r0[j], r0[jn], r1[jn], r1[j], material)

    def export_obj(self, obj_path: str | Path, scale_to_cm: float = 100.0) -> Path:
        """Write OBJ file scaled to UE centimeters. Creates parent directories."""
        path = Path(obj_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(f"# AutoSim2 CityGen Mesh: {self.name}\n")
            f.write(f"o {self.name}\n")
            for x, y, z in self._verts:
                f.write(f"v {x * scale_to_cm:.3f} {y * scale_to_cm:.3f} {z * scale_to_cm:.3f}\n")
            for u, v in self._uvs:
                f.write(f"vt {u:.5f} {v:.5f}\n")
            for nx, ny, nz in self._normals:
                f.write(f"vn {nx:.5f} {ny:.5f} {nz:.5f}\n")
            for mat_name, faces in self._faces_by_mat.items():
                f.write(f"usemtl {mat_name}\n")
                for face in faces:
                    tokens = " ".join(f"{vi}/{ti}/{ni}" for vi, ti, ni in face)
                    f.write(f"f {tokens}\n")
        return path
