"""Station side parking and the street tree at the marked cycle bays.

S10 constrains the relative arrangement. Positions, car finishes and
whitewash height are estimates. Preserve moving traffic and the parking
row's actor identifiers, synthetic plates, unlit lenses and contact heights.
"""
from pathlib import Path

import numpy as np

from . import a1_r10_hongda as hd
from .a1_r08_cars import AXLE, TRACK
from .a1_r12_trim import PAINT, PLATE
from .a1_r27_grove import _read, _write
from .a1_r42_sidewalk import _xy
from .roads_streetscape import _line_point

# From the yellow service van end of the station towards the stair.
# (original car index, metres along the kerb, inset, local heading, paint)
_BAYS = ((1, 79.54, 7.10, 183.3, "slate"),
         (2, 86.26, 6.13, 181.5, "black"),
         (3, 90.86, 6.89, 119., "pearl"),
         (4, 94.57, 6.88, 121.8, "white"))
_TREE = "R21_Avenue"
_STEM = "r45_flank_lime"


def _row(scene):
    actors = {a["id"]: a for a in scene["props"] if a["id"].startswith("R10_Park_")}
    first = actors["R10_Park_00"]
    first["material_overrides"] = dict(first["material_overrides"],
                                       car_paint_silver="r22_r12_auto_blue")
    occupied = []
    plates = {first["material_overrides"][PLATE]}
    for index, t, inset, heading, shade in _BAYS:
        uid = f"R10_Park_{index:02d}"
        car = actors[uid]
        if "R10_Parking" not in car["tags"] or "_Park" not in car["mesh_id"]:
            raise ValueError("Expected a stationary Hongda car: " + uid)
        pos = _xy(t, inset)
        yaw = (hd.HD_BRG + heading) % 360.
        colour = "r22_r12_auto_" + shade
        if colour not in scene["materials"]:
            raise ValueError(colour)
        car["material_overrides"] = {**car["material_overrides"], PAINT: colour}
        plates.add(car["material_overrides"][PLATE])
        car.update(position_en_m=[*pos, car["position_en_m"][2]], bearing_deg=yaw)
        for end, x in (("F", AXLE), ("B", -AXLE)):
            for side, y in (("L", -TRACK), ("R", TRACK)):
                wheel = actors[f"{uid}_{end}{side}"]
                xy = _line_point(pos, yaw, x, y)
                wheel.update(bearing_deg=yaw, position_en_m=[*xy, wheel["position_en_m"][2]])
        occupied.append(uid)
    if len(plates) != 5:
        raise ValueError("Duplicate sample plate on the side elevation")
    return occupied


def _trunk(scene, root):
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _TREE)
    fields, _, faces = _read(root / spec["obj_path"])
    source = faces["r34_weathered"]
    v, uv, _ = fields
    positions = np.asarray([line[2:].split() for line in v], dtype=np.float64) * .01
    axis = hd.street_edge(88., 1., 1.42)
    ctr = positions[source[:, :, 0], :2].mean(axis=1)
    select = np.linalg.norm(ctr - axis, axis=1) < .59
    target = source[select]
    if len(target) != 1680:
        raise ValueError("Unexpected station tree at the split inlet")
    # Keep the R34 surface. A separate UV chart raises the coating edge
    # without stretching the bark at the fork or shifting other tree UVs.
    ids, inv = np.unique(target[:, :, 1], return_inverse=True)
    chart = np.array([uv[i][3:].split() for i in ids], dtype=np.float64)
    u, height = chart.T
    h = np.interp(height, [0., .051, .334, .7, 1.], [0., .051, .279, .7, 1.])
    target[:, :, 1] = inv.reshape(-1, 3) + len(uv)
    uv.extend(f"vt {x:.5f} {y:.5f}" for x, y in zip(u, h))
    faces["r34_weathered"] = source[~select]
    faces[_STEM] = target
    materials = scene["materials"]
    materials[_STEM] = dict(materials["r34_wash"], texture_tint_linear=[1.23, 1.27, 1.31],
                            specular=.172, roughness=.886)
    path = "meshes/R45_Avenue.obj"
    count = _write(root / path, _TREE, fields, faces)
    if count != sum(map(len, faces.values())):
        raise ValueError("Trunk chart must keep every avenue face")
    spec.update(obj_path=path, materials=list(faces))
    scene.setdefault("r45_meshes", []).append(_TREE)
    return len(target)


def finish_bays(scene, folder):
    if scene.get("r45_bays"):
        return
    cars = _row(scene)
    trunk = _trunk(scene, Path(folder)) if scene.get("r34_bark") else 0
    ref = next(c for c in scene["cameras"] if c["id"] == "BayStripe")
    scene["cameras"].append(dict(ref, id="KerbSurvey",
        position_en_m=[*_xy(88.752, -5.4423), 0.], height_above_surface_m=3.3255,
        bearing_deg=249.771, pitch_deg=-5.93, hfov_deg=83.751,
        description="S10 curb projection fitted to the tree pit, leaning bollard and drainage"))
    scene["r45_bays"] = dict(parked=cars, trunk_faces=trunk, measured=False)
