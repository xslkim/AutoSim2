"""Blender 4.2 background. Joint inspection of Huacai and the Wangjing North Rd intersection."""
import bpy
from mathutils import Vector
from pathlib import Path
import argparse
import math
import json
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_pack_preview as renderer

ROOT=renderer.ROOT
BASE=ROOT/"outputs/beijing_city/huacai"


def cast(scene,trial):
    graph=bpy.context.evaluated_depsgraph_get()
    start,end=trial["route_y"]
    x=trial["drive_x"]
    # Five wheel/centre lines below and three front-envelope heights above.
    ground_tests=clearance_tests=0
    issues=[]
    heights=[]
    for offset in (-1.05,-.8,0.,.8,1.05):
        for i in range(int(round((end-start)*4))+1):
            y=start+i/4
            origin=Vector((x+offset,y,.25))
            result=scene.ray_cast(graph,origin,Vector((0,0,-1)),distance=.65)
            ground_tests+=1
            if not result[0] or abs(result[1].z)>.04:
                issues.append(["road",x+offset,y,result[4].name if result[0] else "open"])
            else:
                heights.append(result[1].z)
        for z in (.18,.78,1.88):
            start_at=Vector((x+offset,start,z))
            collision=scene.ray_cast(graph,start_at,Vector((0,1,0)),distance=end-start)
            clearance_tests+=1
            if collision[0]:
                issues.append(["obstacle",*collision[1],collision[4].name])
    for xoff in (-1.05,0.,1.05):
        for y in (10997.89,10997.9,10997.91,10999.99,11000.,11000.01):
            ground_tests+=1
            hit=scene.ray_cast(graph,Vector((x+xoff,y,.25)),Vector((0,0,-1)),distance=.4)
            if not hit[0] or abs(hit[1].z)>.04:
                issues.append(["joint",x+xoff,y])
    return dict(ground=ground_tests,clearance=clearance_tests,issues=issues[:40],
                count=len(issues),min_z=min(heights,default=None),max_z=max(heights,default=None),
                test="static mesh rays only",ue=False)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--clip",action="store_true")
    p.add_argument("--count",type=int,default=144)
    p.add_argument("--draft",action="store_true")
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scenes=json.loads((BASE/"views.json").read_bytes())
    trial=json.loads((BASE/"trial.json").read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    renderer.enable_gpu_optix(scene)
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.render.resolution_percentage=100
    scene.render.use_persistent_data=True
    scene.cycles.seed=2026
    scene.cycles.samples=5 if args.clip else 8 if args.draft else 32
    scene.cycles.max_bounces=3 if args.clip else 6
    scene.cycles.sample_clamp_indirect=4
    scene.cycles.use_denoising=True
    scene.cycles.transparent_max_bounces=8
    renderer.setup_light(scene)
    renderer.aerial_perspective(scene)
    # The original context preview strip intentionally stays unloaded.
    south=ROOT/"outputs/beijing_local/versions/bj04-c-final/wj-huacai"
    assert json.loads((south/"receipt.json").read_bytes())["release"]==trial["source"]
    renderer.load_section(scene,south/"core",True)
    renderer.load_section(scene,BASE/"north",True)
    camera=bpy.data.cameras.new("Driving")
    camera.sensor_fit="HORIZONTAL"
    camera.clip_end=1800
    obj=bpy.data.objects.new("Camera",camera)
    scene.collection.objects.link(obj)
    scene.camera=obj
    result=cast(scene,trial)
    result["views"]=renderer.coverage(scene,scenes)
    renderer.load_section(scene,BASE/"horizon",True,preview=True)
    print(result,flush=True)
    (BASE/"checks.json").write_text(json.dumps(result,indent=2),"utf8")
    width=896 if args.clip else 960 if args.draft else 1920
    out=BASE/("frames" if args.clip else "draft" if args.draft else "still")
    out.mkdir(parents=True,exist_ok=True)
    if args.clip:
        if result["count"]:
            raise ValueError("Resolve drive path before animation")
        scenes=[]
        x=trial["drive_x"]
        start,end=trial["route_y"]
        for i in range(args.count):
            y=start+(end-start)*i/(args.count-1)
            scenes.append(dict(eye=[x,y,1.65],target=[x,y+55,3.45],hfov=84,id=f"frame_{i:04}"))
    t=time.monotonic()
    for shot in scenes:
        scene.render.resolution_x=width
        w,h=shot.get("frame_wh",(16,9))
        scene.render.resolution_y=round(width*h/w)
        camera.angle=math.radians(shot["hfov"])
        obj.location=Vector(shot["eye"])
        obj.rotation_euler=(Vector(shot["target"])-obj.location).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str(out/(shot["id"]+".png"))
        bpy.ops.render.render(write_still=True)
    (out/"render.json").write_text(json.dumps(dict(width=width,cams=scenes,samples=scene.cycles.samples,
                                  render_s=round(time.monotonic()-t,2)),indent=2),"utf8")


if __name__=="__main__":
    main()
