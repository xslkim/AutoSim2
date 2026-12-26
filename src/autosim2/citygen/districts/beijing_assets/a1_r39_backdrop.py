"""Distant Hongda industrial elevations in the A1 reverse angles.

S02 constrains the pale sheds, warm upper glazing and winter tree silhouettes.
Roof plant, flashings and the exact pattern of limbs are scenic estimates.
Only accessories are built; all five host buildings remain in their own OBJs.
"""

from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _branch, _evergreen, _point
from .a1_r18_skyline import _Frame
from .a1_r25_citywall import _Face
from .roads_streetscape import RJ_BRG, _add_leaf_sprig_card

EDGE, SHADE = "r22_hans_flash", "portal_metal_dark"
FOLD, SILL, CAP = "r12_satin", "r16_basalt", "metal_silver_clad"
PALE, CREAM = "r28_panel", "r16_limestone"
WARM = "r39_baked_enamel"
WORKS = "R39_HongdaRoof"


def _plant(frame, x, y, z, w, d, h, finish, stacks):
    """Roof-mounted plant with a recessed intake, louvre blades and low cowls."""
    box = frame.box
    box(x, y, z - 0.015, w + 0.26, d + 0.28, 0.219, SILL)
    box(x, y, z + 0.193, w, d, h - 0.302, finish)
    box(x, y, z + h - 0.127, w + 0.32, d + 0.34, 0.184, FOLD)
    # The two visible sides face the crossing and the road into the campus.
    for j in range(2):

        def casing(t, out, r, span, depth, thick, mat):
            if j:
                box(x - w * 0.5 - out, y + t, z + r, depth, span, thick, mat)
            else:
                box(x + t, y - d * 0.5 - out, z + r, span, depth, thick, mat)

        length = (d if j else w) - 0.62
        casing(0, 0.047, 0.385, length, 0.12, h - 0.706, SHADE)
        count = max(2, round((h - 0.76) / 0.219))
        for i in range(count):
            casing(0, 0.146, 0.421 + i * (h - 0.79) / count, length - 0.06, 0.118, 0.083, EDGE)
        for i in range(1, round(length / 2.46)):
            casing(length * (i / round(length / 2.46) - 0.5), 0.155, 0.353, 0.079, 0.19, h - 0.612, CAP)
    for off, rise in stacks:
        center = frame.point(x + off, y + 0.065 * d, 0.0)[:2]
        for bottom, rad, rr, height, mat in (
            (0.0, 0.415, 0.415, 0.221, SILL),
            (0.21, 0.307, 0.307, rise, EDGE),
            (rise + 0.197, 0.31, 0.358, 0.209, SHADE),
            (rise + 0.386, 0.443, 0.175, 0.194, CAP),
        ):
            frame.mb.add_cylinder(
                *center, z + h + bottom, rad, rr, height, mat, segments=10, cap_bottom=False
            )


def _shades(wall, mid, span, top, depth, finish):
    """A projecting pressed head with short end cheeks above a window bay."""
    wall.box(mid, depth * 0.46, top, span, depth + 0.122, 0.116, finish)
    wall.box(mid, depth - 0.025, top - 0.079, span + 0.077, 0.124, 0.186, finish)
    for sign in (-1, 1):
        wall.box(
            mid + sign * (span * 0.5 - 0.09), depth * 0.42, top - 0.39, 0.115, depth * 0.77, 0.421, EDGE
        )


def _works(mb):
    # R28 built the two real workshop volumes, their clerestories and downpipes.
    # Add only attachments above the bay heads, clear of the loading doors.
    for k, (s, r, w, d, h) in enumerate(((224.0, 51.8, 46.0, 20.0, 8.78), (221.0, 99.0, 42.0, 32.0, 8.03))):
        f = _Frame(mb, s, r, RJ_BRG)
        roof = h + 0.268
        for side in (1, 2):
            face = _Face(f, side, w, d)
            bays = round(face.span / 6.45)
            step = (face.span - 0.64) / bays
            for j in range(bays):
                t = (j + 0.5 - 0.5 * bays) * step
                if side == 2 and k == 0 and j < 3:
                    continue
                if k == 1 and side == 2:
                    # Narrow brown blades read as warm ribbon glazing in S02.
                    # Leave the original pane and its mullions exposed between them.
                    _shades(face, t, step - 0.26, h - 0.824, 0.646, WARM)
                    for a in (-0.47, -0.19, 0.09):
                        face.box(t, 0.151, h - 1.634 + a, step - 0.387, 0.143, 0.111, WARM)
                    for sign in (-1, 1):
                        face.box(t + sign * (step * 0.5 - 0.316), 0.107, h - 2.21, 0.081, 0.227, 1.391, FOLD)
                elif (j + k) % 3 != 1:
                    _shades(face, t, step - 0.24, h - 0.788, 0.581 if k else 0.391, EDGE)
                if side == 1 and j in (0, bays - 1):
                    for i in range(3):
                        face.box(t + (i - 1) * 1.591, 0.086, h - 3.909, 0.054, 0.138, 1.28, EDGE)
            # Cap of the existing parapet, terminating before the corner.
            face.box(0, 0.113, h + 0.012, face.span - 0.22, 0.17, 0.169, EDGE)
        if k == 0:
            # West of R28's existing service enclosure, behind both roof lights.
            _plant(f, -15.17, 4.38, roof, 6.94, 3.16, 1.655, PALE, ((1.6, 0.26),))
        else:
            # R28 leaves the eastern half of this roof clear of the three ridges.
            _plant(f, 6.54, -8.79, roof, 10.6, 4.47, 2.07, CREAM, ((-3.43, 0.47), (-1.79, 0.47)))
            _plant(f, -12.64, 11.79, roof, 7.24, 2.72, 1.469, EDGE, ())
            for off in (-0.56, 0.56):
                f.box(2.94 + off, 0.481, roof + 0.227, 0.79, 14.36, 0.712, EDGE)
                for y in (-5.478, -0.284, 5.726):
                    f.box(2.94 + off, y, roof - 0.013, 0.918, 0.232, 1.026, FOLD)
            f.box(2.94, 7.583, roof - 0.012, 3.17, 1.57, 1.19, FOLD)
            f.box(2.94, 7.583, roof + 1.166, 3.41, 1.724, 0.137, EDGE)


def _ribbons(mb):
    # The existing R25 ground-level glazed bays, canopy and their projecting
    # frame at d=.438 stay unobstructed. Work only on the upper R06 sills.
    f = _Frame(mb, 212.0, 220.0, RJ_BRG)
    face = _Face(f, 2, 44.0, 28.0)
    for k in range(7):
        x = (k - 3) * 44.0 / 7
        if k not in (1, 4):
            _shades(face, x, 5.83, 11.29, 0.717 if k > 3 else 0.455, FOLD)
        for z in (4.9, 8.78):
            for sign in (-1, 1):
                face.box(x + 1.275 * sign, -0.086, z + 0.014, 0.102, 0.205, 2.188, EDGE)
            if k in (2, 3, 6) or (k == 1 and z < 8.0):
                face.box(x, 0.113, z + 1.68, 5.95, 0.342, 0.136, EDGE)
    # An asymmetric set-back riser and horizontal blades on the existing core.
    for i in range(6):
        f.box(-16.568, 2.85, 13.522 + i * 0.285, 0.193, 9.61, 0.117, EDGE)
    _plant(f, 15.25, -7.96, 13.02, 8.04, 5.677, 2.529, PALE, ((-1.84, 0.524),))
    f.box(16.74, 1.386, 13.004, 2.043, 13.384, 1.179, FOLD)
    for i in range(6):
        f.box(16.74, -4.4 + i * 2.21, 13.011, 2.17, 0.142, 1.239, CAP)
    # Farther southeast the R09 15 m block has three unbroken sill bands.
    # Use the existing slab elevations, keeping the white long wall visible.
    f = _Frame(mb, 204.0, 272.0, RJ_BRG)
    west = _Face(f, 1, 26.0, 50.0)
    front = _Face(f, 2, 26.0, 50.0)
    for face, n in ((west, 8), (front, 4)):
        step = face.span / n
        for i in range(1, n):
            x = (i - 0.5 * n) * step
            face.box(x, 0.063, 3.815, 0.227, 0.289, 11.18, PALE)
        for j in range(3):
            z = 3.8 + (15.0 - 3.8) * (j + 0.43) / 3.0
            face.box(0, 0.113, z - 0.179, face.span - 0.39, 0.324, 0.147, FOLD)
            for k in range(n):
                x = step * (k + 0.5 - n * 0.5)
                face.box(x, -0.115, z - 0.014, 0.084, 0.16, 2.155, EDGE)
                if j == 2 and k not in (0, n - 1):
                    _shades(face, x, step - 0.27, 15.025, 0.547, EDGE)
    _plant(f, 4.83, -15.26, 15.68, 9.55, 7.28, 2.716, CREAM, ())
    # Across the corridor in Diagonal, lift the flat roof edge beyond T3.
    # All fittings are above the deck and set back from the eastern rail.
    f = _Frame(mb, 127.0, 265.0, RJ_BRG)
    _plant(f, 7.107, 6.587, 16.9, 10.26, 4.19, 2.186, FOLD, ((-1.7, 0.61),))
    end = _Face(f, 2, 43.0, 28.0)
    for x in (-18.429, -12.286, -6.143, 0.0, 6.143, 12.286, 18.429):
        _shades(end, x, 5.91, 15.126, 0.776, EDGE)
        sill = 13.257 if x < -12 else 12.683
        for k in (-1, 0, 1):
            end.box(x + 1.437 * k, -0.094, sill, 0.116, 0.201, 14.936 - sill, FOLD)


# Groups kept small for the same masked-shadow bounds as R32's winter trees.
# Ground is the R28 paved yard on the first two groups and R16 soil elsewhere.
_GROVES = (
    ((196.07, 48.76, 0.116, 11.9, 2.41),),
    ((196.06, 93.51, 0.116, 13.2, 2.81), (196.38, 104.41, 0.116, 8.36, -1.92)),
    ((193.14, 123.13, -0.075, 13.76, 2.77), (192.27, 128.58, -0.075, 7.37, -1.54)),
    ((194.39, 156.66, -0.075, 12.47, 3.36), (193.11, 163.29, -0.075, 10.48, 2.9)),
    ((194.43, 176.71, -0.075, 14.41, 3.53), (193.73, 181.43, -0.075, 8.57, -1.68)),
    ((194.05, 192.37, -0.075, 10.06, 3.28), (198.77, 197.94, -0.075, 14.79, 3.94)),
    ((194.13, 240.17, -0.075, 13.53, 3.01), (199.87, 242.63, -0.075, 8.33, -1.87)),
    # Beyond the southeast end of the station, between the viaduct and
    # curving pavement. Only this pair is visible through the gap in P06.
    ((159.45, 201.2, -0.075, 13.15, 2.82), (158.68, 211.8, -0.075, 11.55, 1.95)),
)


def _grove(mb, index):
    """Forked deciduous crowns, short dark conifers and no second avenue row."""
    rng = Random(3952 + index)
    for s, r, z, h, radius in _GROVES[index]:
        x, y = _point(s, r)
        if radius < 0:
            _evergreen(mb, rng, x, y, z, h, -radius)
            continue
        # Each main fork carries smaller leaders and a fan of winter sprays.
        phase = rng.uniform(0, tau)
        foot = (x, y, z)
        trunk = (x + 0.21 * cos(phase), y + 0.21 * sin(phase), h * rng.uniform(0.217, 0.353))
        _branch(mb, foot, trunk, 0.208, 0.131, 7)
        for i in range(6):
            a = phase + i * 2.396 + rng.uniform(-0.177, 0.177)
            distance = radius * rng.uniform(0.156, 0.418)
            knot = (
                trunk[0] + cos(a) * distance,
                trunk[1] + sin(a) * distance,
                trunk[2] + h * rng.uniform(0.131, 0.266),
            )
            _branch(mb, trunk, knot, 0.107, 0.069, 5)
            for sign in (-1, 1):
                b = a + sign * rng.uniform(0.37, 1.048)
                reach = radius * rng.uniform(0.184, 0.339)
                stem = (
                    knot[0] + cos(b) * reach,
                    knot[1] + sin(b) * reach,
                    knot[2] + h * rng.uniform(0.123, 0.193),
                )
                _branch(mb, knot, stem, 0.058, 0.027, 4)
                for offset in (-0.47, 0.39):
                    direction = b + offset + rng.uniform(-0.25, 0.25)
                    angle = rng.uniform(1.048, 1.497)
                    length = min((h - stem[2]) * rng.uniform(0.812, 1.084), 0.504 * radius / cos(angle))
                    extent = length * 0.475 * cos(angle)
                    _add_leaf_sprig_card(
                        mb,
                        stem[0] + extent * cos(direction),
                        stem[1] + extent * sin(direction),
                        stem[2] + length * 0.478 * sin(angle),
                        direction,
                        angle,
                        min(1.054 * radius, length * 0.884),
                        length,
                        0.292,
                        "r15_bare",
                    )


def finish_backdrop(scene, folder):
    if scene.get("r39_backdrop"):
        return
    root = Path(folder)
    mats = scene["materials"]
    mats[WARM] = dict(mats[EDGE], base_color=[0.529, 0.326, 0.176], metallic=0.343, roughness=0.414)
    templates = {m["id"]: m for m in scene["custom_meshes"]}
    changed = scene.setdefault("r39_meshes", [])
    count = 0

    def append(mb, source, group):
        nonlocal count
        if set(mb.materials_used) - mats.keys() or len(mb.materials_used) > 60:
            raise ValueError(f"Invalid R39 material slots: {mb.name}")
        if group == "vegetation" and np.ptp(mb._verts, axis=0).max() > 21.0:
            raise ValueError("Split R39 winter trees into smaller shadow groups")
        actor = next(a for a in scene[group] if a.get("mesh_id") == source)
        path = f"meshes/{mb.name}.obj"
        mb.export_obj(root / path)
        scene[group].append(dict(actor, id=mb.name, mesh_id=mb.name, tags=["hongda_backdrop"]))
        scene["custom_meshes"].append(
            dict(templates[source], id=mb.name, obj_path=path, materials=mb.materials_used)
        )
        for field in (changed, scene.setdefault("r09_import_normals", [])):
            if mb.name not in field:
                field.append(mb.name)
        count += mb.triangle_count

    mb = MeshBuilder(WORKS)
    _works(mb)
    _ribbons(mb)
    append(mb, "R28_HongdaWorks", "buildings")
    scene.setdefault("nanite_meshes", []).append(WORKS)
    for i in range(len(_GROVES)):
        trees = MeshBuilder(f"R39_BackTrees_{i}")
        _grove(trees, i)
        append(trees, "R28_YardTrees", "vegetation")
    scene["r39_backdrop"] = dict(
        trees=sum(map(len, _GROVES)), facade_faces=mb.triangle_count, triangles=count
    )
