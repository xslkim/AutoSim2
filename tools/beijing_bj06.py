"""Local BJ06 assignment, isolated CPU builds and one optional coordinator renderer."""
import argparse
from collections import Counter
from html import escape
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import beijing_dispatch as d
import beijing_bj06_claim as claim
import beijing_first_review as review
import beijing_queue as q
import beijing_view_checks as checks
import beijing_bd003 as captures

ROOT=d.ROOT
CONFIG=ROOT/"configs/beijing_bj06.json"
BASE=q.OUT/"versions"/"bj06"
FINAL="bj06-final"
OUT=q.OUT/"BJ06"
PRIVATE=ROOT.parent/"AutoSim2-input/BJ03/_capture"
ROLES={1:"协调与联合验收",2:"海淀",3:"朝阳",4:"丰台",5:"街景采集"}
need=d.require


def tickets():
    cfg=d.read(d.CONFIG)
    _,refs,_=d.inventory(cfg,False)
    cfg.update(wave="bj06",jobs=[])
    prior=[t for group in q.load_routes().values() for t in group]
    codes=set()
    for row in d.read(CONFIG):
        r=row.copy()
        code=r["code"]
        need(code not in codes and code[0]=={2:"H",3:"C",4:"F"}[r["agent"]],"Duplicate code or unexpected role")
        codes.add(code)
        need(not any(t["id"]==r["id"] or t["cell"]==r["cell"] for t in prior),"Existing owner "+r["id"])
        need(len(set(r["refs"]))==len(r["refs"]),"Duplicate camera")
        r.update(focus=r["refs"][0],detail=r["refs"][1:],stage="backlog",
                 context_only=[],machine=code[0],seq=int(code[1:]))
        cfg["jobs"].append(r)
    d.jobs(cfg,refs)
    result={}
    for work in cfg["jobs"]:
        t=d.order(work,cfg,refs)
        t.update(wave="bj06",branch="main",instructions="docs/parallel/BJ06.md")
        result[t["id"]]=t
    return result


def validate_owner(t,token):
    need(not t.get("survey"),"仅核查定位，禁止组装 "+t["id"])
    claim.verify(t["agent"],token)
    folder=BASE/t["id"]
    need(not any((folder/f).exists() for f in ("ready.md","blocked.md","working.md")),
         "交付标记存在，禁止覆盖 "+t["id"])


def authorized_ticket(job):
    need(os.environ.get("BJ06_JOB")==job,"请使用 beijing_bj06.py build")
    t=tickets()[job]
    validate_owner(t,os.environ.get("BJ06_TOKEN"))
    return t


def build(t,token):
    validate_owner(t,token)
    job=t["id"]
    tool=ROOT/t["code_dir"]/"build.py"
    need(tool.is_file() and tool==tool.resolve(),"缺少独立建模入口 "+str(tool))
    env=dict(os.environ,BJ06_JOB=job,BJ06_TOKEN=token,PYTHONUTF8="1")
    subprocess.run([sys.executable,"-B",tool,"--local-review","--review-set","bj06"],cwd=ROOT,env=env,check=True)
    folder=BASE/job
    need(d.read(folder/"assignment.json")==t,"工单与源码不符")
    cameras=d.read(folder/"views.json")
    keys=[cam["id"] for cam in cameras]
    need(len(keys)==len(set(keys)) and {"Main","Offset"}<=set(keys),"要求独立 Main、Offset，所有机位名唯一")
    refs={r["id"]:r for r in t["reference_views"]}
    need({v["reference"] for v in cameras if v.get("reference")}==set(refs),"登记机位不全")
    for cam in cameras:
        review.check_camera(cam,refs.get(cam.get("reference")),cameras[0]["eye"][2])
    total,blocked=review.check_shops(d.read(folder/"shop_checks.json"))
    result=checks.check(folder)
    print("shop hits",blocked,"/",total,json.dumps(result,ensure_ascii=False))
    need(not blocked and not result["issues"],"请先解决技术异常，暂不交付")


def phase(t):
    job=t["id"]
    src=BASE/job
    dest=q.OUT/"versions"/FINAL/job
    if (src/"blocked.md").exists():
        return "阻塞"
    if t.get("survey"):
        return "定位待复核" if (src/"survey.md").exists() else "仅定位"
    if (dest/"receipt.json").exists():
        return "有异常" if d.read(dest/"receipt.json")["issues"] else "已出图待复核"
    if (src/"ready.md").exists():
        return "待渲染"
    if (src/"views.json").exists():
        return "已组装"
    return "未交付"


def supplement(batches=("BD_003","BD_004")):
    # Read completed pairs only. Don't modify or depend on legacy reference manifests.
    from collections import defaultdict
    groups=defaultdict(list)
    for batch in batches:
        folder=PRIVATE/batch
        if not (folder/"manifest.csv").is_file():
            continue
        try:
            summary=captures.check(folder,partial=True)
            rows=captures.table(folder/"manifest.csv")
        except (OSError,ValueError,KeyError) as exc:
            print(batch,"未导入，清单待核",exc)
            continue
        for r in rows:
            if r["status"]=="ok" and summary["pairs"][r["shot"][:-2]]=="待目视复核":
                groups[r["job"]].append((folder/r["file"],batch+" "+r["shot"]+" "+r["capture_date"]))
    return groups


STYLE = """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>北京 BJ06 · 分区任务</title><style>
body{font:16px/1.65 'Microsoft YaHei',sans-serif;background:#f2f6f6;color:#172f37;max-width:1240px;margin:auto;padding:2vw}
a{color:#00666a}article{background:white;border-radius:8px;padding:14px 20px;margin:12px 0}
h1,h2,h3,p{margin:8px 0}h3{font-size:17px}section{display:flex;flex-wrap:wrap;gap:12px}
img{display:block;width:100%;max-width:430px;height:auto}small{color:#576b73}nav{display:flex;gap:20px;flex-wrap:wrap}
</style>"""


def prompts():
    source=(ROOT/"docs/parallel/BJ06-prompts.md").read_text("utf8")
    cards=re.findall(r"## Agent ([1-5]) · ([^\n]+)\n\n```text\n(.*?)\n```",source,re.S)
    need([c[0] for c in cards]==list("12345"),"五个角色提示词不完整")
    page=[STYLE,"""<style>body{max-width:990px}textarea{display:block;width:100%;box-sizing:border-box;
        margin:10px 0;resize:vertical;min-height:150px;border:1px solid #bfcfd1;border-radius:6px;
        background:#f6f9f9;color:#223e47;font:14px/1.65 'Microsoft YaHei';padding:10px}
        button{float:right;background:#076862;border:0;padding:9px 17px;color:white;cursor:pointer;border-radius:6px}
        h2{font-size:19px}article{scroll-margin-top:12px}</style>
        <nav><a href="index.html">查看 15 张工单</a><a href="../BJ05.html">上一轮对照</a>
        <a href="../../beijing_city/index.html">全市工作台</a></nav>
        <h1>北京 BJ06 · 启动提示词</h1>
        <p>每个角色只发给一个窗口。先启协调与采集，三个区域可同时开工。复制不会自动派发或领取。</p>
        <small>领取状态请在工程根目录运行 python -B tools/beijing_bj06.py status</small>"""]
    for role,name,message in cards:
        need("claim "+role in message,"提示词角色不匹配")
        page.append(f'<article id="agent{role}"><button onclick="copyText(this)">复制提示词</button>'
                    f'<h2>Agent {role}　{escape(name)}</h2><textarea readonly>{escape(message)}</textarea></article>')
    page.append("""<script>async function copyText(button){
        const box=button.parentElement.querySelector('textarea');box.focus();box.select();
        try{await navigator.clipboard.writeText(box.value);button.textContent='已复制'}
        catch(e){button.textContent=document.execCommand('copy')?'已复制':'按 Ctrl+C 复制'}
        setTimeout(()=>button.textContent='复制提示词',2500)
        }</script></html>""")
    (OUT/"prompts.html").write_text("".join(page),"utf8")


def prepare(work):
    OUT.mkdir(parents=True,exist_ok=True)
    prompts()
    extra=supplement()
    cards=[STYLE,'<h1>北京 BJ06 · 分区任务</h1><nav><a href="prompts.html">复制五份提示词</a><a href="../BJ06.html">渲染复核</a>'
        '<a href="../BJ05.html">前轮交付</a><a href="../../beijing_city/index.html">全市范围</a>'
        '<a href="../../beijing_city/siyuan_audit.svg">四元桥定位</a>'
        '<a href="../../../docs/parallel/BJ06.md">任务说明</a></nav>',
        '<p>14 个建模包 · 1 个定位核查。用途仅限本机目视。站位数按原登记广角去重，补拍待目视复核。</p>']
    for role in (2,3,4):
        cards.append(f'<h2 id="agent{role}">Agent {role} · {ROLES[role]}</h2>')
        for job,t in work.items():
            if t["agent"]!=role:
                continue
            folder=OUT/job
            folder.mkdir(exist_ok=True)
            q.save(folder/"assignment.json",t)
            title=escape(t["code"]+"　"+t["topic"])
            cards.append(f'<article><h3><a href="{job}/index.html">{title}</a>　<small>{job}　{phase(t)}</small></h3>'
                f'格 {t["cell"]}　·　原图 {len(t["refs"])}　·　广角站位 {t["wide_stations_in_order"]}　·　补拍 {len(extra[job])}'
                f'<br>{escape(t["goal"])}</article>')
            detail=[STYLE,'<a href="../index.html">← 分区任务</a><h2>'+title+'</h2>',
                    f'<a href="assignment.json">{job} 原始工单</a><p>{escape(t["goal"])}</p>'
                    f'<p>边界 {t["bounds_xy_m"]}　·　原登记广角站位 {t["wide_stations_in_order"]}　·　仅供内部目视</p><section>']
            items=[(ROOT/r["file"],r["id"]+"　"+r["capture_datetime"][:10]+"　"+str(r["heading_deg"])+"°")
                   for r in t["reference_views"]]+extra[job]
            for path,label in items:
                need(path.is_file(),"Missing reference "+str(path))
                uri=escape(path.as_uri())
                detail.append(f'<a href="{uri}"><img src="{uri}" alt="街景">{escape(label)}</a>')
            (folder/"index.html").write_text("".join(detail)+"</section></html>","utf8")
    (OUT/"index.html").write_text("".join(cards)+"</html>","utf8")
    print(OUT/"index.html")


def gallery(work):
    jobs,rows={},[]
    for t in work.values():
        if t.get("survey"):
            continue
        report,views=review.review(t,FINAL)
        report["href"]=report["href"].replace("BJ04.html","BJ06.html")
        report["supplement"]=(OUT/t["id"]/"index.html").as_uri()
        for v in views:
            v["supplement"]=report["supplement"]
        jobs[t["id"]]=report
        rows+=views
    c=Counter(r["status"] for r in jobs.values())
    data=dict(schema=1,jobs=jobs,rows=rows,counts={k:c[k] for k in review.STATUS})
    q.save(q.OUT/"BJ06.json",data)
    page=review.html(data).replace("北京 B / C 组 · 首版看图","北京 BJ06 · 分区验收")
    (q.OUT/"BJ06.html").write_text(page,"utf8")
    print(q.OUT/"BJ06.html",len(rows),"views")


def finish(work,role,token):
    claim.verify(role,token)
    if role in (2,3,4):
        for job,t in work.items():
            if t["agent"]!=role:
                continue
            folder=BASE/job
            note=folder/("survey.md" if t.get("survey") else "ready.md")
            block=folder/"blocked.md"
            need(note.exists()!=block.exists(),job+" 缺少交付或状态冲突")
            need((note if note.exists() else block).read_text("utf8").strip(),job+" 空交付")
            if not t.get("survey") and note.exists():
                q.files(folder)
                need(d.read(folder/"assignment.json")==t,job+" 工单错误")
    if role==5:
        for batch in ("BD_003","BD_004"):
            captures.check(PRIVATE/batch)
    if role==1:
        need(all(claim.state(i)=="done" for i in (2,3,4,5)),"仍有区域或采集待交付")
        need(all(phase(t) not in ("待渲染","未交付","已组装") for t in work.values()),"仍有待处理工单")
    claim.finish(role,token)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    for cmd in ("status","prepare"):
        sub.add_parser(cmd)
    sub.add_parser("claim").add_argument("role",type=int,choices=ROLES)
    for cmd in ("build","finish","queue","refresh"):
        p=sub.add_parser(cmd)
        if cmd=="build":
            p.add_argument("job")
        elif cmd=="finish":
            p.add_argument("role",type=int,choices=ROLES)
        p.add_argument("token")
        if cmd=="queue":
            p.add_argument("--minutes",type=int,default=0)
    a=ap.parse_args()
    work=tickets()
    if a.action=="status":
        for role,name in ROLES.items():
            print(role,name,claim.state(role),*(t["code"]+"="+phase(t) for t in work.values() if t["agent"]==role))
    elif a.action=="claim":
        print(claim.claim(a.role))
    elif a.action=="finish":
        finish(work,a.role,a.token)
    elif a.action=="build":
        build(work[a.job],a.token)
    elif a.action=="prepare":
        need(all(claim.state(i)=="open" for i in ROLES),"已启动。请协调端使用 refresh")
        prepare(work)
        gallery(work)
    else:
        claim.verify(1,a.token)
        def update():
            prepare(work)
            gallery(work)
        if a.action=="refresh":
            update()
            return
        need(0<=a.minutes<=720,"请输入 0 至 720 分钟")
        q.INPUT="bj06"
        q.FINAL=FINAL
        q.STATE=q.OUT/"queue-bj06.json"
        q.STOP=q.OUT/"BJ06.stop"
        with q.one_process():
            q.process(a.minutes,True,tickets=[t for t in work.values() if not t.get("survey")],after_publish=update)
            update()


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
