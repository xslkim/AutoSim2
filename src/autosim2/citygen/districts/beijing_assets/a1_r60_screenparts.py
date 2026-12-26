"""R60. Localise the conventional shadow casters on the two A1 screens.

Keep each folded R58 blade whole. Split the liners along their existing
planes, interpolating UVs on each original triangle independently. Three
vertical strips reduce projected sun bounds without multiplying sections
at the height changes. No material, shadow or Nanite overrides.
"""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np

from .a1_r15_rail import _xy
from .a1_r27_grove import _read, _write
from .a1_r41_galleria import RIGHT, ST_CENTER
from .a1_r55_louvres import _FOLD, _HEEL, _SCREEN, _TRAY
from .a1_r59_canopy import _axes


def _positions(fields):
    return np.asarray([row[2:].split() for row in fields[0]], dtype=float)*.01


def _blades(lateral, groups):
    """Index the actual R55 122 mm centres, including the seven vent cuts."""
    row = np.rint((lateral-5.260)/.122).astype(int)
    if (not np.array_equal(np.unique(row[1:]), np.arange(47))
            or np.max(np.abs(lateral[1:]-5.260-.122*row[1:])) > .0381):
        raise ValueError("Unexpected A1 folded profiles")
    strip = np.searchsorted((16, 31), row, side="right")
    cells = [{} for _ in range(3)]
    for key, faces in groups.items():
        labels = strip[faces[:, :, 0]]
        if np.ptp(labels, axis=1).any():
            raise ValueError("A1 split crosses a blade")
        for i, cell in enumerate(cells):
            cell[key] = faces[labels[:, 0] == i]
    if any(not len(block) for cell in cells for block in cell.values()):
        raise ValueError("Empty A1 blade section")
    return cells


def _liner(fields, lateral, groups):
    """Clip each existing triangle to thirds. No new sidewalls at cuts.

    Each liner has 4 end triangles and 6 spanning triangles. The latter
    have independent UV frames, even on a common diagonal. Order every
    edge from inner to outer jamb so shared positions interpolate identically.
    """
    faces = groups[_TRAY]
    side = np.where(lateral < 8.073, 0, 3)
    ends = np.where(side[1:] == 0, 5.237, 10.909)
    if len(faces) != 10 or np.max(np.abs(lateral[1:]-ends)) > .0001:
        raise ValueError("Unexpected A1 liner profile")
    cells = [[] for _ in range(3)]

    def section(p, q, cut):
        if side[p[0]] > side[q[0]]:
            p, q = q, p
        if p[2] != q[2]:
            raise ValueError("Expected flat normals on each A1 liner triangle")
        ids = []
        for channel, prefix in enumerate(("v ", "vt ")):
            lines = fields[channel]
            a = np.fromstring(lines[p[channel]][len(prefix):], sep=" ")
            b = np.fromstring(lines[q[channel]][len(prefix):], sep=" ")
            values = ((3-cut)*a+cut*b)/3.
            ids.append(len(lines))
            lines.append(prefix+" ".join(f"{v:.10f}" for v in values))
        return (*ids, p[2])

    for face in faces.tolist():
        for i, cell in enumerate(cells):
            polygon = []
            for p, q in zip(face, face[1:]+face[:1]):
                a, b = side[p[0]], side[q[0]]
                if i <= a <= i+1:
                    polygon.append(p)
                for cut in ((i, i+1) if a < b else (i+1, i)):
                    if min(a, b) < cut < max(a, b):
                        polygon.append(section(p, q, cut))
            for j in range(1, len(polygon)-1):
                cell.append((polygon[0], polygon[j], polygon[j+1]))
    if list(map(len, cells)) != [11, 12, 11]:
        raise ValueError("Unexpected A1 liner subdivision")
    return [{_TRAY: np.asarray(cell, dtype=np.int64)} for cell in cells]


def _bounds(xyz, groups, sun):
    """World AABB and a conservative directional projection, not VSM pages."""
    vertices = np.concatenate(list(groups.values()))[:, :, 0]
    span = np.ptp(xyz[vertices], axis=(0, 1))
    return dict(span_m=span.round(4).tolist(),
                sun_rect_m2=round(float(np.prod(span@sun+.25)), 4))


def _camera(scene, actor):
    ref = next(c for c in scene["cameras"] if c["id"] == "StationScreen")
    eye = np.asarray(_xy(-73.3, 1.2))
    x, y = eye+actor["position_en_m"][:2]
    e, n = np.asarray(_xy(-60.844, 4.3))-eye
    scene["cameras"].append(dict(ref, id="CapDetail",
        position_en_m=[float(x), float(y), 0.], height_above_surface_m=1.74,
        bearing_deg=degrees(atan2(e, n)) % 360.,
        pitch_deg=degrees(atan2(5.5-1.74, hypot(e, n))), hfov_deg=57.6,
        description="Folded screen, right jamb and clerestory from the A1 forecourt"))


def finish_screenparts(scene, folder):
    """Keep six parent IDs and their transforms. Add two strips per parent."""
    if scene.get("r60_screenparts") or not scene.get("r58_folded"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    actors = {a["mesh_id"]: a for a in scene["props"] if a.get("mesh_id") in scene["r56_wings"]}
    if len(actors) != 6 or any(c["id"] == "CapDetail" for c in scene["cameras"]):
        raise ValueError("Missing A1 screens or duplicate CapDetail")
    _, light = _axes(scene["lighting"])
    records = {}
    for mid, original in scene["r56_wings"].items():
        spec, actor = specs[mid], actors[mid]
        if (actor["id"] != mid or actor["bearing_deg"] != 90. or actor["pitch_deg"]
                or actor["roll_deg"] or actor["size_m"] != [1., 1., 1.]
                or actor["material_overrides"] or not actor["cast_shadow"]
                or mid in scene["nanite_meshes"] or mid not in scene["r09_import_normals"]):
            raise ValueError("Unexpected A1 screen settings on "+mid)
        fields, _, groups = _read(root/spec["obj_path"])
        if (list(groups) != spec["materials"] or list(groups) not in ([_FOLD, _HEEL], [_TRAY])
                or sum(map(len, groups.values())) != original):
            raise ValueError("Expected restored R58 screen sections on "+mid)
        xyz = _positions(fields)
        lateral = np.abs((xyz[:, :2]-ST_CENTER)@RIGHT)
        before = _bounds(xyz, groups, light)
        liner = _TRAY in groups
        cells = _liner(fields, lateral, groups) if liner else _blades(lateral, groups)
        if liner:
            xyz = _positions(fields)
        parts = {}
        total = 0
        for index, cell in enumerate(cells):
            uid = f"R60_{mid}_{index}" if index else mid
            path = f"meshes/{uid}_r60_strip.obj"
            if index and uid in specs:
                raise ValueError("Duplicate screen strip "+uid)
            count = _write(root/path, uid, fields, cell)
            total += count
            parts[uid] = dict(triangles=count, **_bounds(xyz, cell, light))
            if index:
                scene["custom_meshes"].append(dict(spec, id=uid, obj_path=path, materials=list(cell)))
                scene["props"].append(dict(actor, id=uid, mesh_id=uid))
                scene["r09_import_normals"].append(uid)
            else:
                spec.update(obj_path=path)
            scene.setdefault("r60_meshes", []).append(uid)
        if total != original+(24 if liner else 0):
            raise ValueError("Incorrect screen triangle count on "+mid)
        records[mid] = dict(original=original, before=before, parts=parts)
    scene["r60_screenparts"] = records
    _camera(scene, actors[_SCREEN])
