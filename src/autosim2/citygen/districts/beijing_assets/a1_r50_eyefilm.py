"""R50 tear-film optics and two prescription fronts on the R46 eyewear.

Head and lid meshes are untouched. Each eye uses the same original curved
surface under its blink arc, with an optical normal field and separate base
and film responses. Spectacles are head-local props, never eye-local.
"""
from copy import deepcopy
from math import cos, radians, sin
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r15_station import _texture
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST
from .a1_r46_eyewear import _cornea

_LENS = "r50_prescription"
_EYES = (("_eye_l", 1), ("_eye_r", -1))
_RIMS = {"North": 13.36, "Commuter": 12.8}


def _wet_surface(name, slot, side):
    """Steepen reflection near the pole without expanding the blink envelope."""
    mesh = _cornea(name, slot, side)
    p = np.asarray(mesh._verts)*1000.
    x, y, z = p.T
    radius = np.hypot(y, z)
    # About 7.9 mm optical radius at the apex, fading to the scleral
    # curvature. The normal angle grows monotonically through the limbus.
    q = radius/4.4
    bend = .273*q*np.exp(-.62*q*q)*_ramp(x, 3., 8.)
    angle = np.arctan2(radius, x)+bend
    radial = np.sin(angle)/np.maximum(radius, 1.e-8)
    n = np.column_stack((np.cos(angle), y*radial, z*radial))
    mesh._normals[:] = map(tuple, n.tolist())
    return mesh


def _capillaries(rng, u, z, radius):
    """Sparse tapering branches outside the clear cornea, in millimetres."""
    veins = np.zeros_like(u)
    for side in (-1., 1.):
        for i in range(7):
            # Nasal and temporal vessels rarely cross the limbus.
            y = side*u
            end = rng.uniform(6.1, 9.6)
            origin = rng.uniform(-5.6, 5.6)
            phase = rng.uniform(-np.pi, np.pi)
            line = origin+rng.uniform(-.43, .45)*(y-11.)
            line += .28*np.sin(.93*y+phase)+.071*np.sin(y*3.9+i)
            width = .044+.049*_ramp(y, end, 11.8)
            stem = np.exp(-np.square((z-line)/width))
            branch = line+rng.uniform(.22, .62)*(-1.)**i*(y-end-1.6)
            fork = np.exp(-np.square((z-branch)/(.69*width)))
            veins += (stem+.58*fork*_ramp(y, end+1.6, end+1.35))*_ramp(y, end, end+1.2)
    return np.minimum(veins, 1.)*_ramp(radius, 6., 9.1)


def _pair_maps(scene, root, look, style):
    """The two R46 charts both run from the nasal to the temporal corner."""
    seed = list(CAST.values()).index(look)
    rng = np.random.default_rng(50144+seed)
    axis = (np.arange(512, dtype="f")-255.5)*(34./512.)
    u, z = np.meshgrid(axis, -axis)
    r = np.hypot(u, z)
    angle = np.arctan2(z, u)
    radial = _ramp(r, 5.65, 12.)
    nasal = _ramp(-u, 6.1, 11.7)
    base, normal, masks = [], [], []
    for _ in range(2):
        grain = rng.standard_normal(u.shape, dtype="f")
        veins = _capillaries(rng, u, z, r)
        drift = rng.uniform(-np.pi, np.pi)
        # Grouped radial fibres and folds in the brown iris. Retain the
        # original binocular target on the exact centre of each UV chart.
        a = angle+drift
        flow = a+.042*np.sin(8.*a+.21*r)+.016*np.sin(15.*a-.52*r)
        cells = np.sin(13.*flow-.28*r)+.62*np.cos(19.*a+.6*r)
        rays = np.sin(58.*flow+.69*r)+.63*np.sin(101.*flow-.48*r)
        ridge = r+.048*cells+.019*rays
        ring = np.exp(-np.square((ridge-3.03-.21*cells)/.4))
        crypts = np.square(_ramp(cells, -.27, -1.42))*np.exp(-np.square((r-3.31)/.97))
        folds = np.cos(18.*ridge+.8*cells)*np.exp(-np.square((r-4.8)/.66))
        iris = _ramp(ridge, 6.18, 5.35)
        pupil = _ramp(r+.018*cells, 2.24-.053*seed, 1.89-.053*seed)
        root_color = ((92., 62., 44.), (100., 69., 47.), (83., 59., 42.))[style]
        tone = 6.3*cells+5.1*rays+1.9*folds+grain+1.9*(seed-1.5)
        pigment = np.array(root_color)+tone[..., None]
        pigment += (ring-.91*crypts)[..., None]*[17., 12., 7.]
        # Low-frequency transmission in the lower stroma, below the dark
        # overhang. No painted reflection, emissive colour or white dots.
        pigment += _ramp(z, 1.65, -3.1)[..., None]*[22., 16., 9.]
        pigment += _ramp(ridge, 4.27, 5.49)[..., None]*([46., 38., 34.]-pigment)
        pigment += pupil[..., None]*([28., 25., 24.]-pigment)
        falloff = 25.*radial+10.*np.exp(-np.square((r-5.96)/.81))
        sclera = np.array([181., 172., 163.])+(.84*grain-falloff)[..., None]
        sclera -= nasal[..., None]*[1., 19., 16.]+veins[..., None]*[1., 17., 13.]
        base.append(sclera+(pigment-sclera)*iris[..., None])

        # R35's dual-lobe dielectric master consumes a linear three-channel
        # mask. The broad underlying lobe survives minification when a narrow
        # highlight vanishes. The wet corners have their own coat strength.
        film = _ramp(r, 6.04, 4.71)
        meniscus = radial*(.54+.46*nasal)
        substrate = .342-.057*film+.024*veins+.004*grain
        micro = .154-.059*film-.044*meniscus+.004*grain
        coat = .51+.32*film+.26*meniscus
        masks.append(255.*np.stack((substrate, micro, coat), axis=2))
        dy, dx = np.gradient((.0028*grain+.012*veins)*radial)
        norm = np.stack((-dx, dy, np.ones_like(dx)), axis=2)
        normal.append(127.5*(1.+norm/np.linalg.norm(norm, axis=2, keepdims=True)))

    key = "r50_"+look.lower()+"_film"
    source = scene["materials"]["r46_"+look.lower()+"_cornea"]
    scene["materials"][key] = dict(source, metallic=0., specular=.383, roughness=.319,
        r25_finish="enamel", texture_id=_texture(scene, root, key+"_bc", np.hstack(base), True),
        normal_texture_id=_texture(scene, root, key+"_n", np.hstack(normal)),
        roughness_texture_id=_texture(scene, root, key+"_mask", np.hstack(masks)))
    return key


def _fronts(look):
    """One smooth, single-sided surface per rim. Coordinates are head-local mm."""
    mesh = MeshBuilder("R50_"+look+"_Spectacles")
    # Sample the same 72 stations as the R46 frame sweep. Hide the edge
    # within its acetate groove. A front surface suffices, without the
    # sorting and double-opacity problems of two translucent shells.
    arch = _RIMS[look]
    n, rings = 72, 8
    theta = np.arange(n)*(2.*np.pi/n)
    rho = np.arange(1, rings+1)[:, None]*(.99/rings)
    u = np.r_[0., (rho*np.cos(theta)).ravel()]
    v = np.r_[0., (rho*np.sin(theta)).ravel()]
    for side in (1., -1.):
        x = 117.99-8.3*u-2.15*u*u-.63*v*v
        y = side*(32.+26.*u)
        z = 142.2+arch*v+.58*(u*u-v*v)
        du = np.column_stack((-8.3-4.3*u, np.full_like(u, side*26.), 1.16*u))
        dv = np.column_stack((-1.26*v, np.zeros_like(v), arch-1.16*v))
        normals = _unit(side*np.cross(du, dv))
        first = len(mesh._verts)+1
        mesh._verts.extend(map(tuple, (np.column_stack((x, y, z))*.001).tolist()))
        mesh._normals.extend(map(tuple, normals.tolist()))
        mesh._uvs.extend(map(tuple, np.column_stack((.5+.5*side*u, .5+.5*v)).tolist()))

        def tri(a, b, c):
            points = (a, b, c) if side > 0 else (a, c, b)
            mesh._faces_by_mat.setdefault(_LENS, []).append(tuple((j,)*3 for j in points))

        for i in range(n):
            a, b = first+1+i, first+1+(i+1)%n
            tri(first, a, b)
            for _ in range(rings-1):
                tri(a, a+n, b+n)
                tri(a, b+n, b)
                a, b = a+n, b+n
    return mesh


def _camera(scene, props):
    uid = next(uid for uid, role in CAST.items() if role == "North")
    left, right = [props[uid+part]["position_en_m"] for part, _ in _EYES]
    head = props[uid+"_head"]
    view = head["bearing_deg"]+11.2
    a = radians(view)
    e, n, h = (np.asarray(left)+right)*.5
    ref = next(cam for cam in scene["cameras"] if cam["id"] == "EyeLine")
    scene["cameras"].append(dict(ref, id="EyeReflection", focus_id=head["id"],
        position_en_m=[float(e+1.29*sin(a)), float(n+1.29*cos(a)), 0.],
        height_above_surface_m=float(h+.016), pitch_deg=-.7,
        bearing_deg=(view+180.)%360., hfov_deg=12.8,
        description="North at rest, both corneas and the curved spectacle fronts"))


def finish_eyefilm(scene, folder):
    """Keep both dynamic eyes independent. Bind each pair of lenses to its head."""
    if scene.get("r50_eyefilm"):
        return
    if any(c["id"] == "EyeReflection" for c in scene["cameras"]):
        raise ValueError("Duplicate EyeReflection camera")
    root = Path(folder)
    props = {p["id"]: p for p in scene["props"]}
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    walkers = {w["id"]: w for w in scene["r08_walkers"] if w["id"] in CAST}
    changed, attached = [], []

    def emit(mesh):
        rel = "meshes/"+mesh.name+".obj"
        if mesh.name in specs:
            raise ValueError("Duplicate optical mesh "+mesh.name)
        mesh.export_obj(root/rel)
        scene["custom_meshes"].append(dict(id=mesh.name, obj_path=rel, category="prop",
                                            source="generated", materials=mesh.materials_used))
        scene.setdefault("r50_meshes", []).append(mesh.name)
        scene["r09_import_normals"].append(mesh.name)

    mats = scene["materials"]
    # In M_CityGen_ArchGlass the .06 Fresnel minimum contributes .0336
    # opacity in addition to the base. Keep frontal transmission near 95%.
    mats[_LENS] = dict(mats["r15_window"], base_color=[.485, .608, .649],
                       normal_texture_id=None, opacity=.018, specular=.62,
                       roughness=.073, metallic=.142, uv_scale=[1., 1.])
    for uid, look in CAST.items():
        w = walkers[uid]
        if not w.get("r29_lids") or not w.get("r36_gaze"):
            raise ValueError("Missing R36 live gaze on "+uid)
        key = _pair_maps(scene, root, look, w["style"])
        slot = "r29_eyes_"+str(w["style"])
        for part, side in _EYES:
            eye = props[uid+part]
            src = specs[eye["mesh_id"]]
            if src["id"] != "R46_"+look+part or src["materials"] != [slot]:
                raise ValueError("Unexpected dynamic eye "+eye["id"])
            mesh = _wet_surface("R50_"+look+part, slot, side)
            emit(mesh)
            eye["mesh_id"] = mesh.name
            eye["material_overrides"][slot] = key
            changed.append(eye["id"])
        if look in _RIMS:
            head = props[uid+"_head"]
            if "r14_acetate" not in specs[head["mesh_id"]]["materials"]:
                raise ValueError("R46 spectacle frame missing on "+look)
            mesh = _fronts(look)
            emit(mesh)
            lens = deepcopy(head)
            lens.update(id=mesh.name, material=_LENS, mesh_id=mesh.name,
                        material_overrides={}, cast_shadow=False, tags=["R50_Optics"])
            scene["props"].append(lens)
            attached.append(dict(id=lens["id"], parent=head["id"]))

    if len(changed) != 8 or len(attached) != 2:
        raise ValueError("Expected four binocular rigs and two pairs of spectacles")
    _camera(scene, props)
    scene["r50_eyefilm"] = dict(eyes=changed, spectacles=attached)
