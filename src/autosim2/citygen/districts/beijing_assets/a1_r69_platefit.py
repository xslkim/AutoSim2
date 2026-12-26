"""Open-backed plate carriers for the nine independent R67 vehicle bodies.

The earlier lettering sat 0.5 mm over an unbroken metal face. Give the
plate its own rolled perimeter instead, with no competing face under it.
Only the two R20 delivery noses need to follow a curved bumper pressing.
The demonstration graphics, slots, vehicle pivots and glass stay in place.
"""

from math import atan2, cos, degrees, radians, sin, tau
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r06_life import BLACK, _Part
from .a1_r12_trim import PLATE, SATIN, _plates
from .a1_r13_mall import _retain
from .a1_r44_docks import _signatures


def _original():
    """Match only the original two brackets, rolled plates and eight bolts."""
    mb = MeshBuilder()
    b = _Part(mb, (0.0, 0.0), 0.0, 90.0)
    for x in (-2.374, 2.378):
        b.box(x, 0.0, 0.402, 0.031, 0.475, 0.167, BLACK)
    _plates(b)
    return _signatures(mb)


def _contact(pressing, p, q):
    """Intersect a YZ edge with the actual triangles of the R20 grille.

    Barycentric weights along the edge are linear. Split the contact edge
    at each triangle boundary so the bracket follows the shallow crown
    rather than bridging it or sinking its corners through the rubber.
    """
    a, b = np.array(p[1:]), np.array(q[1:])
    ray = np.array([[*a, 1.0], [*(b - a), 0.0]]).T
    sections = []
    for tri in pressing:
        basis = np.vstack((tri[:, 1:].T, np.ones(3)))
        start, slope = np.linalg.solve(basis, ray).T
        low, high = 0.0, 1.0
        for v, d in zip(start, slope):
            if d > 1.e-10:
                low = max(low, -v / d)
            elif d < -1.e-10:
                high = min(high, -v / d)
            elif v < -1.e-9:
                high = -1.0
        if high - low > 1.e-7:
            sections.append((low, high, (start + low * slope) @ tri, (start + high * slope) @ tri))
    sections.sort(key=lambda part: part[0])
    end = 0.0
    points = []
    for low, high, va, vb in sections:
        if abs(low - end) > 1.e-6 or (points and np.linalg.norm(points[-1] - va) > 1.e-6):
            raise ValueError("Discontinuous R20 plate mounting surface")
        if not points:
            points.append(tuple(va))
        points.append(tuple(vb))
        end = high
    if abs(end - 1.0) > 1.e-6:
        raise ValueError("Missing R20 grille behind plate")
    return points


def _pressing(mb):
    vertices = np.array(mb._verts)
    faces = np.asarray(mb._faces_by_mat[BLACK])[:, :, 0] - 1
    triangles = vertices[faces]
    x, y, z = triangles.transpose(2, 0, 1)
    use = ((x.min(1) > 2.37) & (y.min(1) < 0.205) & (y.max(1) > -0.205)
           & (z.min(1) < 0.42) & (z.max(1) > 0.475))
    return triangles[use]


def _head(mb, sign, x, y, z):
    """Small domed fastener. The rim touches the letter sheet, no back cap."""
    def point(i, radius, depth):
        angle = i * tau / 8.0
        return sign * (x + depth), sign * (y + radius * cos(angle)), z + radius * sin(angle)

    for i in range(8):
        a, b = (point(j, 0.0065, 0.0) for j in (i, i + 1))
        d, c = (point(j, 0.0052, 0.0036) for j in (i, i + 1))
        mb.add_quad(a, b, c, d, SATIN)
        mb.add_triangle(d, c, point(0, 0.0, 0.0046), SATIN)


def _carrier(mb, sign, van, pressing):
    forward = sign > 0
    curved = forward and van
    # Narrow the delivery rim inside its two grille bars (|Y| >= .2281).
    x = (2.404 if curved else 2.399) if forward else 2.395
    width = 0.225 if curved else 0.228

    def ring(depth, w, lo, hi):
        return [(sign * (x - depth), sign * y, z) for y, z in
                ((-w, lo), (w, lo), (w, hi), (-w, hi))]

    face = ring(0.0, 0.222, 0.414, 0.555)
    mb.add_quad(*face, PLATE, uvs=((0., 0.), (1., 0.), (1., 1.), (0., 1.)))
    # Seat the lip on a narrow return and a stepped injection-moulded edge.
    # The inside return is 9 mm behind the lettering and faces the bumper.
    if curved:
        mount = (0.191, 0.423, 0.472)
    elif forward:
        mount = (0.199, 0.511, 0.551)  # clear the lower intake on all six fascias
    else:
        mount = (0.211, 0.419, 0.550)
    last = face
    for depth, w, lo, hi, mat in (
        (0.0013, 0.2233, 0.4127, 0.5563, SATIN),
        (0.0032, 0.2233, 0.4127, 0.5563, SATIN),
        (0.0032, 0.2245, 0.4115, 0.5575, BLACK),
        (0.0051, width, 0.4090, 0.5600, BLACK),
        (0.0090, width, 0.4090, 0.5600, BLACK),
        (0.0090, *mount, BLACK),
    ):
        outer = ring(depth, w, lo, hi)
        for i in range(4):
            mb.add_quad(last[i-1], outer[i-1], outer[i], last[i], mat)
        last = outer

    # The passenger vehicles have flat central bumper faces. The R20 rear
    # pressing ends 12 mm earlier, ahead of its double rear cargo doors.
    base = 2.357 if forward else (2.355 if van else 2.367)
    contact = ring(x - base, *mount)
    segments = 0
    for i in range(4):
        a, b = last[i-1], last[i]
        path = _contact(pressing, a, b) if curved else [contact[i-1], contact[i]]
        for p, q in zip(path, path[1:]):
            mb.add_triangle(a, p, q, BLACK)
            segments += 1
        mb.add_triangle(a, path[-1], b, BLACK)
    for y in (-0.15, 0.15):
        for z in (0.431, 0.539):
            _head(mb, sign, x, y, z)
    return dict(face_x_m=sign * x, contact_edges=segments, half_width_m=width)


def _body(root, spec, original):
    mid = spec["id"]
    van = mid.startswith("R18_Delivery_")
    source = (root / spec["obj_path"]).read_text("utf8")
    remove = original.copy()
    mb = MeshBuilder(mid)
    _retain(mb, source, remove)
    if any(remove.values()) or PLATE in mb._faces_by_mat:
        raise ValueError("Unexpected R12 registration assembly on " + mid)
    base = mb.triangle_count
    front = _carrier(mb, 1, van, _pressing(mb) if van else None)
    rear = _carrier(mb, -1, van, None)
    if set(mb.materials_used) != set(spec["materials"]):
        raise ValueError("Vehicle material slots changed on " + mid)
    mb._faces_by_mat = {key: mb._faces_by_mat[key] for key in spec["materials"]}
    rel = f"meshes/{mid}_r69_plate.obj"
    mb.export_obj(root / rel)
    spec.update(obj_path=rel)
    return dict(front=front, rear=rear, removed=sum(original.values()),
                added=mb.triangle_count - base, opaque_faces=mb.triangle_count)


def finish_platefit(scene, folder):
    if scene.get("r69_platefit") or not scene.get("r67_carwindows"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    models = scene["r67_carwindows"]["models"]
    if len(models) != 9 or any(c["id"] == "PlateFit" for c in scene["cameras"]):
        raise ValueError("Expected R67 vehicle bodies and a free PlateFit camera")
    original = _original()
    changes = {}
    for mid in models:
        changes[mid] = _body(root, specs[mid], original)
        if mid not in scene.setdefault("r69_meshes", []):
            scene["r69_meshes"].append(mid)
    ref = next(c for c in scene["cameras"] if c["id"] == "CarWindow")
    car = next(v for v in scene["props"] if v["id"] == ref["focus_id"])
    angle = radians(car["bearing_deg"])
    e, n = car["position_en_m"][:2]
    fwd, right = 3.47, 0.69
    eye = [e + fwd * sin(angle) + right * cos(angle), n + fwd * cos(angle) - right * sin(angle), 0.0]
    look = degrees(atan2(-right, 2.399 - fwd))
    scene["cameras"].append(dict(
        ref, id="PlateFit", position_en_m=eye, height_above_surface_m=0.702,
        bearing_deg=(car["bearing_deg"] + look) % 360., pitch_deg=-8.1, hfov_deg=47.6,
        description="Silver saloon front sample, rolled edge and the gap to the intake",
    ))
    scene["r69_platefit"] = dict(models=changes, mount_recess_m=0.009, estimated=True)
