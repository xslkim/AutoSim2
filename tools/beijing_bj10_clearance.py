"""Read-only CPU screening of the BJ09 H02/F01 failure corridors, in metres.

These are in-cell samples, not a substitute for the joined Blender and UE checks.
Use the same lateral and vertical offsets as beijing_bj08_join.check. Intersect
the actual faces, not a car's bounding box or the envelope of the whole batch.
"""
import ast
import json
from pathlib import Path

import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
JOBS = {"shangdi-five", "nanyuan-brt"}


def _paths(job, folder):
    if job == "shangdi-five":
        # Eastern end of the BJ09 trial route belongs to the adjacent H06.
        return {"sd4": np.array([[-13057.211, 14049.503], [-13000., 14073.862]])}
    ticket = json.loads((folder / "assignment.json").read_bytes())
    source = ROOT / ticket["code_dir"] / "street.py"
    tree = ast.parse(source.read_text(encoding="utf-8-sig"))
    names = ("WY_STATIONS", "CX_EAST_SERVICE")
    values = {}
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            key = getattr(node.targets[0] if isinstance(node, ast.Assign) else node.target, "id", "")
            if key in names:
                values[key] = ast.literal_eval(node.value)
    if len(values) != len(names):
        raise ValueError("F01 needs WY_STATIONS and CX_EAST_SERVICE numeric tables in street.py")
    return _east_routes(*[values[name] for name in names])


def _east_routes(ys, axis_x):
    y, x = np.asarray(ys, dtype=float), np.asarray(axis_x, dtype=float)
    if (x.ndim != 1 or x.shape != y.shape or len(x) < 2 or not np.isfinite([x, y]).all()
            or np.any(np.diff(y) <= 0) or y[0] > -10510 or y[-1] != -10000 or abs(x[-1] + 5174.8) > .02):
        raise ValueError("F01 invalid east service axis or north seam")
    stations = np.r_[-10510., y[y > -10510.]]
    axis = np.column_stack((np.interp(stations, y, x), stations))
    return {"axis": axis, "lane": axis - [1.30, 0.]}


def _rays(path, job):
    ground, body = [], []
    for a, b in zip(path, path[1:]):
        delta = b - a
        length = np.linalg.norm(delta)
        right = np.array([delta[1], -delta[0]]) / length
        for across in (-1.05, -.8, 0., .8, 1.05):
            start = a + across * right
            # Clip each ray just inside this core, never requiring a neighbour.
            k, edge = (0, -13000.) if job == "shangdi-five" else (1, -10000.)
            distance = min(1., (edge - .005 - start[k]) / delta[k])
            end = start + distance * delta
            for x, y in np.linspace(start, end, int(np.ceil(length / .5)) + 1):
                ground.append([[x, y, .30], [x, y, -.30]])
            for z in (.18, .78, 1.88):
                body.append([[*start, z], [*end, z]])
    return np.array(ground + body), len(ground)


def _intersections(core, rays):
    """Broad-phase AABB query, then plane intersection inside each projected face."""
    tree = sh.STRtree(sh.box(*rays[:, :, :2].min(axis=1).T, *rays[:, :, :2].max(axis=1).T))
    minimum, maximum = rays.min(axis=(0, 1)), rays.max(axis=(0, 1))
    data = json.loads((core / "section.json").read_bytes())
    for row in data["batches"]:
        with np.load(core / row["file"]) as mesh:
            v = mesh["verts"].reshape(-1, 3)[mesh["loops"]]
            start, count = mesh["loop_starts"], mesh["loop_totals"]
        lo, hi = np.minimum.reduceat(v, start, axis=0), np.maximum.reduceat(v, start, axis=0)
        keep = np.all((hi >= minimum) & (lo <= maximum), axis=1)
        for n in np.unique(count[keep]):
            faces = np.flatnonzero(keep & (count == n))
            face, ray = tree.query(sh.box(*lo[faces, :2].T, *hi[faces, :2].T))
            if not len(face):
                continue
            polys = v[start[faces, None] + np.arange(n)].astype(float)
            p = polys - polys[:, :1]
            normals = np.cross(p, np.roll(p, -1, axis=1)).sum(axis=1)
            origin = rays[ray, 0]
            direction = rays[ray, 1] - origin
            denom = (direction * normals[face]).sum(axis=1)
            numer = ((polys[face, 0] - origin) * normals[face]).sum(axis=1)
            t = np.divide(numer, denom, out=np.full_like(numer, np.inf), where=np.abs(denom) > 1e-12)
            use = (t >= 0) & (t <= 1)
            if not use.any():
                continue
            f, r = face[use], ray[use]
            hits = origin[use] + t[use, None] * direction[use]
            # Dropping the dominant normal component also handles vertical walls.
            dims = (np.argmax(abs(normals), axis=1)[:, None] + [1, 2]) % 3
            shapes = sh.polygons(np.take_along_axis(polys, dims[:, None, :], axis=2))
            xy = np.take_along_axis(hits, dims[f], axis=1)
            inside = sh.intersects_xy(shapes[f], xy[:, 0], xy[:, 1])
            yield row["name"], r[inside], t[use][inside]


def _scan(job, core, paths):
    probes = {name: _rays(path, job) for name, path in paths.items()}
    rays = np.concatenate([p[0] for p in probes.values()])
    distances = np.full((2, len(rays)), np.inf)
    names = np.full((2, len(rays)), "gap", dtype=object)
    for batch, ray, t in _intersections(core, rays):
        i = int(batch.endswith("_traffic"))
        closer = t < distances[i, ray]
        names[i, ray[closer]] = batch
        np.minimum.at(distances[i], ray, t)
    report = dict(job=job, issues=[], checks={})
    offset = 0
    for name, (casts, ground) in probes.items():
        indices = np.arange(offset, offset + len(casts))
        offset += len(casts)
        for mode in ("fixed", "traffic"):
            which = 0 if mode == "fixed" else distances[:, indices].argmin(axis=0)
            t, owner = distances[which, indices], names[which, indices]
            bad = np.flatnonzero(abs(.30 - .60 * t[:ground]) > .04)
            hits = ground + np.flatnonzero(np.isfinite(t[ground:]))

            def example(i):
                p, q = casts[i]
                return [owner[i], *np.round(p + (q - p) * (t[i] if np.isfinite(t[i]) else 0.), 3).tolist()]

            label = name + "_" + mode
            # F01 centre straddles the motor/bicycle split; only its fixed test
            # blocks release. The -1.30 m motor path must also clear parked cars.
            required = not (name == "axis" and mode == "traffic")
            report["checks"][label] = dict(required=required, ground=ground, body=len(casts)-ground,
                bad=len(bad), hits=len(hits), examples=[example(i) for i in bad[:5]],
                obstructions=[example(i) for i in hits[:5]])
            if required and (len(bad) or len(hits)):
                report["issues"].append(f"{label}: ground={len(bad)}, body={len(hits)}")
    return report


def check(job: str, model_dir: Path) -> dict:
    if job not in JOBS:
        return dict(job=job, issues=[], checks={})
    folder = Path(model_dir)
    return _scan(job, folder / "core", _paths(job, folder))
