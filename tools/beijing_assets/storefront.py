"""Shallow shop displays, local +Y into the shop. No photo cards or textures."""
from random import Random


def display(bay, width, index, frame, light, shelves, tones):
    """Fits a 1.8 m reveal, starting at the window sill. Interior dressing is inferred."""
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
