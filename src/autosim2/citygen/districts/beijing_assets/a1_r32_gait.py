"""Enable the four R32 featured performances and realign initial actors."""
from autosim2.citygen.ue_scripts import a1_motion
from autosim2.citygen.ue_scripts.a1_r32_gait import CAST


def finish_gait(scene, folder):
    props = {p["id"]: p for p in scene["props"]}
    for w in scene["r08_walkers"]:
        if w["id"] not in CAST or not w.get("r27_stride") or not w.get("r29_lids"):
            continue
        w["r32_gait"] = True
        for part, pose in a1_motion.sample(w, 0.).items():
            if part.startswith(("thigh", "shin", "shoe")):
                continue
            props[w["id"]+"_"+part].update(position_en_m=list(pose[:3]),
                                            pitch_deg=pose[3], bearing_deg=pose[4])
