"""Pre-release motor vehicle screening on the BJ11 core, in world ENU metres.

The traffic batch includes pedestrians, riders and parked cycles. Recover only
the standard saloon/SUV and bus footprints from their baked cabin floor faces,
then intersect the fixed scenery with those oriented footprints. This avoids
mistaking bicycle frames, clothes and tyre/road contact for car body collisions.
The three cross-sections cannot certify clearance of an entire 3D scene.
"""
import json
from pathlib import Path
import re

import numpy as np
import shapely as sh

from beijing_bj10_screen import sections


JOBS = {"shangdi-hub", "fengke", "fengtai-abp"}
_HEIGHTS = (.53, .87, 1.15)
# Allow unrecognised or soft scenery to be reviewed without stopping a batch.
_SOLID = re.compile(r"guardrail|fence|barrier|bollard|hedge(?!soil)|bark|trunk|"
                    r"wall|glass|mullion|travertine|pillar|column|_l_.*(?:stone|bronze|brick)", re.I)


def _vehicles(core):
    scene = json.loads((core / "section.json").read_bytes())
    cabin = [i for i, m in enumerate(scene["materials"]) if m["name"].lower().endswith("_cabin")]
    for part in scene["batches"]:
        if not part["name"].endswith("_traffic"):
            continue
        with np.load(core / part["file"], allow_pickle=False) as mesh:
            s = mesh["loop_starts"][(mesh["loop_totals"] == 4) & np.isin(mesh["mat_indices"], cabin)]
            faces = mesh["verts"].reshape(-1, 3)[mesh["loops"][s[:, None] + np.arange(4)]].astype(float)
        for p in faces[np.ptp(faces[:, :, 2], axis=1) < .001]:
            # TransformScope.box winds the bottom face clockwise. Its second
            # edge points along the model's -Y (vehicle forward) direction.
            across, forward = np.diff(p[:3, :2], axis=0)
            if across[0] * forward[1] >= across[1] * forward[0]:
                continue
            width, length = np.linalg.norm(across), np.linalg.norm(forward)
            # Dimensions follow beijing_assets.traffic._saloon and _bus_interior_and_trim.
            if abs(width - 2.30) < .01 and length > 4:
                half_w, half_l, offset, bottom = 1.248, length / 2 + .17, 0., .33
            elif abs(width - 1.48) < .04 and abs(length - 2.46) < .01:
                half_w, half_l = (.935, 2.35) if width > 1.48 else (.905, 2.27)
                offset, bottom = .24, .32
            else:
                continue
            forward /= length
            origin = p[:, :2].mean(axis=0) + offset * forward
            a, b = forward * half_l, across / width * half_w
            body = sh.Polygon([origin + a + b, origin + a - b, origin - a - b, origin - a + b])
            yield origin, float(p[0, 2] - bottom), body


def check(job: str, model_dir: Path) -> dict:
    """Return blocking issues by vehicle and advisory edge contacts. Never write files."""
    report = dict(job=job, issues=[], warnings=[], examples=[], vehicles=0)
    if job not in JOBS:
        return report
    core = Path(model_dir) / "core"
    vehicles = list(_vehicles(core))
    report["vehicles"] = len(vehicles)
    if not vehicles:
        report["warnings"].append("No standard car/bus cabin identified. Inspect traffic manually.")
        return report
    # Ignore the outer 15 cm in the blocking test to tolerate rounded bumpers.
    # Outer/upper contacts need proof of a cut through actual automotive glass.
    inner = [body.buffer(-.15) for _, _, body in vehicles]
    body_tree = sh.STRtree([body for _, _, body in vehicles])
    contacts = [{} for _ in vehicles]
    for z in _HEIGHTS:
        slices = list(sections(core, z))
        glass = sh.STRtree([line for traffic, lines, names in slices if traffic
                            for line in lines[np.char.endswith(names, "_windshield")]])
        for traffic, lines, names in slices:
            if traffic or not len(lines):
                continue
            line_ids, car_ids = body_tree.query(lines, predicate="intersects")
            for i, k in zip(line_ids, car_ids):
                _, floor, body = vehicles[k]
                height = z - floor
                if not .30 <= height <= 1.35:
                    continue
                material = str(names[i])
                if re.search(r"asphalt|roadpaint|whiteline|yellowline|paintdivider|hedgesoil", material, re.I):
                    continue
                inside = height <= .90 and inner[k].intersects(lines[i])
                clip = lines[i].intersection(inner[k] if inside else body)
                required = bool(_SOLID.search(material)) and (inside or
                    bool(glass.query(clip, predicate="crosses").size))
                key = (material, z)
                if key in contacts[k] and (contacts[k][key]["required"] or not required):
                    continue
                hit = clip.centroid
                contacts[k][key] = dict(fixed=material, required=required,
                                        xyz=[round(hit.x, 3), round(hit.y, 3), z])
    for (origin, _, _), rows in zip(vehicles, contacts):
        if not rows:
            continue
        xy = np.round(origin, 3).tolist()
        required = sorted({r["fixed"] for r in rows.values() if r["required"]})
        names = required or sorted({r["fixed"] for r in rows.values()})
        target = report["issues"] if required else report["warnings"]
        target.append(f"vehicle {xy}: {', '.join(names)}")
        report["examples"].append(dict(vehicle_xy=xy, required=bool(required), contacts=list(rows.values())))
    return report
