"""Audit BJ08 handoffs against the actual joined core geometry. Read-only with local report output."""
from pathlib import Path
from html import escape
from collections import Counter
import math
import numpy as np
import shapely as sh
import beijing_bj08 as b
import beijing_bj08_join as join
from beijing_road_cover import surfaces

DEST=join.DEST
read,save=join.read,join.save


def edge_stats(shape,xy,axis,side):
    samples=[]
    for delta in (.1,.25,.50,.75,1):
        xy0=np.array(xy)
        xy0[axis]+=side*delta
        other=1-axis
        offset=np.zeros(2)
        offset[other]=50
        cut=shape.intersection(sh.LineString([xy0-offset,xy0+offset]))
        ranges=sorted((p.bounds[other],p.bounds[other+2]) for p in sh.get_parts(cut) if p.length>.001)
        merged=[]
        for lo,hi in ranges:
            if merged and merged[-1][1]>=lo-.002:
                merged[-1][1]=max(merged[-1][1],hi)
            else:merged.append([lo,hi])
        width=next((w for w in merged if w[0]<=xy[other]<=w[1]),None)
        if width is None:return None
        samples.append((delta*side,*width))
    a=np.array(samples)
    left,right=[np.polyfit(a[:,0],a[:,i],1) for i in (1,2)]
    return dict(lo=float(left[1]),hi=float(right[1]),pos=float((left[1]+right[1])/2),
                angle=math.degrees(math.atan((left[0]+right[0])/2)))


def main_only(core):
    # The adjacent BRT pavement has the same Z and type as the two main carriageways.
    data=read(core/"section.json")
    mats=[i for i,m in enumerate(data["materials"]) if m["name"].endswith("_AsphaltMain")]
    parts=[]
    for r in data["batches"]:
        if not r["name"].endswith(("_street","_road")):continue
        with np.load(core/r["file"]) as f:
            faces=f["verts"].reshape(-1,3)[f["loops"]]
            starts,counts=f["loop_starts"],f["loop_totals"]
            for i in np.flatnonzero(np.isin(f["mat_indices"],mats)):
                face=faces[starts[i]:starts[i]+counts[i]]
                if np.abs(face[:,2]).max()>.002:continue
                poly=sh.Polygon(face[:,:2])
                if poly.is_valid and poly.area>.001:parts.append(poly)
    return sh.union_all(parts)


def edges():
    out={}
    for group,jobs in join.GROUPS.items():
        if len(jobs)==1:continue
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

def collect():
    data={"reviews":{},"capture":{},"joined":{},"edges":edges()}
    for job,t in b.tickets().items():
        b.verify_build(t)
        src=b.BASE/job
        final=b.FINAL/job
        r=read(final/"receipt.json")
        for p in (src,final):
            b.need(b.q.digest(p,b.q.files(p))==r["release"],"Changed release "+job)
        report,views=b.prev.old.review.review(t,"bj08-final")
        b.need(len(views)==len(read(final/"views.json")),"Incomplete images "+job+str(report["issues"]))
        data["reviews"][job]=dict(code=t["code"],release=r["release"],views=len(views),
            issues=report["issues"],warnings=report["warnings"],shops=report["shops"],blocked=report["blocked"],
            elapsed=report["seconds"],shoots=sum(bool(r["photo"]) for r in views))
    for batch in ("BD_004","BD_005"):
        data["capture"][batch]=b.prev.old.captures.check(b.prev.old.PRIVATE/batch)
    for group,jobs in join.GROUPS.items():
        d=read(DEST/group/"check.json")
        b.need(not d["context"] and not d["UE"] and d["jobs"]==list(jobs),"Invalid group")
        for job,signature in read(DEST/group/"sources.json").items():
            b.need(signature==read(join.package(job)/"receipt.json")["release"],"Stale join "+job)
        data["joined"][group]=d
    return data


def inspect_routes(d):
    rows=[]
    for group,bundle in d["joined"].items():
        for live,fixed in zip(bundle["runs"],bundle["fixed"],strict=True):
            key=fixed["id"]
            b.need(key==live["id"],"Different traces")
            ends=key.startswith("taiyanggong-") and fixed["bad"]==len(fixed["examples"]) and all(
                p[1]>=7000 and p[2]=="gap" for p in fixed["examples"])
            result=[]
            if fixed["bad"]:result.append("北界及界外未覆盖" if ends else "断面异常")
            if fixed["hits"]:result.append("固定障碍")
            if live["hits"]>fixed["hits"]:result.append("静态车辆占线")
            if key.startswith("info-"):result.append("两幅沥青相连")
            rows.append(dict(group=group,id=key,seam=fixed["seam"],length=fixed["length"],
                    bad=fixed["bad"],hits=fixed["hits"],live=live["hits"],result="、".join(result) or "采样通过"))
    return rows

NOTES={
"H06-QH":("清河站西侧 · 优先返修","补拍能看见挑起的站房大屋面、竖向支承和前方横向交通设施。模型从上地东路只读出一堵平直长墙。先核屋面轮廓、广场退距和高架遮挡，再补站名、站亭和中央白栏。首层入口不可据此定位。"),
"H06-CY":("创业路与四街 · 方向有依据，街面需调整","报告的标牌和箭头支持创业路向南、四街向西的判断。155.53° 与 246.94° 来自底图。模型白色虚线和连片横带楼群过于规整，缺院墙、树下路侧停车及进口标志。"),
"H04-PT":("阜石路天桥 · 断点已修，踏面待核","旧断点已连通。交付模型有两跑共 44 级踏步，补拍外缘更像连续折返坡道。侧面图不足以逐级确认踏面。先核实近侧坡面和上下连接，保留原检查点复测。左侧孤立小楼和空白地平线需处理。"),
"C14-JB":("金蝉北路 · 东侧 T 口","补拍支持东侧接入，西侧主辅路隔离需连续。当前路口对街和剧院北侧过空，右侧楼群重复。核对岛头、灯杆、护栏、林带及剧院轮廓。"),
"C13-JN":("金蝉南路 · 四向开口","交口形态与北路不同，保留西侧停车场出口。模型中央分隔过硬，南侧回看缺少醒目的红轨和假山轮廓，核对街树与层次。"),
"F06-JJ":("通久路与久敬庄路 · 路口组织需重核","模型将约 Y=-9849 和 -9811 至 -9796 分成两组横向开口。采集报告判断为通久路与旧路共用东口。先用路牌、停止线和影像年代核查，避免凭单视角改路网。补中央 BRT 与街边开敞面。"),
"F06-BF":("大红门南路 · 北端分流","北望模型路面在地平线突然消失，沿街红砖住宅与实景开敞围墙不符。按补拍复核西辅路折向西北、东辅路延续，北端先做地面层。不要把远处引桥提前抬高。"),
"F03-WH":("外环西路与丰科路 · 信号杆落入铺装","保留中央隔离和右进右出。模型信号杆中心约在 (-14135.50, -9894.30)，杆底 Z=0.15，下方是 Z=0 的 AsphaltMain。需移至实体岛或路缘，复查转弯扫掠。核对红色慢行道、导流线和园区红色 4 字标。")
}

def image(path,label):
    b.need(path.is_file(),str(path))
    u=escape(path.as_uri())
    return f'<figure><a href="{u}"><img loading="lazy" src="{u}" alt="{escape(label)}"></a><figcaption>{escape(label)}</figcaption></figure>'


def page(d):
    html=['''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BJ08 · 北京街区联合复核</title><style>
*{box-sizing:border-box}body{font:16px/1.7 "Microsoft YaHei",sans-serif;margin:auto;background:#f1f4f6;color:#193546;max-width:1370px;padding:3vw}
h1,h2,h3,p,figure{margin:0 0 10px}h2{margin-top:28px}small,figcaption{color:#496573}a{color:#006f66}
section,article{background:white;border-radius:10px;padding:18px;margin:13px 0;overflow:auto}
.grid,.pair{display:grid;gap:12px;grid-template-columns:repeat(3,minmax(0,1fr))}.pair{grid-template-columns:1fr 1fr}
img{width:100%;aspect-ratio:16/9;object-fit:contain;background:#152b38;border-radius:5px}figcaption{font-size:14px}
table{border-collapse:collapse;white-space:nowrap;width:100%;font-variant-numeric:tabular-nums}
td,th{text-align:left;padding:6px 10px;border-bottom:1px solid #e4eaed}.warn{background:#fff1dc;color:#8d4707}
@media(max-width:740px){.grid,.pair{grid-template-columns:1fr}}
</style><header><small>北京程序化街区　/　BJ08　/　本机内部复核</small>
<h1>道路接缝与街景复核</h1><nav><a href="#cross">交界</a>　<a href="#compare">八组补拍</a>　<a href="#rays">全部路线</a>　
<a href="../../beijing_local/BJ08/index.html">单段原图与 BJ07 对照</a>　<a href="acceptance.json">检查数据</a>　<a href="../../../docs/parallel/BJ08-acceptance.md">返修清单</a></nav></header>
<section><b>11 个地块 · 47 张单段图 · 19 张接缝驾驶图 · 8 张补拍方向诊断图</b>
<p>交付齐全，保留 BJ08 基线。信息路接缝、丰科路信号杆及清河站等处需修。未验收 UE 碰撞、导航、帧率或连续行驶里程。</p>
<small>联合场景仅加载主体，关闭临时补景。南苑南邻使用 BJ07 和义段，实创大厦只加载一次。交界驾驶图为 1440 × 810、16 采样。单段为 1920 像素宽、32 采样。</small></section>
<h2 id="cross">接缝中心可过，仍需检查两侧</h2>
<section><p>18 处路面交界、19 个测试方向。每处向前后各测 10 米，含车和移除交通批次均未发现中心测试带中的缺口或障碍。16 处路面边缘拟合满足偏差要求。信息路两幅在 H02 边界合成一片，暂不通过。</p>
<div class="pair">''']
    for label in ("info-east-northbound","info-west-southbound"):
        html.append(image(DEST/"shangdi"/(label+".png"),label))
    html.append('''</div><p>上地五街侧的两幅投影互相覆盖。Y=14000.01 实际沥青连续宽约 61.86 米。预期是两幅约 14.92 米和 14.82 米，中间留约 8.38 米。分隔设施可能遮住底面问题。</p>
<small>边缘按格线内 0.10 至 1 米横断面外推，以沥青外缘代理，未直接量取立缘石。南苑主路单独排除相邻的 BRT 铺面。</small>
<table><tr><th>路面</th><th>中心差 m</th><th>边缘差 m</th><th>航向差 °</th></tr>''')
    for key,r in d["edges"].items():
        s='<td colspan="3" class="warn">两幅重叠，不能分幅拟合</td>' if r["merged"] else ''.join(f'<td>{r[k]:.4f}</td>' for k in ("delta_m","side_m","heading_deg"))
        html.append(f'<tr><td>{key}</td>{s}</tr>')
    html.append('</table></section><h2 id="compare">补拍与模型的八组对照</h2><p>左侧为按场景手设的近似视点，另外两张为 BD_005 的前后站位。相机和年代未精确配准，仅核对空间关系。点击图片可打开原图。</p>')
    for key,(title,note) in NOTES.items():
        model=next(DEST.glob('*/'+key+'.png'))
        body=image(model,"模型 · "+key)
        for side in "FR":
            body+=image(b.prev.old.PRIVATE/"BD_005"/(key+"-"+side+".png"),"百度全景 · "+key+"-"+side)
        html.append(f'<article id="{key}"><h3>{title}</h3><div class="grid">{body}</div><p>{note}</p></article>')
    html.append('''<h2 id="rays">全路线抽查</h2><section>
<p>“固定漏点”与“固定命中”分别为移除交通批次后的地面异常采样数和水平射线命中数。“含车命中”保留交通批次。数字不代表车辆数量。延长线是工单抽检折线，不能直接当合法导航路线。</p>
<table><tr><th>测试线</th><th>固定漏点</th><th>固定命中</th><th>含车命中</th><th>结果</th></tr>''')
    for r in d["routes"]:
        css=' class="warn"' if r["result"]!="采样通过" else ""
        html.append(f'<tr{css}><td>{r["id"]}</td><td>{r["bad"]}</td><td>{r["hits"]}</td><td>{r["live"]}</td><td>{r["result"]}</td></tr>')
    html.append('''</table><p>太阳宫两条线各有 5 个点在 Y≥7000 的北边界或界外，没有把这段算作跨格通行。阜石路 129 个步行路径控制点经加密后，沿中线和两侧共抽查 2,052 次，未见超过 10 cm 的踏面偏差或检查高度内的头顶障碍，未评价坡度与可达性规范。</p></section>
<h2>联合驾驶视角</h2><section class="grid">''')
    for r in d["routes"]:
        if r["seam"]:html.append(image(DEST/r["group"]/(r["id"]+".png"),r["id"]))
    html.append('</section><small>截图归原平台和权利人所有。仅本机内部目视核对，页面链接私有原图，请勿上传。</small></html>')
    (DEST/"index.html").write_text("".join(html),"utf8")


if __name__=="__main__":
    data=collect()
    data["routes"]=inspect_routes(data)
    save(DEST/"edges.json",data["edges"])
    save(DEST/"acceptance.json",data)
    page(data)
    print(DEST/"index.html")
