"""Portable local assembly for a single Beijing pilot. No changes to the global map."""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import beijing_dispatch as dispatch

sys.path.insert(0, str(Path(__file__).resolve().parent/"beijing_guomao"))
from ir_model import DistrictIR


def assemble(job, parts, views, *, origin, rotation_deg=0.):
    """Use a local metric XY frame. Angles here are CCW from east, in degrees."""
    cfg = dispatch.read(dispatch.CONFIG)
    cells, refs, _ = dispatch.inventory(cfg, False)
    w = next(w for w in dispatch.jobs(cfg, refs).values() if w["id"] == job)
    if w["stage"] != "pilot":
        raise ValueError("Backlog job is not assigned yet")
    ticket = dispatch.order(w, cfg, refs)
    dest = dispatch.ROOT/"outputs"/"beijing_jobs"/job
    if not dest.resolve().is_relative_to((dispatch.ROOT/"outputs").resolve()):
        raise ValueError("Unexpected output path")
    if len(views) < 2 or len({v['id'] for v in views}) != len(views):
        raise ValueError("Provide distinct main and offset views")
    random.seed(2026)
    np.random.seed(2026)
    ir = DistrictIR(cfg["wave"]+"_"+job)
    for key, build in parts.items():
        root = ir.batch(f"{job}_{key}").child(tuple(origin), math.radians(rotation_deg))
        build(ir, root)
        if not root.buf.num_faces:
            raise ValueError("No geometry in "+key)
    for batch in ir.buffers:
        batch.flush_texts()
        v = np.frombuffer(batch.verts, dtype=np.float32).reshape((-1, 3))
        if not np.isfinite(v).all() or not len(v):
            raise ValueError("Invalid positions "+batch.name)
        lo, hi = v.min(axis=0), v.max(axis=0)
        a, b, c, d = ticket["bounds_xy_m"]
        if lo[0]<a-.02 or lo[1]<b-.02 or hi[0]>c+.02 or hi[1]>d+.02:
            raise ValueError(f"{batch.name} extends outside the tile: {lo} to {hi}")
        faces = np.frombuffer(batch.loops, dtype=np.int32)
        if min(faces)<0 or max(faces)>=len(v) or not 0<=min(batch.mat_indices)<=max(batch.mat_indices)<len(ir.materials):
            raise ValueError("Bad vertex/material index")
    if ir.instances or ir.lights:
        raise ValueError("Pilot uses only static baked geometry")
    shots = [dict(v, eye=root.to_world(v["eye"]), target=root.to_world(v["target"])) for v in views]
    stats = ir.write_section(dest)
    for name, data in [("views", shots), ("assignment", ticket)]:
        (dest/(name+".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), "utf8")
    print(dest, stats)
    return stats
