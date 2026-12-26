"""Rongjing approach to the narrow central fence, estimated from S09.

Remove only the raised east R13 pavement. The R11 asphalt below it is
continuous. Retain the original lid chart and carry the worn R57 paint
along the extended fence without a second asphalt layer or a new decal.
"""

from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r13_mall import _retain, _xy
from .a1_r27_grove import _read
from .a1_r31_rails import _AXES
from .a1_r45_crosswear import _COVER, _FLAGS, _KERB
from .a1_r57_medianpaint import _END, _LINES, _MEDIAN
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

_REACH = 153.24  # End of the shoe at s=153.08.
_RAIL = -1.04
_COVER_SR = (139.6, 0.50)
_GRADE = 0.018
_LID = 0.020
_PAINT = 0.022


def _strip(path):
    """Keep other refuges, lamp bases and bridge accessories by exact face."""
    fields, sr, groups = _read(path)
    s, r = sr.T
    apron = (s > 135.149) & (s < 144.801) & (abs(r) < 1.561)
    cap = (abs(s - _END) < 0.0001) & (abs(r - _RAIL) < 0.463)
    remove, counts = Counter(), {}
    for slot, faces in groups.items():
        indices = faces[:, :, 0]
        selected = apron[indices]
        if np.any(selected.any(1) != selected.all(1)):
            raise ValueError("Joined R13 east refuge and retained pavement")
        if slot == _COVER:
            if selected.all(1).sum() != 20:
                raise ValueError("Unexpected east inspection cover")
            continue
        mask = selected.all(1) | cap[indices].all(1)
        if not mask.any():
            continue
        counts[slot] = int(mask.sum())
        remove.update((slot, *(fields[0][i] for i in row)) for row in indices[mask])
    # Two stone lifts, four transverse joints, the old 12 mm cover support
    # and just the four vertical end caps of the existing longitudinal lines.
    expected = {_KERB: 68, _FLAGS: 30, "concrete_dark": 80, "metal_dark": 60,
                "r13_ochre": 4, "r11_worn_paint": 4}
    if counts != expected:
        raise ValueError(f"Unexpected east refuge sections: {counts}")
    mb = MeshBuilder(_MEDIAN)
    _retain(mb, path.read_text("utf8"), remove)
    if any(remove.values()):
        raise ValueError("Incomplete east refuge removal")
    return mb, counts


def _cover(mb, sr):
    """Set the 20-sided cover just proud of the wearing course."""
    changed = 0
    for face in mb._faces_by_mat[_COVER]:
        for i, _, _ in face:
            s, r = sr[i - 1]
            if abs(s - _COVER_SR[0]) > 0.19:
                continue
            x, y, z = mb._verts[i - 1]
            if abs(z - 0.193) > 0.00001 or abs(r - _COVER_SR[1]) > 0.182:
                raise ValueError("Unexpected R45 cover level or position")
            mb._verts[i - 1] = (x, y, _LID)
            changed += 1
    if changed != 60:
        raise ValueError("Unexpected R45 cover triangles")
    # One continuous bevel shares its inner edge with the lowered lid.
    # There is no overlapping lid or hidden cap at asphalt height.
    mb.add_cylinder(*_xy(*_COVER_SR), _GRADE, 0.203, 0.181, _LID - _GRADE,
                    "metal_dark", segments=20, cap_top=False)


def _paint(mb, sr):
    """Continue both pairs from the exact positions and UVs of their ends."""
    for side, top, offset, width in _LINES:
        edges = {}
        for face in mb._faces_by_mat[top]:
            for i, j, _ in face:
                s, r = sr[i - 1]
                if abs(s - _END) < 0.0001:
                    edges[mb._verts[i - 1]] = (r, mb._uvs[j - 1])
        if len(edges) != 4:
            raise ValueError("Missing R57 fence paint ends")
        for sign in (-1, 1):
            center = _RAIL + sign * offset
            a, d = sorted((p for p, (r, _) in edges.items() if abs(r - center) < width),
                          key=lambda p: -edges[p][0])
            b = (*_xy(_REACH, center + 0.5 * width), _PAINT)
            c = (*_xy(_REACH, center - 0.5 * width), _PAINT)
            ua, va = edges[a][1]
            ud, vd = edges[d][1]
            step = (_REACH - _END) / 13.27
            mb.add_quad(a, b, c, d, top,
                        uvs=((ua, va), (ua + step, va), (ud + step, vd), (ud, vd)))
            # Leave the underside open. No contact faces over the R11 asphalt.
            for p, q in ((a, b), (b, c), (c, d)):
                mb.add_quad((*p[:2], _GRADE), (*q[:2], _GRADE), q, p, side, uv_scale_m=4.0)


def finish_centerbed(scene, folder):
    if scene.get("r68_centerbed") or not scene.get("r67_carwindows"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _MEDIAN)
    if any(c["id"] == "CenterTaper" for c in scene["cameras"]):
        raise ValueError("Duplicate CenterTaper camera")
    mb, removed = _strip(root / spec["obj_path"])
    sr = (np.asarray(mb._verts)[:, :2] - RJ_ORIGIN) @ _AXES
    _cover(mb, sr)
    _paint(mb, sr)
    if mb.materials_used != spec["materials"]:
        raise ValueError("Unexpected R13 material change")
    rel = "meshes/R68_R13_Median.obj"
    mb.export_obj(root / rel)
    spec.update(obj_path=rel)
    scene.setdefault("r68_meshes", []).append(_MEDIAN)
    view = next(c for c in scene["cameras"] if c["id"] == "Signal")
    scene["cameras"].append(dict(
        view, id="CenterTaper", focus_id=_MEDIAN,
        position_en_m=[*_xy(157.4, 0.8), 0.0], height_above_surface_m=1.97,
        bearing_deg=RJ_BRG + 186.4, pitch_deg=-9.25, hfov_deg=70.4,
        description="Approach beyond the crossing, looking back along the narrow median fence",
    ))
    scene["r68_centerbed"] = dict(
        estimated=True, removed_faces=removed, retired_interval_m=[135.15, 144.8],
        paint_extension_m=[_END, _REACH], fence_r_m=_RAIL,
        cover_sr_m=list(_COVER_SR), cover_z_m=_LID, asphalt_z_m=_GRADE,
    )
