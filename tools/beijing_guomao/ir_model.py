"""
Clean-Room Metric ENU Intermediate Representation (IR) & 3D CJK Typography Kernel
for AutoSim2 Beijing Guomao CBD (Dual-Track: Route A Cycles & Route B UE 5.8).

All geometry is authored in right-handed local metric ENU coordinates:
  +X = East (m), +Y = North (m), +Z = Up (m, road datum = 0.0 m).
"""

from __future__ import annotations

import json
import math
import random
from array import array
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import mapbox_earcut as earcut
import numpy as np
import shapely
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "beijing_guomao"
FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\NotoSansSC-VF.ttf"),
    Path(r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf"),
    Path(r"C:\Windows\Fonts\msyhbd.ttc"),
    Path(r"C:\Windows\Fonts\simhei.ttf"),
]

BOX_QUADS = (
    (3, 2, 1, 0),
    (4, 5, 6, 7),
    (0, 1, 5, 4),
    (1, 2, 6, 5),
    (2, 3, 7, 6),
    (3, 0, 4, 7),
)


def hex_to_rgb(color: str | Sequence[float]) -> List[float]:
    if isinstance(color, str):
        c = color.strip().lstrip("#")
        if len(c) == 3:
            c = "".join(ch * 2 for ch in c)
        return [int(c[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [float(color[0]), float(color[1]), float(color[2])]


@lru_cache(maxsize=64)
def unit_ring(segments: int) -> Tuple[Tuple[float, float], ...]:
    return tuple(
        (math.cos(2.0 * math.pi * i / segments), math.sin(2.0 * math.pi * i / segments))
        for i in range(segments)
    )


def ensure_ccw_2d(pts: Sequence[Sequence[float]]) -> List[Tuple[float, float]]:
    cleaned: List[Tuple[float, float]] = []
    for p in pts:
        xy = (float(p[0]), float(p[1]))
        if not cleaned or (abs(xy[0] - cleaned[-1][0]) > 1e-5 or abs(xy[1] - cleaned[-1][1]) > 1e-5):
            cleaned.append(xy)
    if len(cleaned) > 1 and abs(cleaned[0][0] - cleaned[-1][0]) <= 1e-5 and abs(cleaned[0][1] - cleaned[-1][1]) <= 1e-5:
        cleaned.pop()
    area2 = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(cleaned, cleaned[1:] + cleaned[:1]))
    if area2 < 0.0:
        cleaned.reverse()
    return cleaned


class _GlyphOutlinePen(BasePen):
    def __init__(self, glyph_set: Any):
        super().__init__(glyph_set)
        self.contours: List[List[Tuple[float, float]]] = []

    def _moveTo(self, p0: Tuple[float, float]) -> None:
        self.contours.append([(float(p0[0]), float(p0[1]))])

    def _lineTo(self, p1: Tuple[float, float]) -> None:
        self.contours[-1].append((float(p1[0]), float(p1[1])))

    def _curveToOne(self, p1: Tuple[float, float], p2: Tuple[float, float], p3: Tuple[float, float]) -> None:
        p0 = self.contours[-1][-1]
        for step in range(1, 6):
            t = step / 5.0
            u = 1.0 - t
            x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
            y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
            self.contours[-1].append((x, y))

    def _qCurveToOne(self, p1: Tuple[float, float], p2: Tuple[float, float]) -> None:
        p0 = self.contours[-1][-1]
        bend = max(abs(p0[0] - 2.0 * p1[0] + p2[0]), abs(p0[1] - 2.0 * p1[1] + p2[1]))
        steps = max(2, min(8, int(round(math.sqrt(bend * 0.14)))))
        for step in range(1, steps + 1):
            t = step / steps
            u = 1.0 - t
            x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
            y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
            self.contours[-1].append((x, y))

    def _closePath(self) -> None:
        pass


@lru_cache(maxsize=4)
def _load_font(bold: bool) -> Tuple[Any, Dict[int, str]]:
    font_path = next((p for p in FONT_CANDIDATES if p.exists()), None)
    if font_path is None:
        raise FileNotFoundError("No CJK TrueType/OpenType font found in C:\\Windows\\Fonts")
    tt = TTFont(str(font_path), fontNumber=0 if font_path.suffix.lower() == ".ttc" else None, lazy=True)
    if "fvar" in tt:
        gs = tt.getGlyphSet(location={"wght": 730 if bold else 460})
    else:
        gs = tt.getGlyphSet()
    return gs, tt.getBestCmap()


@lru_cache(maxsize=2048)
def _extrude_glyph_unit(ch: str, bold: bool) -> Tuple[float, List[Tuple[float, float, float]], List[Tuple[int, ...]]]:
    gs, cmap = _load_font(bold)
    if ch in (" ", "\t", "\n", "　"):
        space_name = cmap.get(ord(" "))
        adv = gs[space_name].width if space_name and space_name in gs else 500.0
        return float(adv), [], []
    gname = cmap.get(ord(ch)) or cmap.get(ord("·"))
    if not gname:
        return 500.0, [], []
    glyph = gs[gname]
    pen = _GlyphOutlinePen(gs)
    glyph.draw(pen)

    outers: List[Polygon] = []
    holes: List[Polygon] = []
    for raw in pen.contours:
        if len(raw) < 3:
            continue
        poly = Polygon(raw)
        if abs(poly.area) < 1.0:
            continue
        fixed = poly.buffer(0)
        if fixed.is_empty:
            continue
        # In font design coordinates (+Y up), TrueType outer contours are CW and holes are CCW
        if Polygon(raw).exterior.is_ccw:
            holes.append(fixed)
        else:
            outers.append(fixed)
    if not outers and holes:
        outers, holes = holes, []
    if not outers:
        return float(glyph.width), [], []

    resolved: List[Polygon] = []
    for ext in outers:
        inner = [h for h in holes if ext.covers(h.representative_point()) and h.area < ext.area]
        diff = ext.difference(shapely.union_all(inner)) if inner else ext
        resolved.append(diff)
    merged = shapely.union_all(resolved).simplify(1.6, preserve_topology=True)
    parts = [orient(p, sign=1.0) for p in shapely.get_parts(merged) if isinstance(p, Polygon) and p.area > 1.5]

    verts: List[Tuple[float, float, float]] = []
    faces: List[Tuple[int, ...]] = []
    for poly in parts:
        ring_2d: List[Tuple[float, float]] = []
        ring_ends: List[int] = []
        edge_pairs: List[Tuple[int, int]] = []
        for ring in [poly.exterior, *poly.interiors]:
            start = len(ring_2d)
            coords = [(float(x), float(y)) for x, y in list(ring.coords)[:-1]]
            if len(coords) < 3:
                continue
            ring_2d.extend(coords)
            end = len(ring_2d)
            ring_ends.append(end)
            for idx in range(start, end):
                nxt = idx + 1 if idx + 1 < end else start
                edge_pairs.append((idx, nxt))
        if not ring_ends:
            continue
        tris = earcut.triangulate_float64(
            np.asarray(ring_2d, dtype=np.float64),
            np.asarray(ring_ends, dtype=np.uint32),
        ).reshape(-1, 3)
        base_idx = len(verts)
        k = len(ring_2d)
        # Local text frame: X = horizontal advance, Z = vertical glyph height, -Y = front normal (extruded y in [-1, 0])
        for y_layer in (-1.0, 0.0):
            for gx, gz in ring_2d:
                verts.append((gx, y_layer, gz))
        # Front cap at y = -1.0 (facing -Y)
        for a, b, c in tris.tolist():
            faces.append((base_idx + c, base_idx + b, base_idx + a))
        # Back cap at y = 0.0 (facing +Y)
        for a, b, c in tris.tolist():
            faces.append((base_idx + k + a, base_idx + k + b, base_idx + k + c))
        # Side walls
        for a, b in edge_pairs:
            faces.append((base_idx + a, base_idx + b, base_idx + k + b, base_idx + k + a))
    return float(glyph.width), verts, faces


def triangulate_shapely_polygon(poly: Polygon) -> Tuple[List[Tuple[float, float]], np.ndarray, List[List[Tuple[float, float]]]]:
    p = orient(poly, sign=1.0)
    coords_2d: List[Tuple[float, float]] = []
    ring_ends: List[int] = []
    rings_raw: List[List[Tuple[float, float]]] = []
    for ring in [p.exterior, *p.interiors]:
        pts = [(float(x), float(y)) for x, y in list(ring.coords)[:-1]]
        if len(pts) < 3:
            continue
        coords_2d.extend(pts)
        ring_ends.append(len(coords_2d))
        rings_raw.append(pts)
    if not ring_ends:
        return [], np.zeros((0, 3), dtype=np.int32), []
    tris = earcut.triangulate_float64(
        np.asarray(coords_2d, dtype=np.float64),
        np.asarray(ring_ends, dtype=np.uint32),
    ).reshape(-1, 3)
    return coords_2d, tris, rings_raw


class MeshBuffer:
    """Flat C-friendly polygon buffer supporting arbitrary n-gons, face attributes, and box UVs."""

    def __init__(self, category: str, name: str, proto_id: Optional[str] = None):
        self.category = category
        self.name = name
        self.proto_id = proto_id
        self.verts = array("f")
        self.loops = array("i")
        self.loop_starts = array("i")
        self.loop_totals = array("i")
        self.mat_indices = array("i")
        self.panel_seeds = array("f")
        self.smooth_flags = array("b")
        self.explicit_uvs: List[Tuple[int, int, np.ndarray]] = []
        self.explicit_vnormals: List[Tuple[int, int, np.ndarray]] = []
        self.point_attrs: Dict[str, List[float]] = {}
        self.pending_texts: List[Tuple[str, Tuple[float, float, float], float, int, float, Optional[float], bool, float]] = []
        self._rng = random.Random(f"{category}/{name}")

    @property
    def num_verts(self) -> int:
        return len(self.verts) // 3

    @property
    def num_faces(self) -> int:
        return len(self.loop_starts)

    def add_mesh(
        self,
        vertices: Iterable[Sequence[float]],
        faces: Sequence[Sequence[int]],
        mat_idx: int | Sequence[int],
        smooth: bool | Sequence[bool] = False,
        seed_val: Optional[float | Sequence[float]] = None,
        loop_uvs: Optional[np.ndarray | Sequence[Sequence[float]]] = None,
        vert_normals: Optional[np.ndarray | Sequence[Sequence[float]]] = None,
    ) -> None:
        v_offset = self.num_verts
        for vx, vy, vz in vertices:
            self.verts.append(float(vx))
            self.verts.append(float(vy))
            self.verts.append(float(vz))
        v_after = self.num_verts
        if vert_normals is not None and v_after > v_offset:
            vn_arr = np.asarray(vert_normals, dtype=np.float32).reshape(-1, 3)
            if len(vn_arr) == (v_after - v_offset):
                self.explicit_vnormals.append((v_offset, v_after, vn_arr))
        n_faces = len(faces)
        if n_faces == 0:
            return
        l_before = len(self.loops)
        if isinstance(mat_idx, int):
            self.mat_indices.extend([mat_idx] * n_faces)
        else:
            self.mat_indices.extend(int(m) for m in mat_idx)

        if isinstance(smooth, bool):
            self.smooth_flags.extend([1 if smooth else 0] * n_faces)
        else:
            self.smooth_flags.extend(1 if s else 0 for s in smooth)

        if seed_val is None:
            self.panel_seeds.extend(self._rng.random() for _ in range(n_faces))
        elif isinstance(seed_val, (int, float)):
            self.panel_seeds.extend([float(seed_val)] * n_faces)
        else:
            self.panel_seeds.extend(float(sv) for sv in seed_val)

        for f in faces:
            fl = len(f)
            if fl < 3:
                raise ValueError(f"Degenerate face in {self.name}: {f}")
            self.loop_starts.append(len(self.loops))
            self.loop_totals.append(fl)
            for idx in f:
                self.loops.append(v_offset + int(idx))
        l_after = len(self.loops)
        if loop_uvs is not None and l_after > l_before:
            uv_arr = np.asarray(loop_uvs, dtype=np.float32).reshape(-1, 2)
            if len(uv_arr) == (l_after - l_before):
                self.explicit_uvs.append((l_before, l_after, uv_arr))

    def flush_texts(self) -> None:
        for text, pos, height, mat_idx, yaw, max_width, bold, depth in self.pending_texts:
            cursor = 0.0
            all_v: List[Tuple[float, float, float]] = []
            all_f: List[Tuple[int, ...]] = []
            for ch in text:
                adv, gv, gf = _extrude_glyph_unit(ch, bold)
                if gv:
                    off = len(all_v)
                    all_v.extend((vx + cursor, vy, vz) for vx, vy, vz in gv)
                    all_f.extend(tuple(idx + off for idx in face) for face in gf)
                cursor += adv + 32.0
            if not all_v:
                continue
            arr = np.asarray(all_v, dtype=np.float64)
            lo = arr.min(axis=0)
            hi = arr.max(axis=0)
            arr[:, 0] -= 0.5 * (lo[0] + hi[0])
            arr[:, 2] -= 0.5 * (lo[2] + hi[2])
            span_h = max(1.0, hi[2] - lo[2])
            span_w = max(1.0, hi[0] - lo[0])
            scale_z = height / span_h
            scale_x = min(scale_z, max_width / span_w) if max_width else scale_z
            arr[:, 0] *= scale_x
            arr[:, 1] *= max(0.005, depth)
            arr[:, 2] *= scale_z
            if abs(yaw) > 1e-7:
                c, s = math.cos(yaw), math.sin(yaw)
                x_new = arr[:, 0] * c - arr[:, 1] * s
                y_new = arr[:, 0] * s + arr[:, 1] * c
                arr[:, 0], arr[:, 1] = x_new, y_new
            arr += np.asarray(pos, dtype=np.float64)
            self.add_mesh(arr.tolist(), all_f, mat_idx, smooth=False, seed_val=0.5)
        self.pending_texts.clear()

    def compute_box_uvs(self) -> np.ndarray:
        """Vectorized 1-meter orthogonal box-projected UVs for all polygon loops."""
        n_loops = len(self.loops)
        if n_loops == 0 or self.num_faces == 0:
            return np.zeros((0, 2), dtype=np.float32)
        v = np.frombuffer(self.verts, dtype=np.float32).reshape(-1, 3)
        loops = np.frombuffer(self.loops, dtype=np.int32)
        starts = np.frombuffer(self.loop_starts, dtype=np.int32)
        totals = np.frombuffer(self.loop_totals, dtype=np.int32)

        p0 = v[loops[starts]]
        p1 = v[loops[starts + 1]]
        p2 = v[loops[starts + 2]]
        fn = np.cross(p1 - p0, p2 - p0)
        an = np.abs(fn)
        # 0 = X-dominant (project YZ), 1 = Y-dominant (project XZ), 2 = Z-dominant (project XY)
        axis = np.argmax(an, axis=1)
        loop_axis = np.repeat(axis, totals)
        lv = v[loops]

        uv = np.empty((n_loops, 2), dtype=np.float32)
        mx = loop_axis == 0
        my = loop_axis == 1
        mz = loop_axis == 2
        uv[mx, 0] = lv[mx, 1]
        uv[mx, 1] = lv[mx, 2]
        uv[my, 0] = lv[my, 0]
        uv[my, 1] = lv[my, 2]
        uv[mz, 0] = lv[mz, 0]
        uv[mz, 1] = lv[mz, 1]
        for l0, l1, uv_arr in self.explicit_uvs:
            uv[l0:l1] = uv_arr
        return uv

    def compute_vertex_normals_if_needed(self) -> Optional[np.ndarray]:
        if not self.explicit_vnormals or self.num_verts == 0:
            return None
        v = np.frombuffer(self.verts, dtype=np.float32).reshape(-1, 3)
        loops = np.frombuffer(self.loops, dtype=np.int32)
        starts = np.frombuffer(self.loop_starts, dtype=np.int32)
        totals = np.frombuffer(self.loop_totals, dtype=np.int32)
        vn = np.zeros((self.num_verts, 3), dtype=np.float32)
        if len(starts) > 0:
            p0 = v[loops[starts]]
            p1 = v[loops[starts + 1]]
            p2 = v[loops[starts + 2]]
            fn = np.cross(p1 - p0, p2 - p0)
            rep_fn = np.repeat(fn, totals, axis=0)
            np.add.at(vn, loops, rep_fn)
        norms = np.linalg.norm(vn, axis=1, keepdims=True)
        vn = np.where(norms > 1e-8, vn / np.maximum(norms, 1e-8), np.array([0.0, 0.0, 1.0], dtype=np.float32))
        for v0, v1, vn_arr in self.explicit_vnormals:
            vn[v0:v1] = vn_arr
        norms2 = np.linalg.norm(vn, axis=1, keepdims=True)
        return np.where(norms2 > 1e-8, vn / np.maximum(norms2, 1e-8), np.array([0.0, 0.0, 1.0], dtype=np.float32)).astype(np.float32)

    def save_npz(self, path: Path) -> Dict[str, Any]:
        self.flush_texts()
        uvs = self.compute_box_uvs()
        vnormals = self.compute_vertex_normals_if_needed()
        arrays: Dict[str, Any] = {
            "verts": np.frombuffer(self.verts, dtype=np.float32),
            "loops": np.frombuffer(self.loops, dtype=np.int32),
            "loop_starts": np.frombuffer(self.loop_starts, dtype=np.int32),
            "loop_totals": np.frombuffer(self.loop_totals, dtype=np.int32),
            "mat_indices": np.frombuffer(self.mat_indices, dtype=np.int32),
            "panel_seeds": np.frombuffer(self.panel_seeds, dtype=np.float32),
            "smooth_flags": np.ascontiguousarray(np.frombuffer(self.smooth_flags, dtype=np.int8)),
            "uvs": uvs.ravel(),
        }
        if vnormals is not None:
            arrays["vert_normals"] = vnormals.ravel()
        for k, vals in self.point_attrs.items():
            arrays[f"attr_{k}"] = np.asarray(vals, dtype=np.float32)
        np.savez_compressed(path, **arrays)
        return {
            "name": self.name,
            "category": self.category,
            "proto_id": self.proto_id,
            "file": path.name,
            "num_verts": self.num_verts,
            "num_faces": self.num_faces,
            "num_loops": len(self.loops),
            "point_attrs": list(self.point_attrs.keys()),
        }


class TransformScope:
    """Rigid local Z-yaw + translation modeling cursor writing into a MeshBuffer."""

    def __init__(self, buf: MeshBuffer, origin: Tuple[float, float, float] = (0.0, 0.0, 0.0), yaw: float = 0.0):
        self.buf = buf
        self.origin = origin
        self.yaw = yaw
        self._c = math.cos(yaw)
        self._s = math.sin(yaw)
        self._identity = abs(yaw) < 1e-8 and origin == (0.0, 0.0, 0.0)

    def to_world(self, pt: Sequence[float]) -> Tuple[float, float, float]:
        if self._identity:
            return (float(pt[0]), float(pt[1]), float(pt[2]))
        ox, oy, oz = self.origin
        x, y, z = float(pt[0]), float(pt[1]), float(pt[2])
        return (ox + self._c * x - self._s * y, oy + self._s * x + self._c * y, oz + z)

    def child(self, local_origin: Sequence[float], delta_yaw: float = 0.0) -> "TransformScope":
        return TransformScope(self.buf, self.to_world(local_origin), self.yaw + delta_yaw)

    def mesh(
        self,
        verts: Sequence[Sequence[float]],
        faces: Sequence[Sequence[int]],
        mat: int | Sequence[int],
        smooth: bool | Sequence[bool] = False,
        seed_val: Optional[float | Sequence[float]] = None,
        loop_uvs: Optional[np.ndarray | Sequence[Sequence[float]]] = None,
        vert_normals: Optional[np.ndarray | Sequence[Sequence[float]]] = None,
    ) -> None:
        wverts = verts if self._identity else [self.to_world(p) for p in verts]
        wnorms = vert_normals
        if vert_normals is not None and abs(self.yaw) > 1e-8:
            vn_arr = np.asarray(vert_normals, dtype=np.float32).reshape(-1, 3).copy()
            nx = self._c * vn_arr[:, 0] - self._s * vn_arr[:, 1]
            ny = self._s * vn_arr[:, 0] + self._c * vn_arr[:, 1]
            vn_arr[:, 0], vn_arr[:, 1] = nx, ny
            wnorms = vn_arr
        self.buf.add_mesh(wverts, faces, mat, smooth=smooth, seed_val=seed_val, loop_uvs=loop_uvs, vert_normals=wnorms)

    def quad(
        self,
        p0: Sequence[float],
        p1: Sequence[float],
        p2: Sequence[float],
        p3: Sequence[float],
        mat: int,
        seed_val: Optional[float] = None,
        loop_uvs: Optional[Sequence[Sequence[float]]] = None,
    ) -> None:
        self.mesh((p0, p1, p2, p3), ((0, 1, 2, 3),), mat, seed_val=seed_val, loop_uvs=loop_uvs)

    def poster_quad(self, center: Sequence[float], width: float, height: float, mat: int) -> None:
        """Upright vertical 0..1 UV graphic quad in local XZ plane facing -Y (standard TransformScope front)."""
        cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
        hw, hh = width * 0.5, height * 0.5
        self.mesh(
            ((cx - hw, cy, cz - hh), (cx + hw, cy, cz - hh), (cx + hw, cy, cz + hh), (cx - hw, cy, cz + hh)),
            ((0, 1, 2, 3),),
            mat,
            loop_uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
        )

    def poly3d(self, pts: Sequence[Sequence[float]], mat: int, seed_val: Optional[float] = None) -> None:
        if len(pts) >= 3:
            self.mesh(pts, (tuple(range(len(pts))),), mat, seed_val=seed_val)

    def box(self, center: Sequence[float], size: Sequence[float], mat: int, local_yaw: float = 0.0, seed_val: Optional[float] = None) -> None:
        wx, wy, wz = self.to_world(center)
        hx, hy, hz = abs(size[0]) * 0.5, abs(size[1]) * 0.5, abs(size[2]) * 0.5
        if min(hx, hy, hz) < 1e-5:
            return
        ang = self.yaw + local_yaw
        c, s = (self._c, self._s) if abs(local_yaw) < 1e-8 else (math.cos(ang), math.sin(ang))
        dx0, dy0 = hx * c - hy * s, hx * s + hy * c
        dx1, dy1 = hx * c + hy * s, hx * s - hy * c
        z0, z1 = wz - hz, wz + hz
        corners = (
            (wx - dx0, wy - dy0, z0),
            (wx + dx1, wy + dy1, z0),
            (wx + dx0, wy + dy0, z0),
            (wx - dx1, wy - dy1, z0),
            (wx - dx0, wy - dy0, z1),
            (wx + dx1, wy + dy1, z1),
            (wx + dx0, wy + dy0, z1),
            (wx - dx1, wy - dy1, z1),
        )
        self.buf.add_mesh(corners, BOX_QUADS, mat, seed_val=seed_val)

    def cylinder(
        self,
        p1: Sequence[float],
        p2: Sequence[float],
        r1: float,
        mat: int,
        segments: int = 12,
        r2: Optional[float] = None,
        smooth: bool = True,
        caps: bool = True,
    ) -> None:
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        horiz = math.hypot(dx, dy)
        length = math.hypot(horiz, dz)
        if length < 1e-5:
            return
        n = max(3, int(segments))
        ux, uy = (-dy / horiz, dx / horiz) if horiz > 1e-6 else (1.0, 0.0)
        vx, vy, vz = -dz * uy / length, dz * ux / length, horiz / length
        rb = r1 if r2 is None else r2
        dirs = [(ux * c + vx * s, uy * c + vy * s, vz * s) for c, s in unit_ring(n)]
        ring1 = [(x1 + ax * r1, y1 + ay * r1, z1 + az * r1) for ax, ay, az in dirs]
        ring2 = [(x2 + ax * rb, y2 + ay * rb, z2 + az * rb) for ax, ay, az in dirs]
        faces: List[Tuple[int, ...]] = []
        sm_list: List[bool] = []
        if caps:
            faces.append(tuple(reversed(range(n))))
            faces.append(tuple(range(n, 2 * n)))
            sm_list.extend([False, False])
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i))
            sm_list.append(smooth)
        self.mesh(ring1 + ring2, faces, mat, smooth=sm_list)

    def beam(self, p1: Sequence[float], p2: Sequence[float], width: float, height: float, mat: int, seed_val: Optional[float] = None) -> None:
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        horiz = math.hypot(dx, dy)
        length = math.hypot(horiz, dz)
        if length < 1e-5:
            return
        ux, uy = (-dy / horiz, dx / horiz) if horiz > 1e-6 else (1.0, 0.0)
        vx, vy, vz = -dz * uy / length, dz * ux / length, horiz / length
        hw, hh = width * 0.5, height * 0.5

        def section(px: float, py: float, pz: float) -> List[Tuple[float, float, float]]:
            return [
                (px + i * hw * ux + j * hh * vx, py + i * hw * uy + j * hh * vy, pz + j * hh * vz)
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]

        self.mesh(section(x1, y1, z1) + section(x2, y2, z2), BOX_QUADS, mat, seed_val=seed_val)

    def prism(self, pts_2d: Sequence[Sequence[float]], z0: float, z1: float, mat: int, cap_bottom: bool = False, cap_top: bool = True, seed_val: Optional[float] = None) -> None:
        poly = Polygon(ensure_ccw_2d(pts_2d)).buffer(0)
        if poly.is_empty or poly.area < 1e-4:
            return
        for part in shapely.get_parts(poly):
            if not isinstance(part, Polygon) or part.area < 1e-4:
                continue
            self.extrude_shapely(part, z0, z1, wall_mat=mat, top_mat=mat if cap_top else None, bottom_mat=mat if cap_bottom else None, seed_val=seed_val)

    def paint_shapely(self, geom: Any, z: float, mat: int, skirt_z: Optional[float] = None, skirt_mat: Optional[int] = None, seed_val: Optional[float] = None) -> None:
        if geom is None or geom.is_empty:
            return
        for part in shapely.get_parts(geom):
            if not isinstance(part, Polygon) or part.area < 0.02:
                continue
            coords_2d, tris, rings = triangulate_shapely_polygon(part)
            if len(tris) == 0:
                continue
            self.mesh([(x, y, z) for x, y in coords_2d], tris.tolist(), mat, seed_val=seed_val)
            if skirt_z is not None and skirt_z < z:
                smat = mat if skirt_mat is None else skirt_mat
                for ring in rings:
                    nr = len(ring)
                    for i in range(nr):
                        x0, y0 = ring[i]
                        x1, y1 = ring[(i + 1) % nr]
                        if math.hypot(x1 - x0, y1 - y0) < 0.01:
                            continue
                        self.quad((x0, y0, skirt_z), (x1, y1, skirt_z), (x1, y1, z), (x0, y0, z), smat, seed_val=seed_val)

    def extrude_shapely(
        self,
        poly: Any,
        z0: float,
        z1: float,
        wall_mat: int,
        top_mat: Optional[int] = None,
        bottom_mat: Optional[int] = None,
        seed_val: Optional[float] = None,
    ) -> None:
        if z1 <= z0 or poly is None or poly.is_empty:
            return
        for part in shapely.get_parts(poly):
            if not isinstance(part, Polygon) or part.area < 0.02:
                continue
            coords_2d, tris, rings = triangulate_shapely_polygon(part)
            if len(tris) == 0:
                continue
            if top_mat is not None:
                self.mesh([(x, y, z1) for x, y in coords_2d], tris.tolist(), top_mat, seed_val=seed_val)
            if bottom_mat is not None:
                self.mesh([(x, y, z0) for x, y in coords_2d], [tuple(reversed(t)) for t in tris.tolist()], bottom_mat, seed_val=seed_val)
            for ring in rings:
                nr = len(ring)
                for i in range(nr):
                    x0, y0 = ring[i]
                    x1, y1 = ring[(i + 1) % nr]
                    if math.hypot(x1 - x0, y1 - y0) < 0.01:
                        continue
                    self.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), wall_mat, seed_val=seed_val)

    def text_3d(
        self,
        text: str,
        local_pos: Sequence[float],
        height: float,
        mat: int,
        local_yaw: float = 0.0,
        max_width: Optional[float] = None,
        bold: bool = True,
        depth: float = 0.035,
    ) -> None:
        if not text or not text.strip():
            return
        self.buf.pending_texts.append(
            (str(text), self.to_world(local_pos), float(height), int(mat), float(self.yaw + local_yaw), max_width, bold, float(depth))
        )


class DistrictIR:
    """Scene-level container accumulating materials, static mesh batches, prototypes, instances, and lights."""

    def __init__(self, section_name: str):
        self.section_name = section_name
        self.category = section_name
        self.materials: List[Dict[str, Any]] = []
        self._mat_lookup: Dict[str, int] = {}
        self.buffers: List[MeshBuffer] = []
        self.instances: List[Dict[str, Any]] = []
        self.exclusion_polys: List[List[Tuple[float, float]]] = []
        self.skip_way_ids: set[int] = set()
        self.lights: List[Dict[str, Any]] = []
        self.stats: Dict[str, Any] = {}

    def mat(
        self,
        name: str,
        color: str | Sequence[float],
        kind: str = "plain",
        rough: float = 0.58,
        metal: float = 0.0,
        emit: float = 0.0,
        tile_m: float = 3.0,
        **extra: Any,
    ) -> int:
        rgb = [round(c, 4) for c in hex_to_rgb(color)]
        spec = {
            "name": name,
            "color": rgb,
            "kind": kind,
            "rough": round(float(rough), 4),
            "metal": round(float(metal), 4),
            "emit": round(float(emit), 4),
            "tile_m": round(float(tile_m), 4),
            "extra": extra,
        }
        key = json.dumps(spec, sort_keys=True, ensure_ascii=False)
        if key not in self._mat_lookup:
            self._mat_lookup[key] = len(self.materials)
            self.materials.append(spec)
        return self._mat_lookup[key]

    def batch(self, name: str, proto_id: Optional[str] = None, category: Optional[str] = None) -> TransformScope:
        buf = MeshBuffer(category or self.category, name, proto_id=proto_id)
        self.buffers.append(buf)
        return TransformScope(buf)

    def add_instance(
        self,
        proto_id: str,
        pos: Sequence[float],
        yaw: float = 0.0,
        scale: float | Sequence[float] = 1.0,
        category: Optional[str] = None,
        tag: Optional[str] = None,
    ) -> None:
        if isinstance(scale, (int, float)):
            sc = [float(scale), float(scale), float(scale)]
        else:
            sc = [float(scale[0]), float(scale[1]), float(scale[2])]
        self.instances.append({
            "category": category or self.category,
            "proto_id": proto_id,
            "pos": [round(float(pos[0]), 4), round(float(pos[1]), 4), round(float(pos[2]), 4)],
            "yaw": round(float(yaw), 5),
            "scale": [round(v, 4) for v in sc],
            "tag": tag or "",
        })

    def exclude_footprint(self, pts_2d: Sequence[Sequence[float]], pad_m: float = 2.0) -> None:
        poly = Polygon(ensure_ccw_2d(pts_2d)).buffer(pad_m)
        if not poly.is_empty:
            for part in shapely.get_parts(poly):
                if isinstance(part, Polygon) and part.area > 1.0:
                    self.exclusion_polys.append([(round(float(x), 2), round(float(y), 2)) for x, y in list(part.exterior.coords)[:-1]])

    def skip_osm_way(self, way_id: int) -> None:
        self.skip_way_ids.add(int(way_id))

    def add_light(
        self,
        name: str,
        pos: Sequence[float],
        color: str | Sequence[float],
        power_w: float,
        radius_m: float = 0.35,
        kind: str = "POINT",
    ) -> None:
        self.lights.append({
            "category": self.category,
            "name": name,
            "pos": [round(float(v), 3) for v in pos],
            "color": hex_to_rgb(color),
            "power_w": float(power_w),
            "radius_m": float(radius_m),
            "kind": kind,
        })

    def write_section(self, out_dir: Path) -> Dict[str, Any]:
        out_dir.mkdir(parents=True, exist_ok=True)
        batch_records = []
        total_faces = 0
        total_verts = 0
        for idx, buf in enumerate(self.buffers):
            buf.flush_texts()
            if buf.num_faces == 0:
                continue
            npz_path = out_dir / f"batch_{idx:04d}.npz"
            rec = buf.save_npz(npz_path)
            batch_records.append(rec)
            total_faces += rec["num_faces"]
            total_verts += rec["num_verts"]

        payload = {
            "section": self.section_name,
            "materials": self.materials,
            "batches": batch_records,
            "instances": self.instances,
            "exclusion_polys": self.exclusion_polys,
            "skip_way_ids": sorted(self.skip_way_ids),
            "lights": self.lights,
            "stats": {
                **self.stats,
                "num_batches": len(batch_records),
                "total_faces": total_faces,
                "total_verts": total_verts,
                "num_instances": len(self.instances),
            },
        }
        (out_dir / "section.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return payload["stats"]
