"""Four dark winter conifers between the glass lift and the mall.

Reuse R41's branch attachment points and R44's foliage cells. Crown density,
colour and tips are visual estimates from the winter views. No photo assets.
"""

from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r27_grove as grove
from . import a1_r41_needles as pine
from .a1_r06_greenery import _point
from .a1_r34_bark import _combine


_FAN = "r54_winter_cypress"
_POCKET = "R44_R27_Foliage_1_02_Leaf_04"
# Width of lower and upper shoots, terminal leader reach, winter bronzing.
_FORM = {
    100: (1.12, 1.11, 1.105, 0.16),
    101: (1.21, 0.965, 0.48, 0.11),
    105: (1.06, 1.26, 1.68, 0.25),
    200: (1.14, 1.09, 0.67, 0.06),
}


def _tile(index):
    """An irregular bunch of flattened sprays, with a darker protected core."""
    rng = Random(54311 + index)
    u = rng.uniform
    rgb = (
        (40, 55, 43),
        (47, 58, 42),
        (53, 72, 52),
        (58, 73, 53),
        (65, 82, 62),
        (69, 85, 61),
        (78, 87, 60),
        (87, 86, 57),
    )[index]
    im = Image.new("RGBA", (512, 512), rgb + (0,))
    pen = ImageDraw.Draw(im)

    def tint(light, bronze=0.0):
        return tuple(round(c * light + b * bronze) for c, b in zip(rgb, (16.0, 5.0, -5.0))) + (255,)

    def step(p, a, d):
        return p[0] + d * sin(a), p[1] - d * cos(a)

    def scales(p, a, d, lum):
        tip = step(p, a, d)
        pen.line((p, tip), fill=tint(lum * 0.72, 0.6), width=5)
        twist = u(-0.25, 0.29)
        for i in range(12):
            t = i / 12.0
            q = step(p, a, d * t)
            side = (-1) ** i
            theta = a + side * u(0.41, 1.04) * (1.0 - 0.45 * t) + twist
            span = d * u(0.32, 0.7) * (1.0 - 0.54 * t)
            end = step(q, theta, span)
            shade = lum * u(0.73, 1.32) * (0.84 + 0.29 * t)
            pen.line((q, end), fill=tint(shade, u(-0.34, 0.54)), width=rng.randint(4, 8))
            for sign in (-1, 1):
                b = step(q, theta, span * u(0.3, 0.75))
                pen.line(
                    (b, step(b, theta + sign * u(0.35, 0.74), span * u(0.3, 0.58))),
                    fill=tint(shade * u(0.88, 1.16)),
                    width=rng.randint(2, 5),
                )
        pen.line((tip, step(tip, a + twist, d * 0.23)), fill=tint(lum * 1.18), width=3)

    # Each folded card meets its parent at the centre of the lowest texel
    # of an 8px mip. Keep this junction opaque even at a distance.
    foot = (256.0, 480.0)
    for tier in (-1, 1, 0):
        a = tier * u(0.37, 0.65) + u(-0.108, 0.108)
        p = foot
        n = 8 if tier else 11
        span = u(284.0, 358.0) if tier else u(378.0, 420.0)
        for j in range(n):
            t = j / n
            b = step(p, a, span / n)
            lum = (0.68 + 0.42 * t) * u(0.89, 1.19)
            pen.line((p, b), fill=tint(lum * 0.61, 0.74), width=9 if j < 3 else 5)
            for side in (-1, 1):
                if j > 1 and rng.random() < 0.12:
                    continue
                angle = a + side * u(0.59, 1.38)
                d = u(58, 116) * (1.0 - 0.45 * t * t)
                if tier == side:
                    d *= 0.74
                q = p
                for k in range(4):
                    c = step(q, angle, d * 0.25)
                    pen.line((q, c), fill=tint(lum * 0.75), width=5)
                    scales(c, angle + (-1) ** k * u(0.21, 0.88), u(28.0, 56.0) * (1.0 - 0.26 * t), lum)
                    q = c
                    angle = 0.83 * angle + u(-0.19, 0.19)
            p = b
            a = 0.85 * a + u(-0.22, 0.22)
        scales(p, a, u(48, 65), 1.16)
    for i in range(9):
        scales(foot, (i - 4) * 0.46, u(24.0, 59.0), u(0.48, 0.76))
    pen.rectangle((0, 0, 511, 511), outline=rgb + (0,), width=6)
    return im


def _atlas(scene, root):
    sheet = Image.new("RGBA", (1024, 512))
    for i in range(8):
        tile = _tile(i)
        # Filter straight channels individually, preserving the edge colour
        # around the mask for the progressively smaller street views.
        image = Image.merge("RGBA", [c.resize((256, 256), Image.Resampling.BOX) for c in tile.split()])
        sheet.paste(image, (i % 4 * 256, i // 4 * 256))
    rel = "textures/" + _FAN + ".png"
    sheet.save(root / rel, compress_level=2)
    scene["textures"].append(dict(id=_FAN, path=rel, source="generated", srgb=True))
    mats = scene["materials"]
    mats[_FAN] = dict(
        mats[pine._NEEDLES],
        texture_id=_FAN,
        roughness=0.893,
        specular=0.124,
        texture_tint_linear=[0.883, 0.907, 0.894],
    )


def _sprays(mb, key, s, r, z, h, radius):
    """Reshape sprays about the actual fork, keeping the wood and stem fixed."""
    rng = Random(54741 + key)
    broad, narrow, tip, bronze = _FORM[key]
    u = rng.uniform
    centre = np.array([*_point(s, r), z])
    xyz = np.asarray(mb._verts).reshape(-1, 12, 3)
    # The middle fold of R41 runs from corner 5 to corner 2. Each tuft
    # attaches partway along this fold, not at the end of the quad.
    knot = xyz[:, 5] * (1.0 - pine._ATTACH) + xyz[:, 2] * pine._ATTACH
    # The highest four clusters sit on the last trunk segment. New tips
    # share precisely those junctions and make a broken, rounded point.
    phase = u(0.0, tau)
    layers = 10 if key == 101 else 6
    for k, root in enumerate(knot[-16::4]):
        for j in range(layers):
            a = phase + j * 2.39996 + k * 1.85
            pitch = 0.66 + 0.277 * k + u(-0.113, 0.183)
            size = tip * (0.865 + 0.035 * k) * u(0.87, 1.083)
            # This taller tree already has an open leader above the
            # shoulders. Tie its higher horizontal sprays back to that leader.
            if key == 101:
                pitch += (-1.323, -1.142, -1.670, -1.185)[k]
                size *= (2.83, 2.021, 1.403, 1.27)[k]
            pine._sprig(mb, rng, root, a, pitch, size, 2, (-1) ** j)
    xyz = np.asarray(mb._verts).reshape(-1, 12, 3)
    knot = xyz[:, 5] * (1.0 - pine._ATTACH) + xyz[:, 2] * pine._ATTACH
    local = knot - centre
    t = np.clip(local[:, 2] / h, 0.0, 1.0)
    reach = np.linalg.norm(local[:, :2], axis=1)
    gain = broad + (narrow - broad) * t**1.67
    length = np.array([u(0.958, 1.089) for _ in t]) * gain
    length = np.where(t < 0.252, 1.0 + 0.27 * (length - 1.0), length)
    # Keep a low dense skirt and taper the outer forks above the shoulder.
    step = np.clip((t - 0.63) / 0.26, 0.0, 1.0)
    taper = step**2 * (3.0 - 2.0 * step)
    length *= 1.0 - taper * (0.628 if key == 101 else 0.196)
    length *= np.clip(1.159 - 0.257 * (reach / radius) ** 4, 0.573, 1.182)
    if key == 105:
        length *= np.clip(0.451 + 1.91 * t, 0.641, 1.0)
    length[-4 * layers :] = 1.0
    delta = xyz - knot[:, None, :]
    # Lift the sprays on the shoulder of each tree. Preserve the attachment
    # exactly by shearing only the portion away from the supporting fork.
    along = delta[:, 2] - delta[:, 5]
    shear = 0.186 + 0.106 * np.sin(t * 6.0 + key)
    if key == 105:
        # The lowest lateral droops over the bed. Turn the terminal
        # sprays upwards without moving the low woody elbow.
        shear += 0.746 * np.clip((0.329 - t) * 11.0, 0.0, 1.0)
    shear[-4 * layers :] = 0.0
    up = (delta * along[:, None, :]).sum(2) / (along * along).sum(1)[:, None]
    delta[:, :, 2] += up * shear[:, None] * np.linalg.norm(along, axis=1)[:, None]
    # Cone fitting scales each complete spray around the attached stem.
    # Keep the four original apexes uneven and trim lateral overgrowth.
    delta *= length[:, None, None]
    upper = {100: 5.49, 101: 5.936, 105: 5.262, 200: 5.545}[key]
    horiz = np.linalg.norm(xyz.mean(1)[:, :2] - centre[:2], axis=1)
    gain = (upper - knot[:, 2] - 0.881 * (horiz / radius) ** 2) / np.maximum(
        0.001, delta[:, :, 2].max(1)
    )
    delta *= np.clip(gain, 0.239, 1.0)[:, None, None]
    xyz = knot[:, None, :] + delta
    mb._verts = list(map(tuple, xyz.reshape(-1, 3).tolist()))

    # Use the darker plates on inward facing and sheltered sprays. Several
    # isolated copper shoots survive mostly on the outer shoulder.
    uv = np.asarray(mb._uvs).reshape(-1, 12, 2)
    for i, f in enumerate(t):
        exposure = 0.58 * reach[i] / radius + 0.42 * f + u(-0.28, 0.3)
        pair = 0 if exposure < 0.32 else 2 if exposure < 0.67 else 4
        if exposure > 0.54 and rng.random() < bronze:
            pair = 6
        slot = pair + rng.randrange(2)
        uv[i] += np.array([(slot % 4) * 0.25, (1 - slot // 4) * 0.5]) - uv[i].min(0)
    mb._uvs = list(map(tuple, uv.reshape(-1, 2).tolist()))

    # Soften the harsh white facets in backlight. Vary the outward normal
    # across the whole crown while retaining the two sides of the fold.
    normal = np.asarray(mb._normals).reshape(-1, 4, 3)
    radial = xyz.mean(1) - centre
    radial[:, 2] = radius * (0.17 + 0.64 * t**3)
    radial /= np.linalg.norm(radial, axis=1, keepdims=True)
    normal = 0.39 * normal + 0.61 * radial[:, None, :]
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    mb._normals = list(map(tuple, normal.reshape(-1, 3).tolist()))
    mb._faces_by_mat[_FAN] = mb._faces_by_mat.pop(pine._NEEDLES)


def finish_clump(scene, folder):
    if scene.get("r54_clump") or not scene.get("r44_shadow") or not scene.get("r41_needles"):
        return
    root = Path(folder)
    specs = {spec["id"]: spec for spec in scene["custom_meshes"]}
    changed = scene.setdefault("r54_meshes", [])
    before = after = 0
    for key, s, r, z, h, radius, habit, code in pine._TREES:
        name = _POCKET if key == 200 else "R27_Foliage_" + code
        spec = specs[name]
        fields, _, groups = grove._read(root / spec["obj_path"])
        leaves = MeshBuilder()
        pine._tree(MeshBuilder(), leaves, key, s, r, z, h, radius, habit)
        n = leaves.triangle_count
        # R41 appended this crown after its ground plants. R44 partitions
        # without reordering. Match all original corners before replacing.
        old = groups[pine._NEEDLES]
        source = np.array([fields[0][i] for i in old[-n:, :, 0].ravel()])
        match = np.array(["v %.3f %.3f %.3f" % (100 * x, 100 * y, 100 * w) for x, y, w in leaves._verts])
        if not np.array_equal(source, match):
            raise ValueError("Unexpected bridge planting: " + name)
        if len(old) > n:
            groups[pine._NEEDLES] = old[:-n]
        else:
            del groups[pine._NEEDLES]
        _sprays(leaves, key, s, r, z, h, radius)
        _combine(leaves, fields, groups)
        before += n
        after += leaves.triangle_count
        path = f"meshes/{name}_r54_clump.obj"
        grove._write(root / path, name, fields, groups)
        spec.update(obj_path=path, materials=list(groups))
        if name not in changed:
            changed.append(name)
    _atlas(scene, root)
    scene["r54_clump"] = dict(
        crowns=len(pine._TREES), masked=after, triangle_delta=after - before, measured=False
    )
    cam = next(c for c in scene["cameras"] if c["id"] == "LiftReturn")
    scene["cameras"].append(
        dict(
            cam,
            id="EvergreenGroup",
            hfov_deg=56.4,
            pitch_deg=2.76,
            description="Evergreen crowns between the cycle fence and the south lift",
        )
    )
