"""Align the foot crossing beside the A1 entrance and its bicycle signal.

P01 places the two lights to the left of the parked yellow van. Distances
are visual estimates in the road frame. Preserve the timing and all other
arms of the intersection. The upper repeater follows Hongda traffic, the
lower walking figures keep their independent R21 green interval.
"""

from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r18_signals as lamps
from .a1_r13_mall import _retain, _xy
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, INT_HONGDA_S

_FOOT = (157.32, 16.03)
_OLD = (153.52, 14.96)
_MAST = "beijing_street_furniture"
_HOUSING = "R18_Signal_Lenses"
_MOVED = {
    _MAST: 1224,
    _HOUSING: 1584,
    "R18_Signal_PED_red": 78,
    "R18_Signal_PED_green": 96,
}
_GREY = "r15_satin"
_DARK = "portal_metal_dark"


def _slide(mb):
    phi = radians(RJ_BRG)
    basis = np.array([[sin(phi), cos(phi)], [cos(phi), -sin(phi)]])
    xyz = np.array(mb._verts)
    local = (xyz[:, :2] - RJ_ORIGIN) @ basis - _OLD
    sel = (abs(local[:, 0]) < 0.22) & (abs(local[:, 1]) < 0.45)
    if sel.sum() != _MOVED[mb.name]:
        raise ValueError("Unexpected signal assembly " + mb.name)
    for group in mb._faces_by_mat.values():
        subset = sel[np.asarray(group)[:, :, 0] - 1]
        if not np.array_equal(subset.all(1), subset.any(1)):
            raise ValueError("Split face on pedestrian light")
    xyz[sel, :2] += np.subtract(_FOOT, _OLD) @ basis
    mb._verts = xyz.tolist()


def _assembly(mb, optics):
    s, r = _FOOT

    def cone(x, y, z, a, b, h, mat=_GREY, n=16):
        mb.add_cylinder(*_xy(s + x, r + y), z, a, b, h, mat, segments=n)

    def plate(x, y, z, length, w, h, mat=_DARK):
        mb.add_box(
            *_xy(s + x, r + y), z, length, w, h, mat, bearing_deg=RJ_BRG, bottom=True
        )

    # Exposed shoe, fasteners, cable chase on the rear and upper extension.
    cone(0.0, 0.0, 0.161, 0.192, 0.185, 0.023, _DARK, 24)
    for j in range(6):
        a = tau * (j + 0.5) / 6.0
        x, y = 0.171 * cos(a), 0.171 * sin(a)
        cone(x, y, 0.184, 0.012, 0.012, 0.016, _GREY, 6)
        cone(x, y, 0.2, 0.006, 0.005, 0.006, _DARK, 8)
    cone(0.0, 0.0, 3.28, 0.06, 0.053, 1.173, "metal_dark", 20)
    cone(0.0, 0.0, 4.453, 0.056, 0.038, 0.026)
    cone(0.01, 0.073, 0.346, 0.009, 0.009, 3.974, _DARK, 10)
    for z in (0.345, 0.528, 0.864, 1.563, 2.233, 3.254, 3.515, 4.239):
        rad = 0.078 - 0.003 * z
        cone(0, 0, z, rad, rad, 0.022)
        plate(0.008, 0.07, z - 0.004, 0.035, 0.019, 0.03, _GREY)
    for z in (3.499, 4.24):
        plate(0, -0.092, z, 0.153, 0.092, 0.049, _GREY)
        plate(0, -0.14, z - 0.023, 0.251, 0.04, 0.093)
    # Three shallow cylindrical visors with an open downward viewing angle.
    plate(0, -0.199, 3.315, 0.366, 0.162, 1.14)
    for j, colour in enumerate(lamps.COLOURS):
        z = 4.256 - 0.369 * j
        face = lamps._frame(s - INT_HONGDA_S, r, z, 0.0, -1.0)
        lamps._optic(mb, optics, face, 0.286, 0.149, "HD_" + colour)

        def hood(u, q, radius=0.168):
            return face(radius * cos(u), radius * sin(u), q)

        for i in range(18):
            a, b = (i - 1.5) * tau / 30.0, (i - 0.5) * tau / 30.0

            def lip(t):
                return 0.359 + 0.111 * max(0.0, sin(t))

            pa, pb, pc, pd = (
                hood(a, 0.28),
                hood(b, 0.28),
                hood(b, lip(b)),
                hood(a, lip(a)),
            )
            ia, ib = hood(a, 0.28, 0.164), hood(b, 0.28, 0.164)
            ic, id_ = hood(b, lip(b), 0.164), hood(a, lip(a), 0.164)
            for quad in ((pa, pb, pc, pd), (ia, id_, ic, ib), (pd, pc, ic, id_)):
                mb.add_triangle(*quad[:3], _DARK)
                mb.add_triangle(quad[0], quad[2], quad[3], _DARK)
            if i == 0:
                mb.add_triangle(pa, pd, id_, _DARK)
                mb.add_triangle(pa, id_, ia, _DARK)
            if i == 17:
                mb.add_triangle(pb, ib, ic, _DARK)
                mb.add_triangle(pb, ic, pc, _DARK)
        for side in (-1, 1):
            plate(side * 0.186, -0.191, z - 0.07, 0.012, 0.067, 0.14, "metal_dark")
            plate(side * 0.191, -0.2, z - 0.023, 0.008, 0.036, 0.046, _GREY)


def finish_crosshead(scene, folder):
    if scene.get("r49_crosshead") or not scene.get("r48_sidebays"):
        return
    root = Path(folder)
    index = {m["id"]: m for m in scene["custom_meshes"]}
    lamps_hd = ["HD_" + c for c in lamps.COLOURS]
    ids = {k: scene["r18_signals"][k] for k in lamps_hd}
    parts = {}
    for mid in (*_MOVED, *ids.values()):
        mb = MeshBuilder(mid)
        _retain(mb, (root / index[mid]["obj_path"]).read_text("utf8"), Counter())
        if mid in _MOVED:
            _slide(mb)
        parts[mid] = mb
    _assembly(parts[_HOUSING], {key: parts[val] for key, val in ids.items()})
    changed = scene.setdefault("r49_meshes", [])
    for mid, mb in parts.items():
        if not set(mb.materials_used) <= scene["materials"].keys():
            raise ValueError(mid)
        rel = f"meshes/R49_{mid}.obj"
        mb.export_obj(root / rel)
        index[mid].update(obj_path=rel, materials=mb.materials_used)
        if mid not in changed:
            changed.append(mid)
    base = next(c for c in scene["cameras"] if c["id"] == "PierFront")
    # 16:9 trims the full-height panorama. Use separate ground and canopy
    # framings at one fixed origin instead of changing the lens between them.
    for name, pitch, description in (
        ("A1Crosshead", 0.25, "A1 corner, yellow van, girder and two signal heads"),
        ("A1Refuge", -5.97, "Rongjing refuge, rubber posts and A1 crossing"),
    ):
        scene["cameras"].append(
            dict(
                base,
                id=name,
                position_en_m=[*_xy(153.352, -5.98), 0.0],
                height_above_surface_m=1.87,
                bearing_deg=156.788,
                pitch_deg=pitch,
                hfov_deg=63.055,
                description=description,
            )
        )
    scene["r49_crosshead"] = dict(
        foot_sr_m=list(_FOOT),
        moved_vertices=sum(_MOVED.values()),
        repeaters=lamps_hd,
        measured=False,
    )
