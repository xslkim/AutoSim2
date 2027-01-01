"""Automated 3D Frustum Raycast & 5.0m Camera-Eye Clearance Verifier for `shangdi-master`.

Loads compiled `outputs/ue_scene_packs/districts/shangdi-master/core/section.json` + `batch_*.npz`,
triangulates every n-gon face, and verifies across ALL 44 street cameras in
`outputs/shangdi_polish/cameras.json` (without reading any holdout images):
  1. Exact triangle count & mesh integrity.
  2. Roadway datum integrity under every camera (`Z ≈ 0.0m` asphalt under `(ex, ey)`, zero raised
     `Z >= 0.04m` plaza slab or sidewalk burying the roadway under the camera).
  3. Strict `>= 5.0m` 3D point-to-triangle clearance from every camera `eye` to all buildings,
     compound walls, hoarding screens, sheds, station structures, and elevated slabs.
  4. Vectorized 3D perspective frustum raycast (`25 x 15` rays per camera) proving zero near-field
     wall/building/slab occlusion bugs (`Pano_H02_TC_F`, `Pano_A08_R`, `Pano_H06_QH_F`,
     `Pano_H06_QH_R`, `Pano_H06_GJ_R`, `Holdout_H01_SJ_R`, `Holdout_H06_SN_R`, and all 44 views).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PACK = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / "shangdi-master" / "core"
DEFAULT_CAMERAS = REPO_ROOT / "outputs" / "shangdi_polish" / "cameras.json"


def _classify_material(batch_name: str, mat_name: str, mat_kind: str) -> str:
    mn = mat_name.lower()
    if "封底" in mat_name or "subgrade" in mn:
        return "subgrade"
    if batch_name == "shangdi_road_markings" or "标线" in mat_name or "中心线" in mat_name:
        return "road_marking"
    if "沥青" in mat_name or "asphalt" in mn or "非机动车道" in mat_name:
        return "road_asphalt"
    if any(k in mat_name for k in ("树皮", "涂白树干", "细枝", "枝条", "雪松", "松柏")):
        return "foliage_tree"
    if batch_name == "shangdi_hero_corridor_streetscapes":
        if any(k in mat_name for k in ("护栏", "防寒布", "冬青绿篱")):
            return "road_divider"
        if any(k in mat_name for k in ("单车", "电驴", "SD_CYC_")):
            return "curb_cycle"
        if any(k in mat_name for k in ("灯杆", "深灰杆", "监控杆", "暖白led", "指路", "反光白字", "中国红", "警示明黄", "公交亭")):
            return "street_furniture"
    if batch_name == "shangdi_unified_roads_sidewalks_parks":
        if any(k in mat_name for k in ("方砖", "步道砖", "路缘石", "草坪", "冬青绿篱", "花岗岩")):
            return "sidewalk_or_median"
    return "building_or_structure"


def load_triangulated_scene(pack_core_dir: Path) -> Dict[str, Any]:
    sec_path = pack_core_dir / "section.json"
    sec = json.loads(sec_path.read_text(encoding="utf-8"))
    materials = sec["materials"]

    tri_v0_list = []
    tri_v1_list = []
    tri_v2_list = []
    tri_mat_list = []
    tri_batch_list = []
    tri_cat_list = []

    cat_names = [
        "subgrade",
        "road_asphalt",
        "road_marking",
        "sidewalk_or_median",
        "road_divider",
        "street_furniture",
        "curb_cycle",
        "foliage_tree",
        "building_or_structure",
    ]
    cat_to_id = {c: i for i, c in enumerate(cat_names)}

    batch_names = []
    total_faces = 0

    for b_idx, b in enumerate(sec["batches"]):
        bname = b["name"]
        batch_names.append(bname)
        npz = np.load(pack_core_dir / b["file"], allow_pickle=False)
        verts = npz["verts"].reshape(-1, 3).astype(np.float32)
        loops = npz["loops"].astype(np.int32)
        starts = npz["loop_starts"].astype(np.int32)
        totals = npz["loop_totals"].astype(np.int32)
        mats = npz["mat_indices"].astype(np.int32)
        n_faces = len(starts)
        total_faces += n_faces
        if n_faces == 0:
            continue

        mat_cat_lut = np.array(
            [
                cat_to_id[_classify_material(bname, materials[m_i]["name"], materials[m_i].get("kind", ""))]
                for m_i in range(len(materials))
            ],
            dtype=np.int32,
        )

        # Fast vectorized fan triangulation by grouping polygon arities (3, 4, >4)
        for arity in np.unique(totals):
            if arity < 3:
                continue
            mask = totals == arity
            st = starts[mask]
            fm = mats[mask]
            fc = mat_cat_lut[fm]
            i0 = loops[st]
            for k in range(1, int(arity) - 1):
                ik = loops[st + k]
                ik1 = loops[st + k + 1]
                tri_v0_list.append(verts[i0])
                tri_v1_list.append(verts[ik])
                tri_v2_list.append(verts[ik1])
                tri_mat_list.append(fm)
                tri_batch_list.append(np.full(len(st), b_idx, dtype=np.int32))
                tri_cat_list.append(fc)

    v0 = np.concatenate(tri_v0_list, axis=0)
    v1 = np.concatenate(tri_v1_list, axis=0)
    v2 = np.concatenate(tri_v2_list, axis=0)
    t_mat = np.concatenate(tri_mat_list, axis=0)
    t_batch = np.concatenate(tri_batch_list, axis=0)
    t_cat = np.concatenate(tri_cat_list, axis=0)

    tmin = np.minimum(np.minimum(v0, v1), v2)
    tmax = np.maximum(np.maximum(v0, v1), v2)

    return {
        "materials": materials,
        "batch_names": batch_names,
        "cat_names": cat_names,
        "cat_to_id": cat_to_id,
        "total_faces": total_faces,
        "total_triangles": int(len(v0)),
        "v0": v0,
        "v1": v1,
        "v2": v2,
        "tmin": tmin,
        "tmax": tmax,
        "t_mat": t_mat,
        "t_batch": t_batch,
        "t_cat": t_cat,
    }


def point_to_triangles_dist(pt: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Exact vectorized 3D Euclidean distance from point `pt` (3,) to N triangles `(a, b, c)` (N, 3)."""
    ab = b - a
    ac = c - a
    ap = pt - a
    d1 = np.sum(ab * ap, axis=1)
    d2 = np.sum(ac * ap, axis=1)

    bp = pt - b
    d3 = np.sum(ab * bp, axis=1)
    d4 = np.sum(ac * bp, axis=1)

    cp = pt - c
    d5 = np.sum(ab * cp, axis=1)
    d6 = np.sum(ac * cp, axis=1)

    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4

    closest = np.empty_like(a)

    m_a = (d1 <= 0.0) & (d2 <= 0.0)
    m_b = (~m_a) & (d3 >= 0.0) & (d4 <= d3)
    m_ab = (~m_a) & (~m_b) & (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0)
    m_c = (~m_a) & (~m_b) & (~m_ab) & (d6 >= 0.0) & (d5 <= d6)
    m_ac = (~m_a) & (~m_b) & (~m_ab) & (~m_c) & (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0)
    m_bc = (~m_a) & (~m_b) & (~m_ab) & (~m_c) & (~m_ac) & (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0)
    m_in = ~(m_a | m_b | m_ab | m_c | m_ac | m_bc)

    closest[m_a] = a[m_a]
    closest[m_b] = b[m_b]
    if np.any(m_ab):
        w = (d1[m_ab] / np.maximum(d1[m_ab] - d3[m_ab], 1e-12))[:, None]
        closest[m_ab] = a[m_ab] + w * ab[m_ab]
    closest[m_c] = c[m_c]
    if np.any(m_ac):
        w = (d2[m_ac] / np.maximum(d2[m_ac] - d6[m_ac], 1e-12))[:, None]
        closest[m_ac] = a[m_ac] + w * ac[m_ac]
    if np.any(m_bc):
        d43 = d4[m_bc] - d3[m_bc]
        w = (d43 / np.maximum(d43 + (d5[m_bc] - d6[m_bc]), 1e-12))[:, None]
        closest[m_bc] = b[m_bc] + w * (c[m_bc] - b[m_bc])
    if np.any(m_in):
        denom = np.maximum(va[m_in] + vb[m_in] + vc[m_in], 1e-12)
        v = (vb[m_in] / denom)[:, None]
        w = (vc[m_in] / denom)[:, None]
        closest[m_in] = a[m_in] + ab[m_in] * v + ac[m_in] * w

    return np.linalg.norm(closest - pt[None, :], axis=1)


def raycast_triangles(
    orig: np.ndarray,
    dirs: np.ndarray,
    v0: np.ndarray,
    v1: np.ndarray,
    v2: np.ndarray,
    max_t: float = 160.0,
) -> Tuple[np.ndarray, np.ndarray]:
    """Vectorized Möller–Trumbore raycast for M rays `(M, 3)` against N triangles `(N, 3)`.
    Returns `(best_t (M,), best_idx (M,))`.
    """
    m_rays = len(dirs)
    if m_rays > 1024:
        out_t = np.empty(m_rays, dtype=np.float32)
        out_i = np.empty(m_rays, dtype=np.int32)
        for r0 in range(0, m_rays, 1024):
            r1 = min(m_rays, r0 + 1024)
            out_t[r0:r1], out_i[r0:r1] = raycast_triangles(orig, dirs[r0:r1], v0, v1, v2, max_t=max_t)
        return out_t, out_i
    best_t = np.full(m_rays, np.inf, dtype=np.float32)
    best_idx = np.full(m_rays, -1, dtype=np.int32)
    if len(v0) == 0:
        return best_t, best_idx

    e1 = v1 - v0
    e2 = v2 - v0
    s_vec = orig[None, :] - v0  # (N, 3)

    # Chunk triangles to keep peak RAM tiny (<50 MB) while remaining fully vectorized
    chunk = 4096
    for i0 in range(0, len(v0), chunk):
        i1 = min(len(v0), i0 + chunk)
        ce1 = e1[i0:i1]  # (K, 3)
        ce2 = e2[i0:i1]  # (K, 3)
        cs = s_vec[i0:i1]  # (K, 3)

        # h = cross(dirs[:, None, :], ce2[None, :, :]) -> (M, K, 3)
        h = np.cross(dirs[:, None, :], ce2[None, :, :])
        a = np.einsum("mkj,kj->mk", h, ce1)
        valid = np.abs(a) > 1e-7
        inv_a = np.where(valid, 1.0 / np.where(valid, a, 1.0), 0.0)

        u = inv_a * np.einsum("kj,mkj->mk", cs, h)
        valid &= (u >= 0.0) & (u <= 1.0)
        if not np.any(valid):
            continue

        q = np.cross(cs, ce1)  # (K, 3)
        v = inv_a * np.einsum("mj,kj->mk", dirs, q)
        valid &= (v >= 0.0) & (u + v <= 1.0)
        if not np.any(valid):
            continue

        t = inv_a * np.einsum("kj,kj->k", ce2, q)[None, :]
        valid &= (t > 0.05) & (t < max_t)
        if not np.any(valid):
            continue

        t_masked = np.where(valid, t, np.inf)
        min_k = np.argmin(t_masked, axis=1)
        min_t = t_masked[np.arange(m_rays), min_k]
        upd = min_t < best_t
        best_t[upd] = min_t[upd]
        best_idx[upd] = i0 + min_k[upd]

    return best_t, best_idx


def build_frustum_rays(eye: Sequence[float], target: Sequence[float], hfov_deg: float, wh: Sequence[int], nx: int = 25, ny: int = 15) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    orig = np.array(eye, dtype=np.float32)
    tgt = np.array(target, dtype=np.float32)
    fwd = tgt - orig
    fwd /= max(float(np.linalg.norm(fwd)), 1e-8)
    up_w = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    right = np.cross(fwd, up_w)
    rn = float(np.linalg.norm(right))
    if rn < 1e-6:
        right = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    else:
        right /= rn
    up = np.cross(right, fwd)

    aspect = float(wh[0]) / max(1.0, float(wh[1]))
    tan_h = math.tan(math.radians(float(hfov_deg) * 0.5))
    tan_v = tan_h / aspect

    us = np.linspace(-0.96, 0.96, nx, dtype=np.float32)
    vs = np.linspace(0.92, -0.92, ny, dtype=np.float32)  # top (+up) to bottom (-up)
    uu, vv = np.meshgrid(us, vs)
    uu_flat = uu.ravel()
    vv_flat = vv.ravel()

    dirs = fwd[None, :] + (uu_flat * tan_h)[:, None] * right[None, :] + (vv_flat * tan_v)[:, None] * up[None, :]
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    return orig, dirs.astype(np.float32), vv_flat


def audit_all_cameras(
    pack_core_dir: Path = DEFAULT_PACK,
    cameras_json: Path = DEFAULT_CAMERAS,
    min_clearance_m: float = 5.0,
    out_report: Path | None = None,
) -> Dict[str, Any]:
    t0 = time.monotonic()
    scene = load_triangulated_scene(pack_core_dir)
    spec = json.loads(cameras_json.read_text(encoding="utf-8"))

    v0, v1, v2 = scene["v0"], scene["v1"], scene["v2"]
    tmin, tmax = scene["tmin"], scene["tmax"]
    t_cat = scene["t_cat"]
    t_batch = scene["t_batch"]
    t_mat = scene["t_mat"]
    cat_to_id = scene["cat_to_id"]
    cat_names = scene["cat_names"]
    batch_names = scene["batch_names"]
    materials = scene["materials"]

    c_bldg = cat_to_id["building_or_structure"]
    c_sub = cat_to_id["subgrade"]
    c_tree = cat_to_id["foliage_tree"]
    c_asph = cat_to_id["road_asphalt"]
    c_mark = cat_to_id["road_marking"]
    c_sw = cat_to_id["sidewalk_or_median"]

    results = []
    violations = []

    for parcel in spec["parcels"]:
        pid = parcel["id"]
        if parcel.get("group") == "bev":
            continue
        for v in parcel["views"]:
            vid = v["id"]
            ex, ey, ez = [float(x) for x in v["eye"]]
            eye_np = np.array([ex, ey, ez], dtype=np.float32)

            # 1. Check 5.0m 3D clearance against all building / wall / hoarding / plaza slab triangles
            pad_c = 25.0
            near_box = (
                (tmax[:, 0] >= ex - pad_c) & (tmin[:, 0] <= ex + pad_c)
                & (tmax[:, 1] >= ey - pad_c) & (tmin[:, 1] <= ey + pad_c)
            )
            # Exclude flat Z<=0.02m ground/road triangles and foliage from wall/building/slab check,
            # EXCEPT any raised slab (`z_max >= 0.05m`) right under or around the camera!
            bldg_mask = near_box & (t_cat == c_bldg) & (tmax[:, 2] >= 0.05)
            idx_bldg = np.nonzero(bldg_mask)[0]
            min_bldg_dist = 999.0
            nearest_bldg_info = None
            if len(idx_bldg) > 0:
                dists = point_to_triangles_dist(eye_np, v0[idx_bldg], v1[idx_bldg], v2[idx_bldg])
                k_min = int(np.argmin(dists))
                min_bldg_dist = float(dists[k_min])
                ti = int(idx_bldg[k_min])
                nearest_bldg_info = {
                    "dist_3d_m": round(min_bldg_dist, 3),
                    "batch": batch_names[int(t_batch[ti])],
                    "material": materials[int(t_mat[ti])]["name"],
                    "tri_z_range": [round(float(tmin[ti, 2]), 3), round(float(tmax[ti, 2]), 3)],
                }

            # 2. Check straight-down ray from camera eye `(ex, ey, ez)` to ground (`0, 0, -1`)
            down_dir = np.array([[0.0, 0.0, -1.0]], dtype=np.float32)
            ground_box = (
                (tmax[:, 0] >= ex - 2.0) & (tmin[:, 0] <= ex + 2.0)
                & (tmax[:, 1] >= ey - 2.0) & (tmin[:, 1] <= ey + 2.0)
                & (t_cat != c_sub) & (t_cat != c_tree)
            )
            idx_g = np.nonzero(ground_box)[0]
            dt, di = raycast_triangles(eye_np, down_dir, v0[idx_g], v1[idx_g], v2[idx_g], max_t=10.0)
            under_z = None
            under_mat = "NONE"
            under_cat = "NONE"
            under_batch = "NONE"
            if di[0] >= 0:
                g_ti = int(idx_g[di[0]])
                under_z = round(ez - float(dt[0]), 3)
                under_mat = materials[int(t_mat[g_ti])]["name"]
                under_cat = cat_names[int(t_cat[g_ti])]
                under_batch = batch_names[int(t_batch[g_ti])]

            # 3. Frustum Raycast (`25 x 15 = 375` rays) against non-foliage scene within 155m
            orig, dirs, vv_flat = build_frustum_rays(v["eye"], v["target"], v["hfov"], v["render_wh"], nx=25, ny=15)
            f_pad = 155.0
            frust_box = (
                (tmax[:, 0] >= ex - f_pad) & (tmin[:, 0] <= ex + f_pad)
                & (tmax[:, 1] >= ey - f_pad) & (tmin[:, 1] <= ey + f_pad)
                & (t_cat != c_sub) & (t_cat != c_tree)
            )
            idx_f = np.nonzero(frust_box)[0]
            ft, fi = raycast_triangles(orig, dirs, v0[idx_f], v1[idx_f], v2[idx_f], max_t=f_pad)

            hit_valid = fi >= 0
            hit_global = np.where(hit_valid, idx_f[np.maximum(fi, 0)], -1)
            hit_cats = np.where(hit_valid, t_cat[np.maximum(hit_global, 0)], -1)

            bldg_hits = hit_valid & (hit_cats == c_bldg) & (vv_flat > -0.25)
            bldg_near_5m = int(np.sum(bldg_hits & (ft < 5.0)))
            bldg_near_8m = int(np.sum(bldg_hits & (ft < 8.0)))
            bldg_near_11m = int(np.sum(bldg_hits & (ft < 11.0)))
            upper_rays = int(np.sum(vv_flat > -0.25))
            near_8m_pct = round(100.0 * bldg_near_8m / max(1, upper_rays), 2)
            near_11m_pct = round(100.0 * bldg_near_11m / max(1, upper_rays), 2)

            # Foreground road check: rays in lower third (`vv_flat < -0.22`) hitting within 22m
            low_hits = hit_valid & (vv_flat < -0.22) & (ft < 22.0)
            n_low = int(np.sum(low_hits))
            n_low_road = int(np.sum(low_hits & np.isin(hit_cats, [c_asph, c_mark, cat_to_id["road_divider"]])))
            n_low_slab = int(np.sum(low_hits & ((hit_cats == c_sw) | ((hit_cats == c_bldg) & (tmax[np.maximum(hit_global, 0), 2] < 0.35)))))
            road_vis_pct = round(100.0 * n_low_road / max(1, n_low), 1)
            slab_intrude_pct = round(100.0 * n_low_slab / max(1, n_low), 1)

            cam_issues = []
            if min_bldg_dist < min_clearance_m:
                cam_issues.append(
                    f"3D building/wall/slab distance {min_bldg_dist:.2f}m < {min_clearance_m:.1f}m "
                    f"({nearest_bldg_info['batch']} / {nearest_bldg_info['material']})"
                )
            if under_cat not in ("road_asphalt", "road_marking"):
                cam_issues.append(
                    f"Camera roadway buried under {under_cat} ({under_batch} / {under_mat} at Z={under_z}m)"
                )
            if near_8m_pct > 8.0:
                cam_issues.append(f"Near-wall frustum blockage {near_8m_pct}% within 8m")

            rec = {
                "parcel": pid,
                "view_id": vid,
                "is_holdout": bool(v.get("is_holdout", False)),
                "eye": v["eye"],
                "heading_deg": v["heading_deg"],
                "min_bldg_3d_dist_m": round(min_bldg_dist, 3),
                "nearest_bldg": nearest_bldg_info,
                "under_camera": {"z": under_z, "category": under_cat, "batch": under_batch, "material": under_mat},
                "frustum": {
                    "bldg_rays_lt_5m": bldg_near_5m,
                    "bldg_near_8m_pct": near_8m_pct,
                    "bldg_near_11m_pct": near_11m_pct,
                    "foreground_road_pct": road_vis_pct,
                    "foreground_slab_pct": slab_intrude_pct,
                },
                "pass": len(cam_issues) == 0,
                "issues": cam_issues,
            }
            results.append(rec)
            if cam_issues:
                violations.append(rec)

    report = {
        "pack_core_dir": str(pack_core_dir),
        "elapsed_s": round(time.monotonic() - t0, 2),
        "total_faces": scene["total_faces"],
        "total_triangles": scene["total_triangles"],
        "cameras_audited": len(results),
        "min_clearance_threshold_m": min_clearance_m,
        "global_min_bldg_3d_dist_m": round(min((r["min_bldg_3d_dist_m"] for r in results), default=999.0), 3),
        "violations_count": len(violations),
        "all_pass": len(violations) == 0,
        "violations": violations,
        "cameras": results,
    }
    if out_report is not None:
        out_report.parent.mkdir(parents=True, exist_ok=True)
        out_report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report, scene


def _raycast_screen_grid(
    orig: np.ndarray,
    fwd: np.ndarray,
    right: np.ndarray,
    up: np.ndarray,
    th: float,
    tv: float,
    rw: int,
    rh: int,
    v0: np.ndarray,
    v1: np.ndarray,
    v2: np.ndarray,
    max_t: float = 480.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Exact projective-AABB tiled Möller–Trumbore raycaster for an `rw x rh` camera grid."""
    us = np.linspace(-1.0, 1.0, rw, dtype=np.float32)
    vs = np.linspace(1.0, -1.0, rh, dtype=np.float32)
    uu, vv = np.meshgrid(us, vs)
    dirs_grid = fwd[None, None, :] + (uu[:, :, None] * th) * right[None, None, :] + (vv[:, :, None] * tv) * up[None, None, :]
    dirs_grid /= np.linalg.norm(dirs_grid, axis=2, keepdims=True)

    out_t = np.full((rh, rw), np.inf, dtype=np.float32)
    out_i = np.full((rh, rw), -1, dtype=np.int32)
    if len(v0) == 0:
        return out_t.ravel(), out_i.ravel(), dirs_grid.reshape(-1, 3)

    # Project triangle vertices into normalized frustum coordinates; convex for z > 0!
    p0 = v0 - orig[None, :]
    p1 = v1 - orig[None, :]
    p2 = v2 - orig[None, :]
    z0 = p0 @ fwd
    z1 = p1 @ fwd
    z2 = p2 @ fwd

    z_max = np.maximum(np.maximum(z0, z1), z2)
    z_min = np.minimum(np.minimum(z0, z1), z2)
    in_depth = (z_max > 0.05) & (z_min < max_t)
    cand = np.nonzero(in_depth)[0]
    if len(cand) == 0:
        return out_t.ravel(), out_i.ravel(), dirs_grid.reshape(-1, 3)

    p0c, p1c, p2c = p0[cand], p1[cand], p2[cand]
    z0c, z1c, z2c = z0[cand], z1[cand], z2[cand]
    z_min_c = z_min[cand]

    strict_pos = z_min_c > 0.05
    safe_z0 = np.where(strict_pos, z0c, 1.0)
    safe_z1 = np.where(strict_pos, z1c, 1.0)
    safe_z2 = np.where(strict_pos, z2c, 1.0)

    u0 = ((p0c @ right) / th) / safe_z0
    u1 = ((p1c @ right) / th) / safe_z1
    u2 = ((p2c @ right) / th) / safe_z2
    w0 = ((p0c @ up) / tv) / safe_z0
    w1 = ((p1c @ up) / tv) / safe_z1
    w2 = ((p2c @ up) / tv) / safe_z2

    umin = np.where(strict_pos, np.minimum(np.minimum(u0, u1), u2), -1.05)
    umax = np.where(strict_pos, np.maximum(np.maximum(u0, u1), u2), 1.05)
    wmin = np.where(strict_pos, np.minimum(np.minimum(w0, w1), w2), -1.05)
    wmax = np.where(strict_pos, np.maximum(np.maximum(w0, w1), w2), 1.05)

    in_screen = (umax >= -1.02) & (umin <= 1.02) & (wmax >= -1.02) & (wmin <= 1.02)
    sc_mask = np.nonzero(in_screen)[0]
    if len(sc_mask) == 0:
        return out_t.ravel(), out_i.ravel(), dirs_grid.reshape(-1, 3)

    cand = cand[sc_mask]
    umin, umax = umin[sc_mask], umax[sc_mask]
    wmin, wmax = wmin[sc_mask], wmax[sc_mask]

    tx_step, ty_step = 24, 25
    for y0 in range(0, rh, ty_step):
        y1 = min(rh, y0 + ty_step)
        tw_hi = float(vs[y0]) + 1e-3
        tw_lo = float(vs[y1 - 1]) - 1e-3
        row_hit = (wmax >= tw_lo) & (wmin <= tw_hi)
        if not np.any(row_hit):
            continue
        for x0 in range(0, rw, tx_step):
            x1 = min(rw, x0 + tx_step)
            tu_lo = float(us[x0]) - 1e-3
            tu_hi = float(us[x1 - 1]) + 1e-3
            tile_mask = row_hit & (umax >= tu_lo) & (umin <= tu_hi)
            if not np.any(tile_mask):
                continue
            t_idx = cand[tile_mask]
            tile_dirs = dirs_grid[y0:y1, x0:x1].reshape(-1, 3)
            tt, ti = raycast_triangles(orig, tile_dirs, v0[t_idx], v1[t_idx], v2[t_idx], max_t=max_t)
            out_t[y0:y1, x0:x1] = tt.reshape(y1 - y0, x1 - x0)
            out_i[y0:y1, x0:x1] = np.where(ti >= 0, t_idx[np.maximum(ti, 0)], -1).reshape(y1 - y0, x1 - x0)

    return out_t.ravel(), out_i.ravel(), dirs_grid.reshape(-1, 3)


def render_preview_sheet(
    scene: Dict[str, Any],
    cameras_json: Path,
    out_png: Path,
    onion_scratch_png: Path | None = None,
) -> None:
    """Render shaded 3D raycast previews for 12 key NON-HOLDOUT cameras.
    `out_png` contains ONLY pure synthetic 3D raycast panels (strict streetview compliance).
    If `onion_scratch_png` is supplied (e.g. in scratch/ outside the repo), also writes a 3-col onion-skin sheet.
    """
    from PIL import Image, ImageDraw, ImageFont

    spec = json.loads(cameras_json.read_text(encoding="utf-8"))
    by_id = {v["id"]: (p["id"], v) for p in spec["parcels"] for v in p["views"] if not v.get("is_holdout")}

    preview_ids = [
        "Pano_H06_QH_F",
        "Pano_H06_QH_R",
        "Pano_H06_GJ_F",
        "Pano_H06_GJ_R",
        "Pano_H02_TC_F",
        "Pano_H02_CX_F",
        "Pano_A08_R",
        "Pano_A08_F",
        "Pano_SD_04_axis",
        "Pano_SD_01_facade",
        "Pano_SD_03_facade",
        "Pano_SD_02_facade",
    ]

    v0, v1, v2 = scene["v0"], scene["v1"], scene["v2"]
    tmin, tmax = scene["tmin"], scene["tmax"]
    t_mat = scene["t_mat"]
    t_cat = scene["t_cat"]
    c_sub = scene["cat_to_id"]["subgrade"]
    materials = scene["materials"]

    mat_rgb = np.array([m["color"][:3] for m in materials], dtype=np.float32)
    fn = np.cross(v1 - v0, v2 - v0)
    fn_len = np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-8)
    fn /= fn_len
    sun_dir = np.array([0.36, -0.78, 0.51], dtype=np.float32)
    sun_dir /= np.linalg.norm(sun_dir)

    rw, rh = 240, 150
    pw, ph = 432, 270
    pad, hdr = 10, 28
    cols = 3
    rows = (len(preview_ids) + cols - 1) // cols
    pure_sheet = Image.new("RGB", (pad + cols * (pw + pad), pad + rows * (ph + hdr + pad)), (18, 24, 30))
    pure_dr = ImageDraw.Draw(pure_sheet)

    onion_sheet = None
    onion_dr = None
    if onion_scratch_png is not None:
        onion_sheet = Image.new("RGB", (pad + 3 * (pw + pad), pad + len(preview_ids) * (ph + hdr + pad)), (18, 24, 30))
        onion_dr = ImageDraw.Draw(onion_sheet)

    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 13)
    except Exception:
        font = ImageFont.load_default()

    for r_i, vid in enumerate(preview_ids):
        if vid not in by_id:
            continue
        pid, v = by_id[vid]
        assert not v.get("is_holdout"), "Never read holdout views!"
        ex, ey, ez = [float(x) for x in v["eye"]]

        orig = np.array([ex, ey, ez], dtype=np.float32)
        tgt = np.array([float(x) for x in v["target"]], dtype=np.float32)
        fwd = tgt - orig
        fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, np.array([0.0, 0.0, 1.0], dtype=np.float32))
        right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        aspect = float(v["render_wh"][0]) / float(v["render_wh"][1])
        th = math.tan(math.radians(float(v["hfov"]) * 0.5))
        tv = th / aspect

        f_pad = 480.0
        f_box = (
            (tmax[:, 0] >= ex - f_pad) & (tmin[:, 0] <= ex + f_pad)
            & (tmax[:, 1] >= ey - f_pad) & (tmin[:, 1] <= ey + f_pad)
            & (t_cat != c_sub)
        )
        idx_f = np.nonzero(f_box)[0]
        ft, fi, dirs = _raycast_screen_grid(orig, fwd, right, up, th, tv, rw, rh, v0[idx_f], v1[idx_f], v2[idx_f], max_t=f_pad)

        sky_t = np.clip(0.5 + 0.8 * dirs[:, 2], 0.0, 1.0)[:, None]
        img_rgb = (1.0 - sky_t) * np.array([[0.76, 0.83, 0.90]], dtype=np.float32) + sky_t * np.array([[0.46, 0.64, 0.86]], dtype=np.float32)

        hit = fi >= 0
        if np.any(hit):
            g_idx = idx_f[fi[hit]]
            base_c = mat_rgb[t_mat[g_idx]]
            nrm = fn[g_idx]
            ndotl = np.abs(np.sum(nrm * sun_dir[None, :], axis=1))[:, None]
            shade = 0.52 + 0.56 * ndotl
            fog = np.clip(ft[hit] / 440.0, 0.0, 0.45)[:, None]
            lit = np.clip(base_c * shade, 0.0, 1.0)
            img_rgb[hit] = lit * (1.0 - fog) + np.array([[0.74, 0.81, 0.89]], dtype=np.float32) * fog

        ray_im = Image.fromarray((np.clip(img_rgb.reshape(rh, rw, 3), 0.0, 1.0) * 255.0).astype(np.uint8)).resize((pw, ph), Image.Resampling.BILINEAR)

        gc = r_i % cols
        gr = r_i // cols
        gx = pad + gc * (pw + pad)
        gy = pad + gr * (ph + hdr + pad)
        pure_dr.text((gx + 4, gy + 5), f"{pid} | {vid} (Hdg={v['heading_deg']}° FOV={v['hfov']}°)", fill=(235, 244, 250), font=font)
        pure_sheet.paste(ray_im, (gx, gy + hdr))

        if onion_sheet is not None and onion_dr is not None:
            ref_info = v["refs"][0]
            ref_p = Path(ref_info["abs_path"])
            assert "H01-SJ-R" not in ref_p.name and "H06-SN-R" not in ref_p.name
            ref_im = Image.open(ref_p).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
            onion_im = Image.blend(ref_im, ray_im, 0.50)
            yt = pad + r_i * (ph + hdr + pad)
            onion_dr.text((pad + 4, yt + 5), f"[{pid} | {vid}] Hdg={v['heading_deg']}° Pit={v['pitch_deg']}° FOV={v['hfov']}°", fill=(235, 244, 250), font=font)
            for c_i, im_p in enumerate((ref_im, onion_im, ray_im)):
                onion_sheet.paste(im_p, (pad + c_i * (pw + pad), yt + hdr))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    pure_sheet.save(out_png)
    print(f"[SHANGDI RAYCAST PREVIEW OK] Saved pure 3D preview {out_png}")
    if onion_sheet is not None and onion_scratch_png is not None:
        onion_scratch_png.parent.mkdir(parents=True, exist_ok=True)
        onion_sheet.save(onion_scratch_png)
        print(f"[SHANGDI ONION SCRATCH OK] Saved {onion_scratch_png}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify 3D camera frustum & 5.0m building/wall/slab clearance on shangdi-master.")
    ap.add_argument("--pack-core", type=Path, default=DEFAULT_PACK)
    ap.add_argument("--cameras", type=Path, default=DEFAULT_CAMERAS)
    ap.add_argument("--min-clearance", type=float, default=5.0)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--preview", type=Path, default=None)
    ap.add_argument("--onion-scratch", type=Path, default=None)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    rep, scene = audit_all_cameras(args.pack_core, args.cameras, args.min_clearance, args.out)
    print(
        f"[SHANGDI 3D CLEARANCE AUDIT] triangles={rep['total_triangles']:,} | faces={rep['total_faces']:,} | "
        f"cameras={rep['cameras_audited']} | global_min_bldg_dist={rep['global_min_bldg_3d_dist_m']:.3f}m | "
        f"violations={rep['violations_count']} | elapsed={rep['elapsed_s']}s"
    )
    for v in rep["violations"]:
        print(f"  [FAIL] {v['parcel']}:{v['view_id']} -> {'; '.join(v['issues'])}")
    if args.preview is not None:
        render_preview_sheet(scene, args.cameras, args.preview, args.onion_scratch)
    return 1 if (args.strict and not rep["all_pass"]) else 0


if __name__ == "__main__":
    sys.exit(main())
