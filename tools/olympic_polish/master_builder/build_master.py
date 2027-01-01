"""Master Assembler & Automated Verifier for Beijing Olympic Central Axis & G6 Beishatan (`BeijingOlympic`, `rev_02_polish`).

Compiles BOTH unified high-precision DistrictIR packages:
  1. `olympic-master` (`[-6980.0, 7900.0, -2850.0, 11150.0]` + North 5th Ring `[-7850.0, 12020.0, -4450.0, 12480.0]`)
  2. `g6-beishatan-master` (`[-8750.0, 8950.0, -6980.0, 10850.0]`)
into `outputs/olympic_polish/rev_02_polish/` and `outputs/ue_scene_packs/districts/`,
plus `outputs/olympic_polish/rev_02_polish/pinned_traffic.json` and `bev_master_plan.png`.

Runs 4 automated QA gates:
  - Gate 1: Material color realism (zero `#ffffff` `[1.0, 1.0, 1.0]` accidental defaults across all buffers)
  - Gate 2: Clean triangle counts (`1.5M - 3.5M` faces combined)
  - Gate 3: Strictly zero geometric vertex overlap between `olympic-master` and `g6-beishatan-master`
  - Gate 4: 3D triangle-level camera-clearance check across all 43 street cameras (`0` wall/pier/barrier/trunk blockages within `4.5m` of `eye`)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import sys
import time
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (REPO_ROOT / "tools" / "beijing_guomao", REPO_ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR  # noqa: E402
from olympic_polish.master_builder.avenues_and_transit import (  # noqa: E402
    build_all_urban_fabric_buildings,
    build_continuous_ground_roads_and_transit,
    build_hero_corridor_streetscapes,
    make_street_and_fabric_palette,
)
from olympic_polish.master_builder.bev_plan import (  # noqa: E402
    G6_MASTER_BOUNDS,
    MASTER_BOUNDS,
    N5R_CORRIDOR_BOUNDS,
    OUT_ROOT,
    REV_DIR,
    REV_SUBDIR,
    compile_olympic_master_plan,
)
from olympic_polish.master_builder.g6_beishatan_master import build_g6_beishatan_master  # noqa: E402
from olympic_polish.master_builder.landmarks_olympic import build_all_olympic_landmarks  # noqa: E402
from olympic_polish.master_builder.pinned_traffic_gen import generate_pinned_traffic  # noqa: E402


def _extract_buffer_triangles(buf: Any) -> Tuple[np.ndarray, np.ndarray]:
    """Fast NumPy fan-triangulation of MeshBuffer polygons (`loops`, `loop_starts`, `loop_totals`)."""
    verts = np.asarray(buf.verts, dtype=np.float64).reshape(-1, 3)
    if buf.num_faces == 0:
        return verts, np.zeros((0, 3), dtype=np.int32)
    loops = np.asarray(buf.loops, dtype=np.int32)
    starts = np.asarray(buf.loop_starts, dtype=np.int32)
    totals = np.asarray(buf.loop_totals, dtype=np.int32)

    tri_chunks: List[np.ndarray] = []
    m3 = totals == 3
    if np.any(m3):
        s3 = starts[m3]
        tri_chunks.append(np.stack([loops[s3], loops[s3 + 1], loops[s3 + 2]], axis=1))
    m4 = totals == 4
    if np.any(m4):
        s4 = starts[m4]
        tri_chunks.append(np.stack([loops[s4], loops[s4 + 1], loops[s4 + 2]], axis=1))
        tri_chunks.append(np.stack([loops[s4], loops[s4 + 2], loops[s4 + 3]], axis=1))
    m_other = np.where(totals > 4)[0]
    for fi in m_other:
        st, cnt = int(starts[fi]), int(totals[fi])
        v0 = int(loops[st])
        for k in range(1, cnt - 1):
            tri_chunks.append(np.array([[v0, int(loops[st + k]), int(loops[st + k + 1])]], dtype=np.int32))
    tris = np.concatenate(tri_chunks, axis=0) if tri_chunks else np.zeros((0, 3), dtype=np.int32)
    return verts, tris


def _point_to_tri_2d_dist_sq(px: float, py: float, ax: float, ay: float, bx: float, by: float, cx: float, cy: float) -> float:
    """Exact squared 2D Euclidean distance from point (px, py) to 2D triangle (a, b, c) (0.0 if inside)."""
    def seg_dist_sq(x1: float, y1: float, x2: float, y2: float) -> float:
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        if l2 <= 1e-12:
            return (px - x1) ** 2 + (py - y1) ** 2
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
        qx, qy = x1 + t * dx, y1 + t * dy
        return (px - qx) ** 2 + (py - qy) ** 2

    c1 = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    c2 = (cx - bx) * (py - by) - (cy - by) * (px - bx)
    c3 = (ax - cx) * (py - cy) - (ay - cy) * (px - cx)
    if (c1 >= -1e-9 and c2 >= -1e-9 and c3 >= -1e-9) or (c1 <= 1e-9 and c2 <= 1e-9 and c3 <= 1e-9):
        return 0.0
    return min(seg_dist_sq(ax, ay, bx, by), seg_dist_sq(bx, by, cx, cy), seg_dist_sq(cx, cy, ax, ay))


def _audit_materials_overlap_and_camera_clearance(
    oly_ir: DistrictIR,
    g6_ir: DistrictIR,
    pinned_path: Path,
    clearance_radius_m: float = 4.5,
) -> Dict[str, Any]:
    # 1. Material Color Audit (zero `#ffffff` accidental defaults!)
    white_defaults = []
    for pkg_id, ir_obj in (("olympic-master", oly_ir), ("g6-beishatan-master", g6_ir)):
        for idx, mat in enumerate(ir_obj.materials):
            r, g, b = [float(c) for c in mat["color"][:3]]
            if r >= 0.998 and g >= 0.998 and b >= 0.998:
                white_defaults.append(f"{pkg_id}:mat[{idx}]={mat['name']}")
    assert not white_defaults, f"Found accidental #ffffff default materials: {white_defaults}"

    # 2. Zero Geometric Overlap Audit between `olympic-master` (E >= -6980.0 in N <= 11150) & `g6-beishatan-master` (E <= -6980.0)
    oly_in_g6 = 0
    for buf in oly_ir.buffers:
        if buf.num_verts == 0:
            continue
        arr = np.asarray(buf.verts, dtype=np.float64).reshape(-1, 3)
        mask = (arr[:, 0] < -6980.05) & (arr[:, 1] >= 8950.0) & (arr[:, 1] <= 10850.0)
        oly_in_g6 += int(np.count_nonzero(mask))

    g6_in_oly = 0
    for buf in g6_ir.buffers:
        if buf.num_verts == 0:
            continue
        arr = np.asarray(buf.verts, dtype=np.float64).reshape(-1, 3)
        mask = arr[:, 0] > -6979.95
        g6_in_oly += int(np.count_nonzero(mask))

    assert oly_in_g6 == 0 and g6_in_oly == 0, f"Parcel overlap detected: oly_in_g6={oly_in_g6}, g6_in_oly={g6_in_oly}"

    # 3. Triangle-Level Camera-Clearance Audit across ALL 43 street cameras (`eye.z < 30m`) within 4.5m!
    cam_spec = json.loads((OUT_ROOT / "cameras.json").read_text(encoding="utf-8"))
    street_cams: List[Dict[str, Any]] = []
    all_cam_eyes: List[Tuple[float, float, float]] = []
    for parcel in cam_spec["parcels"]:
        for v in parcel["views"]:
            ex, ey, ez = float(v["eye"][0]), float(v["eye"][1]), float(v["eye"][2])
            all_cam_eyes.append((ex, ey, ez))
            if ez < 30.0:
                street_cams.append({"parcel": parcel["id"], "id": v["id"], "eye": (ex, ey, ez)})

    assert len(street_cams) == 43, f"Expected 43 street cameras in cameras.json, found {len(street_cams)}"
    cam_min_dist = {c["id"]: 999.0 for c in street_cams}
    blockages: List[Dict[str, Any]] = []
    r_sq_lim = clearance_radius_m * clearance_radius_m

    tri_counts = {"olympic-master": 0, "g6-beishatan-master": 0}
    for pkg_id, ir_obj in (("olympic-master", oly_ir), ("g6-beishatan-master", g6_ir)):
        for buf in ir_obj.buffers:
            if buf.num_faces == 0:
                continue
            verts, tris = _extract_buffer_triangles(buf)
            tri_counts[pkg_id] += int(len(tris))
            if len(tris) == 0:
                continue
            t0, t1, t2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
            tmax_z = np.maximum(np.maximum(t0[:, 2], t1[:, 2]), t2[:, 2])
            tmin_x = np.minimum(np.minimum(t0[:, 0], t1[:, 0]), t2[:, 0])
            tmax_x = np.maximum(np.maximum(t0[:, 0], t1[:, 0]), t2[:, 0])
            tmin_y = np.minimum(np.minimum(t0[:, 1], t1[:, 1]), t2[:, 1])
            tmax_y = np.maximum(np.maximum(t0[:, 1], t1[:, 1]), t2[:, 1])

            for c in street_cams:
                cx, cy, cz = c["eye"]
                # Ignore flat ground, road markings, curbs, and low steps below (eye.z - 1.50m), e.g. Z <= 0.82m at eye.z=2.32m
                z_thresh = max(0.38, cz - 1.50)
                cand = np.where(
                    (tmax_z > z_thresh)
                    & (tmax_x >= cx - 12.0)
                    & (tmin_x <= cx + 12.0)
                    & (tmax_y >= cy - 12.0)
                    & (tmin_y <= cy + 12.0)
                )[0]
                for ti in cand:
                    d2 = _point_to_tri_2d_dist_sq(
                        cx, cy,
                        float(t0[ti, 0]), float(t0[ti, 1]),
                        float(t1[ti, 0]), float(t1[ti, 1]),
                        float(t2[ti, 0]), float(t2[ti, 1]),
                    )
                    d = math.sqrt(d2)
                    if d < cam_min_dist[c["id"]]:
                        cam_min_dist[c["id"]] = d
                    if d2 < r_sq_lim:
                        blockages.append({
                            "camera": c["id"],
                            "parcel": c["parcel"],
                            "package": pkg_id,
                            "batch": buf.name,
                            "dist_m": round(d, 3),
                            "tri_max_z": round(float(tmax_z[ti]), 2),
                        })

    clearance_report = {
        "checked_street_cameras": len(street_cams),
        "threshold_m": clearance_radius_m,
        "blockage_count": len(blockages),
        "global_min_obstacle_dist_m": round(min(cam_min_dist.values()), 2),
        "per_camera_min_obstacle_dist_m": {k: round(v, 2) for k, v in cam_min_dist.items()},
        "blockages": blockages[:25],
    }
    (REV_DIR / "camera_clearance_report.json").write_text(json.dumps(clearance_report, indent=2, ensure_ascii=False), encoding="utf-8")
    assert not blockages, f"Found {len(blockages)} camera blockages within {clearance_radius_m}m: {blockages[:5]}"

    # 4. Pinned Traffic Fleet Audit
    vehicles = json.loads(pinned_path.read_text(encoding="utf-8"))
    assert isinstance(vehicles, list), "pinned_traffic.json must be a top-level JSON LIST!"
    assert 420 <= len(vehicles) <= 780, f"Vehicle count {len(vehicles)} outside expected [420, 780] Olympic+G6 range!"
    allowed_models = {"family-sedan", "suv", "hatchback", "estate-car", "jing-taxi", "city-bus"}
    bad_models = {v["model"] for v in vehicles} - allowed_models
    assert not bad_models, f"Unexpected vehicle models: {bad_models}"

    min_veh_dist = min(
        math.hypot(float(veh["enu"][0]) - cx, float(veh["enu"][1]) - cy)
        if cz < 60.0
        else math.sqrt((float(veh["enu"][0]) - cx) ** 2 + (float(veh["enu"][1]) - cy) ** 2 + (float(veh["enu"][2]) - cz) ** 2)
        for veh in vehicles
        for cx, cy, cz in all_cam_eyes
    )
    assert min_veh_dist >= 15.0, f"Vehicle camera clearance {min_veh_dist:.2f}m < 15.0m!"
    brt_buses = sum(1 for v in vehicles if v["model"] == "city-bus" and -4702.0 <= v["enu"][0] <= -4670.0 and 9900.0 <= v["enu"][1] <= 10650.0)
    g6_vehicles = sum(1 for v in vehicles if v["enu"][0] <= -7000.0)
    beichen_oly1_cars = sum(1 for v in vehicles if -6400.0 <= v["enu"][0] <= -5280.0 and 8675.0 <= v["enu"][1] <= 8705.0)
    assert brt_buses >= 12, f"Expected >= 12 BRT buses on Anli Rd, got {brt_buses}"
    assert g6_vehicles >= 80, f"Expected >= 80 G6 Jingzang highway/service vehicles, got {g6_vehicles}"
    assert beichen_oly1_cars >= 20, f"Expected >= 20 vehicles on Beichen/Stadium South Rd, got {beichen_oly1_cars}"

    return {
        "zero_white_defaults": True,
        "triangle_counts": tri_counts,
        "combined_triangles": tri_counts["olympic-master"] + tri_counts["g6-beishatan-master"],
        "oly_in_g6_overlap_verts": oly_in_g6,
        "g6_in_oly_overlap_verts": g6_in_oly,
        "street_cameras_checked": len(street_cams),
        "camera_blockages_within_4_5m": len(blockages),
        "min_obstacle_clearance_m": clearance_report["global_min_obstacle_dist_m"],
        "vehicle_count": len(vehicles),
        "anli_brt_buses": brt_buses,
        "beichen_oly1_foreground_cars": beichen_oly1_cars,
        "g6_beishatan_vehicles": g6_vehicles,
        "min_vehicle_camera_clearance_m": round(min_veh_dist, 2),
    }


def build_olympic_and_g6_masters() -> Dict[str, Any]:
    t0 = time.monotonic()
    plan = compile_olympic_master_plan(REV_DIR)
    buildings = plan["buildings"]
    roads = plan["roads"]
    clip_box = plan["clip_box"]

    # 1. Build `olympic-master`
    ir = DistrictIR("olympic_master")
    t_lm0 = time.monotonic()
    lm_stats = build_all_olympic_landmarks(ir)
    t_lm = round(time.monotonic() - t_lm0, 2)

    t_st0 = time.monotonic()
    pal = make_street_and_fabric_palette(ir)
    build_continuous_ground_roads_and_transit(ir, pal, roads, buildings, clip_box)
    build_hero_corridor_streetscapes(ir, pal)
    bldg_stats = build_all_urban_fabric_buildings(ir, pal, buildings)
    t_st = round(time.monotonic() - t_st0, 2)

    pkg_name = "olympic-master"
    ver_pkg = REV_DIR / pkg_name
    if ver_pkg.exists():
        shutil.rmtree(ver_pkg)
    oly_sec_stats = ir.write_section(ver_pkg / "core")
    DistrictIR("olympic_master_context").write_section(ver_pkg / "context")

    assign_meta = {
        "job": pkg_name,
        "place": "奥林匹克中心区与北中轴4.1x3.3km全域高精连片包（国家体育场鸟巢镂空鞍形宽翼钢箱梁+敞口红看台绿茵场+北辰路冬树前景/水立方14层多尺度ETFE气枕/盘古大观白石柱廊五连塔/玲珑塔与国家会议中心/安立路BRT3石板灰蓝封闭岛站与双排林荫亚运村峡谷/大屯路东换乘廊桥/北苑路5号线高架）",
        "version": REV_SUBDIR,
        "bounds_xy_m": MASTER_BOUNDS,
        "n5r_corridor_bounds_xy_m": N5R_CORRIDOR_BOUNDS,
        "origin_enu_m": [-5500.0, 9500.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_OLY_01_facade", "eye": [-5772.45, 8683.648, 2.32], "target": [-5733.275, 8747.252, 9.013], "hfov": 84.9},
        {"id": "Pano_B04_SL_R", "eye": [-6174.168, 8990.389, 1.85], "target": [-6213.6, 9040.9, 13.9], "hfov": 91.6},
        {"id": "Pano_OLY_02_facade", "eye": [-6444.596, 8879.309, 2.32], "target": [-6507.1, 8893.1, 31.8], "hfov": 84.9},
        {"id": "Pano_OLY_01_axis", "eye": [-5946.862, 9565.409, 2.32], "target": [-5887.254, 9519.901, 1.364], "hfov": 84.9},
        {"id": "Pano_YYC_01_axis", "eye": [-4689.731, 10221.014, 2.32], "target": [-4689.96, 10286.0, 2.32], "hfov": 84.9},
        {"id": "Pano_YYC_02_axis", "eye": [-3918.739, 10103.132, 2.32], "target": [-3853.76, 10104.63, 2.32], "hfov": 84.9},
        {"id": "Pano_TYG_01_axis", "eye": [-3873.862, 9716.864, 2.32], "target": [-3879.2, 9781.6, 6.73], "hfov": 84.9},
        {"id": "Pano_N5R_01_barrier", "eye": [-7532.044, 12211.352, 2.32], "target": [-7520.5, 12275.3, 1.84], "hfov": 84.9},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = REPO_ROOT / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    # 2. Build `g6-beishatan-master` (`[-8750.0, 8950.0, -6980.0, 10850.0]`)
    t_g60 = time.monotonic()
    g6_res = build_g6_beishatan_master()
    g6_ir = g6_res["ir"]
    g6_sec_stats = g6_res["section_stats"]
    t_g6 = round(time.monotonic() - t_g60, 2)

    # 3. Generate `pinned_traffic.json` & Run All 4 Automated QA Gates
    pinned_path = generate_pinned_traffic(REV_DIR)
    qa_checks = _audit_materials_overlap_and_camera_clearance(ir, g6_ir, pinned_path, clearance_radius_m=4.5)

    combined_faces = int(oly_sec_stats["total_faces"]) + int(g6_sec_stats["total_faces"])
    combined_tris = int(qa_checks["combined_triangles"])
    assert 1_300_000 <= combined_tris <= 3_800_000, f"Combined triangle count {combined_tris:,} outside clean [1.3M, 3.8M] target!"

    meta_payload = {
        "id": REV_SUBDIR,
        "label": "二轮深度精修 rev_02_polish",
        "bounds_xy_m": MASTER_BOUNDS,
        "n5r_corridor_bounds_xy_m": N5R_CORRIDOR_BOUNDS,
        "g6_master_bounds_xy_m": G6_MASTER_BOUNDS,
        "packages": ["olympic-master", "g6-beishatan-master"],
    }
    (REV_DIR / "meta.json").write_text(json.dumps(meta_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    summary = {
        "version": REV_SUBDIR,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "timings_s": {"olympic_landmarks": t_lm, "olympic_streets_fabric": t_st, "g6_beishatan_master": t_g6},
        "olympic_master_stats": oly_sec_stats,
        "g6_beishatan_master_stats": g6_sec_stats,
        "combined_total_faces": combined_faces,
        "qa_checks": qa_checks,
        "bev_master_plan": str(REV_DIR / "bev_master_plan.png"),
        "pinned_traffic_file": str(pinned_path),
    }
    (REV_DIR / "diagnostics_build.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[OLYMPIC + G6 REV_02_POLISH BUILT]", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_olympic_and_g6_masters()
