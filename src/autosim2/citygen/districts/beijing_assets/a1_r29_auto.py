"""R29. Headlamp internals, sill inserts and rolling-stock surfaces for R22.

Keep every actor, wheel pivot, original tyre vertex and lacquer assignment.
The brake discs rotate with the wheel. The caliper is attached to the body.
All dimensions use the existing vehicle-local frame: X forward and Y left.
"""

from collections import Counter
from math import atan2, cos, hypot, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r22_traffic as car
from .a1_r13_mall import _retain
from .a1_r27_coach import _append

_TYRE = "r29_sidewall"
_DISC = "r29_rotor"
_LED = "r29_diffuser"
_COVER = "r29_optical_cover"
_CAST = "r29_caliper"
_CUT = "r29_turned_metal"
_STEEL = "r22_machined"
_DARK = "r22_satin_black"


def _materials(scene, root):
    """A shared tyre strip wraps around the entire 32-section original tyre.
    Mirrored edges run from the outer and inner beads up to the contact patch.
    A second radial texture provides brushed steel and vent holes on the discs.
    """
    mat = scene["materials"]
    out = root / "textures"
    out.mkdir(exist_ok=True)

    def put(name, data, colour=False):
        rgb = np.rint(np.clip(data, 0.0, 255.0)).astype(np.uint8)
        if rgb.ndim == 2:
            rgb = np.repeat(rgb[..., None], 3, axis=2)
        Image.fromarray(rgb).save(out / (name + ".png"), compress_level=1)
        scene["textures"].append(
            dict(id=name, path="textures/" + name + ".png", source="generated", srgb=colour)
        )
        return name

    y, x = np.mgrid[:512, :2048].astype(np.float32)
    x = (x + 0.5) / 2048
    y = (y + 0.5) / 512
    a = np.minimum(y, 1.0 - y)
    rnd = np.random.default_rng(2971)
    noise = rnd.normal(0.0, 1.0, a.shape).astype("f")

    def dist(q):
        return abs(q - np.rint(q))

    def smooth(x):
        return np.clip(x, 0.0, 1.0)

    def stripe(pos, size):
        return smooth(1.0 + (size - abs(a - pos)) * 500.0)

    # Recessed shoulder cuts alternate with staggered sipes on the tread.
    tread = smooth((a - 0.261) * 65.0)
    rows = dist(x * 69.0 - 3.2 * a + 0.153 * np.sin(38.0 * a))
    slots = smooth((0.114 - rows) * 28.0) * tread
    grooves = np.maximum(stripe(0.5, 0.011), stripe(0.379, 0.009))
    sipes = smooth((0.065 - dist(x * 138.0 + 3.4 * a)) * 23.0) * tread
    ribs = stripe(0.04, 0.003) + stripe(0.054, 0.002) + stripe(0.104, 0.001) + stripe(0.228, 0.003)
    hashmark = smooth((0.199 - dist(183.0 * x - 6.0 * a)) * 5.0) * stripe(0.253, 0.012)
    # Raised non-lettered mould bars, alignment blocks and two witness marks.
    index = np.floor(x * 184.0)
    tall = 0.018 + 0.010 * (0.5 + 0.5 * np.sin(index * 17.41))
    tick = smooth((0.32 - dist(x * 184.0 - 0.5)) * 10.0) * stripe(0.161, tall)
    block = tick * smooth((0.245 - dist(5.0 * x)) * 32.0)
    insignia = (
        stripe(0.164, 0.017) * smooth((0.34 - dist(x * 21.0 + a * 2.9)) * 14.0) * (dist(x * 5.0) > 0.345)
    )
    relief = (
        ribs * 0.31
        + hashmark * 0.16
        + block * 0.37
        + insignia * 0.224
        - 0.93 * slots
        - 0.26 * sipes
        - 0.77 * grooves
    )
    dy, dx = np.gradient(relief + 0.014 * noise)
    normal = np.stack((-1.21 * dx, 1.7 * dy, np.ones_like(x)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    grey = 47.0 + 7.0 * tread + 5.0 * np.sin(12.0 * a) + 23.0 * relief + 2.3 * noise
    rgb = np.stack((grey * 0.97, grey, grey * 1.031), axis=2)
    for u, col in ((0.483, [148, 112, 44]), (0.507, [126, 51, 44])):
        rgb[((x - u) * 4.0) ** 2 + (a - 0.081) ** 2 < 0.011**2] = col
    mat[_TYRE] = dict(
        mat[car.BLACK],
        base_color=[1.0] * 3,
        texture_tint_linear=[1.0] * 3,
        specular=0.37,
        roughness=0.691,
        metallic=0.009,
        uv_scale=[1.0, 1.0],
        texture_id=put(_TYRE, rgb, True),
        normal_texture_id=put(_TYRE + "_n", 127.5 + 127.5 * normal),
        roughness_texture_id=put(
            _TYRE + "_r", 255.0 * (0.652 + 0.061 * tread + 0.056 * relief + 0.018 * noise)
        ),
    )
    v, u = np.mgrid[-0.5:0.5:384j, -0.5:0.5:384j].astype("f") * 2.0
    r = np.hypot(u, v)
    theta = np.arctan2(v, u) / tau
    rotor = 132.0 + 7.0 * np.sin(399.0 * r) + 8.0 * np.sin(142.0 * r) + 5.0 * np.sin(1417.0 * r)
    rotor += rnd.normal(0.0, 3.0, r.shape)
    rotor[(r < 0.566) | (r > 0.973)] = 76
    for rad, offset in ((0.717, 0.29), (0.873, 0.0)):
        rotor[(r - rad) ** 2 + (dist(theta * 24.0 + offset) * tau * rad / 24.0) ** 2 < 0.022**2] = 45
    mat[_DISC] = dict(
        mat[_STEEL],
        base_color=[1.0] * 3,
        texture_tint_linear=[1.0] * 3,
        texture_id=put(_DISC, rotor, True),
        roughness=0.392,
        metallic=0.619,
        uv_scale=[1.0, 1.0],
    )
    mat[_CAST] = dict(mat[_DARK], base_color=[0.416, 0.368, 0.292], metallic=0.542, roughness=0.41)
    mat[_CUT] = dict(mat[_STEEL], base_color=[0.824, 0.836, 0.818], metallic=0.866, roughness=0.196)
    mat[_COVER] = dict(mat[car.GLASS], base_color=[0.47, 0.55, 0.61], roughness=0.041, opacity=0.211)
    mat[_LED] = dict(mat[car.LED], emissive_strength=0.34, roughness=0.237)


def _rubber(mesh, side, radius):
    # Use a separate UV for each corner at the circumferential seam. Position
    # and normal indices stay identical, preserving the rolling contact radius.
    rubber = mesh._faces_by_mat.pop(car.BLACK)
    result = []
    for tri in rubber:
        pts = [mesh._verts[i - 1] for i, _, _ in tri]
        us = [atan2(-z, x) / tau % 1.0 for x, y, z in pts]
        seam = max(us) - min(us) > 0.5
        face = []
        for (i, _, n), (x, y, z), u in zip(tri, pts, us):
            outer = side * y
            if abs(outer) >= 0.0838:
                v = 0.304 * (hypot(x, z) / radius - 0.674) / 0.326
                if outer < 0:
                    v = 1.0 - v
            else:
                v = 0.5 - 0.196 * outer / 0.084
            mesh._uvs.append((u + float(seam and u < 0.5), v))
            face.append((i, len(mesh._uvs), n))
        result.append(tuple(face))
    mesh._faces_by_mat[_TYRE] = result


def _wheel(mesh, side, radius, original):
    _rubber(mesh, side, radius)
    b = car._Part(mesh, (0.0, 0.0), 0.0, 90.0)
    rim = 0.674 * radius

    def pt(t, y, r):
        return r * cos(t), side * y, -r * sin(t)

    def lip(a, b, mat, n=32):
        mesh.add_loft([[pt(tau * k / n, y, r) for k in range(n)] for y, r in (a, b)], mat, flip=side < 0)

    # Expose the polished edge of the barrel and the darker bead keeper.
    lip((0.104, rim + 0.001), (0.111, rim - 0.002), _CUT)
    lip((0.111, rim - 0.009), (0.109, rim - 0.014), _DARK)
    lip((0.108, 0.064), (0.11, 0.057), _CUT, 24)
    lip((0.109, 0.032), (0.115, 0.029), _CUT, 20)
    # A compact annular rotor sits inside the existing barrel. Its swept
    # surface remains behind both split-spoke and aerodynamic inserts.
    outer = rim * 0.789

    def uv(t, r):
        return (0.5 + 0.499 * r * cos(t) / outer, 0.5 - 0.499 * r * sin(t) / outer)

    for k in range(32):
        u, v = k * tau / 32.0, (k + 1) * tau / 32.0
        chart = ((u, 0.08), (u, outer), (v, outer), (v, 0.08))
        mesh.add_quad(
            *(pt(t, 0.0658, r) for t, r in chart),
            _DISC,
            uvs=tuple(uv(t, r) for t, r in chart),
            flip=side < 0,
        )
    lip((0.062, outer), (0.0658, outer), _DARK)
    for k in range(5):
        t = tau * k / 5.0
        bolt = 0.042 if original else 0.049
        b.link(_CUT, pt(t, 0.111, bolt), pt(t, 0.11685 if original else 0.1157, bolt), 0.0092, 0.0075, n=6)
        # Narrow darker channel along each cast spoke of the R08 base model.
        if original:
            for d in (-1, 1):
                u = t + 0.085 + d * 0.188
                start, end = pt(t, 0.093, 0.048), pt(u, 0.094, rim - 0.009)
                path = []
                for j in (0.19, 0.59, 0.92):
                    x, _, z = (a + j * (c - a) for a, c in zip(start, end))
                    path.append((x, side * (0.1144 - 0.0104 * j), z))
                car._pipe(b, _DARK, path, 0.0025, 4)
    b.link(_DARK, pt(0.751, 0.095, rim - 0.027), pt(0.751, 0.114, rim - 0.027), 0.0054, n=7)


def _remove_lamps(family):
    # Match only the two known procedural front lamp modules. Roof lights on
    # the R25 cab, the rear lamps and R22 bumper apertures are not selected.
    mb = car.MeshBuilder()
    c = car._Car(mb, family)
    for d in (-1, 1):
        c._lamp(d, True)
    verts = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in mb._verts]
    return Counter(
        (key, *(verts[i] for i, _, _ in tri)) for key, faces in mb._faces_by_mat.items() for tri in faces
    )


def _projector(b, x, y, z, r, separate):
    """A recessed reflector, machined inner band and rounded blue optic."""

    def ring(dx, dy):
        return [(x + dx, y + r * dy * cos(tau * i / 16), z + r * dy * sin(tau * i / 16)) for i in range(16)]

    def sweep(mat, *profile):
        b.mb.add_loft([ring(dx, dy) for dx, dy in profile], mat)

    sweep(_DARK, (-0.024, 1.18), (0.008, 1.09), (0.009, 0.969))
    sweep(_CUT, (0.008, 0.978), (0.012, 0.84), (0.004, 0.673))
    sweep(_DARK, (0.004, 0.683), (0.006, 0.535))
    sweep(car.LENS, (0.005, 0.551), (0.012, 0.47), (0.016, 0.316), (0.017, 0.172))
    b.link(_LED, (x + 0.016, y, z), (x + 0.0175, y, z), r * 0.178, n=12)
    if separate:
        sweep(_COVER, (0.008, 1.058), (0.023, 0.741), (0.026, 0.38), (0.027, 0.019))


def _lamp(c, d):
    b, f = c.b, c.family
    start = (0.343, 0.182, 0.383, 0.458, 0.303, 0.236)[f]
    height = (0.062, 0.029, 0.057, 0.078, 0.037, 0.046)[f]
    level = c.h - 0.274
    peak = 2.40841 if f in (0, 3) else 2.408
    # Width, longitudinal envelope, vertical sweep and local half-height.
    rows = (
        (start, peak - 0.006, 0.0, 0.82),
        ((start + 0.581) * 0.5, peak, 0.004, 1.0),
        (0.581, peak - 0.002, 0.009, 1.0),
        (0.661, 2.383, 0.022, 0.937),
        (0.731, 2.344, 0.038, 0.812),
        (0.808, 2.292, 0.063, 0.685),
        (0.875, 2.174, 0.093, 0.527),
        (0.918, 2.044, 0.114, 0.364),
    )

    def pt(row, v, depth=0.0):
        y, x, z, k = row
        turn = max(0.0, (y - 0.62) / 0.298)
        inset = depth + 0.012 * v * v
        return x - inset * (1.0 - 0.889 * turn), d * (y - inset * turn), level + z + v * k * height

    profile = (
        (-1.0, 0.076),
        (-1.0, 0.001),
        (-0.874, 0.001),
        (-0.874, 0.041),
        (0.86, 0.041),
        (0.86, 0.002),
        (1.0, 0.002),
        (1.0, 0.076),
    )
    surround = [[pt(row, v, w) for v, w in profile] for row in rows]
    b.mb.add_loft(surround, car.PIANO, cap_start=True, cap_end=True, flip=d > 0)

    # A single transparent cover bows out over the recessed optics, meeting
    # a pair of thin satin reveal edges. Split the DRL into diffuser blocks.
    def band(a, b0, bot, top, out, mat):
        b.mb.add_quad(pt(a, bot, out), pt(b0, bot, out), pt(b0, top, out), pt(a, top, out), mat, flip=d < 0)

    for i, (a, z) in enumerate(zip(rows, rows[1:])):
        levels = (-0.88, -0.46, 0.0, 0.46, 0.864)
        for v, w in zip(levels, levels[1:]):
            band(a, z, v, w, 0.0, _COVER)
        band(a, z, -0.86, -0.769, 0.004, _STEEL)
        band(a, z, 0.801, 0.855, 0.004, _CUT)

        def blend(t):
            return tuple(x + (y - x) * t for x, y in zip(a, z))

        count = 3 if i < 3 else 2
        for j in range(count):
            left, right = blend((j + 0.037) / count), blend((j + 0.966) / count)
            band(left, right, 0.529, 0.762, 0.008, _LED if i != 6 else "cycle_amber")
            if i >= 2:
                band(left, right, -0.58, 0.228, 0.025, _STEEL)
                band(left, right, -0.437, -0.057, 0.022, car.LENS)
                band(left, blend((j + 0.16) / count), -0.597, 0.312, 0.012, _CUT)
    if f in (1, 4):
        _projector(b, 2.369, d * 0.521, level - 0.118, 0.046, True)
    else:
        _projector(b, 2.376, d * 0.521, level - 0.006, height * 0.553, False)
        if f in (0, 2):
            _projector(b, 2.376, d * 0.433, level - 0.006, height * 0.512, False)
    if f in (3, 4):
        # Retain a vertical marker, now recessed into the lower black return.
        stem = [
            (2.325, 0.729 * d, level + 0.031),
            (2.323, 0.734 * d, level - 0.048),
            (2.304, 0.745 * d, level - 0.127),
        ]
        car._pipe(b, _DARK, stem, 0.024, 8)
        car._pipe(b, _LED, [(x + 0.022, y + d * 0.006, z) for x, y, z in stem], 0.005, 6)


def _body(c):
    b = c.b
    for d in (-1, 1):
        _lamp(c, d)
        # A stationary casting between the turning brake rotor and the spokes.
        for axle in (-car.AXLE, car.AXLE):
            inset = -1 if axle > 0.0 else 1

            def pad(t, r, y):
                return axle + inset * cos(t) * r, d * (car.wheels.TRACK + y), c.r + sin(t) * r

            span = c.r * 0.674
            rings = []
            for t, v in ((-0.384, 0.648), (-0.306, 0.598), (0.073, 0.597), (0.18, 0.633), (0.326, 0.656)):
                rings.append(
                    [
                        pad(t, v * span, 0.067),
                        pad(t, 0.848 * span, 0.067),
                        pad(t, 0.835 * span, 0.0715),
                        pad(t, v * span, 0.0715),
                    ]
                )
            b.mb.add_loft(rings, _CAST, cap_start=True, cap_end=True, flip=d * inset < 0)
        # An extruded, grooved rocker rising into each wheel lip. Stay inside
        # the existing arch cut-outs and sample the actual R22 body profile.
        curve = []
        for x, rise in (
            (-0.955, 0.04),
            (-0.892, 0.032),
            (-0.671, 0.021),
            (-0.27, 0.008),
            (0.04, 0.008),
            (0.424, 0.009),
            (0.813, 0.015),
            (0.917, 0.027),
            (0.958, 0.035),
        ):
            y = c.skin(x, 0.254)
            curve.append(
                [
                    (x, d * (y + offset), z + rise)
                    for offset, z in (
                        (-0.014, 0.171),
                        (0.013, 0.171),
                        (0.029, 0.182),
                        (0.029, 0.212),
                        (0.018, 0.229),
                        (0.003, 0.248),
                        (-0.023, 0.242),
                    )
                ]
            )
        b.mb.add_loft(curve, _DARK, cap_start=True, cap_end=True, flip=d < 0)
        car._pipe(b, _STEEL if c.family in (0, 2, 3) else car.PIANO, [row[3] for row in curve], 0.004)
        car._pipe(b, car.PIANO, [row[2] for row in curve], 0.005)
    # Broken horizontal cooling fins behind the recessed vertical main grille.
    if c.family in (0, 3):
        w = 0.305 if c.family == 0 else 0.433
        for i in range(4 if c.family == 3 else 3):
            b.box(2.367, 0.0, 0.601 + 0.059 * i, 0.008, 2.0 * (w - 0.049 + 0.012 * i), 0.009, _DARK)


def finish_auto(scene, folder):
    """Use the old mesh IDs, including R25 cab and R27 extension instances."""
    if _TYRE in scene["materials"]:
        return
    root = Path(folder)
    _materials(scene, root)
    for spec in scene["custom_meshes"]:
        mid = spec["id"]
        wheel = mid.startswith(("R08_Rim_", "R22_Rim_"))
        if not wheel and not mid.startswith(("R08_Car_Sedan_R12_", "R08_Car_SUV_R12_")):
            continue
        suv = "_SUV_" in mid
        mesh = car.MeshBuilder(mid)
        family = 3 * int(suv) + (int(mid[-1]) if mid[-1].isdigit() else 0) if not wheel else None
        cuts = Counter() if wheel else _remove_lamps(family)
        source = (root / spec["obj_path"]).read_text(encoding="utf8")
        _retain(mesh, source, cuts)
        if any(cuts.values()):
            raise ValueError(f"R29 requires R22 lamp geometry on {mid}")
        old = (
            np.fromstring(
                source.partition("\nv ")[2].split("\nvt ", 1)[0].replace("\nv ", " "), sep=" "
            ).reshape(-1, 3)
            / 100.0
        )
        if wheel:
            _wheel(mesh, 1 if mid.endswith("_L") else -1, car.wheels._radius(suv), mid.startswith("R08_"))
        else:
            details = car.MeshBuilder()
            _body(car._Car(details, family))
            car._smooth(details)
            car.share_smooth_vertices(details)
            _append(mesh, details)
            if "_Park" in mid:
                # Parked actors switch this slot to the original unlit R12 lens.
                mesh._faces_by_mat.setdefault(car.LED, []).extend(mesh._faces_by_mat.pop(_LED))
        xyz = np.asarray(mesh._verts)
        if not np.allclose([old.min(0), old.max(0)], [xyz.min(0), xyz.max(0)], atol=0.00001, rtol=0):
            raise ValueError(f"Vehicle bounds changed on {mid}")
        if set(mesh.materials_used) - scene["materials"].keys() or len(mesh.materials_used) > 60:
            raise ValueError(f"Invalid R29 material slots on {mid}")
        rel = f"meshes/R29_{mid}.obj"
        mesh.export_obj(root / rel)
        spec.update(obj_path=rel, materials=mesh.materials_used)
        for key in ("r29_meshes", "r09_import_normals"):
            ids = scene.setdefault(key, [])
            if mid not in ids:
                ids.append(mid)
