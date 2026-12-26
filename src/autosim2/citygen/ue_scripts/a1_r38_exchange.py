"""Two pedestrians walk both halves of the crossing instead of trading clothes.

Traffic and the rest of the district repeat every 48 s. The paired walkers
use the same clock but alternate tracks for a full 96 s round trip. Angles
are unwrapped per limb so linear transform channels never spin a full turn.
"""
if __package__:
    from . import a1_motion as motion
else:
    import a1_motion as motion

RATE = 24


def members(scene):
    crew = scene.get("r38_crossers", {})
    pairs = crew.get("pairs", {})
    if not pairs:
        return {}
    assert crew["period_s"] == 2*scene["r12_loop_s"]
    walkers = {w["id"]:w for w in scene["r08_walkers"]}
    for key,mate in pairs.items():
        assert pairs[mate]==key and scene["r21_pairs"][key]==mate and key!=mate
        assert motion.parts(walkers[key])==motion.parts(walkers[mate])
    return {k:walkers[v] for k,v in pairs.items()}


def keys(w,mate,last):
    prev = {}
    for f in range(2*last+1):
        at = f if f<last else f-last
        track = w if f<last else mate
        pose = motion.sample(track,at/RATE)
        out = {}
        for part,row in pose.items():
            a = row[4]
            if part in prev:
                a += 360*round((prev[part]-a)/360)
            out[part] = (*row[:4],a)
            prev[part] = a
        yield f,out


def sequence(ue,scene,actors,named,folder,tags):
    mates = members(scene)
    if not mates:
        return
    name = "R38_A1Crossing"
    asset = folder+"/"+name
    if ue.EditorAssetLibrary.does_asset_exist(asset):
        seq = ue.load_asset(asset)
        if not isinstance(seq,ue.LevelSequence):
            raise RuntimeError(asset)
        for binding in seq.get_bindings():
            binding.remove()
    else:
        seq = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            name,folder,ue.LevelSequence,ue.LevelSequenceFactoryNew())
    n = round(scene["r12_loop_s"]*RATE)
    seq.set_display_rate(ue.FrameRate(RATE,1))
    seq.set_playback_start(0)
    seq.set_playback_end(2*n)
    linear = ue.MovieSceneKeyInterpolation.LINEAR
    walkers = {w["id"]:w for w in scene["r08_walkers"]}
    count = 0
    for key,mate in mates.items():
        w = walkers[key]
        bindings = {}
        for part in motion.parts(w):
            actor = named[key+"_"+part]
            actor.static_mesh_component.set_mobility(ue.ComponentMobility.MOVABLE)
            section = seq.add_possessable(actor).add_track(ue.MovieScene3DTransformTrack).add_section()
            section.set_range(0,2*n+1)
            channels = section.get_channels_by_type(ue.MovieSceneScriptingDoubleChannel)
            sc = actor.get_actor_scale3d()
            channels[3].set_default(actor.get_actor_rotation().roll)
            for k,v in ((6,sc.x),(7,sc.y),(8,sc.z)):
                channels[k].set_default(v)
            bindings[part] = channels
            count += 1
        for f,pose in keys(w,mate,n):
            frame = ue.FrameNumber(f)
            for part,(e,north,z,pitch,brg) in pose.items():
                channels = bindings[part]
                for k,v in ((0,e*100.),(1,north*-100.),(2,z*100.),(4,pitch),(5,brg-90.)):
                    channels[k].add_key(frame,v,interpolation=linear)
    if scene.get("r73_ebike"):
        if __package__:
            from . import a1_r73_ride
        else:
            import a1_r73_ride
        count += a1_r73_ride.bind(ue,seq,named,scene["r73_ebike"],2*n)
    owner = actors.spawn_actor_from_class(ue.LevelSequenceActor,ue.Vector(0,0,0))
    owner.set_actor_label("R38_CrossingSequence")
    owner.tags = tags
    owner.set_sequence(seq)
    play = owner.get_editor_property("playback_settings")
    play.set_editor_property("auto_play",True)
    play.set_editor_property("pause_at_end",False)
    loops = play.get_editor_property("loop_count")
    loops.set_editor_property("value",-1)
    play.set_editor_property("loop_count",loops)
    owner.set_editor_property("playback_settings",play)
    if len(seq.get_bindings())!=count or not ue.EditorAssetLibrary.save_loaded_asset(seq,False):
        raise RuntimeError("Missing crossing channels")
    ue.log("AS2_CROSSING frames=%d bindings=%d"%(2*n,count))
