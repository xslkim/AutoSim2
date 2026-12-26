"""Rongjing traffic island. P01 and the reverse view P05b: the worn white
paint runs diagonally from the far uprights toward the refuge. Flexible
posts have no light source, only three short sleeves of reflective film.
"""

from collections import Counter
from math import cos, sin, tau
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r06_surfaces import _field
from .a1_r13_mall import _retain, _xy
from .a1_r19_frontage import INOX, OXIDE, REFLECT
from .a1_r25_verge import _surface
from .a1_r45_crosswear import _wear
from .roads_streetscape import RJ_ORIGIN, RJ_BRG

_PAINT = "r51_crossing_chevrons"
_FLEX = "r51_post_rubber"
_FILM = "r51_strip_film"
_TIP = "R19_Frontage"
_A = np.radians(RJ_BRG)
_FRAME = np.array([[sin(_A), cos(_A)], [cos(_A), -sin(_A)]])
_RUN = 1.88
_SEP = 1.491
_END = 153.065


def _finishes(scene, root):
    rng = np.random.default_rng(51039)
    w, h = 1536, 512
    x = 144.0 + (np.arange(w, dtype="f")[None, :] + 0.5) * 10.0 / w
    y = (np.arange(h, dtype="f")[:, None] + 0.5) * 4.0 / h - 2.0
    along = _END - x - (1.59 - y) * (_RUN / 3.18)
    edge = abs(abs((along + 0.5 * _SEP) % _SEP - 0.5 * _SEP) * 0.8608 - 0.164)
    edge = np.where(abs(y) > 1.58, abs(abs(y) - 1.641) - 0.058, edge)
    wear = (
        0.43
        + 0.38 * np.exp(-(((abs(y) - 1.37) / 0.26) ** 2))
        + 0.17 * np.sin(y * 3.0 + 0.7 * x) ** 2
    )
    _surface(scene, root, _PAINT, *_wear(rng, abs(edge), wear), 0.31)

    # Twelve post-specific bands on one sheet. Fine pebbled rubber near
    # the shoe; sun-bleached tops with a few darker wheel scuffs.
    w, h = 1024, 512
    u = (np.arange(w, dtype="f")[None, :] + 0.5) * 12.0 / w
    z = 1.0 - (np.arange(h, dtype="f")[:, None] + 0.5) / h
    grain = rng.standard_normal((h, w), dtype="f")
    soil = _field(rng, w, h, 85, 31)
    nicks = _field(rng, w, h, 413, 77)
    weather = _field(rng, w, h, 58, 6)
    mix = rng.random(12, dtype="f")[np.floor(u).astype(int)]
    track = abs(z - 0.288 - 0.13 * mix - 0.057 * np.sin(u * 14.0))
    scuff = np.clip((1.3 + nicks * 0.64 + soil * 0.13 - track * 24.0) * 0.7, 0.0, 1.0)
    dust = np.clip(
        0.85 * np.exp(-z * 5.0) + 0.2 * weather + 0.083 * soil + 0.09 * grain, 0.0, 1.0
    )
    red = np.stack(
        (
            158.0 + 19.0 * mix - 32.0 * dust + 3.0 * soil,
            34.0 + 29.0 * dust + 3.0 * grain,
            42.0 + 23.0 * dust + 4.0 * weather,
        ),
        axis=2,
    )
    red += scuff[:, :, None] * [-55.0, 6.0, 2.0]
    relief = 0.044 * grain - 0.13 * scuff + 0.066 * nicks
    _surface(scene, root, _FLEX, red, relief, 170.0 + 12.0 * soil + 19.0 * scuff, 0.39)
    # Unequal weathering on the reflective bands, dark at their joins.
    peel = np.clip(0.87 * nicks + 0.45 * weather + 0.19 * grain - 1.54, 0.0, 1.0)
    val = 200.0 - 56.0 * dust + 5.0 * grain + 4.0 * weather - 11.0 * mix
    white = np.stack((val + 1.0, val + 1.0, val - 3.0), axis=2)
    tape = white + (red - white) * peel[:, :, None]
    _surface(
        scene,
        root,
        _FILM,
        tape,
        relief - 0.42 * peel,
        108.0 + 14.0 * soil + 21.0 * peel,
        0.22,
    )
    scene["materials"][_FILM].update(metallic=0.12, specular=0.57)


def _repaint(mb):
    # The R19 edge ribbons run parallel to the island. Retire only its
    # five diagonals, including both thin sides and the bottom faces.
    p = np.asarray(mb._verts)
    sr = (p[:, :2] - RJ_ORIGIN) @ _FRAME
    removed = 0
    for slot in ("r45_hatching", "r11_worn_paint"):
        group = mb._faces_by_mat[slot]
        xy = sr[np.asarray(group)[:, :, 0] - 1]
        is_diagonal = (xy[:, :, 0].min(1) > 145.8) & (xy[:, :, 0].max(1) < 153.3)
        removed += int(is_diagonal.sum())
        mb._faces_by_mat[slot] = [
            tri for tri, hit in zip(group, is_diagonal) if not hit
        ]
    if removed != 60:
        raise ValueError(f"Unexpected hatch count {removed}")
    # Trim the last head to stay clear of the raised semicircular tip.
    for i in range(5):
        start = _END - i * _SEP
        width = 0.164 / 0.8608

        def bottom(s):
            def xy(r):
                return s - (1.59 - r) * _RUN / 3.18, r

            if i < 4:
                return xy(-1.59)
            lo, hi = -0.22, 1.59
            for _ in range(22):
                t = (lo + hi) * 0.5
                x, y = xy(t)
                if (x - 144.8) ** 2 + y * y < 1.62**2:
                    lo = t
                else:
                    hi = t
            return xy(hi)

        corners = (
            (start - width, 1.59),
            (start + width, 1.59),
            bottom(start + width),
            bottom(start - width),
        )
        before = len(mb._verts)
        mb.add_extruded_polygon(
            [_xy(x, y) for x, y in corners], 0.019, 0.027, _PAINT, uv_scale_m=1.2
        )
        if len(mb._verts) == before:
            raise ValueError("No hatch generated")
    # Keep each stripe in a single road-based chart. Preserve side UVs.
    faces = mb._faces_by_mat[_PAINT]
    p = np.asarray(mb._verts)
    sr = (p[:, :2] - RJ_ORIGIN) @ _FRAME
    top = 0
    for i, f in enumerate(faces):
        if min(p[a - 1, 2] for a, _, _ in f) > 0.0265:
            top += 1
            row = []
            for a, _, b in f:
                x, y = sr[a - 1]
                mb._uvs.append(((x - 144.0) / 10.0, 0.5 - y / 4.0))
                row.append((a, len(mb._uvs), b))
            faces[i] = tuple(row)
    if top != 10:
        raise ValueError("Hatching chart changed")


def _uprights(mb):
    # Keep the existing twelve centrelines and fastening pattern. Scale each
    # connected shell once, including the anchors. No double skins on the cuffs.
    xyz = np.asarray(mb._verts)
    sr = (xyz[:, :2] - RJ_ORIGIN) @ _FRAME
    bases = 145.65 + np.arange(6) * 1.493
    centers = np.array([(s, r) for r in (-1.382, 1.382) for s in bases])
    block = np.argmin(np.linalg.norm(sr[:, None, :] - centers, axis=2), axis=1)
    center = centers[block]
    local = sr - center
    fix, parts = set(), {}
    for slot, target in ((OXIDE, _FLEX), (REFLECT, _FILM), (INOX, INOX)):
        rows = mb._faces_by_mat[slot]
        a = np.asarray(rows)[:, :, 0] - 1
        mask = (np.linalg.norm(local[a], axis=2) < 0.154) & (xyz[a, 2] < 0.704)
        if np.any(mask.any(1) != mask.all(1)):
            raise ValueError("Split rubber post")
        hit = mask.all(1)
        parts[slot] = [f for f, k in zip(rows, hit) if k]
        mb._faces_by_mat[slot] = [f for f, k in zip(rows, hit) if not k]
        if not mb._faces_by_mat[slot]:
            del mb._faces_by_mat[slot]
        fix.update(a[hit].ravel().tolist())
    if [len(parts[k]) for k in (OXIDE, REFLECT, INOX)] != [3096, 1008, 648]:
        raise ValueError("Missing island fitting")
    ids = np.asarray(sorted(fix))
    rng = np.random.default_rng(51045)
    drift = rng.uniform(-0.016, 0.016, (12, 2))
    drift[2] = 0.015, -0.035
    drift[4] = -0.052, 0.024
    drift[11] = 0.037, -0.014
    h = xyz[ids, 2:3]
    top = np.clip((h - 0.06) / 0.642, 0.0, 1.0)
    # The P01 poles taper lightly and are darkened at the flexible foot.
    offset = (
        local[ids] * np.where(h > 0.057, 0.80, 0.79) + drift[block[ids]] * top**1.24
    )
    xyz[ids, :2] = (center[ids] + offset) @ _FRAME + RJ_ORIGIN
    xyz[ids, 2] = h[:, 0] + top[:, 0] * rng.uniform(-0.035, 0.013, 12)[block[ids]]
    mb._verts = xyz.tolist()
    for slot, target in ((OXIDE, _FLEX), (REFLECT, _FILM), (INOX, INOX)):
        dest = mb._faces_by_mat.setdefault(target, [])
        for face in parts[slot]:
            v = np.array([a - 1 for a, _, _ in face])
            # RJ is a reflected frame. R19 formed the flexible rings in
            # that frame and the separate cylinder feet in ENU. Turn the
            # rings and their top caps outward, leaving base bolts intact.
            if slot != INOX and xyz[v, 2].max() > 0.057:
                face = face[::-1]
                v = v[::-1]
            idx = int(block[v[0]])
            if not np.all(block[v] == idx):
                raise ValueError("Unexpected bridge across posts")
            a, b, c = xyz[v]
            normal = np.cross(b - a, c - a)
            length = np.linalg.norm(normal)
            if length < 1.0e-11:
                raise ValueError("Vanished bolt face")
            mb._normals.append(tuple(normal / length))
            x, y = local[v].T
            angle = np.unwrap(np.arctan2(y, x)) / tau
            if abs(normal[2]) / length > 0.66 or slot == INOX:
                u = 0.5 + 3.1 * x
                w = 0.117 + 0.7 * y
            else:
                u = 0.5 + 0.67 * (angle - np.floor(angle.mean()) - 0.5)
                w = np.clip(xyz[v, 2] / 0.78, 0.025, 0.975)
            tri = []
            for j, (vid, uv, _) in enumerate(face):
                if slot != INOX:
                    mb._uvs.append(((idx + u[j]) / 12.0, w[j]))
                    uv = len(mb._uvs)
                tri.append((vid, uv, len(mb._normals)))
            dest.append(tuple(tri))
    return len(centers)


def _yellow(mb):
    # In S02 the yellow centre divider ends at the nose, not alongside
    # the two white edge lines. Keep the existing asphalt chart unchanged.
    p = np.asarray(mb._verts)
    sr = (p[:, :2] - RJ_ORIGIN) @ _FRAME
    ids = set()
    for key in ("road_marking_yellow", "r25_amber"):
        tri = np.asarray(mb._faces_by_mat[key])[:, :, 0] - 1
        subset = (abs(sr[tri, 0] - 153.3) < 0.002) & (
            abs(abs(sr[tri, 1]) - 1.85) < 0.081
        )
        ids.update(tri[subset].tolist())
    if not ids:
        raise ValueError("Missing double yellow")
    pick = np.array(sorted(ids))
    for k, faces in mb._faces_by_mat.items():
        if (
            k not in ("road_marking_yellow", "r25_amber")
            and np.isin(np.asarray(faces)[:, :, 0] - 1, pick).any()
        ):
            raise ValueError("Shared road chart")
    p[pick, :2] += (144.79 - 153.3) * _FRAME[0]
    mb._verts = p.tolist()
    return len(pick)


def finish_refugepaint(scene, folder):
    if scene.get("r51_refugepaint") or not scene.get("r49_crosshead"):
        return
    root = Path(folder)
    index = {m["id"]: m for m in scene["custom_meshes"]}
    _finishes(scene, root)
    for uid in (_TIP, "beijing_roads"):
        spec = index[uid]
        mb = MeshBuilder(uid)
        _retain(mb, (root / spec["obj_path"]).read_text("utf8"), Counter())
        if uid == _TIP:
            _repaint(mb)
            posts = _uprights(mb)
        else:
            changed = _yellow(mb)
        rel = f"meshes/R51_{uid}_island.obj"
        mb.export_obj(root / rel)
        spec.update(obj_path=rel, materials=mb.materials_used)
        if uid not in scene.setdefault("r51_meshes", []):
            scene["r51_meshes"].append(uid)
    ref = next(c for c in scene["cameras"] if c["id"] == "A1Refuge")
    scene["cameras"].append(
        dict(
            ref,
            id="PostSleeves",
            position_en_m=[*_xy(155.42, -0.49), 0.0],
            height_above_surface_m=1.51,
            bearing_deg=243.2,
            pitch_deg=-10.63,
            hfov_deg=75.2,
            description="Reflective sleeves and diagonals from the zebra",
        )
    )
    scene["r51_refugepaint"] = dict(
        posts=posts, amber_vertices=changed, run_m=_RUN, measured=False
    )
