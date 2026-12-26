"""Fit through windows and an occupied interior to the moving Yizhuang set.

The R17 train is one opaque six-car mesh. Cut only constant-depth side
panels, leaving the nose, wheelsets and articulation unmodified. Glazing
is a child at the same rail origin. Interiors are original approximations.
"""
from collections import Counter
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r17_metro as train
from .a1_r13_mall import _retain, _xy
from .street_life import _add_tube_3d

_GLASS, _CHILD = "r60_metro_glass", "R60_CarGlass"
_LAMP, _LINER, _SEAT = "r60_car_lamp", "r60_car_liner", "r60_car_seat"
_GRIP, _GRAB = "r60_car_strap", "r60_car_grab"
_STEEL, _SEAL = train.STEEL, train.BLACK
_BAYS = (-4.29, 0., 4.29)
_DOORS = (-6.435, -2.145, 2.145, 6.435)


def _clear(body):
    pos = np.asarray(body._verts)
    # Depth in millimetres. The seal at 1390 is the original vent bar.
    for mat, depths, expected in (
        (train.GLASS, (1385,1392), 3008),
        (_STEEL, (1374,), 1536),
        (train.SHELL, (1380,), 1152),
        (_SEAL, (1365,1373,1380,1386), 3864),
    ):
        faces = body._faces_by_mat[mat]
        y = pos[np.asarray(faces)[:,:,0]-1, 1]
        depth = np.rint(abs(y[:, 0])*1000)
        cut = (np.ptp(y, axis=1)<.00001) & np.isin(depth, depths)
        if int(cut.sum()) != expected:
            raise ValueError(f"Unexpected R17 side panel count for {mat}: {cut.sum()}")
        if cut.all():
            del body._faces_by_mat[mat]
        else:
            body._faces_by_mat[mat] = [t for t, drop in zip(faces,cut) if not drop]


def _sheet(body, x, side, z, w, h, depth, mat):
    body.add_quad(*[(x-side*a*w, side*depth, z+b*h)
                    for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))], mat)


def _aperture(body, glass, x, side, door, w):
    """Return the window gasket to the interior, with rolled corners."""
    z,h,r,depth = (2.396,.929,.086,1.392) if door else (2.38,.993,.077,1.385)
    fw, fh = (w+.069,h+.063) if door else (w+.078,h+.077)

    def edge(y, extra=0.):
        for k,(i,j) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for l in range(4):
                a = (k+l/3.)*pi/2.
                yield (x-side*(i*(w/2-r)+(r+extra)*cos(a)), side*y,
                       z+j*(h/2-r)+(r+extra)*sin(a))

    rim = list(edge(depth))
    back = list(edge(1.312))
    bead = list(edge(depth+.002, .018))
    corners = [(x-side*i*fw*.5,side*(depth-.008),z+j*fh*.5)
               for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
    for i in range(16):
        j = (i+1)%16
        body.add_quad(bead[i], bead[j], rim[j], rim[i], _SEAL)
        body.add_quad(rim[i], rim[j], back[j], back[i], _SEAL)
        if j%4:
            body.add_triangle(corners[i//4], bead[j], bead[i], _SEAL)
        else:
            body.add_quad(corners[i//4], corners[j//4], bead[j], bead[i],
                          _SEAL if door else _STEEL)
    train._round(train._Part(glass, (0.,0.), 0., 90.), _GLASS,
                 lambda a,b: (x-side*a, side*depth, z+b), w,h,r)


def _side(body, glass, car, d):
    base = train.PITCH*(car-2.5)
    lo = -8.49 if car == 0 else -train.HALF
    hi = 8.49 if car == 5 else train.HALF
    # The cab windshield and its two flanking lights stay opaque. Open
    # all passenger bays, including the unequal end windows.
    windows = [(t+dx,1.221) for t in _BAYS for dx in (-.669,.669)]
    if car != 0:
        windows.append((-8.091,1.428))
    if car != 5:
        windows.append((8.091,1.428))
    holes = [(x,w,False) for x,w in windows]
    holes.extend((x+dx,.456,True) for x in _DOORS for dx in (-.361,.361))
    for center in _DOORS:
        _sheet(body, base+center, d, 1.405,1.503,.784,1.373,_SEAL)
        _sheet(body, base+center, d, 3.028,1.503,.132,1.373,_SEAL)
    for x, w, door in sorted(holes):
        a,b = x-w*.5,x+w*.5
        if a<=lo or b>=hi:
            raise ValueError("R17 window boundary outside side panel")
        _sheet(body, base+.5*(lo+a),d,2.3795,a-lo,1.165,1.365,_SEAL)
        bottom, top = (1.9315,2.8605) if door else (1.8835,2.8765)
        for u,v in ((1.797,bottom),(top,2.962)):
            _sheet(body, base+x,d,.5*(u+v),w,v-u,1.365,_SEAL)
        if door:
            for u,v in ((1.05,bottom),(top,3.062)):
                _sheet(body, base+x,d,.5*(u+v),.696,v-u,1.380,train.SHELL)
            for sign in (-1,1):
                _sheet(body, base+x+sign*.288,d,2.396,.120,.929,1.380,train.SHELL)
        _aperture(body,glass,base+x,d,door,w)
        lo = b
    _sheet(body,base+.5*(lo+hi),d,2.3795,hi-lo,1.165,1.365,_SEAL)
    if car in (0,5):
        x = base + (7.981 if car else -7.981)
        _sheet(body,x,d,2.38,.999,1.073,1.374,_STEEL)
        _sheet(body,x,d,2.38,.966,1.046,1.380,_SEAL)


def _saloon(mb, car):
    origin = (car-2.5)*train.PITCH

    def box(x,y,z,w,d,h,mat):
        mb.add_box(origin+x,y,z,w,d,h,mat,bottom=True)

    def rod(x,y,z,a,b,c,r,mat):
        _add_tube_3d(mb, (origin+x,y,z), (origin+a,b,c), r, mat, sides=7)

    box(0,0,.945,18.,2.56,.063,train.GREY)
    box(0,0,3.125,17.92,2.564,.051,_LINER)
    for end in (-1.,1.):
        x = end*(7.35 if (car==0 and end<0) or (car==5 and end>0) else 8.947)
        box(x,0,1.008,.063,2.566,2.117,_LINER)
        box(x-end*.041,0,1.07,.021,.741,1.966,train.GREY)
        box(x-end*.061,0,1.822,.022,.635,.921,_SEAL)
    for d in (-1,1):
        y = d*.72
        box(0,d*1.298,1.008,17.92,.061,.79,_LINER)
        box(0,d*1.293,2.957,17.92,.056,.167,_LINER)
        box(0,d*1.137,3.068,17.86,.26,.06,_LINER)
        for k in range(8):
            x = (k-3.5)*2.175
            box(x,d*.934,3.096,2.1,.124,.032,_LAMP)
            box(x,d*.556,3.116,2.075,.076,.018,_STEEL)
        rod(-7.16,y,2.995,7.16,y,2.995,.017,_STEEL)
        for x in _BAYS:
            box(x,d*1.043,1.183,2.43,.426,.188,train.GREY)
            for j in (-2,-1,0,1,2):
                a = x + j*.488
                box(a,d*1.043,1.36,.473,.426,.077,_SEAT)
                box(a,d*1.253,1.426,.475,.046,.413,_SEAT)
                box(a,d*1.243,1.835,.46,.056,.024,_STEEL)
                # Loops are offset at a consistent pitch, separate from
                # the two upright stanchions and their mounting collars.
                box(a,y,2.911,.037,.024,.091,_GRAB)
                rod(a-.068,y,2.832,a+.068,y,2.832,.012,_GRIP)
                for side in (-1,1):
                    rod(a,y,2.917,a+side*.068,y,2.832,.011,_GRIP)
            for end in (-1,1):
                v = x+end*1.175
                rod(v,y,1.008,v,y,3.126,.021,_STEEL)
                rod(v,y,1.739,v,d*1.265,1.739,.016,_STEEL)
                box(x+end*1.244,d*1.086,1.102,.037,.452,.563,_LINER)
                box(x+end*1.262,d*1.258,1.645,.043,.058,1.32,_LINER)
                box(v,y,2.946,.061,.052,.07,_GRAB)
        for q in _DOORS:
            box(q,d*1.195,2.946,1.44,.143,.13,_LINER)
            box(q,d*1.118,2.981,1.246,.016,.034,train.BELT)


def _materials(mats):
    mats[_GLASS] = dict(mats["r20_transit_side"], base_color=[.158,.215,.241],
                        opacity=.409, roughness=.037, specular=.61)
    for key, color, power in (
        (_LINER,[.668,.688,.698],.114), (_GRAB,[.337,.341,.341],.0),
        (_LAMP,[.952,.963,.969],1.75), (_GRIP,[.901,.708,.259],.113),
        (_SEAT,[.443,.226,.351],.051),
    ):
        mats[key] = dict(mats[train.GREY], base_color=color, roughness=.493, metallic=.106,
                         emissive_color=color, emissive_strength=power)


def finish_carriages(scene, folder):
    if scene.get("r60_carriages") or not scene.get("r17_metro"):
        return
    from .a1_r60_riders import add_riders

    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"]==train.MID)
    actor = next(a for a in scene["props"] if a["id"]==scene["r17_metro"]["id"])
    assert actor["mesh_id"]==spec["id"] and not actor.get("material_overrides")
    assert spec["id"] in scene["nanite_meshes"]
    body, glass = MeshBuilder(train.MID), MeshBuilder(_CHILD)
    _retain(body, (root/spec["obj_path"]).read_text("utf8"), Counter())
    _clear(body)
    _materials(scene["materials"])
    for car in range(6):
        for d in (-1,1):
            _side(body, glass, car, d)
        _saloon(body, car)
    people = add_riders(body, scene["materials"])
    assert glass.triangle_count == 188*16 and train.GLASS not in body.materials_used
    assert len(body.materials_used)<=64 and all(
        not scene["materials"][m].get("translucent_glass") for m in body.materials_used)
    for mb in (body, glass):
        path = f"meshes/{mb.name}_r60.obj"
        mb.export_obj(root/path)
        if mb is body:
            spec.update(obj_path=path, materials=mb.materials_used)
        else:
            scene["custom_meshes"].append(dict(id=_CHILD, obj_path=path, materials=[_GLASS],
                                               category="prop", source="generated"))
        scene.setdefault("r60_meshes", []).append(mb.name)
    scene["props"].append(dict(actor, id=_CHILD, mesh_id=_CHILD, tags=[_CHILD],
                               cast_shadow=False, material=_GLASS, material_overrides={}))
    scene["r09_import_normals"].append(_CHILD)
    scene["r60_train_glass"] = [dict(id=_CHILD, parent=actor["id"])]
    ref = next(c for c in scene["cameras"] if c["id"]=="Trackside")
    x,y = _xy(130.01,-16.22)
    a,b = _xy(144.82,-12.69)
    scene["cameras"].append(dict(ref, id="CarriageGlass", position_en_m=[x,y,0.],
                                  height_above_surface_m=11.08, bearing_deg=degrees(atan2(a-x,b-y))%360.,
                                  pitch_deg=degrees(atan2(-.476,hypot(a-x,b-y))), hfov_deg=44.,
                                  focus_id=actor["id"], description="Yizhuang inbound train at the retained vent bars"))
    scene["r60_carriages"] = dict(riders=people, windows=188, body_faces=body.triangle_count,
                                   glass_faces=glass.triangle_count, inferred=True)
