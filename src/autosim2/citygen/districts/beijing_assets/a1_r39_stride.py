"""Set the four portrait sleeves into the R39 poses without changing other users."""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.ue_scripts import a1_motion
from autosim2.citygen.ue_scripts.a1_r39_stride import CAST
from .a1_r13_mall import _retain


def _blend(x, lo, hi):
    t = np.clip((x-lo)/(hi-lo), 0., 1.)
    return t*t*(3.-2.*t), 6.*t*(1.-t)/(hi-lo)


def _sleeve(mb, side, lower, style):
    """Give the inside of the insulated sleeve clearance over the waist.

    Both pieces use a common distance down the sleeve, with an identical
    cut at the elbow. Stop the bend below the shoulder cap and above the
    knitted cuff. Hands, nails, gloves, watch and cuff move as one unit.
    """
    p, n = np.asarray(mb._verts), np.asarray(mb._normals)
    along = (.305 if lower else 0.)-p[:, 2]
    enter, enter_d = _blend(along, .031, .232)
    # Carry the inside seam past the coat hem before drawing in the cuff.
    end, end_d = _blend(along, .432, .531)
    inner, inner_d = _blend(side*p[:, 1], .046, -.041)
    width = (.022, .009, .023)[style]
    soften = (.023, .009, .024)[style]
    wrist = (.010, .006, .011)[style]
    flare = width+soften*inner
    delta = enter*(flare*(1.-end)+wrist*end)
    dy = enter*soften*inner_d*(1.-end)
    dz = -side*(enter_d*flare+enter*end_d*(wrist-flare))
    p[:, 1] += side*delta
    mb._verts[:] = map(tuple, p.tolist())
    # Apply inverse-transpose at each vertex. Preserve imported normals
    # across the original fabric seams and deliberate hard edges.
    by_normal = np.zeros(len(n), dtype=np.int32)
    for faces in mb._faces_by_mat.values():
        refs = np.asarray(faces).reshape(-1, 3)-1
        by_normal[refs[:, 2]] = refs[:, 0]
    n[:, 1] /= 1.+dy[by_normal]
    n[:, 2] -= n[:, 1]*dz[by_normal]
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1.e-10)
    mb._normals[:] = map(tuple, n.tolist())


def finish_stride(scene, folder):
    if scene.get("r39_stride"):
        return
    root = Path(folder)
    props = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    cast = []
    for w in scene["r08_walkers"]:
        uid = w["id"]
        if uid not in CAST or w.get("r21_cross"):
            continue
        if not all(w.get(k) for k in ("r32_gait", "r29_lids", "r36_gaze")):
            raise ValueError("R39 needs the R36 portrait rig on "+uid)
        w["r39_stride"] = True
        for part, pose in a1_motion.sample(w, 0.).items():
            actor = props[uid+"_"+part]
            actor.update(position_en_m=list(pose[:3]), pitch_deg=pose[3], bearing_deg=pose[4])
            if not part.startswith(("upper_", "lower_")):
                continue
            mid = f"R39_{uid}_{part}"
            src = specs[actor["mesh_id"]]
            mb = MeshBuilder(mid)
            _retain(mb, (root/src["obj_path"]).read_text(encoding="utf8"), Counter())
            _sleeve(mb, 1 if part.endswith("_l") else -1, part.startswith("lower_"), w["style"])
            rel = f"meshes/{mid}.obj"
            mb.export_obj(root/rel)
            scene["custom_meshes"].append(dict(src, id=mid, obj_path=rel))
            actor["mesh_id"] = mid
            for name in ("r39_meshes", "r09_import_normals"):
                ids = scene.setdefault(name, [])
                if mid not in ids:
                    ids.append(mid)
        cast.append(uid)
    if set(cast) != set(CAST):
        raise ValueError("Missing R39 portrait walker")
    scene["r39_stride"] = cast
