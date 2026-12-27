"""Offline LOD study only. Build 4 km DistrictIR chunks, never touch the high detail scenes."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import argparse
import csv
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
from time import perf_counter
import shapely as s
from shapely.geometry import shape
from beijing_city import OUT, DB, save

sys.path.insert(0,str(Path(__file__).parent/"beijing_guomao"))
from ir_model import DistrictIR, triangulate_shapely_polygon

SIDE = 4000
FOLDER = OUT/"mass"
VERSION = 2
# Exactly representable in the float32 vertex stream even at Beijing's outskirts.
GRID = 1.0/32


def metres(val):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(?:m|米)?\s*",str(val))
    return float(m[1]) if m else 0.


def height(kind, tags):
    h = metres(tags.get("height"))
    floors = metres(tags.get("building:levels"))
    if 1. <= h <= 650:
        return h,"explicit_m"
    if 1 <= floors <= 150:
        return 3.2*floors,"estimated_levels"
    if kind in ("hut","garage","garages","shed","house","detached","roof"):
        return 4.5,"estimated_default"
    return (18. if kind in ("apartments","commercial","office","hotel") else 9.),"estimated_default"


def radius(kind, tags):
    width = metres(tags.get("width"))
    if 2 <= width <= 48:
        return width*.5
    lanes = metres(tags.get("lanes"))
    if 1 <= lanes <= 12:
        return 1.65*lanes
    return {"motorway":5.8,"trunk":5.6,"primary":5.2,"secondary":4.6,"tertiary":4.,
            "residential":3.,"service":2.2}.get(kind,3.3)


def init():
    global con, city, digest
    con = sqlite3.connect(DB.as_uri()+"?mode=ro",uri=True)
    boundary = json.loads((OUT/"boundary.json").read_bytes())
    digest = boundary["audit"]["source_sha256"]
    if con.execute("SELECT hash FROM meta").fetchone()[0] != digest:
        raise ValueError("Mismatch between city and geometry")
    city = shape(boundary["city"])
    s.prepare(city)


def patches(poly):
    for part in s.get_parts(poly):
        if part.geom_type == "Polygon" and part.area > .05:
            yield part
        elif part.geom_type in ("GeometryCollection","MultiPolygon"):
            yield from patches(part)


def make(key):
    x,y = key
    name = f"mass_{x}_{y}"
    dest = FOLDER/name
    record = dest/"metrics.json"
    cache = f"{VERSION}/{digest}"
    if record.exists():
        prior = json.loads(record.read_bytes())
        if prior["cache"] == cache and (dest/"section.json").exists():
            section = json.loads((dest/"section.json").read_bytes())
            if all((dest/b["file"]).exists() for b in section["batches"]):
                return prior
    a,b,c,d = x*SIDE, y*SIDE,(x+1)*SIDE,(y+1)*SIDE
    clip = s.box(a,b,c,d)
    if not s.contains_properly(city,clip):
        clip = clip.intersection(city)
    ir = DistrictIR(name)
    mats = [ir.mat("mass_wall_"+str(i), col) for i,col in enumerate(("#a8a198","#baafa5","#b4b4ad","#8b9297"))]
    roof = ir.mat("mass_roof","#888888")
    roadmat = ir.mat("mass_road","#55565a",kind="asphalt")
    mass = ir.batch("raw_massing")
    ground = ir.batch("road_footprint")
    cnt = Counter()
    roads = []
    rows = con.execute("""SELECT kind,osm,subtype,tags,geom FROM spatial JOIN features USING(id)
        WHERE x1>=? AND x0<=? AND y1>=? AND y0<=? ORDER BY id""",(a-25,c+25,b-25,d+25))
    for kind,osm,sub,tags,geom in rows:
        g = s.from_wkb(geom)
        tags = json.loads(tags)
        if kind == "building":
            pt = g.representative_point()
            if not (a<=pt.x<c and b<=pt.y<d and s.covers(city,pt)):
                continue
            # A building crossing an edge is emitted whole by exactly one owner.
            h,source = height(sub,tags)
            if not g.is_valid:
                g = s.make_valid(g)
                cnt["footprints_repaired"] += 1
            before = mass.buf.num_faces
            for part in patches(s.set_precision(g,GRID)):
                # Preserve courtyard holes. No facade material inference from photos.
                mass.extrude_shapely(part,0.,h,mats[int(osm[1:])%len(mats)],top_mat=roof)
            if mass.buf.num_faces>before:
                cnt["buildings"] += 1
                cnt[source] += 1
            else:
                cnt["empty_buildings"] += 1
        elif (any(tags.get(k,"no") not in ("0","no","false") for k in ("tunnel","bridge","layer"))):
            cnt["deferred_grade_observations"] += 1
        else:
            roads.append(g.buffer(radius(sub,tags),quad_segs=2))
    if roads:
        # Dissolve intersections before triangulation. Projected strips are non-driveable.
        patch = s.set_precision(s.union_all(roads,grid_size=.01).intersection(clip),GRID)
        for part in patches(patch):
            xy,faces,_ = triangulate_shapely_polygon(part)
            if len(faces):
                ground.mesh([(xx,yy,.02) for xx,yy in xy],faces.tolist(),roadmat)
                cnt["pavement_m2"] += round(part.area)
    ir.stats.update(study_only=True, source="© OpenStreetMap contributors, ODbL",source_sha256=digest,
                    grade_separated_roads_deferred=True, owner=[x,y], chunk_m=SIDE)
    stats = ir.write_section(dest)
    result = dict(cache=cache, x=x, y=y, counts=dict(cnt), faces=stats["total_faces"])
    save(record,result)
    return result


def select(rows, all_regions):
    blocks = set()
    samples = {}
    def key(r):
        return int(r["x"])//4, int(r["y"])//4
    for r in rows:
        if r["input"]=="unmapped":
            continue
        k = key(r)
        if all_regions or r["job"]:
            blocks.add(k)
        if r["input"]=="both":
            score = int(r["buildings"])+int(r["main_m"])/200.
            if score > samples.get(r["district"],(-1,None))[0]:
                samples[r["district"]] = (score,k)
    return sorted(blocks | {v[1] for v in samples.values()})


def build(all_regions,workers):
    t = perf_counter()
    FOLDER.mkdir(parents=True,exist_ok=True)
    with (OUT/"grid.csv").open(encoding="utf-8-sig") as f:
        keys = select(list(csv.DictReader(f)),all_regions)
    print("Chunks queued",len(keys),flush=True)
    with ProcessPoolExecutor(max_workers=workers,initializer=init) as pool:
        results = []
        for n, r in enumerate(pool.map(make,keys),1):
            results.append(r)
            if not n%100:
                print("assembled",n,round(perf_counter()-t,1),flush=True)
    cnt = Counter()
    for row in results:
        cnt.update(row["counts"])
    summary = dict(mode="all" if all_regions else "sample",chunks=len(keys),nonempty=sum(r["faces"]>0 for r in results),
                   faces=sum(r["faces"] for r in results),counts=dict(cnt),elapsed_s=round(perf_counter()-t,1),
                   cache=results[0]["cache"],chunk_m=SIDE,credit="© OpenStreetMap contributors · ODbL")
    save(OUT/("mass.json" if all_regions else "sample.json"),dict(**summary,index=results))
    print(summary)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--all", action="store_true")
    p.add_argument("--workers",type=int,choices=range(1,9),default=3)
    args=p.parse_args()
    build(args.all,args.workers)
