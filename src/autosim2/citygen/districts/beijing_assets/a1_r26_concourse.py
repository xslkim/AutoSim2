"""R26, A1 entrance detail in the existing R02 concourse envelope.

x is depth from the portal face. y is right when looking inside. The gate
locations, sign boards and jambs come from the existing scene. Finishes and
details inside the entrance are original visual estimates. This is not a
survey of the station interior. No new transit or directional text is added.
"""

from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r15_station import FWD, RIGHT, ST_CENTER, ST_BRG, SHELL, _local
from .street_life import _add_tube_3d

_FLOOR = "r26_honed_granite"
_EDGE = "r26_granite_band"
_STEEL = "foyer_stainless_gate"
_SATIN = "r15_satin"
_GUN = "foyer_gunmetal_dark"
_BASE = "foyer_plinth_kickplate"
_COLUMN = "foyer_column_beige_shaded"
_INOX = "foyer_stainless_interior"
_FROST = "r09_mall_shade"
_GLOW = "foyer_ceiling_warm"
_RED = "foyer_paddle_crimson"
_GLASS = "arch_glass_clear"
_BLUE = "r12_lens"
_METAL = "igu_spacer_silver"
_FACE = -60.60
_Z = 0.76


def _p(x, y, z):
    return (
        ST_CENTER[0] + (x + _FACE) * FWD[0] + y * RIGHT[0],
        ST_CENTER[1] + (x + _FACE) * FWD[1] + y * RIGHT[1],
        z,
    )


def _floor_texture(scene, folder):
    """Six by six honed granite slabs, softer scuffs at the stone joints."""
    n = 1024
    y, x = np.mgrid[:n, :n].astype("f") * 6 / n
    rng = np.random.default_rng(2607)

    def field(size):
        a = rng.normal(size=(size, size)).astype("f")
        return np.asarray(Image.fromarray(a).resize((n, n), Image.Resampling.BICUBIC))

    grit = field(n)
    chips = field(688)
    edge = np.minimum(0.5 - np.abs(x % 1 - 0.5), 0.5 - np.abs(y % 1 - 0.5))
    joint = np.clip((0.007 - edge) / 0.005, 0, 1)
    bevel = np.clip((0.016 - edge) / 0.013, 0, 1)
    offset = field(6)[::171, ::171][y.astype(int), x.astype(int)]
    grain = 6.6 * grit + 6.2 * chips + 2.7 * field(54) - 21.0 * np.maximum(chips - 1.16, 0)
    rgb = (grain + offset * 3.8 - 39 * joint - 8 * bevel)[..., None] + np.array([138.0, 136.0, 128.0])
    rough = 0.342 + 0.037 * field(12) + 0.04 * grit + 0.143 * joint + 0.047 * bevel
    dy, dx = np.gradient(8.0 * bevel + 0.027 * grain)
    norm = np.stack((127.5 + 4.6 * dx, 127.5 - 4.6 * dy, 255 - 0.105 * (dx * dx + dy * dy)), 2)

    def store(key, data, srgb):
        rel = f"textures/{key}.png"
        Image.fromarray(np.clip(np.rint(data), 0, 255).astype("uint8")).save(folder / rel, compress_level=1)
        scene["textures"].append(dict(id=key, path=rel, srgb=srgb, source="generated"))
        return key

    m = scene["materials"]
    m[_FLOOR] = dict(
        m["foyer_floor_granite_shaded"],
        uv_scale=[1.0, 1.0],
        texture_tint_linear=[1.0, 1.0, 1.0],
        specular=0.466,
        roughness=0.352,
        texture_id=store(_FLOOR + "_rgb", rgb, True),
        normal_texture_id=store(_FLOOR + "_n", norm, False),
        roughness_texture_id=store(_FLOOR + "_r", np.repeat((255 * rough)[..., None], 3, axis=2), False),
    )
    m[_EDGE] = dict(m[_FLOOR], texture_tint_linear=[0.32, 0.356, 0.375])


def _cut_floor(scene, folder):
    """There are two coincident tops at z=.760: station plinth and foyer slab.

    Cut only the four original top triangles. Interpolate the original UVs
    on the plinth perimeter. Replace the exact inner rectangle at its original
    walking height so neither passenger's soles sink into a raised decal.
    """
    source = next(k for k in scene["custom_meshes"] if k["id"] == SHELL)
    old = MeshBuilder(SHELL)
    _retain(old, (folder / source["obj_path"]).read_text(encoding="utf8"), Counter())
    q = _local(old)
    q[:, 0] -= _FACE
    q[:, 1] *= -1
    q = np.round(q, 4)
    for mat, bounds in (
        ("foyer_floor_granite_shaded", (1.65, 16.05, -5.9, 5.8)),
        ("plaza_granite_light", (-1.6, 122.8, -10.6, 12.1)),
    ):
        a, b, ymin, r = bounds
        faces = old._faces_by_mat[mat]
        p = q[np.asarray(faces)[:, :, 0] - 1]
        cut = ((p.min(1) == [a, ymin, _Z]) & (p.max(1) == [b, r, _Z])).all(1)
        if cut.sum() != 2:
            raise ValueError(f"Unexpected A1 plinth top in {mat}")
        old._faces_by_mat[mat] = [t for t, k in zip(faces, cut) if not k]
    tri = faces[np.flatnonzero(cut)[0]]
    coords = np.array([(*q[i - 1, :2], 1.0) for i, _, _ in tri])
    mapping = np.linalg.solve(coords, np.array([old._uvs[t - 1] for _, t, _ in tri]))
    for a, b, ymin, r in (
        (-1.6, 1.65, -10.6, 12.1),
        (16.05, 122.8, -10.6, 12.1),
        (1.65, 16.05, -10.6, -5.9),
        (1.65, 16.05, 5.8, 12.1),
    ):
        xy = ((a, r), (b, r), (b, ymin), (a, ymin))
        uv = tuple(tuple(np.array((x, y, 1.0)) @ mapping) for x, y in xy)
        old.add_quad(*(_p(x, y, _Z) for x, y in xy), "plaza_granite_light", uvs=uv)
    rel = "meshes/rongjing_station_r26.obj"
    old.export_obj(folder / rel)
    source.update(obj_path=rel, materials=old.materials_used)
    scene.setdefault("r26_meshes", []).append(SHELL)
    return next(p for p in scene["landmarks"] if p["mesh_id"] == SHELL)["position_en_m"]


class _Hall:
    def __init__(self, opaque, panes):
        self.mb, self.panes = opaque, panes

    def box(self, x, y, z, length, w, h, mat):
        self.mb.add_box(*_p(x, y, z), length, w, h, mat, bearing_deg=ST_BRG, bottom=True, uv_scale_m=1.9)

    def tube(self, a, b, r, mat):
        _add_tube_3d(self.mb, _p(*a), _p(*b), r, mat, sides=9)

    def floor(self):
        # Granite border courses and a flush cross band just past the track.
        xs = (1.65, 2.036, 2.19, 4.324, 4.42, 9.97, 10.076, 16.05)
        ys = (-5.9, -3.579, -3.433, 0.188, 0.296, 3.382, 3.506, 5.8)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            for j, (ymin, r) in enumerate(zip(ys, ys[1:])):
                edge = i in (1, 3, 5) or j in (1, 5) or (j == 3 and i >= 3)
                xy = ((a, r), (b, r), (b, ymin), (a, ymin))
                uv = tuple(((x - 2.19) / 4.8, (0.19 - y) / 4.8) for x, y in xy)
                self.mb.add_quad(*(_p(x, y, _Z) for x, y in xy), _EDGE if edge else _FLOOR, uvs=uv)
        # Ribbed entrance mat to the outside of the old steel threshold.
        box = self.box
        box(0.988, 0.0, 0.759, 0.995, 5.975, 0.009, _INOX)
        box(0.988, 0.0, 0.768, 0.942, 5.912, 0.006, _BASE)
        for j in range(24):
            box(0.547 + j * 0.0384, 0.0, 0.773, 0.012, 5.897, 0.003, _GUN)
        for y in (-1.48, 0.0, 1.48):
            box(0.988, y, 0.774, 0.94, 0.009, 0.003, _INOX)
        for x in (1.799, 1.973):
            box(x, 0.0, 0.771, 0.016, 7.958, 0.005, _STEEL)
        for k in range(-5, 6):
            y = k * 0.691
            self.mb.add_cylinder(*_p(1.895, y, 0.771), 0.013, 0.012, 0.004, _INOX, segments=8)

    def door(self, side):
        # Glass leaves parked against the open accordion stacks. The nearer
        # hand grip remains outside |y|=3.3 m. Keep the reader clear on +y.
        box, tube = self.box, self.tube
        y = side * 3.526
        for a in (2.101, 3.118):
            box(a, y, 0.788, 0.059, 0.076, 2.323, _SATIN)
            box(a, y - side * 0.041, 0.838, 0.022, 0.016, 2.189, _STEEL)
        for z, h in ((0.802, 0.135), (3.018, 0.101)):
            box(2.608, y, z, 1.079, 0.083, h, _INOX)
            box(2.608, y - side * 0.044, z + 0.023, 1.006, 0.014, 0.023, _STEEL)
        for s in (-1, 1):
            v = y + s * 0.006
            self.panes.add_quad(
                _p(2.13, v, 0.927),
                _p(3.089, v, 0.927),
                _p(3.089, v, 3.023),
                _p(2.13, v, 3.023),
                _GLASS,
                flip=s < 0,
            )
            box(2.608, y + s * 0.008, 1.974, 0.952, 0.003, 0.043, _FROST)
            x = 2.915
            tube((x, y + s * 0.107, 1.465), (x, y + s * 0.107, 2.124), 0.016, _STEEL)
            for z in (1.523, 2.062):
                tube((x, y + s * 0.008, z), (x, y + s * 0.107, z), 0.013, _SATIN)
                tube((x, y + s * 0.006, z), (x, y + s * 0.017, z), 0.028, _INOX)
        for z in (0.897, 2.804):
            box(2.067, y, z, 0.157, 0.119, 0.118, _SATIN)
            self.mb.add_cylinder(*_p(2.019, y, z - 0.025), 0.029, 0.029, 0.172, _STEEL, segments=12)
            for t in (0.018, 0.082):
                tube((2.101, y - side * 0.059, z + t), (2.101, y - side * 0.065, z + t), 0.009, _GUN)
        box(2.22, y, 3.092, 0.411, 0.114, 0.076, _GUN)
        tube((2.315, y, 3.131), (2.219, y + side * 0.211, 3.154), 0.014, _SATIN)
        tube((2.219, y + side * 0.211, 3.154), (1.919, y + side * 0.211, 3.145), 0.013, _SATIN)
        box(1.928, y + side * 0.211, 3.118, 0.065, 0.082, 0.074, _SATIN)
        # Door-stop shoe and jamb cladding, mounted outside the clear strip.
        box(2.099, y, 0.76, 0.208, 0.146, 0.035, _STEEL)
        box(0.86, side * 3.987, 0.77, 1.552, 0.022, 0.123, _SATIN)
        for x in (0.182, 0.483, 1.202, 1.591):
            box(x, side * 3.972, 0.788, 0.012, 0.013, 0.085, _GUN)
        box(0.86, side * 4.001, 2.342, 1.584, 0.021, 0.016, _INOX)

    def column(self):
        box, tube = self.box, self.tube
        # Existing 760 mm square column has a recessed plinth and sign faces.
        box(4.32, 0.87, 0.76, 0.806, 0.806, 0.022, _GUN)
        box(4.32, 0.87, 0.781, 0.772, 0.772, 0.107, _SATIN)
        box(4.32, 0.87, 0.879, 0.788, 0.788, 0.028, _INOX)
        for a in (-1, 1):
            x = 4.32 + a * 0.376
            for b in (-1, 1):
                y = 0.87 + b * 0.376
                box(x, y, 0.905, 0.024, 0.024, 3.088, _INOX)
                tube((3.935, y, 0.828), (3.927, y, 0.828), 0.012, _GUN)
        # Thin steel frames on existing plaques, outside the printed area.
        for z, w, h in ((2.64, 0.46, 0.72), (2.0, 0.22, 0.28), (1.6, 0.28, 0.34)):
            for side in (-1, 1):
                box(3.923, 0.91 + side * (w * 0.5 + 0.007), z - h * 0.5, 0.034, 0.014, h, _INOX)
                box(3.923, 0.91, z + side * (h * 0.5 + 0.007) - 0.007, 0.034, w + 0.028, 0.014, _INOX)
        box(4.32, 0.87, 3.922, 0.797, 0.797, 0.074, _BASE)
        box(4.32, 0.87, 3.903, 0.782, 0.782, 0.021, _INOX)
        box(3.775, 1.22, 3.996, 0.032, 2.221, 0.044, _SATIN)

    def faregates(self):
        box, tube = self.box, self.tube
        for i, y in enumerate((-3.10, -2.32, -1.54, -0.76)):
            box(5.42, y, 0.76, 1.416, 0.229, 0.021, _BASE)
            box(5.42, y, 0.811, 1.366, 0.214, 0.016, _STEEL)
            box(4.64, y, 1.286, 0.039, 0.148, 0.171, _GUN)
            box(4.611, y, 1.232, 0.013, 0.108, 0.126, _BASE)
            for s in (-1, 1):
                tube(
                    (4.601, y - s * 0.031, 1.262),
                    (4.601, y + s * 0.031, 1.328),
                    0.007,
                    "r18_signal_red_edge",
                )
                tube((4.695, y + s * 0.111, 1.731), (6.114, y + s * 0.111, 1.731), 0.009, _STEEL)
                b = y + s * 0.106
                for a in (4.81, 5.119, 5.424, 6.026):
                    box(a, b, 0.829, 0.008, 0.006, 0.846, _GUN)
                for a in range(7):
                    box(5.68, b, 0.967 + a * 0.026, 0.219, 0.005, 0.012, _BASE)
                if (s > 0 and i < 3) or (s < 0 and i > 0):
                    # Attach the pre-existing red flaps to both side pivots.
                    box(5.26, b + s * 0.006, 0.944, 0.092, 0.024, 0.69, _BASE)
                    box(5.26, y + s * 0.318, 1.0, 0.047, 0.021, 0.58, _RED)
                    box(5.26, y + s * 0.221, 1.578, 0.045, 0.212, 0.01, _RED)
            # Inclined tap pad with an inset smoked cover and sensor slit.
            box(4.914, y, 1.765, 0.257, 0.191, 0.048, _SATIN)
            corners = ((4.778, y + 0.0975), (5.049, y + 0.0975), (5.049, y - 0.0975), (4.778, y - 0.0975))
            bottom = [_p(a, b, 1.784) for a, b in corners]
            top = [_p(a, b, 1.814 + (a - 4.79) * 0.134) for a, b in corners]
            for k in range(4):
                self.mb.add_quad(bottom[k - 1], bottom[k], top[k], top[k - 1], _GUN)
            self.mb.add_quad(*bottom, _GUN, flip=True)
            self.mb.add_quad(*top, _GUN)

            def incline(x, v, z, length, w, mat):
                xy = ((x, v + w / 2), (x + length, v + w / 2), (x + length, v - w / 2), (x, v - w / 2))
                self.mb.add_quad(*(_p(a, b, z + (a - 4.79) * 0.134) for a, b in xy), mat)

            incline(4.794, y, 1.817, 0.184, 0.155, _BLUE)
            incline(4.996, y, 1.817, 0.013, 0.099, _FROST)
            box(5.915, y, 1.769, 0.285, 0.174, 0.008, _SATIN)
            box(5.932, y, 1.776, 0.181, 0.12, 0.005, _BLUE)
        for y in (-0.64, -0.08):
            self.mb.add_cylinder(*_p(5.12, y, 0.76), 0.048, 0.039, 0.027, _STEEL, segments=12)
        tube((5.12, -0.65, 1.743), (5.12, 0.09, 1.743), 0.024, _STEEL)

    def ceiling(self):
        box, tube = self.box, self.tube
        # Continue the original CCTV bracket to the slab.
        tube((3.65, -0.46, 3.399), (3.65, -0.46, 4.149), 0.022, _INOX)
        self.mb.add_cylinder(*_p(3.65, -0.46, 4.09), 0.056, 0.08, 0.07, _SATIN, segments=12)
        self.mb.add_cylinder(*_p(3.65, -0.46, 2.612), 0.04, 0.068, 0.049, _GUN, segments=12)
        for x, y, w, z, h in ((4.65, -1.48, 2.12, 2.53, 0.36), (5.85, -1.52, 1.48, 2.29, 0.22)):
            for s in (-1, 1):
                v = y + s * (w / 2 - 0.26)
                box(x, y + s * (w / 2 + 0.009), z - 0.018, 0.09, 0.018, h + 0.036, _SATIN)
                box(x, y, z + h if s > 0 else z - 0.018, 0.09, w, 0.018, _SATIN)
                if x > 5:  # the wider sign already has its pair of rods
                    tube((x, v, z + h), (x, v, 4.15), 0.015, _GUN)
                box(x, v, 4.057, 0.122, 0.095, 0.098, _SATIN)
        # Set flush lights under the existing ceiling grid and dropped soffit.
        for x, y, z, n in (
            (4.506, -3.659, 4.025, 5),
            (4.62, 3.104, 4.025, 5),
            (7.879, -2.619, 3.063, 3),
            (7.879, -4.074, 3.063, 3),
        ):
            box(x, y, z + 0.014, n * 0.806, 0.203, 0.124, _SATIN)
            box(x, y, z + 0.005, n * 0.806 - 0.038, 0.177, 0.035, _BASE)
            for i in range(n):
                xx = x + (i - (n - 1) * 0.5) * 0.806
                box(xx, y, z, 0.778, 0.133, 0.009, _GLOW)
                box(xx, y, z - 0.004, 0.777, 0.008, 0.008, _FROST)

    def lining(self):
        box, tube = self.box, self.tube
        # Framed stone linings on the shadowed left and end walls. Keep the
        # old sign and booth, adding backing for the suspended notice panels.
        box(5.88, -5.173, 0.76, 7.66, 0.097, 3.39, _GUN)
        box(9.629, -2.28, 0.76, 0.107, 3.68, 2.406, _GUN)
        for start, end in ((0.906, 1.779), (1.793, 2.768), (2.818, 3.118), (3.131, 4.069)):
            for i in range(9):
                box(2.477 + i * 0.848, -5.111, start, 0.84, 0.04, end - start, _COLUMN)
            if start < 3.123:
                for i in range(4):
                    box(9.559, -3.657 + i * 0.918, start, 0.911, 0.045, end - start, _COLUMN)
        box(5.874, -5.1, 0.76, 7.658, 0.095, 0.146, _SATIN)
        box(9.541, -2.28, 0.76, 0.091, 3.68, 0.146, _SATIN)
        box(5.874, -5.087, 2.779, 7.659, 0.027, 0.021, _FROST)
        box(9.491, -1.25, 2.015, 0.319, 0.584, 0.059, _BASE)
        box(9.503, -1.35, 1.494, 0.116, 0.564, 0.062, _BASE)
        # Cable closet closes the 1 m gap beyond the end of the old wall.
        box(9.667, -4.618, 0.76, 0.168, 1.087, 2.404, _GUN)
        box(9.566, -4.618, 0.816, 0.041, 0.932, 2.187, _SATIN)
        box(9.532, -4.277, 1.621, 0.053, 0.046, 0.198, _INOX)
        for i in range(7):
            box(9.542, -4.618, 1.004 + i * 0.034, 0.018, 0.659, 0.014, _BASE)
        for x in (3.244, 5.597, 8.07):
            box(x, -5.079, 2.858, 1.445, 0.046, 0.214, _SATIN)
            for i in range(6):
                box(x, -5.054, 2.876 + i * 0.032, 1.405, 0.028, 0.019, _GUN)
        # Side service doors, staying clear of the notice and latch stiles.
        for y in (3.91, 4.83):
            box(7.569, y, 0.812, 0.035, 0.652, 0.192, _SATIN)
            box(7.568, y, 2.775, 0.027, 0.644, 0.154, _BASE)
            box(7.542, y - 0.238, 1.605, 0.078, 0.064, 0.222, _INOX)
            tube((7.514, y - 0.23, 1.71), (7.453, y - 0.23, 1.71), 0.021, _STEEL)
            tube((7.453, y - 0.23, 1.71), (7.453, y - 0.104, 1.71), 0.014, _STEEL)
            for z in (1.096, 2.544):
                self.mb.add_cylinder(*_p(7.45, y + 0.325, z), 0.019, 0.019, 0.13, _INOX, segments=8)


def finish_concourse(scene, folder):
    """Apply after R25. Keep the R20 actor translation on all new local parts."""
    if any(p["id"] == "R26_Concourse" for p in scene["custom_meshes"]):
        return
    root = Path(folder)
    shift = _cut_floor(scene, root)
    _floor_texture(scene, root)
    opaque, glass = MeshBuilder("R26_Concourse"), MeshBuilder("R26_DoorGlass")
    hall = _Hall(opaque, glass)
    hall.floor()
    for sign in (-1, 1):
        hall.door(sign)
    hall.column()
    hall.faregates()
    hall.ceiling()
    hall.lining()
    for mb in (opaque, glass):
        rel = f"meshes/{mb.name}.obj"
        mb.export_obj(root / rel)
        scene["custom_meshes"].append(
            dict(id=mb.name, obj_path=rel, category="prop", materials=mb.materials_used, source="generated")
        )
        scene["props"].append(
            dict(
                id=mb.name,
                mesh_id=mb.name,
                kind="mesh",
                category="props",
                position_en_m=list(shift),
                size_m=[1.0, 1.0, 1.0],
                bearing_deg=90.0,
                pitch_deg=0.0,
                roll_deg=0.0,
                material=mb.materials_used[0],
                source="generated",
                cast_shadow=mb is opaque,
                material_overrides={},
                tags=[mb.name],
            )
        )
        scene["r26_meshes"].append(mb.name)
        scene.setdefault("r09_import_normals", []).append(mb.name)
    scene.setdefault("nanite_meshes", []).append(opaque.name)
    for x, y, z, reach, temp, power in (
        (5.06, -3.66, 3.76, 3.83, 4650, 310),
        (7.42, -2.62, 2.942, 3.25, 4300, 270),
    ):
        pos = [a + b for a, b in zip(_p(x, y, z), shift)]
        scene.setdefault("r09_local_lights", []).append(
            dict(position_en_m=pos, radius_m=reach, kelvin=temp, lumens=power)
        )
