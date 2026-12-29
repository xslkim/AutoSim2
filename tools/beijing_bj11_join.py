"""BJ11 local cross-tile checks. Use --audit-only for signed CPU handoffs without Blender."""
import argparse
import ast
from contextlib import ExitStack
import hashlib
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
import beijing_bj10_join as prior
from beijing_bj08_join import SRC, read, save

DEST = ROOT/"outputs/beijing_city/bj11"
WAVE = "bj11"
LEGACY = {"nanyuan-heyi":"bj07", "nanyuan-north":"bj10", "fushi-brt":"bj10"}
GROUPS = {
    **prior.GROUPS,
    "shangdi": (*prior.GROUPS["shangdi"], "shangdi-ten"),
    "fushi": ("fushi-brt", "tiancun"),
    "taiyang": ("taiyanggong", "taiyanggong-north"),
    "xingong": ("xingong", "xingong-south"),
}
EXTRA = {
    **prior.EXTRA,
    "xingong": [("F05-XG",-8165,-10714,110), ("F05-XL",-8279.8,-11057,50)],
    "taiyang": [("C09-BY",-1098.3,7018,36)],
}
WANDA = ROOT/"districts/beijing/xingong/wanda_proposal.py"


def use_bj12():
    global WAVE, DEST, LEGACY, EXTRA
    WAVE="bj12"
    DEST=ROOT/"outputs/beijing_city"/WAVE
    LEGACY={k:v for k,v in LEGACY.items() if k!="fushi-brt"}
    EXTRA={**EXTRA,"xingong":[("F05-XG",-8165,-10714,110), ("F05-XL",-8279.8,-11057,50),
                              ("Wanda-north",-8085,-10718,176),("Wanda-west",-8290,-10933,89)]}


def use_bj13():
    global WAVE, DEST
    use_bj12()
    WAVE="bj13"
    DEST=ROOT/"outputs/beijing_city"/WAVE


def source(job):
    return SRC/LEGACY.get(job, WAVE)/job


def package(job):
    return SRC/(LEGACY.get(job, WAVE)+"-final")/job


def probes(jobs, original=prior.probes):
    import beijing_bj11 as b
    codes = {t["code"] for job,t in b.tickets().items() if job in jobs}
    if "fushi-brt" in jobs:
        codes.add("H04")
    items = original(jobs)
    for seam in b.EXTRA_SEAMS:
        if not {seam["a"],seam["b"]} <= codes:
            continue
        for key,c,heading,width,_ in seam["lanes"]:
            xy = [float(seam["at"]),float(c)]
            if seam["axis"]=="y":
                xy.reverse()
            items.append((key,xy,heading,width,0))
    return items


def signatures(group, require_final=True):
    import beijing_bj11 as b
    import beijing_bj10 as old
    tasks = b.tickets()
    records = {}
    for job in GROUPS[group]:
        if job not in LEGACY:
            b.verify(tasks[job])
        elif LEGACY[job]=="bj10":
            old.verify(old.tickets()[job])
        handoff = source(job)
        sig = b.q.digest(handoff,b.q.files(handoff))
        if require_final or job in LEGACY:
            target = package(job)
            receipt = read(target/"receipt.json")
            if receipt["issues"] or sig!=receipt["release"] or sig!=b.q.digest(target,b.q.files(target)):
                raise ValueError("Missing, stale or failed render "+job)
        records[job] = sig
    return records


def edges(groups, getter=package):
    # Non-separated asphalt is flagged by the shared geometry inspector. In particular
    # C09's overlapping main surfaces are not a pair of independent edge fits.
    with patch.multiple(prior.previous, GROUPS=GROUPS, probes=probes):
        return prior.edges(groups,getter)


def turn_path(original=prior.turn_path):
    # Retain the exact BJ10 main-road control points for a comparable 597-station sweep.
    def control(path):
        tree = ast.parse(path.read_text("utf-8-sig"))
        return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                    and getattr(n.targets[0],"id","")=="F03_RIGHT_TURN_PATH")
    active = ROOT/"districts"/WAVE/"fengke/street.py"
    if active.is_file() and control(active)!=control(ROOT/"districts/bj10/fengke/street.py"):
        raise ValueError("F03 main-road control points changed")
    return original()


def plan(group):
    # F01's alignment is the same pair of numeric station tables used at build time.
    with patch.multiple(prior, GROUPS=GROUPS, EXTRA=EXTRA, probes=probes, source=source,
                        turn_path=turn_path):
        spec = prior.plan(group)
    # Freeze all new probe definitions here. The Blender interpreter must not import
    # the Python dispatcher or the GIS dependencies from the host environment.
    spec["seams"] = [list(r) for r in probes(GROUPS[group])]
    if group=="xingong":
        names = {mat["name"] for job in GROUPS[group]
                 for mat in read(source(job)/"core/section.json")["materials"]}
        spec["wanda_proposal"] = not any(name.startswith("XG_Wanda_") for name in names)
    return spec


def run(group):
    """Called only inside one dedicated Blender child with handoffs verified by prepare."""
    spec = read(DEST/group/"plan.json")
    with ExitStack() as stack:
        stack.enter_context(patch.multiple(prior, DEST=DEST, package=package))
        stack.enter_context(patch.multiple(prior.previous, GROUPS=GROUPS, EXTRA=EXTRA,
                                           probes=lambda jobs: spec["seams"]))
        if spec.get("wanda_proposal"):
            import beijing_pack_preview as renderer
            original = renderer.load_section
            loaded = []

            def load(scene, folder, *args, **kwargs):
                result = original(scene, folder, *args, **kwargs)
                if folder==package("xingong")/"core":
                    if loaded:
                        raise ValueError("Repeated Wanda load")
                    original(scene,DEST/group/"wanda",True)
                    loaded.append(True)
                return result
            stack.enter_context(patch.object(renderer,"load_section",load))
        prior.run(group)
        if spec.get("wanda_proposal") and not loaded:
            raise ValueError("Missing standalone Wanda proposal")


def wanda(folder):
    from beijing_pack import DistrictIR
    ir = DistrictIR("wanda_unique")
    fn = runpy.run_path(str(WANDA))["build_huaifang_wanda_world"]
    fn(ir,ir.batch("single_wanda"))
    ir.write_section(folder/"wanda")


def audit(groups):
    for group in groups:
        signatures(group,require_final=False)
    stats = edges(groups,source)
    plans = [plan(group) for group in groups]
    print("Edges",len(stats),"merged",[k for k,v in stats.items() if v["merged"]])
    for key in ("directions","routes","special","views"):
        print(key,sum(len(spec[key]) for spec in plans))


def prepare(groups):
    """Run each ready group independently. A sources file is signed only after validation."""
    import beijing_bj11 as b
    groups = list(dict.fromkeys(groups))
    if not groups or set(groups)-GROUPS.keys() or DEST.resolve()!=DEST:
        raise ValueError("Invalid BJ11 groups or destination")
    with b.gpu_slot():
        DEST.mkdir(parents=True,exist_ok=True)
        records = {g:signatures(g) for g in groups}
        profiles = edges(groups)
        if set(groups)==set(GROUPS):
            if len(profiles)!=28:
                raise ValueError("Expected 28 interface measurements")
            save(DEST/"edges.json",profiles)
        for group in groups:
            folder = DEST/group
            if folder.resolve()!=folder:
                raise ValueError("Unexpected link "+group)
            folder.mkdir(exist_ok=True)
            spec = plan(group)
            stamp = hashlib.sha256()
            for file in (Path(__file__), Path(prior.__file__), Path(prior.previous.__file__),
                         ROOT/"tools/beijing_bj08_join.py", ROOT/"tools/beijing_pack_preview.py",
                         ROOT/"districts/bj07/shangdi-info/shichuang_tower.py", WANDA):
                stamp.update(file.read_bytes())
            spec["code"] = stamp.hexdigest()
            shots = [folder/(name+".png") for name in spec["directions"]+spec["views"]]
            saved = folder/"sources.json"
            save(folder/"edges.json",{k:v for k,v in profiles.items() if v["group"]==group})
            if (saved.is_file() and read(saved)==records[group] and (folder/"plan.json").is_file()
                    and read(folder/"plan.json")==spec and (folder/"check.json").is_file()
                    and all(f.is_file() and f.stat().st_size for f in shots)):
                continue
            save(saved,{})
            save(folder/"plan.json",spec)
            if group=="shangdi":
                prior.tower(folder)
            if spec.get("wanda_proposal"):
                wanda(folder)
            print(WAVE.upper(),group,flush=True)
            with (folder/"blender.log").open("w") as log:
                subprocess.run([b.q.BLENDER,"-b","--factory-startup","--python-exit-code","1",
                                "--python",Path(__file__).resolve(),"--",group,WAVE],cwd=ROOT,
                               stdout=log,stderr=subprocess.STDOUT,check=True,timeout=720)
            result = read(folder/"check.json")
            for key in ("runs","fixed"):
                if [r["id"] for r in result[key]]!=spec["directions"]+spec["routes"]+list(spec["special"]):
                    raise ValueError("Incomplete test rows: "+group)
            if group=="waihuan" and any(result[k]["samples"]!=597 for k in ("turn","static_turn")):
                raise ValueError("Incomplete F03 main-road sweep")
            if group=="fushi" and any(not result[k]["count"] for k in ("walk","static_walk")):
                raise ValueError("Incomplete H04 walkway test")
            if not all(f.is_file() and f.stat().st_size for f in shots):
                raise ValueError("Missing image: "+group)
            if signatures(group)!=records[group] or plan(group)!={k:v for k,v in spec.items() if k!="code"}:
                raise ValueError("Inputs changed during render: "+group)
            save(saved,records[group])


if __name__=="__main__":
    if "--" in sys.argv:
        if sys.argv[-1]=="bj13":
            use_bj13()
        elif sys.argv[-1]=="bj12":
            use_bj12()
        run(sys.argv[sys.argv.index("--")+1])
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--audit-only",action="store_true")
        parser.add_argument("groups",nargs="*")
        args = parser.parse_args()
        if any(g not in GROUPS for g in args.groups):
            parser.error("Expected "+str(list(GROUPS)))
        (audit if args.audit_only else prepare)(args.groups or list(GROUPS))
