"""Winter accessories on the privately parked mopeds of the A1 forecourt.

Build in each R13 scooter's local frame, using the *occupied* R24 slots and
bearings. The shared bikes, walkways, and the existing quilt sets are unchanged.
"""
from __future__ import annotations

from math import cos, sin, tau
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r13_cycles as bike
from . import a1_r24_racks as racks
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_cycles import ALLOY, GRAPHITE, RED, TIRE, VINYL, _pipe

# Keyed by occupied slot, taking the intentional R24 gaps into account.
# Q = lap quilt with gauntlets, M = gauntlets only, B = front rack,
# L = soft bag in an existing/new basket, T = top case, S = saddle rain cap,
# H = an open-face helmet on a seat with little clearance to its factory case.
_KITS = {
    (1, 0): {0: "L", 1: "S", 2: "QT", 4: "MB", 7: "QBL", 8: "H",
             10: "B", 11: "M", 12: "T", 13: "B"},
    (1, 1): {0: "Q", 1: "BL", 2: "MS", 4: "QB", 5: "M", 6: "BL",
             7: "Q", 9: "Q", 10: "MB", 11: "H"},
    (1, 2): {0: "B", 1: "Q", 2: "B", 4: "MTL", 5: "QBL", 7: "T",
             9: "MB", 10: "Q", 13: "L", 14: "S", 15: "BL"},
    (2, 0): {0: "QBL", 2: "S", 4: "M", 6: "B", 8: "H"},
    (2, 1): {0: "M", 1: "T", 3: "B", 4: "L", 6: "S", 7: "Q", 9: "BL", 12: "M"},
    (2, 2): {1: "QT", 2: "S", 3: "M", 4: "B", 5: "L", 6: "QB", 7: "T"},
}

_FABRICS = {
    "r30_oxford": (.184, .210, .251),
    "r30_wine": (.352, .126, .164),
    "r30_spruce": (.179, .277, .278),
    "r30_taupe": (.447, .387, .351),
    "r30_fleece": (.685, .624, .543),
}
_CLOTH = ("r30_oxford", "r30_wine", "r30_spruce", "r24_navy",
          "r30_oxford", "r24_plum", "r30_taupe")


def _mitts(p, style, h, cloth, rng):
    """Two insulated gauntlets, shaped to the swept, asymmetric R13 grips."""
    rim = rng.choice((VINYL, VINYL, "r30_taupe", "r30_fleece"))
    length = rng.uniform(.154, .192)
    for d in (-1, 1):
        x = .219 + d*(.033 if style == 3 else -.016)
        droop = rng.uniform(-.045, .022)

        def section(dx, a, b):
            f = max(0., -dx/length)
            y = (.226+.011*f)*d
            z = h+.022+droop*f
            return [(x+dx, y+a*cos(i*tau/12), z+b*sin(i*tau/12))
                    for i in range(12)]

        cavity = section(-.094, .049, .043)
        opening = section(-length, .059, .055)
        welt = section(-length-.003, .069, .068)
        cuff = section(-length+.015, .074, .072)
        p.mb.add_loft([cavity, opening], TIRE, cap_start=True)
        p.mb.add_loft([opening, welt, cuff], rim)
        p.mb.add_loft([cuff, section(-length+.035, .070, .069),
                       section(-.072, .082, .085), section(.019, .092, .093),
                       section(.076, .079, .076), section(.099, .043, .046)],
                      cloth, cap_end=True)
        # Stitched piping across the top, returning to the outer seam.
        edge = [section(dx, a, b)[1 if d > 0 else 5] for dx, a, b in (
            (-length+.015, .074, .072), (-length+.035, .070, .069),
            (-.072, .082, .085), (.019, .092, .093), (.076, .079, .076))]
        _pipe(p, rim, edge, .0035, 4)


def _quilt(p, h, cloth, rng):
    """A continuous padded lap cover folded back over the parked saddle.

    Curved cross sections transition from the bar to a long footwell flap,
    then lift over the seat. The two skirts hang at different heights.
    """
    fall = rng.uniform(.35, .455)
    skew = rng.uniform(-.039, .039)
    end = rng.uniform(-.476, -.323)
    trim = rng.choice((VINYL, "r30_taupe", "r30_fleece"))
    phase = rng.random()*tau
    profile = ((.192, h+.010, .179, .054), (.161, h+.006, .218, .172),
               (.117, h-.042, .251, fall-.072), (.072, h-.082, .262, fall),
               (.015, h-.108, .260, fall-.017), (-.052, .843, .251, .298),
               (-.129, .802, .245, .196), (-.205, .790, .237, .175),
               (-.288, .785, .226, .153), (end, .806, .212, .114))
    curves = []
    for i, (x, z, width, drop) in enumerate(profile):
        # The last three samples on each side turn vertically down the skirt.
        curve = []
        for j in range(-7, 8):
            t = abs(j)
            d = -1 if j < 0 else 1
            y = width*(.0, .216, .423, .614, .775, .895, .973, 1.)[t]
            sag = (.0, .007, .019, .032, .061, .182, .581, 1.)[t]
            pleat = sin(2.12*i + phase + j*.34)
            curve.append((x + j/7*skew*i/10,
                          (y+.008*pleat*sag)*d,
                          z - (drop+d*skew)*sag + .007*pleat + .004*cos(j*2.2)))
        curves.append(curve)

    def padded(curve):
        underside = []
        for j, (x, y, z) in enumerate(curve):
            turn = max(0., (abs(j-7)-4)/3)
            underside.append((x, y+(.019 if j < 7 else -.019)*turn,
                              z-.022+.019*turn))
        return curve+underside[::-1]

    # Pinched transverse seams between puffed sections and rolled binding.
    sections = []
    for i, curve in enumerate(curves):
        if i:
            bulge = [(a*.5+d*.5, b*.5+e*.5+.012*(j-7)/7, c*.5+f*.5+.014)
                     for j, ((a,b,c), (d,e,f)) in enumerate(zip(curves[i-1], curve))]
            sections.append(padded(bulge))
        sections.append(padded(curve))
    p.mb.add_loft(sections, cloth)
    for curve, reverse in ((sections[0], True), (sections[-1], False)):
        for j in range(14):
            p.mb.add_quad(curve[j], curve[j+1], curve[-2-j], curve[-1-j],
                          trim, flip=reverse)
    for edge in (0, 14):
        _pipe(p, trim, [curve[edge] for curve in sections], .006)
    _pipe(p, trim, curves[-1], .006)
    if rng.random() < .55:
        _pipe(p, "r30_fleece", curves[-2], .004, 4)


def _basket(p, rng):
    """Powder-coated wire rack. Support rails land on the stock front apron."""
    metal = rng.choice((GRAPHITE, GRAPHITE, VINYL, ALLOY))
    z = rng.uniform(.539, .571)
    height = rng.uniform(.183, .229)
    x = .682
    p.box(x, 0., z, .205, .285, .012, GRAPHITE)

    def rim(t):
        a, b = .102+.025*t, .142+.033*t
        return [(x+u*a, v*b, z+t*height) for u, v in (
            (1, 0), (1, .54), (.96, .88), (.78, 1), (.42, 1), (0, 1),
            (-.42, 1), (-.78, 1), (-.96, .88), (-1, .54), (-1, 0),
            (-1, -.54), (-.96, -.88), (-.78, -1), (-.42, -1), (0, -1),
            (.42, -1), (.78, -1), (.96, -.88), (1, -.54))]

    for t in (.04, .55, 1.):
        loop = rim(t)
        _pipe(p, metal, loop+[loop[0]], .006 if t == 1. else .0035, 5)
    for a, b in zip(rim(.04), rim(1.)):
        _pipe(p, metal, (a, b), .0033, 4)
    for d in (-1, 1):
        y = .076*d
        _pipe(p, GRAPHITE, ((.486, y, z+.105), (.565, y, z+.114),
                            (.618, y, z-.009), (.755, y, z-.007)), .009)
    p.box(.799, 0., z+.079, .013, .134, .054, GRAPHITE)
    p.box(.807, 0., z+.085, .006, .109, .038, "r13_chalk")
    return x, z+.012


def _bag(p, x, z, cloth, rng):
    """Soft grocery tote, with a dark, recessed opening and two bent handles."""
    h = rng.uniform(.144, .198)
    a = rng.uniform(-.012, .012)
    p.shell(cloth, [(z, x, 0., .074, .106), (z+.033, x, 0., .089, .129),
                    (z+.11, x, a, .082, .125), (z+h, x+a, a, .064, .118)],
            12, .57)
    p.oval(VINYL, x+a, a, z+h, .051, .102, .008)
    for d in (-1, 1):
        u = x+a+.053*d
        _pipe(p, "r30_fleece", ((u, a-.071, z+h-.009), (u, a-.054, z+h+.058),
                               (u-.022*d, a-.01, z+h+.078),
                               (u, a+.044, z+h+.065), (u, a+.065, z+h-.008)), .006)


def _case(p, rng):
    """Low, lockable luggage pod fitted to the unoccupied retro carrier."""
    lid = rng.choice(("r13_ink", "r13_silver", "r13_moss", bike.COAT))
    top = rng.uniform(.913, .985)
    p.shell(GRAPHITE, [(.711, -.766, 0., .092, .103), (.735, -.773, 0., .128, .153),
                       (.819, -.774, 0., .152, .182), (.848, -.771, 0., .153, .186)], 16, .62)
    p.shell(TIRE, [(.847, -.771, 0., .157, .189), (.865, -.771, 0., .157, .189)],
            16, .62)
    p.shell(lid, [(.864, -.771, 0., .154, .187), (.891, -.764, 0., .149, .183),
                  (top-.012, -.759, 0., .119, .149), (top, -.757, 0., .056, .084)], 16, .68)
    for d in (-1, 1):
        _pipe(p, RED, ((-.923, .039*d, .827), (-.913, .111*d, .829),
                       (-.89, .147*d, .831), (-.84, .175*d, .836)), .016, 6)
    p.box(-.927, 0., .797, .018, .054, .076, GRAPHITE)
    p.link(ALLOY, (-.936, 0., .84), (-.94, 0., .84), .012, n=8)


def _cap(p, cloth, rng):
    """Gathered saddle sleeve with an elastic hem over the passenger pad."""
    phase = rng.random()*tau
    rings = []
    for z, x, rx, ry, slack in ((.663, -.351, .314, .179, .007),
                                (.695, -.355, .325, .188, .011),
                                (.736, -.374, .309, .181, .005),
                                (.772, -.403, .275, .165, .003),
                                (.782, -.456, .205, .139, 0.),
                                (.789, -.462, .121, .068, 0.)):
        ring = []
        for j in range(32):
            a = tau*j/32
            fold = .5+.5*cos(phase+11*a)
            u, v = cos(a), sin(a)
            ring.append((x+(rx+slack*fold)*abs(u)**.61*(1 if u >= 0 else -1),
                         (ry+slack*fold)*abs(v)**.61*(1 if v >= 0 else -1),
                         z+.008*fold*slack/.011))
        rings.append(ring)
    p.mb.add_loft(rings, cloth, cap_end=True)
    _pipe(p, VINYL, rings[0]+rings[0][:1], .004)


def _helmet(p, rng):
    """Open-face helmet resting on the flatter rider's half of the seat."""
    color = rng.choice(("r13_pearl", "r13_chalk", "r13_garnet", "r13_indigo"))
    p.shell(TIRE, [(.744, -.250, 0., .106, .103),
                   (.765, -.247, 0., .124, .113)], 16)
    p.shell(color, [(.764, -.247, 0., .125, .115), (.827, -.240, 0., .144, .129),
                    (.894, -.235, 0., .139, .123), (.933, -.242, 0., .112, .102),
                    (.959, -.249, 0., .069, .063), (.967, -.254, 0., .031, .026)],
            16, .88)
    visor = [[(-.237+rx*cos(i*.19), ry*sin(i*.19), z+.012*abs(i)/7)
              for i in range(-7, 8)] for z, rx, ry in (
                  (.78, .144, .131), (.831, .158, .136), (.887, .146, .129))]
    p.mb.add_loft(visor, "r13_ink", closed_v=False)
    _pipe(p, TIRE, visor[-1], .006)
    _pipe(p, VINYL, visor[0], .004)
    for d in (-1, 1):
        p.link(GRAPHITE, (-.201, d*.113, .849), (-.201, d*.138, .849), .021, n=8)
        p.link(ALLOY, (-.201, d*.138, .849), (-.201, d*.141, .849), .008, n=8)


def _accessories(row, bay, slot, style, existing):
    kit = _KITS[row, bay].get(slot)
    if not kit or style < 2:
        return None
    rng = Random(30000+1000*row+100*bay+slot)
    mesh = MeshBuilder()
    p = _Part(mesh, (0., 0.), 0., 90.)
    cloth = rng.choice(_CLOTH)
    h = (.986, 1.018, .973)[style-2]
    if not existing:
        if "Q" in kit:
            _quilt(p, h, cloth, rng)
        if "M" in kit or "Q" in kit:
            _mitts(p, style, h, cloth, rng)
    if "S" in kit:
        _cap(p, cloth, rng)
    if "H" in kit:
        _helmet(p, rng)
    if "T" in kit and style == 3:
        _case(p, rng)
    if "B" in kit and style != 3:
        pos = _basket(p, rng)
    elif style == 3:
        pos = (.63, .598)
    else:
        pos = None
    if "L" in kit and pos:
        _bag(p, *pos, rng.choice(("r30_taupe", "r30_wine", "r30_spruce")), rng)
    _smooth(mesh)
    share_smooth_vertices(mesh)
    return mesh


def finish_covers(scene, folder):
    """Append six independently culled layers aligned with the R24 bay actors."""
    actors = {a["id"]: a for a in scene["props"]}
    mats = scene["materials"]
    for name, rgb in _FABRICS.items():
        mats[name] = dict(mats["r24_quilt"], base_color=list(rgb), roughness=.81)
    for row, bay in _KITS:
        key = f"R30_Covers_{row}_{bay}"
        if key in actors:
            continue
        source = actors[f"R13_Bay_{row}_{bay}"]
        origin = source["position_en_m"][:2]
        mesh = MeshBuilder(key)
        for slot, (s, r, az, style, color, old) in enumerate(racks._back(row, bay)):
            extra = _accessories(row, bay, slot, style, old)
            if extra:
                bike._place(mesh, extra, origin, s, r, az, color)
        if len(mesh.materials_used) > 60 or set(mesh.materials_used)-mats.keys():
            raise ValueError(f"Invalid material set on {key}")
        path = f"meshes/{key}.obj"
        mesh.export_obj(Path(folder)/path)
        scene["custom_meshes"].append(dict(id=key, category="prop", source="generated",
                                           obj_path=path, materials=mesh.materials_used))
        scene["props"].append(dict(source, id=key, mesh_id=key, tags=["R30_Covers"],
                                   material_overrides={}, cast_shadow=True))
        for field in ("r30_meshes", "r09_import_normals"):
            scene.setdefault(field, []).append(key)
