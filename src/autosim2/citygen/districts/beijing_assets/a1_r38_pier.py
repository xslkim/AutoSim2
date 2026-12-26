"""A1 viaduct support and electrical enclosures, independent of the R20 throat.

Only the cast faces at u=-96 m and the existing enclosure skins get new UVs.
No reference photographs are used at build time. The panel hardware and wear
patterns are visual estimates, not equipment identifiers or survey data.
"""

from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r05_forecourt import box, xy
from .a1_r06_surfaces import _cast, _field, _normal
from .a1_r13_mall import _retain
from .a1_r17_portal import _local
from .a1_r24_girder import BRIDGE, STREET, PIER, SUPPORT
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

CAST = "r38_a1_cast"
SLATE, PALE = "r38_a1_pv_case", "r38_a1_case"
TRIM, GASKET = "r38_a1_edge", "r38_a1_seal"
STEEL = "metal_silver_clad"
BOXES = ((143.72, 29.35, 2.62, 2.25), (145.8, 26.98, 2.08, 1.42), (148.03, 27.12, 1.18, 0.93))


def _bind(scene, root, key, source, maps):
    mat = scene["materials"][key] = dict(source, uv_scale=[1.0, 1.0], texture_tint_linear=[1.0, 1.0, 1.0])
    for channel, tag, pixels in zip(
        ("texture_id", "normal_texture_id", "roughness_texture_id"), ("rgb", "normal", "rough"), maps
    ):
        name = f"{key}_{tag}"
        rel = f"textures/{name}.png"
        Image.fromarray(_cast(pixels)).save(root / rel, compress_level=1)
        scene["textures"].append(dict(id=name, path=rel, srgb=tag == "rgb", source="generated"))
        mat[channel] = name


def _wrap(mb):
    """Unroll each complete octagonal ring by arc length, including the chamfers.

    Both triangles of the seam facet must use the *same* side of the UV cut.
    The nearest face alone is wider than two of the original formwork repeats.
    """
    p = _local(mb)
    p[:, 0] -= SUPPORT
    old = mb._faces_by_mat[PIER]
    xyz = p[np.asarray(old)[:, :, 0] - 1]
    matches = (np.abs(xyz[:, :, 0]) < 1.13).all(axis=1)
    if matches.sum() != 80:
        raise ValueError("Unexpected A1 pier section")
    points = xyz[matches].reshape(-1, 3)
    heights = np.unique(points[:, 2])
    uv = {}
    rows = []
    for z in heights:
        ring = np.unique(points[points[:, 2] == z, :2], axis=0)
        if len(ring) != 8:
            raise ValueError("A1 support requires eight corners per ring")
        ring = ring[np.argsort(np.arctan2(ring[:, 1], ring[:, 0]))]
        lengths = np.linalg.norm(np.roll(ring, -1, axis=0) - ring, axis=1)
        row = np.r_[0.0, lengths.cumsum() / lengths.sum()]
        rows.append(row)
        for (x, y), u in zip(ring, row):
            uv[x, y, z] = u
    keep, paint = [], []
    for face, hit in zip(old, matches):
        if not hit:
            keep.append(face)
            continue
        vertices = p[np.asarray(face)[:, 0] - 1]
        coords = np.array([uv[tuple(x)] for x in vertices])
        if np.ptp(coords) > 0.5:
            coords[coords < 0.5] += 1.0
        for (_, ti, _), u, z in zip(face, coords, vertices[:, 2]):
            mb._uvs[ti - 1] = (u, 0.015 + 0.97 * (z - 0.32) / 5.762)
        paint.append(face)
    mb._faces_by_mat[PIER] = keep
    mb._faces_by_mat[CAST] = paint
    return heights, np.array(rows)


def _cast_maps(heights, rows):
    rng = np.random.default_rng(38103)
    w, h = 2048, 1024
    u = (np.arange(w, dtype="f")[None, :] + 0.5) / w
    z = 0.32 + (1.0 - (np.arange(h, dtype="f")[:, None] + 0.5) / h - 0.015) * 5.762 / 0.97

    def field(nx, ny):
        return _field(rng, w, h, nx, ny)

    def peak(v, s):
        return np.exp(-np.square(v / s))

    def section(index):
        return np.interp(z, heights, rows[:, index]).astype("f")

    def step(x):
        return np.clip(x + 0.5, 0.0, 1.0)

    # A continuous pale course at the capital and a darker porous neck. Runnels
    # line up with the two drain stems, not the UV origin of each flat face.
    fine = rng.standard_normal((h, w), dtype="f")
    grit = field(670, 329)
    pit = step((field(416, 214) - 1.72) * 2.9)
    stain = field(21, 9)
    rain = np.maximum(0.0, field(119, 4) + 0.43 * field(347, 6) + 0.07 * grit)
    cap = step((z - 5.557 + 0.003 * stain) * 118.0)
    damp = np.exp(-np.maximum(0.0, 6.082 - z) / 0.83)
    body = 155.0 + 3.3 * field(7, 5) + 3.8 * stain + 3.7 * grit + 2.4 * fine - 16.0 * pit
    body += cap * 30.0 - 9.0 * peak(z - 5.546, 0.021)
    body -= damp * (17.0 + 12.0 * rain) + 13.0 * peak(z - 6.072, 0.038)
    body += 5.2 * field(62, 4) + 7.0 * np.maximum(0.0, field(156, 4) - 1.1)
    body -= (38.0 + 12.0 * rain) * np.exp(-np.maximum(0.0, z - 0.32) * 2.17)
    seams = np.zeros((h, w), dtype="f")
    plugs = np.zeros_like(seams)
    for y in (1.457, 2.921, 4.234, 5.559):
        seams += peak(z - y + 0.00093 * grit, 0.0068)
        body += 4.7 * peak(z - y - 0.012, 0.009)
    # Ordered atan2 rings start on the negative-u face at the left arris.
    # The two long flats terminate at corners 3 and 7 respectively.
    for i in (1, 3, 5, 7):
        left, right = section(i), section(i + 1)
        t = (u - left) / (right - left)
        if i in (3, 7):
            body -= (14.0 + 8.0 * rain) * peak(t - 0.5, 0.084)
            body -= 7.0 * peak(t - 0.5, 0.019)
        for frac in (0.244, 0.756):
            # Form-tie plugs are shallow, with a pale grout lip.
            for y in (1.78, 2.614, 3.269, 3.918, 4.571, 5.254):
                radius = np.hypot((u - (left + (right - left) * frac)) * 11.2, z - y)
                plugs += peak(radius, 0.018)
                body += 6.0 * peak(radius - 0.021, 0.007)
        seams += 0.39 * peak((t - 0.5) * (right - left), 0.00066)
        body += 5.0 * peak(t - 0.018, 0.027) + 5.0 * peak(t - 0.982, 0.027)
    body -= 24.0 * seams + 17.0 * plugs
    rgb = body[..., None] + np.array([-2.0, 0.3, 1.6], dtype="f")
    # The stripes wrap continuously through all four corners. Chips, the
    # old paint edge and a splash line remain visible above parked bicycles.
    upper = 1.402 + 0.014 * field(65, 3) + 0.004 * grit
    age = step(0.36 + 0.17 * stain + 0.092 * grit - 0.40 * pit - 0.11 * rain)
    cover = step((upper - z) * 73.0) * age
    phase = (u * 16.0 + z * 1.48 + 0.0022 * grit) % 1.0
    stripe = step((phase - 0.5) * 79.0)
    warning = np.array([50.0, 55.0, 57.0], dtype="f") + stripe[..., None] * np.array(
        [144.0, 109.0, 23.0], dtype="f"
    )
    rgb += (warning + (body - 153.0)[..., None] * 0.57 - rgb) * cover[..., None]
    rgb -= peak(z - upper - 0.044, 0.037)[..., None] * 21.0
    rough = 199.0 + 6.0 * grit + 3.1 * fine + 7.0 * seams - 14.0 * cover - 5.0 * rain
    bump = 0.24 * fine + 0.29 * grit - 2.1 * seams - 1.7 * pit - 1.5 * plugs + 0.38 * cover
    return rgb, _normal(bump, 0.102), np.repeat(rough[..., None], 3, axis=2)


def _enamel(tall):
    # A powder-coated surface with a bent lip, a fine return shadow, and
    # run-off from the drip cap. The road-side pair is lighter than the PV box.
    rng = np.random.default_rng(3840 + int(tall))
    w, h = (384, 768) if tall else (384, 512)
    u = (np.arange(w, dtype="f")[None, :] + 0.5) / w
    v = (np.arange(h, dtype="f")[:, None] + 0.5) / h
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v) * h / w)
    fine = rng.standard_normal((h, w), dtype="f")
    cloud = _field(rng, w, h, 6, 8)
    marks = _field(rng, w, h, 160, 4)
    runs = np.clip(_field(rng, w, h, 52, 3) + 0.33 * marks - 0.38, 0.0, 2.0)
    top = np.exp(-v * 12.0)
    base = np.exp(-(1 - v) * 13.0)
    seal = np.exp(-((edge / 0.0051) ** 2))
    rim = np.exp(-(((edge - 0.011) / 0.0035) ** 2))
    grey = 2.0 * cloud + 1.24 * fine + 1.38 * marks
    grey -= top * (14.0 + 15.0 * runs) + base * (24.0 + 8.0 * runs) + 51.0 * seal - 18.0 * rim
    grey -= 5.2 * np.exp(-(((v - 0.68) / 0.48) ** 2)) * np.maximum(runs - 0.65, 0.0)
    color = np.array([137.0, 146.0, 153.0] if tall else [189.0, 193.0, 192.0], dtype="f")
    rgb = color + grey[..., None]
    rough = 139.0 + 4.8 * cloud + 2.7 * fine + 11.0 * base - 6.0 * runs + 12.0 * seal
    bump = 0.091 * fine + 0.046 * marks - 1.3 * seal + 0.39 * rim
    return rgb, _normal(bump, 0.132), np.repeat(rough[..., None], 3, axis=2)


def _skins(mb):
    """Only the external R05 door planes and R15 side/back panels."""
    street = mb.name == STREET
    src = STEEL if street else "r05_cabinet"
    faces = mb._faces_by_mat[src]
    a = np.deg2rad(RJ_BRG)
    sr = np.array(mb._verts)
    sr[:, :2] = (sr[:, :2] - RJ_ORIGIN) @ np.array([[np.sin(a), np.cos(a)], [np.cos(a), -np.sin(a)]])
    pos = sr[np.asarray(faces)[:, :, 0] - 1]
    matched = np.zeros(len(faces), bool)
    for s, r, w, h in BOXES:
        x, y, z = (pos - [s, r, 0.0]).transpose(2, 0, 1)
        door = np.all(abs(y - (-0.578 if street else 0.564)) < 0.0001, axis=1)
        end = np.all(abs(abs(x) - w * 0.5 - 0.0185) < 0.0001, axis=1) if not street else np.zeros_like(door)
        inside = ((abs(x) < w * 0.5 + 0.03) & (abs(y) < 0.58) & (z > 0.38) & (z < h + 0.302)).all(1)
        ids = np.flatnonzero((door | end) & inside)
        if len(ids) != (4 if street else 10 if h > 2.0 else 8):
            raise ValueError("A1 cabinet panel topology mismatch")
        matched[ids] = True
        target = mb._faces_by_mat.setdefault(SLATE if h > 2.0 else PALE, [])
        for j in ids:
            span = y[j] if end[j] else x[j]
            # Use the panel centre rather than the triangle centroid. Otherwise
            # the two halves of the central back door would be mirrored.
            u = 0.003 + 0.994 * (span - span.min()) / np.ptp(span)
            if x[j].min() + x[j].max() < -0.001:
                u = 1.0 - u
            v = 0.003 + 0.994 * (z[j] - z[j].min()) / np.ptp(z[j])
            for (_, ti, _), a, b in zip(faces[j], u, v):
                mb._uvs[ti - 1] = (a, b)
            target.append(faces[j])
    mb._faces_by_mat[src] = [f for f, hit in zip(faces, matched) if not hit]
    return int(matched.sum())


def _fittings(mb):
    """Hinge pins, gasket lines, drip fold, recessed latches and PV end posts."""
    for s, r, w, h in BOXES:
        tall = h > 2.0
        top = h + 0.345
        # Panel returns are wholly above the existing plinth and below the lid.
        box(mb, s, r - 0.558, 0.386, w * 0.014, 0.031, h - 0.067, GASKET)
        box(mb, s, r - 0.582, top - 0.04, w + 0.04, 0.051, 0.043, TRIM, bottom=True)
        for sign in (-1, 1):
            t = s + sign * w * 0.245
            x = s + sign * w * 0.464
            box(mb, x, r - 0.581, 0.408, 0.026, 0.014, h - 0.141, TRIM)
            for z in (0.516, top - 0.259):
                box(mb, x, r - 0.59, z, 0.058, 0.028, 0.138, GASKET)
                mb.add_cylinder(*xy(x, r - 0.612), z + 0.008, 0.018, 0.018, 0.122, TRIM, segments=8)
            # Keep the existing pulls and six slits. A recessed backing
            # makes the ventilation slots legible without a second grille.
            box(mb, t, r - 0.579, 0.462, w * 0.343, 0.005, 0.233, GASKET)
            box(mb, s + sign * 0.08, r - 0.581, 0.404 + 0.5 * h, 0.064, 0.015, 0.214, TRIM)
            box(mb, s + sign * 0.08, r - 0.586, 0.637 + 0.5 * h, 0.022, 0.021, 0.022, GASKET)
            if tall:
                box(mb, s + sign * w * 0.326, r - 0.582, 0.414, 0.026, 0.019, h - 0.146, TRIM)
                sx = s + sign * (w * 0.5 + 0.023)
                for offset in (-0.452, 0.452):
                    box(mb, sx, r + offset, 0.413, 0.019, 0.043, h - 0.149, TRIM)
                box(mb, sx, r, 0.418, 0.022, 0.032, h - 0.471, TRIM)
                box(mb, sx, r, h - 0.028, 0.021, 0.714, 0.025, TRIM)
                box(mb, s + sign * 1.080, r, h + 0.641, 0.024, 0.925, 0.067, TRIM, bottom=True)
        # A small unlettered metal inspection card in its slip frame.
        x = s - w * 0.242
        box(mb, x, r - 0.582, 0.365 + h * 0.777, 0.191, 0.015, 0.084, TRIM)
        box(mb, x, r - 0.591, 0.373 + h * 0.777, 0.176, 0.006, 0.066, STEEL)
        for k in (0, 1):
            box(
                mb,
                x + 0.009,
                r - 0.595,
                0.395 + h * 0.777 + k * 0.016,
                0.109 + 0.024 * k,
                0.004,
                0.006,
                GASKET,
            )


def finish_pier(scene, folder):
    if scene.get("r38_pier"):
        return
    root = Path(folder)
    (root / "textures").mkdir(parents=True, exist_ok=True)
    specs = {s["id"]: s for s in scene["custom_meshes"]}
    mats = scene["materials"]
    mats[TRIM] = dict(mats["metal_dark"], base_color=[0.319, 0.359, 0.383], roughness=0.458, metallic=0.4)
    mats[GASKET] = dict(
        mats["metal_dark"], base_color=[0.102, 0.124, 0.137], roughness=0.627, metallic=0.155
    )
    for key in (SLATE, PALE):
        _bind(scene, root, key, mats["r05_cabinet"], _enamel(key == SLATE))
    panels = 0
    for mid in (BRIDGE, STREET):
        mb = MeshBuilder(mid)
        spec = specs[mid]
        _retain(mb, (root / spec["obj_path"]).read_text("utf8"), Counter())
        panels += _skins(mb)
        if mid == BRIDGE:
            _bind(scene, root, CAST, mats[PIER], _cast_maps(*_wrap(mb)))
        else:
            start = len(mb._verts)
            _fittings(mb)
            added = (len(mb._verts) - start) // 3
        if len(mb.materials_used) > 60 or not set(mb.materials_used) <= mats.keys():
            raise ValueError(f"A1 support material mismatch {mid}")
        rel = f"meshes/{mid}_r38_pier.obj"
        mb.export_obj(root / rel)
        spec.update(obj_path=rel, materials=mb.materials_used)
        changed = scene.setdefault("r38_meshes", [])
        if mid not in changed:
            changed.append(mid)
    scene["r38_pier"] = dict(support_u_m=SUPPORT, cast_faces=80, panel_faces=panels, hardware_faces=added)
