"""R58. A1 parked glass leaves, folding security screens and sill.

Use the existing R26 concourse coordinates and the R20 actor offset. The
two stacks differ in width. Hardware is inferred, not a measured inventory.
No changes to door placement, signs, glazing, pedestrian paths or lighting.
"""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r26_concourse import _GUN, _Hall, _INOX, _SATIN, _STEEL, _p, ST_BRG
from .a1_r41_galleria import _station_obj
from .a1_r15_station import SHELL

_NAME = "R58_DoorHardware"
_SEAL = "r17_seal"
_PEARL = "r58_drawn_stainless"


def _check_anchors(root, specs):
    """Require both real hinge rails, the sill and the live asymmetric jambs."""
    for key, anchors in (
        (SHELL, ((1.78, -4.02, .772), (2., 4.02, .772), (1.83, -4.02, 3.17),
                 (1.8525, -3.3668, 3.165), (1.8525, 3.227, 3.165))),
        ("R26_Concourse", ((2.0715, -3.488, .788), (2.0715, 3.488, .788),
                           (3.1475, -3.564, 3.111), (3.1475, 3.564, 3.111),
                           (1.807, -3.979, .776), (1.965, 3.979, .776))),
        ("R26_DoorGlass", ((2.13, -3.52, .927), (3.089, 3.52, 3.023))),
    ):
        _, _, verts = _station_obj(root, specs[key])
        verts[:, 0] += 60.6
        verts[:, 1] *= -1
        for p in anchors:
            if not np.any((np.abs(verts-p) < .00007).all(1)):
                raise ValueError(f"Changed entrance fitting anchor {key} {p}")


def _shoe(mb, x, y, z, length, width, height, mat, corner=.005):
    """Octagonal plan with bevelled corners on pressed sleeves and caps."""
    a, b = length*.5, width*.5
    d = min(corner, a*.45, b*.45)
    xy = ((-a, -b+d), (-a, b-d), (-a+d, b), (a-d, b),
          (a, b-d), (a, -b+d), (a-d, -b), (-a+d, -b))
    mb.add_loft([[_p(x+u, y+v, level) for u, v in xy] for level in (z, z+height)],
                mat, cap_start=True, cap_end=True, uv_scale_m=.82)


def _guide(h, side):
    # The existing dark core starts at x=1.885. The alternate stile fronts
    # are 90 mm apart in depth. Join adjacent pleats on the exposed side of
    # the core with short folded straps, rather than a bar across the bay.
    mb, box, tube = h.mb, h.box, h.tube
    n, width = (11, .62) if side < 0 else (13, .76)
    step = width/n
    posts = [side*(3.98-(i+.5)*step) for i in range(n)]
    for i in range(0, n, 2):
        y = posts[i]
        if i:
            # Guide shoe wraps only the exposed half of this post. The
            # first stile is buried behind the existing jamb return.
            _shoe(mb, 1.849, y, .793, .039, .042, .082, _INOX)
            _shoe(mb, 1.847, y, 3.082, .046, .042, .071, _PEARL)
            box(1.867, y, 3.151, .049, .029, .020, _GUN)
            tube((1.825, y, 3.115), (1.818, y, 3.115), .009, _STEEL)
        for z in (1.159, 2.737):
            for other in (i-1, i+1):
                if not 0 <= other < n:
                    continue
                # Both ends enter the actual post and backing channel.
                a, b = 1.866, 1.889
                p = y+(posts[other]-y)*.302
                q = posts[other]+.115*(y-posts[other])
                mb.add_box(*_p((a+b)/2, (p+q)/2, z), hypot(b-a, q-p), .011, .046,
                           _PEARL, bearing_deg=ST_BRG+degrees(atan2(q-p, b-a)),
                           bottom=True, uv_scale_m=.49)
            if i:
                tube((1.854, y, z+.023), (1.846, y, z+.023), .011, _INOX)
                tube((1.848, y, z+.023), (1.842, y, z+.023), .006, _STEEL)
    # Parked pull and catch kept inside the leading stile footprint.
    y = posts[-1]
    _shoe(mb, 1.847, y, .883, .022, .041, 2.192, _PEARL, .003)
    _shoe(mb, 1.828, y, 1.491, .022, .038, .518, _INOX)
    for z in (1.618, 1.934):
        tube((1.823, y, z), (1.804, y, z), .017, _STEEL)
        tube((1.807, y, z), (1.747, y, z), .0115, _PEARL)
        tube((1.748, y, z), (1.729, y, z), .014, _STEEL)
    tube((1.737, y, 1.608), (1.737, y, 1.944), .013, _SATIN)
    tube((1.818, y, 1.547), (1.804, y, 1.547), .016, _STEEL)
    box(1.803, y, 1.537, .003, .005, .019, _GUN)
    # Folded return of the wall jamb and keeper plates beneath the existing
    # R15 jamb caps. Neither extends into the door opening.
    box(1.722, side*3.966, .892, .022, .033, 3.106, _PEARL)
    for z in (1.064, 2.422, 3.648):
        _shoe(mb, 1.682, side*3.978, z+.013, .091, .026, .109, _INOX)
        for x in (1.655, 1.706):
            tube((x, side*3.967, z+.068), (x, side*3.96, z+.068), .008, _STEEL)


def _leaf(h, side):
    """Satin glazing beads, EPDM, pivot brackets and the held-open closer."""
    mb, box, tube = h.mb, h.box, h.tube
    y = side*3.526
    for z in (.897, 2.804):
        # Existing 58 mm barrel is on x=2.019. Bridge the gap to the
        # folding jamb core at x=1.975 on both levels.
        _shoe(mb, 1.984, y, z-.044, .026, .133, .205, _INOX)
        for a in (z-.024, z+.115):
            _shoe(mb, 2.002, y, a, .055, .069, .031, _PEARL)
            tube((2.019, y, a+.002), (2.019, y, a+.029), .034, _SATIN)
        tube((2.019, y, z+.143), (2.019, y, z+.155), .022, _STEEL)
    # Profiles sit on both faces of the existing 12 mm glass. Leave the
    # grips and the original horizontal visibility stripe unobstructed.
    for hand in (-1, 1):
        for x, step in ((2.13, 1), (3.089, -1)):
            box(x+.005*step, y+hand*.0106, .938, .012, .011, 2.079, _SEAL)
            box(x+.002*step, y+hand*.024, .9377, .012, .022, 2.0796, _STEEL)
        for z, step in ((.937, 1), (3.018, -1)):
            box(2.609, y+hand*.0111, z+.005*step-.0065, .9376, .0106, .013, _SEAL)
            box(2.609, y+hand*.024, z+.0032*step-.005, .941, .022, .010, _PEARL)
        for z in (1.523, 2.062):
            tube((2.915, y+hand*.016, z), (2.915, y+hand*.022, z), .026, _SEAL)
            tube((2.915, y+hand*.021, z), (2.915, y+hand*.041, z), .019, _STEEL)
        # Recessed wear strip on the lower rail and its two fixings.
        box(2.608, y+hand*.044, .857, 1.024, .007, .063, _PEARL)
        for x in (2.124, 3.091):
            tube((x, y+hand*.046, .888), (x, y+hand*.051, .888), .006, _STEEL)
    box(3.15, y, .804, .009, .044, 2.304, _SEAL)
    # Cover mounts on the R26 cylinder. The two pins follow its linkage
    # to the existing anchor bracket, on the outboard side of the leaf.
    _shoe(mb, 2.218, y, 3.115, .446, .137, .049, _PEARL, .013)
    box(2.22, y-side*.068, 3.122, .373, .008, .026, _INOX)
    for x in (2.065, 2.379):
        tube((x, y-side*.07, 3.135), (x, y-side*.076, 3.135), .007, _STEEL)
    for x, off, z in ((2.315, 0., 3.169), (2.219, .211, 3.154)):
        tube((x, y+side*off, z-(.044 if not off else .019)), (x, y+side*off, z+.014), .024, _INOX)
        tube((x, y+side*off, z+.012), (x, y+side*off, z+.021), .014, _STEEL)

def _tracks(h):
    # The original R26 sill spans x=1.78..2.00. Its two 16 mm rails stop
    # at z=.776. The centre fasteners at x=1.895 remain in the open groove.
    for k in range(-5, 5):
        y = max(-3.344, k*.691)
        Y = min(3.205, (k+1)*.691)
        for x, w in ((1.846, .061), (1.937, .041)):
            h.box(x, .5*(y+Y), .7718, w, Y-y-.005, .0029, _PEARL)
        h.box(1.865, .5*(y+Y), .7744, .009, Y-y-.009, .0009, _INOX)

    # Short jointed covers line up with the actual posts of the upper
    # grille. Leave the two suspended name boxes and their brackets clear.
    for a, b in ((-3.936, -2.35), (-2.35, -1.657), (2.024, 2.35), (2.35, 3.936)):
        mid = .5*(a+b)
        width = b-a-.008
        h.box(1.823, mid, 3.179, .016, width, .058, _GUN)
        h.box(1.811, mid, 3.191, .010, width-.004, .038, _PEARL)
        h.box(1.811, mid, 3.178, .012, width-.008, .009, _STEEL)
        for y in (a+.042, b-.042):
            h.tube((1.807, y, 3.21), (1.801, y, 3.21), .007, _INOX)
    for centre in (-3.92, -2.35, 2.35, 3.92):
        h.box(1.812, centre, 3.241, .021, .099, .064, _PEARL)
        h.box(1.827, centre, 3.303, .024, .088, .081, _INOX)
        for z in (3.26, 3.288):
            h.tube((1.805, centre, z), (1.794, centre, z), .009, _STEEL)


def _camera(scene, shift):
    cam = next(k for k in scene["cameras"] if k["id"] == "StationCut")
    eye = np.array(_p(.087, -.851, 2.348))+shift
    e, n, z = np.array(_p(2.334, -3.535, 2.026))+shift-eye
    scene["cameras"].append(dict(cam, id="DoorLeaf", focus_id=_NAME,
        position_en_m=[float(eye[0]), float(eye[1]), 0.], height_above_surface_m=float(eye[2]),
        bearing_deg=degrees(atan2(e, n)) % 360., pitch_deg=degrees(atan2(z, hypot(e, n))),
        hfov_deg=79., description="Parked glass leaf and lock stile from the A1 entrance mat"))


def finish_hinges(scene, folder):
    """Add one opaque hardware mesh on the current concourse transform."""
    if scene.get("r58_hinges"):
        return
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _NAME in specs or any(c["id"] == "DoorLeaf" for c in scene["cameras"]):
        raise ValueError("Duplicate R58 door hardware or camera")
    actors = {a["mesh_id"]: a for k in ("landmarks", "props") for a in scene[k] if a.get("mesh_id")}
    base = actors["R26_Concourse"]
    shift = base["position_en_m"]
    for key in (SHELL, "R26_DoorGlass", "R26_Concourse"):
        if actors[key]["position_en_m"] != shift or actors[key]["bearing_deg"] != 90.:
            raise ValueError("A1 door and jamb transforms disagree")
    _check_anchors(Path(folder), specs)
    mb = MeshBuilder(_NAME)
    hall = _Hall(mb, None)
    _tracks(hall)
    for side in (-1, 1):
        _guide(hall, side)
        _leaf(hall, side)
    mats = scene["materials"]
    # A less polished counterpart to R15 satin. Both glints and shadows
    # come from the existing concourse lighting.
    mats[_PEARL] = dict(mats[_SATIN], metallic=.421, specular=.441, roughness=.474,
                        roughness_texture_id=None, texture_tint_linear=[1.12, 1.086, 1.026])
    if set(mb.materials_used)-mats.keys() or len(mb.materials_used) > 8:
        raise ValueError("Invalid R58 hardware bindings")
    path = f"meshes/{_NAME}.obj"
    mb.export_obj(Path(folder)/path)
    scene["custom_meshes"].append(dict(id=_NAME, category="prop", source="generated",
                                       obj_path=path, materials=mb.materials_used))
    scene["props"].append(dict(base, id=_NAME, mesh_id=_NAME, tags=[_NAME],
                               cast_shadow=True, material=_PEARL, material_overrides={}))
    scene.setdefault("r09_import_normals", []).append(_NAME)
    # Close-up VSM pressure otherwise spans both sides of the entrance.
    scene.setdefault("nanite_meshes", []).append(_NAME)
    scene.setdefault("r58_meshes", []).append(_NAME)
    _camera(scene, shift)
    scene["r58_hinges"] = dict(leaves=2, hinge_seats=4, pleats=[11, 13], sill_max_m=.7753,
                               triangles=mb.triangle_count, measured=False)
