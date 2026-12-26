"""Rongjing A1 compact cleaner, parked on the plaza side of Hongda.

P02b shows the rounded white upper body, green skirts, dark sensor face
and a pale handle emerging above the roof. Preserve the original four-wheel
chassis. The optical details, paint scheme and position are scenic estimates.
No photograph or registration is used in the generated model.
"""
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r19_cleaner as base
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_cycles import _pipe
from .a1_r14_bodywork import _lerp
from .a1_r19_service import lacquer_normal
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_S, _R, _AZ = 156.16, 32.28, 317.
_PANE = "R44_CleanerLens"
_COAT = "r44_linen_enamel"
_GLASS = "r44_smoke_laminate"
_RIM = "r44_wheel_casting"
_EDGE = "r44_ash_gasket"
_BLACK, _DARK = base.BLACK, base.GRAPHITE


def _finishes(scene, root):
    """A two-tone wave, seed heads and road splash in the door UV chart."""
    m = scene["materials"]
    m[_GLASS] = dict(m["r08_auto_glass"], roughness=.078, specular=.71,
                     opacity=.432, base_color=[.154, .217, .205])
    m[_RIM] = dict(m[base.STEEL], base_color=[.262, .278, .286],
                   roughness=.338, metallic=.731)
    m[_EDGE] = dict(m[_DARK], base_color=[.236, .253, .243],
                    roughness=.557, metallic=.147)

    w, h = 1536, 768
    paint = Image.new("RGB", (w, h), (222, 231, 222))
    ink = ImageDraw.Draw(paint)

    def uv(x, z):
        return round((x+1.2)*w/2.4), round((1.34-z)*h/.87)

    def disk(x, z, r, tone):
        ink.ellipse([uv(x-r, z+r), uv(x+r, z-r)], fill=tone)

    dark, mid, lime, paper = (43, 123, 78), (94, 162, 116), (166, 195, 67), (233, 241, 227)
    for j, tone in enumerate((mid, dark)):
        pts = [uv(x, .507+(.209-j*.045)*np.exp(-((x+.125-j*.43)/.401)**2))
               for x in np.linspace(-.88, .856, 118)]
        ink.polygon([uv(-.88, .49), *pts, uv(.856, .49)], fill=tone)
    # Veins follow the centreline of each hand-shaped leaf.
    for x, z, length, tilt, tone in (
        (-.072, .716, .503, .476, mid), (-.088, .713, .263, 2.058, dark),
        (.021, .79, .311, 1.071, lime)
    ):
        def leaf(t, side):
            u = length*t
            v = length*(.139*side+.063)*sin(pi*t)**1.23
            return uv(x+u*cos(tilt)-v*sin(tilt), z+u*sin(tilt)+v*cos(tilt))
        ts = np.linspace(0., 1., 35)
        ink.polygon([leaf(t, 1) for t in ts]+[leaf(t, -1) for t in ts[::-1]], fill=tone)
        ink.line([leaf(t, 0) for t in ts[:-5]], fill=paper, width=4)
    for x, z, r, tone in ((-.514, .762, .069, dark), (-.411, .878, .035, mid),
                           (-.556, .949, .024, lime), (-.291, .952, .014, dark),
                           (.483, .932, .047, mid), (.394, 1.018, .027, lime)):
        disk(x, z, r, tone)
        if r > .03:
            disk(x, z, r*.728, paper)
    rng = np.random.default_rng(441601)

    def field(a, b):
        data = Image.fromarray(rng.normal(size=(b, a)).astype("f"))
        return np.asarray(data.resize((w, h), Image.Resampling.BICUBIC))

    x = (np.arange(w, dtype="f")[None, :]+.5)*2.4/w-1.2
    z = 1.34-(np.arange(h, dtype="f")[:, None]+.5)*.87/h
    fine = field(w, h)
    grit = np.maximum(fine-1.29, 0.)**2
    spray = np.exp(-np.maximum(z-.551, 0.)*14.2)
    joint = np.exp(-np.minimum(abs(x+.763), abs(x-.659))*109.)
    rain = np.maximum(0., field(298, 8)-.81)*np.exp(-abs(z-1.078)*6.)
    weather = np.clip(spray*(.52+.17*field(77, 36)+.093*fine+.21*grit)
                      +.35*joint+.079*rain, 0., 1.)
    rgb = (np.asarray(paint, dtype="f")+(1.31*fine+2.41*field(12, 7))[..., None]
           -weather[..., None]*np.array([54., 56., 51.], dtype="f"))
    rough = np.repeat((77.+102.*weather+3.7*fine)[..., None], 3, axis=2)
    normal = lacquer_normal(.012*fine+.108*weather-.19*joint)
    m[_COAT] = dict(m[base.WHITE])
    for slot, img, colour in (("texture_id", rgb, True), ("normal_texture_id", normal, False),
                              ("roughness_texture_id", rough, False)):
        key = _COAT + "_" + slot
        path = "textures/" + key + ".png"
        Image.fromarray(np.clip(img, 0, 255).astype("uint8")).save(root/path, compress_level=2)
        scene["textures"].append(dict(id=key, path=path, srgb=colour, source="generated"))
        m[_COAT][slot] = key


def _visor(p, lens):
    """One curved clear outer lens on a rubber bed, enclosing both optics."""
    def contour(z, setback, extra):
        x = _lerp(z, [(row[0], row[2]) for row in base.ROWS])
        radius = _lerp(z, [(row[0], row[4]) for row in base.ROWS])
        y = base._side(z)
        cx, cy = x-radius, y-radius
        # The black bulkhead and camera barrels stay visible through the centre.
        half = [(x+.012+extra+.052*(1.-(i/9)**4), cy*i/9, z) for i in range(10)]
        for j in range(1, 9):
            a = pi*j/16
            half.append((cx+(radius+.012+extra)*cos(a),
                         cy+(radius+.012+extra)*sin(a), z))
        half.append((cx-setback, y+.012+extra, z))
        return [(u, -v, w) for u, v, w in half[:0:-1]]+half

    sections = ((.716, .024), (.741, .056), (.822, .067), (.91, .078),
                (1.048, .064), (1.123, .039), (1.156, .017))
    rings = [contour(z, inset, .008) for z, inset in sections]
    lens.add_loft(rings, _GLASS, closed_v=False)
    # The dark perimeter returns stop at the original instrument face.
    for lo, hi in ((0, 9), (27, 36)):
        p.mb.add_loft([contour(z, inset, 0.)[lo:hi+1] for z, inset in sections],
                      _DARK, closed_v=False)
    for edge in (0, -1):
        _pipe(p, _BLACK, rings[edge], .011, 8)
        _pipe(p, _DARK, [ring[edge] for ring in rings], .013, 8)
    # A recessed stereo pair and narrow bands inside the transparent wrap.
    for d in (-1, 1):
        x = _lerp(.995, [(row[0], row[2]) for row in base.ROWS])
        for mat, a, b, r in ((_BLACK, .009, .031, .038),
                             (_RIM, .031, .039, .032), (base.GLAZE, .039, .046, .025)):
            p.link(mat, (x+a, d*.095, .995), (x+b, d*.095, .995), r, n=18)
        p.link(base.LAMP, (x+.034, d*.056, .92), (x+.034, d*.129, .92), .005, n=8)

def _hatches(p):
    """Radiused dust-bin hatch, recessed pulls, spring catches and louvres."""
    for d in (-1, 1):
        def door(x, z, extra=.004):
            return x, d*(base._side(z)+extra), z

        # The original moulding has vertical joints at x=-.763 and x=.659.
        for z, delta in ((.577, .031), (1.126, -.031)):
            pts = [door(-.763, z+delta), door(-.748, z+delta*.314), door(-.722, z),
                   door(.618, z), door(.647, z+delta*.314), door(.659, z+delta)]
            _pipe(p, _EDGE, pts, .004, 6)
        for x in (-.519, .403):
            p.link(_RIM, door(x-.062, .593), door(x+.062, .593), .013, n=10)
            for k in (-1, 1):
                p.link(base.STEEL, door(x+.041*k, .568), door(x+.041*k, .607), .012)
        for x in (-.685, .577):
            p.link(_RIM, door(x, .772), door(x, .893), .018, n=8)
            p.link(base.STEEL, door(x, .796, .021), door(x, .884, .021), .011, n=8)
            p.link(_BLACK, door(x, .873, .026), door(x, .873, .036), .007, n=8)
        # A curved, satin lip below the recessed pull.
        _pipe(p, base.STEEL, [door(-.152, 1.08, .019), door(-.122, 1.045, .026),
                               door(.121, 1.045, .026), door(.151, 1.08, .019)], .008, 7)
        for j in range(4):
            x = -.543+j*.161
            p.link(base.STEEL, door(x, 1.122), door(x, 1.122, .011), .006, n=8)
        # Over-centre green wing rubber, rear blind reflector and skid trim.
        p.link(_DARK, (-.304, .507*d, .258), (.294, .507*d, .258), .014, n=9)
        p.link(base.TAIL, (-.978, .473*d, .546), (-.875, .506*d, .546), .013, n=9)
        p.link(base.LAMP, (.83, .508*d, .558), (.905, .508*d, .558), .012, n=9)
        for j in range(3):
            x = -.21+j*.21
            p.link(_RIM, (x, .516*d, .39), (x, .526*d, .39), .028, n=12)
            p.link(base.GREEN, (x, .525*d, .39), (x, .529*d, .39), .021, n=12)
    # A folding roof grip, dark rubber shadow in the existing white half-hoop.
    for x in (-.24, -.127):
        arc = [(x, .141*cos(pi*i/20), 1.257+.167*sin(pi*i/20)) for i in range(21)]
        _pipe(p, _DARK, arc, .013, 8)
    p.link(_RIM, (-.26, 0., 1.416), (-.116, 0., 1.416), .017, n=12)
    for y in (-.212, .212):
        p.link(base.STEEL, (-.285, y, 1.259), (-.285, y, 1.274), .015, n=8)
    for d in (-1, 1):
        # Rear pin hinges overlap the seam; the mesh intake is left clear.
        _pipe(p, _EDGE, [(-1.051, d*.229, .577), (-1.049, d*.23, .646),
                         (-1.041, d*.23, .735), (-1.021, d*.23, .91),
                         (-.991, d*.23, 1.048), (-.971, d*.218, 1.096)], .006, 6)
        for z, x in ((.643, -1.05), (.992, -1.004)):
            p.link(_RIM, (x, d*.197, z), (x, d*.242, z), .014, n=7)
    for j in range(3):
        y = (j-1)*.207
        p.link(_DARK, (-1.051, y, .372), (-1.063, y, .372), .046, n=14)
        p.link(base.STEEL, (-1.06, y, .372), (-1.069, y, .372), .033, n=14)


def _wheel_trim(p):
    """Stepped rim flanges, turbine spokes and exposed valve stems."""
    for d in (-1, 1):
        for axle in (-base.AXLE, base.AXLE):
            def pt(t, radius, offset):
                return (axle+radius*cos(t), d*(base.TRACK+offset),
                        base.RADIUS-radius*sin(t))

            for mat, shape in (
                (_RIM, ((.065, .159), (.069, .151), (.066, .146), (.052, .145))),
                (_EDGE, ((.067, .198), (.071, .201), (.07, .204))),
                (base.STEEL, ((.07, .055), (.077, .052), (.077, .049))),
            ):
                p.mb.add_loft([[pt(tau*j/40, r, a) for j in range(40)] for a, r in shape],
                              mat, flip=d<0)
            for j in range(6):
                t = tau*j/6
                # Slightly dished faces land on the original six cast spokes.
                p.link(_RIM, pt(t, .068, .066), pt(t+.258, .146, .066), .016, .012, 8)
                p.link(base.STEEL, pt(t, .033, .078), pt(t, .033, .087), .005, n=6)
            t = 1.04 if axle < 0. else 2.68
            p.link(_BLACK, pt(t, .147, .054), pt(t, .137, .074), .004, n=8)
            p.link(_EDGE, pt(0., 0., .073), pt(0., 0., .079), .021, n=14)


def _model():
    mesh, glass = MeshBuilder(base.MID), MeshBuilder(_PANE)
    p = _Part(mesh, (0., 0.), 0., 90.)
    base._shroud(p)
    base._running(p)
    base._pickup(p)
    base._equipment(p)
    _visor(p, glass)
    _hatches(p)
    _wheel_trim(p)
    mesh._faces_by_mat[_COAT] = mesh._faces_by_mat.pop(base.WHITE)
    for face in mesh._faces_by_mat[_COAT]:
        for v, t, _ in face:
            x, y, z = mesh._verts[v-1]
            mesh._uvs[t-1] = (.5+x/2.4, (z-.47)/.87)
    for part in (mesh, glass):
        _smooth(part)
        share_smooth_vertices(part)
    return mesh, glass


def finish_sweeper(scene, folder):
    """Replace the parked machine in place. The rider and cargo trike stay intact."""
    if scene.get("r44_sweeper"):
        return
    if any(c["id"] == "ServiceBay" for c in scene["cameras"]):
        raise ValueError("Duplicate A1 ServiceBay camera")
    root = Path(folder)
    actor, = [a for a in scene["props"] if a.get("mesh_id") == base.MID]
    spec, = [m for m in scene["custom_meshes"] if m["id"] == base.MID]
    for sub in ("meshes", "textures"):
        (root/sub).mkdir(exist_ok=True, parents=True)
    _finishes(scene, root)
    actor.update(position_en_m=[*_line_point(RJ_ORIGIN, RJ_BRG, _S, _R), base.Z],
                 bearing_deg=_AZ, material=_COAT)
    counts = {}
    for mesh in _model():
        if set(mesh.materials_used)-scene["materials"].keys() or len(mesh.materials_used)>60:
            raise ValueError("Invalid R44 cleaner material slots")
        path = f"meshes/{mesh.name}_r44.obj"
        mesh.export_obj(root/path)
        if mesh.name == base.MID:
            spec.update(obj_path=path, materials=mesh.materials_used)
        else:
            scene["custom_meshes"].append(dict(spec, id=_PANE, obj_path=path,
                                                materials=mesh.materials_used))
            scene["props"].append(dict(actor, id=_PANE, mesh_id=_PANE,
                                       cast_shadow=False, material=_GLASS))
        for group in ("r44_meshes", "r09_import_normals"):
            ids = scene.setdefault(group, [])
            if mesh.name not in ids:
                ids.append(mesh.name)
        counts[mesh.name] = mesh.triangle_count
    ref = next(c for c in scene["cameras"] if c["id"] == "HongdaName")
    eye = _line_point(RJ_ORIGIN, RJ_BRG, 165.85, 29.08)
    scene["cameras"].append(dict(ref, id="ServiceBay", position_en_m=[*eye, 0.],
        height_above_surface_m=2.39, bearing_deg=229.3, pitch_deg=-3.24, hfov_deg=89.,
        description="P02b cleaning machine, bin and yellow service van, estimated view"))
    scene["r44_sweeper"] = dict(triangles=counts, s=_S, r=_R, bearing_deg=_AZ)
