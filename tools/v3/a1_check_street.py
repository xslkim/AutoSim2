"""Check both 21 s curbside cameras against street furniture, traffic and pedestrians."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np

from a1_check_forecourt import _obstacles
from a1_check_motion import SCENE

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from autosim2.citygen.districts.beijing_assets.roads_streetscape import (
    RJ_ORIGIN,
    RJ_BRG,
)
from autosim2.citygen.ue_scripts import a1_intervals, a1_motion


def verify(scene_path, route_path, traffic=False):
    scene = json.loads(scene_path.read_bytes())
    rows = np.array(json.loads(route_path.read_bytes()), dtype=float)[:, :6]
    assert rows.shape == (504, 6) and np.array_equal(rows[:, 0], np.arange(504))
    angle = np.radians(RJ_BRG)
    basis = np.array([[np.sin(angle), np.cos(angle)], [np.cos(angle), -np.sin(angle)]])
    trail = (rows[:, 1:3] - RJ_ORIGIN) @ basis
    start, direction, offset, height = (
        (103.5, 1, -12.25, 1.72) if traffic else (142.5, -1, 13.41, 1.65)
    )
    target = np.column_stack(
        [start + direction * rows[:, 0] / 16.0, np.full(len(rows), offset)]
    )
    err = np.max(abs(trail - target))
    assert err < 0.002 and np.max(abs(rows[:, 3] - height)) < 0.002
    pan = float(np.max(abs(np.diff(rows[:, 4:], axis=0))) * 24.0)
    assert pan < 10.0
    actors = {a["id"]: a for cat in ("props", "roads", "landmarks") for a in scene[cat]}
    specs = {m["id"]: scene_path.parent / m["obj_path"] for m in scene["custom_meshes"]}
    static = {}
    for k, actor in actors.items():
        if k.startswith(("R13_Bay_", "R30_Covers_")) or k in (
            "R19_Frontage",
            "R24_Racks",
            "R26_StreetKit",
            "R36_Divider",
            "R40_RailClamps",
            "beijing_street_life",
            "beijing_street_furniture",
            "road_network_beijing",
            "beijing_guardrails",
            "R31_Rails",
            "R32_TreeBases",
        ):
            static[k] = _obstacles(specs[actor["mesh_id"]], actor, basis, trail)
    closest, uid = min((t, k) for k, t in static.items())
    assert len(static) >= 12 and closest[0] > 0.35, (uid, closest)
    cyclists, vehicles, cached = {}, {}, {}
    for item in scene["r06_traffic"]:
        actor = actors[item["id"]]
        # Conservative local vehicle boxes follow the simulated heading and
        # lane shifts, including the curved approach to the footbridge.
        path = specs[actor["mesh_id"]]
        if path not in cached:
            with path.open(encoding="utf8") as stream:
                xyz = " ".join(line[2:] for line in stream if line.startswith("v "))
            vertices = np.fromstring(xyz, sep=" ").reshape(-1, 3)
            cached[path] = np.max(abs(vertices[:, :2]), axis=0) * 0.01
        bounds = cached[path] * actor["size_m"][:2]
        rider = item.get("kind") == "rider"
        if rider:
            cfg = scene["r16_rider"]
            bounds[0] = max(bounds[0], cfg["wheelbase_m"] * 0.5 + cfg["tyre_radius_m"])
        pose = np.array(
            [
                a1_intervals.position(item, t / 24.0, actor["position_en_m"])
                for t in rows[:, 0]
            ]
        )
        yaw = np.radians(actor["bearing_deg"] + pose[:, 2])
        de, dn = (rows[:, 1:3] - pose[:, :2]).T
        local = np.column_stack(
            [de * np.sin(yaw) + dn * np.cos(yaw), de * np.cos(yaw) - dn * np.sin(yaw)]
        )
        gap = np.linalg.norm(np.maximum(abs(local) - bounds, 0.0), axis=1)
        results = cyclists if rider else vehicles
        results[item["id"]] = [round(float(gap.min()), 4), int(gap.argmin())]
    closest_vehicle = min(vehicles, key=vehicles.get)
    assert vehicles[closest_vehicle][0] > 0.5, (
        closest_vehicle,
        vehicles[closest_vehicle],
    )
    assert (
        len(cyclists) == scene["r16_rider"]["count"]
        and min(cyclists.values())[0] > 0.32
    ), cyclists
    walkers = []
    for w in scene["r08_walkers"]:
        positions = [a1_motion.sample(w, t / 24.0)["torso"][:2] for t in rows[:, 0]]
        walkers.append(np.linalg.norm(positions - rows[:, 1:3], axis=1).min())
    assert min(walkers) > 0.9
    return dict(
        frames=len(rows),
        closest_static=uid,
        clearance_m=closest[0],
        checks=len(static),
        closest_vehicle=closest_vehicle,
        vehicle_gap_m_and_frame=vehicles[closest_vehicle],
        rider_gap_m_and_frame=cyclists,
        nearest_walker_m=float(min(walkers)),
        peak_pan_deg_s=pan,
        horizontal_error_m=float(err),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", type=Path)
    parser.add_argument("--scene", type=Path, default=SCENE)
    parser.add_argument(
        "--traffic", action="store_true", help="Check the camera across the street"
    )
    args = parser.parse_args()
    print(json.dumps(verify(args.scene, args.route, args.traffic), indent=2))
