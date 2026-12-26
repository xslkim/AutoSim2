"""An estimated office lobby behind the far tower's existing steel canopy.

x grows to screen right from the centre of the R57 entrance, y is the
distance inside the R36 podium. The lobby and its contents are invented
interior design, with no attribution to an actual tenant or business.
"""

from collections import Counter
from dataclasses import dataclass
from math import cos, radians, sin
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font
from . import a1_r57_courtyard as podium
from .a1_r06_greenery import _point
from .a1_r06_surfaces import _field
from .a1_r13_mall import _retain
from .roads_streetscape import RJ_BRG

_HALL, _SKIN = "R63_LobbyHall", "R63_LobbyDoors"
_TOWER = "R19_A1Crown"
_CLEAR, _SHADED = "r63_door_clear", "r63_door_coat"
_WALL, _DIRECTIONS = "r63_bookmatch", "r63_directions"
_INK, _SATIN, _BRASS = "r42_ink_metal", "r15_satin", "r63_brushed_bronze"
_STONE, _TIMBER = "r63_ivory", "r63_veneer"
_COVE, _LIGHT = "r63_plaster", "foyer_ceiling_warm"
_LEAF = "r63_broadleaf"
_TILE, _MAT = "r63_honed", "r63_mat"
_CENTRE = 119.95
_LINE = 224.0
_FLOOR = 0.179


def _at(x, y, z):
    return (*_point(_CENTRE - x, _LINE + y), z)


def _replace(root, spec):
    """Remove only the exact ordered triangles of both former opaque skins.

    The front quad belongs to the original podium, the grille to R57.
    Reconstruct their signatures independently of the latest tower OBJ:
    R62 has already changed nearly every floor above, including the offices.
    """
    tower = spec["id"] == _TOWER
    old = MeshBuilder()
    if tower:
        old.add_quad(
            _at(-9.94, 0.0, -0.063),
            _at(8.34, 0.0, -0.063),
            _at(8.34, 0.0, 7.2),
            _at(-9.94, 0.0, 7.2),
            "window_dark_glass",
        )
    else:
        podium._entry(podium._Wall(old, _LINE))
    verts = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in old._verts]
    # All eight dummy doors, kick plates, lower stiles, transoms and two
    # threshold luminaires. The main canopy and its five channels stay.
    line = _point(_CENTRE, _LINE)
    a = radians(RJ_BRG)

    def in_door(x, y, z):
        s = (x - line[0]) * sin(a) + (y - line[1]) * cos(a)
        d = (x - line[0]) * cos(a) - (y - line[1]) * sin(a)
        return abs(s) < 3.865 and -0.143 < d < 0.03 and z < 3.87

    cut = Counter(
        (key, *(verts[i] for i, _, _ in tri))
        for key, faces in old._faces_by_mat.items()
        for tri in faces
        if tower or all(in_door(*old._verts[i - 1]) for i, _, _ in tri)
    )
    count = sum(cut.values())
    if count != (2 if tower else 218):
        raise ValueError("Lobby source layout changed")
    mb = MeshBuilder(spec["id"])
    _retain(mb, (root / spec["obj_path"]).read_text("utf8"), cut)
    if any(cut.values()):
        raise ValueError("Unrecognised lobby frontage on " + mb.name)
    if tower:
        # Continue the existing planar mapping up to each jamb and head.
        for lo, r, b, t in (
            (-9.94, -3.79, -0.063, 7.2),
            (3.79, 8.34, -0.063, 7.2),
            (-3.79, 3.79, -0.063, 0.152),
            (-3.79, 3.79, 3.568, 7.2),
        ):
            corners = ((lo, b), (r, b), (r, t), (lo, t))
            mb.add_quad(
                *(_at(x, 0.0, z) for x, z in corners),
                "window_dark_glass",
                uvs=tuple(((x + 9.94) / 3.85, (z + 0.063) / 3.85) for x, z in corners),
            )
    return mb


def _materials(scene, root):
    mats = scene["materials"]
    for key, tint, alpha in (
        (_CLEAR, [0.54, 0.65, 0.674], 0.128),
        (_SHADED, [0.41, 0.54, 0.595], 0.233),
    ):
        mats[key] = dict(
            mats["arch_glass_clear"],
            base_color=tint,
            opacity=alpha,
            roughness=0.069,
            metallic=0.127,
            specular=0.446,
        )

    def lit(key, source, warm, power, **kw):
        mats[key] = dict(mats[source], emissive_color=warm, emissive_strength=power, **kw)

    lit(
        _LEAF,
        _INK,
        [0.262, 0.381, 0.138],
        0.226,
        base_color=[0.153, 0.297, 0.148],
        roughness=0.52,
        metallic=0.0,
        two_sided=True,
    )
    lit(
        _BRASS,
        _INK,
        [0.683, 0.486, 0.276],
        0.071,
        base_color=[0.64, 0.498, 0.318],
        metallic=0.65,
        roughness=0.282,
    )
    lit(
        _COVE,
        _INK,
        [0.946, 0.872, 0.743],
        0.119,
        base_color=[0.728, 0.703, 0.666],
        metallic=0.0,
        roughness=0.69,
    )
    lit(_STONE, "r26_honed_granite", [0.94, 0.824, 0.691], 0.191, texture_tint_linear=[1.18, 1.074, 0.9])
    lit(_TILE, "r26_honed_granite", [0.74, 0.718, 0.68], 0.062, texture_tint_linear=[0.83, 0.8, 0.76])
    lit(_TIMBER, "r61_oiled_ash", [0.899, 0.585, 0.34], 0.174, texture_tint_linear=[0.91, 0.741, 0.624])
    lit(
        _MAT,
        _INK,
        [0.158, 0.181, 0.208],
        0.08,
        base_color=[0.164, 0.179, 0.186],
        roughness=0.892,
        metallic=0.0,
    )

    # Book-matched limestone with natural discontinuities and three broad
    # pools of warm wash. This is only a surface finish on the back wall.
    rng = np.random.default_rng(63038)
    w, h = 512, 512
    y, x = np.mgrid[0:h, 0:w].astype("f")
    u, v = (x + 0.5) / w, (y + 0.5) / h
    bend = _field(rng, w, h, 5, 4) * 0.024 + _field(rng, w, h, 19, 28) * 0.0043
    vein = v + 0.32 * u + bend + 0.033 * np.sin(9.5 * u + 5.0 * v)
    tide = np.sin(67.0 * vein) + 0.48 * np.sin(91.0 * vein)
    rock = 148.0 + 5.2 * tide - 27.0 * np.exp(-(((tide - 0.454) / 0.161) ** 2))
    rock += _field(rng, w, h, 53, 131) * 3.8 + rng.normal(0, 3.7, (h, w))
    rock -= 34.0 * np.exp(-(((vein - 0.82) / 0.008) ** 2))
    joined = np.concatenate((rock, rock[:, ::-1]), axis=1)
    x = np.arange(1024)[None, :] / 1024.0
    wash = sum(np.exp(-(((x - c) / (0.038 + 0.153 * v[:, :1])) ** 2)) for c in (0.176, 0.5, 0.824))
    joined *= 0.84 + (0.27 + 0.55 * wash) * np.exp(-v[:, :1] * 1.64)
    slab = Image.fromarray(np.clip(joined[..., None] * [1.09, 0.945, 0.78], 0, 255).astype("uint8"))
    # Generic concierge and lift directions without tenant names.
    sign = Image.new("RGB", (1024, 160), (35, 45, 50))
    draw = ImageDraw.Draw(sign)
    font = load_cjk_font(79)
    pale = (241, 234, 215)
    for offset, text in ((0, "前 台"), (500, "电 梯")):
        draw.text((offset + 193, 76), text, font=font, anchor="mm", fill=pale)
    draw.line((399, 124, 399, 34), fill=pale, width=11)
    draw.line((361, 72, 399, 32, 437, 72), fill=pale, width=11)
    draw.line((848, 78, 944, 78), fill=pale, width=11)
    draw.line((908, 42, 946, 78, 908, 114), fill=pale, width=11)
    draw.line((507, 29, 507, 126), fill=(146, 133, 108), width=3)
    (root / "textures").mkdir(parents=True, exist_ok=True)
    for key, im, power in ((_WALL, slab, 0.662), (_DIRECTIONS, sign, 0.89)):
        path = "textures/" + key + ".png"
        im.save(root / path, compress_level=2)
        scene["textures"].append(dict(id=key, path=path, srgb=True, source="generated"))
        lit(
            key,
            "r37_window",
            [1.0, 0.969, 0.92],
            power,
            texture_id=key,
            roughness=0.37,
            emissive_textured=True,
        )


@dataclass(frozen=True)
class _Frame:
    """Right-handed frame for the fixed shopfront or a hinged leaf."""

    mb: MeshBuilder
    x: float = 0.0
    y: float = 0.0
    turn: float = 0.0

    def p(self, x, y, z):
        a = radians(self.turn)
        return _at(self.x + x * cos(a) - y * sin(a), self.y + x * sin(a) + y * cos(a), z)

    def box(self, x, y, z, w, d, h, mat, scale=2.0):
        self.mb.add_box(
            *self.p(x, y, z),
            w,
            d,
            h,
            mat,
            bearing_deg=RJ_BRG + 180.0 - self.turn,
            bottom=z > _FLOOR,
            uv_scale_m=scale,
        )

    def face(self, x, y, z, w, h, mat, *, reverse=False):
        self.mb.add_quad(
            *(
                self.p(x + i * w, y, z + j * h)
                for i, j in ((-0.5, 0.0), (0.5, 0.0), (0.5, 1.0), (-0.5, 1.0))
            ),
            mat,
            uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
            flip=reverse,
        )


def _pane(glass, centre, width, low, top, material):
    # Two outward faces 10 mm apart. Only one side is visible at any time,
    # including looking back at the open leaf from inside the hall.
    glass.face(centre, -0.005, low, width, top - low, material)
    glass.face(centre, 0.005, low, width, top - low, material, reverse=True)


def _door(shell, glass, pivot, direction, angle):
    f = _Frame(shell, pivot, 0.061, angle)
    g = _Frame(glass, pivot, 0.061, angle)
    box = f.box
    c = direction * 0.5065
    _pane(g, c, 1.0, 0.268, 2.669, _CLEAR)
    # Thin powder-coated rails, scuffed lower kick and stainless lock stile.
    box(c, 0.0, 0.196, 1.014, 0.068, 0.094, _INK)
    box(c, -0.036, 0.214, 0.982, 0.011, 0.061, _SATIN)
    box(c, 0.0, 2.64, 1.015, 0.067, 0.077, _INK)
    for u in (0.016, 0.99):
        box(direction * u, 0.0, 0.272, 0.047, 0.055, 2.387, _INK)
    for z in (0.177, 2.671):
        shell.add_cylinder(*f.p(0.0, 0.0, z), 0.022, 0.022, 0.066, _SATIN, segments=10)
    # Pulls on both faces; the two legs terminate on patch fittings.
    x = 0.873 * direction
    for side in (-1.0, 1.0):
        shell.add_cylinder(
            *f.p(x, 0.083 * side, 0.803), 0.017, 0.017, 1.156, _SATIN, segments=12, cap_bottom=True
        )
        for z in (0.863, 1.867):
            box(x, 0.043 * side, z, 0.028, 0.086, 0.028, _SATIN)
            box(x, 0.009 * side, z - 0.012, 0.059, 0.016, 0.054, _BRASS)
    _band(f, c, 0.936)


def _band(f, x, w):
    # Two separated sight lines and a stepped end on each safety band.
    for z, h in ((1.22, 0.045), (1.289, 0.012)):
        f.box(x, 0.0, z, w - 0.162, 0.015, h, _COVE)
        for side in (-1.0, 1.0):
            f.box(x + side * (w * 0.5 - 0.032), 0.0, z, 0.047, 0.015, h, _COVE)


def _entrance(shell, glass):
    box = _Frame(shell).box
    # R61's centre lip ends at y=-.022, z=.174. The threshold overlaps
    # the last 26 mm with a 10 mm rise outside and 5 mm inside.
    box(0.0, 0.031, 0.149, 7.614, 0.158, 0.035, _SATIN)
    for x in (-3.752, -2.646, -0.493, 0.493, 2.646, 3.752):
        box(x, 0.049, 0.163, 0.092, 0.162, 3.377, _INK)
        box(x, -0.039, 0.213, 0.026, 0.023, 3.238, _SATIN)
    box(0.0, 0.056, 3.458, 7.593, 0.201, 0.122, _INK)
    box(0.0, 0.026, 2.735, 7.6, 0.223, 0.14, _INK)
    box(0.0, -0.097, 2.757, 7.563, 0.034, 0.059, _SATIN)
    box(0.0, -0.118, 2.764, 7.459, 0.018, 0.022, _LIGHT)
    # Upright glass is carried by the posts. The broad transom panes have
    # a slightly higher tint to pick up the canopy and daylight sky.
    for x, w in ((-3.199, 1.054), (0.0, 0.926), (3.199, 1.054), (-1.5695, 2.091), (1.5695, 2.091)):
        g = _Frame(glass, 0.0, 0.061)
        _pane(g, x, w, 2.845, 3.486, _SHADED)
        if abs(x) < 0.01 or abs(x) > 3.0:
            _pane(g, x, w, 0.29, 2.766, _SHADED)
            box(x, 0.063, 0.18, w + 0.014, 0.114, 0.134, _INK)
            _band(_Frame(shell, 0.0, 0.061), x, w - 0.049)
    for hinge, direction, turn in (
        (-2.589, 1, 0.0),
        (-0.55, -1, 0.0),
        (0.55, 1, 0.0),
        (2.589, -1, 86.0),
    ):
        _door(shell, glass, hinge, direction, turn)
    # Direction strip is mounted on the central fixed bay above eye level.
    box(0.0, 0.026, 2.012, 0.924, 0.082, 0.179, _INK)
    _Frame(shell).face(0.0, -0.019, 2.028, 0.893, 0.14, _DIRECTIONS)


def _room(shell):
    f = _Frame(shell)
    box = f.box
    # Full floor, at 5 mm below the sill, above the old plinth. Soft
    # polished tile joints continue under the interior walk-off mat.
    box(0.0, 4.021, 0.108, 11.82, 7.928, 0.071, _TILE, 3.56)
    for i in range(-4, 5):
        box(i * 1.2, 4.0, 0.175, 0.008, 7.84, 0.007, _MAT)
    for i in range(1, 9):
        box(0.0, i * 0.9, 0.176, 11.62, 0.008, 0.007, _MAT)
    for side in (-1.0, 1.0):
        box(side * 1.575, 1.13, 0.177, 2.184, 1.886, 0.015, _MAT)
        for i in range(14):
            box(side * 1.575, 0.223 + 0.137 * i, 0.19, 2.16, 0.014, 0.005, _INK)
    # A real soffit sits below the R57 canopy channels. The tall returns
    # cover lateral sight lines, including those through the open leaf.
    box(0.0, 4.117, 3.502, 11.93, 8.018, 0.188, _COVE)
    box(0.0, 8.06, 0.148, 11.806, 0.204, 3.444, _INK)
    for side in (-1.0, 1.0):
        box(5.847 * side, 4.008, 0.155, 0.191, 8.03, 3.422, _COVE)
        box(4.8 * side, 0.076, 0.153, 2.081, 0.116, 3.416, _INK)
        box(5.736 * side, 4.067, 0.16, 0.071, 7.929, 0.18, _SATIN)
        # Wall lining over a narrow satin rail and two vertical light slots.
        box(side * 5.72, 4.086, 0.321, 0.081, 7.761, 0.798, _TIMBER)
        box(side * 5.671, 4.086, 1.096, 0.044, 7.742, 0.051, _BRASS)
        for i in range(1, 7):
            y = 0.152 + 1.173 * i
            box(side * 5.746, y, 1.135, 0.028, 0.036, 2.224, _BRASS)
            if i in (2, 5):
                box(side * 5.724, y, 1.488, 0.046, 0.099, 1.324, _INK)
                box(side * 5.684, y, 1.553, 0.057, 0.054, 1.191, _LIGHT)
        x = side * 2.975
        box(x, 2.232, 0.167, 0.534, 0.589, 3.377, _STONE)
        box(x, 2.232, 0.17, 0.564, 0.624, 0.183, _SATIN)
        box(x, 2.232, 3.366, 0.558, 0.605, 0.15, _INK)
        box(x - side * 0.235, 1.931, 0.365, 0.035, 0.035, 2.969, _BRASS)
        for z in (1.322, 2.351):
            box(x, 1.936, z, 0.51, 0.009, 0.011, _SATIN)
        # Short return fins on two faces of the ceiling trough.
        box(4.19 * side, 4.16, 3.371, 3.175, 7.469, 0.166, _TIMBER)
        box(2.577 * side, 4.16, 3.431, 0.084, 7.416, 0.065, _LIGHT)
        box(1.982 * side, 3.814, 3.469, 0.143, 6.616, 0.046, _INK)
        for i in range(4):
            box(1.982 * side, 1.202 + i * 1.681, 3.456, 0.064, 1.211, 0.028, _LIGHT)


def _reception(shell):
    f = _Frame(shell)
    box = f.box
    # A bookmatched feature wall and two slat screens flank the counter.
    box(-0.265, 7.778, 0.154, 5.667, 0.388, 3.4, _TIMBER)
    f.face(-0.265, 7.568, 0.31, 4.061, 3.043, _WALL)
    for x in (-2.303, -1.281, -0.265, 0.751, 1.773):
        box(x, 7.562, 0.294, 0.019, 0.064, 3.064, _BRASS)
    box(-0.265, 7.528, 0.166, 4.104, 0.139, 0.157, _INK)
    box(-0.265, 7.534, 3.342, 4.1, 0.087, 0.052, _LIGHT)
    for side in (-1.0, 1.0):
        for j in range(8):
            box(-0.265 + side * (2.092 + j * 0.102), 7.546, 0.175, 0.067, 0.139, 3.311, _TIMBER)
        box(-0.265 + side * 2.881, 7.883, 0.173, 0.071, 0.205, 3.359, _INK)
        box(-0.265 + side * 2.881, 7.748, 0.217, 0.047, 0.085, 3.176, _LIGHT)
    # Right-hand lift with recessed doors and separate call plate.
    box(4.186, 7.872, 0.174, 3.101, 0.246, 3.237, _STONE)
    box(3.922, 7.713, 0.16, 1.786, 0.194, 2.594, _INK)
    for x in (3.559, 4.285):
        box(x, 7.621, 0.191, 0.719, 0.058, 2.367, _SATIN)
    box(5.026, 7.742, 1.182, 0.119, 0.085, 0.322, _INK)
    box(5.026, 7.693, 1.374, 0.048, 0.023, 0.05, _LIGHT)
    box(3.922, 7.613, 2.634, 0.245, 0.031, 0.048, _LIGHT)
    # A low accessible writing return, full-height main counter and a
    # recessed brass kick. The rib shadows are modelled rather than printed.
    box(-0.666, 5.465, 0.173, 2.495, 0.709, 0.182, _INK)
    box(-0.666, 5.426, 0.334, 2.622, 0.759, 0.848, _TIMBER)
    for j in range(32):
        box(-1.936 + 0.082 * j, 5.038, 0.343, 0.053, 0.071, 0.803, _TIMBER)
    box(-0.666, 5.012, 1.138, 2.659, 0.046, 0.048, _LIGHT)
    box(-0.666, 5.437, 1.168, 2.714, 1.01, 0.131, _STONE)
    box(1.216, 5.463, 0.935, 1.207, 0.893, 0.077, _STONE)
    box(1.721, 5.434, 0.154, 0.098, 0.814, 0.792, _STONE)
    box(1.237, 5.812, 0.173, 0.967, 0.109, 0.775, _TIMBER)
    box(-0.664, 5.074, 0.323, 2.558, 0.079, 0.025, _BRASS)
    # The monitor faces the staff side. Books, a low card reader and a
    # return bench lend scale without populating this inferred building.
    box(-0.92, 5.446, 1.292, 0.251, 0.184, 0.032, _INK)
    box(-0.92, 5.444, 1.301, 0.074, 0.084, 0.215, _INK)
    box(-0.92, 5.413, 1.427, 0.538, 0.049, 0.317, _INK)
    box(-0.92, 5.391, 1.474, 0.144, 0.031, 0.131, _MAT)
    box(-0.078, 5.146, 1.297, 0.153, 0.196, 0.057, _INK)
    box(-0.078, 5.151, 1.345, 0.112, 0.087, 0.013, _COVE)
    box(1.007, 5.245, 1.011, 0.283, 0.292, 0.041, _INK)
    box(1.012, 5.239, 1.051, 0.253, 0.27, 0.017, _COVE)
    # A slim suspended brass oval with a down-facing opal edge.
    for x in (-1.417, 0.797):
        box(x, 5.385, 2.814, 0.014, 0.014, 0.704, _INK)

    def ring(a, r, z):
        return _at(-0.31 + 1.135 * r * cos(a), 5.385 + 0.376 * r * sin(a), z)

    for i in range(40):
        a, b = radians(9 * i), radians(9 * (i + 1))
        for r, z0, z1, mat in ((1.0, 2.841, 2.928, _BRASS), (1.0, 2.806, 2.841, _LIGHT)):
            shell.add_quad(ring(a, r, z0), ring(b, r, z0), ring(b, r, z1), ring(a, r, z1), mat)
        shell.add_quad(
            ring(a, 0.901, 2.806),
            ring(b, 0.901, 2.806),
            ring(b, 1.0, 2.806),
            ring(a, 1.0, 2.806),
            _LIGHT,
        )
        shell.add_quad(
            ring(b, 0.901, 2.928),
            ring(a, 0.901, 2.928),
            ring(a, 1.0, 2.928),
            ring(b, 1.0, 2.928),
            _BRASS,
        )
        shell.add_quad(
            ring(b, 0.901, 2.806),
            ring(a, 0.901, 2.806),
            ring(a, 0.901, 2.928),
            ring(b, 0.901, 2.928),
            _BRASS,
        )


def _planter(shell, x, y, h, seed):
    """Two shade plants in the side bays. Folded leaves start inside the pot."""
    rng = Random(seed)
    for z, r, t, height, key in (
        (0.166, 0.189, 0.196, 0.097, _INK),
        (0.237, 0.19, 0.254, 0.411, _STONE),
        (0.613, 0.251, 0.259, 0.057, _BRASS),
        (0.65, 0.236, 0.235, 0.029, _MAT),
    ):
        shell.add_cylinder(*_at(x, y, z), r, t, height, key, segments=18)
    for j in range(27):
        angle = j * 2.4 + rng.uniform(-0.33, 0.33)
        c, s = cos(angle), sin(angle)
        # More upright in the heart, mature leaves arching towards the rim.
        k = j / 26.0
        lift = h * rng.uniform(0.78, 1.1) * (1.0 - 0.641 * k)
        spread = rng.uniform(0.098, 0.247) + 0.411 * k
        width = rng.uniform(0.067, 0.117)
        curl = rng.uniform(-0.1, 0.1)

        def pt(t, w):
            u = 0.061 + spread * t**1.463
            v = curl * t * t + w * width
            return _at(
                x + u * c - v * s,
                y + u * s + v * c,
                0.644 + lift * (1.49 * t - 0.51 * t * t) - 0.27 * k * t**5 - abs(w) * 0.026,
            )

        prev = None
        for t, w in ((0.0, 0.051), (0.39, 0.103), (0.646, 0.971), (0.853, 0.807), (1.0, 0.044)):
            edge = (pt(t, -w), pt(t, 0.0), pt(t, w))
            if prev:
                for i in (0, 1):
                    shell.add_quad(prev[i], edge[i], edge[i + 1], prev[i + 1], _LEAF, uv_scale_m=0.56)
            prev = edge


def _waiting(shell):
    _planter(shell, -4.217, 1.742, 1.181, 631)
    _planter(shell, 4.92, 3.287, 1.389, 632)
    # Lounge seats facing a small round stone side table, off the main route.
    for i in (-1.0, 1.0):
        box = _Frame(shell, -4.293, 5.408 + i * 0.984, 12.0 * i).box
        box(0.0, 0.0, 0.252, 0.82, 0.827, 0.17, _TIMBER)
        box(0.0, 0.0, 0.405, 0.799, 0.791, 0.211, _MAT)
        box(-0.343, 0.0, 0.592, 0.133, 0.794, 0.463, _MAT)
        for side in (-1.0, 1.0):
            box(0.027, side * 0.369, 0.551, 0.611, 0.079, 0.237, _TIMBER)
            for x in (-0.316, 0.316):
                box(x, side * 0.337, 0.168, 0.047, 0.046, 0.129, _INK)
    for z, r, h, key in (
        (0.173, 0.201, 0.043, _INK),
        (0.206, 0.034, 0.399, _BRASS),
        (0.589, 0.373, 0.061, _STONE),
    ):
        shell.add_cylinder(*_at(-3.922, 5.374, z), r, r, h, key, segments=18, cap_bottom=True)


def finish_lobbyhall(scene, folder):
    if scene.get("r63_lobbyhall") or not scene.get("r61_officecourt"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if any(k in specs for k in (_HALL, _SKIN)) or any(
        c["id"] == "DeskApproach" for c in scene["cameras"]
    ):
        raise ValueError("Lobby mesh or view ID already used")
    tower, front = (_replace(root, specs[uid]) for uid in (_TOWER, podium._ID))
    shell, glass = MeshBuilder(_HALL), MeshBuilder(_SKIN)
    _materials(scene, root)
    _entrance(shell, glass)
    _room(shell)
    _reception(shell)
    _waiting(shell)
    actor = next(a for a in scene["buildings"] if a["id"] == podium._ID)
    for mb in (tower, front, shell, glass):
        clear = mb is glass
        slots = mb.materials_used
        if not 0 < len(slots) <= 64 or any(
            bool(scene["materials"][key].get("translucent_glass")) != clear for key in slots
        ):
            raise ValueError("Unexpected lobby material routing on " + mb.name)
        if mb.name not in specs:
            specs[mb.name] = dict(id=mb.name, category="building", source="generated")
            scene["custom_meshes"].append(specs[mb.name])
            scene["buildings"].append(
                dict(
                    actor,
                    id=mb.name,
                    mesh_id=mb.name,
                    tags=[_HALL],
                    material=slots[0],
                    cast_shadow=not clear,
                )
            )
            scene["r09_import_normals"].append(mb.name)
            if not clear:
                scene["nanite_meshes"].append(mb.name)
        path = f"meshes/{mb.name}_r63_hall.obj"
        mb.export_obj(root / path)
        specs[mb.name].update(obj_path=path, materials=slots)
        scene.setdefault("r63_meshes", []).append(mb.name)
    scene["r63_lobbyhall"] = dict(
        estimated=True,
        depth_m=7.96,
        width_m=11.5,
        doors=4,
        open_deg=86.0,
        retained_canopy=True,
        solid=shell.triangle_count,
        glass=glass.triangle_count,
    )
    cam = next(c for c in scene["cameras"] if c["id"] == "LobbyPath")
    scene["cameras"].append(
        dict(
            cam,
            id="DeskApproach",
            position_en_m=list(_at(1.374, -5.7, 0.0)),
            bearing_deg=138.7,
            height_above_surface_m=1.706,
            pitch_deg=1.12,
            hfov_deg=77.8,
            focus_id=_HALL,
            description="Entry threshold, hinged glass leaf and estimated reception hall",
        )
    )
