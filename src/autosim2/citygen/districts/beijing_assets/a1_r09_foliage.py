"""Texture inputs for the R09 deciduous trees. No network or reference photos."""
from __future__ import annotations

from hashlib import sha256
import json
from math import cos, sin
from pathlib import Path
from random import Random
import shutil

from PIL import Image, ImageDraw


def leaf_atlas():
    """Eight original sprays. The first row is greener, the lower row olive.

    Each half of a leaflet has its own value. Colour outside the cutout is
    also green, to avoid black fringes as the alpha mask is downsampled.
    """
    pitch = 512
    page = Image.new("RGBA", (4*pitch, 2*pitch))
    for slot in range(8):
        rng = Random(93651 + slot)
        tile = Image.new("RGBA", (pitch,pitch), (95,120,61,0))
        g = ImageDraw.Draw(tile)
        tone = (101,128,62) if slot<4 else (133,136,68)
        skew = rng.uniform(-.19,.19)

        def blade(x,y,a,size):
            dx,dy = sin(a)*size,-cos(a)*size
            bend = rng.uniform(-.09,.09)
            w = rng.uniform(.195,.272)

            def p(t,b):
                return (x+t*dx-b*dy,y+t*dy+b*dx)

            k = rng.uniform(.73,1.19)
            tint = rng.uniform(-11,11)
            for side in (-1,1):
                pts = [p(0,0),p(.18,side*w*.78),p(.41,side*w+bend*.5),
                       p(.64,side*w*.76+bend*.78),p(1,bend),p(.53,bend*.24)]
                col = tuple(int((c + tint*(1. if i==0 else -.21))*k*(1+side*.082))
                            for i,c in enumerate(tone))
                g.polygon(pts, fill=col+(255,))
            g.line([p(0,0),p(.53,bend*.24),p(.88,bend*.78)],
                   fill=(151,156,86,255),width=1)

        def frond(x,y,ang,length,pairs,width):
            sweep = rng.uniform(-.29,.29)
            path = [(x,y)]
            for i in range(pairs+2):
                a = ang+sweep*i/pairs
                path.append((path[-1][0]+length*sin(a)/(pairs+2),
                             path[-1][1]-length*cos(a)/(pairs+2)))
            g.line(path,fill=(99,102,54,255),width=3)
            for i,(x,y) in enumerate(path[1:-1]):
                a = ang+sweep*i/pairs
                for d in (-1,1):
                    blade(x,y,a+d*rng.uniform(.76,1.41),width*rng.uniform(.75,1.2))
            blade(*path[-1],ang+sweep,width)

        # A bending main shoot with staggered compound leaves, not a circular tuft.
        trunk = [(256+skew*t*28,495-t*31) for t in range(11)]
        g.line(trunk,fill=(105,87,57,255),width=5)
        for i in range(9):
            d = 1 if (i+slot)%2 else -1
            ang = d*(1.46-.095*i+rng.uniform(-.16,.14))
            x,y = trunk[i+2]
            frond(x,y,ang,rng.uniform(124,180),rng.randint(4,6),rng.uniform(44,55))
        frond(*trunk[-1],skew*.4,114,5,48)
        # Leave a guard band to stop adjacent atlas cells bleeding together.
        g.rectangle((0,0,511,511),outline=(96,119,64,0),width=9)
        page.paste(tile,((slot%4)*pitch,(slot//4)*pitch))
    return page


def finish_trees(scene, folder):
    """Bind PBR wood and leaf atlas before R06 collects material metadata."""
    folder = Path(folder)
    src = Path(__file__).resolve().parents[5] / "assets/street/A1-tree-v01/textures"
    meta = json.loads((src/"source.json").read_text(encoding="utf8"))
    textures = scene["textures"]
    mats = scene["materials"]
    for item in meta["files"]:
        path = src/item["name"]
        if sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Unexpected local bark texture: {path.name}")
        key = "a1_tree_"+item["channel"].lower()
        if any(t["id"]==key for t in textures):
            continue  # R03 single-tree preview may already have registered it.
        rel = "textures/"+path.name
        shutil.copyfile(path,folder/rel)
        textures.append(dict(id=key,path=rel,srgb=item["srgb"],source=meta["source"]))
    leaf = leaf_atlas()
    rel = "textures/r09_leaf_atlas.png"
    leaf.save(folder/rel,compress_level=3)
    textures.append(dict(id="r09_leaf_atlas",path=rel,srgb=True,source="generated"))
    mats["r09_leaf"] = dict(mats["bj_leaf_masked_green"],texture_id="r09_leaf_atlas",
                            texture_tint_linear=[1.,1.,1.],roughness=.78,specular=.23,
                            masked=True,two_sided=True,uv_scale=[1.,1.])
    mats["r09_bark"] = dict(mats["tree_bark"],texture_id="a1_tree_diffuse",
                            normal_texture_id="a1_tree_nor_dx",roughness_texture_id="a1_tree_rough",
                            texture_tint_linear=[.88,.87,.83],uv_scale=[1.,1.],
                            source=meta["source"])
