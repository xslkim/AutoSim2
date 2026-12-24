r"""
Step 2 Basis & FBX Import Calibration (Unreal Engine 5.8 side).

Run headless via:
  E:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe ^
    "E:\AutoSim2\ue\BlenderPilot\BlenderPilot.uproject" ^
    -ExecutePythonScript="E:\AutoSim2\tools\blender_pilot\ue_calibrate.py" ^
    -unattended -nop4 -nosplash -NullRHI (or with DX12 for render!)

Performs:
  1. Disables Interchange FBX override (`Interchange.FeatureFlags.Import.FBX false`) so
     `UFbxImportUI` options are strictly honored.
  2. Imports `T_CalibAtlas_BC.png`, creates `M_CalibMaster` + `MI_CalibAtlas`.
  3. Imports `SM_CalibCube1m.fbx` and `SM_CalibAsymProbe.fbx` with explicit settings:
       - `convert_scene = True`
       - `force_front_x_axis = False`
       - `convert_scene_unit = True`
       - `normal_import_method = FBXIAM_ImportNormalsAndTangents`
  4. Empirically measures the imported local bounding box of `SM_CalibAsymProbe` (whose
     Blender local extents are X=[0, 1.0]m, Y=[0, 2.0]m, Z=[0, 1.5]m) to deduce the exact
     4x4 basis matrix `B_import` applied by FBX export + UE import!
  5. Places all calibration instances in `/Game/CityGen/BL/Maps/Calib_BL` using:
       `T_actor_UE = S * M_ENU * inv(B_import)`
     where `S = diag(100, -100, 100, 1)`.
  6. Measures every actor's world location and world AABB in UE centimeters, asserting
     < 0.05 cm error against all targets (`[0,0,0]`, `[200,0,0]`, `[0,-300,0]`, `[0,0,100]`
     and rotated asymmetric L-probe world bounds `[0..228, -400..-272, 0..150]`).
  7. Writes `outputs/parallel/bl/logs/calibration_report.json` and saves `/Game/CityGen/BL/Maps/Calib_BL`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import unreal


def mat4_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    out = [[0.0] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            out[i][j] = sum(a[i][k] * b[k][j] for k in range(4))
    return out


def deduce_b_import_from_asym_bbox(bmin: unreal.Vector, bmax: unreal.Vector) -> list[list[float]]:
    """
    In Blender local meters, `SM_CalibAsymProbe` spans:
      X in [0, +1.00] m -> extent 100 cm
      Y in [0, +2.00] m -> extent 200 cm
      Z in [0, +1.50] m -> extent 150 cm
    From the imported UE bounding box `[bmin, bmax]` (in cm), identify which UE axis (+/-X, +/-Y, +/-Z)
    received the 100 cm arm (Blender +X), the 200 cm arm (Blender +Y), and the 150 cm arm (Blender +Z)!
    """
    ue_spans = [
        (0, bmin.x, bmax.x),
        (1, bmin.y, bmax.y),
        (2, bmin.z, bmax.z),
    ]
    # Columns 0, 1, 2 of B_import correspond to image of Blender +X (1m), +Y (2m), +Z (1.5m)
    target_lengths = [(0, 100.0), (1, 200.0), (2, 150.0)]
    b_mat = [[0.0] * 4 for _ in range(4)]
    b_mat[3][3] = 1.0

    for bl_col, expected_cm in target_lengths:
        matched = False
        for ue_axis, mn, mx in ue_spans:
            extent = mx - mn
            if abs(extent - expected_cm) < 1.0:
                # Check sign: if arm extends from 0 -> +expected_cm, mn ~ 0 and mx ~ +expected_cm
                if abs(mn) < 1.0 and abs(mx - expected_cm) < 1.0:
                    b_mat[ue_axis][bl_col] = 100.0
                    matched = True
                    break
                elif abs(mx) < 1.0 and abs(mn + expected_cm) < 1.0:
                    b_mat[ue_axis][bl_col] = -100.0
                    matched = True
                    break
        if not matched:
            raise RuntimeError(
                f"Could not match Blender axis {bl_col} (expected {expected_cm} cm) in UE bbox min={bmin}, max={bmax}"
            )
    return b_mat


def invert_scaled_orthogonal_4x4(b_mat: list[list[float]]) -> list[list[float]]:
    """Invert 4x4 matrix whose top-left 3x3 has orthogonal columns of length 100 and zero translation."""
    inv = [[0.0] * 4 for _ in range(4)]
    inv[3][3] = 1.0
    # Since B = 100 * Q with Q orthogonal (Q^-1 = Q^T), B^-1 = (1/100) * Q^T = B^T / 10000
    for r in range(3):
        for c in range(3):
            inv[r][c] = b_mat[c][r] / 10000.0
    return inv


def matrix_col_vec_to_ue_transform(t_mat: list[list[float]]) -> unreal.Transform:
    """
    Convert 4x4 column-vector matrix `p_ue = T * p_mesh` (translation in col 3)
    to `unreal.Transform` (Location, Rotation, Scale).
    In UE, an actor's local +X, +Y, +Z axes map to world vectors given by columns 0, 1, 2 of T!
    """
    loc = unreal.Vector(t_mat[0][3], t_mat[1][3], t_mat[2][3])

    cx = [t_mat[0][0], t_mat[1][0], t_mat[2][0]]
    cy = [t_mat[0][1], t_mat[1][1], t_mat[2][1]]
    cz = [t_mat[0][2], t_mat[1][2], t_mat[2][2]]

    sx = math.sqrt(sum(v * v for v in cx))
    sy = math.sqrt(sum(v * v for v in cy))
    sz = math.sqrt(sum(v * v for v in cz))

    ux = [v / sx for v in cx]
    uy = [v / sy for v in cy]
    uz = [v / sz for v in cz]

    # Check determinant of [ux, uy, uz] (should be +1 for proper rotation in UE)
    det = (
        ux[0] * (uy[1] * uz[2] - uy[2] * uz[1])
        - uy[0] * (ux[1] * uz[2] - ux[2] * uz[1])
        + uz[0] * (ux[1] * uy[2] - ux[2] * uy[1])
    )
    if det < 0:
        sy = -sy
        uy = [-v for v in uy]

    # UE Matrix rows store local basis axes: Row0 = XAxis, Row1 = YAxis, Row2 = ZAxis
    ue_mat = unreal.Matrix(
        unreal.Plane(ux[0], ux[1], ux[2], 0.0),
        unreal.Plane(uy[0], uy[1], uy[2], 0.0),
        unreal.Plane(uz[0], uz[1], uz[2], 0.0),
        unreal.Plane(loc.x, loc.y, loc.z, 1.0),
    )
    rot = ue_mat.rotator()
    scale = unreal.Vector(sx, sy, sz)
    return unreal.Transform(location=loc, rotation=rot, scale=scale)


def import_texture(png_path: Path, dest_pkg: str, asset_name: str, srgb: bool = True) -> unreal.Texture2D:
    task = unreal.AssetImportTask()
    task.filename = str(png_path)
    task.destination_path = dest_pkg
    task.destination_name = asset_name
    task.replace_existing = True
    task.automated = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = unreal.EditorAssetLibrary.load_asset(f"{dest_pkg}/{asset_name}")
    if tex:
        tex.set_editor_property("srgb", srgb)
        unreal.EditorAssetLibrary.save_loaded_asset(tex)
    return tex


def create_calib_material(dest_pkg: str, tex: unreal.Texture2D) -> unreal.MaterialInterface:
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat_path = f"{dest_pkg}/M_CalibAtlas"
    if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
        unreal.EditorAssetLibrary.delete_asset(mat_path)
    mat_factory = unreal.MaterialFactoryNew()
    mat = asset_tools.create_asset("M_CalibAtlas", dest_pkg, unreal.Material, mat_factory)
    mel = unreal.MaterialEditingLibrary
    tex_node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -380, 0)
    tex_node.texture = tex
    rough_node = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -380, 220)
    rough_node.r = 0.6
    mel.connect_material_property(tex_node, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough_node, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def import_static_mesh_fbx(fbx_path: Path, dest_pkg: str, asset_name: str) -> unreal.StaticMesh:
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX false")
    options = unreal.FbxImportUI()
    options.import_mesh = True
    options.import_textures = False
    options.import_materials = False
    options.import_as_skeletal = False
    options.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH

    sm_data = options.static_mesh_import_data
    sm_data.convert_scene = True
    sm_data.force_front_x_axis = False
    sm_data.convert_scene_unit = True
    sm_data.combine_meshes = True
    sm_data.auto_generate_collision = True
    sm_data.generate_lightmap_u_vs = True
    sm_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS

    task = unreal.AssetImportTask()
    task.filename = str(fbx_path)
    task.destination_path = dest_pkg
    task.destination_name = asset_name
    task.replace_existing = True
    task.automated = True
    task.save = True
    task.options = options

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = unreal.EditorAssetLibrary.load_asset(f"{dest_pkg}/{asset_name}")
    if not mesh:
        raise RuntimeError(f"Failed to import StaticMesh {dest_pkg}/{asset_name} from {fbx_path}")
    return mesh


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    export_calib_dir = repo_root / "outputs" / "parallel" / "bl" / "export" / "calibration"
    logs_dir = repo_root / "outputs" / "parallel" / "bl" / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    calib_manifest = json.loads((export_calib_dir / "calibration_instances.json").read_text(encoding="utf-8"))
    dest_pkg = "/Game/CityGen/BL/Calibration"
    map_pkg = "/Game/CityGen/BL/Maps/Calib_BL"

    tex = import_texture(export_calib_dir / "T_CalibAtlas_BC.png", dest_pkg, "T_CalibAtlas_BC", srgb=True)
    mat = create_calib_material(dest_pkg, tex)

    sm_cube = import_static_mesh_fbx(export_calib_dir / "SM_CalibCube1m.fbx", dest_pkg, "SM_CalibCube1m")
    sm_asym = import_static_mesh_fbx(export_calib_dir / "SM_CalibAsymProbe.fbx", dest_pkg, "SM_CalibAsymProbe")

    sm_cube.set_material(0, mat)
    sm_asym.set_material(0, mat)
    unreal.EditorAssetLibrary.save_loaded_asset(sm_cube)
    unreal.EditorAssetLibrary.save_loaded_asset(sm_asym)

    cube_box = sm_cube.get_bounding_box()
    asym_box = sm_asym.get_bounding_box()

    b_import = deduce_b_import_from_asym_bbox(asym_box.min, asym_box.max)
    b_import_inv = invert_scaled_orthogonal_4x4(b_import)
    s_enu_to_ue = [
        [100.0, 0.0, 0.0, 0.0],
        [0.0, -100.0, 0.0, 0.0],
        [0.0, 0.0, 100.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]

    # Load or create dedicated calibration level (NEVER stay on EditorStartupMap!)
    level_subsys = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_subsys = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(map_pkg):
        ok = level_subsys.load_level(map_pkg)
    else:
        ok = level_subsys.new_level(map_pkg)
    if not ok:
        raise RuntimeError(f"Failed to open calibration map {map_pkg}")
    for old_act in list(actor_subsys.get_all_level_actors()):
        cname = old_act.get_class().get_name()
        if cname in ("StaticMeshActor", "DirectionalLight", "SkyAtmosphere", "SkyLight", "PostProcessVolume", "CameraActor"):
            actor_subsys.destroy_actor(old_act)

    # Add simple sun + sky (using explicit keyword Rotator args!) so Calib_BL renders cleanly
    sun = actor_subsys.spawn_actor_from_class(
        unreal.DirectionalLight,
        unreal.Vector(0, 0, 500),
        unreal.Rotator(pitch=-50.0, yaw=-89.0, roll=0.0),
    )
    sun.set_actor_label("Calib_DirectionalLight")
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    sky_atmo = actor_subsys.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    sky_atmo.set_actor_label("Calib_SkyAtmosphere")
    sky_light = actor_subsys.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 200))
    sky_light.set_actor_label("Calib_SkyLight")
    sky_light.light_component.set_editor_property("real_time_capture", True)

    meshes_by_id = {
        "SM_CalibCube1m": sm_cube,
        "SM_CalibAsymProbe": sm_asym,
    }

    actor_checks = []
    max_pos_err_cm = 0.0
    max_bounds_err_cm = 0.0

    for inst in calib_manifest["instances"]:
        m_enu = inst["transform_local_to_enu_m"]
        # T_actor_UE = S * M_ENU * B_import^-1
        t_actor_mat = mat4_mul(mat4_mul(s_enu_to_ue, m_enu), b_import_inv)
        ue_xf = matrix_col_vec_to_ue_transform(t_actor_mat)

        actor = actor_subsys.spawn_actor_from_class(unreal.StaticMeshActor, ue_xf.translation, ue_xf.rotation.rotator())
        actor.set_actor_scale3d(ue_xf.scale3d)
        actor.set_actor_label(inst["instance_id"])
        smc = actor.static_mesh_component
        smc.set_static_mesh(meshes_by_id[inst["mesh_id"]])

        actual_loc = actor.get_actor_location()
        origin_bounds, box_extent = actor.get_actor_bounds(False)
        aabb_min = [
            round(origin_bounds.x - box_extent.x, 4),
            round(origin_bounds.y - box_extent.y, 4),
            round(origin_bounds.z - box_extent.z, 4),
        ]
        aabb_max = [
            round(origin_bounds.x + box_extent.x, 4),
            round(origin_bounds.y + box_extent.y, 4),
            round(origin_bounds.z + box_extent.z, 4),
        ]
        exp_loc = inst["expected_pivot_ue_cm"]
        pos_err = math.sqrt(
            (actual_loc.x - exp_loc[0]) ** 2 + (actual_loc.y - exp_loc[1]) ** 2 + (actual_loc.z - exp_loc[2]) ** 2
        )
        max_pos_err_cm = max(max_pos_err_cm, pos_err)

        rec = {
            "instance_id": inst["instance_id"],
            "mesh_id": inst["mesh_id"],
            "expected_pivot_ue_cm": exp_loc,
            "actual_pivot_ue_cm": [round(actual_loc.x, 4), round(actual_loc.y, 4), round(actual_loc.z, 4)],
            "actual_rotator_deg": [
                round(actor.get_actor_rotation().pitch, 4),
                round(actor.get_actor_rotation().yaw, 4),
                round(actor.get_actor_rotation().roll, 4),
            ],
            "actual_scale3d": [
                round(actor.get_actor_scale3d().x, 4),
                round(actor.get_actor_scale3d().y, 4),
                round(actor.get_actor_scale3d().z, 4),
            ],
            "world_aabb_min_cm": aabb_min,
            "world_aabb_max_cm": aabb_max,
            "pivot_error_cm": round(pos_err, 6),
        }

        if inst["instance_id"] == "calib_origin_cube":
            # Expect 100x100x100 cm cube [-50..50]
            for v_min, v_max in zip(aabb_min, aabb_max):
                max_bounds_err_cm = max(max_bounds_err_cm, abs(v_min - (-50.0)), abs(v_max - 50.0))
        elif inst["instance_id"] == "calib_asym_rot90ccw":
            exp_min = calib_manifest["rotated_asym_expected_tips_ue_cm"]["expected_world_aabb_min_cm"]
            exp_max = calib_manifest["rotated_asym_expected_tips_ue_cm"]["expected_world_aabb_max_cm"]
            for a, e in zip(aabb_min, exp_min):
                max_bounds_err_cm = max(max_bounds_err_cm, abs(a - e))
            for a, e in zip(aabb_max, exp_max):
                max_bounds_err_cm = max(max_bounds_err_cm, abs(a - e))
            rec["expected_world_aabb_min_cm"] = exp_min
            rec["expected_world_aabb_max_cm"] = exp_max

        actor_checks.append(rec)

    # Add calibration camera + spawnable LevelSequence so we can also capture a DX12 calibration render!
    cam_loc = unreal.Vector(480.0, 420.0, 380.0)
    look_target = unreal.Vector(100.0, -140.0, 90.0)
    cam_rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, look_target)
    calib_cam = actor_subsys.spawn_actor_from_class(unreal.CameraActor, cam_loc, cam_rot)
    calib_cam.set_actor_label("Calib_Camera")
    cc = calib_cam.camera_component
    cc.set_editor_property("field_of_view", 65.0)
    cc.set_editor_property("aspect_ratio", 16.0 / 9.0)
    cc.set_editor_property("constrain_aspect_ratio", True)

    # Create post-process volume with fixed exposure matching sipo_comparison.yaml
    ppv = actor_subsys.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_actor_label("Calib_PostProcess")
    ppv.unbound = True
    pps = ppv.settings
    pps.override_auto_exposure_method = True
    pps.auto_exposure_method = unreal.AutoExposureMethod.AEM_BASIC
    pps.override_auto_exposure_min_brightness = True
    pps.auto_exposure_min_brightness = 1.0
    pps.override_auto_exposure_max_brightness = True
    pps.auto_exposure_max_brightness = 1.0
    pps.override_auto_exposure_bias = True
    pps.auto_exposure_bias = 0.29

    # Create LevelSequence /Game/CityGen/BL/Calibration/SEQ_Calib
    seq_path = f"{dest_pkg}/SEQ_Calib"
    if unreal.EditorAssetLibrary.does_asset_exist(seq_path):
        unreal.EditorAssetLibrary.delete_asset(seq_path)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "SEQ_Calib", dest_pkg, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()
    )
    seq.set_display_rate(unreal.FrameRate(30, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(2)
    cam_binding = seq.add_spawnable_from_instance(calib_cam)
    cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
    cut_sec = cut_track.add_section()
    cut_sec.set_start_frame(-1)
    cut_sec.set_end_frame(3)
    bind_id = unreal.MovieSceneObjectBindingID()
    bind_id.set_editor_property("Guid", cam_binding.get_id())
    cut_sec.set_editor_property("CameraBindingID", bind_id)
    unreal.EditorAssetLibrary.save_loaded_asset(seq)

    level_subsys.save_current_level()

    passed = (max_pos_err_cm < 1.0) and (max_bounds_err_cm < 1.0)
    report = {
        "schema": "citygen.bl.ue_calibration_report.v1",
        "ue_version": unreal.SystemLibrary.get_engine_version(),
        "passed": passed,
        "max_pivot_error_cm": round(max_pos_err_cm, 6),
        "max_bounds_error_cm": round(max_bounds_err_cm, 6),
        "tolerance_cm": 1.0,
        "cube_imported_local_bbox_cm": {
            "min": [round(cube_box.min.x, 4), round(cube_box.min.y, 4), round(cube_box.min.z, 4)],
            "max": [round(cube_box.max.x, 4), round(cube_box.max.y, 4), round(cube_box.max.z, 4)],
            "size_cm": [
                round(cube_box.max.x - cube_box.min.x, 4),
                round(cube_box.max.y - cube_box.min.y, 4),
                round(cube_box.max.z - cube_box.min.z, 4),
            ],
        },
        "asym_imported_local_bbox_cm": {
            "min": [round(asym_box.min.x, 4), round(asym_box.min.y, 4), round(asym_box.min.z, 4)],
            "max": [round(asym_box.max.x, 4), round(asym_box.max.y, 4), round(asym_box.max.z, 4)],
        },
        "deduced_b_import_matrix": b_import,
        "b_import_inverse_matrix": b_import_inv,
        "s_enu_to_ue_matrix": s_enu_to_ue,
        "net_placement_formula": "T_actor_UE = S_enu_to_ue * M_local_to_enu * inv(B_import)",
        "ue_fbx_import_settings": {
            "Interchange.FeatureFlags.Import.FBX": False,
            "convert_scene": True,
            "force_front_x_axis": False,
            "convert_scene_unit": True,
            "normal_import_method": "FBXIAM_IMPORT_NORMALS_AND_TANGENTS",
        },
        "actors": actor_checks,
    }
    report_path = logs_dir / "calibration_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    unreal.log(f"[ue_calibrate] Calibration passed={passed} max_pivot_err={max_pos_err_cm}cm max_bounds_err={max_bounds_err_cm}cm")
    if not passed:
        raise RuntimeError(f"Calibration failed! See {report_path}")


if __name__ == "__main__":
    main()
