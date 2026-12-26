"""Compare VSM diagnostics from two matched A1 UE replay passes.

Run with the two replay folders, e.g. outputs/a1/r66/shadow_pair followed
by outputs/a1/r67/shadow_pair. A warning is attributed to the active view
at log time. GPU feedback can be delayed. Counts are not rendered page totals.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TICK = re.compile(r"AS2_LANE (\w+) tick (\d+)$")
OVERLAP = re.compile(r"VSM page overlap performance Warning, (\d+), ([^,]+),")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_pass(folder):
    def read(file):
        return json.loads((folder/file).read_bytes())

    manifest = read("manifest.json")
    cameras = read("camera.json")
    report = read("replay_report.json")
    views = manifest["views_wide"]
    check(views and len(views) == len(set(views)), "Expected distinct replay views")
    check(report["views"] == views and report["ok"] and report["reloaded_ok"], "Replay failed")
    check(all(cameras[k] == manifest[k] for k in ("map_sha256", "scene_sha256")),
          "Camera data does not match replay")
    for key in views:
        png = folder/(key+".png")
        check(hashlib.sha256(png.read_bytes()).hexdigest() == manifest["images"][key]["sha256"],
              f"Changed image {png}")
    logs = [ROOT/f for f in manifest["log_paths"] if f.endswith(".log")]
    check(len(logs) == 1, "Expected one continuous log for the entire pass")
    source = logs[0].read_text("utf8", errors="replace")
    check("AS2_VSM_DIAG" in source, "Replay omitted VSM diagnostics")
    rows = audit(source, views, report["ticks"])
    settings = dict(views=views, parameters=manifest["parameters"], ticks=report["ticks"],
                    cameras={key: cameras["cameras"][key] for key in views})
    return settings, rows


def audit(source, views, ticks):
    rows = {}
    active = None
    for line in source.splitlines():
        tick = TICK.search(line)
        if tick:
            view, frame = tick[1], int(tick[2])
            if frame == 1:
                check(view not in rows, f"Repeated view {view}")
                rows[view] = dict(ticks=[], queue=0, page_pool=0, overlaps=0, peaks={})
                active = view
            check(active == view, f"Missed camera marker for {view}")
            rows[view]["ticks"].append(frame)
        if active is None:
            continue
        row = rows[active]
        if "queue overflow" in line.lower() and "vsm" in line.lower():
            row["queue"] += 1
        if "page pool overflow" in line.lower():
            row["page_pool"] += 1
        hit = OVERLAP.search(line)
        if hit:
            count, key = hit.groups()
            row["peaks"][key] = max(int(count), row["peaks"].get(key, 0))
            row["overlaps"] += 1
    check(list(rows) == views, "Log camera order differs from the replay")
    for key, row in rows.items():
        check(row.pop("ticks") == [1, *ticks], f"Incomplete frame sequence in {key}")
    return rows


def compare(before, after):
    settings, a = read_pass(before)
    other, b = read_pass(after)
    check(settings == other, "Different view order, poses, render parameters or settle times")

    def summary(rows):
        return {key: sum(r[key] for r in rows.values()) for key in ("queue", "page_pool", "overlaps")}

    return dict(before=summary(a), after=summary(b),
                views={key: dict(before=a[key], after=b[key]) for key in a})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    opts = parser.parse_args()
    print(json.dumps(compare(opts.before, opts.after), indent=2))
