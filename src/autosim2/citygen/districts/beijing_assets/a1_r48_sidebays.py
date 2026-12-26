"""Register the Hongda kerb and the station in one view.

The facade and the curb were initially fitted from different origins. Keep
both historic cameras; make the ground layout follow the station-side view.
Distances from the S10 alignment are estimates, in the R42 road frame.
"""

from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from ...mesh_builder import MeshBuilder
from . import a1_r10_hongda as hd
from . import a1_r42_sidewalk as walk
from .a1_r06_surfaces import _field
from .a1_r13_mall import _retain
from .a1_r25_verge import _surface

_PITS = (67.25, 82.37, 97.5, 112.0)
_BAYS = (
    tuple((lo + 1.03, hi - 1.03) for lo, hi in zip(_PITS[:2], _PITS[1:3]))
    + walk._BAYS[2:]
)
_INLET = 77.58
_TILE = "r48_masonry"
_ORIGIN = 65.5
_LENGTH = 49.0


def _move_planting(root, spec):
    # R21 retained the old OBJ vertex table. Move only indices actually
    # referenced by the pit courses; the old unreferenced trees remain inert.
    data = (root / spec["obj_path"]).read_bytes().replace(b"\r\n", b"\n")
    head, sep, tail = data.partition(b"\nvt ")
    header, _, positions = head.partition(b"\nv ")
    xyz = np.fromstring(positions.replace(b"\nv ", b" "), sep=" ").reshape(-1, 3) * 0.01
    lines = positions.splitlines()
    if not sep or len(lines) != len(xyz):
        raise ValueError("Expected vertex table before chart")
    retained = spec["id"] == "beijing_trees"
    masks = []
    for i in (0, 1):
        old = hd.street_edge(hd.PITS[i], 1.0, 1.42)
        new = hd.street_edge(_PITS[i], 1.0, 1.42)
        masks.append(
            (
                np.linalg.norm(xyz[:, :2] - old, axis=1) < (1.01 if retained else 4.48),
                np.subtract(new, old),
                set(),
            )
        )
    for part in tail.split(b"\nusemtl ")[1:]:
        slot, _, source = part.partition(b"\n")
        if retained and slot not in (b"r10_soil", b"curb_granite"):
            continue
        faces = (
            np.fromstring(
                source.replace(b"f ", b"").replace(b"/", b" "), sep=" ", dtype=np.int64
            ).reshape(-1, 3, 3)[:, :, 0]
            - 1
        )
        for mask, _, ids in masks:
            near = mask[faces]
            if np.any(near.any(1) != near.all(1)):
                raise ValueError("Crossed a crown or planter face")
            ids.update(np.unique(faces[near.all(1)]).tolist())
    for mask, shift, ids in masks:
        if not ids or not retained and len(ids) < 3000:
            raise ValueError("Incomplete planting assembly")
        for idx in sorted(ids):
            x, y = 100.0 * (xyz[idx, :2] + shift)
            z = xyz[idx, 2] * 100.0
            lines[idx] = (b"v " if idx else b"") + b"%.3f %.3f %.3f" % (x, y, z)
    if masks[0][2] & masks[1][2]:
        raise ValueError("Shared planted vertex")
    rel = "meshes/R48_" + spec["id"] + ".obj"
    (root / rel).write_bytes(header + b"\nv " + b"\n".join(lines) + sep + tail)
    spec["obj_path"] = rel
    return [len(k) for _, _, k in masks]


def _locking(bays):
    for lo, hi in bays:
        for i in range(1, int((hi - lo) / 0.85)):
            yield lo + 0.85 * i, i


def _street_fittings(root, spec):
    old = MeshBuilder()
    for t in hd.PITS[:2]:
        walk._pit(old, t)
    for t, j in _locking(walk._BAYS[:2]):
        walk._lock(old, t, j)
    walk._bollard(old, 92)
    walk._inlet(old)
    cuts = walk._remove(old, lambda key, faces: [True] * len(faces), old.materials_used)
    mb = MeshBuilder(spec["id"])
    _retain(mb, (root / spec["obj_path"]).read_text("utf8"), cuts)
    if any(cuts.values()):
        raise ValueError(f"Missing R42 street fittings: {sum(cuts.values())}")
    for t in _PITS[:2]:
        walk._pit(mb, t)
    for t, j in _locking(_BAYS[:2]):
        walk._lock(mb, t, j)
    first = len(mb._verts)
    walk._inlet(mb)
    delta = np.subtract(walk._xy(_INLET, -0.279), walk._xy(walk._DRAIN, -0.279))
    for i in range(first, len(mb._verts)):
        x, y, z = mb._verts[i]
        mb._verts[i] = (x + delta[0], y + delta[1], z)
    # The two flat anchors in front of the new white crossover now carry
    # posts. The tilted post sits beside the stencil, not at the old bay.
    for t, donor in ((86, 92), (88, 82), (92, 78)):
        if t != 92:
            mb.add_cylinder(
                *walk._xy(t, 4.08),
                0.172,
                0.144,
                0.139,
                0.061,
                "metal_dark",
                segments=12,
            )
        first = len(mb._verts)
        walk._bollard(mb, donor)
        delta = np.subtract(walk._xy(t, 4.08), walk._xy(donor, 4.08))
        for i in range(first, len(mb._verts)):
            x, y, z = mb._verts[i]
            mb._verts[i] = (x + delta[0], y + delta[1], z)
    if set(mb.materials_used) != set(spec["materials"]):
        raise ValueError("Unexpected new curb slot")
    path = "meshes/R48_Hongda.obj"
    mb.export_obj(root / path)
    spec.update(obj_path=path, materials=mb.materials_used)


def _road(root, spec):
    mb = MeshBuilder(spec["id"])
    _retain(mb, (root / spec["obj_path"]).read_text("utf8"), Counter())
    # Extend the same continuous UV domain over two extra slabs, retaining
    # all other asphalt, kerb, ramp and lane marking faces exactly.
    td = walk._td(mb._verts)
    group = mb._faces_by_mat["r15_walk_brick"]
    center = td[np.asarray(group)[:, :, 0] - 1].mean(1)
    mask = (
        (center[:, 0] > 66.0)
        & (center[:, 0] < 72.0)
        & (center[:, 1] > 0.0)
        & (center[:, 1] < 4.53)
    )
    if mask.sum() != 4:
        raise ValueError("Missing sidewalk approach")
    extra = [f for a, f in zip(mask, group) if a]
    mb._faces_by_mat["r15_walk_brick"] = [f for a, f in zip(mask, group) if not a]
    faces = mb._faces_by_mat[walk._TILE]
    if len(faces) != 28:
        raise ValueError("Unexpected R42 pavement extent")
    chart = []
    for f in extra + faces:
        face = []
        for v, _, n in f:
            t, d = td[v - 1]
            mb._uvs.append(((t - _ORIGIN) / _LENGTH, 1.0 - (d + 0.05) / 5.0))
            face.append((v, len(mb._uvs), n))
        chart.append(tuple(face))
    mb._faces_by_mat[walk._TILE] = chart
    rel = "meshes/R48_Hongda_markings.obj"
    mb.export_obj(root / rel)
    spec.update(obj_path=rel, materials=mb.materials_used)


def _paint(w, h):
    layer = Image.new("L", (w, h))
    pen = ImageDraw.Draw(layer)

    def xy(t, d):
        return (round((t - _ORIGIN) * w / _LENGTH), round((d + 0.05) * h / 5.0))

    for a, b in _BAYS:
        pen.line(
            [xy(a, 0.52), xy(b, 0.52), xy(b, 2.35), xy(a, 2.35), xy(a, 0.52)],
            243,
            7,
            joint="curve",
        )
    for t in (70.04, 86.28, 92.72, 100.34):
        for dx in (-0.34, 0.34):
            u, v = xy(t + dx, 1.62)
            pen.ellipse((u - 15, v - 17, u + 15, v + 17), outline=255, width=4)
        for path in (
            [
                (-0.34, 0.0),
                (-0.12, 0.215),
                (0.12, 0.0),
                (-0.34, 0.0),
                (-0.15, 0.215),
                (0.247, 0.215),
                (0.34, 0.0),
            ],
            [(-0.14, 0.183), (-0.192, 0.322), (-0.089, 0.322)],
            [(0.23, 0.186), (0.203, 0.336), (0.117, 0.336)],
            [(0.708, 0.325), (0.708, -0.21)],
            [(0.588, -0.068), (0.708, -0.21), (0.828, -0.068)],
        ):
            pen.line([xy(t - x, 1.62 + y) for x, y in path], 249, 4, joint="curve")
    return np.asarray(layer, dtype="f") / 255.0


def _paving(scene, root):
    # Single metric chart: repair patches, paint and lock scuffs move together.
    w, h = 4096, 512
    rng = np.random.default_rng(48159)
    t = _ORIGIN + (np.arange(w, dtype="f")[None, :] + 0.5) * (_LENGTH / w)
    d = -0.05 + (np.arange(h, dtype="f")[:, None] + 0.5) * (5.0 / h)
    speck = rng.standard_normal((h, w), dtype="f")
    small = _field(rng, w, h, 1230, 165)
    broad = _field(rng, w, h, 72, 8)
    bed = (d + 0.0012 * small) / 0.122
    run = (t + 0.0016 * small) / 0.242 + 0.5 * (np.floor(bed) % 2)
    tones = rng.normal(0, 5.4, (47, 211)).astype("f")
    brick = tones[np.floor(bed).astype(int) % 47, np.floor(run).astype(int) % 211]
    distance = np.minimum(
        0.122 * np.abs((bed + 0.5) % 1.0 - 0.5), 0.242 * np.abs((run + 0.5) % 1.0 - 0.5)
    )
    joints = np.clip(1.12 - 110 * distance + 0.125 * small, 0.0, 1.0)
    dirt = 0.82 * broad + 1.45 * np.exp(-np.maximum(d - 0.32, 0.0) * 5.0)
    for station in _PITS:
        edge = np.maximum(abs(t - station), abs(d - 1.42))
        dirt += 2.33 * np.exp(-(((edge - 0.61) / 0.165) ** 2))
    for station in range(76, 114, 2):
        y = 3.88 if station in (84, 90) else 4.08
        dirt += 2.67 * np.exp(-((t - station) ** 2 + (d - y) ** 2) / 0.04)
    for station, _ in _locking(_BAYS):
        j = round((station - _ORIGIN) * w / _LENGTH)
        sl = slice(j - 31, j + 32)
        dirt[:, sl] += 2.78 * np.exp(
            -(((t[:, sl] - station) / 0.143) ** 2) - ((d - 1.02) / 0.17) ** 2
        )
    for station in (69.76, 79.71, 85.55, 88.64, 98.82, 105.95):
        radius = np.hypot(t - station, d - 2.56)
        dirt += 0.85 * np.exp(-(((radius - 1.48) * 20.0) ** 2)) * (d < 2.59)
    chip = np.clip((small + 0.68 * speck + 0.17 * dirt - 1.42) * 1.94, 0.0, 1.0)
    paint = _paint(w, h) * np.clip(
        0.957 - 0.145 * dirt - 0.67 * joints - 0.75 * chip, 0.0, 1.0
    )
    shade = (
        118.0
        + brick
        + 4.8 * speck
        + 4.7 * small
        - 6.0 * dirt
        - 22.0 * joints
        - 4.5 * chip
    )
    rgb = shade[:, :, None] * np.array((1.0, 0.985, 0.97), dtype="f")
    rgb += paint[:, :, None] * np.array((103.0, 105.0, 99.0), dtype="f")
    relief = 0.035 * speck + 0.07 * small - 0.78 * joints - 0.092 * chip + 0.12 * paint
    _surface(
        scene,
        root,
        _TILE,
        rgb,
        relief,
        192.0 + 8 * small + 17 * joints - 51 * paint,
        0.38,
    )
    # Retain the original mesh section and material role, retire the three
    # unreferenced maps only if there is no other consumer.
    mat = scene["materials"][walk._TILE]
    new = scene["materials"].pop(_TILE)
    channels = ("texture_id", "normal_texture_id", "roughness_texture_id")
    old = {mat[k] for k in channels}
    mat.update({k: new[k] for k in channels}, detail_uv=[_LENGTH / 1.71, 5.0 / 1.71])
    used = {
        v.get(k)
        for v in scene["materials"].values()
        for k in (*channels, "detail_id", "detail_normal_id")
    }
    scene["textures"][:] = [f for f in scene["textures"] if f["id"] not in old - used]


def finish_sidebays(scene, folder):
    if scene.get("r48_sidebays") or not scene.get("r47_avenue"):
        return
    root = Path(folder)
    specs = {spec["id"]: spec for spec in scene["custom_meshes"]}
    moved = {}
    for key in ("R21_Avenue", "beijing_trees"):
        moved[key] = _move_planting(root, specs[key])
    _street_fittings(root, specs["R28_Hongda"])
    _road(root, specs["beijing_roads"])
    _paving(scene, root)
    changed = scene.setdefault("r48_meshes", [])
    for key in (*moved, "R28_Hongda", "beijing_roads"):
        if key not in changed:
            changed.append(key)
    survey = next(c for c in scene["cameras"] if c["id"] == "FlankFront")
    scene["cameras"].append(
        dict(
            survey,
            id="BayGround",
            pitch_deg=-6.617,
            description="Hongda canopy, shifted tree pit, vehicle alignment and split drain",
        )
    )
    scene["r48_sidebays"] = dict(
        moved=moved,
        station_t=_PITS[1],
        inlet_t=_INLET,
        locks=sum(1 for _ in _locking(_BAYS)),
        measured=False,
    )
