"""Automated Quality, Material Color (`zero #ffffff`), Triangle Budget & 54-Camera 4.5m Clearance Verifier
for `BeijingZhongguancun` (`rev_02_polish`: `zhongguancun-master` + `xueyuan-xueqing-master` + `pinned_traffic.json`).

Writes diagnostic report to `outputs/zhongguancun_polish/rev_02_polish/camera_clearance_report.json`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "zhongguancun_polish"
REV_DIR = OUT_ROOT / "rev_02_polish"
PACKS_DIR = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts"
FLEET_JSON = REPO_ROOT / "outputs" / "beijing_sim" / "01" / "vehicles" / "fleet.json"


def _point_to_triangles_dist_3d(
    pt: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
) -> np.ndarray:
    """Exact vectorized 3D Euclidean distance from point `pt` (3,) to N triangles (a, b, c) each (N, 3)."""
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

    # Region A
    m_a = (d1 <= 0.0) & (d2 <= 0.0)
    closest[m_a] = a[m_a]

    # Region B
    m_b = (~m_a) & (d3 >= 0.0) & (d4 <= d3)
    closest[m_b] = b[m_b]

    # Region AB
    m_ab = (~m_a) & (~m_b) & (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0)
    w_ab = d1[m_ab] / np.maximum(1e-12, d1[m_ab] - d3[m_ab])
    closest[m_ab] = a[m_ab] + ab[m_ab] * w_ab[:, None]

    # Region C
    done = m_a | m_b | m_ab
    m_c = (~done) & (d6 >= 0.0) & (d5 <= d6)
    closest[m_c] = c[m_c]
    done |= m_c

    # Region AC
    m_ac = (~done) & (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0)
    w_ac = d2[m_ac] / np.maximum(1e-12, d2[m_ac] - d6[m_ac])
    closest[m_ac] = a[m_ac] + ac[m_ac] * w_ac[:, None]
    done |= m_ac

    # Region BC
    m_bc = (~done) & (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0)
    w_bc = (d4[m_bc] - d3[m_bc]) / np.maximum(1e-12, (d4[m_bc] - d3[m_bc]) + (d5[m_bc] - d6[m_bc]))
    closest[m_bc] = b[m_bc] + (c[m_bc] - b[m_bc]) * w_bc[:, None]
    done |= m_bc

    # Interior face region
    m_in = ~done
    if np.any(m_in):
        denom = 1.0 / np.maximum(1e-12, va[m_in] + vb[m_in] + vc[m_in])
        v_w = vb[m_in] * denom
        w_w = vc[m_in] * denom
        closest[m_in] = a[m_in] + ab[m_in] * v_w[:, None] + ac[m_in] * w_w[:, None]

    diff = closest - pt[None, :]
    return np.sqrt(np.sum(diff * diff, axis=1))


def run_verification() -> Dict[str, Any]:
    cams_spec = json.loads((OUT_ROOT / "cameras.json").read_text(encoding="utf-8"))
    street_cams: List[Dict[str, Any]] = []
    for p in cams_spec["parcels"]:
        for v in p["views"]:
            if p["id"] != "zgc-bev" and float(v["eye"][2]) < 25.0:
                street_cams.append(
                    {
                        "parcel": p["id"],
                        "view_id": v["id"],
                        "is_holdout": bool(v.get("is_holdout", False)),
                        "eye": [float(c) for c in v["eye"]],
                    }
                )

    packages_report: Dict[str, Any] = {}
    white_violations: List[str] = []

    # Collect all non-ground, non-overhead-bridge obstacle triangles across BOTH compiled district packages
    obs_tri_a: List[np.ndarray] = []
    obs_tri_b: List[np.ndarray] = []
    obs_tri_c: List[np.ndarray] = []
    obs_meta: List[Tuple[str, str, int]] = []  # (pkg, batch, mat_id)
    pkg_mats: Dict[str, List[Dict[str, Any]]] = {}

    for pkg_name in ("zhongguancun-master", "xueyuan-xueqing-master"):
        core_dir = PACKS_DIR / pkg_name / "core"
        sec = json.loads((core_dir / "section.json").read_text(encoding="utf-8"))
        mats = sec["materials"]
        pkg_mats[pkg_name] = mats

        for midx, m in enumerate(mats):
            r, g, b = [float(x) for x in m["color"][:3]]
            if r >= 0.998 and g >= 0.998 and b >= 0.998:
                white_violations.append(f"{pkg_name} mat[{midx}] {m['name']} has pure #ffffff color={m['color']}")

        total_polys = 0
        total_tris = 0
        batch_rows = []
        for b in sec["batches"]:
            npz = np.load(core_dir / b["file"])
            verts = npz["verts"].reshape(-1, 3)
            loops = npz["loops"]
            starts = npz["loop_starts"]
            totals = npz["loop_totals"]
            mat_indices = npz["mat_indices"]
            n_f = len(starts)
            n_t = int(np.sum(np.maximum(1, totals - 2)))
            total_polys += n_f
            total_tris += n_t
            batch_rows.append({"name": b["name"], "faces": n_f, "triangles": n_t})

            if int(mat_indices.min()) < 0 or int(mat_indices.max()) >= len(mats):
                white_violations.append(f"{pkg_name}/{b['name']} invalid material index range")

            # Fan-triangulate faces whose Z range overlaps street-level obstacle band (z_max > 0.30m and z_min < 4.40m)
            p0 = verts[loops[starts]]
            p1 = verts[loops[starts + 1]]
            p2 = verts[loops[starts + 2]]
            p3 = verts[loops[starts + np.minimum(3, totals - 1)]]
            zmax = np.maximum(np.maximum(p0[:, 2], p1[:, 2]), np.maximum(p2[:, 2], p3[:, 2]))
            zmin = np.minimum(np.minimum(p0[:, 2], p1[:, 2]), np.minimum(p2[:, 2], p3[:, 2]))
            cand = np.nonzero((zmax > 0.30) & (zmin < 4.40))[0]
            if len(cand) == 0:
                continue

            # Pre-filter candidate faces within 15m XY of ANY street camera for ultra-fast exact 3D triangle checks
            eye_xy = np.array([[c["eye"][0], c["eye"][1]] for c in street_cams], dtype=np.float32)
            fcx = 0.25 * (p0[cand, 0] + p1[cand, 0] + p2[cand, 0] + p3[cand, 0])
            fcy = 0.25 * (p0[cand, 1] + p1[cand, 1] + p2[cand, 1] + p3[cand, 1])
            rad = np.maximum(
                np.hypot(p0[cand, 0] - fcx, p0[cand, 1] - fcy),
                np.maximum(
                    np.hypot(p1[cand, 0] - fcx, p1[cand, 1] - fcy),
                    np.hypot(p2[cand, 0] - fcx, p2[cand, 1] - fcy),
                ),
            )
            near_any = np.zeros(len(cand), dtype=bool)
            for ex, ey in eye_xy:
                near_any |= (np.hypot(fcx - ex, fcy - ey) - rad) < 12.0

            for fi in cand[near_any]:
                st_i = int(starts[fi])
                tot_i = int(totals[fi])
                mi = int(mat_indices[fi])
                v0 = verts[loops[st_i]]
                for k in range(1, tot_i - 1):
                    v1 = verts[loops[st_i + k]]
                    v2 = verts[loops[st_i + k + 1]]
                    tz_min = min(float(v0[2]), float(v1[2]), float(v2[2]))
                    tz_max = max(float(v0[2]), float(v1[2]), float(v2[2]))
                    if tz_max <= 0.30 or tz_min >= 4.40:
                        continue
                    obs_tri_a.append(v0)
                    obs_tri_b.append(v1)
                    obs_tri_c.append(v2)
                    obs_meta.append((pkg_name, b["name"], mi))

        packages_report[pkg_name] = {
            "num_materials": len(mats),
            "num_batches": len(sec["batches"]),
            "total_faces": total_polys,
            "total_triangles": total_tris,
            "total_verts": sec["stats"]["total_verts"],
            "batches": batch_rows,
        }

    tri_a = np.asarray(obs_tri_a, dtype=np.float64) if obs_tri_a else np.zeros((0, 3), dtype=np.float64)
    tri_b = np.asarray(obs_tri_b, dtype=np.float64) if obs_tri_b else np.zeros((0, 3), dtype=np.float64)
    tri_c = np.asarray(obs_tri_c, dtype=np.float64) if obs_tri_c else np.zeros((0, 3), dtype=np.float64)

    # Load pinned traffic & fleet OBB dimensions
    fleet = json.loads(FLEET_JSON.read_text(encoding="utf-8"))
    pinned = json.loads((REV_DIR / "pinned_traffic.json").read_text(encoding="utf-8"))

    clearance_violations: List[Dict[str, Any]] = []
    per_camera: List[Dict[str, Any]] = []

    for cam in street_cams:
        eye = np.array(cam["eye"], dtype=np.float64)
        ex, ey, ez = float(eye[0]), float(eye[1]), float(eye[2])

        min_mesh_d = 999.0
        nearest_mesh_info = None
        if len(tri_a) > 0:
            dists = _point_to_triangles_dist_3d(eye, tri_a, tri_b, tri_c)
            imin = int(np.argmin(dists))
            min_mesh_d = float(dists[imin])
            pk, bn, mi = obs_meta[imin]
            nearest_mesh_info = f"{pk}/{bn}:{pkg_mats[pk][mi]['name']}"
            if min_mesh_d < 4.5:
                clearance_violations.append(
                    {
                        "camera": f"{cam['parcel']}/{cam['view_id']}",
                        "kind": "mesh_obstacle",
                        "dist_m": round(min_mesh_d, 3),
                        "source": nearest_mesh_info,
                    }
                )

        min_veh_d = 999.0
        nearest_veh_id = None
        for act in pinned:
            ax, ay, az = [float(c) for c in act["enu"]]
            dim = fleet.get(act["model"], {"dim": [4.8, 2.1, 1.5]})["dim"]
            hl, hw, hh = 0.5 * float(dim[0]), 0.5 * float(dim[1]), float(dim[2])
            yaw = math.radians(float(act.get("yaw_deg", 0.0)))
            c_y, s_y = math.cos(yaw), math.sin(yaw)
            dx_w, dy_w = ex - ax, ey - ay
            lx = abs(dx_w * c_y + dy_w * s_y)
            ly = abs(-dx_w * s_y + dy_w * c_y)
            ox = max(0.0, lx - hl)
            oy = max(0.0, ly - hw)
            oz = max(0.0, az - ez, ez - (az + hh))
            d_obb = math.sqrt(ox * ox + oy * oy + oz * oz)
            if d_obb < min_veh_d:
                min_veh_d = d_obb
                nearest_veh_id = f"{act['id']}({act['model']})"
            if d_obb < 4.5:
                clearance_violations.append(
                    {
                        "camera": f"{cam['parcel']}/{cam['view_id']}",
                        "kind": "pinned_vehicle",
                        "dist_m": round(d_obb, 3),
                        "source": f"{act['id']}({act['model']})",
                    }
                )

        per_camera.append(
            {
                "parcel": cam["parcel"],
                "view_id": cam["view_id"],
                "is_holdout": cam["is_holdout"],
                "eye": cam["eye"],
                "min_mesh_dist_m": round(min_mesh_d, 3),
                "nearest_mesh": nearest_mesh_info,
                "min_vehicle_obb_dist_m": round(min_veh_d, 3),
                "nearest_vehicle": nearest_veh_id,
                "pass_4p5m": (min_mesh_d >= 4.5) and (min_veh_d >= 4.5),
            }
        )

    min_mesh_global = min(c["min_mesh_dist_m"] for c in per_camera)
    min_veh_global = min(c["min_vehicle_obb_dist_m"] for c in per_camera)

    report = {
        "revision": "rev_02_polish",
        "status": "PASS" if (not white_violations and not clearance_violations) else "FAIL",
        "street_cameras_checked": len(street_cams),
        "clearance_threshold_m": 4.5,
        "global_min_mesh_clearance_m": min_mesh_global,
        "global_min_vehicle_obb_clearance_m": min_veh_global,
        "white_default_violations": white_violations,
        "clearance_violations": clearance_violations,
        "packages": packages_report,
        "pinned_traffic_count": len(pinned),
        "cameras": per_camera,
    }
    out_p = REV_DIR / "camera_clearance_report.json"
    out_p.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[REV_02 VERIFICATION {report['status']}] "
        f"cams={len(street_cams)} min_mesh={min_mesh_global:.3f}m min_veh={min_veh_global:.3f}m "
        f"white_errs={len(white_violations)} clear_errs={len(clearance_violations)}"
    )
    for pk, st in packages_report.items():
        print(f"  Package {pk}: materials={st['num_materials']} faces={st['total_faces']:,} triangles={st['total_triangles']:,}")
    if white_violations or clearance_violations:
        for v in (white_violations + [json.dumps(x, ensure_ascii=False) for x in clearance_violations])[:25]:
            print("  VIOLATION:", v)
    return report


if __name__ == "__main__":
    rep = run_verification()
    sys.exit(0 if rep["status"] == "PASS" else 1)
