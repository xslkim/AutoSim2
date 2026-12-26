"""R31 Rongjing East Street dividers in the original road corridor.

S03 looks down the outer vehicle lane, with a low gold separator on its
right and a second, white looped parking fence behind that. The CycleBridge
camera lies between those fences. P01 confirms both. S06 shows the taller
square pickets at the centre line. Keep the original pier openings, stop
lines, planted median, parking fence, road signs and approach offsets.
"""

from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r13_mall import _retain
from .a1_r28_hongda import _casting
from .roads_streetscape import (
    RJ_ORIGIN,
    RJ_BRG,
    INT_RONGHUA_S,
    INT_HONGDA_S,
    _line_point,
    bearing_unit_en,
    bearing_right_en,
)

_SIDES = "beijing_guardrails"
_CENTER = "R13_Median"
_NAME = "R31_Rails"
_NORMAL = "r31_ochre"
_PALE = "r31_straw"
_SHADE = "r31_patina"
_BOOT = "r31_ballast"
_BRIGHT = "r31_moulding"
_MARK = "r31_reflex"
_CHIP = "r31_oxide"
_FOOT = "r05_rubber"
_AXES = np.array([bearing_unit_en(RJ_BRG), bearing_right_en(RJ_BRG)]).T
# Preserve the R13 marker post at s=16.1+(94.98-16.1)*22/26.
# Height is to top of tie rail. Peak of the moulded cap is 114 mm higher.
_LOW = 0.564
_HIGH = 1.019


def _coatings(scene, root):
    """Sun bleaching, grit in the shoes, small chips at the lower welds.
    Use a single set of metric maps with four powder-coat tints."""
    rng = np.random.default_rng(31152)
    w, h = 2048, 512

    def grid(a, b):
        values = rng.standard_normal((b, a), dtype=np.float32)
        return np.asarray(Image.fromarray(values).resize((w, h), Image.Resampling.BICUBIC))

    z = (1.0 - (np.arange(h, dtype=np.float32)[:, None] + 0.5) / h) * 1.24
    fleck = grid(w, h)
    cloud = grid(37, 14)
    damp = grid(585, 23)
    wear = grid(413, 147)
    edge = np.exp(-(((z - 0.168) / 0.018) ** 2)) + np.exp(-(((z - 0.109) / 0.025) ** 2))
    dust = np.exp(-z / 0.195) * np.clip(0.47 + 0.12 * cloud + 0.09 * damp, 0, 1)
    spot = np.clip((0.54 * fleck + wear + 0.41 * damp + 0.5 * edge - 2.72) * 1.8, 0.0, 1.0)
    rust = spot * np.minimum(0.34 + 1.46 * dust + 0.32 * edge, 1.0)
    level = 238.0 + 2.4 * fleck + 4.0 * cloud + 1.67 * damp - 54.0 * dust - 7.0 * edge
    rgb = np.stack([level - 70.0 * rust, level - 136.0 * rust, level - 172.0 * rust], axis=2)
    rough = 255.0 * (0.386 + 0.024 * cloud + 0.038 * fleck + 0.207 * dust + 0.21 * rust + 0.044 * edge)
    dy, dx = np.gradient(0.018 * wear - 0.16 * rust + 0.006 * fleck + 0.024 * damp)
    normal = np.stack((-dx, dy, np.ones_like(dx)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)

    def texture(suffix, data, color):
        key = "r31_rail_" + suffix
        path = "textures/" + key + ".png"
        arr = np.clip(np.rint(data), 0.0, 255.0).astype(np.uint8)
        if arr.ndim == 2:
            arr = np.repeat(arr[..., None], 3, axis=2)
        (root / path).parent.mkdir(exist_ok=True)
        Image.fromarray(arr).save(root / path, compress_level=1)
        scene["textures"].append(dict(id=key, path=path, source="generated", srgb=color))
        return key

    rgb = texture("finish", rgb, True)
    rough = texture("matte", rough, False)
    normal = texture("normal", 127.5 + 127.5 * normal, False)
    m = scene["materials"]
    for name, colour, metal in (
        (_NORMAL, (0.798, 0.677, 0.441), 0.317),
        (_PALE, (0.829, 0.735, 0.532), 0.283),
        (_SHADE, (0.719, 0.593, 0.391), 0.249),
        (_BOOT, (0.694, 0.604, 0.465), 0.261),
    ):
        tint = [((v + 0.055) / 1.055) ** 2.4 for v in colour]
        m[name] = dict(
            m["r13_champagne"],
            base_color=[1.0] * 3,
            texture_id=rgb,
            texture_tint_linear=tint,
            roughness_texture_id=rough,
            normal_texture_id=normal,
            metallic=metal,
            uv_scale=[1.0, 1.0],
        )
    for name, col, roughness, metal in (
        (_BRIGHT, [0.817, 0.735, 0.503], 0.32, 0.384),
        (_MARK, [0.933, 0.627, 0.159], 0.362, 0.124),
        (_CHIP, [0.419, 0.276, 0.164], 0.74, 0.097),
    ):
        m[name] = dict(m["r13_champagne"], base_color=col, roughness=roughness, metallic=metal)


def _strip(scene, root, key):
    """Select complete old triangles by original corridor, material and bounds.
    Require all three vertices on the same rail, never clip crossing objects.
    The R13 paint strips under the fence belong to the road team.
    """
    spec = next(s for s in scene["custom_meshes"] if s["id"] == key)
    text = (root / spec["obj_path"]).read_text(encoding="utf8")
    header, *groups = text.split("\nusemtl ")
    lines = [None] + [s for s in header.splitlines() if s.startswith("v ")]
    v = np.fromstring(" ".join(s[2:] for s in lines[1:]), sep=" ").reshape(-1, 3) / 100.0
    t, r = ((v[:, :2] - RJ_ORIGIN) @ _AXES).T
    z = v[:, 2]
    # The two cross streets have no guardrail vertices inside |r|=11 m.
    selections = {}
    if key == _SIDES:
        for name in ("metal_dark", "road_marking_yellow", "concrete_medium", "r05_road_fence"):
            selections[name] = abs(r) < 11.0
    else:
        median = (abs(r + 1.04) < 0.190) & (t > -25.923) & (t < 135.003) & (z < 1.135)
        ends = (
            (abs(abs(r) - 10.42) < 0.04)
            & ((abs(t - 94.98) < 0.064) | (abs(t - 103.02) < 0.064))
            & (z < 0.462)
        )
        selections = {"r13_sandstone": median, "r13_champagne": median, "road_marking_yellow": median | ends}
    discard = Counter()
    for group in groups:
        name, *faces = group.splitlines()
        if name not in selections:
            continue
        mask = np.concatenate(([False], selections[name]))
        for line in faces:
            if not line.startswith("f "):
                continue
            ix = [int(q.split("/", 1)[0]) for q in line.split()[1:]]
            if all(mask[i] for i in ix):
                discard[(name, *(lines[i] for i in ix))] += 1
    if sum(discard.values()) != (71152 if key == _SIDES else 14682):
        raise ValueError(f"Unexpected R29 Rongjing rail layout: {key}")
    kept = MeshBuilder(key)
    _retain(kept, text, discard)
    if any(discard.values()):
        raise ValueError(f"Not all old rails matched in {key}")
    path = f"meshes/{key}_r31.obj"
    kept.export_obj(root / path)
    spec.update(obj_path=path, materials=kept.materials_used)
    _register(scene, "r31_meshes", key)


def _register(scene, collection, key):
    target = scene.setdefault(collection, [])
    if key not in target:
        target.append(key)


def _part(mb, s, r):
    return _Part(mb, _line_point(RJ_ORIGIN, RJ_BRG, s, r), 0.0, RJ_BRG)


def _stamp(p, side, h):
    # Low raised lozenge in a recessed panel on each visible post crown.
    for y, w, z, mat in ((0.0745, 0.057, 0.035, _SHADE), (0.0759, 0.046, 0.026, _BRIGHT)):
        pts = [p.p(x, side * y, h + 0.054 + t) for x, t in ((-w, 0.0), (0.0, -z), (w, 0.0), (0.0, z))]
        p.mb.add_quad(*pts, mat, flip=side > 0)


def _post(p, s, r, h, index, terminal):
    near = -16.0 < s < 155.0
    cycle = abs(r) > 8.0
    finish = _SHADE if index % 17 == 6 else _NORMAL
    width = 0.161 if cycle else 0.18
    rows = ((0.018, 0.158, width), (0.042, 0.16, width), (0.108, 0.091, 0.087), (0.12, 0.083, 0.083))
    if near:
        _casting(p, _BOOT, rows)
        p.box(0.0, 0.0, 0.018, 0.322, width * 2 + 0.004, 0.008, _FOOT)
    else:
        rings = [
            [p.p(x, y, z) for x, y in ((u, v), (-u, v), (-u, -v), (u, -v))] for z, u, v in (rows[0], rows[2])
        ]
        p.mb.add_loft(rings, _BOOT, cap_end=True)
    p.box(0.0, 0.0, 0.107, 0.168, 0.169, 0.034, _SHADE)
    p.box(0.0, 0.0, 0.141, 0.133, 0.129, h - 0.128, finish)
    p.box(0.0, 0.0, h - 0.02, 0.157, 0.157, 0.035, _BRIGHT)
    p.box(0.0, 0.0, h + 0.015, 0.147, 0.146, 0.084, finish)
    p.box(0.0, 0.0, h + 0.099, 0.142, 0.143, 0.015, _BRIGHT)
    for d in (-1, 1):
        if near:
            for x in (-0.044, 0.044):
                p.box(x, d * 0.065, 0.141, 0.012, 0.009, h - 0.161, _SHADE)
            _stamp(p, d, h)
        p.box(0.067 * d, 0.0, h - 0.316, 0.006, 0.041, 0.211, _MARK)
    if terminal:
        for d in (-1, 1):
            p.box(0.071 * d, 0.0, 0.194, 0.01, 0.071, 0.279, _SHADE)
            p.box(0.078 * d, 0.0, 0.212, 0.008, 0.057, 0.247, _MARK)
            p.box(0.082 * d, 0.0, 0.226, 0.005, 0.058, 0.024, "r13_chalk")
    if near and index % 5 in (1, 2):
        # Local exposed steel at the retaining nut; leave most finish intact.
        for d in (-1, 1):
            p.link(_CHIP, (0.034, d * 0.064, 0.161), (0.034, d * 0.073, 0.161), 0.009, n=6)
        if index % 5 == 1:
            p.box(-0.021, 0.067, 0.173, 0.007, 0.004, 0.019, _CHIP)


def _run(mb, a, b, r, n, high=False, shared=False, continues=False):
    pitch = (b - a) / n
    h = _HIGH if high else _LOW
    for i in range(n + 1):
        s = a + i * pitch
        if i or not shared:
            terminal = (not i and not shared) or (i == n and not continues)
            _post(_part(mb, s, r), s, r, h, i, terminal)
        if i == n:
            break
        p = _part(mb, s + pitch / 2, r)
        clear = pitch - 0.118
        tone = _PALE if i % 13 in (1, 2) else _SHADE if i % 17 == 7 else _NORMAL
        p.box(0.0, 0.0, 0.142, clear, 0.045, 0.036, tone)
        p.box(0.0, 0.0, h - 0.045, clear, 0.048, 0.045, tone)
        if -15.0 < s < 155.0:
            p.box(0.0, 0.0, h - 0.003, clear, 0.05, 0.006, _BRIGHT)
            for side in (-1, 1):
                p.box(side * (clear * 0.5 - 0.026), 0.0, 0.132, 0.056, 0.062, 0.052, _SHADE)
        # S06 shows 17 flat bars between posts. Keep a regular manufactured
        # spacing within each panel, including the shorter junction modules.
        bars = max(12, round(clear / (0.166 if high else 0.171)) - 1)
        for j in range(1, bars + 1):
            x = clear * (j / (bars + 1) - 0.5)
            verts = [(x + 0.013, 0.014), (x - 0.013, 0.014), (x - 0.013, -0.014), (x + 0.013, -0.014)]
            p.mb.add_loft([[p.p(u, v, z) for u, v in verts] for z in (0.175, h - 0.043)], tone)


def _chart(mb):
    """Map the long surfaces by distance, with separate top and end charts."""
    pts = np.asarray(mb._verts)
    sr = (pts[:, :2] - RJ_ORIGIN) @ _AXES
    for key in (_NORMAL, _PALE, _SHADE, _BOOT):
        faces = np.asarray(mb._faces_by_mat[key]) - 1
        pos = faces[:, :, 0]
        s, r = sr[pos].transpose(2, 0, 1)
        z = pts[pos, 2]
        end = np.ptp(r, axis=1) > np.ptp(s, axis=1)
        top = np.ptp(z, axis=1) < 0.0001
        # The 6 m atlas repeats slightly out of phase with a panel pair.
        u = np.where((end & ~top)[:, None], r + s.mean(1)[:, None], s) / 5.87
        v = np.where(top[:, None], r, z) / 1.24
        for tri, tx, ty in zip(faces, u, v):
            for (_, t, _), x, y in zip(tri, tx, ty):
                mb._uvs[t] = (float(x), float(y))


def finish_rails(scene, folder):
    """Rebuild only the Rongjing gold dividers, not the white parking hoops."""
    if any(s["id"] == _NAME for s in scene["custom_meshes"]):
        return
    root = Path(folder)
    _strip(scene, root, _SIDES)
    _strip(scene, root, _CENTER)
    _coatings(scene, root)
    mb = MeshBuilder(_NAME)
    for d in (-1, 1):
        r = 10.42 * d
        _run(mb, -225.0, INT_RONGHUA_S - 21.5, r, 25)
        _run(mb, INT_RONGHUA_S + 21.5, 16.1, r, 40, continues=True)
        _run(mb, 16.1, 94.98, r, 26, shared=True)
        _run(mb, 103.02, INT_HONGDA_S - 18.9, r, 15)
        _run(mb, INT_HONGDA_S + 18.9, 260.0, r, 24)
    # Leave the s=95.26..102.74 bridge islands and planted noses clear.
    _run(mb, INT_RONGHUA_S - 28.93, INT_RONGHUA_S - 21.5, 0.0, 3, True)
    _run(mb, INT_RONGHUA_S + 21.5, INT_RONGHUA_S + 28.93, 0.0, 3, True)
    _run(mb, -25.76, 101.76, -1.04, 42, True, continues=True)
    _run(mb, 101.76, 134.84, -1.04, 11, shared=True)
    _chart(mb)
    if set(mb.materials_used) - scene["materials"].keys():
        raise ValueError("Unknown R31 guardrail finish")
    rel = "meshes/" + _NAME + ".obj"
    mb.export_obj(root / rel)
    scene["custom_meshes"].append(
        dict(id=_NAME, obj_path=rel, materials=mb.materials_used, category="prop", source="generated")
    )
    base = next(a for a in scene["props"] if a.get("mesh_id") == _SIDES)
    scene["props"].append(dict(base, id=_NAME, mesh_id=_NAME, tags=["R31", "Rongjing"]))
    for key in ("r31_meshes", "r09_import_normals", "nanite_meshes"):
        _register(scene, key, _NAME)
