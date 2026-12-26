"""R59 station-facing returns of the Han's Plaza podium.

S02 shows pale continuous folded courses above staggered smoke-blue ribbons.
S01, S04 and S06 distinguish these from the signed front and the stepped
glazed corner. The two existing setbacks, glazing apertures, roof and retail
floor stay in place. Panel profiles and finishes are scenic estimates.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r22_mall as near
from . import a1_r28_return as far
from .a1_r09_storefront import _Face
from .a1_r13_mall import SEAM, _retain, _xy
from .a1_r15_station import _texture
from .a1_r51_pierglass import _CUT, _PITCH, _TURN
from .a1_r53_mallveil import _pressure
from .roads_streetscape import RJ_BRG

_PEARL, _ZINC, _BONE = "r59_pearl", "r59_zinc", "r59_eggshell"
_SHADOW, _REVEAL, _LIP = "r59_fold", "r59_rebate", "r59_edge"
_PANE = ("r59_bronze_slate", "r59_slate", "r59_steel_blue", "r59_lowiron")
_START = 41.19+6*(58.-41.19)/14.


class _OldPanel(MeshBuilder):
    """The R22 pressed return only, between the shoe and coping."""

    def add_box(self, cx, cy, z0, length, width, height, material, **kw):
        # Keep the full-height backing and corner posts, soffit and parapet.
        if z0 >= 5.074 and z0+height < 20.602:
            super().add_box(cx, cy, z0, length, width, height, material, **kw)


class _OldBand(_Face):
    """Complement of the bays already replaced in the R51 corner."""

    def box(self, t, d, z, length, depth, height, material, underside=False):
        if t >= _TURN-.001 and z >= 4.76 and length < 2. and height < 12.:
            super().box(t, d, z, length, depth, height, material, underside)


def _signature(mid):
    if mid == near._ACTOR:
        old = _OldPanel()
        near._station_side(old)
    else:
        old = MeshBuilder()
        far._facade(_OldBand(old, _xy, RJ_BRG, far._X1, True), far._Y0, 52, _PITCH)
    pos = [None]+[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in old._verts]
    return Counter((key, *(pos[v] for v, _, _ in face))
                   for key, faces in old._faces_by_mat.items() for face in faces)


def _materials(scene, root):
    mats = scene["materials"]
    # A smooth deflection per unit, never an image of the street. A second
    # roll direction for the long silver panels keeps the highlights broad.
    y, x = np.mgrid[:128, :128].astype("f")
    u, v = (x+.5)/128., (y+.5)/128.
    rolled = _pressure(u, v, .006, 1.7, .0002, 0.)
    metal_map = _texture(scene, root, "r59_rolled_n", rolled)
    # Slightly duller folds and irregular rolling marks in the clear coat.
    # No ambient shading is painted into the sheet colour.
    rng = np.random.default_rng(59042)
    edges = np.minimum.reduce((u, 1.-u, v, 1.-v))
    haze = .314+.087*np.exp(-edges*44.)
    haze += .017*np.cos(4.*u+.9*v)+.008*np.sin(37.*u+2.*v)
    haze += rng.normal(0., .006, (128, 1))+rng.normal(0., .004, haze.shape)
    satin = _texture(scene, root, "r59_rolled_r", np.repeat((haze*255.)[..., None], 3, axis=2))
    for key, tint, metal, rough in (
        (_PEARL, [.385, .454, .476], .51, .325),
        (_ZINC, [.346, .406, .442], .54, .314),
        (_BONE, [.529, .556, .548], .426, .382),
        (_SHADOW, [.117, .163, .201], .461, .326),
        (_REVEAL, [.204, .251, .288], .547, .286),
        (_LIP, [.421, .495, .531], .694, .245),
    ):
        mats[key] = dict(mats[SEAM], base_color=tint, roughness=rough, metallic=metal,
                         specular=.49, emissive_color=[0.]*3, emissive_strength=0.,
                         normal_texture_id=metal_map if key in (_PEARL, _ZINC, _BONE) else None,
                         roughness_texture_id=satin if key in (_PEARL, _ZINC) else None)
    # The side lights already terminate in opaque linings. Keep these on
    # Nanite as silver-backed units. R51's actual clear IGUs are untouched.
    for i, (rgb, rough, bow) in enumerate((
        ([.130, .176, .215], .173,  .013),
        ([.139, .189, .234], .164, -.016),
        ([.181, .249, .302], .147,  .014),
        ([.195, .262, .312], .152, -.012),
    )):
        n = _pressure(u, v, bow, .81, .0012*(-1)**i, i)
        normal = _texture(scene, root, _PANE[i]+"_n", n)
        mats[_PANE[i]] = dict(mats[SEAM], base_color=rgb, roughness=rough, metallic=.532,
            specular=.72, normal_texture_id=normal, emissive_color=[0.]*3, emissive_strength=0.)
    # Opaque normal and roughness maps are only sampled on the textured
    # material path. Keep the specified sRGB colour via a linear tint.
    neutral = _texture(scene, root, "r59_neutral", np.full((8, 8, 3), 255.), srgb=True)
    for key in (_PEARL, _ZINC, _BONE, *_PANE):
        tint = [((v+.055)/1.055)**2.4 for v in mats[key]["base_color"]]
        mats[key].update(texture_id=neutral, texture_tint_linear=tint)


def _sheet(mb, x, back, a, b, lo, hi, mat, edge):
    """Full-unit UVs plus four real folded edges into the backing channel."""
    def ring(s):
        return [(*_xy(s, t), z) for t, z in ((a, lo), (b, lo), (b, hi), (a, hi))]
    front, rear = ring(x), ring(back)
    mb.add_quad(*front, mat, flip=True, uvs=((0., 0.), (1., 0.), (1., 1.), (0., 1.)))
    for i in range(4):
        j = (i+1) % 4
        mb.add_quad(front[i], front[j], rear[j], rear[i], edge, uv_scale_m=1.)


def _assemble(mb, close):
    """Pocket glazing and long silver trays on the existing support grids."""
    if close:
        edges = np.linspace(_START, 77., 19)
        x, back, glass = 93.461, 93.193, 93.294
        foot, head = 5.124, 20.603
        windows = ((6.154, 9.912, ((0, 10), (12, 16))),
                   (11.658, 14.634, ((0, 6), (8, 14))))
    else:
        edges = np.linspace(_TURN, far._Y1, 53-_CUT)
        x, back, glass = far._X1+.1355, far._X1-.199, far._X1+.007
        foot, head = 4.776, 20.577
        # Indices relative to the end of the glazed R51 corner. These are
        # the original 40 R28 bays, with precisely their old apertures.
        windows = ((6.15, 9.91, ((0, 7), (10, 18), (21, 29), (32, 38))),
                   (11.66, 14.64, ((2, 6), (9, 13), (16, 20), (23, 27),
                                   (30, 34), (37, 39))))

    def rail(a, b, inner, outer, z, h, mat):
        near._box(mb, (inner+outer)/2, (a+b)/2, z, outer-inner, b-a, h, mat)

    left, right = edges[0], edges[-1]
    courses = 0
    # Divide wide trays on actual bay centres, not a random pixel grid.
    # End panels absorb a half-module at a change of material or opening.
    def course(first, stop, z, top, mat, width=2):
        nonlocal courses
        for i in range(first, stop, width):
            a, b = edges[i], edges[min(i+width, stop)]
            _sheet(mb, x, back, a+.009, b-.009, z+.011, top-.011, mat, _REVEAL)
            courses += 1

    count = len(edges)-1
    # The centre chalk stripe wraps at the same level on both sides of
    # the retained curtain. The projecting R28 rail occupies 10.76..10.905.
    course(0, count, windows[0][1], 10.76, _BONE)
    course(0, count, 10.76 if close else 10.905, windows[1][0], _BONE)
    if close:
        rail(left, right, x-.16, x+.044, 10.746, .034, _LIP)
    # Four horizontal folds and their drained edges. Keep the R42 battens
    # in front and the R28 continuous floor caps at their original heights.
    top = (15.85 if close else 15.985, 17.04, 18.23, 19.42, head)
    for j, (lo, hi) in enumerate(zip(top, top[1:])):
        course(0, count, lo, hi, (_ZINC, _PEARL, _PEARL, _PEARL)[j])
        if j or close:
            rail(left, right, x-.072, x+.0345, lo-.023, .045, _REVEAL)
            rail(left-.007, right+.007, x+.028, x+.046, lo+.012, .018, _LIP)

    panes = 0
    for upper, (low, high, runs) in enumerate(windows):
        prev = 0
        seam = 13.142 if upper else 8.039
        for first, stop in (*runs, (count, count)):
            if first > prev:
                # Deeper graphite infills join two short groups visually
                # while their opaque backing and the reveals stay distinct.
                dark = not close and (upper, prev) in ((1, 6), (1, 20), (0, 18))
                tone = _REVEAL if dark else _PEARL
                course(prev, first, low, seam, tone)
                course(prev, first, seam, high, tone)
                if upper:
                    course(prev, first, high, 15.84, tone)
                else:
                    course(prev, first, foot, low, tone)
            if first == count:
                break
            prev = stop
            a, b = edges[first], edges[stop]
            if upper:
                course(first, stop, high, 15.84, _REVEAL)
            else:
                course(first, stop, foot, low, _SHADOW)
            # Deep jambs and two unequal horizontal lights. The front caps
            # span each opening and the vertical spacer is only 24 mm wide.
            for t in (a, b):
                rail(t-.032, t+.032, back+.005, x+.023, low, high-low, _REVEAL)
                rail(t-.019, t+.019, x+.013, x+.039, low+.009, high-low-.019, _LIP)
            for z in (low, high):
                rail(a-.037, b+.037, back+.007, x+.034, z-.041, .081, _REVEAL)
                rail(a-.041, b+.041, x+.028, x+.048, z+.017, .026, _LIP)
            rail(a+.024, b-.024, glass-.038, glass+.014, seam-.019, .038, _REVEAL)
            for i in range(first, stop):
                t, end = edges[i], edges[i+1]
                if i != first:
                    rail(t-.012, t+.012, back+.009, glass+.012, low+.031, high-low-.066, _SHADOW)
                variant = 2*upper+int((i//3+first+upper) % 5 in (0, 1))
                for bottom, topz in ((low+.035, seam-.016), (seam+.016, high-.036)):
                    _sheet(mb, glass, back, t+.009, end-.009, bottom, topz,
                           _PANE[variant], _SHADOW)
                    panes += 1
    if not close:
        # Terminate the vented wall against the existing glazed corner.
        # There is a 40 mm gap between the old grid and the last IGU.
        rail(left-.043, left+.01, back+.016, x+.050, foot+.006, head-foot-.012, _REVEAL)
        rail(left-.035, left-.009, x+.037, x+.067, foot+.018, head-foot-.036, _LIP)
    return courses, panes


def finish_retailreturn(scene, folder):
    """Replace only two opaque elevations on the existing Nanite actors."""
    if scene.get("r59_retailreturn"):
        return
    if any(c["id"] == "MallReturn" for c in scene["cameras"]):
        raise ValueError("Duplicate MallReturn camera")
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    _materials(scene, root)
    counts = {}
    for mid in (near._ACTOR, far.NAME):
        spec, mb = specs[mid], MeshBuilder(mid)
        signatures = _signature(mid)
        removed = sum(signatures.values())
        _retain(mb, (root/spec["obj_path"]).read_text("utf8"), signatures)
        if not removed or any(signatures.values()):
            raise ValueError("Changed R22/R28 source cladding on "+mid)
        before = mb.triangle_count
        panels, panes = _assemble(mb, mid == near._ACTOR)
        if panes != (52 if mid == near._ACTOR else 102):
            raise ValueError("Changed aperture count on "+mid)
        slots = mb.materials_used
        if (mid not in scene["nanite_meshes"] or len(slots) > 64
                or any(scene["materials"][k]["translucent_glass"] for k in slots)):
            raise ValueError("Invalid opaque podium sections on "+mid)
        path = f"meshes/{mid}_r59_return.obj"
        mb.export_obj(root/path)
        spec.update(obj_path=path, materials=slots)
        if mid not in scene.setdefault("r59_meshes", []):
            scene["r59_meshes"].append(mid)
        counts[mid] = dict(removed=removed, added=mb.triangle_count-before,
                           trays=panels, silvered_lights=panes)
    ref = next(c for c in scene["cameras"] if c["id"] == "A1Crosshead")
    scene["cameras"].append(dict(ref, id="MallReturn",
        position_en_m=[*_xy(149.05, -10.46), 0.], height_above_surface_m=2.57,
        bearing_deg=168.8, pitch_deg=4.1, hfov_deg=72.6, focus_id=near._ACTOR,
        description="Beside the viaduct toward the silver podium and corner glazing"))
    scene["r59_retailreturn"] = counts
