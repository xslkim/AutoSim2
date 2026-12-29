"""BJ10 cross-tile audit. --audit-only reads frozen CPU releases without taking a GPU lock.

Default execution checks signed render receipts, then runs one Blender child per group.
Outputs are local to outputs/beijing_city/bj10. No model code is executed to get routes.
"""
import argparse
import ast
import hashlib
import math
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
import beijing_bj09_join as previous
from beijing_bj08_join import GROUPS, EXTRA, SRC, check, probes, read, save

DEST = ROOT/"outputs/beijing_city/bj10"
LEGACY = {"shangdi-info":"bj09", "taiyanggong":"bj09", "nanyuan-heyi":"bj07"}


def source(job):
    return SRC/LEGACY.get(job, "bj10")/job


def package(job):
    return SRC/(LEGACY.get(job, "bj10")+"-final")/job


def turn_path():
    """Southbound main road, not the service-road approximation in the old joined audit."""
    tree = ast.parse((ROOT/"districts/bj10/fengke/street.py").read_text("utf-8-sig"))
    points, = [ast.literal_eval(row.value) for row in tree.body if isinstance(row, ast.Assign)
               and getattr(row.targets[0], "id", "") == "F03_RIGHT_TURN_PATH"]
    samples = []
    for a, b in zip(points, points[1:]):
        n = math.ceil(math.dist(a,b)/.20)
        samples.extend([[x+(y-x)*i/n for x,y in zip(a,b)] for i in range(n)])
    samples.append(list(points[-1]))
    if len(samples) != 597 or samples[-1] != [-14111.6,-9950.]:
        raise ValueError("F03 main-road sweep changed")
    return samples


def special_paths(group):
    if group == "shangdi":
        return {"sd4-long":[[-13057.211,14049.503],[-13000,14073.862],[-12970,14086.64]]}
    if group == "nanyuan":
        # Use the exact BJ10 station tables and westward motor-lane offset used by release.
        import beijing_bj10_clearance as clearance
        routes = clearance._paths("nanyuan-brt",source("nanyuan-brt"))
        return {"ny-e-"+key:pts.tolist() for key,pts in routes.items()}
    return {}


def edges(groups, getter=package):
    """Use the BJ09 fit for comparability, including its separate BRT pavement mask."""
    import beijing_bj09_monitor as monitor
    with patch.object(previous, "package", getter):
        return monitor.edges(groups)


def signatures(group, require_final=True):
    import beijing_bj10 as b
    work, prior, result = b.tickets(), b.prev.tickets(), {}
    for job in GROUPS[group]:
        p = source(job)
        if job in work:
            b.verify(work[job])
        elif job in prior:
            b.prev.verify(prior[job])
        elif job != "nanyuan-heyi":
            raise ValueError("Unknown source "+job)
        signature = b.q.digest(p,b.q.files(p))
        if require_final or job in LEGACY:
            dst = package(job)
            receipt = read(dst/"receipt.json")
            b.need(not receipt["issues"] and signature == receipt["release"] ==
                   b.q.digest(dst,b.q.files(dst)), "Stale or failed receipt: "+job)
        result[job] = signature
    return result


def plan(group):
    jobs = GROUPS[group]
    routes = [job+"-"+str(i+1) for job in jobs
              for i,_ in enumerate(read(source(job)/"assignment.json").get("paths",[]))]
    result = dict(directions=[key for key,*_ in probes(jobs)], routes=routes,
                  special=special_paths(group), views=[key for key,*_ in EXTRA.get(group,())])
    if group == "waihuan":
        result["turn"] = turn_path()
    if group == "fushi":
        result["walk"] = read(source("fushi-brt")/"walk.json")
    return result


def audit(groups):
    for group in groups:
        signatures(group, require_final=False)
    profiles = edges(groups,source)
    plans = [plan(group) for group in groups]
    counts = [len(profiles)] + [sum(len(item[k]) for item in plans)
                               for k in ("directions","routes","special","views")]
    if set(groups)==set(GROUPS) and counts != [18,19,14,3,8]:
        raise ValueError("Unexpected audit inventory "+str(counts))
    print("edges, directions, original paths, new paths, extra views:", *counts)
    for k in ("delta_m","side_m","heading_deg"):
        print(k,max((r[k] for r in profiles.values() if r[k] is not None),default=None))
    print("merged", [key for key,r in profiles.items() if r["merged"]])
    for p in plans:
        for key,path in p["special"].items():
            print(key, round(sum(map(math.dist,path,path[1:])),3),"m")
        if "turn" in p:
            print("F03 main road",len(p["turn"]),"samples")
        if "walk" in p:
            print("H04 walk",len(p["walk"]),"control points")


def run(group):
    """Called in a dedicated Blender process. Keep the previous cameras, light and samples."""
    folder = DEST/group
    spec = read(folder/"plan.json")
    walks = []
    walk_impl = previous.walk

    def inspect(scene,graph,paths):
        expected = spec["directions"]+spec["routes"]
        if [key for key,*_ in paths] != expected:
            raise ValueError("Unexpected paths in "+group)
        extra = [(key,pts,False) for key,pts in spec["special"].items()]
        if group == "fushi":
            # BJ09.walk reads a hard-coded path. Supply only the checked BJ10 walk
            # points during that function, once per depsgraph (with and without traffic).
            with patch.object(previous, "read", lambda _:spec["walk"]):
                walks.append(walk_impl(scene,graph))
        return check(scene,graph,paths+extra)

    # Overrides are scoped to this child only. No prior audit output is opened for writing.
    with patch.multiple(previous, DEST=DEST, package=package, check=inspect,
                        turn_path=lambda:spec["turn"], walk=lambda *_:walks[0]):
        previous.run(group)
    data = read(folder/"check.json")
    data["static_walk"] = walks[1] if walks else None
    data["supplemental_ids"] = list(spec["special"])
    save(folder/"check.json",data)


def tower(folder):
    from beijing_pack import DistrictIR
    sys.path.insert(0,str(ROOT/"districts/bj07/shangdi-info"))
    from shichuang_tower import build_shichuang_complex_world
    ir = DistrictIR("shichuang_unique")
    build_shichuang_complex_world(ir, ir.batch("single_shichuang"))
    ir.write_section(folder/"tower")


def prepare(groups):
    import beijing_bj10 as b
    with b.q.one_process():
        if DEST.resolve()!=DEST:
            raise ValueError("Unexpected link at BJ10 audit root")
        DEST.mkdir(parents=True, exist_ok=True)
        records = {group:signatures(group) for group in groups}
        profiles = edges(groups)
        if set(groups)==set(GROUPS):
            b.need(len(profiles)==18, "Missing edge profiles")
            save(DEST/"edges.json",profiles)
        for group in groups:
            folder = DEST/group
            if folder.resolve()!=folder:
                raise ValueError("Unexpected link "+group)
            folder.mkdir(exist_ok=True)
            spec = plan(group)
            code = hashlib.sha256()
            for file in (Path(__file__),Path(previous.__file__),ROOT/"tools/beijing_bj08_join.py",
                         ROOT/"tools/beijing_pack_preview.py",ROOT/"districts/bj07/shangdi-info/shichuang_tower.py"):
                code.update(file.read_bytes())
            spec["code"] = code.hexdigest()
            images = [folder/(key+".png") for key in spec["directions"]+spec["views"]]
            saved = folder/"sources.json"
            if (saved.is_file() and read(saved)==records[group] and (folder/"plan.json").is_file()
                    and read(folder/"plan.json")==spec and (folder/"check.json").is_file()
                    and all(p.is_file() and p.stat().st_size for p in images)):
                print(group, "already checked", flush=True)
                continue
            # Invalidate any previous success marker before changing the plan.
            save(saved,{})
            save(folder/"plan.json",spec)
            save(folder/"edges.json",{k:v for k,v in profiles.items() if v["group"]==group})
            if group=="shangdi":
                tower(folder)
            print("running",group,flush=True)
            with (folder/"blender.log").open("w") as log:
                subprocess.run([b.q.BLENDER,"-b","--factory-startup","--python-exit-code","1",
                                "--python",Path(__file__).resolve(),"--",group],cwd=ROOT,
                               stdout=log,stderr=subprocess.STDOUT,check=True,timeout=720)
            result = read(folder/"check.json")
            for mode in ("fixed","runs"):
                b.need([r["id"] for r in result[mode]] ==
                       spec["directions"]+spec["routes"]+list(spec["special"]), "Missing ray tests")
            if group=="waihuan":
                b.need(all(result[k]["samples"]==597 for k in ("turn","static_turn")), "Bad turn sweep")
            if group=="fushi":
                b.need(all(result[k]["count"]>0 for k in ("walk","static_walk")), "Missing walk")
            b.need(all(p.is_file() and p.stat().st_size for p in images),"Missing joined images")
            b.need(signatures(group)==records[group] and plan(group)=={k:v for k,v in spec.items() if k!="code"},
                   "Inputs changed during render")
            save(saved,records[group])
            print("finished",group,flush=True)


if __name__=="__main__":
    if "--" in sys.argv:
        run(sys.argv[sys.argv.index("--")+1])
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--audit-only",action="store_true")
        parser.add_argument("groups",nargs="*")
        args = parser.parse_args()
        if any(g not in GROUPS for g in args.groups):
            parser.error("Expected group names from "+str(list(GROUPS)))
        (audit if args.audit_only else prepare)(args.groups or list(GROUPS))
