"""A1 Yizhuang viaduct. Local bearing haunch, rain streaks and drain drops.

P01 and P03a show the same pair of returns falling down a deep web. The
additional depth is an estimate, confined to the forecourt support. Keep
the R32 clear span, rail profile, R38 shaft with its enclosures and all
R24 pipe paths. Distances are in the fixed R15 rail frame, in metres.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r15_rail as rail
from . import a1_r24_girder as kit
from . import a1_r38_pier as pier
from .a1_r06_surfaces import _field, _normal
from .a1_r13_mall import _retain
from .a1_r17_portal import _local

_DROP = .72
_LEFT, _RIGHT = -52.5, 25.8  # support-relative: crossing and station spans
_WEB = "r48_a1_web"
_BOTTOM = "r48_a1_underside"
_ENAMEL = "r48_drain_enamel"


def _cast(soffit):
    """Continuous span chart. Seams, mineral runs and collars share rail chainage."""
    rng = np.random.default_rng(48151 if soffit else 48152)
    w, h = 4096, 512 if soffit else 256
    x = _LEFT+((np.arange(w, dtype="f")[None, :]+.5)/w)*(_RIGHT-_LEFT)
    y = (np.arange(h, dtype="f")[:, None]+.5)/h

    def noise(cols, rows):
        return _field(rng, w, h, cols, rows)

    def peak(t, width):
        return np.exp(-np.square(t/width))

    def seam(t, width):
        return peak((t+.5) % 1.-.5, width)

    speck = rng.standard_normal((h, w), dtype="f")
    broad = noise(41, 6)
    mottling = noise(136, 17)
    grit = noise(w//4, h//4)
    pinholes = np.clip((grit-1.63)*2.85, 0., 1.)
    # The R32 mould breaks are 52.5 / 12 m apart. On the shorter approach
    # keep equally sized sheets between the expansion cover and throat.
    bays = np.where(x < 0., x/4.375, x/4.3)
    joints = seam(bays+.00145*grit, .005)
    ridge = seam(bays-.008, .004)
    dry = 6.5*broad+4.3*mottling+3.5*grit+2.7*speck-18.*pinholes
    dry += 4.2*noise(28, 2)-33.*joints+9.*ridge
    collectors = peak(abs(x)-1.29, .29)
    seat = peak(x, 1.86)
    if soffit:
        # Cast strip seams under the box, oil on the bearing seats and
        # runoff behind the suspended cross pipes. Outside strips have their
        # own transverse coordinate, separate from the central belly.
        d = (y-.5)*10.
        wing = abs(d) > 3.1
        part = seam((d+.024*mottling)*.81, .011)
        tie = seam(bays*4.-.38, .04)*seam(d*.81-.25, .024)
        marks = 22.*part+18.*tie
        damp = (31.+7.*broad)*peak(abs(d)-2.23, .238)+23.*peak(abs(d)-4.82, .14)
        damp += (22.+5.*grit)*collectors+(31.+4.*mottling)*seat*peak(abs(d)-1.58, .53)
        damp += 12.*np.maximum(0., noise(19, 75)-.26)
        dry += np.where(wing, 161., 156.)+6.1*noise(91, 5)
        salts = 9.*np.maximum(0., noise(73, 18)-.8)
    else:
        # Heavy rain leaves pale lime runs, usually clustered under a
        # handful of joints. Preserve a drier area above the bottom arris.
        streak = np.maximum(0., noise(1023, 3)+.32*noise(1843, 4))
        patch = np.maximum(0., noise(166, 3)-.58)
        runoff = np.exp(-np.maximum(0., y-.21)/(np.maximum(.056, .235+.16*noise(185, 3))))
        damp = (17.+14.*streak)*runoff+(28.+8.*streak)*collectors+(18.+4.*grit)*seat
        damp += 15.*peak(y-.955, .051)+12.*peak(y-.278, .135)+9.*seam(bays, .042)
        salts = np.clip(streak-.58, 0., 1.5)*np.clip(.87*patch+collectors, 0., 1.5)
        salts *= 59.*peak(y-.557+.024*mottling, .255)
        marks = 29.*seam(bays*4.+.23, .034)*peak(y-.536, .012)
        marks += 8.*peak(y-.63-.002*mottling, .006)
        dry += 166.+4.7*noise(614, 4)+1.7*noise(88, 53)
    value = dry-damp+salts-marks
    colour = value[..., None]+np.array([1., .8, -.9], dtype="f")
    rough = 201.+6.*grit+3.*speck-.66*damp+.43*salts+7.*joints
    relief = .29*speck+.46*grit-1.48*pinholes-3.5*joints+.69*ridge-.061*marks+.02*salts
    return colour, _normal(relief, .121), np.repeat(rough[..., None], 3, axis=2)


def _materials(scene, root):
    mats = scene["materials"]
    pier._bind(scene, root, _WEB, mats[kit.WEB], _cast(False))
    pier._bind(scene, root, _BOTTOM, mats[kit.SOFFIT], _cast(True))
    mats[_ENAMEL] = dict(mats[kit.PIPE], base_color=[.827, .821, .781],
                         roughness=.41, specular=.401)


def _relief(points):
    """Move only the local bearing, octagonal stem and adjoining lower web.

    Both the old R32 node at 1.62 and R15's first 2.867 m panel sit on
    the constant-depth part. Ease out before reaching vehicle lanes.
    """
    u, d, z = points.T
    x = abs(u-kit.SUPPORT)
    r = abs(d)
    t = np.clip((12.4-x)/(12.4-2.9), 0., 1.)
    # At the exposed rubber seam the lower corner terminates at 6.586
    # and the wing begins at 7.397. The overhang outlets stay put.
    web = t*t*(3.-2.*t)*np.clip((7.397-z)/.811, 0., 1.)
    shaft = np.interp(z, [1.42, 2.92, 3.48, 5.651], [0., .41, .5, 1.])
    support = (x < 1.18) & (r < 2.84)
    return _DROP*np.where((z >= 6.399) & (r < 4.01), web,
                         np.where(support & ((z == 2.92) | (z >= 3.48)), shaft, 0.))


def _pipe_fall(points):
    """Only stretch the straight portions between R24's existing elbows.

    The crown collar and the two boots remain in their receivers. Rigid
    sleeves sit on plateaus between the ramps. The saddle stays centred
    on the pier capital. Nothing moves at any other support.
    """
    u, d, z = points.T
    x = abs(u-kit.SUPPORT)
    shift = np.zeros_like(x)
    # Expansion-joint bands and corner fasteners follow the new cheek.
    cover = (x < .15) & (z > 6.34)
    shift[cover] = np.clip((7.397-z[cover])/.811, 0., 1.)
    arm = (x > .9) & (x < 1.55)
    shift[arm] = np.interp(z[arm],
        [1.68, 1.91, 2.01, 3.44, 3.54, 4.87, 4.98, 5.79, 6.68, 6.70, 6.77, 6.90, 7., 7.03, 7.11],
        [0., .035, .035, .39, .39, .75, .75, 1., 1., .88, .88, .47, .47, .0, .0])
    return _DROP*shift


def _chart(mesh, points):
    """Use private slots only on the two spans meeting at this bearing."""
    counts = {}
    for old, new in ((kit.WEB, _WEB), (kit.SOFFIT, _BOTTOM)):
        source = mesh._faces_by_mat[old]
        kept, selected = [], []
        for tri in source:
            profile = points[[v-1 for v, _, _ in tri]]
            x = profile[:, 0]-kit.SUPPORT
            if x.min() < _LEFT+.01 or x.max() > _RIGHT+.001 or profile[:, 2].min() >= 7.899:
                kept.append(tri)
                continue
            # Allocate per-corner coordinates, leaving the old sheet intact
            # at the abutment even if a future mesh shares the last vertex.
            face = []
            for (v, uv, n), (u, d, _) in zip(tri, profile):
                y = .5+d/10. if old == kit.SOFFIT else mesh._uvs[uv-1][1]
                mesh._uvs.append(((u-kit.SUPPORT-_LEFT)/(_RIGHT-_LEFT), y))
                face.append((v, len(mesh._uvs), n))
            selected.append(tuple(face))
        mesh._faces_by_mat[old] = kept
        mesh._faces_by_mat[new] = selected
        counts[new] = len(selected)
    if min(counts.values()) == 0:
        raise ValueError("Missing A1 cast spans")
    return counts


def _normals(mesh, fall):
    """Recompute inclined facets only. Preserve the smooth R24 pipe normals."""
    vertices = np.asarray(mesh._verts)
    for faces in mesh._faces_by_mat.values():
        if not faces:
            continue
        v = np.asarray(faces)[:, :, 0]-1
        for i in np.flatnonzero(np.ptp(fall[v], axis=1) > 1.e-7):
            a, b, c = vertices[v[i]]
            normal = np.cross(b-a, c-a)
            length = np.linalg.norm(normal)
            if length < 1.e-11:
                raise ValueError("Degenerate R48 beam face")
            mesh._normals.append(tuple(normal/length))
            faces[i] = tuple((vi, ti, len(mesh._normals)) for vi, ti, _ in faces[i])


def _reshape(root, spec, slots):
    name = spec["id"]
    mb = MeshBuilder(name)
    _retain(mb, (root/spec["obj_path"]).read_text(encoding="utf8"), Counter())
    points = _local(mb)
    chart = {}
    if name == kit.BRIDGE:
        if len(mb._faces_by_mat.get(pier.CAST, [])) != 80:
            raise ValueError("A1 cast shaft not found")
        chart = _chart(mb, points)
        fall = _relief(points)
    else:
        fall = _pipe_fall(points)
        mb._faces_by_mat = {(_ENAMEL if k == kit.PIPE else k): v
                            for k, v in mb._faces_by_mat.items()}
    changed = np.flatnonzero(fall > 1.e-7)
    if not len(changed) or not np.isfinite(fall).all():
        raise ValueError("Unrecognised A1 viaduct geometry")
    for i in changed:
        e, n, z = mb._verts[i]
        mb._verts[i] = (e, n, z-fall[i])
    if name == kit.BRIDGE:
        _normals(mb, fall)
    if set(mb.materials_used)-slots.keys() or len(mb.materials_used) > 60:
        raise ValueError("Unexpected R48 viaduct slots")
    path = f"meshes/{name}_r48_viaduct.obj"
    mb.export_obj(root/path)
    spec.update(obj_path=path, materials=mb.materials_used)
    return len(changed), chart


def finish_viaduct(scene, folder):
    """Update live R38/R24 meshes, preserving Nanite and actor assignments."""
    if scene.get("r48_viaduct"):
        return
    if any(c["id"] == "BeamJoint" for c in scene["cameras"]):
        raise ValueError("Duplicate BeamJoint camera")
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    _materials(scene, root)
    moved, charts = {}, {}
    for key in (kit.BRIDGE, kit.DRAIN):
        moved[key], faces = _reshape(root, specs[key], scene["materials"])
        charts.update(faces)
        if key not in scene.setdefault("r48_meshes", []):
            scene["r48_meshes"].append(key)
    template = next(c for c in scene["cameras"] if c["id"] == "PierFront")
    scene["cameras"].append(dict(template, id="BeamJoint",
        position_en_m=[*rail._xy(-109.3, 15.8), 0.], height_above_surface_m=2.07,
        bearing_deg=98.1, pitch_deg=10.85, hfov_deg=56.8,
        focus_id="yizhuang_line_viaduct",
        description="A1 approach, paired drainage elbows and bearing seats"))
    scene["r48_viaduct"] = dict(support_u_m=kit.SUPPORT, local_drop_m=_DROP,
                                shifted_vertices=moved, cast_triangles=charts,
                                measured=False)
