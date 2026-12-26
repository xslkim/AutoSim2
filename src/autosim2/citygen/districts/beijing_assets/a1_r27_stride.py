"""Opt the promenade walkers into the R27 stride and align the initial actors."""
from autosim2.citygen.ue_scripts import a1_motion


def finish_stride(scene, folder):
    props = {a["id"]: a for a in scene["props"]}
    for walker in scene["r08_walkers"]:
        if walker.get("r21_cross") or not walker.get("r21_gesture"):
            continue
        walker["r27_stride"] = True
        for part, pose in a1_motion.sample(walker, 0.).items():
            actor = props[walker["id"] + "_" + part]
            actor.update(position_en_m=list(pose[:3]), pitch_deg=pose[3], bearing_deg=pose[4])
