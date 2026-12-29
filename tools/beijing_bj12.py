"""BJ12 revisions. Reuse the local job queue in a separate process and namespace."""
import sys

import beijing_bj11 as core

LABEL = "bj12"
OUT = core.q.OUT/"BJ12"
BASE = core.q.OUT/"versions/bj12"
FINAL = core.q.OUT/"versions/bj12-final"
CLAIMS = core.q.OUT/"bj12-claims"
ORDER = "H04 C15 F05 H05 C09 F07 H06 C10 F01 H02 C13 F04 H03 C14 F03 H01".split()
CAMERAS = {
    "H04":[(-18021.0,1598.03,114.53),(-18003.,1624.22,294.66)],
    "H06":[(-12788.43,14245.,149.47)],
    "C09":[(-1166.,6948.,36)],
    "C10":[(4934.,1309.,51)],
    "C15":[(-1107.,7078.,335)],
    "F05":[(-8309.,-10977.,173)],
    "F07":[(-8282.,-11037.,354)],
    "F04":[(-15156.,-9817.,20)]}
_previous = core.tickets
_verify = core.verify
_check = core.check


def tickets():
    legacy = _previous()
    legacy["fushi-brt"]=core.prev.tickets()["fushi-brt"]
    by_code={t["code"]:t for t in legacy.values()}
    work={}
    for code in ORDER:
        t=by_code[code].copy()
        job=t["id"]
        cams=[core.prev.old.camera(f"BJ12_{code}_{i:02}",xyz)
              for i,xyz in enumerate(CAMERAS.get(code,[]),1)]
        t.update(baseline=t["wave"],wave=LABEL,code_dir="districts/bj12/"+job,
                 instructions="docs/parallel/BJ12.md",goal="按 BJ12-work.md 返修 "+code,
                 diagnostics=t["diagnostics"]+cams,added_views=cams)
        for k in ("timebox_minutes","max_revisions"):
            t.pop(k,None)
        if code=="H04":
            t["seams"]=t["seams"]+[core.EXTRA_SEAMS[1]]
            t["ref_jobs"]=["fushi-brt","tiancun"]
        work[job]=t
    return work


def extra_checks(t):
    import beijing_bj12_traffic as vehicles
    audits={"traffic":vehicles}
    if t["code"] in ("F05","F07"):
        import beijing_bj12_lines as paint
        audits["lines"]=paint
    return audits


def check(t, *, base=BASE):
    p=base/t["id"]
    results={}
    errors=[]
    for key,mod in extra_checks(t).items():
        result=mod.check(t["id"],p)
        core.q.save(p/(key+".json"),result)
        results[key]=result
        if result["issues"]:
            errors.append("Inspect "+key+".json "+str(result["issues"])[:240])
    data=_check(t)
    core.need(not errors," | ".join(errors))
    if t["code"]=="H04":
        walk=p/"walk.json"
        original=core.q.OUT/"versions"/t["baseline"]/t["id"]/"walk.json"
        if not walk.exists():
            with walk.open("xb") as f:
                f.write(original.read_bytes())
        core.prev.old.check_walk(t,core.read(walk))
        data["walk"]=core.read(walk)
    return {**data,**results}


def verify(t, *, base=BASE):
    _verify(t)
    current,*prior=core.folders(t)
    def changed(path):
        previous=next((d/path.name for d in prior if (d/path.name).is_file()),None)
        return previous is None or previous.read_bytes()!=path.read_bytes()
    core.need(any(changed(f) for f in current.glob("*.py")),"No change to the inherited modules")
    p=base/t["id"]
    report=core.read(p/"check.json")
    for key in extra_checks(t):
        core.need(key in report and not report[key]["issues"],"Missing "+t["wave"].upper()+" check "+key)
    if t["code"]=="H04":
        core.need(report["walk"]==core.read(p/"walk.json"),"H04 walkway changed")


def configure():
    # Only the BJ12 CLI calls this in its own interpreter. BJ11 and its ongoing
    # capture process keep their original runners and claim paths.
    import beijing_bj11_join as joint
    core.WAVE=LABEL
    core.OUT,core.BASE,core.FINAL,core.CLAIMS=OUT,BASE,FINAL,CLAIMS
    core.tickets,core.verify,core.check=tickets,verify,check
    core.TRAFFIC=set()  # use the full vehicle audit above, keep the legacy clearance checks
    joint.use_bj12()
    import beijing_bj11_watch as observer
    observer.STATE,observer.STOP=OUT/"progress.json",OUT/"STOP"


def main():
    if len(sys.argv)>1:
        if sys.argv[1]=="capture-init" or (sys.argv[1] in ("claim","finish") and len(sys.argv)>2 and sys.argv[2]=="5"):
            raise ValueError("Agent 5 continues in BJ11")
    configure()
    if sys.argv[1:]==["baseline"]:
        for job,t in tickets().items():
            p=OUT/job
            core.need(core.read(p/"assignment.json")==t,"Run prepare first")
            record={k:v.check(job,core.before(t)) for k,v in extra_checks(t).items()}
            core.q.save(p/"baseline.json",record)
            print(t["code"],[(k,len(r["issues"]),len(r["warnings"])) for k,r in record.items()],flush=True)
        return
    core.main()


if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,OSError) as exc:
        sys.exit("BJ12: "+str(exc).replace("BJ06 Agent","Agent"))
