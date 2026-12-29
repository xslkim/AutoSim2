"""Local BJ11 handoff and status pages. Read metadata only, never start work."""
import csv
from html import escape
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import beijing_bj11 as b


HEAD = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>BJ11 · 北京街区</title>
<style>
body{font:16px/1.7 "Microsoft YaHei",sans-serif;background:#f2f5f4;color:#19343c;margin:2vw auto;padding:0 3vw;max-width:1180px}
nav,.stats,.pair{display:flex;gap:10px 18px;flex-wrap:wrap}a{color:#00665a}h1,h2,p{margin:8px 0}
h1{font-size:28px}h2{font-size:19px}article,section,.stats div{background:white;padding:12px 18px;border-radius:10px;margin:14px 0;overflow-x:auto}
button{float:right;background:#00695c;color:white;border:0;padding:11px 16px;border-radius:6px;cursor:pointer}
textarea{box-sizing:border-box;width:100%;height:230px;padding:10px;background:#f7faf9;border:1px solid #c7dad5;font:15px/1.7 "Microsoft YaHei",sans-serif}
.stats div{flex:1;min-width:120px}.stats strong{font-size:24px;display:block}table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:7px 11px;white-space:nowrap;border-bottom:1px solid #dce6e5}summary{cursor:pointer;color:#00665a}
.pair a{flex:1;min-width:260px;max-width:550px}img{display:block;width:100%;margin-top:10px}.warn{color:#a83814}
</style>"""


def _save(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, encoding="utf8", mode="w", delete=False) as f:
        tmp = Path(f.name)
        f.write(text)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def prompts():
    raw=(b.ROOT/"docs/parallel"/(b.WAVE.upper()+"-prompts.md")).read_text("utf-8-sig")
    cards=re.findall(r"^## Agent ([1-5]) · ([^\n]+)\n\n```text\n(.*?)\n```[ \t]*$",raw,re.S|re.M)
    roles="234" if b.WAVE in ("bj12","bj13") else "12345"
    b.need(sorted(n for n,_,_ in cards)==list(roles),"Check prompt blocks")
    page=[HEAD,'''<h1>BJ11 · 一次派发整组任务</h1>
    <nav><a href="index.html">查看进度</a><a href="../../../docs/parallel/BJ11.md">任务方案</a>
    <a href="../../../docs/parallel/BJ11-capture.md">采集计划</a></nav>
    <p>将 2、3、4 分别发给各区原窗口。5 号在原采集窗口排队，先完成 BD_007 再连续做三批。
    1 号由当前窗口协调，无需另发。</p>''']
    if b.WAVE in ("bj12","bj13"):
        label=b.WAVE.upper()
        title="连续街景扩展" if b.WAVE=="bj13" else "三组连续返修"
        page=[HEAD.replace("BJ11",label),f'''<h1>{label} · {title}</h1>
        <nav><a href="index.html">查看进度</a><a href="../../../docs/parallel/{label}.md">执行规范</a>
        <a href="../../../docs/parallel/{label}-work.md">分段明细</a></nav>
        <p>2、3、4 各发一次。协调窗口负责出图。5 号继续原采集单，不重新领单。</p>''']
    for n,title,body in sorted(cards,key=lambda c:"23451".index(c[0])):
        _save(b.OUT/f"Agent{n}.txt", "\ufeff"+body+"\n")
        page.append(f'<article id="agent{n}"><button onclick="copyText(this)">复制 Agent {n}</button>'
                    f'<h2>Agent {n} · {escape(title)}</h2><textarea readonly aria-label="Agent {n}">{escape(body)}</textarea></article>')
    page.append("""<script>async function copyText(b){const t=b.parentElement.querySelector('textarea');t.focus();t.select();
    try{await navigator.clipboard.writeText(t.value);b.textContent='已复制'}catch(e){
    b.textContent=document.execCommand('copy')?'已复制':'按 Ctrl+C 复制'}}</script></html>""")
    _save(b.OUT/"prompts.html","".join(page))


def _link(path,label):
    return f'<a href="{escape(path.as_uri())}">{escape(label)}</a>' if path.is_file() else ""


def _count(batch):
    path=batch/"manifest.csv"
    try:
        with path.open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.DictReader(f,strict=True))
        if len(rows)!=16 or any(None in r.values() or None in r or not r.get("status") for r in rows):
            return "清单写入中"
        statuses=[r["status"].strip() for r in rows]
        processed=sum(s in ("ok","candidate","missing","blocked","view_only") for s in statuses)
        pairs=sum(statuses[k:k+2]==["ok","ok"] for k in range(0,16,2))
        return f'已登记 {processed}/16 · ok {statuses.count("ok")} 张 · 双点 {pairs}/8 对'
    except FileNotFoundError:
        return "待初始化"
    except (OSError,UnicodeError,csv.Error):
        return "清单暂不可读"


def _figure(path,title):
    uri=escape(path.as_uri())
    return f'<a href="{uri}"><img loading="lazy" src="{uri}" alt="{escape(title)}">{escape(title)}</a>'


def dashboard(work: dict, state: dict):
    roles={n:b.claims.state(n) for n in range(1,6)}
    if b.WAVE in ("bj12","bj13"):
        roles[5]="沿用 BJ11"
    city=b.ROOT/"outputs/beijing_city"/b.WAVE
    rows,details=[],[]
    ready=blocked=shots=planned=rendered=0
    for job,t in work.items():
        src,dst=b.BASE/job,b.FINAL/job
        views=b.expected_views(t)
        ready+=(src/"ready.md").is_file()
        blocked+=(src/"blocked.md").is_file()
        published=(dst/"receipt.json").is_file()
        pairs=[]
        for cam in views:
            name=cam["id"]
            new=dst/(name+".png")
            old=b.before(t)/(name+".png") if t["baseline"] else None
            figs=[]
            if old and old.is_file():
                figs.append(_figure(old,t["baseline"].upper()+" · "+name))
            if published and new.is_file():
                figs.append(_figure(new,b.WAVE.upper()+" · "+name))
                shots+=1
            if figs:
                pairs.append('<div class="pair">'+"".join(figs)+'</div>')
        planned+=len(views)
        rendered+=published
        label=escape(t["code"]+" · "+job)
        fallback="待目视验收" if published else "待交付"
        status=escape(str(state.get("jobs",{}).get(job,fallback)))
        links=[_link(b.OUT/job/"assignment.json","工单"),_link(src/"review.md","记录"),
               _link(src/"deferred.md","回补"),_link(src/"blocked.md","阻塞"),_link(dst/"receipt.json","回执")]
        if pairs:
            links.append(f'<a href="#{job}">对照</a>')
            details.append(f'<article id="{job}"><h2>{label}</h2>{"".join(pairs)}</article>')
        rows.append(f'<tr><td>{t["agent"]}</td><td>{label}</td><td>{status}</td><td>{"　".join(filter(None,links))}</td></tr>')
    label=b.WAVE.upper()
    title="连续街景扩展进度" if b.WAVE=="bj13" else "北京街区进度"
    page=[HEAD.replace("BJ11",label),f'<h1>{label} · {title}</h1><nav><a href="prompts.html">派工提示词</a>',
          f'<a href="../../../docs/parallel/{label}.md">执行方案</a>',_link(b.OUT/"acceptance.md","验收记录"),
          _link(city/"index.html","联合图"),'</nav>',
          f'<p>{escape(str(state.get("status","待启动")))}　{escape(str(state.get("updated","")))}　PID {escape(str(state.get("pid") or "—"))}</p>',
          f'<div class="stats"><div>已释放<strong>{ready}/{len(work)}</strong></div><div>渲染回执<strong>{rendered}/{len(work)}</strong></div>'
          f'<div>终图<strong>{shots}/{planned}</strong></div><div>阻塞<strong>{blocked}</strong></div></div>',
          '<nav>'+''.join(f'<span>{i} {name} · {roles[i]}</span>' for i,name in enumerate(("协调","海淀","朝阳","丰台","街景"),1))+'</nav>']
    for err in state.get("errors",[]):
        page.append(f'<p class="warn">{escape(str(err))}</p>')
    page.append('<section><h2>街段交接</h2><table><tr><th>窗口</th><th>任务</th><th>状态</th><th>材料</th></tr>'+''.join(rows)+'</table>')
    page.append('</section><section><h2>联合复核</h2>')
    if not state.get("groups"):
        page.append('<p>等待相邻地块交付。</p>')
    for group,status in state.get("groups",{}).items():
        page.append(f'<p>{escape(group)} · {escape(str(status))}　'+_link(city/group/"check.json","检查记录")+'</p>')
        folder=city/group
        if (folder/"sources.json").is_file() and b.read(folder/"sources.json"):
            spec=b.read(folder/"plan.json")
            shots=[folder/(name+".png") for name in spec["directions"]+spec["views"]]
            page.append('<details><summary>查看联合图</summary><div class="pair">'+
                        "".join(_figure(path,path.stem) for path in shots if path.is_file())+'</div></details>')
    page.append('</section><section><h2>街景登记</h2><p>仅统计清单行，终检结果见各批私有报告。</p>')
    if roles[5]=="open":
        page.append(f'<p>上一批 BD_007 · {_count(b.prev.BATCH)}</p>')
    for name,folder in b.BATCHES.items():
        page.append(f'<p>{escape(name)} · {_count(folder)}　'+_link(folder/"report.md","私有报告")+'</p>')
    page.append(f'</section><h2>同机位对照</h2><p>旧版在前，新版在后。新增机位仅展示 {label}。'
                +('请以验收记录为准。' if roles[1]=="done" else '已出图的街段仍待目视验收。')+'</p>')
    page.extend(details)
    if roles[1]!="done" or roles[5]=="active":
        page.append('<script>setInterval(()=>{if(!location.hash && scrollY<64 && !document.hidden)location.reload()},60000)</script>')
    _save(b.OUT/"index.html","".join(page)+"</html>")
