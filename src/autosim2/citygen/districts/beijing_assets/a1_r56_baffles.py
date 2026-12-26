"""R56. Pressed footbridge fascia, separate blade ends and soffit channels.

Rebuild only the straight R46 skin. The span, pitch, clearances, abutments,
clamps and bearing axes are inherited. Fold and finish dimensions are visual
estimates, not measurements. All metal maps are generated in the scene.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r46_walkbridge as deck
from .a1_r13_mall import _retain
from .a1_r23_overpass import _BRIDGE, _p

_WEB = "r56_pressing"
_WALL = "r56_blade_wall"
_ROLL = "r56_return"
_NOSE = "r56_drip"
_TRAY = "r56_soffit"
_BAYS = ("R56_BafflesNorth", "R56_BafflesSouth")


def _coatings(scene):
    """Same powder coat on both faces, including the backlit mall approach."""
    m = scene["materials"]
    # The previous satin finish reflected the low winter sun straight into
    # the lane. Use a weathered dielectric coat on the recesses. Retain the
    # R46 runoff map and micro-normal but detach its glossy roughness map.
    m[_WEB] = dict(m[deck._WEB], texture_tint_linear=[.515, .474, .435],
                   metallic=.115, roughness_texture_id=None, roughness=.715,
                   specular=.268)
    m[_WALL] = dict(m[_WEB], texture_tint_linear=[.53, .495, .474],
                    metallic=.275, roughness=.584, specular=.366)
    # Only the tight returns carry a brighter highlight. Different tint
    # and finish on the sheltered transverse trays and exposed drip edge.
    m[_ROLL] = dict(m[deck._FOLD], metallic=.41,
                    texture_tint_linear=[1.27, 1.16, .97])
    m[_NOSE] = dict(m[deck._EDGE], texture_tint_linear=[.336, .354, .406],
                    metallic=.54, roughness_texture_id=None, roughness=.47)
    m[_TRAY] = dict(m[deck._GUARD], texture_tint_linear=[.74, .726, .704],
                    metallic=.175, roughness_texture_id=None, roughness=.668)


def _former():
    """Exact triangle signatures, never a box cut through the lift/stairs."""
    ref = MeshBuilder()
    deck._skin(ref)
    for i in range(284):
        deck._rib(ref, i)
    points = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in ref._verts]
    removed = Counter()
    for name, faces in ref._faces_by_mat.items():
        for tri in faces:
            # Keep all the rolled top channels and both end closures.
            if name == deck._GUARD:
                continue
            z = [ref._verts[i-1][2] for i, _, _ in tri]
            if name == deck._EDGE and min(z) >= 6.048:
                continue
            if name == deck._FOLD and max(z) > deck._TOP:
                continue
            removed[(name, *(points[i-1] for i, _, _ in tri))] += 1
    return removed


def _panel(mb, side, index, r, across):
    """Nine millimetre draw on the pan between blades, flush at each root."""
    left = 0. if index == 17 else -.009
    right = 0. if index == 266 else -.009
    outline = ((0., left), (.029, -.009), (.057, 0.), (.093, 0.),
               (.121, -.009), (deck._PITCH, right)) if across else ((0., 0.), (deck._PITCH, 0.))
    top = 6.048 if across else 6.063
    y0 = r-deck._PITCH/2
    for (u, d), (v, e) in zip(outline, outline[1:]):
        x = 99.+side*(deck._HALF+d)
        y = 99.+side*(deck._HALF+e)
        a, b = y0+u, y0+v
        U, V = ((index % 32)/32.+k/4.8 for k in (u, v))
        mb.add_quad(_p(x, a, deck._BASE), _p(y, b, deck._BASE),
                    _p(y, b, top), _p(x, a, top), _WEB,
                    uvs=((U, .998), (V, .998), (V, .002), (U, .002)), flip=side > 0)


def _end(mb, points, flip):
    for i in range(1, len(points)-1):
        mb.add_triangle(points[0], points[i], points[i+1], _NOSE,
                        uv_scale_m=.445, flip=flip)


def _blade(mb, side, index, r):
    # Short facets on both arrises. Cap the shoe on a slope so each blade
    # ends in its own drip below the sheet, clear of the inboard soffit.
    root = 99.+side*deck._HALF
    shape = ((-.018, 0.), (-.014, .069), (-.006, deck._DEPTH),
             (.006, deck._DEPTH), (.014, .069), (.018, 0.))
    lower, upper = [], []
    for off, depth in shape:
        s = root+side*depth
        lower.append(_p(s, r+off, 5.345-.038*depth/deck._DEPTH))
        upper.append(_p(s, r+off, 6.048))
    for j, key in enumerate((_WALL, _ROLL, _NOSE, _ROLL, _WALL)):
        u = ((index*7) % 32)/32.+.003*j
        v = u+(.0145 if key == _WALL else .003)
        mb.add_quad(lower[j], lower[j+1], upper[j+1], upper[j], key,
                    uvs=((u, .997), (v, .997), (v, .003), (u, .003)), flip=side > 0)
    _end(mb, lower, side < 0)
    mb.add_quad(lower[-1], lower[0], _p(root, r-.018, deck._BASE),
                _p(root, r+.018, deck._BASE), _WALL, flip=side > 0)


def _soffit(mb, r):
    # Cut the channels at all four bearing seats. Terminate the end caps
    # 6 mm behind the fascia. Do not carry a false mitre into the blades.
    width = deck._HALF-.006
    runs = ((-width, width),)
    if min(abs(r-deck.PIER), abs(r+10.92)) < .495:
        runs = ((-width, -1.422), (-.644, .644), (1.422, width))
    chin = ((-.018, 0.), (-.015, .069), (-.009, deck._DEPTH),
            (.009, deck._DEPTH), (.015, .069), (.018, 0.))
    for lo, hi in runs:
        left, right = [[_p(99.+s, r+off, deck._BASE-depth)
                        for off, depth in chin] for s in (lo, hi)]
        for j, key in enumerate((_WALL, _ROLL, _TRAY, _ROLL, _WALL)):
            mb.add_quad(left[j], right[j], right[j+1], left[j+1], key, uv_scale_m=1.78)
        _end(mb, left, False)
        _end(mb, right, True)


def _bay(name, start):
    mb = MeshBuilder(name)
    for i in range(start, start+142):
        r = deck._START+(i+.5)*deck._PITCH
        across = 17 <= i < 267
        for side in (-1, 1):
            _panel(mb, side, i, r, across)
            if across:
                _blade(mb, side, i, r)
        _soffit(mb, r)
    # Close the underside at the original support elevation. Break long
    # sheets at a multiple of the pitch, avoiding extreme UV magnitudes.
    x, y = 99.-deck._HALF, 99.+deck._HALF
    for i in range(start, start+142, 16):
        a = deck._START+i*deck._PITCH
        b = deck._START+min(i+16, start+142)*deck._PITCH
        mb.add_quad(_p(x, a, deck._BASE), _p(y, a, deck._BASE),
                    _p(y, b, deck._BASE), _p(x, b, deck._BASE), _TRAY, uv_scale_m=3.37)
    return mb

def finish_baffles(scene, folder):
    """Keep R23 piers and circulation on their actor, split out narrow metalwork."""
    if scene.get("r56_baffles"):
        return
    root = Path(folder)
    specs = {item["id"]: item for item in scene["custom_meshes"]}
    if any(key in specs for key in _BAYS) or any(c["id"] == "BridgeEdge" for c in scene["cameras"]):
        raise ValueError("Duplicate R56 bridge mesh or camera")
    spec = specs[_BRIDGE]
    base = next(item for item in scene["props"] if item.get("mesh_id") == _BRIDGE)
    body = MeshBuilder(_BRIDGE)
    for key in spec["materials"]:
        body._faces_by_mat[key] = []
    remove = _former()
    retired = sum(remove.values())
    _retain(body, (root/spec["obj_path"]).read_text(encoding="utf8"), remove)
    if any(remove.values()) or not all(body._faces_by_mat.values()):
        raise ValueError("R46 deck signatures or bindings changed")
    path = "meshes/R56_"+_BRIDGE+".obj"
    body.export_obj(root/path)
    spec.update(obj_path=path, materials=body.materials_used)
    _coatings(scene)
    changed = scene.setdefault("r56_meshes", [])
    added = 0
    for i, key in enumerate(_BAYS):
        mb = _bay(key, i*142)
        if np.ptp(mb._verts, axis=0).max() > 21. or set(mb.materials_used)-scene["materials"].keys():
            raise ValueError("Invalid R56 folded metal batch")
        path = "meshes/"+key+".obj"
        mb.export_obj(root/path)
        scene["custom_meshes"].append(dict(spec, id=key, obj_path=path, materials=mb.materials_used))
        scene["props"].append(dict(base, id=key, mesh_id=key, tags=[key], material_overrides={}))
        scene.setdefault("r09_import_normals", []).append(key)
        # Each half spans more than twenty metres and covers many fine shadow
        # pages at once. Cluster the opaque channels, retaining the full OBJ.
        scene.setdefault("nanite_meshes", []).append(key)
        added += mb.triangle_count
    for key in (_BRIDGE, *_BAYS):
        if key not in changed:
            changed.append(key)
    cam = next(c for c in scene["cameras"] if c["id"] == "BridgeLane")
    scene["cameras"].append(dict(cam, id="BridgeEdge", position_en_m=list(_p(92.55, 10.51, 0.)),
        height_above_surface_m=2.195, bearing_deg=deck.bridge.RJ_BRG+10.,
        pitch_deg=29.4, hfov_deg=73., focus_id=_BAYS[1],
        description="Outer lane view of the blade ends and folded trays at the station-side bearing"))
    scene["r56_baffles"] = dict(retired=retired, added=added, blades=500, transverse=284,
                               pitch_mm=150, soffit_m=5.307, measured=False)
