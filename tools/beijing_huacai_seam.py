"""Measure the C08 north asphalt edge against local OSM. No geometry changes."""
from pathlib import Path
import json
import sqlite3

import numpy as np
import shapely as s

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/beijing_city"
PACK = ROOT / "outputs/beijing_local/versions/bj04-c-final"
Y = 11000.


def street(job):
    folder = PACK / job / "core"
    sec = json.loads((folder / "section.json").read_bytes())
    batch, = [b for b in sec["batches"] if b["name"] == job+"_street"]
    with np.load(folder / batch["file"], allow_pickle=False) as a:
        v = a["verts"].reshape(-1, 3).astype(float)
        bounds = (float(v[:, 0].min()), float(v[:, 0].max()))
        if job != "wj-huacai":
            return bounds
        # Extract unpainted pavement top surfaces only. Subgrade runs further north.
        names = [m["name"] for m in sec["materials"]]
        slots = [names.index("WJH_S_"+n) for n in ("AsphaltMain", "AsphaltService")]
        ix = np.flatnonzero(np.isin(a["mat_indices"], slots))
        faces = a["loop_starts"][ix]
        sizes = a["loop_totals"][ix]
        spans = []
        for start, size in zip(faces, sizes):
            points = v[a["loops"][start:start+size]]
            if np.max(abs(points[:, 2])) > 1.e-4 or np.ptp(points[:, 1]) < 30:
                continue
            spans.append((points[:, 0].min(), points[:, 0].max(), points[:, 1].max()))
    spans = sorted([list(map(float, p)) for p in spans if p[2] > Y-10])
    if len(spans) != 3:
        raise ValueError("Recheck the C08 roadway layout")
    return spans


def read_roads(db):
    rows = db.execute("""SELECT osm,tags,geom FROM spatial JOIN features USING(id)
        WHERE kind='road' AND subtype='primary' AND x0<=500 AND x1>=300
        AND y0<=11100 AND y1>=10950""")
    roads = {}
    for wid, tags, blob in rows:
        tags = json.loads(tags)
        if tags.get("name") in {"广顺北大街", "望京北路"} and tags.get("oneway") == "yes":
            roads[wid] = (tags["name"], s.from_wkb(blob))
    return roads


def measure(roads):
    by_direction = {}
    junction = {}
    for wid, (name, ln) in roads.items():
        if name != "广顺北大街":
            continue
        north = ln.coords[-1][1] > ln.coords[0][1]
        key = "northbound" if north else "southbound"
        section = ln.intersection(s.LineString([(300,Y),(500,Y)]))
        if section.geom_type == "Point" and not section.is_empty:
            if key in by_direction:
                raise ValueError("Ambiguous carriageway")
            by_direction[key] = (wid, section.x)
        if not north:
            continue
        # Use shared nodes consistent with OSM's one-way travel, not nearest points.
        ends = {ln.coords[0],ln.coords[-1]}
        for _, (street_name, line) in roads.items():
            if street_name == "望京北路":
                for x,y in ends & set(line.coords):
                    junction[y] = x
    if len(junction) != 2:
        raise ValueError("Check the intersection topology")
    ports = {}
    for key, (lo,hi,end) in zip(("southbound","northbound","east_service"), street("wj-huacai")):
        port = dict(x_span_m=[round(lo,3), round(hi,3)], y_end_m=round(end,3), z_m=0.,
                    to_boundary_m=round(Y-end,3), center_x_m=round((lo+hi)/2,3))
        if key in by_direction:
            wid,x = by_direction[key]
            port.update(osm=wid, osm_x_at_boundary_m=round(x,3),
                        core_center_minus_osm_x_m=round((lo+hi)/2-x,3))
        ports[key] = port
    return ports, [[round(x,3),round(y,3)] for y,x in sorted(junction.items())]


def main():
    db = sqlite3.connect((OUT / "source.sqlite").as_uri()+"?mode=ro",uri=True)
    try:
        ports, junction = measure(read_roads(db))
    finally:
        db.close()
    images = json.loads((ROOT/"refs/BJ/baidu_streetview/manifest.json").read_bytes())["images"]
    ref, = [r for r in images if r["id"]=="WJ_03_axis"]
    xy = ref["enu_from_guomao_v6_m"]
    gaps = {a+" to "+b:round(street(b)[0]-street(a)[1],3)
            for a,b in (("art798","art751"),("syq-ikea","jingmi"))}
    report = dict(status="unmerged", attribution="© OpenStreetMap contributors · ODbL · Geofabrik",
                  source="bj04-c-final / core only", coordinates="project east/north metres",
                  boundary_y_m=Y, ports=ports, northbound_osm_junction_nodes_m=junction,
                  reference=dict(id=ref["id"],xy_m=xy,heading_deg=ref["heading_deg"],
                                 north_of_core_m=round(xy[1]-ports["northbound"]["y_end_m"],3)),
                  other_street_batch_x_separation_lower_bound_m=gaps,
                  caution="Roadway centers are estimates. No measured elevations, traffic-lane proof, or collision test.")
    (OUT/"huacai_seam.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n","utf8")
    print(report)


if __name__ == "__main__":
    main()
