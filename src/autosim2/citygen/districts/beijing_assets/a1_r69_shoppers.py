"""Three winter shoppers using the pedestrian apron at Han's Plaza.

All distances are in the existing Rongjing frame. The fitted paths and
wardrobe are scenic estimates. The motion tracks use the regular 48 s gait,
including the two planted turns and independent blink and glance timings.
"""
from collections import Counter
from copy import deepcopy
from math import atan2, degrees, hypot, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.ue_scripts import a1_motion
from .a1_r13_mall import _retain, _xy
from .a1_r16_ped import _ramp
from .a1_r29_portrait import _compact
from .a1_r43_outerwear import _rings, _cord
from .a1_r59_commuters import _finish_portrait

_WRAP = "R69_WindowShopper"
_PACK = "R69_ArcadeWalk"
_GATE = "R69_RedEntry"

# The first path goes between the R43 drop-off stalls and the directory.
# The second takes the break in the long beds. The last follows the glazing
# east to the red entrance, between the two R14 shopfront walks.
_PATHS = (
    (_WRAP, "R61_LaneShop", (12.71, 25.29), (39.35, 25.92), .987, 6.15, .994, .22, 30,
     [1.48, 4.91, 8.52, 12.48, 15.73, 18.61, 22.18, 22.65, 26.96, 30.27, 33.45, 36.92, 41.01, 45.76]),
    (_PACK, "R61_LanePack", (43.50, 22.32), (54.75, 37.8), 1.045, 8.91, 1.173, .78, 28,
     [2.71, 6.31, 10.27, 13.3, 16.83, 20.76, 24.53, 28.31, 28.69, 32.65, 36.14, 39.17, 43.82, 47.31]),
    (_GATE, "R59_FromRacks", (42.1, 33.45), (68.2, 36.02), .958, 4.18, .959, .66, 29,
     [1.87, 6.34, 9.28, 13.16, 14.84, 18.05, 21.49, 25.94, 29.12, 33.48, 36.58, 40.95, 45.33, 45.72]),
)


def _cloth(mats):
    # Keep the thread normal, roughness and atlas scale of the source garment.
    for name, base, tone in (
        ("claret", "r61_wool", (.29, .058, .057)),
        ("sleeve", "r61_cuff", (.27, .051, .051)),
        ("wheat", "r61_knit", (.689, .562, .394)),
        ("stripe", "r61_knit", (.128, .136, .146)),
        ("knit", "r61_fleece", (.29, .193, .127)),
        ("canvas", "r61_tote", (.542, .442, .289)),
        ("gusset", "r61_tote", (.046, .126, .139)),
        ("hide", "r61_lace", (.095, .05, .028)),
        ("stocking", "r61_ink", (.068, .067, .082)),
        ("harbour", "r61_saffron", (.057, .125, .159)),
        ("cuff", "r61_arm", (.047, .107, .136)),
        ("yoke", "r61_yoke", (.091, .156, .17)),
        ("storm", "r61_dark", (.083, .141, .15)),
        ("pack", "r61_pack", (.409, .213, .074)),
        ("binding", "r61_band", (.095, .086, .066)),
        ("jeans", "r61_jeans", (.141, .159, .168)),
        ("veil", "r61_mask", (.446, .472, .454)),
        ("pine", "r59_group_chalk", (.102, .165, .113)),
        ("moss", "r59_group_saddle", (.092, .154, .1)),
        ("collar", "r59_group_hood", (.073, .092, .076)),
        ("shoulder", "r59_group_shoulder", (.068, .085, .069)),
        ("cap", "r61_fleece", (.58, .17, .061)),
        ("rib", "r61_fleece", (.393, .092, .033)),
        ("fold", "r61_fleece", (.738, .498, .204)),
    ):
        mats["r69_" + name] = dict(mats[base], texture_tint_linear=list(tone))


def _bag(m):
    # Pin the loops under the original grip. Below the handle roots fold
    # the sides inward and lengthen the bag into a deeper canvas shopper.
    v = np.asarray(m._verts)
    x, y, z = v.T.copy()
    load = _ramp(z, -.366, -.468)
    base = _ramp(z, -.465, -.686)
    v[:, 0] += load * (-.135 * (x + .031) + .004 * np.sin(y * 68.))
    v[:, 1] -= load * (.012 + .086 * (y + .115) + .003 * np.sin(64. * x + z * 13.))
    v[:, 2] -= .041 * base
    m._verts[:] = map(tuple, v.tolist())
    # Move complete courses, including the base, onto the darker fabric.
    faces = m._faces_by_mat["r49_satchel"]
    if len(faces) != 648:
        raise ValueError("Unexpected R61 canvas pattern")
    m._faces_by_mat["r69_gusset"] = faces[:216] + faces[576:612]
    m._faces_by_mat["r49_satchel"] = faces[216:576] + faces[612:]


def _scarf(m):
    # Shift the fringe away from the lapel button. The top remains stitched
    # to the collar and the two woven stripes follow the existing folds.
    name = "r49_scarf"
    faces = m._faces_by_mat[name]
    ids = np.unique(np.asarray(faces)[:, :, 0]) - 1
    v = np.asarray(m._verts)
    p = v[ids]
    free = _ramp(p[:, 2], .44, .13)
    v[ids, 1] += .025 * free
    v[ids, 2] -= .039 * free
    v[ids, 0] += .011 * free
    m._verts[:] = map(tuple, v.tolist())
    if len(faces) != 808:
        raise ValueError("Unexpected scarf weave")
    m._faces_by_mat["r69_stripe"] = faces[264:308] + faces[352:396]
    m._faces_by_mat[name] = faces[:264] + faces[308:352] + faces[396:]


def _rucksack(m):
    # Fill the lower pocket more heavily on the wearer's left. The back
    # panel and shoulder webbing remain on the original body attachment.
    v = np.asarray(m._verts)
    x, y, z = v.T.copy()
    w = _ramp(x, -.166, -.244) * _ramp(z, .408, .211)
    v[:, 0] -= w * (.015 + .045 * y)
    v[:, 1] *= 1. + .061 * w
    v[:, 2] -= w * (.027 + .025 * y)
    m._verts[:] = map(tuple, v.tolist())
    # The same twill slot was shared by the front chest pocket. Recolour
    # only the aft panels to keep the front jacket a uniform blue-green.
    panels = m._faces_by_mat["r12_denim"]
    back = x[np.asarray(panels)[:, :, 0] - 1].max(axis=1) < -.124
    if not back.any() or back.all():
        raise ValueError("Unexpected backpack split")
    m._faces_by_mat["r69_pack"] = [f for f, k in zip(panels, back) if k]
    m._faces_by_mat["r12_denim"] = [f for f, k in zip(panels, back) if not k]


def _beanie(m):
    # Head-local mm. The hem rises above the eyelashes and tucks behind
    # the ears. The folded cuff, contrasting welt and crown turn together.
    a = tau * np.arange(64) / 64.
    rows = []
    for z, cx, rx, ry in (
        (151., 11., 96., 72.), (152., 11., 109., 83.),
        (156., 11., 114., 87.), (163., 11., 115., 88.),
        (180., 11., 115., 89.), (184., 11., 115., 89.),
        (193., 11., 115., 88.), (197., 11., 111., 86.),
        (200., 11., 109., 84.), (208., 11., 111., 84.),
        (224., 12., 110., 82.), (237., 12., 107., 80.),
        (251., 10., 102., 77.), (264., 8., 92., 71.),
        (276., 3., 76., 60.), (287., -3., 51., 40.),
        (294., -7., 28., 22.), (295., -9., 7., 6.),
    ):
        fold = 1.67 * np.cos(7. * a + .051 * z) + .84 * np.sin(11. * a)
        rise = _ramp(z, 246., 168.) * (18. * np.cos(a) + 1.8 * np.sin(3. * a))
        rows.append(np.column_stack((cx + (rx + fold) * np.cos(a),
                                     (ry + fold) * np.sin(a), z + rise)))
    for slot in ("r69_cap", "r69_rib", "r69_fold"):
        m._faces_by_mat[slot] = []
    _rings(m, np.array(rows), lambda i: "r69_fold" if i == 4 else ("r69_rib" if i < 8 else "r69_cap"))
    _cord(m, "r69_rib", np.vstack((rows[3], rows[3][0])), 1.35)


def _style(actor, slots, who, part):
    if who == _WRAP:
        colours = dict(r12_wool="claret" if part == "torso" else "sleeve",
                       r12_knit="wheat", r49_scarf="wheat", r18_oat="knit",
                       r49_satchel="canvas", r49_straps="hide", r12_twill="stocking")
    elif who == _PACK:
        colours = dict(r12_parka="harbour" if part == "torso" else "cuff",
                       r18_night="storm" if part == "torso" else "yoke",
                       r18_mask="veil", r61_band="binding",
                       r12_denim="storm" if part == "torso" else "jeans")
    else:
        colours = dict(r12_fleece="pine" if part == "torso" else "moss",
                       r18_slate="collar" if part == "torso" else "shoulder")
    actor["material_overrides"].update(
        {k: "r69_" + v for k, v in colours.items() if k in slots})


def finish_shoppers(scene, folder):
    if scene.get("r69_shoppers") or not scene.get("r68_turnpaint"):
        return
    root = Path(folder)
    props = {a["id"]: a for a in scene["props"]}
    meshes = {m["id"]: m for m in scene["custom_meshes"]}
    walkers = {w["id"]: w for w in scene["r08_walkers"]}
    mats = scene["materials"]
    _cloth(mats)
    changes = {(_WRAP, "lower_r"): _bag, (_WRAP, "torso"): _scarf,
               (_PACK, "torso"): _rucksack, (_GATE, "head"): _beanie}
    new, routes = [], []
    for uid, source, start, end, scale, delay, period, phase, look, lids in _PATHS:
        e, n = _xy(*start)
        a, b = _xy(*end)
        span = hypot(a - e, b - n)
        walk = dict(id=uid, style=walkers[source]["style"], scale=scale, period_s=period,
                    offset_s=delay, phase=phase, length_m=span, speed_mps=span / 22.04,
                    bearing=degrees(atan2(a - e, b - n)) % 360., start_en=[e, n],
                    z=.1606, loop_s=48., r27_stride=True, r23_gaze=look, r29_lids=lids)
        pose = a1_motion.sample(walk, 0.)
        for part in a1_motion.parts(walk):
            actor = deepcopy(props[source + "_" + part])
            pe, pn, z, pitch, yaw = pose[part]
            name = uid + "_" + part
            if name in props or name in meshes:
                raise ValueError("Duplicate shopper " + name)
            actor.update(id=name, position_en_m=[pe, pn, z], pitch_deg=pitch, bearing_deg=yaw,
                         size_m=[scale] * 3, tags=["R08_Walk", "R69_Shoppers"])
            spec = meshes[actor["mesh_id"]]
            if (uid, part) in changes:
                m = MeshBuilder(name)
                _retain(m, (root / spec["obj_path"]).read_text("utf8"), Counter())
                changes[uid, part](m)
                _finish_portrait(m)
                _compact(m)
                rel = "meshes/" + name + ".obj"
                m.export_obj(root / rel)
                spec = dict(spec, id=name, obj_path=rel, materials=m.materials_used)
                actor["mesh_id"] = name
                scene["custom_meshes"].append(spec)
                for key in ("r69_meshes", "r09_import_normals"):
                    scene.setdefault(key, []).append(name)
                new.append(name)
            slots = set(spec["materials"])
            _style(actor, slots, uid, part)
            overrides = actor["material_overrides"]
            if not overrides.keys() <= slots or not (slots | set(overrides.values())) <= mats.keys():
                raise ValueError("Unbound shopper material " + name)
            scene["props"].append(actor)
        scene["r08_walkers"].append(walk)
        routes.append(dict(id=uid, start_sr_m=list(start), end_sr_m=list(end), length_m=span))
    scene["r14_promenade"] += len(routes)
    camera = next(c for c in scene["cameras"] if c["id"] == "PlazaEdge")
    eye = np.array(_xy(23.95, 26.85))
    east, north = np.array(_xy(19.74, 25.46)) - eye
    scene["cameras"].append(dict(
        camera, id="ShopWalk", focus_id=_WRAP + "_torso", position_en_m=[*eye.tolist(), 0.],
        height_above_surface_m=1.53, bearing_deg=degrees(atan2(east, north)) % 360.,
        pitch_deg=-6.95, hfov_deg=54.8, description="Shopping bag and wool coat on the pickup walk",
    ))
    scene["r69_shoppers"] = dict(estimated=True, walkers=[r["id"] for r in routes],
                                 routes=routes, meshes=new)
