"""D01 Fengke Road moving-traffic proof. Run from the host with Python -B.

Build a tiny vertex cache for moving actors on the host, load the DistrictIR
scene once in Blender and change only the animated meshes. A fixed camera and
a fixed Cycles seed make it easy to compare the result to the D01 still.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from beijing_show import OUT, ROOT, read, sections, shots

FPS, FRAMES = 24, 36
W, H, SAMPLES = 1280, 720, 12
TIMES = (np.arange(FRAMES) - FRAMES//2)/FPS
SHOT = "D01"


def inputs():
    view = next(v for v in shots() if v["id"] == SHOT)
    parts = sections(view["job"])
    if not any(p.parent.name == "ego" for p in parts):
        raise FileNotFoundError("Missing D01 camera vehicle")
    moving, = [p for p in parts if p.parent.name == "actors"]
    data = read(moving/"tracks.json")
    if (data["job"] != view["job"] or TIMES[0] < data["seconds"][0]
            or TIMES[-1] > data["seconds"][-1]):
        raise ValueError("Incompatible camera or unchecked time range")
    return view, parts, moving, data


def _pose(row, t, traffic):
    from beijing_show_actors import actor, DistrictIR
    ir = DistrictIR("motion")
    actor(ir, traffic.palette(ir, "BJShow_T_"), row, t)
    ir.buffers[0].flush_texts()
    return np.asarray(ir.buffers[0].verts, dtype="f4").reshape(-1, 3).copy()


def motion(row, original):
    # Only the host imports DistrictIR, GEOS and the font stack.
    from beijing_assets import traffic
    from beijing_show_actors import ENVELOPE
    from unittest.mock import patch

    # Identify the actual wheel vertices via their builder calls. This avoids
    # rotating nearby fenders, brake lights, fork legs or the rider's feet.
    wheels = []
    original_car, original_cycle = traffic._wheels, traffic._cycle_wheel

    def car_wheels(scope, m, axles, w, r, bus):
        start = scope.buf.num_verts
        original_car(scope, m, axles, w, r, bus)
        wheels.append((slice(start,scope.buf.num_verts), [-a for a in axles], r-.005, True))

    def cycle_wheel(scope, m, y, radius, thickness, electric):
        start = scope.buf.num_verts
        original_cycle(scope, m, y, radius, thickness, electric)
        wheels.append((slice(start,scope.buf.num_verts), [-y], radius, False))

    with patch.object(traffic, "_wheels", car_wheels), patch.object(traffic, "_cycle_wheel", cycle_wheel):
        reference = _pose(row, 0., traffic)
    if not np.array_equal(reference, original):
        raise ValueError("Track and actor section differ for " + row["id"])
    if bool(wheels) != (row["kind"] != "walk"):
        raise ValueError("Unexpected actor geometry for " + row["id"])

    c, s = math.cos(row["yaw_rad"]), math.sin(row["yaw_rad"])
    basis = np.array([[c,s,0],[-s,c,0],[0,0,1.]])
    anchor = np.asarray(row["position"])
    velocity = np.asarray(row["velocity"])
    speed = np.linalg.norm(velocity)
    local = (reference-anchor)@basis.T
    frames = np.empty((FRAMES,*original.shape), dtype="f4")
    for index,t in enumerate(TIMES):
        xyz = anchor+t*velocity
        if row["kind"] == "walk":
            # The library changes hip/knee positions, stride and opposite arm
            # swing. Lift the advancing shoe in phase, leaving the other planted.
            q = (_pose(row, t, traffic)-xyz)@basis.T
            k = row["style"]
            phase = k*1.7217+t*2*math.pi*speed/1.03
            lead = 1 if k % 2 else -1
            swing = np.maximum(0., -np.sign(q[:,1])*lead*math.cos(phase))
            q[:,2] += .063*swing**2*np.clip((.72-q[:,2])/.57,0.,1.)
        else:
            q = local.copy()
            for span, axles, radius, car in wheels:
                p = q[span]
                axle = np.asarray(axles)
                hub = axle[np.abs(p[:,0,None]-axle).argmin(axis=1)]
                angle = speed*t/radius
                cs, sn = math.cos(angle), math.sin(angle)
                dx, dz = p[:,0]-hub, p[:,2]-radius
                p[:,0] = hub + dx*cs + dz*sn
                p[:,2] = radius + dz*cs - dx*sn
                # Preserve the tyre contact patch on the ground plane.
                if car:
                    p[:,2] = np.maximum(p[:,2],0.)
        dim = np.abs(q).max(axis=0)*[2.,2.,1.]
        if (not np.isfinite(q).all() or np.any(dim > ENVELOPE[row["kind"]])
                or abs(q[:,2].min()) > .008):
            raise ValueError(f'{row["id"]}: pose outside swept clearance at {t:.3f}s')
        frames[index] = xyz+q@basis
    return frames


def cache(directory=None):
    view, parts, moving, data = inputs()
    section = read(moving/"section.json")
    batches = {b["name"]: b for b in section["batches"]}
    if not batches or set(batches) != {a["id"] for a in data["tracks"]}:
        raise ValueError("Actor count mismatch")
    n = 0
    for i,row in enumerate(data["tracks"]):
        src = moving/batches[row["id"]]["file"]
        with np.load(src, allow_pickle=False) as npz:
            original = npz["verts"].reshape(-1,3)
        frames = motion(row,original)
        if directory is not None:
            np.save(directory/f"actor-{i:03}.npy",frames,allow_pickle=False)
        n += frames.nbytes
    print(f'{view["id"]}: {len(parts)} sections, {len(batches)} actors, '
          f'{len(batches)*FRAMES} poses, {n/2**20:.1f} MiB', flush=True)


def render(directory):
    import bpy
    from mathutils import Vector
    import beijing_pack_preview as r
    from beijing_show_cycles import light

    view, parts, moving, data = inputs()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    device = r.enable_gpu_optix(sc)
    if not device.startswith("OPTIX"):
        raise RuntimeError("Expected OptiX, found " + device)
    print("D01 GPU",device,flush=True)
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_animated_seed = False
    sc.cycles.max_bounces = 5
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.sample_clamp_indirect = 5
    sc.cycles.seed = 1313
    sc.render.fps = FPS
    sc.render.fps_base = 1
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 8
    sc.render.resolution_x,sc.render.resolution_y = W,H
    sc.render.resolution_percentage = 100
    sc.render.use_persistent_data = True
    r.setup_light(sc)
    r.aerial_perspective(sc)
    for part in parts:
        r.load_section(sc,part,True,preview=part.name=="context")
    if not any(o.name.startswith("CameraCar") and not o.hide_render for o in sc.objects):
        raise RuntimeError("D01 hood missing")
    first = next(v for v in shots() if v["job"]==view["job"])
    bpy.ops.mesh.primitive_plane_add(size=16000, location=(*first["eye"][:2],-.44))
    mat = bpy.data.materials.new("Distant ground")
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.165,.17,.15,1.)
    bpy.context.object.data.materials.append(mat)
    bpy.ops.object.camera_add()
    cam = sc.camera = bpy.context.object
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.clip_end,cam.data.clip_start = 10000,.06
    cam.location = Vector(view["eye"])
    cam.rotation_euler = (Vector(view["target"])-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.angle = math.radians(view["hfov"])
    light(sc,view)

    animated = []
    for i,row in enumerate(data["tracks"]):
        mesh = sc.objects[row["id"]].data
        frames = np.load(directory/f"actor-{i:03}.npy",allow_pickle=False)
        if frames.shape != (FRAMES,len(mesh.vertices),3):
            raise ValueError("Changed topology on " + row["id"])
        animated.append((mesh,frames))
    for i,t in enumerate(TIMES):
        sc.frame_set(i+1)
        for mesh,frames in animated:
            mesh.vertices.foreach_set("co",frames[i].ravel())
            mesh.update()
        bpy.context.view_layer.update()
        sc.render.filepath = str(directory/f"still-{i:03}.png")
        bpy.ops.render.render(write_still=True)
        print(f"D01 frame {i+1}/{FRAMES} time {t:.3f}",flush=True)


def main():
    from beijing_local import BLENDER
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check",action="store_true",help="CPU geometry and encoder preflight, no output")
    args = ap.parse_args()
    ffmpeg,ffprobe = shutil.which("ffmpeg"),shutil.which("ffprobe")
    if not (ffmpeg and ffprobe and BLENDER.is_file()):
        raise FileNotFoundError("Need local ffmpeg, ffprobe and Blender 4.2")
    if args.check:
        cache()
        return
    with tempfile.TemporaryDirectory(prefix="motion-D01-",dir=OUT) as path:
        tmp = Path(path)
        cache(tmp)
        subprocess.run([BLENDER,"-b","--factory-startup","--python-exit-code","1",
                        "--python",Path(__file__).resolve(),"--",tmp],cwd=ROOT,check=True)
        dest = tmp/"traffic.mp4"
        subprocess.run([ffmpeg,"-hide_banner","-loglevel","error","-framerate",str(FPS),
                        "-start_number","0","-i",tmp/"still-%03d.png","-frames:v",str(FRAMES),
                        "-an","-c:v","libx264","-preset","medium","-crf","16",
                        "-pix_fmt","yuv420p","-movflags","+faststart",dest],check=True)
        probe = json.loads(subprocess.check_output(
            [ffprobe,"-v","error","-count_frames","-show_streams","-of","json",dest]))
        stream, = probe["streams"]
        if not (stream["codec_name"]=="h264" and stream["width"]==W and stream["height"]==H
                and stream["avg_frame_rate"]==f"{FPS}/1" and int(stream["nb_read_frames"])==FRAMES):
            raise RuntimeError("Unexpected encoded format")
        dest.replace(OUT/"traffic.mp4")
        print(OUT/"traffic.mp4",flush=True)


if __name__ == "__main__":
    if "bpy" in sys.modules and "--" in sys.argv:
        render(Path(sys.argv[sys.argv.index("--")+1]))
    else:
        main()
