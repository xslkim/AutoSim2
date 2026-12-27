"""BJ05 four targeted revisions. Keep BJ04 and its source receipts intact."""
import argparse
from html import escape
from pathlib import Path
import beijing_queue as q
import beijing_first_review as first

IDS=("syq-ikea","jingmi","wj-soho","wj-greenland")
OUT=q.OUT
BEFORE="bj04-c-final"
AFTER="bj05-c-final"


def compare():
    head="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>北京 · BJ05 返修</title>
<style>
body{color:#203942;background:#f0f4f5;margin:3vw;font:15px/1.65 "Microsoft YaHei",sans-serif}
section{background:white;border-radius:8px;padding:12px 18px;margin:18px 0}h2{font-size:18px}
a{color:#07616c}div{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}
img{width:100%;display:block}p{color:#88441e}small{display:block;margin:6px 0}
</style><h1>北京 · BJ05 定向复核</h1>
<a href="BJ04.html">原交付与全部街景</a>　·　<a href="queue-bj05.json">队列状态</a>　·　点击图片查看原尺寸。新增诊断视角单列。"""
    cards=[head]
    status={}
    tickets={t["id"]:t for t in q.load_routes()["C"]}
    for job in IDS:
        ticket=tickets[job]
        base,old=first.review(ticket,BEFORE)
        report,new=first.review(ticket,AFTER)
        prior={r["key"]:r for r in old}
        revised={r["key"]:r for r in new}
        src=OUT/"versions"/"bj05-c"/job
        label=first.STATUS[report["status"]]
        if not new and report["status"]=="missing":
            label="有阻塞" if (src/"blocked.md").is_file() else "等待渲染" if (src/"ready.md").is_file() else "待交付"
        if new:
            root=OUT/"versions"
            cameras=[{c["id"]:c for c in q.read(root/tag/job/"views.json")} for tag in (BEFORE,AFTER)]
            changed=[k for k,v in cameras[0].items() if cameras[1].get(k)!=v]
            if changed:
                report["issues"].append("原相机改变或缺失，不能比较 "+str(changed))
                label="机位异常"
        else:
            changed=[]
        status[job]=dict(state=label,views=len(new),issues=report["issues"],warnings=report["warnings"])
        cards.append(f'<section id="{job}"><h2>{escape(base["code"]+" "+ticket["topic"])}　{label}</h2>')
        for alert in report["issues"]+report["warnings"]:
            cards.append("<p>"+escape(alert)+"</p>")
        for key in dict.fromkeys([*prior,*revised]):
            a=prior.get(key,{})
            b=revised.get(key,{})
            cards.append("<h3>"+escape(key if a else key+" · 新增诊断视角")+"</h3><div>")
            for title,url in (("原登记图",a.get("left")),("BJ04",a.get("src")),("BJ05",b.get("src"))):
                if url and not (title=="BJ05" and key in changed):
                    u=escape(url)
                    cards.append(f'<a href="{u}"><small>{title}</small><img loading="lazy" src="{u}" alt="{title}"></a>')
            cards.append("</div>")
        cards.append("</section>")
    q.save(OUT/"BJ05.json",status)
    page=OUT/"BJ05.html"
    tmp=page.with_suffix(".tmp")
    tmp.write_text("".join(cards)+"</html>","utf8")
    tmp.replace(page)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--minutes",type=int,default=0)
    p.add_argument("--review-only",action="store_true")
    args=p.parse_args()
    if args.review_only:
        compare()
        return
    if not 0<=args.minutes<=720:
        p.error("Expected 0 to 720 minutes")
    q.INPUT="bj05-c"
    q.FINAL=AFTER
    q.STOP=OUT/"BJ05.stop"
    q.STATE=OUT/"queue-bj05.json"
    with q.one_process():
        q.process(args.minutes,True,job_ids=IDS,after_publish=compare)
        compare()


if __name__=="__main__":
    main()
