"""Build local-only comparisons from real registrations and the private BD captures."""
import csv
import json
import math
from pathlib import Path
import re
from urllib.parse import parse_qsl, quote, urlsplit

from PIL import Image

if __package__:
    from .beijing_bd003 import ids
else:
    from beijing_bd003 import ids


ROOT = Path(__file__).resolve().parents[1]
CAPTURE = ROOT.parent / "AutoSim2-input/BJ03/_capture"
BORROWED = {"taiyanggong-north": ("taiyanggong", ("C09-NE", "C09-BY")),
            "xingong-south": ("xingong", ("F05-NK", "F05-XL"))}
ALIAS = {"chaoyang-joy": "joy-pilot"}
FIELDS = {"panoid", "panotype", "heading", "pitch", "l", "tn", "sc",
          "newmap", "shareurl", "pid"}
# These are thematic tips from BJ13-work, never used to assert camera alignment.
TOPIC = {"BJ13_H03_01": "H03-JJ", "BJ13_H03_02": "H03-JJ",
         "BJ11_H03_01": "H03-SJ", "BJ13_F01_01": "F01-TL"}


def read(path):
    return json.loads(path.read_bytes())


def panorama(url, panoid):
    """Pass through registered Baidu links only. Reject stale, mixed or unknown IDs."""
    if not isinstance(url, str) or not re.fullmatch(r"[A-Za-z0-9_-]{10,64}", panoid or ""):
        return ""
    if any(ord(c) < 33 for c in url) or "\\" in url:
        return ""
    try:
        link = urlsplit(url)
        if (link.scheme != "https" or link.netloc != "map.baidu.com" or link.query
                or not re.fullmatch(r"/@[\d.]+,[\d.]+,\d+z(?:,\d+t)?", link.path)):
            return ""
        fields = parse_qsl(link.fragment, keep_blank_values=True, strict_parsing=True)
        args = dict(fields)
        if (len(args) != len(fields) or not set(args) <= FIELDS or
                args.get("panotype") != "street" or args.get("panoid") != panoid
                or ids(url) != {panoid}):
            return ""
        if not all(re.fullmatch(r"[-.\w]+", value) for _, value in fields):
            return ""
        if not all(math.isfinite(float(args[k])) for k in ("heading", "pitch")):
            return ""
        return url
    except (KeyError, ValueError):
        return ""


def png(path, directory):
    """Only reference real files under the expected input directory. Never copy images."""
    if (path.suffix.lower() != ".png" or not path.resolve().is_relative_to(directory.resolve())
            or not path.is_file()):
        return None
    with Image.open(path) as img:
        if img.format != "PNG":
            return None
        img.verify()
    return quote(path.relative_to(ROOT.parent).as_posix(), safe="/-._")


def direction(view):
    x, y = (t - e for t, e in zip(view["target"][:2], view["eye"][:2]))
    return round(math.degrees(math.atan2(x, y)) % 360, 1)


def reference_pool(jobs, captures):
    for job in jobs:
        if job in BORROWED:
            donor, prefixes = BORROWED[job]
            yield from (k for k in captures[donor] if k.startswith(prefixes))
        else:
            yield from captures[job]


def make_comparisons(catalog):
    base = ROOT / "refs/BJ/baidu_streetview"
    archive = {v["id"]: v for v in read(base / "manifest.json")["images"]}
    images, scenes, messages = {}, {}, []
    jobs = {row["job"]: [] for row in catalog["districts"]}
    show = {cam["id"]: cam for cam in read(ROOT / "outputs/beijing_show/BJ13/cameras.json")}
    for row in catalog["districts"]:
        job = row["job"]
        folder = ROOT / row["folder"]
        ticket = read(folder / "assignment.json")
        registered = {v["id"]: v for v in ticket["reference_views"]}
        exact, angles = {}, {}
        for view in read(folder / "views.json"):
            key = view["id"]
            angles[key] = direction(view)
            code = view.get("reference")
            if not code:
                continue
            ref = registered[code]
            raw = archive[code]
            path = ROOT / ref["file"]
            if (key != "Ref_" + code or path.resolve() != (base / raw["file"]).resolve()
                    or math.dist(view["eye"][:2], ref["enu_from_guomao_v6_m"][:2]) > .1
                    or abs((angles[key] - ref["heading_deg"] + 180) % 360 - 180) > .2
                    or abs(view["hfov"] - ref["est_hfov_deg"]) > .1):
                raise ValueError(f"Reference mismatch {job}/{key}")
            file = png(path, base)
            if not file:
                messages.append(f"{job}/{key} 登记原图不可用")
                continue
            images[code] = dict(path=file, job=job, date=str(raw["capture_datetime"])[:7],
                                title=raw["location_zh"], heading=round(raw["heading_deg"], 1),
                                source="百度地图全景", batch="登记", model=key,
                                url=panorama(raw["baidu_url"], raw["panoid"]))
            jobs[job].append(code)
            exact[key] = code
        for k in row["show"]:
            angles[k] = direction(show[Path(k).stem])
        scenes[job] = dict(exact=exact, angles=angles)
    for i in range(1, 11):
        batch = f"BD_{i:03}"
        folder = CAPTURE / batch
        manifest = folder / "manifest.csv"
        if not manifest.is_file():
            messages.append(f"{batch} 未载入")
            continue
        with manifest.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                if row["status"] != "ok" or "百度地图全景" not in row["source"]:
                    continue
                job = ALIAS.get(row["job"], row["job"])
                code = row["shot"]
                if job not in jobs:
                    continue
                if code in images:
                    raise ValueError(f"Duplicate reference {batch}/{code}")
                file = png(folder / row["file"], folder)
                if not file:
                    messages.append(f"{batch}/{code} 文件不可用")
                    continue
                match = re.search(r"heading=(-?\d+(?:\.\d+)?)", row["direction"])
                images[code] = dict(path=file, job=job, date=row["capture_date"],
                                    title=row["anchor1"], source=row["source"], batch=batch,
                                    heading=round(float(match[1]) % 360, 1) if match else None,
                                    url=panorama(row["locator"], row["panoid"]))
                jobs[job].append(code)

    def populate(scene, members):
        options = list(dict.fromkeys(reference_pool(members, jobs)))
        scene["options"] = options
        scene["tips"] = {name: TOPIC.get(name, name.removeprefix("Audit_").replace("_", "-"))
                         for name in scene["angles"]}
        if not options:
            messages.append(f"{members[0]} 暂无街景")

    for job, scene in scenes.items():
        populate(scene, [job])
    for row in catalog["groups"]:
        members = read(ROOT / row["folder"] / "check.json")["jobs"]
        scene = dict(exact={}, angles=dict.fromkeys(row["shots"]))
        populate(scene, members)
        scenes[row["folder"]] = scene
    return dict(images=images, scenes=scenes, messages=messages)


def write_streets(catalog, output):
    street = make_comparisons(catalog)
    # A sibling script works on file:// without a server or external API calls.
    payload = json.dumps(street, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")
    path = output / "baidu.local.js"
    path.write_text("window.BJ_STREETS = " + payload + ";\n", encoding="utf8")
    print(len(street["images"]), "Baidu images,",
          sum(bool(i["url"]) for i in street["images"].values()), "checked link formats,",
          sum(len(r["exact"]) for r in street["scenes"].values()), "registered pairs,",
          len(street["messages"]), "missing input warnings")
