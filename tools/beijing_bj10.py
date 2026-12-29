"""BJ10 local work orders. Keep BJ09 immutable and isolate the C10 placement study."""
import argparse
import os
import re
import runpy
import sys
from html import escape

import beijing_bj09 as prev
import beijing_bd003 as photos

ROOT, q, claims, need, read = prev.ROOT, prev.q, prev.claims, prev.need, prev.read
OUT, BASE, FINAL = q.OUT/"BJ10", q.OUT/"versions/bj10", q.OUT/"versions/bj10-final"
CLAIMS, BATCH = q.OUT/"bj10-claims", prev.BATCH.parent/"BD_007"
ROLES, old, GEOM = prev.ROLES, prev.old, prev.GEOM
ORDER = "H02 F01 C13 H06 F03 C14 H04 F06 C10 F04".split()
PILOT = "joy-pilot"


def tickets():
    prior = {t["code"]:t for t in prev.tickets().values()}
    # Separate trial grid. Never register an inferred E11 position as a survey camera.
    for group in [prior.values(), old.prev.old.tickets().values(), *q.load_routes().values()]:
        need(not any(t["cell"] == [4,1] or t["id"] == PILOT for t in group), "Occupied pilot cell")
    work = {}
    for code in ORDER:
        if code == "C10":
            cams = [old.camera(k, xyz) for k, xyz in [
                ("Main", (4660,1260,48)), ("Offset", (4668,1261,48)),
                ("Audit_QN", (4683,1415,116)), ("Audit_DM", (4951,1287,304))]]
            for cam in cams:
                cam["target"][2] = 8.0
            t = dict(id=PILOT, cell=[4,1], code=code, agent=3, machine="C", seq=10,
                     topic="朝阳大悦城 · 独立试摆", local_out="outputs/beijing_jobs/"+PILOT,
                     branch="main", bounds_xy_m=[4000,1000,5000,2000], read_margin_m=80,
                     reference_views=[], refs=[], wide_stations_in_order=0, new_cell=True,
                     ref_jobs=["chaoyang-joy"], seams=[], paths=[], diagnostics=cams,
                     audit_views=cams[2:], provisional=True)
        else:
            t = prior[code].copy()
            if code == "C14":
                # From existing ground-level approaches, not from the unmeasured bridge deck.
                extra = [old.camera("Audit_C14_Grade", (3214,-4680,359))]
                t.update(diagnostics=t["diagnostics"]+extra, audit_views=t["audit_views"]+extra)
        job = t["id"]
        t.update(wave="bj10", code_dir="districts/bj10/"+job, instructions="docs/parallel/BJ10.md",
                 goal="按 BJ10 专项验收 "+code)
        work[job] = t
    return work


def folders(t):
    here = ROOT/t["code_dir"]
    if t["id"] == PILOT:
        return [here]
    return [here, ROOT/"districts/bj09"/t["id"], *prev.folders(t)[1:]]


def sources(t):
    import hashlib
    return {str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()
            for d in folders(t) for f in sorted(d.glob("*.py"))}


def writable(t, token):
    need(claims.CLAIMS == CLAIMS, "Use BJ10 CLI")
    claims.verify(t["agent"], token)
    p = BASE/t["id"]
    need(all(x.resolve()==x for x in [p,*folders(t)]), "Unexpected link")
    need(not any((p/n).exists() for n in ("ready.md","blocked.md","working.md")), "Frozen or busy")
    need(not any(f.is_symlink() for f in folders(t)[0].glob("*.py")), "Linked source")


def authorized_ticket(job):
    need(os.environ.get("BJ10_JOB")==job, "Use BJ10 build")
    t = tickets()[job]
    writable(t, os.environ.get("BJ10_TOKEN"))
    return t


def expected_views(t):
    if t["new_cell"]:
        return t["diagnostics"]
    return read(prev.FINAL/t["id"]/"views.json")


def check(t):
    job = t["id"]
    p, before = BASE/job, prev.FINAL/job
    need(read(p/"assignment.json")==t, "Assignment mismatch")
    need(read(p/"views.json")==expected_views(t), "Camera mismatch")
    shops, blocked = old.prev.old.review.check_shops(read(p/"shop_checks.json"))
    issues = old.prev.old.checks.check(p)["issues"]
    cover = old.audit(p)
    road, masks = old.surfaces(p/"core")
    probes = old.probe(t, road, masks)
    data = dict(shops=shops, blocked=blocked, issues=issues, cover=cover, probes=probes)
    q.save(p/"surface.json", data)
    data["profile"] = prev.profile(t,road)
    need(not issues and not blocked and cover["covered_m2"]<=1, "Inspect surface.json and shop_checks.json")
    need(not any(r["miss"] for r in probes.values()), "Road gap, inspect surface.json")
    if job != PILOT:
        need(shops>=read(before/"shop_checks.json")["total"], "Lost storefronts")
        need(cover["road_m2"]>=.9*old.audit(before)["road_m2"], "Lost ground-level asphalt")
        need(GEOM(p)!=GEOM(before), "Unchanged BJ09 model")
    if t["code"] in ("H02","F01"):
        import beijing_bj10_clearance
        result = beijing_bj10_clearance.check(job,p)
        q.save(p/"clearance.json", result)
        need(not result["issues"], "Inspect clearance.json: "+str(result["issues"])[:500])
        data["clearance"] = result
    return data


def build(t, token):
    import beijing_pack as pack
    writable(t, token)
    job, dirs = t["id"], folders(t)
    need(any(dirs[0].glob("*.py")) and not (dirs[0]/"build.py").exists(), "Edit BJ10 modules only, no build.py")
    p = BASE/job
    p.mkdir(parents=True,exist_ok=True)
    before = sources(t)
    os.environ.update(BJ10_JOB=job, BJ10_TOKEN=token)
    sys.path[:0] = [str(d) for d in dirs]
    sys.argv = [str(dirs[-1]/"build.py"),"--local-review","--review-set","bj10"]
    if t["new_cell"]:
        entry = next(d/"model.py" for d in dirs if (d/"model.py").is_file())
        mod = runpy.run_path(str(entry))
        parts = {k:mod["build_"+k] for k in ("road","blocks","greenery","traffic")}
        pack.assemble(job,parts,t["diagnostics"],origin=(0.,0.,0.),context=mod["build_context"],match_reference_frame=True)
    else:
        runpy.run_path(sys.argv[0],run_name="__main__")
    need(before==sources(t), "Edited during build")
    data = check(t)
    data.update(files=before, geometry=GEOM(p))
    q.save(p/"check.json",data)
    print(job, "assembled")


def verify(t):
    p = BASE/t["id"]
    data = read(p/"check.json")
    need(data["files"]==sources(t) and data["geometry"]==GEOM(p), "Rebuild before release")
    need(read(p/"assignment.json")==t and read(p/"views.json")==expected_views(t), "Ticket or views changed")
    if t["code"]=="H04":
        old.check_walk(t,read(p/"walk.json"))
    if t["id"]==PILOT:
        need((p/"survey.md").read_text("utf-8-sig").strip(), "Missing C10 placement study")


def release(t, token):
    writable(t,token)
    p = BASE/t["id"]
    verify(t)
    check(t)
    note = (p/"review.md").read_text("utf-8-sig").strip()
    need(note, "Write review.md")
    tmp = p/"release.tmp"
    with tmp.open("x", encoding="utf8") as f:
        f.write(note+"\n")
    tmp.rename(p/"ready.md")
    print(t["id"],"ready")


def phase(t):
    job = t["id"]
    receipt = FINAL/job/"receipt.json"
    if receipt.exists():
        if (OUT/"acceptance.md").is_file() and claims.state(1)=="done":
            return "见验收单"
        return "检查异常" if read(receipt)["issues"] else "出图待复核"
    for name,status in [("blocked.md","阻塞"),("ready.md","待出图"),("check.json","已组装")]:
        if (BASE/job/name).exists():
            return status
    return "待交"


def refs():
    return old.prev.old.supplement(("BD_007","BD_006","BD_005","BD_004","BD_003"))


def gallery(work):
    OUT.mkdir(parents=True,exist_ok=True)
    extra = refs()
    page = [old.prev.old.STYLE.replace("BJ06","BJ10"),
            '<h1>BJ10 · 机位与证据</h1><nav><a href="prompts.html">派工</a>'
            '<a href="../../beijing_city/bj09/verification/index.html">BJ09 联合验收</a></nav>'
            '<p>左侧沿用 BJ09，右侧在 BJ10 出图后显示。大悦城仅为独立试摆。'
            'Audit 属诊断视角。街景仅限本机核对。底图 © OpenStreetMap contributors · ODbL</p>']
    image = old.prev.image
    for job,t in work.items():
        folder = OUT/job
        folder.mkdir(exist_ok=True)
        ticket = folder/"assignment.json"
        if not ticket.exists():
            q.save(ticket,t)
        need(read(ticket)==t,"Unexpected existing assignment "+job)
        page.append(f'<article id="{job}"><h2>{t["code"]} · {job} · {phase(t)}</h2>'
                    f'<a href="{job}/assignment.json">工单</a>')
        for cam in expected_views(t):
            key = cam["id"]
            page.append("<section>")
            for dest, tag in ((prev.FINAL,"BJ09"),(FINAL,"BJ10")):
                path = dest/job/(key+".png")
                if path.is_file():
                    page.append(image(path,tag+" · "+key))
            page.append("</section>")
        page.append("<section>"+"".join(image(p,escape(label)) for k in prev.ref_jobs(t)
                                        for p,label in extra[k])+"</section></article>")
    (OUT/"index.html").write_text("".join(page)+"</html>","utf8")


def prompts():
    raw = (ROOT/"docs/parallel/BJ10-prompts.md").read_text("utf-8-sig")
    cards = re.findall(r"## Agent ([1-5]) · ([^\n]+)\n\n```text\n(.*?)\n```",raw,re.S)
    need([n for n,_,_ in cards]==list("12345"),"Five prompts required")
    OUT.mkdir(parents=True,exist_ok=True)
    page = [old.prev.old.STYLE.replace("BJ06","BJ10"),"""<style>
    textarea{box-sizing:border-box;width:100%;height:240px;border:1px solid #cad7db;color:#243944;padding:14px;font:15px/1.65 "Microsoft YaHei";background:#f7f9f9}
    button{padding:10px 18px;color:#fff;background:#05605f;border-radius:5px;border:none;font-size:15px;cursor:pointer;float:right}
    article{scroll-margin-top:1em;border:1px solid #e4ebea}h2{font-size:21px}summary{cursor:pointer}
    </style><h1>BJ10 · 北京街区并行任务</h1>
    <nav><a href="index.html">工单和街景</a><a href="../../../docs/parallel/BJ10.md">执行方案</a>
    <a href="../../beijing_city/bj09/verification/index.html">上轮验收</a></nav>
    <p>将 2、3、4、5 分别复制到原窗口，可同时开工。1 留给当前协调会话。每人只领一次，按编号核对。</p>"""]
    for n,title,body in sorted(cards,key=lambda c:c[0]=="1"):
        need("claim "+n in body,"Wrong claim")
        (OUT/f"Agent{n}.txt").write_text(body+"\n",encoding="utf-8-sig")
        page.append(f'<article id="agent{n}"><button onclick="copyText(this)">复制 Agent {n}</button>'
                    f'<h2>Agent {n} · {escape(title)}</h2><textarea readonly aria-label="Agent {n}">{escape(body)}</textarea></article>')
    page.append("""<script>async function copyText(b){const t=b.parentElement.querySelector('textarea');t.focus();t.select();
    try{await navigator.clipboard.writeText(t.value);b.textContent='已复制'}catch(e){
    b.textContent=document.execCommand('copy')?'已复制':'按 Ctrl+C 复制'}}</script></html>""")
    (OUT/"prompts.html").write_text("".join(page),"utf8")


def finish(work,role,token):
    claims.verify(role,token)
    if role==5:
        photos.check(BATCH)
        need((BATCH/"report.md").read_text("utf-8-sig").strip(),"Missing capture report")
    elif role==1:
        need(all(claims.state(r)=="done" for r in (2,3,4)), "Modelers still active")
        need((OUT/"acceptance.md").read_text("utf-8-sig").strip(),"Missing review")
    for job,t in work.items():
        if role not in (1,t["agent"]):
            continue
        p = BASE/job
        ready, blocked = p/"ready.md", p/"blocked.md"
        need(ready.is_file()!=blocked.is_file(),"Missing or ambiguous handoff "+job)
        if blocked.is_file():
            need(blocked.read_text("utf-8-sig").strip(),"Empty blocker")
            continue
        verify(t)
        files = q.files(p)
        if role==1:
            dst = FINAL/job
            need(read(dst/"receipt.json")["release"]==q.digest(p,files)==q.digest(dst,q.files(dst)),
                 "Stale render "+job)
    claims.finish(role,token)


def capture_init(token):
    claims.verify(5,token)
    need(BATCH.resolve()==BATCH,"Unexpected link")
    photos.check(prev.BATCH)
    if not BATCH.exists():
        template = photos.TEMPLATES[BATCH.name].read_bytes()
        BATCH.mkdir()
        with (BATCH/"manifest.csv").open("xb") as f:
            f.write(template)
    print(photos.check(BATCH,partial=True))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    for cmd in ("status","prepare","claim","finish","build","release","queue","refs","capture-init"):
        p=sub.add_parser(cmd)
        if cmd in ("claim","finish"):
            p.add_argument("role",type=int,choices=list(ROLES))
        if cmd in ("build","release","refs"):
            p.add_argument("job")
        if cmd in ("build","release","finish","queue","capture-init"):
            p.add_argument("token")
        if cmd=="queue":
            p.add_argument("--minutes",type=int,default=0)
    a=ap.parse_args()
    claims.CLAIMS=CLAIMS
    work=tickets()
    if a.action=="status":
        for role,title in ROLES.items():
            print("BJ10",role,title,claims.state(role),*(t["code"]+"="+phase(t) for t in work.values() if t["agent"]==role))
    elif a.action=="prepare":
        prompts()
        gallery(work)
    elif a.action=="claim":
        print(claims.claim(a.role))
    elif a.action=="finish":
        finish(work,a.role,a.token)
    elif a.action=="refs":
        extras=refs()
        for job in prev.ref_jobs(work[a.job]):
            for path,label in extras[job]:
                print(label,path)
    elif a.action=="capture-init":
        capture_init(a.token)
    elif a.action=="queue":
        claims.verify(1,a.token)
        need(0<=a.minutes<=480,"0..480 minutes")
        q.INPUT,q.FINAL="bj10","bj10-final"
        q.STATE,q.STOP=q.OUT/"queue-bj10.json",q.OUT/"BJ10.stop"
        with q.one_process():
            q.process(a.minutes,True,tickets=list(work.values()),after_publish=lambda:gallery(work))
            gallery(work)
    elif a.action=="build":
        build(work[a.job],a.token)
    else:
        release(work[a.job],a.token)


if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,OSError) as e:
        sys.exit("BJ10: "+str(e).replace("BJ06 Agent","Agent"))
