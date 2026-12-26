"""Check the full R12 game loop independently of the 21 s directed clips."""
from collections import defaultdict
import argparse
from itertools import pairwise
import json
from math import atan2, degrees, dist, hypot, radians, sin, cos
from pathlib import Path

from a1_check_motion import SCENE, motion, read, require
from autosim2.citygen.ue_scripts import a1_playback as playback


def gap(a, b):
    return abs((a-b+180.) % 360.-180.)


def check(scene):
    duration = scene["r12_loop_s"]
    last = round(duration*24)
    actors = {a["id"]: a for a in scene["props"]}
    cam = next(c for c in scene["cameras"] if c["id"] == "Crossing")
    cars, walkers = scene["r06_traffic"], scene["r08_walkers"]
    travel,turn=scene.get("dolly_delta",[25.8,20.])
    legs = []
    people_paths = {}
    margin, closest, max_spin = 180., 1.e9, 0.
    max_pos, max_angle, max_step, max_change, early = 0., 0., 0., 0., last
    people={w["id"]:w for w in walkers}
    pairs=scene.get("r21_pairs",{})
    for w in walkers:
        initial = motion.sample(w, 0.)
        start_other=motion.sample(people[pairs[w["id"]]],0.) if w["id"] in pairs else initial
        before = initial
        path = people_paths[w["id"]] = [initial["torso"][:2]]
        for f in range(1, last+1):
            sample = motion.sample(w, f/24.)
            path.append(sample["torso"][:2])
            for part, p in sample.items():
                prior = before[part]
                max_step = max(max_step, dist(p[:3], prior[:3]))
                # Actual rotation channel is linear and must not rewind.
                max_change = max(max_change, abs(p[4]-prior[4]))
                if f == last:
                    q = start_other[part]
                    max_pos = max(max_pos, dist(p[:3], q[:3]))
                    max_angle = max(max_angle, gap(p[3], q[3]), gap(p[4], q[4]))
            before = sample
    closest_people = min((dist(a,b),i,m,n) for m in people_paths for n in people_paths if m<n
                         for i,(a,b) in enumerate(zip(people_paths[m],people_paths[n])))
    if scene.get("r18_flow"):
        from a1_check_intersection import check_intersection
        result=check_intersection(scene)
        if pairs:
            from a1_check_crosswalk import check as verify_crossing
            result["crosswalk"]=verify_crossing(scene)
        result.update(period_s=duration, samples=last+1, people=len(walkers), nearest_walkers_m=closest_people[0],
                      max_part_step_m=max_step,max_yaw_step_deg=max_change,pose_seam_m=max_pos,pose_seam_deg=max_angle)
        require(max_pos<.0001 and max_angle<.01 and max_step<.30 and max_change<60., "walker pose jump")
        require(closest_people[0]>1.2, "walkers too close")
        print(json.dumps(result,indent=2))
        return
    for car in cars:
        keys = playback.position_keys(car, last)
        cut = next(i for i, (_, _, hold) in enumerate(keys) if hold)
        require(keys[cut][0]+1 == keys[cut+1][0], "interpolated teleport")
        require(keys[0][1] == keys[-1][1] == 0., "unclosed track")
        early = min(early, keys[cut+1][0])
        start = actors[car["id"]]["position_en_m"]
        v = car["velocity_en_mps"]
        speed = hypot(*v)
        wheels = [w for w in scene["r08_wheels"]+scene.get("r17_wheels",[]) if w["car"] == car["id"]]
        rider=car.get("kind")=="rider"
        require(len(wheels) == ((2 if scene.get("r17_wheels") else 0) if rider else 4), "incomplete axle")
        for w in wheels:
            max_spin = max(max_spin, gap(motion.wheel_pitch(v,w["radius_m"],duration), 0.))
        bus=car["id"]==scene.get("r14_bus",{}).get("id")
        half,width=(3.68,1.18) if bus else (2.42,1.12)
        if rider:
            half,width=1.18,.46
            require(11.61 < car["lane"]-width < car["lane"]+width < 14., "outside cycle lane")
        for f, t, _ in keys[cut:cut+2]:
            k = playback.dolly_key(f, last)
            yaw = radians(58.3)
            x = start[0]+v[0]*t-cam["position_en_m"][0]-travel*sin(yaw)*k
            y = start[1]+v[1]*t-cam["position_en_m"][1]-travel*cos(yaw)*k
            for u in (-half, half):
                for r in (-width, width):
                    ray = degrees(atan2(x+(v[0]*u+v[1]*r)/speed, y+(v[1]*u-v[0]*r)/speed))
                    margin = min(margin, gap(ray, cam["bearing_deg"]+turn*k)-cam["hfov_deg"]/2)
        legs.append((car["lane"], car["start_s"], speed if car["lane"]>0 else -speed,keys[cut+1][0],half))
    for f in range(last+1):
        positions = defaultdict(list)
        for lane, s, speed, reset, half in legs:
            positions[lane].append((s+speed*(f if f<reset else f-last)/24.,half))
        for row in positions.values():
            for (a,ha),(b,hb) in pairwise(sorted(row)):
                closest = min(closest, b-a-ha-hb)
    riders=sum(car.get("kind")=="rider" for car in cars)
    require(riders==scene.get("r16_rider",{}).get("count",0),"rider missing")
    result = dict(period_s=duration, samples=last+1, people=len(walkers), moving_cars=len(cars)-riders,
                  moving_riders=riders,
                  nearest_walkers_m=closest_people[0], nearest_walkers_frame=closest_people[1],
                  nearest_walkers=closest_people[2:],
                  max_part_step_m=max_step, max_yaw_step_deg=max_change, pose_seam_m=max_pos,
                  pose_seam_deg=max_angle, first_wrap_s=early/24., minimum_body_gap_m=closest,
                  wrap_outside_horizontal_fov_deg=margin, hidden_reset_wheel_phase_deg=max_spin)
    print(json.dumps(result, indent=2))
    require(max_pos<.0001 and max_angle<.01 and max_step<.30 and max_change<60., "walker pose jump")
    require(closest_people[0]>1.2, "walkers too close")
    require(closest>0. and margin>0. and early>=21*24, "vehicle jump in shot or overlap")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", type=Path, default=SCENE)
    check(read(parser.parse_args().scene))
