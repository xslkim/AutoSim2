"""R33. Local wardrobe overrides on the four close walkers and waiting cast.

Keep the original slot names, meshes, eyelid rig and contact animation. The
shared material instances outside the cast, including vehicle passengers,
must stay unchanged. All colour charts are sRGB, normals and masks linear.
"""
from math import tau
from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r06_surfaces import _normal
from .a1_r25_surfaces import face_maps
from .a1_r27_costume import CAST


# Desired colour in sRGB before lighting. These are distinct effective
# colourways, including the pre-existing material overrides on the pair.
_DYES = {
    "r12_parka": ("shell", (62, 85, 117)),
    "R14_Walk_01_coat": ("shell", (55, 78, 80)),
    "r12_fleece": ("shell", (178, 188, 183)),
    "r18_night": ("shell", (55, 67, 81)),
    "r18_slate": ("shell", (93, 103, 102)),
    "r12_wool": ("wool", (176, 141, 100)),
    "R14_Walk_00_coat": ("wool", (155, 154, 122)),
    "r18_spruce": ("wool", (70, 103, 80)),
    "r18_brick": ("wool", (144, 67, 48)),
    "r18_rust": ("knit", (191, 85, 46)),
    "r18_oat": ("knit", (206, 196, 174)),
    "r12_knit": ("knit", (131, 55, 63)),
    "r16_plum": ("knit", (102, 64, 84)),
    "r12_webbing": ("tape", (56, 62, 72)),
    "r12_canvas": ("tape", (156, 152, 140)),
    "r12_suede": ("hide", (83, 55, 38)),
    "r12_outsole": ("rubber", (36, 37, 39)),
    "r12_denim": ("twill", (49, 55, 68)),
    "r12_twill": ("twill", (62, 75, 90)),
    "r16_sand": ("twill", (68, 68, 66)),
    "r16_graphite": ("twill", (54, 61, 69)),
    "r16_olive": ("twill", (57, 62, 59)),
}

_CLOTH = {
    # Mean roughness, specular level and deterministic seed.
    "shell": (.639, .305, 331),
    "wool": (.827, .242, 332),
    "knit": (.794, .258, 333),
    "tape": (.693, .320, 334),
    "hide": (.597, .346, 335),
    "rubber": (.767, .236, 336),
    "twill": (.760, .256, 337),
}


def _im(array):
    return Image.fromarray(np.clip(array+.5, 0., 255.).astype("uint8")).convert("RGB")


def _field(rng, width, height, n=512):
    """Continuous wrap including bicubic filter taps at both boundaries."""
    a = rng.standard_normal((height, width), dtype="f")
    im = Image.fromarray(np.pad(a, 2, mode="wrap"))
    return np.asarray(im.resize((n, n), Image.Resampling.BICUBIC,
                                box=(2, 2, width+2, height+2)))


def _weave(kind):
    """24 cm charts, except the hats where each V repeat spans 183 mm."""
    roughness, _, seed = _CLOTH[kind]
    rng = np.random.default_rng(seed)
    u = (np.arange(512, dtype="f")+.5)[None, :]/512.
    v = u.T
    grain = rng.standard_normal((512, 512), dtype="f")
    nap = _field(rng, 212, 266)
    slub = .64*_field(rng, 90, 12)+.36*_field(rng, 13, 148)
    fold = .73*_field(rng, 10, 8)+.48*_field(rng, 24, 18)
    tone = 180.+3.3*fold+3.4*slub+3.6*grain
    rough = roughness*255.+5.1*fold+4.7*nap+5.*grain
    h = .079*grain+.114*nap
    if kind == "knit":
        # Three charts around the head, three fine columns per modelled rib.
        column = 40.*u+.025*fold
        dist = np.abs((column+.5)%1.-.5)
        row = 47.*v+.08*slub
        legs = np.cos(tau*(row-1.28*dist))
        groove = np.exp(-((dist-.49)/.095)**2)
        yarn = np.cos(tau*column)*.58+legs*.73-.65*groove
        strand = _field(rng, 64, 72)
        h += .71*yarn+.091*strand
        tone += 18.*yarn+7.8*strand+5.*nap
        rough += -10.3*yarn+3.7*slub
    elif kind == "shell":
        # Flattened technical weave with slightly tensioned diagonal creases.
        line = np.cos(tau*(11*u-7*v)+1.14*fold)
        ripstop = np.maximum(np.cos(tau*43*u), np.cos(tau*43*v))**7
        thread = np.cos(tau*126*u)*np.cos(tau*114*v)
        tone += 3.2*line+7.*ripstop+5.*thread
        rough += 9.1*line-12.6*ripstop+6.4*slub
        h += .31*line+.123*ripstop+.082*thread
    elif kind in ("wool", "twill"):
        wool = kind == "wool"
        # Reversing twill in the wool coat. Uneven coloured fibres break
        # the ribs up at close range and average out to the dye at distance.
        bias = 16.*np.abs((8.*u+.5)%1.-.5) if wool else 77.*u
        diagonal = np.cos(tau*(82.*v+bias+.12*fold+.056*slub))
        tuft = _field(rng, 201, 42)
        h += .152*diagonal+.101*tuft+.125*slub
        tone += (9. if wool else 13.)*diagonal+7.2*tuft+4.4*slub+5.*nap
        rough += 4.*tuft-6.*diagonal
    elif kind == "tape":
        # Tightly packed weft on the shoulder straps and canvas trims.
        fill = np.cos(tau*91*v+.38*np.cos(tau*42*u))
        warp = np.cos(tau*63*u+.21*slub)
        h += .192*fill+.137*warp+.073*fill*warp
        tone += 10.2*fill+8.1*warp+5.*slub
        rough += -9.*fill-7.*warp
    else:
        pebble = _field(rng, 116, 106)+.41*nap
        pits = np.exp(-(pebble/.37)**2)
        if kind == "hide":
            rubbed = _field(rng, 8, 27)
            tone += 8.3*rubbed-17.*pits+5.*nap
            rough += -11.8*rubbed+22.*pits
            h += -.395*pits+.13*rubbed
        else:
            tone += 3.*nap-5.*pits
            h *= .62
    dye = 1.9*fold+2.5*slub
    if kind in ("knit", "wool"):
        dye += 4.2*nap
    rgb = np.stack((tone+dye, tone, tone-.79*dye), axis=-1)
    return rgb, h, rough


def _quilt(chart, pale):
    """Match R18's 76 mm baffles on the five-wrap R29 torso UV chart.

    The light parka has a shorter hem. Follow its own V coordinates so the
    stitch lands inside each pinched section, rather than across the loft.
    The R29 collar and separate sleeves retain the uninterrupted shell tile.
    """
    width, height = 2048, 1024
    u = (np.arange(width, dtype="f")+.5)[None, :]/width
    v = (1.-2.*(np.arange(height, dtype="f")+.5)/height)[:, None] % 2.
    # Interchange converts OBJ V to 1-V before UVScaleV is applied.
    def tile(a):
        return a[((-v*512).astype(int)-1)%512, (u*2560).astype(int)%512]
    rgb, relief, rough = map(tile, chart)
    knots = [.0, .14, .30, .52, .759, .81, .885, 1.186, 1.46, 1.586, 1.72]
    if not pale:
        knots = [.0, .188, .40, .62, .862, .912, .986, 1.287, 1.563, 1.689, 1.82]
    z = np.interp(v, knots, [-.014 if pale else -.027, .014, .048, .098, .151,
                             .162, .18, .25, .313, .344, .374]).astype("f")
    theta = tau*(u-.5)
    s = np.sin(theta)
    y = .172*np.sign(s)*np.abs(s)**.79
    line = (z-.016+.015*(y/.172)**2+.003*np.sin(y*22.+z*29.))
    d = (line+.038) % .076-.038
    across = np.abs(u-.5)*1.20
    taper = np.clip((z-.026)/.047, 0., 1.)*np.clip((.354-z)/.025, 0., 1.)
    taper = taper*np.clip((across-.014)/.013, 0., 1.)
    puckers = np.sin(tau*(u*93.+v*1.58))*.47+np.cos(tau*(u*51.-v*3.27))*.53
    band = taper*np.exp(-(d/.0078)**2)
    crease = taper*np.exp(-(d/.00148)**2)
    thread = np.exp(-(d/.00068)**2)*taper*np.clip(1.2+np.cos(tau*u*328), 0., 1.)
    # Double topstitch flanking the geometric zip, not a printed zipper.
    facing = np.exp(-((across-.018)/.0017)**2)+.68*np.exp(-((across-.024)/.0013)**2)
    facing = facing*np.clip((1.68-v)*37., 0., 1.)
    stitches = facing*np.clip(.87+np.cos(tau*v*69.), 0., 1.)
    relief += band*(.47*puckers-.69)-.94*crease+.55*thread-.59*facing+.42*stitches
    rgb += (band*(8.1*puckers-10.8)-29.*crease+23.*thread-27.*facing+20.*stitches)[...,None]
    rough += 12.*band+10.*crease-15.*thread+12.*facing
    return rgb, relief, rough


def _skin(style):
    """Ease the old painted shadow where R29 now supplies an actual eyelid.

    Keep R25 pores, the lip closure and the R29 tear line. Do not shade the
    eye geometry a second time. The moving lids sample this same chart.
    """
    base, normal, mask = face_maps(style)
    rgb = np.asarray(base, dtype="f")
    x = np.linspace(-.096, .096, 1024, dtype="f")[None,:]
    z = np.linspace(.79, .518, 1024, dtype="f")[:,None]
    d = abs(x)
    def oval(c, h, w, r):
        return np.exp(-((d-c)/w)**2-((z-h)/r)**2)
    crease = oval(.028, .67+.002*np.cos(142*(d-.029)), .015, .00127)
    orbit = oval(.029, .666, .023, .011)
    brim = oval(.025, .705, .049, .014)
    seam = (.5939, .6012, .5941)[style]+.0022*(d/.019)**2-.0007*np.cos(360*x)
    lips = np.exp(-((z-seam)/.0062)**2-(d/.019)**4)
    closure = oval(.003, seam, .018, .00135)
    # Modest local correction, independent of the sun or shot direction.
    rgb += (5.7*orbit+14.*crease+4.1*brim)[...,None]*np.array([1., .86, .78], dtype="f")
    rgb += (lips-.85*closure)[...,None]*np.array([.6, 5.9, 5.2], dtype="f")
    rgb += (6.*closure)[...,None]
    return _im(rgb), normal, mask.convert("RGB")


def _linear(rgb):
    a = np.asarray(rgb, dtype=float)/255.
    return np.where(a < .04045, a/12.92, ((a+.055)/1.055)**2.4)


def finish_fabric(scene, folder):
    """Bind only new material instances and complete three-map texture sets."""
    if scene.get("r33_fabric"):
        return
    catalog = scene["materials"]
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    waiting = {w[k] for w in scene.get("r30_waiters", ()) for k in ("body_id", "head_id")}
    walkers = {w["id"] for w in scene["r08_walkers"] if w.get("r29_lids") and w["id"] in CAST}
    prefix = tuple(uid+"_" for uid in sorted(walkers))
    textures = set(t["id"] for t in scene["textures"])
    atlas = {}
    generated = set()

    def store(kind, images):
        ids = []
        for suffix, im in zip(("base", "n", "r"), images):
            key = f"r33_{kind}_{suffix}"
            if key in textures:
                raise ValueError("Duplicate R33 texture "+key)
            path = f"textures/{key}.png"
            im.save(Path(folder)/path, compress_level=2)
            scene["textures"].append(dict(id=key, path=path, srgb=suffix=="base", source="generated"))
            textures.add(key)
            ids.append(key)
        atlas[kind] = dict(zip(("texture_id", "normal_texture_id", "roughness_texture_id"), ids))

    def finish(slot, target, part):
        if slot.startswith("r14_face_") and part in ("head", "lids"):
            style = int(slot[-1])
            key = f"r33_dermis_{style}"
            group = f"dermis_{style}"
            if group not in atlas:
                store(group, _skin(style))
                catalog[key] = dict(catalog[slot], **atlas[group])
                generated.add(key)
            return key
        # Only the two R27 walking masks have a consistently outward-facing
        # loft and .22 m UV patches. Older two-sided visitor masks stay intact.
        mask = part == "head" and target in ("r18_mask", "r18_night")
        if mask:
            kind = "tape"
            dye = (185, 197, 195) if target == "r18_mask" else (59, 67, 74)
        elif target not in _DYES:
            return target
        else:
            kind, dye = _DYES[target]
        quilt = part == "torso" and slot in ("r12_parka", "r12_fleece")
        group = ("quilt2" if slot=="r12_fleece" else "quilt0") if quilt else kind
        key = "r33_"+target+("_chest" if quilt else "_veil" if mask else "")
        if group not in atlas:
            chart = _weave(kind)
            rgb, height, rough = _quilt(chart, slot=="r12_fleece") if quilt else chart
            store(group, (_im(rgb), _im(_normal(height, .5)), _im(rough)))
        if key not in generated:
            tint = (_linear(dye)/_linear(180.)).tolist()
            catalog[key] = dict(catalog[target], **atlas[group], texture_tint_linear=tint,
                                uv_scale=[.2, .5] if quilt else [1., 1.],
                                specular=_CLOTH[kind][1], roughness=_CLOTH[kind][0], metallic=0.)
            if mask:
                catalog[key].update(uv_scale=[2.4, 2.4], specular=.178, two_sided=False)
            generated.add(key)
        return key

    changed = 0
    for actor in scene["props"]:
        uid = actor["id"]
        hero = uid.startswith(prefix)
        if not hero and uid not in waiting:
            continue
        part = uid.rsplit("_", 1)[-1] if hero else "static"
        slots = specs[actor["mesh_id"]]["materials"]
        overrides = dict(actor.get("material_overrides") or {})
        for slot in slots:
            target = overrides.get(slot, slot)
            replacement = finish(slot, target, part)
            if replacement != target:
                overrides[slot] = replacement
        if overrides != actor.get("material_overrides", {}):
            actor["material_overrides"] = overrides
            changed += 1
    scene["r33_fabric"] = dict(actors=changed, materials=sorted(generated), charts=len(atlas))
