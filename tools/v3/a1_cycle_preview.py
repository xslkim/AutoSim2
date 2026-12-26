"""Round-trip exported meshes and render the actual ten original parking transforms."""
from pathlib import Path
import math
import json
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
ASSET=ROOT/'assets/street/A1-cycle-v01'
OUT=ROOT/'outputs/v3/r02/cycle'
layout=json.loads((OUT/'layout.json').read_text('utf8'))
spec=json.loads((ASSET/'model.json').read_text('utf8'))
report={}
for level in spec['lod']:
    for ext in ['fbx','glb']:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        p=ASSET/(level['mesh']+'.'+ext)
        if ext=='fbx':
            bpy.ops.import_scene.fbx(filepath=str(p))
        else:
            bpy.ops.import_scene.gltf(filepath=str(p))
        bpy.context.view_layer.update()
        meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
        verts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
        lo=[min(v[i] for v in verts) for i in range(3)]
        hi=[max(v[i] for v in verts) for i in range(3)]
        tri=sum(len(o.data.loop_triangles) for o in meshes)
        error=max(abs(a-b) for a,b in zip(lo+hi,level['min_m']+level['max_m']))
        print('ROUNDTRIP',p.name,len(meshes),tri,lo,hi,flush=True)
        assert tri==level['triangles'] and error<.0001
        report[p.name]={'triangles':tri,'max_bounds_error_m':error}
(OUT/'roundtrip.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
bpy.ops.wm.open_mainfile(filepath=str(ASSET/'A1_Cycle.blend'))
sc=bpy.context.scene
copies={}
for row in layout['layout']:
    name=row['mesh']
    color=row['color']
    if color not in copies:
        m=bpy.data.materials['cycle_frame'].copy()
        m.name=color+'_parking'
        if color!='cycle_frame':
            rgb=(.003,.43,.485,1) if color=='cycle_teal' else (.038,.067,.108,1)
            m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgb
        copies[color]=m
    item=bpy.data.objects.new(row['id'],bpy.data.objects[name].data)
    sc.collection.objects.link(item)
    item.location=(row['w'],-row['u'],0)
    item.rotation_euler.z=math.radians(row['rotation_z'])
    item.material_slots[0].link='OBJECT'
    item.material_slots[0].material=copies[color]
for name in ['A1_Cycle_LOD0','A1_Cycle_LOD1']:
    bpy.data.objects[name].hide_render=True
for ob in sc.objects:
    if ob.type=='LIGHT':
        ob.hide_render=True
def bar(center,dim,mat,width):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    obj=bpy.context.object
    obj.dimensions=dim
    bpy.ops.object.transform_apply(location=False,scale=True,rotation=False)
    obj.data.materials.append(bpy.data.materials[mat])
    mod=obj.modifiers.new('Small fillet','BEVEL')
    mod.width=width
    mod.segments=3
length=layout['length']
for sign in [-1,1]:
    bar((sign*.975,0,.001),(.08,length,.004),'cycle_trim',.001)
    bar((0,sign*length/2,.001),(1.95,.08,.004),'cycle_trim',.001)
bar((layout['stop_m'],0,.02),(.08,length-.30,.06),'cycle_metal',.006)
# Floor uses the existing CC0 M1 pavement at its measured two-metre repeat.
floor=bpy.data.objects['Preview floor']
tree=floor.data.materials[0].node_tree
surface=tree.nodes.get('Principled BSDF')
coord=tree.nodes.new('ShaderNodeTexCoord')
scale=tree.nodes.new('ShaderNodeVectorMath')
scale.operation='SCALE'
scale.inputs['Scale'].default_value=100
tree.links.new(coord.outputs['UV'],scale.inputs[0])
for channel,ext in [('diff','jpg'),('nor_dx','png'),('rough','jpg')]:
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(ROOT/'assets/materials/M1-v01'/('herringbone_pavement_'+channel+'_2k.'+ext)))
    tree.links.new(scale.outputs[0],tex.inputs[0])
    if channel!='diff':
        tex.image.colorspace_settings.name='Non-Color'
    if channel=='diff':
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        mix.inputs[2].default_value=(1.47,1.83,2.24,1)
        tree.links.new(tex.outputs[0],mix.inputs[1])
        tree.links.new(mix.outputs[0],surface.inputs['Base Color'])
    elif channel=='rough':
        tree.links.new(tex.outputs[0],surface.inputs['Roughness'])
    else:
        # Flip DirectX green only for this Blender display.
        sub=tree.nodes.new('ShaderNodeVectorMath')
        sub.operation='MULTIPLY_ADD'
        sub.inputs[1].default_value=(1,-1,1)
        sub.inputs[2].default_value=(0,1,0)
        node=tree.nodes.new('ShaderNodeNormalMap')
        node.inputs['Strength'].default_value=.55
        tree.links.new(tex.outputs[0],sub.inputs[0])
        tree.links.new(sub.outputs[0],node.inputs['Color'])
        tree.links.new(node.outputs[0],surface.inputs['Normal'])
bpy.ops.object.light_add(type='SUN',location=(3,4,7))
sun=bpy.context.object
sun.data.energy=4.6
sun.data.angle=math.radians(4)
sun.data.color=(1,.90,.77)
sun.rotation_euler=Vector((-3,3,-5)).to_track_quat('-Z','Y').to_euler()
sc.world.node_tree.nodes['Background'].inputs[1].default_value=1.5
sc.render.threads_mode='FIXED'
sc.render.threads=6
sc.render.resolution_x=1536
sc.render.resolution_y=864
sc.render.resolution_percentage=100
sc.cycles.samples=14
cam=sc.camera
cam.data.lens=42
cam.location=(3.95,6.15,2.26)
cam.rotation_euler=(Vector((-.08,1.26,.21))-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(OUT/'parking.png')
bpy.ops.render.render(write_still=True)
