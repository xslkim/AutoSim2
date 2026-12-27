"""Generate a self-contained work map and local links. No network or remote publication."""
from collections import Counter, defaultdict
from datetime import datetime
import csv
import json
from pathlib import Path
from beijing_city import OUT, save
from beijing_routes import load_routes


def read(path):
    return json.loads(path.read_bytes())


def build():
    local = OUT.parent/"beijing_local"
    refs = read(OUT.parent/"beijing_refs/index.json")
    stats = read(OUT/"status.json")
    mass = read(OUT/"mass.json")
    quality = read(OUT/"mass_check.json")
    if quality["cache"]!=mass["cache"] or not mass["cache"].endswith("/"+stats["source_sha256"]):
        raise ValueError("Rebuild the mass index and rerun mesh checks")
    gallery = read(local/"BJ04.json")["jobs"]
    areas = defaultdict(Counter)
    cells = []
    cats = ("unmapped","roads","buildings","both")
    with (OUT/"grid.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            d = row["district"]
            stat = areas[d]
            stat[row["input"]] += 1
            stat["total"] += 1
            for k in ("height_tag","road_m","buildings_n"):
                stat[k]+=int(row["buildings" if k=="buildings_n" else k])
            cells.append([int(row["x"]),int(row["y"]),d,cats.index(row["input"]),
                          int(row["road_m"]), int(row["buildings"]),int(row["height_tag"]),row["job"]])
    assert len(cells)==stats["cells"]
    jobs = []
    for group,tickets in load_routes().items():
        for i,ticket in enumerate(tickets,1):
            job = ticket["id"]
            review=gallery.get(job,{})
            version = local/"versions"/review["tag"]/job if review else local/"versions/r1"/job
            if group=="A" and not (version/"Main.png").exists():
                version = local/job
            cpu = local/"versions/bj04-c"/job
            status = "previous" if group=="A" else review["status"]
            if group=="C" and status=="missing":
                if (cpu/"ready.md").exists():
                    status="ready"
                elif (cpu/"blocked.md").exists():
                    status="blocked"
                elif (cpu/"views.json").exists():
                    status="cpu"
            pic=version/"Main.png"
            if job=="oly":
                pic=version/"WaterCube.png"
            if job=="oly-axis":
                pic=version/"Ref_OLY_01_facade.png"
            if group=="A" and not pic.exists():
                pic=next(version.glob("*.png"),pic)
            direct="../beijing_local/"+pic.relative_to(local).as_posix() if pic.exists() else ""
            ref="../beijing_refs/"+job+"/index.html"
            href=("../beijing_local/"+review["href"] if review.get("views") else direct or ref)
            jobs.append(dict(job=job,code=f"{group}{i:02}",title=ticket["topic"],status=status,xy=ticket["cell"],
                             href=href,ref=ref,pic=direct,views=review.get("views",0),warnings=review.get("warnings",[])))
    info=dict(created=datetime.now().strftime("%Y-%m-%d %H:%M"),stats=stats,areas=areas,
              jobs=jobs,batches=refs["batches"],mass={k:v for k,v in mass.items() if k!="index"},
              quality={k:v for k,v in quality.items() if k!="review"},seam=(OUT/"g6_seam.svg").is_file())
    info["trial"]=all(p.is_file() for p in (OUT/"huacai/index.html", OUT/"siyuan_audit.svg", local/"BJ05.html"))
    save(OUT/"overview.json",info)
    info["cells"]=cells
    tpl=(Path(__file__).parent/"beijing_assets"/"overview.html").read_text("utf8")
    page=tpl.replace("__DATA__",json.dumps(info,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c"))
    target = OUT/"index.html"
    tmp=target.with_suffix(".part")
    tmp.write_text(page,"utf8")
    tmp.replace(target)
    print(target,len(cells),len(jobs),"first pass renders",sum(t["views"] for t in jobs))


if __name__=="__main__":
    build()
