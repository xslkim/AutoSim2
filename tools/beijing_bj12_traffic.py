"""Read-only BJ12 traffic checks on baked ENU core geometry, in metres.

Sample real vehicle skin crossings as well as objects entirely inside a cabin.
No Blender, road edits, or writes. A clear sample does not certify UE physics.
"""
from math import cos, radians, sin
from pathlib import Path
import re

import numpy as np
import shapely as sh

from beijing_bj10_screen import sections
from beijing_bj11_traffic import _vehicles


JOBS = frozenset("""
shangdi-hub shangdi-five shangdi-ten shangdi-info tiancun fushi-brt
joy-pilot taiyanggong taiyanggong-north jinchan jinchan-north
fengtai-abp fengke nanyuan-brt xingong xingong-south
""".split())
_HEIGHTS = (.23, .35, .53, .68, .73, .82, .87, .96, 1.05, 1.15, 1.22, 1.36, 1.48)
_IGNORE = re.compile(r"asphalt|roadpaint|whiteline|yellowline|paintdivider|hedgesoil|subgrade", re.I)
_SOLID = re.compile(r"guardrail|fence|barrier|bollard|bark|trunk|wall|glass|mullion|"
                    r"travertine|pillar|column|basegranite|pole|_l_.*(?:stone|bronze|brick)", re.I)
_SKIN = re.compile(r"_(?:windshield|glass|cabin|bone|pearl|sun|honey|maroon|red|navy_bus|blue|"
                   r"silver_warm|champagne|slate|charcoal_car|liner|lamp|ash|tail|body|shell)$", re.I)


def _corridors():
    # Same +/-10 m along the axis and outer +/-1.05 m rays as the joined scene.
    from beijing_bj11 import EXTRA_SEAMS
    seam, = [s for s in EXTRA_SEAMS if (s["a"],s["b"]) == ("H04","H05")]
    for key, y, heading, _, _ in seam["lanes"]:
        a = radians(heading)
        v = 10 * np.array([sin(a), cos(a)])
        center = np.array([seam["at"], y])
        yield key, sh.LineString([center-v,center+v]).buffer(1.05,cap_style="flat")


def _levels(vehicles):
    # Add cross-sections on ramps without multiplying every car's height by
    # the number of slices. Test relative height again for each candidate.
    z = set(_HEIGHTS)
    for _, floor, _ in vehicles:
        if abs(floor) > .20:
            base = round(4*floor)/4
            z.update(round(base+h,3) for h in (.35,.53,.73,.87,1.05,1.22,1.36))
    return sorted(z)


def check(job: str, model_dir: Path) -> dict:
    report = dict(job=job, issues=[], warnings=[], examples=[], vehicles=0, corridors={})
    if job not in JOBS:
        return report
    core = Path(model_dir)/"core"
    vehicles = list(_vehicles(core))
    report["vehicles"] = len(vehicles)
    if not vehicles:
        report["warnings"].append("No standard car/bus cabin identified. Inspect traffic manually.")
        return report

    # Each car contributes at most one issue. Prefer an actual crossing point
    # over the footprint evidence for the same piece of scenery.
    hits = [{} for _ in vehicles]
    def record(k, fixed, point, z, mode, required, skin=None):
        row = dict(fixed=fixed, required=bool(required), kind=mode,
                   xyz=[round(point.x,3),round(point.y,3),float(z)])
        if skin:
            row["moving"] = skin
        previous = hits[k].get(fixed)
        if previous is None or (required, bool(skin)) > (previous["required"], "moving" in previous):
            hits[k][fixed] = row

    if job in ("fushi-brt","tiancun"):
        for key, strip in _corridors():
            report["corridors"][key] = []
            for k,(xy,floor,body) in enumerate(vehicles):
                if abs(floor) > .25:
                    continue
                overlap = strip.intersection(body)
                if overlap.area > .0001:
                    report["corridors"][key].append(np.round(xy,3).tolist())
                    record(k,key,overlap.centroid,.78,"seam_corridor",True)

    inner = [body.buffer(-.15) for _,_,body in vehicles]
    # Mirrors and trim can project beyond the nominal footprint. The extra
    # 20 cm only admits verified mesh crossings, never envelope-only alerts.
    bounds = [body.buffer(.20) for _,_,body in vehicles]
    tree = sh.STRtree(bounds)
    for z in _levels(vehicles):
        slices = list(sections(core,z))
        # Only consider traffic faces lying inside a recovered motor vehicle.
        # Pedestrians, cycles and car interiors share some palette entries.
        pieces = [(lines,names) for traffic,lines,names in slices if traffic and len(lines)]
        if pieces:
            moving, names = (np.concatenate(values) for values in zip(*pieces))
            skins = sh.STRtree(moving)
        for traffic, lines, materials in slices:
            if traffic or not len(lines):
                continue
            line_ids, car_ids = tree.query(lines,predicate="intersects")
            for i,k in zip(line_ids,car_ids):
                _, floor, body = vehicles[k]
                h = z-floor
                fixed = str(materials[i])
                if not .20 <= h <= 1.57 or _IGNORE.search(fixed):
                    continue
                line = lines[i]
                solid = bool(_SOLID.search(fixed))
                inside = .28 <= h <= .90 and inner[k].intersects(line)
                if pieces:
                    for n in skins.query(line,predicate="crosses"):
                        skin = str(names[n])
                        if not _SKIN.search(skin):
                            continue
                        point = line.intersection(moving[n])
                        if bounds[k].covers(point):
                            # A hedge envelope alone is advisory. Actual cuts
                            # through the vehicle shell must be corrected.
                            required = solid or "hedge" in fixed.lower()
                            record(k,fixed,point,z,"skin_crossing",required,skin)
                            break
                if inside or (.28 <= h <= 1.35 and body.intersects(line)):
                    point = line.intersection(inner[k] if inside else body).centroid
                    record(k,fixed,point,z,"interior" if inside else "edge",solid and inside)

    for (origin,_,_), rows in zip(vehicles,hits):
        if not rows:
            continue
        xy = np.round(origin,3).tolist()
        required = sorted(key for key,row in rows.items() if row["required"])
        target = report["issues"] if required else report["warnings"]
        target.append(f"vehicle {xy}: {', '.join(required or sorted(rows))}")
        report["examples"].append(dict(vehicle_xy=xy,required=bool(required),
                                      contacts=[rows[key] for key in sorted(rows)]))
    return report
