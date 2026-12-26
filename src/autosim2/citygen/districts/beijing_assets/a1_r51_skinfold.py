"""Remove the obsolete painted corner creases on the R50 skin chart.

The neutral mouth is lower than the smile encoded on the old atlas. Tracing
the upper lateral mouth back from the triangle chart shows that the dark
line climbed the cheek despite a smooth depth profile. Retain the recessed
mouth itself and the high-frequency skin detail. Do not draw pupils or
bake reflections into the face.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from .a1_r16_ped import _ramp
from .a1_r27_costume import CAST


def _adjust(im, female, normals):
    box = (715, 354, 1333, 820)
    w, h = box[2] - box[0], box[3] - box[1]
    y = (np.arange(w, dtype="f")[None, :] + 0.5 - w * 0.5) * (0.1875)
    z = 265.0 - (np.arange(h, dtype="f")[:, None] + box[1]) * (272.0 / 1023.0)
    d = abs(y)
    t = z - (76.2 if female else 68.9)
    window = (
        _ramp(d, 12.8, 18.8)
        * _ramp(d, 30.0, 25.0)
        * _ramp(t, -7.8, -3.6)
        * _ramp(t, 12.0, 6.8)
    )
    aperture = _ramp(d, 15.0, 22.0) * _ramp(d, 45.0, 39.0)
    arch = 144.5 - 0.023 * (d - 29.0) ** 2 + 0.068 * (d - 29.0) + float(female)
    lid = aperture * np.exp(-(((z - arch - 1.2) / 3.4) ** 2))
    lower = aperture * np.exp(-(((z - 133.1 - 0.021 * (d - 29.0) ** 2) / 3.85) ** 2))
    tile = im.crop(box)
    a = np.array(tile, dtype="f")
    soft = np.array(tile.filter(ImageFilter.GaussianBlur(2.3)), dtype="f")
    detail = a - soft
    if normals:
        # Suppress the diagonal from the old corner normal, retaining pores.
        level = np.array([127.5, 127.5, 255.0], dtype="f")
        weight = 0.75 * window + 0.23 * lid + 0.08 * lower
        adjusted = a + weight[..., None] * (level - soft)
        q = adjusted - 127.5
        out = 127.5 + 127.5 * q / np.maximum(
            np.linalg.norm(q, axis=2, keepdims=True), 0.01
        )
    else:
        # Rebuild the two short transition zones from their own cheek
        # colour. Leave a narrow red roll tapering into the contact line.
        cheek = np.array(tile.filter(ImageFilter.GaussianBlur(5.25)), dtype="f")
        dc = cheek[:, np.rint(w * 0.5 + np.sign(y[0]) * 30.7 / 0.1875).astype(int)]
        h0 = t - (0.15 if female else -0.22) + 0.042 * (d - 18.0)
        vermilion = np.clip((22.3 - d) / 9.0, 0.0, 1.0)
        roll = np.exp(-((h0 / (0.76 + 4.27 * vermilion)) ** 2)) * _ramp(d, 22.6, 17.8)
        colour = np.array([178.0, 99.0, 93.0] if female else [150.0, 93.0, 78.0])
        patch = dc + (colour - dc) * (0.85 * roll[..., None]) + 0.82 * detail
        patch -= np.exp(-(((h0 + 0.24) / 0.79) ** 2) - ((d - 18.0) / 4.0) ** 2)[
            ..., None
        ] * [13.0, 11.0, 9.0]
        out = a + (patch - a) * (0.972 * window[..., None])
        out += ((soft - a) * 0.28 + [5.0, 6.0, 6.0]) * lid[..., None]
        out += ((soft - a) * 0.13 + [3.0, 2.0, 1.0]) * lower[..., None]
        # Soften the inherited baked lash shadow. Keep the real lid edge.
        dark = np.clip((104.0 - soft[:, :, 1]) * 0.018, 0.0, 0.57)
        out += (np.array([141.0, 108.0, 94.0]) - soft) * (dark * lid)[..., None]
    region = (window + lid + lower) > 1.0e-4
    a[region] = out[region]
    im.paste(Image.fromarray(np.uint8(np.clip(a + 0.5, 0.0, 255.0))), box)
    return im


def finish_skinfold(scene, folder):
    if scene.get("r51_skinfold") or not scene.get("r50_lipform"):
        return
    root = Path(folder)
    textures = {t["id"]: t for t in scene["textures"]}
    actors = {p["id"]: p for p in scene["props"]}
    processed = []
    for w in scene["r08_walkers"]:
        look = CAST.get(w["id"])
        if look not in ("North", "Companion"):
            continue
        actor = actors[w["id"] + "_head"]
        slot = "r14_face_" + str(w["style"])
        previous = actor["material_overrides"][slot]
        if previous != "r50_" + look.lower() + "_skin":
            raise ValueError(previous)
        label = previous.replace("r50_", "r51_")
        spec = dict(scene["materials"][previous])
        for field, suffix in (("texture_id", "base"), ("normal_texture_id", "normal")):
            source = textures[spec[field]]
            with Image.open(root / source["path"]) as original:
                if original.size != (2048, 1024):
                    raise ValueError("Unexpected skin UV layout")
                adjusted = _adjust(
                    original.convert("RGB"), look == "Companion", suffix == "normal"
                )
            key = label + "_" + suffix
            rel = f"textures/{key}.png"
            adjusted.save(root / rel, compress_level=2)
            scene["textures"].append(dict(source, id=key, path=rel))
            spec[field] = key
        scene["materials"][label] = spec
        actor["material_overrides"][slot] = label
        processed.append(actor["id"])
    if len(processed) != 2:
        raise ValueError("Expected both R50 heads")
    scene["r51_skinfold"] = processed
