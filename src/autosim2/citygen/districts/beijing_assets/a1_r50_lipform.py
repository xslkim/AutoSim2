"""Adjust lip contact, lower cheek volume and skin response for the two
unmasked walkers. Millimetres in each head's forward/lateral/vertical basis.
The optical pivots, blink meshes and contacts with clothing stay fixed.
"""

from collections import Counter
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from ...mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST
from .a1_r44_expression import _contact


def _sculpt(x, y, z, female):
    d = abs(y)
    signed = np.tanh(y / 5.0)
    mid = _contact(y, female)
    h = z - mid
    field = (
        _ramp(x, 81.0, 98.0)
        * _ramp(d, 50.0, 36.0)
        * _ramp(z, 31.0, 48.0)
        * _ramp(z, 104.0, 91.0)
    )
    # Flatten the raised corners of the original expression. Keep the
    # upper and lower margins coupled; neither lip crosses the other.
    crest = np.exp(-(((d - 5.45) / 3.4) ** 2))
    notch = np.exp(-((d / 3.3) ** 2))
    mouth = np.exp(-((d / 21.6) ** 6))
    corner = np.exp(-(((d - 20.55) / 5.0) ** 2))
    compress = np.exp(-((h / 8.45) ** 2))
    lift = np.exp(-(((d - 28.5) / 8.0) ** 2) - ((h - 3.25) / 10.5) ** 2)
    left = 0.29 if female else -0.38
    fold = (1.42 if female else 1.83) * corner + (0.46 if female else 0.7) * np.exp(
        -(((d - 16.0) / 5.8) ** 2)
    )
    dz = compress * (
        (0.43 * crest - 0.49 * notch) * mouth - fold + signed * left * corner
    )
    dz += 0.35 * lift * left * signed
    dz += 0.21 * np.tanh(h / 2.0) * np.exp(-((h / 6.0) ** 2)) * mouth
    dx = mouth * (
        (0.52 * crest - 0.46 * notch - 0.72) * np.exp(-(((h - 4.3) / 3.0) ** 2))
        + 0.59 * np.exp(-(((h + 3.8) / 2.7) ** 2))
        - 0.58 * np.exp(-((h / 1.29) ** 2))
    )
    dx += 0.47 * corner * np.exp(-((h / 3.0) ** 2)) + 0.73 * lift
    # The labiomental crease transitions into the chin pad rather
    # than continuing all the way to the outer corners.
    dx += 1.04 * np.exp(-((d / 13.0) ** 2) - ((h + 13.6) / 3.7) ** 2)
    dx += (0.44 if female else 1.20) * np.exp(
        -((d / 12.8) ** 2) - ((h + 21.0) / 8.0) ** 2
    )
    dy = signed * (0.53 * corner * compress + 0.39 * lift)
    return np.stack((dx, dy, dz), axis=1) * field[:, None]


def _edit(mb, slot, female):
    v, t, n = (np.asarray(mb._faces_by_mat[slot]) - 1).transpose(2, 0, 1)
    if not np.array_equal(v[::2, [0, 2]], v[1::2, :2]):
        raise ValueError("Lost face chart quads")
    quad = np.column_stack((v[::2], v[1::2, 2]))
    xyz = np.asarray(mb._verts) * 1000.0
    uv = np.asarray(mb._uvs)
    lining = (uv[t, 1].min(axis=1) > 0.96) & (xyz[v, 2].max(axis=1) < 95.0)
    if lining.sum() != 24:
        raise ValueError("Missing mouth lining")
    ids = np.setdiff1d(v.ravel(), v[lining].ravel())
    change = _sculpt(*xyz[ids].T, female)
    old = xyz.copy()
    xyz[ids] += change
    touched = np.zeros(len(xyz), dtype=bool)
    touched[ids] = np.linalg.norm(change, axis=1) > 0.0001
    moved = touched[v].any(axis=1)

    def triangles(positions):
        a, b, c = positions[v[moved]].transpose(1, 0, 2)
        return np.cross(b - a, c - a)

    before, after = triangles(old), triangles(xyz)
    turn = np.sum(_unit(before) * _unit(after), axis=1)
    if turn.min() < 0.62:
        raise ValueError(f"Lip fold {turn.min()}")
    # Preserve the authored smooth normals outside the changed region.
    smooth = np.asarray(mb._normals)
    normal_index = np.zeros(len(xyz), dtype=int)
    normal_index[v] = n
    neighbours = np.unique(quad[touched[quad].any(axis=1)])
    a, b, c, d = xyz[quad].transpose(1, 0, 2)
    area = np.cross(c - a, d - b)
    normals = np.zeros_like(xyz)
    for col in range(4):
        np.add.at(normals, quad[:, col], area)
    smooth[normal_index[neighbours]] = _unit(normals[neighbours])
    mb._verts[:] = map(tuple, (xyz * 0.001).tolist())
    mb._normals[:] = map(tuple, smooth.tolist())
    return dict(
        changed=int(touched.sum()),
        min_normal_dot=round(float(turn.min()), 5),
        max_travel_mm=round(float(np.linalg.norm(change, axis=1).max()), 3),
    )


def _finish(paths, female):
    # Frontal section of the existing 2048 x 1024 head atlas. The vertical
    # chart near the lip margin is wider than the actual contact gap.
    box = (692, 455, 1356, 889)
    w, h = box[2] - box[0], box[3] - box[1]
    y = (np.arange(w, dtype="f")[None, :] + 0.5 - w * 0.5) * (384.0 / 2048.0)
    z = 265.0 - (np.arange(h, dtype="f")[:, None] + box[1]) * (272.0 / 1023.0)
    d = abs(y)
    t = z - (76.2 if female else 68.9)
    rng = np.random.default_rng(50039 + int(female))

    def noise(u, v):
        im = Image.fromarray(rng.standard_normal((v, u), dtype="f"))
        return np.asarray(im.resize((w, h), Image.Resampling.BICUBIC))

    a = noise(30, 18)
    b = noise(106, 57)
    fine = noise(429, 317)
    # The vermilion is higher at its two peaks, thinner at the edges.
    line = (
        (0.35 if female else -0.41)
        + 0.34 * np.sin(y / 9.0)
        + 0.30 * np.exp(-(((d - 6.0) / 4.1) ** 2))
    )
    q = t - line
    span = _ramp(d, 23.1, 18.8)
    length = np.maximum(0.0, 1.0 - (d / 22.0) ** 2)
    bow = np.exp(-(((d - 5.4) / 3.2) ** 2)) - 0.45 * np.exp(-((d / 2.5) ** 2))
    top = length * (5.2 + 1.44 * bow) + 0.45
    low = length * 6.64 + 0.27
    wet = _ramp(q, -low - 1.35, -low + 0.85) * _ramp(q, top + 1.0, top - 0.87) * span
    crease = np.exp(-((q / 0.88) ** 2)) * span
    corner = np.exp(-(((d - 20.1) / 3.07) ** 2) - ((q + 0.37) / 2.26) ** 2)
    ridges = np.clip(noise(190, 15) + 0.16 * b + 0.17 * fine - 0.71, 0.0, 1.53) * wet
    mid = np.exp(-((d / 14.1) ** 4) - ((q + 3.25) / 2.08) ** 2)
    hollow = np.exp(-((d / 15.0) ** 2) - ((q + 14.0) / 3.45) ** 2)
    # Sparse follicles follow the chin and jaw. Keep the lip itself bare.
    chin = np.exp(-((d / 34.0) ** 4) - ((q + 21.0) / 15.0) ** 2)
    side = np.exp(
        -(((d - 33.0) / 11.4) ** 2) - ((q + 7.0 - 0.52 * (d - 32.0)) / 19.0) ** 2
    )
    shadow = np.exp(-(((d - 9.0) / 9.0) ** 4) - ((q - 8.4) / 3.77) ** 2)
    beard = (
        (1.0 - wet)
        * np.clip(0.76 * chin + 0.86 * side + 0.74 * shadow, 0.0, 1.0)
        * (not female)
    )
    shafts = beard * np.clip(2.8 * (fine + 0.22 * b + 0.13 * a - 1.54), 0.0, 1.0)
    fatigue = np.exp(-(((d - 27.0) / 14.0) ** 2) - ((z - 124.0) / 7.8) ** 2)
    opacity = _ramp(z, 32.0, 44.0) * _ramp(z, 137.0, 127.0) * _ramp(d, 55.0, 44.0)
    blend = opacity[..., None]
    relief = -0.17 * ridges + 0.05 * shafts - 0.045 * crease
    dy, dx = np.gradient(relief)
    for i, path in enumerate(paths):
        with Image.open(path) as src:
            if src.size != (2048, 1024):
                raise ValueError("Invalid face atlas")
            im = src.convert("RGB")
        tile = im.crop(box)
        raw = np.asarray(tile, dtype="f")
        soft = np.asarray(tile.filter(ImageFilter.GaussianBlur(2.3)), dtype="f")
        if i == 0:
            # Preserve freckles and existing complexion, no painted highlights.
            base = raw + 0.11 * (raw - soft) + (0.84 * b + 0.82 * fine)[..., None]
            pigment = np.array([174.0, 97.0, 90.0] if female else [152.0, 90.0, 81.0])
            dye = (
                pigment
                + (0.8 * a + 1.9 * b - 7.7 * ridges)[..., None]
                + 0.71 * (raw - soft)
            )
            out = base + (dye - base) * (0.61 * wet[..., None])
            out -= crease[..., None] * [16.0, 12.0, 11.0]
            out -= corner[..., None] * [5.0, 5.0, 4.0]
            out += hollow[..., None] * [7.0, 6.0, 5.0]
            out -= beard[..., None] * [6.0, 4.0, 3.0] + shafts[..., None] * [
                26.0,
                23.0,
                22.0,
            ]
            out -= fatigue[..., None] * [2.0, 3.0, 2.0]
        elif i == 1:
            v = (raw - 127.5) / 127.5
            v[:, :, 0] -= dx
            v[:, :, 1] += dy
            out = 127.5 + 127.5 * _unit(v.reshape(-1, 3)).reshape(v.shape)
        else:
            out = (
                raw
                + (
                    0.74 * b
                    + 6.0 * shafts
                    + 6.0 * beard
                    - 15.0 * wet
                    - 14.0 * mid
                    + 9.0 * ridges
                )[..., None]
            )
        im.paste(
            Image.fromarray(
                np.uint8(np.clip(raw + (out - raw) * blend + 0.5, 0.0, 255.0))
            ),
            box,
        )
        yield im


def finish_lipform(scene, folder):
    if scene.get("r50_lipform") or not scene.get("r49_commuters"):
        return
    root = Path(folder)
    actors = {a["id"]: a for a in scene["props"]}
    index = {f["id"]: f for f in scene["custom_meshes"]}
    paths = {u["id"]: root / u["path"] for u in scene["textures"]}
    log = {}
    for w in scene["r08_walkers"]:
        look = CAST.get(w["id"])
        if look not in ("North", "Companion"):
            continue
        actor = actors[w["id"] + "_head"]
        src = index[actor["mesh_id"]]
        if src["id"] != "R47_" + look + "_head":
            raise ValueError("Expected R47 facial contact")
        female = look == "Companion"
        slot = "r14_face_" + str(w["style"])
        mb = MeshBuilder("R50_" + look + "_head")
        _retain(mb, (root / src["obj_path"]).read_text("utf8"), Counter())
        log[look] = _edit(mb, slot, female)
        if mb.materials_used != src["materials"]:
            raise ValueError("Changed head sections")
        rel = f"meshes/{mb.name}.obj"
        mb.export_obj(root / rel)
        scene["custom_meshes"].append(dict(src, id=mb.name, obj_path=rel))
        scene["r09_import_normals"].append(mb.name)
        scene.setdefault("r50_meshes", []).append(mb.name)
        mat = dict(scene["materials"][actor["material_overrides"][slot]])
        key = "r50_" + look.lower() + "_skin"
        fields = ("texture_id", "normal_texture_id", "roughness_texture_id")
        for field, suffix, im in zip(
            fields,
            ("base", "normal", "rough"),
            _finish([paths[mat[k]] for k in fields], female),
        ):
            tid = key + "_" + suffix
            rel = f"textures/{tid}.png"
            im.save(root / rel, compress_level=2)
            scene["textures"].append(
                dict(id=tid, path=rel, source="generated", srgb=suffix == "base")
            )
            mat[field] = tid
        scene["materials"][key] = mat
        actor["material_overrides"][slot] = key
        actor["mesh_id"] = mb.name
        if not female:
            north = actor
    if len(log) != 2:
        raise ValueError("Expected two visible faces")
    ref = next(c for c in scene["cameras"] if c["id"] == "NoseStudy")
    e, n, z = north["position_en_m"]
    b = radians(north["bearing_deg"])
    a = radians(north["bearing_deg"] + 12.0)
    scene["cameras"].append(
        dict(
            ref,
            id="LipContact",
            position_en_m=[
                e + 0.09 * sin(b) + 1.195 * sin(a),
                n + 0.09 * cos(b) + 1.195 * cos(a),
                0.0,
            ],
            height_above_surface_m=z + 0.135,
            bearing_deg=(north["bearing_deg"] + 192.0) % 360.0,
            pitch_deg=-1.68,
            hfov_deg=19.46,
            description="Near frontal three-quarter lip and jaw angle",
        )
    )
    scene["r50_lipform"] = log
