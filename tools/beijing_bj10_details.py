"""Local independent diagnostic cameras. Read signed IR, never replace a handoff."""
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
DEST = ROOT/"outputs/beijing_city/bj10/diagnostic"
CAMERAS = {
    # Estimated public-road positions, using the headings of BD_007 C10-HC.
    # Never insert these two auxiliary viewpoints into the release camera list.
    "joy-north":[
        ("C10-HC-F",(4700.,1556.,2.5),(4739.93,1525.91,10.42)),
        ("C10-HC-R",(4860.,1562.,2.5),(4833.50,1519.60,6.87))],
    "shangdi-hub":[
        ("H06-rail",(-12775.0,14233.0,3.8),(-12769.2,14237.5,.72)),
        ("H06-rail2",(-12758.,14224.,4.),(-12762.5,14215.,.75))],
    "fengke":[("F03-rail",(-14125.,-9397.,4.),(-14119.5,-9388.5,1.0))],
    "fengtai-abp":[
        ("F04-lobby",(-15150.,-9812.,3.25),(-15149.,-9803.,1.1)),
        ("F04-gate",(-15041.,-9882.,2.45),(-15044.,-9890.,1.0))],
}


def render(job):
    import bpy
    from mathutils import Vector
    import beijing_pack_preview as renderer
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    renderer.enable_gpu_optix(scene)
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
    source_job="joy-pilot" if job=="joy-north" else job
    renderer.setup_light(scene,source_job)
    renderer.aerial_perspective(scene)
    trial=job=='joy-pilot'
    folder=DEST/'trial' if trial else ROOT/'outputs/beijing_local/versions/bj10-final'/source_job
    renderer.load_section(scene,folder/"core",True)
    if source_job=="joy-pilot":
        renderer.load_section(scene,folder/"context",True,preview=True)
    camera=bpy.data.cameras.new("Observer")
    camera.sensor_fit="HORIZONTAL"
    camera.clip_end=1600
    camera.angle=math.radians(82 if source_job=="joy-pilot" else 66)
    obj=bpy.data.objects.new("Observer",camera)
    scene.collection.objects.link(obj)
    scene.camera=obj
    scene.render.resolution_x=1440
    scene.render.resolution_y=810
    views=CAMERAS.get(job)
    if trial:
        views=[("C10-"+v["id"],v["eye"],v["target"]) for v in json.loads((folder/"views.json").read_bytes())]
    for key,eye,target in views:
        obj.location=Vector(eye)
        obj.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str(DEST/(key+".png"))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    if "--" in sys.argv:
        render(sys.argv[sys.argv.index("--")+1])
    else:
        import beijing_bj10 as b
        DEST.mkdir(exist_ok=True,parents=True)
        with b.q.one_process():
            for j in sys.argv[1:] or list(CAMERAS):
                if j in CAMERAS:
                    source_job=b.PILOT if j=="joy-north" else j
                    folder=b.FINAL/source_job
                    b.verify(b.tickets()[source_job])
                    b.need(b.q.digest(folder,b.q.files(folder))==b.read(folder/"receipt.json")["release"],j)
                else:
                    b.need(j=='joy-pilot' and (DEST/'trial/views.json').exists(),"Unknown or missing trial")
                print(j,flush=True)
                with (DEST/(j+'.log')).open("w") as log:
                    subprocess.run([b.q.BLENDER,"-b","--factory-startup","--python-exit-code","1",
                                    "--python",Path(__file__).resolve(),"--",j],cwd=ROOT,stdout=log,
                                   stderr=subprocess.STDOUT,check=True,timeout=300)
