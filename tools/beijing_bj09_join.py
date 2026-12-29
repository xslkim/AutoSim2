"""BJ09 joined scene audit. Only the new results directory can be written."""
from pathlib import Path
import math
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from beijing_bj08_join import read,save,probes,check,GROUPS,EXTRA,SRC

DEST=ROOT/"outputs/beijing_city/bj09"


def package(job):
    return SRC/("bj07-final" if job=="nanyuan-heyi" else "bj09-final")/job


def turn_path():
    # World XY of a test rear axle, from the eastbound right lane into the southbound service road.
    pts=[(-14154+i*.25,-9891.50) for i in range(75)]
    for i in range(1,73):
        a=math.pi*.5*i/72
        pts.append((-14135.5+10.28*math.sin(a),-9891.50-10.28*(1-math.cos(a))))
    pts.extend([(-14125.22+.085*i*.25,-9901.78-.25*i) for i in range(1,74)])
    return pts


def turn_sweep(scene,graph):
    from mathutils import Vector
    path=turn_path()
    road,objects=[],[]
    scans=0
    for n,(x,y) in enumerate(path):
        prev=Vector(path[max(0,n-1)])
        nex=Vector(path[min(len(path)-1,n+1)])
        dx,dy=(nex-prev).normalized()
        for along in (-1,0,1.35,2.70,3.60):
            cx=x+along*dx
            cy=y+along*dy
            for side in (-1.05,0,1.05):
                ox,oy=cx+side*dy,cy-side*dx
                hit=scene.ray_cast(graph,(ox,oy,.30),(0,0,-1),distance=.6)
                if not hit[0] or abs(hit[1].z)>.04:
                    road.append([n,round(ox,3),round(oy,3),hit[4].name if hit[0] else "gap"])
            for z in (.22,.8,1.55,1.85):
                h=scene.ray_cast(graph,(cx-1.05*dy,cy+1.05*dx,z),(dy,-dx,0),distance=2.1)
                if h[0]:
                    objects.append([n,h[4].name,*[round(v,3) for v in h[1]]])
            scans+=1
    pole=scene.ray_cast(graph,(-14135.5,-9894.303,2.5),(0,0,-1),distance=2.1)
    return dict(samples=len(path),ground=3*scans,body=4*scans,bad=len(road),hits=len(objects),
                old_pole=pole[4].name if pole[0] else None,examples=road[:8],obstacles=objects[:8])


def walk(scene,graph):
    from mathutils import Vector
    points=read(SRC/"bj09/fushi-brt/walk.json")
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
    turns=turn_sweep(scene,graph) if name=="waihuan" else None
    walking=walk(scene,graph) if name=="fushi" else None
    traffic=[o for o in scene.collection.objects if o.name.endswith("_traffic")]
    if len(traffic)!=len(jobs):
        raise ValueError([o.name for o in scene.collection.objects])
    for o in traffic:scene.collection.objects.unlink(o)
    fixed=check(scene,bpy.context.evaluated_depsgraph_get(),paths)
    static_turn=turn_sweep(scene,bpy.context.evaluated_depsgraph_get()) if name=="waihuan" else None
    for o in traffic:scene.collection.objects.link(o)
    save(folder/"check.json",dict(jobs=jobs,context=False,UE=False,runs=runs,fixed=fixed,walk=walking,device=device,turn=turns,static_turn=static_turn))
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
    import beijing_bj09 as b
    import subprocess
    work=b.tickets()
    with b.q.one_process():
        for name in groups:
            folder=DEST/name
            folder.mkdir(parents=True,exist_ok=True)
            hashes={}
            for job in GROUPS[name]:
                src=(b.BASE if job in work else b.old.prev.BASE)/job
                if job in work:b.verify(work[job])
                dst=package(job)
                r=read(dst/"receipt.json")
                if r["issues"] or not all(b.q.digest(p,b.q.files(p))==r["release"] for p in (src,dst)):
                    raise ValueError("Handoff changed: "+job)
                hashes[job]=r["release"]
            if (folder/"sources.json").is_file() and read(folder/"sources.json")==hashes and (folder/"check.json").is_file() and all((folder/(key+".png")).is_file() for key,*_ in [*probes(GROUPS[name]),*EXTRA.get(name,[])]):
                continue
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
        names=sys.argv[1:] or list(GROUPS)
        if any(n not in GROUPS for n in names):sys.exit("Expected valid group names")
        prepare(names)
