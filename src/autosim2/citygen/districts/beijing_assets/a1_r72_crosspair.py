"""Early walkers at the east Hongda zebra.

S09 motivates a second staggered group in subdued winter clothing. The two
people, colours and individual paths are estimates. Keep the same R21 and
R38 motion protocol, including the return leg and the existing light cycle.
"""
from copy import deepcopy
from math import dist
from pathlib import Path

import numpy as np

from autosim2.citygen.ue_scripts import a1_motion
from .a1_r13_mall import _xy
from .a1_r16_ped import _ramp

_IDS = ("R21_Walk_2_0", "R21_Walk_2_1")
_SCALE = .992
# Centre of the shared crossing and a lateral separation in each waiting
# area. The offset eases out before the central passing lanes in R21.
_STATION = 182.40
_SETBACK = 1.08
# Near side, approach, signal start, cruise speed, first-foot phase, blinks.
_BEATS = (
    (-1, 1.40, 21.05, 1.864, .755,
     [1.21, 4.42, 7.86, 11.14, 11.56, 15.9, 19.55, 23.08, 27.29,
      30.84, 33.67, 37.52, 41.96, 45.14]),
    (1, 9.84, 21.23, 1.865, .24,
     [2.13, 5.08, 9.72, 13.23, 16.07, 20.85, 24.29, 28.61, 28.98,
      32.14, 35.33, 39.28, 43.11, 46.48]),
)


def _cloth(mats):
    # Preserve each original chart, weave normals and roughness channel.
    for key, base, colour in (
        ("ink", "r69_harbour", (.042, .059, .091)),
        ("ink_arm", "r70_baffle", (.049, .067, .101)),
        ("black", "r69_storm", (.022, .032, .041)),
        ("black_arm", "r70_arm", (.025, .036, .049)),
        ("khaki", "r69_pack", (.188, .173, .116)),
        ("web", "r69_binding", (.054, .047, .032)),
        ("mask", "r69_veil", (.155, .172, .174)),
        ("cotton", "r59_group_veil", (.607, .736, .788)),
        ("graphite", "r70_tweed", (.096, .097, .105)),
        ("shoe", "r70_trail", (.055, .062, .073)),
        ("plum", "r60_ivory", (.163, .057, .069)),
        ("berry", "r60_sleeve", (.178, .069, .081)),
        ("storm", "r65_storm_shell", (.102, .047, .054)),
        ("shadow", "r41_jacket_r33_r18_slate", (.082, .044, .046)),
        ("shadow_arm", "r41_sleeve_r33_r18_slate", (.094, .052, .055)),
        ("hat", "r69_cap", (.463, .365, .285)),
        ("edge", "r69_rib", (.328, .221, .167)),
        ("stripe", "r69_fold", (.708, .612, .447)),
        ("jeans", "r41_denim_r33_r16_graphite", (.063, .088, .127)),
    ):
        mats["r72_cross_"+key] = dict(mats[base], texture_tint_linear=list(colour))


def _outfit(i, part):
    head = part in ("head", "lids")
    if not i:
        # The commuter carries a warm olive canvas pack. R70 supplied
        # compatible gloves and clearance over the raised leg at the kerb.
        source = "R69_ArcadeWalk" if head or part=="torso" else "R21_Walk_1_1"
        shades = dict(r12_parka="ink" if part=="torso" else "ink_arm",
                      r18_night="black" if part=="torso" else "black_arm",
                      r12_denim="black" if part=="torso" else "graphite",
                      r69_pack="khaki", r61_band="web", r18_mask="mask", r12_canvas="shoe")
    else:
        # A raised storm collar, watch, open hands and knitted folded hat.
        # Use the head and matching blink together, no independent eye rig.
        source = "R69_RedEntry" if head else "R08_Walk_03"
        if part.startswith("thigh_"):
            source = "R21_Walk_1_1"
        shades = dict(r12_fleece="plum", r12_parka="berry", r65_storm_shell="storm",
                      r18_slate="shadow" if part=="torso" else "shadow_arm",
                      r69_cap="hat", r69_rib="edge", r69_fold="stripe",
                      r18_night="cotton" if head else "shadow_arm",
                      r12_twill="jeans", r12_denim="jeans")
    return source+"_"+part, shades


def _sole(root, scene, source, name):
    """Extend only the existing sole wall to meet the measured paving.

    R21 plants the nominal shoe at .164 m. The two R15 sidewalks here
    measure .1575 and .1600 m. A 6.5 mm compressed winter tread rests at
    the lower level and overlaps the other by 2.5 mm. Keep the original
    ankle pivot, laces and contact footprint in plan.
    """
    lines = (root/source["obj_path"]).read_text("utf8").splitlines()
    indices = [i for i, row in enumerate(lines) if row.startswith("v ")]
    # Engine OBJ vertex positions are centimetres.
    z = np.asarray([float(lines[i].split()[3]) for i in indices])
    if not np.isclose(z.min(), -7.8, atol=.001):
        raise ValueError("Unexpected sole on "+source["id"])
    depth = .65/_SCALE*_ramp(z, -6.42, -7.8)
    for j in np.flatnonzero(depth>0.):
        i = indices[j]
        row = lines[i].split()
        row[3] = f"{z[j]-depth[j]:.4f}"
        lines[i] = " ".join(row)
    rel = "meshes/"+name+".obj"
    (root/rel).write_text("\n".join(lines)+"\n", encoding="utf8", newline="\n")
    scene["custom_meshes"].append(dict(source, id=name, obj_path=rel))
    for key in ("r72_meshes", "r09_import_normals"):
        scene.setdefault(key, []).append(name)


def finish_crosspair(scene, folder):
    if scene.get("r72_crosspair") or not scene.get("r70_crosswear"):
        return
    root = Path(folder)
    props = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    known = {w["id"]:w for w in scene["r08_walkers"]}
    crew = scene["r38_crossers"]
    if any(uid in known for uid in _IDS) or crew["period_s"]!=96.:
        raise ValueError("Expected the original R38 crossing clock and free east tracks")
    _cloth(scene["materials"])
    pairs = dict(zip(_IDS, _IDS[::-1]))
    changed = []
    actors = 0
    for i, uid in enumerate(_IDS):
        side, approach, green, pace, phase, lids = _BEATS[i]
        w = dict(known[f"R21_Walk_1_{i}"], id=uid, style=2*i, scale=_SCALE, phase=phase,
                 station=_STATION, side=side, approach_at=approach, green_at=green,
                 pace=pace, r72_setback=_SETBACK, r23_gaze=20+i, r29_lids=list(lids))
        initial = a1_motion.sample(w, 0.)
        start = _xy(_STATION+_SETBACK, side*18.71)
        if dist(initial["torso"][:2], start) > 1.e-6:
            raise ValueError("R72 waiting strip is missing from the crossing solver")
        for part in a1_motion.parts(w):
            donor, colours = _outfit(i, part)
            a = deepcopy(props[donor])
            spec = specs[a["mesh_id"]]
            name = uid+"_"+part
            e, n, z, pitch, yaw = initial[part]
            a.update(id=name, size_m=[_SCALE]*3, position_en_m=[e,n,z],
                     bearing_deg=yaw, pitch_deg=pitch, roll_deg=0.,
                     tags=["R08_Walk", "R21_Crossing", "R72_CrossPair"])
            if part.startswith("shoe_"):
                mid = f"R72_East_{i}_{part}"
                _sole(root, scene, spec, mid)
                a["mesh_id"] = mid
                changed.append(mid)
            overrides = a["material_overrides"]
            slots = set(spec["materials"])
            overrides.update({s:"r72_cross_"+v for s,v in colours.items() if s in slots})
            if not overrides.keys() <= slots or not (slots|set(overrides.values())) <= scene["materials"].keys():
                raise ValueError("Missing east crossing wardrobe on "+name)
            scene["props"].append(a)
            actors += 1
        scene["r08_walkers"].append(w)
    scene["r21_pairs"].update(pairs)
    crew["pairs"].update(pairs)
    scene["r72_crosspair"] = dict(
        estimated=True, pairs=pairs, period_s=crew["period_s"], meshes=changed,
        station_m=_STATION, setback_m=_SETBACK, actors=actors,
    )
