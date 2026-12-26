"""Two independent R30 hall passengers, using the R35 winter clothing and skin.

No lighting, head motion, floor placement or station geometry is authored here.
The card, phone and casework are original props in the wearers' hand frames.
"""
from collections import Counter
from math import cos, degrees, pi, radians, sin
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r14_commuters as people
from . import a1_r27_costume as costume
from .a1_r13_mall import _retain
from .a1_r23_visitors import _part
from .a1_r29_portrait import CENTRES, EYE_X, EYE_Z, _compact
from .a1_r35_hands import _Hand, _fit


_PASSENGERS = (("Exit", "North", 0), ("Reader", "Companion", 1))


def _materials(mats):
    # Keep the two original coat colourways but use the tailored chest
    # chart separately from the sleeves. The skin maps are not relit.
    for key, parent, tint in (
        ("r37_olive_chest", "r33_r12_parka_chest", (.125, .152, .118)),
        ("r37_olive_arm", "r33_r12_parka", (.125, .152, .118)),
        ("r37_yoke", "r33_r18_night", (.054, .077, .070)),
        ("r37_ochre", "r33_r18_rust", (.72, .19, .056)),
        ("r37_cream", "r33_r18_oat", (.86, .72, .52)),
    ):
        mats[key] = dict(mats[parent], texture_tint_linear=list(tint))
    for key, rgb, rough, metal in (
        ("r37_ticket", (.138, .393, .535), .49, .018),
        ("r37_print", (.806, .857, .808), .48, .017),
        ("r37_case", (.247, .287, .314), .42, .047),
        ("r37_rim", (.351, .385, .39), .31, .48),
        ("r37_camera", (.063, .087, .115), .174, .137),
    ):
        mats[key] = dict(mats["r14_skin_0"], base_color=list(rgb),
                         metallic=metal, specular=.37, roughness=rough)


def _head(load, look, style):
    """Bring the R35 portraits into R30's baked neutral head frame."""
    portrait = load(f"R29_{look}_head")
    eyes = f"r29_eyes_{style}"
    if eyes not in portrait.materials_used:
        # R36 separated the two eyes of each walking principal. These two
        # passengers retain R30's one-piece moving head and local pivot.
        for side, sign in (("l", 1), ("r", -1)):
            globe = load(f"R36_{look}_eye_{side}")
            people._append(portrait, globe, (EYE_X, sign*CENTRES[style], EYE_Z))
    # Convergence and downward glance towards the reader's screen.
    for j in {t-1 for f in portrait._faces_by_mat[eyes] for _, t, _ in f}:
        u, v = portrait._uvs[j]
        portrait._uvs[j] = (u+(.021 if style else .003), v+(.116 if style else .012))
    if style:
        accessory = MeshBuilder()
        part = _part(accessory)
        costume._mask(part, "r18_mask")
        for side in (1, -1):
            path = [(.070, .071, .11), (.039, .074, .13), (.018, .077, .145),
                    (-.003, .075, .135), (-.002, .074, .103), (.021, .075, .092),
                    (.055, .063, .064)]
            costume._pipe(part, "r18_elastic", [(x, side*y, z) for x, y, z in path], .0014)
        people.rig._smooth(accessory)
        people._append(portrait, accessory, (0., 0., 0.))
    # R23 walker heads were split 525 mm above the pelvis, R30 at 535 mm.
    # Reader's original downward tilt preceded the R30 animation split.
    angle = -.33 if style else 0.
    head = MeshBuilder()
    people._append(head, portrait, (.010*sin(angle), 0., -.010*cos(angle)), degrees(angle))
    return head


def _rounded(mb, mat, x, z, width, height, radius, a, b):
    """Rounded rectangle in XZ with its thickness along the palm normal."""
    ring = []
    for i, (dx, dz) in enumerate(((1, -1), (-1, -1), (-1, 1), (1, 1))):
        for j in range(5):
            angle = -(i+j*.25)*pi*.5
            ring.append((x+dx*(height*.5-radius)+radius*cos(angle),
                         z+dz*(width*.5-radius)+radius*sin(angle)))
    mb.add_loft([[(u, y, v) for u, v in ring] for y in sorted((a, b))],
                mat, cap_start=True, cap_end=True)


def _object(mb, phone):
    part = _part(mb)
    if phone:
        # The display faces inward. The camera island sits above the index
        # finger on the opposite side of the phone.
        _rounded(mb, "r37_case", .024, -.373, .071, .149, .010, -.0035, .0065)
        _rounded(mb, "r37_camera", .024, -.373, .069, .145, .009, -.004, -.0034)
        _rounded(mb, people.PHONE, .024, -.373, .064, .140, .007, -.0042, -.0039)
        _rounded(mb, "r37_rim", .078, -.354, .026, .032, .006, .0064, .008)
        for x in (.071, .085):
            part.link("r37_camera", (x, .0078, -.354), (x, .0095, -.354), .0059, n=16)
            part.link(people.PHONE, (x, .0094, -.354), (x, .0098, -.354), .0033, n=16)
        part.box(.045, .0014, -.409, .023, .004, .0018, "r37_rim")
    else:
        # Anonymous contactless pass, matte polymer, no issuer or number.
        _rounded(mb, "r37_ticket", .040, -.375, .054, .086, .003, -.0066, -.0054)
        part.box(.073, -.00665, -.399, .005, .00024, .048, "r37_print")
        for i in range(3):
            h = .003+.0032*i
            points = [(.063+h*cos(t), -.00672, -.36+h*sin(t))
                      for t in np.linspace(-.91, .91, 9)]
            costume._pipe(part, "r37_print", points, .00049)


def _grip(lower, look, style, sign):
    """Curl fingers against the rear face, thumb pad reaching across the edge."""
    hand = _Hand(look, sign)
    hand.roll, hand.turn, hand.curl = .01, .0, .32
    skin, nails = f"r14_skin_{style}", f"r14_nail_{style}"
    index = _fit(lower, skin, 0, hand.palm())
    for k in range(4):
        finger, nail = hand.finger(k)
        # The front of the case/card lies 6.5 mm from the local centre.
        distance = (finger[:, :, 1]*sign).min(1)
        shift = (distance-6.42)*np.array([1., 1., .93, .72, .4, .17, .06, 0.])
        finger[:, :, 1] -= sign*shift[:, None]
        nail[:, :, 1] -= sign*np.interp(nail[:, :, 2], finger[:, :, 2].mean(1), shift)
        index = _fit(lower, skin, index, finger)
        _fit(lower, nails, k*80, nail)
    thumb = hand.thumb()
    target = np.array([-9.1, -13., -14.8, -14.9, 7.4, 19.]) if style else np.array(
        [.21, -3.13, -4.8, -5., 8.3, 19.])
    thumb[:, :, 1] += (target*sign-thumb[:, :, 1].mean(1))[:, None]
    _fit(lower, skin, index, thumb)
    _object(lower, style == 1)


def _arms(body, load, look, style, hip):
    for side, sign in (("l", 1), ("r", -1)):
        upper = load(f"R08_Figure_{style}_upper_{side}")
        lower = load(f"R27_{look}_lower_{side}")
        holding = sign == (1 if style else -1)
        if holding:
            _grip(lower, look, style, sign)
            pitch, yaw, bend, bearing = (19., 8., 118., -43.) if style else (11., -14., 107., 47.)
            # Roll the forearm and all its contents about the same axis.
            # The watch, fingers and phone never move relative to the cuff.
            twist = .48 if style else -.34
            origin = (.021*sign*sin(twist), .021*sign*(1.-cos(twist)), 0.)
            turned = MeshBuilder()
            people._append(turned, lower, origin, yaw=degrees(twist))
            lower = turned
        else:
            pitch, yaw, bend, bearing = (-8., 17., 14., -4.) if style else (-11., -12., 18., 1.)
        shoulder = (0., sign*.192, hip+.453)
        a, b = radians(pitch), radians(yaw)
        elbow = (.305*sin(a)*cos(b), shoulder[1]+.305*sin(a)*sin(b),
                 shoulder[2]-.305*cos(a))
        people._append(body, upper, shoulder, pitch, yaw)
        people._append(body, lower, elbow, bend, bearing)


def _body(load, look, style):
    body = MeshBuilder()
    hip = .078+.865*cos(radians(12.))
    torso = load("R23_R18_Companion_coat" if style else "R29_North_torso")
    if not style:
        torso._faces_by_mat["r37_olive_chest"] = torso._faces_by_mat.pop("r12_parka")
    people._append(body, torso, (0., 0., hip))
    _arms(body, load, look, style, hip)
    # The R35 hand UVs are continuous across the palm. Place them on the
    # featureless side of the R35 dermis chart, away from eyes and lips.
    for t in {j-1 for f in body._faces_by_mat[f"r14_skin_{style}"] for _, j, _ in f}:
        u, v = body._uvs[t]
        body._uvs[t] = (.060+.091*u, .257+.31*v)
    # Exactly preserve the R14 standing leg/sole transforms. The R16 static
    # tailoring pass edits the arms and torso only.
    pattern = people._parts(style, neck_fit=True)
    knee = .078+.43*cos(radians(12.))
    for side, sign in (("_l", 1), ("_r", -1)):
        y = sign*.097
        people._append(body, pattern["thigh"+side], (0., y, hip), 12.)
        people._append(body, pattern["shin"+side], (.435*sin(radians(12.)), y, knee), -12.)
        people._append(body, pattern["shoe"+side], (.005*sin(radians(12.)), y, .078), yaw=sign*4)
    return body


def finish_interior(scene, folder):
    """Keep R30 actor IDs, pivots, waiter motion and shared source meshes intact."""
    if scene.get("r37_interior"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    actors = {a["id"]: a for a in scene["props"]}
    mats = scene["materials"]
    _materials(mats)
    def load(mid):
        mb = MeshBuilder(mid)
        _retain(mb, (root/specs[mid]["obj_path"]).read_text("utf8"), Counter())
        return mb
    ids = []
    for role, look, style in _PASSENGERS:
        overrides = {
            f"r14_face_{style}": f"r35_skin_{style}", f"r14_skin_{style}": f"r35_skin_{style}",
            "r14_hair_0": "r35_r14_hair_0", "r14_hair_1": "r35_r16_alt_hair_1",
            "r14_root_1": "r16_alt_root_1", "r14_lock_1": "r16_alt_lock_1",
            "r18_mask": "r33_r18_mask_veil", "r18_rust": "r37_ochre", "r18_oat": "r37_cream",
            "r12_parka": "r37_olive_arm", "r18_night": "r37_yoke", "r12_wool": "r33_r18_brick",
            "r12_knit": "r33_r16_plum",
        }
        for part, build in (("head", _head), ("body", _body)):
            actor = actors["R23_Visitor_"+role+("_head" if part == "head" else "")]
            old = specs[actor["mesh_id"]]
            mid = f"R37_{role}_{part}"
            if old["id"] != f"R30_{role}_{part}" or mid in specs:
                raise ValueError("Unexpected R30 passenger mesh at "+mid)
            mb = build(load, look, style)
            mb.name = mid
            _compact(mb)
            slots = mb.materials_used
            mapped = {s: overrides.get(s, "r33_"+s if "r33_"+s in mats else s) for s in slots}
            if not (set(slots) | set(mapped.values())) <= mats.keys():
                raise ValueError("Missing R37 passenger surface on "+mid)
            rel = f"meshes/{mid}.obj"
            mb.export_obj(root/rel)
            scene["custom_meshes"].append(dict(old, id=mid, obj_path=rel, materials=slots))
            actor.update(mesh_id=mid, material_overrides={s:k for s,k in mapped.items() if s != k})
            for field in ("r37_meshes", "r09_import_normals"):
                registered = scene.setdefault(field, [])
                if mid not in registered:
                    registered.append(mid)
            ids.append(mid)
    scene["r37_interior"] = ids
