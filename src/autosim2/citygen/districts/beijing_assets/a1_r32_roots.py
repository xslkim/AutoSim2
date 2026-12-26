"""A1 winter street trees. Detail the twelve existing R29 sites in place.

The open earth and mottled lime are based on the appearance in Hongda.
Root paths, individual leaves, and wet patches are procedural estimates.
No changes to trunk geometry, tree positions, paving or quarter grilles.
"""

from math import cos, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _point
from .a1_r09_trees import _shift, _wood
from .a1_r29_canopy import _selected
from .roads_streetscape import HD_BRG, _stable_seed

_ID = "R32_TreeBases"
_EARTH = "r32_loam"
_EDGE = 0.607  # inside R10 granite at .605, soil beneath ends at .611


def _earth_maps(scene, folder):
    """Pairs of compacted soils. Damp runnels are darker and less rough."""
    rng = np.random.default_rng(32946)
    n = 512

    def noise(size):
        grid = rng.standard_normal((size, size)).astype("f")
        return np.asarray(Image.fromarray(grid).resize((n, n), Image.Resampling.BICUBIC))

    y, x = np.mgrid[-1:1:512j, -1:1:512j].astype("f")
    grit, crust, cloud, breaks = (noise(k) for k in (512, 163, 21, 9))
    r = np.hypot(x, y)
    # A watering hollow, partly filled, with a crumbling outer lip. Bias
    # the remaining damp earth to one side instead of drawing a full circle.
    bank = r - 0.639 + 0.071 * x - 0.054 * y + 0.029 * breaks + 0.019 * cloud + 0.008 * crust
    damp = np.clip(0.58 - 0.46 * x + 0.34 * y + 0.31 * breaks, 0, 1) * np.exp(-86 * bank**2)
    apron = np.exp(-4 * r * r)
    border = np.maximum(abs(x), abs(y)) ** 13
    stones = np.maximum(0.0, crust + 0.5 * grit - 1.25)
    value = (
        9 * grit
        + 6 * crust
        + 5 * cloud
        + 4 * breaks
        + 17 * stones
        - 33 * apron
        - 27 * damp
        - 25 * border
        + 6 * np.exp(-380 * (bank - 0.12) ** 2)
    )
    rgb = np.dstack([value + x for x in (118, 105, 91)])
    rough = 227.0 - 50 * damp - 14 * apron + 10 * grit + 4 * cloud
    dz = 0.13 * grit + 0.17 * crust + 0.52 * stones + 0.31 * cloud - 0.89 * damp
    dy, dx = np.gradient(dz)
    norm = np.dstack((-dx, -dy, np.ones_like(dz)))
    norm = 128.0 + 127.0 * norm / np.linalg.norm(norm, axis=2, keepdims=True)
    mat = dict(scene["materials"]["r10_soil"], specular=0.21)
    for key, suffix, data in (
        ("texture_id", "base", rgb),
        ("normal_texture_id", "nrm", norm),
        ("roughness_texture_id", "rough", rough),
    ):
        tid = _EARTH + "_" + suffix
        path = "textures/" + tid + ".png"
        Image.fromarray(np.clip(data, 0, 255).astype("uint8")).save(folder / path, compress_level=1)
        scene["textures"].append(dict(id=tid, path=path, srgb=key == "texture_id", source="generated"))
        mat[key] = tid
    palette = scene["materials"]
    palette[_EARTH] = mat
    palette["r32_dry"] = dict(mat, texture_tint_linear=[1.13, 1.21, 1.29])
    palette["r32_damp"] = dict(mat, texture_tint_linear=[0.73, 0.74, 0.77])
    palette["r32_lime"] = dict(palette["r10_lime"], texture_tint_linear=[0.437, 0.421, 0.403])
    palette["r32_silt"] = dict(palette["r10_lime"], texture_tint_linear=[0.216, 0.182, 0.142])
    palette["r32_leaf"] = dict(palette["r21_sienna"], base_color=[0.25, 0.17, 0.106])


def _weather(mb, old, rng, age):
    """Project chips onto individual original chalk triangles.

    Each irregular patch follows its own host facet. Only its centre is
    raised, with edges embedded into the whitewash, avoiding a second trunk.
    """
    material = "r21_chalk" if "r21_chalk" in old._faces_by_mat else "r10_lime"
    faces = old._faces_by_mat[material]
    vertices = np.array([[old._verts[v - 1] for v, _, _ in face] for face in faces])
    low, high = vertices[:, :, 2].min(), vertices[:, :, 2].max()
    for tri in vertices:
        p, a, b = tri
        normal = np.cross(a - p, b - p)
        normal /= np.linalg.norm(normal)
        level = (tri[:, 2].mean() - low) / (high - low)
        prob = 0.25 + age * 0.51 + max(0, 0.49 - level)
        if rng.random() > prob:
            continue
        # Aligned with the cambium rather than round speckle. Each facet
        # of a quad has one upright side joining its first or last corner.
        if abs(p[2] - a[2]) < abs(a[2] - b[2]):
            p, a, b = a, b, p
        else:
            p, a, b = b, p, a
        size = rng.uniform(0.17, 0.42)
        along = rng.uniform(0.18, 0.61)
        wide = rng.uniform(0.027, 0.136)
        cross = rng.uniform(0.09, max(0.11, 0.79 - along))

        # Keep all coordinates in the original barycentric triangle.
        def point(i, j, d):
            u = along + size * i
            v = cross + wide * j
            return tuple(p + (a - p) * u + (b - p) * v + normal * d)

        mat = (
            "r32_lime"
            if rng.random() > 0.43 + 0.18 * age
            else ("r32_silt" if level < 0.38 or rng.random() < 0.66 else "r09_bark")
        )
        mid = point(0, 0, 0.0026)
        ring = []
        sides = rng.randint(6, 9)
        for j in range(sides):
            t = tau * (j + rng.uniform(-0.19, 0.19)) / sides
            u = size * cos(t) * rng.uniform(0.55, 1.03)
            v = wide * sin(t) * rng.uniform(0.61, 1.0)
            factor = min(
                1.0,
                (1.0 - along - cross - 0.012) / max(0.001, u + v),
                (along - 0.008) / max(0.001, -u),
                (cross - 0.008) / max(0.001, -v),
            )
            ring.append(point(factor * u / size, factor * v / wide, -0.00065))
        for j in range(sides):
            mb.add_triangle(mid, ring[j - 1], ring[j], mat, uv_scale_m=0.38)


def _roots(mb, rng, origin, grille):
    """A few partly exposed, crooked lateral roots branching off the flare."""
    u = rng.uniform
    for k in range(rng.randint(3, 5)):
        a = k * 2.39996 + u(-0.44, 0.44)
        radius = u(0.397, 0.469 if grille else 0.538)
        turn = rng.choice((-1, 1)) * u(0.19, 0.49)
        width = u(0.017, 0.035)
        p = _shift(origin, a, 0.066, u(0.048, 0.092))
        q = _shift(origin, a + turn * 0.16, 0.245, u(0.004, 0.019))
        v = _shift(origin, a + turn * 0.59, radius * 0.796, u(-0.008, 0.006))
        w = _shift(origin, a + turn * 0.41, radius, -0.010)
        _wood(mb, [p, q, v, w], [width * 1.7, width, width * 0.65, 0.004], 6, rng.random())
        if k % 2:
            tip = _shift(v, a + turn * 2.94, u(0.044, 0.103), -0.018)
            _wood(mb, [v, tip], [width * 0.61, 0.004], 5, rng.random())


def _leaf(mb, rng, base, az, length):
    """Fold a curled leaflet around a raised rib. The blunt end meets the bed."""
    mat = rng.choice(("r32_leaf", "r32_leaf", "r21_husk", "r21_sienna", "r21_copper"))
    w = rng.uniform(0.169, 0.283) * length
    mid = _shift(base, az, 0.49 * length, 0.005)
    tip = _shift(base, az, length, rng.uniform(0.004, 0.018))
    for side in (-1, 1):
        edge = _shift(mid, az + pi * 0.5, w * side, rng.uniform(0.002, 0.011))
        heel = _shift(edge, az, -length * 0.262, -0.004)
        toe = _shift(edge, az, length * 0.205, rng.uniform(-0.004, 0.006))
        mb.add_quad(base, mid, edge, heel, mat, flip=side < 0)
        mb.add_quad(mid, tip, toe, edge, mat, flip=side < 0)


def _litter(mb, rng, pt, yaw, grille, amount):
    # Small windrows, mostly against one wall. Restrict the tips of stems to
    # the existing margin. In particular leave the nearby tactile way alone.
    u = rng.uniform
    sign = rng.choice((-1, 1))
    for i in range(amount):
        if grille:
            a = sign * 1.77 + rng.choice((0.0, 0.91, -0.79)) + u(-0.27, 0.27)
            x, y = 0.443 * cos(a), 0.443 * sin(a)
        else:
            x, y = u(-0.445, 0.464), sign * u(0.433, 0.487)
        for j in range(rng.randint(4, 10)):
            dx, dy = u(-0.048, 0.048), u(-0.038, 0.038)
            if grille and hypot(x + dx, y + dy) > 0.439:
                dx, dy = -dx * 0.63, -dy * 0.63
            base = pt(x + dx, y + dy, 0.1685)
            _leaf(mb, rng, base, yaw + u(-1.46, 1.99), u(0.043, 0.082))
        if i % 2 == 0:
            a = pt(x - 0.083, y - 0.023, 0.168)
            b = pt(x + 0.018, y + 0.017, 0.177)
            tip = pt(x + 0.103, y + 0.006, 0.168)
            _wood(mb, [a, b, tip], [0.006, 0.0045, 0.002], 4, rng.random())
            _wood(mb, [b, pt(x + 0.086, y + 0.057, 0.168)], [0.004, 0.002], 3, rng.random())
    if grille:
        # R26 grille: first ring top .186, outside ribs .183 and the four
        # bolt seats .193. Rest only on the inner ring, away from the bolts.
        for j in range(rng.randint(4, 10)):
            t = sign * 1.65 + u(-1.11, 1.23)
            pos = pt(0.527 * cos(t), 0.527 * sin(t), 0.1847)
            _leaf(mb, rng, pos, yaw + t + u(-0.97, 1.17), u(0.043, 0.065))


def _base(mb, old, xy, bearing, grille):
    rng = Random(_stable_seed(f"winter soil:{xy}"))
    yaw = radians(90.0 - bearing)
    c, s = cos(yaw), sin(yaw)

    def pt(x, y, z):
        return (xy[0] + x * c - y * s, xy[1] + x * s + y * c, z)

    age = rng.uniform(0.05, 1.0)
    _weather(mb, old, rng, age)
    # The R10 bed top is .167. A few millimetres of uneven settled silt join
    # the square granite lip and darken the real openings in the R26 grille.
    earth = "r32_damp" if grille else rng.choice((_EARTH, _EARTH, "r32_dry", "r32_damp"))
    h = rng.uniform(0.1703, 0.1715)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    start = rng.randrange(4)
    uv = [(x * 0.491 + 0.5, y * 0.491 + 0.5) for x, y in corners]
    mb.add_quad(
        *(pt(x * _EDGE, y * _EDGE, h + rng.uniform(-0.0007, 0.0007)) for x, y in corners),
        earth,
        uvs=uv[start:] + uv[:start],
    )
    _roots(mb, rng, (*xy, h), grille)
    count = rng.randint(2, 4) if bearing == HD_BRG else rng.randint(3, 7)
    _litter(mb, rng, pt, yaw, grille, count)


def finish_roots(scene, folder):
    """Attach once after R29. All added geometry uses the source ENU frame."""
    refs = {item["id"] for item in scene["custom_meshes"]}
    if _ID in refs or "R29_WinterShoots" not in refs:
        return
    folder = Path(folder)
    grilles = {_point(s, 16.25) for s in (34.0, 48.0)} if "R26_StreetKit" in refs else set()
    mb = MeshBuilder(_ID)
    for old, xy, bearing, *_ in _selected():
        _base(mb, old, xy, bearing, xy in grilles)
    _earth_maps(scene, folder)
    if missing := set(mb.materials_used) - scene["materials"].keys():
        raise ValueError(f"Missing winter tree materials: {sorted(missing)}")
    rel = "meshes/" + _ID + ".obj"
    mb.export_obj(folder / rel)
    scene["custom_meshes"].append(
        dict(id=_ID, category="vegetation", obj_path=rel, materials=mb.materials_used, source="generated")
    )
    src = next(item for item in scene["vegetation"] if item.get("mesh_id") == "R29_WinterShoots")
    scene["vegetation"].append(dict(src, id=_ID, mesh_id=_ID, tags=["winter_earth"]))
    for key in ("r32_meshes", "r09_import_normals"):
        scene.setdefault(key, []).append(_ID)
