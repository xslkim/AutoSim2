"""Winter clothes for the near pair on the eastern Hongda crossing.

No new actors or bones. The two original R21 walkers retain their exact
paths, joints, scale, sole geometry and gaze channels. A second 48 s leg
using exchanged motion tracks is needed for a continuous identity loop.
"""
from collections import Counter
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r14_commuters as people
from .a1_r12_clothing import _cloth
from .a1_r13_mall import _retain
from .a1_r23_visitors import _part
from .a1_r27_costume import _pipe
from .a1_r29_portrait import CENTRES, EYE_X, EYE_Z, _compact


_EAST = ("R21_Walk_1_0", "R21_Walk_1_1")


def _palette(mats):
    # Linear tints on the existing R33 woven, brushed and quilted PBR maps.
    for name, source, tint in (
        ("cinnamon", "r12_wool", (1.04, .41, .158)),
        ("mulberry", "r18_oat", (.292, .046, .069)),
        ("linen", "r18_oat", (1.03, .82, .602)),
        ("hide", "r12_suede", (.123, .053, .036)),
        ("sage", "r12_parka", (.24, .499, .469)),
        ("sage_chest", "r12_parka_chest", (.24, .499, .469)),
        ("teal", "r18_night", (.049, .173, .182)),
        ("slate", "r18_mask_veil", (.669, .829, .902)),
        ("canvas", "r12_webbing", (.634, .331, .102)),
        ("tape", "r12_webbing", (.171, .179, .149)),
        ("heather", "r12_twill", (.374, .355, .324)),
    ):
        mats["r38_"+name] = dict(mats["r33_"+source], texture_tint_linear=list(tint))
    for name, tone, rough, metal in (
        ("clasp", (.664, .531, .365), .375, .65),
        ("cap", (.124, .137, .145), .496, .074),
        ("enamel", (.614, .326, .193), .341, .269),
        ("earcup", (.677, .652, .601), .472, .133),
        ("hinge", (.306, .317, .312), .337, .49),
    ):
        mats["r38_"+name] = dict(mats["r14_acetate"], base_color=list(tone),
                                  roughness=rough, metallic=metal)


def _headphones(p):
    """Padded earcups over the mask elastic and a band following the hair."""
    for sign in (1, -1):
        for mat, profile in (
            ("r38_cap", ((.070,.030,.035),(.076,.037,.045),(.085,.038,.046),
                         (.091,.036,.043),(.093,.033,.041))),
            ("r38_earcup", ((.091,.034,.042),(.096,.035,.042),(.104,.033,.040),
                            (.109,.029,.035),(.111,.022,.029))),
            ("r38_hinge", ((.109,.022,.028),(.1116,.022,.028),(.112,.021,.027))),
        ):
            def loop(offset, rx, rz):
                return [(.009+rx*cos(t)-.005*sin(t), sign*offset, .125-rz*sin(t))
                        for t in (tau*j/32 for j in range(32))]
            p.mb.add_loft([loop(*v) for v in profile], mat, cap_start=True,
                          cap_end=True, flip=sign < 0, uv_scale_m=.15)
        p.link("r38_hinge", (.012, sign*.09, .19), (.011, sign*.098, .161), .0065)
        p.link("r38_cap", (.011, sign*.095, .160), (.011, sign*.105, .160), .0077, n=14)
        p.link("r38_earcup", (.011, sign*.104, .160), (.011, sign*.106, .160), .0043, n=14)
    # The short cut has its part on the right and a higher crown on the
    # left. The sprung headband follows that difference under compression.
    path = np.array([(-.09,.184),(-.084,.203),(-.077,.218),(-.068,.234),
                     (-.056,.250),(-.043,.263),(-.025,.275),(-.009,.281),
                     (.009,.285),(.025,.286),(.045,.284),(.059,.278),
                     (.071,.268),(.079,.256),(.084,.241),(.087,.216),(.09,.184)])
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    bands = []
    for (y,z), (a,b) in zip(path, tangent):
        bands.append([(.012+.013*cos(t), y+.0055*b*sin(t), z-.0055*a*sin(t))
                      for t in (tau*j/12 for j in range(12))])
    p.mb.add_loft(bands, "r38_earcup", cap_start=True, cap_end=True)


def _head(load, look, style):
    head = load(f"R29_{look}_head")
    # R36 head/eye resources carry local transforms for the four promenade
    # walkers. Bake the pair locally so the original R23 gaze pivot drives
    # the entire crossing head, without adding any eye tracks.
    key = f"r29_eyes_{style}"
    if key not in head.materials_used:
        for part, sign in (("l", 1), ("r", -1)):
            eye = load(f"R36_{look}_eye_{part}")
            people._append(head, eye, (EYE_X, sign*CENTRES[style], EYE_Z))
    if style == 0:
        extra = MeshBuilder()
        _headphones(_part(extra))
        people.rig._smooth(extra)
        people._append(head, extra, (0., 0., 0.))
    return head


def _pack(p):
    """A folded hood, insulated bottle, stretch pocket and zip pull."""
    _cloth(p, "r38_teal", ((.340,-.148,0.,.041,.092),(.385,-.157,0.,.064,.129),
                           (.426,-.151,0.,.073,.139),(.447,-.146,0.,.073,.14),
                           (.466,-.142,0.,.069,.139),(.493,-.116,0.,.064,.134),
                           (.502,-.096,0.,.055,.114),(.510,-.078,0.,.047,.079)), n=36)
    _pipe(p, "r38_sage", [(-.17-.041*cos(t), .129*sin(t), .451+.015*sin(t+.74))
                          for t in np.linspace(-1.68, 1.68, 27)], .0026)
    x, y = -.252, -.098
    for mat, profile in (
        ("r38_enamel", ((.218,.030),(.225,.033),(.350,.033),(.358,.031),(.36,.029))),
        ("r38_hinge", ((.359,.029),(.361,.029),(.365,.029))),
        ("r38_cap", ((.365,.029),(.366,.031),(.384,.031),(.387,.027))),
    ):
        p.shell(mat, [(z,x,y,r,r) for z,r in profile], 24, 1.)
    _cloth(p, "r38_tape", ((.184,-.241,y,.019,.029),(.224,x,y,.032,.036),
                           (.296,x,y,.035,.038),(.299,x,y,.036,.039),
                           (.306,x,y,.036,.039),(.309,x,y,.034,.037)), n=24)
    _pipe(p, "r38_clasp", [(-.295,.075,.195),(-.303,.082,.186),
                            (-.304,.08,.156),(-.296,.071,.173),(-.295,.075,.195)], .002)
    _pipe(p, "r38_tape", [(-.221,.067,.399),(-.209,.071,.437),(-.179,.056,.466),
                           (-.162,0.,.472),(-.180,-.058,.465),(-.221,-.065,.395)], .007)


def _scarf(mb, p):
    """Lay the scarf over the near shoulder, following the actual wool coat."""
    faces = np.asarray(mb._faces_by_mat["r12_wool"])[:, :, 0]-1
    tri = np.asarray(mb._verts)[faces]
    tri = tri[tri[:, :, 0].min(1)>.063]
    origin = tri[:, 0]
    a, b = tri[:, 1]-origin, tri[:, 2]-origin
    det = a[:, 1]*b[:, 2]-a[:, 2]*b[:, 1]
    det[abs(det)<1.e-10] = np.nan
    def front(y, z):
        dy, dz = y-origin[:, 1], z-origin[:, 2]
        u = (dy*b[:, 2]-dz*b[:, 1])/det
        v = (dz*a[:, 1]-dy*a[:, 2])/det
        depth = (origin[:, 0]+a[:, 0]*u+b[:, 0]*v)[(u>=0.)&(v>=0.)&(u+v<=1.)]
        return float(depth.max()) if len(depth) else .106
    rows = []
    for z in np.linspace(.214, .491, 32):
        t = (z-.214)/.277
        y = .075-.029*t+.005*sin(4.*t)
        rows.append((z, front(y,z)+.003, y, .012+.008*t, .037+.004*t))
    _cloth(p, "r38_linen", rows, power=.58)
    for z,x,y,rx,ry in (rows[1],rows[3]):
        _cloth(p, "r38_mulberry", [(z+h, x, y, rx+.0015, ry+.0014) for h in (0.,.004)], power=.58)
    z, x, y, _, _ = rows[0]
    for i in range(13):
        v = y+(i-6)*.0053
        _pipe(p, "r38_linen", [(x,v,z+.003), (x+.003,v,z-.007),
                               (x+.0045,v+.002*sin(i),z-.022-.005*cos(3.*i))], .00137)
    # Brass buckle and an inset keeper on the existing cross-body satchel.
    p.box(-.205, .059, .103, .006,.026,.064, "r38_hide")
    p.box(-.209, .059, .114, .004,.032,.018, "r38_clasp")
    p.box(-.212, .059, .114, .003,.022,.009, "r38_hide")


def _coat(load, style):
    mb = load("R23_R18_Companion_coat" if style else "R29_Commuter_torso")
    extra = MeshBuilder()
    if style:
        # Mirror the entire coat, belt and diagonal strap together to carry
        # the satchel on the left. Neither arm nor hip origin changes.
        mb._verts[:] = [(x, -y, z) for x,y,z in mb._verts]
        mb._normals[:] = [(x, -y, z) for x,y,z in mb._normals]
        for fs in mb._faces_by_mat.values():
            fs[:] = [(a,c,b) for a,b,c in fs]
        _scarf(mb, _part(extra))
    else:
        _pack(_part(extra))
    people.rig._smooth(extra)
    people._append(mb, extra, (0., 0., 0.))
    return mb


def _bare_hand(load, side):
    mb = load(f"R27_Companion_lower_{side}")
    # R35 fingertip UVs remapped onto the matching plain dermis region.
    for t in {t-1 for f in mb._faces_by_mat["r14_skin_1"] for _, t, _ in f}:
        u, v = mb._uvs[t]
        mb._uvs[t] = (.060+.091*u, .257+.31*v)
    return mb


def finish_crossers(scene, folder):
    """Register the near appearances and the two-track identity handoff."""
    if scene.get("r38_crossers"):
        return
    root = Path(folder)
    specs = {s["id"]: s for s in scene["custom_meshes"]}
    actors = {a["id"]: a for a in scene["props"]}
    mats = scene["materials"]
    pairs = {uid:scene["r21_pairs"][uid] for uid in _EAST}
    if tuple(pairs.values()) != _EAST[::-1]:
        raise ValueError("Unexpected eastern crosswalk partners")
    _palette(mats)

    def load(mid):
        mb = MeshBuilder(mid)
        _retain(mb,(root/specs[mid]["obj_path"]).read_text(encoding="utf8"),Counter())
        return mb

    for uid, name, look, style in (
        (_EAST[0], "Wool", "Companion", 1), (_EAST[1], "Shell", "Commuter", 0),
    ):
        donor = actors[("R14_Walk_00" if style else "R14_Walk_01")+"_head"]
        clothes = dict(donor["material_overrides"])
        clothes.update({
            "r18_oat":"r38_mulberry", "r18_mask":"r38_slate", "r12_knit":"r38_linen",
            "r12_wool":"r38_cinnamon", "r12_suede":"r38_hide", "r14_skin_1":"r35_skin_1",
            "r12_parka":"r38_sage", "r18_night":"r38_teal",
            "r12_denim":"r33_r16_graphite" if style else "r38_heather",
            "r12_canvas":"r38_hide" if style else "r33_r12_canvas",
        })
        for part in ("head", "torso", "upper_l", "upper_r", "lower_l", "lower_r",
                     "thigh_l", "thigh_r", "shin_l", "shin_r", "shoe_l", "shoe_r"):
            actor = actors[uid+"_"+part]
            source = specs[actor["mesh_id"]]
            mid, mb = source["id"], None
            palette = clothes.copy()
            if part == "head":
                mb = _head(load, look, style)
            elif part == "torso":
                mb = _coat(load, style)
                if not style:
                    palette.update(r12_parka="r38_sage_chest", r12_denim="r38_canvas",
                                   r12_webbing="r38_tape")
            elif part.startswith("upper_"):
                mid = f"R08_Figure_{style}_{part}"
            elif part.startswith("lower_"):
                if style:
                    mb = _bare_hand(load, part[-1])
                else:
                    mid = f"R27_Commuter_{part}"
            if mb is not None:
                mid = f"R38_{name}_{part}"
                mb.name = mid
                _compact(mb)
                rel = f"meshes/{mid}.obj"
                mb.export_obj(root/rel)
                specs[mid] = dict(source, id=mid, obj_path=rel, materials=mb.materials_used)
                scene["custom_meshes"].append(specs[mid])
                for field in ("r38_meshes", "r09_import_normals"):
                    ids = scene.setdefault(field, [])
                    if mid not in ids:
                        ids.append(mid)
            slots = specs[mid]["materials"]
            bound = {m:palette.get(m,"r33_"+m if "r33_"+m in mats else m) for m in slots}
            if not (set(slots)|set(bound.values())) <= mats.keys():
                raise ValueError("Missing crosswalk material on "+mid)
            actor.update(mesh_id=mid, material_overrides={k:v for k,v in bound.items() if k!=v})
    scene["r38_crossers"] = dict(pairs=pairs, period_s=96.)
