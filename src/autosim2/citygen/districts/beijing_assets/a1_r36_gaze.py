"""Separate four original R29 eye pairs without changing the eyelids or head."""
from collections import Counter
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from ...ue_scripts import a1_motion
from .a1_r13_mall import _retain
from .a1_r27_costume import CAST
from .a1_r29_portrait import CENTRES, EYE_X, EYE_Z, _compact

# The previous iris atlases looked slightly off-axis in the default pose.
# Compensate using their original UV offset so that rotation controls gaze.
_OLD = {"North":(-.00072,.00012), "Companion":(.00104,-.00024),
        "Commuter":(-.00093,-.00022), "Steps":(-.00027,-.00049)}


def _eye(uid, head, tris, material, offset, lift, half, side):
    mesh = MeshBuilder(uid)
    mesh._verts = head._verts.copy()
    mesh._normals = head._normals.copy()
    mesh._uvs = head._uvs.copy()
    group = [f for f in tris if head._verts[f[0][0]-1][1]*side > 0.]
    if len(group)*2 != len(tris):
        raise ValueError("Eye shell assignment changed on "+uid)
    mesh._faces_by_mat[material] = group
    _compact(mesh)
    mesh._verts[:] = [(x-EYE_X, y-half*side, z-EYE_Z) for x,y,z in mesh._verts]
    mesh._uvs[:] = [(u+side*(offset-side*.00020)/.068, v+lift/.034) for u,v in mesh._uvs]
    radius = max((x*x+y*y+z*z)**.5 for x,y,z in mesh._verts)
    if not .015 < radius < .01536:
        raise ValueError(f"{uid} eyelid clearance {radius}")
    return mesh


def finish_gaze(scene, folder):
    if scene.get("r36_eyes"):
        return
    root = Path(folder)
    props = {v["id"]:v for v in scene["props"]}
    specs = {v["id"]:v for v in scene["custom_meshes"]}
    ids = scene.setdefault("r36_meshes", [])
    eye_ids = []
    for walker in scene["r08_walkers"]:
        uid = walker["id"]
        if not walker.get("r29_lids") or uid not in CAST:
            continue
        actor = props[uid+"_head"]
        spec = specs[actor["mesh_id"]]
        mb = MeshBuilder(spec["id"])
        _retain(mb,(root/spec["obj_path"]).read_text("utf8"),Counter())
        style, look = walker["style"], CAST[uid]
        material = "r29_eyes_"+str(style)
        tris = mb._faces_by_mat.pop(material)
        half = CENTRES[style]
        walker["r36_gaze"] = half
        pose = a1_motion.sample(walker,0.)
        for suffix, side in (("eye_l",1), ("eye_r",-1)):
            name = "R36_"+look+"_"+suffix
            eye = _eye(name, mb, tris, material, *_OLD[look], half, side)
            path = "meshes/"+name+".obj"
            eye.export_obj(root/path)
            scene["custom_meshes"].append(dict(spec, id=name, obj_path=path, materials=[material]))
            ids.append(name)
            scene["r09_import_normals"].append(name)
            e,n,z,pitch,b = pose[suffix]
            eye_id = uid+"_"+suffix
            scene["props"].append(dict(actor, id=eye_id, mesh_id=name, material=material,
                material_overrides={}, position_en_m=[e,n,z], pitch_deg=pitch,
                bearing_deg=b, cast_shadow=False))
            eye_ids.append(eye_id)
        _compact(mb)
        path = "meshes/"+spec["id"]+"_r36.obj"
        mb.export_obj(root/path)
        spec.update(obj_path=path, materials=mb.materials_used)
        actor["material_overrides"].pop(material,None)
        ids.append(spec["id"])
    if len(eye_ids)!=8:
        raise ValueError("Missing binocular pairs")
    scene["r36_eyes"] = eye_ids
