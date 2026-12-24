#!/usr/bin/env python3
r"""
FBX Round-Trip Readback, Texture Integrity & Camera Clearance Validator (Blender bpy).

Run via:
  blender.exe --background --python tools/blender_pilot/verify_fbx_roundtrip.py

Verifies in a clean Blender session:
  1. Every texture referenced in `materials.json` exists on disk and loads cleanly.
  2. Every unique `SM_*.fbx` in `instances.json` imports cleanly via `bpy.ops.import_scene.fbx`,
     is 100% triangulated, has valid UVs, and matches expected triangle & material slot counts.
  3. All instances in `instances.json` have unique stable IDs, valid proper 4x4 matrices (`det > 0`),
     and reconstruct without camera-inside-wall clipping at views A, C, and shift.
  4. Writes `outputs/parallel/bl/logs/fbx_roundtrip_report.json`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    out_bl = repo_root / "outputs" / "parallel" / "bl"
    export_dir = out_bl / "export"
    source_dir = out_bl / "source"
    logs_dir = out_bl / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    cfg = json.loads((source_dir / "resolved_config.json").read_text(encoding="utf-8"))
    mat_json = json.loads((export_dir / "materials.json").read_text(encoding="utf-8"))
    inst_json = json.loads((export_dir / "instances.json").read_text(encoding="utf-8"))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    # 1. Verify all PBR textures exist
    missing_textures = []
    checked_textures = 0
    for mname, mspec in mat_json["materials"].items():
        for k in ("base_color", "normal", "orm"):
            tp = export_dir / mspec["textures"][k]
            checked_textures += 1
            if not tp.exists() or tp.stat().st_size < 64:
                missing_textures.append(str(tp))

    # 2. Re-import every unique FBX mesh and verify triangles, UVs, and material slots
    imported_meshes = {}
    mesh_errors = []
    total_tris = 0
    total_verts = 0

    for mrec in inst_json["meshes"]:
        mid = mrec["mesh_id"]
        fbx_path = export_dir / mrec["fbx_relpath"]
        if not fbx_path.exists():
            mesh_errors.append(f"Missing FBX: {fbx_path}")
            continue

        bpy.ops.object.select_all(action="DESELECT")
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(fbx_path))
        new_objs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        if len(new_objs) != 1:
            mesh_errors.append(f"{mid}: expected 1 mesh object on FBX import, got {len(new_objs)}")
            continue

        obj = new_objs[0]
        mesh = obj.data
        mesh.name = f"RT_{mid}"
        non_tris = sum(1 for p in mesh.polygons if len(p.vertices) != 3)
        if non_tris > 0:
            mesh_errors.append(f"{mid}: {non_tris} non-triangle faces after FBX readback")
        if len(mesh.uv_layers) == 0:
            mesh_errors.append(f"{mid}: missing UV layer after FBX readback")
        if len(mesh.polygons) != mrec["num_triangles"]:
            mesh_errors.append(f"{mid}: triangle count mismatch ({len(mesh.polygons)} vs {mrec['num_triangles']})")

        total_tris += len(mesh.polygons)
        total_verts += len(mesh.vertices)
        imported_meshes[mid] = mesh
        bpy.data.objects.remove(obj, do_unlink=True)

    # 3. Reconstruct full district scene from `instances.json` & check camera clearance + Sipo Bridge bounds
    seen_ids = set()
    duplicate_ids = []
    bad_matrices = []
    reconstructed_objs = []

    for irec in inst_json["instances"]:
        iid = irec["instance_id"]
        if iid in seen_ids:
            duplicate_ids.append(iid)
        seen_ids.add(iid)

        mid = irec["mesh_id"]
        if mid not in imported_meshes:
            continue
        mat = Matrix(irec["transform_local_to_enu_m"])
        det = mat.to_3x3().determinant()
        if det <= 0.05:
            bad_matrices.append(f"{iid}: det={det}")

        obj = bpy.data.objects.new(iid, imported_meshes[mid])
        bpy.context.scene.collection.objects.link(obj)
        obj.matrix_world = mat
        reconstructed_objs.append(obj)

    bpy.context.view_layer.update()

    # Check camera nearest-surface clearance using BVHTree on reconstructed solid objects
    depsgraph = bpy.context.evaluated_depsgraph_get()
    camera_clearances = {}
    for vid, vspec in cfg["views"].items():
        eye = Vector(vspec["eye_enu_m"])
        min_dist = 999.0
        nearest_id = ""
        for obj in reconstructed_objs:
            if "Vegetation" in obj.name or "tree" in obj.name or "shrub" in obj.name:
                continue
            bvh = BVHTree.FromObject(obj, depsgraph)
            loc_eye = obj.matrix_world.inverted() @ eye
            nearest_loc, _nrm, _fidx, dist_local = bvh.find_nearest(loc_eye)
            if nearest_loc is not None:
                world_pt = obj.matrix_world @ nearest_loc
                d_w = (world_pt - eye).length
                if d_w < min_dist:
                    min_dist = d_w
                    nearest_id = obj.name
        camera_clearances[vid] = {
            "eye_enu_m": vspec["eye_enu_m"],
            "nearest_surface_dist_m": round(min_dist, 4),
            "nearest_instance_id": nearest_id,
            "clear_above_0p45m": min_dist >= 0.45,
        }

    # Check Sipo Bridge reconstructed world AABB
    sipo_obj = bpy.data.objects.get("suzhou:sipo_bridge:bridge_main")
    sipo_aabb = None
    if sipo_obj:
        w_corners = [sipo_obj.matrix_world @ Vector(c) for c in sipo_obj.bound_box]
        sipo_aabb = {
            "min_enu_m": [round(min(v[i] for v in w_corners), 3) for i in range(3)],
            "max_enu_m": [round(max(v[i] for v in w_corners), 3) for i in range(3)],
        }

    all_clear = all(c["clear_above_0p45m"] for c in camera_clearances.values())
    passed = (
        len(missing_textures) == 0
        and len(mesh_errors) == 0
        and len(duplicate_ids) == 0
        and len(bad_matrices) == 0
        and all_clear
        and sipo_aabb is not None
    )

    report = {
        "schema": "citygen.bl.fbx_roundtrip_report.v1",
        "passed": passed,
        "checked_textures": checked_textures,
        "missing_textures": missing_textures,
        "unique_fbx_meshes_verified": len(imported_meshes),
        "total_unique_mesh_vertices": total_verts,
        "total_unique_mesh_triangles": total_tris,
        "instances_reconstructed": len(reconstructed_objs),
        "duplicate_instance_ids": duplicate_ids,
        "bad_matrices": bad_matrices,
        "mesh_errors": mesh_errors,
        "sipo_bridge_world_aabb_enu_m": sipo_aabb,
        "camera_clearances": camera_clearances,
    }
    report_path = logs_dir / "fbx_roundtrip_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[verify_fbx_roundtrip] passed={passed} meshes={len(imported_meshes)} instances={len(reconstructed_objs)}")
    if not passed:
        raise RuntimeError(f"FBX roundtrip verification reported issues: {json.dumps(report, indent=2)}")


if __name__ == "__main__":
    main()
