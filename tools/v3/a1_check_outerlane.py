"""Check the outside-lane sweep against low roadside fittings and the refuge.

Uses the largest vehicle envelope in this lane, including the mirrors, at
2 cm chainage increments. Axis-aligned triangle bounds are conservative.
The resulting clearances are for this scene, not surveyed road dimensions.
"""
import json
from pathlib import Path
import re
import sys

import numpy as np

from a1_check_motion import SCENE
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_BRG, RJ_ORIGIN
from autosim2.citygen.ue_scripts import a1_r36_curve as curve

CHECK = ("beijing_street_furniture", "beijing_guardrails", "road_network_beijing",
         "beijing_street_life", "R31_Rails", "R36_Divider", "R40_RailClamps",
         "R19_Frontage", "R13_Median", "R24_Racks", "R23_Overpass", "R26_StreetKit")


def _boxes(path, actor):
    header, sep, groups = path.read_text("utf8").partition("\nusemtl ")
    if not sep or actor.get("pitch_deg", 0.) or actor.get("roll_deg", 0.):
        raise ValueError("Unsupported static orientation or format " + actor["id"])
    head = header.split("\nvt ", 1)[0].splitlines()
    v = np.fromstring(" ".join(row[2:] for row in head if row.startswith("v ")),
                      sep=" ").reshape(-1, 3) * .01
    v *= np.array(actor["size_m"])
    a = np.radians(90. - actor["bearing_deg"])
    b = np.radians(RJ_BRG)
    first, second = np.sin(b), np.cos(b)
    e, n, z = actor["position_en_m"]
    v[:, :2] = (v[:, :2] @ [[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]
                + [e, n] - RJ_ORIGIN) @ [[first, second], [second, -first]]
    v[:, 2] += z
    f = np.array(re.findall(r"^f (\d+)/\S+ (\d+)/\S+ (\d+)/\S+", groups, re.M), dtype=np.int32)-1
    if len(f) != groups.count("\nf ") or not len(f):
        raise ValueError("Cannot read all triangles of " + actor["id"])
    lo, hi = v[f].min(1), v[f].max(1)
    hit = ((hi[:, 0] > 121.) & (lo[:, 0] < 174.) &
           (hi[:, 1] > 6.8) & (lo[:, 1] < 12.5) &
           (hi[:, 2] > .07) & (lo[:, 2] < 3.2))
    return np.unique(np.column_stack((lo[hit, :2], hi[hit, :2])).round(5), axis=0)


def _clearance(boxes, poses):
    if len(boxes) == 0:
        return None
    left, bottom, right, top = boxes.T
    cx, cy = .5*(right+left), .5*(bottom+top)
    ex, ey = .5*(right-left), .5*(top-bottom)
    hx, hy = 3.68, 1.18
    best = 10., 0.
    for s, r, a in poses:
        ca, sa = np.cos(a), np.sin(a)
        u, v = abs(ca), abs(sa)
        dx, dy = cx-s, cy-r
        ds = abs(dx)-ex-(hx*u+hy*v)
        dr = abs(dy)-ey-(hx*v+hy*u)
        keep = (ds < best[0]) & (dr < best[0])
        if not keep.any():
            continue
        length = abs(ca*dx[keep]+sa*dy[keep])-hx-ex[keep]*u-ey[keep]*v
        width = abs(-sa*dx[keep]+ca*dy[keep])-hy-ex[keep]*v-ey[keep]*u
        gap = float(np.max([length, width, ds[keep], dr[keep]], axis=0).min())
        best = min(best, (gap, float(s)))
    return [round(x, 4) for x in best]


def verify(path):
    scene = json.loads(path.read_bytes())
    rigs = [c for c in scene["r06_traffic"] if "r36_curve" in c]
    if len(rigs) != 6 or len({tuple(c["r66_return"]) for c in rigs}) != 1:
        raise ValueError("All six cars need the same lane")
    actors = {a["id"]: a for key in ("props", "roads", "landmarks", "buildings", "vegetation")
              for a in scene.get(key, [])}
    meshes = {m["id"]: m for m in scene["custom_meshes"]}
    poses = []
    for s in np.linspace(126., 169.4, 2171):
        offset, heading, _ = curve._profile(s, rigs[0])
        poses.append((s, curve.LANE+offset, heading))
    result = {}
    for key in CHECK:
        actor = actors[key]
        mesh = meshes[actor["mesh_id"]]
        boxes = _boxes(path.parent / mesh["obj_path"], actor)
        closest = _clearance(boxes, poses)
        if closest:
            result[key] = closest
    gap, where, uid = min((*pair, k) for k, pair in result.items())
    if gap < .05:
        raise ValueError(f"Outer lane blocked at s={where:.2f} by {uid}, envelope gap {gap:.4f} m")
    return dict(samples=len(poses), static_meshes=len(CHECK), nearest=uid,
                envelope_gap_m=gap, chainage_m=where, per_mesh=result)


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1]) if len(sys.argv) > 1 else SCENE), indent=2))
