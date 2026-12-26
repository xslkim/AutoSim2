"""Share the same rider track between UE Sequencer and sampled route takes.

Frames include the closing transform, which is never held during playback.
Keep unwrapped wheel pitch and steering. Interpolate the authored channels
rather than interpolating canonical Rotators across 180 degrees.
"""


def bind(ue, seq, named, rig, end):
    if (rig["fps"] != 24 or round(rig["period_s"]*24) != end
            or len(rig["poses"]) != end+1):
        raise ValueError("Mismatched e-bike and crossing clocks")
    tracks = []
    for uid in rig["ids"]:
        a = named[uid]
        c = a.static_mesh_component
        c.set_mobility(ue.ComponentMobility.MOVABLE)
        if uid in rig["wheels"]:
            c.set_editor_property("shadow_cache_invalidation_behavior",
                                  ue.ShadowCacheInvalidationBehavior.ALWAYS)
        section = seq.add_possessable(a).add_track(ue.MovieScene3DTransformTrack).add_section()
        section.set_range(0, end+1)
        channels = section.get_channels_by_type(ue.MovieSceneScriptingDoubleChannel)
        if len(channels) < 9:
            raise RuntimeError("Incomplete e-bike transform "+uid)
        scale = a.get_actor_scale3d()
        for key, value in ((3, 0.), (6, scale.x), (7, scale.y), (8, scale.z)):
            channels[key].set_default(value)
        tracks.append(channels)
    linear = ue.MovieSceneKeyInterpolation.LINEAR
    for frame, parts in enumerate(rig["poses"]):
        if len(parts) != len(tracks):
            raise ValueError("Missing pose at e-bike frame %d" % frame)
        key = ue.FrameNumber(frame)
        for channels, (x, y, z, tilt, az) in zip(tracks, parts):
            for k, value in ((0, 100.*x), (1, -100.*y), (2, 100.*z),
                             (4, tilt), (5, az-90.)):
                channels[k].add_key(key, value, interpolation=linear)
    ue.log("AS2_EBIKE frames=%d bindings=%d" % (end, len(tracks)))
    return len(tracks)


def capture(ue, named, rig, idx, record=None):
    row = rig["poses"][idx % (len(rig["poses"])-1)]
    for uid, (x, y, z, tilt, az) in zip(rig["ids"], row):
        a = named[uid]
        a.set_actor_location_and_rotation(
            ue.Vector(100.*x, -100.*y, 100.*z), ue.Rotator(pitch=tilt, yaw=az-90., roll=0.),
            False, True)
        if record is not None:
            p, r = a.get_actor_location(), a.get_actor_rotation()
            record[uid] = [p.x, p.y, p.z, r.pitch, r.yaw, r.roll]
