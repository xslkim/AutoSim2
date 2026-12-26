"""Assemble one Beijing pilot or route package without changing the global map."""
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import beijing_dispatch as dispatch

sys.path.insert(0, str(Path(__file__).resolve().parent/"beijing_guomao"))
from ir_model import DistrictIR


_ROUTE_WAVE = "bj03"
_WORKERS = {f"bj/{_ROUTE_WAVE}/{pc.lower()}": pc for pc in ("A", "B", "C")}


def _current_branch():
    """Read the checkout that contains the package, independent of the caller's cwd."""
    if not (dispatch.ROOT/".git").exists():
        return ""  # Exported BJ02 sources have no branch metadata.
    return subprocess.check_output(
        ["git", "branch", "--show-current"], cwd=dispatch.ROOT, text=True
    ).strip()


def _route_ticket(job, branch):
    # Keep the route inventory optional for historical pilot checkouts.
    try:
        import beijing_routes
    except ModuleNotFoundError as exc:
        if exc.name != "beijing_routes":
            raise
        raise ValueError(f"No {_ROUTE_WAVE} inventory available for {job}") from exc

    matches = [(pc, ticket) for pc, route in beijing_routes.load_routes().items()
               for ticket in route if ticket["id"] == job]
    if len(matches) != 1:
        raise ValueError(f"Expected one {_ROUTE_WAVE} assignment for {job}, found {len(matches)}")
    pc, ticket = matches[0]
    if (pc not in _WORKERS.values() or ticket["stage"] != "route" or ticket["machine"] != pc
            or _WORKERS.get(ticket["branch"]) != pc
            or ticket.get("wave", _ROUTE_WAVE) != _ROUTE_WAVE):
        raise ValueError(f"Inconsistent {_ROUTE_WAVE} assignment for {job}")
    if branch in _WORKERS and _WORKERS[branch] != pc:
        raise ValueError(f"{job} belongs to {ticket['branch']}, not {branch}")
    return _ROUTE_WAVE, ticket


def _assignment(job, branch):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", job):
        raise ValueError("Invalid Beijing job ID")
    if branch in _WORKERS or branch == f"integrate/{_ROUTE_WAVE}":
        return _route_ticket(job, branch)

    cfg = dispatch.read(dispatch.CONFIG)
    # The first three BJ03 packages reuse the BJ02 IDs. On main only an
    # explicit merged handoff may change which ticket an old pilot receives.
    if branch == "main":
        handoff = dispatch.ROOT/"districts"/"beijing"/job/"handoff.json"
        pilot = any(w["id"] == job and w["stage"] == "pilot" for w in cfg["jobs"])
        if not pilot or (handoff.is_file() and dispatch.read(handoff).get("wave") == _ROUTE_WAVE):
            return _route_ticket(job, branch)

    _, refs, _ = dispatch.inventory(cfg, False)
    work = next((w for w in dispatch.jobs(cfg, refs).values() if w["id"] == job), None)
    if work is None or work["stage"] != "pilot":
        raise ValueError(f"{job} is not an assigned pilot on this branch")
    return cfg["wave"], dispatch.order(work, cfg, refs)


def assemble(job, parts, views, *, origin, rotation_deg=0.):
    """Use a local metric XY frame. Angles here are CCW from east, in degrees."""
    wave, ticket = _assignment(job, _current_branch())
    dest = dispatch.ROOT/"outputs"/"beijing_jobs"/job
    if (ticket["local_out"] != f"outputs/beijing_jobs/{job}"
            or dest.resolve() != (dispatch.ROOT/"outputs").resolve()/"beijing_jobs"/job):
        raise ValueError("Unexpected output path")
    if len(views) < 2 or len({v['id'] for v in views}) != len(views):
        raise ValueError("Provide distinct main and offset views")
    random.seed(2026)
    np.random.seed(2026)
    ir = DistrictIR(wave+"_"+job)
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
        raise ValueError("Beijing packages use only static baked geometry")
    shots = [dict(v, eye=root.to_world(v["eye"]), target=root.to_world(v["target"])) for v in views]
    stats = ir.write_section(dest)
    for name, data in [("views", shots), ("assignment", ticket)]:
        (dest/(name+".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), "utf8")
    print(dest, stats)
    return stats
