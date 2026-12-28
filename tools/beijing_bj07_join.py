"""Inspect paired BJ07 core meshes at their common grid line. No preview context or UE."""
from pathlib import Path
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ROOT / "outputs/beijing_local/versions"
SRC = VERSIONS / "bj07"
DEST = ROOT / "outputs/beijing_city/bj07"
GROUPS = {"shangdi": ("shangdi-info", "shangdi-five", "north"),
          "nanyuan": ("nanyuan-brt", "nanyuan-heyi", "south"),
          "waihuan": ("fengke", "fengtai-abp", "west")}


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), "utf8")


def prepare():
    from beijing_bj06_join.seams import audit
    import beijing_bj07 as b
    from beijing_pack import DistrictIR
    import subprocess
    DEST.mkdir(parents=True, exist_ok=True)
    t = b.tickets()
    data = audit(SRC)
    save(DEST/"seams.json", data)
    with b.q.one_process():
        for name,(a,other,edge) in GROUPS.items():
            for job in (a,other):
                src = SRC/job
                check = read(src/"check.json")
                receipt = read(b.FINAL/job/"receipt.json")
                if (check["files"] != b.fingerprint(t[job]) or check["geometry"] != b.geometry(src)
                        or receipt["release"] != b.q.digest(src,b.q.files(src)) or receipt["issues"]
                        or read(src/"ports.json") != read(b.old.BASE/job/"ports.json")):
                    raise ValueError("Changed handoff: "+job)
            folder=DEST/name
            folder.mkdir(exist_ok=True)
            if name=="shangdi":
                sys.path.insert(0, str(ROOT/"districts/bj07/shangdi-info"))
                from shichuang_tower import build_shichuang_complex_world
                ir = DistrictIR("shichuang_unique")
                build_shichuang_complex_world(ir, ir.batch("single_shichuang"))
                ir.write_section(folder/"tower")
            with (folder/"blender.log").open("w") as log:
                subprocess.run([b.q.BLENDER,"-b","--factory-startup","--python-exit-code","1",
                                "--python",Path(__file__).resolve(),"--",name],cwd=ROOT,
                               stdout=log,stderr=subprocess.STDOUT,check=True,timeout=600)
            print(name,[(r["port"],r["bad_ground"],r["obstacles"]) for r in read(folder/"check.json")["runs"]],flush=True)


def run(name):
    import bpy
    from mathutils import Vector
    sys.path.insert(0, str(ROOT/"tools"))
    import beijing_pack_preview as renderer
    a,b,edge = GROUPS[name]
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
    renderer.setup_light(scene,a)
    renderer.aerial_perspective(scene)
    for job in (a,b):
        renderer.load_section(scene,SRC/job/"core",True)
    if name=="shangdi":
        renderer.load_section(scene,folder/"tower",True)
    # Keep the actual traffic for the pictures and the occupied-route check.
    # Repeat on the identical test lines after unlinking only traffic batches.
    runs,views=probe(bpy.context.evaluated_depsgraph_get(),name,a,edge)
    traffic=[obj for obj in scene.collection.objects if obj.name.endswith("_traffic")]
    if len(traffic)!=2:
        raise ValueError([obj.name for obj in scene.collection.objects])
    for obj in traffic:
        scene.collection.objects.unlink(obj)
    fixed,_=probe(bpy.context.evaluated_depsgraph_get(),name,a,edge)
    for obj in traffic:
        scene.collection.objects.link(obj)
    save(folder/"check.json",dict(jobs=[a,b],context=False,UE=False,runs=runs,
                                   fixed=fixed,device=device))
    camera=bpy.data.cameras.new("Driver")
    camera.sensor_fit="HORIZONTAL"
    camera.clip_end=1600
    camera.angle=math.radians(82)
    obj=bpy.data.objects.new("Driver",camera)
    scene.collection.objects.link(obj)
    scene.camera=obj
    scene.render.resolution_x=1440
    scene.render.resolution_y=810
    for i,(eye,forward) in enumerate(views):
        obj.location=eye
        obj.rotation_euler=(forward+Vector((0,0,-.035))).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str(folder/f"drive-{i}.png")
        bpy.ops.render.render(write_still=True)


def probe(graph,name,a,edge):
    import bpy
    from mathutils import Vector
    scene=bpy.context.scene
    runs,views=[],[]
    for p in read(SRC/a/"ports.json"):
        if p["edge"]!=edge or not p["xy_m"]:
            continue
        for add in ([0,180] if name=="waihuan" else [0]):
            az=math.radians(p["bearing_deg"]+add)
            forward=Vector((math.sin(az),math.cos(az),0))
            right=Vector((forward.y,-forward.x,0))
            offset=1.8 if name=="waihuan" else 0
            center=Vector((*p["xy_m"],0))+offset*right
            # Straight, local 20 m test only. No extrapolation into other blocks.
            obstacles=[]
            problems=[]
            for across in (-1.05,-.8,0,.8,1.05):
                start=center+right*across-10*forward
                for n in range(81):
                    o=start+forward*(n*.25)+Vector((0,0,.3))
                    hit=scene.ray_cast(graph,o,Vector((0,0,-1)),distance=.6)
                    if not hit[0] or abs(hit[1].z)>.04:
                        problems.append([n*.25-10,across,hit[4].name if hit[0] else "gap",hit[1].z if hit[0] else None])
                for z in (.18,.78,1.88):
                    hit=scene.ray_cast(graph,start+Vector((0,0,z)),forward,distance=20)
                    if hit[0]:
                        obstacles.append([hit[4].name,across,z,list(hit[1])])
            runs.append(dict(port=p["id"],bearing=(p["bearing_deg"]+add)%360,ground=405,clearance=15,
                            bad_ground=len(problems),obstacles=len(obstacles),details=problems[:8]+obstacles))
            if "service" not in p["id"]:
                views.append((center-13*forward+Vector((0,0,1.64)),forward))
    return runs,views


if __name__=="__main__":
    if "--" in sys.argv:
        run(sys.argv[sys.argv.index("--")+1])
    else:
        prepare()
