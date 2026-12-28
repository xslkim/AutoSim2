"""BJ08 joined cores. Blender ray inspection, with/without traffic. Does not edit model handoffs."""
import sys, math, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"outputs/beijing_local/versions"
DEST=ROOT/"outputs/beijing_city/bj08"
# Approximate viewpoints, for qualitative comparison only. No photo registration.
EXTRA={"shangdi":[("H06-QH",-12784,14257,38.5),("H06-CY",-12899,14117,277)],
       "jinchan":[("C14-JB",3213,-4948,1),("C13-JN",3212,-5315,355)],
       "nanyuan":[("F06-JJ",-5189,-9889,8),("F06-BF",-5200,-9590,354)],
       "waihuan":[("F03-WH",-14149,-9889,110)],
       "fushi":[("H04-PT",-18092,1666,92)]}
GROUPS={"shangdi":("shangdi-info","shangdi-five","shangdi-hub"),
        "jinchan":("jinchan","jinchan-north"),
        "nanyuan":("nanyuan-heyi","nanyuan-brt","nanyuan-north"),
        "waihuan":("fengke","fengtai-abp"), "fushi":("fushi-brt",), "taiyang":("taiyanggong",)}
def read(path):
    return json.loads(path.read_bytes())

def save(path,data):
    path.write_text(json.dumps(data,indent=1,ensure_ascii=False),"utf8")

def package(job):
    return SRC/("bj07-final" if job=="nanyuan-heyi" else "bj08-final")/job

def probes(jobs):
    cfg=read(ROOT/"configs/beijing_bj08.json")
    codes={j["code"] for j in cfg["jobs"] if j["id"] in jobs}
    lines=[]
    for s in cfg["seams"]:
        if {s["a"],s["b"]}<=codes:
            for key,c,angle,width,way in s["lanes"]:
                xy=[s["at"],c] if s["axis"]=="x" else [c,s["at"]]
                lines.append((key,xy,angle,width,0))
    for j,edge in [("shangdi-info","north"),("nanyuan-brt","south"),("fengke","west")]:
        if j in jobs:
            for p in read(SRC/"bj07"/j/"ports.json"):
                if p["edge"]!=edge or p["xy_m"] is None:continue
                for a in ([0,180] if j=="fengke" else [0]):
                    lines.append((p["id"]+("-E" if a else ""),p["xy_m"],(p["bearing_deg"]+a)%360,
                                  p["width_m"],1.8 if j=="fengke" else 0))
    return lines

def check(scene,graph,paths):
    from mathutils import Vector
    result=[]
    for key,pts,seam in paths:
        row=dict(id=key,seam=seam,ground=0,bad=0,body=0,hits=0,examples=[],length=0,obstructions=[])
        for a,b in zip(pts,pts[1:]):
            a,b=Vector((*a,0.)),Vector((*b,0.))
            forward=(b-a).normalized()
            length=(b-a).length
            row["length"]+=length
            right=Vector((forward.y,-forward.x,0))
            n=math.ceil(length/(.25 if seam else .5))
            for across in (-1.05,-.8,0,.8,1.05):
                start=a+right*across
                for k in range(n+1):
                    o=start+forward*(k*length/n)+Vector((0,0,.30))
                    hit=scene.ray_cast(graph,o,(0,0,-1),distance=.6)
                    row["ground"]+=1
                    if not hit[0] or abs(hit[1].z)>.04:
                        row["bad"]+=1
                        if len(row["examples"])<8:
                            row["examples"].append([round(o.x,3),round(o.y,3),hit[4].name if hit[0] else "gap",
                                                     round(hit[1].z,4) if hit[0] else None])
                for z in (.18,.78,1.88):
                    row["body"]+=1
                    h=scene.ray_cast(graph,start+Vector((0,0,z)),forward,distance=length)
                    if h[0]:
                        row["hits"]+=1
                        row["obstructions"].append([h[4].name,round(h[1].x,3),round(h[1].y,3),z])
        result.append(row)
    return result

def walk(scene,graph):
    from mathutils import Vector
    points=read(SRC/"bj08/fushi-brt/walk.json")
    rows=[]
    for first,last in zip(points,points[1:]):
        a,b=Vector(first),Vector(last)
        right=Vector((b.y-a.y,a.x-b.x,0)).normalized()
        n=max(1,math.ceil((b-a).length/.10))
        for k in range(n):
            for shift in (-.3,0,.3):
                p=a.lerp(b,k/n)+shift*right
                h=scene.ray_cast(graph,p+Vector((0,0,.32)),(0,0,-1),distance=.64)
                head=scene.ray_cast(graph,p+Vector((0,0,.13)),(0,0,1),distance=1.87)
                rows.append(dict(p=list(p),side=shift,dz=h[1].z-p.z if h[0] else None,
                                 blocked=head[4].name if head[0] else None))
    errors=[r for r in rows if r["dz"] is None or abs(r["dz"])>.10 or r["blocked"]]
    return dict(count=len(rows),bad=len(errors),mid_bad=sum(r["side"]==0 for r in errors),errors=errors)

def run(name):
    import bpy
    from mathutils import Vector
    sys.path.insert(0,str(ROOT/"tools"))
    import beijing_pack_preview as renderer
    jobs=GROUPS[name]
    folder=DEST/name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    device=renderer.enable_gpu_optix(scene)
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.render.resolution_percentage=100
    scene.render.use_persistent_data=True
    scene.cycles.seed=2026
    scene.cycles.samples=16
    scene.cycles.max_bounces=5
    scene.cycles.sample_clamp_indirect=4
    scene.cycles.use_denoising=True
    scene.cycles.transparent_max_bounces=8
    renderer.setup_light(scene,jobs[0])
    renderer.aerial_perspective(scene)
    for job in jobs:
        renderer.load_section(scene,package(job)/"core",True)
    if name=="shangdi":
        renderer.load_section(scene,folder/"tower",True)
    paths,views=[],[]
    for key,xy,angle,width,offset in probes(jobs):
        az=math.radians(angle)
        forward=Vector((math.sin(az),math.cos(az),0))
        center=Vector((*xy,0))+offset*Vector((forward.y,-forward.x,0))
        paths.append((key,[list((center+i*forward).xy) for i in (-10,10)],True))
        views.append((key,center-13*forward+Vector((0,0,1.64)),forward))
    for job in jobs:
        for i,pts in enumerate(read(package(job)/"assignment.json").get("paths",[])):
            paths.append((job+"-"+str(i+1),pts,False))
    graph=bpy.context.evaluated_depsgraph_get()
    runs=check(scene,graph,paths)
    walking=walk(scene,graph) if name=="fushi" else None
    traffic=[o for o in scene.collection.objects if o.name.endswith("_traffic")]
    if len(traffic)!=len(jobs):
        raise ValueError([o.name for o in scene.collection.objects])
    for o in traffic:scene.collection.objects.unlink(o)
    fixed=check(scene,bpy.context.evaluated_depsgraph_get(),paths)
    for o in traffic:scene.collection.objects.link(o)
    save(folder/"check.json",dict(jobs=jobs,context=False,UE=False,runs=runs,fixed=fixed,walk=walking,device=device))
    camera=bpy.data.cameras.new("Driver")
    camera.sensor_fit="HORIZONTAL"
    camera.clip_end=1600
    camera.angle=math.radians(82)
    obj=bpy.data.objects.new("Driver",camera)
    scene.collection.objects.link(obj)
    scene.camera=obj
    scene.render.resolution_x=1440
    scene.render.resolution_y=810
    if "--extra-only" in sys.argv:views=[]
    for key,x,y,deg in EXTRA.get(name,[]):
        az=math.radians(deg)
        views.append((key,Vector((x,y,2.5)),Vector((math.sin(az),math.cos(az),0))))
    for key,eye,forward in views:
        obj.location=eye
        obj.rotation_euler=(forward+Vector((0,0,-.035))).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str(folder/(key+".png"))
        bpy.ops.render.render(write_still=True)

def prepare(groups):
    import beijing_bj08 as b
    import subprocess
    work=b.tickets()
    with b.q.one_process():
        for name in groups:
            folder=DEST/name
            folder.mkdir(parents=True,exist_ok=True)
            hashes={}
            for job in GROUPS[name]:
                src=(b.BASE if job in work else b.prev.BASE)/job
                if job in work:b.verify_build(work[job])
                dst=package(job)
                r=read(dst/"receipt.json")
                if r["issues"] or not all(b.q.digest(p,b.q.files(p))==r["release"] for p in (src,dst)):
                    raise ValueError("Handoff changed: "+job)
                hashes[job]=r["release"]
            if name=="shangdi":
                from beijing_pack import DistrictIR
                sys.path.insert(0,str(ROOT/"districts/bj07/shangdi-info"))
                from shichuang_tower import build_shichuang_complex_world
                ir=DistrictIR("shichuang_unique")
                build_shichuang_complex_world(ir,ir.batch("single_shichuang"))
                ir.write_section(folder/"tower")
            print("running",name,flush=True)
            with (folder/"blender.log").open("w") as log:
                subprocess.run([b.q.BLENDER,"-b","--factory-startup","--python-exit-code","1","--python",
                                Path(__file__).resolve(),"--",name]+(["--extra-only"] if "--extra-only" in sys.argv else []),cwd=ROOT,stdout=log,
                               stderr=subprocess.STDOUT,check=True,timeout=600)
            save(folder/"sources.json",hashes)
            print(name,"finished",flush=True)

if __name__=="__main__":
    if "--" in sys.argv:
        run(sys.argv[sys.argv.index("--")+1])
    else:
        prepare([n for n in sys.argv[1:] if n!="--extra-only"] or list(GROUPS))
