"""Local BJ09 dispatch. Never edit BJ08, create a second rendering queue, or publish captures."""
import argparse
import hashlib
from html import escape
import math
import os
import re
import runpy
import sys

import shapely as sh

import beijing_bj08 as old
import beijing_bj08_join as joined
import beijing_bd003 as photos

ROOT, q, claims, need, read = old.ROOT, old.q, old.claims, old.need, old.read
OUT, BASE, FINAL = q.OUT/"BJ09", q.OUT/"versions/bj09", q.OUT/"versions/bj09-final"
CLAIMS = q.OUT/"bj09-claims"
BATCH = old.prev.old.PRIVATE/"BD_006"
ROLES = {1:"协调与验收", 2:"海淀", 3:"朝阳", 4:"丰台", 5:"街景"}
ORDER = "H02 F03 C14 H06 F06 C13 H04 F01 C09 H01 F04".split()
SURVEY = BASE/"chaoyang-joy"
GEOM = old.prev.geometry


def tickets():
    prior = {t["code"]:t for t in old.tickets().values()}
    need(set(ORDER)==set(prior), "BJ08 assignment drift")
    work = {}
    for code in ORDER:
        t = prior[code].copy()
        job=t["id"]
        extra=[]
        for sections in joined.EXTRA.values():
            for key,x,y,bearing in sections:
                if key.split("-")[0] != code:
                    continue
                a=math.radians(bearing)
                extra.append(dict(id="Audit_"+key.replace("-","_"),eye=[x,y,2.5],
                    target=[x+50*math.sin(a),y+50*math.cos(a),.75],hfov=82))
        t.update(wave="bj09",code_dir="districts/bj09/"+job, instructions="docs/parallel/BJ09.md",
                 goal="按 BJ09 工单返修 "+code, diagnostics=t["diagnostics"]+extra, audit_views=extra)
        work[job]=t
    return work


def folders(t):
    return [ROOT/t["code_dir"], ROOT/"districts/bj08"/t["id"], *old.folders(t)[1:]]


def sources(t):
    return {str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()
            for d in folders(t) for f in sorted(d.glob("*.py"))}


def writable(t,token):
    need(claims.CLAIMS==CLAIMS,"Use BJ09 CLI")
    claims.verify(t["agent"],token)
    p = BASE/t["id"]
    need(all(x.resolve()==x for x in [p,*folders(t)]),"Unexpected link")
    need(not any((p/n).exists() for n in ("ready.md","blocked.md","working.md")),"Frozen or busy")
    need(not any(f.is_symlink() for f in folders(t)[0].glob("*.py")), "Linked source")


def authorized_ticket(job):
    need(os.environ.get("BJ09_JOB")==job,"Use BJ09 build")
    t=tickets()[job]
    writable(t,os.environ.get("BJ09_TOKEN"))
    return t


def profile(t,road):
    if t["code"] not in ("H01","H02"):
        return []
    y = 14000 + (.1 if t["code"]=="H02" else -.1)
    cut = road.intersection(sh.LineString([(-13085,y),(-13010,y)]))
    pieces = sorted((float(a.bounds[0]),float(a.bounds[2])) for a in sh.get_parts(cut) if a.length>.01)
    expected = [[-13064.487,-13049.571],[-13041.195,-13026.372]]
    need(len(pieces)==2 and all(abs(x-y)<=.20 for item,goal in zip(pieces,expected) for x,y in zip(item,goal)),
         "Unexpected Info Rd edges at Y="+str(y)+" "+str(pieces))
    return pieces


def check(t):
    p=BASE/t["id"]
    before=old.FINAL/t["id"]
    need(read(p/"assignment.json")==t, "Assignment mismatch")
    need(read(p/"views.json")==read(before/"views.json")+t["audit_views"], "Camera mismatch")
    shops,blocked=old.prev.old.review.check_shops(read(p/"shop_checks.json"))
    issues=old.prev.old.checks.check(p)["issues"]
    cover=old.audit(p)
    road,masks=old.surfaces(p/"core")
    probes=old.probe(t,road,masks)
    data=dict(shops=shops,blocked=blocked,issues=issues,cover=cover,probes=probes)
    q.save(p/"surface.json",data)
    data["profile"]=profile(t,road)
    need(not issues and not blocked and shops>=read(before/"shop_checks.json")["total"],"View or shop regression")
    need(cover["covered_m2"]<=1 and cover["road_m2"]>=.9*old.audit(before)["road_m2"],"Raised apron or lost road")
    need(not any(r["miss"] for r in probes.values()),"Road gap, inspect surface.json")
    need(GEOM(p)!=GEOM(before),"Unchanged BJ08 model")
    return data


def build(t,token):
    import beijing_pack as pack
    writable(t,token)
    job=t["id"]
    dirs=folders(t)
    need(any(dirs[0].glob("*.py")) and not (dirs[0]/"build.py").exists(),"Edit BJ09 modules only, no build.py")
    p=BASE/job
    p.mkdir(parents=True,exist_ok=True)
    before=sources(t)
    os.environ.update(BJ09_JOB=job,BJ09_TOKEN=token)
    sys.path[:0]=[str(d) for d in dirs]
    sys.argv=[str(dirs[-1]/"build.py"),"--local-review","--review-set","bj09"]
    if t["new_cell"]:
        entry=next(d/"model.py" for d in dirs if (d/"model.py").is_file())
        mod=runpy.run_path(str(entry))
        parts={k:mod["build_"+k] for k in ("road","blocks","greenery","traffic")}
        pack.assemble(job,parts,t["diagnostics"],origin=(0.,0.,0.),context=mod["build_context"],match_reference_frame=True)
    else:
        runpy.run_path(sys.argv[0],run_name="__main__")
    need(before==sources(t),"Edited during build")
    data=check(t)
    data.update(files=before,geometry=GEOM(p))
    q.save(p/"check.json",data)
    print(job, "assembled")


def verify(t):
    p=BASE/t["id"]
    data=read(p/"check.json")
    need(data["files"]==sources(t) and data["geometry"]==GEOM(p),"Rebuild before release")
    need(read(p/"assignment.json")==t,"Assignment changed")
    if t["code"]=="H04":
        old.check_walk(t,read(p/"walk.json"))


def release(t,token):
    writable(t,token)
    p=BASE/t["id"]
    verify(t)
    check(t)
    note=(p/"review.md").read_text("utf-8-sig").strip()
    need(note,"Write review.md")
    tmp=p/"release.tmp"
    with tmp.open("x",encoding="utf8") as f:
        f.write(note+"\n")
    tmp.rename(p/"ready.md")
    print(t["id"],"ready")


def phase(t):
    p = FINAL/t["id"]/"receipt.json"
    if p.exists():
        return "检查异常" if read(p)["issues"] else "出图待复核"
    for name,status in [("blocked.md","阻塞"),("ready.md","待出图"),("check.json","已组装")]:
        if (BASE/t["id"]/name).exists():
            return status
    return "待交"


def references():
    return old.prev.old.supplement(("BD_006","BD_005","BD_004","BD_003"))


def ref_jobs(t):
    return list(dict.fromkeys(old.reference_jobs(t)+{"H02":["shangdi-hub"],"F01":["nanyuan-north"]}.get(t["code"],[])))


def gallery(work):
    OUT.mkdir(parents=True,exist_ok=True)
    page=[old.prev.old.STYLE.replace("BJ06","BJ09"),'<h1>BJ09　同视角复核</h1><nav><a href="prompts.html">五个窗口</a>　<a href="../../beijing_city/bj08/index.html">BJ08 联合验收</a></nav>',
          '<p>Audit 镜头为近似视角。街景仅本机目视核对。底图 © OpenStreetMap contributors · ODbL</p>']
    extra=references()
    for job,t in work.items():
        (OUT/job).mkdir(exist_ok=True)
        q.save(OUT/job/"assignment.json",t)
        page.append(f'<article id="{job}"><h2>{t["code"]} · {job} · {phase(t)}</h2><a href="{job}/assignment.json">工单</a>')
        for cam in read(old.FINAL/job/"views.json")+t["audit_views"]:
            key=cam["id"]
            src=old.FINAL/job/(key+".png")
            if key.startswith("Audit_"):
                src=next(joined.DEST.glob("*/"+key[6:].replace("_","-")+".png"))
            page.append("<section>"+old.prev.image(src,"BJ08 · "+key))
            if (FINAL/job/"receipt.json").exists():
                page.append(old.prev.image(FINAL/job/(key+".png"),"BJ09 · "+key))
            page.append("</section>")
        page.append("<section>"+"".join(old.prev.image(p,escape(label)) for k in ref_jobs(t)
                                        for p,label in extra[k])+"</section></article>")
    (OUT/"index.html").write_text("".join(page)+"</html>","utf8")

def prompts():
    raw=(ROOT/"docs/parallel/BJ09-prompts.md").read_text("utf-8-sig")
    cards=re.findall(r"## Agent ([1-5]) · ([^\n]+)\n\n```text\n(.*?)\n```",raw,re.S)
    need([n for n,_,_ in cards]==list("12345"),"Five prompts required")
    OUT.mkdir(parents=True,exist_ok=True)
    page=[old.prev.old.STYLE.replace("BJ06","BJ09"),"""<style>textarea{width:100%;height:185px;font:15px/1.6 'Microsoft YaHei'}
    button{float:right;padding:10px 24px;color:white;background:#00666a;border:0;cursor:pointer}</style>
    <h1>BJ09　北京街区返修与街景采集</h1><nav><a href="index.html">复核图</a>　<a href="../../../docs/parallel/BJ09.md">任务方案</a></nav>
    先给协调窗口发 1，再把 2 至 5 各发给对应的原窗口。无需等其他窗口完成。"""]
    for n,title,body in cards:
        need("claim "+n in body,"Wrong claim")
        page.append(f'<article id="agent{n}"><button onclick="copyText(this)">复制提示词</button>'
                    f'<h2>Agent {n} · {escape(title)}</h2><textarea readonly>{escape(body)}</textarea></article>')
    page.append("""<script>async function copyText(b){const t=b.parentElement.querySelector('textarea');t.select();
    try{await navigator.clipboard.writeText(t.value);b.textContent='已复制'}catch(e){
    b.textContent=document.execCommand('copy')?'已复制':'按 Ctrl+C 复制'}}</script></html>""")
    (OUT/"prompts.html").write_text("".join(page),"utf8")


def finish(work,role,token):
    claims.verify(role,token)
    if role==1:
        need(all(claims.state(r)=="done" for r in (2,3,4)),"Modelers still active")
        need((OUT/"acceptance.md").read_text("utf-8-sig").strip(),"Missing review")
        for t in work.values():
            p=BASE/t["id"]
            if (p/"ready.md").exists():
                need(read(FINAL/t["id"]/"receipt.json")["release"]==q.digest(p,q.files(p)),"Stale render")
    elif role==5:
        photos.check(BATCH)
        need((BATCH/"report.md").read_text("utf-8-sig").strip(),"Missing capture report")
    else:
        for job,t in work.items():
            if t["agent"]!=role:continue
            p=BASE/job
            need((p/"ready.md").exists() != (p/"blocked.md").exists(),"Missing or ambiguous handoff "+job)
            if (p/"ready.md").exists():
                q.files(p)
                verify(t)
            else:
                need((p/"blocked.md").read_text("utf-8-sig").strip(),"Empty blocker")
        if role==3:
            need((SURVEY/"survey.md").read_text("utf-8-sig").strip(),"C10 survey missing")
    claims.finish(role,token)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    for cmd in ("status","prepare","claim","finish","build","release","queue","refs","capture-init"):
        p=sub.add_parser(cmd)
        if cmd in ("claim","finish"):p.add_argument("role",type=int,choices=list(ROLES))
        if cmd in ("build","release","refs"):p.add_argument("job")
        if cmd in ("build","release","finish","queue","capture-init"):p.add_argument("token")
        if cmd=="queue":p.add_argument("--minutes",type=int,default=0)
    a=ap.parse_args()
    work=tickets()
    claims.CLAIMS=CLAIMS
    if a.action=="status":
        for role,title in ROLES.items():
            print("BJ09",role,title,claims.state(role),*(t["code"]+"="+phase(t) for t in work.values() if t["agent"]==role))
    elif a.action=="prepare":
        prompts()
        gallery(work)
    elif a.action=="claim":
        print(claims.claim(a.role))
    elif a.action=="finish":
        finish(work,a.role,a.token)
    elif a.action=="refs":
        extras=references()
        for job in (["chaoyang-joy"] if a.job=="chaoyang-joy" else ref_jobs(work[a.job])):
            for path,label in extras[job]:
                print(label,path)
    elif a.action=="capture-init":
        claims.verify(5,a.token)
        need(BATCH.resolve()==BATCH,"Unexpected link")
        photos.check(BATCH.parent/"BD_005")
        if not BATCH.exists():
            BATCH.mkdir()
            with (BATCH/"manifest.csv").open("xb") as f:
                f.write(photos.TEMPLATES[BATCH.name].read_bytes())
        print(photos.check(BATCH,partial=True))
    elif a.action=="queue":
        claims.verify(1,a.token)
        need(0<=a.minutes<=480,"0..480 minutes")
        q.INPUT,q.FINAL="bj09","bj09-final"
        q.STATE,q.STOP=q.OUT/"queue-bj09.json",q.OUT/"BJ09.stop"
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
        sys.exit("BJ09: "+str(e).replace("BJ06 Agent","Agent"))
