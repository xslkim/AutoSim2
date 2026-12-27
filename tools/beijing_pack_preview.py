"""Render one isolated Beijing DistrictIR pack. Run under Blender 4.2 in background."""
import argparse
import json
import math
from pathlib import Path
import re
import sys
import time

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from beijing_review_paths import review_root
sys.path.insert(0, str(HERE/"beijing_guomao"))
from route_a_blender import create_fast_mesh, enable_gpu_optix, rgb_lin

ROOT = HERE.parent
OUT = ROOT/"outputs/beijing_jobs"


def material(spec, local=False):
    m = bpy.data.materials.new(spec["name"])
    m.use_nodes = True
    tree = m.node_tree
    new, link = tree.nodes.new, tree.links.new
    bs = tree.nodes.get("Principled BSDF")
    base = rgb_lin(spec["color"])
    bs.inputs["Base Color"].default_value = base
    bs.inputs["Roughness"].default_value = spec["rough"]
    bs.inputs["Metallic"].default_value = spec["metal"]
    if spec.get("emit", 0.) > 0:
        bs.inputs["Emission Color"].default_value = base
        bs.inputs["Emission Strength"].default_value = spec["emit"]
    kind = spec["kind"].lower()
    if kind in ("glass", "clear_glass", "facade_glass"):
        bs.inputs["IOR"].default_value = 1.48
        bs.inputs["Roughness"].default_value = min(.21, max(.055, spec["rough"]))
        if kind == "facade_glass":
            # Preserve distinct blue, bronze and smoky panes, with a little real depth.
            bs.inputs["Metallic"].default_value = spec["metal"] if local else .47
            bs.inputs["Coat Weight"].default_value = .38
            if local:
                bs.inputs["Transmission Weight"].default_value = .22
                t = new("ShaderNodeBsdfTransparent")
                mix = new("ShaderNodeMixShader")
                mix.inputs[0].default_value = .16
                link(bs.outputs[0], mix.inputs[1])
                link(t.outputs[0], mix.inputs[2])
                link(mix.outputs[0], tree.nodes.get("Material Output").inputs[0])
        else:
            bs.inputs["Transmission Weight"].default_value = .73
            bs.inputs["Metallic"].default_value = .04
            transparent = new("ShaderNodeBsdfTransparent")
            mix = new("ShaderNodeMixShader")
            mix.inputs[0].default_value = .42
            link(bs.outputs[0], mix.inputs[1])
            link(transparent.outputs[0], mix.inputs[2])
            link(mix.outputs[0], tree.nodes.get("Material Output").inputs[0])
        return m
    if "paint" in kind:
        bs.inputs["Coat Weight"].default_value = .38
    if kind in ("leaf", "leaves", "foliage"):
        bs.inputs["Subsurface Weight"].default_value = .09
    if spec["rough"] < .32:
        return m
    geom = new("ShaderNodeNewGeometry")
    def noise(freq):
        n = new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = freq
        n.inputs["Detail"].default_value = 4.
        n.inputs["Roughness"].default_value = .68
        link(geom.outputs["Position"], n.inputs[0])
        return n.outputs["Fac"]
    road = "asphalt" in kind
    marking = local and spec["name"].endswith(("WhiteLine", "AmberLine", "FadedArrow"))
    small = noise(105. if road else 45.)
    large = noise(.54 if road else 1.55)
    if local and road:
        # All dimensions are metres. Use one continuous field across mesh and tile seams.
        def combine(a, b, ratio):
            node = new("ShaderNodeMixRGB")
            node.inputs[0].default_value = ratio
            link(a, node.inputs[1])
            link(b, node.inputs[2])
            return node.outputs[0]
        large = combine(large, noise(.14), .27)
        # Break up freshly laid asphalt at a scale visible even through the denoiser.
        gravel = new("ShaderNodeValToRGB")
        gravel.color_ramp.elements[0].position = .38
        gravel.color_ramp.elements[1].position = .62
        link(combine(noise(8.), noise(32.), .33), gravel.inputs[0])
        small = combine(small, gravel.outputs[0], .79)
        gloss = new("ShaderNodeMapRange")
        for key, val in (("From Min", .32), ("From Max", .68),
                         ("To Min", spec["rough"]-.24), ("To Max", .94)):
            gloss.inputs[key].default_value = val
        link(large, gloss.inputs[0])
        link(gloss.outputs[0], bs.inputs["Roughness"])
    levels = new("ShaderNodeValToRGB")
    lo, hi = levels.color_ramp.elements
    lo.position, hi.position = .22, .78
    for el, scale in ((lo, .56 if road else .72), (hi, 1.29 if road else 1.12)):
        el.color = (*[v*scale for v in base[:3]], 1.)
    if local and road:
        lo.position, hi.position = .338, .662
        lo.color = (base[0]*.40, base[1]*.39, base[2]*.38, 1.)
        hi.color = (base[0]*1.64, base[1]*1.54, base[2]*1.37, 1.)
    if marking:
        # Missing paint reveals dark aggregate. Keep the lettering on street signs intact.
        low = new("ShaderNodeTexNoise")
        low.inputs["Detail"].default_value = 7.
        low.inputs["Scale"].default_value = 4.4
        link(geom.outputs["Position"], low.inputs[0])
        large = low.outputs["Fac"]
        lo.position, hi.position = .378, .502
        lo.color = (.068, .075, .081, 1.)
        hi.color = (*[v*.93 for v in base[:3]], 1.)
    link(large, levels.inputs[0])
    mix = new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = .74 if local and road else .52 if road else .17
    link(levels.outputs[0], mix.inputs[1])
    link(small, mix.inputs[2])
    link(mix.outputs[0], bs.inputs["Base Color"])
    bump = new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .37 if road else .22
    bump.inputs["Distance"].default_value = .0042 if road else .002
    link(small, bump.inputs["Height"])
    link(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def setup_light(scene, job=None):
    sky = bpy.data.worlds.new("Beijing daylight")
    sky.use_nodes = True
    scene.world = sky
    n = sky.node_tree.nodes.new("ShaderNodeTexSky")
    n.sky_type = 'NISHITA'
    n.sun_disc = False
    n.sun_elevation = math.radians(29.)
    n.sun_rotation = math.radians(40.)
    n.dust_density = .84
    b = sky.node_tree.nodes.get("Background")
    sky.node_tree.links.new(n.outputs["Color"], b.inputs["Color"])
    b.inputs["Strength"].default_value = .35
    sun = bpy.data.lights.new("Winter sun", "SUN")
    sun.energy, sun.angle = 6.0, math.radians(1.23)
    sun.color = (1., .923, .813)
    obj = bpy.data.objects.new("Sun", sun)
    scene.collection.objects.link(obj)
    obj.rotation_euler = Vector((-.47, .7, -.55)).to_track_quat("-Z", "Y").to_euler()
    if job == "chengfu":
        # Diffuse April daylight. The south-facing tower frontage is backlit by
        # the old winter setup. Use a broad source and more ambient fill here.
        n.sun_elevation = math.radians(43.)
        n.dust_density = 1.85
        b.inputs["Strength"].default_value = .56
        sun.energy, sun.angle = 2.75, math.radians(9.)
        obj.rotation_euler = Vector((.48, .55, -.72)).to_track_quat("-Z", "Y").to_euler()
    elif job == "shangdi":
        n.sun_rotation = math.radians(215.)
        n.dust_density = .44
        n.sun_elevation = math.radians(24.)
        sun.energy, sun.angle = 5.6, math.radians(.95)
        # Clear winter zenith, with the original atmospheric colour at the horizon.
        new, link = sky.node_tree.nodes.new, sky.node_tree.links.new
        direction = new("ShaderNodeSeparateXYZ")
        link(new("ShaderNodeTexCoord").outputs["Generated"], direction.inputs[0])
        elevation = new("ShaderNodeMath")
        elevation.operation = "ABSOLUTE"
        link(direction.outputs["Z"], elevation.inputs[0])
        tint = new("ShaderNodeValToRGB")
        low, high = tint.color_ramp.elements
        low.position, high.position = .03, .74
        low.color, high.color = (1., 1., 1., 1.), (.16, .38, .92, 1.)
        link(elevation.outputs[0], tint.inputs[0])
        blue = new("ShaderNodeMixRGB")
        blue.blend_type = "MULTIPLY"
        blue.inputs[0].default_value = .87
        link(n.outputs["Color"], blue.inputs[1])
        link(tint.outputs[0], blue.inputs[2])
        link(blue.outputs[0], b.inputs["Color"])
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -.2


def aerial_perspective(scene):
    """Mild, depth-based daylight haze to separate the near street and distant blocks."""
    scene.view_layers[0].use_pass_mist = True
    mist = scene.world.mist_settings
    mist.start, mist.depth, mist.falloff = 18., 325., "LINEAR"
    scene.use_nodes = True
    nodes, link = scene.node_tree.nodes, scene.node_tree.links.new
    nodes.clear()
    inputs = nodes.new("CompositorNodeRLayers")
    strength = nodes.new("CompositorNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = .29
    link(inputs.outputs["Mist"], strength.inputs[0])
    mix = nodes.new("CompositorNodeMixRGB")
    mix.inputs[2].default_value = (.57, .67, .8, 1.)
    link(strength.outputs[0], mix.inputs[0])
    link(inputs.outputs["Image"], mix.inputs[1])
    link(mix.outputs[0], nodes.new("CompositorNodeComposite").inputs[0])


def coverage(scene, cams):
    """Sample visible down-rays that meet z=0 within 75 m. Any geometry is a hit."""
    graph = bpy.context.evaluated_depsgraph_get()
    result = {}
    for cam in cams:
        origin = Vector(cam["eye"])
        orient = (Vector(cam["target"])-origin).to_track_quat("-Z", "Y")
        half = math.tan(math.radians(cam["hfov"])/2)
        w, h = cam.get("frame_wh", (16, 9))
        misses = tested = 0
        for y in range(1, 36, 2):
            for x in range(-63, 64, 2):
                ray = (orient @ Vector((half*x/64, -half*y*h/(36*w), -1))).normalized()
                if ray.z >= 0 or -origin.z/ray.z > 75:
                    continue
                tested += 1
                if not scene.ray_cast(graph, origin, ray, distance=76.)[0]:
                    misses += 1
        result[cam["id"]] = dict(tested=tested, misses=misses)
    return result


def load_section(scene, folder, local, preview=False):
    section = json.loads((folder/"section.json").read_bytes())
    if bool(section["stats"].get("preview_only")) != preview:
        raise ValueError("Unexpected core/context role")
    if section["instances"] or section["lights"]:
        raise ValueError("Static pack renderer requires baked geometry and daylight only")
    mats = [material(row, local) for row in section["materials"]]
    for row in section["batches"]:
        f = folder/row["file"]
        if not f.resolve().is_relative_to(folder.resolve()):
            raise ValueError("Bad batch path")
        mesh, _ = create_fast_mesh(row["name"], f, mats)
        obj = bpy.data.objects.new(row["name"], mesh)
        scene.collection.objects.link(obj)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--view", default="")
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--local-review", action="store_true")
    ap.add_argument("--review-set", default="")
    arg = ap.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not bpy.app.background or not re.fullmatch("[a-z0-9-]+", arg.job):
        raise RuntimeError("Use Blender background mode with a dispatch ID")
    if arg.review_set and not arg.local_review:
        ap.error("--review-set requires --local-review")
    out = review_root(ROOT, arg.review_set) if arg.local_review else OUT
    folder = out/arg.job
    if not folder.resolve().is_relative_to(out.resolve()):
        raise ValueError("Unexpected output")
    cams = json.loads((folder/"views.json").read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    device = "CPU" if arg.cpu else enable_gpu_optix(scene)
    scene.cycles.samples = arg.samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.seed = 2026
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = arg.width
    scene.render.resolution_y = round(arg.width*9/16)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_persistent_data = True
    setup_light(scene, arg.job if arg.local_review else None)
    if arg.local_review:
        aerial_perspective(scene)
        load_section(scene, folder/"core", True)
        before = coverage(scene, cams)
        load_section(scene, folder/"context", True, preview=True)
        after = coverage(scene, cams)
        (folder/"coverage.json").write_text(json.dumps(
            dict(core=before, combined=after), indent=2), "utf8")
    else:
        load_section(scene, folder, False)
    info = []
    for v in cams:
        if not re.fullmatch("[A-Za-z0-9_-]+", v["id"]):
            raise ValueError("Invalid camera ID")
        if arg.view and v["id"] != arg.view:
            continue
        data = bpy.data.cameras.new(v["id"])
        data.sensor_fit = "HORIZONTAL"
        data.angle = math.radians(v["hfov"])
        data.clip_end = 2000.
        cam = bpy.data.objects.new(v["id"], data)
        scene.collection.objects.link(cam)
        cam.location = Vector(v["eye"])
        cam.rotation_euler = (Vector(v["target"])-cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam
        w, h = v.get("frame_wh", (16, 9))
        scene.render.resolution_y = round(arg.width*h/w)
        scene.render.filepath = str(folder/(v["id"]+".png"))
        t = time.monotonic()
        bpy.ops.render.render(write_still=True)
        info.append(dict(camera=v, seconds=round(time.monotonic()-t, 2), device=device,
                         samples=arg.samples, width=arg.width, height=scene.render.resolution_y,
                         version=bpy.app.version_string))
    if not info:
        raise ValueError("No matching view")
    (folder/("render-"+(arg.view or "all")+".json")).write_text(json.dumps(info, indent=2), "utf8")


if __name__ == "__main__":
    main()
