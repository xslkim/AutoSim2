"""Two stationary commuters in the Hongda cycle margin beside the A1 turn.

The riders' whereabouts and poses are scenic estimates. Frames are local
metres, X forward, Y left. Each bike and seated body share the tyre contact
datum, while each helmet and face share a separate anatomical neck pivot.
"""
from __future__ import annotations

from math import cos, radians, sin
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r10_hongda as hd
from . import a1_r13_cycles as cycle
from . import a1_r14_commuters as human
from . import a1_r16_rider as rig
from . import a1_r30_covers as kit
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices

_PLACEMENT = (
    # Role, chainage, distance from kerb, bearing, R13 type, R14 face.
    ("ScooterStop", 20.52, .82, 323., 4, 0),
    ("ScooterPhone", 25.07, .58, 338., 3, 1),
)
_HELMET, _LINING = "r33_cider", "r33_wine"
_GROUND = .015


def _scooter(style):
    """Running frame without kickstand. Leave more room for winter boots."""
    retro = style == 3
    raw = MeshBuilder()
    p = rig._Rolling(raw, (0., 0.), 0., 90.)
    cycle._wheels(p, True, style)
    cycle._moped(p, style)
    rng = Random(33110+style)
    if retro:
        # A rolled tote in the stock open wire basket.
        kit._bag(p, .631, .598, "r30_taupe", rng)
        kit._case(p, rng)
    else:
        kit._basket(p, rng)
    vertices = [(x+.054*max(-1., min(1., (x-.03)/.13)), y, z)
                for x, y, z in raw._verts]
    body = "r13_chalk" if retro else "r13_garnet"
    out = MeshBuilder()
    for name, triangles in raw._faces_by_mat.items():
        for face in triangles:
            out.add_triangle(*(vertices[i-1] for i, _, _ in face),
                             body if name == cycle.COAT else name,
                             uvs=tuple(raw._uvs[j-1] for _, j, _ in face))
    # Keep the hem high on the supporting leg, away from the exposed knee.
    # On the seated phone user both boots are down. Fold that quilt back.
    textile = MeshBuilder()
    rig._apron(rig._part(textile))
    cloth = _LINING if retro else rig.QUILT
    def drape(x, y, z):
        down = retro or y < 0.
        side = min(1., max(0., (abs(y)-.143)/.072))
        k = min(1., max(0., (.925-z)/.32))
        if down:
            z += max(0., .698-z)*side*(.89 if retro else .80)
        if retro:
            z -= .037*k
            x -= .021*k
            y *= 1.-.03*k
        if x > .267:
            z += (.032 if retro else -.013)*max(0., (z-.88)/.127)
        return x,y,z
    verts = [drape(*v) for v in textile._verts]
    for name, triangles in textile._faces_by_mat.items():
        for face in triangles:
            out.add_triangle(*(verts[i-1] for i, _, _ in face),
                             cloth if name==rig.QUILT else name,
                             uvs=tuple(textile._uvs[j-1] for _, j, _ in face))
    _smooth(out)
    share_smooth_vertices(out)
    return out


def _phone(out):
    """Gloved right hand, folded fingers and phone in a rubber bumper case."""
    origin = (.114, -.098, 1.244)
    device = MeshBuilder()
    p = rig._part(device)
    m = cycle.GRAPHITE
    p.box(0., 0., -.073, .012, .073, .146, m)
    p.box(-.0064, 0., -.066, .0014, .066, .13, human.PHONE)
    p.box(.007, .018, .041, .004, .027, .028, cycle.VINYL)
    for y in (.012, .024):
        p.link(cycle.LENS, (.009, y, .055), (.011, y, .055), .0048, n=8)
    p.oval(rig.GLOVE, .005, -.045, -.029, .026, .026, .046, 16)
    p.link(rig.WEB, (-.041, -.054, -.086), (.001, -.049, -.042), .038, .034, 14)
    for i in range(4):
        z = -.056+.018*i
        cycle._pipe(p, rig.GLOVE, [(.013, -.041, z), (.018, -.023, z+.004),
                                    (.014, -.009+i*.002, z+.007)], .0092, 7)
    p.link(rig.GLOVE, (-.014, -.04, -.029), (-.014, -.018, .007), .012, .01, 9)
    _smooth(device)
    share_smooth_vertices(device)
    pitch, yaw = -29., -19.
    human._append(out, device, origin, pitch, yaw)
    # Solve for the forearm cuff in the same tilted screen frame.
    x, y, z = -.036, -.054, -.081
    a, b = radians(pitch), radians(yaw)
    u = x*cos(a)-z*sin(a)
    return (origin[0]+u*cos(b)-y*sin(b), origin[1]+u*sin(b)+y*cos(b),
            origin[2]+z*cos(a)+x*sin(a))


def _head(torso, phone, pitch):
    """Bake the gaze into the mesh. Delta pitch/yaw are zero at frame 0."""
    cap = MeshBuilder()
    rig._helmet(cap)
    # Keep the existing R14 scarf and jacket collar on the stationary body.
    # Only the mobile webbing under the helmet needs to follow the jaw.
    cap._faces_by_mat[rig.WEB] = [
        f for f in cap._faces_by_mat[rig.WEB]
        if any(cap._verts[v-1][2] > .5681 for v, _, _ in f)]
    cap._faces_by_mat["r13_ink" if phone else _HELMET] = cap._faces_by_mat.pop(rig.HAT)
    cap._faces_by_mat["r13_chalk" if phone else "r13_garnet"] = cap._faces_by_mat.pop(rig.BODY)
    _smooth(cap)
    share_smooth_vertices(cap)
    # R14 torso has distinct material partitions for each complete face.
    head = MeshBuilder()
    head._verts = list(torso._verts)
    head._uvs = list(torso._uvs)
    head._normals = list(torso._normals)
    for name in list(torso._faces_by_mat):
        if name.startswith("r14_"):
            head._faces_by_mat[name] = torso._faces_by_mat.pop(name)
    human._append(head, cap, (0., 0., 0.))
    share_smooth_vertices(head)
    # The local pivot lies on the neck, below the chin and inside the scarf.
    height = .535
    head._verts[:] = [(x, y, z-height) for x, y, z in head._verts]
    posed = MeshBuilder()
    human._append(posed, head, (0., 0., 0.), -32. if phone else -1.5,
                  -18. if phone else 7.5)
    a = radians(pitch)
    pivot = [rig.HIP[0]-height*sin(a), 0., rig.HIP[2]+height*cos(a)]
    return posed, pivot


def _rider(style, face):
    phone = face == 1
    pitch = -10. if phone else -7.
    parts = human._parts(face, neck_fit=True)
    head, pivot = _head(parts["torso"], phone, pitch)
    body = MeshBuilder()
    human._append(body, parts["torso"], rig.HIP, pitch)
    # The walking rig has separated hip joints under the coat. The fabric
    # flattens over the crown of the saddle between them in a seated pose.
    seat = MeshBuilder()
    rig._part(seat).shell(human.cut.JEANS if phone else human.cut.DENIM, [
        (.742, -.320, 0., .076, .092), (.752, -.324, 0., .107, .123),
        (.781, -.322, 0., .124, .143), (.815, -.305, 0., .139, .158),
        (.848, -.292, 0., .123, .152)], 24, .74)
    _smooth(seat)
    share_smooth_vertices(seat)
    human._append(body, seat, (0., 0., 0.))
    wrist_phone = _phone(body) if phone else None
    for suffix, d in (("_l", 1), ("_r", -1)):
        hip = (rig.HIP[0], d*.094, rig.HIP[2])
        grounded = phone or d < 0
        if grounded:
            # Splay the bracing knee to clear the battery cowl, ankle below.
            knee = (-.034, d*.303, .493) if d < 0 else (-.013, .289, .513)
            ankle = (-.172, d*.318, .078) if d < 0 else (-.095, .325, .078)
        else:
            knee = (.123, .151, .764)
            ankle = (-.011, .086, rig.TREAD+.078)
        rig._pose_limb(body, parts["thigh"+suffix], hip, knee, .435)
        rig._pose_limb(body, parts["shin"+suffix], knee, ankle, .43)
        human._append(body, parts["shoe"+suffix], ankle, yaw=d*16. if grounded else 0.)
        shoulder = (rig.HIP[0]-.448*sin(radians(pitch)), d*(.19 if phone else .205),
                    rig.HIP[2]+.448*cos(radians(pitch)))
        if d < 0 and phone:
            elbow, wrist = (-.13, -.236, 1.014), wrist_phone
        else:
            x = .219 + (d*.033 if style == 3 else -.016*d) + .054 + .0075
            dz = (.986, 1.018, .973)[style-2]-.986
            elbow = (-.034-.009*d, d*.252, 1.045+.38*dz)
            wrist = (x-.075, d*.213, 1.026+dz)
            mitten = MeshBuilder()
            rig._glove(rig._part(mitten), d, x)
            _smooth(mitten)
            share_smooth_vertices(mitten)
            human._append(body, mitten, (0., 0., dz))
        rig._pose_limb(body, parts["upper"+suffix], shoulder, elbow, .305)
        forearm = parts["lower"+suffix]
        for tag in ("skin", "nail"):
            forearm._faces_by_mat.pop(f"r14_{tag}_{face}", None)
        rig._pose_limb(body, forearm, elbow, wrist, .257)
    share_smooth_vertices(body)
    return body, head, pivot


def _add(scene, root, mesh, key, origin, bearing):
    mesh.name = key
    mats = mesh.materials_used
    missing = set(mats)-scene["materials"].keys()
    if missing or not mats or len(mats)>60:
        raise ValueError(f"Unexpected scooter materials on {key}: {missing}")
    path = f"meshes/{key}.obj"
    mesh.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=key, obj_path=path, category="prop",
                                       materials=mats, source="generated"))
    scene["props"].append(dict(id=key, category="props", kind="mesh", mesh_id=key,
                               position_en_m=list(origin), bearing_deg=bearing,
                               pitch_deg=0., roll_deg=0., size_m=[1., 1., 1.],
                               material=mats[0], material_overrides={}, cast_shadow=True,
                               tags=["R33_Scooters"], source="generated"))
    for field in ("r33_meshes", "r09_import_normals"):
        scene.setdefault(field, []).append(key)


def finish_scooters(scene, folder):
    """Append independent vehicle, body and helmet/head meshes at each stop."""
    if scene.get("r33_scooters"):
        return
    root = Path(folder)
    mats = scene["materials"]
    mats[_HELMET] = dict(mats[rig.HAT], base_color=[.817, .438, .171])
    mats[_LINING] = dict(mats[rig.QUILT], texture_tint_linear=[.295, .093, .121])
    records = []
    for role, t, inset, bearing, style, face in _PLACEMENT:
        point = hd.street_edge(t, 1., -inset)
        origin = [*point, _GROUND]
        base = "R33_"+role
        vehicle = _scooter(style)
        body, head, pivot = _rider(style, face)
        hp = list(_Part(head, point, _GROUND, bearing).p(*pivot))
        _add(scene, root, vehicle, base+"_bike", origin, bearing)
        _add(scene, root, body, base, origin, bearing)
        _add(scene, root, head, base+"_head", hp, bearing)
        records.append(dict(id=base, role=role, scooter_id=base+"_bike", body_id=base,
                            head_id=base+"_head", pivot_en_m=hp, pivot_local_m=pivot,
                            scale=1., bearing_deg=bearing, pitch_deg=0., roll_deg=0.,
                            yaw_range_deg=[-7., 7.] if face else [-14., 14.],
                            pitch_range_deg=[-3., 9.] if face else [-5., 6.],
                            hd_m=[t, sum(hd.cross(t))-inset], support="both" if face else "right"))
    scene["r33_scooters"] = records
