"""Read-only BJ09 delivery monitor, followed by a single locked pass through joined scenes."""
import argparse
from collections import Counter
from datetime import datetime
from html import escape
import math
from time import sleep,monotonic
import traceback

import numpy as np
import shapely as sh

import beijing_bj09 as b
import beijing_bj09_join as join
from beijing_bj08_acceptance import edge_stats, main_only
from beijing_road_cover import surfaces

DEST,read=join.DEST,join.read
STATE=b.q.OUT/"queue-bj09.json"
OLD=b.old.FINAL


def material_check(folder):
    """Sum projected vertical areas by shader attributes. Not screen coverage or an aesthetic score."""
    core=folder/"core"
    data=read(core/"section.json")
    stats=Counter()
    for row in data["batches"]:
        if not row["name"].endswith(("_blocks","_landmark")):
            continue
        with np.load(core/row["file"]) as f:
            xyz=f["verts"].reshape(-1,3)[f["loops"]].astype(float)
            start=f["loop_starts"]
            end=start+f["loop_totals"]-1
            following=np.roll(xyz,-1,axis=0)
            following[end]=xyz[start]
            normal=np.add.reduceat(np.cross(xyz,following),start,axis=0)
            area=np.linalg.norm(normal[:,:2],axis=1)*.5
            for i,a in enumerate(np.bincount(f["mat_indices"],weights=area)):
                if a<.001: continue
                m=data["materials"][i]
                key=(m["kind"],tuple(m["color"]),m["rough"],m["metal"],m["tile_m"])
                stats[key]+=a
    return dict(finishes=len(stats),area=round(sum(stats.values()),2),
                largest=round(100*max(stats.values(),default=0)/max(.001,sum(stats.values())),1),
                major=[(str(k),round(a,1)) for k,a in stats.most_common(3)])


def verify_one(t):
    job=t["id"]
    b.verify(t)
    src,dst=b.BASE/job,b.FINAL/job
    receipt=read(dst/"receipt.json")
    for p in (src,dst):
        b.need(b.q.digest(p,b.q.files(p))==receipt["release"],"Release mismatch "+job)
    report,rows=b.old.prev.old.review.review(t,"bj09-final")
    b.need(len(rows)==len(read(dst/"views.json")),"Missing view "+job)
    return dict(release=receipt["release"],issues=report["issues"],warnings=report["warnings"],
                count=len(rows),blocked=report["blocked"],material=material_check(dst))


def baseline():
    tasks=b.tickets()
    for job in tasks:
        prev=read(OLD/job/"receipt.json")
        b.need(not prev["issues"] and prev["release"]==b.q.digest(OLD/job,b.q.files(OLD/job)),"BJ08 invalid "+job)
    paths=sum(len(t["paths"]) for t in tasks.values())
    count=sum(len(join.probes(v)) for v in join.GROUPS.values())
    points=join.turn_path()
    sweep=sh.LineString(points).buffer(1.05)
    road,masks=surfaces(OLD/"fengke/core")
    return dict(material={j:material_check(OLD/j) for j in tasks},long_paths=paths,directions=count,
                turn=dict(test_rear_axle=points,length_m=round(sh.LineString(points).length,3),
                          road_uncovered_m2=round(sweep.difference(road).area,6),
                          apron_m2=round(sweep.intersection(sh.union_all(list(masks.values()))).area,6)),
                baseline=read(join.DEST.parent/"bj08/edges.json"))


def edges(groups):
    out={}
    for group,jobs in join.GROUPS.items():
        if len(jobs)==1 or group not in groups:continue
        shapes={j:surfaces(join.package(j)/"core")[0] for j in jobs}
        mains={j:main_only(join.package(j)/'core') for j in jobs} if group=='nanyuan' else {}
        for key,xy,angle,width,_ in join.probes(jobs):
            if key.endswith("-E"):continue
            axis=0 if xy[0]%1000==0 else 1
            pair=[]
            for side in (-1,1):
                pt=list(xy)
                pt[axis]+=.01*side
                job=next(j for j in jobs if sh.box(*read(join.package(j)/"assignment.json")["bounds_xy_m"]).contains(sh.Point(pt)))
                prof=edge_stats(mains[job] if mains and key.endswith('main') else shapes[job],xy,axis,side)
                if prof is None:raise ValueError((key,job))
                pair.append(dict(job=job,**prof))
            a,c=pair
            # If the two asphalt strips merge, don't fit a fictitious heading to a joint surface.
            merged=any(v["hi"]-v["lo"]>width*1.6 / max(.05,abs(math.sin(math.radians(angle)) if axis==0 else math.cos(math.radians(angle)))) for v in pair)
            out[key]=dict(group=group,pair=pair,xy=xy,merged=merged,
                          delta_m=None if merged else abs(a["pos"]-c["pos"]),
                          side_m=None if merged else max(abs(a[k]-c[k]) for k in ("lo","hi")),
                          heading_deg=None if merged else abs(a["angle"]-c["angle"]))
    return out


def result(group):
    p=DEST/group
    data=read(p/"check.json")
    b.need(not data["context"] and not data["UE"],"Unexpected scene mode")
    for j,h in read(p/"sources.json").items():
        b.need(read(join.package(j)/"receipt.json")["release"]==h,"Stale joint "+j)
    text=[]
    for label,key in (("去交通","fixed"),("含车","runs")):
        defects=[f'{r["id"]} 地面 {r["bad"]} / 净空 {r["hits"]}' for r in data[key] if r["bad"] or r["hits"]]
        text.append(label+" · "+("，".join(defects) or "未发现射线异常"))
    if data["walk"]:
        text.append("步行采样异常 "+str(data["walk"]["bad"])+" / "+str(data["walk"]["count"]))
    for label,key in (("固定","static_turn"),("含车","turn")):
        turn=data.get(key)
        if turn:
            text.append(f'右转{label} · 地面异常 {turn["bad"]}，车身命中 {turn["hits"]}，原杆位 {turn["old_pole"] or "未命中"}')
    return text


def publish(d):
    b.q.save(DEST/"monitor.json",d)
    rows=d["jobs"]
    shots=sum(x.get("count",0) for x in rows.values())
    page=['''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>BJ09 · 协调进度</title><style>body{font:16px/1.7 "Microsoft YaHei",sans-serif;color:#1c3745;margin:2vw auto;padding:0 3vw;background:#f1f4f7;max-width:1180px}
    article,section{background:white;border-radius:12px;padding:18px;margin:16px 0;overflow:auto}a{color:#00685a}h2,p{margin:6px 0}td,th{text-align:left;padding:6px 15px;border-bottom:1px solid #e0e6e9}table{width:100%;white-space:nowrap}
    .pair{display:grid;grid-template-columns:1fr 1fr;gap:8px}img{width:100%}</style>''']
    if d["phase"]=="monitoring":page.append('<meta http-equiv="refresh" content="45">')
    page.append(f'<h1>BJ09 · 协调进度</h1><p>{d["updated"]}　单段图 {shots} / 55　联合检查 {len(d["joined"])} / 6　{escape(d["label"])}</p>')
    page.append('<nav><a href="../../beijing_local/BJ09/index.html">街景与模型</a>　<a href="../bj08/index.html">BJ08 基线</a>　<a href="monitor.json">检查数据</a></nav>')
    page.append('<section><table><tr><th>工单</th><th>状态</th><th>已核图数</th><th>最大材质面积占比 BJ08 → BJ09</th></tr>')
    for job,x in rows.items():
        old=d["prior"][job]["largest"]
        new=x.get("material",{}).get("largest")
        label=escape(x["status"])
        page.append(f'<tr><td><a href="../../beijing_local/BJ09/index.html#{job}">{x["code"]}　{job}</a></td><td>{label}</td><td>{x.get("count",0)}</td><td>{old}% → {str(new)+"%" if new is not None else "待交"}</td></tr>')
    page.append('</table><p>仅统计建筑批次中几何垂直投影面积，按材质类别、颜色、粗糙度、金属度及纹理尺寸分组。数值用于找出值得目视核查的立面。出图后仍需目视复核及 UE 实测。</p></section>')
    for item in d["errors"]:page.append("<p>"+escape(item)+"</p>")
    for group,text in d["joined"].items():
        page.append(f'<article><h2>{group}　<a href="{group}/check.json">射线明细</a></h2>')
        for line in text:page.append("<p>"+escape(line)+"</p>")
        for key,r in d.get("edges",{}).items():
            if r["group"]==group:
                desc="分幅重叠，需复查" if r["merged"] else f'中心 {r["delta_m"]:.3f} m，边缘 {r["side_m"]:.3f} m，方向 {r["heading_deg"]:.2f}°'
                page.append("<p>"+escape(key+" · "+desc)+"</p>")
        for src in sorted((DEST/group).glob("*.png")):
            page.append(f'<p>{src.stem} · 左 BJ08　右 BJ09</p><div class="pair">')
            for root in ("../bj08/", "./"):
                path=root+group+"/"+src.name
                page.append(f'<a href="{path}"><img loading="lazy" src="{path}"></a>')
            page.append("</div>")
        page.append("</article>")
    tmp=DEST/"progress.part"
    tmp.write_text("".join(page)+"</html>","utf8")
    tmp.replace(DEST/"index.html")


def loop(watch):
    DEST.mkdir(exist_ok=True,parents=True)
    initial=baseline()
    b.q.save(DEST/"baseline.json",initial)
    tasks=b.tickets()
    d=dict(errors=[],prior=initial["material"],joined={},jobs={},phase="monitoring")
    end=monotonic()+8*3600
    while True:
        state=read(STATE)
        d.update(updated=datetime.now().isoformat(timespec="seconds"),errors=[],label="队列运行中，等待或复核单段交付")
        for job,t in tasks.items():
            row=d["jobs"].setdefault(job,dict(code=t["code"]))
            row["status"]=b.phase(t)
            qstate=state["jobs"].get(job,"")
            if qstate.startswith("inspect"):d["errors"].append(job+" · "+qstate)
            if not (b.FINAL/job/"receipt.json").exists():continue
            try:
                if row.get("release")!=read(b.FINAL/job/"receipt.json")["release"]:
                    row.update(verify_one(t))
                if row["issues"]:d["errors"].append(job+": "+str(row["issues"]))
            except Exception as ex:
                row["status"]="需复查"
                d["errors"].append(job+" · "+str(ex))
        if not watch:break
        if state["status"]=="stopped" or monotonic()>=end:
            d["phase"]="closed"
            d["label"]="队列停止，未齐项目待续做"
            if state["status"]=="stopped" and not (b.q.OUT/"BJ09.stop").exists():
                groups=[g for g,jobs in join.GROUPS.items() if all(j not in tasks or
                        (d["jobs"][j].get("count") and not d["jobs"][j].get("issues")) for j in jobs)]
                d.update(phase="monitoring",label="单段队列已释放，开始联合检查")
                publish(d)
                # Queue state is saved before its last gallery refresh releases the GPU lock.
                for _ in range(60):
                    try:
                        with b.q.one_process():
                            break
                    except OSError:
                        sleep(3)
                else:
                    d["errors"].append("渲染锁仍在使用，联合复测未启动")
                    groups=[]
                for group in groups:
                    if (b.q.OUT/"BJ09.stop").exists():
                        d["errors"].append("已请求停止，暂停余下的联合检查")
                        break
                    try:
                        join.prepare([group])
                        d["joined"][group]=result(group)
                        d["edges"]=edges(d["joined"])
                    except Exception as ex:
                        traceback.print_exc()
                        d["errors"].append(group+" · "+str(ex))
                    publish(d)
                d.update(phase="closed",label="自动复核结束，待目视验收")
            break
        publish(d)
        sleep(30)
    publish(d)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--watch", action="store_true")
    args=ap.parse_args()
    loop(args.watch)
