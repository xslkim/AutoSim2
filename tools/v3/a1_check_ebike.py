"""Validate the western crossing rider and the poses read back from Unreal."""

from math import dist, isfinite, radians
import json
from pathlib import Path
import sys

if __package__:
    from .a1_check_motion import SCENE, pose_error, capture_samples, require
else:
    from a1_check_motion import SCENE, pose_error, capture_samples, require


def _angle(a, b):
    return abs((a-b+180.) % 360.-180.)


def check(scene, report=None):
    rig = scene["r73_ebike"]
    ids, wheels = rig["ids"], rig["wheels"]
    require(len(ids) == len(set(ids)) and len(ids) >= 3 and wheels == ids[1:3],
            "Expected body, front wheel and rear wheel in that order")
    require(rig["period_s"] == scene["r38_crossers"]["period_s"] == 96.
            and rig["fps"] == 24, "Expected 96 s cycling clock")
    n = round(rig["period_s"] * rig["fps"])
    poses = rig["poses"]
    require(len(poses) == n+1, "Missing closing transform")
    span = rig["wheelbase_m"]
    radius = rig["radius_m"]
    require(.85 < span < 1.6 and .14 < radius < .35, "Unexpected vehicle scale")
    actors = {a["id"]: a for a in scene["props"]}
    for uid, start, end in zip(ids, poses[0], poses[-1]):
        a = actors[uid]
        require(dist(a["position_en_m"], start[:3]) < .0001
                and _angle(a["pitch_deg"], start[3]) < .01
                and _angle(a["bearing_deg"], start[4]) < .01, "Initial pose "+uid)
        require(dist(start[:3], end[:3]) < .0001 and _angle(start[4], end[4]) < .01
                and _angle(start[3], end[3]) < .01, "Loop seam "+uid)
    axle_error = jump = spin = 0.
    metres = [0., 0.]
    rolled = [0., 0.]
    for i, row in enumerate(poses):
        require(len(row) == len(ids) and all(len(p) == 5 and all(map(isfinite, p))
                for p in row), f"Bad sample at {i}")
        axle_error = max(axle_error, abs(dist(row[1][:3], row[2][:3])-span))
        if i:
            last = poses[i-1]
            for a, b in zip(last, row):
                jump = max(jump, dist(a[:3], b[:3]))
                spin = max(spin, abs(a[3]-b[3]), abs(a[4]-b[4]))
            for j in range(2):
                a, b = last[1+j], row[1+j]
                metres[j] += dist(a[:3], b[:3])
                rolled[j] += radius*abs(radians(b[3]-a[3]))
    require(axle_error < .012 and jump < .34 and spin < 90., "Discontinuous crossing")
    require(min(metres) > 58. and all(abs(d-r) < .015*d for d, r in zip(metres, rolled)),
            "Travel and rolling distance disagree")
    samples = {}
    cm = angle = 0.
    if report is not None:
        data = json.loads(Path(report).read_bytes())
        samples = data["ebike_samples"]
        require(set(samples) == {str(f) for f in capture_samples(data)}, "Missing sampled frames")
        for frame, row in samples.items():
            require(set(row) == set(ids), "Missing rider parts at "+frame)
            for uid, pose in zip(ids, poses[int(frame) % n]):
                dx, da = pose_error(row[uid], pose)
                cm, angle = max(dx, cm), max(da, angle)
        require(cm < .08 and angle < .1, "Rider diverged from motion track")
    return dict(parts=len(ids), frames=len(poses), max_wheelbase_error_m=axle_error,
                max_step_m=jump, max_turn_deg=spin, distance_m=metres, rolled_m=rolled,
                ue_samples=len(samples), max_cm=cm, max_deg=angle)


if __name__ == "__main__":
    print(json.dumps(check(json.loads(SCENE.read_bytes()), *sys.argv[1:]), indent=2))
