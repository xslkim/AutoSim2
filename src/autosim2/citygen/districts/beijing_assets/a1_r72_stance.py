"""Stand tall at both kerbs while preserving every planted-foot transform."""

from ...ue_scripts import a1_motion as gait


def finish_stance(scene, folder):
    if scene.get("r72_stance") or not scene.get("r72_crosspair"):
        return
    actors = {a["id"]: a for a in scene["props"]}
    pairs = scene["r38_crossers"]["pairs"]
    walkers = {w["id"]: w for w in scene["r08_walkers"]}
    angles = {}
    for key in pairs:
        w = walkers[key]
        start = gait.sample(w, 0.)
        w["r72_upright"] = True
        pose = gait.sample(w, 0.)
        for suffix in ("_l", "_r"):
            if start["shoe"+suffix] != pose["shoe"+suffix]:
                raise ValueError("Unexpected step on "+key)
        for part, transform in pose.items():
            x, y, z, pitch, yaw = transform
            actors[key+"_"+part].update(
                position_en_m=[x, y, z], pitch_deg=pitch, bearing_deg=yaw)
        angles[key] = [round(p["thigh_l"][3]-p["shin_l"][3], 3)
                       for p in (start, pose)]
        if not 5. < angles[key][1] < 15.:
            raise ValueError("Check the paired R21 leg solver")
    # High sun hits this side of the junction unoccluded. Use a separate
    # finish for this actor without changing the sky or all other faces.
    mats = scene["materials"]
    face = actors["R21_Walk_1_0_head"]["material_overrides"]
    prior = face["r14_face_1"]
    mats["r72_wool_skin"] = dict(mats[prior], specular=.255,
                                 texture_tint_linear=[.755, .695, .64])
    face["r14_face_1"] = "r72_wool_skin"
    scene["r72_stance"] = dict(knee_deg=angles, prior_face=prior)
