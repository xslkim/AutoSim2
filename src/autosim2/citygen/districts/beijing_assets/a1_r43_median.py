"""Replace the three long prisms east of the Hongda / Rongjing junction.

S05–08 show the winter palette, the paved footbridge refuge and the golden
fence farther west. They do not resolve planting on this approach. Keep the
R42 island footprint, lamps and stop-line hardware. Species, spacing and
granite edge profile are scenic estimates. All textures are procedural.
"""

from __future__ import annotations

from collections import Counter
from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_surfaces import _field
from .a1_r09_trees import _unit, _wood
from .a1_r13_mall import _retain
from .a1_r25_verge import _GRANITE, _surface
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_ROAD = "beijing_roads"
_START, _END = 193.2, 351.0
_LAMPS = (198.0, 234.0)
_LEAF = "r43_winter_privet"
_BED = "r43_mulch"
# Short masked sections let the renderer cull plants independently of the road.
_CUTS = (_START, 205.0, 217.0, 229.0, 241.0, 253.0, 271.0, 291.0, 311.0, 331.0, _END)


def _xy(s, r=0.0):
    return _line_point(RJ_ORIGIN, RJ_BRG, s, r)


def _road(folder, spec):
    """Only remove exact triangles from the eastern R07 ribbons."""
    old = MeshBuilder()
    for w, z, h, top, side in (
        (3.2, 0.018, 0.20, "curb_granite", "curb_granite"),
        (2.6, 0.20, 0.26, "median_grass", "curb_granite"),
        (1.25, 0.26, 0.68, "foliage_dark", "foliage_green"),
    ):
        old.add_ribbon_strip([_xy(_START), _xy(_END)], w, z, h, top, side_material=side)
    pos = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in old._verts]
    remove = Counter(
        (k, *(pos[v] for v, _, _ in face)) for k, faces in old._faces_by_mat.items() for face in faces
    )
    mesh = MeshBuilder(_ROAD)
    _retain(mesh, (folder / spec["obj_path"]).read_text("utf8"), remove)
    if old.triangle_count != 36 or any(remove.values()):
        raise ValueError("R43 median did not find the three original Rongjing strips")
    return mesh


def _mulch(scene, folder):
    """Two-millimetre chips, dead leaves, salt dust and darker damp patches."""
    w, h = 2048, 1024
    rng = np.random.default_rng(43928)
    fine = rng.standard_normal((h, w), dtype="f")
    clod = _field(rng, w, h, 380, 193)
    patch = _field(rng, w, h, 19, 8)
    bark = Image.new("L", (w, h))
    brush = ImageDraw.Draw(bark)
    toss = Random(43184)
    u = toss.uniform
    for _ in range(6800):
        x, y = u(0, w), u(0, h)
        a = u(0, tau)
        c, d = cos(a), sin(a)
        scale = u(1.0, 5.0) if toss.random() < 0.87 else u(6.0, 14.0)
        breadth = u(0.16, 0.59)
        bias = toss.randint(35, 217)

        def p(i, j):
            return (x + (i * c - j * d * breadth) * scale, y + (i * d + j * c * breadth) * scale)

        for sign in (-1, 1):
            brush.polygon(
                [p(-1, 0), p(-0.2, sign * 0.85), p(0.53, sign * 0.66), p(1, 0)], fill=bias + sign * 14
            )
    litter = np.asarray(bark, dtype="f")
    height = 0.1 * fine + 0.28 * clod + 0.075 * patch + 0.0028 * litter
    value = 72.0 + 8.5 * fine + 10.0 * patch + 11.0 * clod
    rgb = value[:, :, None] * np.array([1.12, 0.975, 0.84], dtype="f")
    flakes = (litter[:, :, None] + 64.0) * np.array([0.636, 0.501, 0.333], dtype="f")
    rgb = np.where(litter[:, :, None] > 0.0, flakes, rgb)
    distance = abs((np.arange(h, dtype="f")[:, None] + 0.5) / h - 0.5) * 2.56
    # Under-canopy litter and moisture along the inside face of the curb.
    cover = 0.22 * np.exp(-(((distance - 0.39) / 0.414) ** 2)) + 0.24 * np.exp(
        -(((distance - 1.28) / 0.109) ** 2)
    )
    rgb *= 1.0 - cover[:, :, None]
    _surface(scene, folder, _BED, rgb, height, 217.0 + 6.0 * fine + 7.0 * patch - 0.073 * litter, 0.51)
    scene["materials"][_BED].update(roughness=0.906, specular=0.185)


def _stone(mb, a, b, corner, across, flip):
    """R25 curb UVs run continuously up the toe, around both bevels and down."""
    count = max(3, round((b - a) / 0.925))

    def section(j):
        t = a + (b - a) * j / count
        high = 0.194 if j in (0, count) else 0.194 + 0.0031 * sin(t * 3.951) + 0.0023 * cos(t * 2.417)
        return [
            (*corner(t, d), z)
            for d, z in (
                (0.0, 0.015),
                (0.0, high - 0.017),
                (0.016, high - 0.001),
                (0.3, high - 0.003),
                (0.318, high - 0.017),
                (0.318, 0.086),
            )
        ]

    chart = (0.013, 0.166, 0.187, 0.489, 0.514, 0.629)
    start = section(0)
    for j in range(count):
        end = section(j + 1)
        x = (j + across) / 12
        for k, (p, q) in enumerate(zip(chart, chart[1:])):
            y0, y1 = 1.0 - (p + 0.02) / 0.72, 1.0 - (q + 0.02) / 0.72
            mb.add_quad(
                start[k],
                end[k],
                end[k + 1],
                start[k + 1],
                _GRANITE,
                uvs=((x, y0), (x + 1 / 12, y0), (x + 1 / 12, y1), (x, y1)),
                flip=flip,
            )
        start = end


def _soil_z(s, r):
    return 0.143 + (0.036 + 0.009 * sin(5.9 * s + 2 * r) + 0.006 * sin(14.5 * s - 4 * r)) * (
        1.0 - (r / 1.3) ** 2
    )


def _island(mb):
    for side in (-1, 1):
        # In (s,r) the second axis is road-right. The first road-facing
        # side points toward increasing r unless its winding is flipped.
        _stone(
            mb,
            _START,
            _END,
            lambda s, d: _xy(s + (d if s == _START else -d if s == _END else 0.0), side * (1.60 - d)),
            3 * side,
            side < 0,
        )
    for end, sign in ((_START, 1.0), (_END, -1.0)):
        _stone(mb, -1.60, 1.60, lambda r, d: _xy(end + sign * d, r * (1.0 - d / 1.60)), 6, sign < 0)
    # The soil intersects the inside of each curb, staying below its crown.
    rows = (-1.29, -0.906, -0.312, 0.288, 0.88, 1.29)
    count = round((_END - _START) / 0.483)

    def point(j, r):
        t = _START + 0.302 + j * (_END - _START - 0.604) / count
        return (*_xy(t, r), _soil_z(t, r)), ((t - _START) / 5.12, 0.5 - r / 2.56)

    for j in range(count):
        for a, b in zip(rows, rows[1:]):
            pts, uv = zip(point(j, a), point(j, b), point(j + 1, b), point(j + 1, a))
            mb.add_quad(*pts, _BED, uvs=uv)
    # Two existing steel flanges begin at z=.16 m. Seat them on a low
    # concrete collar rather than moving the lamp actors.
    for s in _LAMPS:
        mb.add_cylinder(*_xy(s), 0.112, 0.376, 0.338, 0.087, "r32_loam", segments=12)
        mb.add_cylinder(*_xy(s), 0.197, 0.317, 0.296, 0.027, "concrete_dark", segments=12)


def _fan(index):
    """Branch and leaf mask, including woody forks and shaded leaf undersides."""
    rng = Random(43027 + index * 69)
    u = rng.uniform
    palette = (
        (76, 86, 56),
        (95, 96, 62),
        (88, 88, 53),
        (76, 83, 59),
        (83, 92, 67),
        (101, 96, 63),
        (100, 82, 57),
        (106, 92, 66),
    )
    rgb = palette[index]
    im = Image.new("RGBA", (512, 512), rgb + (0,))
    draw = ImageDraw.Draw(im)

    def offset(p, a, r):
        return (p[0] + sin(a) * r, p[1] - cos(a) * r)

    def color(gain, warm):
        return tuple(round(max(12, min(207, v * gain + w * warm))) for v, w in zip(rgb, (27, 7, -16))) + (
            255,
        )

    def leaf(p, a, amount):
        length = u(13.0, 36.0)
        breadth = length * u(0.143, 0.298)
        mid = offset(p, a, length * 0.613)
        tip = offset(p, a + u(-0.122, 0.122), length)
        glow = u(0.67, 1.26) * amount
        warm = u(-0.21, 0.32) + (u(0.46, 1.07) if u(0, 1) < 0.146 else 0.0)
        for sign in (-1, 1):
            shoulder = offset(mid, a + sign * 1.571, breadth)
            lower = offset(offset(p, a, length * 0.279), a + sign * 1.571, breadth * 0.6)
            draw.polygon((p, lower, shoulder, tip), color(glow * (1 + 0.175 * sign), warm))

    def twig(p, a, light):
        q = p
        steps = rng.randrange(4, 8)
        for j in range(steps):
            a += u(-0.192, 0.192)
            b = offset(q, a, u(8.0, 14.0))
            draw.line((q, b), (83, 67, 44, 255), width=4 - j // 3)
            for sign in (-1, 1):
                leaf(b, a + sign * u(0.45, 1.32), light * (0.75 + 0.39 * j / steps))
            q = b
        leaf(q, a, light * 1.03)

    if index == 7:
        # Short, broken winter grasses scattered just below the hedge skirts.
        for j in range(57):
            q = (u(219.0, 293.0), 504.0)
            axis = u(-0.78, 0.78)
            pitch = axis * 0.53
            height = u(19.0, 48.0) * (1.0 - 0.28 * abs(axis))
            tone = u(0.78, 1.46)
            for k in range(10):
                pitch += axis * 0.135 + u(-0.087, 0.11)
                b = offset(q, pitch, height)
                draw.line((q, b), color((0.48 + 0.087 * k) * tone, 0.21), width=12 - k)
                q = b
        draw.rectangle((0, 0, 511, 511), outline=rgb + (0,), width=6)
        return im
    p = (256, 503)
    for i in range(9):
        a = (i - 4) * u(0.094, 0.138) + u(-0.047, 0.047)
        span = u(293.0, 357.0) * (1.0 - 0.10 * abs(a))
        q = p
        for j in range(8):
            a = 0.95 * a + u(-0.107, 0.107)
            b = offset(q, a, span / 8.0)
            draw.line((q, b), (71 + j * 3, 54 + j * 2, 41 + j, 255), width=11 - j)
            if j > 0:
                side = (-1) ** (i + j)
                twig(b, a + side * u(0.43, 1.03), 0.53 + 0.076 * j)
                if i % 2 == 0 and j > 1:
                    twig(b, a - side * u(0.45, 1.09), 0.51 + 0.066 * j)
            q = b
        twig(q, a, u(1.0, 1.25))
    draw.rectangle((0, 0, 511, 511), outline=rgb + (0,), width=6)
    return im


def _leaves(scene, folder):
    atlas = Image.new("RGBA", (2048, 1024))
    for i in range(8):
        atlas.paste(_fan(i), ((i % 4) * 512, (i // 4) * 512))
    path = f"textures/{_LEAF}.png"
    atlas.save(folder / path, compress_level=2)
    scene["textures"].append(dict(id=_LEAF, path=path, srgb=True, source="generated"))
    scene["materials"][_LEAF] = dict(
        scene["materials"]["r41_winter_sprays"],
        texture_id=_LEAF,
        texture_tint_linear=[1.0, 1.0, 1.0],
        specular=0.153,
        roughness=0.872,
    )


def _shoot(mb, rng, p, a, height, length, slot, fold):
    """The fork is at the centre of the bottom 1/16th of each chart."""
    u = rng.uniform
    ca, sa = cos(a), sin(a)
    scale = height * u(0.872, 1.33)
    bank = u(-0.29, 0.29)
    flip = rng.choice((-1, 1))

    def vertex(t, d):
        across = d * scale * 0.5
        reach = length * (t - 0.061) + (abs(across) * 0.36 if fold else 0.0)
        z = p[2] + height * (t - 0.061) + bank * across * t
        return (p[0] + ca * reach - sa * across, p[1] + sa * reach + ca * across, z)

    for i, j in ((-1, 0), (0, 1)) if fold else ((-1, 1),):
        chart = ((0.0, i), (1.0, i), (1.0, j), (0.0, j))
        uv = tuple(((slot % 4 + 0.5 + d * 0.5 * flip) * 0.25, (1 - slot // 4 + t) * 0.5) for t, d in chart)
        mb.add_quad(*(vertex(t, d) for t, d in chart), _LEAF, uvs=uv)
        for tri in mb._faces_by_mat[_LEAF][-2:]:
            k = tri[0][2] - 1
            x, y, z = mb._normals[k]
            mb._normals[k] = _unit((0.46 * ca + 0.18 * x, 0.46 * sa + 0.18 * y, 0.84 + 0.2 * z))


def _plant(mb, idx, start, end):
    """Two staggered rows. Broken sections expose soil and the actual woody stems."""
    rng = Random(43213 + idx * 1321)
    u = rng.uniform
    near = start < 253.0
    count = 0
    for side in (-1, 1):
        s = start + u(0.087, 0.39)
        while s < end:
            r = side * (0.405 + 0.072 * sin(1.47 * s) + 0.093 * sin(0.7 * s + side) + u(-0.116, 0.123))
            bare = min(abs(s - x) for x in _LAMPS) < 0.76
            edge = min(s - _START, _END - s) < 1.036
            if not (edge or bare):
                health = (
                    0.907 + 0.075 * sin(s * 0.91) + 0.059 * sin(0.53 * s + side * 1.16) + u(-0.062, 0.067)
                )
                h = health * (0.555 if near else 0.60)
                direction = u(0.0, tau)
                # The coarse section starts beyond the queue's first frame.
                # Thin out folded cards there, without bending the light poles.
                rise = h * u(0.081, 0.19) if near else 0.0
                x, y = _xy(s, r)
                z = _soil_z(s, r)
                p = (x + 0.22 * rise * cos(direction), y + 0.22 * rise * sin(direction), z + rise - 0.009)
                if near:
                    _wood(mb, [(x, y, z - 0.037), p], [0.019, 0.011], 3, rng.random())
                habit = 6 if sin(s * 0.52 + side) > 0.853 else rng.randrange(6)
                for j in range(5 if near else 4):
                    a = direction + 2.407 * j + u(-0.26, 0.26)
                    slot = rng.choice((habit, habit, rng.randrange(7), rng.randrange(7)))
                    horizontal = j in (1, 2, 4)
                    height = (h - rise) * u(0.601, 0.871) if horizontal else (h - rise) * u(1.039, 1.247)
                    reach = u(0.265, 0.435) if horizontal else u(0.04, 0.175)
                    _shoot(mb, rng, p, a, height, reach, slot, near and not horizontal)
                count += 1
            s += u(0.241, 0.367) if near else u(0.335, 0.464)
            if rng.random() < 0.042:
                s += u(0.26, 0.82)
    if near:
        for side in (-1, 1):
            s = start + u(0.51, 1.13)
            while s < end - 0.52:
                setback = u(0.737, 1.069)
                for j in range(rng.randrange(2, 7)):
                    t = s + u(-0.235, 0.244)
                    r = side * (setback + u(-0.081, 0.079))
                    p = (*_xy(t, r), _soil_z(t, r) - 0.013)
                    h = u(0.105, 0.256)
                    a = u(0.0, tau)
                    for angle in (a, a + 1.62):
                        _shoot(mb, rng, p, angle, h, h * u(0.18, 0.63), 7, False)
                s += u(0.69, 1.831)
    return count


def _bind(scene, folder, mesh, spec):
    if len(mesh.materials_used) > 60 or set(mesh.materials_used) - scene["materials"].keys():
        raise ValueError(f"Invalid R43 strip material list for {mesh.name}")
    path = f"meshes/{mesh.name}_r43_median.obj"
    mesh.export_obj(folder / path)
    spec.update(obj_path=path, materials=mesh.materials_used)
    if mesh.name not in scene.setdefault("r43_meshes", []):
        scene["r43_meshes"].append(mesh.name)


def finish_median(scene, folder):
    """Only the eastern approach. No changes to the footbridge or station frontage."""
    if scene.get("r43_median"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _ROAD)
    road = _road(root, spec)
    original = road.triangle_count
    _island(road)
    (root / "textures").mkdir(exist_ok=True, parents=True)
    _mulch(scene, root)
    _leaves(scene, root)
    _bind(scene, root, road, spec)
    patches = {}
    shrubs = 0
    for idx, (a, b) in enumerate(zip(_CUTS, _CUTS[1:])):
        uid = f"R43_Privet_{idx:02d}"
        mb = MeshBuilder(uid)
        shrubs += _plant(mb, idx, a, b)
        spec = dict(id=uid, category="vegetation", source="generated")
        _bind(scene, root, mb, spec)
        scene["custom_meshes"].append(spec)
        scene.setdefault("r09_import_normals", []).append(uid)
        scene["vegetation"].append(
            dict(
                id=uid,
                mesh_id=uid,
                category="vegetation",
                kind="mesh",
                position_en_m=[0.0, 0.0, 0.0],
                bearing_deg=90.0,
                pitch_deg=0.0,
                roll_deg=0.0,
                size_m=[1.0, 1.0, 1.0],
                material="concrete_light",
                material_overrides={},
                source="generated",
                cast_shadow=a < 253.0,
                tags=["median", "rongjing_east_st"],
            )
        )
        patches[uid] = mb.triangle_count
    # Reproduce queue frame 648 (2 seconds into the 600:1104 cut) as a still.
    view = next(v for v in scene["cameras"] if v["id"] == "SideWalk")
    scene["cameras"].append(
        dict(
            view,
            id="MedianDrive",
            position_en_m=[*_xy(227.72, -3.09), 0.0],
            height_above_surface_m=1.916,
            bearing_deg=240.6,
            pitch_deg=-0.93,
            hfov_deg=69.0,
            description="Rongjing eastern median, looking toward Hongda from the queue",
        )
    )
    scene["r43_median"] = dict(
        extent_m=[_START, _END],
        removed=36,
        stone_and_soil=road.triangle_count - original,
        shrubs=shrubs,
        patches=patches,
        lamps=list(_LAMPS),
        measured=False,
    )
