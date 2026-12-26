"""Independent studio comparison of three trees. Does not launch the UE project."""
from pathlib import Path
import sys
import shutil
import json
import random
import subprocess
import importlib.util

ROOT=Path(__file__).resolve().parents[2]
STUDY=ROOT/'outputs/v3/r03/tree'
PACK=ROOT/'assets/street/A1-tree-v01'
LEGACY=STUDY/'source_tree.obj'


def reference():
    sys.path.insert(0,str(ROOT/'src'))
    from autosim2.citygen.districts.beijing_assets import roads_streetscape as st
    key="bj:forecourt:tree:sw_01"
    rng=random.Random(st._stable_seed(key))
    mesh=st.MeshBuilder('A1_original')
    h,c=rng.uniform(8.2,10.2),rng.uniform(2.7,3.3)
    st._add_branching_beijing_tree(mesh,key,0,0,0,height=h,canopy_radius=c,style='scholar',
                                   with_pit=False,pit_bearing=st.ST_BRG)
    mesh.export_obj(LEGACY)
    src=ROOT/'outputs/a1/day/city_ir/beijing/yizhuang_ronghua_01/textures'
    for name in mesh.materials_used:
        f= 'bj_tree_bark' if name=='tree_bark' else name
        shutil.copyfile(src/(f+'.png'),STUDY/(name+'.png'))
    print('Reference ready',h,c,st._st_point(-16,33.5))


def photos():
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=str(PACK/'A1_Scholar.blend'))
    scene=bpy.context.scene
    scene.render.threads_mode='FIXED'
    scene.render.threads=6
    cam=scene.camera
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:
            assert Path(bpy.path.abspath(image.filepath)).exists(),image.filepath
    bpy.ops.wm.obj_import(filepath=str(LEGACY),forward_axis='Y',up_axis='Z',global_scale=.01)
    old=bpy.context.selected_objects[0]
    assert 6.5<old.dimensions.z<11., (old.dimensions,old.name)
    print('COMPARE',old.dimensions[:],len(old.data.loop_triangles),[m.name for m in old.data.materials],flush=True)
    assert len(old.data.materials)==3
    for m in old.data.materials:
        m.use_nodes=True
        tree=m.node_tree
        p=tree.nodes.get('Principled BSDF')
        p.inputs['Roughness'].default_value=.80
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(STUDY/(m.name+'.png')))
        tree.links.new(tex.outputs[0],p.inputs['Base Color'])
        if m.name=='tree_bark':
            uv=tree.nodes.new('ShaderNodeTexCoord')
            scale=tree.nodes.new('ShaderNodeVectorMath')
            scale.operation='SCALE'
            scale.inputs['Scale'].default_value=1.2
            tree.links.new(uv.outputs['UV'],scale.inputs[0])
            tree.links.new(scale.outputs[0],tex.inputs[0])
        else:
            tree.links.new(tex.outputs[1],p.inputs['Alpha'])
            m.surface_render_method='DITHERED'
    near=bpy.data.objects['A1_Scholar_LOD0']
    mid=bpy.data.objects['A1_Scholar_LOD1']
    def shoot(name,item):
        for ob in [near,mid,old]:ob.hide_render=(ob!=item)
        scene.render.filepath=str(STUDY/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    # Same pit, light, position, tone mapping and focal length for every comparison.
    shoot('old',old)
    cam.location=(2,-12,2.1)
    cam.rotation_euler=(Vector((1,0,4.02))-cam.location).to_track_quat('-Z','Y').to_euler()
    shoot('lateral',near)
    cam.location=(1.2,-5.1,1.68)
    cam.rotation_euler=(Vector((-.25,0,3.48))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=53
    scene.render.resolution_x=1200; scene.render.resolution_y=900
    shoot('old-close',old)
    shoot('mid-close',mid)
    shoot('near-close',near)


if __name__=='__main__':
    if importlib.util.find_spec('bpy') and '-b' in sys.argv:photos()
    else:reference()
