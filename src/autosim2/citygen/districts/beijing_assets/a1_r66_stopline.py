"""Junction calibration with a continuous outer approach to the stop line.

All six participating cars start on straight tangents in both layouts. The
schedules, travel distances along the street and transfer frames are retained.
Only the section that returns from the outside lane to the crossing changes.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from ...ue_scripts import a1_r36_curve as curve
from .a1_r13_mall import _retain, _xy
from .a1_r51_refugepaint import _FRAME, RJ_ORIGIN

_SHOULDER = (153.30, 169.40)
_EYE = (152.38, 3.31, 2.42)
_TURNS = ((156.78, -1.99), (215.82, -5.35))


def stopline_rows():
    """Preserve the two R65 orientation angles and use a fixed 72 degree lens."""
    e, n = _xy(*_EYE[:2])
    rows = []
    for f in range(216):
        t = min(1., max(0., (f - 31.) / 145.))
        a = t**3*(10.+t*(-15.+6.*t))
        yaw, pitch = (round((1.-a)*x+a*y, 6) for x, y in zip(*_TURNS))
        rows.append([f, round(e, 6), round(n, 6), _EYE[2], yaw, pitch])
    return rows


def _panel(scene, root):
    """Shorten the steel tube, reposition both clamps and scale the panel.

    Keep the original mounting depth along the face normal. The shaft,
    clamp rings and lower reflective bands retain their diameters.
    """
    mid = "R19_Frontage"
    spec = next(m for m in scene["custom_meshes"] if m["id"] == mid)
    mesh = MeshBuilder(mid)
    _retain(mesh, (root / spec["obj_path"]).read_text("utf8"), Counter())
    position = scene["r66_straightrail"]["post_sr"]
    xyz = np.array(mesh._verts)
    sr = (xyz[:, :2] - RJ_ORIGIN) @ _FRAME - position
    post = (abs(sr[:, 0]) < .62) & (abs(sr[:, 1]) < .315)
    top = post & (xyz[:, 2] > 3.)
    if post.sum() != 1734:
        raise ValueError("Unrecognised A1 warning assembly")
    side = np.array([np.sin(np.radians(82.)), np.cos(np.radians(82.))])
    across = sr @ side
    fit = .70
    # Distinguish the ring from the clamp bar by triangle dimensions.
    resize = np.zeros(len(xyz), bool)
    for key, faces in mesh._faces_by_mat.items():
        ix = np.array(faces)[:, :, 0] - 1
        if np.any(post[ix].any(1) != post[ix].all(1)):
            raise ValueError("Attached unrelated object to sign")
        pick = top[ix].all(1) & (abs(across[ix]).max(1) > .20)
        resize[ix[pick]] = True
        if key == "r19_no_walk" and not pick.all():
            raise ValueError("Missing blue panel")
    xyz[resize, :2] += (fit-1.) * across[resize, None] * (side @ _FRAME)
    xyz[top, 2] = 3.51 + fit*(xyz[top, 2]-3.985)
    mesh._verts = xyz.tolist()
    rel = "meshes/R66_StationWarning.obj"
    mesh.export_obj(root / rel)
    spec.update(obj_path=rel, materials=mesh.materials_used)
    if mid not in scene["r66_meshes"]:
        scene["r66_meshes"].append(mid)
    return {"centre_m": 3.51, "width_m": .89*fit, "height_m": 1.335*fit,
            "base_sr_m": position, "vertices": int(post.sum())}


def _cycle_clearance(scene):
    # Keep both riders between the straightened gold fence and the curb.
    # Their front and rear wheels are animated from distinct world pivots.
    actors = {p["id"]: p for p in scene["props"]}
    lanes = {"R16_Commuter_00": 12.737, "R16_Commuter_01": 12.718}
    for car in scene["r06_traffic"]:
        key = car["id"]
        if key not in lanes:
            continue
        wheels = [w["id"] for w in scene["r17_wheels"] if w["car"] == key]
        if len(wheels) != 2 or car["axis"] != "RJ" or car["kind"] != "rider":
            raise ValueError("Incomplete cycle rig " + key)
        offset = (lanes[key] - car["lane"]) * _FRAME[1]
        for part in (key, *wheels):
            point = actors[part]["position_en_m"]
            point[:2] = (np.asarray(point[:2]) + offset).tolist()
        car["lane"] = lanes[key]
    return lanes


def finish_stopline(scene, folder):
    if scene.get("r66_stopline") or not scene.get("r66_straightrail"):
        return
    if not scene.get("r66_islandreach"):
        raise ValueError("Outside lane requires the matching extended island")
    changed = []
    for car in scene["r06_traffic"]:
        if "r36_curve" not in car:
            continue
        old = curve._profile(car["start_s"])
        car["r66_return"] = list(_SHOULDER)
        new = curve._profile(car["start_s"], car)
        if new != old or abs(new[1]) > 1.e-8:
            raise ValueError("Unexpected initial tangent " + car["id"])
        changed.append(car["id"])
    if set(changed) != set(scene["r36_divider"]["actors"]) or len(changed) != 6:
        raise ValueError("Incorrect outer lane membership")
    panel = _panel(scene, Path(folder))
    ref = next(c for c in scene["cameras"] if c["id"] == "RefugeLens")
    scene["cameras"].append(dict(ref, id="OuterLens",
        position_en_m=[*_xy(150.83, 4.31), 0.],
        description="Matching view of the extended refuge signal"))
    ref = next(c for c in scene["cameras"] if c["id"] == "CrossGate")
    scene["cameras"].append(dict(ref, id="CrossHead", bearing_deg=151.2,
        pitch_deg=.68, hfov_deg=63.8, description="Station pier and warning from the stop line"))
    scene["r66_stopline"] = dict(estimated=True, actors=changed, shoulder_sr_m=list(_SHOULDER),
                                 panel=panel, cycle_r_m=_cycle_clearance(scene), eye_sr_m=list(_EYE), pan_frames=216)
