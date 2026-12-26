"""R64 cycle-park boundary at the Rongjing East St station forecourt.

The street views establish the pale continuous arches, service ends and
small red-on-pale sign by the cabinets. Its wording and mounting, like the
weathering and dent positions, are scenic estimates. No photos are loaded.
"""
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r24_racks as racks
from . import a1_r51_cyclefence as rail
from .a1_r06_life import _Part
from .a1_r06_surfaces import _field, _normal
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r11_shelter import _text
from .a1_r13_mall import _retain
from .a1_r15_station import _texture
from .a1_r27_coach import _append
from .a1_r44_docks import _signatures
from .roads_streetscape import RJ_BRG

_SIGN = "r64_cycle_notice"
_WORDS = "非机动车停放处"
_DENTED = {4, 15, 28, 29, 52, 73, 75, 99, 105, 124, 133, 145, 153, 154}


def _coating(scene, root):
    """Original height-aligned rail charts. Dirt gathers along the upward
    lips, with wheel spray below the pedal line and a polished top radius.
    """
    rng = np.random.default_rng(641507)
    w, h = 2048, 1024
    z = rail.H*(1.-(np.arange(h, dtype="f")[:, None]+.5)/h)-.024
    def field(cols, rows):
        return _field(rng, w, h, cols, rows)
    def band(height, spread):
        return np.exp(-((z-height)/spread)**2)
    wash = field(23, 9)
    chalk = field(327, 96)
    run = field(481, 9)
    pock = field(762, 378)
    abrasion = field(48, 509)
    pinhole = rng.standard_normal((h, w), dtype="f")
    weld = band(.198, .014)+.82*band(.849, .009)
    foot = np.exp(-np.maximum(z, 0.)/.213)
    grit = np.clip(foot*(1.27+.25*chalk+.36*run)+.34*weld, 0., 1.)
    rim = band(1.113, .044)
    strike = .4+band(.516, .19)*.68+band(.79, .086)*.36
    score = np.clip((abrasion+.25*pock+.09*pinhole-1.91)*1.8, 0., 1.)*strike
    scale = np.clip((.63*chalk+.33*pock+.29*run+.26*pinhole+.49*weld
                     +.42*foot-1.78)*2.71, 0., 1.)
    exposed = np.maximum(scale, score)
    bloom = np.clip(.59*chalk+.38*run+.21*wash+.5*foot+.48*weld-1., 0., 1.)
    base = 197.+5.7*wash+2.9*chalk+1.9*pinhole+5.5*rim-49.*grit-12.*weld
    rgb = np.stack((base-3.-62.*exposed-19.*bloom,
                    base-5.*grit-76.*exposed-37.*bloom,
                    base+2.-15.*grit-81.*exposed-53.*bloom), axis=2)
    rough = 128.+8.*chalk+5.*pinhole+34.*grit+45.*exposed+23.*bloom-18.*rim
    normal = _normal(.031*pock+.028*pinhole-.44*exposed-.11*bloom, .42)
    textures = dict(texture_id=_texture(scene, root, "r64_fence_albedo", rgb, srgb=True),
                    normal_texture_id=_texture(scene, root, "r64_fence_n", normal),
                    roughness_texture_id=_texture(scene, root, "r64_fence_r",
                                                  np.repeat(rough[..., None], 3, axis=2)))
    mats = scene["materials"]
    for key, tint, metal in (
        (rail._ENAMEL, [1., 1., 1.], .032),
        (rail._REPAIR, [.824, .844, .834], .045),
        (rail._SHOE, [.591, .579, .542], .292),
    ):
        mats[key].update(**textures, texture_tint_linear=tint, metallic=metal,
                         specular=.331, roughness=.51)
    art = Image.new("RGB", (1024, 256), (219, 218, 207))
    pen = ImageDraw.Draw(art)
    pen.rounded_rectangle((12, 12, 1011, 243), 28, outline="#a45a52", width=6)
    for j, letter in enumerate(_WORDS):
        _text(pen, (512+(j-3)*129, 119), letter, 109, "#933633", "mm")
    for x in (43, 980):
        pen.ellipse((x-7, 121, x+7, 135), fill="#9d9488")
        pen.ellipse((x-5, 122, x+4, 131), fill="#ccc4b5")
    label = _texture(scene, root, _SIGN, np.asarray(art), srgb=True)
    mats[_SIGN] = dict(mats[rail._ENAMEL], texture_id=label, normal_texture_id=None,
                       roughness_texture_id=None, roughness=.486, metallic=.108)


def _hoop(p, x, radius, top, tube, offset, paint, pressure):
    """Taper out over the welded foot. A few paired legs have taken a small
    sideways knock below the tie bar. Both attachment centres stay put.
    """
    path = [(0., .191, 0.), (0., .202, 0.)]
    if pressure:
        path.extend([(0., .397, .32), (0., .51, 1.), (0., .593, .71), (0., .842, 0.)])
    path.extend((pi*j/12, top, 0.) for j in range(13))
    if pressure:
        path.extend([(pi, .842, 0.), (pi, .614, .23), (pi, .479, .47), (pi, .315, .12)])
    path.extend([(pi, .202, 0.), (pi, .191, 0.)])
    previous = None
    for a, z, push in path:
        row = []
        for j in range(9):
            t = tau*j/8.
            # Maintain a separate, non-reversing UV sheet across the roll.
            bore = tube+(.0036 if z < .20 else 0.)
            u = bore*(1.+.081*push)*sin(t)
            v = -bore*(1.-.113*push)*cos(t)
            side = radius-u
            point = p.p(x-side*cos(a)+pressure*push, v+.48*pressure*push,
                        z+side*sin(a))
            sheet = radius-tube*(t-pi)
            uv = ((offset-sheet*cos(a))/rail._W, (z+.024+sheet*sin(a))/rail.H)
            row.append((point, uv))
        if previous:
            for j in range(8):
                ring = previous[j], previous[j+1], row[j+1], row[j]
                p.mb.add_quad(*(q[0] for q in ring), paint, uvs=tuple(q[1] for q in ring))
        previous = row


def _chord(p, length, y, z, width, height, bevel, mat):
    """Soft rolled edges on the original hollow box sections."""
    w, h, k = width*.5, height*.5, bevel
    ring = ((w, h-k), (w-k, h), (-w+k, h), (-w, h-k),
            (-w, -h+k), (-w+k, -h), (w-k, -h), (w, -h+k))
    p.mb.add_loft([[p.p(x, y+u, z+v) for u, v in ring]
                   for x in (.033, length-.033)], mat, cap_start=True, cap_end=True)


def _end(p, d):
    # The inner service retainer and pivot are already present on R51.
    # A blind end plate covers the opening on the unused outer post face.
    for z, width in ((.168, .064), (.844, .051)):
        p.box(d*.039, 0., z-.035, .007, width, .069, rail._SHOE)
        p.box(d*.043, 0., z-.031, .005, width-.007, .061, rail._REPAIR)
        p.link(rail._BOLT, (d*.044, 0., z), (d*.05, 0., z), .008, n=6)
    # Weatherstrip below the removable head and plug on the terminal.
    p.link(rail._SHOE, (0., .036, .994), (0., .04, .994), .013, n=10)
    p.link(rail._BOLT, (0., .04, .994), (0., .043, .994), .0085, n=6)


def _notice(p):
    # Two saddle brackets bear against the parking face of the post.
    # Neither a separate foundation nor a new foot in the access path.
    for z in (.565, .952):
        p.box(0., -.048, z-.029, .068, .029, .058, rail._SHOE)
        p.box(0., -.068, z-.021, .059, .053, .042, rail._BOLT)
        for d in (-1, 1):
            p.link(rail._BOLT, (d*.021, .034, z), (d*.021, .043, z), .007, n=6)
    p.link(rail._SHOE, (0., -.067, .478), (0., -.067, 2.045), .021, n=12)
    p.link(rail._BOLT, (0., -.067, .471), (0., -.067, .494), .024, n=12)
    p.box(0., -.041, 1.88, .128, .025, .146, rail._SHOE)
    # Roll the corners into the printed face itself. There is no hidden
    # front sheet competing with the label at the opposite kerb.
    def outline(y, radius):
        points = []
        for j, (x, z) in enumerate(((.553, .115), (-.553, .115),
                                    (-.553, -.115), (.553, -.115))):
            for k in range(5):
                t = (j+k/4)*pi/2
                points.append((-x-radius*cos(t), y, 1.955+z+radius*sin(t)))
        return points
    rings = [outline(y, r) for y, r in ((-.038, .026), (-.034, .03),
                                         (-.015, .03), (-.011, .026))]
    p.mb.add_loft([[p.p(*v) for v in r] for r in rings], rail._SHOE, cap_start=True)
    face = rings[-1]
    def uv(point):
        return .5-point[0]/1.158, .5+(point[2]-1.955)/.282
    for a, b in zip(face, face[1:]+face[:1]):
        p.mb.add_triangle(p.p(0., -.011, 1.955), p.p(*a), p.p(*b), _SIGN,
                          uvs=((.5, .5), uv(a), uv(b)))


def _build():
    cast, tubes, chords = MeshBuilder(), MeshBuilder(), MeshBuilder()
    original = MeshBuilder()
    tops, sizes, bends = Random(240881), Random(51041), Random(64210)
    panel = count = 0
    for run, (start, end) in enumerate(racks._RUNS):
        n = round((end-start)/2.27)
        span = (end-start)/n
        for j in range(n+1):
            s = start+j*span
            def part(m):
                return _Part(m, racks.yard.xy(s, racks._CURB), racks._GRADE, RJ_BRG)
            if j in (0, n):
                _end(part(cast), -1 if j == 0 else 1)
            if run == 2 and j == n-2:
                _notice(part(cast))
                notice_s = s
            if j == n:
                continue
            panel += 1
            paint = rail._REPAIR if panel in (4, 10, 15, 18) else rail._ENAMEL
            _chord(part(chords), span, 0., .166, .043, .056, .0036, paint)
            _chord(part(chords), span, -.013, .8475, .018, .021, .0025, paint)
            top = tops.uniform(1.042, 1.048)
            thick = sizes.uniform(.0126, .0136)
            units = round((span-.09)/.246)
            pitch = (span-.09)/units
            for k in range(units):
                offset = sizes.uniform(.16, 2.28)
                x = .045+pitch*(k+.5)
                rail._hoop(part(original), x, pitch*.365, top, thick, offset, paint)
                count += 1
                dent = 0.
                if count in _DENTED:
                    dent = bends.choice((-1., 1.))*bends.uniform(.011, .022)
                _hoop(part(tubes), x, pitch*.365, top+bends.uniform(-.002, .002),
                      thick*.871, offset, paint, dent)
    for m in (cast, chords, tubes):
        if m is not tubes:
            rail._map_paint(m)
        _smooth(m)
        share_smooth_vertices(m)
    _append(cast, tubes)
    old_chords = MeshBuilder()
    racks._panels(old_chords, MeshBuilder())
    old_chords._faces_by_mat[rail._ENAMEL] = old_chords._faces_by_mat.pop(racks._WHITE)
    return ((racks._STANDS, original, cast), (racks._LIFE, old_chords, chords)), dict(
        panels=panel, hoops=count, local_bends=len(_DENTED), terminal_posts=6,
        notice_s_m=round(notice_s, 3), estimated_wording=_WORDS, measured=False)


def finish_cyclehardware(scene, folder):
    """Retain the original posts, service plates, fixings, return pedestals
    and all unrelated geometry, including the bay markings and cabinets.
    """
    if scene.get("r64_cyclehardware") or not scene.get("r51_cyclefence"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if any(c["id"] == "BikeRail" for c in scene["cameras"]):
        raise ValueError("Duplicate BikeRail camera")
    parts, record = _build()
    _coating(scene, root)
    delta = 0
    for mid, prior, replacement in parts:
        spec = specs[mid]
        drop = _signatures(prior)
        mb = MeshBuilder(mid)
        _retain(mb, (root/spec["obj_path"]).read_text("utf8"), drop)
        if any(drop.values()):
            raise ValueError("Unrecognised R51 cycle boundary on "+mid)
        _append(mb, replacement)
        slots = list(dict.fromkeys(spec["materials"]+mb.materials_used))
        mb._faces_by_mat = {key: mb._faces_by_mat[key] for key in slots}
        if len(slots) > 60 or any(not mb._faces_by_mat[key] or
                scene["materials"][key]["translucent_glass"] for key in slots):
            raise ValueError("Invalid cycle park material split")
        path = f"meshes/{mid}_r64_boundary.obj"
        mb.export_obj(root/path)
        spec.update(obj_path=path, materials=slots)
        scene.setdefault("r64_meshes", []).append(mid)
        delta += replacement.triangle_count-prior.triangle_count
    scene["r64_cyclehardware"] = dict(record, triangle_delta=delta)
    ref = next(c for c in scene["cameras"] if c["id"] == "RailMouth")
    scene["cameras"].append(dict(ref, id="BikeRail", focus_id=racks._STANDS,
        position_en_m=[*racks.yard.xy(150.29, 11.693), 0.], height_above_surface_m=1.524,
        bearing_deg=194.8, pitch_deg=-6., hfov_deg=69.,
        description="Bent rail ends, cycle bay notice and enamel below the station cabinets"))
