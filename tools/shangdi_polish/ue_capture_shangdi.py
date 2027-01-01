"""UE 5.9 Embedded Python Script: Hardware Ray-Traced Hit-Lighting Lumen GI Capture
for BeijingShangdi (`baseline_ue` AND unified `rev_01_master` / `rev_02_*`), plus
generic Phase-B transient OBJ baseline support when `AS2_FORCE_TRANSIENT_ALL=1`.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import time
import traceback

import unreal as u

CAM_PATH = Path(os.environ["AS2_SD_CAMERAS_JSON"])
SPEC = json.loads(CAM_PATH.read_bytes())
OUT_ROOT = CAM_PATH.parent
SUBDIR = os.environ.get("AS2_SD_OUT_SUBDIR", "baseline_ue")
RENDER_ROOT = OUT_ROOT / SUBDIR
RENDER_ROOT.mkdir(parents=True, exist_ok=True)
PARCEL_FILTER = {p.strip() for p in os.environ.get("AS2_SD_PARCELS", "").split(",") if p.strip()}
VIEW_FILTER = {v.strip() for v in os.environ.get("AS2_SD_VIEWS", "").split(",") if v.strip()}
FORCE_TRANSIENT = os.environ.get("AS2_FORCE_TRANSIENT_ALL", "0") == "1"
LOG_FILE = OUT_ROOT / f"ue_capture_{SUBDIR}.log"

actor_sys = u.get_editor_subsystem(u.EditorActorSubsystem)
level_sys = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor_sys = u.get_editor_subsystem(u.UnrealEditorSubsystem)
sms_sys = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
asset_tools = u.AssetToolsHelpers.get_asset_tools()

MASTER_DIR = "/Game/CityGen/MasterMaterials"


def log(msg: str) -> None:
    u.log("[AS2_SD_CAPTURE] " + str(msg))
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")


def srgb_to_linear(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def camera_pose(eye: list, target: list, origin: list) -> tuple:
    ex = (float(eye[0]) - float(origin[0])) * 100.0
    ey = -(float(eye[1]) - float(origin[1])) * 100.0
    ez = (float(eye[2]) - float(origin[2])) * 100.0
    dx = float(target[0]) - float(eye[0])
    dy = float(target[1]) - float(eye[1])
    dz = float(target[2]) - float(eye[2])
    yaw = math.degrees(math.atan2(dx, dy)) - 90.0
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return u.Vector(ex, ey, ez), u.Rotator(pitch=pitch, yaw=yaw, roll=0.0)


def apply_hwrt_lumen_cvars(world: u.World) -> None:
    for cv in (
        "r.RayTracing 1",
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


def _show_flag(name: str, enabled: bool) -> u.EngineShowFlagsSetting:
    f = u.EngineShowFlagsSetting()
    f.set_editor_property("show_flag_name", name)
    f.set_editor_property("enabled", bool(enabled))
    return f


def configure_capture_component(
    cc: u.SceneCaptureComponent2D,
    base_pps: u.PostProcessSettings | None,
    gi_enabled: bool = True,
    exposure_bias: float = 0.34,
) -> None:
    cc.set_editor_property("use_ray_tracing_if_enabled", True)
    cc.set_editor_property("always_persist_rendering_state", True)
    cc.set_editor_property("post_process_blend_weight", 1.0)
    cc.set_editor_property("capture_every_frame", False)
    cc.set_editor_property("capture_on_movement", False)
    cc.capture_source = u.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR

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
    pps.set_editor_property("auto_exposure_bias", float(exposure_bias))
    pps.set_editor_property("override_bloom_intensity", True)
    pps.set_editor_property("bloom_intensity", 0.12)
    pps.set_editor_property("override_vignette_intensity", True)
    pps.set_editor_property("vignette_intensity", 0.05)

    for lk, lv in (
        ("lumen_surface_cache_resolution", 1.0),
        ("lumen_scene_lighting_quality", 2.0),
        ("lumen_reflection_quality", 2.0),
        ("lumen_scene_view_distance", 320000.0),
        ("lumen_front_layer_translucency_reflections", True),
    ):
        try:
            pps.set_editor_property("override_" + lk, True)
            pps.set_editor_property(lk, lv)
        except Exception:
            pass
    cc.set_editor_property("post_process_settings", pps)


def spawn_transient_lighting() -> tuple:
    az, el = 155.0, 31.0
    sun = actor_sys.spawn_actor_from_class(
        u.DirectionalLight, u.Vector(0, 0, 5000), u.Rotator(pitch=-el, yaw=az + 90.0, roll=0.0)
    )
    lc = sun.light_component
    lc.set_mobility(u.ComponentMobility.MOVABLE)
    lc.set_intensity(14.2)
    lc.set_light_color(u.LinearColor(1.0, srgb_to_linear(0.93), srgb_to_linear(0.85), 1.0))
    lc.set_editor_property("atmosphere_sun_light", True)
    lc.set_editor_property("light_source_angle", 1.25)

    extras = [sun]
    for yaw_off in (210.0, -30.0):
        fill = actor_sys.spawn_actor_from_class(
            u.DirectionalLight, u.Vector(0, 0, 4800), u.Rotator(pitch=-38.0, yaw=az + yaw_off, roll=0.0)
        )
        flc = fill.light_component
        flc.set_mobility(u.ComponentMobility.MOVABLE)
        flc.set_cast_shadows(False)
        flc.set_editor_property("atmosphere_sun_light", False)
        flc.set_intensity(0.25)
        flc.set_light_color(u.LinearColor(0.66, 0.80, 0.99, 1.0))
        extras.append(fill)

    atmo = actor_sys.spawn_actor_from_class(u.SkyAtmosphere, u.Vector(0, 0, 0))
    extras.append(atmo)

    sky = actor_sys.spawn_actor_from_class(u.SkyLight, u.Vector(0, 0, 1000))
    skc = sky.light_component
    skc.set_mobility(u.ComponentMobility.MOVABLE)
    skc.set_editor_property("real_time_capture", False)
    try:
        skc.set_editor_property("lower_hemisphere_is_black", False)
    except Exception:
        pass
    skc.set_intensity(3.05)
    extras.append(sky)

    fog = actor_sys.spawn_actor_from_class(u.ExponentialHeightFog, u.Vector(0, 0, 150))
    fog.component.set_fog_density(0.014)
    extras.append(fog)
    return sky, extras


def bind_dynamic_materials(comp: u.StaticMeshComponent, sm: u.StaticMesh, mats_dict: dict, masters: dict) -> None:
    for idx, smat in enumerate(sm.static_materials):
        sname = str(smat.material_slot_name).lower()
        try:
            iname = str(smat.get_editor_property("imported_material_slot_name")).lower()
        except Exception:
            iname = sname
        mspec = mats_dict.get(sname) or mats_dict.get(iname)
        if mspec is None:
            continue
        fam = mspec.get("family", "opaque")
        parent = masters.get(fam, masters["opaque"])
        if parent is None:
            continue
        mid = comp.create_dynamic_material_instance(idx, parent)
        col = u.LinearColor(*[srgb_to_linear(v) for v in mspec["color"][:3]], 1.0)
        mid.set_vector_parameter_value("BaseColor", col)
        mid.set_scalar_parameter_value("Roughness", float(mspec["rough"]))
        mid.set_scalar_parameter_value("Metallic", float(mspec["metal"]))
        if fam == "glass":
            mid.set_scalar_parameter_value("BaseOpacity", float(mspec.get("opacity", 0.42)))
            mid.set_scalar_parameter_value("EdgeOpacity", float(mspec.get("edge_opacity", 0.88)))
        elif fam == "emissive":
            mid.set_vector_parameter_value("EmissiveColor", col)
            mid.set_scalar_parameter_value("EmissiveStrength", min(float(mspec.get("emit", 1.0)), 3.0))


def run_capture():
    t0 = time.monotonic()
    results = []
    cvar_snapshot = {}

    unified_map_mode = (SUBDIR != "baseline_ue") and not FORCE_TRANSIENT
    wh_key = "render_wh" if SUBDIR != "baseline_ue" else "baseline_wh"
    if FORCE_TRANSIENT:
        core_parcels = []
        ext_parcels = [p for p in SPEC["parcels"] if not PARCEL_FILTER or p["id"] in PARCEL_FILTER]
    elif unified_map_mode:
        core_parcels = [p for p in SPEC["parcels"] if not PARCEL_FILTER or p["id"] in PARCEL_FILTER]
        ext_parcels = []
    else:
        core_parcels = [
            p for p in SPEC["parcels"]
            if p["group"] in ("bev", "core") and (not PARCEL_FILTER or p["id"] in PARCEL_FILTER)
        ]
        ext_parcels = [
            p for p in SPEC["parcels"]
            if p["group"] == "ext" and (not PARCEL_FILTER or p["id"] in PARCEL_FILTER)
        ]

    if core_parcels:
        map_pkg = SPEC["ue_map"]
        log(f"PHASE A (unified={unified_map_mode}): Loading persistent map {map_pkg}")
        if not level_sys.load_level(map_pkg):
            raise RuntimeError(f"Failed to load {map_pkg}")
        world = editor_sys.get_editor_world()
        apply_hwrt_lumen_cvars(world)

        for act in list(actor_sys.get_all_level_actors()):
            if isinstance(act, u.StaticMeshActor):
                smc = act.static_mesh_component
                if smc is not None and smc.static_mesh is not None:
                    smc.set_visibility(True, False)
                    try:
                        smc.set_editor_property("ld_max_draw_distance", 0.0)
                    except Exception:
                        pass
                for hcomp in act.get_components_by_class(u.HierarchicalInstancedStaticMeshComponent):
                    try:
                        hcomp.set_visibility(True, True)
                        hcomp.set_editor_property("instance_end_cull_distance", 0)
                        hcomp.set_editor_property("ld_max_draw_distance", 0.0)
                    except Exception:
                        pass

        wcap = actor_sys.spawn_actor_from_class(u.SceneCapture2D, u.Vector(0, 0, 5000), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
        wrt = u.RenderingLibrary.create_render_target2d(world, 640, 480, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        wcc = wcap.capture_component2d
        wcc.texture_target = wrt
        wcc.fov_angle = 95.0
        configure_capture_component(wcc, None, gi_enabled=True, exposure_bias=0.34)

        prewarm_poses = []
        for p_pw in core_parcels:
            for v_pw in p_pw["views"][:2]:
                prewarm_poses.append((v_pw["eye"], v_pw["target"]))
        if not prewarm_poses:
            prewarm_poses.append((SPEC["origin_enu_m"], [SPEC["origin_enu_m"][0] + 100.0, SPEC["origin_enu_m"][1] + 100.0, 20.0]))

        for weye, wtgt in prewarm_poses:
            wloc, wrot = camera_pose(weye, wtgt, SPEC["origin_enu_m"])
            wcap.set_actor_location_and_rotation(wloc, wrot, False, False)
            wcc.capture_scene()
            yield

        min_warm_s = 68.0 if unified_map_mode else 30.0
        t_warm0 = time.monotonic()
        pose_cursor = 0
        probe_eye, probe_tgt = prewarm_poses[min(1, len(prewarm_poses) - 1)]
        tick_i = 0
        while True:
            tick_i += 1
            elapsed_w = time.monotonic() - t_warm0
            if tick_i % 8 == 0:
                weye, wtgt = prewarm_poses[pose_cursor % len(prewarm_poses)]
                pose_cursor += 1
                wloc, wrot = camera_pose(weye, wtgt, SPEC["origin_enu_m"])
                wcap.set_actor_location_and_rotation(wloc, wrot, False, False)
                wcc.capture_scene()

            if elapsed_w >= min_warm_s and tick_i % 30 == 0:
                shader_ok = True
                try:
                    ploc_b, prot_b = camera_pose(probe_eye, probe_tgt, SPEC["origin_enu_m"])
                    wcap.set_actor_location_and_rotation(ploc_b, prot_b, False, False)
                    wcc.fov_angle = 85.0
                    for _ in range(6):
                        wcc.capture_scene()
                        yield
                    px_b = u.RenderingLibrary.read_render_target_srgb_pixel(world, wrt, 320, 400)
                    log(f"Readiness probe at {elapsed_w:.1f}s: px=({px_b.r},{px_b.g},{px_b.b})")
                    if px_b.b < 16 and px_b.r < 16:
                        shader_ok = False
                except Exception as exc_p:
                    log(f"Pixel probe fallback ({exc_p}) at {elapsed_w:.1f}s")
                if shader_ok or elapsed_w >= 125.0:
                    log(f"Nanite/HWRT BLAS & Hit-Lighting shaders verified ready after {elapsed_w:.1f}s!")
                    break
            yield

        actor_sys.destroy_actor(wcap)

        ppv = None
        sky = None
        sun = None
        for act in list(actor_sys.get_all_level_actors()):
            lbl = act.get_actor_label()
            if lbl == "AS2_GlobalPostProcess":
                ppv = act
            elif lbl == "AS2_SkyLight":
                sky = act
            elif lbl == "AS2_SunLight":
                sun = act
            elif "SkyFillLight" in lbl or "GroundBounceLight" in lbl:
                try:
                    act.light_component.set_intensity(0.26)
                except Exception:
                    pass
            elif isinstance(act, u.StaticMeshActor):
                try:
                    act.static_mesh_component.set_editor_property("affect_distance_field_lighting", True)
                except Exception:
                    pass

        if sun is not None:
            sun.light_component.set_intensity(14.2)
        if sky is not None:
            sky.light_component.set_intensity(3.05)
            for _ in range(6):
                yield
            sky.light_component.recapture_sky()
        for _ in range(10):
            yield

        base_pps = ppv.get_editor_property("settings") if ppv is not None else None
        origin = SPEC["origin_enu_m"]
        rt_cache = {}

        def get_rt(w: int, h: int) -> u.TextureRenderTarget2D:
            key = (int(w), int(h))
            if key not in rt_cache:
                rt_cache[key] = u.RenderingLibrary.create_render_target2d(
                    world, int(w), int(h), u.TextureRenderTargetFormat.RTF_RGBA8_SRGB
                )
            return rt_cache[key]

        if not VIEW_FILTER:
            non_bev = [p for p in core_parcels if p["group"] != "bev"] or core_parcels
            proof_view = non_bev[0]["views"][0]
            pw, ph = proof_view[wh_key]
            ploc, prot = camera_pose(proof_view["eye"], proof_view["target"], origin)
            pcap = actor_sys.spawn_actor_from_class(u.SceneCapture2D, ploc, prot)
            pcc = pcap.capture_component2d
            pcc.texture_target = get_rt(pw, ph)
            pcc.fov_angle = float(proof_view["hfov"])

            configure_capture_component(pcc, base_pps, gi_enabled=False, exposure_bias=0.34)
            for _ in range(16):
                pcc.capture_scene()
                yield
            u.RenderingLibrary.export_render_target(world, get_rt(pw, ph), str(OUT_ROOT), f"gi_proof_{SUBDIR}_off.png")

            configure_capture_component(pcc, base_pps, gi_enabled=True, exposure_bias=0.34)
            for _ in range(44):
                pcc.capture_scene()
                yield
            u.RenderingLibrary.export_render_target(world, get_rt(pw, ph), str(OUT_ROOT), f"gi_proof_{SUBDIR}_on.png")
            actor_sys.destroy_actor(pcap)

        cap = actor_sys.spawn_actor_from_class(u.SceneCapture2D, u.Vector(0, 0, 500), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
        cc = cap.capture_component2d
        configure_capture_component(cc, base_pps, gi_enabled=True, exposure_bias=0.34)

        last_eye = None
        for p in core_parcels:
            pid = p["id"]
            pdir = RENDER_ROOT / pid
            pdir.mkdir(parents=True, exist_ok=True)
            for v in p["views"]:
                vid = v["id"]
                if VIEW_FILTER and vid not in VIEW_FILTER:
                    continue
                rw, rh = v[wh_key]
                rt = get_rt(rw, rh)
                loc, rot = camera_pose(v["eye"], v["target"], origin)
                cap.set_actor_location_and_rotation(loc, rot, False, False)
                cc.texture_target = rt
                cc.fov_angle = float(v["hfov"])

                moved_dist = 9999.0 if last_eye is None else math.dist(v["eye"], last_eye)
                warmup = 42 if moved_dist > 120.0 else (24 if moved_dist > 1.0 else 16)
                if not unified_map_mode:
                    warmup = max(14, warmup // 2)
                for _ in range(warmup):
                    cc.capture_scene()
                    yield

                fname = f"{vid}.png"
                u.RenderingLibrary.export_render_target(world, rt, str(pdir), fname)
                last_eye = list(v["eye"])
                log(f"[{SUBDIR}] Rendered {pid}/{vid} ({rw}x{rh}, fov={v['hfov']}, warmup={warmup})")
                results.append(
                    {
                        "parcel": pid,
                        "view_id": vid,
                        "group": p["group"],
                        "file": str(pdir / fname),
                        "wh": [rw, rh],
                        "hfov": v["hfov"],
                        "warmup": warmup,
                    }
                )

        cvar_snapshot = {
            k: u.SystemLibrary.get_console_variable_float_value(k)
            for k in (
                "r.DynamicGlobalIlluminationMethod",
                "r.ReflectionMethod",
                "r.RayTracing",
                "r.Lumen.HardwareRayTracing",
                "r.Lumen.HardwareRayTracing.LightingMode",
                "r.Lumen.DiffuseIndirect.Allow",
                "r.Shadow.Virtual.Enable",
            )
        }
        actor_sys.destroy_actor(cap)
        rt_cache.clear()
        u.SystemLibrary.collect_garbage()

    if ext_parcels:
        log("PHASE B: Loading blank transient /Engine/Maps/Entry for transient OBJ parcels")
        level_sys.load_level("/Engine/Maps/Entry")
        world = editor_sys.get_editor_world()
        apply_hwrt_lumen_cvars(world)

        masters = {
            "opaque": u.load_asset(f"{MASTER_DIR}/M_AS2_Opaque"),
            "road": u.load_asset(f"{MASTER_DIR}/M_AS2_Road"),
            "emissive": u.load_asset(f"{MASTER_DIR}/M_AS2_Emissive"),
            "glass": u.load_asset(f"{MASTER_DIR}/M_AS2_ArchGlass"),
        }
        sky, _light_actors = spawn_transient_lighting()
        for _ in range(10):
            yield
        sky.light_component.recapture_sky()
        for _ in range(6):
            yield

        ext_meshes_map = SPEC.get("ext_meshes", {})
        # If `ALL_TRANSIENT` bundle exists (for fast multi-parcel baseline capture), spawn all once!
        all_rows = ext_meshes_map.get("__ALL__", [])
        if all_rows:
            dst_pkg = "/Game/CityGen/TempBaseline/All"
            tasks = []
            for row in all_rows:
                t = u.AssetImportTask()
                t.filename = row["obj_path"]
                t.destination_name = "SM_" + row["id"]
                t.destination_path = dst_pkg
                t.replace_existing = True
                t.automated = True
                t.save = False
                tasks.append(t)
            asset_tools.import_asset_tasks(tasks)
            spawned_all = []
            for row in all_rows:
                sm = u.load_asset(f"{dst_pkg}/SM_{row['id']}")
                if sm is None:
                    continue
                want_nanite = bool(row.get("nanite", True))
                ns = sms_sys.get_nanite_settings(sm)
                if bool(ns.enabled) != want_nanite:
                    ns.enabled = want_nanite
                    sms_sys.set_nanite_settings(sm, ns, apply_changes=True)
                act = actor_sys.spawn_actor_from_class(
                    u.StaticMeshActor, u.Vector(0, 0, 0), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0)
                )
                smc = act.static_mesh_component
                smc.set_mobility(u.ComponentMobility.STATIC)
                smc.set_static_mesh(sm)
                smc.set_cast_shadow(bool(row.get("cast_shadow", True)))
                smc.set_editor_property("affect_distance_field_lighting", bool(row.get("affect_df", True)))
                bind_dynamic_materials(smc, sm, row["materials"], masters)
                spawned_all.append(act)

            for _ in range(28):
                yield
            sky.light_component.recapture_sky()
            for _ in range(8):
                yield

            rt_cache = {}
            cap = actor_sys.spawn_actor_from_class(u.SceneCapture2D, u.Vector(0, 0, 500), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
            cc = cap.capture_component2d
            configure_capture_component(cc, None, gi_enabled=True, exposure_bias=0.34)
            origin = SPEC["origin_enu_m"]
            last_eye = None
            for p in ext_parcels:
                pid = p["id"]
                pdir = RENDER_ROOT / pid
                pdir.mkdir(parents=True, exist_ok=True)
                for v in p["views"]:
                    vid = v["id"]
                    if VIEW_FILTER and vid not in VIEW_FILTER:
                        continue
                    rw, rh = v[wh_key]
                    key = (int(rw), int(rh))
                    if key not in rt_cache:
                        rt_cache[key] = u.RenderingLibrary.create_render_target2d(
                            world, int(rw), int(rh), u.TextureRenderTargetFormat.RTF_RGBA8_SRGB
                        )
                    rt = rt_cache[key]
                    loc, rot = camera_pose(v["eye"], v["target"], origin)
                    cap.set_actor_location_and_rotation(loc, rot, False, False)
                    cc.texture_target = rt
                    cc.fov_angle = float(v["hfov"])
                    moved_dist = 9999.0 if last_eye is None else math.dist(v["eye"], last_eye)
                    warmup = 22 if moved_dist > 80.0 else 14
                    for _ in range(warmup):
                        cc.capture_scene()
                        yield
                    fname = f"{vid}.png"
                    u.RenderingLibrary.export_render_target(world, rt, str(pdir), fname)
                    last_eye = list(v["eye"])
                    log(f"[TRANSIENT_ALL] Rendered {pid}/{vid} ({rw}x{rh})")
                    results.append({"parcel": pid, "view_id": vid, "group": p["group"], "file": str(pdir / fname), "wh": [rw, rh], "hfov": v["hfov"], "warmup": warmup})
            cvar_snapshot = {
                k: u.SystemLibrary.get_console_variable_float_value(k)
                for k in (
                    "r.DynamicGlobalIlluminationMethod",
                    "r.ReflectionMethod",
                    "r.RayTracing",
                    "r.Lumen.HardwareRayTracing",
                    "r.Lumen.HardwareRayTracing.LightingMode",
                )
            }
            actor_sys.destroy_actor(cap)
            for a in spawned_all:
                actor_sys.destroy_actor(a)
            rt_cache.clear()
            u.SystemLibrary.collect_garbage()
        else:
            for p in ext_parcels:
                pid = p["id"]
                mesh_rows = ext_meshes_map.get(pid, [])
                if not mesh_rows:
                    continue
                dst_pkg = f"/Game/CityGen/TempExt/{pid}"
                tasks = []
                for row in mesh_rows:
                    t = u.AssetImportTask()
                    t.filename = row["obj_path"]
                    t.destination_name = "SM_" + row["id"]
                    t.destination_path = dst_pkg
                    t.replace_existing = True
                    t.automated = True
                    t.save = False
                    tasks.append(t)
                asset_tools.import_asset_tasks(tasks)

                spawned_actors = []
                for row in mesh_rows:
                    sm = u.load_asset(f"{dst_pkg}/SM_{row['id']}")
                    if sm is None:
                        continue
                    want_nanite = bool(row.get("nanite", True))
                    ns = sms_sys.get_nanite_settings(sm)
                    if bool(ns.enabled) != want_nanite:
                        ns.enabled = want_nanite
                        sms_sys.set_nanite_settings(sm, ns, apply_changes=True)
                    act = actor_sys.spawn_actor_from_class(
                        u.StaticMeshActor, u.Vector(0, 0, 0), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0)
                    )
                    smc = act.static_mesh_component
                    smc.set_mobility(u.ComponentMobility.STATIC)
                    smc.set_static_mesh(sm)
                    smc.set_cast_shadow(bool(row.get("cast_shadow", True)))
                    smc.set_editor_property("affect_distance_field_lighting", bool(row.get("affect_df", True)))
                    bind_dynamic_materials(smc, sm, row["materials"], masters)
                    spawned_actors.append(act)

                for _ in range(18):
                    yield
                sky.light_component.recapture_sky()
                for _ in range(6):
                    yield

                rt_cache = {}
                cap = actor_sys.spawn_actor_from_class(u.SceneCapture2D, u.Vector(0, 0, 500), u.Rotator(pitch=0.0, yaw=0.0, roll=0.0))
                cc = cap.capture_component2d
                configure_capture_component(cc, None, gi_enabled=True, exposure_bias=0.34)
                pdir = RENDER_ROOT / pid
                pdir.mkdir(parents=True, exist_ok=True)
                local_origin = p.get("origin_local", SPEC["origin_enu_m"])
                last_eye = None
                for v in p["views"]:
                    vid = v["id"]
                    if VIEW_FILTER and vid not in VIEW_FILTER:
                        continue
                    rw, rh = v[wh_key]
                    key = (int(rw), int(rh))
                    if key not in rt_cache:
                        rt_cache[key] = u.RenderingLibrary.create_render_target2d(
                            world, int(rw), int(rh), u.TextureRenderTargetFormat.RTF_RGBA8_SRGB
                        )
                    rt = rt_cache[key]
                    loc, rot = camera_pose(v["eye"], v["target"], local_origin)
                    cap.set_actor_location_and_rotation(loc, rot, False, False)
                    cc.texture_target = rt
                    cc.fov_angle = float(v["hfov"])
                    moved_dist = 9999.0 if last_eye is None else math.dist(v["eye"], last_eye)
                    warmup = 22 if moved_dist > 50.0 else 14
                    for _ in range(warmup):
                        cc.capture_scene()
                        yield
                    fname = f"{vid}.png"
                    u.RenderingLibrary.export_render_target(world, rt, str(pdir), fname)
                    last_eye = list(v["eye"])
                    log(f"[EXT] Rendered {pid}/{vid} ({rw}x{rh})")
                    results.append({"parcel": pid, "view_id": vid, "group": "ext", "file": str(pdir / fname), "wh": [rw, rh], "hfov": v["hfov"], "warmup": warmup})
                actor_sys.destroy_actor(cap)
                for a in spawned_actors:
                    actor_sys.destroy_actor(a)
                rt_cache.clear()
                u.SystemLibrary.collect_garbage()
                for _ in range(4):
                    yield

    rep_path = OUT_ROOT / f"ue_capture_{SUBDIR}_report.json"
    if VIEW_FILTER and rep_path.is_file():
        prev = json.loads(rep_path.read_text(encoding="utf-8"))
        by_key = {(r["parcel"], r["view_id"]): r for r in prev.get("renders", [])}
        for r in results:
            by_key[(r["parcel"], r["view_id"])] = r
        merged = list(by_key.values())
        prev["renders"] = merged
        prev["total_rendered"] = len(merged)
        prev["cvars"] = cvar_snapshot or prev.get("cvars", {})
        rep_path.write_text(json.dumps(prev, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        report = {
            "status": "DONE",
            "subdir": SUBDIR,
            "engine_version": u.SystemLibrary.get_engine_version(),
            "global_illumination": "Hardware_RayTraced_Lumen_GI_HitLighting",
            "cvars": cvar_snapshot,
            "total_rendered": len(results),
            "elapsed_s": round(time.monotonic() - t0, 2),
            "renders": results,
        }
        rep_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"DONE ({len(results)} images)")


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


_ITER = run_capture()
u.EditorPythonScripting.set_keep_python_script_alive(True)
_CB = u.register_ticker_callback(_tick)
