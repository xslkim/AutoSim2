"""A short planted edge by the west approach to the retail court.

The visible winter planting, low pale edging and upright dark directory in
the S06 approach guide the composition. Dimensions, exact position and map
artwork are estimates. Leave the service entrance west of s=14 and the
existing transverse paving band at s=24 clear. All coordinates in RJ metres.
"""

from math import cos, radians, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r17_evergreen as plants
from .a1_r06_greenery import _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r11_shelter import _text
from .a1_r29_portrait import _compact
from .a1_r43_frontcourt import _box
from .roads_streetscape import RJ_BRG

_ID = "R58_PlazaEdge"
_GUIDE = "r58_walk_guide"
_STONE = "r25_kerbstone"
_METAL = "r42_ink_metal"
_DARK = "r16_basalt"
_A, _B, _R = 14.81, 22.64, 28.52
_SIGN = 16.36


def _artwork(scene, root):
    """A diagram of the existing office entry, pickup and planting beds."""
    steel, ink, gold = "#192933", "#233d49", "#bc7541"
    im = Image.new("RGB", (640, 1152), "#dfdfd5")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 640, 175), fill=steel)
    _text(d, (42, 63), "步行导引", 62, "#fffef1")
    _text(d, (44, 131), "PEDESTRIAN GUIDE", 29, "#aebdc2", bold=False)

    # Increasing s is to the left looking in from Rongjing East Street.
    def p(x, y):
        return round(386 - (x - 5) * 12), round(572 - (y - 31) * 12)

    def block(x0, r0, x1, r1, colour):
        d.rectangle((p(x1, r1), p(x0, r0)), fill=colour)

    block(-13, 17, 34, 57, "#f4f3ea")
    block(-13, 46.12, 11.6, 57, "#a2b2b4")
    block(11.6, 43.8, 29, 57, "#a2b2b4")
    block(29, 41.5, 34, 57, "#a2b2b4")
    block(-8.9, 44, -0.4, 46.2, steel)
    block(26, 21.8, 34, 24.3, "#899aa5")
    block(26.8, 27.15, 34, 30.85, "#728977")
    block(_A, 27.61, _B, 29.43, "#728977")
    block(-13, 17, 34, 19.55, "#acb8bc")
    # Continue the office canopy and the existing stone pavement bands
    # through the diagram, leaving the opening between both beds clear.
    block(23.78, 20.4, 24.22, 42, "#d8dad6")
    block(14, 22.91, 34, 23.49, "#d8dad6")
    for x in range(-9, 29, 3):
        z = 46.12 if x < 11 else 43.8
        block(x, z + 1.54, x + 2.75, 54.5, "#b8c4c4")
    d.line((p(-4.65, 44), p(-4.65, 35), p(12.3, 35), p(12.3, 26.7), p(_SIGN, 26.7)), gold, 7)
    d.line((p(_SIGN, 26.7), p(_SIGN, 25.85), p(25.17, 25.85), p(25.17, 21.85)), gold, 7)
    for i, (x, r) in enumerate(((-4.65, 44), (25.17, 21.85))):
        u, v = p(x, r)
        d.ellipse((u - 26, v - 26, u + 26, v + 26), fill=ink)
        _text(d, (u, v), str(i + 1), 29, "white", "mm")
    u, v = p(_SIGN, 26.7)
    d.ellipse((u - 18, v - 18, u + 18, v + 18), fill=gold, outline="white", width=5)
    _text(d, (u + 72, v), "当前位置", 27, ink)
    for i, (name, en) in enumerate((("办公入口", "OFFICE LOBBY"), ("接送区", "PICK-UP"))):
        y = 833 + 165 * i
        d.line((40, y - 46, 600, y - 46), "#97a2a5", 2)
        d.ellipse((45, y - 19, 111, y + 47), fill=ink)
        _text(d, (78, y + 14), str(i + 1), 37, "white", "mm")
        _text(d, (148, y), name, 49, steel)
        _text(d, (150, y + 62), en, 29, ink, bold=False)
    rel = f"textures/{_GUIDE}.png"
    im.save(root / rel, compress_level=3)
    scene["textures"].append(dict(id=_GUIDE, path=rel, srgb=True, source="generated"))
    scene["materials"][_GUIDE] = dict(
        scene["materials"]["r11_stop_guide"], texture_id=_GUIDE, roughness=0.34, emissive_strength=0.127
    )


def _case(mb):
    # Turn the face towards the street approach. The footing is inset in
    # the planting strip and shares neither the soil surface nor the kerb.
    angle = radians(26.0)
    bearing = RJ_BRG - 90 + 26

    def pt(u, d):
        return _point(_SIGN + u * cos(angle) + d * sin(angle), _R + u * sin(angle) - d * cos(angle))

    def trim(u, d, z, w, depth, h, mat):
        mb.add_box(*pt(u, d), z, w, depth, h, mat, bearing_deg=bearing + 90.0, bottom=z > 0.17)

    trim(0.0, 0.0, 0.128, 1.25, 0.536, 0.419, _STONE)
    trim(0.0, 0.0, 0.543, 1.113, 0.319, 0.167, "r15_satin")
    trim(0.0, 0.0, 0.685, 1.091, 0.214, 1.983, _METAL)
    trim(0.0, 0.032, 2.649, 1.153, 0.314, 0.073, "foyer_gunmetal_dark")
    trim(0.0, 0.166, 2.641, 1.141, 0.051, 0.047, "r15_satin")
    for side in (-1, 1):
        trim(0.511 * side, 0.011, 0.686, 0.057, 0.259, 1.958, "foyer_gunmetal_dark")
        for d in (-0.203, 0.203):
            mb.add_cylinder(*pt(side * 0.507, d), 0.544, 0.022, 0.02, 0.021, "r15_satin", segments=6)
    mb.add_textured_panel(*pt(0.0, 0.109), 1.671, 0.967, 1.741, bearing, _GUIDE, _METAL, 0.019)
    for i in range(7):
        trim(0.0, -0.114, 0.859 + i * 0.045, 0.778, 0.026, 0.016, "r15_satin")


def _edge(mb):
    width = _B - _A
    mid = (_A + _B) * 0.5
    # Continuous dark backing under individually jointed granite blocks.
    _box(mb, mid, _R, 0.123, width - 0.105, 1.728, 0.299, _DARK)
    _box(mb, mid, _R, 0.415, width - 0.337, 1.49, 0.024, "r10_soil")
    for side in (-1, 1):
        x = mid + side * (width * 0.5 - 0.094)
        _box(mb, x, _R, 0.146, 0.188, 1.838, 0.389, _STONE)
        _box(mb, x, _R, 0.526, 0.21, 1.859, 0.061, "r15_flame_granite")
        pitch = (width - 0.393) / 7
        for i in range(7):
            x = mid + (i - 3) * pitch
            _box(mb, x, _R + side * 0.837, 0.142, pitch - 0.009, 0.171, 0.394, _STONE)
            _box(mb, x, _R + side * 0.841, 0.528, pitch - 0.006, 0.197, 0.058, "r15_flame_granite")
    # A short, flush run of stone and a slim surface-water channel.
    # Match R15's transverse bands at the passage, stopping before them.
    for i in range(11):
        x = 14.39 + (i + 0.5) * 0.842
        _box(mb, x, 27.256, 0.149, 0.835, 0.319, 0.015, "r15_grey_band")
        _box(mb, x, 27.452, 0.148, 0.837, 0.069, 0.018, _DARK)
        for j in range(4):
            _box(mb, x + (j - 1.5) * 0.212, 27.452, 0.162, 0.018, 0.066, 0.007, "r15_satin")
    for i in range(4):
        _box(mb, 14.524, 27.869 + i * 0.731, 0.146, 0.264, 0.724, 0.018, "r15_grey_band")


def _growth(mb, rng, a, b):
    u = rng.uniform
    # Small winter shrubs and dry seed heads only. Keep the directory
    # clear and the two masked groups well inside the local shadow budget.
    for i in range(round((b - a) / 0.355)):
        x = a + (i + 0.5) * 0.355 + u(-0.052, 0.052)
        if abs(x - _SIGN) < 0.94:
            continue
        for side in (-1, 1):
            y = _R + side * u(0.174, 0.381)
            height = u(0.294, 0.569) + 0.047 * sin(x * 3.3)
            plants._scrub(mb, rng, (*_point(x, y), 0.433), height)
        plants._tussock(
            mb, rng, (*_point(x + u(-0.083, 0.09), _R + u(-0.18, 0.19)), 0.434), u(0.268, 0.576)
        )
    for j in range(4):
        x = a + 0.21 + (b - a - 0.42) * j / 3
        if abs(x - _SIGN) < 0.84:
            continue
        for d in (-0.13, 0.064):
            plants._tussock(mb, rng, (*_point(x + d, _R + u(-0.622, -0.505)), 0.434), u(0.243, 0.415))
    mb._faces_by_mat["r48_spindle"] = mb._faces_by_mat.pop(plants._FAN)


def finish_plazaedge(scene, folder):
    if scene.get("r58_plazaedge") or not scene.get("r56_shelterbelt"):
        return
    root = Path(folder)
    (root / "meshes").mkdir(parents=True, exist_ok=True)
    (root / "textures").mkdir(parents=True, exist_ok=True)
    _artwork(scene, root)
    wall = MeshBuilder(_ID)
    _edge(wall)
    _case(wall)
    parts = [wall]
    rng = Random(58022)
    for i, run in enumerate(((_A + 0.24, 18.84), (18.84, _B - 0.24))):
        group = MeshBuilder(f"{_ID}_Shrubs_{i}")
        _growth(group, rng, *run)
        parts.append(group)
    for mb in parts:
        if not set(mb.materials_used) <= scene["materials"].keys():
            raise ValueError("Missing planted edge materials")
        share_smooth_vertices(mb)
        _compact(mb)
        path = f"meshes/{mb.name}.obj"
        mb.export_obj(root / path)
        solid = mb is wall
        kind = "props" if solid else "vegetation"
        src = "R43_Pickup" if solid else "R43_CourtTree_0"
        template = next(a for a in scene[kind] if a["id"] == src)
        scene["custom_meshes"].append(
            dict(
                id=mb.name,
                obj_path=path,
                materials=mb.materials_used,
                category="prop" if solid else "vegetation",
                source="generated",
            )
        )
        scene[kind].append(
            dict(template, id=mb.name, mesh_id=mb.name, tags=[_ID], material=mb.materials_used[0])
        )
        for tag in ("r58_meshes", "r09_import_normals"):
            scene.setdefault(tag, []).append(mb.name)
    scene["nanite_meshes"].append(_ID)
    scene["r58_plazaedge"] = dict(
        estimated=True,
        triangles=sum(m.triangle_count for m in parts),
        solid=wall.triangle_count,
        shrub_groups=len(parts) - 1,
        masked=sum(len(m._faces_by_mat["r48_spindle"]) for m in parts[1:]),
    )
    cam = next(c for c in scene["cameras"] if c["id"] == "MallPlaneTree")
    scene["cameras"].append(
        dict(
            cam,
            id="PlazaEdge",
            position_en_m=[*_point(20.72, 20.62), 0.0],
            height_above_surface_m=1.773,
            bearing_deg=158.7,
            pitch_deg=-2.8,
            hfov_deg=80.15,
            description="Pedestrian index and the end of the planted court",
        )
    )
