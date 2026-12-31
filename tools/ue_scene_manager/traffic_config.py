"""Configurable Multi-Modal Beijing Traffic Participant Planner & Trajectory Generator.

Supports 15 distinct traffic participant prototypes across 4 categories:
  - Passenger cars: family-sedan, hatchback, suv, estate-car (Blue/Green NEV plates & Beijing paints)
  - Commercial/Transit: jing-taxi (dual-tone Beijing taxi), city-bus, delivery-van
  - Two-wheelers: commuter (cyclist, 16 pedal poses), courier (delivery scooter rider),
    city-bicycle (parked/shared bike), delivery-scooter (parked e-scooter)
  - Pedestrians: casual-walker, dog-walker, hiker, road-worker (16 walking poses each)

Aligns every participant to real OpenStreetMap road carriageways, curb parking bays,
bicycle lanes, and sidewalks within the loaded UE project's scene bounds, and classifies
placements into:
  - `hism_instances`: Hardware-instanced batches (1 draw call per mesh+color group!)
  - `dynamic_actors`: Articulated wheeled vehicles + multi-pose animated walkers/cyclists
    with deterministic 30-FPS motion keyframes for UE LevelSequence / Play-in-Editor.
"""

from __future__ import annotations

import copy
import json
import math
from random import Random
import sqlite3
from typing import Any, Dict, List, Optional, Sequence, Tuple

import shapely as s

from ue_scene_manager.registry import OSM_SQLITE, TRAFFIC_PRESETS, VEHICLES_DIR

PASSENGER_MODELS = ["family-sedan", "hatchback", "suv", "estate-car"]
PEDESTRIAN_MODELS = ["casual-walker", "dog-walker", "hiker", "road-worker"]
PARKED_TWO_WHEEL_MODELS = ["city-bicycle", "delivery-scooter"]

# Quantized realistic Beijing automotive paint palette (kept to 8 buckets for optimal HISM batching!)
CAR_PAINTS_FUEL = ["e4e4e0", "2c3540", "bcbfc2", "556879", "28282f", "888e95"]
CAR_PAINTS_NEV = ["edeae5", "5e7b74", "273e5d", "d2d6d9"]

LANE_SPECS = {
    "motorway": {"lanes": [2.0, 5.6, 9.2], "speed_mps": (18.0, 25.0), "curb_m": 12.2, "allow_ped": False},
    "trunk": {"lanes": [2.0, 5.5, 9.0], "speed_mps": (13.0, 19.0), "curb_m": 11.4, "allow_ped": False},
    "primary": {"lanes": [1.9, 5.3], "speed_mps": (8.5, 13.5), "curb_m": 9.2, "allow_ped": True},
    "secondary": {"lanes": [1.85, 5.1], "speed_mps": (7.0, 11.5), "curb_m": 7.6, "allow_ped": True},
    "tertiary": {"lanes": [1.85], "speed_mps": (5.5, 9.5), "curb_m": 5.8, "allow_ped": True},
    "residential": {"lanes": [1.65], "speed_mps": (4.0, 6.8), "curb_m": 3.9, "allow_ped": True},
}


def load_fleet_specs() -> Dict[str, Any]:
    return json.loads((VEHICLES_DIR / "fleet.json").read_bytes())


def build_traffic_profile(
    preset_name: str = "normal",
    overrides: Optional[Dict[str, Any]] = None,
    seed: int = 5901,
) -> Dict[str, Any]:
    if preset_name not in TRAFFIC_PRESETS:
        raise ValueError(f"Unknown traffic preset '{preset_name}'. Choose from {list(TRAFFIC_PRESETS)}")
    profile = copy.deepcopy(TRAFFIC_PRESETS[preset_name])
    profile["preset"] = preset_name
    profile["seed"] = int(seed)
    if overrides:
        if "simulation_mode" in overrides and overrides["simulation_mode"]:
            profile["simulation_mode"] = overrides["simulation_mode"]
        if "nev_green_plate_ratio" in overrides and overrides["nev_green_plate_ratio"] is not None:
            profile["nev_green_plate_ratio"] = float(overrides["nev_green_plate_ratio"])
        if "dynamic_hero_radius_m" in overrides and overrides["dynamic_hero_radius_m"] is not None:
            profile["dynamic_hero_radius_m"] = float(overrides["dynamic_hero_radius_m"])
        if "pinned_actors_file" in overrides and overrides["pinned_actors_file"]:
            profile["pinned_actors_file"] = str(overrides["pinned_actors_file"])
        for k, v in (overrides.get("counts") or {}).items():
            if v is not None and k in profile["counts"]:
                profile["counts"][k] = max(0, int(v))
    return profile


def _query_road_segments(
    bboxes: Sequence[Sequence[float]],
    panorama_mode: bool = False,
) -> List[Tuple[s.LineString, str, bool]]:
    allowed = ("motorway", "trunk", "primary") if panorama_mode else tuple(LANE_SPECS.keys())
    placeholders = ",".join("?" for _ in allowed)
    segments: List[Tuple[s.LineString, str, bool]] = []
    seen_wkb = set()

    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        for b in bboxes:
            x0, y0, x1, y1 = float(b[0]), float(b[1]), float(b[2]), float(b[3])
            rows = con.execute(
                f"""
                SELECT f.subtype, f.tags, f.geom
                FROM spatial sp JOIN features f USING(id)
                WHERE f.kind='road' AND f.subtype IN ({placeholders})
                  AND sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
                ORDER BY f.id
                """,
                (*allowed, x0, x1, y0, y1),
            ).fetchall()
            clip = s.box(x0 + 12.0, y0 + 12.0, x1 - 12.0, y1 - 12.0)
            for sub, ts, blob in rows:
                if blob in seen_wkb:
                    continue
                seen_wkb.add(blob)
                tags = json.loads(ts)
                if tags.get("tunnel") == "yes" or tags.get("bridge") == "yes":
                    continue
                g = s.from_wkb(blob).intersection(clip)
                oneway = tags.get("oneway") in ("yes", "1", "true")
                for part in s.get_parts(g):
                    if part.geom_type == "LineString" and part.length >= (85.0 if panorama_mode else 28.0):
                        segments.append((part, sub, oneway))
    return segments


def _sample_along_line(line: s.LineString, dist_m: float, right_offset_m: float, reverse_dir: bool = False) -> Tuple[float, float, float]:
    """Return (east_m, north_m, yaw_rad_ccw_from_east) at `dist_m` with `right_offset_m`."""
    d0 = max(0.0, min(line.length - 0.5, dist_m - 0.4))
    d1 = min(line.length, d0 + 0.8)
    p0 = line.interpolate(d0)
    p1 = line.interpolate(d1)
    p = line.interpolate(min(line.length, max(0.0, dist_m)))
    dx, dy = p1.x - p0.x, p1.y - p0.y
    yaw = math.atan2(dy, dx)
    if reverse_dir:
        yaw = (yaw + math.pi) % (2.0 * math.pi)
    # Right-hand perpendicular vector for heading `yaw` is (sin(yaw), -cos(yaw))
    rx, ry = math.sin(yaw), -math.cos(yaw)
    return p.x + rx * right_offset_m, p.y + ry * right_offset_m, yaw


def generate_traffic_plan(
    traffic_profile: Dict[str, Any],
    parcel_bounds: Sequence[Sequence[float]],
    cameras: Sequence[Dict[str, Any]],
    mode: str = "district",
) -> Dict[str, Any]:
    """Generate collision-checked placements & 30-FPS trajectories for UE 5.9."""
    counts = traffic_profile["counts"]
    total_requested = sum(counts.values())
    fleet_specs = load_fleet_specs()

    if total_requested == 0:
        return {
            "profile": traffic_profile,
            "summary": {"total_participants": 0, "dynamic_actors": 0, "hism_instances": 0, "by_category": counts},
            "actors": [],
        }

    rng = Random(traffic_profile.get("seed", 5901))
    pano_only = mode == "panorama" or not parcel_bounds
    search_boxes = list(parcel_bounds) if parcel_bounds else [[-16000.0, -14000.0, 15000.0, 16000.0]]
    segments = _query_road_segments(search_boxes, panorama_mode=pano_only)
    if not segments and mode == "hybrid":
        segments = _query_road_segments([[-16000.0, -14000.0, 15000.0, 16000.0]], panorama_mode=True)

    major_segs = [seg for seg in segments if seg[1] in ("motorway", "trunk", "primary", "secondary")]
    street_segs = [seg for seg in segments if LANE_SPECS[seg[1]]["allow_ped"]]
    if not major_segs:
        major_segs = segments
    if not street_segs:
        street_segs = segments

    occupied: List[Tuple[float, float, float]] = []  # (x, y, radius_m)

    def _can_place(x: float, y: float, min_r: float) -> bool:
        for ox, oy, orad in occupied:
            lim = min_r + orad
            if (x - ox) ** 2 + (y - oy) ** 2 < lim * lim:
                return False
        occupied.append((x, y, min_r))
        return True

    cam_pts = [(float(c["eye"][0]), float(c["eye"][1])) for c in (cameras or ())]
    sim_mode = traffic_profile.get("simulation_mode", "hybrid")
    hero_r2 = float(traffic_profile.get("dynamic_hero_radius_m", 160.0)) ** 2
    nev_ratio = float(traffic_profile.get("nev_green_plate_ratio", 0.28))

    actors: List[Dict[str, Any]] = []

    pinned_file = traffic_profile.get("pinned_actors_file")
    if pinned_file:
        p_path = OSM_SQLITE.parents[2] / str(pinned_file) if not str(pinned_file).startswith(("E:", "e:", "/", "\\")) else None
        from pathlib import Path as _Path
        pf = p_path if (p_path and p_path.is_file()) else _Path(str(pinned_file))
        if pf.is_file():
            pinned_list = json.loads(pf.read_bytes())
            for idx_p, pa in enumerate(pinned_list, start=1):
                m_p = pa.get("model", "family-sedan")
                if m_p not in fleet_specs:
                    continue
                px, py, pz = [float(c) for c in pa["enu"]]
                half_l = float(fleet_specs[m_p]["dim"][0]) * 0.5 + 0.35
                occupied.append((px, py, half_l))
                actors.append(
                    {
                        "id": pa.get("id", f"TP_pinned_{idx_p:03d}"),
                        "category": pa.get("category", "parked_cars"),
                        "model": m_p,
                        "role": pa.get("role", "park_car"),
                        "enu": [round(px, 3), round(py, 3), round(pz, 3)],
                        "yaw_deg": round(float(pa.get("yaw_deg", 0.0)), 2),
                        "speed_mps": 0.0,
                        "paint": str(pa.get("paint", "e4e4e0")).lstrip("#").lower(),
                        "plate_type": pa.get("plate_type", "blue_fuel"),
                        "pose": int(pa.get("pose", 0)),
                        "dynamic": False,
                        "keyframes": [],
                    }
                )

    def _spawn_group(
        category: str,
        count: int,
        pool: Sequence[Tuple[s.LineString, str, bool]],
        model_fn: Any,
        role: str,
    ) -> None:
        if count <= 0 or not pool:
            return
        # Weight segment selection by length, biasing slightly toward segments near registered cameras
        weights = []
        for line, sub, _ in pool:
            c = line.centroid
            near_bonus = 3.2 if any((c.x - cx) ** 2 + (c.y - cy) ** 2 < 650.0**2 for cx, cy in cam_pts) else 1.0
            weights.append(line.length * near_bonus)

        placed = 0
        attempts = 0
        while placed < count and attempts < count * 18:
            attempts += 1
            line, sub, oneway = rng.choices(pool, weights=weights, k=1)[0]
            spec = LANE_SPECS[sub]
            model = model_fn()
            dim = fleet_specs[model]["dim"]
            half_len = float(dim[0]) * 0.5 + (1.6 if role == "flow" else 0.45)

            rev = False if oneway else (rng.random() < 0.5)
            d_along = rng.uniform(8.0, max(9.0, line.length - 8.0))

            if role == "flow":
                lane_off = rng.choice(spec["lanes"])
                if model == "city-bus":
                    lane_off = spec["lanes"][-1]  # outer bus lane
                vmin, vmax = spec["speed_mps"]
                speed = rng.uniform(vmin, vmax) * (0.78 if model in ("city-bus", "delivery-van") else 1.0)
                z_ground = 0.01
            elif role == "bike_flow":
                lane_off = spec["curb_m"] - 1.15
                speed = rng.uniform(3.4, 6.2) if model == "commuter" else rng.uniform(5.2, 8.6)
                z_ground = 0.01
            elif role == "park_car":
                lane_off = spec["curb_m"] - 0.55
                speed = 0.0
                z_ground = 0.01
            elif role == "park_bike":
                lane_off = spec["curb_m"] + 1.35
                speed = 0.0
                z_ground = 0.12
            else:  # pedestrian sidewalk
                lane_off = spec["curb_m"] + rng.uniform(1.65, 3.05)
                speed = rng.uniform(1.05, 1.55)
                z_ground = 0.12

            x, y, yaw = _sample_along_line(line, d_along, lane_off, reverse_dir=rev)
            if role == "park_bike":
                yaw += math.pi * 0.42  # angled herringbone curbside bike rack parking

            if not _can_place(x, y, half_len):
                continue

            is_nev = rng.random() < nev_ratio if model in PASSENGER_MODELS else (model == "city-bus")
            if model == "jing-taxi":
                paint = "d8a128"
            elif model == "city-bus":
                paint = "297ab3"
            elif model == "delivery-van":
                paint = "e2e2df"
            elif model in PASSENGER_MODELS:
                paint = rng.choice(CAR_PAINTS_NEV if is_nev else CAR_PAINTS_FUEL)
            else:
                paint = "ffffff"

            n_poses = int(fleet_specs[model]["poses"])
            pose_idx = rng.randrange(n_poses) if n_poses > 1 else 0

            near_cam = any((x - cx) ** 2 + (y - cy) ** 2 <= hero_r2 for cx, cy in cam_pts)
            is_dynamic = (
                speed > 0.05
                and (sim_mode == "dynamic" or (sim_mode == "hybrid" and near_cam))
                and sum(1 for a in actors if a["dynamic"]) < 64
            )

            # Precompute a smooth 6-second trajectory along the real curved OSM LineString for dynamic actors
            keyframes = []
            if is_dynamic:
                dir_sign = -1.0 if rev else 1.0
                for step_k in range(0, 13):  # 0.0s .. 6.0s at 0.5s intervals
                    t_sec = step_k * 0.5
                    s_pos = d_along + dir_sign * speed * t_sec
                    s_clamped = max(1.0, min(line.length - 1.0, s_pos))
                    kx, ky, kyaw = _sample_along_line(line, s_clamped, lane_off, reverse_dir=rev)
                    keyframes.append(
                        {
                            "t": round(t_sec, 2),
                            "enu": [round(kx, 3), round(ky, 3), round(z_ground, 3)],
                            "yaw_deg": round(math.degrees(kyaw), 2),
                            "travel_m": round(abs(s_clamped - d_along), 3),
                        }
                    )

            placed += 1
            actors.append(
                {
                    "id": f"TP_{category}_{placed:03d}",
                    "category": category,
                    "model": model,
                    "role": role,
                    "enu": [round(x, 3), round(y, 3), round(z_ground, 3)],
                    "yaw_deg": round(math.degrees(yaw), 2),
                    "speed_mps": round(speed, 2),
                    "paint": paint,
                    "plate_type": "green_nev" if is_nev else ("yellow_bus" if model == "city-bus" else "blue_fuel"),
                    "pose": pose_idx,
                    "dynamic": is_dynamic,
                    "keyframes": keyframes,
                }
            )

    _spawn_group("buses", counts["buses"], major_segs, lambda: "city-bus", "flow")
    _spawn_group("taxis", counts["taxis"], major_segs, lambda: "jing-taxi", "flow")
    _spawn_group("vans", counts["vans"], major_segs, lambda: "delivery-van", "flow")
    _spawn_group("passenger_cars", counts["passenger_cars"], segments, lambda: rng.choice(PASSENGER_MODELS), "flow")
    _spawn_group("parked_cars", counts["parked_cars"], street_segs, lambda: rng.choice(PASSENGER_MODELS), "park_car")
    _spawn_group("cyclists", counts["cyclists"], street_segs, lambda: "commuter", "bike_flow")
    _spawn_group("couriers", counts["couriers"], street_segs, lambda: "courier", "bike_flow")
    _spawn_group("parked_two_wheelers", counts["parked_two_wheelers"], street_segs, lambda: rng.choice(PARKED_TWO_WHEEL_MODELS), "park_bike")
    _spawn_group("pedestrians", counts["pedestrians"], street_segs, lambda: rng.choice(PEDESTRIAN_MODELS), "walk")

    dyn_cnt = sum(1 for a in actors if a["dynamic"])
    hism_cnt = len(actors) - dyn_cnt
    by_cat: Dict[str, int] = {}
    for a in actors:
        by_cat[a["category"]] = by_cat.get(a["category"], 0) + 1

    return {
        "profile": traffic_profile,
        "summary": {
            "total_participants": len(actors),
            "dynamic_actors": dyn_cnt,
            "hism_instances": hism_cnt,
            "by_category": by_cat,
        },
        "actors": actors,
    }
