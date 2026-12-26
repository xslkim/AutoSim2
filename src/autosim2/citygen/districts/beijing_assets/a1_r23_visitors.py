"""Small, stationary groups in the existing A1 interiors and bus shelter.

These are scenic poses, not people inferred from a photograph. All dimensions
are metres. The existing walking rigs and their animation tables stay intact.
"""
from __future__ import annotations

from copy import copy
from math import cos, radians, sin
from pathlib import Path

from . import a1_r14_commuters as people
from . import a1_r16_ped as tailor
from . import a1_r18_coats as apparel
from .a1_r16_rider import _pose_limb
from .a1_r09_storefront import FRONT
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, ST_BRG, _line_point, _st_point


MeshBuilder = people.MeshBuilder
SIDES = (("_l", 1), ("_r", -1))


def _part(mb):
    return people.life._Part(mb, (0., 0.), 0., 90.)


def _cup(mb, x, y, z, sleeve):
    """Plain paper cup, folded bottom, corrugated warmer and snap-on lid."""
    # The hands were modelled to hold a flat phone. Curve the inside of the
    # thumb around the paper sleeve without translating the entire wrist.
    for mat, faces in mb._faces_by_mat.items():
        if not mat.startswith(("r14_skin_", "r14_nail_")):
            continue
        for idx in {v - 1 for face in faces for v, _, _ in face}:
            u, v, h = mb._verts[idx]
            if not z < h < z + .129:
                continue
            dx, dy = u - x, v - y
            r = (dx * dx + dy * dy)**.5
            ri = .033 + .091 * (h - z) + (.002 if .029 < h - z < .092 else 0.)
            if 0. < r < ri:
                mb._verts[idx] = x + dx * ri / r, y + dy * ri / r, h
    p = _part(mb)
    for mat, profile in (
        (apparel.MASK, ((0., .031), (.005, .031), (.008, .032), (.115, .043))),
        (sleeve, ((.029, .036), (.033, .037), (.087, .042), (.092, .042))),
        (people.cut.SOLE, ((.112, .045), (.119, .045), (.121, .041), (.129, .039))),
    ):
        p.shell(mat, [(z + h, x, y, r, r) for h, r in profile], 18, 1.)
    p.oval(people.cut.SOLE, x + .029, y, z + .13, .008, .013, .004)


def _limb(mb, piece, a, b, length):
    # The limb helper scales longitudinally. Never stretch the shared pattern.
    _pose_limb(mb, copy(piece), a, b, length)


def _arm(mb, parts, side, d, hip, pitch, elbow, grip):
    angle = radians(pitch)
    shoulder = (-.453 * sin(angle), d * .207, hip + .453 * cos(angle))
    _limb(mb, parts["upper" + side], shoulder, elbow, .305)
    _limb(mb, parts["lower" + side], elbow, grip, .324)


def _standing_base(mb, parts, hip, pitch):
    people._append(mb, parts["torso"], (0., 0., hip), pitch)
    for side, d in SIDES:
        knee = (.039 + d * .048, d * .116, .505)
        ankle = (d * .087, d * .119, .078)
        _limb(mb, parts["thigh" + side], (0., d * .097, hip), knee, .435)
        _limb(mb, parts["shin" + side], knee, ankle, .43)
        people._append(mb, parts["shoe" + side], ankle, yaw=d * 8.)


def _turn_head(mb, degrees):
    """Look across the desk. Only rotate face, hair and neck above the collar."""
    angle = radians(degrees)
    vi, ni = set(), set()
    for mat, faces in mb._faces_by_mat.items():
        if mat.startswith("r14_"):
            for face in faces:
                for v, _, n in face:
                    vi.add(v - 1)
                    ni.add(n - 1)
    for seq, keys, origin in ((mb._verts, vi, .535), (mb._normals, ni, 0.)):
        for i in keys:
            x, y, z = seq[i]
            a = angle * min(1., max(0., (z - .516) / .052)) if origin else angle
            seq[i] = x*cos(a) - y*sin(a), x*sin(a) + y*cos(a), z


def _seated(parts, *, cafe):
    """Two different seats. Keep the forearms above the table and feet beside its base."""
    mb = MeshBuilder()
    seat = .684 - .18 if cafe else .63 - .16
    hip = seat + .104
    pitch = -3. if cafe else -12.
    body = copy(parts["torso"])
    if cafe:
        # Fold the soft satchel against the short timber chair back. The table
        # comes within 166 mm of the pelvis at the near edge.
        body._verts = [(x * (1. - (.44 if x < 0 else .065)
                              * min(1., max(0., (.342 - z) / .104))), y, z)
                       for x, y, z in body._verts]
    people._append(mb, body, (0., 0., hip), pitch, look_down=True)
    for side, d in SIDES:
        if cafe:
            knee = (.389, d * .154, .486)
            ankle = (.281 + .014 * d, d * .208, .078)
            elbow = (.062, d * .231, .838 + .022 * d)
            hand = (.357 if d < 0 else .327, d * .14, .82 if d < 0 else .798)
        else:
            knee = (.417, d * .145, .511)
            ankle = (.414 + .101 * d, d * .168, .078)
            elbow = (.223, d * .203, .748 - d * .012)
            hand = (.466, d * .042, .855 - d * .015)
        start = len(mb._verts)
        _limb(mb, parts["thigh" + side], (0., d * .097, hip), knee, .435)
        # Soft tissue flattens at the seat. Keep a shallow gradient to avoid
        # collapsing rings to the same plane and preserve the fabric UVs.
        for i in range(start, len(mb._verts)):
            x, y, z = mb._verts[i]
            if z < seat + .006 and x < .27:
                z = seat + .002 + .08 * (z - seat)
            if cafe and z > .668 and x > .136:
                z = .668 + .126 * (z - .668)
            mb._verts[i] = x, y, z
        _limb(mb, parts["shin" + side], knee, ankle, .43)
        people._append(mb, parts["shoe" + side], ankle, yaw=d * (38. if cafe else 9.))
        _arm(mb, parts, side, d, hip, pitch, elbow, hand)
    if cafe:
        _cup(mb, .366, -.089, .931 - .18, apparel.MOSS)
    else:
        phone = MeshBuilder()
        p = _part(phone)
        p.box(0., 0., -.055, .012, .078, .153, people.cut.SOLE)
        p.box(-.0064, 0., -.049, .0014, .072, .141, people.PHONE)
        people._append(mb, phone, (.482, .001, .854), 36., -5.)
        # The carrier rests on the adjacent slats, clear of both handrails.
        bag = MeshBuilder()
        apparel._bag(_part(bag))
        people._append(mb, bag, (-.021, -.216, seat + .588))
    return mb


def _staff_uniform(parts):
    """Keep the shared head and sleeves. Omit the street pack under the apron."""
    uniform = MeshBuilder()
    p = _part(uniform)
    cut = people.cut
    shell = cut._jacket(p, 2, cut.SNOW, 1.02)
    for d in (-1, 1):
        cut._band(p, apparel.MOSS,
                  [(-.102, .089*d, .464), (-.045, .083*d, .511),
                   (.043, .083*d, .501), (.113, .077*d, .434),
                   (.127, .079*d, .365)], .027, .003, shell)
    # Shape the apron over the curved jacket front instead of a flat panel.
    last = None
    for z, width in ((-.148, .148), (-.033, .145), (.061, .141), (.143, .135),
                     (.2, .115), (.301, .102), (.382, .099)):
        row = []
        for j in range(-8, 9):
            y = j * width / 8
            x = cut._front(shell, y, max(.007, z)) + .016
            row.append((x + .002 * cos(j * 1.8), y, z))
        if last:
            for a, b, c, e in zip(last, last[1:], row, row[1:]):
                uniform.add_quad(a, b, e, c, apparel.MOSS)
        last = row
    p.box(.157, .042, .306, .014, .073, .036, apparel.MASK)
    p.box(.165, .04, .319, .002, .046, .006, apparel.SEAM)
    people._head(p, 2, True)
    people.rig._smooth(uniform)
    people.share_smooth_vertices(uniform)
    tailor._jacket(uniform, 2)
    tailor._expression(uniform, 2)
    tailor._hair(uniform, 2)
    return dict(parts, torso=uniform)


def _pickup(parts, *, staff=False, takeaway=False):
    mb = MeshBuilder()
    hip, pitch = .934, (-7. if staff else -2.)
    if staff:
        parts = _staff_uniform(parts)
    if not takeaway:
        body = copy(parts["torso"])
        body._verts, body._normals = list(body._verts), list(body._normals)
        _turn_head(body, 19.)
        parts = dict(parts, torso=body)
    _standing_base(mb, parts, hip, pitch)
    for side, d in SIDES:
        if d == 1:
            if takeaway:
                elbow, hand = (.094, .229, 1.091), (.346, .157, 1.259)
                cup = .352, .108, 1.193, apparel.PAPER
            else:
                # Both counter poses face the existing desk, 0.82 m from
                # its centre. Countertop z=1.211 and finished floor z=.193.
                elbow, hand = (.158, .222, 1.096), (.459, .149, 1.084)
                cup = .466, .1, 1.211 - .193, apparel.PAPER if staff else apparel.INK
        elif staff:
            elbow, hand = (.147, -.228, 1.096), (.432, -.131, 1.068)
        else:
            elbow, hand = (-.043, -.209, 1.089), (.032, -.216, .767)
        _arm(mb, parts, side, d, hip, pitch, elbow, hand)
    _cup(mb, *cup)
    return mb


def finish_visitors(scene, folder):
    """Bake independent static actors after R22, using only in-scene materials."""
    if any(a["id"].startswith("R23_Visitor_") for a in scene["props"]):
        return
    root = Path(folder)
    patterns = {}

    def pattern(style):
        if style not in patterns:
            parts = people._parts(style, neck_fit=True)
            tailor._dress(parts, style, static=True)
            patterns[style] = parts
        return patterns[style]

    def place(key, mesh, style, color, point, floor, bearing, scale=1.):
        name = "R23_Visitor_" + key
        mesh.name = name
        slots = mesh._faces_by_mat
        coat = tailor.COATS[style]
        if color != coat:
            slots.setdefault(color, []).extend(slots.pop(coat))
        tailor._compact(mesh)
        rel = f"meshes/{name}.obj"
        mesh.export_obj(root / rel)
        scene["custom_meshes"].append(dict(id=name, category="prop", source="generated",
            obj_path=rel, materials=mesh.materials_used))
        scene["props"].append(dict(id=name, category="props", kind="mesh", mesh_id=name,
            position_en_m=[*point, floor], size_m=[scale]*3, bearing_deg=bearing % 360.,
            pitch_deg=0., roll_deg=0., material="ped_cloth_dark", material_overrides={},
            cast_shadow=True, source="generated", tags=["R23_Visitor"]))
        scene.setdefault("r23_meshes", []).append(name)
        scene.setdefault("r09_import_normals", []).append(name)

    def street(s, r):
        return _line_point(RJ_ORIGIN, RJ_BRG, s, r)

    place("Bench", _seated(pattern(2), cafe=False), 2, "r18_slate",
          street(43.88, 18.391), .16, RJ_BRG - 90.)
    place("Cafe", _seated(pattern(1), cafe=True), 1, "r18_brick",
          street(34.325 + .607, FRONT + 1.94), .18, RJ_BRG + 180.)
    place("Server", _pickup(pattern(2), staff=True), 2, apparel.FLAX,
          street(72.69, FRONT + 10.10), .193, RJ_BRG - 90.)
    place("Counter", _pickup(pattern(0)), 0, apparel.INK,
          street(71.965, FRONT + 8.46), .193, RJ_BRG + 90.)

    shopper = people._standing(pattern(1), phone=True)
    apparel._accessory(shopper, bag=True, static=True)
    place("Shopper", shopper, 1, "r16_sand", street(69.10, FRONT + 1.82),
          .205, RJ_BRG - 54., .944)
    place("Takeaway", _pickup(pattern(2), takeaway=True), 2, apparel.MOSS,
          street(66.82, FRONT - .97), .16, RJ_BRG - 33., 1.025)

    # Follow the translated A1 portal, not the stationary viaduct. Leave all
    # closed gates clear. One passenger pauses on the concourse side of the
    # left bank; the other stands aside in the right-hand lobby.
    face = -60.60 + scene["r20_station"]["offset_u_m"]
    passenger = people._standing(pattern(0), phone=False)
    apparel._accessory(passenger, hat=apparel.RUST, static=False)
    place("Exit", passenger, 0, "r16_olive", _st_point(face + 3.75, -1.93),
          .76, ST_BRG + 163., 1.039)
    reader = people._standing(pattern(1), phone=True)
    apparel._accessory(reader, mask=apparel.MASK, hat=apparel.FLAX, static=True)
    place("Reader", reader, 1, "r18_brick", _st_point(face + 2.88, 2.65),
          .76, ST_BRG - 125., .984)
