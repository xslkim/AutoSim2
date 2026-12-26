"""Only the seven shared bicycles beside the Hongda name board.

The warm rim nearest the street sign follows P02b. The parking positions,
steering angles, finishes, and two incidental basket contents are estimates.
Individual parts come from the project's own generated Blender cycle. Its
shared LODs, the plaza racks, and every R13_Bay asset remain unmodified.
"""

from collections import Counter
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r10_hongda import HD_BRG, ORIGIN, _line_point
from .a1_r13_cycles import _pipe
from .a1_r13_mall import _retain
from .a1_r27_coach import _append

# R17 slot, HD chainage and rightward offset, yaw deviation, steering, seat
# adjustment, crank rotation, basket, frame and wheel finish. Empty bay 3 is
# deliberate. Keep the tyres on the plaza side of the tactile strip.
_BIKES = (
    (0, 23.48, 14.102, 9.0, -13.0, 0.027, 28.0, 1, "ink", "taxi"),
    (1, 24.37, 14.046, -6.0, 8.0, -0.021, -31.0, 0, "sea", "sea"),
    (2, 25.41, 14.083, 13.0, 10.0, 0.012, 66.0, 2, "azure", "silver"),
    (4, 26.92, 13.877, 11.0, -12.0, -0.033, 10.0, 3, "sea", "silver"),
    (5, 27.82, 13.803, -5.0, -8.0, 0.046, 51.0, 1, "taxi", "taxi"),
    (6, 28.86, 13.784, -9.0, 16.0, -0.012, -52.0, 2, "ink", "azure"),
    (7, 29.64, 13.706, 5.0, 4.0, 0.023, 8.0, 0, "sea", "sea"),
)
_BLACK = "r13_graphite"
_METAL = "r13_alloy"
_RIM = "r30_basket_steel"


def _coatings(scene, root):
    """Shared scuffed clear-coat texture. Preserve the original colour family."""
    rng = np.random.default_rng(30027)
    n = 512

    def grid(w, h):
        field = rng.standard_normal((h, w), dtype=np.float32)
        return np.asarray(Image.fromarray(field).resize((n, n), Image.Resampling.BICUBIC))

    speckle = grid(n, n)
    rubbed = grid(13, 27)
    marks = np.clip((grid(58, 471) + 0.54 * speckle + 0.66 * rubbed - 2.37) * 1.7, 0, 1)
    grit = np.clip(speckle - 1.86, 0, 1)
    diffuse = 243.0 + 3.0 * speckle + 5.0 * rubbed - 63.0 * marks - 38.0 * grit
    rough = 0.421 + 0.025 * speckle + 0.048 * rubbed + 0.278 * marks + 0.163 * grit

    def store(name, q, color):
        rgb = np.repeat(np.clip(np.rint(q), 0, 255).astype("uint8")[..., None], 3, axis=2)
        path = f"textures/{name}.png"
        (root / path).parent.mkdir(exist_ok=True)
        Image.fromarray(rgb).save(root / path, compress_level=1)
        scene["textures"].append(dict(id=name, path=path, srgb=color, source="generated"))
        return name

    base = store("r30_bicycle_enamel", diffuse, True)
    finish = store("r30_bicycle_rough", rough * 255.0, False)
    # Shallow pits in the enamel. Wrap the finite differences at the UV seam.
    height = .008 * rubbed - .052 * marks - .023 * grit + .003 * speckle
    dx, dy = (np.roll(height, 1, axis) - np.roll(height, -1, axis) for axis in (1, 0))
    normals = np.stack((dx, dy, np.ones_like(dx)), axis=2)
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)
    normal = "r30_bicycle_nrm"
    path = f"textures/{normal}.png"
    Image.fromarray(np.rint(127.5 * (normals + 1.)).astype("uint8")).save(root / path)
    scene["textures"].append(dict(id=normal, path=path, srgb=False, source="generated"))
    mat = scene["materials"]
    for name in ("taxi", "ink", "sea", "silver", "azure", "basket_steel"):
        source = mat[_BLACK if name == "basket_steel" else "r13_" + name]
        rgb = (0.284, 0.307, 0.311) if name == "basket_steel" else source["base_color"]
        tint = [((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        mat["r30_" + name] = dict(
            source,
            base_color=[1.0] * 3,
            texture_id=base,
            normal_texture_id=normal,
            roughness_texture_id=finish,
            texture_tint_linear=tint,
            uv_scale=[1.8, 1.8],
        )


def _parts(src):
    """Find disconnected tube, hoop and casting islands in the Blender OBJ.
    A pointwise cut would tear the control cables and split the basket rim.
    """
    v = np.asarray(src._verts)
    parent = list(range(len(v)))

    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for group in src._faces_by_mat.values():
        for tri in group:
            a, b, c = [i - 1 for i, _, _ in tri]
            parent[root(b)] = root(a)
            parent[root(c)] = root(a)
    islands = {}
    for i in range(len(v)):
        islands.setdefault(root(i), []).append(i)
    parts = {}
    for ix in islands.values():
        a, b, c = v[ix].min(0)
        x, y, z = v[ix].max(0)
        if a > 0.142:
            if a > 0.687 and c > 0.794 and z < 0.906:
                tag = "plate"
            elif a > 0.402 and c > 0.694 and z < 0.94:
                tag = "basket"
            elif a > 0.27 and x < 0.807 and c > 0.043 and z < 0.578 and len(ix) == 384:
                tag = "front_rim"
            else:
                tag = "fork"
        elif x < -0.14 and c > 0.786:
            tag = "saddle"
        elif a < -0.21 and x < -0.17 and 0.61 < c < 0.72 and z > 0.79:
            tag = "seat_post"
        elif (
            a > -0.261
            and x < 0.1
            and (b > 0.079 or y < -0.079)
            and 0.185 < c
            and z < 0.438
            and (c < 0.244 or z > 0.371)
        ):
            side = "left" if b > 0 else "right"
            tag = "crank" if c < 0.305 < z else side
        elif a < -0.804 and x < -0.272 and c > 0.043 and z < 0.578 and len(ix) == 384:
            tag = "rear_rim"
        else:
            tag = "fixed"
        parts.setdefault(tag, []).extend(ix)
    if len(parts["plate"]) < 32 or len(parts["front_rim"]) != 384 or len(parts["rear_rim"]) != 384:
        raise ValueError("Unexpected shared bicycle source")
    return parts


def _contents(p, idx):
    # A single folded kraft bag behind the wire, and a rolled knitted scarf
    # in a different basket. Leave the other five bikes empty.
    if idx == 2:
        bag = "r18_kraft"
        p.shell(
            bag,
            [
                (0.708, 0.528, 0.024, 0.057, 0.079),
                (0.733, 0.528, 0.024, 0.068, 0.085),
                (0.843, 0.534, 0.018, 0.074, 0.084),
                (0.891, 0.535, 0.026, 0.062, 0.079),
                (0.904, 0.541, 0.022, 0.034, 0.076),
            ],
            12,
            0.32,
        )
        for s in (-1, 1):
            x = 0.54 + s * 0.019
            _pipe(
                p,
                bag,
                [
                    (x, -0.021, 0.897),
                    (x, -0.017, 0.935),
                    (x, 0.0, 0.943),
                    (x, 0.053, 0.94),
                    (x, 0.065, 0.926),
                    (x, 0.067, 0.896),
                ],
                0.003,
                6,
            )
        p.box(0.54, 0.022, 0.894, 0.073, 0.156, 0.009, "r18_oat")
    if idx == 6:
        for k in range(3):
            x = 0.529 + 0.057 * (k % 2)
            z = 0.754 + k * 0.032
            p.oval("r18_rust", x, 0.027, z, 0.066, 0.096, 0.046, 12)
        for j in range(3):
            p.link(
                "r18_oat", (0.502 + j * 0.01, -0.032, 0.837), (0.508 + j * 0.01, 0.046, 0.855), 0.003, n=6
            )


def _basket_parts(idx, style):
    p = _Part(MeshBuilder(), (0.0, 0.0), 0.0, 90.0)

    def panel(lo, hi, w, mat, extra=0.0):
        def pt(y, z):
            return 0.679 + 0.1615 * (z - 0.702) + extra, y, z

        p.mb.add_quad(pt(-w, lo), pt(w, lo), pt(w, hi), pt(-w, hi), mat)

    if style == 1:
        # Recessed reflector strips and a pair of small fasteners.
        panel(0.794, 0.879, 0.108, _BLACK, 0.009)
        panel(0.802, 0.87, 0.098, "cycle_frame", 0.011)
        panel(0.822, 0.839, 0.084, "r13_chalk", 0.014)
        for y in (-0.089, 0.089):
            p.link(_METAL, (0.71, y, 0.851), (0.723, y, 0.851), 0.004, n=7)
    elif style == 2:
        # Moulded lower box and open upper rail instead of another chevron.
        rim = []
        for z, x, a, b in (
            (0.707, 0.557, 0.125, 0.159),
            (0.723, 0.558, 0.129, 0.164),
            (0.784, 0.56, 0.138, 0.18),
            (0.792, 0.56, 0.14, 0.181),
            (0.792, 0.56, 0.134, 0.175),
            (0.708, 0.557, 0.119, 0.153),
        ):
            edges = (
                (a, b - 0.032),
                (a - 0.026, b),
                (-a + 0.026, b),
                (-a, b - 0.032),
                (-a, -b + 0.032),
                (-a + 0.026, -b),
                (a - 0.026, -b),
                (a, -b + 0.032),
            )
            rim.append([(x + u, v, z) for u, v in edges])
        p.mb.add_loft(rim, _RIM, closed_u=True)
        panel(0.729, 0.772, 0.104, _BLACK, 0.016)
        for y in (-0.073, 0.061):
            p.box(0.707, y, 0.736, 0.01, 0.034, 0.028, "r13_honey")
    elif style == 3:
        for y in (-0.072, 0.072):
            p.link(_METAL, (0.688, y, 0.71), (0.721, y, 0.924), 0.005, n=6)
        panel(0.796, 0.836, 0.119, _BLACK, 0.007)
        panel(0.801, 0.832, 0.076, "r13_chalk", 0.009)
    # A few short, polished patches at the rolled edge where locks rub.
    for j in range(1 + idx % 3):
        y = -0.12 + ((j * 7 + idx * 5) % 16) * 0.013
        p.link(_METAL, (0.7153, y, 0.927), (0.7153, y + 0.019 + 0.01 * j, 0.927), 0.0066, n=8)
    _contents(p, idx)
    return p.mb


def _rotation(axis, t):
    x, y, z = np.array(axis) / np.linalg.norm(axis)
    s = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
    a = radians(t)
    return np.eye(3) + sin(a) * s + (1.0 - cos(a)) * (s @ s)


def _cycle(src, parts, row):
    idx, t, off, yaw, turn, lift, phase, style, paint, rim = row
    name = f"R30_HongdaBike_{idx}"
    mb = MeshBuilder(name)
    v = np.array(src._verts)
    point = np.array([0.38, 0.0, 0.623])
    steer = _rotation((-0.102, 0.0, 0.335), turn)
    move = point - steer @ point
    # Keep the lowest point on the front tyre at kerb height after the
    # rotation around the actual inclined headset axis.
    front = v[parts["fork"]] @ steer.T + move
    move[2] -= front[:, 2].min()
    width, height, sweep = (
        (1.0, 1.0, 0.0),
        (0.937, 0.841, 0.01),
        (1.053, 1.053, -0.007),
        (0.972, 0.934, -0.019),
    )[style]
    shape = np.array([[1.0, 0.0, sweep / 0.226], [0.0, width, 0.0], [0.0, 0.0, height]])
    foot = np.array([0.557, 0.0, 0.705])
    basket = steer @ shape, move + steer @ (foot - shape @ foot)
    crank = _rotation((0.0, 1.0, 0.0), phase)
    axle = np.array([-0.08, 0.0, 0.305])
    slide = np.array([-0.265 * lift, 0.0, lift])
    post = np.eye(3)
    post[:, 2] += slide / 0.142
    identity = np.eye(3)
    static = identity, np.zeros(3)
    transforms = {
        "fixed": static,
        "rear_rim": static,
        "fork": (steer, move),
        "front_rim": (steer, move),
        "plate": basket,
        "basket": basket,
        "saddle": (identity, slide),
        "seat_post": (post, -slide * 0.710 / 0.142),
        "crank": (crank, axle - crank @ axle),
    }
    for sign, side in ((1, "left"), (-1, "right")):
        center = np.array([-0.123 * sign, 0.0, 0.094 * sign])
        transforms[side] = (identity, crank @ center - center)
    labels = [None] * len(v)
    for tag, ix in parts.items():
        a, b = transforms[tag]
        v[ix] = v[ix] @ a.T + b
        for j in ix:
            labels[j] = tag
    mb._verts = list(map(tuple, v.tolist()))
    mb._uvs = list(src._uvs)
    normals = np.asarray(src._normals)
    normal_ids = {}
    # One normal may be shared by several independent components. Apply
    # inverse transpose per part rather than modifying the Blender source.
    for key, group in src._faces_by_mat.items():
        for tri in group:
            tag = labels[tri[0][0] - 1]
            if tag == "plate" and style:
                continue
            mat = key
            if tag in ("front_rim", "rear_rim") and key == "cycle_frame":
                mat = "r30_" + rim
            if tag == "basket" and key == "cycle_charcoal" and style == 2:
                mat = _RIM
            if tag not in normal_ids:
                nn = normals @ np.linalg.inv(transforms[tag][0])
                nn /= np.linalg.norm(nn, axis=1, keepdims=True)
                normal_ids[tag] = (nn, {})
            nn, memo = normal_ids[tag]
            corners = []
            for i, u, n in tri:
                if n not in memo:
                    mb._normals.append(tuple(nn[n - 1].tolist()))
                    memo[n] = len(mb._normals)
                corners.append((i, u, memo[n]))
            mb._faces_by_mat.setdefault(mat, []).append(tuple(corners))
    extra = _basket_parts(idx, style)
    a, b = basket
    extra._verts = list(map(tuple, (np.asarray(extra._verts) @ a.T + b).tolist()))
    normals = np.asarray(extra._normals) @ np.linalg.inv(a)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    extra._normals = list(map(tuple, normals.tolist()))
    _append(mb, extra)
    if not np.isfinite(v).all() or abs(v[:, 2].min()) > 1.0e-5:
        raise ValueError(f"Invalid R30 bicycle geometry: {name}")
    return mb


def _apron(scene, root):
    """Close the two gaps between the R10 kerb walk and plaza edge. Use
    its actual 3 m chords, plus the existing station-side brick UV frame.
    The original terrain in these strips is 205 mm below the back tyres.
    """
    from .a1_r15_stone import WALK, _uv
    from .a1_r28_hongda import _offset

    mb = MeshBuilder("R30_BikeApron")

    def outer(t):
        return _offset(t, 1.0) + 4.52

    def patch(begin, end, limit, z):
        breaks = [begin] + [float(t) for t in range(21, 59, 3) if begin < t < end] + [end]
        for a, b in zip(breaks, breaks[1:]):
            u, v = outer(a), outer(b)
            if v >= limit:
                continue
            if u >= limit:
                a += (b - a) * (u - limit) / (u - v)
                points = ((a, limit), (b, limit), (b, v))
            else:
                points = ((a, limit), (b, limit), (b, v), (a, u))
            pts = [(*_line_point(ORIGIN, HD_BRG, t, r), z) for t, r in points]
            add = mb.add_triangle if len(pts) == 3 else mb.add_quad
            add(*pts, WALK, uvs=tuple(_uv(WALK, pts)))

    patch(21.0, 34.815, 14.50, 0.16)
    # Beyond the plaza keep the 158 mm datum of the adjoining R10 apron.
    patch(45.0, 48.865, 10.68, 0.158)
    patch(48.865, 58.0, 14.50, 0.158)
    rel = f"meshes/{mb.name}.obj"
    mb.export_obj(root / rel)
    scene["custom_meshes"].append(
        dict(id=mb.name, obj_path=rel, materials=mb.materials_used, category="prop", source="generated")
    )
    template = next(p for p in scene["props"] if p.get("mesh_id") == "beijing_guardrails")
    scene["props"].append(
        dict(template, id=mb.name, mesh_id=mb.name, material=WALK, material_overrides={}, tags=[mb.name])
    )
    scene.setdefault("r30_meshes", []).append(mb.name)
    scene.setdefault("r09_import_normals", []).append(mb.name)


def finish_bikes(scene, folder):
    """Rebind just the Hongda row. The other R17 curb rows stay shared."""
    root = Path(folder)
    specs = {s["id"]: s for s in scene["custom_meshes"]}
    if "R30_HongdaBike_0" in specs:
        return
    actors = {p["id"]: p for p in scene["props"]}
    src = MeshBuilder()
    _retain(src, (root / specs["A1_Cycle_LOD0"]["obj_path"]).read_text(encoding="utf8"), Counter())
    parts = _parts(src)
    _coatings(scene, root)
    _apron(scene, root)
    for row in _BIKES:
        idx, t, off, yaw, _, _, _, _, paint, _ = row
        actor = actors[f"R17_Curb_1_{idx}"]
        if actor["mesh_id"] != "A1_Cycle_LOD0":
            raise ValueError("Expected unchanged R17 Hongda bicycle")
        mesh = _cycle(src, parts, row)
        if set(mesh.materials_used) - scene["materials"].keys():
            raise ValueError("Missing R30 cycle material")
        rel = f"meshes/{mesh.name}.obj"
        mesh.export_obj(root / rel)
        scene["custom_meshes"].append(
            dict(
                id=mesh.name,
                obj_path=rel,
                category="prop",
                materials=mesh.materials_used,
                source="generated",
            )
        )
        position = _line_point(ORIGIN, HD_BRG, t, off)
        actor.update(
            mesh_id=mesh.name,
            position_en_m=[*position, 0.16],
            bearing_deg=HD_BRG - 90.0 + yaw,
            material_overrides=dict(actor["material_overrides"], cycle_frame="r30_" + paint),
        )
        for key in ("r30_meshes", "r09_import_normals"):
            ids = scene.setdefault(key, [])
            if mesh.name not in ids:
                ids.append(mesh.name)
