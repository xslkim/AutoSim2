"""UE 5.9 Embedded Python Driver for SCENE_AGENT_API.md Kinematic NPCs & 1080p Video Capture.

Executed inside `UnrealEditor-Cmd.exe` with `AS2_KINEMATIC_SIM` pointing to `kinematic_sim.json`.

Strictly implements SCENE_AGENT_API.md Section 3 & Section 5:
  - Imports compliant LOD0/1/2 GLBs into `/Game/CityGen/TrafficLib/<asset_id>_L<lod>/`
    with Nanite disabled on dynamic vehicle/pedestrian meshes (preserving material/pose swap).
  - Case A (split-wheel vehicles & 18m articulated BRT bus):
      * Spawns `AS2P00` body + attaches `AS2WFL/WFR/WML/WMR/WRL/WRR` at `(x*100, y*100, r*100)`
      * For `cn_bus_18m_brt`, attaches `AS2P01` (rear) & `AS2P02` (bellow) at `(pivot_x_m*100, 0, 0)`,
        attaches `AS2WRL/WRR` to `AS2P01` at `((wx - pivot_x_m)*100, wy*100, wr*100)`,
        and rotates `AS2P01` by `hinge_deg` and `AS2P02` by `0.5 * hinge_deg`!
      * Applies Beijing paint colors (`Paint`), translucent glass (`Pane`), and dynamic brake lights (`Stop`)!
  - Case B (unified textured GLB meshes: delivery e-bike, express tricycle, EV taxi EU5,
    police SUV, sanitation sprinkler, light box truck, shared bicycle):
      * Preserves native baked PBR textures & drives full kinematic pose + two-wheeler lean roll!
  - Case C (pose-sequence pedestrians `poses > 3`: Chen, Lin, dog_walker, hiker, road_worker):
      * Displays ONLY the single active frame mesh `AS2P%02d` (zero ghosting!) switched each frame!
  - Saves updated `.umap` level + `/Game/CityGen/Sequences/SEQ_KinematicTraffic` LevelSequence,
    then captures all 192 frames @ 1920x1080 (24 FPS = 8.0s) for FFmpeg MP4 encoding!
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import time
import traceback

import unreal as u

SIM_PATH = Path(os.environ["AS2_KINEMATIC_SIM"])
SIM = json.loads(SIM_PATH.read_bytes())
FRAMES_DIR = SIM_PATH.parent / "frames"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = SIM_PATH.parent / "ue_video_render.log"

actor_sys = u.get_editor_subsystem(u.EditorActorSubsystem)
level_sys = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor_sys = u.get_editor_subsystem(u.UnrealEditorSubsystem)
sms_sys = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
asset_lib = u.EditorAssetLibrary
asset_tools = u.AssetToolsHelpers.get_asset_tools()
mel = u.MaterialEditingLibrary

TRAFFIC_LIB_ROOT = "/Game/CityGen/TrafficLib"
MASTER_DIR = "/Game/CityGen/MasterMaterials"
POOL_DIR = "/Game/CityGen/Materials/Pool"
SEQ_DIR = "/Game/CityGen/Sequences"
KIN_TAG = "AS2_KINEMATIC_NPC"
# Meshy unified GLB models exported facing -X after blender_lod normalization; flip 180 deg to align +X forward.
MESHY_FLIP_180 = {
    "cn_beijing_ev_taxi_eu5",
    "cn_sanitation_sprinkler",
    "cn_police_patrol_suv",
    "cn_delivery_ebike",
    "cn_express_tricycle",
    "cn_shared_bicycle",
}


def log(msg: str) -> None:
    u.log("[AS2_KIN_VIDEO] " + str(msg))
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")


def srgb_to_linear(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear(h: str) -> u.LinearColor:
    h = h.strip().lstrip("#")
    return u.LinearColor(*[srgb_to_linear(int(h[i : i + 2], 16) / 255.0) for i in (0, 2, 4)], 1.0)


def ensure_kinematic_materials() -> dict:
    """Load existing project MasterMaterials (M_AS2_Opaque, M_AS2_Emissive, M_AS2_ArchGlass)."""
    return {
        "opaque": u.load_asset(f"{MASTER_DIR}/M_AS2_Opaque"),
        "emissive": u.load_asset(f"{MASTER_DIR}/M_AS2_Emissive"),
        "glass": u.load_asset(f"{MASTER_DIR}/M_AS2_ArchGlass"),
    }


def import_traffic_lib_models(agents: list) -> dict:
    """Import needed compliant `assets/traffic_library` GLB LODs into /Game/CityGen/TrafficLib/."""
    needed = {}
    for a in agents:
        key = f"{a['asset_id']}_L{a['lod_level']}"
        if key not in needed:
            needed[key] = a["glb_path"]

    catalog = {}
    to_import = []
    for key, glb_path in sorted(needed.items()):
        dst = f"{TRAFFIC_LIB_ROOT}/{key}"
        if not asset_lib.does_directory_exist(dst) or not any(
            isinstance(u.load_asset(p), u.StaticMesh) for p in asset_lib.list_assets(dst, recursive=True)
        ):
            t = u.AssetImportTask()
            t.filename = glb_path
            t.destination_path = dst
            t.automated = True
            t.replace_existing = False
            t.save = True
            to_import.append(t)

    if to_import:
        log(f"Importing {len(to_import)} compliant TrafficLibrary GLB LOD assets...")
        for i in range(0, len(to_import), 12):
            asset_tools.import_asset_tasks(to_import[i : i + 12])
            u.SystemLibrary.collect_garbage()

    for key in sorted(needed):
        dst = f"{TRAFFIC_LIB_ROOT}/{key}"
        parts = {}
        fallback_meshes = []
        for p in asset_lib.list_assets(dst, recursive=True):
            obj = u.load_asset(p)
            if not isinstance(obj, u.StaticMesh):
                continue
            ns = sms_sys.get_nanite_settings(obj)
            if ns.enabled:
                ns.enabled = False
                sms_sys.set_nanite_settings(obj, ns, apply_changes=True)
                asset_lib.save_asset(p, only_if_is_dirty=False)
            slots = [str(sm.material_slot_name) for sm in obj.static_materials]
            m = re.search(r"AS2(P[0-9]+|W[FMR][LR]?)", obj.get_name())
            if m:
                parts[m.group(1)] = {"mesh": obj, "slots": slots}
            else:
                fallback_meshes.append({"mesh": obj, "slots": slots})
        if not parts and fallback_meshes:
            # Case B: Unified static mesh (`Mesh_0`)
            parts["P00"] = fallback_meshes[0]
        if parts:
            catalog[key] = parts
        else:
            log(f"WARNING: No StaticMesh found in {dst}")

    if hasattr(u, "AssetCompilingManager"):
        u.AssetCompilingManager.get().finish_all_compilation()
    return catalog


def style_vehicle_component(comp: u.StaticMeshComponent, slots: list, agent: dict, masters: dict) -> list:
    """Apply paint color, Beijing taxi belt, glass transparency, and dynamic brake-lamp MIDs."""
    brake_mids = []
    if not masters.get("opaque"):
        return brake_mids
    paint_hex = agent.get("paint_hex")
    is_taxi = agent.get("subcategory") == "taxi"

    for idx, sname in enumerate(slots):
        if sname in ("Paint", "paint", "paint_body") and paint_hex:
            mid = comp.create_dynamic_material_instance(idx, masters["opaque"])
            mid.set_vector_parameter_value("BaseColor", hex_to_linear(paint_hex))
            mid.set_scalar_parameter_value("Metallic", 0.34)
            mid.set_scalar_parameter_value("Roughness", 0.24)
        elif sname == "Belt" and is_taxi:
            mid = comp.create_dynamic_material_instance(idx, masters["opaque"])
            mid.set_vector_parameter_value("BaseColor", hex_to_linear("edb331"))
            mid.set_scalar_parameter_value("Metallic", 0.25)
            mid.set_scalar_parameter_value("Roughness", 0.26)
        elif sname in ("Pane", "glass") and masters.get("glass"):
            mid = comp.create_dynamic_material_instance(idx, masters["glass"])
            mid.set_vector_parameter_value("BaseColor", hex_to_linear("20313f"))
            mid.set_scalar_parameter_value("Roughness", 0.09)
            mid.set_scalar_parameter_value("Metallic", 0.10)
            mid.set_scalar_parameter_value("BaseOpacity", 0.48)
            mid.set_scalar_parameter_value("EdgeOpacity", 0.88)
        elif sname in ("Stop", "lamp_red_body", "lamp_red_inner_body", "light_rear", "light_rear_body") and masters.get("emissive"):
            mid = comp.create_dynamic_material_instance(idx, masters["emissive"])
            mid.set_vector_parameter_value("BaseColor", hex_to_linear("801218"))
            mid.set_vector_parameter_value("EmissiveColor", hex_to_linear("ff1a10"))
            mid.set_scalar_parameter_value("EmissiveStrength", 0.05)
            mid.set_scalar_parameter_value("Roughness", 0.18)
            brake_mids.append(mid)
    return brake_mids


def spawn_kinematic_npcs(catalog: dict, origin: list, masters: dict) -> list:
    """Spawn all kinematic NPCs with exact wheel/articulation/pose assembly per SCENE_AGENT_API.md."""
    rule = u.AttachmentRule.KEEP_RELATIVE
    spawned = []

    for a in SIM["agents"]:
        key = f"{a['asset_id']}_L{a['lod_level']}"
        parts = catalog.get(key)
        if not parts or "P00" not in parts:
            continue

        f0 = a["frames"][0]
        x0 = (f0[0] - origin[0]) * 100.0
        y0 = -(f0[1] - origin[1]) * 100.0
        z0 = (f0[2] - origin[2]) * 100.0
        flip = a["asset_id"] in MESHY_FLIP_180
        yaw0 = -float(f0[3]) + (180.0 if flip else 0.0)
        roll0 = -float(f0[4]) if flip else float(f0[4])

        init_pose = f"P{int(f0[8]):02d}"
        if init_pose not in parts:
            init_pose = "P00"

        body = actor_sys.spawn_actor_from_class(
            u.StaticMeshActor,
            u.Vector(x0, y0, z0),
            u.Rotator(pitch=0.0, yaw=yaw0, roll=roll0),
        )
        body.set_actor_label(a["id"])
        body.set_folder_path("06_Traffic_Kinematic_API")
        body.tags = [KIN_TAG, "AS2_MANAGED"]
        bc = body.static_mesh_component
        bc.set_mobility(u.ComponentMobility.MOVABLE)
        bc.set_static_mesh(parts[init_pose]["mesh"])
        body.set_actor_enable_collision(False)

        brake_mids = []
        # Preserve native GLB textured materials on Case-B unified assets (`Material_0`), style Case-A vehicles
        if a["wheels"]:
            brake_mids.extend(style_vehicle_component(bc, parts[init_pose]["slots"], a, masters))

        artic = a.get("articulation") or {}
        rear_actor = None
        bellow_actor = None
        pivot_x_m = float(artic.get("pivot_x_m", -1.55)) if artic else 0.0

        # Case A-2: 18m Articulated BRT Bus (`cn_bus_18m_brt`) rear trailer & accordion bellow
        if artic and "P01" in parts:
            rear_actor = actor_sys.spawn_actor_from_class(u.StaticMeshActor, u.Vector(x0, y0, z0))
            rear_actor.set_actor_label(f"{a['id']}_P01_Rear")
            rear_actor.set_folder_path("06_Traffic_Kinematic_API")
            rear_actor.tags = [KIN_TAG, "AS2_MANAGED"]
            rear_actor.set_actor_enable_collision(False)
            rc = rear_actor.static_mesh_component
            rc.set_mobility(u.ComponentMobility.MOVABLE)
            rc.set_static_mesh(parts["P01"]["mesh"])
            rear_actor.attach_to_actor(body, "None", rule, rule, rule, False)
            rear_actor.set_actor_relative_location(u.Vector(pivot_x_m * 100.0, 0.0, 0.0), False, False)
            brake_mids.extend(style_vehicle_component(rc, parts["P01"]["slots"], a, masters))

            if "P02" in parts:
                bellow_actor = actor_sys.spawn_actor_from_class(u.StaticMeshActor, u.Vector(x0, y0, z0))
                bellow_actor.set_actor_label(f"{a['id']}_P02_Bellow")
                bellow_actor.set_folder_path("06_Traffic_Kinematic_API")
                bellow_actor.tags = [KIN_TAG, "AS2_MANAGED"]
                bellow_actor.set_actor_enable_collision(False)
                blc = bellow_actor.static_mesh_component
                blc.set_mobility(u.ComponentMobility.MOVABLE)
                blc.set_static_mesh(parts["P02"]["mesh"])
                bellow_actor.attach_to_actor(body, "None", rule, rule, rule, False)
                bellow_actor.set_actor_relative_location(u.Vector(pivot_x_m * 100.0, 0.0, 0.0), False, False)

        # Case A-1: Split wheel offset assembly strictly per SCENE_AGENT_API.md (`(x, y, r) * 100`)
        wheel_entries = []
        for w_part, w_xyz in (a.get("wheels") or {}).items():
            if w_part not in parts:
                continue
            parent = body
            wx, wy, wr = float(w_xyz[0]), float(w_xyz[1]), float(w_xyz[2])
            if rear_actor is not None and w_part.startswith("WR"):
                parent = rear_actor
                wx -= pivot_x_m

            wh = actor_sys.spawn_actor_from_class(u.StaticMeshActor, u.Vector(x0, y0, z0))
            wh.set_actor_label(f"{a['id']}_{w_part}")
            wh.set_folder_path("06_Traffic_Kinematic_API")
            wh.tags = [KIN_TAG, "AS2_MANAGED"]
            wh.set_actor_enable_collision(False)
            wc = wh.static_mesh_component
            wc.set_mobility(u.ComponentMobility.MOVABLE)
            wc.set_static_mesh(parts[w_part]["mesh"])
            wh.attach_to_actor(parent, "None", rule, rule, rule, False)
            wh.set_actor_relative_location(u.Vector(wx * 100.0, wy * 100.0, wr * 100.0), False, False)
            wheel_entries.append(
                {
                    "actor": wh,
                    "is_front": w_part.startswith("WF"),
                    "rel_loc": (wx * 100.0, wy * 100.0, wr * 100.0),
                }
            )

        spawned.append(
            {
                "spec": a,
                "parts": parts,
                "body": body,
                "rear": rear_actor,
                "bellow": bellow_actor,
                "wheels": wheel_entries,
                "brake_mids": brake_mids,
                "last_pose": init_pose,
            }
        )

    return spawned


def update_npcs_to_frame(spawned: list, origin: list, frame_idx: int) -> None:
    """Apply frame `frame_idx` kinematic state to every NPC (body, wheels, articulation, gait, brakes)."""
    for ent in spawned:
        a = ent["spec"]
        fr = a["frames"][frame_idx]
        x, y, z, yaw_deg, roll_deg, steer_deg, wheel_pitch_deg, hinge_deg, pose_idx, braking = fr

        ux = (x - origin[0]) * 100.0
        uy = -(y - origin[1]) * 100.0
        uz = (z - origin[2]) * 100.0
        flip = a["asset_id"] in MESHY_FLIP_180
        ue_yaw = -float(yaw_deg) + (180.0 if flip else 0.0)
        ue_roll = -float(roll_deg) if flip else float(roll_deg)

        ent["body"].set_actor_location_and_rotation(
            u.Vector(ux, uy, uz),
            u.Rotator(pitch=0.0, yaw=ue_yaw, roll=ue_roll),
            False,
            False,
        )

        # Case C: Gait-synchronized mesh pose swap (`P00..P24`)
        if a["poses"] > 3:
            pkey = f"P{int(pose_idx):02d}"
            if pkey in ent["parts"] and pkey != ent["last_pose"]:
                ent["body"].static_mesh_component.set_static_mesh(ent["parts"][pkey]["mesh"])
                ent["last_pose"] = pkey

        # Case A-2: Articulated 18m BRT bus hinge angles
        if ent["rear"] is not None:
            ent["rear"].set_actor_relative_rotation(u.Rotator(pitch=0.0, yaw=-float(hinge_deg), roll=0.0), False, False)
        if ent["bellow"] is not None:
            ent["bellow"].set_actor_relative_rotation(u.Rotator(pitch=0.0, yaw=-0.5 * float(hinge_deg), roll=0.0), False, False)

        # Case A-1: Exact wheel roll + Ackermann front-wheel steering
        for wh in ent["wheels"]:
            wyaw = -float(steer_deg) if wh["is_front"] else 0.0
            wh["actor"].set_actor_relative_rotation(
                u.Rotator(pitch=float(wheel_pitch_deg), yaw=wyaw, roll=0.0),
                False,
                False,
            )

        # Dynamic brake-lamp glow when IDM deceleration < -0.75 m/s^2 or stopped
        strength = 3.6 if braking else 0.04
        for bm in ent["brake_mids"]:
            bm.set_scalar_parameter_value("EmissiveStrength", strength)


def bake_level_sequence(spawned: list, origin: list) -> str:
    """Save `/Game/CityGen/Sequences/SEQ_KinematicTraffic` so Play/Sequencer in UE Editor animates all NPCs."""
    seq_name = "SEQ_KinematicTraffic"
    seq_full = f"{SEQ_DIR}/{seq_name}"
    if asset_lib.does_asset_exist(seq_full):
        asset_lib.delete_asset(seq_full)
    seq = asset_tools.create_asset(seq_name, SEQ_DIR, u.LevelSequence, u.LevelSequenceFactoryNew())
    fps = int(SIM["fps"])
    n_frames = int(SIM["num_frames"])
    seq.set_display_rate(u.FrameRate(fps, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(n_frames)
    linear = u.MovieSceneKeyInterpolation.LINEAR

    # Sample every 4th frame (6 Hz keyframes with linear interpolation) for compact fast Sequencer playback
    sample_indices = list(range(0, n_frames, 4))
    if sample_indices[-1] != n_frames - 1:
        sample_indices.append(n_frames - 1)

    for ent in spawned:
        a = ent["spec"]
        sec = seq.add_possessable(ent["body"]).add_track(u.MovieScene3DTransformTrack).add_section()
        sec.set_range(0, n_frames + 1)
        chs = sec.get_channels_by_type(u.MovieSceneScriptingDoubleChannel)
        f0 = a["frames"][0]
        flip = a["asset_id"] in MESHY_FLIP_180
        yaw_off = 180.0 if flip else 0.0
        r_sign = -1.0 if flip else 1.0
        for ch, dv in zip(
            chs,
            ((f0[0] - origin[0]) * 100.0, -(f0[1] - origin[1]) * 100.0, (f0[2] - origin[2]) * 100.0, r_sign * float(f0[4]), 0.0, -float(f0[3]) + yaw_off, 1.0, 1.0, 1.0),
        ):
            ch.set_default(dv)
        for fi in sample_indices:
            fr = a["frames"][fi]
            fn = u.FrameNumber(fi)
            chs[0].add_key(fn, (fr[0] - origin[0]) * 100.0, interpolation=linear)
            chs[1].add_key(fn, -(fr[1] - origin[1]) * 100.0, interpolation=linear)
            chs[2].add_key(fn, (fr[2] - origin[2]) * 100.0, interpolation=linear)
            chs[3].add_key(fn, r_sign * float(fr[4]), interpolation=linear)
            chs[5].add_key(fn, -float(fr[3]) + yaw_off, interpolation=linear)

    asset_lib.save_asset(seq_full, only_if_is_dirty=False)
    return seq_full


def _camera_pose(cf: dict, origin: list) -> tuple:
    ex, ey, ez = [(float(m) - float(o)) * 100.0 for m, o in zip(cf["eye"], origin)]
    dx = float(cf["target"][0]) - float(cf["eye"][0])
    dy = float(cf["target"][1]) - float(cf["eye"][1])
    dz = float(cf["target"][2]) - float(cf["eye"][2])
    yaw = math.degrees(math.atan2(dx, dy)) - 90.0
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return u.Vector(ex, -ey, ez), u.Rotator(pitch=pitch, yaw=yaw, roll=0.0), float(cf["hfov"])


def _show_flag(name: str, enabled: bool) -> u.EngineShowFlagsSetting:
    f = u.EngineShowFlagsSetting()
    f.set_editor_property("show_flag_name", name)
    f.set_editor_property("enabled", bool(enabled))
    return f


def _apply_lumen_gi_capture_settings(cc: u.SceneCaptureComponent2D, base_pps: u.PostProcessSettings | None, gi_enabled: bool = True) -> None:
    """Explicitly enable Hardware Ray-Traced Lumen Global Illumination & Reflections on SceneCapture2D."""
    cc.set_editor_property("use_ray_tracing_if_enabled", True)
    cc.set_editor_property("always_persist_rendering_state", True)
    cc.set_editor_property("post_process_blend_weight", 1.0)

    flags = [
        _show_flag("AntiAliasing", True),
        _show_flag("TemporalAA", True),
        _show_flag("ContactShadows", True),
        _show_flag("DynamicShadows", True),
        _show_flag("SkyLighting", True),
        _show_flag("PostProcessing", True),
        _show_flag("AmbientOcclusion", True),
        _show_flag("GlobalIllumination", gi_enabled),
        _show_flag("LumenGlobalIllumination", gi_enabled),
        _show_flag("LumenReflections", gi_enabled),
        _show_flag("MotionBlur", False),
    ]
    cc.set_editor_property("show_flag_settings", flags)

    pps = base_pps if base_pps is not None else cc.get_editor_property("post_process_settings")
    pps.set_editor_property("override_dynamic_global_illumination_method", True)
    pps.set_editor_property(
        "dynamic_global_illumination_method",
        u.DynamicGlobalIlluminationMethod.LUMEN if gi_enabled else u.DynamicGlobalIlluminationMethod.NONE,
    )
    pps.set_editor_property("override_reflection_method", True)
    pps.set_editor_property(
        "reflection_method",
        u.ReflectionMethod.LUMEN if gi_enabled else u.ReflectionMethod.NONE,
    )
    pps.set_editor_property("override_auto_exposure_method", True)
    pps.set_editor_property("auto_exposure_method", u.AutoExposureMethod.AEM_BASIC)
    pps.set_editor_property("override_auto_exposure_min_brightness", True)
    pps.set_editor_property("auto_exposure_min_brightness", 1.0)
    pps.set_editor_property("override_auto_exposure_max_brightness", True)
    pps.set_editor_property("auto_exposure_max_brightness", 1.0)
    pps.set_editor_property("override_auto_exposure_bias", True)
    pps.set_editor_property("auto_exposure_bias", 0.38)

    for lk, lv in (
        ("lumen_surface_cache_resolution", 1.0),
        ("lumen_scene_lighting_quality", 2.0),
        ("lumen_reflection_quality", 2.0),
        ("lumen_scene_view_distance", 45000.0),
        ("lumen_front_layer_translucency_reflections", True),
    ):
        try:
            pps.set_editor_property("override_" + lk, True)
            pps.set_editor_property(lk, lv)
        except Exception:
            pass
    cc.set_editor_property("post_process_settings", pps)


def run_video_pipeline():
    t_start = time.monotonic()
    map_pkg = SIM["default_map"]
    log(f"Loading persistent level {map_pkg} for {SIM['project_name']}")
    if not level_sys.load_level(map_pkg):
        raise RuntimeError(f"Failed to load map {map_pkg}")

    world = editor_sys.get_editor_world()
    for cv in (
        "r.DynamicGlobalIlluminationMethod 1",
        "r.ReflectionMethod 1",
        "r.Lumen.DiffuseIndirect.Allow 1",
        "r.Lumen.Reflections.Allow 1",
        "r.Lumen.HardwareRayTracing 1",
        "r.Lumen.HardwareRayTracing.LightingMode 2",
        "r.Lumen.HardwareRayTracing.HitLighting.Skylight 1",
        "r.Lumen.HardwareRayTracing.HitLighting.DirectLighting 1",
        "r.Lumen.TranslucencyReflections.FrontLayer.Allow 1",
        "r.Lumen.ScreenProbeGather.ScreenTraces 1",
        "r.Lumen.ScreenProbeGather.Temporal.MaxFramesAccumulated 16",
        "r.Lumen.Reflections.ScreenTraces 1",
        "r.RayTracing.Shadows 0",
        "r.Shadow.Virtual.Enable 1",
        "r.Shadow.Virtual.MaxPhysicalPages 8192",
        "r.Shadow.Virtual.NonNanite.IncludeInCoarsePages 1",
        "r.ScreenPercentage 100",
        "r.Nanite.MaxPixelsPerEdge 0.75",
        "r.SSR.Quality 4",
        "r.MotionBlurQuality 0",
        "t.MaxFPS 0",
        "r.VSync 0",
    ):
        u.SystemLibrary.execute_console_command(world, cv)

    # Remove old placeholder traffic; lower artificial fill lights so real HWRT Lumen GI & bounce shadows shine!
    removed = 0
    ppv = None
    sky = None
    sun = None
    for act in list(actor_sys.get_all_level_actors()):
        tags = {str(t) for t in act.tags}
        lbl = act.get_actor_label()
        if tags & {"AS2_TRAFFIC_HISM", "AS2_TRAFFIC_DYN", KIN_TAG}:
            actor_sys.destroy_actor(act)
            removed += 1
        elif lbl == "AS2_GlobalPostProcess":
            ppv = act
        elif lbl == "AS2_SkyLight":
            sky = act
        elif lbl == "AS2_SunLight":
            sun = act
        elif "SkyFillLight" in lbl or "GroundBounceLight" in lbl:
            try:
                act.light_component.set_intensity(0.24)
            except Exception:
                pass
        elif isinstance(act, u.StaticMeshActor):
            try:
                act.static_mesh_component.set_editor_property("affect_distance_field_lighting", True)
            except Exception:
                pass

    if sun is not None:
        sun.light_component.set_intensity(14.5)
        try:
            sun.light_component.set_editor_property("contact_shadow_length", 0.012)
        except Exception:
            pass
    if sky is not None:
        sky.light_component.set_intensity(3.15)

    log(f"Cleaned {removed} prior traffic actors & tuned scene lights for Hardware Ray-Traced Lumen GI")

    masters = ensure_kinematic_materials()
    catalog = import_traffic_lib_models(SIM["agents"])
    origin = SIM["origin_enu_m"]
    spawned = spawn_kinematic_npcs(catalog, origin, masters)
    log(f"Spawned {len(spawned)} kinematic NPCs from compliant TrafficLibrary ({len(catalog)} model LODs)")

    seq_path = bake_level_sequence(spawned, origin)
    log(f"Baked kinematic LevelSequence {seq_path}")

    # Settle sky capture & save updated persistent .umap level
    for _ in range(10):
        yield
    if sky is not None:
        sky.light_component.recapture_sky()
    for _ in range(6):
        yield
    if ppv is not None:
        pps_lv = ppv.get_editor_property("settings")
        pps_lv.set_editor_property("override_dynamic_global_illumination_method", True)
        pps_lv.set_editor_property("dynamic_global_illumination_method", u.DynamicGlobalIlluminationMethod.LUMEN)
        pps_lv.set_editor_property("override_reflection_method", True)
        pps_lv.set_editor_property("reflection_method", u.ReflectionMethod.LUMEN)
        pps_lv.set_editor_property("override_auto_exposure_bias", True)
        pps_lv.set_editor_property("auto_exposure_bias", 0.38)
        ppv.set_editor_property("settings", pps_lv)

    level_sys.save_current_level()
    try:
        u.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    except Exception:
        pass
    log(f"Saved updated persistent level {map_pkg}")

    # Spawn SceneCapture2D for crisp 1920x1080 24-FPS HWRT Lumen GI video capture
    width_px = int(os.environ.get("AS2_VIDEO_WIDTH", "1920"))
    height_px = int(round(width_px * 9.0 / 16.0))
    rt = u.RenderingLibrary.create_render_target2d(
        world, width_px, height_px, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB
    )
    loc0, rot0, fov0 = _camera_pose(SIM["camera_frames"][0], origin)
    cap = actor_sys.spawn_actor_from_class(u.SceneCapture2D, loc0, rot0)
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.fov_angle = fov0
    cc.capture_source = u.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    cc.set_editor_property("capture_every_frame", False)
    cc.set_editor_property("capture_on_movement", False)

    base_pps = ppv.get_editor_property("settings") if ppv is not None else None
    update_npcs_to_frame(spawned, origin, 0)

    # 1) Diagnostic Proof Frame with GI OFF (to quantitatively verify Lumen GI active delta!)
    _apply_lumen_gi_capture_settings(cc, base_pps, gi_enabled=False)
    for _ in range(20):
        cc.capture_scene()
        yield
    u.RenderingLibrary.export_render_target(world, rt, str(SIM_PATH.parent), "gi_off_frame0.png")

    # 2) Enable Hardware Ray-Traced Lumen GI + Reflections & Warm Up Radiance Cache (72 ticks)
    _apply_lumen_gi_capture_settings(cc, base_pps, gi_enabled=True)
    log(f"Warming up Hardware Ray-Traced Lumen GI & Radiance Cache (72 ticks @ {width_px}x{height_px})...")
    for _ in range(72):
        cc.capture_scene()
        yield
    u.RenderingLibrary.export_render_target(world, rt, str(SIM_PATH.parent), "gi_on_frame0.png")

    # 3) Capture all 192 kinematic frames with persistent HWRT Lumen GI!
    n_frames = int(SIM["num_frames"])
    t_cap0 = time.monotonic()
    for fi in range(n_frames):
        update_npcs_to_frame(spawned, origin, fi)
        cloc, crot, cfov = _camera_pose(SIM["camera_frames"][fi], origin)
        cap.set_actor_location_and_rotation(cloc, crot, False, False)
        cc.fov_angle = cfov

        # 3 ticks per video frame keeps HWRT Lumen indirect bounce & TSR spotless on moving vehicles
        for _ in range(3):
            cc.capture_scene()
            yield

        fname = f"frame_{fi:04d}.png"
        u.RenderingLibrary.export_render_target(world, rt, str(FRAMES_DIR), fname)
        if fi % 48 == 0 or fi == n_frames - 1:
            log(f"Rendered HWRT Lumen GI frame {fi+1}/{n_frames} ({time.monotonic() - t_cap0:.1f}s)")

    actor_sys.destroy_actor(cap)
    cvar_snapshot = {
        k: u.SystemLibrary.get_console_variable_float_value(k)
        for k in (
            "r.DynamicGlobalIlluminationMethod",
            "r.ReflectionMethod",
            "r.RayTracing",
            "r.Lumen.HardwareRayTracing",
            "r.Lumen.DiffuseIndirect.Allow",
            "r.Shadow.Virtual.Enable",
        )
    }
    result = {
        "project_name": SIM["project_name"],
        "camera_id": SIM["camera_id"],
        "camera_title": SIM["camera_title"],
        "saved_map": map_pkg,
        "sequence": seq_path,
        "spawned_npcs": len(spawned),
        "frames_rendered": n_frames,
        "fps": SIM["fps"],
        "resolution": f"{width_px}x{height_px}",
        "global_illumination": "Hardware_RayTraced_Lumen_GI",
        "cvars": cvar_snapshot,
        "render_elapsed_s": round(time.monotonic() - t_cap0, 2),
        "total_elapsed_s": round(time.monotonic() - t_start, 2),
        "status": "DONE",
    }
    (SIM_PATH.parent / "render_report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    log("DONE")


def _tick(dt):
    try:
        next(_ITER)
        return True
    except StopIteration:
        pass
    except Exception:
        err = traceback.format_exc()
        log("ERROR:\n" + err)
        u.log_error(err)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    return False


_ITER = run_video_pipeline()
u.EditorPythonScripting.set_keep_python_script_alive(True)
_CB = u.register_ticker_callback(_tick)
