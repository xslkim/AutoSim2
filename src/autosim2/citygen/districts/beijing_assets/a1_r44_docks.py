"""Blue public bicycle pedestals on the outside of the A1 forecourt.

P03b resolves the dark enamel, raised pale lids, slim strips and gaps in
the line. Wear, small service fittings and slot numbers are procedural
interpretations. R24 addresses every slot relative to its front wheel.
The rails, gutter, all parked bikes and both access openings stay in place.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r24_racks as old
from .a1_r06_life import _Part
from .a1_r06_surfaces import _field
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_mall import _retain
from .a1_r25_verge import _surface
from .a1_r27_coach import _append

_COAT = "r44_dock_enamel"
_BADGE = "r44_dock_reader"
_WHITE = "r13_pearl"
_STEEL = "r15_satin"
_RUBBER = "r13_graphite"
_TOE = "r26_cast_iron"
_ALLOY = "r24_cast_zinc"
# Relative to the R24 bike axes (x forward, y left). Move the casing
# 17 mm away from the basket but leave the axle and its track unchanged.
_CX, _CY = 0.544, -0.282


def _slots():
    for bay in range(len(old._STATIONS)):
        for i, (s, r, brg, _, _, occupied) in enumerate(old._front(bay)):
            yield s, r, brg, i + 3 * bay, occupied


def _signatures(mesh):
    xyz = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in mesh._verts]
    return Counter(
        (key, *(xyz[v] for v, _, _ in f)) for key, faces in mesh._faces_by_mat.items() for f in faces
    )


def _without_cases(path, slots):
    """Compare exact OBJ triangles. Keep even the original tyre guides."""
    all_units, tracks = MeshBuilder(), MeshBuilder()
    for s, r, brg, index, _ in slots:
        old._dock(all_units, s, r, brg, index)
        p = _Part(tracks, old.yard.xy(s, r), old._GRADE, brg)
        for side in (-1, 1):
            y = side * 0.048
            p.box(0.515, y, -0.004, 0.443, 0.029, 0.018, _ALLOY)
            p.box(0.536, y, 0.014, 0.367, 0.016, 0.036, _STEEL)
            p.box(0.536, y, 0.050, 0.331, 0.016, 0.006, _RUBBER)
    remove = _signatures(all_units) - _signatures(tracks)
    count = sum(remove.values())
    if count != all_units.triangle_count - tracks.triangle_count:
        raise ValueError("R44 expected the R24 wheel guide pairs")
    kept = MeshBuilder(old._STANDS)
    _retain(kept, path.read_text("utf8"), remove)
    if any(remove.values()):
        raise ValueError("R44 did not find the original R24 dock shells")
    return kept, count


def _enamel(scene, root):
    """Eight wraps, with a UV seam on the service side of the rolled casing."""
    rng = np.random.default_rng(44120)
    w, h = 2048, 1024
    v = (np.arange(h, dtype="f")[:, None] + 0.5) / 512
    u = (np.arange(w, dtype="f")[None, :] + 0.5) / 512
    chart = np.floor(v).astype(int) * 4 + np.floor(u).astype(int)
    palette = np.array(
        [
            (51, 86, 142),
            (64, 108, 159),
            (49, 84, 140),
            (54, 93, 148),
            (45, 82, 137),
            (57, 93, 143),
            (69, 106, 151),
            (49, 88, 140),
        ],
        dtype="f",
    )
    x, y = u % 1.0, 1.0 - v % 1.0
    grain = rng.standard_normal((h, w), dtype="f")
    spread = _field(rng, w, h, 63, 47)
    pinholes = _field(rng, w, h, 537, 271)
    flow = _field(rng, w, h, 710, 32)
    # Directly below the cap, rain gathers in narrow runnels. Heel marks
    # and winter road spray concentrate around the lower return and fork.
    low = np.exp(-y * 11.0)
    dirt = np.clip(
        (1.0 + 0.23 * spread + 0.28 * pinholes) * low
        + 0.26 * np.exp(-(((y - 0.954) / 0.028) ** 2))
        + 0.074 * np.maximum(0.0, flow),
        0.0,
        1.0,
    )
    bleach = np.clip(0.36 + 0.35 * y + 0.19 * spread + 0.055 * flow, 0.02, 1.0)
    scrapes = Image.new("L", (w, h))
    pen = ImageDraw.Draw(scrapes)
    toss = Random(44397)
    for k in range(8):
        x0, y0 = (k % 4) * 512, (k // 4) * 512
        for i in range(83):
            a = toss.randrange(24, 488)
            b = toss.randrange(72, 487) if i % 3 == 0 else toss.randrange(353, 486)
            dx = toss.choice((-1, 1)) * toss.randrange(2, 19)
            dy = toss.randrange(-6, 7)
            pen.line(
                ((a + x0, b + y0), (a + x0 + dx, b + y0 + dy)),
                fill=toss.randrange(68, 239),
                width=toss.choice((1, 1, 2)),
            )
    scar = np.asarray(scrapes, dtype="f") / 255.0
    edge = np.exp(-(((abs((4.0 * x) % 1.0 - 0.5) - 0.45) / 0.048) ** 2))
    chip = np.clip((pinholes + 0.57 * grain + 0.88 * low + 0.62 * edge - 3.13) * 1.91 + scar, 0.0, 1.0)
    base = palette[chart] + (grain * 2.72 + 3.57 * spread + 2.3 * flow)[:, :, None]
    base += (bleach - 0.54)[:, :, None] * np.array([28.0, 22.0, 13.0], dtype="f")
    base += edge[:, :, None] * np.array([7.0, 10.0, 11.0], dtype="f")
    base += (np.array([85.0, 77.0, 69.0], dtype="f") - base) * (0.52 * dirt[:, :, None])
    base += (np.array([161.0, 158.0, 149.0], dtype="f") - base) * chip[:, :, None]
    relief = 0.011 * grain + 0.016 * flow + 0.031 * pinholes - 0.296 * chip + 0.039 * edge
    _surface(
        scene,
        root,
        _COAT,
        base,
        relief,
        107.0 + 13.0 * bleach + 47.0 * dirt - 31.0 * chip + 5.0 * pinholes,
        0.56,
    )
    scene["materials"][_COAT].update(roughness=0.464, metallic=0.112, specular=0.38)


def _labels(scene, root, count):
    """Non-branded white-on-blue slot markers with a small card reader symbol."""
    atlas = Image.new("RGB", (1024, 1024), (36, 49, 64))
    draw = ImageDraw.Draw(atlas)
    white = (210, 218, 215)
    glyphs = ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg", "abcdfg")
    strokes = (
        (0, 0, 1, 0),
        (1, 0, 1, 1),
        (1, 1, 1, 2),
        (0, 2, 1, 2),
        (0, 1, 0, 2),
        (0, 0, 0, 1),
        (0, 1, 1, 1),
    )
    for i in range(count):
        x, y = (i % 8) * 128, (i // 8) * 128
        draw.rounded_rectangle(
            (x + 4, y + 4, x + 123, y + 123), radius=7, fill=(35, 58, 90), outline=(104, 122, 128), width=3
        )
        for j, d in enumerate(f"{i + 1:02d}"):
            for segment in glyphs[int(d)]:
                a, b, c, e = strokes[ord(segment) - 97]
                u = x + 35 + 32 * j
                draw.line((u + 24 * a, y + 16 + b * 24, u + 24 * c, y + 16 + e * 24), white, width=6)
        draw.rounded_rectangle((x + 27, y + 83, x + 53, y + 103), radius=3, width=3, outline=white)
        for r in (8, 15, 22):
            draw.arc((x + 56 - r, y + 93 - r, x + 56 + r, y + 93 + r), -57, 57, fill=white, width=3)
        draw.line((x + 88, y + 91, x + 104, y + 91), fill=(75, 184, 177), width=5)
    path = f"textures/{_BADGE}.png"
    atlas.save(root / path, compress_level=2)
    scene["textures"].append(dict(id=_BADGE, path=path, srgb=True, source="generated"))
    scene["materials"][_BADGE] = dict(
        scene["materials"][_RUBBER],
        base_color=[1.0, 1.0, 1.0],
        texture_id=_BADGE,
        texture_tint_linear=[1.0, 1.0, 1.0],
        roughness=0.41,
        metallic=0.046,
        uv_scale=[1.0, 1.0],
    )


def _octagon(p, z, rx, ry, c):
    return [
        p.p(_CX + x, _CY + y, z)
        for x, y in (
            (-rx, -ry + c),
            (-rx + c, -ry),
            (rx - c, -ry),
            (rx, -ry + c),
            (rx, ry - c),
            (rx - c, ry),
            (-rx + c, ry),
            (-rx, ry - c),
        )
    ]


def _foot(p):
    """Galvanised shoe, resilient bedding and four exposed hex fixings."""
    p.box(_CX, -0.111, -0.002, 0.171, 0.127, 0.018, _ALLOY)
    sole = _octagon(p, -0.003, 0.162, 0.132, 0.014)
    top = _octagon(p, 0.016, 0.161, 0.131, 0.014)
    p.mb.add_loft((sole, top), _TOE, cap_end=True)
    p.mb.add_loft(
        (
            _octagon(p, 0.015, 0.158, 0.128, 0.012),
            _octagon(p, 0.034, 0.157, 0.127, 0.012),
            _octagon(p, 0.038, 0.153, 0.123, 0.011),
        ),
        _STEEL,
        cap_end=True,
    )
    # The flat washer sits outboard of the kick plate, so that the
    # nut and the bevel each cast a small separate contact shadow.
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = _CX + i * 0.134, _CY + j * 0.105
            p.mb.add_cylinder(*p.p(x, y, 0.037), 0.0155, 0.015, 0.005, _TOE, segments=8)
            p.mb.add_cylinder(*p.p(x, y, 0.041), 0.0115, 0.0107, 0.014, _STEEL, segments=6)
    p.mb.add_loft(
        (
            _octagon(p, 0.037, 0.12, 0.106, 0.026),
            _octagon(p, 0.086, 0.12, 0.106, 0.026),
            _octagon(p, 0.093, 0.115, 0.101, 0.025),
        ),
        _STEEL,
        cap_end=True,
    )
    p.mb.add_loft(
        (_octagon(p, 0.092, 0.114, 0.101, 0.022), _octagon(p, 0.102, 0.113, 0.1, 0.021)),
        _RUBBER,
        cap_end=True,
    )


def _case(p, index):
    """Light-coloured rolled edges flank a tall, unobstructed cobalt face."""
    tile = (index * 3 + index // 7) % 8
    left = (tile % 4) * 0.25
    lower = (1 - tile // 4) * 0.5
    u = (0.00, 0.043, 0.25, 0.293, 0.5, 0.543, 0.75, 0.793, 1.0)
    low = _octagon(p, 0.101, 0.11, 0.097, 0.019)
    high = _octagon(p, 0.845, 0.11, 0.097, 0.019)
    for j in range(8):
        k = (j + 1) % 8
        a, b = left + 0.25 * (0.016 + 0.968 * u[j]), left + 0.25 * (0.016 + 0.968 * u[j + 1])
        uv = ((a, lower + 0.008), (b, lower + 0.008), (b, lower + 0.492), (a, lower + 0.492))
        # Preserve one pale rail on each visible return. The separate
        # stainless bead is proud of the outer sheet by three millimetres.
        mat = _WHITE if j in (2, 6) else _COAT
        p.mb.add_quad(low[j], low[k], high[k], high[j], mat, uvs=uv)
    p.box(_CX + 0.078, _CY - 0.098, 0.103, 0.012, 0.005, 0.737, _STEEL)
    p.box(_CX + 0.11, _CY + 0.067, 0.103, 0.005, 0.013, 0.737, _WHITE)
    p.box(_CX - 0.11, _CY - 0.065, 0.103, 0.005, 0.011, 0.737, _STEEL)
    # Door hinge, recessed latch and two exposed service screws on the back.
    p.box(_CX - 0.111, _CY, 0.193, 0.004, 0.117, 0.443, _RUBBER)
    p.box(_CX - 0.114, _CY, 0.198, 0.004, 0.109, 0.433, "r24_faded")
    p.box(_CX - 0.117, _CY, 0.591, 0.005, 0.061, 0.01, _TOE)
    for y in (-0.042, 0.042):
        p.link(_STEEL, (_CX - 0.115, _CY + y, 0.228), (_CX - 0.118, _CY + y, 0.228), 0.0055, n=6)
    # Weather seal, moulded light cap and a brushed card rest.
    p.mb.add_loft(
        (_octagon(p, 0.843, 0.112, 0.099, 0.018), _octagon(p, 0.854, 0.112, 0.099, 0.018)),
        _RUBBER,
        cap_end=True,
    )
    p.mb.add_loft(
        (
            _octagon(p, 0.853, 0.118, 0.102, 0.016),
            _octagon(p, 0.882, 0.118, 0.102, 0.016),
            _octagon(p, 0.893, 0.109, 0.093, 0.015),
        ),
        _WHITE,
        cap_start=True,
        cap_end=True,
    )
    p.mb.add_loft(
        (_octagon(p, 0.892, 0.076, 0.065, 0.009), _octagon(p, 0.899, 0.074, 0.063, 0.009)),
        _RUBBER,
        cap_end=True,
    )
    p.box(_CX, _CY, 0.898, 0.112, 0.092, 0.004, _STEEL)
    # The label wraps within the bezel at full opacity. No transparent decal.
    p.box(_CX + 0.113, _CY - 0.004, 0.689, 0.009, 0.105, 0.117, _WHITE)
    p.mb.add_textured_panel(
        *p.p(_CX + 0.119, _CY - 0.004, 0.7475), 0.093, 0.103, p.az, _BADGE, _RUBBER, 0.005
    )
    # Each triangle has its own OBJ UV indices. Rechart just the front
    # two triangles, so the printed surface is part of the reader itself.
    for face in p.mb._faces_by_mat[_BADGE][-2:]:
        for _, j, _ in face:
            u, v = p.mb._uvs[j - 1]
            p.mb._uvs[j - 1] = (
                (index % 8 + 0.02 + 0.96 * u) / 8.0,
                (7 - index // 8 + 0.02 + 0.96 * v) / 8.0,
            )


def _catch(p, occupied):
    """Low fork, a resilient ring and a short plunger aligned to the R13 hub."""
    p.box(0.537, -0.147, 0.245, 0.139, 0.084, 0.112, _TOE)
    p.box(0.535, -0.109, 0.256, 0.112, 0.015, 0.092, _RUBBER)
    p.link(_STEEL, (0.535, -0.103, 0.303), (0.535, -0.083, 0.303), 0.041, 0.034, n=10)
    p.link(_RUBBER, (0.535, -0.084, 0.303), (0.535, -0.077, 0.303), 0.026, n=8)
    if occupied:
        p.link(_STEEL, (0.535, -0.078, 0.303), (0.535, -0.0685, 0.303), 0.008, n=6)
    else:
        p.link(_TOE, (0.535, -0.078, 0.303), (0.535, -0.075, 0.303), 0.012, n=6)


def _model(slots):
    mb = MeshBuilder()
    for i, (s, r, brg, _, occupied) in enumerate(slots):
        part = _Part(mb, old.yard.xy(s, r), old._GRADE, brg)
        _foot(part)
        _case(part, i)
        _catch(part, occupied)
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def finish_docks(scene, folder):
    """Rebuild the public dock cases in the R24 rack actor, without new vehicles."""
    if scene.get("r44_docks"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == old._STANDS)
    slots = tuple(_slots())
    if not 0 < len(slots) <= 64:
        raise ValueError("R44 dock atlas supports up to 64 stations")
    assembly, removed = _without_cases(root / spec["obj_path"], slots)
    units = _model(slots)
    _append(assembly, units)
    (root / "textures").mkdir(exist_ok=True, parents=True)
    _enamel(scene, root)
    _labels(scene, root, len(slots))
    if len(assembly.materials_used) > 60 or set(assembly.materials_used) - scene["materials"].keys():
        raise ValueError("Missing A1 return stand materials")
    path = f"meshes/{old._STANDS}_r44_docks.obj"
    assembly.export_obj(root / path)
    spec.update(obj_path=path, materials=assembly.materials_used)
    if old._STANDS not in scene.setdefault("r44_meshes", []):
        scene["r44_meshes"].append(old._STANDS)
    view = next(c for c in scene["cameras"] if c["id"] == "BayAcross")
    scene["cameras"].append(
        dict(
            view,
            id="DockLine",
            position_en_m=[*old.yard.xy(123.05, 11.65), 0.0],
            height_above_surface_m=1.71,
            bearing_deg=112.0,
            pitch_deg=-10.6,
            hfov_deg=64.5,
            description="Public return pedestals behind the white curb rail, estimated cyclist view",
        )
    )
    scene["r44_docks"] = dict(
        stations=len(slots),
        occupied=sum(v[-1] for v in slots),
        removed=removed,
        added=units.triangle_count,
        measured=False,
    )
