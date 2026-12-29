"""BJ11 local, resumable production orders. Private imagery stays outside the repository."""
import argparse
from contextlib import ExitStack, contextmanager
import errno
import hashlib
import os
import runpy
import sys

import beijing_bj10 as prev

q, claims, ROOT, read, need = prev.q, prev.claims, prev.ROOT, prev.read, prev.need
WAVE="bj11"
OUT = q.OUT/"BJ11"
BASE, FINAL = q.OUT/"versions/bj11", q.OUT/"versions/bj11-final"
CLAIMS = q.OUT/"bj11-claims"
BATCHES = {name:prev.BATCH.parent/name for name in ("BD_008","BD_009","BD_010")}
ORDER = "H06 C10 F04 H02 C09 F03 H03 C15 F01 H01 C13 F05 H05 C14 F07".split()
OLD = {"H03":"bj07","H05":"bj07","F05":"bj07","H01":"bj09","C09":"bj09"}
NEW = {"C15":("taiyanggong-north",[-2,7],"太阳宫北街路口", "taiyanggong"),
       "F07":("xingong-south",[-9,-12],"新宫站 B 口与商业二街", "xingong")}
EXTRA_SEAMS = [
    dict(a="H02",b="H03",axis="y",at=15000,lanes=[
        ["info-n-sb",-13504.829,156.66,13.6,"w25659856"],
        ["info-n-nb",-13484.858,336.44,13.6,"w25659843"]]),
    dict(a="H04",b="H05",axis="x",at=-18000,lanes=[
        ["fs-east",1588.452,114.53,12.6,"w119983736"],
        ["fs-west",1622.840,294.66,16.0,"w119983726"]]),
    dict(a="C09",b="C15",axis="y",at=7000,lanes=[
        ["tyg-ne",-1111.269,35.89,11.04,"C09 NE"],
        ["tyg-sw",-1124.427,215.80,10.36,"C09 SW"],
        ["tyg-e-aux",-1099.259,35.46,7.2,"C09 east"],
        ["tyg-w-aux",-1136.382,215.55,6.4,"C09 west"]]),
    dict(a="F07",b="F05",axis="y",at=-11000,lanes=[
        ["xg-sb",-8308.678,172.96,13.0,"Huaifang West SB"],
        ["xg-nb",-8285.976,353.82,13.0,"Huaifang West NB"]])]
# All cameras are in world ENU. Preserve older views, even disputed original registrations.
CAMERAS = {
    "H06":[(-12775.,14233.,44),(-12758.,14224.,207)],
    "H02":[(-13045.,14055.,58),(-13005.,14071.,286)],
    "H03":[(-13489.22,15010.,336.44),(-13513.4,15020.,156.66)],
    "H05":[(-17965.,1607.,294.66),(-17957.,1603.3,294.66),(-17986.,1582.,114.53)],
    "C10":[(4700.,1556.,127),(4860.,1562.,212)],
    "C15":[(-1104.,7010.,36),(-1098.3,7018.,36),(-1069.7,7076.,216),(-1055.2,7078.,36)],
    "F03":[(-14125.,-9397.,32)],
    "F04":[(-15150.,-9812.,6),(-15041.,-9882.,201)],
    "F05":[(-8085.,-10718.,176),(-8290.,-10933.,89)],
    "F07":[(-8279.8,-11057.,50),(-8280.7,-11049.,50),(-8307.4,-11010.,112),(-8301.9,-11055.,173)]}
SEE = {"H03":["shangdi-five"],"H05":["fushi-brt"],"C15":["taiyanggong"],
       "F07":["xingong"],"F01":["nanyuan-heyi"],"H01":["shangdi-five"]}
TRAFFIC = {"H06","F03","F04"}


class QueueBusy(Exception):
    """Another batch currently holds the global render lock."""


@contextmanager
def gpu_slot():
    with ExitStack() as stack:
        try:
            stack.enter_context(q.one_process())
        except OSError as exc:
            if exc.errno in (errno.EACCES,errno.EAGAIN) and not exc.filename:
                raise QueueBusy from exc
            raise
        yield


def tickets():
    by_wave = {"bj10":prev.tickets(),"bj09":prev.prev.tickets(),"bj07":prev.old.prev.tickets()}
    inventory = [t for group in by_wave.values() for t in group.values()]
    inventory += [t for group in q.load_routes().values() for t in group]
    work = {}
    for code in ORDER:
        pc, seq = code[0], int(code[1:])
        if code in NEW:
            job, cell, title, ref = NEW[code]
            x,y = cell
            need(not any(t["id"]==job or t["cell"]==cell for t in inventory), "Grid in use: "+job)
            t = dict(id=job,code=code,agent={"C":3,"F":4}[pc],machine=pc,seq=seq,topic=title,
                     local_out="outputs/beijing_jobs/"+job,branch="main",cell=cell,read_margin_m=80,
                     bounds_xy_m=[x*1000,y*1000,(x+1)*1000,(y+1)*1000],new_cell=True,
                     reference_views=[],refs=[],wide_stations_in_order=0,ref_jobs=[ref],diagnostics=[])
            wave = None
        else:
            wave = OLD.get(code,"bj10")
            original, = [r for r in by_wave[wave].values() if r["code"]==code]
            t = original.copy()
            job = t["id"]
        for key,value in dict(diagnostics=[],new_cell=False,seams=[],paths=[],ref_jobs=[job]).items():
            t.setdefault(key,value)
        cameras = []
        for i,xyz in enumerate(CAMERAS.get(code,[])):
            name = ("Main","Offset")[i] if code in NEW and i<2 else f"BJ11_{code}_{i+1:02}"
            camera = prev.old.camera(name,xyz)
            if code=="C10":
                camera["eye"][2]=2.5
                camera["target"][2]=[10.42,6.87][i]
            cameras.append(camera)
        t.update(wave="bj11",baseline=wave,code_dir="districts/bj11/"+job,
                 goal="按 BJ11 长任务单完成 "+code,instructions="docs/parallel/BJ11.md",
                 diagnostics=t["diagnostics"]+cameras,added_views=cameras,
                 seams=t["seams"]+[s for s in EXTRA_SEAMS if code in (s["a"],s["b"])],
                 ref_jobs=list(dict.fromkeys(prev.prev.ref_jobs(t)+SEE.get(code,[]))))
        if code=="C15":
            t["paths"]=[[[-1111.2,7000.1],[-1079.72,7043.59],[-1050.7,7084.25]],
                        [[-1124.354,7000.1],[-1087.07,7051.79]]]
        if code=="F07":
            t["paths"]=[[[-8308.67,-11000.10],[-8297.23,-11092.66]],
                        [[-8285.965,-11000.10],[-8276.42,-11088.30]]]
        need(not any(r["cell"]==t["cell"] for r in work.values()),"Duplicate BJ11 cell")
        work[job]=t
    return work


def before(t):
    return q.OUT/"versions"/(t["baseline"]+"-final")/t["id"]


def expected_views(t):
    return (read(before(t)/"views.json") if t["baseline"] else [])+t["added_views"]


def folders(t):
    root=ROOT/t["code_dir"]
    tags=("bj10","bj09","bj08","bj07","beijing")
    if t["wave"] in ("bj12","bj13"):
        tags=("bj11",)+tags
    if t["wave"]=="bj13":
        tags=("bj12",)+tags
    return [root] + [ROOT/"districts"/tag/t["id"] for tag in tags
                     if t["baseline"] and (ROOT/"districts"/tag/t["id"]).is_dir()]


def sources(t):
    return {str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()
            for d in folders(t) for f in sorted(d.glob("*.py"))}


def writable(t,token):
    need(claims.CLAIMS==CLAIMS,"Use BJ11 CLI")
    claims.verify(t["agent"],token)
    p=BASE/t["id"]
    need(all(x.resolve()==x for x in [p,*folders(t)]),"Unexpected link")
    need(not any((p/n).exists() for n in ("ready.md","blocked.md","working.md")),"Frozen or busy")
    need(not any(f.is_symlink() for f in folders(t)[0].glob("*.py")),"Linked source")


def authorized_ticket(job):
    need(os.environ.get("BJ11_JOB")==job,"Use BJ11 build")
    t=tickets()[job]
    writable(t,os.environ.get("BJ11_TOKEN"))
    return t


def check(t):
    job,code=t["id"],t["code"]
    p=BASE/job
    need(read(p/"assignment.json")==t and read(p/"views.json")==expected_views(t),"Ticket or camera mismatch")
    shops,blocked=prev.old.prev.old.review.check_shops(read(p/"shop_checks.json"))
    issues=prev.old.prev.old.checks.check(p)["issues"]
    cover=prev.old.audit(p)
    road,masks=prev.old.surfaces(p/"core")
    probes=prev.old.probe(t,road,masks)
    data=dict(shops=shops,blocked=blocked,issues=issues,cover=cover,probes=probes)
    q.save(p/"surface.json",data)
    data["profile"]=prev.prev.profile(t,road)
    need(not issues and not blocked and cover["covered_m2"]<=1,"Inspect surface.json and shop_checks.json")
    need(not any(r["miss"] for r in probes.values()),"Road gap: inspect surface.json")
    if t["baseline"]:
        ref=before(t)
        need(shops>=read(ref/"shop_checks.json")["total"],"Lost storefronts")
        need(cover["road_m2"]>=.9*prev.old.audit(ref)["road_m2"],"Lost asphalt")
        need(prev.GEOM(p)!=prev.GEOM(ref),"No change to geometry or materials")
    if code in ("H02","F01") or code in TRAFFIC:
        if code in TRAFFIC:
            import beijing_bj11_traffic as audit
            target="traffic"
        else:
            import beijing_bj10_clearance as audit
            target="clearance"
        outcome=audit.check(job,p)
        q.save(p/(target+".json"),outcome)
        need(not outcome["issues"],"Inspect "+target+".json: "+str(outcome["issues"])[:360])
        data[target]=outcome
    return data


def build(t,token):
    import beijing_pack as pack
    writable(t,token)
    job=t["id"]
    dirs=folders(t)
    need(any(dirs[0].glob("*.py")) and not (dirs[0]/"build.py").exists(),"Edit this batch's modules only, no build.py")
    p=BASE/job
    p.mkdir(parents=True,exist_ok=True)
    snapshot=sources(t)
    os.environ.update(BJ11_JOB=job,BJ11_TOKEN=token)
    sys.path[:0]=[str(d) for d in dirs]
    sys.argv=[str(dirs[-1]/"build.py"),"--local-review","--review-set",t["wave"]]
    if t["new_cell"]:
        entry=dirs[0]/"model.py"
        need(entry.is_file(),"Edit model.py in this batch first")
        mod=runpy.run_path(str(entry))
        parts={k:mod["build_"+k] for k in ("road","blocks","greenery","traffic")}
        pack.assemble(job,parts,t["diagnostics"],origin=(0.,0.,0.),context=mod["build_context"],match_reference_frame=True)
    else:
        runpy.run_path(sys.argv[0],run_name="__main__")
    need(sources(t)==snapshot,"Source changed during build")
    record=check(t)
    record.update(files=snapshot,geometry=prev.GEOM(p))
    q.save(p/"check.json",record)
    print(job,"组装通过，请核对检查结果并写 review.md")


def verify(t):
    p=BASE/t["id"]
    record=read(p/"check.json")
    need(record["files"]==sources(t) and record["geometry"]==prev.GEOM(p),"Rebuild before release")
    need(read(p/"assignment.json")==t and read(p/"views.json")==expected_views(t),"Ticket or views changed")
    for key in ("clearance","traffic","lines"):
        if key in record:
            need(not record[key]["issues"] and record[key]==read(p/(key+".json")),"Recheck "+key)
    need((p/"review.md").read_text("utf-8-sig").strip(),"Write review.md")


def release(t,token):
    writable(t,token)
    p=BASE/t["id"]
    verify(t)
    check(t)
    tmp=p/"release.tmp"
    with tmp.open("x",encoding="utf8") as out:
        out.write((p/"review.md").read_text("utf-8-sig"))
    tmp.rename(p/"ready.md")
    print("已冻结",t["id"],"继续下一段")


def pending(work,role):
    fresh,parked=[],[]
    for job,t in work.items():
        p=BASE/job
        if t["agent"]!=role or any((p/f).is_file() for f in ("ready.md","blocked.md")):
            continue
        (parked if (p/"deferred.md").exists() else fresh).append(job)
    return fresh+parked


def predecessor_done():
    return (prev.CLAIMS/"role-5.done.json").is_file()


def capture_complete(folder):
    prev.photos.check(folder)
    need((folder/"report.md").read_text("utf-8-sig").strip(),"Missing report "+folder.name)


def capture_init(batch,token):
    claims.verify(5,token)
    need(predecessor_done(),"请先在原采集窗口完成 BJ10 的 finish 5")
    folder=BATCHES[batch]
    need(folder.resolve()==folder,"Unexpected link")
    index=list(BATCHES).index(batch)
    capture_complete(list(BATCHES.values())[index-1] if index else prev.BATCH)
    if not folder.exists():
        data=prev.photos.TEMPLATES[batch].read_bytes()
        folder.mkdir()
        with (folder/"manifest.csv").open("xb") as out:
            out.write(data)
    need((folder/"manifest.csv").resolve()==folder/"manifest.csv","Unexpected link")
    print(prev.photos.check(folder,partial=True))


def finish(work,role,token):
    claims.verify(role,token)
    if role==5:
        for folder in BATCHES.values():
            capture_complete(folder)
    elif role==1:
        need(all(claims.state(i)=="done" for i in (2,3,4)),"等待建模交接")
        need((OUT/"acceptance.md").read_text("utf-8-sig").strip(),"未完成目视验收")
    else:
        need(not pending(work,role),"未处理 "+str(pending(work,role)))
        need((BASE/f"agent{role}-report.md").read_text("utf-8-sig").strip(),"Missing role report")
    for job,t in work.items():
        if role not in (1,t["agent"]):
            continue
        p=BASE/job
        blocked=p/"blocked.md"
        need((p/"ready.md").exists()!=blocked.exists(),"Missing or ambiguous handoff "+job)
        if blocked.exists():
            need(blocked.read_text("utf-8-sig").strip(),"Empty reason")
            continue
        verify(t)
        files=q.files(p)
        if role==1:
            dest=FINAL/job
            need(read(dest/"receipt.json")["release"]==q.digest(p,files)==q.digest(dest,q.files(dest)),"Stale render")
    claims.finish(role,token)


def prepare(work):
    import beijing_bj11_pages as pages
    OUT.mkdir(exist_ok=True,parents=True)
    for job,t in work.items():
        target=OUT/job/"assignment.json"
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            q.save(target,t)
        need(read(target)==t,"Inconsistent existing assignment "+job)
        if t["baseline"]:
            p=before(t)
            need(read(p/"receipt.json")["release"]==q.digest(p,q.files(p)),"Changed baseline "+job)
    pages.prompts()
    if not (OUT/"progress.json").exists():
        pages.dashboard(work,dict(pid=None,status="等待派工",updated="未启动",jobs={},groups={},errors=[]))
    print(len(work),"项",sum(map(lambda t:len(expected_views(t)),work.values())),"个视角")


def references(t):
    # Display the validated historical pairs and the completed pairs from active batches.
    for ref in t["reference_views"]:
        print(ref["id"],ROOT/ref["file"])
    for name in reversed(list(prev.photos.TEMPLATES)):
        f=prev.BATCH.parent/name/"manifest.csv"
        if not f.exists():
            continue
        try:
            jobs={r["job"] for r in prev.photos.table(f) if r["status"]=="ok"}
        except (ValueError,OSError):
            print(name,"清单更新中")
            continue
        if jobs.intersection(t["ref_jobs"]):
            images=prev.old.prev.old.supplement((name,))
            for job in t["ref_jobs"]:
                for path,label in images[job]:
                    print(label,path)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    commands=ap.add_subparsers(dest="action",required=True)
    for name in ("status","prepare","claim","finish","next","build","release","refs","capture-init","watch"):
        p=commands.add_parser(name)
        if name in ("claim","finish","next"):
            p.add_argument("role",type=int,choices=(2,3,4) if name=="next" else range(1,6))
        if name in ("build","release","refs"):
            p.add_argument("job")
        if name=="capture-init":
            p.add_argument("batch",choices=list(BATCHES))
        if name in ("build","release","finish","capture-init","watch"):
            p.add_argument("token")
        if name=="watch":
            p.add_argument("--minutes",type=int,default=1440)
    a=ap.parse_args()
    claims.CLAIMS=CLAIMS
    work=tickets()
    if a.action=="prepare":
        prepare(work)
    elif a.action=="status":
        for role,name in prev.ROLES.items():
            if role==5 and WAVE in ("bj12","bj13"):
                print("BJ11 5 街景沿用原单，查 beijing_bj11.py status")
                continue
            print(WAVE.upper(),role,name,claims.state(role),*(pending(work,role) if role in (2,3,4) else []))
    elif a.action=="next":
        for j in pending(work,a.role):
            print(j,"回补" if (BASE/j/"deferred.md").exists() else "待交",OUT/j/"assignment.json")
    elif a.action=="claim":
        if a.role==5:
            need(predecessor_done(),"先完成 BJ10 采集和 finish 5")
        print(claims.claim(a.role))
    elif a.action=="refs":
        references(work[a.job])
    elif a.action=="capture-init":
        capture_init(a.batch,a.token)
    elif a.action=="finish":
        finish(work,a.role,a.token)
        if (OUT/"progress.json").is_file():
            import beijing_bj11_pages as pages
            try:
                pages.dashboard(work,read(OUT/"progress.json"))
            except (ValueError,OSError) as e:
                print("已交接，进度页暂未刷新",e)
    elif a.action=="watch":
        claims.verify(1,a.token)
        from beijing_bj11_watch import watch
        watch(work,a.minutes)
    else:
        (build if a.action=="build" else release)(work[a.job],a.token)


if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,OSError) as e:
        sys.exit("BJ11: "+str(e).replace("BJ06 Agent","Agent"))
