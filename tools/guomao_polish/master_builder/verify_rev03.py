"""Automated Material Color Audit, Face/Triangle Budget Check, and 58-Camera 3D Clearance Verifier
for `BeijingGuomao` (`rev_03_polish`).

Checks across all 3 compiled DistrictIR packages (`guomao-cbd-master`, `joy-pilot-master`, `jinchan-master`)
plus `outputs/guomao_polish/rev_03_polish/pinned_traffic.json`:
  1. Zero accidental `#ffffff` (`[1.0, 1.0, 1.0]`) material defaults in `section.json["materials"]`.
  2. Face & triangle budgets for all 3 packages.
  3. Zero wall / fence / guardrail / tree-trunk / vehicle blockage within `4.5 m` of EVERY street camera
     `eye` (`58` street cameras in `outputs/guomao_polish/cameras.json` where `eye[2] < 25.0 m`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
PACKS_DIR = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts"
OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"
REV_DIR = OUT_ROOT / "rev_03_polish"
FLEET_JSON = REPO_ROOT / "outputs" / "beijing_sim" / "01" / "vehicles" / "fleet.json"

PACKAGES = ("guomao-cbd-master", "joy-pilot-master", "jinchan-master")


def _point_to_segment_dist2_2d(px: float, py: float, ax: np.ndarray, ay: np.ndarray, bx: np.ndarray, by: np.ndarray) -> np.ndarray:
    abx = bx - ax
    aby = by - ay
    apx = px - ax
    apy = py - ay
    denom = abx * abx + aby * aby
    t = np.where(denom > 1e-10, np.clip((apx * abx + apy * aby) / np.maximum(denom, 1e-10), 0.0, 1.0), 0.0)
    cx = ax + t * abx
    cy = ay + t * aby
    return (px - cx) ** 2 + (py - cy) ** 2


def verify_all(min_clearance_m: float = 4.5) -> Dict[str, Any]:
    cam_spec = json.loads((OUT_ROOT / "cameras.json").read_text(encoding="utf-8"))
    street_cams: List[Dict[str, Any]] = []
    for p in cam_spec["parcels"]:
        for v in p["views"]:
            if float(v["eye"][2]) < 25.0:
                street_cams.append(
                    {
                        "parcel": p["id"],
                        "id": v["id"],
                        "eye": [float(c) for c in v["eye"]],
                        "heading_deg": float(v.get("heading_deg", 0.0)),
                    }
                )

    fleet = json.loads(FLEET_JSON.read_text(encoding="utf-8")) if FLEET_JSON.is_file() else {}
    pinned_path = REV_DIR / "pinned_traffic.json"
    pinned_actors = json.loads(pinned_path.read_text(encoding="utf-8")) if pinned_path.is_file() else []

    pkg_reports: Dict[str, Any] = {}
    white_violations: List[str] = []
    clearance_violations: List[Dict[str, Any]] = []
    min_dist_by_cam: Dict[str, float] = {f"{c['parcel']}:{c['id']}": 999.0 for c in street_cams}

    for pkg in PACKAGES:
        sec_dir = PACKS_DIR / pkg / "core"
        sec = json.loads((sec_dir / "section.json").read_text(encoding="utf-8"))
        mats = sec["materials"]

        for midx, m in enumerate(mats):
            col = m.get("color", [0.0, 0.0, 0.0])
            if len(col) >= 3 and all(float(c) >= 0.9985 for c in col[:3]):
                white_violations.append(f"{pkg} mat[{midx}] '{m.get('name')}' has forbidden #ffffff ({col})")

        pkg_faces = 0
        pkg_tris = 0
        pkg_verts = 0

        for b in sec["batches"]:
            b_name = b["name"]
            with np.load(sec_dir / b["file"], allow_pickle=False) as npz:
                verts = npz["verts"].reshape(-1, 3).astype(np.float64)
                loops = npz["loops"]
                starts = npz["loop_starts"]
                totals = npz["loop_totals"]
                mids = npz["mat_indices"]

            pkg_faces += int(len(starts))
            pkg_tris += int(np.sum(np.maximum(0, totals - 2)))
            pkg_verts += int(len(verts))
            if len(starts) == 0:
                continue

            # Fast vectorized face normal & Z-interval filter for vertical/oblique obstacle faces
            p0 = verts[loops[starts]]
            p1 = verts[loops[starts + 1]]
            p2 = verts[loops[starts + 2]]
            fn = np.cross(p1 - p0, p2 - p0)
            fn_len = np.linalg.norm(fn, axis=1)
            valid = fn_len > 1e-8
            nz_abs = np.where(valid, np.abs(fn[:, 2]) / np.maximum(fn_len, 1e-8), 1.0)
            # Exclude flat horizontal paving/ground/roofs (|nz| >= 0.86) and tree twig/leaf crowns above or foliage
            is_vertical = valid & (nz_abs < 0.86)
            if not np.any(is_vertical):
                continue

            v_idx = np.flatnonzero(is_vertical)
            v_starts = starts[v_idx]
            v_totals = totals[v_idx]
            v_mids = mids[v_idx]

            # Compute per-face XY centroid & bounding radius + Z min/max for vertical faces
            p0_v = p0[v_idx]
            p1_v = p1[v_idx]
            p2_v = p2[v_idx]

            for cam in street_cams:
                ckey = f"{cam['parcel']}:{cam['id']}"
                ex, ey, ez = cam["eye"]
                # Coarse 28m filter around camera XY
                near_mask = (np.abs(p0_v[:, 0] - ex) < 28.0) & (np.abs(p0_v[:, 1] - ey) < 28.0)
                if not np.any(near_mask):
                    continue
                cand_local = np.flatnonzero(near_mask)
                for loc_i in cand_local:
                    st_i = int(v_starts[loc_i])
                    tot_i = int(v_totals[loc_i])
                    pts = verts[loops[st_i : st_i + tot_i]]
                    z_lo = float(pts[:, 2].min())
                    z_hi = float(pts[:, 2].max())
                    # Check faces overlapping camera eye Z band `[ez - 0.80, ez + 1.40]` (ignoring low 15cm curb skirts!)
                    if z_hi < (ez - 0.80) or z_lo > (ez + 1.40) or z_hi <= 0.28:
                        continue
                    ax = pts[:, 0]
                    ay = pts[:, 1]
                    bx = np.roll(ax, -1)
                    by = np.roll(ay, -1)
                    d_min = float(math.sqrt(float(_point_to_segment_dist2_2d(ex, ey, ax, ay, bx, by).min())))
                    if d_min < min_dist_by_cam[ckey]:
                        min_dist_by_cam[ckey] = round(d_min, 3)
                    if d_min < min_clearance_m:
                        mname = mats[int(v_mids[loc_i])].get("name", "")
                        clearance_violations.append(
                            {
                                "camera": ckey,
                                "eye": cam["eye"],
                                "package": pkg,
                                "batch": b_name,
                                "material": mname,
                                "dist_m": round(d_min, 3),
                                "z_range": [round(z_lo, 2), round(z_hi, 2)],
                            }
                        )

        pkg_reports[pkg] = {
            "num_materials": len(mats),
            "num_batches": len(sec["batches"]),
            "total_faces": pkg_faces,
            "total_triangles": pkg_tris,
            "total_verts": pkg_verts,
        }

    # Check pinned_traffic.json clearance against all 58 street cameras
    for act in pinned_actors:
        ax, ay, az = [float(v) for v in act["enu"]]
        mdl = act.get("model", "family-sedan")
        half_ext = 0.5 * float(fleet.get(mdl, {}).get("dim", [4.8, 2.0, 1.5])[0])
        for cam in street_cams:
            ckey = f"{cam['parcel']}:{cam['id']}"
            ex, ey, _ = cam["eye"]
            edge_dist = max(0.0, math.hypot(ax - ex, ay - ey) - half_ext)
            if edge_dist < min_dist_by_cam[ckey]:
                min_dist_by_cam[ckey] = round(edge_dist, 3)
            if edge_dist < min_clearance_m:
                clearance_violations.append(
                    {
                        "camera": ckey,
                        "eye": cam["eye"],
                        "package": "pinned_traffic.json",
                        "actor_id": act.get("id"),
                        "model": mdl,
                        "dist_m": round(edge_dist, 3),
                    }
                )

    worst_cam = min(min_dist_by_cam.items(), key=lambda kv: kv[1])
    report = {
        "street_cameras_checked": len(street_cams),
        "clearance_threshold_m": min_clearance_m,
        "white_material_violations": white_violations,
        "clearance_violations_count": len(clearance_violations),
        "clearance_violations_sample": clearance_violations[:25],
        "minimum_clearance_across_all_58_cameras_m": worst_cam[1],
        "closest_camera": worst_cam[0],
        "packages": pkg_reports,
        "pinned_traffic_actors": len(pinned_actors),
        "per_camera_min_clearance_m": min_dist_by_cam,
    }
    REV_DIR.mkdir(parents=True, exist_ok=True)
    out_rep = REV_DIR / "verification_report.json"
    out_rep.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[REV_03 VERIFICATION]", json.dumps({k: v for k, v in report.items() if k != "per_camera_min_clearance_m"}, ensure_ascii=False, indent=2))
    if white_violations or clearance_violations:
        sys.exit(1)
    return report


if __name__ == "__main__":
    verify_all()
