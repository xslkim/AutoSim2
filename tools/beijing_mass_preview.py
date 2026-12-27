"""Blender 4.2 background. Show actual generated district chunks, without preview contextual geometry."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
import beijing_pack_preview as renderer


def main():
    base = renderer.ROOT/"outputs/beijing_city"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    renderer.enable_gpu_optix(sc)
    sc.cycles.samples = 12
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.render.resolution_x = 1800
    sc.render.resolution_y = 1000
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format = "PNG"
    renderer.setup_light(sc)
    # Wudaokou and Zhongguancun: adjacent 4 km chunks on both sides of x=-12000 and y=8000.
    for x in (-4,-3):
        for y in (1,2):
            renderer.load_section(sc,base/"mass"/f"mass_{x}_{y}",False)
    bpy.ops.mesh.primitive_plane_add(size=16000,location=(-12000,8000,-.02))
    mat = bpy.data.materials.new("unclassified")
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (.21,.28,.27,1.)
    bpy.context.object.data.materials.append(mat)
    bpy.ops.object.camera_add()
    obj = bpy.context.object
    sc.camera = obj
    obj.data.type="ORTHO"
    obj.data.clip_end=18000
    obj.data.ortho_scale=4200
    origin = Vector((-12000.,8000.,0.))
    obj.location=origin+Vector((880,-2900,2740))
    obj.rotation_euler=(origin-obj.location).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath=str(base/"massing.png")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main()
