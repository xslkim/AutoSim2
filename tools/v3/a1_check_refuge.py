"""Check the station-side refuge against approaching traffic at 24 Hz."""
import json
import sys
from pathlib import Path

import numpy as np

from a1_check_motion import SCENE
from autosim2.citygen.districts.beijing_assets import a1_r51_refugepaint as road
from autosim2.citygen.districts.beijing_assets.a1_r64_refugerows import refuge_rows
from autosim2.citygen.ue_scripts import a1_intervals


def check(scene):
    island = scene["r64_refugerows"]
    posts = np.asarray(island["post_centres_sr_m"])
    eye = np.array(island["eye_sr_m"])
    cameras = {c["id"]: c for c in scene["cameras"]}
    route = np.asarray(refuge_rows())
    assert route.shape == (216, 6)
    assert np.allclose(route[:, 1:4], route[0, 1:4])
    assert np.max(np.abs(np.diff(route[:, 4]))) < 1.1
    for key, end in (("RefugeGate", 0), ("RefugeWest", -1)):
        c = cameras[key]
        assert np.allclose([*c["position_en_m"][:2], c["height_above_surface_m"],
                            c["bearing_deg"], c["pitch_deg"]], route[end, 1:], atol=1.e-5, rtol=0.)
    assert np.allclose((route[0, 1:3] - road.RJ_ORIGIN) @ road._FRAME, eye[:2])
    assert posts.shape == (10, 2)
    distance = np.linalg.norm(posts[None, :, :] - posts[:, None, :], axis=-1)
    assert (distance + np.eye(10)).min() > .252
    actors = {a["id"]: a for a in scene["props"]}
    closest = (1.e6, "", -1, -1)
    lanes, count = set(), 0
    for car in scene["r06_traffic"]:
        if car.get("axis") != "RJ" or car["lane"] <= 0:
            continue
        count += 1
        key = car["id"]
        pos = actors[key]["position_en_m"]
        samples = np.asarray([a1_intervals.position(car, i/24., pos, pos) for i in range(1153)])
        sr = (samples[:, :2] - road.RJ_ORIGIN) @ road._FRAME
        # A 48 s loop returns to the initial pose. Verify direction on
        # the actual approach, rejecting a reset that crosses a post.
        step = np.diff(sr[:, 0])
        near = (sr[:, 0] > posts[:, 0].min()-5.) & (sr[:, 0] < posts[:, 0].max()+6.)
        assert np.allclose(sr[0], sr[-1]), key
        assert step.max() > .1 and not np.any((step < -1.e-7) & (near[1:] | near[:-1])), key
        if car.get("kind") != "rider":
            lanes.add(car["lane"])
        # Conservative symmetric body envelopes, including door mirrors.
        hx, hy = (2.42, 1.11)
        if car.get("kind") == "rider":
            hx, hy = 1.05, .41
        if key == scene["r14_bus"]["id"]:
            hx, hy = 3.68, 1.18
        angle = np.deg2rad(samples[:, 2:3])
        u, w = np.cos(angle), np.sin(angle)
        ds, dr = (posts[None, :, :] - sr[:, None, :]).transpose(2, 0, 1)
        gaps = np.hypot(np.maximum(abs(ds*u + dr*w) - hx, 0.),
                        np.maximum(abs(dr*u - ds*w) - hy, 0.)) - .126
        frame, pole = np.unravel_index(gaps.argmin(), gaps.shape)
        closest = min(closest, (float(gaps.min()), key, int(frame), int(pole)))
    assert len(lanes) >= 3 and closest[0] > .15, closest
    return dict(vehicles=count, samples_per_vehicle=1153, posts=len(posts),
                min_model_clearance_m=round(closest[0], 4), actor=closest[1],
                frame=closest[2], post=closest[3], pan_frames=len(route))


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else SCENE
    print(json.dumps(check(json.loads(path.read_bytes())), indent=2))
