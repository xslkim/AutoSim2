"""One refuge signal on the station side, and a continuous central railing.

S09 separates the pair of red post rows on the outer refuge from a slim
gold centre rail. R19 had assigned the same group to the central strip.
Remove the redundant model only after replacing the paving and paint.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r13_mall import _retain, _xy
from .a1_r18_signals import COLOURS
from .a1_r19_frontage import repeater
from .a1_r44_docks import _signatures
from .a1_r51_refugepaint import RJ_ORIGIN, _FRAME


def _old_nose(text):
    """Identify the complete old island in R19. Keep the blue warning panel."""
    mesh = MeshBuilder("R19_Frontage")
    _retain(mesh, text, Counter())
    xyz = np.asarray(mesh._verts)
    s, r = ((xyz[:, :2] - RJ_ORIGIN) @ _FRAME).T
    mask = (144.7 < s) & (s < 153.5) & (abs(r) < 1.71)
    for key, group in list(mesh._faces_by_mat.items()):
        selected = mask[np.asarray(group)[:, :, 0]-1]
        if np.any(selected.any(1) != selected.all(1)):
            raise ValueError("Shared central island face in " + key)
        remove = [tri for tri, cut in zip(group, selected.all(1)) if cut]
        if remove:
            mesh._faces_by_mat[key] = remove
        else:
            del mesh._faces_by_mat[key]
    expected = dict(r25_kerbstone=84, r45_refuge_flags=38, concrete_dark=90,
                    r45_hatching=4, r11_worn_paint=20, foyer_stainless_interior=648,
                    r51_crossing_chevrons=50, r51_post_rubber=3096, r51_strip_film=1008)
    if {k: len(v) for k, v in mesh._faces_by_mat.items()} != expected:
        raise ValueError("Unrecognised central nose or missing post sleeves")
    return _signatures(mesh)


def _trim(spec, root, drop):
    mid = spec["id"]
    text = (root / spec["obj_path"]).read_text("utf8")
    if drop is None:
        drop = _old_nose(text)
    removed = sum(drop.values())
    kept = MeshBuilder(mid)
    _retain(kept, text, drop)
    if any(drop.values()) or not kept.triangle_count:
        raise ValueError("Unmatched centre signal geometry on " + mid)
    rel = f"meshes/R68_{mid}.obj"
    kept.export_obj(root / rel)
    spec.update(obj_path=rel, materials=kept.materials_used)
    return removed


def finish_singlehead(scene, folder):
    if scene.get("r68_singlehead") or not scene.get("r67_carwindows"):
        return
    if not all(scene.get(k) for k in ("r68_centerrail", "r68_centerbed", "r68_turnpaint")):
        raise ValueError("The centre lane must have its continuous pavement and rail")
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    housing = MeshBuilder("R18_Signal_Lenses")
    bulbs = {"RJ_"+c: MeshBuilder(scene["r18_signals"]["RJ_"+c]) for c in COLOURS}
    repeater(housing, bulbs)
    drop = {m.name: _signatures(m) for m in (housing, *bulbs.values())}
    drop["R19_Frontage"] = None
    removed = {}
    for mid, faces in drop.items():
        removed[mid] = _trim(specs[mid], Path(folder), faces)
        if mid not in scene.setdefault("r68_meshes", []):
            scene["r68_meshes"].append(mid)
    if sum(removed.values()) != 6670:
        raise ValueError("Unexpected centre island inventory")
    camera = next(c for c in scene["cameras"] if c["id"] == "CrossWest")
    scene["cameras"].append(dict(camera, id="RongjingAxis", focus_id="R36_Divider",
        position_en_m=[*_xy(187.44, 1.85), 0.], height_above_surface_m=2.35,
        bearing_deg=243.37, pitch_deg=-.22, hfov_deg=64.34,
        description="S09 looking southwest from the far side of the intersection"))
    scene["r68_singlehead"] = dict(estimated=True, removed_faces=removed,
                                   surviving_signal=scene["r65_islandlight"]["foot_sr_m"])
