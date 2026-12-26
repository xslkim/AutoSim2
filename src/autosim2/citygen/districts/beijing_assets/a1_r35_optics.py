"""R35. Independent front and rear lighting assemblies for the six R22 bodies.

In the original front three-quarter view the outer projector bank went
through the wing. The outer third of each lamp here uses decreasing depth
and rotates its local section onto the flank, including the opaque back.
Dimensions below are vehicle-local metres. No changes to the body shell,
paint, window materials, driver, chassis or any actor transform.
"""

from collections import Counter
from math import cos, sin
from pathlib import Path

import numpy as np

from . import a1_r22_traffic as car
from . import a1_r29_auto as old
from .a1_r13_mall import _retain
from .a1_r27_coach import _append

_RUBY = "r35_ruby"
_REFLECTOR = "r35_reflector"
_CHROME = "r35_satin_edge"
_RED = "r12_park_red"
_STRIP = (1, 4, 5)


def _remove(family, park):
    """Replay the specific R29 lenses and R22 bumper inserts by face signature."""
    m = car.MeshBuilder()
    c = car._Car(m, family)
    b, h = c.b, c.h
    if family == 3:
        c._grille(0.572, h - 0.174, 0.433 - 0.054, 0.433, True)
    if family in _STRIP:
        b.link(car.PIANO, (2.371, -0.464, h - 0.262), (2.371, 0.464, h - 0.262), 0.027, n=10)
        b.link(car.LED, (2.396, -0.452, h - 0.258), (2.396, 0.452, h - 0.258), 0.008, n=7)
        b.link(car.PIANO, (-2.377, -0.558, h - 0.178), (-2.377, 0.558, h - 0.178), 0.029, n=8)
        b.link(car.TAIL, (-2.404, -0.495, h - 0.173), (-2.404, 0.495, h - 0.173), 0.009, n=8)
    for d in (-1, 1):
        old._lamp(c, d)
        c._lamp(d, False)
        skew = 0.083 if family in (1, 2, 5) else 0.0
        vent = [
            [
                (2.366, d * 0.51, 0.294),
                (2.363, d * 0.608, 0.301),
                (2.335, d * 0.716, 0.307),
                (2.287, d * 0.788, 0.31),
            ],
            [
                (2.365, d * (0.51 + skew), 0.449 + skew),
                (2.362, d * 0.645, 0.46 + skew),
                (2.338, d * 0.722, 0.483 + skew),
                (2.287, d * 0.789, 0.491 + skew),
            ],
        ]
        m.add_loft(vent, car._VENT, closed_v=False, flip=d < 0)
        car._pipe(b, car._DARK if family != 2 else car.SATIN, vent[0] + vent[1][::-1] + vent[0][:1], 0.01, 6)
        if family in (1, 4):
            car._pipe(
                b,
                car.LED,
                [(2.334, d * 0.752, 0.324), (2.333, d * 0.755, 0.431), (2.351, d * 0.719, 0.454)],
                0.008,
                6,
            )
        else:
            for j in range(3):
                car._pipe(
                    b,
                    car.SATIN if family == 3 else car.GREY,
                    [
                        (2.374, d * 0.587, 0.32 + 0.041 * j),
                        (2.352, d * 0.715, 0.327 + 0.042 * j),
                        (2.314, d * 0.762, 0.332 + 0.042 * j),
                    ],
                    0.008,
                    5,
                )
        b.link(car.TAIL, (-2.357, d * 0.509, 0.361), (-2.29, d * 0.761, 0.374), 0.013, n=8)
    v = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in m._verts]
    return Counter(
        (car.LED if park and key == old._LED else key, *(v[i] for i, _, _ in tri))
        for key, faces in m._faces_by_mat.items()
        for tri in faces
    )


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def _lamp(c, d, sign):
    """Curved cover, chamfered gasket, projector cup and reflector facets."""
    front = sign > 0
    f = c.family
    level = c.h - (0.274 if front else 0.182)
    joined = f in _STRIP
    gap = (0.343, 0.321, 0.383, 0.458, 0.355, 0.342)[f]
    height = (
        (0.067, 0.037, 0.061, 0.077, 0.042, 0.052)[f]
        if front
        else (0.059, 0.046, 0.069, 0.079, 0.054, 0.057)[f]
    )
    peak = (2.40841 if f in (0, 3) else 2.408) if front else (2.413 if joined else 2.41135)
    # y, longitudinal extent, rise, relative height, rotation of the section.
    # A small notch accepts the through light on the split-headlamp variants.
    rows = [
        (gap, peak - 0.009, 0.006, 0.43 if joined else 0.51, 0.0),
        (gap + 0.012, peak - 0.004, 0.004, 0.78, 0.0),
        (gap + 0.033, peak - 0.001, 0.003, 0.938, 0.0),
        (0.521, peak, 0.004, 1.0, 0.008),
        (0.578, peak - 0.001, 0.007, 1.0, 0.079),
        (0.644, 2.396, 0.014, 0.94, 0.279),
        (0.725, 2.363, 0.026, 0.85, 0.502),
        (0.805, 2.311, 0.044, 0.74, 0.732),
        (0.861, 2.251, 0.065, 0.637, 0.997),
        (0.902, 2.176, 0.083, 0.524, 1.228),
        (0.922, 2.105, 0.099, 0.416, 1.394),
        (0.927, 2.073, 0.106, 0.32, 1.448),
        (0.926, 2.058, 0.108, 0.115, 1.499),
    ]
    if not front:
        rows = [
            (y, x + (0.009 if i >= 6 else 0.004 if i == 5 else 0.0), z * (0.69 if f % 2 else 0.84), k, a)
            for i, (y, x, z, k, a) in enumerate(rows)
        ]

    def p(row, v, depth):
        y, x, z, k, a = row
        inset = depth + (0.006 + 0.005 * k) * k * v * v
        return (sign * (x - inset * cos(a)), d * (y - inset * sin(a)), level + z + height * k * v)

    def band(a, b, lo, hi, inset, mat, top=None):
        t = inset if top is None else top
        c.mb.add_quad(p(a, lo, inset), p(b, lo, inset), p(b, hi, t), p(a, hi, t), mat, flip=d * sign < 0)

    # A skirt extends behind the painted surface. Only its lip is exposed.
    profile = [
        (-1.0, 0.086),
        (-1.0, 0.008),
        (-0.963, 0.003),
        (-0.89, 0.001),
        (-0.876, 0.018),
        (0.876, 0.018),
        (0.89, 0.001),
        (0.963, 0.003),
        (1.0, 0.008),
        (1.0, 0.086),
    ]
    # Recess the opaque backing behind both cups while the outer lens stack
    # remains shallower over the wing. Keep the full lip width at the join.
    loops = [
        [p(row, v, 0.028 if front and i <= 4 and abs(v) == 0.876 else depth) for v, depth in profile]
        for i, row in enumerate(rows)
    ]
    c.mb.add_loft(loops, car.PIANO, cap_start=True, cap_end=True, flip=d * sign > 0)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for lo, hi in ((-0.89, -0.46), (-0.46, 0.0), (0.0, 0.46), (0.46, 0.89)):
            band(a, b, lo, hi, 0.0, old._COVER if front else _RUBY)
        band(a, b, -0.86, -0.747, 0.007, _CHROME if front else _RED, 0.004)
        band(a, b, 0.771, 0.85, 0.004, old._CUT if front else _RED, 0.006)
        if i in (0, 11):
            band(a, b, -0.736, 0.759, 0.007, car._DARK if front else _RED)
            continue
        if not front:
            band(a, b, -0.745, 0.765, 0.013, _RED)
            band(a, b, 0.37, 0.697, 0.006, car.TAIL, 0.004)
            band(a, b, -0.69, -0.537, 0.005, car.TAIL)
            if i in (2, 3):
                band(a, b, -0.39, 0.12, 0.007, _REFLECTOR)
        else:
            band(a, b, 0.563, 0.755, 0.005, old._LED if i < 9 else "cycle_amber")
            if i < 4 and f not in (1, 4):
                continue
        # Fluted, alternating direction reflector facets behind the cover.
        count = max(1, round(((b[0] - a[0]) + (a[1] - b[1])) / 0.042))
        for j in range(count):
            u = _mix(a, b, (j + 0.043) / count)
            v = _mix(a, b, (j + 0.959) / count)
            if front:
                band(u, v, -0.684, -0.268, 0.011, _REFLECTOR, 0.015)
                band(u, v, -0.268, 0.135, 0.015, car.LENS, 0.009)
                band(u, v, 0.135, 0.412, 0.009, old._CUT, 0.014)
                band(u, _mix(u, v, 0.129), -0.632, 0.405, 0.006, _CHROME, 0.007)
            else:
                band(u, _mix(u, v, 0.22), -0.405, 0.215, 0.005, _RED, 0.002)
                if i not in (2, 3):
                    band(_mix(u, v, 0.22), v, -0.405, 0.215, 0.002, car.TAIL if i > 6 else _RED, 0.009)
    if not front:
        return
    if f in (1, 4):
        old._projector(c.b, 2.371, d * 0.521, level - 0.115, 0.042, True)
    else:
        old._projector(c.b, 2.381, d * 0.521, level - 0.004, height * 0.524, False)
        if f in (0, 2, 5):
            old._projector(c.b, 2.381, d * 0.436, level - 0.004, height * 0.466, False)


def _strip(c, sign):
    """Recessed cross-car bar with a separate gasket and a shallow centre bow."""
    front = sign > 0
    z = c.h - (0.268 if front else 0.176)
    width = 0.321 if c.family == 1 else 0.355 if c.family == 4 else 0.342

    def pt(t, dx, dz):
        return sign * (2.395 + dx - 0.009 * t * t), t * width, z + dz + 0.003 * (1 - t * t)

    for mat, section in [
        (
            car.PIANO,
            [
                (-0.043, -0.022),
                (-0.007, -0.023),
                (0.002, -0.017),
                (0.003, 0.017),
                (-0.007, 0.023),
                (-0.043, 0.022),
            ],
        ),
        (
            old._LED if front else car.TAIL,
            [(0.002, -0.007), (0.007, -0.006), (0.008, 0.005), (0.002, 0.007)],
        ),
    ]:
        c.mb.add_loft(
            [[pt(t, x, h) for x, h in section] for t in (-1.0, -0.68, -0.31, 0.0, 0.31, 0.68, 1.0)],
            mat,
            flip=front,
            cap_start=True,
            cap_end=True,
        )


def _grille(c):
    """Rounded utility grille, rolled edge and broad, twisted metal vanes."""
    # Keep the original cooling fins behind the new vertical louvres.
    ring = [
        (-0.333, 0.574),
        (0.333, 0.574),
        (0.365, 0.58),
        (0.377, 0.598),
        (0.421, 0.828),
        (0.419, 0.85),
        (0.402, 0.863),
        (0.374, 0.868),
    ]
    ring += [(-y, z) for y, z in ring[:1:-1]]

    def p(y, z, x, k=1.0):
        return x - 0.006 * (y / 0.43) ** 2, y * k, 0.721 + (z - 0.721) * k

    def path(x, k):
        return [p(y, z, x, k) for y, z in ring]

    c.mb.add_loft([path(2.355, 0.976), path(2.366, 0.977)], car._VENT, cap_end=True)
    profile = [
        (2.348, 1.053),
        (2.384, 1.053),
        (2.397, 1.037),
        (2.400, 1.011),
        (2.396, 0.988),
        (2.366, 0.975),
    ]
    for i, (a, b) in enumerate(zip(profile, profile[1:])):
        c.mb.add_loft([path(*a), path(*b)], _CHROME if i in (2, 3) else car._DARK)
    for j in range(-7, 8):
        t = j / 8.0
        slat = []
        for v in (0.0, 0.4, 0.8, 1.0):
            y = t * (0.365 + 0.042 * v)
            z = 0.578 + v * 0.285
            slat.append(
                [
                    p(y + dy, z, x)
                    for x, dy in (
                        (2.363, -0.015),
                        (2.389, -0.013),
                        (2.396, -0.005),
                        (2.398, 0.003),
                        (2.391, 0.011),
                        (2.363, 0.015),
                    )
                ]
            )
        c.mb.add_loft(slat, car._DARK, cap_start=True, cap_end=True)
        c.mb.add_loft(
            [[(x + 0.0016, y, z) for x, y, z in row[2:4]] for row in slat], _CHROME, closed_v=False
        )


def _bumper(c, d):
    """Bumper duct follows the curve of the corner. Blades end inside the rim."""
    f = c.family
    tall = f in (1, 2, 5)

    # Positive z goes up from the lower bumper lip. The rear of the surround
    # is buried in the shell while all the louvres stay behind its leading edge.
    def pt(u, v, dx):
        y = 0.529 + 0.238 * u + (0.054 if tall else 0.013) * (1 - u) * v
        x = 2.374 - 0.079 * ((y - 0.529) / 0.238) ** 2 + dx
        return x, d * y, 0.296 + 0.024 * u + v * (0.148 + 0.026 * u + (0.056 if tall else 0.0))

    contour = [
        (0.109, 0.0),
        (0.44, 0.0),
        (0.73, 0.0),
        (0.903, 0.0),
        (0.973, 0.037),
        (1.0, 0.152),
        (1.0, 0.837),
        (0.973, 0.954),
        (0.912, 1.0),
        (0.73, 1.0),
        (0.44, 1.0),
        (0.31, 0.983),
        (0.145, 0.89),
        (0.088, 0.807),
        (0.015, 0.289),
        (0.009, 0.114),
        (0.034, 0.037),
    ]

    def loop(s, x):
        return [pt(0.5 + (u - 0.5) * s, 0.5 + (v - 0.5) * s, x) for u, v in contour]

    rows = [
        loop(s, x)
        for s, x in (
            (1.05, -0.097),
            (1.05, 0.008),
            (1.015, 0.016),
            (0.968, 0.019),
            (0.89, 0.014),
            (0.87, 0.0),
        )
    ]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        c.mb.add_loft([a, b], _CHROME if i == 2 and f in (2, 3) else car._DARK, flip=d < 0)
    # A curved back instead of a planar cap, to avoid vanes cutting through it.
    c.mb.add_loft([rows[-1], loop(0.61, -0.002), loop(0.31, -0.003)], car._VENT, cap_end=True, flip=d < 0)
    for j in range(3):
        v = 0.234 + j * 0.214
        rows = []
        for t in (0.085 + j * 0.043, 0.359, 0.555, 0.75, 0.943):
            rows.append(
                [
                    pt(t, v + dz, x)
                    for x, dz in ((-0.005, -0.062), (0.009, -0.025), (0.011, 0.012), (-0.005, 0.062))
                ]
            )
        c.mb.add_loft(rows, car._DARK, cap_start=True, cap_end=True, flip=d > 0)
        c.mb.add_loft(
            [
                [pt(t, v - 0.022, 0.0105), pt(t, v + 0.01, 0.012)]
                for t in (0.11 + j * 0.043, 0.359, 0.555, 0.75, 0.915)
            ],
            _CHROME if j == 2 else car.GREY,
            closed_v=False,
            flip=d > 0,
        )
    # The lower reflector returns around the rear bumper, without a floating
    # neon bar or rearward projection beyond the existing hatch envelope.
    points = [
        (-2.38, 0.483, 0.355),
        (-2.383, 0.504, 0.355),
        (-2.378, 0.588, 0.357),
        (-2.355, 0.667, 0.362),
        (-2.311, 0.744, 0.368),
        (-2.299, 0.754, 0.373),
    ]
    for i, (a, b) in enumerate(zip(points, points[1:])):

        def trim(p, dx, j, dh):
            x, y, z = p
            span = 0.45 if j in (0, 5) else 1.0
            return x - dx, d * y, z + dh * span

        for mat, dx, lo, hi in (
            (_RED, 0.003, -0.017, 0.018),
            (car.TAIL, 0.0045, -0.006, 0.003),
        ):
            c.mb.add_quad(
                trim(a, dx, i, lo),
                trim(b, dx, i + 1, lo),
                trim(b, dx, i + 1, hi),
                trim(a, dx, i, hi),
                mat,
                flip=d > 0,
            )
    c.mb.add_loft(
        [
            [
                (x + 0.072, d * (y - 0.03), z - 0.013),
                (x, d * y, z - 0.025 * (0.45 if i in (0, 5) else 1.0)),
                (x, d * y, z + 0.025 * (0.45 if i in (0, 5) else 1.0)),
                (x + 0.072, d * (y - 0.03), z + 0.013),
            ]
            for i, (x, y, z) in enumerate(points)
        ],
        car._DARK,
        cap_start=True,
        cap_end=True,
        flip=d < 0,
    )


def _parts(family, park):
    mesh = car.MeshBuilder()
    c = car._Car(mesh, family)
    for d in (-1, 1):
        _lamp(c, d, 1)
        _lamp(c, d, -1)
        _bumper(c, d)
    if family in _STRIP:
        _strip(c, 1)
        _strip(c, -1)
    if family == 3:
        _grille(c)
    if park:
        mesh._faces_by_mat[car.LED] = mesh._faces_by_mat.pop(old._LED)
    car._smooth(mesh)
    car.share_smooth_vertices(mesh)
    return mesh


def finish_optics(scene, folder):
    """Keep the IDs, slot-based paint and licence overrides and wheel tracks."""
    root = Path(folder)
    materials = scene["materials"]
    materials[_RUBY] = dict(
        materials[old._COVER], base_color=[0.53, 0.055, 0.035], opacity=0.285, roughness=0.084
    )
    materials[_REFLECTOR] = dict(
        materials[car.LENS], base_color=[0.63, 0.707, 0.763], roughness=0.169, metallic=0.82
    )
    materials[_CHROME] = dict(
        materials[car.LENS], base_color=[0.708, 0.746, 0.767], roughness=0.213, metallic=0.89
    )
    changed = scene.setdefault("r35_meshes", [])
    for spec in scene["custom_meshes"]:
        mid = spec["id"]
        if not mid.startswith(("R08_Car_Sedan_R12_", "R08_Car_SUV_R12_")) or mid in changed:
            continue
        family = 3 * int("_SUV_" in mid) + (int(mid[-1]) if mid[-1].isdigit() else 0)
        park = "_Park" in mid
        cuts = _remove(family, park)
        source = (root / spec["obj_path"]).read_text(encoding="utf8")
        mesh = car.MeshBuilder(mid)
        _retain(mesh, source, cuts)
        if any(cuts.values()):
            raise ValueError(
                f"R35 requires R29 lights and R22 bumper on {mid}: {sum(cuts.values())} missing faces"
            )
        _append(mesh, _parts(family, park))
        previous = (
            np.fromstring(
                source.partition("\nv ")[2].split("\nvt ", 1)[0].replace("\nv ", " "), sep=" "
            ).reshape(-1, 3)
            / 100.0
        )
        current = np.asarray(mesh._verts)
        if not np.allclose(
            [previous.min(0), previous.max(0)], [current.min(0), current.max(0)], rtol=0.0, atol=0.00001
        ):
            raise ValueError(f"R35 changed body bounds on {mid}")
        slots = set(mesh.materials_used)
        if (
            slots - materials.keys()
            or len(slots) > 60
            or any(
                set(a.get("material_overrides", {})) - slots
                for a in scene["props"]
                if a.get("mesh_id") == mid
            )
        ):
            raise ValueError(f"R35 invalid material binding on {mid}")
        rel = f"meshes/R35_{mid}.obj"
        mesh.export_obj(root / rel)
        spec.update(obj_path=rel, materials=mesh.materials_used)
        changed.append(mid)
        normals = scene.setdefault("r09_import_normals", [])
        if mid not in normals:
            normals.append(mid)
