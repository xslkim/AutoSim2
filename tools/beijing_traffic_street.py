"""Render the BJ13 polish05 street mesh and real, baked short performances together.
Run in Blender 4.2 with -- PLAN.json (preview|full) [shot id ...].
Never read the grey test floor or resave the source files. A plan uses ENU metres.
"""
import json
import math
import re
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "outputs/beijing_polish/05/agent1"
TRACKS = BASE / "traffic-library/tracks"
SHOW = ROOT / "outputs/beijing_show/polish05/agent1/street-film"
sys.path.insert(0, str(BASE / "tools"))
from render import setup, renderer, light
import r5

def read(path):
    return json.loads(path.read_bytes())

def load_performance(scene, code):
    metadata = read(TRACKS / (code + ".json"))
    origin = Vector((*metadata["camera"]["eye"][:2], 0))
    expected = {row["id"] for row in metadata["tracks"]}
    assert len(expected) == len(metadata["tracks"])
    with bpy.data.libraries.load(str(TRACKS / (code + ".blend")), link=False) as (src, dst):
        dst.objects = list(src.objects)
    linked = set()
    for obj in dst.objects:
        if obj is None:
            continue
        parent = obj
        while parent.parent is not None:
            parent = parent.parent
        if parent.name not in expected:
            continue
        if obj.type in {"LIGHT", "CAMERA"}:
            raise ValueError(obj.name)
        scene.collection.objects.link(obj)
        linked.add(parent.name)
    if linked != expected:
        raise ValueError("Missing actors: " + str(expected - linked))
    return origin, len(expected)

def prepare(shot, width, samples):
    code = shot["code"]
    scene, device = setup(samples)
    scene.render.fps = 24
    scene.render.resolution_x = width
    scene.render.resolution_y = width * 9 // 16
    scene.cycles.use_animated_seed = False
    scene.cycles.denoiser = "OPTIX" if "OPTIX" in str(device).upper() else "OPENIMAGEDENOISE"
    scene.cycles.seed = 1313
    scene.render.use_persistent_data = True
    for part in r5.paths(code, "after"):
        renderer.load_section(scene, part, True, preview=part.name == "context")
    buildings = [x for x in scene.objects if x.type == "MESH"]
    if shot.get("dynamic"):
        old = [x for x in buildings if x.name.endswith("_traffic")]
        assert len(old) == 1, old
        scene.collection.objects.unlink(old[0])
        buildings.remove(old[0])
        origin, count = load_performance(scene, code)
    else:
        origin, count = Vector((*shot["eye"][:2], 0)), 0
    for ob in buildings:
        ob.location -= origin
    bpy.ops.mesh.primitive_plane_add(size=16000, location=(0, 0, -.44))
    ground = bpy.context.object
    ground.name = "Distant ground"
    mat = bpy.data.materials.new("Distant ground")
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (.165, .17, .15, 1.)
    ground.data.materials.append(mat)
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.sensor_fit = "HORIZONTAL"
    camera.data.clip_end = 10000
    camera.data.clip_start = .06
    camera.data.angle = math.radians(shot["hfov"])
    light(scene, dict(id=shot["id"], sun=161, alt=29, ev=0))
    scene.render.image_settings.file_format = "PNG"
    return scene, origin, count, str(device)

def render(plan, mode, keys):
    assert mode in {"preview", "full"}
    assert {s["code"] for s in plan["shots"]} <= set(r5.JOBS)
    width, samples = (720, 4) if mode == "preview" else (plan["width"], plan["samples"])
    for shot in plan["shots"]:
        name = shot["id"]
        if keys and name not in keys:
            continue
        assert re.fullmatch("[A-Za-z0-9_-]+", name)
        dest = SHOW / mode / name
        dest.mkdir(parents=True, exist_ok=True)
        n = int(shot["frames"])
        start = time.monotonic()
        sc, origin, count, device = prepare(shot, width, samples)
        cam = sc.camera
        record = []
        eye = Vector(shot["eye"]) - origin
        delta = Vector(shot["travel"])
        look = Vector(shot["target"]) - origin - eye
        finish = Vector(shot.get("end_target", Vector(shot["target"]) + delta)) - origin - (eye + delta)
        for i in ([0, n // 2, n - 1] if mode == "preview" else range(n)):
            t = i / (n - 1)
            frame = 1. + t * 36.
            sc.frame_set(int(frame), subframe=frame - int(frame))
            cam.location = eye + delta * t
            cam.rotation_euler = look.lerp(finish, t).to_track_quat("-Z", "Y").to_euler()
            file = dest / f"{i:04d}.png"
            sc.render.filepath = str(file)
            bpy.context.view_layer.update()
            # Check the immediate forward sightline at the actual rendered time.
            hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam.location,
                              look.lerp(finish, t).normalized(), distance=2.0)
            record.append({"frame": i, "clip_frame": frame, "near": hit[4].name if hit[0] else None})
            if hit[0] and mode == "full":
                raise RuntimeError(f"Close obstruction {name} at {i}: {hit[4].name}")
            bpy.ops.render.render(write_still=True)
        (dest / "capture.json").write_text(json.dumps(dict(shot=shot, origin=list(origin),
            samples=samples, width=width, actors=count, device=device, frames=record,
            seconds=round(time.monotonic() - start, 2)), ensure_ascii=False, indent=2), "utf8")
        print("STREET", name, count, device, round(time.monotonic() - start, 2), flush=True)

if __name__ == "__main__":
    spec, mode, *keys = sys.argv[sys.argv.index("--")+1:]
    render(read(Path(spec)), mode, keys)

