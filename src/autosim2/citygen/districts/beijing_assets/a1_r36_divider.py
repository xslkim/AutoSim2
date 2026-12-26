"""The separate station-side motor lane under the Rongjing footbridge.

S02, S03 and P05b show, in order, the through lanes, a paved refuge with
the bridge support, one outer motor lane, a low gold fence, the cycle lane
and the white parking hoops. These are estimated offsets within the existing
14 m half-section, not surveyed dimensions. Keep the opposing side untouched.
"""

from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from ...ue_scripts import a1_r36_curve as curve
from . import a1_r31_rails as rails
from .a1_r13_mall import _xy
from .a1_r23_overpass import _box, _p, _pipe
from .roads_streetscape import RJ_ORIGIN


_BRIDGE = "R23_Overpass"
_MEDIAN = "R13_Median"
_RAILS = "R31_Rails"
_ROAD = "beijing_roads"
_SIGNS = "beijing_street_furniture"
_NEW = "R36_Divider"
_RIGHT = rails._AXES[:, 1]
_CHALK = "r13_chalk"
_STONE = "stone_paving_flagstone"
_PAVER = "r13_sandstone"
_DARK = "concrete_dark"
_ALLOY = "r15_satin"
_STEEL = "metal_silver_clad"
_GRAPHITE = "metal_dark"


def _fence(s):
    # Allow the shuttle's outside rear corner to complete its sweep before
    # closing the fence back onto the original stop-line terminal. Offsets
    # below apply to the existing post chainages, with straight infill bars.
    if s > 130.0:
        return float(
            np.interp(s, np.linspace(103.02, 150.1, 16)[-7:], (1.34, 1.40, 1.32, 1.015, 0.505, 0.107, 0.0))
        )
    return curve.RAIL_SHIFT * curve.offset(s) / curve.SHIFT


def _raw_vertices(text):
    head, groups = text.split("\nusemtl ", 1)
    intro, body = head.split("\nv ", 1)
    points, rest = body.split("\nvt ", 1)
    v = np.fromstring(points.replace("\nv ", " "), sep=" ").reshape(-1, 3) * 0.01
    return intro, ("v " + points).splitlines(), v, rest, groups


def _rail_normals(rest, verts, changed):
    """R31 stores one normal for each three consecutive vertices. Update
    only sloped panels. Leave the existing atlas and all other normals alone."""
    uv, ns = rest.split("\nvn ", 1)
    lines = ("vn " + ns).splitlines()
    if len(verts) != len(lines) * 3:
        raise ValueError("Unexpected shared indices on R31_Rails")
    ix = np.unique(changed // 3)
    tri = verts.reshape(-1, 3, 3)[ix]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    if not np.isfinite(n).all():
        raise ValueError("Invalid normals in curved gold fence")
    for i, (x, y, z) in zip(ix, n):
        lines[i] = f"vn {x:.5f} {y:.5f} {z:.5f}"
    return uv + "\n" + "\n".join(lines)


def _markings(groups, s, r, z, shift, road):
    """Remove both sides and the top of the old 260.6 m straight edge.
    Its new tapered alignment is sampled in _paint. Preserve all existing
    vt/vn references, including R31 arrow charts and R33 plaza UVs.
    """
    edge = (abs(abs(r - 10.42) - 0.09) < 0.0001) & ((abs(s + 107.3) < 0.0001) | (abs(s - 153.3) < 0.0001))
    dashes = (abs(abs(r - 7.55) - 0.075) < 0.0001) & (s > 74.0) & (s < 132.0)
    cut = (edge | dashes) & (z <= 0.02161)
    arrow = (s > 67.9) & (s < 146.6) & (r > 8.65) & (r < 9.83) & (z <= 0.02191)
    ncut = nmov = 0
    output = []
    for group in groups.split("\nusemtl "):
        slot, *faces = group.splitlines()
        if slot not in ("r31_lane", "r31_arrow", "road_marking_white"):
            output.append(group)
            continue
        retained = [slot]
        for line in faces:
            if not line.startswith("f "):
                retained.append(line)
                continue
            ix = [int(i.partition("/")[0]) - 1 for i in line.split()[1:]]
            if road and all(cut[k] for k in ix):
                ncut += 1
                continue
            if all(arrow[k] for k in ix):
                for k in ix:
                    shift[k] = curve.offset(s[k])
                nmov += 1
            retained.append(line)
        output.append("\n".join(retained))
    if (ncut, nmov) != ((72, 114) if road else (0, 38)):
        raise ValueError(f"Unexpected R31 island stripes or driveway arrows: {ncut}, {nmov}")
    if road:
        # Reflective road studs formerly hidden by the extended refuge.
        bits = (abs(r - 7.55) < 0.06) & (s > 74.0) & (s < 132.0) & (z <= 0.035)
        shift[bits] = -0.255
    return "\nusemtl ".join(output)


def _rewrite(scene, root, key):
    """Edit coordinates on current paths only. Do not reconstruct the road
    from a pre-R31 mesh or round-trip the 8-decimal surface UVs."""
    spec = next(o for o in scene["custom_meshes"] if o["id"] == key)
    text = (root / spec["obj_path"]).read_text(encoding="utf8")
    intro, lines, v, rest, groups = _raw_vertices(text)
    s, r = ((v[:, :2] - RJ_ORIGIN) @ rails._AXES).T
    z = v[:, 2]
    shift = np.zeros(len(v))
    if key == _BRIDGE:
        # The two upper bearing blocks reach into the ribs at z=5.446.
        # Everything else on the deck and its soffit starts above 5.30.
        pier = (abs(s - 99.0) < 3.75) & (abs(r - 10.92) < 0.70) & ((z < 5.25) | (abs(z - 5.446) < 0.0001))
        if int(pier.sum()) != 18420:
            raise ValueError("Missing R23 pier, or attempted to move unrelated bridge vertices")
        shift[pier] = curve.PIER - 10.92
    elif key == _MEDIAN:
        # R13 supplies the separate helical detail, end reflectors and the
        # blue parking-lane marker on the post at the foot of the stairs.
        shift[(abs(s - 99.0) < 3.8) & (abs(r - 10.92) < 0.65)] = curve.PIER - 10.92
        shift[(abs(s - 82.84) < 0.08) & (abs(r - 10.42) < 0.13)] = curve.RAIL_SHIFT
    elif key == _RAILS:
        # Use straight metal panels between post centres, not curved metal.
        knots = np.r_[np.linspace(16.1, 94.98, 27), np.linspace(103.02, 150.1, 16)]
        sel = (abs(r - curve.RAIL) < 0.17) & (s > curve.START - 3.1) & (s < curve.END + 0.3)
        shift[sel] = np.interp(s[sel], knots, [_fence(x) for x in knots])
    else:
        groups = _markings(groups, s, r, z, shift, key == _ROAD)
    moved = np.flatnonzero(shift)
    if not moved.size or not np.isfinite(shift[moved]).all():
        raise ValueError(f"Invalid R36 offset: {key}")
    v[moved, :2] += shift[moved, None] * _RIGHT
    if key == _RAILS:
        bends = np.flatnonzero((shift > 0.0) & (abs(shift - curve.RAIL_SHIFT) > 0.000001))
        rest = _rail_normals(rest, v, bends)
    for i in moved:
        x, y, h = v[i] * 100.0
        lines[i] = f"v {x:.3f} {y:.3f} {h:.3f}"
    rel = f"meshes/R36_{key}.obj"
    result = intro + "\n" + "\n".join(lines) + "\nvt " + rest + "\nusemtl " + groups
    (root / rel).write_text(result.rstrip() + "\n", encoding="utf8", newline="\n")
    spec["obj_path"] = rel
    rails._register(scene, "r36_meshes", key)
    return int(moved.size)


def _join(mb):
    """Close the gap left by the R07 support with three shorter panels.
    The R31 end posts already exist, so omit the last generated termination."""
    r = curve.RAIL + curve.RAIL_SHIFT
    rails._run(mb, 94.98, 103.02, r, 3, shared=True)
    terminal = MeshBuilder()
    rails._post(rails._part(terminal, 103.02, r), 103.02, r, rails._LOW, 3, True)
    if not np.allclose(mb._verts[-len(terminal._verts) :], terminal._verts, atol=1.0e-6, rtol=0.0):
        raise ValueError("Unexpected R31 terminal")
    for key, faces in terminal._faces_by_mat.items():
        del mb._faces_by_mat[key][-len(faces) :]
        if not mb._faces_by_mat[key]:
            del mb._faces_by_mat[key]
    for target, ref in (
        (mb._verts, terminal._verts),
        (mb._uvs, terminal._uvs),
        (mb._normals, terminal._normals),
    ):
        del target[-len(ref) :]
    rails._chart(mb)


def _stripe(mb, points, width, index):
    """Use the same weathered thermoplastic chart and height as R31."""
    for (s, r), (u, t) in zip(points, points[1:]):

        def edge(x, y, side):
            return _p(x, y + width * 0.5 * side, 0.0216)

        a, b, c, d = edge(s, r, 1), edge(u, t, 1), edge(u, t, -1), edge(s, r, -1)

        def uv(x, positive):
            return x / 37.83 + 0.267 * index, 1.0 - (index + (0.851 if positive else 0.149)) / 16.0

        mb.add_quad(a, b, c, d, "r31_lane", uvs=(uv(s, True), uv(u, True), uv(u, False), uv(s, False)))
        for p, q in ((a, b), (c, d)):
            mb.add_quad((*p[:2], 0.018), (*q[:2], 0.018), q, p, "road_marking_white")


def _paint(mb):
    # Align the edge paint to the actual straight fence panels.
    k = np.r_[[-107.3], np.linspace(16.1, 94.98, 27), np.linspace(103.02, 150.1, 16), [153.3]]
    _stripe(mb, [(s, curve.RAIL + _fence(s)) for s in k], 0.18, 2)
    # A service cover is centred at s=93 on the lane edge. Let the paint
    # stop either side, preserving the original cast iron, rim and bolt heads.
    _stripe(mb, [(68.91, 7.55), (71.2, 7.295), (132.0, 7.295), (133.73, 7.55)], 0.133, 1)
    _stripe(mb, [(69.22, 7.766), (71.2, 8.956), (92.64, 8.956)], 0.133, 1)
    _stripe(mb, [(93.36, 8.956), (132.0, 8.956), (133.73, 8.837), (139.98, 7.71)], 0.133, 1)
    # Approach chevrons stop short of both longitudinal lines.
    for j in range(4):
        s = 133.84 + 1.34 * j
        slope = 0.57
        end = 8.837 - (s - 133.73 + 0.77) * 0.1803 - 0.121
        start = 7.672

        def pt(y, h):
            return _p(s + (y - start) * slope + h, y, 0.0216)

        mb.add_quad(pt(start, 0.0), pt(end, 0.0), pt(end, 0.245), pt(start, 0.245), "road_marking_white")


def _island(mb):
    """Extend a stone apron both ways from the existing raised crash plinth.
    The R23 plinth stands 23 mm above the stones. There is no coincident top.
    """
    r = curve.PIER
    for radius, lo, hi, mat in ((0.712, 0.018, 0.162, _STONE), (0.603, 0.162, 0.178, _PAVER)):
        arc = [pi * j / 18.0 for j in range(19)]
        poly = [_xy(71.24 - radius * sin(t), r + radius * cos(t)) for t in arc]
        poly.extend(_xy(131.82 + radius * sin(t), r - radius * cos(t)) for t in arc)
        mb.add_extruded_polygon(poly, lo, hi, mat, uv_scale_m=2.76)
    for i in range(52):
        s = 71.42 + i * 1.17
        if min(abs(s - n) for n in (81.6, 111.76, 129.88)) < 0.32 or abs(s - 99.0) < 3.79:
            continue
        _box(mb, s, r, 0.178, 0.012, 1.194, 0.002, _DARK)
    for s in (81.6, 111.76):
        _lamp(mb, s, r)
    # Back of the small signal head on the nose of the island in S02, no
    # additional signal phase or invented illuminated arrows.
    _drum(mb, 129.88, r, 0.178, 0.207, 0.15, 0.19, _ALLOY)
    _drum(mb, 129.88, r, 0.368, 0.073, 0.056, 3.36, _STEEL)
    _box(mb, 129.88, r - 0.128, 2.62, 0.335, 0.185, 0.939, _GRAPHITE, True)
    _box(mb, 129.88, r - 0.232, 2.65, 0.289, 0.031, 0.88, _DARK, True)
    for z in (2.677, 3.462):
        _box(mb, 129.88, r - 0.055, z, 0.244, 0.292, 0.048, _ALLOY, True)
    for s, y in ((133.42, 7.835), (134.77, 8.37), (136.34, 7.824), (137.54, 7.965)):
        _drum(mb, s, y, 0.018, 0.138, 0.112, 0.044, _GRAPHITE)
        _drum(mb, s, y, 0.062, 0.094, 0.066, 0.113, "r19_rubber_red")
        _drum(mb, s, y, 0.175, 0.055, 0.047, 0.576, "r19_rubber_red")
        for h in (0.264, 0.504, 0.652):
            _drum(mb, s, y, h, 0.057, 0.056, 0.063, _CHALK)


def _drum(mb, s, r, z, base, top, height, mat):
    mb.add_cylinder(*_xy(s, r), z, base, top, height, mat, segments=16)


def _lamp(mb, s, r):
    """Single curved arm on the motor side, as in the oblique S03 view."""
    _drum(mb, s, r, 0.178, 0.257, 0.231, 0.11, _DARK)
    _drum(mb, s, r, 0.288, 0.188, 0.164, 0.169, _ALLOY)
    _drum(mb, s, r, 0.457, 0.116, 0.069, 7.614, _STEEL)
    for j in range(6):
        a = tau * j / 6.0
        _drum(mb, s + 0.155 * cos(a), r + 0.155 * sin(a), 0.443, 0.018, 0.018, 0.044, _GRAPHITE)
    for z in (0.54, 0.87, 1.33):
        _drum(mb, s, r, z, 0.122, 0.121, 0.031, _ALLOY)
    _box(mb, s + 0.113, r, 0.886, 0.014, 0.116, 0.331, _DARK)
    _box(mb, s + 0.121, r, 0.893, 0.012, 0.108, 0.314, _ALLOY)
    points = [(s, r - 0.977 * (1.0 - cos(a)), 7.09 + 0.98 * sin(a)) for a in np.linspace(0.0, pi * 0.5, 9)]
    points.append((s, r - 1.58, 8.07))
    for a, b in zip(points, points[1:]):
        _pipe(mb, a, b, 0.048, _STEEL, 10)
    _box(mb, s, r - 1.801, 8.01, 0.228, 0.69, 0.108, _ALLOY, True)
    _box(mb, s, r - 1.846, 7.982, 0.177, 0.489, 0.028, _CHALK, True)


def _layout(scene):
    props = {p["id"]: p for p in scene["props"]}
    selected = []
    for car in scene["r06_traffic"]:
        if car.get("axis") != "RJ" or car["lane"] != curve.LANE:
            continue
        source = car["id"]
        selected.append(source)
        shift, angle, _ = curve._profile(car["start_s"])
        if abs(angle) > 1.0e-8 or car["sign"] != 1:
            raise ValueError(f"R36 expects a straight start tangent on {source}")
        car["r36_curve"] = (shift * _RIGHT).tolist()
        labels = [source] + [w["id"] for w in scene["r08_wheels"] if w["car"] == source]
        if len(labels) != 5:
            raise ValueError(f"Missing wheels on {source}")
        for key in labels:
            xyz = props[key]["position_en_m"]
            props[key]["position_en_m"] = [
                xyz[0] + car["r36_curve"][0],
                xyz[1] + car["r36_curve"][1],
                xyz[2],
            ]
    if len(selected) != 6:
        raise ValueError("Expected all six outer-lane vehicles")
    return selected


def finish_divider(scene, folder):
    """Run after the R35 scene, including the post-R31 pavement and railing."""
    if scene.get("r36_divider"):
        return
    root = Path(folder)
    mb = MeshBuilder(_NEW)
    _join(mb)
    _paint(mb)
    _island(mb)
    if set(mb.materials_used) - scene["materials"].keys() or len(mb.materials_used) > 60:
        raise ValueError("Invalid R36 divider materials")
    counts = {key: _rewrite(scene, root, key) for key in (_BRIDGE, _MEDIAN, _RAILS, _ROAD, _SIGNS)}
    rel = f"meshes/{_NEW}.obj"
    mb.export_obj(root / rel)
    scene["custom_meshes"].append(
        dict(id=_NEW, obj_path=rel, materials=mb.materials_used, category="prop", source="generated")
    )
    template = next(p for p in scene["props"] if p.get("mesh_id") == _BRIDGE)
    scene["props"].append(dict(template, id=_NEW, mesh_id=_NEW, tags=["R36", "Rongjing"]))
    for field in ("r36_meshes", "r09_import_normals", "nanite_meshes"):
        rails._register(scene, field, _NEW)
    camera = next(c for c in scene["cameras"] if c["id"] == "BridgeLane")
    # Joint fit to the pier, lift and foreground fence feet after allowing
    # for the wider 16:9 render. The two pre-existing comparison eyes stay put.
    scene["cameras"].append(
        dict(
            camera,
            id="BridgeTurn",
            position_en_m=[*_xy(89.05, 10.02), 0.0],
            height_above_surface_m=1.97,
            bearing_deg=68.0,
            pitch_deg=-0.52,
            hfov_deg=87.6,
            description="S03 estimated outer motor lane between the pier and the gold fence",
        )
    )
    scene["r36_divider"] = dict(
        pier_sr=[99.0, curve.PIER],
        outer_r=curve.LANE + curve.SHIFT,
        rail_r=curve.RAIL + curve.RAIL_SHIFT,
        actors=_layout(scene),
        moved_vertices=counts,
    )
