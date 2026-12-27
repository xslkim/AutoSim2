"""Shallow shop displays, local +Y into the shop. No photo cards or textures."""
import math
from random import Random


MIN_DEPTH = 1.40  # 1.14 m shelf centre + .235 m half-depth and fitting allowance


def display(bay, width, index, frame, light, shelves, tones, *, clear_depth=None):
    """+Y points into the room. Optional clear_depth is measured from the display origin."""
    if clear_depth is not None and (not math.isfinite(clear_depth) or clear_depth < MIN_DEPTH):
        raise ValueError(f"Storefront {index} needs {MIN_DEPTH:.2f} m behind its origin")
    start = bay.buf.num_faces
    rng = Random(281+index)
    w = width * .78
    bay.box((0, .86, 3.30), (w*.83, .14, .055), light)
    for side in (-1, 1):
        bay.box((side*w*.48, 1.23, 1.42), (.047, .26, 2.7), frame)
    for level in range(3):
        z = .58 + level*.67
        bay.box((0, 1.14, z), (w, .47, .068), shelves)
        count = rng.randint(3, 6)
        pitch = .86*w/count
        for i in range(count):
            if rng.random() < .15:
                continue
            x = (i-(count-1)*.5)*pitch
            h = rng.uniform(.19, .51)
            color = rng.choice(tones)
            bay.box((x, 1.12, z+.034+h*.5), (pitch*.86, .25, h), color)
            if rng.random() < .5:
                bay.box((x, .989, z+.09), (pitch*.48, .012, .04), light)
    bay.box((0, .48, .20), (w*.69, .62, .40), frame)
    if index % 3:
        x = w * rng.uniform(-.14, .14)
        bay.box((x, .44, 1.03), (w*.34, .055, 1.26), tones[index % len(tones)])
        for i, size in enumerate((.22, .15, .19)):
            bay.box((x, .405, 1.41-i*.13), (w*size, .02, .045), light)
    # Keep a construction record on the buffer for local QA only. No geometry or
    # metadata is added to exported game assets. Exclude our own fittings in QA.
    if not hasattr(bay.buf, "shop_windows"):
        bay.buf.shop_windows = []
    bay.buf.shop_windows.append(dict(batch=bay.buf.name, first=start, end=bay.buf.num_faces,
                                     origin=bay.origin, yaw=bay.yaw, width=w, index=index))
