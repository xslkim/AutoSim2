"""R35 close walkers. Retain R29's ocular rig and the R33 moving lid chart."""
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_surfaces import _normal
from .a1_r13_mall import _retain
from .a1_r14_commuters import SKIN
from .a1_r16_ped import _ramp
from .a1_r27_costume import CAST
from .a1_r29_portrait import _patch, _compact


def _profile(mb, style, look):
    """Unwrap the ears and nape. Keep the tiled seam behind the hair."""
    mat = f"r14_face_{style}"
    faces = np.asarray(mb._faces_by_mat[mat])-1
    if not np.array_equal(faces[::2, [0, 2], 0], faces[1::2, :2, 0]):
        raise ValueError("R35 requires the R29 quad order")
    refs = np.concatenate((faces[::2], faces[1::2, 2:]), axis=1)
    p = np.asarray(mb._verts)[refs[:, :, 0]]
    uv = np.asarray(mb._uvs)[refs[:, :, 1]]
    points, index = np.unique(p.reshape(-1, 3), axis=0, return_inverse=True)
    x, y, z = p.transpose(2, 0, 1)
    # The old profile collapsed onto a pair of vertical lines. Keep the
    # original planar projection at the eyes and around the tucked lip.
    center = .014*_ramp(z, .073, .112)
    phi = np.arctan2(abs(y), x-center)
    side = np.maximum(_ramp(phi, .80, 1.19), _ramp(x, .065, .042))
    u = .25+.5*uv[:, :, 0]
    arc = .5+np.sign(y+1.e-12)*(.057*phi+.013*_ramp(phi, .0, .92))/.384
    u += side*(arc-u)
    u += (np.ptp(u, axis=1) > .5)[:, None] & (u < .5)
    v = uv[:, :, 1]
    v += side*((z+.007)/.272-v)
    v += _ramp(z, .056, .020)*(.017+(z+.040)*2.38-v)
    # End the cylindrical chart below its pole. The crown underneath the
    # hair uses a small planar patch, avoiding a full-width UV fan.
    cap = z.mean(axis=1) > .225
    u[cap] = .185+1.62*y[cap]
    v[cap] = .89-(x[cap]-.014)*.95
    charts = np.stack((u, v), axis=-1)

    # Subtle cheek tension and unequal commissures on the two unmasked
    # walkers. Preserve all points around the sockets and neck attachment.
    if look in ("North", "Companion"):
        x, y, z = points.T
        d = abs(y)
        lift = _ramp(x, .069, .097)*_ramp(z, .127, .112)*_ramp(z, .018, .036)
        seam = .0762 if style == 1 else .0689
        corner = np.exp(-((d-.019)/.011)**2-((z-seam)/.012)**2)*lift
        cheek = np.exp(-((d-.038)/.021)**2-((z-.101)/.019)**2)*lift
        groove = np.exp(-((d-.018+.39*(z-.090))/.0049)**2-((z-.087)/.016)**2)*lift
        lip = np.exp(-(d/.016)**4-((z-seam)/.006)**2)*lift
        # Companion already has an upturned smile in the control cage.
        tension = (.24 if style == 1 else .75)-.30*np.tanh(y/.009)
        x += .00081*cheek-.00042*groove-.00056*lip-.00055*corner
        y += .00078*corner*np.sign(y)*_ramp(d, .0, .008)
        z += tension*(.00123*corner+.00061*cheek)
        if style == 1:
            z -= .00148*corner
    _patch(mb, mat, points, index.reshape(-1, 4), charts)
    if look in ("North", "Companion"):
        _vestibule(mb, mat, seam)


def _vestibule(mb, mat, seam):
    """Short oral lining behind the parted lips, 4–7 mm behind the rim.

    The CC0 head has an open oral cavity and no teeth or tongue. At the
    walking camera's elevation, the far wall of that cavity showed up as
    a pale line. Keep both original lip contours and their thin opening.
    """
    y, h = np.meshgrid(np.linspace(-.024, .024, 13), [-.008, .009])
    x = .107-.010*(y/.020)**2
    z = seam+h+.002*(y/.020)**2
    p = np.stack((x, y, z), axis=-1).reshape(-1, 3)
    i = np.arange(12)
    quads = np.stack((i, i+1, i+14, i+13), axis=1)
    # Reserved texels above the head, using the existing dermis slot.
    uv = np.stack((.5+y*.65, .98+h*.91), axis=-1).reshape(-1, 2)
    skin = mb._faces_by_mat[mat]
    _patch(mb, mat, p, quads, uv[quads])
    mb._faces_by_mat[mat] = skin+mb._faces_by_mat[mat]


def _field(rng, w, h, width=2048):
    plane = Image.fromarray(rng.standard_normal((h, w), dtype=np.float32))
    return np.asarray(plane.resize((width, 1024), Image.Resampling.BICUBIC))


def _image(values):
    return Image.fromarray(np.clip(values+.5, 0., 255.).astype(np.uint8)).convert("RGB")


def _skin(paths, style):
    """R33 occupies the middle 1024 texels with its original texel pitch."""
    rng = np.random.default_rng(35042+style)
    s = ((np.arange(2048, dtype="f")-1023.5)*(.192/1023.))[None, :]
    z = np.linspace(.265, -.007, 1024, dtype="f")[:, None]
    d = abs(s)
    def oval(a, b, w, h):
        return np.exp(-((d-a)/w)**2-((z-b)/h)**2)
    wide = _field(rng, 29, 24)
    blush = _field(rng, 117, 88)
    fine = _field(rng, 525, 463)
    grain = rng.standard_normal(fine.shape, dtype=np.float32)
    # Restrict the new chart to the sides. The eyeball, animated upper lid
    # and surrounding tear line still see exactly the same R33 pixels.
    guard = 1.-_ramp(d, .054, .044)*_ramp(abs(z-.141), .016, .011)
    ear = oval(.100, .116, .021, .039)
    jaw = oval(.026, .054, .030, .019)
    cheek = oval(.044, .113, .024, .021)
    seam = (.0689, .0762, .0691)[style]+.0022*(d/.019)**2-.0007*np.cos(360*s)
    lips = np.exp(-((z-seam)/.0065)**2-(d/.019)**4)
    line = oval(.003, seam, .019, .00145)
    # Reintroduce skin between groups of brow hairs, with a wider fan
    # toward the bridge and more lateral strands at the tail.
    arch = .160+.0053*np.sin((d-.013)*77)+.0012*np.sin(68*s)+.001*style
    t = np.clip((d-.009)/.044, 0., 1.)
    brow = np.exp(-((z-arch)/(.0051-.0022*t))**2)*_ramp(d,.007,.014)*_ramp(d,.055,.041)
    hair = np.cos(5600*d-(2380+5700*t)*(z-arch)+1.4*np.sin(1624*d)+.44*fine)
    stubble = (1., 0., .85)[style]*(jaw+.59*oval(.009, .082, .013, .005))
    whisker = stubble*_ramp(.72*grain+.65*fine, 1.02, 2.36)
    spot = _ramp(_field(rng, 325, 209), 1.54, 2.78)*(cheek+.42*ear)
    # Soft breakup at the skin just below the hair edge. This region is
    # separate from the helix, which gets warmer rather than darker.
    temple = oval(.071, .158, .009, .015)
    neck = _ramp(z, .066, .022)
    side = _ramp(d, .053, .076)
    def mix(original, background):
        a = np.array(background, dtype="f", copy=True)
        alpha = (1.-side[:, 512:1536])[..., None]
        middle = a[:, 512:1536]
        middle += alpha*(original-middle)
        return a
    def load(path):
        with Image.open(path) as im:
            return np.asarray(im.convert("RGB"), dtype="f")
    tone = np.array(SKIN[style], dtype="f")
    rgb = mix(load(paths[0]), tone-(4.+neck*9.+side*3.)[..., None])
    rgb += (guard*(1.72*wide+2.0*blush+2.1*fine+1.31*grain-19.*spot
                    -17.*whisker-10.*temple))[..., None]
    rgb += (guard*(.83*blush+.47*wide+2.5*cheek+3.1*ear))[..., None]*[1.4,-.79,-.71]
    rgb += (guard*brow*(20.+12.*hair+5.*blush))[..., None]
    rgb += (line*10.)[..., None]+lips[..., None]*[2.,-3.6,-1.7]
    rgb[:40, 960:1088] = [68., 32., 29.]
    albedo = _image(rgb)
    del rgb
    height = .025*grain+.033*fine+.028*blush
    original_normal = load(paths[1])
    normal = mix(original_normal, _normal(height, .63))
    # Keep the eyelid normals unmodified while breaking up waxy highlights.
    relief = (.031*blush+.033*fine-.091*spot+.047*whisker+.082*brow*hair)*guard
    normal[:, :, :2] += _normal(relief, .57)[:, :, :2]-128.
    normal -= 128.
    normal *= 127./np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1.)
    normal += 128.
    normal[:, 512:1536] = np.where(guard[:, 512:1536, None] == 0., original_normal,
                                   normal[:, 512:1536])
    nmap = _image(normal)
    del normal
    rough = mix(load(paths[2]), np.repeat((148.+5.*fine+4.*grain)[...,None], 3, axis=2))
    rough += (guard*(5.*wide+4.*blush+4.*fine+17.*lips+20.*line+8.*brow))[..., None]
    return albedo, nmap, _image(rough)


def _hair(style):
    """Flow along the R29 scalp rings, breaking up the temple silhouette."""
    rng = np.random.default_rng(35215+style)
    u = np.arange(2048, dtype="f")[None, :]/2048.-.5
    v = np.linspace(1., 0., 1024, dtype="f")[:, None]
    sweep = (-np.tanh(32*u) if style == 1 else (1. if style == 0 else -1.))
    curl = .0047*np.sin(37*u+11*v)+.0024*np.sin(80*u-12*v)
    coord = u-sweep*(.14*v**1.32+curl*_ramp(v, .0, .12))
    coord += .00039*_field(rng, 118, 11)
    def fibers(n):
        ramp = rng.standard_normal(n, dtype=np.float32)
        phase = coord*n
        i = np.floor(phase).astype(int)
        return ramp[i%n]+(phase-i)*(ramp[(i+1)%n]-ramp[i%n])
    clump = fibers(132)
    fiber = fibers(846)
    grain = _field(rng, 1235, 163)
    # Broken, fine warm tips over the existing solid tapered lock bundles.
    edge = _ramp(v, .103+.018*clump, .003)
    fade = edge*_ramp(.85*fiber+.53*clump+.44*grain, -1.43, 1.)
    dye = np.array(((43.,34.,30.), (56.,38.,31.), (38.,33.,31.))[style])
    rgb = dye+(5.6*clump+7.3*fiber+2.9*grain)[..., None]
    rgb += fade[..., None]*[83.,52.,36.]
    nmap = _normal(.124*clump+.125*fiber+.036*grain, .72)
    rough = 148.+10.*clump-11.*fiber+8.*grain+10.*edge
    return _image(rgb), _image(nmap), _image(rough)


def finish_portraits(scene, folder):
    """Only update the four independent R29 heads and local material bindings."""
    if scene.get("r35_portraits"):
        return
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    paths = {t["id"]:root/t["path"] for t in scene["textures"]}
    changed = scene.setdefault("r35_meshes", [])
    portraits = []
    charts = {}
    fields = ("texture_id", "normal_texture_id", "roughness_texture_id")
    def store(name, maps):
        result = {}
        for field, suffix, im in zip(fields, ("base", "n", "r"), maps):
            tid = f"r35_{name}_{suffix}"
            if tid in paths:
                raise ValueError("Duplicate R35 texture "+tid)
            path = f"textures/{tid}.png"
            im.save(root/path, compress_level=2)
            scene["textures"].append(dict(id=tid, path=path, source="generated", srgb=suffix=="base"))
            paths[tid] = root/path
            result[field] = tid
        return result
    for w in scene["r08_walkers"]:
        look = CAST.get(w["id"])
        if not look or not w.get("r29_lids"):
            continue
        actor = actors[w["id"]+"_head"]
        mid = actor["mesh_id"]
        if mid != f"R29_{look}_head":
            raise ValueError("Expected independent R29 head for "+look)
        mesh = specs[mid]
        mb = MeshBuilder(mid)
        _retain(mb, (root/mesh["obj_path"]).read_text(encoding="utf8"), Counter())
        style = w["style"]
        _profile(mb, style, look)
        _compact(mb)
        obj = f"meshes/{mid}_r35.obj"
        mb.export_obj(root/obj)
        mesh.update(obj_path=obj, materials=mb.materials_used)
        overrides = dict(actor.get("material_overrides", {}))
        face = f"r14_face_{style}"
        hair = f"r14_hair_{style}"
        if style not in charts:
            skin = mats[overrides.get(face, face)]
            key = f"r35_skin_{style}"
            source = [paths[skin[k]] for k in fields]
            mats[key] = dict(skin, **store(f"skin_{style}", _skin(source, style)))
            charts[style] = store(f"scalp_{style}", _hair(style))
        overrides[face] = f"r35_skin_{style}"
        target = overrides.get(hair, hair)
        key = f"r35_{target}"
        mats[key] = dict(mats[target], **charts[style], roughness=.60, specular=.29)
        overrides[hair] = key
        actor["material_overrides"] = overrides
        if mid not in changed:
            changed.append(mid)
        portraits.append(mid)
    scene["r35_portraits"] = portraits
