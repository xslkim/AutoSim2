"""Parked private cycles behind the blue return stands at Rongjing East Street.

Keep the R24 vacancy plan on the pavement edge and all six parking groups.
R24 winter liners and R30 accessories move in the same local frame as the
vehicle they belong to. Positions and colours are visual estimates only.
"""

from copy import copy
from math import cos, radians, sin
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r13_cycles as bike
from . import a1_r24_racks as racks
from . import a1_r30_covers as covers
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_cycles import ALLOY, COAT, GRAPHITE, HONEY, LENS, RED, TIRE, VINYL, _pipe
from .roads_streetscape import RJ_BRG


# Indices here refer to occupied R24 slots. The three consecutive garnet
# scooter groups are particularly obvious looking up the pavement from A1.
_PAINT = {
    (1, 0): {0:"indigo", 2:"moss", 5:"silver", 10:"ink", 12:"pearl", 13:"indigo"},
    (1, 1): {0:"moss", 1:"pearl", 5:"silver", 9:"ink", 11:"chalk"},
    (1, 2): {1:"moss", 4:"ink", 6:"silver", 8:"azure", 13:"indigo"},
    (2, 0): {0:"silver", 3:"ink", 5:"moss", 7:"ink"},
    (2, 1): {2:"chalk", 3:"indigo", 5:"silver", 8:"moss", 11:"ink"},
    (2, 2): {0:"indigo", 2:"ink", 6:"pearl"},
}
# Only four infills. The walker at 129.55, camera pocket around 110.6
# and the clear strip at the foot of the viaduct all retain their gaps.
_INFILL = {
    (1, 2): ((141.637, 19.055, -102., 1, "r13_sea"),
             (148.62, 19.608, 82., 5, "r13_ink")),
    (2, 0): ((111.39, 23.554, -81., 5, "r13_indigo"),),
    (2, 1): ((125.06, 24.038, 101., 0, "r13_chalk"),),
}
_BASKET = {(1, 0, 0), (2, 1, 4), (2, 2, 5)}
_CHILD = {(1, 1, 1), (2, 0, 3), (2, 2, 3)}
_BAG = {(1, 0, 3), (1, 1, 8), (1, 2, 11), (2, 0, 1), (2, 1, 10)}
_HELMET = {(1, 0, 11), (1, 1, 10), (1, 2, 3), (2, 0, 4), (2, 1, 0)}


def _finished(mb):
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def _compact():
    """A short saddle, exposed battery pack and open step-through frame."""
    mesh = MeshBuilder()
    p = _Part(mesh, (0.,0.), 0., 90.)
    bike._wheels(p, True, 2)
    bike._controls(p, 2, .949)
    bike._basket(p, .604, .578, True)
    p.link(GRAPHITE, (.374,-.071,.671), (.374,.071,.671), .017, n=8)
    # Pressed steel spine, battery housing and centre mat above the kickstand.
    _pipe(p, COAT, ((-.53,0.,.233),(-.296,0.,.253),(-.214,0.,.224),
                    (.182,0.,.224),(.265,0.,.282),(.375,0.,.652)), .044, 10)
    p.shell(GRAPHITE, [(.206,.012,0.,.234,.112),(.24,.006,0.,.256,.133),
                       (.272,.01,0.,.254,.127)], 14, .47)
    for d in (-1, 1):
        _pipe(p, ALLOY, ((.222,.089*d,.27),(.293,.081*d,.327),
                         (.363,.073*d,.591),(.382,.024*d,.653)), .013)
        _pipe(p, GRAPHITE, ((-.53,.064*d,.219),(-.399,.115*d,.479),
                            (-.283,.115*d,.515),(-.254,.088*d,.252)), .016)
        # Seat the two stock R13 upper damper eyes under the passenger rail.
        _pipe(p, GRAPHITE, ((-.549,.098*d,.602),(-.45,.119*d,.515),
                            (-.32,.113*d,.503)), .018, 7)
        p.link(ALLOY, (-.45,.102*d,.515),(-.45,.142*d,.515),.014,n=8)
        p.link(VINYL, (-.242,d*.116,.302), (-.243,d*.143,.307), .037, n=9)
        for y in (.024,.053,.082,.111):
            p.link(TIRE, (-.097,y*d,.274), (.197,y*d,.274), .004, n=5)
    p.shell(COAT, [(.257,-.215,0.,.048,.092),(.312,-.234,0.,.068,.104),
                   (.468,-.265,0.,.096,.117),(.558,-.279,0.,.103,.118)], 12, .47)
    p.shell(GRAPHITE, [(.551,-.281,0.,.107,.122),(.59,-.284,0.,.107,.122),
                       (.604,-.279,0.,.089,.104)], 12, .51)
    p.link(ALLOY, (-.283,0.,.591), (-.303,0.,.711), .028, n=10)
    p.shell(VINYL, [(.675,-.31,0.,.125,.083),(.703,-.309,0.,.174,.118),
                    (.744,-.307,0.,.167,.12),(.76,-.317,0.,.12,.09)], 16)
    # Rear passenger pad, short grab loop and a recessed red tail lamp.
    for d in (-1,1):
        _pipe(p, ALLOY, ((-.309,.079*d,.568),(-.44,.093*d,.604),
                         (-.765,.092*d,.604),(-.788,.085*d,.707)), .012)
        p.link(GRAPHITE, (-.541,.072*d,.219),(-.692,.094*d,.601),.011)
    p.link(ALLOY, (-.788,-.085,.707),(-.788,.085,.707),.012)
    p.shell(VINYL, [(.597,-.597,0.,.155,.106),(.648,-.598,0.,.151,.11),
                    (.666,-.593,0.,.132,.094)], 14,.49)
    p.oval(RED,-.76,0.,.58,.024,.086,.031,10)
    p.box(-.739,0.,.474,.016,.148,.084,GRAPHITE)
    p.box(-.751,0.,.485,.009,.13,.065,ALLOY)
    # Compact square light with a stepped bezel instead of the big nacelle.
    p.shell(COAT, [(.874,.321,0.,.061,.091),(.893,.34,0.,.084,.121),
                   (.982,.329,0.,.088,.125),(1.01,.31,0.,.052,.074)], 14,.54)
    p.box(.417,0.,.894,.026,.199,.088,GRAPHITE)
    p.box(.432,0.,.904,.016,.168,.067,LENS)
    for d in (-1,1):
        p.oval(HONEY,.402,d*.113,.928,.021,.029,.018,8)
    return _finished(mesh)


def _carrier(p, color):
    """Vented crate on an unoccupied retro rack with crossed cargo cords."""
    x, z = -.756, .71
    p.box(x,0.,z,.283,.315,.017,GRAPHITE)
    for i in range(4):
        h = z+.02+.048*i
        for d in (-1,1):
            p.box(x+.14*d,0.,h,.017,.328,.031,color)
            p.box(x,.157*d,h,.279,.014,.031,color)
    for d in (-1,1):
        for u in (-.13,0.,.13):
            p.box(x+u,.154*d,z+.011,.021,.023,.19,color)
        p.box(x+.14*d,0.,z+.195,.028,.342,.022,GRAPHITE)
        p.box(x,.155*d,z+.195,.278,.033,.022,GRAPHITE)
        _pipe(p, TIRE, ((x-.119,.163*d,z), (x-.119,.163*d,z+.22),
                       (x+.126,-.163*d,z+.22), (x+.126,-.163*d,z)), .006)


def _backrest(p, color):
    """Narrow raised back pad and side rails ahead of the low factory hoop."""
    for d in (-1,1):
        _pipe(p, GRAPHITE, ((-.53,.123*d,.655),(-.665,.126*d,.732),
                            (-.69,.103*d,.861),(-.684,.105*d,1.025)),.012,7)
        _pipe(p, ALLOY, ((-.688,.106*d,.935),(-.63,.151*d,.91),
                         (-.438,.15*d,.904),(-.407,.143*d,.718)),.009,6)
        p.link(VINYL, (-.616,.15*d,.912),(-.447,.15*d,.906),.022,n=8)
    x = -.694
    p.shell(color, [(.918,x,0.,.039,.137),(.976,x,0.,.047,.151),
                    (1.055,x-.009,0.,.045,.148),(1.103,x-.012,0.,.026,.109)], 14,.58)
    p.shell(VINYL, [(.937,x+.031,0.,.029,.131),(1.008,x+.032,0.,.034,.133),
                    (1.076,x+.027,0.,.023,.11)], 14,.64)
    p.oval(RED,x-.05,0.,1.027,.012,.081,.018,8)


def _parcel(p, cloth):
    """One small waterproof pannier and its support over a pedal cycle."""
    for d in (-1,1):
        _pipe(p, GRAPHITE, ((-.531,.046*d,.301),(-.704,.066*d,.672),
                            (-.387,.065*d,.672),(-.197,.034*d,.651)),.009)
    p.box(-.55,0.,.663,.325,.141,.017,GRAPHITE)
    p.shell(cloth, [(.429,-.537,.125,.103,.057),(.457,-.546,.125,.122,.064),
                    (.622,-.568,.129,.147,.068),(.688,-.562,.127,.132,.052)],12,.55)
    p.shell(VINYL, [(.636,-.565,.13,.153,.069),(.681,-.562,.13,.15,.072),
                    (.704,-.558,.126,.128,.047)],12,.48)
    for x in (-.63,-.487):
        p.box(x,.197,.582,.025,.01,.101,GRAPHITE)
        p.box(x,.203,.616,.032,.006,.023,ALLOY)


def _extras(key, style):
    mesh = MeshBuilder()
    p = _Part(mesh, (0.,0.), 0., 90.)
    row, bay, slot = key
    seed = 3720+row*101+bay*23+slot
    if key in _BASKET:
        if style != 3 or "T" in covers._KITS[row, bay].get(slot, ""):
            raise ValueError(f"Carrier not clear at {key}")
        _carrier(p, ("r30_spruce", "r24_navy", GRAPHITE)[bay])
    elif key in _CHILD:
        if style != 4:
            raise ValueError(f"Expected a low backrest at {key}")
        _backrest(p, ("r30_taupe", "r30_wine", "r30_oxford")[seed%3])
    elif key in _BAG:
        _parcel(p, ("r30_oxford","r30_spruce","r30_wine")[seed%3])
    elif key in _HELMET:
        covers._helmet(p, Random(seed))
    return _finished(mesh) if mesh._verts else None


def _pose(mesh, lean, height):
    """Seat and grip height above the fixed hubs. Roll about the tyre line."""
    out = copy(mesh)
    x, y, z = np.asarray(mesh._verts).T
    a = radians(lean)
    c, s = cos(a), sin(a)
    # Wheel axes, tyre radii and the foot of the side stand stay grounded.
    stretch = np.maximum(z-.49,0.)
    k = z+height*stretch
    v = y*c+k*s
    h = k*c-y*s
    h = z+(h-z)*np.clip(z/.048,0.,1.)
    out._verts = np.column_stack((x,v,h)).tolist()
    nx, ny, nz = np.asarray(mesh._normals).T
    out._normals = np.column_stack((nx,ny*c+nz*s,nz*c-ny*s)).tolist()
    return out


def _align(parts, x, yaw):
    """Keep all grips, bags and mirrors inside the same 724 mm envelope.

    Adjacent R24 centres are at least .743 m apart. At an oblique angle a
    handlebar can extend beyond the tyre line. Re-centre the whole machine
    using its actual projected extrema. Never slide the cover independently.
    """
    points = np.concatenate([np.asarray(m._verts)[:, :2] for m in parts])
    base = 90. if yaw > 0. else -90.
    for k in (1., .80, .6, .4, .2, 0.):
        angle = base+k*(yaw-base)
        a = radians(angle)
        across = points[:,0]*cos(a)+points[:,1]*sin(a)
        lo, hi = across.min(), across.max()
        if hi-lo < .724:
            return x-.5*(lo+hi), RJ_BRG+angle
    raise ValueError(f"R37 parked cycle too wide at {x:.2f}")


def _units(row, bay, templates):
    inventory = list(racks._back(row,bay))
    for j, (x,r,yaw,style,color,cloth) in enumerate(inventory):
        rng = Random(37091+row*300+bay*40+j)
        c = _PAINT[row,bay].get(j)
        color = "r13_"+c if c else color
        yaw -= RJ_BRG
        if (row,bay,j) in ((1,0,10), (1,1,1), (2,0,3), (2,1,11), (1,2,8)):
            yaw += -180. if yaw>0 else 180.
        # Similar neighbours with one or two exceptions read as a parked
        # group. Keep the two existing shoulder-camera recesses clear.
        yaw += (8.,-7.,4.,-5.)[(j//3+bay+row)%4]+rng.uniform(-7.,7.)
        r += rng.uniform(-.137,.142)
        if (row,bay,j) in ((1,0,3),(1,0,4)):
            r = max(r,19.504)
        if row==1 and bay==1 and j in (4,5):
            r = min(r,19.074)
        if row==1:
            r = np.clip(r,19.036,19.618)
        else:
            r = np.clip(r,23.49,24.105)
        parts = [templates[style]]
        if cloth:
            parts.append(racks._winter(style, cloth))
        extra = _extras((row,bay,j), style)
        if extra:
            parts.append(extra)
        kit = covers._accessories(row,bay,j,style,cloth)
        if kit:
            parts.append(kit)
        lean = rng.uniform(.31, 3.26)
        height = rng.uniform(-.087,.054) if style>=2 else rng.uniform(-.041,.034)
        parts = [_pose(m,lean,height) for m in parts]
        x, angle = _align(parts,x,yaw)
        yield x,float(r),angle,color,parts[:-1] if kit else parts,parts[-1] if kit else None
    for j,(x,r,yaw,style,color) in enumerate(_INFILL.get((row,bay),())):
        model = _pose(templates[style], 2.4 if j else 1.6, -.032)
        x, angle = _align([model],x,yaw)
        yield x,r,angle,color,[model],None


def finish_bays(scene, folder):
    """Rebuild R24 private vehicles and R30 covers together. No rack edits."""
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    if specs["R13_Bay_1_0"]["obj_path"].endswith("_r37.obj"):
        return
    actors = {a["id"]:a for a in scene["props"]}
    templates = [bike._vehicle(i) for i in range(5)]+[_compact()]
    for row,bay in _PAINT:
        stock = MeshBuilder(f"R13_Bay_{row}_{bay}")
        layer = MeshBuilder(f"R30_Covers_{row}_{bay}")
        origin = actors[stock.name]["position_en_m"][:2]
        if actors[layer.name]["position_en_m"] != actors[stock.name]["position_en_m"]:
            raise ValueError("Unmatched R24/R30 parking origins")
        for x,r,az,color,parts,kit in _units(row,bay,templates):
            for part in parts:
                bike._place(stock,part,origin,x,r,az,color)
            if kit:
                bike._place(layer,kit,origin,x,r,az,color)
        for mesh in (stock, layer):
            mid = mesh.name
            if len(mesh.materials_used)>60 or not set(mesh.materials_used)<=scene["materials"].keys():
                raise ValueError(f"Invalid R37 bay materials for {mid}")
            path = f"meshes/{mid}_r37.obj"
            mesh.export_obj(Path(folder)/path)
            specs[mid].update(obj_path=path, materials=mesh.materials_used)
            scene.setdefault("r37_meshes", []).append(mid)
