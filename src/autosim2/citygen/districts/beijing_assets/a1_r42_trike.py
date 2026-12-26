"""Anonymous local cargo tricycle in the S06 curb bay, facing up the street.

The envelope and wheelbase are estimates. The model, paint and wear are
procedural. Local metres with +X forward, +Y left, Z=0 at tyre contact.
"""
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_cycles import ALLOY, GRAPHITE, HONEY, LENS, RED, TIRE, VINYL, _hoop, _pipe
from .a1_r19_service import lacquer_normal
from .roads_streetscape import _line_point, RJ_ORIGIN, RJ_BRG

_BODY, _SCREEN = "R42_CargoTrike", "R42_TrikeShield"
_WHITE, _TRIM, _FRAME = "r42_cargo_enamel", "r42_rub_strip", "r42_ink_metal"
_S, _R, _Z = 22.8, 15.37, .16
_AZ = RJ_BRG - 4.4


def _paint(scene, folder):
    """Faint seepage under rivets and a salt spray band along the foot rail."""
    m = scene["materials"]
    m[_FRAME] = dict(m["r13_ink"], base_color=[.116, .147, .172], roughness=.265)
    m[_TRIM] = dict(m[GRAPHITE], base_color=[.247, .243, .223], roughness=.54)
    w, h = 768, 384
    rng = np.random.default_rng(42187)

    def grain(a, b):
        return np.asarray(Image.fromarray(rng.normal(size=(b, a)).astype("f")).resize(
            (w, h), Image.Resampling.BICUBIC))

    def store(suffix, rgb, srgb=False):
        key = _WHITE + suffix
        path = "textures/" + key + ".png"
        Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).save(folder / path)
        scene["textures"].append(dict(id=key, path=path, srgb=srgb, source="generated"))
        return key

    v = (np.arange(h)[:, None] + .5) / h
    grainy = grain(w, h)
    edge = np.exp(-15 * (1 - v)) + .73 * np.exp(-13 * v)
    dirt = np.clip(edge * (.73 + .14 * grain(88, 3) + .13 * grainy)
                   + .26 * np.exp(-9 * v) * np.maximum(grain(188, 7), 0)
                   + .18 * np.maximum(grain(80, 164) - 2.22, 0), 0, 1)
    chalk = (np.array([226, 222, 211]) + (2.8 * grain(12, 7) + 2 * grainy)[..., None]
             - dirt[..., None] * np.array([68, 73, 75]))
    rough = np.repeat((78 + 94 * dirt + 4 * grainy)[..., None], 3, axis=2)
    m[_WHITE] = dict(m["r13_pearl"], base_color=[1., 1., 1.], metallic=.15,
                     texture_id=store("_bc", chalk, True),
                     roughness_texture_id=store("_r", rough),
                     normal_texture_id=store("_n", lacquer_normal(.038 * grainy + .74 * dirt)))


def _wheels(p):
    """Twin drive drums and a suspended single steering wheel."""
    for x, y, h in ((-.844, -.435, .273), (-.844, .435, .273), (1.157, 0., .279)):
        def turn(mat, profile, n=32, arc=None):
            _hoop(p, x, h, [(r, y + d) for r, d in profile], mat, n, arc)

        def at(t, r, depth):
            return x + r * cos(t), y + depth, h + r * sin(t)

        # Continuous tread profile and shallow shoulder grooves.
        turn(TIRE, [(h-.073, -.047), (h-.038, -.057), (h-.012, -.047),
                    (h-.004, -.031), (h-.006, -.026), (h, -.017), (h, .017),
                    (h-.006, .026), (h-.004, .031), (h-.012, .047),
                    (h-.038, .057), (h-.073, .047)])
        turn(ALLOY, [(h-.069, -.046), (h-.069, .046), (h-.077, .046),
                     (h-.083, .032), (h-.083, -.032), (h-.077, -.046)])
        turn(GRAPHITE, [(h+.012, -.073), (h+.029, -.055), (h+.037, 0),
                        (h+.029, .055), (h+.012, .073), (h+.007, .069),
                        (h+.027, 0), (h+.007, -.069)],
             18, (.438, 2.64) if not y else (-.17, 3.47))
        p.link(GRAPHITE, at(0, 0, -.038), at(0, 0, .038), .076 if not y else .122, n=18)
        p.link(ALLOY, at(0, 0, -.051), at(0, 0, .051), .054, .05, 12)
        p.link(GRAPHITE, at(0, 0, -.101), at(0, 0, .101), .014, n=6)
        for j in range(8):
            a = j * pi / 4 + .31
            _pipe(p, ALLOY, [at(a-.12, .058 if not y else .116, 0),
                             at(a, h-.08, 0)], .013 if not y else .02, 7)
            if j % 2 == 0:
                for d in (-1, 1):
                    p.link(ALLOY, at(a, .063, .036*d), at(a, .063, .048*d), .008, n=6)
    p.link(GRAPHITE, (-.844, -.425, .273), (-.844, .425, .273), .049, n=10)
    p.oval(_FRAME, -.844, 0, .273, .153, .148, .123, 12)


def _base(p):
    # Rear cradle, motor, paired spring leaves, seat locker and footwell.
    p.box(-.663, 0, .587, 1.667, 1.056, .088, _FRAME)
    p.box(-.393, 0, .337, .825, .523, .24, GRAPHITE)
    for d in (-1, 1):
        p.box(-.566, .281*d, .491, 1.823, .063, .097, GRAPHITE)
        for z in (.287, .312):
            _pipe(p, _TRIM, [(-1.279, .307*d, .493), (-1.06, .307*d, z+.064),
                              (-.844, .307*d, z), (-.55, .307*d, z+.056),
                              (-.319, .307*d, .49)], .016)
        p.link(ALLOY, (-.843, .334*d, .275), (-.622, .336*d, .5), .021, n=8)
        p.link(_FRAME, (-.756, .334*d, .365), (-.622, .336*d, .5), .035, n=9)
        p.box(-1.186, d*.437, .121, .021, .161, .354, TIRE)
        p.box(-1.186, d*.437, .466, .037, .081, .128, GRAPHITE)
        _pipe(p, GRAPHITE, [(-.103, d*.274, .48), (.252, d*.265, .328),
                            (.811, d*.266, .311), (.959, d*.151, .638)], .033, 8)
        _pipe(p, ALLOY, [(.42, d*.291, .369), (.485, d*.334, .309),
                         (.787, d*.333, .31), (.872, d*.224, .416)], .018, 8)
    p.shell(_FRAME, [(.275, .31, 0, .213, .229), (.362, .31, 0, .223, .256),
                     (.696, .298, 0, .202, .242), (.722, .29, 0, .17, .215)], 20, .36)
    for d in (-1, 1):
        for j in range(4):
            p.box(.344, d*.249, .441+j*.033, .219-j*.011, .018, .012, TIRE)
    p.shell(VINYL, [(.695, .335, 0, .182, .242), (.719, .33, 0, .224, .273),
                    (.765, .327, 0, .224, .277), (.806, .318, 0, .212, .261),
                    (.828, .316, 0, .154, .216)], 24, .46)
    p.shell(VINYL, [(.78, .165, 0, .048, .22), (.911, .167, 0, .062, .24),
                    (1.096, .16, 0, .043, .228), (1.11, .153, 0, .024, .196)], 20, .4)
    p.box(.684, 0, .326, .369, .55, .037, TIRE)
    for i in range(6):
        p.box(.544+.054*i, 0, .362, .017, .523, .01, _TRIM)


def _box(p):
    """Side access hatches, rear tie-downs, sealed lid and road reflectors."""
    p.shell(_FRAME, [(.651, -.677, 0, .786, .499), (.688, -.677, 0, .802, .528),
                     (.917, -.677, 0, .801, .532), (.944, -.677, 0, .778, .519)], 24, .18)
    p.box(-.677, 0, .933, 1.584, 1.044, .524, _WHITE)
    for d in (-1, 1):
        y = d*.53
        p.box(-.677, y, .94, 1.501, .021, .502, VINYL)
        p.box(-.677, d*.541, .962, 1.46, .017, .461, _WHITE)
        for x in (-1.446, .092):
            p.link(GRAPHITE, (x, d*.509, .911), (x, d*.509, 1.47), .034, n=10)
            p.link(ALLOY, (x, d*.533, .95), (x, d*.533, 1.438), .014, n=8)
        for x in (-1.26, -.102):
            p.box(x, d*.554, 1.386, .135, .018, .041, ALLOY)
            p.link(GRAPHITE, (x-.073, d*.565, 1.426),
                   (x+.073, d*.565, 1.426), .012, n=8)
        for x in (-1.314, -.807, -.239):
            p.box(x, d*.531, .861, .196, .014, .037, RED)
            p.box(x+.135, d*.531, .861, .073, .014, .037, LENS)
        p.box(-.715, d*.551, .958, .093, .025, .084, GRAPHITE)
        p.link(ALLOY, (-.704, d*.573, .986), (-.608, d*.577, .961), .012, n=8)
        p.link(ALLOY, (-1.433, d*.535, .706), (.082, d*.535, .706), .013, n=7)
        p.box(-1.477, d*.397, .754, .035, .193, .117, TIRE)
        p.box(-1.499, d*.362, .772, .026, .11, .073, RED)
        p.box(-1.501, d*.451, .772, .025, .054, .073, HONEY)
        p.box(-1.473, d*.264, 1.02, .019, .151, .039, RED)
        p.link(GRAPHITE, (-1.455, d*.413, .582), (-1.529, d*.423, .458), .025)
    p.link(GRAPHITE, (-1.529, -.524, .458), (-1.529, .524, .458), .034, n=10)
    for z in (.751, .812):
        p.box(-1.485, 0, z, .018, .409, .022, _TRIM)
    p.shell(TIRE, [(1.433, -.677, 0, .812, .538), (1.465, -.677, 0, .818, .561),
                   (1.483, -.677, 0, .818, .557)], 28, .15)
    p.shell(GRAPHITE, [(1.477, -.677, 0, .815, .559), (1.509, -.677, 0, .826, .568),
                       (1.557, -.677, 0, .812, .559), (1.59, -.677, 0, .747, .509),
                       (1.613, -.677, 0, .652, .433)], 28, .27)
    for y in (-.33, -.11, .11, .33):
        _pipe(p, VINYL, [(-1.39, y, 1.587), (-1.26, y, 1.618),
                         (-.09, y, 1.618), (.037, y, 1.587)], .011, 7)
    for face in p.mb._faces_by_mat[_WHITE]:
        for i, j, _ in face:
            x, y, z = p.mb._verts[i-1]
            p.mb._uvs[j-1] = (.5 + (x+.677)/1.66 + y*.7, .004 + (z-.933)/.53)


def _controls(p):
    """Telescopic fork, pressed leg shield, headlamp bowl and exposed cables."""
    p.shell(_FRAME, [(.327, .822, 0, .06, .183), (.406, .842, 0, .075, .241),
                     (.61, .905, 0, .072, .289), (.774, 1.004, 0, .129, .303),
                     (.932, 1.021, 0, .156, .269), (.984, 1.008, 0, .102, .211)], 20, .52)
    for d in (-1, 1):
        p.link(GRAPHITE, (1.157, d*.086, .279), (1.074, d*.09, .578), .035, .027, 10)
        p.link(ALLOY, (1.086, d*.09, .534), (.977, d*.083, .841), .019, n=10)
        _pipe(p, ALLOY, [(.922, 0, 1.074), (.913, d*.133, 1.081),
                         (.861, d*.223, 1.152), (.844, d*.391, 1.147)], .016, 8)
        p.link(TIRE, (.854, d*.247, 1.15), (.843, d*.403, 1.147), .024, n=10)
        p.link(ALLOY, (.847, d*.243, 1.144), (.78, d*.376, 1.11), .008)
        _pipe(p, TIRE, [(.848, d*.254, 1.129), (.793, d*.175, 1.067),
                        (.81, d*.095, .955), (.923, d*.064, .851)], .006, 6)
        _pipe(p, GRAPHITE, [(.861, d*.234, 1.15), (.931, d*.328, 1.315),
                            (.913, d*.422, 1.36)], .009, 7)
        p.oval(GRAPHITE, .91, d*.43, 1.359, .032, .081, .055, 12)
        p.oval(LENS, .894, d*.43, 1.359, .022, .069, .043, 12)
        p.oval(HONEY, 1.135, d*.206, .856, .031, .044, .036, 10)
        _pipe(p, ALLOY, [(.841, d*.221, .415), (.972, d*.315, .688),
                         (1.109, d*.296, .801), (1.225, d*.16, .751),
                         (1.242, 0, .751)], .014, 8)
    p.link(GRAPHITE, (.988, 0, .95), (.911, 0, 1.125), .049, .036, 12)
    p.oval(VINYL, .948, 0, 1.105, .08, .119, .062, 14)
    p.oval(LENS, .925, 0, 1.147, .056, .086, .029, 12)
    p.link(GRAPHITE, (1.084, 0, .92), (1.22, 0, .92), .079, .104, 20)
    p.link(ALLOY, (1.215, 0, .92), (1.244, 0, .92), .106, .102, 20)
    p.link(LENS, (1.24, 0, .92), (1.255, 0, .92), .092, .09, 20)
    p.oval(LENS, 1.247, 0, .92, .021, .09, .09, 16)


def _canopy(p, screen):
    """Open sides, roll-over lip and a curved screen in its own glass mesh."""
    for d in (-1, 1):
        p.link(GRAPHITE, (.118, d*.309, .747), (.123, d*.314, 1.606), .019, n=8)
        _pipe(p, GRAPHITE, [(1.047, d*.25, .869), (1.122, d*.321, 1.071),
                            (.924, d*.321, 1.556), (.823, d*.323, 1.606)], .017, 9)
        _pipe(p, GRAPHITE, [(.153, d*.255, .722), (.155, d*.306, .933),
                            (.337, d*.32, .928), (.43, d*.309, .758)], .015, 8)
    p.shell(VINYL, [(1.578, .505, 0, .431, .344), (1.609, .504, 0, .474, .379),
                    (1.649, .478, 0, .453, .361), (1.673, .454, 0, .392, .302),
                    (1.688, .448, 0, .346, .22)], 24, .39)
    rows = []
    for x, z in ((1.103, 1.012), (1.122, 1.071), (.924, 1.556), (.854, 1.593)):
        rows.append([(x+.072*(1-(j/5)**2), .321*j/5, z) for j in range(-5, 6)])
    screen.add_loft(rows, "r08_auto_glass", closed_v=False)
    for ring in (rows[0], rows[-1]):
        _pipe(p, VINYL, ring, .015, 7)
    p.link(VINYL, (1.173, -.095, 1.016), (1.098, .074, 1.268), .008)
    p.link(TIRE, (1.164, .058, 1.124), (1.045, .101, 1.393), .011)


def _model():
    body, pane = MeshBuilder(_BODY), MeshBuilder(_SCREEN)
    p = _Part(body, (0., 0.), 0., 90.)
    _wheels(p)
    _base(p)
    _box(p)
    _controls(p)
    _canopy(p, pane)
    for mesh in (body, pane):
        _smooth(mesh)
        share_smooth_vertices(mesh)
    return body, pane


def finish_trike(scene, folder):
    """Install the parked trike and a near-side street view."""
    if scene.get("r42_trike"):
        return
    root = Path(folder)
    for sub in ("meshes", "textures"):
        (root / sub).mkdir(exist_ok=True, parents=True)
    _paint(scene, root)
    en = _line_point(RJ_ORIGIN, RJ_BRG, _S, _R)
    parts = {}
    for key, material, mesh in zip((_BODY, _SCREEN), (_FRAME, "r08_auto_glass"), _model()):
        if set(mesh.materials_used) - scene["materials"].keys():
            raise ValueError("Missing A1 cargo trike material")
        path = f"meshes/{key}.obj"
        mesh.export_obj(root / path)
        scene["custom_meshes"].append(dict(id=key, obj_path=path, category="prop",
            materials=mesh.materials_used, source="generated"))
        scene["props"].append(dict(id=key, mesh_id=key, category="props", kind="mesh",
            position_en_m=[*en, _Z], size_m=[1., 1., 1.], bearing_deg=_AZ,
            pitch_deg=0., roll_deg=0., material=material, material_overrides={},
            cast_shadow=key == _BODY, source="generated", tags=["R42_Cargo", "A1_Parked"]))
        for group in ("r42_meshes", "r09_import_normals"):
            scene.setdefault(group, []).append(key)
        parts[key] = sum(map(len, mesh._faces_by_mat.values()))
    base = next(c for c in scene["cameras"] if c["id"] == "MallAcross")
    eye = _line_point(RJ_ORIGIN, RJ_BRG, _S+2.51, _R-3.94)
    x, y = en[0]-eye[0], en[1]-eye[1]
    scene["cameras"].append(dict(base, id="CargoBay", position_en_m=[*eye, 0.],
        height_above_surface_m=1.48, bearing_deg=degrees(atan2(x, y)) % 360.,
        pitch_deg=degrees(atan2(.99-1.48, hypot(x, y))), hfov_deg=49.,
        description="S06 curb bay, parked cargo tricycle, estimated near-side view"))
    scene["r42_trike"] = dict(triangles=parts, s=_S, r=_R, bearing_deg=_AZ)
