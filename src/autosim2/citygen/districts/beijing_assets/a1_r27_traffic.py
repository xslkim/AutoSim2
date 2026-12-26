"""Rolling extensions on the southwest approach, using the same paint, crew and tyre assets."""
from copy import deepcopy

from ...ue_scripts import a1_intervals as schedule, a1_motion as motion

# Numbers refer to the original traffic rig, not scene array positions.
OPPOSITE = (4, 6, 8, 9, 14, 16, 19, 23)
OUTBOUND = (5, 27, 28, 29, 30, 34, 35, 37)


def extend_corridor(scene, folder):
    if "r27_extensions" in scene:
        raise ValueError("Two southwest traffic rigs")
    props = {p["id"]:p for p in scene["props"]}
    cars = {c["id"]:c for c in scene["r06_traffic"]}
    wheels = scene["r08_wheels"] + scene.get("r17_wheels", [])
    extra = scene["r27_extensions"] = []
    for idx in OPPOSITE + OUTBOUND:
        uid = f"R06_Traffic_{idx:02d}"
        c = cars[uid]
        assert c["axis"] == "RJ" and c["sign"] == (1 if idx in OPPOSITE else -1)
        # At the normal traffic reset the extension either hands its vehicle
        # to the approaching original car, or picks up the departing one.
        cut = c["plan"]["cut"]
        phase = schedule.seconds(c, cut) - cut if c["sign"] > 0 else (
            schedule.seconds(c, cut-1./24.) + 1./24. + 48. - cut)
        rig = {"source":uid, "phase":phase, "clip_s":-248., "parts":[]}
        for part in [{"id":uid}] + [w for w in wheels if w["car"] == uid]:
            d = deepcopy(props[part["id"]])
            d["id"] = "R27_Southwest_" + part["id"][4:]
            d["tags"] = ["R27_Southwest"]
            for k, vel in enumerate(c["velocity_en_mps"]):
                d["position_en_m"][k] += vel * phase
            if "radius_m" in part:
                d["pitch_deg"] = motion.wheel_pitch(c["velocity_en_mps"], part["radius_m"], phase) % 360.
            scene["props"].append(d)
            rig["parts"].append(dict(id=d["id"], base=part["id"], radius=part.get("radius_m")))
        assert len(rig["parts"]) == 5
        extra.append(rig)
