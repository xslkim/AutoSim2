"""Light both exposed sides of the western median's winter privet.

The R62 foliage atlas, planting positions and UV charts are procedural.
Only colour, shading normals and the assignment of whole sprays to the
existing shadow components change. No branch, root or leaf is removed.
"""

from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r06_greenery import _point
from .a1_r27_grove import _read, _write
from .a1_r31_rails import _AXES
from .a1_r59_canopy import _axes, _charts
from .a1_r62_privetbank import _LEAF
from .roads_streetscape import RJ_ORIGIN

_MAT = "r70_winter_privet"


def _winter_colour(scene, folder):
    """Retain the exact opacity mask, including the straw in the final cell.

    The old dark tint also multiplied the subsurface colour of the two-sided
    leaf shader. Lift the olive midtones and weather the upper leaves, while
    keeping the lower branches brown and the occasional dry blades dull.
    """
    old = scene["materials"][_LEAF]
    tex = next(t for t in scene["textures"] if t["id"] == old["texture_id"])
    if not (old.get("masked") and old.get("r25_foliage") and tex["srgb"]):
        raise ValueError("Expected the R62 two-sided linear-tint leaf material")
    with Image.open(folder / tex["path"]) as source:
        if source.mode != "RGBA" or source.size != (2048, 1024):
            raise ValueError("Unexpected R62 foliage atlas")
        atlas = np.array(source)
    rise = np.linspace(1.0, 0.0, 512, dtype="f")[:, None]
    # Dry fronts carry more ochre, sheltered sprays retain cool green tips.
    for slot, exposure in enumerate((0.29, 0.63, 0.12, 0.46, 0.16, 0.81, 0.95)):
        i, j = divmod(slot, 4)
        crop = atlas[512 * i : 512 * (i + 1), 512 * j : 512 * (j + 1), :3]
        rgb = crop.astype("f")
        leaf = np.clip((rgb[:, :, 1] - rgb[:, :, 0] + 15.0) / 19.0, 0.16, 1.0)
        light = (0.57 + 0.43 * rise) * leaf
        add = np.array(
            [14.0 + 12.0 * exposure, 18.0 - 3.0 * exposure, 11.0 - 5.0 * exposure],
            dtype="f",
        )
        # Use a shoulder on the brightest leaflets instead of clipping the
        # fine veins. Transparent padding receives the same mip treatment.
        gain = np.maximum(0.0, 1.0 - rgb / 149.0)
        tint = rgb + (light[:, :, None] * (add + rgb * 0.29) + 4.5) * gain
        crop[:] = np.rint(tint).clip(0, 255).astype(np.uint8)
    rel = f"textures/{_MAT}.png"
    Image.fromarray(atlas).save(folder / rel, compress_level=2)
    scene["textures"].append(dict(tex, id=_MAT, path=rel))
    scene["materials"][_MAT] = dict(
        old,
        texture_id=_MAT,
        texture_tint_linear=[1.065, 1.035, 1.013],
        specular=0.163,
        roughness=0.821,
    )


def _surface(points, row=0., soil=0.):
    """Orient the lighting lobe around the clipped sides, not a fixed view.

    In the two-sided foliage shader the back face negates the imported
    normal. Upward normals on every folded card thus shade nearly half of
    the exposed skirt as if it faced the ground. Estimate the rounded
    envelope at each face and use its alignment with the original winding.
    """
    a, b, c = points.transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    centre = points.mean(1)
    s, r = ((centre[:, :2] - RJ_ORIGIN) @ _AXES).T
    r = r - row
    # The two rows are approximately 0.34 m either side of the centre.
    # Above the shoulders the lobe rolls gradually towards the sky.
    lift = np.clip((centre[:, 2] - soil - 0.28) * 2.3, 0.10, 1.0)
    outward = np.tanh(r * 2.7) * (1.0 - 0.42 * lift)
    # Derivative of the R60 pruning line, independent on the two rows.
    slope = -0.046 * 1.353 * np.cos(1.353 * s) - 0.035 * 0.422 * np.cos(
        0.422 * s + np.sign(r)
    )
    horizontal = np.column_stack((slope, outward)) @ _AXES.T
    lobe = np.column_stack((horizontal, 0.51 + 0.65 * lift))
    lobe /= np.linalg.norm(lobe, axis=1, keepdims=True)
    side = lobe.copy()
    side[:, :2] *= 1.24
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    facing = np.sum(normal * side, axis=1, keepdims=True)
    # On nearly edge-on folds blend through the geometric normal, favouring
    # the original upward-facing tips over an abrupt front/back change.
    result = 0.27 * normal + np.tanh(4.1 * (facing + 0.15)) * lobe
    result /= np.linalg.norm(result, axis=1, keepdims=True)
    if not np.isfinite(result).all() or np.min((result * normal).sum(1)) < 0.19:
        raise ValueError("Privet shading normal crossed its face")
    return result


def _intervals(lo, hi, mass, count, sun, axis):
    """Optimise the boundaries of oblique strips at a fixed draw count.

    Sort whole UV charts by their bounding-box centres. A prefix of k
    strips ending at j chooses its best previous break i from the preceding
    row of the dynamic program. Limit the work window to twice the average
    strip length and reject small slivers. The objective penalises large
    light-space bounds and excessive triangle concentration.
    """
    order = np.argsort((lo + hi) @ axis, kind="stable")
    n = len(order)
    width = 2 * (n // count) + 1
    column = np.arange(width)
    ends = np.arange(n)[:, None] + column
    ids = order[ends.clip(max=n - 1)]
    span = np.maximum.accumulate(hi[ids], axis=1) - np.minimum.accumulate(
        lo[ids], axis=1
    )
    area = np.prod(span @ sun + 0.25, axis=-1)
    fraction = np.cumsum(mass[ids], axis=1) / (mass.sum() / count)
    score = area**3 * (0.44 + 0.56 * fraction) + 0.47 * (fraction - 1.0) ** 2
    score[(ends >= n) | (fraction > 1.8) | (fraction < 0.38)] = np.inf
    row = np.arange(n + 1)
    start = row[:, None] - 1 - column
    cost = score[start.clip(min=0), column]
    cost[start < 0] = np.inf
    previous = []
    totals = np.full(n + 1, np.inf)
    totals[0] = 0.0
    for _ in range(count):
        value = totals[start.clip(min=0)] + cost
        best = value.argmin(axis=1)
        totals = value[row, best]
        previous.append(start[row, best])
    if not np.isfinite(totals[-1]):
        return np.inf, None
    owner = np.empty(n, dtype=int)
    end = n
    for k in reversed(range(count)):
        left = previous[k][end]
        owner[order[left:end]] = k
        end = left
    if end or len(np.unique(owner)) != count:
        raise ValueError("Incomplete privet strip coverage")
    return float(totals[-1]), owner


def _strips(fields, points, tri, count, sun):
    """Search oblique axes near the winter sun's horizontal image axis."""
    chart = _charts(fields, tri)
    mass = np.bincount(chart)
    low = np.full((len(mass), 3), np.inf)
    high = -low.copy()
    np.minimum.at(low, chart, points.min(axis=1))
    np.maximum.at(high, chart, points.max(axis=1))
    best, owner, direction = np.inf, None, None
    for degrees in range(-9, 19, 3):
        angle = np.radians(degrees)
        axis = np.array([np.cos(angle), np.sin(angle), 0.0])
        cost, labels = _intervals(low, high, mass, count, sun, axis)
        if cost < best:
            best, owner, direction = cost, labels, degrees
    if owner is None:
        raise ValueError("Cannot fit the existing privet draw budget")
    return owner[chart], direction


def _load(folder, specs, actors, names):
    fields = [["v 0 0 0"], [None], [None]]
    faces = []
    for mid in names:
        spec, actor = specs[mid], actors[mid]
        if (
            spec["materials"] != [_LEAF]
            or not actor["cast_shadow"]
            or actor.get("material_overrides")
            or actor["position_en_m"] != [0.0, 0.0, 0.0]
            or actor["bearing_deg"] != 90.0
            or actor["size_m"] != [1.0, 1.0, 1.0]
            or actor["pitch_deg"]
            or actor["roll_deg"]
        ):
            raise ValueError("R62 privet actor changed: " + mid)
        raw, _, g = _read(folder / spec["obj_path"])
        if list(g) != [_LEAF]:
            raise ValueError("Unexpected privet material groups")
        tri = g[_LEAF].copy()
        for k in (0, 1):
            tri[:, :, k] += len(fields[k]) - 1
            fields[k].extend(raw[k][1:])
        faces.append(tri)
    return fields, faces


def _batch(scene, folder, specs, actors, names, sun):
    fields, faces = _load(folder, specs, actors, names)
    tri = np.concatenate(faces)
    verts = np.asarray([q[2:].split() for q in fields[0]], float) * 0.01
    p = verts[tri[:, :, 0]]
    normal = _surface(p)
    fields[2].extend("vn %.6f %.6f %.6f" % tuple(row) for row in normal)
    tri[:, :, 2] = np.arange(1, len(tri) + 1)[:, None]
    targets = [tri]
    audit = {}
    if len(names) > 1:
        label, degrees = _strips(fields, p, tri, len(names), sun)
        targets = [tri[label == i] for i in range(len(names))]

        def bounds(buckets):
            span = np.array([np.ptp(verts[g[:, :, 0]], axis=(0, 1)) for g in buckets])
            return np.prod(span @ sun + 0.25, axis=1)

        before, after = bounds(faces), bounds(targets)
        # Keep R62's original grouping if a different day/night lighting
        # preset would make the measured rectangle sum or peak worse.
        if after.sum() >= before.sum() or after.max() >= before.max():
            targets = np.split(tri, np.cumsum([len(f) for f in faces])[:-1])
            degrees, after = None, before
        audit = dict(
            axis_deg=degrees,
            original_m2=before.round(4).tolist(),
            revised_m2=after.round(4).tolist(),
        )
    total = 0
    for mid, target in zip(names, targets):
        path = f"meshes/{mid}_r70_privet.obj"
        total += _write(folder / path, mid, fields, {_MAT: target})
        specs[mid].update(obj_path=path, materials=[_MAT])
        actors[mid]["material"] = _MAT
        scene.setdefault("r70_meshes", []).append(mid)
    if total != len(tri):
        raise ValueError("Lost material geometry in the privet")
    return total, audit


def _court_leaves(scene, root, specs):
    """The same atlas is used by the six shaded planters at the plaza.

    Unlike the median the shoots start at the height of the raised soil.
    Keep their silhouette, alpha and vertex positions. Compute the normals
    on the true two-sided folds relative to this planter's own centre.
    """
    keys = {"r69_court_bronze": "r70_court_bronze", _LEAF: "r70_court_olive"}
    palette = scene["materials"]
    for slot, tint in zip(keys.values(), ([1.624, .956, .635], [1.159, 1.218, 1.076])):
        palette[slot] = dict(palette[_MAT], texture_tint_linear=tint)
    shrubs = {a["id"]: a for a in scene["vegetation"]}
    changed = 0
    for mid, data in scene["r69_courtwinter"]["meshes"].items():
        if mid in ("R69_Windward", "R69_CourtWood"):
            continue
        spec = specs[mid]
        actor = shrubs[mid]
        fields, _, groups = _read(root/spec["obj_path"])
        if (set(groups) != set(keys) or actor.get("material_overrides")
                or actor["mesh_id"] != mid or not actor["cast_shadow"]):
            raise ValueError("Unexpected plaza leaf groups on "+mid)
        xyz = np.asarray([v[2:].split() for v in fields[0]], dtype=float)*.01
        charts = {}
        normals = [None]
        for slot, faces in groups.items():
            pts = xyz[faces[:, :, 0]]
            n = _surface(pts, row=28.52, soil=.433)
            offset = len(normals)
            normals.extend("vn %.7f %.7f %.7f" % tuple(v) for v in n)
            faces[:, :, 2] = np.arange(offset, len(normals))[:, None]
            charts[keys[slot]] = faces
        path = "meshes/R70_"+mid+".obj"
        count = _write(root/path, mid, (*fields[:2], normals), charts)
        if count != data["triangles"]:
            raise ValueError("Incomplete plaza leaves")
        spec.update(obj_path=path, materials=list(charts))
        actor["material"] = keys[actor["material"]]
        scene["r70_meshes"].append(mid)
        changed += count
    if changed != 5024:
        raise ValueError("Unexpected planted edge coverage")
    return changed


def finish_privetlight(scene, folder):
    if scene.get("r70_privetlight") or not scene.get("r69_courtwinter"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    actors = {a["mesh_id"]: a for a in scene["vegetation"] if a.get("mesh_id")}
    prev = scene["r62_privetbank"]
    groups = prev["batches"]
    names = [mid for ids in groups.values() for mid in ids]
    if (
        _MAT in scene["materials"]
        or any(c["id"] == "PrivetLight" for c in scene["cameras"])
        or len(set(names)) != len(names)
        or set(names) & set(scene["nanite_meshes"])
        or set(names) - set(scene["r09_import_normals"])
    ):
        raise ValueError("Unexpected R62 foliage pipeline")
    _winter_colour(scene, root)
    _, sun = _axes(scene["lighting"])
    record = {}
    triangles = 0
    for key, ids in groups.items():
        count, change = _batch(scene, root, specs, actors, ids, sun)
        triangles += count
        if change:
            record[key] = change
    if triangles != prev["original"] + prev["additional"]:
        raise ValueError("Incomplete median foliage")
    scene["r70_privetlight"] = dict(
        triangles=triangles,
        components=len(names),
        projected_bounds=record,
        court_triangles=_court_leaves(scene, root, specs),
        alpha_unchanged=True,
    )
    ref = next(c for c in scene["cameras"] if c["id"] == "HedgeLine")
    scene["cameras"].append(
        dict(
            ref,
            id="PrivetLight",
            position_en_m=[*_point(-49.44, 1.68), 0.0],
            height_above_surface_m=1.44,
            bearing_deg=261.65,
            pitch_deg=-12.9,
            hfov_deg=70.5,
            description="West-facing check of the far side of the median and the pruning line",
        )
    )
