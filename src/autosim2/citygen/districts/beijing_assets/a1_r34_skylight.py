"""Daylight slots over the A1 throat. Independent of the R20 bridge offset.

Only the front end is modelled from visual references. Glazing arrangement,
metal section sizes and the lengths of the inner acoustic returns are estimates.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .roads_streetscape import ST_BRG
from .a1_r15_rail import _box, _xy
from .a1_r15_station import FRAME, NICKEL, PANES, RECESS, SHELL
from .a1_r17_portal import BRIDGE, _check, _local

GREY = "station_body_grey"
CAP = "metal_silver_clad"
LIGHT = "r34_roof_glass"


def _remove(mb, key, selected, expected):
    if int(selected.sum()) != expected:
        raise ValueError(f"R34 {key} geometry mismatch, expected {expected} triangles")
    mb._faces_by_mat[key] = [f for f, hit in zip(mb._faces_by_mat[key], selected) if not hit]


def _recess(mb, offset):
    # Discard only R20's pair of freestanding full-height acoustic panels.
    # Restore the last 3 m on the inside only, behind the original entrance.
    a = _local(mb)
    a[:, 0] -= offset
    for key, count in ((FRAME, 144), (NICKEL, 72), (RECESS, 24)):
        q = a[np.asarray(mb._faces_by_mat[key])[:, :, 0]-1]
        y = np.abs(q[:, :, 1])
        test = ((y >= 3.669) & (y <= 3.793)
                & (q[:, :, 0] >= -64.401) & (q[:, :, 0] <= -57.504)
                & (q[:, :, 2] >= 8.019) & (q[:, :, 2] <= 11.981))
        _remove(mb, key, test.all(1), count)
    start, end = -60.494+offset, -57.505+offset
    mid = (start+end)*.5
    for sign in (-1, 1):
        _box(mb, mid, sign*3.733, 8.02, end-start, .064, 3.915, RECESS)
        for u in np.linspace(start+.035, end-.035, 4):
            _box(mb, u, sign*3.731, 8.02, .07, .118, 3.952, FRAME)
        for z, h in ((8.021, .195), (9.415, .064), (11.871, .109)):
            _box(mb, mid, sign*3.734, z, end-start, .102, h, NICKEL)
    _check(mb)


def _cut(mb):
    # Preserve the original facade and front lip. Shorten just the dense slab
    # over the A1 track, then replace the full-width roof sheet with three.
    a = _local(mb)
    for key, count in ((GREY, 20), (CAP, 2)):
        q = a[np.asarray(mb._faces_by_mat[key])[:, :, 0]-1]
        slab = (np.isin(q[:, :, 0], (-60.2, -44.2)) & (abs(q[:, :, 1]) == 5.5)
                & np.isin(q[:, :, 2], (12.424, 15.4)))
        cap = ((abs(q[:, :, 0]) == 60.15) & (abs(q[:, :, 1]) == 10.38)
               & np.isin(q[:, :, 2], (15.25, 15.47)))
        _remove(mb, key, slab.all(1) | cap.all(1), count)
    start, end = -60.15, -48.06
    mid, length = (start+end)*.5, end-start
    _box(mb, (end-44.2)*.5, 0., 12.424, -44.2-end, 11., 2.806, GREY)
    for lo, hi, a, b in ((end, 60.15, -10.38, 10.38), (start, end, -10.38, -4.72),
                         (start, end, 4.72, 10.38)):
        mb.add_box(*_xy((lo+hi)*.5, (a+b)*.5), 15.25, hi-lo, b-a, .22, GREY,
                   bearing_deg=ST_BRG, bottom=True, top_material=CAP)
    # Deep reveal and ledges. Never bridge the 7.32 m train clearance box
    # below 12.28 m. R17's two existing bottom chords are left in place.
    for side in (-1, 1):
        _box(mb, mid, 4.81*side, 12.421, length, .18, 2.829, GREY)
        _box(mb, mid, 4.667*side, 12.494, length, .111, .172, FRAME)
        _box(mb, mid, 4.667*side, 15.426, length, .142, .118, NICKEL)
    _box(mb, -60.353, 0., 12.474, .414, 9.58, 2.946, GREY)
    _box(mb, mid, 0., 12.515, length, .16, .312, FRAME)
    for u in (-59.34, -56.2, -53.39, -50.58, -48.14):
        _box(mb, u, 0., 12.499, .18, 9.47, .252, FRAME)
        _box(mb, u, 0., 12.749, .244, 9.46, .044, NICKEL)
    for r in (-2.31, 2.31):
        _box(mb, mid, r, 12.793, length, .057, .055, NICKEL)
    _check(mb)


def _lights(mb):
    # Two-sided low iron panels are part of the already separate glass actor.
    edges = (-60.138, -59.34, -56.2, -53.39, -50.58, -48.14, -48.069)
    for lo, hi in zip(edges, edges[1:]):
        for j in range(4):
            a = (j-2)*2.32+.005
            b = a+2.31
            corners = ((lo+.006, a), (lo+.006, b), (hi-.006, b), (hi-.006, a))
            mb.add_quad(*((*_xy(x,y), 12.853) for x,y in corners), LIGHT,
                        uvs=((0., 0.), (1., 0.), (1., 1.), (0., 1.)))


def finish_skylight(scene, folder):
    if scene.get("r34_skylight"):
        return
    root = Path(folder)
    specs = {item["id"]: item for item in scene["custom_meshes"]}
    mats = scene["materials"]
    mats[LIGHT] = dict(mats["arch_glass_clear"], base_color=[.61, .72, .73],
                       two_sided=True, opacity=.343, specular=.48, roughness=.215)
    offset = scene["r17_metro"]["station_offset_u"]
    for uid in (BRIDGE, SHELL, PANES):
        data = specs[uid]
        mesh = MeshBuilder(uid)
        _retain(mesh, (root/data["obj_path"]).read_text("utf8"), Counter())
        if uid == BRIDGE:
            _recess(mesh, offset)
        elif uid == SHELL:
            _cut(mesh)
        else:
            _lights(mesh)
        if len(mesh.materials_used) > 64 or set(mesh.materials_used)-mats.keys():
            raise ValueError(uid)
        rel = f"meshes/{uid}_skylight_r34.obj"
        mesh.export_obj(root / rel)
        data.update(obj_path=rel, materials=mesh.materials_used)
        scene.setdefault("r34_meshes", []).append(uid)
    scene["r34_skylight"] = dict(panels=24, recessed_m=3.906, measured=False)
