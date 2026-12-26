"""Same rigid vehicle continuation for editor keyframes and frame-indexed takes."""
if __package__:
    from . import a1_motion
else:
    import a1_motion


def state(c, rig, frame):
    # Keep the original wheel angle integration origin through the handoff.
    t = frame / 24.
    dt = rig["phase"] + t - (48. if t >= c["plan"]["cut"] else 0.)
    station = c["start_s"] + c["sign"] * c["plan"]["speed"] * dt
    return dt, station >= rig["clip_s"]


def transform(c, part, props, sample):
    dt, visible = sample
    e, n, z = props[part["base"]]["position_en_m"]
    ve, vn = c["velocity_en_mps"]
    if "r36_curve" in c:
        # R27 actors stay below s=38. Use the unshifted straight origin.
        e -= c["r36_curve"][0]
        n -= c["r36_curve"][1]
    pitch = a1_motion.wheel_pitch((ve, vn), part["radius"], dt) if part["radius"] else 0.
    return 100.*(e+dt*ve), -100.*(n+dt*vn), 100.*z if visible else -4000., pitch


def keyframes(c, rig, last):
    cut = round(24.*c["plan"]["cut"])
    points = {0, cut-1, cut, last}
    visible = state(c, rig, 0)[1]
    for k in range(1, last+1):
        new = state(c, rig, k)[1]
        if new != visible:
            points.add(k)
            visible = new
    return [(k,state(c,rig,k),k == cut-1) for k in sorted(points)]


def sequence(ue, scene, props, cars, bind, actors, last):
    const = ue.MovieSceneKeyInterpolation.CONSTANT
    for rig in scene["r27_extensions"]:
        car = cars[rig["source"]]
        keys = keyframes(car, rig, last)
        for part in rig["parts"]:
            ch, _ = bind(actors[part["id"]])
            for f, sample, hold in keys:
                key = ue.FrameNumber(f)
                mode = const if hold else ue.MovieSceneKeyInterpolation.LINEAR
                x,y,z,angle = transform(car,part,props,sample)
                ch[0].add_key(key,x,interpolation=mode)
                ch[1].add_key(key,y,interpolation=mode)
                ch[2].add_key(key,z,interpolation=const)
                if part["radius"]:
                    ch[4].add_key(key,angle,interpolation=mode)
    ue.log("AS2_R27_CONTINUATIONS " + str(len(scene["r27_extensions"])))


def capture(ue, scene, props, cars, actors, frame, store):
    for rig in scene["r27_extensions"]:
        car = cars[rig["source"]]
        sample = state(car,rig,frame)
        yaw = props[rig["source"]]["bearing_deg"]-90.
        for part in rig["parts"]:
            uid = part["id"]
            actor = actors[uid]
            x,y,z,pitch = transform(car,part,props,sample)
            pos = ue.Vector(x,y,z)
            if part["radius"]:
                actor.set_actor_location_and_rotation(pos,ue.Rotator(pitch=pitch,yaw=yaw,roll=0.),False,True)
            else:
                actor.set_actor_location(pos,False,True)
            if store is not None:
                p,r = actor.get_actor_location(),actor.get_actor_rotation()
                store[uid] = [p.x,p.y,p.z,r.pitch,r.yaw,r.roll]
