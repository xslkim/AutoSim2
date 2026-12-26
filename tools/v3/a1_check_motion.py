"""R08 motion checks, run from any working directory, without Unreal.

python -B tools/v3/a1_check_motion.py [walk_15_report_0000_0503_ss1.json]

The CPU sweep checks the 36 s sequence at 24 Hz, including both endpoints.
The optional capture uses its own frame numbers and the original 21 s traffic
clock. It samples transforms, not render pixels or runtime Sequencer playback.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from autosim2.citygen.ue_scripts import a1_motion as motion

SCENE = ROOT / "outputs/a1/day/city_ir/beijing/yizhuang_ronghua_01/scene.json"
FPS = 24
END = 36 * FPS


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def angles(pitch, yaw, roll):
    """UE X-forward and Y-right basis vectors. Euler triples can flip near 90°."""
    p, y, r = map(math.radians, (pitch, yaw, roll))
    sp, sy, sr = math.sin(p), math.sin(y), math.sin(r)
    cp, cy, cr = math.cos(p), math.cos(y), math.cos(r)
    return ((cp*cy, cp*sy, sp),
            (sr*sp*cy-cr*sy, sr*sp*sy+cr*cy, -sr*cp))


def pose_error(actual, pose):
    """Compare UE cm (X,-Y,Z,pitch,yaw,roll) with ENU m and compass bearing."""
    require(len(actual) == 6 and all(map(math.isfinite, actual)), "invalid UE transform")
    e, n, z, pitch, bearing = pose
    location = math.dist(actual[:3], (100*e, -100*n, 100*z))
    a = angles(*actual[3:])
    b = angles(pitch, bearing-90., 0.)
    chord = max(math.dist(u, v) for u, v in zip(a, b))
    return location, math.degrees(2*math.asin(min(1., chord/2)))


def joint(pose, down, left, scale):
    """Project a joint endpoint from its parent transform rather than redoing IK."""
    e, n, z, tilt, bearing = pose
    a, b = math.radians(tilt), math.radians(bearing)
    f = down*math.sin(a)
    return (e+scale*(f*math.sin(b)-left*math.cos(b)),
            n+scale*(f*math.cos(b)+left*math.sin(b)),
            z-scale*down*math.cos(a))


def vertices(obj):
    with obj.open(encoding="utf8") as fp:
        for line in fp:
            if line.startswith("v "):
                yield tuple(float(v)*.01 for v in line.split()[1:4])


def turn_checks(w, start_seconds, soles):
    """Probe exact plant, lift and landing instants, even between displayed frames."""
    lifts = []
    for k in range(5):
        poses = [motion.sample(w, start_seconds + (k+phase)*.26)
                 for phase in (0., .5, 1.)]
        swinging, fixed = ("shoe_r", "shoe_l") if k % 2 == 0 else ("shoe_l", "shoe_r")
        for pose in poses:
            require(math.dist(poses[0][fixed][:3], pose[fixed][:3]) < .0001,
                    f"{w['id']} turn step {k} support foot moves")
        ground = w["z"] - min(z for _, z in soles[swinging])
        peak = poses[1][swinging][2]-ground
        require(abs(peak-.058*w["scale"]) < .0001 and
                all(abs(p[swinging][2]-ground) < .0001 for p in (poses[0], poses[-1])),
                f"{w['id']} incomplete turn step {k}")
        lifts.append(peak)
    return round(min(lifts)*1000, 3)


def cpu_walkers(walkers, props, meshes, failures):
    """Check world-space sole contacts against the exported shoe geometry."""
    paths, stats = {}, {}
    for w in walkers:
        key, scale = w["id"], w["scale"]
        duration = w["length_m"]/w["speed_mps"]+.66
        turn = (duration-w["offset_s"])*FPS
        resume = turn+1.30*FPS
        soles = {}
        initial = motion.sample(w, 0.)
        for name, pose in initial.items():
            p = props[key+"_"+name]
            if (math.dist(p["position_en_m"], pose[:3]) >= 1.e-5 or
                    abs(p["pitch_deg"]-pose[3]) >= 1.e-4 or
                    abs(p["bearing_deg"]-pose[4]) >= 1.e-4 or
                    any(abs(v-scale) >= 1.e-5 for v in p["size_m"])):
                failures.append(key+" stale initial transform "+name)
            if name.startswith("shoe"):
                soles[name] = {(x*scale, z*scale) for x, _, z in vertices(meshes[p["mesh_id"]])}
        track = paths[key] = []
        max_joint = max_speed = pivot_motion = 0.
        max_foot_speed = 0.
        highest = 0.
        lowest = math.inf
        slip, slip_frame, slip_side = 0., None, None
        planted = {"_l": 0, "_r": 0}
        previous = {}
        brg = math.radians(w["bearing"])
        direction = math.sin(brg), math.cos(brg)
        for frame in range(END+1):
            pose = motion.sample(w, frame/FPS)
            root = pose["torso"]
            require(all(math.isfinite(t) for p in pose.values() for t in p), key+" nonfinite")
            e, n = (root[i]-w["start_en"][i] for i in range(2))
            progress = e*direction[0]+n*direction[1]
            require(-1.e-5 <= progress <= w["length_m"]+1.e-5 and
                    abs(e*direction[1]-n*direction[0]) < 1.e-5, f"{key} off route {frame}")
            if frame:
                speed = math.dist(root[:2], track[-1])*FPS
                max_speed = max(speed, max_speed)
                require(speed <= w["speed_mps"]+.001, f"{key} speed {frame}")
                if turn+1 <= frame < resume:
                    require(abs(progress-w["length_m"]) < .001, f"{key} turn {frame}")
                if ((frame-1)/FPS + w["offset_s"] >= .66 and frame < turn-FPS) or frame > resume+FPS:
                    require(abs(speed-w["speed_mps"]) < .001, f"{key} cruise {frame}")
                    require((progress-previous_progress)*(1 if frame < turn else -1) > 0.,
                            f"{key} wrong direction {frame}")
            track.append(root[:2])
            previous_progress = progress
            grounded = False
            for side, sign in (("_l", 1), ("_r", -1)):
                for parent, child, down, left in (
                    ("torso", "thigh", 0., .097*sign), ("thigh", "shin", .435, 0.),
                    ("shin", "shoe", .430, 0.), ("torso", "upper", -.453, .207*sign),
                    ("upper", "lower", .305, 0.)):
                    parent_pose = pose[parent if parent == "torso" else parent+side]
                    link = joint(parent_pose, down, left, scale)
                    max_joint = max(max_joint, math.dist(link, pose[child+side][:3]))
                foot = pose["shoe"+side]
                if frame:
                    max_foot_speed = max(max_foot_speed,
                                         FPS*math.dist(old_pose["shoe"+side][:3], foot[:3]))
                pitch = math.radians(foot[3])
                co, si = math.cos(pitch), math.sin(pitch)
                gap = foot[2]-w["z"]+min(x*si+z*co for x, z in soles["shoe"+side])
                lowest, highest = min(lowest, gap), max(highest, gap)
                contact = gap <= .0005 and abs(foot[3]) <= .10
                grounded |= contact
                if contact and side in previous:
                    last = previous[side]
                    shift = math.dist(foot[:2], last[:2])
                    if abs(foot[4]-last[4]) > .01:
                        pivot_motion = max(pivot_motion, shift)
                    else:
                        planted[side] += 1
                        if shift > slip:
                            slip, slip_frame, slip_side = shift, frame, side
                if contact:
                    previous[side] = foot
                else:
                    previous.pop(side, None)
            require(grounded, f"{key} both feet airborne {frame}")
            old_pose = pose
        if slip > .002:
            failures.append(f"{key} shoe{slip_side} slides {1000*slip:.2f} mm "
                            f"at {slip_frame-1}->{slip_frame}")
        if pivot_motion > .002:
            failures.append(f"{key} sliding pivot contact {pivot_motion*1000:.2f} mm")
        if max_joint > .001 or lowest < -.001 or highest < .045 or min(planted.values()) < 100:
            failures.append(f"{key} check joints, sole gaps or stance counts")
        stats[key] = dict(max_speed_mps=round(max_speed, 5),
                          max_foot_speed_mps=round(max_foot_speed, 4),
                          turn_frames=[round(turn), round(resume)],
                          min_turn_lift_mm=turn_checks(w, turn/FPS, soles),
                          joint_max_mm=round(max_joint*1000, 4),
                          flat_contact_pairs=list(planted.values()),
                          sole_gap_mm=[round(lowest*1000, 3), round(highest*1000, 3)],
                          max_stance_slide_mm=round(slip*1000, 3),
                          max_turn_contact_step_mm=round(pivot_motion*1000, 3))
    separation, i, a, b = min((math.dist(u, v), i, a, b)
                              for a, b in combinations(paths, 2)
                              for i, (u, v) in enumerate(zip(paths[a], paths[b])))
    require(separation > 1.2, f"{a} and {b} too close at {i}")
    return dict(walkers=stats, min_root_spacing_m=round(separation, 4),
                closest=[a, b, i])


def moved(prop, velocity, t):
    e, n, z = prop["position_en_m"]
    return e+velocity[0]*t, n+velocity[1]*t, z


def cpu_wheels(wheels, velocity, props, meshes):
    """The wheel centres must form the intended rectangle in each car's frame."""
    radii = {}
    per_car = {key: set() for key in velocity}
    rates = []
    for w in wheels:
        key, cid, radius = w["id"], w["car"], w["radius_m"]
        car, rim, velocity_en = props[cid], props[key], velocity[cid]
        code = key.rsplit("_", 1)[1]
        per_car[cid].add(code)
        az = math.radians(car["bearing_deg"])
        axle,track=w.get("axle_m",1.387),w.get("track_m",.794)
        x,y=(axle if code[0]=="F" else -axle),(track if code[1]=="L" else -track)
        expected = joint((*car["position_en_m"], 90., car["bearing_deg"]), x, y, 1.)
        expected = (*expected[:2], expected[2]+radius)
        require(math.dist(expected, rim["position_en_m"]) < .0001 and
                rim["bearing_deg"] == car["bearing_deg"] and rim["mesh_id"].endswith(code[1]),
                key+" axle or orientation")
        mid = rim["mesh_id"]
        if mid not in radii:
            radii[mid] = max(math.hypot(x, z) for x, _, z in vertices(meshes[mid]))
        require(abs(radii[mid]-radius) < .0001, key+" mesh radius")
        speed = math.hypot(*velocity_en)
        require(speed > 0. and math.dist(velocity_en, (speed*math.sin(az), speed*math.cos(az)))
                < .0001, cid+" velocity")
        rates.append(speed/radius)
        # Check unwrapped direction and road speed at every frame in both time domains.
        for step in (1/FPS, 21./END):
            prior = 0.
            for f in range(1, END+1):
                pitch = motion.wheel_pitch(velocity_en, radius, step*f)
                speed_at_tyre = -math.radians(pitch-prior)*radius/step
                require(abs(speed_at_tyre-speed) < .0001, f"{key} roll {f}")
                prior = pitch
    require(all(v == {"FL", "FR", "BL", "BR"} for v in per_car.values()), "incomplete axles")
    return dict(cars=len(velocity), wheels=len(wheels), angular_speed_rad_s=[min(rates), max(rates)])


def check_rider_wheels(scene, velocity, props, meshes):
    pairs=scene.get("r17_wheels",[])
    if not pairs:
        return 0
    by_id={c["id"]:[] for c in scene["r06_traffic"] if c.get("kind")=="rider"}
    radius=scene["r16_rider"]["tyre_radius_m"]
    span=scene["r16_rider"]["wheelbase_m"]*.5
    for w in pairs:
        body, wheel=props[w["car"]], props[w["id"]]
        mid=wheel["mesh_id"]
        r=max(math.hypot(x,z) for x,_,z in vertices(meshes[mid]))
        require(abs(r-radius)<.0001 and abs(w["radius_m"]-radius)<.0001,"Rider wheel radius")
        e,n,z=[a-b for a,b in zip(wheel["position_en_m"],body["position_en_m"])]
        a=math.radians(body["bearing_deg"])
        require(abs(e*math.cos(a)-n*math.sin(a))<.0001 and abs(z-r)<.0001,"Rider wheel centre")
        require(body["bearing_deg"]==wheel["bearing_deg"],"Rider wheel axis")
        by_id[w["car"]].append(e*math.sin(a)+n*math.cos(a))
        v=velocity[w["car"]]
        require(abs(math.radians(motion.wheel_pitch(v,r,1.))*r + math.hypot(*v))<.0001,"Rider wheel roll")
    for axes in by_id.values():
        require(len(axes)==2 and math.dist(sorted(axes),[-span,span])<.0001,"Rider wheelbase")
    return len(pairs)


def capture_samples(report):
    """The writer samples the first and last frame and each 12th absolute frame."""
    start, end = report["sequence_start_frame"], report["sequence_end_frame_exclusive"]
    require(report.get("ok") and end > start >= 0 and report["sequence_fps"] == FPS
            and report["sequence_frames"] == end-start, "invalid UE frame range")
    return {start, end-1} | {f for f in range(start, end) if f % 12 == 0}


def capture(report, walkers, wheels, velocity, props, timeline):
    """Check all exported transforms including segment endpoints and cropped takes."""
    from autosim2.citygen.ue_scripts import a1_intervals as clock
    start, end = report["sequence_start_frame"], report["sequence_end_frame_exclusive"]
    samples = {int(k): v for k, v in report["motion_samples"].items()}
    expected_frames = capture_samples(report)
    require(expected_frames.issubset(samples) and all(start <= k < end for k in samples),
            "missing or out-of-range motion sample frames")
    cars = {int(k): v for k, v in report["traffic_samples"].items()}
    require(set(cars) == {start, (start+end)//2, end-1}, "missing or extra car frames")
    pos_max = rot_max = car_max = axle_max = 0.
    by_frame = {}
    for frame, rows in cars.items():
        require(len(rows) == len(velocity) and {r[0] for r in rows} == set(velocity),
                f"car set {frame}")
        by_frame[frame] = {cid: (x, y) for cid, x, y in rows}
        for cid, x, y in rows:
            e,n,_,_=clock.position(timeline[cid],frame/FPS,props[cid]["position_en_m"])
            err = math.dist((x, y), (100*e, -100*n))
            require(err < .1, f"{cid} UE position {frame}: {err} cm")
            car_max = max(car_max, err)
    for frame, rows in samples.items():
        t = frame/FPS
        require(len(rows) == sum(len(motion.parts(w)) for w in walkers)+len(wheels), f"missing walker or wheel at {frame}")
        expected = {w["id"]+"_"+part: pose for w in walkers
                    for part, pose in motion.sample(w, t).items()}
        for w in wheels:
            key, cid = w["id"], w["car"]
            v = velocity[cid]
            e,n,turn,dt=clock.position(timeline[cid],t,props[key]["position_en_m"],props[cid]["position_en_m"],True)
            spin=-math.degrees(math.hypot(*v)*dt/w["radius_m"])
            expected[key] = (e,n,props[key]["position_en_m"][2],spin,props[cid]["bearing_deg"]+turn)
            if frame in by_frame:
                car_x, car_y = by_frame[frame][cid]
                wheel, car = props[key]["position_en_m"], props[cid]["position_en_m"]
                a=math.radians(turn)
                x,y=wheel[0]-car[0],wheel[1]-car[1]
                axle = (car_x+100*(x*math.cos(a)+y*math.sin(a)), car_y-100*(y*math.cos(a)-x*math.sin(a)))
                err = math.dist(rows[key][:2], axle)
                require(err < .1, f"{key} detached from {cid} at {frame}")
                axle_max = max(axle_max, err)
        require(set(rows) == set(expected), f"mismatched actor labels {frame}")
        for key, pose in expected.items():
            pos, rot = pose_error(rows[key], pose)
            require(pos < .1 and rot < .1, f"{key} frame {frame}: {pos:.4g} cm, {rot:.4g} deg")
            pos_max, rot_max = max(pos_max, pos), max(rot_max, rot)
    return dict(frame_range=[start, end-1], sampled_frames=len(samples),
                car_frames=sorted(cars), transforms=sum(map(len, samples.values())),
                axle_frames=sorted(set(cars) & set(samples)), max_axle_cm=axle_max,
                max_actor_cm=pos_max, max_rotation_deg=rot_max, max_car_cm=car_max)


def check(scene_path=SCENE, report_path=None):
    scene_path = Path(scene_path)
    scene = read(scene_path)
    require("r08_walkers" in scene and "r08_wheels" in scene,
            "scene.json does not contain the completed R08 motion assets")
    props = {a["id"]: a for a in scene["props"]}
    meshes = {m["id"]: scene_path.parent/m["obj_path"] for m in scene["custom_meshes"]}
    walkers, wheels = scene["r08_walkers"], scene["r08_wheels"]
    velocity = {c["id"]: c["velocity_en_mps"] for c in scene["r06_traffic"]}
    fleet = {c["id"]: velocity[c["id"]] for c in scene["r06_traffic"] if c.get("kind")!="rider"}
    require(len(velocity)-len(fleet)==scene.get("r16_rider",{}).get("count",0), "missing rider")
    require(len(walkers) == len({w["id"] for w in walkers}) == 6+scene.get("r14_promenade",0)+len(scene.get("r21_pairs",{})) and
            len(wheels) == len({w["id"] for w in wheels}) == 4*len(fleet) and len(fleet) == (44 if scene.get("r18_flow") else 38 if scene.get("r12_loop_s") else 15),
            "incomplete cast or fleet")
    failures = []
    result = dict(cpu_frames=END+1, fps=FPS,
                  **cpu_walkers([w for w in walkers if not w.get("r21_cross")], props, meshes, failures),
                  **cpu_wheels(wheels, fleet, props, meshes), riders=len(velocity)-len(fleet))
    if scene.get("r21_pairs"):
        from a1_check_crosswalk import check as verify_crossing
        result["crosswalk"]=verify_crossing(scene)
    result["rider_wheels"]=check_rider_wheels(scene,velocity,props,meshes)
    if report_path:
        data=read(Path(report_path))
        timeline={c["id"]:c for c in scene["r06_traffic"]}
        result["ue"]=capture(data,walkers,wheels+scene.get("r17_wheels",[]),velocity,props,timeline)
        if scene.get("r18_signals"):
            from autosim2.citygen.ue_scripts import a1_intervals as clock
            start,end=data["sequence_start_frame"],data["sequence_end_frame_exclusive"]
            expected={str(i):sorted(clock.indicators(i/FPS,bool(scene.get("r21_pairs")))) for i in range(start,end) if i%24==0 or i==start}
            require(data.get("signals_actual")==expected,"Incorrect in-world signal phase")
            result["signal_samples"]=len(expected)
    result.update(ok=not failures, failures=failures)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", nargs="?", type=Path)
    parser.add_argument("--scene", type=Path, default=SCENE)
    args = parser.parse_args()
    try:
        result = check(args.scene, args.report)
    except (KeyError, IndexError, ValueError, TypeError, OSError, ArithmeticError) as exc:
        result = dict(ok=False, failures=[str(exc)])
    print(json.dumps(result, indent=2, allow_nan=False))
    sys.exit(0 if result["ok"] else 1)
