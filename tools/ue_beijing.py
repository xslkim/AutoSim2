"""UE Editor entry point, Beijing maps in AutoSim2City."""

import json
import math
import os
import sys
import traceback
from pathlib import Path

import unreal as ue

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src/autosim2/citygen/ue_scripts"))
import a1_playback  # noqa: E402
import a1_motion  # noqa: E402
import a1_arrival  # noqa: E402
import a1_intervals  # noqa: E402
import assemble_and_render as kit  # noqa: E402

job = json.loads(Path(os.environ["AUTOSIM2_CITYGEN_JOB"]).read_text("utf-8"))
path = Path(job["scene_json"])
scene = json.loads(path.read_text("utf-8"))
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
project = "AutoSim2City"
lane = os.environ["AS2_LANE"]
allowed = {"BJ": "Beijing_Yizhuang_01", "A1": "Beijing_Rongjing_A1", "Fit": "A1_Study"}
if lane not in allowed or scene["level_name"] != allowed[lane]:
    raise RuntimeError("Unknown project package or level")
if lane == "BJ" and os.getenv("AS2_REPLAY") != "1":
    raise RuntimeError("The imported BJ map is read only")
kit.BASE_CONTENT_ROOT = base = "/Game/CityGen/" + lane
target = base + "/Maps/" + scene["level_name"]
if target != os.environ["AS2_MAP"] or not path.resolve().is_relative_to(root/"outputs"):
    raise RuntimeError("Scene or map mismatch")
tag = "AS2_" + lane.upper() + "_Pilot"
marker = "Keep_Manual_" + lane.upper()
look = "gray" if job["look"] == "gray" else "final"
checkpoint = Path(job["raw_output_dir"]).parent/"checkpoints"
checkpoint.mkdir(exist_ok=True)
measure = []
mesh_stats = {}
total_scene_triangles = 0
capture_tick_dt_ms = []
last_tick_dt = 0.0
roughness_bindings = {}
views = job["views"]


def load():
    if not levels.load_level(target) or editor.get_editor_world().get_path_name().split(".")[0] != target:
        raise RuntimeError("Map load failed")


def add_shop_lights():
    for i,spec in enumerate(scene.get("r09_local_lights",[])):
        e,n,z = spec["position_en_m"]
        obj=actors.spawn_actor_from_class(ue.RectLight,ue.Vector(100.*e,-100.*n,100.*z),
                                        ue.Rotator(pitch=-90.,yaw=-31.7,roll=0.))
        obj.set_actor_label(f"R09_Interior_{i:02d}")
        obj.tags=[kit.GENERATED_TAG]
        c=obj.get_component_by_class(ue.RectLightComponent)
        c.set_mobility(ue.ComponentMobility.MOVABLE)
        c.set_cast_shadows(bool(spec.get("r33_cast", False)))
        if spec.get("r33_cast"):
            ue.log("AS2_SHADOW_LOCAL "+str(i))
        for k,v in dict(intensity_units=ue.LightUnits.LUMENS,use_temperature=True,
                        temperature=float(spec["kelvin"]),source_width=125.,source_height=54.,
                        attenuation_radius=100.*spec["radius_m"],specular_scale=.2).items():
            c.set_editor_property(k,v)
        c.set_intensity(float(spec["lumens"]))
    if scene.get("r09_local_lights"):
        ue.log("AS2_LOCAL_LIGHTS %d" % len(scene["r09_local_lights"]))


def wheel_shadows(c):
    # Update the moving wheel silhouette independently of the body.
    policy=getattr(getattr(ue,"ShadowCacheInvalidationBehavior",None),"ALWAYS",None)
    if policy is not None:
        c.set_editor_property("shadow_cache_invalidation_behavior",policy)
        return "always"
    return "auto"


def north_pose(rig, index, frame):
    """One ENU to UE conversion shared by the editor track and capture."""
    part = rig["parts"][index]
    sample = rig["poses"][frame % (len(rig["poses"])-1)]
    east, north, bearing = sample[:3]
    pitch, turn = sample[1+2*index:3+2*index] if index else (0.,0.)
    az = math.radians(bearing)
    x,y = part["xy"]
    e = east + math.sin(az)*x + math.cos(az)*y
    n = north + math.cos(az)*x - math.sin(az)*y
    return 100.*e, -100.*n, 100.*part["z"], pitch, bearing-90.+turn


def setup_traffic():
    """Drive the sequence in Play mode, using the offline 21s trajectories at a slower pace."""
    if not scene.get("r06_traffic"):
        return
    by_name = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    folder = base + "/Sequences"
    looping = bool(scene.get("r12_loop_s"))
    seq_name = "R12_A1Loop" if looping else "R08_A1Movement" if scene.get("r08_walkers") else "R06_RongjingTraffic"
    seq_path = folder + "/" + seq_name
    if ue.EditorAssetLibrary.does_asset_exist(seq_path):
        seq = ue.load_asset(seq_path)
        if not isinstance(seq,ue.LevelSequence):
            raise RuntimeError("Unexpected sequence asset")
        for binding in seq.get_bindings():
            binding.remove()
    else:
        seq = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            seq_name, folder, ue.LevelSequence, ue.LevelSequenceFactoryNew())
    seq.set_display_rate(ue.FrameRate(24, 1))
    seq.set_playback_start(0)
    last=round(24*scene["r12_loop_s"]) if looping else 864
    # The cycle ends on the first pose of the next cycle. Never dwell on it.
    seq.set_playback_end(last if looping else last+1)
    moving_wheels={v["id"] for k in ("r08_wheels","r17_wheels") for v in scene.get(k,())}
    moving_wheels.update(p["id"] for ext in scene.get("r27_extensions",()) for p in ext["parts"] if p["radius"])
    moving_wheels.update(p["id"] for rig in scene.get("r39_north",()) for p in rig["parts"] if p["radius"])
    def bind(actor):
        actor.static_mesh_component.set_mobility(ue.ComponentMobility.MOVABLE)
        if scene.get("r22_road") and actor.get_actor_label() in moving_wheels:
            if wheel_shadows(actor.static_mesh_component)!="always":
                raise RuntimeError("UE did not expose dynamic shadow invalidation")
        pos,rot,sc=actor.get_actor_location(),actor.get_actor_rotation(),actor.get_actor_scale3d()
        section = seq.add_possessable(actor).add_track(ue.MovieScene3DTransformTrack).add_section()
        section.set_range(0,last+1)
        channels = section.get_channels_by_type(ue.MovieSceneScriptingDoubleChannel)
        if len(channels)<9:
            raise RuntimeError("Incomplete transform for "+actor.get_actor_label())
        for ch,v in zip(channels,(pos.x,pos.y,pos.z,rot.roll,rot.pitch,rot.yaw,sc.x,sc.y,sc.z)):
            ch.set_default(v)
        return channels, pos

    linear=ue.MovieSceneKeyInterpolation.LINEAR
    cars={c["id"]:c for c in scene["r06_traffic"]}
    props={p["id"]:p for p in scene["props"]}
    for name,actor_id in scene.get("r18_signals",{}).items():
        channels,pos=bind(by_name[actor_id])
        previous=None
        for tick in range(49):
            z=0. if name in a1_intervals.indicators(tick, bool(scene.get("r21_pairs"))) else -4000.
            if previous!=z:
                channels[2].add_key(ue.FrameNumber(tick*24),z,interpolation=ue.MovieSceneKeyInterpolation.CONSTANT)
            previous=z
    if scene.get("r18_signals"):
        ue.log("AS2_SIGNALS "+str(len(scene["r18_signals"])))
    for rig in scene.get("r39_north",()):
        if last+1 != len(rig["poses"]):
            raise RuntimeError("Unexpected northbound cycle length")
        for j,part in enumerate(rig["parts"]):
            channels,pos = bind(by_name[part["id"]])
            for f in rig["keys"]:
                mode = ue.MovieSceneKeyInterpolation.CONSTANT if f == rig["cut"]-1 else linear
                x,y,z,pitch,yaw = north_pose(rig,j,f)
                key = ue.FrameNumber(f)
                for k,v in ((0,x),(1,y),(5,yaw)):
                    channels[k].add_key(key,v,interpolation=mode)
                if part["radius"]:
                    channels[4].add_key(key,pitch,interpolation=mode)
        ue.log("AS2_NORTH " + rig["id"] + " cut=" + str(rig["cut"]))
    for item in scene["r06_traffic"]+(scene.get("r08_wheels",[])+scene.get("r17_wheels",[])):
        channels,pos = bind(by_name[item["id"]])
        car=cars[item.get("car",item["id"])]
        vel=car["velocity_en_mps"]
        planned=car.get("plan") is not None
        frames=a1_intervals.keyframes(car,last) if planned else a1_playback.position_keys(car,last)
        for f,sec,hold in frames:
            mode=ue.MovieSceneKeyInterpolation.CONSTANT if hold else linear
            key=ue.FrameNumber(f)
            if car.get("axis")=="HD" or "r36_curve" in car:
                parent=props[car["id"]]
                xy=props[item["id"]]["position_en_m"]
                e,n,turn,sec=a1_intervals.position(car,f/24.,xy,parent["position_en_m"],"radius_m" in item)
                for k,v in ((0,100.*e),(1,-100.*n),(5,parent["bearing_deg"]-90.+turn)):
                    channels[k].add_key(key,v,interpolation=mode)
            else:
                for k,v,delta in [(0,pos.x,100.*vel[0]),(1,pos.y,-100.*vel[1])]:
                    channels[k].add_key(key,v+sec*delta,interpolation=mode)
            if "radius_m" in item:
                angle=a1_motion.wheel_pitch(vel,item["radius_m"],sec)
                channels[4].add_key(key,angle,interpolation=mode)
    if scene.get("r38_crossers"):
        import a1_r38_exchange
        a1_r38_exchange.sequence(ue,scene,actors,by_name,folder,[kit.GENERATED_TAG,tag,"traffic"])
    for w in scene.get("r08_walkers",[]):
        if w["id"] in scene.get("r38_crossers",{}).get("pairs",{}):
            continue
        bindings={name:bind(by_name[w["id"]+"_"+name])[0] for name in a1_motion.parts(w)}
        # Full-rate positional keys keep shoes still in world space during stance.
        for f in range(last+1):
            key=ue.FrameNumber(f)
            for name,(e,n,z,pitch,brg) in a1_motion.sample(w,f/24.).items():
                ch=bindings[name]
                for k,v in ((0,100.*e),(1,-100.*n),(2,100.*z),(4,pitch),(5,brg-90.)):
                    ch[k].add_key(key,v,interpolation=linear)
        ue.log("AS2_GAIT "+w["id"])
    if scene.get("r27_extensions"):
        import a1_r27_traffic
        a1_r27_traffic.sequence(ue,scene,props,cars,bind,by_name,last)
    if scene.get("r30_waiters"):
        import a1_r30_attention
        a1_r30_attention.sequence(ue,scene,by_name,bind,last)
    if scene.get("r17_metro"):
        spec=scene["r17_metro"]
        channels,pos=bind(by_name[spec["id"]])
        reset=round(24*(spec["period_s"]-spec["phase_s"]))
        for f in range(last+1):
            mode=ue.MovieSceneKeyInterpolation.CONSTANT if f==reset-1 else linear
            dx,dy=a1_arrival.relative_cm(spec,f/24.)
            for index,value in enumerate((pos.x+dx,pos.y+dy)):
                channels[index].add_key(ue.FrameNumber(f),value,interpolation=mode)
        ue.log("AS2_METRO frames=%d reset=%d"%(last,reset))
    if scene.get("r41_brakes"):
        import a1_r41_lamps
        a1_r41_lamps.bind(ue,scene["r41_brakes"],by_name,seq,last)
    # Short rail shot in game. No camera cuts: user-chosen camera overrides still work.
    cam=by_name["Cam_Crossing"]
    cam.root_component.set_mobility(ue.ComponentMobility.MOVABLE)
    pos,rot=cam.get_actor_location(),cam.get_actor_rotation()
    section=seq.add_possessable(cam).add_track(ue.MovieScene3DTransformTrack).add_section()
    section.set_range(0,last+1)
    channels=section.get_channels_by_type(ue.MovieSceneScriptingDoubleChannel)
    yaw=math.radians(58.3)
    for i,v in enumerate([pos.x,pos.y,pos.z,rot.roll,rot.pitch,rot.yaw,1.,1.,1.]):
        channels[i].set_default(v)
    travel,turn=scene.get("dolly_delta",[25.8,20.])
    for k,v,delta in [(0,pos.x,100*travel*math.sin(yaw)),(1,pos.y,-100*travel*math.cos(yaw)),(5,rot.yaw,turn)]:
        for f in (range(0,last+1,4) if looping else (0,last)):
            t=a1_playback.dolly_key(f,last) if looping else f/last
            channels[k].add_key(ue.FrameNumber(f),v+t*delta,interpolation=linear)
    seq_actor = actors.spawn_actor_from_class(ue.LevelSequenceActor,ue.Vector(0,0,0))
    seq_actor.set_actor_label("R06_TrafficSequence")
    seq_actor.tags=[kit.GENERATED_TAG,tag,"traffic"]
    seq_actor.set_sequence(seq)
    playback=seq_actor.get_editor_property("playback_settings")
    playback.set_editor_property("auto_play",True)
    playback.set_editor_property("pause_at_end",not looping)
    if looping:
        loops=playback.get_editor_property("loop_count")
        loops.set_editor_property("value",-1)
        playback.set_editor_property("loop_count",loops)
    seq_actor.set_editor_property("playback_settings",playback)
    if not ue.EditorAssetLibrary.save_loaded_asset(seq,False):
        raise RuntimeError("Unable to save traffic sequence")
    ue.log("AS2_SEQUENCE saved %d bindings" % len(seq.get_bindings()))
    if looping:
        ue.log("AS2_LOOP frames=%d cycles=%d" % (last,playback.get_editor_property("loop_count").get_editor_property("value")))


def traffic_samples():
    by_name={a.get_actor_label():a for a in actors.get_all_level_actors()}
    return [(by_name[car["id"]], by_name[car["id"]].get_actor_location(), *car["velocity_en_mps"])
            for car in scene.get("r06_traffic",[])]


def start():
    mi_cache=None
    global total_scene_triangles
    if (
        Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
        != (root / "ue" / project).resolve()
    ):
        raise RuntimeError("Wrong project")
    if os.getenv("AS2_REPLAY") != "1":
        if ue.EditorAssetLibrary.does_asset_exist(target):
            load()
            if not any(a.get_actor_label() == marker and "ManualLayer" in a.tags
                       for a in actors.get_all_level_actors()):
                raise RuntimeError("Refusing to edit a map without its ownership marker")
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
        if not any(a.get_actor_label() == marker for a in actors.get_all_level_actors()):
            guard = actors.spawn_actor_from_class(ue.TargetPoint, ue.Vector(0,0,-500))
            guard.set_actor_label(marker)
            guard.tags = ["ManualLayer"]

        reuse=None
        if lane=="A1" and look=="final" and scene.get("r14_meshes"):
            import a1_imports
            for spec in scene["custom_meshes"]:
                if spec["id"] in scene["nanite_meshes"] and a1_imports.sections(spec,path.parent)>64:
                    raise RuntimeError("Nanite section budget exceeded for "+spec["id"])
            reuse=a1_imports.prepare(scene,path.parent,ue)
        def sync(group, importer):
            if not reuse:
                return importer(scene,path.parent,base)
            keep=reuse[group]
            fresh=[item for item in scene[group] if item["id"] not in keep]
            return {**keep,**importer({**scene,group:fresh},path.parent,base)}
        tex = sync("textures",kit.import_textures)
        default_rough = next((tex[m["roughness_texture_id"]] for m in scene["materials"].values()
                              if m.get("roughness_texture_id")), None)
        masters = kit.ensure_master_materials(with_leaves=True, roughness_default=default_rough,
            foliage=any(k=="r09_leaf" or v.get("r25_foliage") for k,v in scene["materials"].items()),
            mineral=scene.get("r16_grain",False),finishes=bool(scene.get("r25_finishes")))
        meshes = sync("custom_meshes",kit.import_meshes)
        if lane=="A1" and look=="final" and scene.get("r14_meshes"):
            import a1_mi_reuse
            mi_cache=a1_mi_reuse.Cache(ue,kit,scene,reuse,a1_imports)
        mats = kit.build_material_instances(scene,look,masters,tex,base,mi_cache=mi_cache)
        # Keep opacity masks in clay views; untextured leaf cards would block the cameras.
        if look == "gray":
            masks={k:v for k,v in scene["materials"].items() if v.get("masked")}
            if masks:
                mats.update(kit.build_material_instances({"materials":masks},"final",masters,tex,base))
        if len(meshes) != len(scene["custom_meshes"]) or len(tex) != len(scene["textures"]):
            raise RuntimeError("Mesh or texture missing")
        known = set(actors.get_all_level_actors())
        kit.spawn_lighting_and_backdrop(actors, scene, look, mats)
        kit.spawn_scene_actors(actors, scene, meshes, mats)
        kit.spawn_level_cameras(actors, scene)
        add_shop_lights()
        for a in actors.get_all_level_actors():
            if a in known or kit.GENERATED_TAG not in a.tags:
                continue
            a.tags = list(a.tags) + [tag]
            label = a.get_actor_label()
            if label == "CityGen_SunLight":
                a.light_component.set_editor_property("light_source_angle", float(scene["lighting"].get("source_angle",1.75)))
            if label == "Cam_" + scene.get("opening_camera", "A"):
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
                    color_saturation=ue.Vector4(*([float(scene["lighting"].get("saturation",1.0))]*3),1.0),
                    dynamic_global_illumination_method=ue.DynamicGlobalIlluminationMethod.LUMEN,
                    reflection_method=ue.ReflectionMethod.LUMEN,
                    **scene.get("r54_curblens", {}),
                ).items():
                    post.set_editor_property("override_" + k, True)
                    post.set_editor_property(k, v)
                if scene.get("r09_front_glass"):
                    post.set_editor_property("override_lumen_front_layer_translucency_reflections",True)
                    post.set_editor_property("lumen_front_layer_translucency_reflections",True)
                camera.set_editor_property("post_process_settings", post)
        setup_traffic()
        if scene.get("r37_busglass") or scene.get("r50_eyefilm") or scene.get("r60_train_glass") or scene.get("r67_car_glass"):
            # Preserve the exact parent animation in Sequencer, game and
            # frame-by-frame captures. Paired meshes share their actor origin and scale.
            named = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
            snap = ue.AttachmentRule.SNAP_TO_TARGET
            for link in scene.get("r37_busglass", []) + scene.get("r50_eyefilm", {}).get("spectacles", []) + scene.get("r60_train_glass", []) + scene.get("r67_car_glass", []):
                child, parent = named[link["id"]], named[link["parent"]]
                child.static_mesh_component.set_mobility(ue.ComponentMobility.MOVABLE)
                if not child.attach_to_actor(parent, ue.Name("None"), snap, snap, snap, False):
                    raise RuntimeError("Could not attach glass " + link["id"])
        if not levels.save_current_level():
            raise RuntimeError("Map save failed")
        ue.EditorAssetLibrary.save_directory(base, only_if_is_dirty=True, recursive=True)
    load()
    if os.getenv("AS2_REPLAY")=="1" and scene["lighting"].get("study"):
        from a1_atmosphere import apply_study
        apply_study(actors,scene,ue)
    if scene.get("r09_front_glass"):
        if os.getenv("AS2_VSM_DIAG")=="1" or (
                ((scene.get("r33_angles") and not scene.get("r34_skylight"))
                 or (scene.get("r37_shadow") and not scene.get("r38_crossers"))) and "BridgeEast" in views):
            for key in ("NumPageAreaDiagSlots","LargeInstancePageAreaThreshold"):
                ue.SystemLibrary.execute_console_command(
                    editor.get_editor_world(),"r.Shadow.Virtual.NonNanite."+key+" 32")
            ue.log("AS2_VSM_DIAG")
        # Keep virtual shadows, split the non-Nanite culling batches on the
        # large A1 scene. Avoid excessive per-page work at abrupt camera cuts.
        for option in ("r.Shadow.Virtual.NonNanite.Batch 0","r.Shadow.Virtual.NonNanite.IncludeInCoarsePages 0"):
            ue.SystemLibrary.execute_console_command(editor.get_editor_world(),option)
    if lane == "A1":
        for mid, spec in scene["materials"].items():
            tid = spec.get("roughness_texture_id")
            if not tid:
                continue
            mi = ue.load_asset(f"{base}/Materials/final/MI_final_{mid}")
            tex_asset = ue.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mi, "RoughnessTexture")
            if not tex_asset or tex_asset.get_name() != "T_" + tid or tex_asset.get_editor_property("srgb"):
                raise RuntimeError(f"Missing or non-linear roughness on {mid}")
            roughness_bindings[mid] = tex_asset.get_path_name()
    if scene.get("r12_loop_s"):
        owner=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=="R06_TrafficSequence")
        ps=owner.get_editor_property("playback_settings")
        if ps.get_editor_property("loop_count").get_editor_property("value")!=-1 or not ps.get_editor_property("auto_play"):
            raise RuntimeError("Loop did not survive map reload")
        if scene.get("r38_crossers"):
            other=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=="R38_CrossingSequence")
            playing=other.get_editor_property("playback_settings")
            seq=other.get_sequence()
            if (not playing.get_editor_property("auto_play") or
                    playing.get_editor_property("loop_count").get_editor_property("value")!=-1 or
                    seq.get_playback_end()!=round(24*scene["r38_crossers"]["period_s"])):
                raise RuntimeError("Second crossing did not survive map reload")
            if scene.get("r73_ebike"):
                pairs = scene["r38_crossers"]["pairs"]
                limbs = sum(len(a1_motion.parts(w)) for w in scene["r08_walkers"] if w["id"] in pairs)
                if len(seq.get_bindings()) != limbs + len(scene["r73_ebike"]["ids"]):
                    raise RuntimeError("Rider bindings missing after reload")
            ue.log("AS2_RETURN frames="+str(seq.get_playback_end()))
    guards=[a for a in actors.get_all_level_actors() if a.get_actor_label()==marker and "ManualLayer" in a.tags]
    if len(guards)!=1:
        raise RuntimeError("Missing manual-layer control")
    own = [a for a in actors.get_all_level_actors() if tag in a.tags]
    labels = [a.get_actor_label() for a in own]
    scene_cam_ids = {c["id"] for c in scene.get("cameras", [])}
    if scene.get("r54_curblens") and os.getenv("AS2_REPLAY")!="1":
        count = 0
        for actor in own:
            if not actor.get_actor_label().startswith("Cam_"):
                continue
            post = actor.get_cine_camera_component().get_editor_property("post_process_settings")
            for key, value in scene["r54_curblens"].items():
                if (not post.get_editor_property("override_" + key)
                        or abs(post.get_editor_property(key) - value) > .01):
                    raise RuntimeError("Game camera lost its Lumen override: " + key)
            count += 1
        if count != len(scene_cam_ids):
            raise RuntimeError("Incomplete set of calibrated game cameras")
        ue.log("AS2_LUMEN_CAMERAS " + str(count))
    cams_ok = all(v in scene_cam_ids for v in views) if os.getenv("AS2_REPLAY") == "1" else all("Cam_" + v in labels for v in views)
    if len(set(labels)) != len(labels) or not cams_ok:
        raise RuntimeError(str(labels))
    for a in own:
        if isinstance(a, ue.SkyLight):
            a.light_component.recapture_sky()
    expected={s["id"] for key in ("roads","waterways","landmarks","buildings","props","vegetation") for s in scene.get(key,[])}
    missing=expected-set(labels)
    if missing:
        raise RuntimeError("Missing actors: "+str(missing))
    if scene.get("r41_brakes"):
        import a1_r41_lamps
        a1_r41_lamps.initial(scene["r41_brakes"],{a.get_actor_label():a for a in own})
    if scene.get("r37_busglass") or scene.get("r50_eyefilm") or scene.get("r60_train_glass") or scene.get("r67_car_glass"):
        named = {a.get_actor_label(): a for a in own}
        for link in scene.get("r37_busglass", []) + scene.get("r50_eyefilm", {}).get("spectacles", []) + scene.get("r60_train_glass", []) + scene.get("r67_car_glass", []):
            child, parent = named[link["id"]], named[link["parent"]]
            if child.get_attach_parent_actor() != parent:
                raise RuntimeError("Lost glass attachment " + link["id"])
            root_component = child.static_mesh_component
            p = root_component.get_editor_property("relative_location")
            r = root_component.get_editor_property("relative_rotation")
            scale = root_component.get_editor_property("relative_scale3d")
            delta = (p.x,p.y,p.z,r.pitch,r.yaw,r.roll,scale.x-1.,scale.y-1.,scale.z-1.)
            if max(map(abs, delta)) > 1.e-4:
                raise RuntimeError("Glass transform changed " + str(delta))
            attachment_label = "AS2_EYEGLASS " if link in scene.get("r50_eyefilm", {}).get("spectacles", []) else "AS2_BUSGLASS "
            if link in scene.get("r60_train_glass", []):
                attachment_label = "AS2_TRAIN_GLASS "
            if link in scene.get("r67_car_glass", []):
                attachment_label = "AS2_CAR_GLASS "
            ue.log(attachment_label + link["id"] + " on " + link["parent"])
    for a in own:
        if isinstance(a,ue.StaticMeshActor):
            sm = a.static_mesh_component.static_mesh
            if not sm:
                raise RuntimeError("Empty mesh: "+a.get_actor_label())
            sm_name = sm.get_name()
            try:
                tris = int(sm.get_num_triangles(0))
            except Exception:
                tris = 0
            total_scene_triangles += tris
            if sm_name not in mesh_stats:
                slots = [str(m.material_slot_name) for m in sm.static_materials]
                n_lods = int(sm.get_num_lods()) if hasattr(sm, "get_num_lods") else 1
                lod_tris = [int(sm.get_num_triangles(li)) for li in range(n_lods)]
                mesh_stats[sm_name] = dict(
                    triangles_lod0=tris,
                    num_lods=n_lods,
                    lod_triangles=lod_tris,
                    material_slots=len(slots),
                    slot_names=slots,
                )
        loc=a.get_actor_location()
        rot=a.get_actor_rotation()
        scale=a.get_actor_scale3d()
        measure.append([a.get_actor_label(),loc.x,loc.y,loc.z,rot.pitch,rot.yaw,rot.roll,scale.x,scale.y,scale.z])
    if lane=="A1" and look=="final" and scene.get("r14_meshes") and os.getenv("AS2_REPLAY")!="1":
        import a1_imports
        ue.log("AS2_REUSE_RECORDED %d"%a1_imports.remember(scene,path.parent))
        if mi_cache is not None:
            mi_cache.remember()
    return labels


def report(**extra):
    dt_sorted = sorted(capture_tick_dt_ms)
    tick_summary = {}
    if dt_sorted:
        n = len(dt_sorted)
        tick_summary = dict(
            samples=n,
            min_ms=round(dt_sorted[0], 2),
            median_ms=round(dt_sorted[n // 2], 2),
            p90_ms=round(dt_sorted[min(n - 1, int(n * 0.9))], 2),
            mean_ms=round(sum(dt_sorted) / n, 2),
            note="Editor SceneCapture2D non-export tick delta (ms); not a packaged interactive game FPS benchmark",
        )
    info = dict(
        ue_map_path=target,
        roughness_bindings=roughness_bindings,
        spawned_scene_actors=len(labels),
        total_defined_materials=len(scene.get("materials", {})),
        total_scene_triangles_lod0=total_scene_triangles,
        mesh_stats=mesh_stats,
        editor_scenecapture2d_tick_ms=tick_summary,
        views=views,
        frame_count=128,
        labels=sorted(labels),
        transforms=sorted(measure),
        manual_control=marker,
        ticks=[64,96,128],
        duplicate_actor_labels=[],
        reloaded_ok=True,
        **extra,
    )
    Path(job["report_path"]).write_text(json.dumps(info, indent=2), encoding="utf-8")


labels = start()


def capture_walk():
    """Continuous inspection track rendered from the loaded level, not a real-time benchmark."""
    folder = Path(job["raw_output_dir"]).parent / "sequence"
    folder.mkdir(exist_ok=True)
    cc, cap, rt, world = kit.render_views(actors, scene, ["A1"], "final", job["raw_output_dir"],
                                         job["render_width"], job["render_height"], defer_single=True)
    path_samples = []
    cc.fov_angle = 74.0
    for i in range(-64, 768):
        t = max(0, i) / 767
        # A gently decelerating approach with a short lateral move on the landing.
        x = min(1., t / .89)
        k = 1.5*x - .5*x*x*x
        side = max(0., (t - .89)/.11)
        side = side*side*(3-2*side)
        e, n = 52.0 + 63.84*k - 1.99*side, 16.4 + 3.4*k - .22*side
        yaw = math.degrees(math.atan2(n-4.9, 116.9-e))
        pitch = 3.8 + 2.6*math.sin(math.pi*k)
        cap.set_actor_location_and_rotation(ue.Vector(100*e, -100*n, 176),
                                            ue.Rotator(pitch=pitch, yaw=yaw, roll=0), False, True)
        cc.capture_scene()
        yield
        if i >= 0:
            ue.RenderingLibrary.export_render_target(world, rt, str(folder), f"{i:04d}.png")
            path_samples.append([i, e, n, 1.76, yaw, pitch])
    ue.RenderingLibrary.export_render_target(world, rt, job["raw_output_dir"], "A1.png")
    (folder.parent / "route.json").write_text(json.dumps(path_samples), encoding="utf-8")
    actors.destroy_actor(cap)
    report(ok=True, sequence_frames=len(path_samples), sequence_fps=24)


def capture_bike_walk():
    """Short 240-frame (10s @ 24fps) sidewalk inspection pass along Group A bikes toward Exit A1."""
    folder = Path(job["raw_output_dir"]).parent / "sequence"
    folder.mkdir(exist_ok=True)
    cc, cap, rt, world = kit.render_views(actors, scene, [views[0]], "final", job["raw_output_dir"],
                                          job["render_width"], job["render_height"], defer_single=True)
    path_samples = []
    cc.fov_angle = 72.0
    # Station basis ST_CENTER=(148.2, -46.4), ST_BRG=147.8 deg
    st_cx, st_cy = 148.2, -46.4
    sn, cs = math.sin(math.radians(147.8)), math.cos(math.radians(147.8))

    def st_en(u, r):
        return (st_cx + u * sn + r * cs, st_cy + u * cs - r * sn)

    def bezier4(p0, p1, p2, p3, s_val):
        m = 1.0 - s_val
        return (m**3) * p0 + 3.0 * (m**2) * s_val * p1 + 3.0 * m * (s_val**2) * p2 + (s_val**3) * p3

    total_frames = 288
    for i in range(-48, total_frames):
        t_raw = max(0.0, i) / (total_frames - 1)
        s = (t_raw * t_raw * (3.0 - 2.0 * t_raw)) * 0.35 + t_raw * 0.65
        # Smooth cubic Bezier along SW sidewalk past Group A bikes, rounding the A1 plaza corner to face Exit A1
        u = bezier4(-35.5, -49.5, -72.0, -74.0, s)
        r = bezier4(25.6, 25.4, 22.0, 3.2, s)
        e, n = st_en(u, r)

        tu = bezier4(-47.5, -61.5, -61.0, -60.6, s)
        tr = bezier4(18.0, 13.5, 3.5, 0.0, s)
        tz = bezier4(1.40, 2.55, 2.95, 2.85, s)
        te, tn = st_en(tu, tr)
        de, dn = te - e, tn - n
        brg = (math.degrees(math.atan2(de, dn)) + 360.0) % 360.0
        ue_yaw = brg - 90.0
        pitch = math.degrees(math.atan2(tz - 1.76, math.hypot(de, dn)))

        cap.set_actor_location_and_rotation(ue.Vector(100.0 * e, -100.0 * n, 176.0),
                                            ue.Rotator(pitch=pitch, yaw=ue_yaw, roll=0.0), False, True)
        cc.capture_scene()
        yield
        if i >= 0:
            ue.RenderingLibrary.export_render_target(world, rt, str(folder), f"{i:04d}.png")
            path_samples.append([i, round(e, 4), round(n, 4), 1.76, round(brg, 3), round(pitch, 3)])
    ue.RenderingLibrary.export_render_target(world, rt, job["raw_output_dir"], views[0] + ".png")
    (folder.parent / "route.json").write_text(json.dumps(path_samples), encoding="utf-8")
    actors.destroy_actor(cap)
    report(ok=True, sequence_frames=len(path_samples), sequence_fps=24)


def capture_walk_15():
    """Deterministic 1.5 m/s, 24fps, HFOV 72 deg capture along the selected JSON route."""
    folder = Path(job["raw_output_dir"]).parent / "sequence"
    if os.environ.get("AS2_WALK15_SCRATCH"):
        scratch = Path(os.environ["AS2_WALK15_SCRATCH"]).resolve()
        if scratch.parent != folder.parent.resolve() or not scratch.name.startswith("take_") or not scratch.is_dir():
            raise ValueError("Invalid capture scratch path")
        folder = scratch
    folder.mkdir(exist_ok=True)
    route_file = Path(os.environ["AS2_WALK15_ROUTE"])
    rows = json.loads(route_file.read_text("utf-8"))
    start_f = int(os.environ.get("AS2_WALK15_START", "0"))
    end_f = int(os.environ.get("AS2_WALK15_END", str(len(rows))))
    cc, cap, rt, world = kit.render_views(actors, scene, [views[0]], "final", job["raw_output_dir"],
                                          job["render_width"], job["render_height"], defer_single=True)
    cc.fov_angle = 72.0
    path_samples = []
    movers=traffic_samples() if route_file.name in ("street_route.json","traffic_route.json","bridge_route.json","commuter_route.json","hongda_route.json","drive_route.json","junction_route.json","pedestrian_route.json","plaza_route.json","approach_route.json","portrait_route.json","retail_route.json","stop_route.json","turn_route.json","forecourt_route.json","queue_route.json","rail_route.json","sweep_route.json","refuge_route.json","signwalk_route.json","stopline_route.json","shopwalk_route.json","axis_route.json","foredrive_route.json","westwalk_route.json") else []
    if route_file.name in ("drive_route.json","approach_route.json"):
        cc.fov_angle=84.0
    elif route_file.name=="portrait_route.json":
        cc.fov_angle=49.0
    elif route_file.name=="retail_route.json":
        cc.fov_angle=93.0
    elif route_file.name=="stop_route.json":
        cc.fov_angle=79.0
    elif route_file.name=="turn_route.json":
        cc.fov_angle=87.6
    elif route_file.name=="forecourt_route.json":
        cc.fov_angle=78.5
    elif route_file.name=="rail_route.json":
        cc.fov_angle=55.2
    elif route_file.name=="axis_route.json":
        cc.fov_angle=65.7046
    elif route_file.name=="foredrive_route.json":
        cc.fov_angle=84.0
    elif route_file.name=="westwalk_route.json":
        cc.fov_angle=77.4386
    elif route_file.name=="signwalk_route.json":
        cc.fov_angle=52.8
    elif route_file.name=="queue_route.json":
        cc.fov_angle=69.
    shadow_mode=os.getenv("AS2_WHEEL_PROBE","")
    if shadow_mode=="uncached":
        ue.SystemLibrary.execute_console_command(world,"r.Shadow.Virtual.Cache 0")
    moving_parts={}
    wheels=[]
    walkers=[]
    if movers:
        by_name={a.get_actor_label():a for a in actors.get_all_level_actors()}
        vel={c["id"]:c["velocity_en_mps"] for c in scene["r06_traffic"]}
        for spec in (scene.get("r08_wheels",[])+scene.get("r17_wheels",[])):
            a=by_name[spec["id"]]
            if not shadow_mode and scene.get("r22_road"):
                cached=a.static_mesh_component.get_editor_property("shadow_cache_invalidation_behavior")
                if cached!=ue.ShadowCacheInvalidationBehavior.ALWAYS:
                    raise RuntimeError("Missing dynamic wheel shadow flag "+spec["id"])
                if not wheels:
                    ue.log("AS2_RIM_SHADOW "+str(cached))
            if shadow_mode=="force":
                applied=wheel_shadows(a.static_mesh_component)
                if not wheels:
                    ue.log("AS2_WHEEL_TEST "+applied)
            elif shadow_mode=="omit":
                a.static_mesh_component.set_cast_shadow(False)
            moving_parts[spec["id"]]=a
            wheels.append((a,a.get_actor_location(),a.get_actor_rotation().yaw,
                           vel[spec["car"]],spec["radius_m"]))
        for w in scene.get("r08_walkers",[]):
            parts={part:by_name[w["id"]+"_"+part] for part in a1_motion.parts(w)}
            walkers.append((w,parts))
            moving_parts.update({a.get_actor_label():a for a in parts.values()})
    timetable={c["id"]:c for c in scene.get("r06_traffic",[])}
    props={a["id"]:a for a in scene["props"]}
    links={w["id"]:w["car"] for w in scene.get("r08_wheels",[])+scene.get("r17_wheels",[])}
    indicators=scene.get("r18_signals",{}) if movers else {}
    signals_actual={}
    metro=scene.get("r17_metro") if movers else None
    wait_samples={}
    stationary=movers and scene.get("r30_waiters")
    if stationary:
        import a1_r30_attention
    lamp_samples={}
    spectacles = [(by_name[lens["id"]], by_name[lens["parent"]])
                  for lens in scene.get("r50_eyefilm", {}).get("spectacles", [])] if movers else []
    bulbs=scene.get("r41_brakes",[]) if movers else []
    if bulbs:
        import a1_r41_lamps
        changes={t for row in bulbs for f in row["ticks"] for t in (f,f-1)}
    ebike_samples={}
    ebike = scene.get("r73_ebike") if movers else None
    if ebike:
        import a1_r73_ride
        for uid in ebike["wheels"]:
            c = by_name[uid].static_mesh_component
            if not shadow_mode and c.get_editor_property(
                    "shadow_cache_invalidation_behavior") != ue.ShadowCacheInvalidationBehavior.ALWAYS:
                raise RuntimeError(uid + " wheel shadow invalidation")
    north_samples={}
    northbound = scene.get("r39_north",()) if movers else ()
    for rig in northbound:
        for part in rig["parts"][1:]:
            if not shadow_mode and by_name[part["id"]].static_mesh_component.get_editor_property(
                    "shadow_cache_invalidation_behavior")!=ue.ShadowCacheInvalidationBehavior.ALWAYS:
                raise RuntimeError(part["id"] + " wheel shadow invalidation")
    far_samples={}
    southwest=movers and scene.get("r27_extensions")
    if southwest:
        import a1_r27_traffic
        for rig in scene["r27_extensions"]:
            for part in rig["parts"]:
                if part["radius"] and not shadow_mode:
                    shadow=by_name[part["id"]].static_mesh_component.get_editor_property("shadow_cache_invalidation_behavior")
                    if shadow!=ue.ShadowCacheInvalidationBehavior.ALWAYS:
                        raise RuntimeError(part["id"]+" shadow invalidation")
    metro_samples={}
    pane_samples={}
    car_glazing = {}
    car_links = scene.get("r67_car_glass", []) if movers else []
    car_windows = [(by_name[link["parent"]], by_name[link["id"]], link["id"]) for link in car_links]
    pane_links = scene.get("r60_train_glass",[]) if metro else []
    if pane_links:
        train_windows=by_name[pane_links[0]["id"]]
        if len(pane_links)!=1 or train_windows.get_attach_parent_actor()!=by_name[metro["id"]]:
            raise RuntimeError("Train glazing not attached to the saved metro actor")
    elif route_file.name=="rail_route.json":
        raise RuntimeError("Missing train glazing on rail pass")
    if metro:
        train=by_name[metro["id"]]
        train_origin=train.get_actor_location()
    motion_samples={}
    snapshots={}
    for i in range(start_f - 64, end_f):
        idx = max(start_f, i)
        fr, e, n, ez, brg, pitch = rows[idx]
        seconds=idx/24.
        if indicators and (i==start_f-64 or i==start_f or i%24==0):
            enabled=a1_intervals.indicators(seconds, bool(scene.get("r21_pairs")))
            for label,key in indicators.items():
                a=by_name[key]
                p=a.get_actor_location()
                a.set_actor_location(ue.Vector(p.x,p.y,0. if label in enabled else -4000.),False,True)
            if i>=start_f:
                signals_actual[i]=sorted(k for k,n in indicators.items() if by_name[n].get_actor_location().z>-10.)
        if stationary:
            observe=wait_samples.setdefault(i,{}) if i>=start_f and (i%12==0 or i in (start_f,end_f-1)) else None
            a1_r30_attention.capture(ue,scene,by_name,seconds,observe)
        if southwest:
            snapshot=far_samples.setdefault(i,{}) if i>=start_f and (i%12==0 or i in (start_f,end_f-1)) else None
            a1_r27_traffic.capture(ue,scene,props,timetable,by_name,idx,snapshot)
        if ebike:
            record = ebike_samples.setdefault(i,{}) if i>=start_f and (i%12==0 or i in (start_f,end_f-1)) else None
            a1_r73_ride.capture(ue,by_name,ebike,idx,record)
        for rig in northbound:
            for j,part in enumerate(rig["parts"]):
                actor = by_name[part["id"]]
                x,y,z,pitch_n,yaw_n = north_pose(rig,j,idx)
                rotation = ue.Rotator(pitch=pitch_n,yaw=yaw_n,roll=0.)
                actor.set_actor_location_and_rotation(ue.Vector(x,y,z),rotation,False,True)
                if i>=start_f and (i%12==0 or i in (start_f,end_f-1,rig["cut"]-1,rig["cut"])):
                    p,r = actor.get_actor_location(),actor.get_actor_rotation()
                    north_samples.setdefault(i,{})[part["id"]] = [p.x,p.y,p.z,r.pitch,r.yaw,r.roll]
        for actor,org,ve,vn in movers:
            uid=actor.get_actor_label()
            car=timetable[uid]
            parent=props[uid]
            pe,pn,turn,_=a1_intervals.position(car,seconds,parent["position_en_m"])
            loc=ue.Vector(pe*100.,-pn*100.,org.z)
            if car.get("axis")=="HD" or "r36_curve" in car:
                actor.set_actor_location_and_rotation(loc,ue.Rotator(pitch=0.,yaw=parent["bearing_deg"]-90.+turn,roll=0.),False,True)
            else:
                actor.set_actor_location(loc,False,True)
        if metro:
            dx,dy=a1_arrival.relative_cm(metro,seconds)
            train.set_actor_location(ue.Vector(train_origin.x+dx,train_origin.y+dy,train_origin.z),False,True)
            if i>=start_f and pane_links:
                a,b=train.get_actor_location(),train_windows.get_actor_location()
                error=((a.x-b.x)**2+(a.y-b.y)**2+(a.z-b.z)**2)**.5
                l,r=train.get_actor_rotation(),train_windows.get_actor_rotation()
                turn_error=max(abs((x-y+180.)%360.-180.) for x,y in (
                    (l.pitch,r.pitch),(l.roll,r.roll),(l.yaw,r.yaw)))
                pane_samples[i]=[error,turn_error]
                if error>.05 or turn_error>.01:
                    raise RuntimeError("Drifting metro glazing at frame %d"%i)
            if i>=start_f and (i%12==0 or i in (start_f,end_f-1)):
                loc=train.get_actor_location()
                metro_samples[i]=[loc.x,loc.y,loc.z]
        for actor,org,yaw,vel,radius in wheels:
            uid=actor.get_actor_label()
            car=timetable[links[uid]]
            pe,pn,turn,dt=a1_intervals.position(car,seconds,props[uid]["position_en_m"],
                                                props[car["id"]]["position_en_m"],True)
            pos=ue.Vector(100.*pe,-100.*pn,org.z)
            rot=ue.Rotator(pitch=a1_motion.wheel_pitch(vel,radius,dt),yaw=yaw+turn,roll=0.)
            actor.set_actor_location_and_rotation(pos,rot,False,True)
        for w,parts in walkers:
            for part,(pe,pn,pz,tilt,az) in a1_motion.sample(w,seconds).items():
                rot=ue.Rotator(pitch=tilt,yaw=az-90.,roll=0.)
                parts[part].set_actor_location_and_rotation(ue.Vector(pe*100,-pn*100,pz*100),rot,False,True)
        for lens, head in spectacles:
            offset = lens.get_actor_location() - head.get_actor_location()
            rot, base_rot = lens.get_actor_rotation(), head.get_actor_rotation()
            dr = [rot.pitch-base_rot.pitch, rot.yaw-base_rot.yaw, rot.roll-base_rot.roll]
            if (max(abs(offset.x),abs(offset.y),abs(offset.z)) > .01
                    or max(abs((a+180.)%360.-180.) for a in dr) > .01):
                raise RuntimeError(f"Eyeglass drift on {head.get_actor_label()} at {i}")
        if bulbs:
            a1_r41_lamps.update(bulbs,by_name,idx,i==start_f-64)
            if i>=start_f and (i%12==0 or i in (start_f,end_f-1) or i%1152 in changes):
                lamp_samples[i]=a1_r41_lamps.sample(bulbs,by_name)
        if moving_parts and i>=start_f and (i%12==0 or i in (start_f,end_f-1)):
            if car_windows:
                windows = car_glazing[i] = {}
                for body, glass, uid in car_windows:
                    if glass.get_attach_parent_actor() != body:
                        raise RuntimeError("Car window detached " + uid)
                    p, q = body.get_actor_location(), glass.get_actor_location()
                    delta_cm = ((p.x-q.x)**2 + (p.y-q.y)**2 + (p.z-q.z)**2)**.5
                    a, b = body.get_actor_rotation(), glass.get_actor_rotation()
                    delta_deg = max(abs((x-y+180.) % 360.-180.) for x,y in (
                        (a.pitch, b.pitch), (a.roll, b.roll), (a.yaw, b.yaw)))
                    if delta_cm >= .08 or delta_deg >= .1:
                        raise RuntimeError(f"Car window drift {uid} frame {i}")
                    windows[uid] = [delta_cm, delta_deg]
            sample=motion_samples[i]={}
            for label,actor in moving_parts.items():
                pos,rot=actor.get_actor_location(),actor.get_actor_rotation()
                sample[label]=[pos.x,pos.y,pos.z,rot.pitch,rot.yaw,rot.roll]
        if movers and i in (start_f, (start_f+end_f)//2, end_f-1):
            snapshots[i]=[[a.get_actor_label(),a.get_actor_location().x,a.get_actor_location().y] for a,*_ in movers]
        ue_yaw = float(brg) - 90.0
        cap.set_actor_location_and_rotation(
            ue.Vector(100.0 * float(e), -100.0 * float(n), 100.0 * float(ez)),
            ue.Rotator(pitch=float(pitch), yaw=ue_yaw, roll=0.0),
            False,
            True,
        )
        cc.capture_scene()
        if i >= start_f and last_tick_dt > 0.0:
            capture_tick_dt_ms.append(last_tick_dt * 1000.0)
        yield
        if i >= start_f:
            ue.RenderingLibrary.export_render_target(world, rt, str(folder), f"{int(fr):04d}.png")
            path_samples.append([int(fr), float(e), float(n), float(ez), float(brg), float(pitch)])
    ue.RenderingLibrary.export_render_target(world, rt, job["raw_output_dir"], views[0] + ".png")
    (folder.parent / "route_actual.json").write_text(json.dumps(path_samples), encoding="utf-8")
    actors.destroy_actor(cap)
    report(ok=True, sequence_frames=len(path_samples), sequence_start_frame=start_f,
           sequence_end_frame_exclusive=end_f, sequence_fps=24, route_source=str(route_file), traffic_samples=snapshots, motion_samples=motion_samples, metro_samples=metro_samples, metro_glazing=pane_samples, car_glazing=car_glazing, far_samples=far_samples, north_samples=north_samples, ebike_samples=ebike_samples, lamp_samples=lamp_samples, wait_samples=wait_samples, signals_actual=signals_actual)


def capture():
    for i in range(45):
        yield
    if job["look"] == "walk":
        yield from capture_walk()
        return
    if job["look"] == "bike_walk":
        yield from capture_bike_walk()
        return
    if job["look"] == "walk_15":
        yield from capture_walk_15()
        return
    for view in views:
        cc, cap, rt, world = kit.render_views(
            actors,
            scene,
            [view],
            look,
            job["raw_output_dir"],
            job["render_width"],
            job["render_height"],
            defer_single=True,
        )
        for i in range(128):
            cc.capture_scene()
            if i >= 16 and last_tick_dt > 0.0:
                capture_tick_dt_ms.append(last_tick_dt * 1000.0)
            if i in (63,95) and os.environ.get("AS2_DIAGNOSTICS") == "1":
                ue.RenderingLibrary.export_render_target(world, rt, str(checkpoint), f"{view}_{i+1}.png")
            if i in (0, 63, 95, 127):
                ue.log("AS2_LANE " + view + " tick " + str(i + 1))
            yield
        ue.RenderingLibrary.export_render_target(world, rt, job["raw_output_dir"], view + ".png")
        # Preserve the full-size diagnostic before the base runner tidies the raw directory.
        if os.environ.get("AS2_DIAGNOSTICS") == "1":
            import shutil
            shutil.copyfile(Path(job["raw_output_dir"])/(view+".png"), checkpoint/(view+"_128.png"))
        actors.destroy_actor(cap)
        yield
    report(ok=True)


def tick(dt):
    global last_tick_dt
    last_tick_dt = float(dt)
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
