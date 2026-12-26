"""Han's Plaza, street entrances and window interiors in the existing R09 bays.

Retain the glazing actor, podium, door positions and existing wording. The
mountings, canopy construction and café fit-out are scenic interpretations.
"""

from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font

from .a1_r09_storefront import FRONT, SIDE, STRIP, WOOD, _Face
from .a1_r13_mall import EDGE, NAME, SEAM, SLATE, _retain, _xy
from .roads_streetscape import RJ_BRG
from .station_viaduct import _add_3d_channel_text

MALL = "R14_Hans"
RED, FOLD = "r37_arcade_red", "r37_arcade_fold"
ALLOY, CHAMPAGNE = "r37_arcade_satin", "r37_arcade_brass"
LIGHT, MILK = "r37_arcade_opal", "r37_arcade_milk"

# title, return around the corner, along frontage, original depth and height,
# width/height of the old bitmap, channel depth, old face and mounting rail.
_SIGNS = (
    ("大族广场", False, 71.0, -2.085, 4.06, 4.46, 0.682, 0.056, NAME, "lantern_red"),
    ("大族广场", False, 83.32, 40.6 - FRONT, 17.66, 9.19, 1.87, 0.119, NAME, SLATE),
    ("器物美学", False, 57.6, -0.469, 4.302, 3.64, 0.45, 0.026, STRIP, SEAM),
    ("咖啡", False, 34.3, -0.469, 4.302, 3.64, 0.45, 0.026, STRIP, SEAM),
    ("生活美学", True, 51.3, -0.469, 4.302, 3.64, 0.45, 0.026, STRIP, SEAM),
    ("咖啡", True, 60.8, -0.469, 4.302, 3.64, 0.45, 0.026, STRIP, SEAM),
    ("器物", True, 70.3, -0.469, 4.302, 3.64, 0.45, 0.026, STRIP, SEAM),
)


def _face(mesh, side=False):
    return _Face(mesh, _xy, RJ_BRG, SIDE if side else FRONT, side)


def _legacy():
    """Match the seven channel assemblies only. The upper support frame stays."""
    mb = MeshBuilder()
    for title, side, c, d, z, w, h, depth, face, rail in _SIGNS:
        f = _face(mb, side)
        _add_3d_channel_text(
            mb, *f.at(c, d), z, (f.bearing - 90.0) % 360.0, title, w, h, depth, face, EDGE, rail
        )
    pos = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in mb._verts]
    return Counter(
        (key, *(pos[i] for i, _, _ in tri)) for key, faces in mb._faces_by_mat.items() for tri in faces
    )


def _glyphs():
    """Resolve the same local CJK face used for R13. No font files are shipped."""
    from fontTools.pens.basePen import BasePen
    from fontTools.ttLib import TTFont
    from shapely import Polygon, constrained_delaunay_triangles, orient_polygons
    from shapely.affinity import affine_transform

    class Pen(BasePen):
        def _moveTo(self, p):
            self.path = [p]

        def _lineTo(self, p):
            self.path.append(p)

        def _qCurveToOne(self, a, b):
            start, a, b = map(np.asarray, (self._getCurrentPoint(), a, b))
            for t in (0.2, 0.4, 0.6, 0.8, 1.0):
                self.path.append(start * (1.0 - t) ** 2 + 2 * t * (1 - t) * a + b * t * t)

        def _curveToOne(self, a, b, c):
            start, a, b, c = map(np.asarray, (self._getCurrentPoint(), a, b, c))
            for i in range(1, 9):
                t = i / 8
                self.path.append(
                    start * (1 - t) ** 3 + 3 * t * (1 - t) ** 2 * a + 3 * t * t * (1 - t) * b + t**3 * c
                )

        def _closePath(self):
            if len(self.path) >= 3:
                self.solid = self.solid.symmetric_difference(Polygon(self.path).buffer(0))

        _endPath = _closePath

    font = load_cjk_font(60, "sans_bold")
    if not getattr(font, "path", None):
        return {}
    outlines = {}
    with TTFont(font.path, fontNumber=getattr(font, "index", 0)) as tt:
        gs, cmap = tt.getGlyphSet(), tt.getBestCmap()
        unit = 1.0 / tt["head"].unitsPerEm
        for ch in sorted(set("".join(sign[0] for sign in _SIGNS))):
            if ord(ch) not in cmap:
                return {}
            pen = Pen(gs)
            pen.solid = Polygon()
            gs[cmap[ord(ch)]].draw(pen)
            a, b, c, d = pen.solid.bounds
            normal = affine_transform(
                pen.solid, [unit, 0.0, 0.0, unit, -0.5 * (a + c) * unit, -0.5 * (b + d) * unit]
            )
            shape = orient_polygons(normal.simplify(0.00165))
            outlines[ch] = (shape, constrained_delaunay_triangles(shape))
    return outlines


def _labels(mesh, outlines):
    from shapely.geometry.polygon import orient

    for title, side, c, _, z, w, h, depth, paint, _ in _SIGNS:
        f = _face(mesh, side)
        upper = z > 10.0
        if upper:
            # The preserved rails at r=40.604 carry the large podium lettering.
            mount, em, advance = 40.607 - FRONT, 1.57, 2.18
        elif paint == NAME:
            mount, em, advance = -2.126, 0.594, 0.952
        else:
            mount, em, advance = -0.486, 0.354, 0.623
        cap = mount - depth
        for i, ch in enumerate(title):
            center = c + ((len(title) - 1) * 0.5 - i) * advance
            shape, triangles = outlines[ch]

            def pt(v, d):
                return (*f.at(center - em * v[0], d), z + em * v[1])

            for triangle in triangles.geoms:
                points = orient(triangle, 1.0).exterior.coords[:3]
                mesh.add_triangle(*(pt(p, cap) for p in points), NAME if upper else LIGHT)
                if upper:
                    mesh.add_triangle(*(pt(p, mount) for p in points), SEAM, flip=True)
            for part in getattr(shape, "geoms", [shape]):
                for loop in (part.exterior, *part.interiors):
                    for a, b in zip(loop.coords, loop.coords[1:]):
                        mesh.add_quad(
                            pt(a, mount),
                            pt(b, mount),
                            pt(b, cap),
                            pt(a, cap),
                            EDGE if paint == NAME else CHAMPAGNE,
                        )


def _tray(f, center, d, base, width, height, finish, edge):
    """Folded sheet with a continuous bevel and deep returns into the substrate."""

    def loop(inset, depth):
        half = 0.5 * width - inset
        return [
            (*f.at(center - x, d + depth), base + z)
            for x, z in ((-half, inset), (half, inset), (half, height - inset), (-half, height - inset))
        ]

    face, lip, back = loop(0.009, 0.0), loop(0.0, 0.011), loop(0.0, 0.055)
    f.mb.add_quad(*face, finish)
    for i in range(4):
        j = (i + 1) % 4
        f.mb.add_quad(lip[i], lip[j], face[j], face[i], finish)
        f.mb.add_quad(back[i], back[j], lip[j], lip[i], edge)


def _portals(f, vector):
    # The old red material glows in shade. Use lacquered folded metal over it;
    # keep a single unbroken panel behind the four channel letters.
    box = f.box
    for red, c, width, lip, half in ((True, 71.0, 17.6, -1.86, 5.21), (False, 46.0, 14.0, -2.61, 4.52)):
        edge = FOLD if red else SEAM
        finish = RED if red else ALLOY
        pitch = width / 11
        if vector or not red:
            for i in range(-5, 6):
                if red and abs(i) == 1:
                    continue
                length = (3 if red and not i else 1) * pitch
                _tray(
                    f,
                    c + i * pitch,
                    lip - 0.269,
                    3.679,
                    length - 0.014,
                    0.746 if red else 0.166,
                    finish,
                    edge,
                )
        box(c, lip - 0.246, 3.614, width - 0.012, 0.057, 0.033, ALLOY, True)
        box(c, lip - 0.239, 4.454 if red else 3.871, width - 0.012, 0.064, 0.039, edge, True)
        # Front casing stops above the original stainless toe. Its inner
        # shadow reveal and lapped joint follow the canopy head.
        for sign in (-1, 1):
            x = c + sign * (width * 0.5 - 0.451)
            d = lip * 0.91 - 0.0605
            for low, high in ((0.403, 1.984), (1.995, 3.563)):
                _tray(f, x, d - 0.046, low, 0.85, high - low, finish, edge)
            box(x, d - 0.014, 1.982, 0.846, 0.032, 0.014, edge, True)
            box(x, d - 0.015, 0.397, 0.861, 0.04, 0.021, ALLOY, True)
            box(x, d - 0.016, 3.557, 0.858, 0.043, 0.044, edge, True)
            box(x - sign * 0.439, d * 0.5, 0.416, 0.026, -d + 0.024, 3.144, SEAM)
            box(x - sign * 0.453, d + 0.082, 0.452, 0.015, 0.031, 3.054, ALLOY)
        # Linear louvres sit inside the extant canopy cross ribs. Downlights
        # are recessed between them and stop clear of the glass transoms.
        for i in range(-4, 5):
            x = c + i * pitch
            for j in (-2, -1, 0, 1, 2):
                if not j and not i % 2:
                    continue
                y = lip * (0.5 + j * 0.135)
                box(x, y, 3.538, pitch - 0.089, 0.058, 0.052, ALLOY if j % 2 else SEAM, True)
            if not i % 2:
                f.drum(x, lip * 0.5, 3.531, 0.114, 0.102, 0.056, SEAM, 16, top=False)
                f.drum(x, lip * 0.5, 3.525, 0.092, 0.092, 0.008, LIGHT, 16, top=False)
        # Closure shoes and the paired caps for each of the existing pulls.
        step = half / 4
        for k in range(8):
            x = c - half + step * (k + 0.5)
            pull = x + (-1) ** k * (step * 0.5 - 0.138)
            box(x, -0.064, 2.617, step - 0.084, 0.024, 0.037, ALLOY, True)
            for lo in (0.881, 1.744):
                f.drum(pull, -0.121, lo, 0.028, 0.028, 0.06, CHAMPAGNE, 10)
            for j in (-1, 1):
                box(x + j * (step * 0.5 - 0.119), -0.046, 0.254, 0.11, 0.022, 0.086, ALLOY)
            # A warm pinstripe on each existing safety band, away from handles.
            box(x, -0.026, 1.302, step - 0.094, 0.008, 0.013, CHAMPAGNE)


def _cafe(f):
    """A built-in café wall behind the bench. Nothing on the public apron."""
    width = 9.35
    center = 34.325
    box = f.box
    for i in (-1, 0, 1):
        x = center + i * width * 0.293
        # Offset acoustic boards carry a horizon of brass highlights.
        box(x, 5.274, 1.38, 2.583, 0.151, 2.016, "dark_wood", True)
        for j in range(-7, 8):
            h = 1.19 + 0.48 * (1.0 - (j / 7.0) ** 2)
            box(x + 0.164 * j, 5.154, 1.427, 0.143, 0.098, h, WOOD, True)
            box(x + 0.164 * j, 5.152, 1.425 + h, 0.145, 0.113, 0.031, CHAMPAGNE, True)
        box(x, 5.018, 1.665, 2.31, 0.366, 0.063, CHAMPAGNE, True)
        box(x, 4.861, 1.644, 2.24, 0.036, 0.024, LIGHT, True)
        for k in (-1, 0, 1):
            t = x + 0.583 * k
            h = (0.324, 0.211, 0.425)[(k + i) % 3]
            mat = (MILK, FOLD, ALLOY)[(k - i) % 3]
            f.drum(t, 4.964, 1.728, 0.122, 0.141, h * 0.59, mat, 12, top=False, bottom=False)
            f.drum(t, 4.964, 1.728 + h * 0.59, 0.141, 0.052, h * 0.41, mat, 12, bottom=False, top=False)
            f.drum(t, 4.964, 1.728 + h, 0.052, 0.055, 0.059, mat, 12, bottom=False)
        box(x, 5.058, 3.263, 2.602, 0.316, 0.098, WOOD, True)
        box(x, 4.957, 3.247, 2.49, 0.054, 0.021, LIGHT, True)


def finish_arcade(scene, root):
    if MALL in scene.get("r37_meshes", ()):
        return
    root = Path(root)
    spec = next(item for item in scene["custom_meshes"] if item["id"] == MALL)
    try:
        outlines = _glyphs()
    except ImportError:
        outlines = {}
    mb = MeshBuilder(MALL)
    remove = _legacy() if outlines else Counter()
    count = sum(remove.values())
    _retain(mb, (root / spec["obj_path"]).read_text("utf8"), remove)
    if any(remove.values()):
        raise ValueError("R13 mall channel geometry has changed")
    start = sum(map(len, mb._faces_by_mat.values()))
    if outlines:
        _labels(mb, outlines)
    _portals(_face(mb), bool(outlines))
    _cafe(_face(mb))
    if len(mb.materials_used) > 64:
        raise ValueError("Mall material slot budget exceeded")
    mats = scene["materials"]
    for key, color, metallic, roughness in (
        (RED, [0.676, 0.082, 0.059], 0.234, 0.312),
        (FOLD, [0.374, 0.058, 0.045], 0.287, 0.369),
        (ALLOY, [0.485, 0.503, 0.504], 0.64, 0.349),
        (CHAMPAGNE, [0.654, 0.498, 0.304], 0.559, 0.364),
        (MILK, [0.813, 0.759, 0.668], 0.085, 0.48),
    ):
        mats[key] = dict(mats[SEAM], base_color=color, metallic=metallic, roughness=roughness)
    mats[LIGHT] = dict(mats[STRIP], emissive_strength=0.68, roughness=0.343)
    path = "meshes/R14_Hans_r37_arcade.obj"
    mb.export_obj(root / path)
    spec.update(obj_path=path, materials=mb.materials_used)
    scene.setdefault("r37_meshes", []).append(MALL)
    scene["r37_arcade"] = dict(
        labels=len(_SIGNS) if outlines else 0,
        removed=count,
        added=sum(map(len, mb._faces_by_mat.values())) - start,
    )
