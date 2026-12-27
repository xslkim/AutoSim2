"""Offline Beijing planning index. Project XY metres, never a survey or a completion map."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np
import shapely as s
from shapely.geometry import shape

import beijing_boundary as bounds
import beijing_routes

OUT = bounds.OUTPUT.parent
DB = OUT / "source.sqlite"
MAJOR = set("motorway trunk primary secondary tertiary".split())
ROADS = MAJOR | {a+"_link" for a in MAJOR} | set("unclassified residential service living_street road busway".split())
KEYS = "name name:zh height building:levels width lanes bridge tunnel layer oneway surface ref building:material service".split()


def save(path, obj):
    tmp = path.with_suffix(path.suffix+".part")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False), encoding="utf8")
    tmp.replace(path)


def extract(pbf, target, digest):
    sys.path.append(str(pbf.parent / "lib"))
    import osmium as osm
    tmp = target.with_suffix(".tmp")
    tmp.unlink(missing_ok=True)
    con = sqlite3.connect(tmp)
    con.executescript("""
        CREATE TABLE meta(hash TEXT, credited TEXT);
        CREATE TABLE features(id INTEGER PRIMARY KEY, kind TEXT, osm TEXT, subtype TEXT, tags TEXT, geom BLOB);
        CREATE VIRTUAL TABLE spatial USING rtree(id,x0,x1,y0,y1);
    """)
    con.execute("INSERT INTO meta VALUES(?,?)", (digest, "© OpenStreetMap contributors, ODbL"))
    lat, lon = bounds.ORIGIN
    factor = [111319.49*math.cos(math.radians(lat)), 111035.0]
    batch, errors = [], Counter()
    def flush():
        if batch:
            gs = s.from_wkb([r[-1] for r in batch])
            gs = s.transform(gs, lambda xy: (xy - [lon, lat])*factor)
            con.executemany("INSERT INTO features VALUES(?,?,?,?,?,?)",
                            [(*row[:-1], w) for row, w in zip(batch, s.to_wkb(gs))])
            con.executemany("INSERT INTO spatial VALUES(?,?,?,?,?)",
                            [(r[0], x, a, y, b) for r, (x, y, a, b) in zip(batch, s.bounds(gs))])
            batch.clear()
    f = osm.geom.WKBFactory()
    stream = (osm.FileProcessor(pbf).with_areas(osm.filter.KeyFilter("building"))
              .with_filter(osm.filter.EntityFilter(osm.osm.WAY | osm.osm.AREA)))
    uid = 0
    for obj in stream:
        area = obj.is_area()
        val = obj.tags.get("building" if area else "highway")
        if (area and val in (None, "no", "demolished", "construction")) or (not area and (val not in ROADS or obj.tags.get("area") == "yes")):
            continue
        try:
            geom = f.create_multipolygon(obj) if area else f.create_linestring(obj)
        except (RuntimeError, ValueError):
            errors["building" if area else "road"] += 1
            continue
        key = (("w" if obj.from_way() else "r")+str(obj.orig_id())) if area else "w"+str(obj.id)
        tags = {k:v for k,v in obj.tags if k in KEYS}
        uid += 1
        batch.append((uid, "building" if area else "road", key, val,
                      json.dumps(tags, ensure_ascii=False), geom))
        if len(batch) >= 4096:
            flush()
    flush()
    con.execute("CREATE TABLE errors(kind TEXT, n INTEGER)")
    con.executemany("INSERT INTO errors VALUES(?,?)", list(errors.items()))
    con.commit()
    con.close()
    tmp.replace(target)
    print("Indexed", uid, "extraction errors", dict(errors), flush=True)


def cells_for(city, districts):
    x,y,r,t = city.bounds
    gx, gy = np.mgrid[math.floor(x/1000):math.ceil(r/1000),math.floor(y/1000):math.ceil(t/1000)]
    gx,gy = gx.ravel(),gy.ravel()
    boxes = s.box(gx*1000,gy*1000,(gx+1)*1000,(gy+1)*1000)
    s.prepare(city)
    inside = s.contains_properly(city,boxes)
    edge = ~inside & s.intersects(city,boxes)
    boxes[edge] = s.intersection(boxes[edge],city)
    select = inside | (edge & (s.area(boxes) > 0))
    boxes = boxes[select]
    coords = np.column_stack((gx[select],gy[select]))
    ids = np.empty(len(boxes),dtype=object)
    areas = np.zeros(len(boxes))
    for name,g in districts.items():
        s.prepare(g)
        inner = s.contains_properly(g,boxes)
        edge = ~inner & s.intersects(g,boxes)
        a = inner.astype(float)*1e6
        a[edge] = s.area(s.intersection(boxes[edge],g))
        take = a > areas
        ids[take] = name
        areas[take] = a[take]
    assert all(ids)
    return coords, boxes, ids


def measure(con, city, coords, boxes):
    tree = s.STRtree(boxes)
    n = len(coords)
    lookup = {tuple(c):i for i,c in enumerate(coords)}
    result = {k:np.zeros(n) for k in ("buildings","height_tag","road_m","main_m")}
    osm = Counter()
    stmt = con.execute("SELECT kind, subtype, tags,geom FROM features")
    while rows := stmt.fetchmany(12000):
        kind, sub, tags, blobs = zip(*rows)
        gs = s.from_wkb(blobs)
        is_b = np.array(kind) == "building"
        if is_b.any():
            pts = s.point_on_surface(gs[is_b])
            ok = s.covers(city,pts)
            keys = np.floor(s.get_coordinates(pts[ok])/1000).astype(int)
            idx = np.array([lookup.get(tuple(c),-1) for c in keys],dtype=int)
            selected = np.array(tags,dtype=object)[is_b][ok][idx>=0]
            idx = idx[idx>=0]
            result["buildings"] += np.bincount(idx, minlength=n)
            result["height_tag"] += np.bincount(idx, weights=[int('"height"' in t or '"building:levels"' in t) for t in selected], minlength=n)
            osm["building_records"] += len(idx)
        if (~is_b).any():
            lines = gs[~is_b]
            major = np.array([v.split("_")[0] in MAJOR for v in np.array(sub)[~is_b]])
            wi,ci = tree.query(lines, predicate="intersects")
            # A segment exactly on a grid line is assigned east/north (half-open cells).
            parts = s.intersection(lines[wi],boxes[ci])
            ln = s.length(parts)
            bb = s.bounds(parts)
            ln[(bb[:,0] == (coords[ci,0]+1)*1000) | (bb[:,1] == (coords[ci,1]+1)*1000)] = 0
            result["road_m"] += np.bincount(ci, weights=ln, minlength=n)
            result["main_m"] += np.bincount(ci, weights=ln*major[wi], minlength=n)
            osm["way_records"] += len(np.unique(wi[ln>0]))
    return result, dict(osm)


def classify(road, buildings):
    if road >= 1:
        return "both" if buildings else "roads"
    return "buildings" if buildings else "unmapped"


def index(pbf, out, rebuild):
    start = time.perf_counter()
    data = json.loads((out/"boundary.json").read_bytes())
    audit = data["audit"]
    digest = sha256(pbf.read_bytes()).hexdigest()
    if audit["source_sha256"] != digest:
        raise ValueError("PBF changed, regenerate boundary.json first")
    db = out / DB.name
    if not db.exists() or rebuild:
        extract(pbf,db,digest)
    city = shape(data["city"])
    coords, boxes, ids = cells_for(city, {k:shape(v) for k,v in data["districts"].items()})
    print("Working cells",len(boxes),flush=True)
    con = sqlite3.connect(db)
    if con.execute("SELECT hash FROM meta").fetchone()[0] != digest:
        raise ValueError("Source cache changed, run with --rebuild")
    stats, summary = measure(con, city, coords, boxes)
    errors = dict(con.execute("SELECT kind,n FROM errors").fetchall())
    con.close()
    assigned = {tuple(a["cell"]):a["id"] for r in beijing_routes.load_routes().values() for a in r}
    rows = []
    for i,((x,y),d,area) in enumerate(zip(coords,ids,s.area(boxes))):
        cnt = {k:int(round(v[i])) for k,v in stats.items()}
        rows.append(dict(x=int(x),y=int(y),district=d,area_m2=round(area,2),**cnt,
                         input=classify(cnt["road_m"], cnt["buildings"]),job=assigned.get((x,y),"")))
    with (out/"grid.csv").open("w",newline="",encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary.update(cells=len(rows),by_input=dict(Counter(t["input"] for t in rows)),
                   road_km=round(sum(stats["road_m"])/1000,1),main_km=round(sum(stats["main_m"])/1000,1),
                   height_tag_records=int(sum(stats["height_tag"])),assigned=sum(bool(r["job"]) for r in rows),
                   source_sha256=digest,attribution=audit["attribution"],incomplete_source=audit["incomplete_source"],
                   missing_boundary_ways=len(audit["missing_way_ids"]),geometry_errors=errors,
                   elapsed_s=round(time.perf_counter()-start,2))
    save(out/"status.json",summary)
    print(summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pbf",type=Path,default=bounds.PBF)
    p.add_argument("--out",type=Path,default=OUT)
    p.add_argument("--rebuild",action="store_true")
    args = p.parse_args()
    index(args.pbf,args.out,args.rebuild)
