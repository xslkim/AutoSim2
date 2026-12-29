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
from beijing_review_paths import review_root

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


def _validate(ir, bounds):
    for batch in ir.buffers:
        batch.flush_texts()
        v = np.frombuffer(batch.verts, dtype=np.float32).reshape((-1, 3))
        if not np.isfinite(v).all() or not len(v):
            raise ValueError("Invalid positions "+batch.name)
        lo, hi = v.min(axis=0), v.max(axis=0)
        a, b, c, d = bounds
        if lo[0]<a-.02 or lo[1]<b-.02 or hi[0]>c+.02 or hi[1]>d+.02:
            raise ValueError(f"{batch.name} extends outside the tile: {lo} to {hi}")
        faces = np.frombuffer(batch.loops, dtype=np.int32)
        if (not faces.size or faces.min()<0 or faces.max()>=len(v)
                or not 0<=min(batch.mat_indices)<=max(batch.mat_indices)<len(ir.materials)):
            raise ValueError("Bad vertex/material index")
    if ir.instances or ir.lights:
        raise ValueError("Beijing packages use only static baked geometry")


def reference_cameras(ticket, height, *, match_frame=False):
    """Survey metadata is ENU with clockwise yaw from north. Camera height is estimated."""
    for ref in ticket["reference_views"]:
        if ref.get("is_closeup") and not match_frame:
            continue
        x, y = ref["enu_from_guomao_v6_m"]
        yaw, pitch = map(math.radians, (ref["heading_deg"], ref["pitch_deg"]))
        camera = dict(id="Ref_"+ref["id"], eye=[x, y, height],
                      target=[x+50*math.sin(yaw), y+50*math.cos(yaw), height+50*math.tan(pitch)],
                      hfov=ref["est_hfov_deg"], reference=ref["id"])
        if match_frame:
            # Only use the dimensions. The reference pixels never enter the scene.
            from PIL import Image
            path = (dispatch.ROOT / ref["file"]).resolve()
            if not path.is_relative_to((dispatch.ROOT/"refs").resolve()):
                raise ValueError("Unexpected reference location")
            with Image.open(path) as source:
                camera["frame_wh"] = list(source.size)
            camera["closeup"] = bool(ref.get("is_closeup"))
        yield camera


def assemble(job, parts, views, *, origin, rotation_deg=0., context=None, match_reference_frame=False):
    """Use a local metric XY frame. Angles here are CCW from east, in degrees."""
    local = "--local-review" in sys.argv[1:]
    requested = sys.argv[sys.argv.index("--review-set")+1] if "--review-set" in sys.argv else ""
    if requested in ("bj06", "bj07", "bj08", "bj09", "bj10", "bj11", "bj12", "bj13"):
        if not (local and match_reference_frame and context and _current_branch()=="main"):
            raise ValueError(f"{requested} requires local main, context and reference frame matching")
        if requested in ("bj11", "bj12", "bj13"):
            from beijing_bj11 import authorized_ticket
        elif requested == "bj10":
            from beijing_bj10 import authorized_ticket
        elif requested == "bj09":
            from beijing_bj09 import authorized_ticket
        elif requested == "bj08":
            from beijing_bj08 import authorized_ticket
        elif requested == "bj07":
            from beijing_bj07 import authorized_ticket
        else:
            from beijing_bj06 import authorized_ticket
        wave, ticket = requested, authorized_ticket(job)
        if requested in ("bj11","bj12","bj13") and ticket["wave"] != requested:
            raise ValueError("Use the matching batch entry point")
    else:
        wave, ticket = _assignment(job, _current_branch())
    folder = Path("beijing_local" if local else "beijing_jobs")
    if "--review-set" in sys.argv:
        if not local:
            raise ValueError("--review-set requires --local-review")
        tag = sys.argv[sys.argv.index("--review-set")+1]
        folder = review_root(dispatch.ROOT, tag).relative_to(dispatch.ROOT/"outputs")
    dest = dispatch.ROOT/"outputs"/folder/job
    if (ticket["local_out"] != f"outputs/beijing_jobs/{job}"
            or dest.resolve() != (dispatch.ROOT/"outputs").resolve()/folder/job):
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
    bounds = ticket["bounds_xy_m"]
    _validate(ir, bounds)
    shots = [dict(v, eye=root.to_world(v["eye"]), target=root.to_world(v["target"])) for v in views]
    stats = ir.write_section(dest/"core" if local else dest)
    if local:
        if not context:
            raise ValueError("Local review requires an explicit context builder")
        # Start a fresh IR. Share only the material definitions, never mutable mesh data.
        side = DistrictIR("preview_only_"+job)
        for m in ir.materials:
            side.mat(m["name"], m["color"], m["kind"], m["rough"], m["metal"],
                     m["emit"], m["tile_m"], **m["extra"])
        outer = side.batch(job+"_surroundings", category="preview_only")
        context(side, outer.child(tuple(origin), math.radians(rotation_deg)))
        a, b, c, d = bounds
        margin = ticket["read_margin_m"]
        _validate(side, [a-margin, b-margin, c+margin, d+margin])
        side.stats["preview_only"] = True
        print("Preview context", side.write_section(dest/"context"))
        from beijing_assets.shop_check import inspect
        checks = inspect(ir)
        (dest/"shop_checks.json").write_text(json.dumps(checks, indent=2), "utf8")
        print("Storefront clearance flags", checks["blocked"], "/", checks["total"])
        shots.extend(reference_cameras(ticket, shots[0]["eye"][2], match_frame=match_reference_frame))
        if requested in ("bj08", "bj09", "bj10", "bj11", "bj12", "bj13") and not ticket["new_cell"]:
            shots.extend(ticket["diagnostics"])
    for name, data in [("views", shots), ("assignment", ticket)]:
        (dest/(name+".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), "utf8")
    print(dest, stats)
    return stats
