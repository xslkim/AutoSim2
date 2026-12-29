"""BJ09 isolated diagnostic only. Rebuild proposed offsets outside all release roots."""
from pathlib import Path
import math,sys,ast,subprocess,random,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import beijing_bj09_join as j

OUT=j.DEST/'verification'
BASE=j.DEST
JOBS={"shangdi":"shangdi-five","nanyuan":"nanyuan-brt"}
ORIGINAL=j.package


def build_trial(job):
    import numpy as np
    import beijing_bj09 as b
    from beijing_pack import DistrictIR,_validate
    from beijing_assets.shop_check import inspect
    from beijing_bj09_verify import sections
    t=b.tickets()[job]
    b.verify(t)
    dirs=b.folders(t)
    sys.path[:0]=[str(x) for x in dirs]
    import street
    corridor=OUT.name=='corridor' and job=='nanyuan-brt'
    if corridor:
        saved=street.CX_EAST_SERVICE
        street.CX_EAST_SERVICE=tuple(max(e,m+9.55) if -10566<=y<-10000 else e for e,m,y in zip(saved,street.CX_EAST_MAIN,street.WY_STATIONS))
    import env_traffic
    p=dirs[0]/"landmark.py"
    body=p.read_text("utf-8-sig")
    changes=[]
    out=OUT/job
    out.mkdir(exist_ok=True,parents=True)
    if job=="shangdi-five":
        old="inno = root.child((-13022.5 - ox, 14065.5 - oy, 0.14)"
        new="inno = root.child((-13030.0 - ox, 14082.5 - oy, 0.14)"
        assert body.count(old)==1
        body=body.replace(old,new)
        origin=street.ORIGIN
        parts=["street","landmark","env","traffic"]
        changes.append(dict(old=[-13022.5,14065.5],proposed=[-13030.,14082.5]))
        route=[[-13057.211,14049.503],[-13000,14073.862],[-12970,14086.64]]
    else:
        a=body.index("    east_north_blocks = ")
        z=body.index("    for bx0, bx1, by0, by1",a)
        rows=[[ast.literal_eval(v) for v in item.elts[:4]] for item in ast.parse(body[a:z].strip()).body[0].value.elts]
        segment=body[a:z]
        for x,e,y0,y1,*etc in rows:
            ys=[y0,y1]+[v for v in street.WY_STATIONS if y0<v<y1]
            edge=max(street.interp_cx(street.CX_EAST_SERVICE,y) for y in ys)+street.W_EAST_SERVICE/2
            xnew=max(x,round(edge+5.,3))
            changes.append(dict(y=[y0,y1],current=x,edge=edge,proposed=xnew))
            segment=segment.replace("("+str(x)+", "+str(e)+",","("+str(xnew)+", "+str(e)+",")
        body=body[:a]+segment+body[z:]
        origin=(street.OX,street.OY,0)
        parts=["road","blocks","greenery","traffic"]
        route=[[street.interp_cx(street.CX_EAST_SERVICE,y),y] for y in
               [-10510.,*[v for v in street.WY_STATIONS if -10510<v<-10000],-10000.]]
    if corridor:
        j.save(out/"axis.json",dict(axis=street.CX_EAST_SERVICE,old=saved,main=street.CX_EAST_MAIN,ys=street.WY_STATIONS,
            original=[[street.interp_cx(saved,y),y] for _,y in route]))
    ns=dict(__file__=str(p),__name__="diagnostic_landmark")
    exec(compile(body,str(p),"exec"),ns)
    random.seed(2026)
    np.random.seed(2026)
    ir=DistrictIR("trial_"+job)
    for kind,fn in zip(parts,(street.build_street,ns["build_landmark"],env_traffic.build_env,env_traffic.build_traffic)):
        fn(ir,ir.batch(job+"_"+kind).child(origin,0.))
    _validate(ir,t["bounds_xy_m"])
    ir.write_section(out/"core")
    before=b.read(ORIGINAL(job)/"core/section.json")
    after=b.read(out/"core/section.json")
    for idx in (() if corridor else (0,2,3)):
        with np.load(ORIGINAL(job)/"core"/before["batches"][idx]["file"]) as a, np.load(out/"core"/after["batches"][idx]["file"]) as z:
            assert np.array_equal(a["verts"],z["verts"]),"Unexpected change outside landmark"
    j.save(out/"assignment.json",t)
    j.save(out/"diagnostic.json",dict(changes=changes,route=route,shops=inspect(ir),
                                      remaining=sections(out/"core"),source=j.read(ORIGINAL(job)/"receipt.json")["release"]))
    print("Verified isolated assembly",job,flush=True)


def primary_path():
    node=ast.parse((ROOT/"districts/bj09/fengke/street.py").read_text("utf-8-sig"))
    pts=next(ast.literal_eval(row.value) for row in node.body if isinstance(row,ast.Assign)
             and getattr(row.targets[0],"id","")=="F03_RIGHT_TURN_PATH")
    dense=[]
    for a,b in zip(pts,pts[1:]):
        count=math.ceil(math.dist(a,b)/.20)
        dense.extend([(a[0]+(b[0]-a[0])*i/count,a[1]+(b[1]-a[1])*i/count) for i in range(count)])
    return dense+[pts[-1]]


def detail(group):
    import bpy
    import beijing_pack_preview as renderer
    job=JOBS.get(group)
    data={}
    for trial in ([False,True] if job else [False]):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        for name in j.GROUPS[group]:
            package=OUT/name if trial and name==job else ORIGINAL(name)
            renderer.load_section(scene,package/"core",True)
        if group=="shangdi":
            renderer.load_section(scene,BASE/group/"tower",True)
        for traffic in (True,False):
            if not traffic:
                for o in list(scene.collection.objects):
                    if o.name.endswith("_traffic"):scene.collection.objects.unlink(o)
            graph=bpy.context.evaluated_depsgraph_get()
            label=("trial" if trial else "original")+("_traffic" if traffic else "_fixed")
            if not job:
                j.turn_path=primary_path
                data[label]=j.turn_sweep(scene,graph)
            else:
                path=j.read(OUT/job/"diagnostic.json")["route"]
                if OUT.name=="corridor":
                    if not trial:path=j.read(OUT/job/"axis.json")["original"]
                    for tag,offset in (("_axis",0),("_lane",-1.30)):
                        data[label+tag]=j.check(scene,graph,[(job,[(x+offset,y) for x,y in path],False)])[0]
                else:
                    data[label]=j.check(scene,graph,[(job,path,False)])[0]
    j.save(OUT/(group+"-long.json"),data)
    if not job:return
    j.DEST=OUT
    j.package=lambda n:OUT/n if n==job else ORIGINAL(n)
    d=OUT/group
    d.mkdir(exist_ok=True)
    if group=="shangdi":
        shutil.copytree(BASE/group/"tower",d/"tower",dirs_exist_ok=True)
    j.run(group)


if __name__=="__main__":
    if "--" in sys.argv:
        detail(sys.argv[-1])
    elif len(sys.argv)>1:
        build_trial(sys.argv[1])
    else:
        import beijing_bj09 as b
        OUT.mkdir(parents=True,exist_ok=True)
        with b.q.one_process():
            for job in JOBS.values():
                subprocess.run([sys.executable,"-B",__file__,job],check=True,cwd=ROOT)
            for group in ("waihuan","shangdi","nanyuan"):
                with (OUT/(group+".log")).open("w") as log:
                    subprocess.run([b.q.BLENDER,"-b","--factory-startup","--python-exit-code","1",
                                    "--python",__file__,"--",group],check=True,cwd=ROOT,
                                     stdout=log,stderr=subprocess.STDOUT,timeout=480)
                print(group,"complete",flush=True)
