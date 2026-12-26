"""Hongda Middle Road at the A1 return, in the R10 curved road frame.

P02a/P02b show a taller champagne centre fence and a much shorter low run
separating the cycle lane. The latter stops beside the road-name sign. S10
shows clear kerb, cast drains and stencilled bike bays further south. Lengths,
materials and the small moulded details are visual estimates, not a survey.
The two yellow lines and the white cycle-lane edge are already in R25.
"""

from math import atan2, cos, degrees, floor, hypot, sin, tau
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r10_hongda import ORIGIN, cross
from .roads_streetscape import HD_BRG, _line_point

_ID = "R28_Hongda"
_GOLD = "r28_champagne"
_EDGE = "r28_satin_edge"
_FOOT = "r28_weathered_foot"
_SEAL = "r05_rubber"
_IRON = "r26_cast_iron"
_WHITE = "r11_worn_paint"

# Chainages from the junction towards the southeast, in metres. The panels
# follow the actual tapered triangles of the old road, not an infinite line.
_CENTER = (27.44, 106.48, 26)
_CYCLE = (26.53, 51.16, 8)


def _offset(t, frac):
    start = 3.0 * floor(t / 3.0)
    a, b = cross(start)
    c, d = cross(start + 3.0)
    return a + b * frac + (t - start) / 3.0 * ((c + d * frac) - (a + b * frac))


def _at(mb, t, frac, shift=0.0):
    slope = (_offset(t + 0.24, frac) - _offset(t - 0.24, frac)) / 0.48
    xy = _line_point(ORIGIN, HD_BRG, t, _offset(t, frac) + shift)
    return _Part(mb, xy, 0.0, HD_BRG + degrees(atan2(slope, 1.0)))


def _casting(p, mat, profile):
    """Chamfered square casting, each row is height and two half-widths."""
    rings = []
    for z, a, b in profile:
        cut = min(a, b) * 0.137
        xy = (
            (a, -b + cut),
            (a, b - cut),
            (a - cut, b),
            (-a + cut, b),
            (-a, b - cut),
            (-a, -b + cut),
            (-a + cut, -b),
            (a - cut, -b),
        )
        rings.append([p.p(x, y, z) for x, y in xy])
    p.mb.add_loft(rings, mat, cap_start=True, cap_end=True)


def _end(p, d, h):
    # Short striped end shoe on the exposed nose facing approaching traffic.
    p.box(0.108 * d, 0.0, 0.049, 0.094, 0.178, h - 0.127, _FOOT)
    p.box(0.156 * d, 0.0, 0.078, 0.009, 0.151, h - 0.18, "r13_chalk")
    for i in range(3):
        z = 0.086 + i * 0.115
        xyz = ((-0.075, z), (0.075, z + 0.085), (0.075, z + 0.147), (-0.075, z + 0.062))
        p.mb.add_quad(*(p.p(0.162 * d, y, v) for y, v in xyz), "r19_rubber_red", flip=d < 0)


def _post(p, h, cycle, end, near):
    # Flared weighted shoe. The narrow centre foot fits between the painted
    # lines even where the two carriageways have finished tapering.
    width = 0.167 if cycle else 0.141
    _casting(p, _SEAL, ((0.015, 0.155, width - 0.004), (0.032, 0.156, width - 0.004)))
    _casting(
        p,
        _FOOT,
        ((0.029, 0.161, width), (0.057, 0.163, width), (0.105, 0.112, 0.109), (0.127, 0.095, 0.093)),
    )
    _casting(
        p, _GOLD, ((0.121, 0.086, 0.086), (0.159, 0.071, 0.071), (h - 0.04, 0.065, 0.065), (h, 0.072, 0.072))
    )
    p.box(0.0, 0.0, 0.124, 0.184, 0.182, 0.018, _EDGE)
    p.box(0.0, 0.0, h - 0.041, 0.155, 0.155, 0.034, _FOOT)
    p.box(0.0, 0.0, h - 0.016, 0.161, 0.161, 0.018, _EDGE)
    _casting(p, _GOLD, ((h, 0.074, 0.074), (h + 0.081, 0.074, 0.074), (h + 0.093, 0.061, 0.061)))
    p.box(0.0, 0.0, h + 0.091, 0.127, 0.127, 0.009, _EDGE)
    if near:
        # Moulded cap and fluted sides, kept out of the distant modules.
        for side in (-1, 1):
            for x in (-0.049, 0.049):
                p.box(x, side * 0.068, 0.147, 0.013, 0.014, h - 0.191, _EDGE)
            diamond = ((-0.053, 0.041), (0.0, 0.066), (0.053, 0.041), (0.0, 0.016), (-0.053, 0.041))
            for (x, a), (y, b) in zip(diamond, diamond[1:]):
                p.link(_EDGE, (x, 0.075 * side, h + a), (y, 0.075 * side, h + b), 0.005, n=5)
            p.box(0.0, side * 0.071, 0.168, 0.024, 0.009, h - 0.244, _FOOT)
    if not cycle:
        for side in (-1, 1):
            p.box(0.068 * side, 0.0, h - 0.29, 0.009, 0.035, 0.183, _FOOT)
            p.box(0.074 * side, 0.0, h - 0.279, 0.005, 0.022, 0.16, "cycle_amber")
    if end:
        _end(p, end, h)


def _fence(mb, cycle):
    first, last, count = _CYCLE if cycle else _CENTER
    frac = 0.747 if cycle else 0.0
    shift = 0.079 if cycle else 0.0
    # The 100 mm crown remains below the inside SUV mirrors on the bend.
    height = 0.638 if cycle else 0.90
    positions = [first + (last - first) * i / count for i in range(count + 1)]
    for i, t in enumerate(positions):
        terminal = -1 if i == 0 else 1 if i == count else 0
        _post(_at(mb, t, frac, shift), height, cycle, terminal, t < 56.0)
    for i, (a, b) in enumerate(zip(positions, positions[1:])):
        u, v = _offset(a, frac), _offset(b, frac)
        anchor = _line_point(ORIGIN, HD_BRG, (a + b) * 0.5, (u + v) * 0.5 + shift)
        p = _Part(mb, anchor, 0.0, HD_BRG + degrees(atan2(v - u, b - a)))
        span = hypot(b - a, v - u) - 0.12
        mat = _FOOT if i in (7, 19) and not cycle else _GOLD
        p.box(0.0, 0.0, 0.151, span, 0.039, 0.038, mat)
        p.box(0.0, 0.0, height - 0.069, span, 0.048, 0.049, mat)
        p.box(0.0, 0.0, height - 0.022, span, 0.051, 0.008, _EDGE)
        n = 16 if cycle else 18
        for j in range(1, n + 1):
            x = span * (j / (n + 1) - 0.5)
            p.box(x, 0.0, 0.186, 0.025, 0.026, height - 0.251, mat)
        for side in (-1, 1):
            p.box(side * (span * 0.5 - 0.018), 0.0, 0.145, 0.045, 0.056, 0.054, _FOOT)
            p.box(side * (span * 0.5 - 0.018), 0.0, height - 0.078, 0.045, 0.062, 0.059, _FOOT)


def _drain(p):
    # S10 curb inlet, perpendicular open slots and two lift points. Flush
    # with the road, independent of the existing tree grilles and manholes.
    p.box(0.0, 0.0, 0.014, 0.861, 0.338, 0.006, _IRON)
    p.box(0.0, 0.0, 0.019, 0.809, 0.288, 0.003, _SEAL)
    for i in range(16):
        p.box((i - 7.5) * 0.05, 0.0, 0.021, 0.019, 0.288, 0.006, _IRON)
    for y in (-0.15, 0.0, 0.15):
        p.box(0.0, y, 0.022, 0.816, 0.014, 0.006, _IRON)
    for side in (-1, 1):
        p.box(side * 0.411, 0.0, 0.019, 0.024, 0.297, 0.01, _IRON)
        x, y, z = p.p(side * 0.403, 0.0, 0.028)
        p.mb.add_cylinder(x, y, z, 0.012, 0.01, 0.003, "metal_dark", segments=8)


def _bike(p):
    # Small thermoplastic bicycle pictogram on the inner half of marked
    # parking bays. Leave the blue locks and tactile band clear.
    def line(a, b, w=0.03):
        x, y = b[0] - a[0], b[1] - a[1]
        f = w * 0.5 / hypot(x, y)
        xy = (
            (a[0] + y * f, a[1] - x * f),
            (b[0] + y * f, b[1] - x * f),
            (b[0] - y * f, b[1] + x * f),
            (a[0] - y * f, a[1] + x * f),
        )
        p.mb.add_quad(*(p.p(u, v, 0.166) for u, v in xy), _WHITE)

    for cx in (-0.337, 0.337):

        def wheel(r, k):
            return p.p(cx + r * cos(k * tau / 20), -0.087 + r * sin(k * tau / 20), 0.166)

        for i in range(20):
            p.mb.add_quad(wheel(0.166, i), wheel(0.166, i + 1), wheel(0.132, i + 1), wheel(0.132, i), _WHITE)
    rear = (-0.337, -0.087)
    crank = (0.007, -0.083)
    head = (0.231, 0.145)
    seat = (-0.099, 0.132)
    for a, b in (
        (rear, seat),
        (rear, crank),
        (seat, head),
        (crank, head),
        (crank, (-0.142, 0.221)),
        ((-0.22, 0.221), (-0.064, 0.221)),
        ((0.337, -0.087), (0.189, 0.233)),
        ((0.18, 0.233), (0.321, 0.233)),
    ):
        line(a, b)


def finish_hongda(scene, folder):
    """Append details in world coordinates; preserve road, kerb and traffic actors."""
    if any(s["id"] == _ID for s in scene["custom_meshes"]):
        return
    mat = scene["materials"]
    for name, rgb, rough, metal in (
        (_GOLD, [0.724, 0.648, 0.446], 0.407, 0.315),
        (_EDGE, [0.823, 0.764, 0.596], 0.328, 0.384),
        (_FOOT, [0.592, 0.546, 0.405], 0.48, 0.224),
    ):
        mat[name] = dict(mat["r13_champagne"], base_color=rgb, roughness=rough, metallic=metal)
    mb = MeshBuilder(_ID)
    _fence(mb, False)
    _fence(mb, True)
    for t in (45.87, 82.96, 114.45):
        _drain(_at(mb, t, 1.0, -0.236))
    for t in (76.19, 94.37, 100.34, 125.06):
        _bike(_at(mb, t, 1.0, 1.674))
    rel = f"meshes/{_ID}.obj"
    if set(mb.materials_used) - mat.keys():
        raise ValueError("Missing R28 Hongda rail finish")
    mb.export_obj(Path(folder) / rel)
    scene["custom_meshes"].append(
        dict(id=_ID, obj_path=rel, category="prop", materials=mb.materials_used, source="generated")
    )
    actor = next(p for p in scene["props"] if p["mesh_id"] == "beijing_guardrails")
    scene["props"].append(dict(actor, id=_ID, mesh_id=_ID, tags=["R28", "Hongda"]))
    scene.setdefault("r28_meshes", []).append(_ID)
    scene.setdefault("r09_import_normals", []).append(_ID)
    scene.setdefault("nanite_meshes", []).append(_ID)
