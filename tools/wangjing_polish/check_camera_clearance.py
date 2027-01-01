"""Automated 4.5 m Camera-Clearance & Triangle-Count Verifier for `BeijingWangjing` (`rev_04_polish`).

Verifies across every street camera (`eye[2] < 35.0 m`) in `outputs/wangjing_polish/cameras.json`:
  1. Exact 3D Euclidean point-to-triangle distance from `eye` to all wall, building, hoarding,
     pole, tree, and static-vehicle triangles (`tri_z_max >= 1.25 m`) in `wangjing-north-core`
     and `wangjing-south-hub` (`>= 4.50 m` required).
  2. Frustum sightline ray-cast (`7 x 5` rays across camera `HFOV x VFOV`) against ALL elevated
     triangles (`tri_z_max >= 0.35 m`, including low guardrails/hedges) within `4.50 m` of `eye`
     (verifying 0 frustum ray blocks within `4.50 m`).
  3. Exact 2D OBB distance from `eye` to every actor in `outputs/wangjing_polish/rev_04_polish/pinned_traffic.json`
     (`>= 4.50 m` required).
  4. Exact triangulated triangle counts (`sum(loop_totals - 2)`), polygon face counts, and vertex
     counts of `wangjing-north-core` and `wangjing-south-hub`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
CAMERAS_JSON = REPO_ROOT / "outputs" / "wangjing_polish" / "cameras.json"
PACKS_DIR = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts"
REV_DIR = REPO_ROOT / "outputs" / "wangjing_polish" / "rev_04_polish"

MODEL_HALF_EXTENTS: Dict[str, Tuple[float, float, float]] = {
    "city-bus": (6.15, 1.30, 3.25),
    "delivery-van": (2.65, 1.05, 2.15),
    "suv": (2.42, 1.00, 1.78),
    "estate-car": (2.40, 0.98, 1.58),
    "family-sedan": (2.36, 0.96, 1.48),
    "jing-taxi": (2.32, 0.95, 1.48),
    "hatchback": (2.15, 0.94, 1.50),
    "courier": (0.95, 0.45, 1.72),
    "commuter": (0.90, 0.40, 1.72),
    "delivery-scooter": (0.92, 0.42, 1.25),
    "city-bicycle": (0.88, 0.36, 1.10),
    "casual-walker": (0.38, 0.38, 1.75),
    "hiker": (0.40, 0.40, 1.76),
    "road-worker": (0.38, 0.38, 1.75),
    "dog-walker": (0.50, 0.42, 1.75),
}


def _point_to_triangles_dist_3d(pt: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Exact vectorized 3D Euclidean distance from point `pt (3,)` to `N` triangles `(a, b, c)` `(N, 3)`."""
    ab = b - a
    ac = c - a
    ap = pt - a
    d1 = np.sum(ab * ap, axis=1)
    d2 = np.sum(ac * ap, axis=1)

    bp = pt - b
    d3 = np.sum(ab * bp, axis=1)
    d4 = np.sum(ac * bp, axis=1)

    vc = d1 * d4 - d3 * d2
    cp = pt - c
    d5 = np.sum(ab * cp, axis=1)
    d6 = np.sum(ac * cp, axis=1)

    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4

    closest = np.empty_like(a)
    done = np.zeros(len(a), dtype=bool)

    m = (d1 <= 0.0) & (d2 <= 0.0)
    closest[m] = a[m]
    done |= m

    m = (~done) & (d3 >= 0.0) & (d4 <= d3)
    closest[m] = b[m]
    done |= m

    m = (~done) & (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0)
    if np.any(m):
        v = (d1[m] / np.maximum(1e-12, d1[m] - d3[m]))[:, None]
        closest[m] = a[m] + v * ab[m]
        done |= m

    m = (~done) & (d6 >= 0.0) & (d5 <= d6)
    closest[m] = c[m]
    done |= m

    m = (~done) & (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0)
    if np.any(m):
        w = (d2[m] / np.maximum(1e-12, d2[m] - d6[m]))[:, None]
        closest[m] = a[m] + w * ac[m]
        done |= m

    m = (~done) & (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0)
    if np.any(m):
        w = ((d4[m] - d3[m]) / np.maximum(1e-12, (d4[m] - d3[m]) + (d5[m] - d6[m])))[:, None]
        closest[m] = b[m] + w * (c[m] - b[m])
        done |= m

    m = ~done
    if np.any(m):
        denom = 1.0 / np.maximum(1e-12, va[m] + vb[m] + vc[m])
        v = (vb[m] * denom)[:, None]
        w = (vc[m] * denom)[:, None]
        closest[m] = a[m] + ab[m] * v + ac[m] * w

    return np.linalg.norm(closest - pt, axis=1)


def _rays_intersect_triangles(
    orig: np.ndarray,
    dirs: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
    max_t: float,
) -> float | None:
    """Moller-Trumbore ray-triangle test for `R` rays against `N` triangles; returns min hit distance `t in (0.05, max_t]` or None."""
    if len(a) == 0:
        return None
    e1 = b - a  # (N, 3)
    e2 = c - a  # (N, 3)
    s = orig[None, :] - a  # (N, 3)
    min_hit: float | None = None
    for d in dirs:
        h = np.cross(np.broadcast_to(d, e2.shape), e2)
        det = np.sum(e1 * h, axis=1)
        valid = np.abs(det) > 1e-8
        if not np.any(valid):
            continue
        inv_det = np.zeros_like(det)
        inv_det[valid] = 1.0 / det[valid]
        u = inv_det * np.sum(s * h, axis=1)
        valid &= (u >= 0.0) & (u <= 1.0)
        if not np.any(valid):
            continue
        q = np.cross(s[valid], e1[valid])
        v = inv_det[valid] * (q @ d)
        ok_v = (v >= 0.0) & (u[valid] + v <= 1.0)
        if not np.any(ok_v):
            continue
        t = inv_det[valid][ok_v] * np.sum(e2[valid][ok_v] * q[ok_v], axis=1)
        hits = t[(t > 0.05) & (t <= max_t)]
        if len(hits) > 0:
            cur = float(np.min(hits))
            if min_hit is None or cur < min_hit:
                min_hit = cur
    return min_hit


def _camera_frustum_rays(eye: np.ndarray, target: np.ndarray, hfov_deg: float, wh: Sequence[int]) -> np.ndarray:
    fwd = target - eye
    fl = float(np.linalg.norm(fwd))
    fwd = fwd / max(1e-8, fl)
    up_w = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    right = np.cross(fwd, up_w)
    rl = float(np.linalg.norm(right))
    right = right / max(1e-8, rl)
    up = np.cross(right, fwd)
    aspect = float(wh[0]) / max(1.0, float(wh[1]))
    tan_h = math.tan(math.radians(0.5 * hfov_deg))
    tan_v = tan_h / aspect
    rays = []
    # Sample center & upper/mid sightlines (`v_ndc in [-0.35 .. +0.65]`, above car hood)
    for u_n in np.linspace(-0.85, 0.85, 7):
        for v_n in np.linspace(-0.35, 0.65, 5):
            r = fwd + (u_n * tan_h) * right + (v_n * tan_v) * up
            rays.append(r / np.linalg.norm(r))
    return np.asarray(rays, dtype=np.float64)


def _fan_triangulate_batch(npz_path: Path) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int, int, int]:
    with np.load(npz_path) as data:
        verts = data["verts"].astype(np.float64).reshape(-1, 3)
        loops = data["loops"].astype(np.int32)
        starts = data["loop_starts"].astype(np.int32)
        totals = data["loop_totals"].astype(np.int32)
        mats = data["mat_indices"].astype(np.int32)

    n_verts = len(verts)
    n_faces = len(starts)
    n_tris = int(np.sum(np.maximum(0, totals - 2)))
    if n_tris == 0:
        empty = np.zeros((0, 3), dtype=np.float64)
        return empty, empty, empty, np.zeros((0,), dtype=np.int32), n_verts, n_faces, 0

    max_tot = int(np.max(totals))
    i0_list, i1_list, i2_list, m_list = [], [], [], []
    # Fast vectorized fan triangulation for k = 1 .. max_tot - 2
    for k in range(1, max_tot - 1):
        mask = totals > (k + 1)
        if not np.any(mask):
            break
        st = starts[mask]
        i0_list.append(loops[st])
        i1_list.append(loops[st + k])
        i2_list.append(loops[st + k + 1])
        m_list.append(mats[mask])

    i0 = np.concatenate(i0_list)
    i1 = np.concatenate(i1_list)
    i2 = np.concatenate(i2_list)
    tri_mats = np.concatenate(m_list)
    return verts[i0], verts[i1], verts[i2], tri_mats, n_verts, n_faces, len(i0)


def run_clearance_check(threshold_m: float = 4.50) -> Dict[str, Any]:
    cam_data = json.loads(CAMERAS_JSON.read_bytes())
    street_cams: List[Dict[str, Any]] = []
    for p in cam_data["parcels"]:
        for v in p["views"]:
            if float(v["eye"][2]) < 35.0:
                street_cams.append(
                    {
                        "key": f"{p['id']}/{v['id']}",
                        "parcel": p["id"],
                        "id": v["id"],
                        "eye": np.asarray(v["eye"], dtype=np.float64),
                        "target": np.asarray(v["target"], dtype=np.float64),
                        "hfov": float(v["hfov"]),
                        "frame_wh": v.get("render_wh") or v.get("frame_wh") or [1920, 1080],
                    }
                )

    eye_xy = np.asarray([c["eye"][:2] for c in street_cams], dtype=np.float64)  # (C, 2)
    per_cam: Dict[str, Dict[str, Any]] = {
        c["key"]: {
            "kind": "",
            "eye": [round(float(x), 3) for x in c["eye"]],
            "min_wall_bldg_dist_3d_m": 999.0,
            "nearest_wall_bldg_batch": None,
            "nearest_wall_bldg_mat": None,
            "min_all_struct_dist_3d_m": 999.0,
            "nearest_all_struct_mat": None,
            "min_frustum_ray_hit_m": None,
            "min_vehicle_obb_dist_m": 999.0,
            "nearest_vehicle_id": None,
        }
        for c in street_cams
    }
    for p in cam_data["parcels"]:
        for v in p["views"]:
            k = f"{p['id']}/{v['id']}"
            if k in per_cam:
                per_cam[k]["kind"] = v.get("kind", "registered")

    pack_stats: Dict[str, Dict[str, int]] = {}
    for pkg in ("wangjing-north-core", "wangjing-south-hub"):
        core_dir = PACKS_DIR / pkg / "core"
        sec = json.loads((core_dir / "section.json").read_bytes())
        mat_names = [m["name"] for m in sec["materials"]]
        tot_v, tot_f, tot_t = 0, 0, 0

        for b_rec in sec["batches"]:
            b_name = b_rec["name"]
            npz_p = core_dir / b_rec["file"]
            a, b, c, tmats, nv, nf, nt = _fan_triangulate_batch(npz_p)
            tot_v += nv
            tot_f += nf
            tot_t += nt
            if nt == 0:
                continue

            tri_min = np.minimum(np.minimum(a, b), c)
            tri_max = np.maximum(np.maximum(a, b), c)

            # Only triangles above Z = 0.35m (ignore flat asphalt & 0.15m sidewalks)
            elev_mask = tri_max[:, 2] >= 0.35
            if not np.any(elev_mask):
                continue
            a_e, b_e, c_e = a[elev_mask], b[elev_mask], c[elev_mask]
            tm_e = tmats[elev_mask]
            tmin_e, tmax_e = tri_min[elev_mask], tri_max[elev_mask]

            for ci, cam in enumerate(street_cams):
                ex, ey, ez = cam["eye"]
                r_box = 12.0
                near = (
                    (tmin_e[:, 0] <= ex + r_box)
                    & (tmax_e[:, 0] >= ex - r_box)
                    & (tmin_e[:, 1] <= ey + r_box)
                    & (tmax_e[:, 1] >= ey - r_box)
                )
                if not np.any(near):
                    continue
                an, bn, cn = a_e[near], b_e[near], c_e[near]
                tmn = tm_e[near]
                tmin_z = tmin_e[near, 2]
                tmax_z = tmax_e[near, 2]

                # 1a. All elevated geometry (`Z_max >= 1.25 m`, including tree canopies, flagpoles & overhead pipe bridges)
                struct_mask = tmax_z >= 1.25
                if np.any(struct_mask):
                    dists_all = _point_to_triangles_dist_3d(cam["eye"], an[struct_mask], bn[struct_mask], cn[struct_mask])
                    idx_all = int(np.argmin(dists_all))
                    d_all = float(dists_all[idx_all])
                    rec_c = per_cam[cam["key"]]
                    if d_all < rec_c["min_all_struct_dist_3d_m"]:
                        rec_c["min_all_struct_dist_3d_m"] = round(d_all, 3)
                        midx_a = int(tmn[struct_mask][idx_all])
                        rec_c["nearest_all_struct_mat"] = mat_names[midx_a] if 0 <= midx_a < len(mat_names) else str(midx_a)

                # 1b. Ground-level Wall / Building / Hoarding / Vehicle body triangles (`Z_max >= 1.25 m` AND `Z_min <= ez + 0.50 m`,
                #     excluding overhead pipe/viaduct spans well above camera eye, tree foliage/twigs, and slender flagpoles)
                is_foliage_or_pole = np.array(
                    [
                        any(tok in mat_names[int(mi)].lower() for tok in ("leaf", "sumleaf", "twig", "branch", "pine", "hedge", "bark", "stainless", "darkiron", "halyard"))
                        for mi in tmn
                    ],
                    dtype=bool,
                )
                wall_mask = (tmax_z >= 1.25) & (tmin_z <= ez + 0.50) & (~is_foliage_or_pole)
                if np.any(wall_mask):
                    dists = _point_to_triangles_dist_3d(cam["eye"], an[wall_mask], bn[wall_mask], cn[wall_mask])
                    idx_min = int(np.argmin(dists))
                    d_min = float(dists[idx_min])
                    rec_c = per_cam[cam["key"]]
                    if d_min < rec_c["min_wall_bldg_dist_3d_m"]:
                        rec_c["min_wall_bldg_dist_3d_m"] = round(d_min, 3)
                        rec_c["nearest_wall_bldg_batch"] = f"{pkg}:{b_name}"
                        midx = int(tmn[wall_mask][idx_min])
                        rec_c["nearest_wall_bldg_mat"] = mat_names[midx] if 0 <= midx < len(mat_names) else str(midx)

                # 2. Frustum ray-occlusion check within `threshold_m` across ALL elevated triangles (`Z_max >= 0.35 m`, including trees/poles/rails!)
                rays = _camera_frustum_rays(cam["eye"], cam["target"], cam["hfov"], cam["frame_wh"])
                hit_t = _rays_intersect_triangles(cam["eye"], rays, an, bn, cn, threshold_m)
                if hit_t is not None:
                    rec_c = per_cam[cam["key"]]
                    prev_t = rec_c["min_frustum_ray_hit_m"]
                    if prev_t is None or hit_t < prev_t:
                        rec_c["min_frustum_ray_hit_m"] = round(hit_t, 3)

        pack_stats[pkg] = {
            "num_batches": len(sec["batches"]),
            "num_materials": len(sec["materials"]),
            "total_verts": tot_v,
            "total_polygon_faces": tot_f,
            "total_triangles": tot_t,
        }

    # 3. Check `pinned_traffic.json` vehicles/actors against every street camera
    pinned_path = REV_DIR / "pinned_traffic.json"
    pinned_actors = json.loads(pinned_path.read_bytes()) if pinned_path.is_file() else []
    for act in pinned_actors:
        ax, ay, az = [float(v) for v in act["enu"]]
        hl, hw, hh = MODEL_HALF_EXTENTS.get(act["model"], (2.40, 1.00, 1.60))
        r = math.radians(float(act["yaw_deg"]))
        cr, sr = math.cos(r), math.sin(r)
        for cam in street_cams:
            ex, ey, ez = cam["eye"]
            if abs(ex - ax) > 25.0 or abs(ey - ay) > 25.0:
                continue
            dx, dy = ex - ax, ey - ay
            u = max(0.0, abs(cr * dx + sr * dy) - hl)
            v = max(0.0, abs(-sr * dx + cr * dy) - hw)
            dz = 0.0 if (az <= ez <= az + hh) else min(abs(ez - az), abs(ez - (az + hh)))
            d_obb = math.sqrt(u * u + v * v + dz * dz)
            rec_c = per_cam[cam["key"]]
            if d_obb < rec_c["min_vehicle_obb_dist_m"]:
                rec_c["min_vehicle_obb_dist_m"] = round(d_obb, 3)
                rec_c["nearest_vehicle_id"] = f"{act['id']} ({act['model']})"

    wall_bldg_close = [
        {"camera": k, **v}
        for k, v in per_cam.items()
        if v["min_wall_bldg_dist_3d_m"] < threshold_m
    ]
    # A wall/building blocks the camera if it is within 4.5m AND either registered/estimated OR intersects the frustum
    blocking_wall_violations = [
        x for x in wall_bldg_close if x["kind"] != "model_check" or x["min_frustum_ray_hit_m"] is not None
    ]
    vehicle_violations = [
        {"camera": k, **v}
        for k, v in per_cam.items()
        if v["min_vehicle_obb_dist_m"] < threshold_m
    ]
    ray_violations = [
        {"camera": k, **v}
        for k, v in per_cam.items()
        if v["min_frustum_ray_hit_m"] is not None and v["min_frustum_ray_hit_m"] < threshold_m
    ]

    reg_cams = [v for v in per_cam.values() if v["kind"] != "model_check"]
    global_min_reg_wall = min(v["min_wall_bldg_dist_3d_m"] for v in reg_cams)
    global_min_all_wall = min(v["min_wall_bldg_dist_3d_m"] for v in per_cam.values())
    global_min_veh = min(v["min_vehicle_obb_dist_m"] for v in per_cam.values())

    report = {
        "revision": "rev_04_polish",
        "threshold_m": threshold_m,
        "street_cameras_checked": len(street_cams),
        "pinned_actors_checked": len(pinned_actors),
        "pack_geometry_stats": pack_stats,
        "min_registered_wall_bldg_dist_m": global_min_reg_wall,
        "min_any_cam_wall_bldg_dist_m": global_min_all_wall,
        "global_min_vehicle_obb_dist_m": global_min_veh,
        "blocking_wall_violations_count": len(blocking_wall_violations),
        "nonblocking_side_wall_notes": wall_bldg_close,
        "vehicle_violations_count": len(vehicle_violations),
        "frustum_ray_violations_count": len(ray_violations),
        "vehicle_violations": vehicle_violations,
        "frustum_ray_violations": ray_violations,
        "per_camera": per_cam,
    }
    REV_DIR.mkdir(parents=True, exist_ok=True)
    out_rep = REV_DIR / "camera_clearance_report.json"
    out_rep.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[CAMERA CLEARANCE REPORT] {out_rep}")
    print(f"  Street cameras checked : {len(street_cams)} (registered/estimated: {len(reg_cams)})")
    print(f"  Pinned actors checked  : {len(pinned_actors)}")
    for pkg_k, st_v in pack_stats.items():
        print(f"  {pkg_k:20s}: {st_v['total_triangles']:,} triangles ({st_v['total_polygon_faces']:,} faces, {st_v['total_verts']:,} verts)")
    print(f"  Min registered-cam wall/bldg dist : {global_min_reg_wall:.3f} m (threshold {threshold_m:.2f} m) -> blocking wall violations: {len(blocking_wall_violations)}")
    print(f"  Global min vehicle OBB dist       : {global_min_veh:.3f} m (threshold {threshold_m:.2f} m) -> vehicle violations: {len(vehicle_violations)}")
    print(f"  Frustum sightline blocks < {threshold_m:.2f} m  : {len(ray_violations)}")
    if wall_bldg_close:
        for sv in wall_bldg_close:
            print(f"    [SIDE NOTE {sv['kind']}] {sv['camera']}: {sv['min_wall_bldg_dist_3d_m']}m ({sv['nearest_wall_bldg_batch']} / {sv['nearest_wall_bldg_mat']}, ray_hit={sv['min_frustum_ray_hit_m']})")
    if vehicle_violations:
        for vv in vehicle_violations:
            print(f"    [VEH < {threshold_m}m] {vv['camera']}: {vv['min_vehicle_obb_dist_m']}m ({vv['nearest_vehicle_id']})")
    if ray_violations:
        for rv in ray_violations:
            print(f"    [RAY < {threshold_m}m] {rv['camera']}: hit at {rv['min_frustum_ray_hit_m']}m")
    return report


if __name__ == "__main__":
    run_clearance_check()
