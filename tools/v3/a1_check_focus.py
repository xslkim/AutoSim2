"""Require binocular tracking and eyelid/eyeball alignment on every tick."""
from math import dist
import json

from a1_check_motion import SCENE
from autosim2.citygen.ue_scripts import a1_motion as motion


def verify(scene):
    ids = scene["r36_eyes"]
    assert len(set(ids)) == 8
    actors = {a["id"]:a for a in scene["props"]}
    max_step = max_angle = separation_error = 0.
    for w in scene["r08_walkers"]:
        if "r36_gaze" not in w:
            continue
        start, prev = {}, {}
        for tick in range(1153):
            pose = motion.sample(w,tick/24.)
            left, right = pose["eye_l"], pose["eye_r"]
            mid = [(a+b)*.5 for a,b in zip(left[:3], right[:3])]
            assert dist(mid,pose["lids"][:3]) < 1e-6
            separation_error = max(separation_error,
                abs(dist(left[:3],right[:3])-2.*w["r36_gaze"]*w["scale"]))
            assert 0 < left[4]-right[4] < 2.5
            for key in ("eye_l","eye_r"):
                actor = actors[w["id"]+"_"+key]
                eye = pose[key]
                if not tick:
                    start[key] = eye
                    assert dist(eye[:3],actor["position_en_m"]) < 1.e-6
                if tick == 1152:
                    assert dist(start[key][:4],eye[:4]) < 1.e-6
                    assert abs((start[key][4]-eye[4]+180)%360-180) < 1.e-6
                ab = tuple(a-b for a,b in zip(eye[3:],pose["head"][3:]))
                max_angle = max(max_angle,abs(ab[1]))
                max_step = max(max_step,dist(prev.get(key,ab),ab))
                prev[key] = ab
    assert separation_error < .00001 and max_angle < 15.5 and max_step < 8.5
    return dict(eyes=len(ids),ticks=1153,peak_turn_deg=max_angle,
                peak_step_deg=max_step,axis_error_m=separation_error)


if __name__ == "__main__":
    print(json.dumps(verify(json.loads(SCENE.read_bytes())),indent=2))
