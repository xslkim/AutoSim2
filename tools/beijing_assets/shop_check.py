"""Sample straight paths from a storefront window into its display. Local QA only."""
from collections import Counter
from math import sin, cos

import numpy as np

from beijing_assets.storefront import MIN_DEPTH


def _hits(vertices, rays):
    """Nearest y at each (x,z) probe on planar, convex builder faces, in bay space."""
    depth = np.full(len(rays), np.inf)
    a = vertices[0]
    rx = rays[:, 0] - a[0]
    rz = rays[:, 1] - a[2]
    for b, c in zip(vertices[1:-1] - a, vertices[2:] - a):
        det = b[0] * c[2] - b[2] * c[0]
        if abs(det) < 1e-9:
            continue
        u = (rx * c[2] - rz * c[0]) / det
        v = (rz * b[0] - rx * b[2]) / det
        y = a[1] + u * b[1] + v * c[1]
        ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (y >= -.4) & (y < MIN_DEPTH - .002)
        depth[ok] = np.minimum(depth[ok], y[ok])
    return depth


def inspect(ir):
    """Probe 3 columns at 3 shelf heights. A thin mullion should not fail a bay.

    This tests opaque geometry within the shop reveal in the assembled core.
    It does not infer camera occlusion, visual quality, daylight or reflections.
    """
    windows = [w for buf in ir.buffers for w in getattr(buf, "shop_windows", [])]
    if not windows:
        return dict(total=0, blocked=0, windows=[])
    transparent = {"glass", "clear_glass", "facade_glass"}
    opaque = np.array([m["kind"].lower() not in transparent for m in ir.materials])
    nearest = np.full((len(windows), 9), np.inf)
    blockers = np.full(nearest.shape, -1, dtype=int)
    for buf in ir.buffers:
        if not buf.num_faces:
            continue
        verts = np.frombuffer(buf.verts, dtype=np.float32).reshape(-1, 3)
        loops = np.frombuffer(buf.loops, dtype=np.int32)
        starts = np.frombuffer(buf.loop_starts, dtype=np.int32)
        materials = np.frombuffer(buf.mat_indices, dtype=np.int32)
        # First pass on AABBs, once per mesh. Dense vegetation is rejected here.
        points = verts[loops]
        low = np.minimum.reduceat(points, starts, axis=0)
        high = np.maximum.reduceat(points, starts, axis=0)
        solid = opaque[materials]
        for k, w in enumerate(windows):
            origin = np.asarray(w["origin"])
            c, s = cos(w["yaw"]), sin(w["yaw"])
            width = w["width"]
            rays = np.array([(x * width, z) for x in (-.31, .065, .31)
                             for z in (.76, 1.43, 2.10)])
            extent = width * .32 + MIN_DEPTH
            x, y, z = origin
            near = (solid & (low[:, 0] <= x+extent) & (high[:, 0] >= x-extent)
                    & (low[:, 1] <= y+extent) & (high[:, 1] >= y-extent)
                    & (low[:, 2] <= z+2.11) & (high[:, 2] >= z+.75))
            if buf.name == w["batch"]:
                near[w["first"]:w["end"]] = False
            rotation = np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]])
            for i in np.flatnonzero(near):
                face = loops[starts[i]:starts[i]+buf.loop_totals[i]]
                local = (verts[face] - origin) @ rotation
                if local[:, 1].max() < -.4 or local[:, 1].min() > MIN_DEPTH:
                    continue
                depth = _hits(local, rays)
                hit = depth < nearest[k]
                nearest[k, hit] = depth[hit]
                blockers[k, hit] = materials[i]
    rows = []
    for w, distances, ids in zip(windows, nearest, blockers):
        hits = distances[np.isfinite(distances)]
        counts = Counter(ir.materials[i]["name"] for i in ids if i >= 0)
        rows.append(dict(batch=w["batch"], index=w["index"],
                         origin=[round(float(v), 3) for v in w["origin"]],
                         hits=len(hits), tested=9, blocked=len(hits) >= 6,
                         nearest_m=round(float(min(hits)), 3) if len(hits) else None,
                         materials=dict(counts)))
    return dict(total=len(rows), blocked=sum(r["blocked"] for r in rows), windows=rows)
