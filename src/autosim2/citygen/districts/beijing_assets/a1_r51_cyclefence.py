"""Painted cycle-park boundary along the Rongjing kerb.

The pale bent hoops and alternating panel joins follow P01, P04a and S02.
Cabinet doors are well behind the rail. The two last spans are modelled as
removable bolted panels, not a new opening into the occupied docking row.
All sizes and wear are scenic estimates. No reference image inputs.
"""

from __future__ import annotations

from math import cos, pi, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r24_racks as old
from .a1_r06_life import _Part
from .a1_r06_surfaces import _field
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_mall import _retain
from .a1_r25_verge import _surface
from .a1_r27_coach import _append
from .a1_r44_docks import _signatures
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

_ENAMEL = "r51_milk_enamel"
_REPAIR = "r51_rail_repaint"
_SHOE = "r51_shoe_casting"
_BOLT = "r51_zinc_pin"
_GASKET = "r24_joints"
_W, H = 2.44, 1.24


def _paint(scene, root):
    """Powder coat, road splash, pitted welds and polishing at hand height."""
    rng = np.random.default_rng(510247)
    w, h = 2048, 1024
    z = H * (1.0 - (np.arange(h, dtype="f")[:, None] + 0.5) / h) - 0.024
    broad = _field(rng, w, h, 11, 5)
    splash = _field(rng, w, h, 213, 84)
    runs = _field(rng, w, h, 334, 7)
    pits = _field(rng, w, h, 611, 321)
    noise = rng.standard_normal((h, w), dtype="f")
    foot = np.exp(-np.maximum(z, 0.0) / 0.156)
    dirt = np.clip(foot * (0.79 + 0.32 * splash + 0.26 * runs), 0.0, 1.0)
    joint = np.exp(-(((z - 0.186) / 0.014) ** 2)) + 0.46 * np.exp(
        -(((z - 0.85) / 0.012) ** 2)
    )
    salt = np.clip(
        0.57 * pits + 0.58 * noise + 0.36 * splash + 0.86 * foot - 1.78, 0.0, 1.0
    )
    chip = np.clip(
        (0.52 * pits + 0.54 * splash + 0.18 * noise + 0.31 * joint + 0.35 * foot - 1.86)
        * 2.7,
        0.0,
        1.0,
    )
    # Short horizontal scoring from pedals and locks. Only an occasional
    # stroke goes through to the grey primer underneath the baked finish.
    marks = _field(rng, w, h, 63, 519)
    scuff = np.clip((marks + 0.37 * pits + 0.13 * noise - 1.96) * 2.35, 0.0, 1.0)
    chip = np.maximum(chip, scuff * np.clip(0.47 + foot + joint, 0.0, 1.0))
    stain = np.clip(0.83 * splash + 0.4 * broad + 0.32 * runs - 1.31, 0.0, 1.0) * (
        0.38 + foot + 0.4 * joint
    )
    hand = np.exp(-(((z - 1.108) / 0.055) ** 2))
    value = (
        235.0
        + 2.4 * broad
        + 1.4 * pits
        + 1.8 * noise
        - 34.0 * dirt
        - 25.0 * salt
        - 5.0 * joint
        + 3.0 * hand
    )
    rgb = np.stack(
        [
            value - 2.0 - 99.0 * chip - 23.0 * stain,
            value - 122.0 * chip - 47.0 * stain - 5.0 * dirt,
            value - 1.0 - 130.0 * chip - 64.0 * stain - 14.0 * dirt,
        ],
        axis=2,
    )
    relief = 0.037 * noise + 0.022 * pits - 0.49 * chip - 0.13 * salt
    rough = (
        111.0
        + 31.0 * dirt
        + 58.0 * chip
        + 9.0 * pits
        + 5.0 * noise
        - 13.0 * hand
        + 21.0 * stain
    )
    _surface(scene, root, _ENAMEL, rgb, relief, rough, 0.36)
    mats = scene["materials"]
    mats[_ENAMEL].update(specular=0.41, metallic=0.018, gray_value=0.81)
    mats[_REPAIR] = dict(mats[_ENAMEL], texture_tint_linear=[0.911, 0.906, 0.854])
    mats[_SHOE] = dict(
        mats[_ENAMEL], texture_tint_linear=[0.58, 0.587, 0.555], metallic=0.24
    )
    mats[_BOLT] = dict(
        mats[old._ZINC], base_color=[0.512, 0.532, 0.541], metallic=0.69, roughness=0.45
    )


def _map_paint(mesh):
    """Use the same paint coordinate system on both faces of each rail."""
    a = radians(RJ_BRG)
    srz = np.asarray(mesh._verts)
    srz[:, :2] = (srz[:, :2] - RJ_ORIGIN) @ np.array(
        [[sin(a), cos(a)], [cos(a), -sin(a)]]
    )
    srz[:, 1] -= old._CURB
    srz[:, 2] -= old._GRADE
    for key in (_ENAMEL, _REPAIR, _SHOE):
        faces = mesh._faces_by_mat.get(key)
        if not faces:
            continue
        f = np.asarray(faces)
        p = srz[f[:, :, 0] - 1]
        axis = abs(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])).argmax(1)
        x, y, z = p.transpose(2, 0, 1)
        u = np.where(axis[:, None] == 0, x.mean(1)[:, None] + y, x)
        v = np.where(axis[:, None] == 2, z.mean(1)[:, None] + 0.40 * y, z)
        # Keep the long repeated run close to the origin for half-float UVs.
        u = u / _W
        u -= np.floor(u.min(axis=1, keepdims=True))
        for t, uv in zip(
            f[:, :, 1].ravel(), np.stack([u, (v + 0.024) / H], axis=2).reshape(-1, 2)
        ):
            mesh._uvs[t - 1] = tuple(uv)


def _hoop(p, x, rad, top, thick, offset, paint):
    """Sweep a true round tube with the UV seam facing the parked wheels."""
    # Both legs penetrate the original rectangular lower chord by 12 mm.
    # The roll radius is larger than half the unwrapped tube circumference,
    # so the flat strip can follow the bend without reversing a UV triangle.
    arc = [(0.0, 0.182)] + [(pi * j / 12, top) for j in range(13)] + [(pi, 0.182)]
    previous = None
    for angle, z in arc:
        row = []
        for j in range(9):
            t = tau * j / 8
            side = rad - thick * cos(t - pi * 0.5)
            point = p.p(
                x - side * cos(angle), thick * sin(t - pi * 0.5), z + side * sin(angle)
            )
            sheet = rad - thick * (t - pi)
            uv = (
                (offset - sheet * cos(angle)) / _W,
                (z + 0.024 + sheet * sin(angle)) / H,
            )
            row.append((point, uv))
        if previous:
            for j in range(8):
                corners = previous[j], previous[j + 1], row[j + 1], row[j]
                p.mb.add_quad(
                    *(q[0] for q in corners), paint, uvs=tuple(q[1] for q in corners)
                )
        previous = row


def _casting(p, paint, sections):
    """Eight-sided brake-formed profile, leaving a flat square post front."""
    loops = []
    for z, a, b, k in sections:
        loops.append(
            [
                p.p(x, y, z)
                for x, y in (
                    (a, b - k),
                    (a - k, b),
                    (k - a, b),
                    (-a, b - k),
                    (-a, k - b),
                    (k - a, -b),
                    (a - k, -b),
                    (a, k - b),
                )
            ]
        )
    p.mb.add_loft(loops, paint, cap_start=True, cap_end=True)


def _post(p, paint, terminal):
    # Keep the exact R24 rubber footprint. The plate and sloped socket
    # sit on it, with the four zinc nuts visible around the shoe.
    p.box(0.0, 0.0, -0.004, 0.195, 0.232, 0.014, _GASKET)
    _casting(
        p,
        _SHOE,
        [
            (0.009, 0.094, 0.112, 0.010),
            (0.024, 0.094, 0.112, 0.010),
            (0.03, 0.089, 0.107, 0.008),
        ],
    )
    _casting(
        p,
        paint,
        [
            (0.029, 0.067, 0.068, 0.011),
            (0.045, 0.067, 0.068, 0.011),
            (0.051, 0.061, 0.062, 0.01),
            (0.096, 0.045, 0.045, 0.008),
        ],
    )
    for x in (-0.065, 0.065):
        for y in (-0.082, 0.082):
            p.link(_GASKET, (x, y, 0.029), (x, y, 0.034), 0.014, n=8)
            p.link(_BOLT, (x, y, 0.033), (x, y, 0.047), 0.0105, 0.0095, 6)
    p.box(0.0, 0.0, 0.095, 0.085, 0.085, 0.009, _BOLT)
    hw = 0.038 if terminal else 0.035
    _casting(p, paint, [(0.103, hw, hw, 0.004), (1.069, hw, hw, 0.004)])
    _casting(p, _SHOE, [(1.067, 0.041, 0.041, 0.005), (1.074, 0.041, 0.041, 0.005)])
    _casting(
        p,
        paint,
        [
            (1.073, 0.045, 0.045, 0.006),
            (1.097, 0.045, 0.045, 0.006),
            (1.109, 0.033, 0.033, 0.005),
        ],
    )
    if terminal:
        # A small rolled ring stiffens the last upright at the open ends.
        _casting(p, paint, [(0.303, 0.041, 0.041, 0.005), (0.33, 0.041, 0.041, 0.005)])


def _clamp(p, d, service, paint):
    """A bolted upper strap and lower receiver on the panel side of a post."""
    # The top rail is offset 13 mm towards the parking row in R24.
    # Its narrow clamp ends before the first upright on the removable frame.
    p.box(0.048 * d, -0.013, 0.829, 0.032, 0.031, 0.038, paint)
    p.box(0.068 * d, 0.0, 0.129, 0.069, 0.056, 0.074, paint)
    p.link(_GASKET, (0.067 * d, 0.027, 0.165), (0.067 * d, 0.031, 0.165), 0.012, n=8)
    p.link(_BOLT, (0.067 * d, 0.03, 0.165), (0.067 * d, 0.038, 0.165), 0.009, n=6)
    if service:
        # Independent front retainer, recessed washer and removable pivot pin.
        # Stay inside the shoe envelope, clear of the blue return housings.
        p.box(0.048 * d, 0.033, 0.797, 0.091, 0.011, 0.085, _SHOE)
        p.box(0.049 * d, 0.042, 0.803, 0.085, 0.006, 0.071, paint)
        p.box(0.049 * d, 0.019, 0.809, 0.018, 0.032, 0.058, _SHOE)
        for x in (0.02, 0.069):
            p.link(_BOLT, (x * d, 0.046, 0.838), (x * d, 0.055, 0.838), 0.009, n=6)
        p.link(_BOLT, (0.049 * d, 0.004, 0.794), (0.049 * d, 0.004, 0.882), 0.009, n=8)
        p.link(_SHOE, (0.049 * d, 0.004, 0.881), (0.049 * d, 0.004, 0.892), 0.012, n=8)


def _build():
    frame = MeshBuilder()
    rods = MeshBuilder()
    rng = Random(51041)
    tops = Random(240881)
    posts = panels = hoops = removable = 0
    for run, (start, end) in enumerate(old._RUNS):
        n = round((end - start) / 2.27)
        span = (end - start) / n
        for i in range(n + 1):
            s = start + i * span
            xy = old.yard.xy(s, old._CURB)
            support = _Part(frame, xy, old._GRADE, RJ_BRG)
            _post(
                support,
                _REPAIR if posts in (2, 6, 12, 17, 20) else _ENAMEL,
                i in (0, n),
            )
            posts += 1
            if i == n:
                continue
            panels += 1
            service = run == 2 and i >= n - 2
            removable += int(service)
            paint = _REPAIR if panels in (4, 10, 15, 18) else _ENAMEL
            _clamp(support, 1, service, paint)
            _clamp(
                _Part(frame, old.yard.xy(s + span, old._CURB), old._GRADE, RJ_BRG),
                -1,
                service,
                paint,
            )
            count = round((span - 0.09) / 0.246)
            step = (span - 0.09) / count
            top = tops.uniform(1.042, 1.048)
            rail = _Part(rods, xy, old._GRADE, RJ_BRG)
            thick = rng.uniform(0.0126, 0.0136)
            for k in range(count):
                x = 0.045 + step * (k + 0.5)
                _hoop(rail, x, step * 0.365, top, thick, rng.uniform(0.16, 2.28), paint)
                hoops += 1
    _map_paint(frame)
    for part in (frame, rods):
        _smooth(part)
        share_smooth_vertices(part)
    _append(frame, rods)
    return frame, dict(
        posts=posts, panels=panels, hoops=hoops, removable=removable, measured=False
    )


def finish_cyclefence(scene, folder):
    """Exchange R24 rail parts without changing any R44 return hardware."""
    if scene.get("r51_cyclefence") or not scene.get("r44_docks"):
        return
    root = Path(folder)
    (root / "textures").mkdir(parents=True, exist_ok=True)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    _paint(scene, root)
    chords, pickets = MeshBuilder(), MeshBuilder()
    old._panels(chords, pickets)
    frames, record = _build()
    record["triangle_delta"] = frames.triangle_count - pickets.triangle_count
    if record["triangle_delta"] > 18000:
        raise ValueError("R51 rail budget exceeded")
    for mid, source in ((old._STANDS, pickets), (old._LIFE, chords)):
        spec = specs[mid]
        keep = MeshBuilder(mid)
        remove = _signatures(source)
        _retain(keep, (root / spec["obj_path"]).read_text("utf8"), remove)
        if any(remove.values()):
            raise ValueError(f"Unable to identify the R24 rail on {mid}")
        if mid == old._STANDS:
            _append(keep, frames)
        else:
            # Restore exactly the two existing chords per panel. Only their
            # paint finish and UV change. Keep cabinet and marking data intact.
            chords._faces_by_mat[_ENAMEL] = chords._faces_by_mat.pop(old._WHITE)
            _map_paint(chords)
            _append(keep, chords)
        if (
            len(keep.materials_used) > 60
            or not set(keep.materials_used) <= scene["materials"].keys()
        ):
            raise ValueError(f"R51 missing rail material on {mid}")
        path = f"meshes/{mid}_r51.obj"
        keep.export_obj(root / path)
        spec.update(obj_path=path, materials=keep.materials_used)
        scene.setdefault("r51_meshes", []).append(mid)
    scene["r51_cyclefence"] = record
    view = next(c for c in scene["cameras"] if c["id"] == "DockLine")
    scene["cameras"].append(
        dict(
            view,
            id="RailMouth",
            position_en_m=[*old.yard.xy(153.46, 12.47), 0.0],
            height_above_surface_m=1.48,
            bearing_deg=210.8,
            pitch_deg=-10.2,
            hfov_deg=64.0,
            description="Demountable cycle rail panels and return units looking southwest along the kerb",
        )
    )
