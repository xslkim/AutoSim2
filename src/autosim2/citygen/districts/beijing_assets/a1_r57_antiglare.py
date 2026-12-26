"""R57. Rolled front caps for the upper A1 window screens.

At the end of the outer-lane travel shot a 122 mm bay covers about 2.45
pixels. The old V exposed a narrow, sunlit sliver of its long cheek beside
a dark return. Replace just that outer V with a pressed face and inset neck.
The original heel, wing spacing, fastenings, seven slots, lower storefront
and two box liners are unchanged. Section dimensions are visual estimates.
"""
from collections import Counter
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r15_rail import _xy
from .a1_r17_portal import _check
from .a1_r41_galleria import _station_obj, _triangles
from .a1_r45_stationfinish import _BOTTOM, _HEIGHT, _LANES
from .a1_r55_louvres import _FOLD, _HEEL, _SCREEN


def _cap(mesh, d, low, high):
    # Station-local t,d, where +d points towards Hongda. The two back
    # points and the fan centre must coincide with the retained R55 shell.
    side = ((-60.800, .014), (-60.819, .006), (-60.820, .014), (-60.822, .014))
    plan = side+tuple((t, -w) for t, w in reversed(side))

    def ring(z):
        return [(*_xy(t, -d-w), z) for t, w in plan]

    bottom, top = ring(low), ring(high)
    lane = (round(d*6.25)*11+int(np.floor(d*.54))*7+round(low)) % _LANES
    v, V = (low-_BOTTOM)/_HEIGHT, (high-_BOTTOM)/_HEIGHT
    for i in range(len(plan)-1):
        if i == 3:
            # The rolled edge is now real geometry. Take only the central
            # body of the R49 chart, inside the old simulated highlight.
            u, U = (lane+.237)/_LANES, (lane+.763)/_LANES
            material = _FOLD
        else:
            u = ((d+.137)/7.031+.006*i) % 1.
            U = u+max(.0015, hypot(*np.subtract(plan[i+1], plan[i]))/7.031)
            material = _HEEL
        mesh.add_quad(bottom[i], bottom[i+1], top[i+1], top[i], material,
                      uvs=((u, v), (U, v), (U, V), (u, V)))
    for ring_pts, z, flip in ((bottom, low, True), (top, high, False)):
        # The inset neck makes a fan from the rear invalid. Build across
        # the three successive widths, then join the old fan centre.
        for j in range(3):
            mesh.add_quad(ring_pts[j], ring_pts[j+1], ring_pts[6-j], ring_pts[7-j],
                          _HEEL, uv_scale_m=.29, flip=flip)
        mesh.add_triangle(ring_pts[0], ring_pts[-1], (*_xy(-60.798, -d), z),
                          _HEEL, uv_scale_m=.29, flip=flip)


def _rebuild(root, spec):
    head, groups, xyz = _station_obj(root, spec)
    positions = [line for line in head.splitlines() if line.startswith("v ")]
    removal = Counter()
    limits = None
    for material in (_FOLD, _HEEL):
        rows, faces = _triangles(groups[material], xyz.round(4))
        tip = faces[:, :, 0] == -60.844
        # Keep both original end blades at each jamb. Set the floating
        # infill cap 22 mm behind these guides, preserving sightlines
        # across the transom and oblique views into the upper glazing.
        centres = faces[np.arange(len(faces)), tip.argmax(1), 1]
        interior = (abs(centres) > 5.26) & (abs(centres) < 10.872)
        pick = interior & tip.any(1) & (faces[:, :, 2].min(1) > 4.295)
        for i in np.flatnonzero(pick):
            sig = tuple(positions[int(v.split("/")[0])-1] for v in rows[i].split()[1:])
            removal[(material, *sig)] += 1
        if material == _FOLD:
            # Two faces per cheek. Read actual elevations including cuts;
            # do not extrapolate unbroken fins over the ventilation slots.
            panels = faces[pick]
            centres = panels[np.arange(len(panels)), tip[pick].argmax(1), 1]
            spans = np.column_stack((centres, panels[:, :, 2].min(1), panels[:, :, 2].max(1)))
            limits, hits = np.unique(spans, axis=0, return_counts=True)
            if not np.all(hits == 4) or len(np.unique(centres)) != 45:
                raise ValueError("Unexpected R56 wing centres or blade section")
        elif int(pick.sum()) != len(limits)*4 or np.ptp(faces[pick, :, 2], axis=1).any():
            raise ValueError("Unexpected R56 wing caps")

    mesh = MeshBuilder(spec["id"])
    for key in spec["materials"]:
        mesh._faces_by_mat[key] = []
    _retain(mesh, (root/spec["obj_path"]).read_text(encoding="utf8"), removal)
    if any(removal.values()):
        raise ValueError("Could not identify all original upper blade tips")
    for d, low, high in limits:
        _cap(mesh, d, low, high)
    _check(mesh)
    if mesh.materials_used != spec["materials"]:
        raise ValueError("R57 altered station material slot order")
    path = f"meshes/{spec['id']}_r57_returns.obj"
    mesh.export_obj(root/path)
    spec.update(obj_path=path)
    return len(limits), mesh.triangle_count


def _camera(scene):
    ref = next(c for c in scene["cameras"] if c["id"] == "StationScreen")
    actor = next(a for a in scene["props"] if a["mesh_id"] == _SCREEN)
    eye = np.asarray(_xy(-125.39, 15.32))
    x, y = eye+actor["position_en_m"][:2]
    e, n = np.asarray(_xy(-60.844, 6.4))-eye
    scene["cameras"].append(dict(ref, id="WingReturn", position_en_m=[float(x), float(y), 0.],
        height_above_surface_m=1.72, bearing_deg=degrees(atan2(e, n)) % 360.,
        pitch_deg=degrees(atan2(8.18-1.72, hypot(e, n))), hfov_deg=28.,
        description="Pressings and vents on the sunward wing from the outer-lane route"))


def finish_antiglare(scene, folder):
    """Use the four live R56 meshes. Retain their actors and all six groups."""
    if scene.get("r57_antiglare"):
        return
    if any(c["id"] == "WingReturn" for c in scene["cameras"]):
        raise ValueError("Duplicate WingReturn camera")
    groups = scene["r56_wings"]
    parts = [m for m in scene["custom_meshes"] if m["id"] in groups and _FOLD in m["materials"]]
    if len(parts) != 4 or any(m["materials"] != [_FOLD, _HEEL] for m in parts):
        raise ValueError("Expected four separate R56 blade groups")
    changes = {}
    total = 0
    for spec in parts:
        count, faces = _rebuild(Path(folder), spec)
        if faces != groups[spec["id"]]+20*count:
            raise ValueError("Unexpected R57 wing triangle count")
        total += count
        changes[spec["id"]] = faces
    if total != 90*3+7:
        raise ValueError("The original stepped vents are required")
    _camera(scene)
    scene.setdefault("r57_meshes", []).extend(changes)
    scene["r57_antiglare"] = dict(caps=total, width_mm=28, folded_edge_mm=2,
        neck_mm=12, setback_mm=22, upper_start_m=4.298, triangles=changes, measured=False)
