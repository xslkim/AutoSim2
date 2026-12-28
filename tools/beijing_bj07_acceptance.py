"""Coordinator's read-only audit of the released BJ07 inputs and render receipts."""
from collections import Counter
from datetime import datetime
from html import escape
import json

import beijing_bj07 as b
from beijing_bj07_join import DEST, GROUPS
from beijing_bj06_join.seams import audit
from beijing_road_cover import audit as cover


# Human findings refer only to these specific rendered packages. Never carry
# them forward automatically to a new release with the same job name.
REVIEWED = {
    "shangdi-ten": (
        "9a591142da4ca5df5a1206ce541854b761db0c10c141303c9f43fbea7a5a36f7",
        "路面通过，路网待接",
        "横道、双黄线、导向箭头与骑行区已可见。远端树列与建筑仍偏稀。五街北界至十街的转向段没有连续验证。",
        "Ref_SD_02_axis"),
    "fushi-brt": (
        "adc7248dd46cc61032f9acae2349fa664249a352b82beb47b4575e7d708a3214",
        "局部返修 · 北侧天桥断开",
        "桥下标线与护栏底座恢复。Offset 左边的白色坡道在半空结束。成品几何中坡道上端踏面约 3.324 m，"
        "天桥面 6.690 m，高差约 3.37 m。端部附近未找到连接段。应按实景核对折返或梯段，补平台、支承与护栏，"
        "复查从地面到桥面的连续路径及桥下净空。无需重做整条路。",
        "Offset"),
    "tiancun": (
        "27449f8ba23123682d34b78b8264a6e95f68a5e3897b99939f7320019f6fd5fe",
        "路面通过，京粮定位待核",
        "双幅沥青、车道线和路边非机动车可见。W21_facade 原图沿街看向远处，模型却正对店面。"
        "登记视域与京粮候选足迹不重叠。需核实旱河路东辅路站位，不据此验收京粮广场。",
        "Ref_W21_facade"),
}


def inspect(t):
    job = t["id"]
    src = b.BASE/job
    dst = b.FINAL/job
    row = dict(job=job, code=t["code"], topic=t["topic"], state=b.phase(t), issues=[])
    if not (dst/"receipt.json").is_file():
        if not (src/"check.json").exists() and (b.ROOT/t["code_dir"]).is_dir():
            row["state"]="有源码，待组装"
        return row
    report, views = b.old.review.review(t, "bj07-final")
    issues = row["issues"]
    issues.extend(report["issues"])
    receipt = b.read(dst/"receipt.json")
    checked = b.read(src/"check.json")
    digest = b.q.digest(src, b.q.files(src))
    if not (digest == receipt["release"] == b.q.digest(dst,b.q.files(dst))):
        issues.append("静态包与渲染回执不符")
    if checked["files"]!=b.fingerprint(t) or checked["geometry"]!=b.geometry(src):
        issues.append("交付后源码或几何有变化")
    if b.read(dst/"views.json")!=b.read(b.PREV/job/"views.json"):
        issues.append("与原相机不同")
    if b.read(src/"ports.json")!=b.read(b.old.BASE/job/"ports.json"):
        issues.append("端口变化")
    prev,now=cover(b.PREV/job),cover(dst)
    if prev!=checked["before"] or now!=checked["after"]:
        issues.append("铺装复算值有变化")
    issues.extend(receipt["issues"])
    row.update(state="有异常" if issues else "静态检查通过", views=len(views),
               shops=report["shops"],blocked=report["blocked"],tested=report["tested"],
               missed=report["missed"],warnings=report["warnings"],before=prev,after=now,
               release=digest)
    if job in REVIEWED and REVIEWED[job][0] == digest:
        _,status,note,view = REVIEWED[job]
        row["visual_review"] = dict(status=status, note=note, view=view)
    return row


def collect():
    jobs=[inspect(t) for t in b.tickets().values()]
    totals=Counter()
    for j in jobs:
        if "release" in j:
            totals.update({k:j[k] for k in ("views","shops","blocked","tested","missed")})
            totals["rendered"]+=1
            totals["errors"]+=int(bool(j["issues"]))
    pairs=audit(b.BASE)
    if pairs!=b.read(DEST/"seams.json"):
        raise ValueError("Re-run join. The seams changed.")
    joint={name:b.read(DEST/name/"check.json") for name in GROUPS}
    for k in ("runs","fixed"):
        totals[k]=dict(sumrows(joint,k))
    return dict(checked=datetime.now().isoformat(timespec="seconds"),jobs=jobs,
                totals=dict(totals),seams=pairs,joint=joint)


def sumrows(joint,k):
    counts=Counter()
    for block in joint.values():
        for row in block[k]:
            counts.update({m:row[m] for m in ("ground","clearance","bad_ground","obstacles")})
            counts["lines"]+=1
    return counts


def table(data):
    parts=[]
    for j in sorted(data["jobs"],key=lambda row:row["code"]):
        href="../../beijing_local/BJ07/index.html#"+j["job"]
        detail=" · ".join(j["issues"]) or j["state"]
        if "visual_review" in j:
            detail += " · "+j["visual_review"]["status"]
        delta="—"
        if "after" in j:
            delta=f'{j["before"]["percent"]:.2f}% → {j["after"]["percent"]:.2f}%'
        parts.append(f'<tr><td>{j["code"]}</td><td><a href="{href}">{escape(j["topic"])}</a></td>'
                     f'<td>{escape(detail)}</td><td>{j.get("views","—")}</td><td>{delta}</td></tr>')
    return "".join(parts)


def page(d):
    t=d["totals"]
    haidian=[]
    for j in d["jobs"]:
        if "visual_review" not in j:
            continue
        v=j["visual_review"]
        images=[]
        for tag in ("bj06","bj07"):
            rel=f'../../beijing_local/versions/{tag}-final/{j["job"]}/{v["view"]}.png'
            if not (DEST/rel).is_file():
                raise FileNotFoundError(rel)
            images.append(f'<figure><a href="{rel}"><img loading="lazy" src="{rel}" alt="{j["code"]} {tag}"></a>'
                          f'<figcaption>{tag.upper()} · {v["view"]}</figcaption></figure>')
        haidian.append(f'<article id="{j["code"]}"><h3>{j["code"]}　{escape(j["topic"])} · {v["status"]}</h3>'
                       f'<p>{v["note"]}</p><div class="photos">{"".join(images)}</div></article>')
    blocks=[]
    for key,title,labels,note in [
        ("shangdi","上地信息路","南行 北行","北行白车贴近测试线。保留车流时不能按无人占用车道处理。北侧楼群仍显重复。"),
        ("nanyuan","南苑路","南行主路 北行主路","主路和辅路分别检查。主路地面连续，往北的天际线与沿街树列仍有空缺。"),
        ("waihuan","外环西路","西行 东行","西向楼群较完整，东向接缝附近的右侧空地和远景断层明显，建议优先复核。")]:
        imgs=""
        for i,caption in enumerate(labels.split()):
            rel=f"{key}/drive-{i}.png"
            if not (DEST/rel).is_file():
                raise FileNotFoundError(rel)
            imgs+=f'<figure><a href="{rel}"><img src="{rel}" alt="{title}{caption}"></a><figcaption>{caption}</figcaption></figure>'
        blocks.append(f'<article><h3>{title}</h3><div class="photos">{imgs}</div><p>{note} <a href="{key}/check.json">查看射线结果</a></p></article>')
    seam_miss=sum(r["miss"] for r in d["seams"])
    apron=sum(r["apron_hits"] for r in d["seams"])
    n=sum(r["samples"] for r in d["seams"])
    f=t["fixed"]
    r=t["runs"]
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BJ07 北京街区联合验收</title>
<style>
body{{color:#172e3b;background:#f4f6f6;font:16px/1.7 "Microsoft YaHei",sans-serif;margin:0 auto;max-width:1180px;padding:3vw}}
h1,h2,h3,p,figure{{margin:6px 0 12px}}h2{{margin-top:28px}}a{{color:#006d65}}small,figcaption{{color:#536976}}
article,section{{background:white;padding:16px 20px;margin:14px 0;border-radius:10px;overflow:auto}}
.photos,.stats{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.stats{{grid-template-columns:repeat(4,1fr)}}b{{display:block;font-size:27px;color:#12565c}}
table{{border-collapse:collapse;width:100%;text-align:left;white-space:nowrap}}th,td{{padding:6px 10px;border-bottom:1px solid #e0e8eb}}
img{{width:100%;display:block}}@media(max-width:720px){{.photos{{grid-template-columns:1fr}}.stats{{grid-template-columns:1fr 1fr}}}}
</style>
<small>BJ07　·　静态验收快照　{d["checked"].replace("T"," ")}</small>
<h1>北京街区联合验收</h1>
<a href="../../beijing_local/BJ07/index.html">街景与前后版本</a>　<a href="acceptance.json">校验明细</a>　<a href="../../beijing_local/queue-bj07.json">渲染队列</a>
<section class="stats"><div>已出图街段<b>{t["rendered"]} / 14</b></div><div>单段同机位图<b>{t["views"]}</b></div><div>橱窗阻挡<b>{t["blocked"]} / {t["shops"]}</b></div><div>地面射线漏点<b>{t["missed"]} / {t["tested"]:,}</b></div></section>
<p>自动检查发现异常的街段数为 {t["errors"]}。该检查不验证人行天桥是否连通，也不核实地标的地理位置。</p>
<h2>海淀补交复核</h2>
{''.join(haidian)}
<h2>三组相邻地块的双向检查</h2>
<p>单独加载两侧核心模型，不用临时补景。上地的实创楼体按世界坐标额外加载一次。每条测试线只查格界前后各 10 米。联合图为 1440 × 810 诊断视角，可点击放大。未做 UE 碰撞、连续行车或帧率验收。</p>
<section>7 处端口共 {n:,} 个投影采样，沥青未命中 {seam_miss}，较高的 Apron 铺装压路 {apron}。<br>
含车流的 {r["lines"]} 条路径中，{r["bad_ground"]} 个地面读数异常，{r["obstacles"]} 条水平射线碰到物体。
排除交通批次后，地面异常 {f["bad_ground"]}/{f["ground"]}，固定障碍命中 {f["obstacles"]}/{f["clearance"]}。接缝附近的通过结果不能外推整段。</section>
{''.join(blocks)}
<h2>交付及技术检查</h2>
<section><table><tr><th>编号</th><th>街段与对照</th><th>状态</th><th>图片</th><th>铺装投影重叠</th></tr>{table(d)}</table>
<p>按交付时的源文件指纹、静态几何、回执、原相机和道路端口复核。铺装比只测道路批次中命名含 Apron 的较高铺装与近地沥青的投影交集，不等于全部可见性或质量评分。</p></section>
<h2>目视复核记录</h2>
<section><p>首批 11 段的 43 张静态图按缩略图对照。上地信息路、五街和外环西路的标线已经露出。南苑和义的底商前场和隔离带更有层次。金蝉西路及高碑店的侧视遮挡有所改善。</p>
<p>高碑店快速走廊与广渠高架的旧登记点仍与底图冲突。新宫登记镜头未呈现万达正立面。这三项暂不作为跨格定位依据。海淀补交的 11 张图见上方单独复核，阜石路侧视另查全尺寸原图及成品几何。</p></section></html>"""


if __name__=="__main__":
    report=collect()
    html=page(report)
    (DEST/"acceptance.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf8")
    (DEST/"index.html").write_text(html,"utf8")
    print(report["checked"],report["totals"])
