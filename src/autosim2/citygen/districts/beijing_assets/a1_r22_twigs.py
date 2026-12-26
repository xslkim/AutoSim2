"""Fine twigs for foreground winter trees.

The distant R15 atlas stacks three sprays per patch. On near trees with
solid wood down to 4 mm, stacking these makes the tips look like black
foliage. Use one tapering shoot on each existing terminal instead.
"""
from math import sin,cos
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw


def _shoot():
    rng=Random(220911)
    page=Image.new("RGBA",(1024,1024),(98,83,68,0))
    ink=ImageDraw.Draw(page)
    def split(x,y,angle,length,width,steps):
        mid=angle+rng.uniform(-.21,.19)
        a=x+length*.48*sin(angle)
        b=y-length*.48*cos(angle)
        px=a+length*.52*sin(mid)
        py=b-length*.52*cos(mid)
        c=rng.choice(((73,60,49,255),(93,76,63,255),(118,95,72,255)))
        ink.line([(x,y),(a,b)],c,width=max(2,round(width)))
        ink.line([(a,b),(px,py)],c,width=max(2,round(width*.81)))
        if not steps:
            return
        sign=rng.choice((-1,1))
        split(px,py,.9*mid+rng.uniform(-.16,.21),length*rng.uniform(.5,.77),width*.68,steps-1)
        split(a,b,.81*mid+sign*rng.uniform(.41,1.21),length*rng.uniform(.56,.72),width*.55,steps-1)
        if steps>=3:
            split(px,py,.76*mid-sign*rng.uniform(.54,1.),length*.51,width*.49,steps-1)
    split(512.,1023.,-.02,339.,12.,5)
    return page


def finish_twigs(scene,folder):
    tree=next((m for m in scene["custom_meshes"] if m["id"]=="R21_Avenue"),None)
    if not tree or "r15_bare" not in tree["materials"]:
        return
    root=Path(folder)
    name="r22_thin_twigs"
    rel="textures/"+name+".png"
    _shoot().save(root/rel,compress_level=1)
    scene["textures"].append(dict(id=name,path=rel,source="generated",srgb=True))
    scene["materials"][name]=dict(scene["materials"]["r15_bare"],texture_id=name)
    raw=(root/tree["obj_path"]).read_bytes()
    if raw.count(b"usemtl r15_bare\n")!=1:
        raise ValueError("Unexpected twig group count")
    path="meshes/R22_Avenue.obj"
    (root/path).write_bytes(raw.replace(b"usemtl r15_bare\n",b"usemtl r22_thin_twigs\n"))
    tree["materials"]=[name if x=="r15_bare" else x for x in tree["materials"]]
    tree["obj_path"]=path
    scene.setdefault("r22_meshes",[]).append(tree["id"])

    # Include the new foliage in Nanite shadow rasterization, just like the
    # R17 winter gardens. The static tree groups have no refractive materials.
    for item in scene["custom_meshes"]:
        if item["id"] in {"R21_Avenue","R21_HorizonTrees","R22_PocketGardens"}:
            if any(scene["materials"][slot].get("translucent_glass") for slot in item["materials"]):
                raise ValueError("Glass in a winter tree group")
            if item["id"] not in scene["nanite_meshes"]:
                scene["nanite_meshes"].append(item["id"])
            if item["id"] not in scene["r22_meshes"]:
                scene["r22_meshes"].append(item["id"])
