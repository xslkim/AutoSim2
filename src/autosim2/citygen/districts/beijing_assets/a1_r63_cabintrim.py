"""Occupant-safe trim for the seven moving R55 passenger car variants.

All dimensions are in the existing car frame (+X forward, +Y driver side).
Only exact matches of the old cushion, guide and dash surfaces are removed.
The steering rim, gestures, glazing and exterior keep their original charts.
"""
from collections import Counter
from math import atan2, cos, degrees, exp, pi, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r22_traffic as fleet
from . import a1_r55_drivers as occupants
from . import a1_r57_cabtrim as old
from .a1_r06_life import _Part
from .a1_r13_mall import _retain
from .a1_r15_station import _texture
from .a1_r20_delivery import _band
from .a1_r27_coach import _append


def _source(car, i):
    """Match the individual R55/57 front and rear rest components, leaving
    the R47 shelf, reveals and belts in place.
    """
    cuts = Counter()

    def collect(mb, lift=0.):
        limit = occupants._POSES[i][1]-.136
        for key, faces in mb._faces_by_mat.items():
            for face in faces:
                points = [mb._verts[v-1] for v, _, _ in face]
                if lift and key == f"r55_seat_{i}" and min(p[2] for p in points) >= limit:
                    continue  # R55 pads were already replaced by R57.
                cuts[(key, *(f"v {x*100:.3f} {y*100:.3f} {(z+lift)*100:.3f}"
                              for x, y, z in points))] += 1

    h = car.h
    b = _Part(MeshBuilder(), (0., 0.), 0., 90.)
    for d in (1, -1):
        occupants._seat(b, i, d)
    collect(b.mb, h)
    b = _Part(MeshBuilder(), (0., 0.), 0., 90.)
    z = h-(.002 if car.suv else .042)-.065
    for d in (-1, 1):
        old._headrest(b, car, i, d)
        b.shell(f"r55_seat_{i}", [(z+.318+t, -.91-.18*t, d*.387, rx, ry) for t, rx, ry in (
            (-.086,.038,.078),(-.081,.052,.102),(-.067,.063,.12),
            (-.036,.067,.127),(.026,.065,.128),(.057,.06,.12),
            (.076,.051,.104),(.084,.037,.07))], 20, .68)
        x, y = -.841, d*.387
        b.shell(fleet.SEAT, [(z-.16, x+.059, y, .113, .233),
                             (z+.078, x, y, .103, .238),
                             (z+.176, x-.04, y, .093, .219),
                             (z+.235, x-.056, y, .064, .16)], 12)
        b.oval(old.TRIM, x+.052, y, z+.023, .07, .177, .186, 10)
        for k in (-1, 1):
            b.link(fleet.SEAT, (x+.1, y+k*.174, z-.077), (x+.022, y+k*.174, z+.152),
                   .049, .036, 8)
            b.link(fleet.SATIN, (-.841-.059, d*.387+k*.069, z+.22),
                   (-.841-.077, d*.387+k*.069, z+.289), .007)
        b.link(fleet.SATIN, (-.91, d*.063, h+.085), (-.929, d*.063, h+.147), .007)
    b.shell(fleet.SEAT, [(h-.278, -.823, 0., .09, .23),
                         (h+.026, -.878, 0., .086, .215),
                         (h+.096, -.901, 0., .071, .179)], 12, .39)
    b.shell(fleet.SEAT, [(h+.126, -.933, 0., .043, .099),
                         (h+.158, -.937, 0., .064, .118),
                         (h+.235, -.941, 0., .057, .115),
                         (h+.253, -.935, 0., .037, .097)], 12, .49)
    # Rectangular upper dash, detached display, binnacle and old vents.
    b.box(.826, 0., h-.138, .487, 1.456, .217, fleet.BLACK)
    b.oval(fleet.PIANO, .741, .385, h+.074, .183, .218, .089, 12)
    b.box(.67, 0., h+.079, .036, .283, .128, fleet.SEAT)
    b.box(.649, 0., h+.088, .009, .26, .11, fleet.LENS)
    b.box(.847, 0., h+.076, .264, 1.406, .01, old._FELT)
    for d in (-1, 1):
        b.box(.804, d*.389, h+.086, .05, .414, .006, old._REVEAL)
        for j in range(4):
            b.box(.787+j*.011, d*.389, h+.092, .006, .397, .004, fleet.BLACK)
    collect(b.mb)
    return cuts


def _leather(scene, root):
    """One full circumference in U. The central panel has a fine punched
    grain, the side bolsters retain their smooth, rolled finish. Offset
    stitch rails follow the shaped cushions without a screen-space decal.
    """
    rng = np.random.default_rng(630215)
    v, u = np.mgrid[:1024, :1024].astype("f")
    u += .5
    v += .5
    # Periodic cross-grain with small plateaus between the pores.
    grain = rng.normal(0., 1., u.shape).astype("f")
    for d in (0, 1):
        grain += .47*(np.roll(grain, 1, d)+np.roll(grain, -1, d))
    grain = np.tanh(grain*.64)
    fold = abs((u % 512.)-256.)
    gap = fold-128.
    inset = np.clip(.5-.106*gap, 0., 1.)
    depression = np.exp(-(gap/3.2)**2)
    stitch = np.exp(-((gap-5.)/.98)**2)*np.clip(3.4-abs((v % 7.)-3.5), 0., 1.)
    x = (u+2.5*(np.floor(v/5.) % 2.)) % 5.-2.5
    holes = np.exp(-1.43*(x*x+(v % 5.-2.5)**2))*inset*(u < 512.)
    holes *= np.clip((257.-abs(v-512.))/15., 0., 1.)
    value = 178.+31.*inset-34.*(fold/256.)**3+grain*8.8
    value -= 74.*depression+96.*holes
    value += 20.*np.exp(-((gap+7.)/4.)**2)+114.*stitch
    height = grain*.089-.57*depression-.41*holes+.42*stitch
    nx = .5*(np.roll(height, 1, 1)-np.roll(height, -1, 1))
    ny = .5*(np.roll(height, 1, 0)-np.roll(height, -1, 0))
    normals = np.stack((nx, ny, np.sqrt(1.-nx*nx-ny*ny)), axis=-1)
    gloss = 124.+grain*12.+inset*16.+25.*depression+37.*holes
    def rgb(image):
        return np.repeat(image[..., None], 3, axis=2)
    albedo = _texture(scene, root, "r63_hide", rgb(value), srgb=True)
    nrm = _texture(scene, root, "r63_hide_n", 127.5*(1.+normals))
    rough = _texture(scene, root, "r63_hide_r", rgb(gloss))
    for i, tint in enumerate(((.168, .171, .176), (.217, .114, .067),
                              (.247, .194, .119), (.156, .174, .201),
                              (.132, .147, .159), (.214, .139, .082), (.161, .156, .144))):
        scene["materials"][f"r55_seat_{i}"].update(texture_id=albedo,
            normal_texture_id=nrm, roughness_texture_id=rough, texture_tint_linear=list(tint),
            roughness=.512, specular=.366)


def _upholster(mb, rings, material, restraint=False):
    n = len(rings[0])
    base = rings[0][0][2]
    offset = .017 if restraint else .231
    for lo, hi in zip(rings, rings[1:]):
        v, w = [offset+(r[0][2]-base) for r in (lo, hi)]
        for j in range(n):
            k = (j+1) % n
            a, b = j/n, (j+1)/n
            mb.add_quad(lo[j], lo[k], hi[k], hi[j], material,
                        uvs=((a, v), (b, v), (b, w), (a, w)))
    for row, reverse in ((rings[0], True), (rings[-1], False)):
        centre = tuple(sum(p[k] for p in row)/n for k in range(3))
        def chart(p):
            return (.75+.64*(p[0]-centre[0]), .5+.96*(p[1]-centre[1]))
        for p, q in zip(row, row[1:]+row[:1]):
            mb.add_triangle(centre, p, q, material, (chart(centre), chart(p), chart(q)),
                            flip=reverse)


def _pow(x, power):
    return abs(x)**power*(-1. if x < 0. else 1.)


def _head(b, material, x, y, e, mount, scale=1.):
    """Taper towards the neck, round off the ears and roll over the crown.
    Both ferrules are seated inside the upper edge of the back cushion.
    """
    rings = []
    n = 24 if scale == 1. else 16
    for dz, dx, depth, width in (
        (-.103, .011, .033, .076), (-.096, .008, .054, .103),
        (-.081, .005, .064, .122), (-.054, .004, .068, .135),
        (-.012, .003, .073, .143), (.027, -.003, .076, .141),
        (.054, -.008, .069, .132), (.076, -.011, .059, .116),
        (.089, -.013, .046, .094), (.095, -.014, .024, .066)
    ):
        row = []
        for j in range(n):
            t = tau*j/n-pi/2
            a, c = _pow(cos(t), .691), _pow(sin(t), .691)
            channel = .003 if j % (n//4) == n//8 else 0.
            cx = dx+a*(depth-channel)+.011*max(0., a)*c*c
            row.append((x+scale*cx, y+scale*c*(width-channel), e+dz*scale))
        rings.append(row)
    _upholster(b.mb, rings, material, restraint=True)
    for side in (-1, 1):
        v = y+side*.068*scale
        u = x+.009*scale
        z = e-.103*scale
        b.shell(old._REVEAL, [(mount+t, u, v, rx, ry) for t, rx, ry in (
            (-.016, .02, .022), (.003, .021, .024), (.008, .018, .021),
            (.011, .014, .016))], 10, .75)
        b.link(fleet.SATIN, (u, v, mount+.009), (u, v, z+.018), .0077, n=10)
        b.link(fleet.PIANO, (u, v, z-.008), (u, v, z+.005), .011, .015, 8)


def _front(b, car, i, d, material):
    """A concave lumbar pad, rolled shoulder and integrated side bolsters.
    The driver's inner panel follows the back of the winter coat.
    """
    x, e = occupants._POSES[i][:2]
    e += car.h-(.016 if d < 0 else 0.)
    y = occupants._Y*d
    driver = d > 0
    x += 0. if driver else .036
    rings = []
    for dz, front, rx, width, wing in (
        (-.671, -.081, .087, .193, .022), (-.589, -.098, .083, .221, .058),
        (-.491, -.122, .077, .233, .073), (-.416, -.128, .069, .232, .071),
        (-.363, -.133, .066, .229, .054), (-.305, -.139, .063, .225, .043),
        (-.239, -.141, .063, .219, .034), (-.197, -.135, .064, .203, .029),
        (-.171, -.134, .061, .184, .019), (-.155, -.141, .055, .156, .009),
        (-.145, -.152, .046, .131, .004), (-.14, -.165, .034, .102, 0.)
    ):
        row = []
        for j in range(32):
            t = tau*j/32-pi/2
            a, c = _pow(cos(t), .57), _pow(sin(t), .71)
            cx = front+rx*(a-1.)
            if a > 0.:
                rise = wing*(.65 if driver else 1.)
                cx += rise*exp(-((abs(c)-.92)/.136)**2)
                if j in (4, 12):
                    cx -= .005
            if j in (20, 28):
                cx += .003
            row.append((x+cx, y+width*c, e+dz))
        rings.append(row)
    _upholster(b.mb, rings, material)
    # Back pockets end below shoulder height and follow the same seat rake.
    pocket = []
    for ring, gap in zip(rings[1:6], (0., .005, .008, .011, .016)):
        strip = []
        for j in range(20, 29):
            u, v, z = ring[j]
            strip.append((u+.001-gap*(1.-((j-24)/4.)**4), v, z))
        pocket.append(strip)
    b.mb.add_loft(pocket, fleet.SEAT, closed_v=False)
    _band(b, old._REVEAL, pocket[-1], .0035)
    # The compression depth under the driver differs from the unused seat.
    low = e-(.599*occupants._POSES[i][2]+.003 if driver else .582)
    b.shell(fleet.SEAT, [(low+t, x+.068, y, rx, ry) for t, rx, ry in (
        (-.104, .187, .197), (-.067, .221, .224),
        (-.023, .212, .22), (0., .19, .212))], 16, .48)
    _head(b, material, x-.199, y, e, e-.141)


def _bench(b, material, y, top):
    # The split rear bench uses the same hide and a lower, broad shoulder.
    start = top-.412
    rings = []
    for dz, cx, rx, width in (
        (0., -.789, .102, 1.), (.106, -.814, .097, 1.),
        (.235, -.846, .085, .994), (.313, -.867, .079, .964),
        (.369, -.886, .073, .935), (.395, -.897, .062, .848),
        (.407, -.901, .05, .718), (.412, -.904, .036, .562)
    ):
        row = []
        for j in range(16):
            t = tau*j/16-pi/2
            a, c = _pow(cos(t), .59), _pow(sin(t), .54)
            if j in (2, 6):
                a -= .07
            row.append((cx+rx*a, y+c*width*(.217 if y else .168), start+dz))
        rings.append(row)
    _upholster(b.mb, rings, material)


def _seats(b, car, i):
    material = f"r55_seat_{i}"
    for d in (-1, 1):
        _front(b, car, i, d, material)
        mount = car.h+(.168 if car.suv else .128)
        _bench(b, material, d*.387, mount)
        _head(b, material, -.912, d*.387, mount+.118, mount, .846)
    _bench(b, material, 0., car.h+.096)
    b.shell(old.TRIM, [(car.h+z, u, 0., rx, ry) for z, u, rx, ry in
                         ((-.265, -.874, .058, .579), (.013, -.923, .044, .57),
                          (.076, -.947, .038, .522))], 16, .39)
    _head(b, material, -.92, 0., car.h+.197, car.h+.096, .738)



def _door(b, car, d):
    # The upper belt stays below the R57 finish at the foot of the glass.
    # Armrest and recessed lever stop clear of the driver's elbow.
    h = car.h
    rings, line = [], []
    for x, rise, scale in ((-.193, -.018, .78), (-.162, -.009, .94),
                           (.032, -.003, 1.), (.278, -.014, 1.),
                           (.431, -.017, 1.), (.532, -.012, 1.), (.635, -.019, .91)):
        ring = [(x, d*(.726+u*scale), h+rise+z) for u, z in (
            (.014, -.004), (.023, -.015), (.022, -.118), (-.005, -.15),
            (-.018, -.135), (-.024, -.074), (-.033, -.039), (-.032, -.02),
            (-.025, -.011), (-.014, -.005))]
        rings.append(ring[::-1] if d > 0 else ring)
        line.append((x, d*(.726-.032*scale), h+rise-.033))
    b.mb.add_loft(rings, old._REVEAL, cap_start=True, cap_end=True)
    _band(b, fleet.SATIN, line, .0033)
    b.shell(fleet.SEAT, [(h+z, .157, d*.708, length, depth) for z, length, depth in (
        (-.204, .216, .026), (-.169, .236, .033), (-.151, .23, .034),
        (-.141, .223, .029))], 16, .48)
    b.box(.367, d*.698, h-.122, .174, .017, .044, fleet.PIANO)
    _band(b, fleet.SATIN, [(.307, d*.691, h-.103), (.318, d*.682, h-.097),
                          (.381, d*.681, h-.095), (.421, d*.691, h-.096)], .006)


def _display(b, h):
    # Tilted housing with a broad powder-coated back, rolled front and
    # narrow clear cover. No emissive signage inside the passenger cell.
    def perimeter(dx, inset):
        ring = []
        for j, (y, z) in enumerate(((.126, .056), (-.126, .056),
                                    (-.126, -.056), (.126, -.056))):
            for k in range(4):
                t = pi/2*(j+k/3)
                u = y+(.013-inset)*cos(t)
                v = z+(.013-inset)*sin(t)
                ring.append((.654+v*.195+dx, u, h+.129+v))
        return ring
    rings = [perimeter(dx, g) for dx, g in (
        (0., .003), (.004, 0.), (.014, 0.), (.021, .003), (.026, .009))]
    b.mb.add_loft(rings, fleet.PIANO, cap_start=True, cap_end=True)
    b.mb.add_loft([perimeter(-.002, .008), perimeter(.002, .007)], fleet.LENS,
                  cap_start=True)
    for y in (-.094, .094):
        b.box(.674, y, h+.046, .048, .039, .042, old._REVEAL)


def _dash(b, car):
    h = car.h
    # Preserve the central steering column at x=.64-.66, while the padded
    # upper return rolls away from the arc of the wheel.
    rings, lip = [], []
    for y in (-.723, -.697, -.573, -.451, -.29, -.151, 0., .151, .29, .451, .573, .697, .723):
        bow = (y/.723)**4
        x = .618-.031*bow
        z = h-.015*bow
        rings.append([(u, y, z+v) for u, v in (
            (x+.008, .066), (x+.024, .076), (.723, .084), (.825, .081),
            (.915, .065), (.966, .042), (.982, .02), (.983, -.143),
            (x+.035, -.146), (x+.003, -.099), (x-.003, -.024), (x, .052))])
        lip.append((x-.001, y, z+.045))
    b.mb.add_loft(rings, old._REVEAL, cap_start=True, cap_end=True)
    _band(b, fleet.SEAT, lip, .006)
    # Rolled cowl over the speedometer, set into the driver's pad.
    b.shell(old._FELT, [(h+dz, cx, occupants._Y, length, width)
        for dz, cx, length, width in ((.048, .739, .133, .205),
            (.082, .741, .135, .201), (.128, .738, .11, .164),
            (.15, .727, .079, .117), (.159, .721, .04, .061))], 20, .75)
    b.box(.607, occupants._Y, h-.016, .022, .318, .102, fleet.PIANO)
    _display(b, h)
    for d in (-1, 1):
        # Outboard demister slots follow the fall of the dash. A narrow
        # satin edging terminates each air register at the door return.
        x, y = .846, d*.363
        b.box(x, y, h+.071, .047, .332, .008, fleet.BLACK)
        for j in (-1, 0, 1):
            b.box(x+.012*j, y, h+.078, .004, .313, .005, old._REVEAL)
        for centre, width, rear in ((d*.069, .121, .61), (d*.634, .109, .585)):
            b.box(rear, centre, h-.03, .018, width, .052, fleet.BLACK)
            for j in range(3):
                b.box(rear-.009, centre, h-.021+.015*j, .011, width-.012, .004, fleet.SEAT)
            b.box(rear-.008, centre, h+.019, .011, width+.002, .004, fleet.SATIN)
        _door(b, car, d)


def _build(car, i):
    parts = MeshBuilder()
    b = _Part(parts, (0., 0.), 0., 90.)
    _seats(b, car, i)
    _dash(b, car)
    fleet._smooth(parts)
    fleet.share_smooth_vertices(parts)
    return parts


def _camera(scene):
    ref = next(c for c in scene["cameras"] if c["id"] == "SaloonSide")
    car = next(a for a in scene["props"] if a["id"] == ref["focus_id"])
    angle = radians(car["bearing_deg"])
    x, y = car["position_en_m"][:2]
    a = .786*sin(angle)+2.368*cos(angle)
    b = .786*cos(angle)-2.368*sin(angle)
    scene["cameras"].append(dict(ref, id="CabinTrim", position_en_m=[x+a, y+b, 0.],
        height_above_surface_m=1.32,
        bearing_deg=(car["bearing_deg"]+degrees(atan2(-2.368, .092-.786))) % 360.,
        pitch_deg=-3.37, hfov_deg=39.,
        description="Seat shoulders and restraint guides through the passenger-side window"))


def finish_cabintrim(scene, folder):
    """Edit the live body sources and retain all existing material bindings."""
    if scene.get("r63_cabintrim") or not scene.get("r61_saloons"):
        return
    if any(c["id"] == "CabinTrim" for c in scene["cameras"]):
        raise ValueError("Duplicate CabinTrim camera")
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    _leather(scene, root)
    changes = {}
    for i, mid in enumerate(occupants._MODELS):
        spec = specs[mid]
        shell = MeshBuilder(mid)
        car = fleet._Car(MeshBuilder(), i if i < 6 else 1)
        discard = _source(car, i)
        count = sum(discard.values())
        _retain(shell, (root/spec["obj_path"]).read_text("utf8"), discard)
        if any(discard.values()) or f"r55_seat_{i}" in shell.materials_used:
            raise ValueError("Unexpected R57 seat or dashboard on "+mid)
        trim = _build(car, i)
        points = np.asarray(trim._verts)
        if not ((abs(points[:, 1]) < .765).all() and points[:, 0].max() < 1. and
                points[:, 0].min() > -1.01 and points[:, 2].min() > .38):
            raise ValueError("Trim outside passenger cell on "+mid)
        _append(shell, trim)
        groups = shell._faces_by_mat
        if set(groups) != set(spec["materials"]):
            raise ValueError("Unexpected material slot change on "+mid)
        shell._faces_by_mat = {k: groups[k] for k in spec["materials"]}
        path = f"meshes/{mid}_r63_cabin.obj"
        shell.export_obj(root/path)
        spec.update(obj_path=path)
        if mid not in scene.setdefault("r63_meshes", []):
            scene["r63_meshes"].append(mid)
        changes[mid] = dict(removed=count, added=trim.triangle_count, headrests=5)
    scene["r63_cabintrim"] = changes
    _camera(scene)
