"""UE Editor entry point, restricted to the dedicated demo project."""

import json
import os
import sys
import traceback
from pathlib import Path

import unreal as ue

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src/autosim2/citygen/ue_scripts"))
import assemble_and_render as kit  # noqa: E402

job = json.loads(Path(os.environ["AUTOSIM2_CITYGEN_JOB"]).read_text("utf-8"))
path = Path(job["scene_json"])
scene = json.loads(path.read_text("utf-8"))
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
target = "/Game/CityGen/Maps/PingjiangDemo"
tag = "AS2_Pingjiang_Pilot"
views = job["views"]


def load():
    if not levels.load_level(target) or editor.get_editor_world().get_path_name().split(".")[0] != target:
        raise RuntimeError("Map load failed")


def start():
    if (
        Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
        != (root / "ue/PingjiangDemo").resolve()
    ):
        raise RuntimeError("Run only in ue/PingjiangDemo")
    if os.getenv("AS2_DEMO_REPLAY") != "1":
        if ue.EditorAssetLibrary.does_asset_exist(target):
            load()
            for actor in actors.get_all_level_actors():
                if (
                    tag in actor.tags
                    and kit.GENERATED_TAG in actor.tags
                    and actor.get_path_name().startswith(target + ".")
                ):
                    if not actors.destroy_actor(actor):
                        raise RuntimeError("Cannot remove old generated actor")
        elif not levels.new_level(target):
            raise RuntimeError("Map creation failed")
        base = "/Game/CityGen/suzhou/Pingjiang"
        masters = kit.ensure_master_materials(with_leaves=True)
        tex = kit.import_textures(scene, path.parent, base)
        meshes = kit.import_meshes(scene, path.parent, base)
        mats = kit.build_material_instances(scene, "final", masters, tex, base)
        if len(meshes) != len(scene["custom_meshes"]) or len(tex) != len(scene["textures"]):
            raise RuntimeError("Mesh or texture missing")
        known = set(actors.get_all_level_actors())
        kit.spawn_lighting_and_backdrop(actors, scene, "final", mats)
        kit.spawn_scene_actors(actors, scene, meshes, mats)
        kit.spawn_level_cameras(actors, scene)
        for a in actors.get_all_level_actors():
            if a in known or kit.GENERATED_TAG not in a.tags:
                continue
            a.tags = list(a.tags) + [tag]
            label = a.get_actor_label()
            if label.startswith("CityGen_SkyFill") or label == "CityGen_GroundBounceLight":
                a.light_component.set_intensity(a.light_component.intensity * 0.48)
            if label == "CityGen_SunLight":
                a.light_component.set_editor_property("light_source_angle", 1.75)
            if label == "Cam_Hero":
                a.set_editor_property("auto_activate_for_player", ue.AutoReceiveInput.PLAYER0)
                editor.set_level_viewport_camera_info(a.get_actor_location(), a.get_actor_rotation())
            if label.startswith("Cam_"):
                camera = a.get_cine_camera_component()
                post = camera.get_editor_property("post_process_settings")
                for k, v in dict(
                    auto_exposure_method=ue.AutoExposureMethod.AEM_BASIC,
                    auto_exposure_min_brightness=1.0,
                    auto_exposure_max_brightness=1.0,
                    auto_exposure_bias=scene["lighting"]["exposure_bias"],
                    bloom_intensity=0.12,
                    vignette_intensity=0.08,
                ).items():
                    post.set_editor_property("override_" + k, True)
                    post.set_editor_property(k, v)
                camera.set_editor_property("post_process_settings", post)
        if not levels.save_current_level():
            raise RuntimeError("Map save failed")
        ue.EditorAssetLibrary.save_directory("/Game/CityGen", only_if_is_dirty=True, recursive=True)
    load()
    own = [a for a in actors.get_all_level_actors() if tag in a.tags]
    labels = [a.get_actor_label() for a in own]
    if len(set(labels)) != len(labels) or not all("Cam_" + v in labels for v in views):
        raise RuntimeError(str(labels))
    for a in own:
        if isinstance(a, ue.SkyLight):
            a.light_component.recapture_sky()
    return labels


def report(**extra):
    info = dict(
        ue_map_path=target,
        views=views,
        frame_count=128,
        labels=labels,
        duplicate_actor_labels=[],
        reloaded_ok=True,
        **extra,
    )
    Path(job["report_path"]).write_text(json.dumps(info, indent=2), encoding="utf-8")


labels = start()


def capture():
    for i in range(45):
        yield
    for view in views:
        cc, cap, rt, world = kit.render_views(
            actors,
            scene,
            [view],
            "final",
            job["raw_output_dir"],
            job["render_width"],
            job["render_height"],
            defer_single=True,
        )
        for i in range(128):
            cc.capture_scene()
            if i in (0, 63, 127):
                ue.log("AS2_DEMO " + view + " tick " + str(i + 1))
            yield
        ue.RenderingLibrary.export_render_target(world, rt, job["raw_output_dir"], view + ".png")
        actors.destroy_actor(cap)
        yield
    report(ok=True)


def tick(dt):
    try:
        next(frames)
        return True
    except StopIteration:
        pass
    except Exception:
        report(ok=False, error=traceback.format_exc())
        ue.log_error(traceback.format_exc())
    ue.EditorPythonScripting.set_keep_python_script_alive(False)
    return False


frames = capture()
ue.EditorPythonScripting.set_keep_python_script_alive(True)
callback = ue.register_ticker_callback(tick)
