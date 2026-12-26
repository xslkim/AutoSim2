"""Separate the light stair stringer covers from the shaded soffit.

Both west-facing flights already exist. S01 and S05 distinguish their pale
side strips and bright handrails from the underside. Preserve all positions,
UVs, normals, bridge openings and the shaded undersides of the original rakes.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r23_overpass as bridge
from .a1_r06_surfaces import _field, _normal
from .a1_r13_mall import _xy
from .a1_r38_pier import _bind

_COVER = "r73_stair_cover"
_HEM = "r73_stair_hem"
_RAIL = "r73_stair_guard"


def _coatings(scene, root):
    # R23 maps U across the 532 mm stringer face and V along the rake.
    # Opposing covers run in opposite directions across U, so both rolled
    # edges have a narrow band of grime. Weathering is generated here.
    rng = np.random.default_rng(73019)
    w, h = 128, 1024
    u = (np.arange(w, dtype="f")[None, :]+.5)/w
    v = (np.arange(h, dtype="f")[:, None]+.5)/h

    def field(nx, ny):
        return _field(rng, w, h, nx, ny)

    grit = field(57, 489)
    grain = rng.standard_normal((h, w), dtype="f")
    cloud = field(5, 46)
    edge = np.exp(-np.minimum(u, 1.-u)/.083)
    runs = np.clip(field(3, 258)+.52*field(3, 74)-.67, 0., 1.63)
    salt = np.maximum(0., field(16, 183)-.8)
    joint = np.exp(-np.square((v*3.-np.rint(v*3.))/.006))
    dirt = 11.5*edge+8.3*runs*(.42+edge)+4.4*salt+15.*joint
    value = 186.+2.4*grain+2.95*grit+3.1*cloud-1.7*field(3, 17)-dirt
    tint = value[..., None]+np.array([.5, 1.9, 2.4], dtype="f")
    relief = _normal(.24*grain+.19*grit-.94*joint-.22*salt, .079)
    rough = np.repeat((143.+3.7*grit+3.9*cloud+.46*dirt)[..., None], 3, axis=2)
    mats = scene["materials"]
    _bind(scene, root, _COVER, mats[bridge._FOLD], (tint, relief, rough))
    mats[_COVER].update(uv_scale=[1.86/.532, 1.86/float(np.hypot(5.4, 3.024))],
                        metallic=.146, roughness=.561, specular=.352)
    # Separate the bright metal edging from the satin tubular handrails.
    for mat, rgb, metal, roughness in (
        (_HEM, [1.961, 1.842, 1.764], .391, .367),
        (_RAIL, [1.586, 1.527, 1.475], .295, .427),
    ):
        mats[mat] = dict(mats[bridge._BRUSH], texture_tint_linear=rgb,
                         metallic=metal, roughness=roughness,
                         roughness_texture_id=None, specular=.438)


def _selection():
    """Replay exact R23 solids. Never select by a box around the lift."""
    edges = MeshBuilder()
    rails = MeshBuilder()
    for r in (-21., 19.):
        bridge._stairs(rails, r)
        half = bridge._GROUND+18*bridge._RISE
        mid = bridge._TOE+6.18
        for side in (-1., 1.):
            y = r+side*1.154
            bridge._box(edges, mid, y, half-.322, 1.572, .115, .529, bridge._FOLD, True)
            for x in (mid-.78, mid+.78):
                bridge._box(edges, x, y, half-.349, .189, .168, .593, bridge._ALLOY, True)
            bridge._box(edges, mid, r+side*1.101, half+.225, 1.56, .044, .053, bridge._ALLOY)
            for flight in (0, 1):
                start = bridge._TOE+flight*6.96
                z = bridge._GROUND+flight*18*bridge._RISE
                bridge._rake(edges, start, y, z-.32, 5.4, 3.024, .119, .532, bridge._FOLD)
                for dz in (-.315, .179):
                    bridge._rake(edges, start, y, z+dz, 5.4, 3.024, .162, .049, bridge._ALLOY)
    picked = {}
    for builder, source, target in ((edges, bridge._FOLD, _COVER),
                                     (edges, bridge._ALLOY, _HEM),
                                     (rails, bridge._LIGHT, _RAIL)):
        coords = [None]+[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in builder._verts]
        faces = builder._faces_by_mat[source]
        picked[source] = target, Counter(tuple(coords[i] for i, _, _ in face) for face in faces)
    return picked


def _separate(spec, root):
    # Only usemtl groups change. Preserve the source attribute strings exactly,
    # including handrail smoothing and any facets shared with the deck.
    text = (root/spec["obj_path"]).read_text(encoding="utf8")
    head, *groups = text.split("\nusemtl ")
    points = [None]+[line for line in head.splitlines() if line.startswith("v ")]
    picked = _selection()
    extra, counts = [], {}
    for i, group in enumerate(groups):
        source, *lines = group.splitlines()
        if source not in picked:
            continue
        target, remaining = picked[source]
        keep, move = [], []
        for line in lines:
            signature = tuple(points[int(k.split("/")[0])] for k in line.split()[1:])
            if remaining[signature]:
                remaining[signature] -= 1
                move.append(line)
            else:
                keep.append(line)
        if not keep or not move or any(remaining.values()):
            raise ValueError("Stair surface no longer matches R23 "+source)
        groups[i] = "\n".join([source, *keep])
        extra.append("\n".join([target, *move]))
        counts[target] = len(move)
    if set(counts) != {_COVER, _HEM, _RAIL}:
        raise ValueError("Missing stair surface")
    path = "meshes/R23_Overpass_r73_stairside.obj"
    result = "\nusemtl ".join([head, *groups, *extra])+"\n"
    (root/path).write_text(result, encoding="utf8", newline="\n")
    spec.update(obj_path=path, materials=[*spec["materials"], *counts])
    return counts


def finish_stairside(scene, folder):
    """Recoat both stair arms without changing the overpass or its actors."""
    if scene.get("r73_stairside"):
        return
    if any(c["id"] == "StairSide" for c in scene["cameras"]):
        raise ValueError("StairSide camera conflict")
    root = Path(folder)
    spec = next(x for x in scene["custom_meshes"] if x["id"] == bridge._BRIDGE)
    counts = _separate(spec, root)
    _coatings(scene, root)
    mats = scene["materials"]
    if len(spec["materials"]) > 64 or any(mats[k]["translucent_glass"]
                                            or mats[k]["emissive_strength"] for k in counts):
        raise ValueError("Expected opaque non-emissive stair coats")
    if bridge._BRIDGE not in scene.setdefault("r73_meshes", []):
        scene["r73_meshes"].append(bridge._BRIDGE)
    view = next(v for v in scene["cameras"] if v["id"] == "BridgeEdge")
    scene["cameras"].append(dict(view, id="StairSide", focus_id=bridge._BRIDGE,
        position_en_m=[*_xy(108.34, -9.91), 0.], height_above_surface_m=2.08,
        bearing_deg=273.1, pitch_deg=7.7, hfov_deg=62.8,
        description="North stair, silver stringer covers between the lift and lower landing"))
    scene["r73_stairside"] = dict(mesh_id=bridge._BRIDGE, recoated_triangles=counts,
                                  arms_r_m=[-21., 19.], geometry_changed=False)
