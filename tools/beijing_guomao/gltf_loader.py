"""
Clean-Room Pure-Python glTF 2.0 (.gltf + .bin and .glb) Unpacker for AutoSim2.

Converts external CC0 glTF 2.0 assets (Poly Haven 3D urban/botanical models & CC0 Mint GLB cars)
into AutoSim2's right-handed metric ENU coordinate system (+X East/Forward, +Y North/Left, +Z Up)
with preserved triangle winding, OpenGL/Blender bottom-left UVs (u, 1 - v), vertex normals,
and extracted PBR texture triplets (BaseColor, ORM, Normal, Opacity).
"""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from ir_model import DistrictIR, OUT_ROOT

ART_DIR = OUT_ROOT / "art"
MOD_DIR = ART_DIR / "models"
VEH_DIR = ART_DIR / "vehicles"
CUSTOM_TEX_DIR = ART_DIR / "custom_pbr"

_COMP_DTYPE = {
    5120: "<i1",
    5121: "<u1",
    5122: "<i2",
    5123: "<u2",
    5125: "<u4",
    5126: "<f4",
}
_TYPE_COMPONENTS = {
    "SCALAR": 1,
    "VEC2": 2,
    "VEC3": 3,
    "VEC4": 4,
    "MAT4": 16,
}


def _quat_to_mat3(q: Sequence[float]) -> np.ndarray:
    x, y, z, w = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    xx, yy, zz = x * x, y * y, z * z
    xy, xz, yz = x * y, x * z, y * z
    wx, wy, wz = w * x, w * y, w * z
    return np.array([
        [1.0 - 2.0 * (yy + zz), 2.0 * (xy - wz), 2.0 * (xz + wy)],
        [2.0 * (xy + wz), 1.0 - 2.0 * (xx + zz), 2.0 * (yz - wx)],
        [2.0 * (xz - wy), 2.0 * (yz + wx), 1.0 - 2.0 * (xx + yy)],
    ], dtype=np.float64)


def _node_local_matrix(node: Dict[str, Any]) -> np.ndarray:
    if "matrix" in node:
        return np.asarray(node["matrix"], dtype=np.float64).reshape(4, 4).T
    m = np.eye(4, dtype=np.float64)
    sc = node.get("scale", [1.0, 1.0, 1.0])
    rot = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    tr = node.get("translation", [0.0, 0.0, 0.0])
    rs = _quat_to_mat3(rot) @ np.diag([float(sc[0]), float(sc[1]), float(sc[2])])
    m[:3, :3] = rs
    m[:3, 3] = [float(tr[0]), float(tr[1]), float(tr[2])]
    return m


def _read_accessor(gjson: Dict[str, Any], buffers: List[memoryview], acc_idx: int) -> np.ndarray:
    acc = gjson["accessors"][acc_idx]
    bv = gjson["bufferViews"][acc["bufferView"]]
    buf = buffers[bv.get("buffer", 0)]
    dtype = np.dtype(_COMP_DTYPE[acc["componentType"]])
    n_comp = _TYPE_COMPONENTS[acc["type"]]
    count = int(acc["count"])
    offset = int(bv.get("byteOffset", 0)) + int(acc.get("byteOffset", 0))
    stride = int(bv.get("byteStride", 0))
    elem_bytes = dtype.itemsize * n_comp
    if stride and stride != elem_bytes:
        raw_u8 = np.frombuffer(buf, dtype=np.uint8, count=stride * (count - 1) + elem_bytes, offset=offset)
        strided = np.lib.stride_tricks.as_strided(raw_u8, shape=(count, elem_bytes), strides=(stride, 1))
        return np.ascontiguousarray(strided).view(dtype).reshape(count, n_comp)
    return np.frombuffer(buf, dtype=dtype, count=count * n_comp, offset=offset).reshape(count, n_comp).copy()


def register_polyhaven_model_proto(
    ir: DistrictIR,
    asset_id: str,
    proto_id: Optional[str] = None,
    target_height_m: Optional[float] = None,
    ground_align: bool = True,
    center_xy: bool = True,
    subsurface_rgb: Optional[Tuple[float, float, float]] = None,
) -> Optional[str]:
    """Loads a Poly Haven 1K glTF 3D model into a DistrictIR prototype batch with authored UVs & custom PBR textures."""
    adir = MOD_DIR / asset_id
    gltf_p = adir / f"{asset_id}_1k.gltf"
    if not gltf_p.exists():
        return None
    pid = proto_id or f"ph_{asset_id}"
    gjson = json.loads(gltf_p.read_text(encoding="utf-8"))
    buffers = [memoryview((adir / b["uri"]).read_bytes()) for b in gjson.get("buffers", [])]

    images = gjson.get("images", [])
    textures = gjson.get("textures", [])

    def _tex_path(tex_info: Optional[Dict[str, Any]]) -> Optional[str]:
        if not tex_info or "index" not in tex_info:
            return None
        t = textures[int(tex_info["index"])]
        src_idx = t.get("source")
        if src_idx is None:
            return None
        uri = images[int(src_idx)].get("uri")
        if not uri:
            return None
        full = (adir / uri).resolve()
        return str(full) if full.exists() else None

    # Register IR materials per glTF material
    mat_ids: List[int] = []
    for mi, gmat in enumerate(gjson.get("materials", [])):
        pbr = gmat.get("pbrMetallicRoughness", {})
        bc_path = _tex_path(pbr.get("baseColorTexture"))
        orm_path = _tex_path(pbr.get("metallicRoughnessTexture"))
        nor_path = _tex_path(gmat.get("normalTexture"))
        alpha_mode = gmat.get("alphaMode", "OPAQUE")
        double_sided = bool(gmat.get("doubleSided", False))
        bcf = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])

        is_foliage = alpha_mode in ("MASK", "BLEND") and (
            subsurface_rgb is not None
            or any(k in asset_id.lower() or k in gmat.get("name", "").lower() for k in ("shrub", "plant", "leaf", "leaves", "grass", "tree"))
        )
        kind = "authored_foliage" if is_foliage else ("authored_masked" if alpha_mode in ("MASK", "BLEND") else "authored_pbr")
        mat_id = ir.mat(
            f"CC0_{asset_id}_{gmat.get('name', f'm{mi}')}",
            bcf[:3],
            kind=kind,
            rough=float(pbr.get("roughnessFactor", 0.85 if is_foliage else 0.7)),
            metal=float(pbr.get("metallicFactor", 0.0 if is_foliage else 1.0)),
            tile_m=1.0,
            authored_uv=True,
            bc_path=bc_path or "",
            orm_path=orm_path or "",
            nor_path=nor_path or "",
            alpha_mode=alpha_mode,
            alpha_cutoff=float(gmat.get("alphaCutoff", 0.42)),
            double_sided=double_sided or is_foliage,
            sss_rgb=list(subsurface_rgb or (0.36, 0.52, 0.16)),
        )
        mat_ids.append(mat_id)
    if not mat_ids:
        mat_ids.append(ir.mat(f"CC0_{asset_id}_default", "#999999", kind="plain"))

    # Traverse scene graph nodes to accumulate world-space primitives
    nodes = gjson.get("nodes", [])
    scenes = gjson.get("scenes", [])
    root_nodes = scenes[gjson.get("scene", 0)].get("nodes", []) if scenes else list(range(len(nodes)))

    prim_records: List[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]] = []

    def _visit(n_idx: int, parent_m: np.ndarray) -> None:
        node = nodes[n_idx]
        wm = parent_m @ _node_local_matrix(node)
        if "mesh" in node:
            gmesh = gjson["meshes"][int(node["mesh"])]
            lin = wm[:3, :3]
            det_neg = np.linalg.det(lin) < 0.0
            nrm_mat = np.linalg.inv(lin).T if abs(np.linalg.det(lin)) > 1e-10 else lin
            for prim in gmesh.get("primitives", []):
                if prim.get("mode", 4) != 4:
                    continue
                attrs = prim.get("attributes", {})
                if "POSITION" not in attrs:
                    continue
                pos_gltf = _read_accessor(gjson, buffers, attrs["POSITION"]).astype(np.float64)
                pos_w = (pos_gltf @ lin.T) + wm[:3, 3]
                # Cyclic permutation glTF (X_right, Y_up, Z_front) -> ENU (Z_front -> +X, X_right -> +Y, Y_up -> +Z)
                pos_enu = pos_w[:, [2, 0, 1]].astype(np.float32)

                if "NORMAL" in attrs:
                    n_gltf = _read_accessor(gjson, buffers, attrs["NORMAL"]).astype(np.float64)
                    n_w = n_gltf @ nrm_mat.T
                    n_enu = n_w[:, [2, 0, 1]].astype(np.float32)
                    nl = np.linalg.norm(n_enu, axis=1, keepdims=True)
                    n_enu = np.where(nl > 1e-6, n_enu / np.maximum(nl, 1e-6), np.array([0.0, 0.0, 1.0], dtype=np.float32))
                else:
                    n_enu = np.zeros_like(pos_enu)
                    n_enu[:, 2] = 1.0

                if "indices" in prim:
                    tris = _read_accessor(gjson, buffers, prim["indices"]).reshape(-1, 3).astype(np.int32)
                else:
                    tris = np.arange(len(pos_enu), dtype=np.int32).reshape(-1, 3)
                if det_neg:
                    tris = tris[:, [0, 2, 1]]

                if "TEXCOORD_0" in attrs:
                    uv_v = _read_accessor(gjson, buffers, attrs["TEXCOORD_0"]).astype(np.float32)
                    loop_uv = uv_v[tris.ravel()].copy()
                    loop_uv[:, 1] = 1.0 - loop_uv[:, 1]
                else:
                    loop_uv = np.zeros((tris.size, 2), dtype=np.float32)

                m_use = mat_ids[min(int(prim.get("material", 0)), len(mat_ids) - 1)]
                prim_records.append((pos_enu, tris, n_enu, loop_uv, m_use))

        for ch in node.get("children", []):
            _visit(int(ch), wm)

    for rn in root_nodes:
        _visit(int(rn), np.eye(4, dtype=np.float64))

    if not prim_records:
        return None

    all_pts = np.vstack([r[0] for r in prim_records])
    lo = all_pts.min(axis=0)
    hi = all_pts.max(axis=0)
    scale = 1.0
    if target_height_m is not None and (hi[2] - lo[2]) > 1e-4:
        scale = float(target_height_m) / float(hi[2] - lo[2])

    shift_x = -0.5 * (lo[0] + hi[0]) if center_xy else 0.0
    shift_y = -0.5 * (lo[1] + hi[1]) if center_xy else 0.0
    shift_z = -lo[2] if ground_align else 0.0

    scope = ir.batch(f"CC0模型_{asset_id}", proto_id=pid)
    for pos_enu, tris, n_enu, loop_uv, m_use in prim_records:
        p_adj = pos_enu.copy()
        p_adj[:, 0] = (p_adj[:, 0] + shift_x) * scale
        p_adj[:, 1] = (p_adj[:, 1] + shift_y) * scale
        p_adj[:, 2] = (p_adj[:, 2] + shift_z) * scale
        scope.mesh(
            p_adj.tolist(),
            tris.tolist(),
            m_use,
            smooth=True,
            loop_uvs=loop_uv,
            vert_normals=n_enu,
        )
    return pid
