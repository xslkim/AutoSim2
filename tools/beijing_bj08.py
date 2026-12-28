"""BJ08: isolated street extensions, immutable BJ07 baselines and one render queue."""
import argparse
import hashlib
import math
import os
import runpy
import sys
from html import escape

import numpy as np
import shapely as sh

import beijing_bj07 as prev
import beijing_bj06_claim as claims
import beijing_queue as q
from beijing_road_cover import audit, surfaces

ROOT, read, need = prev.ROOT, prev.read, prev.need
BASE = q.OUT/"versions/bj08"
FINAL = q.OUT/"versions/bj08-final"
OUT = q.OUT/"BJ08"
CLAIMS = q.OUT/"bj08-claims"
CONFIG = ROOT/"configs/beijing_bj08.json"
ROLES = {2:"海淀", 3:"朝阳", 4:"丰台"}


def camera(key, xyz):
    x,y,bearing = xyz
    a = math.radians(bearing)
    return dict(id=key,eye=[x,y,1.7],target=[x+50*math.sin(a),y+50*math.cos(a),1.4],hfov=82)


def tickets():
    prior = prev.tickets()
    all_previous = list(prev.old.tickets().values()) + [t for tasks in q.load_routes().values() for t in tasks]
    cfg = read(CONFIG)
    result = {}
    for row in cfg["jobs"]:
        code,job = row["code"],row["id"]
        role = {"H":2,"C":3,"F":4}[code[0]]
        new = "new" in row
        if new:
            x,y = row["new"]
            need(not any(t["id"]==job or t["cell"]==[x,y] for t in all_previous),"Occupied: "+job)
            t = dict(id=job,cell=[x,y],code=code,agent=role,topic=row["goal"],machine=code[0],
                     seq=int(code[1:]),local_out="outputs/beijing_jobs/"+job,branch="main",
                     bounds_xy_m=[1000*x,1000*y,1000*(x+1),1000*(y+1)],read_margin_m=80,
                     reference_views=[],refs=[],wide_stations_in_order=0)
        else:
            t = prior[job].copy()
            need(t["agent"]==role and t["code"]==code, "Unexpected BJ07 job")
        need(job not in result and not any(p["cell"]==t["cell"] or p["code"]==code for p in result.values()),
             "Duplicate assignment")
        cams = [camera(("Main","Offset")[i] if new and i<2 else f"Route_{i+1:02}",v)
                for i,v in enumerate(row["cameras"])]
        gates = [s for s in cfg["seams"] if code in (s["a"],s["b"])]
        t.update(wave="bj08",new_cell=new,code_dir="districts/bj08/"+job,
                 goal=row["goal"],instructions="docs/parallel/BJ08.md",diagnostics=cams,
                 ref_jobs=row.get("ref_jobs",[job]),seams=gates,paths=row.get("paths",[]))
        result[job] = t
    return result


def folders(t):
    job = t["id"]
    return [ROOT/t["code_dir"]] + ([] if t["new_cell"] else [ROOT/"districts/bj07"/job,prev.source(t)])


def sources(t):
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in folders(t) for p in sorted(folder.glob("*.py"))}


def writable(t,token):
    need(claims.CLAIMS==CLAIMS,"Use BJ08 CLI")
    claims.verify(t["agent"],token)
    p=BASE/t["id"]
    need(all(x.resolve()==x for x in [p,*folders(t)]),"Unexpected link")
    need(not any((p/name).exists() for name in ("ready.md","blocked.md","working.md")),"Released, blocked or busy")


def authorized_ticket(job):
    need(os.environ.get("BJ08_JOB")==job,"Use beijing_bj08.py build")
    t=tickets()[job]
    writable(t,os.environ.get("BJ08_TOKEN"))
    return t


def points(t):
    # Probe five parallel tracks all the way up to 1 cm inside the boundary.
    for seam in t["seams"]:
        axis=0 if seam["axis"]=="x" else 1
        sign=-1 if t["code"]==seam["a"] else 1
        for key,c,bearing,width,way in seam["lanes"]:
            anchor=np.array([seam["at"],c] if axis==0 else [c,seam["at"]])
            theta=math.radians(bearing)
            unit=np.array([math.sin(theta),math.cos(theta)])
            cross=np.array([unit[1],-unit[0]])
            sample=[]
            for step in (0.01,0.1,0.5,1,2,4,6,8):
                for shift in (-.4*width,-1,0,1,.4*width):
                    along=(sign*step-shift*cross[axis])/unit[axis]
                    sample.append(anchor+shift*cross+along*unit)
            yield key,np.array(sample)
    for i,path in enumerate(t["paths"]):
        line=sh.LineString(path)
        yield "path-"+str(i+1),sh.get_coordinates(sh.line_interpolate_point(
            line,np.linspace(.05,line.length-.05,math.ceil(line.length)+1)))


def probe(t, road, masks):
    result={}
    mask=sh.union_all(list(masks.values()))
    for key,xy in points(t):
        good=sh.intersects_xy(road,*xy.T) & ~sh.intersects_xy(mask,*xy.T)
        result[key]=dict(tested=len(good),miss=int((~good).sum()),examples=xy[~good][:3].round(3).tolist())
    return result


def check(t):
    job=t["id"]
    p=BASE/job
    need(read(p/"assignment.json")==t,"Ticket mismatch")
    views=read(p/"views.json")
    expected=t["diagnostics"]
    if not t["new_cell"]:
        expected=read(prev.FINAL/job/"views.json")+expected
    need(views==expected,"Camera regression")
    total,blocked=prev.old.review.check_shops(read(p/"shop_checks.json"))
    issues=prev.old.checks.check(p)["issues"]
    cover=audit(p)
    hits=probe(t,*surfaces(p/"core"))
    record=dict(shops=total,blocked=blocked,issues=issues,cover=cover,probes=hits)
    q.save(p/"surface.json",record)
    print(job,cover,"shops",total,"issues",issues,"gaps",{k:v for k,v in hits.items() if v["miss"]})
    need(not issues and not blocked,"Lane or shop regression")
    need(cover["covered_m2"]<=1,"Raised apron over roadway")
    need(not any(r["miss"] for r in hits.values()),"Road gap. Inspect surface.json")
    if not t["new_cell"]:
        old=prev.FINAL/job
        need(total>=read(old/"shop_checks.json")["total"],"Lost storefronts")
        need(cover["road_m2"]>=.90*audit(old)["road_m2"],"Lost asphalt")
        need(prev.geometry(p)!=prev.geometry(old),"No geometry change")
    return record


def build(t,token):
    import beijing_pack as pack
    writable(t,token)
    job=t["id"]
    dirs=folders(t)
    need(any(dirs[0].glob("*.py")) and not (dirs[0]/"build.py").exists(),"Expected BJ08 modules without build.py")
    p=BASE/job
    p.mkdir(parents=True,exist_ok=True)
    before=sources(t)
    os.environ.update(BJ08_JOB=job,BJ08_TOKEN=token)
    sys.path[:0]=[str(f) for f in dirs]
    sys.argv=[str(dirs[-1]/"build.py"),"--local-review","--review-set","bj08"]
    if t["new_cell"]:
        mod=runpy.run_path(str(dirs[0]/"model.py"))
        parts={k:mod["build_"+k] for k in ("road","blocks","greenery","traffic")}
        pack.assemble(job,parts,t["diagnostics"],origin=(0.,0.,0.),
                      context=mod["build_context"],match_reference_frame=True)
    else:
        runpy.run_path(sys.argv[0],run_name="__main__")
    need(before==sources(t),"Edited during build")
    record=check(t)
    record.update(files=before,geometry=prev.geometry(p))
    q.save(p/"check.json",record)


def check_walk(t, xyz):
    """Sanity-check survey samples. Mesh contact and headroom require a separate check."""
    pts = np.asarray(xyz, dtype=float)
    need(pts.ndim == 2 and pts.shape[1] == 3 and len(pts) >= 2 and np.isfinite(pts).all(),
         "walk.json must be a list of finite world [x,y,z] positions")
    need(sh.intersects_xy(sh.box(*t["bounds_xy_m"]), *pts[:, :2].T).all(),
         "Walk outside H04. Use ENU world coordinates")
    need(-.02 <= pts[0,2] <= .25 and abs(pts[-1,2]-6.69) <= .10,
         "Walk must start at the sidewalk and finish on the upper walkway")
    steps = np.diff(pts, axis=0)
    need((np.linalg.norm(steps[:, :2], axis=1) <= 1.001).all() and (np.abs(steps[:,2]) <= .301).all(),
         "Sample each tread and turn, at most 1 m horizontally and 0.30 m vertically per step")


def verify_build(t):
    p=BASE/t["id"]
    data=read(p/"check.json")
    need(data["files"]==sources(t) and data["geometry"]==prev.geometry(p),"Rebuild before release")
    need(read(p/"assignment.json")==t,"Ticket changed")
    if t["code"] == "H04":
        check_walk(t, read(p/"walk.json"))


def release(t,token):
    writable(t,token)
    p=BASE/t["id"]
    verify_build(t)
    check(t)
    note=(p/"review.md").read_text("utf8").strip()
    need(note,"Write review.md first")
    tmp=p/"release.tmp"
    with tmp.open("x",encoding="utf8") as f:
        f.write(note+"\n")
    tmp.rename(p/"ready.md")
    print(t["id"],"ready")


def phase(t):
    job=t["id"]
    if (FINAL/job/"receipt.json").exists():
        return "出图有异常" if read(FINAL/job/"receipt.json")["issues"] else "出图待复核"
    for file,label in (("blocked.md","阻塞"),("ready.md","待渲染"),("check.json","已组装")):
        if (BASE/job/file).exists():
            return label
    return "待交"


def reference_jobs(t):
    # Include each new cell's own evidence as well as its earlier neighbouring views.
    return list(dict.fromkeys([t["id"], *t["ref_jobs"]]))


def supplements():
    return prev.old.supplement(("BD_005", "BD_004", "BD_003"))


def gallery(work):
    OUT.mkdir(parents=True,exist_ok=True)
    extra=supplements()
    page=[prev.old.STYLE.replace("BJ06","BJ08"),
          '<style>section a{width:31%}section img{max-height:260px;object-fit:contain}</style>',
          '<h1>BJ08　道路延伸与接缝验收</h1><nav><a href="prompts.html">复制三份提示词</a>'
          '<a href="../../beijing_city/bj07/index.html">BJ07 验收</a><a href="../../../docs/parallel/BJ08.md">本轮工单</a></nav>',
          '<p>新区使用底图推断。诊断图与原登记街景分开，补拍仅限内部目视核对。'
          '底图 © OpenStreetMap contributors · ODbL</p>']
    count=0
    for role,area in ROLES.items():
        page.append(f"<h2>Agent {role}　{area}</h2>")
        for job,t in work.items():
            if t["agent"]!=role:
                continue
            folder=OUT/job
            folder.mkdir(exist_ok=True)
            q.save(folder/"assignment.json",t)
            page.append(f'<article id="{job}"><h3>{t["code"]} · {job} · {phase(t)}</h3>'
                        f'<a href="{job}/assignment.json">工单 {t["cell"]}</a>　{escape(t["goal"])}')
            for source in t["ref_jobs"]:
                page.append(f'　<a href="../BJ06/{source}/index.html">邻近原图 {source}</a>')
            ready=(FINAL/job/"receipt.json").is_file()
            refs={r["id"]:r for r in t["reference_views"]}
            if t["new_cell"]:
                page.append("<p>新地块 · 无独立登记街景，只展示模型诊断视角。</p>")
            views=([] if t["new_cell"] else read(prev.FINAL/job/"views.json"))+t["diagnostics"]
            for cam in views:
                name=cam["id"]+".png"
                page.append("<section>")
                if cam.get("reference"):
                    ref=refs[cam["reference"]]
                    page.append(prev.image(ROOT/ref["file"],ref["id"]))
                if cam not in t["diagnostics"]:
                    page.append(prev.image(prev.FINAL/job/name,"BJ07 · "+cam["id"]))
                if ready:
                    count+=1
                    page.append(prev.image(FINAL/job/name,"BJ08 · "+cam["id"]))
                page.append("</section>")
            page.append("<section>"+"".join(prev.image(path,escape(label)) for src in reference_jobs(t)
                                           for path,label in extra[src])+"</section></article>")
    (OUT/"index.html").write_text("".join(page)+"</html>","utf8")
    print(count,"rendered views",flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    for cmd in ("status","prepare","claim","finish","build","release","queue","refs"):
        p=sub.add_parser(cmd)
        if cmd in ("claim","finish"):
            p.add_argument("role",type=int,choices=list(ROLES))
        if cmd in ("build","release","refs"):
            p.add_argument("job")
        if cmd in ("build","release","finish","queue"):
            p.add_argument("token")
        if cmd=="queue":
            p.add_argument("--minutes",type=int,default=0)
    a=ap.parse_args()
    work=tickets()
    if a.action=="queue":
        claims.verify(1,a.token)
        need(0<=a.minutes<=480,"0..480 minutes")
        q.INPUT,q.FINAL="bj08","bj08-final"
        q.STATE,q.STOP=q.OUT/"queue-bj08.json",q.OUT/"BJ08.stop"
        with q.one_process():
            q.process(a.minutes,True,tickets=list(work.values()),after_publish=lambda:gallery(work))
            gallery(work)
        return
    if a.action=="prepare":
        prev.prompts("BJ08",OUT)
        gallery(work)
        return
    if a.action=="refs":
        extra=supplements()
        for job in reference_jobs(work[a.job]):
            for path,label in extra[job]:
                print(label,path)
        return
    if a.action=="claim":
        claims.CLAIMS=prev.CLAIMS
        need(claims.state(a.role)=="done","Finish BJ07 first")
    claims.CLAIMS=CLAIMS
    if a.action=="status":
        for role in ROLES:
            print("BJ08",role,claims.state(role),*(t["code"]+"="+phase(t) for t in work.values() if t["agent"]==role))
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
                verify_build(t)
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
        sys.exit("BJ08: "+str(exc).replace("BJ06 Agent","Agent"))
