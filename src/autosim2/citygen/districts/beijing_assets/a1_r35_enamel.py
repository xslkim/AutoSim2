"""Car flank response under grazing sky light.

The R22 hood/flank unwrap is in metres. Three packed mask channels let wet
clearcoat, underlying colour and road salt reflect light independently.
"""
from pathlib import Path
import numpy as np
from PIL import Image

from .a1_r14_bodywork import AXLE


def _maps():
    w, h = 1536, 512
    rng = np.random.default_rng(350781)
    x = np.linspace(-3., 3., w, dtype=np.float32)[None, :]
    z = np.linspace(2., 0., h, dtype=np.float32)[:, None]

    def grain(cols, rows):
        a = rng.standard_normal((rows, cols), dtype=np.float32)
        return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))

    def clamp(t):
        return np.clip(t, 0., 1.)

    def byte(a):
        return Image.fromarray(np.rint(255*clamp(a)).astype(np.uint8))

    def bell(u):
        return np.exp(-u*u)

    spray = np.zeros((h, w), np.float32)
    rim = np.zeros_like(spray)
    for axle in (-AXLE, AXLE):
        r = np.hypot(x-axle, z-.352)
        spray += bell((r-.438)/.079)*clamp(.61+axle-x)
        spray += .694*bell((x-axle+.548+.34*z)/.237)*bell((z-.276)/.221)
        rim += bell((r-.446)/.027)
    micro = grain(w, h)
    peel = grain(631, 227)
    flow = grain(670, 11)
    wide = grain(23, 7)
    salt = clamp((micro+.52*grain(142, 37)-1.72)*1.3)*clamp(.58-z+spray)
    mist = clamp((.631-z)*.91+.63*spray+.059*wide)
    dirt = clamp(salt*.39+mist*(.623+.116*wide+.082*flow+.113*peel))
    wipe = clamp(grain(24, 349)-1.56)*clamp(.84-z)
    # Pressure around folded edges changes reflected horizon lines subtly.
    # Form is shared by all variants below the belt line. Smooth out over
    # the separate upper deck UVs and the top of the engine cover.
    field = .003*wide+.0035*peel+.0024*micro+.14*rim+.061*dirt+.047*salt
    field += (.035*grain(7, 4)+.017*grain(15, 8))*clamp((1.02-z)*4.)
    field += .147*bell((z-.365-.034*x)/.031)*clamp(5*(1.01-abs(x)))
    dy, dx = np.gradient(field)
    n = np.stack((-dx, dy, np.ones_like(dx)), -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    base = .229+.012*wide+.013*micro+.193*dirt+.136*salt
    top = .089+.007*wide+.004*peel+.003*flow+.042*wipe+.506*dirt+.18*salt
    weight = .943-.71*dirt-.14*salt
    masks = byte(np.stack((base, top, weight), -1))
    dust = np.array([.316, .271, .219], dtype=np.float32)
    shine = .944+.007*micro+.006*peel+.008*wide
    return byte(n*.5+.5), masks, shine[:, :, None], dirt[:, :, None], dust


def finish_enamel(scene, folder):
    if scene.get("r35_enamel"):
        return
    def emit(key, im, srgb=False):
        rel = "textures/r35_"+key+".png"
        im.save(Path(folder)/rel, compress_level=2)
        scene["textures"].append(dict(id="r35_"+key, path=rel, srgb=srgb, source="generated"))
        return "r35_"+key

    normal, mask, shine, film, dust = _maps()
    n_id = emit("lacquer_n", normal)
    r_id = emit("lacquer_mask", mask)
    # Pigment-specific colour is necessary: the same dried spray lightens a
    # black door while darkening a white one. Mix it in linear light.
    paints = scene["r25_finishes"]["paint"]
    for key in paints:
        m = scene["materials"][key]
        shade = key.removeprefix("r22_r12_auto_")
        reflectance = np.asarray(m["texture_tint_linear"], dtype=np.float32)
        coat = shine*reflectance
        linear = coat + .398*film*(dust-coat)
        srgb = np.where(linear <= .0031308, 12.92*linear, 1.055*linear**(1./2.4)-.055)
        im = Image.fromarray(np.rint(255*np.clip(srgb,0.,1.)).astype(np.uint8))
        m.update(texture_id=emit("paint_"+shade, im, True), texture_tint_linear=[1.,1.,1.],
                 roughness_texture_id=r_id, normal_texture_id=n_id, r25_finish="enamel",
                 specular=.49, metallic={"silver":.609, "white":.168,
                 "pearl":.29, "black":.236, "slate":.383}.get(shade,.361))
    scene["r35_enamel"] = dict(keys=paints, packed=["pigment", "coat", "coverage"])
