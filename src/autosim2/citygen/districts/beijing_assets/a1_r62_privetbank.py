"""Western median privet. S11 provides a winter colour and density reference.

The S05-08 street images resolve the rail, not individual shrubs on this
western run. The species and pruning remain estimates. All R60 planting
anchors, existing cards, granite, road surfaces and lamps stay in place.
"""

from math import cos, sin, tau, radians
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r60_hedgerow as old
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r27_grove import _read, _write
from .a1_r34_bark import _combine
from .a1_r59_canopy import _charts
from .roads_streetscape import RJ_BRG

_LEAF = "r62_privet_tips"
_TWIG = "R62_PrivetTwigs"
_NEAR = (9, 10, 11)


def _shoot(slot):
    """A tapered spray of small, paired leaves with dark older growth."""
    rng = Random(620954 + slot * 311)
    u = rng.uniform
    base = (
        (49, 66, 38),
        (55, 68, 39),
        (48, 63, 41),
        (54, 68, 44),
        (51, 66, 44),
        (57, 68, 42),
        (59, 67, 41),
    )[slot]
    im = Image.new("RGBA", (512, 512), base + (0,))
    ink = ImageDraw.Draw(im)

    def move(p, a, d):
        return p[0] + d * sin(a), p[1] - d * cos(a)

    def leaf(p, a, gain):
        length = u(12.0, 25.0)
        width = u(0.118, 0.227) * length
        roll = u(-0.232, 0.198)
        curl = u(-0.33, 0.33)
        warm = u(-0.26, 0.48) + (u(0.67, 1.24) if rng.random() < 0.062 else 0.0)
        tone = u(0.69, 1.23) * gain

        def color(v):
            return tuple(
                min(112, max(15, round(k * tone * v + warm * i))) for k, i in zip(base, (24, 3, -9))
            ) + (255,)

        def pt(t, w):
            return move(move(p, a, t * length), a + 1.571, width * (w + curl * t * t))

        for side in (-1, 1):
            rim = [pt(t, w * side) for t, w in ((0.17, 0.48), (0.44, 0.97), (0.68, 0.91), (0.88, 0.48))]
            ink.polygon([p, *rim, pt(1.0, 0.0)], color(1.0 + side * roll))
        if rng.random() < 0.45:
            ink.line((p, pt(0.71, 0.0)), fill=color(1.19), width=1)

    def twig(p, a, level):
        for j in range(rng.randint(5, 8)):
            a += u(-0.19, 0.164)
            q = move(p, a, u(8.0, 13.0))
            ink.line((p, q), (58, 50, 34, 255), width=2 if j < 3 else 1)
            for side in (-1, 1):
                leaf(q, a + side * u(0.51, 1.36), level * (0.74 + 0.052 * j))
            p = q
        leaf(p, a, level)

    # Offset each leader, then interleave branches of differing age.
    leaders = []
    for i in range(11):
        bias = (i - 5) / 5.0
        dx = bias * u(128.0, 166.0)
        dy = u(339.0, 399.0) - abs(bias) * u(21.0, 88.0)
        bend = u(-27.0, 32.0)
        path = []
        for j in range(11):
            t = j * 0.1
            q = (256.0 + dx * t + bend * sin(t * 3.14159) + u(-4.0, 4.0) * t, 503.0 - dy * t)
            if path:
                ink.line((path[-1], q), (65, 51, 35, 255), width=max(2, 6 - j // 2))
            path.append(q)
        leaders.append((path, bias))
    rng.shuffle(leaders)
    for i, (path, bias) in enumerate(leaders):
        for j in range(2, 11):
            side = (-1) ** (i + j)
            strength = 0.68 + 0.041 * j + u(-0.09, 0.066)
            twig(path[j], 0.26 * bias + side * u(0.59, 1.316), strength)
            if (i + j) % 3 == 0:
                twig(path[j], 0.26 * bias - side * u(0.43, 1.016), strength)
        twig(path[-1], 0.41 * bias, 1.087)
    ink.rectangle((0, 0, 511, 511), outline=base + (0,), width=6)
    return im


def _leaves(scene, root):
    atlas = Image.new("RGBA", (2048, 1024))
    for i in range(8):
        spray = _shoot(i) if i < 7 else old._fan(7)
        atlas.paste(spray, ((i % 4) * 512, (i // 4) * 512))
    rel = f"textures/{_LEAF}.png"
    (root / "textures").mkdir(parents=True, exist_ok=True)
    atlas.save(root / rel, compress_level=2)
    scene["textures"].append(dict(id=_LEAF, path=rel, source="generated", srgb=True))
    scene["materials"][_LEAF] = dict(
        scene["materials"][old._LEAF],
        texture_id=_LEAF,
        texture_tint_linear=[0.776, 0.812, 0.774],
        specular=0.061,
        roughness=0.927,
    )


def _vertices(fields):
    return np.asarray([line[2:].split() for line in fields[0]], dtype=float) * 0.01


def _forks(root, spec, expected):
    """Locate the four corners of each original 23 mm root ring.

    The four side quads give the corresponding points at the top of the
    stool. Their mean is the actual R60 fork, including its random lean.
    """
    fields, grid, faces = _read(root / spec["obj_path"])
    indices = faces["r09_bark"][:, :, 0]
    v = _vertices(fields)[indices]
    length = np.linalg.norm(v[:, 1] - v[:, 0], axis=1)
    basal = np.flatnonzero((abs(length - 0.023 * 2**0.5) < 0.00003) & (v[:, 0, 2] < 0.20))
    if len(basal) != expected * 4:
        raise ValueError("Unexpected R60 shrub bases")
    rings = basal.reshape(-1, 4)
    if not (np.diff(rings, axis=1) == 2).all():
        raise ValueError("Broken R60 basal rings")
    origin = grid[indices[rings, 0]].mean(1)
    tips = v[rings, 2].mean(1)
    return origin, tips


def _understory(wood, leaves, rng, p, t, r):
    """Additional low growth across gaps without adding or moving any root."""
    u = rng.uniform
    angle = radians(90.0 - RJ_BRG)
    near = -59.0 < t < -39.0
    for side in (-1, 1):
        yaw = angle + (tau * 0.5 if side < 0 else 0.0) + u(-0.34, 0.39)
        joint = _shift(p, yaw, u(0.053, 0.103), u(0.065, 0.122))
        _wood(wood, [p, joint], [0.008, 0.0043], 3, rng.random())
        top = 0.694 + 0.028 * sin(t * 0.717) + u(-0.024, 0.025)
        top -= 0.084 * max(0.0, 1.59 - min(abs(t - a) for a in old._LAMPS))
        span = (top - joint[2]) * u(1.07, 1.153)
        old._spray(
            leaves, rng, joint, yaw, span, u(0.139, 0.248), u(0.263, 0.37), rng.randrange(7), near
        )
        if near and side < 0:
            # A light, open twig with two tips projecting from the skirt.
            a = yaw + (0.72 if r < 0.0 else -0.72)
            elbow = _shift(joint, a, 0.079, 0.135)
            _wood(wood, [joint, elbow], [0.0041, 0.0032], 3, rng.random())
            for k in (-1, 1):
                end = _shift(elbow, a + k * 0.67, u(0.057, 0.129), u(0.09, 0.174))
                _terminal(wood, elbow, end, 0.0031)
    if near:
        lateral = angle + (1.57 if r < 0 else -1.57) + u(-0.53, 0.61)
        old._spray(
            leaves,
            rng,
            p,
            lateral,
            u(0.244, 0.345),
            u(0.17, 0.324),
            u(0.21, 0.35),
            rng.randrange(7),
            True,
        )

        # Short outward forks interrupt the edge-on contours of the tall
        # fans. Each pair has its own woody support and azimuth.
        detail = Random(round((t + 108.0) * 19074.0))
        joint = _shift(p, lateral, detail.uniform(0.119, 0.185), detail.uniform(0.062, 0.129))
        _wood(wood, [p, joint], [0.0062, 0.0037], 3, detail.random())
        for k in (-1, 1):
            yaw = lateral + k * detail.uniform(0.62, 1.09)
            old._spray(
                leaves,
                detail,
                joint,
                yaw,
                detail.uniform(0.136, 0.233),
                detail.uniform(0.098, 0.169),
                detail.uniform(0.164, 0.246),
                detail.randrange(7),
                True,
            )


def _parts(fields, tri, limit):
    """Partition whole folded sprays by their actual interval on the road."""
    if not limit:
        return [tri]
    label = _charts(fields, tri)
    a = radians(RJ_BRG)
    along = _vertices(fields)[:, :2] @ np.array([sin(a), cos(a)])
    spans = along[tri[:, :, 0]]
    n = int(label.max()) + 1
    low = np.full(n, np.inf)
    high = -low.copy()
    np.minimum.at(low, label, spans.min(1))
    np.maximum.at(high, label, spans.max(1))
    if (high - low > limit).any():
        raise ValueError("Spray wider than the R62 culling budget")

    # The leftmost remaining chart fixes the earliest feasible right edge.
    # Moving only intact charts across each cut preserves every attachment.
    def divide(width):
        cells = []
        left = np.ones(n, dtype=bool)
        while left.any():
            right = low[left].min() + width
            cell = left & (high <= right)
            cells.append(cell)
            left[cell] = False
        return cells

    # Tighten the cut width at constant batch count. This also avoids a
    # final sliver with only one twig as its own draw.
    result = divide(limit)
    for width in np.arange(limit - 0.01, (high - low).max(), -0.01):
        trial = divide(width)
        if len(trial) > len(result):
            break
        result = trial
    return [tri[cell[label]] for cell in result]


def _publish(scene, root, spec, fields, groups, index):
    mid = spec["id"]
    actor = next(a for a in scene["vegetation"] if a["mesh_id"] == mid)
    if not actor["cast_shadow"] or mid not in scene["r09_import_normals"]:
        raise ValueError("Unexpected R60 privet settings")
    source = groups[old._LEAF]
    cells = _parts(fields, source, 1.34 if index in _NEAR else None)
    names = []
    total = 0
    for j, tri in enumerate(cells):
        uid = f"R62_Privet_{index:02d}_{j:02d}" if j else mid
        path = f"meshes/{uid}_r62_bank.obj"
        total += _write(root / path, uid, fields, {_LEAF: tri})
        if j:
            scene["custom_meshes"].append(dict(spec, id=uid, obj_path=path, materials=[_LEAF]))
            scene["vegetation"].append(dict(actor, id=uid, mesh_id=uid, material=_LEAF))
            scene["r09_import_normals"].append(uid)
        else:
            spec.update(obj_path=path, materials=[_LEAF])
            actor["material"] = _LEAF
        names.append(uid)
        scene.setdefault("r62_meshes", []).append(uid)
    if total != len(source):
        raise ValueError("R62 leaf partition mismatch")
    return names


def finish_privetbank(scene, folder):
    if scene.get("r62_privetbank") or not scene.get("r60_hedgerow"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    prior = scene["r60_hedgerow"]
    ground, tips = _forks(root, specs["R60_WestBed"], prior["shrubs"])
    _leaves(scene, root)
    wood = MeshBuilder(_TWIG)
    extra = [MeshBuilder() for _ in range(old._N)]
    rng = Random(62163)
    for (t, r), p in zip(ground, tips):
        _understory(wood, extra[int((t - old._START) / old._WIDTH)], rng, p, t, r)
    batches = {}
    original = 0
    added = 0
    for i, patch in enumerate(extra):
        uid = f"R60_Privet_{i:02d}"
        src = specs[uid]
        fields, _, groups = _read(root / src["obj_path"])
        if set(groups) != {old._LEAF} or len(groups[old._LEAF]) != prior["patches"][uid]:
            raise ValueError("Unexpected R60 privet material or topology")
        original += len(groups[old._LEAF])
        added += patch.triangle_count
        _combine(patch, fields, groups)
        batches[uid] = _publish(scene, root, src, fields, groups, i)
    path = f"meshes/{_TWIG}.obj"
    wood.export_obj(root / path)
    scene["custom_meshes"].append(
        dict(id=_TWIG, obj_path=path, materials=wood.materials_used, category="prop", source="generated")
    )
    source = next(a for a in scene["props"] if a["mesh_id"] == "R60_WestBed")
    scene["props"].append(dict(source, id=_TWIG, mesh_id=_TWIG, material="r09_bark"))
    scene["nanite_meshes"].append(_TWIG)
    scene["r62_meshes"].append(_TWIG)
    scene["r62_privetbank"] = dict(
        estimated=True,
        stools=len(tips),
        original=original,
        additional=added,
        wood=wood.triangle_count,
        batches=batches,
    )
    view = next(v for v in scene["cameras"] if v["id"] == "HedgeLine")
    scene["cameras"].append(
        dict(
            view,
            id="PrivetEdge",
            position_en_m=[*old._xy(-53.34, -1.793), 0.0],
            bearing_deg=91.8,
            pitch_deg=-18.2,
            hfov_deg=73.5,
            height_above_surface_m=1.46,
            description="Western privet branches, lamp clearance and winter pruning",
        )
    )
