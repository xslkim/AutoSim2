"""Index the pinned BJ13 release locally. Never dispatch, rerender or edit inputs."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

from PIL import Image
if __package__:
    from .beijing_catalog_street import write_streets
else:
    from beijing_catalog_street import write_streets

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
LOCAL = OUT / "beijing_local"
SHOW = OUT / "beijing_show/BJ13"
CATALOG = OUT / "beijing_catalog"
PIN = ROOT / "docs/parallel/BJ13-catalog.csv"
LAYERS = ["beijing", *(f"bj{i:02d}" for i in range(7, 14))]
GROUPS = dict(shangdi="上地", fushi="阜石路", jinchan="金蝉", taiyang="太阳宫",
              waihuan="外环", nanyuan="南苑", xingong="新宫")


def read(path):
    return json.loads(path.read_bytes())


def relative(path):
    return path.relative_to(ROOT).as_posix()


def require(test, detail):
    if not test:
        raise ValueError(str(detail))


def image_path(path):
    with Image.open(path) as img:
        require(img.format == "PNG", path)
        img.verify()
    return relative(path)


def collect():
    with PIN.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    sources = {p.parent.name for layer in LAYERS
               for p in (ROOT / "districts" / layer).glob("*/*.py")}
    require(len(sources) == len(rows) == 44 and sources == {r["job"] for r in rows},
            "BJ13 source folders and catalog differ")
    counts = Counter()
    for row in rows:
        job, version = row["job"], row["version"]
        base = LOCAL if version == "local" else LOCAL / "versions" / version
        folder = base / job
        ticket = read(folder / "assignment.json")
        require(ticket["id"] == job, folder)
        row["code"] = ticket.get("code", "")
        row["folder"] = relative(folder)
        layers = [ROOT / "districts" / layer / job for layer in reversed(LAYERS)]
        row["sources"] = [relative(d) for d in layers if any(d.glob("*.py"))]
        if version.endswith("-final"):
            require(not read(folder / "receipt.json")["issues"], folder)
            counts["frozen"] += 1
        for section in ("core", "context"):
            d = folder / section
            batches = read(d / "section.json")["batches"]
            for batch in batches:
                p = d / batch["file"]
                require(p.suffix == ".npz" and p.stat().st_size > 0, p)
                counts[section] += 1
        views = [v["id"] for v in read(folder / "views.json")]
        rendered = [v["camera"] for v in read(folder / "render-all.json")]
        ids = [v["id"] if isinstance(v, dict) else v for v in rendered]
        require(Counter(ids) == Counter(views) == Counter(p.stem for p in folder.glob("*.png"))
                and {"Main", "Offset"} <= set(views), folder)
        row["shots"] = {name: image_path(folder / (name + ".png")) for name in views}
        counts["single"] += len(views)
        row["show"] = {}
    by_job = {r["job"]: r for r in rows}
    shots = {c["id"]: c for c in read(SHOW / "cameras.json")}
    checks = read(SHOW / "checks.json")
    require(len(shots) == 14 and len({v["sha256"] for v in checks}) == len(checks) == 28,
            "BJ13 show manifest")
    for check in checks:
        p = SHOW / check["frame"]
        camera = shots[p.stem]
        require(hashlib.sha256(p.read_bytes()).hexdigest() == check["sha256"]
                and read(p.with_suffix(".json"))["camera"] == camera, p)
        by_job[camera["job"]]["show"][check["frame"]] = image_path(p)
    require({k for r in rows for k in r["show"]} ==
            {f"{engine}/{s}.png" for engine in ["Cycles", "UE"] for s in shots}, "pairs")
    groups = []
    for key, place in GROUPS.items():
        folder = OUT / "beijing_city/bj13" / key
        read(folder / "check.json")
        frames = {p.stem: image_path(p) for p in sorted(folder.glob("*.png"))}
        groups.append(dict(place=place, folder=relative(folder), shots=frames))
        counts["joined"] += len(frames)
    require((counts["single"], counts["frozen"], counts["joined"]) == (243, 28, 42), counts)
    return dict(districts=rows, groups=groups, counts=dict(counts))


def main():
    data = collect()
    template = Path(__file__).with_suffix(".html").read_text("utf8")
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    compare = Path(__file__).with_name("beijing_catalog_compare.js").read_text("utf8")
    html = template.replace("/*COMPARE*/", compare).replace("/*DATA*/", payload.replace("<", r"\u003c"))
    CATALOG.mkdir(exist_ok=True)
    write_streets(data, CATALOG)
    (CATALOG / "index.html").write_text(html, "utf8")
    (CATALOG / "catalog.json").write_text(payload + "\n", "utf8")
    print(len(data["districts"]), "jobs", data["counts"], "14 verified pairs")


if __name__ == "__main__":
    main()
