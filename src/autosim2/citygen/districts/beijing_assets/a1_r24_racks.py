"""A1 forecourt, the curb looking north-east towards the viaduct pier.

RJ s increases NE and r goes into the forecourt. The white hoop panels,
individual blue return pedestals and the deeper moped rows are independent.
Dimensions and occupancy are visual estimates. All geometry is generated.
"""
from __future__ import annotations

from collections import Counter
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r05_forecourt as yard
from . import a1_r13_cycles as cycles
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_mall import _retain
from .roads_streetscape import RJ_BRG, bearing_right_en

_LIFE = "beijing_street_life"
_STANDS = "R24_Racks"
_WHITE = "guardrail_white"
_BRUSH = "r15_satin"
_ZINC = "r24_cast_zinc"
_BLUE = "r24_cobalt"
_SKY = "r24_faded"
_SEAL = "r13_graphite"
_SOOT = "r13_tire"
_EDGE = "r13_pearl"
_CURB = 14.665
_GRADE = .16
_RUNS = ((104.15, 119.65), (121.85, 132.55), (136.35, 151.45))
# Position of the first bike, count and occupancy, SW to NE. Empty groups
# make the row of cobalt return units legible in a road-level oblique view.
_STATIONS = ((107.93, 14, "11011001110101"), (122.49, 12, "100001001011"),
             (137.01, 17, "10111101110111011"))


def _materials(mats):
    for name, rgb, rough, metallic in (
        (_BLUE, (.112, .224, .435), .37, .21),
        (_SKY, (.162, .291, .511), .42, .16),
        (_ZINC, (.435, .429, .405), .56, .53),
        ("r24_joints", (.303, .297, .273), .83, .04),
        ("r24_quilt", (.418, .165, .174), .84, .01),
        ("r24_navy", (.183, .224, .269), .83, .01),
        ("r24_plum", (.498, .314, .354), .81, .01),
    ):
        mats[name] = dict(mats["metal_dark"], base_color=list(rgb),
                          roughness=rough, metallic=metallic, specular=.33)


def _strip_old(text):
    """Match only the old R13 fence and dock triangles. Retain bay markings,
    cabinets, signs, tactile paving, other furniture and their original UVs.
    """
    original = MeshBuilder()
    cycles.add_forecourt(original, r07=True)
    pos = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in original._verts]
    re, rn = bearing_right_en(RJ_BRG)
    oe, on = yard.xy(0., 0.)
    remove = Counter()
    for mat, faces in original._faces_by_mat.items():
        if mat == "road_marking_white":
            continue
        for tri in faces:
            e, n, _ = original._verts[tri[0][0]-1]
            r = (e-oe)*re + (n-on)*rn
            if 14.60 < r < 14.91 or 17.13 < r < 17.446:
                remove[(mat, *(pos[v-1] for v, _, _ in tri))] += 1
    result = MeshBuilder(_LIFE)
    for group in text.split("\nusemtl ")[1:]:
        result._faces_by_mat[group.partition("\n")[0]] = []
    _retain(result, text, remove)
    if any(remove.values()):
        raise ValueError("R24 expects the original A1 forecourt panels")
    return result


def _panels(life, hardware):
    """Continuous bent rods with welded lower chords and individual base plates."""
    rng = Random(240881)
    for start, end in _RUNS:
        n = round((end-start)/2.27)
        length = (end-start)/n
        for i in range(n+1):
            s = start+length*i
            p = _Part(hardware, yard.xy(s, _CURB), _GRADE, RJ_BRG)
            p.box(0., 0., -.004, .195, .232, .014, "r24_joints")
            p.box(0., 0., .010, .182, .219, .018, _ZINC)
            p.shell(_WHITE, [(.028, 0., 0., .069, .070), (.041, 0., 0., .065, .067),
                             (.087, 0., 0., .045, .045)], 8, .35)
            p.box(0., 0., .087, .077, .077, .018, _BRUSH)
            p.box(0., 0., .105, .066, .066, .956, _WHITE)
            p.box(0., 0., 1.061, .084, .084, .037, _EDGE)
            p.box(0., 0., 1.098, .076, .076, .009, _WHITE)
            p.box(0., .034, .877, .051, .005, .085, _EDGE)
            for dx in (-.065, .065):
                for dy in (-.081, .081):
                    p.link(_BRUSH, (dx, dy, .028), (dx, dy, .042), .012, n=6)
            if i == n:
                continue
            y = _CURB
            mid = s+length*.5
            yard.box(life, mid, y, .298, length-.066, .043, .056, _WHITE, bottom=True)
            yard.box(life, mid, y+.013, .997, length-.066, .018, .021, _WHITE, bottom=True)
            for sign in (-1, 1):
                x = mid+sign*(length*.5-.070)
                yard.box(hardware, x, y, .291, .074, .051, .071, _WHITE)
                yard.box(hardware, x, y-.027, .319, .014, .007, .014, _ZINC)
            count = round((length-.09)/.246)
            step = (length-.09)/count
            radius = step*.365
            top = rng.uniform(1.042, 1.048)
            for k in range(count):
                x = .045+step*(k+.5)
                rail = [(x-radius, 0., .182)]
                for j in range(11):
                    a = j*pi/10
                    rail.append((x-radius*cos(a), 0., top+radius*sin(a)))
                rail.append((x+radius, 0., .182))
                # The tube helper takes mesh coordinates. Convert the bent
                # centreline, including the panel's EN origin, before sweeping.
                cycles._pipe(p, _WHITE, [p.p(*v) for v in rail], .0106, 8)


def _dock(mb, s, r, brg, index):
    """One free-standing unit, aligned with the front wheel rather than the road."""
    p = _Part(mb, yard.xy(s, r), _GRADE, brg)
    cx, cy = .544, -.265
    blue = _SKY if index % 7 in (1, 2) else _BLUE
    # Recessed wheel channel. The bottom of the tyre sits on the pavement.
    for side in (-1, 1):
        y = side*.048
        p.box(.515, y, -.004, .443, .029, .018, _ZINC)
        p.box(.536, y, .014, .367, .016, .036, _BRUSH)
        p.box(.536, y, .050, .331, .016, .006, _SEAL)
    p.box(cx, -.104, -.002, .171, .115, .018, _ZINC)
    p.box(cx, cy, -.004, .312, .247, .027, _SEAL)
    p.box(cx, cy, .023, .282, .228, .019, _ZINC)
    for side in (-1, 1):
        for dy in (-.088, .088):
            x, y = cx+side*.123, cy+dy
            p.link(_BRUSH, (x, y, .042), (x, y, .055), .010, n=6)
    # Rolled shell with aluminium wrap, protective shoe and a gasketed lid.
    p.shell(blue, [(.042, cx, cy, .115, .097), (.105, cx, cy, .113, .094),
                   (.801, cx, cy, .104, .088), (.85, cx, cy, .101, .086)], 12, .30)
    for sign in (-1, 1):
        p.box(cx, cy+sign*.09, .085, .025, .018, .769, _EDGE)
        p.box(cx+sign*.078, cy, .079, .016, .195, .777, _BRUSH)
    p.box(cx, cy, .042, .236, .202, .039, _BRUSH)
    p.box(cx, cy, .850, .212, .179, .011, _SEAL)
    p.shell(_EDGE, [(.861, cx, cy, .11, .094), (.884, cx, cy, .11, .094),
                    (.894, cx, cy, .101, .086)], 12, .26)
    # RFID pad, dark display bezel, status bar and opposite service hatch.
    p.box(cx, cy, .894, .132, .111, .005, _SEAL)
    p.box(cx, cy, .899, .095, .077, .003, _ZINC)
    p.box(cx+.105, cy, .668, .009, .114, .129, _WHITE)
    p.box(cx+.112, cy, .693, .005, .096, .087, _SEAL)
    p.box(cx+.115, cy, .710, .004, .061, .010, "r13_sea")
    p.box(cx-.108, cy, .195, .013, .131, .442, _SKY)
    p.box(cx-.115, cy, .601, .009, .072, .012, _SEAL)
    # Fork meets the axle cap. Avoid a bar clipping the wheel in occupied slots.
    p.box(cx, -.143, .239, .152, .077, .121, _SEAL)
    p.link(_BRUSH, (cx, -.108, .302), (cx, -.083, .302), .044, .034, n=10)
    p.link(_SEAL, (cx, -.085, .302), (cx, -.076, .302), .024, n=8)


def _gutter(mb):
    """Companion castings for the four existing R06 grates and granite joints."""
    for x in (106., 119., 132., 145.):
        # R06 central grate spans s+-0.415 and r=13.435..13.925.
        y = 13.68
        yard.box(mb, x-.837, y, .014, .828, .49, .012, _SOOT)
        for i in range(12):
            yard.box(mb, x-1.213+i*.069, y, .026, .029, .437, .011, _ZINC)
        yard.box(mb, x-.837, y, .037, .78, .022, .006, "metal_dark")
        for u in (-1.25, -.419, .415):
            yard.box(mb, x+u, y, .015, .031, .496, .026, _ZINC)
        for sign in (-1, 1):
            yard.box(mb, x-.418, y+sign*.232, .015, 1.699, .036, .027, _ZINC)
            yard.box(mb, x-.418, y+sign*.232, .042, 1.633, .011, .003, _BRUSH)
        for s in (x, x-.837):
            yard.box(mb, s, 13.996, .036, .618, .018, .081, _ZINC)
            yard.box(mb, s, 13.984, .044, .575, .009, .059, _SOOT)
            for i in (-1, 0, 1):
                yard.box(mb, s+i*.142, 13.978, .043, .019, .009, .064, _ZINC)
    for i in range(52):
        x = 104.04+.924*i
        yard.box(mb, x, 14.16, .177, .008, .319, .005, "r24_joints")
        yard.box(mb, x, 14., .014, .008, .005, .166, "r24_joints")


def _winter(style, cloth):
    """A padded foot muff and matching hand warmers on selected private scooters."""
    mb = MeshBuilder()
    p = _Part(mb, (0., 0.), 0., 90.)
    h = (.986, 1.018, .973)[style-2]
    # The cover drapes from the handlebar into the footwell, outside the
    # factory leg shield. Rounded sections pull in at each stitched band.
    profile = [(.245, .079, .184, .169), (.272, .076, .198, .188),
               (.381, .087, .189, .201), (.493, .093, .177, .205),
               (.601, .111, .163, .212), (.716, .134, .139, .209),
               (.813, .157, .118, .216), (h-.087, .214, .098, .231),
               (h-.018, .226, .078, .196), (h+.014, .243, .043, .143)]
    fold = []
    for i, (z, x, a, b) in enumerate(profile):
        fold.append((z, x, 0., a, b))
        if 1 < i < 7:
            fold.append((z+.012, x, 0., a-.005, b-.007))
            fold.append((z+.026, x, 0., a, b))
    p.shell(cloth, fold, 12, .54)
    for sign in (-1, 1):
        cycles._pipe(p, cycles.VINYL, [(x-.041, sign*(b-.003), z)
                                      for z, x, a, b in profile[1:-1]], .006)
        y = sign*.231
        p.shell(cloth, [(h-.051, .209, y, .088, .064),
                        (h-.014, .197, y, .128, .081),
                        (h+.043, .192, y, .133, .083),
                        (h+.081, .209, y, .108, .070),
                        (h+.093, .218, y, .075, .041)], 10, .63)
        p.oval(cycles.VINYL, .069, y, h+.009, .023, .067, .048, 8)
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def _front(bay):
    start, count, occupancy = _STATIONS[bay]
    rng = Random(24306+bay)
    paint = ("r13_chalk", "r13_ink", "r13_sea", "r13_azure", "r13_silver",
             "r13_azure", "r13_sea", "r13_taxi", "r13_silver")
    for i in range(count):
        # Pavement from the fence to the tactile strip is only 1.76 m wide.
        # Angled bays keep both tyres inside it, with r<16.43 at the back.
        s, r = start+i*.812, 15.552
        brg = RJ_BRG-67.+rng.uniform(-1.1, 1.1)
        yield s, r, brg, rng.randrange(2), rng.choice(paint), occupancy[i] == "1"


def _back(row, bay):
    rng = Random(24672+10*row+bay)
    # Close clusters and gaps. Keep the walk parallel to Rongjing at r=21.65,
    # the resting commuter at (129.55,17.96) and the curb cuts unoccupied.
    ranges = (((107.94, 15), (122.48, 13), (136.99, 18)),
              ((109.84, 10), (121.19, 14), (137.07, 9)))
    start, count = ranges[row-1][bay]
    gaps = (((3,), (9,), (6, 15)), ((2,), (5,), (7,)))
    colors = ("r13_ink", "r13_garnet", "r13_pearl", "r13_indigo", "r13_moss",
              "r13_garnet", "r13_silver", "r13_ink", "r13_garnet", "r13_pearl")
    for i in range(count):
        if i in gaps[row-1][bay]:
            continue
        x = start+.775*i+rng.uniform(-.016, .016)
        y = (19.36 if row == 1 else 23.79)+rng.uniform(-.175, .175)
        if row == 1 and 125.5 < x < 126.9:
            y = min(y, 19.10)
        style = rng.choice((0, 1, 2, 2, 2, 3, 3, 4, 4, 4))
        facing = 90. if ((row == 2) != (rng.random() < .22)) else -90.
        brg = RJ_BRG+facing+rng.uniform(-6.3, 6.3)
        color = rng.choice(colors if style >= 2 else cycles.FLEET)
        cloth = rng.choice(("r24_quilt", "r24_plum", "r24_navy")) if (
            style >= 2 and rng.random() < .37) else None
        yield x, y, brg, style, color, cloth


def _rows(stands):
    templates = [cycles._vehicle(i) for i in range(5)]
    clothes = {}
    for mid, origin, _ in cycles._slots():
        row, bay = (int(v) for v in mid.split("_")[-2:])
        out = MeshBuilder(mid)
        if row == 0:
            for i, (s, r, az, style, color, occupied) in enumerate(_front(bay)):
                _dock(stands, s, r, az, i+bay*3)
                if occupied:
                    cycles._place(out, templates[style], origin, s, r, az, color)
        else:
            for s, r, az, style, color, cloth in _back(row, bay):
                cycles._place(out, templates[style], origin, s, r, az, color)
                if cloth:
                    key = style, cloth
                    if key not in clothes:
                        clothes[key] = _winter(*key)
                    cycles._place(out, clothes[key], origin, s, r, az, color)
        yield out


def _register(scene, folder, specs, mesh):
    if len(mesh.materials_used) > 60 or set(mesh.materials_used)-scene["materials"].keys():
        raise ValueError(f"Invalid R24 material set for {mesh.name}")
    key = mesh.name
    path = f"meshes/{key}_r24.obj"
    mesh.export_obj(folder/path)
    if key == _STANDS:
        spec = dict(id=key, category="prop", source="generated")
        scene["custom_meshes"].append(spec)
        specs[key] = spec
        template = next(a for a in scene["props"] if a.get("mesh_id") == _LIFE)
        scene["props"].append(dict(template, id=key, mesh_id=key, tags=[key],
                                   material_overrides={}, cast_shadow=True))
    specs[key].update(obj_path=path, materials=mesh.materials_used)
    for field in ("r24_meshes", "r09_import_normals"):
        ids = scene.setdefault(field, [])
        if key not in ids:
            ids.append(key)


def finish_racks(scene, folder):
    """Replace only the R13 bicycle bay contents and the original parking fixtures."""
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _STANDS in specs:
        return
    root = Path(folder)
    life = _strip_old((root/specs[_LIFE]["obj_path"]).read_text(encoding="utf-8"))
    _materials(scene["materials"])
    stands = MeshBuilder(_STANDS)
    _panels(life, stands)
    _gutter(stands)
    _register(scene, root, specs, life)
    for row in _rows(stands):
        _register(scene, root, specs, row)
    _smooth(stands)
    share_smooth_vertices(stands)
    _register(scene, root, specs, stands)
    # Preserve the thin arch silhouettes even at the station-wide viewing distance.
    if not any(c["id"] == "Racks" for c in scene["cameras"]):
        scene["cameras"].append(dict(
            id="Racks", kind="detail", position_en_m=[*yard.xy(125., 8.05), 0.],
            height_above_surface_m=2.34, bearing_deg=114., pitch_deg=-2.,
            roll_deg=0., hfov_deg=79., focus_id="rongjing_station",
            description="R24 curb parking, P03a oblique"))
