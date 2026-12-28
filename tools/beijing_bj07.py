"""BJ07 local revision. Unchanged modules fall back to frozen BJ06 source."""
import argparse
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import runpy
import sys

import beijing_bj06 as old
import beijing_bj06_claim as claims
import beijing_queue as q
from beijing_road_cover import audit

ROOT = old.ROOT
BASE = q.OUT / "versions/bj07"
PREV = q.OUT / "versions/bj06-final"
FINAL = q.OUT / "versions/bj07-final"
OUT = q.OUT / "BJ07"
CLAIMS = q.OUT / "bj07-claims"
ORDER = ("H01 H02 F04 F03 C13 C12 H03 F02 C09 H04 F01 C11 H05 F05").split()
need = old.need
read = q.read


def tickets():
    data = {t["code"]: t for t in old.tickets().values() if not t.get("survey")}
    need(set(data) == set(ORDER), "BJ06 scope changed")
    return {t["id"]: dict(t, wave="bj07", code_dir="districts/bj07/"+t["id"],
                           instructions="docs/parallel/BJ07.md") for t in map(data.get, ORDER)}


def source(t):
    return ROOT/"districts/beijing"/t["id"]


def writable(t, token):
    need(claims.CLAIMS == CLAIMS, "Use the BJ07 command")
    claims.verify(t["agent"], token)
    dest = BASE/t["id"]
    need(dest.resolve() == dest and not any((dest/f).exists() for f in
         ("ready.md", "blocked.md", "working.md")), "Already released, blocked or busy")
    overlay = ROOT/t["code_dir"]
    need(overlay.resolve() == overlay and source(t).resolve() == source(t), "Linked source")


def authorized_ticket(job):
    need(os.environ.get("BJ07_JOB") == job, "Use beijing_bj07.py build")
    t = tickets()[job]
    writable(t, os.environ.get("BJ07_TOKEN"))
    return t


def fingerprint(t):
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in (source(t), ROOT/t["code_dir"]) for p in sorted(folder.glob("*.py"))}


def check(t):
    job = t["id"]
    p, baseline = BASE/job, PREV/job
    need(read(p/"assignment.json") == t, "Wrong ticket")
    need(read(p/"views.json") == read(baseline/"views.json"), "Camera regression")
    report = old.checks.check(p)
    total, blocked = old.review.check_shops(read(p/"shop_checks.json"))
    data = audit(p)
    before = audit(baseline)
    print(job, "Apron overlap %", before["percent"], "->", data["percent"],
          "blocked", blocked, "/", total, report["issues"], flush=True)
    need(not report["issues"] and not blocked and total >= read(baseline/"shop_checks.json")["total"],
         "Check lane or shop regression")
    need(data["road_m2"] >= .90*before["road_m2"], "Check lost asphalt")
    need(data["percent"] <= min(5, before["percent"] + .1), "Cut raised lot slabs out of road corridors")
    if t["code"] in ("H01","H02","F03","F04","F01","F02"):
        from beijing_bj06_join.seams import audit as seams
        rows = seams(old.BASE, overrides={job:p})
        for row in rows:
            if job in row["pair"]:
                need(not row["apron_by_job"][job], "Raised slab still crosses "+row["port"])
                need(not row["miss"], "Missing asphalt at "+row["port"])
    return dict(before=before, after=data, shops=total, blocked=blocked)


def build(t, token):
    writable(t, token)
    job = t["id"]
    overlay = ROOT/t["code_dir"]
    need(any(overlay.glob("*.py")) and not (overlay/"build.py").exists(),
         "Edit local modules in districts/bj07/JOB, keep the original build.py")
    p = BASE/job
    p.mkdir(parents=True, exist_ok=True)
    before = fingerprint(t)
    os.environ.update(BJ07_JOB=job, BJ07_TOKEN=token)
    sys.path[:0] = [str(overlay), str(source(t))]
    script = source(t)/"build.py"
    sys.argv = [str(script), "--local-review", "--review-set", "bj07"]
    runpy.run_path(str(script), run_name="__main__")
    need(before == fingerprint(t), "Edited during build")
    record = check(t)
    ports = p/"ports.json"
    if not ports.exists() and (old.BASE/job/"ports.json").exists():
        q.save(ports, read(old.BASE/job/"ports.json"))
    record.update(files=before, geometry=geometry(p))
    need(record["geometry"] != geometry(PREV/job), "Unchanged geometry")
    q.save(p/"check.json", record)


def geometry(p):
    # Exclude the wave name so changing only the version cannot pass.
    digest = hashlib.sha256()
    paths = []
    for part in ("core","context"):
        data = read(p/part/"section.json")
        digest.update(json.dumps(data["materials"],sort_keys=True).encode())
        paths += [Path(part)/item["file"] for item in data["batches"]]
    digest.update(q.digest(p, paths).encode())
    return digest.hexdigest()


def release(t, token):
    writable(t, token)
    job = t["id"]
    p = BASE/job
    data = read(p/"check.json")
    need(data["files"] == fingerprint(t) and data["geometry"] == geometry(p), "Changed since build")
    check(t)
    if (old.BASE/job/"ports.json").is_file():
        need(read(p/"ports.json") == read(old.BASE/job/"ports.json"), "Keep BJ06 ports. Propose changes separately.")
    note = (p/"review.md").read_text("utf8").strip()
    need(note, "Write review.md first")
    tmp = p/"release.tmp"
    with tmp.open("x", encoding="utf8") as f:
        f.write(note+"\n")
    tmp.rename(p/"ready.md")
    print(job, "ready")


def phase(t):
    job = t["id"]
    if (FINAL/job/"receipt.json").exists():
        return "复查异常" if read(FINAL/job/"receipt.json")["issues"] else "出图待看"
    for name, label in (("blocked.md","阻塞"),("ready.md","待渲染"),("check.json","已组装")):
        if (BASE/job/name).exists():
            return label
    return "待交"


def image(path, title):
    uri = escape(path.as_uri())
    return f'<a href="{uri}"><img loading="lazy" alt="{title}" src="{uri}">{title}</a>'


def gallery(work):
    OUT.mkdir(parents=True, exist_ok=True)
    extra = old.supplement()
    page = [old.STYLE.replace("BJ06","BJ07"),
            '<style>section a{width:31%}section img{max-height:250px;object-fit:contain}</style>',
            '<h1>BJ07　同机位复核</h1><a href="prompts.html">复制三个任务</a> · <a href="../BJ06.html">BJ06 全部基线</a>',
            '<p>从左至右为原图、BJ06、BJ07。点击放大。补拍只列检查器认可的整对，仍需核实站位。仅供本机内部使用。</p>']
    count = 0
    for job,t in work.items():
        prior = PREV/job
        need(read(prior/"receipt.json")["release"] == q.digest(old.BASE/job, q.files(old.BASE/job)),
             "BJ06 snapshot mismatch "+job)
        ready = (FINAL/job/"receipt.json").exists()
        page.append(f'<article id="{job}"><h2>{t["code"]}　{escape(t["topic"])} · {phase(t)}</h2>')
        page.append(f'<p>{job} · <a href="../BJ06/{job}/index.html">工单和原图</a></p>')
        refs = {r["id"]: ROOT/r["file"] for r in t["reference_views"]}
        for cam in read(prior/"views.json"):
            name = cam["id"]+".png"
            ref = refs.get(cam.get("reference"))
            page.append("<section>"+(image(ref,cam["reference"]) if ref else "<a>模型检查机位</a>"))
            page.append(image(prior/name,"BJ06 · "+cam["id"]))
            if ready:
                count += 1
                page.append(image(FINAL/job/name,"BJ07 · "+cam["id"]))
            page.append("</section>")
        page.append("<section>"+"".join(image(f,escape(s)) for f,s in extra[job])+"</section></article>")
    (OUT/"index.html").write_text("".join(page)+"</html>", "utf8")
    print(count,"rendered views",flush=True)


def prompts(wave="BJ07", folder=OUT):
    md = (ROOT/f"docs/parallel/{wave}-prompts.md").read_text("utf8")
    cards = re.findall(r"## Agent ([234]) · ([^\n]+)\n\n```text\n(.*?)\n```", md, re.S)
    need([c[0] for c in cards]==list("234"),"Three prompts required")
    folder.mkdir(parents=True, exist_ok=True)
    page=[old.STYLE.replace("BJ06",wave),"""<style>textarea{width:100%;height:185px;font:15px/1.6 'Microsoft YaHei'}
    button{float:right;padding:8px 22px;color:white;background:#00666a;border:0;cursor:pointer}</style>
    <h1>"""+wave+"""　北京街段返修与延伸</h1><a href="index.html">同机位对照</a> · 各发给原窗口一次。Agent 5 继续原采集单。"""]
    for num,title,body in cards:
        need("claim "+num in body,"Wrong claim")
        page.append(f'<article id="agent{num}"><button onclick="copyText(this)">复制提示词</button>'
                    f'<h2>Agent {num} · {escape(title)}</h2><textarea readonly>{escape(body)}</textarea></article>')
    page.append("""<script>async function copyText(b){const t=b.parentElement.querySelector('textarea');t.select();
    try{await navigator.clipboard.writeText(t.value);b.textContent='已复制'}catch(e){
    b.textContent=document.execCommand('copy')?'已复制':'按 Ctrl+C 复制'}}</script></html>""")
    (folder/"prompts.html").write_text("".join(page),"utf8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    for cmd in ("status","prepare","refs","claim","finish","build","release","queue"):
        p=sub.add_parser(cmd)
        if cmd in ("claim","finish"):
            p.add_argument("role",type=int,choices=[2,3,4])
        if cmd in ("build","release","refs"):
            p.add_argument("job")
        if cmd in ("build","release","finish","queue"):
            p.add_argument("token")
        if cmd=="queue":
            p.add_argument("--minutes",type=int,default=0)
    a=ap.parse_args()
    work=tickets()
    if a.action=="refs":
        job=work[a.job]["id"]
        paths=old.supplement()[job]
        print(job, len(paths)//2, "complete pairs for visual review")
        for path,label in paths:
            print(label,path)
        return
    if a.action=="queue":
        claims.verify(1,a.token)  # existing BJ06 coordinator, no second GPU owner
        need(0 <= a.minutes <= 240, "0..240 minutes")
        q.INPUT,q.FINAL="bj07","bj07-final"
        q.STATE,q.STOP=q.OUT/"queue-bj07.json",q.OUT/"BJ07.stop"
        with q.one_process():
            q.process(a.minutes,True,tickets=list(work.values()),after_publish=lambda:gallery(work))
            gallery(work)
        return
    if a.action=="prepare":
        prompts()
        gallery(work)
        return
    # Only this standalone CPU command uses a new role directory, never Agent 5.
    if a.action=="claim":
        need(claims.state(a.role)=="done", "Finish BJ06 first")
    claims.CLAIMS=CLAIMS
    if a.action=="status":
        for role in (2,3,4):
            print("BJ07",role,claims.state(role),*(t["code"]+"="+phase(t) for t in work.values() if t["agent"]==role))
    elif a.action=="claim":
        print(claims.claim(a.role))
    elif a.action=="finish":
        claims.verify(a.role,a.token)
        for job,t in work.items():
            if t["agent"]!=a.role:
                continue
            p=BASE/job
            need((p/"ready.md").exists() != (p/"blocked.md").exists(),"Missing or ambiguous release "+job)
            if (p/"ready.md").exists():
                q.files(p)
                need(read(p/"check.json")["files"]==fingerprint(t),"Source changed "+job)
            else:
                need((p/"blocked.md").read_text("utf8").strip(),"Empty blocker")
        claims.finish(a.role,a.token)
    elif a.action=="build":
        build(work[a.job],a.token)
    else:
        release(work[a.job],a.token)


if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,OSError) as exc:
        sys.exit("BJ07: "+str(exc).replace("BJ06 Agent","Agent"))
