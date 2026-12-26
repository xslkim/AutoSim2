"""BJ03 multi-package shifts. Reading the queue never commits, renders or switches branches."""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

import beijing_dispatch as d

ROUTES = d.ROOT / "configs/beijing_routes.json"
WAVE = "bj03"
BASE = f"refs/remotes/origin/bj/{WAVE}/base"
MACHINES = "ABC"
RESULTS = ("preview", "review", "needs-input", "blocked")
require = d.require


def load_routes():
    """Generate tickets from the same georeferenced inventory used by BJ02."""
    plan = d.read(ROUTES)
    require(plan["wave"] == WAVE and set(plan["routes"]) == set(MACHINES), "Invalid BJ03 plan")
    cfg = d.read(d.CONFIG)
    cfg["wave"] = WAVE
    cfg["jobs"] = []
    _, refs, _ = d.inventory(cfg, False)
    # Validate the entire roster in one pass. Keep legacy pilot limits intact.
    for machine in MACHINES:
        rows = plan["routes"][machine]
        require(len(rows) == 8, f"Expected eight jobs on {machine}")
        for index, row in enumerate(rows, 1):
            cfg["jobs"].append(dict(row, machine=machine, seq=index, stage="backlog"))
    owners = d.jobs(cfg, refs)
    routes = {m: [] for m in MACHINES}
    for row in owners.values():
        m = row["machine"]
        ticket = d.order(row, cfg, refs)
        ticket.update(wave=WAVE, stage="route", branch=f"bj/{WAVE}/{m.lower()}",
                      instructions="docs/parallel/bj03.md")
        routes[m].append(ticket)
    return routes


def git(*args):
    result = subprocess.run(["git", *args], cwd=d.ROOT, capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf8", errors="replace").strip() or "Git command failed")
    return result.stdout.decode("utf8").rstrip("\n")


def baseline():
    return git("rev-parse", "--verify", BASE+"^{commit}")


def verify_packet(t, data, base):
    for field in ("id", "cell", "bounds_xy_m", "edge", "wave", "machine"):
        require(data[field] == t[field], f"{t['id']}: mismatched {field}")
    require(data["base"] == base and data["status"] in RESULTS, f"{t['id']}: wrong base/status")
    refs = data["references"]
    require(isinstance(refs, list) and t["focus"] in refs and
            set(refs) <= {t["focus"], *t["detail"]}, "Unassigned reference")
    require(type(data["minutes"]) in (float, int) and 0 < data["minutes"] < 10080, "Log actual minutes")
    if data["status"] == "blocked":
        require(len(data.get("reason", "").strip()) >= 10, "Give a specific blocker and recovery step")
    require(isinstance(data["boundary"], list), "Missing boundary list")
    if not data["boundary"]:
        require(data["status"] in ("needs-input", "blocked"), "No controls: use needs-input")
    edge_ids = set()
    for item in data["boundary"]:
        edge, name = item["edge"], item["id"]
        require(edge in ("north", "south", "east", "west") and name and
                (edge, name) not in edge_ids, "Invalid or duplicate endpoint")
        edge_ids.add((edge, name))
        x, y, z = item["enu_m"]
        a, b, c, e = t["bounds_xy_m"]
        dist = dict(west=x-a, south=y-b, east=x-c, north=y-e)[edge]
        require(all(map(math.isfinite, (x, y, z))) and abs(dist) <= .05 and
                a-.05 <= x <= c+.05 and b-.05 <= y <= e+.05, "Endpoint off boundary")


def progress(route, base, ref="HEAD"):
    """Inspect the committed tree only. Existing BJ02 handoffs never advance a BJ03 queue."""
    require(git("merge-base", base, ref) == base, f"{ref}: missing common base")
    changes = git("diff", "--name-only", "--no-renames", "-z", base, ref).split("\0")
    changed = {path for path in changes if path}
    allowed = {t["code_dir"] for t in route}
    touched = set()
    for path in changed:
        folder = "/".join(path.split("/")[:3])
        require(folder in allowed and Path(path).suffix in (".py", ".md", ".json"),
                f"Outside assigned scope: {path}")
        touched.add(folder)
    if not touched:
        return {}
    objects = {}
    for record in git("ls-tree", "-r", "-l", "-z", ref, "--", *sorted(touched)).split("\0"):
        if not record:
            continue
        meta, path = record.split("\t", 1)
        mode, kind, _, size = meta.split()
        if path in changed:
            require(mode in ("100644", "100755") and kind == "blob" and int(size) <= 1_000_000,
                    f"Only regular files up to 1 MB: {path}")
        objects[path] = size
    require(changed <= set(objects), "Unexpected file deletion")
    results = {}
    for t in route:
        folder = t["code_dir"]
        if folder not in touched:
            continue
        path = folder+"/handoff.json"
        require(path in changed and folder+"/report.md" in objects, f"{folder}: missing handoff/report")
        data = json.loads(git("show", f"{ref}:{path}"))
        verify_packet(t, data, base)
        if data["status"] != "blocked":
            require(folder+"/build.py" in objects, f"{folder}: missing build.py")
        results[t["id"]] = data["status"]
    return results


def next_ticket(route, base, results):
    for t in route:
        if t["id"] not in results:
            return dict(t, base=base, done=False, remaining=len(route)-len(results))
    return {"machine": route[0]["machine"], "done": True, "remaining": 0, "results": results}


def unfinished(t):
    """Read an interrupted package without stashing or overwriting its files."""
    modified = git("diff", "--name-only", "--no-renames", "-z", "HEAD").split("\0")
    unknown = git("ls-files", "--others", "--exclude-standard", "-z").split("\0")
    paths = sorted((set(modified) | set(unknown)) - {""})
    for path in paths:
        require(not t["done"] and path.startswith(t["code_dir"]+"/") and
                Path(path).suffix in (".py", ".md", ".json"), f"Unrelated open edit: {path}")
    return paths


def show(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))

def record(t, base, args):
    """Write a single local handoff after the owner has inspected the render."""
    require(not t["done"] and args.record == t["id"], "Only record the next ticket")
    folder = d.ROOT / t["code_dir"]
    require(folder.resolve() == folder and (folder/"report.md").is_file(), "Write the package report first")
    dest = folder/"handoff.json"
    require(not dest.is_symlink(), "Unexpected handoff path")
    packet = {k: t[k] for k in ("id", "machine", "wave", "cell", "bounds_xy_m", "edge")}
    if dest.exists():
        require(not d.read(dest).get("boundary"), "Preserve and validate the existing surveyed endpoints")
    packet.update(base=base, minutes=args.minutes, references=[t["focus"], *t["detail"]],
                  status=args.result, boundary=[], reason=args.reason, ue_verified=False)
    if args.result != "blocked":
        require((folder/"build.py").is_file(), "Missing build.py")
        out = d.ROOT / t["local_out"]
        assignment = d.read(out/"assignment.json")
        for k in ("wave", "machine", "id", "bounds_xy_m"):
            require(assignment[k] == t[k], "Stale local package: "+k)
        section, views, shots = [d.read(out/f) for f in ("section.json", "views.json", "render-all.json")]
        require(section["batches"], "Empty geometry")
        newest = max(f.stat().st_mtime_ns for f in folder.rglob("*.py"))
        mesh_time = (out/"section.json").stat().st_mtime_ns
        require(mesh_time >= newest, "Rebuild after the final code edit")
        require([r["camera"] for r in shots] == views and {"Main","Offset"} <= {v["id"] for v in views},
                "Render both final cameras together")
        from PIL import Image
        hashes = {}
        for camera in ("Main", "Offset"):
            p = out/(camera+".png")
            require(p.stat().st_mtime_ns >= mesh_time, "Re-render both cameras after assembly")
            with Image.open(p) as im:
                im.load()
                require(im.format == "PNG" and im.width > 0 and im.height > 0, "Invalid preview")
            hashes[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
        require(len(set(hashes.values())) == 2, "Duplicate previews")
        packet.update(preview=shots, preview_file_sha256=hashes,
                      geometry={"batches": len(section["batches"]),
                                "vertices": sum(row["num_verts"] for row in section["batches"]),
                                "polygons": sum(row["num_faces"] for row in section["batches"])})
    verify_packet(t, packet, base)
    dest.write_text(json.dumps(packet, ensure_ascii=False, indent=2, allow_nan=False)+"\n", "utf8")
    print(f"Wrote {t['code_dir']}/handoff.json. Review, commit this package, then run --check.")


def board(routes, base):
    missing = []
    for machine, route in routes.items():
        ref = "refs/remotes/origin/"+route[0]["branch"]
        try:
            results = progress(route, base, ref)
        except ValueError as err:
            print(f"{machine} | {err}")
            missing.append(machine)
            continue
        ticket = next_ticket(route, base, results)
        print(f"{machine} | {git('rev-parse','--short',ref)} | recorded {len(results)}/{len(route)} | "
              f"next {ticket.get('id','-')} | counts {dict(Counter(results.values()))}")
        for t in route:
            if t["id"] in results:
                print(f"  {t['id']}  {results[t['id']]}")
    require(not missing, "Refresh remote references or inspect the failing branch")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--machine", choices=list(MACHINES))
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="List the full roster, optionally one machine")
    mode.add_argument("--board", action="store_true", help="Read remote-tracking branches after git fetch")
    mode.add_argument("--next", action="store_true", help="First uncommitted ticket for this worker")
    mode.add_argument("--resume", action="store_true", help="Read the pending ticket and list its open edits")
    mode.add_argument("--check", action="store_true", help="Check cumulative committed scope")
    mode.add_argument("--record", metavar="ID", help="Write this job's handoff before commit")
    ap.add_argument("--result", choices=("needs-input","blocked"), default="needs-input")
    ap.add_argument("--minutes", type=float)
    ap.add_argument("--reason", default="")
    args = ap.parse_args()
    routes = load_routes()
    if args.plan:
        for m, route in routes.items():
            if args.machine in (None, m):
                for t in route:
                    print(f"{m}{t['seq']:02d}  {t['id']}  {t['cell']}  {t['topic']}  {t['focus']}")
        return
    base = baseline()
    if args.board:
        board(routes, base)
        return
    if not args.machine:
        ap.error("--machine is required for worker commands")
    route = routes[args.machine]
    require(git("branch", "--show-current") == route[0]["branch"], "Wrong worker branch")
    if not (args.record or args.resume):
        require(not git("status", "--porcelain", "--untracked-files=all"), "Finish the open edits before advancing")
    results = progress(route, base)
    ticket = next_ticket(route, base, results)
    if args.record:
        require(args.minutes and args.minutes > 0 and args.reason.strip(), "Provide --minutes and --reason")
        # Revisit local failures after all untouched streets have been processed.
        if ticket["done"] and results.get(args.record) == "blocked":
            prior = next(row for row in route if row["id"] == args.record)
            ticket = dict(prior, base=base, done=False)
        unfinished(ticket)
        record(ticket, base, args)
    elif args.resume:
        show(dict(ticket, open_edits=unfinished(ticket)))
    elif args.check:
        show({"machine": args.machine, "checked": len(results), "results": results,
              "next": ticket.get("id"), "done": ticket["done"]})
    else:
        show(ticket)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf8")
    try:
        main()
    except (KeyError, TypeError, OSError, ValueError) as exc:
        sys.exit(f"BJ03: {exc}")
