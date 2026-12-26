"""Rongjing approach paint and the displaced end cap on the cycle fence.

S09 and P05b indicate a separate left-turn pocket beside the narrow gold
median. Chainages are estimates in the existing street frame. Keep the R31
paint atlas and the R25 stop-bar registration in place on the through lanes.
"""

from pathlib import Path

import numpy as np

from . import a1_r27_grove as obj
from .a1_r13_mall import _xy
from .a1_r31_rails import _AXES
from .roads_streetscape import RJ_BRG

_ROAD = "beijing_roads"
_FURNITURE = "beijing_street_furniture"
_WHITE, _ARROW, _LANE = "road_marking_white", "r31_arrow", "r31_lane"
_STOP = "r25_crossing"
_INNER_EDGE = -.54  # The R57 double line ends at r=-.5775.


# Replace the old chisel-shaped left tip with a 45-degree bend and
# symmetric arrowhead. Retain its corner order and R31 edge-wear UVs.
_TURN = {
    (141.55, 3.39): (141.55, .53), (144.65, 3.39): (144.57, .53),
    (145.25, 3.00): (144.99, .11), (145.52, 3.14): (145.22, .34),
    (144.92, 2.46): (145.32, -.40), (144.38, 2.76): (144.62, -.26),
    (144.62, 2.90): (144.85, -.03), (144.28, 3.19): (144.49, .33),
    (141.55, 3.19): (141.55, .33),
}


def _section(faces, inside, count, name):
    """Reject a cut through any neighbouring face before changing one corner."""
    mask = inside[faces[:, :, 0]]
    selected = mask.all(axis=1)
    if selected.sum() != count or np.any(mask.any(axis=1) != selected):
        raise ValueError(f"Unexpected R68 {name} topology, found {selected.sum()} faces")
    return selected


def _translate(fields, grid, faces, ds, dr, slot, adjust=None):
    """Copy OBJ corners locally, retaining the source normal and chart seams."""
    points, charts, normals = fields
    result = faces.copy()
    for corner in result.reshape(-1, 3):
        idx, tex, _ = corner
        s, r = grid[idx]
        delta_s, delta_r = ds, dr
        if adjust == "turn":
            x, y = _TURN[round(s, 2), round(r, 2)]
            delta_s, delta_r = x - s, y - r
        elif adjust == "divider":
            # Trim the copied solid at the upstream end of the new pocket.
            delta_s = 1.2 if s < 134. else 0.
        elif adjust == "stop" and r < 2.:
            delta_r = _INNER_EDGE - 1.865
        xyz = np.fromstring(points[idx][2:], sep=" ")
        xyz[:2] += 100. * (_AXES @ (delta_s, delta_r))
        corner[0] = len(points)
        points.append("v %.3f %.3f %.3f" % tuple(xyz))
        if adjust in ("stop", "divider"):
            u, v = map(float, charts[tex].split()[1:])
            if slot == _STOP:
                # The stop line samples the same 28 m wide crossing chart.
                u += delta_r / 28.
            elif slot == _LANE:
                # Offset the wear pattern along the ribbon without rescaling it.
                u += delta_s / 37.83 + .267
            elif adjust == "stop" and u > 4.:
                u = (10.415 - _INNER_EDGE) * .5
            elif adjust == "divider" and u > 4.:
                u = 18. / 4.
            corner[1] = len(charts)
            charts.append(f"vt {u:.8f} {v:.8f}")
    if adjust == "turn" and slot == _WHITE:
        for tri in result:
            a, b, c = (np.fromstring(points[i][2:], sep=" ") for i in tri[:, 0])
            n = np.cross(b - a, c - a)
            n /= np.linalg.norm(n)
            tri[:, 2] = len(normals)
            normals.append("vn %.7f %.7f %.7f" % tuple(n))
    return result


def _paint(fields, grid, groups):
    s, r = grid.T
    # The s=135..144.79 amber lines bounded the defunct broad island.
    # Remove both the textured tops and the original vertical edge faces.
    for key, count in (("road_marking_yellow", 16), ("r25_amber", 4)):
        faces = groups[key]
        band = (s > 134.99) & (s < 144.80) & (abs(abs(r) - 1.85) < .076)
        groups[key] = faces[~_section(faces, band, count, key)]

    # Move the complete left arrow across one lane. Copy a straight arrow
    # from the previous row to avoid repeating the neighbour's chipped edges.
    # All selections use the input indices, never the newly emitted corners.
    left = (s > 141.54) & (s < 145.53) & (r > 2.45) & (r < 3.40)
    through = (s > 124.49) & (s < 129.56) & (r > 5.80) & (r < 6.46)
    divider = (s > 133.79) & (s < 153.01) & (abs(r - 4.70) < .076)
    stop = (s > 153.18) & (s < 153.62) & (r > 1.86) & (r < 10.42)
    for key in (_WHITE, _ARROW, _LANE, _STOP):
        faces = groups[key].copy()
        additions = [faces]
        if key in (_WHITE, _ARROW):
            ix = _section(faces, left, 18 if key == _WHITE else 7, "turn")
            source = _section(faces, through, 14 if key == _WHITE else 5, "straight")
            additions.append(_translate(fields, grid, faces[source], 17., -2.85, key))
            faces[ix] = _translate(fields, grid, faces[ix], 0., 0., key, "turn")
        if key in (_WHITE, _LANE):
            source = _section(groups[key], divider, 10 if key == _WHITE else 2, "divider")
            strip = faces[source]
            if key == _WHITE:
                # Leave the underside open at the asphalt plane, as on the stop bar.
                raised = [any(float(fields[0][i].split()[-1]) > 1.81 for i in tri[:, 0])
                          for tri in strip]
                if sum(raised) != 8:
                    raise ValueError("Unexpected R31 paint side walls")
                strip = strip[raised]
            additions.append(_translate(fields, grid, strip, 0., -2.85, key, "divider"))
        if key in (_WHITE, _STOP):
            ix = _section(groups[key], stop, 8 if key == _WHITE else 2, "stop bar")
            faces[ix] = _translate(fields, grid, faces[ix], 0., 0., key, "stop")
        groups[key] = np.concatenate(additions)


def _cap(fields, grid, groups):
    # The original R10 terminal uses a different mesh from the R31 fence.
    # Both rails, post, sleeve and foundation move rigidly to its R66 end.
    s, r = grid.T
    mask = (s > 150.10) & (s < 151.05) & (abs(r - 10.42) < .121)
    counts = {"concrete_dark": 36, "r05_road_fence": 24, "portal_metal_dark": 36, "bike_yellow": 36}
    for slot, count in counts.items():
        faces = groups[slot]
        ix = _section(faces, mask, count, slot)
        faces[ix] = _translate(fields, grid, faces[ix], 0., 1.34, slot)
    return sum(counts.values())


def finish_turnpaint(scene, folder):
    if scene.get("r68_turnpaint") or not scene.get("r67_carwindows"):
        return
    if any(c["id"] == "TurnArrows" for c in scene["cameras"]):
        raise ValueError("Duplicate TurnArrows camera")
    root = Path(folder)
    meshes = {m["id"]: m for m in scene["custom_meshes"]}
    for mid in (_ROAD, _FURNITURE):
        spec = meshes[mid]
        fields, grid, groups = obj._read(root / spec["obj_path"])
        if list(groups) != spec["materials"]:
            raise ValueError("Changed approach material slots on " + mid)
        if mid == _ROAD:
            _paint(fields, grid, groups)
        else:
            cap_faces = _cap(fields, grid, groups)
        rel = f"meshes/{mid}_r68_approach.obj"
        obj._write(root / rel, mid, fields, groups)
        spec["obj_path"] = rel
        changed = scene.setdefault("r68_meshes", [])
        if mid not in changed:
            changed.append(mid)

    ref = next(c for c in scene["cameras"] if c["id"] == "OuterLens")
    scene["cameras"].append(dict(
        ref, id="TurnArrows", position_en_m=[*_xy(139.3, 1.4), 0.],
        height_above_surface_m=6.35, bearing_deg=RJ_BRG, pitch_deg=-48.7, hfov_deg=83.5,
        focus_id="road_network_beijing", description="Approach arrows, narrow median and motor stop line towards Hongda",
    ))
    scene["r68_turnpaint"] = dict(
        estimated=True, left_sr_m=[144., .43], straight_sr_m=[144., 3.28],
        divider_s_m=[135., 153.], divider_r_m=1.85, stop_r_m=[_INNER_EDGE, 10.415],
        stop_s_m=[153.19, 153.61], retired_yellow_faces=20,
        end_cap_sr_m=[150.923, 11.76], end_cap_faces=cap_faces,
    )
