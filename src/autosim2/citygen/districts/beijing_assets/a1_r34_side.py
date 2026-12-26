"""Hongda station return, seen broadside at the end of the approach.

S10 constrains the finishes and bay layout. The fittings, slat angles and
parked cycles are visual estimates. Nothing here replaces the A1 head wall,
its operating doors, the gallery glazing or the station's original meshes.
"""

from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r10_hongda as hd
from . import a1_r13_cycles as cycles
from .a1_r10_side import _Elevation
from .a1_r14_commuters import _append
from .a1_r15_station import (
    BACK, DARK, FIN, FRAME, FWD, NICKEL, RIGHT, ST_BRG, ST_CENTER, TRIM,
)
from .a1_r25_verge import _field, _surface


_WALL = "R34_HongdaReturn"
_BIKES = "R34_HongdaParking"
_LINING = "r34_seamed_panels"
_COOL = "r34_daylight"
_WARM = "r34_buff"
_ALU = "r24_anodised"
_VENTS = (-44.40, -39.98, -38.45, -26.48, -22.14)
_STEP = 107.21 / 170
_START = -46.21
_END = _START + 125 * _STEP


def _panels(scene, root):
    """One continuous chart for the sheet metal *behind* the physical fins."""
    rng = np.random.default_rng(34110)
    w, h = 4096, 256
    x = (np.arange(w, dtype="f")[None, :] + .5) * 125 / w
    y = (np.arange(h, dtype="f")[:, None] + .5) / h
    fine = _field(rng, w, h, 1808, 8)
    flow = _field(rng, w, h, 541, 4)
    grain = rng.standard_normal((h, w), dtype="f")
    # Folding and uneven oxidation. Vertical joints line up with the R24
    # shadow fins, while individual sheet tones continue across mullion bays.
    sheet = rng.uniform(-.13, .13, 125).astype("f")[x.astype(int)]
    age = np.clip(.49 + .38 * _field(rng, w, h, 23, 2) + .13 * flow + sheet, 0., 1.)
    join = np.abs((x % 1.) - .5)
    curve = np.square(1. - 2. * join)
    seam = np.exp(-np.square(join / .037))
    lip = np.exp(-np.square((join - .066) / .031))
    streak = np.maximum(0., .6 * fine + .3 * flow + .31)
    dirt = streak * (.25 + .75 * np.exp(-np.minimum(y, 1. - y) * 8.))
    cast = 4.5 * flow + 2.1 * fine + grain * 2.8 - 17. * dirt - 41. * seam + 19. * lip
    rgb = np.stack((127. + 30. * age + cast, 77. + 73. * age + cast,
                    67. + 78. * age + cast), axis=-1)
    relief = .44 * curve + .022 * grain + .04 * flow - .41 * seam + .13 * lip
    _surface(scene, root, _LINING, rgb, relief, 129. - 47. * age + 11. * flow + 24. * dirt, .59)
    mats = scene["materials"]
    mats[_LINING].update(roughness=.42, metallic=.36, specular=.58)
    # Opaque rear surfaces only. Leave the existing clear panes and their
    # reflection response alone. Small indirect fill keeps the deep rooms legible.
    for mat, tone, strength in (
        (_COOL, [.42, .54, .60], .19), (_WARM, [.69, .58, .44], .245)
    ):
        mats[mat] = dict(mats["r24_window_reveal"], base_color=tone,
                         emissive_color=tone, emissive_strength=strength, roughness=.24)


def _sheet(f, a, b, d, z0, z1, mat, x, y, low=.012, high=.988):
    p = f.p
    f.mesh.add_quad(p(a, d, z0), p(b, d, z0), p(b, d, z1), p(a, d, z1), mat,
                    uvs=((x, low), (y, low), (y, high), (x, high)), flip=True)


def _back(f, a, b, d, low, high):
    _sheet(f, a, b, d, low, high, _LINING,
           (a - _START) / (_END - _START), (b - _START) / (_END - _START))


def _fins(f):
    # Every fourth blade already exists on the upper band. Complete the
    # intervening bays without covering the R10 ventilation cassettes.
    _back(f, _START, _END, 10.723, 4.099, 8.77)
    for j in range(499):
        u = _START + _STEP * (j + 1) / 4
        vent = min(abs(u - v) for v in _VENTS)
        if j % 4 == 1 and vent >= .55:
            continue
        low = 6.45 if vent < .55 else 4.099
        f.box(u-.021, u+.021, 10.721, 10.865 if j % 12 == 3 else 10.846, low, 8.77, FIN, True)
    for c in _VENTS:
        for u in (c-.508, c+.508):
            f.box(u-.011, u+.011, 10.722, 10.878, 4.137, 6.358, BACK)
        f.box(c-.526, c+.526, 10.742, 10.89, 4.125, 4.149, NICKEL)

    # Near the landing keep the true R10 ribs and replace only the backing.
    # Downstream of the last paired lights, restore the missing physical ribs
    # in front of the previous distant-view screen.
    spans = ((-45.54, -39.72), (-37.56, -36.99), (-35.67, -33.32),
             (-31.18, -30.57), (-28.52, -27.02), (-25.035, -23.45),
             (-21.23, -19.42), (-16.98, -13.49), (-9.14, -5.54),
             (-2.27, 3.17), (6.41, 17.9), (21.2, 32.77))
    for a, b in spans:
        distant = a > 3.
        _back(f, a+.055, b-.055, 10.812 if distant else 10.721, .781, 4.054)
        if distant:
            count = round((b-a)/.16)
            for j in range(count):
                u = a + (j+.5) * (b-a) / count
                f.box(u-.022, u+.022, 10.809, 10.884, .777, 4.061, FIN, True)
            for z in (.823, 3.971):
                f.box(a+.05, b-.05, 10.811, 10.839, z, z+.043, FRAME)
    # Short intake panels in the two longer plain spans, inset behind the
    # ribs. No projecting cabinet or signage is added on the walk.
    for a, b in ((-1.82, -.54), (11.62, 13.47), (14.01, 15.18)):
        d = 10.757 if a < 0. else 10.823
        f.box(a, b, d-.016, d, 1.009, 2.96, DARK)
        for j in range(19):
            z = 1.031 + j*.1
            f.box(a+.012, b-.012, d, d+.022, z, z+.031, BACK, True)
        for u in (a, b):
            f.box(u-.016, u+.016, d-.024, d+.029, 1.005, 2.964, FRAME)


def _lights(f):
    """Glazed bays. Existing upper blinds, sill levels and glass are retained."""
    # Each blind hangs to a different level, between the glass and the lower
    # convector. Adjacent bays share the same room behind the dark frames.
    for i, (a, b, rows, drop, tone) in enumerate((
        (-47.83, -45.54,  6, .037, _COOL),
        (-36.99, -35.67, 10, .054, _WARM),
        (-33.32, -31.18,  0, .000, _COOL),
        (-30.57, -28.52,  7, .033, _WARM),
        (-27.02, -25.035, 0, .000, _WARM),
        (-23.45, -21.23, 11, .041, _COOL),
        (-19.42, -16.98,  0, .000, _COOL),
        (-5.54, -2.27,   13, .068, _WARM),
        (3.17, 6.41,      6, .035, _COOL),
        (17.9, 21.2,     11, .046, _COOL),
    )):
        n = 2 if b-a < 3.3 else 3
        width = (b-a)/n
        f.box(a+.061, b-.061, 9.026, 9.078, .853, 3.92, tone)
        # Reflective strips inside each reveal and a projecting sill with
        # paired drainage slots. All stop just behind the screen's front lip.
        f.box(a-.025, b+.025, 10.645, 10.887, .794, .834, NICKEL)
        f.box(a-.023, b+.023, 10.861, 10.89, .767, .796, FRAME)
        for j in range(n+1):
            u = a + width*j
            d = 10.748 if j in (0, n) else 10.686
            f.box(u-.009, u+.009, d-.009, d+.004, .841, 3.962, NICKEL)
            if not j:
                continue
            for t in (u-width+.16, u-.16):
                f.box(t-.041, t+.041, 10.886, 10.893, .808, .821, DARK)
            x, y = u-width+.086, u-.086
            f.box(x, y, 10.197, 10.291, 2.379, 2.429, TRIM, True)
            # Stagger the drop of neighbouring leaves. Thin outward-facing
            # slopes catch skylight without stacking a second glass pane.
            k = max(0, rows - (2 if (j+i) % 4 == 2 else 0))
            for r in range(k):
                z = 2.364 - .107*r
                p = f.p
                f.mesh.add_quad(p(x, 10.295, z-drop), p(y, 10.295, z-drop),
                                p(y, 10.213, z), p(x, 10.213, z), _ALU, flip=True)
                f.box(x, y, 10.283, 10.298, z-drop-.012, z-drop, NICKEL)
            if k:
                stop = 2.348 - .107*(k-1) - drop
                for t in (x+.083, y-.083):
                    f.box(t-.006, t+.006, 10.302, 10.311, stop, 2.404, TRIM)
                f.box(x, y, 10.221, 10.307, stop-.025, stop, TRIM, True)
        if i in (0, 3, 6, 8):
            # Gathered top stack partly hides the otherwise identical lamp.
            f.box(a+.064, b-.064, 10.192, 10.312, 3.826, 3.951, TRIM, True)
        # Fluted kick plates at the fronts of the existing convectors.
        for j in range(round((b-a-.36)/.087)):
            u = a+.19 + .087*j
            f.box(u-.017, u+.017, 9.974, 10.012, .981, 1.652, _ALU)


def _base(f):
    # Match the material scale of the street stone. Exclude the steps,
    # the stair support, service door and awning return.
    for a, b in ((-48.48, -41.01), (-36.29, -13.52), (-9.11, 32.76)):
        _sheet(f, a, b, 10.883, .158, .664, "r25_kerbstone",
               a / 11.088, b / 11.088, .063, .965)
        f.box(a, b, 10.872, 10.892, .651, .675, FRAME)
        f.box(a, b, 10.871, 10.905, .742, .767, NICKEL)
    # Low ventilation and access covers, including the inset fasteners.
    for c in (-44.84, -34.33, -20.41, -6.21, 1.67, 10.04, 22.05):
        f.box(c-.283, c+.283, 10.881, 10.898, .272, .554, FRAME)
        f.box(c-.269, c+.269, 10.898, 10.904, .285, .541, NICKEL)
        for j in range(4):
            z = .326 + .049*j
            f.box(c-.207, c+.207, 10.903, 10.908, z, z+.019, DARK)
        for u in (c-.245, c+.245):
            for z in (.305, .517):
                f.tube((u, 10.904, z), (u, 10.912, z), .008, TRIM)


def _fixings(f, offset):
    """Anchor caps, worn socket collars and two small utility access boxes."""
    iron = "r26_cast_iron"
    origin = hd.T0 + offset
    # Reference the exact R10 post centres. The former doorway at 86/88
    # retains two flat sockets and a clear gap at the edge of the parking.
    for t in range(70, 138, 2):
        u = t - origin
        d = hd.WALL - sum(hd.cross(t)) - 4.08
        if abs(t - hd.T0 + 38.65) < 1.9:
            f.mesh.add_cylinder(*f.p(u, d, .157), .143, .141, .011, iron, segments=12)
            f.mesh.add_cylinder(*f.p(u, d, .167), .089, .083, .005, FRAME, segments=12)
            continue
        # Keep the parked cars clear. In particular, the noses of the three
        # cars parked end-on leave no room to enlarge the original bases.
        if 82 <= t <= 92:
            continue
        for x, y in ((.112, 0.), (0., .112), (-.112, 0.), (0., -.112)):
            f.mesh.add_cylinder(*f.p(u+x, d+y, .233), .016, .014, .019,
                                TRIM if t % 6 else iron, segments=6)
        f.mesh.add_cylinder(*f.p(u, d, .162), .162, .146, .016, iron, segments=12)
        if t in (74, 78, 96, 98, 110, 118, 124, 130):
            f.mesh.add_cylinder(*f.p(u, d, .338), .092, .089, .024, NICKEL, segments=12)
    for u, d in ((-11.52, 14.947), (8.317, 15.28)):
        f.box(u-.442, u+.442, d-.329, d+.329, .15, .162, FRAME)
        for x in (u-.215, u+.215):
            f.box(x-.21, x+.21, d-.313, d+.313, .161, .166, iron)
            for j in range(8):
                a = d-.248 + j*.069
                f.box(x-.175, x+.175, a, a+.02, .165, .17, iron)
            for y in (d-.283, d+.283):
                f.box(x-.051, x+.051, y-.013, y+.013, .165, .169, DARK)


def _parking(f, offset):
    # First vehicle is tucked between the service steps and the dark SUV.
    # The shared bikes sit in two small groups within the existing paint,
    # away from the stencils, the tree openings and the tactile through-route.
    edge = hd.WALL - sum(hd.cross(105.))
    origin = hd.T0 + offset
    spaces = (
        (-41.61, 12.18, .158,  4, 4, "r13_garnet"),
        (104.32-origin, edge-1.44, .16,   7, 0, "r13_azure"),
        (105.21-origin, edge-1.45, .16, 181, 1, "r13_sea"),
        (115.79-origin, edge-1.42, .16,  -6, 1, "r13_taxi"),
        (116.61-origin, edge-1.43, .16,  -3, 0, "r13_taxi"),
        (117.52-origin, edge-1.44, .16,   6, 0, "r13_azure"),
    )
    models = {k: cycles._vehicle(k) for k in (0, 1, 4)}
    for u, d, z, angle, style, color in spaces:
        _append(f.mesh, models[style], f.p(u, d, z), yaw=180.-ST_BRG-angle)
        f.mesh._faces_by_mat.setdefault(color, []).extend(f.mesh._faces_by_mat.pop(cycles.COAT))


def finish_side(scene, folder):
    if any(m["id"] == _WALL for m in scene["custom_meshes"]):
        return
    root = Path(folder)
    offset = scene["r20_station"]["offset_u_m"]
    e, n = [c + a * offset for c, a in zip(ST_CENTER, FWD)]
    _panels(scene, root)
    template = next(p for p in scene["props"] if p["mesh_id"] == "beijing_guardrails")
    for key in (_WALL, _BIKES):
        mb = MeshBuilder(key)
        f = _Elevation(mb, e, n, ST_BRG, FWD, RIGHT)
        if key == _WALL:
            _fins(f)
            _lights(f)
            _base(f)
        else:
            _parking(f, offset)
            _fixings(f, offset)
        if len(mb.materials_used) > 60 or any(
            scene["materials"][mat]["translucent_glass"] for mat in mb.materials_used
        ):
            raise ValueError(f"{key} requires an opaque section split")
        path = f"meshes/{key}.obj"
        mb.export_obj(root / path)
        scene["custom_meshes"].append(dict(id=key, obj_path=path, category="prop",
                                           materials=mb.materials_used, source="generated"))
        scene["props"].append(dict(template, id=key, mesh_id=key,
                                   material=mb.materials_used[0], tags=["R34", "Hongda"]))
        for group in ("r34_meshes", "r09_import_normals", "nanite_meshes"):
            scene.setdefault(group, []).append(key)
