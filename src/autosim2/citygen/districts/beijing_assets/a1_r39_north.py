"""Three northbound cars for the 48 s Hongda crossing cycle.

The existing southbound lane uses a positive road coordinate. Here the
vehicle travels toward decreasing chainage. The authored profiles use the
same clock and grade as the old lanes, and the same R35 vehicle assets.
"""
from copy import deepcopy
from math import atan2, radians
from pathlib import Path

import numpy as np

from ...ue_scripts.a1_intervals import bend, progress, signals
from .a1_r08_cars import AXLE, TRACK
from .a1_r10_hongda import ORIGIN
from .a1_r12_trim import PAINT, PLATE, _draw_sample
from .roads_streetscape import HD_BRG, _line_point


_FPS = 24
_LAST = 48 * _FPS
# R12 donor, finish, lane, distance short of the stop line, brake end,
# release, ramp, speed and out-of-view reset. Stop times wrap past 48 s.
_NORTH = (
    (0, "silver", -2.00, 4.20, 51.25, 23.56, 4.20, 11.4, 39.00),
    (1, "blue",   -2.00, 11.79, 51.52, 25.10, 4.20, 11.4, 39.75),
    (2, "sand",   -5.18, 5.72, 53.91, 24.21, 4.28, 11.1, 40.125),
)


def _tangent(lane, t):
    return atan2(bend(lane, t + .25) - bend(lane, t - .25), .50)


def _roll(distance, cut, radius):
    # Two independent integrals ignore the reset chord. The second starts
    # from the next cycle's frame 0, so the phase closes exactly at frame 1152.
    clock = np.zeros(_LAST + 1)
    clock[1:cut] = np.cumsum(distance[:cut-1])
    clock[cut:-1] = -np.cumsum(distance[cut:][::-1])[::-1]
    return -np.degrees(clock / radius)


def _path(lane, plan, wheels):
    cut = round(plan["cut"] * _FPS)
    q = np.array([progress(plan, i / _FPS) for i in range(_LAST + 1)])
    # The northbound bar is at +19.6. The lane tapers toward the station.
    t = 19.6 - q
    xy = np.array([_line_point(ORIGIN, HD_BRG, u, lane + bend(lane, u)) for u in t])
    heading = np.array([_tangent(lane, u) for u in t])
    az = radians(HD_BRG + 180.) + heading
    forward = np.column_stack((np.sin(az), np.cos(az)))
    right = np.column_stack((forward[:, 1], -forward[:, 0]))
    columns = [xy, np.degrees(az)]
    for wheel in wheels:
        x, y = wheel["xy"]
        centre = xy + x * forward + y * right
        ds = np.linalg.norm(np.diff(centre, axis=0), axis=1)
        columns.append(_roll(ds, cut, wheel["radius"]))
        # Wheel yaw relative to the body, from the local curvature. The
        # rear wheels keep the body heading. At rest the front tyres hold.
        if x > 0.:
            curvature = np.array([(_tangent(lane, u-.25) - _tangent(lane, u+.25))
                                  / (.50 / np.cos(h)) for u, h in zip(t, heading)])
            columns.append(np.degrees(np.arctan2(2*AXLE*curvature, 1. - y*curvature)))
        else:
            columns.append(np.zeros_like(q))
    data = np.column_stack(columns)
    # Preserve curved and accelerating frames. Straight constant-speed runs
    # and long stationary holds need only their ends for linear interpolation.
    keys = np.flatnonzero((np.abs(np.diff(data, n=2, axis=0)) > 1.e-7).any(axis=1)) + 1
    keys = sorted({0, cut - 1, cut, _LAST, *keys.tolist()})
    front = q + 2.42
    crossings = np.flatnonzero((front[1:] >= 0.) & (front[:-1] < 0.)) + 1
    if (len(crossings) != 1 or signals(crossings[0] / _FPS)[1] != "green"
            or np.max(np.abs(data[-1] - data[0])) > 1.e-6
            or np.flatnonzero(np.diff(q) < -.001).tolist() != [cut-1]):
        raise ValueError("Unsafe Hongda northbound cycle")
    return data.round(8).tolist(), keys


def finish_north(scene, folder):
    """Use a separate group so old vehicle identities and tracks stay intact."""
    if scene.get("r39_north"):
        return
    if scene.get("r12_loop_s") != 48 or not scene.get("r18_flow"):
        raise ValueError("Northbound vehicles require the A1 48 second signal program")
    base = {p["id"]: p for p in scene["props"]}
    radii = {w["id"]: w["radius_m"] for w in scene["r08_wheels"]}
    textures = Path(folder) / "textures"
    textures.mkdir(parents=True, exist_ok=True)
    fleet = []
    for j, (donor, color, lane, hold, stop, release, ramp, speed, cut) in enumerate(_NORTH):
        key = f"R12_Queue_{donor:02d}"
        label = f"R39_North_{j:02d}"
        plan = dict(hold=-hold, stop=stop, depart=release, ramp=ramp, speed=speed, cut=cut)
        body = deepcopy(base[key])
        plate = f"r39_north_plate_{j}"
        paint = "r22_r12_auto_" + color
        if label in base or plate in scene["materials"] or paint not in scene["materials"]:
            raise ValueError("Northbound asset conflict " + label)
        _draw_sample(335 + j).save(textures / (plate + ".png"))
        scene["textures"].append(dict(id=plate, path=f"textures/{plate}.png",
                                      srgb=True, source="generated"))
        scene["materials"][plate] = dict(scene["materials"][PLATE], texture_id=plate)
        body["material_overrides"].update({PAINT: paint, PLATE: plate})
        parts = [dict(id=label, xy=[0., 0.], radius=0.)]
        actors = [body]
        for code, x in (("F", AXLE), ("B", -AXLE)):
            for side, y in (("L", -TRACK), ("R", TRACK)):
                suffix = "_" + code + side
                actors.append(deepcopy(base[key+suffix]))
                parts.append(dict(id=label + suffix, xy=[x, y], radius=radii[key+suffix]))
        poses, keys = _path(lane, plan, parts[1:])
        e, n, yaw = poses[0][:3]
        for i, (item, actor) in enumerate(zip(parts, actors)):
            x, y = item["xy"]
            z = actor["position_en_m"][2]
            item["z"] = z
            xy = _line_point((e, n), yaw, x, y)
            angle = yaw + (poses[0][2 + i*2] if i else 0.)
            actor.update(id=item["id"], position_en_m=[*xy, z], bearing_deg=angle,
                         pitch_deg=0., roll_deg=0., tags=["R39_North"])
            scene["props"].append(actor)
        # Each pose is east, north, bearing, then (wheel pitch, steering)
        # per axle corner in FL, FR, BL, BR order. All angles in degrees.
        fleet.append(dict(id=label, lane=lane, plan=plan, cut=round(cut*_FPS),
                          parts=parts, poses=poses, keys=keys))
    scene["r39_north"] = fleet
