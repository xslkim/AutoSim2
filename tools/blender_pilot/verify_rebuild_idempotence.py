#!/usr/bin/env python3
r"""
Verify Consecutive Rebuild Idempotence & Non-Destructive UE Layer Update (`技术可重建`).

Checks:
  1. Two consecutive runs of `build_sipo_district.py` produce identical stable `instance_id` sets,
     identical mesh counts, and identical 4x4 `transform_local_to_enu_m` matrices (`max_matrix_diff == 0.0`).
  2. Consecutive run of `ue_import_and_assemble.py` on existing `/Game/CityGen/BL/Maps/Sipo_BL`
     preserves `ManualLayer_VerifyMarker` (`manual_layer_status == 'preserved_across_rebuild'`,
     `manual_test_marker_count == 1`) with `duplicate_generated_ids == 0`.
  3. Writes `outputs/parallel/bl/logs/rebuild_consistency_report.json`.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    logs_dir = repo_root / "outputs" / "parallel" / "bl" / "logs"
    export_dir = repo_root / "outputs" / "parallel" / "bl" / "export"

    snap1_path = logs_dir / "instances_snapshot_run1.json"
    snap2_path = export_dir / "instances.json"
    ue_rep_path = logs_dir / "ue_assembly_report.json"

    if not snap1_path.exists() or not snap2_path.exists():
        raise FileNotFoundError("Both instances_snapshot_run1.json and export/instances.json are required.")

    b1 = snap1_path.read_bytes()
    b2 = snap2_path.read_bytes()
    j1 = json.loads(b1.decode("utf-8"))
    j2 = json.loads(b2.decode("utf-8"))

    ids1 = [x["instance_id"] for x in j1["instances"]]
    ids2 = [x["instance_id"] for x in j2["instances"]]
    same_ids = ids1 == ids2

    max_mat_diff = 0.0
    if same_ids:
        for x1, x2 in zip(j1["instances"], j2["instances"]):
            m1 = x1["transform_local_to_enu_m"]
            m2 = x2["transform_local_to_enu_m"]
            for r in range(4):
                for c in range(4):
                    max_mat_diff = max(max_mat_diff, abs(float(m1[r][c]) - float(m2[r][c])))

    ue_rep = json.loads(ue_rep_path.read_text(encoding="utf-8")) if ue_rep_path.exists() else {}
    ue_manual_ok = (
        ue_rep.get("manual_layer_status") == "preserved_across_rebuild"
        and ue_rep.get("manual_test_marker_count") == 1
        and ue_rep.get("duplicate_generated_ids") == 0
    )

    identical = (sha256_bytes(b1) == sha256_bytes(b2)) and same_ids and (max_mat_diff == 0.0)
    report = {
        "schema": "citygen.bl.rebuild_consistency_report.v1",
        "run1_instances_sha256": sha256_bytes(b1),
        "run2_instances_sha256": sha256_bytes(b2),
        "identical_instances_json": identical,
        "same_stable_id_sequence": same_ids,
        "num_instances_run1": len(ids1),
        "num_instances_run2": len(ids2),
        "max_transform_matrix_abs_diff_m": max_mat_diff,
        "ue_manual_layer_preserved": ue_manual_ok,
        "ue_manual_layer_status": ue_rep.get("manual_layer_status", "unknown"),
        "ue_manual_test_marker_count": ue_rep.get("manual_test_marker_count", 0),
        "ue_duplicate_generated_ids": ue_rep.get("duplicate_generated_ids", -1),
        "ue_deleted_previous_generated_actors": ue_rep.get("deleted_previous_generated_actors", 0),
    }
    out_file = logs_dir / "rebuild_consistency_report.json"
    out_file.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"[verify_rebuild_idempotence] identical_json={identical} max_diff={max_mat_diff} ue_manual_ok={ue_manual_ok}")
    if not (identical and ue_manual_ok):
        raise RuntimeError(f"Rebuild consistency check failed: {json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
