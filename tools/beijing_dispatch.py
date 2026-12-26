"""Offline reference inventory, exclusive Beijing tile assignments and handoff checks.

Does not fetch data, run modellers, write the UE project or change Git state.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs/beijing_dispatch.json"
BELT = ROOT / "refs/BJ/baidu_streetview"
CBD = ROOT / "refs/BJ_CBD/streetview"
OUT = ROOT / "outputs/beijing_dispatch"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def validate_library(folder, rows, seen, pattern="*.png"):
    from PIL import Image

    actual = {p.relative_to(folder).as_posix() for p in (folder.glob(pattern) if pattern == "*.jpg" else folder.rglob(pattern))}
    require(len(actual) == len(rows) and actual == {r["file"] for r in rows},
            f"Image/manifest mismatch under {folder.name}")
    for row in rows:
        path = folder / row["file"]
        require(path.resolve().is_relative_to(folder.resolve()), "Invalid image path")
        if "bytes" in row:
            require(path.stat().st_size == row["bytes"], f"File size mismatch {path.name}")
        if "sha256" in row:
            require(hashlib.sha256(path.read_bytes()).hexdigest()==row["sha256"], f"Bad digest {path.name}")
        with Image.open(path) as im:
            require(im.format == ("JPEG" if pattern == "*.jpg" else "PNG"), f"Bad format {path.name}")
            im.load()
            if "width" in row and "height" in row:
                require(im.size==(row["width"], row["height"]), f"Bad dimensions {path.name}")
            if "resolution_px" in row:
                require(list(im.size) == row["resolution_px"], f"Wrong size {path.name}")
            key = (im.size, hashlib.sha256(im.convert("RGBA").tobytes()).digest())
            require(key not in seen, f"Repeated image {path.name}")
            seen.add(key)


def tile(lat, lon, cfg):
    lat0, lon0 = cfg["origin_wgs84"]
    east = (lon-lon0)*111319.49*math.cos(math.radians(lat0))
    north = (lat-lat0)*111035.
    return tuple(math.floor(m/cfg["cell_m"]) for m in (east, north)), (east, north)


def inside(key, cfg):
    x, y = key
    a, b, c, d = cfg["grid_inclusive"]
    return a <= x <= c and b <= y <= d


def stations(rows):
    return len({(r["wgs84"]["lat"], r["wgs84"]["lon"]) for r in rows if not r["is_closeup"]})


def inventory(cfg, verify):
    belt = read(BELT/"manifest.json")
    rows, contextual = belt["images"], read(CBD/"manifest.json")
    if verify:
        seen = set()
        validate_library(BELT, rows, seen)
        validate_library(CBD, contextual, seen)
        commons = ROOT/"refs/BJ_6TH_RING"
        validate_library(commons, read(commons/"manifest.json"), seen, "*.jpg")
        a1 = ROOT/"refs/BJ"
        credits = (a1/"README.md").read_text("utf8")
        local = [{"file": f.name} for f in a1.glob("*.jpg") if f.name in credits]
        require(len(local)==15, "A1 attribution differs")
        validate_library(a1, local, seen, "*.jpg")
        print(f"Decoded {len(seen)} distinct images across four collections")
    require(len(rows) == belt["total_images"], "Incomplete belt manifest")
    by_cell, by_id = defaultdict(list), {}
    for r in rows:
        key, xy = tile(**r["wgs84"], cfg=cfg)
        require(list(key) == r["tile_1km_guomao_v6"], f"Stale cell on {r['id']}")
        require(math.dist(xy, r["enu_from_guomao_v6_m"]) <= .15, f"Verify coordinates of {r['id']}")
        require(r["id"] not in by_id, f"Duplicate reference ID {r['id']}")
        by_cell[key].append(r)
        by_id[r["id"]] = r
    return by_cell, by_id, len(contextual)


def jobs(cfg, by_id):
    ids, owners, active = set(), {}, set()
    context_ids = {item["id"] for item in read(CBD/"manifest.json")}
    for work in cfg["jobs"]:
        slug, cell = work["id"], tuple(work["cell"])
        require(re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug) and slug not in ids, f"Bad job {slug}")
        require(inside(cell, cfg) and cell not in owners, f"Cell outside scope or claimed twice {cell}")
        require(work["edge"] in ("east", "west", "north", "south"), f"Bad edge {slug}")
        for ref in [work["focus"], *work["detail"]]:
            require(ref in by_id and tuple(by_id[ref]["tile_1km_guomao_v6"]) == cell, f"Check {ref}")
        require(not by_id[work["focus"]]["is_closeup"], f"Detail cannot locate {slug}")
        require(set(work["context_only"]) <= context_ids, f"Unknown context {slug}")
        require(work["stage"] in ("pilot", "backlog"), "Unknown stage")
        if work["stage"] == "pilot":
            require(work["machine"] not in active, "Duplicate pilot assignment")
            active.add(work["machine"])
        ids.add(slug)
        owners[cell] = work
    return owners


def order(work, cfg, by_id):
    x, y = work["cell"]
    n = cfg["cell_m"]
    slug = work["id"]
    fields = ("id", "location_zh", "enu_from_guomao_v6_m", "heading_deg", "pitch_deg",
              "est_hfov_deg", "capture_datetime", "is_closeup")
    views = []
    for key in [work["focus"], *work["detail"]]:
        row = by_id[key]
        views.append({**{f: row[f] for f in fields}, "file": "refs/BJ/baidu_streetview/"+row["file"]})
    return {**work, "branch": "bj/"+cfg["wave"]+"/"+slug, "code_dir": f"districts/beijing/{slug}",
            "local_out": f"outputs/beijing_jobs/{slug}", "bounds_xy_m": [x*n, y*n, (x+1)*n, (y+1)*n],
            "origin_lat_lon": cfg["origin_wgs84"], "read_margin_m": cfg["read_margin_m"],
            "timebox_minutes": cfg["timebox_minutes"], "max_revisions": cfg["max_revisions"],
            "reference_views": views, "wide_stations_in_order": stations([by_id[v["id"]] for v in views]),
            "instructions": "docs/parallel/bj02.md"}


def write_csv(name, fields, rows):
    with (OUT/name).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)


def export(cfg, by_cell, by_id, owners):
    OUT.mkdir(parents=True, exist_ok=True)
    a, b, c, d = cfg["grid_inclusive"]
    table = []
    for y in range(b, d+1):
        for x in range(a, c+1):
            key = x, y
            refs = by_cell.get(key, [])
            table.append([x, y, owners.get(key, {}).get("id", ""), stations(refs), len(refs),
                          "|".join(sorted(r["id"] for r in refs))])
    write_csv("grid.csv", ["tx", "ty", "job", "wide_positions", "records", "ids"], table)
    write_csv("outside.csv", ["tx", "ty", "id"],
              [(*key, r["id"]) for key, rows in sorted(by_cell.items()) if not inside(key, cfg) for r in rows])
    context = read(CBD/"manifest.json")
    write_csv("city-context.csv", ["id","ring","location","file","approx_east_km","approx_north_km","role"],
              [(r["id"],r["ring_code"],r["title_zh"],r["file"],*r["approx_enu_km"],"context-only") for r in context])
    for work in owners.values():
        data = order(work, cfg, by_id)
        (OUT/(work["id"]+".json")).write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", "utf8")
    print(f"Wrote {len(table)} grid rows and {len(owners)} local orders to outputs/beijing_dispatch/")


def verify_handoff(task, base):
    """Advisory check for a dedicated worker clone, before a coordinator merges."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf8").strip()

    require(re.fullmatch("[0-9a-f]{40}", base), "Use a full base commit SHA")
    require(git("merge-base", base, "HEAD") == base, "Worker branch does not contain the assigned base")
    require(git("branch", "--show-current") == task["branch"], "Wrong worker branch")
    require(not git("status", "--porcelain", "--untracked-files=all"), "Commit package on worker branch first")
    folder = task["code_dir"]+"/"
    paths = git("diff", "--name-only", "--no-renames", "-z", base, "HEAD").rstrip("\0").split("\0")
    for rel in paths:
        p = ROOT/rel
        require(rel.startswith(folder) and p.suffix in (".py", ".json", ".md") and
                p.resolve().is_relative_to((ROOT/folder).resolve()) and not p.is_symlink() and
                p.is_file() and p.stat().st_size <= 1_000_000, f"Unapproved change: {rel}")
    require({folder+f for f in ("build.py", "handoff.json", "report.md")} <= set(paths), "Package incomplete")
    handoff = read(ROOT/folder/"handoff.json")
    for key in ("id", "cell", "bounds_xy_m", "edge"):
        require(handoff[key] == task[key], f"Wrong handoff {key}")
    require(handoff["base"] == base and handoff["status"] in ("preview", "review", "needs-input"),
            "Wrong base or status")
    require(task["focus"] in handoff["references"] and
            set(handoff["references"]) <= {task["focus"], *task["detail"]}, "Unassigned image")
    require(isinstance(handoff["minutes"], (float, int)) and 0 < handoff["minutes"] < 10080, "Log minutes")
    require(isinstance(handoff["boundary"], list), "Missing boundary array")
    for row in handoff["boundary"]:
        require(row["edge"] in ("east", "west", "north", "south") and row["id"], "Boundary identity")
        x, y, z = row["enu_m"]
        a, b, c, d = task["bounds_xy_m"]
        dist = dict(west=x-a, east=x-c, north=y-d, south=y-b)[row["edge"]]
        require(all(map(math.isfinite, (x, y, z))) and abs(dist) < .05 and a-.05 <= x <= c+.05 and
                b-.05 <= y <= d+.05, "Endpoint is off the owning edge")
    print("Package paths and metadata checked. Visual quality and adjoining endpoints need separate review.")


def check_seam(first, second, owners):
    """Compare one shared border using stable crossing IDs in global metres."""
    a, b = tuple(first["cell"]), tuple(second["cell"])
    require(owners[a]["id"] == first["id"] and owners[b]["id"] == second["id"], "Wrong tile owners")
    require(first["base"] == second["base"] and re.fullmatch("[a-f0-9]{40}", first["base"]), "Mixed bases")
    dx, dy = b[0]-a[0], b[1]-a[1]
    require(abs(dx)+abs(dy) == 1, "Select adjacent cells")
    side, opposite = {(1, 0): ("east", "west"), (-1, 0): ("west", "east"),
                      (0, 1): ("north", "south"), (0, -1): ("south", "north")}[dx, dy]

    def records(packet, edge):
        items = [v for v in packet["boundary"] if v["edge"] == edge]
        mapped = {v["id"]: v["enu_m"] for v in items}
        require(items and len(mapped) == len(items), "No shared crossing or duplicate crossing ID")
        for point in mapped.values():
            x, y, z = point
            require(all(math.isfinite(v) for v in (x, y, z)), "Invalid coordinate")
            line = max(a[0], b[0]) if dx else max(a[1], b[1])
            along = a[1] if dx else a[0]
            require(abs((x if dx else y) - 1000*line) <= .05 and
                    1000*along-.05 <= (y if dx else x) <= 1000*(along+1)+.05, "Not on shared border")
        return mapped

    left, right = records(first, side), records(second, opposite)
    require(left.keys() == right.keys(), f"Unpaired crossings {left.keys() ^ right.keys()}")
    for key, pos in left.items():
        require(math.dist(pos[:2], right[key][:2]) <= .05 and abs(pos[2]-right[key][2]) <= .02,
                f"Misaligned crossing {key}")
    print(f"{len(left)} crossings agree in XY and Z. Inspect widths, tangents and surfaces visually.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true", help="Decode both PNG inventories offline")
    ap.add_argument("--export", action="store_true", help="Write local CSV grid and JSON orders")
    ap.add_argument("--job", help="Print one assignment")
    ap.add_argument("--check-base", help="Check committed package against full assigned SHA, with --job")
    ap.add_argument("--seam", type=Path, nargs=2, help="Compare two neighbouring handoff.json files")
    args = ap.parse_args()
    cfg = read(CONFIG)
    require(cfg["cell_m"] == 1000 and cfg["schema"] == 1, "Unsupported grid or schema")
    cells, ids, cbd = inventory(cfg, args.verify)
    owners = jobs(cfg, ids)
    if args.seam:
        if args.job or args.check_base:
            ap.error("--seam is independent of --job")
        check_seam(read(args.seam[0]), read(args.seam[1]), owners)
        return
    if args.job:
        selected = next((w for w in owners.values() if w["id"] == args.job), None)
        if not selected:
            ap.error("Unknown job")
        data = order(selected, cfg, ids)
        if args.check_base:
            verify_handoff(data, args.check_base)
        else:
            print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        if args.check_base:
            ap.error("--check-base requires --job")
        counts = Counter(stations(v) for k, v in cells.items() if inside(k, cfg))
        print(f"Belt images {len(ids)}, context images {cbd}, occupied cells {len(cells)}, "
              f"in-grid {sum(counts.values())}, wide position histogram {dict(sorted(counts.items()))}")
        for key, work in owners.items():
            print(work["machine"], work["stage"], work["id"], key, work["topic"])
    if args.export:
        export(cfg, cells, ids, owners)


if __name__ == "__main__":
    main()
