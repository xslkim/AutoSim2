"""Han's Plaza, station-facing metal return and directional office glazing.

The stepped window bands and projecting lower fascia are inferred from S02.
S01/S06 constrain the glass corner and tower proportions. Office interiors,
openable lights and cladding dimensions are scenic. No image input is used.
"""
from collections import Counter
from math import cos, pi, sin
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import EDGE, SEAM, TOWER, WALL, _retain, _xy
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

_ACTOR = "R14_Hans"
_MAIN, _SIDE, _WING = "r22_hans_sky", "r22_hans_side", "r22_hans_west"
_FLASH, _PANEL = "r22_hans_flash", "r22_hans_aluminium"
_SMOKE, _BLUE = "r22_hans_reveal", "r22_hans_strip"


def _atlas():
    """A 28 by 24 grid. Rooms span adjacent bays and vary by floor.

    A separate normal field describes pane bow and gasket bevels. The
    surface roughness varies independently of the modelled aluminium lips.
    """
    rng = np.random.default_rng(220913)
    h, w = 80, 64
    y, x = np.mgrid[0:h, 0:w].astype("f")
    u, v = (x+.5)/w*2-1, (y+.5)/h*2-1
    rgb = np.empty((24*h, 28*w, 3), np.uint8)
    nrm = np.empty_like(rgb)
    rough = np.empty((24*h, 28*w), np.uint8)
    for j in range(24):
        stop = 0
        for i in range(28):
            if i == stop:
                stop += int(rng.integers(2, 6))
                shade = int(rng.choice([0, 0, 0, 0, 13, 24, 45, 58]))
                light = rng.random() < .28
                room = rng.uniform(-12, 9)
                tint = rng.choice([[1., .92, .72], [.85, .96, 1.]])
            value = room + rng.uniform(-4., 4.)
            value += 9*cos(j*.64+i*.07)+7*sin(i*.48+j*.09)-j*.84
            value += 14*(i/27-.5)**2
            color = np.array([78., 129., 161.], dtype="f")+value
            pane = color + (-3.4*v+1.4*u)[..., None]
            pane[:17] *= .73
            pane[2:5] += 14
            pane[15:18] *= .59
            pane[19:26] *= .84
            if light:
                pane[23:25, 5:51] += [73, 58, 38]
                pane[30:31, 15:40] += 19
            if shade:
                end = min(76, 17+shade+int(rng.integers(-4, 5)))
                pane[18:end, 2:-2] += np.array([34., 31., 26.])*tint
                pane[20:end:3, 2:-2] -= 7.
                pane[end:end+2] *= .72
            pane[:, :2] *= .60
            pane[:, 2:3] += 17.
            pane[-3:] *= .74
            pane[-3] += 14.
            pane += rng.normal(0, .72, (h, w, 1))
            scale = rng.uniform(.012, .036)
            dx = scale*u*(1.-v*v)+rng.uniform(-.006, .006)
            dy = scale*v*(1.-u*u)+rng.uniform(-.004, .004)
            dx[:, 1:3] += .067
            dy[16:18] += .081
            normal = np.stack((dx, dy, np.sqrt(1-dx*dx-dy*dy)), axis=2)
            sl = np.s_[j*h:(j+1)*h, i*w:(i+1)*w]
            rgb[sl] = np.clip(np.rint(pane), 0, 255)
            nrm[sl] = np.rint((normal+1)*127.5)
            gloss = np.full((h, w), rng.uniform(34, 53), dtype="f")
            gloss[:17] += 19.
            gloss[:, :2] = 91.
            rough[sl] = gloss
    return rgb, nrm, rough


def _materials(scene, root):
    names = []
    for label, image in zip(("base", "normal", "rough"), _atlas()):
        key = "r22_insulated_"+label
        path = f"textures/{key}.png"
        tex = Image.fromarray(image).resize((2048, 2048), Image.Resampling.LANCZOS)
        tex.save(root/path, compress_level=1)
        scene["textures"].append(dict(id=key, path=path, source="generated", srgb=label == "base"))
        names.append(key)
    mats = scene["materials"]
    for name, tint, metal, reflection in (
            (_MAIN, [.80, .94, 1.03], .39, .72),
            (_SIDE, [.58, .73, .86], .29, .56),
            (_WING, [.72, .90, .96], .36, .65)):
        mats[name] = dict(mats[TOWER], texture_id=names[0], normal_texture_id=names[1],
                          roughness_texture_id=names[2], texture_tint_linear=tint,
                          specular=reflection, metallic=metal, roughness=.17)
    for name, rgb, metal, rough in (
            (_PANEL, [.680, .703, .703], .41, .344),
            (_FLASH, [.417, .475, .511], .66, .292),
            (_SMOKE, [.119, .177, .228], .39, .214),
            (_BLUE, [.246, .352, .442], .43, .148)):
        mats[name] = dict(mats[WALL], base_color=rgb, metallic=metal, roughness=rough,
                          emissive_color=[0., 0., 0.], emissive_strength=0.)


def _box(mb, s, r, z, l, w, h, mat):
    mb.add_box(*_xy(s, r), z, l, w, h, mat, bearing_deg=RJ_BRG, bottom=True)


def _retint(mb):
    # Preserve the R13 faceted bow, LED and channels. The east and west
    # elevations should not repeat the very same arrangement of blinds.
    a = RJ_BRG*pi/180
    plane = np.array([[sin(a), cos(a)], [cos(a), -sin(a)]])
    sr = (np.array(mb._verts)[:, :2]-RJ_ORIGIN) @ plane
    for face in mb._faces_by_mat.pop(TOWER):
        p = sr[[v-1 for v, _, _ in face]]
        side = np.ptp(p[:, 0]) < .0001
        wing = p[:, 0].mean() < 20.
        key = _SIDE if side else _WING if wing else _MAIN
        if side:
            for _, uv, _ in face:
                u, v = mb._uvs[uv-1]
                mb._uvs[uv-1] = (u+5/28, v+(9 if wing else 6)/24)
        mb._faces_by_mat.setdefault(key, []).append(face)


def _tower(mb, s, r, w, depth, base, floors):
    rng = Random(2209+floors)
    top = base+floors*3.72
    right = s+w/2

    def front(i, z, d):
        t = i/28
        return (*_xy(s+w*(t-.5), r-1.28*(1-(2*t-1)**2)-d), z)

    def face(i, left, right, z, high, near, far, material):
        mb.add_quad(front(i+right, z, near), front(i+left, z, near),
                    front(i+left, high, far), front(i+right, high, far), material)

    for i in range(28):
        # Leading edges follow each pane rather than crossing the convex wall.
        face(i, 0., 1., top-.20, top+.045, .056, .09, _FLASH)
        for k in range(1, floors):
            z = base+3.72*k
            face(i, 0., 1., z-.824, z-.765, .034, .043, SEAM)
            if rng.random() < .052:
                # Top hung sash, a projecting lower rail and dark side reveals.
                foot, head = z-2.426, z-.917
                face(i, .058, .942, foot, head, .262, .021, _BLUE)
                face(i, .049, .951, foot-.046, foot+.014, .277, .277, _FLASH)
                for t in (i+.058, i+.942):
                    mb.add_triangle(front(t, foot, .012), front(t, foot, .269),
                                    front(t, head, .021), SEAM)
    # Folded shadow line on the return at the projecting edge. The rear
    # mechanical grille already has deep horizontal blades at 1.24 m centres.
    _box(mb, right+.052, r+.485, base, .145, 1.04, top-base+.03, _SMOKE)
    _box(mb, right+.137, r+1.012, base, .067, .093, top-base+.044, _FLASH)
    for k in range(1, floors):
        z = base+k*3.72-.806
        _box(mb, right+.052, r+(depth-5.68)/2, z, .118, depth-7.77, .049, SEAM)
    for d in (1., 3.34, 5.72):
        _box(mb, right+.708, r+depth-d, base, .144, .104, top-base-.53, SEAM)
    for k in range(1, floors*3):
        _box(mb, right+.81, r+depth-3.34, base+1.24*k-.613, .656, 6.714, .057, _FLASH)


def _station_side(mb):
    # Exterior distances are measured from the old s=93 glass. The first
    # six corner panes, the inner lining and the shop displays remain intact.
    def band(a, b, inner, outer, lo, hi, mat):
        _box(mb, 93.+(inner+outer)/2, (a+b)/2, lo, outer-inner, b-a, hi-lo, mat)

    start, end = 41.19+6*(58.-41.19)/14., 77.
    edges = np.linspace(start, end, 19)
    band(start, end, .124, .201, 5.072, 20.615, _FLASH)
    band(start-.043, start+.061, -.048, .482, 5.07, 20.697, EDGE)
    band(end-.059, end+.031, -.076, .487, 5.07, 20.695, _FLASH)
    # Long strip windows, alternating opaque piers and smaller return lights.
    # Their pressed metal reveals sit 18 cm proud of the blue glazing.
    openings = ((0, 10, 6.154, 9.912), (12, 16, 6.154, 9.912),
                (0, 6, 11.658, 14.634), (8, 14, 11.658, 14.634))
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        levels = (5.075, 6.154, 7.987, 9.912, 10.784, 11.658, 13.18, 14.634,
                  15.85, 17.04, 18.23, 19.419, 20.616)
        for j, (lo, hi) in enumerate(zip(levels, levels[1:])):
            if any(l <= i < t and low <= lo and hi <= high for l, t, low, high in openings):
                continue
            mat = _PANEL if j in (4, 9) or (i*11+j*13) % 29 < 3 else WALL
            band(a+.012, b-.012, .19, .461, lo+.018, hi-.017, mat)
        for z in (5.094, 10.785, 15.853, 17.041, 18.231, 19.42):
            band(a, b, .412, .498, z-.022, z+.024, _FLASH)
    for l, t, low, high in openings:
        for i in range(l, t):
            a, b = edges[i:i+2]
            mat = _BLUE if high > 11 or (i+1) % 5 == 0 else _SMOKE
            band(a, b, .198, .268, low, high, mat)
            band(a-.026, a+.026, .259, .359, low, high, SEAM)
            band(a-.012, a+.012, .358, .375, low, high, EDGE)
            if high > 11 and i in (1, 2, 9, 10, 11):
                for k in range(6):
                    z = high-.28-.167*k
                    band(a+.029, b-.029, .265, .286, z, z+.038, _FLASH)
        a, b = edges[l], edges[t]
        for z in (low, high):
            band(a, b, .246, .515, z-.047, z+.043, _FLASH)
        for x in (a, b):
            band(x-.051, x+.051, .223, .479, low, high, _FLASH)
        band(a, b, .264, .341, high-.718, high-.662, SEAM)
    band(start-.035, end+.035, -.16, .54, 20.605, 20.835, EDGE)
    # A folded dark fascia hides the slab edge over the storefronts. Leave
    # the illuminated letters and corner entrance clear beneath the soffit.
    band(41.222, 77.029, .404, 1.117, 4.663, 5.059, SEAM)
    band(41.222, 77.029, 1.064, 1.202, 4.605, 4.74, _FLASH)
    band(41.222, 77.029, .505, 1.185, 5.055, 5.122, EDGE)
    for k in range(24):
        a = 41.222+1.491*k
        band(a, a+1.468, -.261, 1.103, 4.568, 4.64, SEAM)
        if k % 3 != 1:
            band(a+.36, a+1.09, .298, .43, 4.548, 4.571, "foyer_ceiling_warm")
    for k in range(8):
        t = 43.+4.55*k
        band(t-.103, t+.103, -.252, .561, 4.538, 4.654, EDGE)


def _street_soffit(mb):
    # The LED bay projects farther over the café than the red lobby. Return
    # the two soffits to the slab without covering the original shop signs.
    for a, b, edge, count in ((29.04, 59.8, 39.59, 21), (59.8, 93.01, 40.32, 22)):
        width = (b-a)/count
        for i in range(count):
            s = a+width*(i+.5)
            _box(mb, s, (edge+41.12)/2, 4.604, width-.018, 41.12-edge, .049, _FLASH)
            _box(mb, s, edge+.091, 4.645, width-.019, .182, .293, SEAM)
            if i % 3 == 1 and not 62.<s<80.:
                _box(mb, s, edge+.315, 4.562, .812, .123, .045, SEAM)
                _box(mb, s, edge+.315, 4.552, .765, .084, .012, "foyer_ceiling_warm")
        _box(mb, (a+b)/2, edge+.014, 4.901, b-a, .138, .064, EDGE)
    _box(mb, 59.80, 39.96, 4.603, .071, .742, .345, SEAM)


def finish_mall(scene, folder):
    """Update the existing opaque actor only, keeping its identity and binding."""
    row = next(m for m in scene["custom_meshes"] if m["id"] == _ACTOR)
    path = "meshes/R14_Hans_r22.obj"
    if row["obj_path"] == path:
        return
    root = Path(folder)
    mb = MeshBuilder(_ACTOR)
    _retain(mb, (root/row["obj_path"]).read_text(encoding="utf-8"), Counter())
    _retint(mb)
    _tower(mb, 47., 61., 42., 29.2, 20.734, 24)
    _tower(mb, -2.66, 46.12, 28.56, 29.8, 11.95, 22)
    _station_side(mb)
    _street_soffit(mb)
    _materials(scene, root)
    missing = set(mb.materials_used)-scene["materials"].keys()
    if missing or len(mb.materials_used) > 64:
        raise ValueError(f"Invalid R22 mall material slots: {missing}, {len(mb.materials_used)}")
    mb.export_obj(root/path)
    row.update(obj_path=path, materials=mb.materials_used)
    scene.setdefault("r22_meshes", []).append(_ACTOR)
