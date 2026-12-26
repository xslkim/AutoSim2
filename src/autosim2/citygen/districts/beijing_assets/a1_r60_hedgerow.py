"""Western Rongjing median seen in Counterflow.

Reuse granite and soil from the eastern approach under a clipped privet hedge. The old
3.2 metre footprint, gantry and three lamp stations are fixed. Pruning,
species and spacing are scenic estimates in the existing street frame.
"""

from collections import Counter
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r09_trees import _shift, _unit, _wood
from .a1_r13_median import _START, _xy
from .a1_r21_street_trees import _leaf
from .a1_r27_grove import _read, _write
from .a1_r43_median import _BED, _fan, _stone
from .a1_r44_docks import _signatures
from .roads_streetscape import RJ_BRG

_LEAF = "r60_pruned_privet"
_MEDIAN = "R13_Median"
_END = -26.0
_LAMPS = (-96.0, -68.0, -36.0)
_N = 16
# Each small leaf batch has just one cutout material. All the masonry,
# stems and dry litter share a single opaque Nanite object.
_WIDTH = (_END - _START) / _N


def _retire(spec, root):
    """Match the 36 legacy triangles exactly, preserving the R57 paint."""
    old = MeshBuilder()
    for width, low, high, top, side in (
        (3.2, 0.018, 0.20, "curb_granite", "curb_granite"),
        (2.6, 0.20, 0.26, "median_grass", "curb_granite"),
        (1.25, 0.26, 0.68, "foliage_dark", "foliage_green"),
    ):
        old.add_ribbon_strip([_xy(_START), _xy(_END)], width, low, high, top, side_material=side)
    fields, _, groups = _read(root / spec["obj_path"])
    keys = set(old.materials_used)
    found = Counter((key, *(fields[0][v] for v, _, _ in face)) for key in keys for face in groups[key])
    if found != _signatures(old) or old.triangle_count != 36:
        raise ValueError("Unexpected western Rongjing median geometry")
    keep = {k: faces for k, faces in groups.items() if k not in keys}
    path = "meshes/R60_R13_Median.obj"
    _write(root / path, _MEDIAN, fields, keep)
    spec.update(obj_path=path, materials=list(keep))
    return old.triangle_count


def _edge(mb):
    """Mitre the corners. Interrupt the southeast curb at the gantry pad."""
    for side in (-1, 1):

        def section(t, d, side=side):
            along = d if abs(t - _START) < 1e-6 else -d if abs(t - _END) < 1e-6 else 0.0
            return _xy(t + along, side * (1.60 - d))

        if side < 0:
            _stone(mb, _START, _END, section, 3, True)
        else:
            _stone(mb, _START, -64.26, section, 7, False)
            _stone(mb, -63.74, _END, section, 1, False)
            # The existing sign base starts 12 cm above grade.
            mb.add_box(
                *_xy(-64.0, 1.445), 0.015, 0.52, 0.309, 0.107, "concrete_dark", bearing_deg=RJ_BRG
            )
    for end, sign in ((_START, 1.0), (_END, -1.0)):
        _stone(mb, -1.6, 1.6, lambda r, d: _xy(end + sign * d, r * (1.0 - d / 1.60)), 6, sign < 0)
    for t in _LAMPS:
        # The existing octagonal collar begins at z=.16 m.
        mb.add_cylinder(*_xy(t), 0.102, 0.398, 0.361, 0.101, "r13_sandstone", segments=12)
        mb.add_cylinder(*_xy(t), 0.203, 0.311, 0.296, 0.028, "metal_dark", segments=12)
        for j in range(6):
            a = j * pi / 3.0
            mb.add_cylinder(
                *_xy(t + 0.258 * sin(a), 0.258 * cos(a)),
                0.231,
                0.017,
                0.017,
                0.026,
                "metal_dark",
                segments=6,
            )


def _earth(mb):
    """Return a sampler of the actual soil facets, including their diagonals."""
    a = _START + 0.303
    ds = (_END - 0.303 - a) / 216
    dr = 2.58 / 8

    def height(t, r):
        humps = 0.037 + 0.012 * sin(t * 4.36 - r * 1.73) + 0.007 * sin(t * 9.87 + r * 3.33)
        return 0.141 + humps * (1.0 - (r / 1.3) ** 2) + 0.004 * sin(t * 1.89 + 3.82 * r)

    def corner(i, j):
        t, r = a + ds * i, dr * (j - 4)
        return (*_xy(t, r), height(t, r)), ((t - a) / 5.12, 0.5 - r / 2.56)

    for i in range(216):
        for j in range(8):
            pts, uv = zip(corner(i, j), corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j))
            mb.add_quad(*pts, _BED, uvs=uv)

    def sample(t, r):
        i, j = int((t - a) / ds), int(r / dr + 4.0)
        x, y = a + i * ds, (j - 4) * dr
        u, v = (t - x) / ds, (r - y) / dr
        top = height(x + ds, y) if u >= v else height(x, y + dr)
        return (1.0 - max(u, v)) * height(x, y) + abs(u - v) * top + min(u, v) * height(x + ds, y + dr)

    return sample


def _sprig(index):
    """Small, paired, oval winter leaves. Narrow stems remain visible below."""
    rng = Random(607901 + 3989 * index)
    u = rng.uniform
    base = (
        (73, 84, 58),
        (87, 89, 58),
        (80, 82, 54),
        (65, 75, 55),
        (75, 85, 65),
        (92, 89, 60),
        (96, 79, 52),
    )[index]
    chart = Image.new("RGBA", (512, 512), base + (0,))
    ink = ImageDraw.Draw(chart)

    def step(p, a, d):
        return p[0] + d * sin(a), p[1] - d * cos(a)

    def branch(p, q, w):
        ink.line((p, q), fill=(66, 53, 37, 255), width=w)
        if w > 3:
            ink.line((p, q), fill=(93, 75, 52, 255), width=w - 3)

    def leaflet(p, a, shade):
        length = u(22.0, 45.0)
        width = u(0.159, 0.303) * length
        curl = u(-0.213, 0.244) * length
        warmth = u(-0.42, 0.34) + (u(0.38, 1.02) if rng.random() < 0.128 else 0.0)
        value = shade * u(0.66, 1.21)

        def tone(lit):
            return tuple(
                max(14, min(213, round(v * value * lit + h * warmth)))
                for v, h in zip(base, (31, 9, -16))
            ) + (255,)

        def blade(t, w):
            return step(step(p, a, t * length), a + pi * 0.5, w * width + curl * t * t)

        # Asymmetric reflected light on the two sides of the midrib.
        tip = blade(1.0, 0.0)
        roll = u(-0.273, 0.294)
        for side in (-1, 1):
            edge = [
                blade(t, side * w)
                for t, w in ((0.18, 0.54), (0.43, 0.94), (0.663, 1.0), (0.84, 0.74), (0.938, 0.39))
            ]
            ink.polygon([p, *edge, tip], fill=tone(1.0 + roll * side))
        ink.line([p, blade(0.54, 0.0), blade(0.85, 0.0)], fill=tone(1.28), width=1)
        if warmth > 0.39:
            ink.line([blade(0.84, 0.74), blade(0.938, 0.39), tip], fill=tone(1.32), width=2)

    def spur(p, a, amount):
        n = rng.randint(3, 5)
        for j in range(n):
            a += u(-0.143, 0.116)
            q = step(p, a, u(11.0, 17.0))
            branch(p, q, 3 if j < 2 else 2)
            for side in (-1, 1):
                leaflet(q, a + side * u(0.49, 1.37), amount * (0.72 + 0.33 * (j + 1) / n))
            p = q
        leaflet(p, a, amount * 1.09)

    roots = []
    for i in range(7):
        bias = (i - 3) / 3.0
        extent = 136.0 * bias + u(-21.0, 20.0)
        height = u(305.0, 367.0) - abs(bias) * u(19.0, 97.0)
        bend = u(-28.0, 33.0)
        axis = []
        for j in range(9):
            f = j / 8.0
            x = 256.0 + extent * f + bend * sin(pi * f) + u(-4.0, 4.0) * f
            y = 503.0 - height * f
            axis.append((x, y))
            if j:
                branch(axis[-2], axis[-1], max(2, 7 - j // 2))
        roots.append((axis, bias))
    rng.shuffle(roots)
    for k, (axis, bias) in enumerate(roots):
        for j, p in enumerate(axis[2:], 2):
            side = (-1) ** (j + k)
            light = 0.46 + 0.087 * j + 0.019 * k
            spur(p, 0.3 * bias + side * u(0.51, 1.091), light)
            if j > 3 and (j + k) % 2:
                spur(p, 0.3 * bias - side * u(0.37, 0.93), light)
        spur(axis[-1], 0.26 * bias, 1.143)
    ink.rectangle((0, 0, 511, 511), outline=base + (0,), width=6)
    return chart


def _atlas(scene, root):
    atlas = Image.new("RGBA", (2048, 1024))
    for i in range(8):
        atlas.paste(_sprig(i) if i < 7 else _fan(7), ((i % 4) * 512, (i // 4) * 512))
    path = f"textures/{_LEAF}.png"
    (root / "textures").mkdir(exist_ok=True)
    atlas.save(root / path, compress_level=2)
    scene["textures"].append(dict(id=_LEAF, path=path, srgb=True, source="generated"))
    scene["materials"][_LEAF] = dict(scene["materials"]["r43_winter_privet"], texture_id=_LEAF)


def _spray(mb, rng, root, angle, rise, reach, width, slot, curved):
    """Fold about the stem, curling outer tips toward the road and light."""
    u = rng.uniform
    c, s = cos(angle), sin(angle)
    bow = u(-0.24, 0.31)
    sweep = u(-0.21, 0.23)
    bank = u(-0.38, 0.38)
    turn = u(-0.44, 0.38)
    handed = rng.choice((-1, 1))

    def point(t, d):
        # The fork of each atlas cell starts at the bottom centre.
        k = t - 0.018
        cross = d * width * 0.5
        out = k * (reach + rise * bow * (1.0 - t)) + abs(cross) * 0.29
        side = cross + sweep * rise * k * t
        z = root[2] + rise * k + reach * 0.24 * k * (1.0 - t) + cross * (bank + (t - 0.5) * turn)
        return root[0] + c * out - s * side, root[1] + s * out + c * side, z

    levels = (0.0, 0.56, 1.0) if curved else (0.0, 1.0)
    for left, right in ((-1, 0), (0, 1)):
        for low, high in zip(levels, levels[1:]):
            chart = ((low, left), (high, left), (high, right), (low, right))
            uv = tuple(
                ((slot % 4 + 0.5 + 0.5 * d * handed) * 0.25, (1 - slot // 4 + t) * 0.5) for t, d in chart
            )
            mb.add_quad(*(point(t, d) for t, d in chart), _LEAF, uvs=uv)
            # The front of a rising chart faces back along the shoot. Pull
            # the normals toward the sky while keeping them on that side.
            tilt = 0.318 - 0.089 * low
            side = 0.076 * (left + right)
            for face in mb._faces_by_mat[_LEAF][-2:]:
                ni = face[0][2] - 1
                x, y, z = mb._normals[ni]
                mb._normals[ni] = _unit(
                    (
                        -tilt * c - side * s + 0.157 * x,
                        -tilt * s + side * c + 0.157 * y,
                        0.901 + 0.157 * z,
                    )
                )


def _privet(wood, leaves, rng, t, r, grade, trim, near):
    """Shoots share one rooted stool. A few bare tips stand proud of the cut."""
    u = rng.uniform
    a = u(0.0, tau)
    root = (*_xy(t, r), grade - 0.026)
    fork = _shift(root, a, u(0.013, 0.045), u(0.082, 0.145))
    _wood(wood, [root, fork], [0.023, 0.014], 4, rng.random())
    # Side branches emerge from the same junction. Change which shoots
    # catch the sun, and leave some older growth under the clipped surface.
    palette = (0, 3, 4, 0, 1) if sin(t * 0.63 + r * 2.1) < 0.53 else (0, 2, 5, 6, 4)
    tone = rng.choice(palette)
    for j in range(5):
        yaw = a + j * 2.4 + u(-0.36, 0.36)
        tip = fork
        if j in (1, 3):
            tip = _shift(fork, yaw, u(0.05, 0.112), u(0.032, 0.069))
            _wood(wood, [fork, tip], [0.011, 0.006], 3, rng.random())
        room = trim - tip[2]
        if j in (0, 2):
            height = room * u(1.04, 1.194)
            reach = u(0.057, 0.21)
            width = height * u(0.88, 1.22)
        else:
            height = room * u(0.56, 0.95)
            reach = u(0.207, 0.342)
            width = u(0.313, 0.453)
        slot = tone if rng.random() < 0.50 else rng.choice(palette)
        _spray(leaves, rng, tip, yaw, height, reach, width, slot, near or j in (0, 2))
    if near and rng.random() < 0.42:
        # Irregular sheared stubs and dormant tips, visible through the skirt.
        yaw = a + u(-0.63, 0.85)
        mid = _shift(fork, yaw, u(0.08, 0.176), 0.55 * (trim - fork[2]))
        tip = _shift(mid, yaw + u(-0.83, 0.61), u(0.038, 0.127), trim - mid[2] + u(-0.017, 0.075))
        _wood(wood, [fork, mid, tip], [0.0085, 0.005, 0.0027], 3, rng.random())
        end = _shift(mid, yaw + 1.53, u(0.062, 0.109), u(0.106, 0.172))
        _wood(wood, [mid, end], [0.0047, 0.0026], 3, rng.random())
        if rng.random() < 0.33:
            _leaf(wood, rng, end, yaw, u(0.036, 0.057), True)


def _roots(wood, patches, sample):
    """Space plants continuously across culling boundaries."""
    rng = Random(601127)
    u = rng.uniform

    def patch(t):
        return patches[int((t - _START) / _WIDTH)]

    shrubs = 0
    for side in (-1, 1):
        t = _START + u(0.93, 1.13)
        while t < _END - 0.84:
            gap = min(abs(t - s) for s in _LAMPS)
            # Two short dieback pockets expose roots without clearing both rows.
            thin = (-51.27 < t < -50.71 and side < 0) or (-44.07 < t < -43.36 and side > 0)
            if gap > 0.974 and not thin:
                r = side * (
                    0.337 + 0.061 * sin(1.379 * t) + 0.042 * sin(0.763 * t + side) + u(-0.056, 0.056)
                )
                top = 0.691 + 0.046 * sin(1.353 * t) + 0.035 * sin(0.422 * t + side) + u(-0.024, 0.031)
                top -= 0.097 * max(0.0, 1.0 - abs(t + 47.2) / 1.05)
                top -= 0.086 * max(0.0, 1.73 - min(gap, t - _START, _END - t))
                near = -59.0 < t < -39.0 or gap < 1.57 or t > _END - 2.0
                _privet(wood, patch(t), rng, t, r, sample(t, r), top, near)
                shrubs += 1
            t += u(0.264, 0.361)

        # A few rooted winter grass tufts at the edge, with curled leaves
        # drifted to the inner granite toe. Keep the service pads clear.
        t = _START + 1.2
        while t < _END - 1.0:
            x = side * u(0.82, 1.107)
            for _ in range(rng.randint(1, 4)):
                a, b = t + u(-0.19, 0.22), x + u(-0.053, 0.053)
                foot = (*_xy(a, b), sample(a, b) - 0.004)
                h = u(0.074, 0.194)
                angle = u(0.0, tau)
                for yaw in (angle, angle + 1.43):
                    _spray(patch(a), rng, foot, yaw, h, h * u(0.17, 0.67), h * u(0.73, 1.11), 7, False)
            t += u(0.97, 2.33)
        for _ in range(82):
            t = u(_START + 0.56, _END - 0.54)
            x = side * u(0.702, 1.166)
            for _ in range(rng.randint(2, 6)):
                a, b = t + u(-0.17, 0.15), x + u(-0.053, 0.046)
                _leaf(
                    wood, rng, (*_xy(a, b), sample(a, b) - 0.0006), u(0.0, tau), u(0.034, 0.078), False
                )
    return shrubs


def _cuttings(wood, sample):
    """Two cut-back stools and thin tufts in exposed road-edge soil."""
    rng = Random(605217)
    u = rng.uniform
    for t, r in ((-51.03, -0.354), (-43.69, 0.331)):
        root = (*_xy(t, r), sample(t, r) - 0.022)
        fork = _shift(root, u(0.0, tau), 0.013, 0.083)
        _wood(wood, [root, fork], [0.032, 0.019], 5, rng.random())
        for i in range(5):
            yaw = i * 2.4 + u(-0.44, 0.42)
            joint = _shift(fork, yaw, u(0.033, 0.086), u(0.046, 0.096))
            head = _shift(joint, yaw + 0.31, u(0.031, 0.068), u(0.09, 0.156))
            _wood(wood, [fork, joint, head], [0.013, 0.008, 0.003], 4, rng.random())
            twig = _shift(joint, yaw + 1.83, u(0.038, 0.071), u(0.031, 0.116))
            _wood(wood, [joint, twig], [0.006, 0.0024], 3, rng.random())
            if i % 2:
                _leaf(wood, rng, twig, yaw, u(0.029, 0.048), True)
    # Broken stalks retain their bend and parallax at kerb height.
    for t, r in (
        (-54.28, -0.928),
        (-51.03, -0.714),
        (-49.33, -1.076),
        (-46.81, -0.82),
        (-41.41, -0.913),
        (-37.65, -1.132),
        (-30.76, -0.872),
        (-28.13, 0.961),
    ):
        for _ in range(rng.randint(4, 8)):
            x, y = t + u(-0.22, 0.22), r + u(-0.068, 0.074)
            for _ in range(rng.randint(5, 12)):
                a, b = x + u(-0.045, 0.042), y + u(-0.013, 0.014)
                base = (*_xy(a, b), sample(a, b) - 0.012)
                yaw = u(0.0, tau)
                w = u(0.0018, 0.004)
                spread = u(0.033, 0.128)
                rise = u(0.063, 0.212)
                middle = _shift(base, yaw, 0.4 * spread, rise * 0.74)
                tip = _shift(base, yaw + u(-0.41, 0.41), spread, rise)
                lo = _shift(base, yaw + pi * 0.5, w, 0.0)
                hi = _shift(middle, yaw + pi * 0.5, 0.63 * w, 0.0)
                mat = rng.choice(("r21_husk", "r21_copper", "r21_sienna"))
                wood.add_quad(base, lo, hi, middle, mat)
                wood.add_triangle(middle, hi, tip, mat)
            for _ in range(rng.randrange(4, 11)):
                a, b = x + u(-0.105, 0.119), y + u(-0.047, 0.053)
                _leaf(
                    wood, rng, (*_xy(a, b), sample(a, b) - 0.0005), u(0.0, tau), u(0.036, 0.072), False
                )


def _register(scene, root, mesh, solid):
    key = mesh.name
    path = f"meshes/{key}.obj"
    mats = mesh.materials_used
    if set(mats) - scene["materials"].keys() or any(
        bool(scene["materials"][m].get("masked")) == solid for m in mats
    ):
        raise ValueError("Unexpected material on " + key)
    mesh.export_obj(root / path)
    scene["custom_meshes"].append(
        dict(
            id=key,
            category="prop" if solid else "vegetation",
            source="generated",
            obj_path=path,
            materials=mats,
        )
    )
    bucket = "props" if solid else "vegetation"
    template = next(a for a in scene["props"] if a["mesh_id"] == _MEDIAN)
    scene[bucket].append(dict(template, id=key, mesh_id=key, category=bucket, material=mats[0]))
    scene["nanite_meshes" if solid else "r09_import_normals"].append(key)
    scene.setdefault("r60_meshes", []).append(key)


def finish_hedgerow(scene, folder):
    """Replace only the old western planting, after the R57 line corrections."""
    if scene.get("r60_hedgerow") or not scene.get("r57_medianpaint"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _MEDIAN)
    removed = _retire(spec, root)
    scene.setdefault("r60_meshes", []).append(_MEDIAN)
    _atlas(scene, root)
    bed = MeshBuilder("R60_WestBed")
    _edge(bed)
    sample = _earth(bed)
    leaves = [MeshBuilder(f"R60_Privet_{i:02d}") for i in range(_N)]
    shrubs = _roots(bed, leaves, sample)
    _cuttings(bed, sample)
    _register(scene, root, bed, True)
    for patch in leaves:
        _register(scene, root, patch, False)
    largest = max(float(np.ptp(m._verts, axis=0).max()) for m in leaves)
    scene["r60_hedgerow"] = dict(
        extent_m=[_START, _END],
        lamps=list(_LAMPS),
        removed=removed,
        shrubs=shrubs,
        opaque=bed.triangle_count,
        masked=sum(m.triangle_count for m in leaves),
        atlas=_LEAF,
        patches={m.name: m.triangle_count for m in leaves},
        largest_span_m=round(largest, 3),
        measured=False,
    )
    cam = next(v for v in scene["cameras"] if v["id"] == "Counterflow")
    scene["cameras"].append(
        dict(
            cam,
            id="HedgeLine",
            position_en_m=[*_xy(-55.63, -1.86), 0.0],
            height_above_surface_m=1.38,
            bearing_deg=86.3,
            pitch_deg=-13.3,
            hfov_deg=75.0,
            description="Western median along the granite edge, winter pruning and openings between lamp pads",
        )
    )
