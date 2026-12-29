"""BJ13: expand signed BJ12 tiles, with one local publisher and isolated author slots."""
from itertools import combinations
import sys

import beijing_bj11 as b
import beijing_bj12 as prior

WAVE = "bj13"
OUT = b.q.OUT / "BJ13"
BASE = b.q.OUT / "versions" / WAVE
FINAL = BASE.with_name(WAVE+"-final")
CLAIMS = b.q.OUT / "bj13-claims"
ORDER = "H03 C15 F07 H02 C09 F05 H01 C14 F04 H06 C13 F01 H04 C10 F03 H05".split()
# Diagnostic cameras in the model's ENU frame. They are not panorama registrations.
CAMERAS = {
    "H03": [(-13505.3, 15390., 159), (-13531., 15335.5, 63)],
    "C15": [(-1069., 7060., 36)],
    "C13": [(3265., -5282.35, 270)],
    "C14": [(3231., -4585., 269.55)],
    "F01": [(-5212.6, -10347., 151)],
    "F04": [(-15145.3, -9822.3, 40)],
    "F05": [(-8049., -10727.3, 90)],
}


def tickets():
    by_code = {t["code"]:t for t in prior.tickets().values()}
    work = {}
    for code in ORDER:
        t = by_code[code].copy()
        job = t["id"]
        added = [b.prev.old.camera(f"BJ13_{code}_{i:02}",xyz)
                 for i,xyz in enumerate(CAMERAS.get(code, ()),1)]
        if code == "F04":
            added[0].update(eye=[-15145.3,-9822.3,3.5],target=[-15137.,-9814.25,.95],hfov=76)
        t.update(wave=WAVE, baseline="bj12", code_dir="districts/bj13/"+job,
                 instructions="docs/parallel/BJ13.md", goal="按 BJ13-work.md 扩展 "+code,
                 diagnostics=t["diagnostics"]+added, added_views=added)
        if code == "F03":
            t["ref_jobs"] = list(dict.fromkeys(t["ref_jobs"]+["fengtai-abp"]))
        work[job] = t
    b.need(len(work)==len(by_code)==len(ORDER),"Incorrect job coverage")
    return work


def driving(t, directory):
    """Check baked footprints before release. Do not confuse this with joined ray tests."""
    import shapely as sh
    from beijing_bj11_traffic import _vehicles
    cars = list(_vehicles(directory/"core"))
    issues = []
    for (x,z,u),(y,h,v) in combinations(cars,2):
        if abs(z-h)<1.3 and u.intersection(v).area>.25:
            issues.append(f"overlapping vehicles {x.round(2).tolist()} {y.round(2).tolist()}")
    if t["code"] == "F07":
        for i,path in enumerate(t["paths"],1):
            sweep = sh.LineString(path).buffer(1.05,cap_style="flat")
            for x,z,body in cars:
                if abs(z)<.25 and sweep.intersection(body).area>.0001:
                    issues.append(f"F07 route {i} occupied at {x.round(2).tolist()}")
    return dict(vehicles=len(cars),issues=issues)


def check(t):
    p = BASE/t["id"]
    report = prior.check(t,base=BASE)
    result = driving(t,p)
    expected = b.read(OUT/t["id"]/"baseline.json")["traffic"]["vehicles"]
    if result["vehicles"] < expected:
        result["issues"].append(f"vehicle count below BJ12 ({expected})")
    b.q.save(p/"driving.json",result)
    b.need(not result["issues"],"Inspect driving.json "+str(result["issues"])[:300])
    report["driving"] = result
    return report


def verify(t):
    prior.verify(t,base=BASE)
    p = BASE/t["id"]
    result = b.read(p/"driving.json")
    b.need(not result["issues"] and result==b.read(p/"check.json")["driving"],"Recheck driving.json")


def configure():
    import beijing_bj11_join as joint
    b.WAVE,b.OUT,b.BASE,b.FINAL,b.CLAIMS = WAVE,OUT,BASE,FINAL,CLAIMS
    b.tickets,b.check,b.verify,b.TRAFFIC = tickets,check,verify,set()
    joint.use_bj13()
    import beijing_bj11_watch as observer
    observer.STATE,observer.STOP = OUT/"progress.json",OUT/"STOP"


def baseline():
    for job,t in tickets().items():
        p = OUT/job
        b.need(b.read(p/"assignment.json")==t,"Run prepare first")
        ref = b.before(t)
        b.need(b.read(ref/"receipt.json")["release"]==b.q.digest(ref,b.q.files(ref)),job)
        checks = {k:v.check(job,ref) for k,v in prior.extra_checks(t).items()}
        checks["driving"] = driving(t,ref)
        b.need(checks["traffic"]["vehicles"]==checks["driving"]["vehicles"]>0,"No vehicle scan "+job)
        b.q.save(p/"baseline.json",checks)
        print(t["code"],checks["driving"],flush=True)


if __name__ == "__main__":
    try:
        if sys.argv[1:2]==["capture-init"] or (
                sys.argv[1:2] in (["claim"],["finish"]) and len(sys.argv)>2 and int(sys.argv[2])==5):
            raise ValueError("Agent 5 continues in BJ11")
        configure()
        if sys.argv[1:]==["baseline"]:
            baseline()
        else:
            b.main()
    except (ValueError,KeyError,OSError) as exc:
        sys.exit("BJ13: "+str(exc).replace("BJ06 Agent","Agent"))
