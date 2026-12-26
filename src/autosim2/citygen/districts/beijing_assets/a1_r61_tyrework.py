"""Round the rolling rubber in the curb-level shots without shifting any pivot.

The bead, tread, brake and wheel centre are in vehicle coordinates. Keep the
same full-turn chart for the R29 strip and the same rolling radius for motion.
"""
from collections import Counter
from math import cos, hypot, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .a1_r08_cars import _radius
from .a1_r13_mall import _retain
from .a1_r29_auto import _TYRE, car

_STEPS = 64


def _casing(mb, radius, side):
    """Sweep a continuous profile and split the normals at cut tread edges."""
    bead = .674 * radius
    # The bead meets the older 32-section metal. Sink the intermediate points
    # back onto each chord at the joint so that they do not reveal daylight.
    profile = [
        (.103, bead), (.104, bead+.006), (.108, bead+.018),
        (.111, radius-.066), (.112, radius-.046), (.1106, radius-.030),
        (.107, radius-.018), (.103, radius-.011), (.097, radius-.0055),
        (.090, radius-.002), (.084, radius-.00065), (.073, radius),
    ]
    cuts = set()
    for y in (.052, 0., -.052):
        cuts.update(range(len(profile), len(profile)+4))
        profile.extend(((y+.006, radius), (y+.0025, radius-.009),
                        (y-.0025, radius-.009), (y-.006, radius)))
    profile.extend([
        (-.073, radius), (-.084, radius-.00065), (-.090, radius-.002),
        (-.097, radius-.0055), (-.103, radius-.011), (-.107, radius-.018),
        (-.111, radius-.035), (-.112, radius-.055), (-.108, bead+.024),
        (-.100, bead+.010), (-.090, bead),
    ])
    # Constant cross-section outside of the tread. The grooves wave gently
    # along their length, instead of flashing once per coarse angular step.
    indices = {}
    last = len(profile) - 1
    for j, (y, r) in enumerate(profile):
        for i in range(_STEPS+1):
            t = tau * i / _STEPS
            dr = cos(tau / _STEPS) if j in (0, last) and i % 2 else 1.
            oy = y + (.003*cos(16*t) if j in cuts else 0.)
            if abs(y) > .084:
                v = .304 * (r-bead)/(radius-bead)
                if y < 0.:
                    v = 1.-v
            else:
                v = .5 - .196 * oy/.084
            k = i % _STEPS
            if i != _STEPS:
                mb._verts.append((r*dr*cos(t), side*oy, -r*dr*sin(t)))
                indices[j,k] = len(mb._verts)
            mb._uvs.append((i/_STEPS, v))
            indices[j,i,"uv"] = len(mb._uvs)

    normals = {}

    def corner(j, i, strip):
        ring = i % _STEPS
        hard = j in cuts
        key = j, ring, strip if hard else None
        if key not in normals:
            lo, hi = (strip, strip+1) if hard else (max(0,j-1),min(last,j+1))
            y0,r0 = profile[lo]
            y1,r1 = profile[hi]
            t = tau*ring/_STEPS
            u, v = y0-y1, r1-r0
            tangent = .048*sin(16*t)*v/profile[j][1] if hard else 0.
            w = hypot(u, v, tangent)
            mb._normals.append(((u*cos(t)-tangent*sin(t))/w, side*v/w,
                                (-u*sin(t)-tangent*cos(t))/w))
            normals[key] = len(mb._normals)
        return (indices[j,ring], indices[j,i,"uv"], normals[key])

    rubber = []
    for j in range(last):
        for i in range(_STEPS):
            a,b,c,d = (corner(k,h,j) for k,h in ((j,i),(j+1,i),(j+1,i+1),(j,i+1)))
            rubber.extend(((a,b,c),(a,c,d)) if side>0 else ((a,c,b),(a,d,c)))
    mb._faces_by_mat[_TYRE] = rubber


def _mould(scene, root, suv):
    """Keep the three R29 grooves. Relief and chalk are in the sidewall only."""
    key = "r61_radial_" + ("tall" if suv else "low")
    source = scene["materials"][_TYRE]
    out = dict(source)
    paths = {spec["id"]:root/spec["path"] for spec in scene["textures"]}
    w,h = 2048,512
    stamp = Image.new("L",(w,h))
    draw = ImageDraw.Draw(stamp)
    font = ImageFont.load_default(size=25)
    for x, mark in ((62, "225 / 55   R19" if suv else "225 / 50   R18"),
                    (627,"RADIAL"), (1105,"TUBELESS"), (1572,"OUTSIDE")):
        draw.text((x, 68), mark, fill=220, font=font)
    field = np.array(stamp.filter(ImageFilter.GaussianBlur(.66)),dtype="f")/255
    field += field[::-1,::-1].copy()
    # Very low contrast rubber dust stays off the polished outer rim.
    rng = np.random.default_rng(6121+int(suv))
    mask = Image.fromarray(rng.integers(0,256,(19,83),dtype=np.uint8)).resize((w,h),Image.Resampling.BICUBIC)
    y = np.arange(h,dtype='f')[:,None]
    band = np.minimum(y+.5,h-y-.5)/h
    dirt = np.square(np.asarray(mask,dtype="f")/255)*np.exp(-((band-.24)/.067)**2)
    relief_y,relief_x = np.gradient(field)
    for name, suffix in (("texture_id",""), ("normal_texture_id","_n"), ("roughness_texture_id","_r")):
        data = np.asarray(Image.open(paths[source[name]]).convert("RGB"),dtype="f")
        if not suffix:
            data = data*.90 + (field*6.)[...,None] + dirt[...,None]*[12.,9.,6.]
        elif suffix=="_n":
            data[...,0] -= 103.*relief_x
            data[...,1] += 139.*relief_y
            unit = data - 127.5
            data = 127.5 + 127.5*unit/np.linalg.norm(unit,axis=2,keepdims=True)
        else:
            data += (15.*dirt-20.*field)[...,None]
        path = "textures/"+key+suffix+".png"
        Image.fromarray(np.rint(data).clip(0,255).astype("uint8")).save(root/path,compress_level=1)
        scene["textures"].append(dict(id=key+suffix,path=path,source="generated",srgb=not suffix))
        out[name] = key+suffix
    scene["materials"][key] = out
    return key


def finish_tyrework(scene, folder):
    root = Path(folder)
    materials = {suv:_mould(scene,root,suv) for suv in (False,True)}
    ids = []
    for spec in scene["custom_meshes"]:
        mid = spec["id"]
        if not mid.startswith(("R08_Rim_", "R22_Rim_")):
            continue
        suv = "_SUV_" in mid
        radius = _radius(suv)
        side = 1 if mid.endswith("_L") else -1
        mb = car.MeshBuilder(mid)
        source = (root/spec["obj_path"]).read_text(encoding="utf8")
        parts = source.split("\nusemtl ")
        payload = [p for p in parts[1:] if p.splitlines()[0]==_TYRE]
        if len(payload) != 1 or payload[0].count("\nf ") != 1024:
            raise ValueError("R29 casing expected on "+mid)
        _retain(mb, "\nusemtl ".join(p for p in parts if p != payload[0]), Counter())
        _casing(mb, radius, side)
        mb._faces_by_mat[materials[suv]] = mb._faces_by_mat.pop(_TYRE)
        # Slot ordering is used by the material overrides on parked vehicles.
        slots = [materials[suv] if m==_TYRE else m for m in spec["materials"]]
        mb._faces_by_mat = {key:mb._faces_by_mat[key] for key in slots}
        old = np.asarray([list(map(float,l.split()[1:])) for l in source.splitlines() if l.startswith("v ")])*.01
        new = np.asarray(mb._verts)
        if not np.allclose([old.min(0),old.max(0)],[new.min(0),new.max(0)],atol=.000011,rtol=0):
            raise ValueError("Wheel extent changed on "+mid)
        if abs(np.hypot(new[:,0],new[:,2]).max()-radius) > .00001:
            raise ValueError("Wheel radius changed on "+mid)
        rel = "meshes/R61_"+mid+".obj"
        mb.export_obj(root/rel)
        spec.update(obj_path=rel, materials=mb.materials_used)
        ids.append(mid)
    if len(ids)!=12 or not set(ids).issubset(scene["r09_import_normals"]):
        raise ValueError("Unexpected car wheel families or normals")
    scene.setdefault("r61_meshes",[]).extend(ids)
    instances = sum(a.get("mesh_id") in ids for a in scene["props"])
    scene["r61_tyrework"] = dict(variants=len(ids),sections=_STEPS,instances=instances)
    target = next(a for a in scene["props"] if a["id"]=="R08_Wheel_11_FR")
    ref = next(c for c in scene["cameras"] if c["id"]=="UnderRail")
    # Position a fixed low lens off the front right tyre, not on the moving car.
    from .a1_r13_mall import _xy
    scene["cameras"].append(dict(ref,id="TreadFace",position_en_m=[*_xy(140.23,-6.33),0.],
        height_above_surface_m=.76, bearing_deg=119.2, pitch_deg=-6.5, hfov_deg=58.,
        focus_id=target["id"], description="Curb height inspection of right front tread and fender"))
