"""Standalone procedural A1 street tree. Blender 4.2 background CPU only, no UE writes."""
from pathlib import Path
from random import Random
from math import pi, sin, cos, sqrt, radians
import json
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'assets/street/A1-tree-v01'
TEX = OUT/'textures'
PREV = ROOT/'outputs/v3/r03/tree'
PREV.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.max_bounces = 5
scene.cycles.transparent_max_bounces = 20
scene.render.threads_mode = 'FIXED'
scene.render.threads = 6
scene.unit_settings.system = 'METRIC'
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
bpy.context.preferences.filepaths.save_version = 0
V = Vector
Z, X, Y = V((0,0,1)), V((1,0,0)), V((0,1,0))
T = pi*2
SEED = 7614
palette = ['435629','536B2B','718537','819948','A0AC4B']
colors = {f'A1_leaf_{i}':c for i,c in enumerate(palette)}
colors.update(A1_wood='695840', A1_shoot='65523A', A1_frond='DBE0D1')
shades = list(colors)[:len(palette)]
mats = {}


def rgb(c):
    return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))


def plain(name,col,rough=.7,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*rgb(col),1)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return m


def img(mat,path,linear=False):
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(path),check_existing=True)
    if linear:tex.image.colorspace_settings.name='Non-Color'
    return tex


def bark():
    m=mats['A1_wood']
    nodes=m.node_tree.nodes
    wire=m.node_tree.links.new
    p=nodes.get('Principled BSDF')
    for file in json.loads((TEX/'source.json').read_text('utf8'))['files']:
        ch=file['channel']
        tx=img(m,TEX/file['name'],not file['srgb'])
        if ch=='Diffuse':
            wire(tx.outputs[0],p.inputs['Base Color'])
        elif ch=='Rough':
            wire(tx.outputs[0],p.inputs['Roughness'])
        elif ch=='nor_dx':
            mad=nodes.new('ShaderNodeVectorMath')
            mad.operation='MULTIPLY_ADD'
            mad.inputs[1].default_value=(1,-1,1)
            mad.inputs[2].default_value=(0,1,0)
            n=nodes.new('ShaderNodeNormalMap')
            wire(tx.outputs[0],mad.inputs[0])
            wire(mad.outputs[0],n.inputs['Color'])
            wire(n.outputs[0],p.inputs['Normal'])


def aim(cam,point):
    cam.rotation_euler=(V(point)-cam.location).to_track_quat('-Z','Y').to_euler()


def direction(a):
    return V((cos(a),sin(a),0))


class Mesh:
    def __init__(self):
        self.p=[]; self.f=[]; self.m=[]; self.uv=[]

    def part(self,pts,faces,mat,uv=None):
        i=len(self.p)
        self.p.extend(tuple(v) for v in pts)
        self.f.extend(tuple(i+j for j in f) for f in faces)
        self.m.extend([mat]*len(faces))
        self.uv.extend(uv if uv else [(0.,0.)]*len(pts))

    def create(self,name):
        data=bpy.data.meshes.new(name)
        data.from_pydata(self.p,[],self.f)
        names=sorted(set(self.m))
        for k in names:data.materials.append(mats[k])
        for i,p in enumerate(data.polygons):
            p.material_index=names.index(self.m[i])
            p.use_smooth=True
        layer=data.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',[w for loop in data.loops for w in self.uv[loop.vertex_index]])
        data.update()
        obj=bpy.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        return obj


def leaflet(mesh,base,tip,normal,width,col):
    # A six-vertex folded leaflet. Both halves meet along the raised central vein.
    axis=tip-base
    side=normal.cross(axis).normalized()*width
    mid=base+axis*.46
    left=mid+side+normal*width*.23
    right=mid-side+normal*width*.23
    tip=tip-normal*width*.32
    mesh.part([base,left,tip,right,mid+normal*width*.05],
              [(0,4,1),(1,4,2),(2,4,3),(3,4,0)],col,
              [(0,.5),(.46,1),(1,.5),(.46,0),(.46,.5)])


def compound(mesh,o,t,normal,span,rng,tone,card=False):
    # A single pinna, rooted at a twig. Main axis is 0..1 and the full width is 0.62.
    v=normal.cross(t).normalized()
    normal=t.cross(v).normalized()
    if card:
        w=span*.337
        ps=[]; uv=[]
        for h in [0,.53,1]:
            p=o+t*(h-.018)*span-normal*(.075*h*h*span)
            for sign in (-1,1):
                ps.append(p+v*(sign*w))
                uv.append(((sign+1)*.5,h))
        mesh.part(ps,[(0,1,3,2),(2,3,5,4)],'A1_frond',uv)
        return
    mesh.part([o-v*.002,o+v*.002,o+t*.785*span+v*.001,o+t*.785*span-v*.001],[(0,1,2,3)],'A1_shoot')
    for j in range(5):
        h=.085+j*.134
        for s in (-1,1):
            root=o+t*(h+(s+1)*.011)*span
            length=rng.uniform(.207,.267)*span*(1-.018*j)
            a=(v*s+rng.uniform(.33,.84)*t+normal*rng.uniform(-.43,.29)).normalized()
            idx=max(0,min(4,tone+rng.choice([-1,0,0,0,1])))
            leaflet(mesh,root,root+length*a,normal,length*rng.uniform(.218,.30),shades[idx])
    leaflet(mesh,o+t*.774*span,o+t*.983*span,normal,.056*span,shades[min(4,tone+1)])


def bake_frond():
    # Render an original twig orthographically for a separate, inexpensive mid-distance mesh.
    for name,col in colors.items():
        mat=plain(name+'_bake',col)
        tree=mat.node_tree
        emit=tree.nodes.new('ShaderNodeEmission')
        emit.inputs['Color'].default_value=(*rgb(col),1)
        tree.links.new(emit.outputs[0],tree.nodes.get('Material Output').inputs[0])
        mats[name]=mat
    sample=Mesh()
    compound(sample,V((0,.018,0)),Y,Z,1,Random(407),2)
    obj=sample.create('Sprig source')
    bpy.ops.object.camera_add(location=(0,.50,3))
    cam=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=1.012
    scene.camera=cam
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=344
    scene.render.resolution_y=512
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.cycles.samples=8
    scene.cycles.use_denoising=False
    scene.render.filepath=str(TEX/'A1_frond.png')
    bpy.ops.render.render(write_still=True)
    for item in [obj,cam]:bpy.data.objects.remove(item,do_unlink=True)
    for name,col in colors.items():mats[name]=plain(name,col)
    mat=mats['A1_frond']
    tex=img(mat,TEX/'A1_frond.png')
    p=mat.node_tree.nodes.get('Principled BSDF')
    mat.node_tree.links.new(tex.outputs[0],p.inputs['Base Color'])
    mat.node_tree.links.new(tex.outputs['Alpha'],p.inputs['Alpha'])
    mat.surface_render_method='DITHERED'
    # Thin leaf transmission approximates light through foliage in the offline preview only.
    for key in shades+['A1_frond']:
        mat=mats[key]
        nodes=mat.node_tree.nodes
        wire=mat.node_tree.links.new
        bs=nodes.get('Principled BSDF')
        bs.inputs['Specular IOR Level'].default_value=.21
        if key in shades:
            tr=nodes.new('ShaderNodeBsdfTranslucent')
            tr.inputs[0].default_value=(*rgb(colors[key]),1)
            mix=nodes.new('ShaderNodeMixShader')
            mix.inputs[0].default_value=.19
            wire(bs.outputs[0],mix.inputs[1]); wire(tr.outputs[0],mix.inputs[2])
            wire(mix.outputs[0],nodes.get('Material Output').inputs[0])
    bark()


def tube(mesh,points,radii,n,seed,kind='A1_wood'):
    # A parallel-transport section follows every bend. Texture seam is on the back of each limb.
    guide=X
    verts=[]; faces=[]; uvs=[]
    phase=seed%13*.55
    length=seed%17*.57
    for i,q in enumerate(points):
        t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        if abs(guide.dot(t))>.99:guide=Y
        v=t.cross(guide).normalized()
        guide=v.cross(t).normalized()
        if i:length+=(q-points[i-1]).length
        for k in range(n+1):
            ang=T*k/n
            rf=1+.058*cos(ang*5+phase+.18*i)+.029*sin(ang*3-phase)
            verts.append(q+radii[i]*rf*(cos(ang)*guide+sin(ang)*v))
            uvs.append((phase+k/n*max(.055,T*radii[0]/1.80),length/1.80))
            if k<n and i:
                a=(i-1)*(n+1)+k
                faces.append((a,a+1,a+n+2,a+n+1))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(verts)-n-1,len(verts)-1)))
    mesh.part(verts,faces,kind,uvs)


def scaffold():
    r=Random(SEED)
    stems=[]; sprays=[]
    def limb(points,radii,n,kind='A1_wood'):
        stems.append((points,radii,n,len(stems),kind))
    def curve(a,b,rad,tip,segments,detail,weight,kind='A1_wood'):
        path=[a]
        along=b-a
        perp=along.cross(Z).normalized()
        lean=r.uniform(-1,1)*weight
        for j in range(1,segments):
            f=j/segments
            p=a+along*f+(Z*weight+perp*lean)*sin(f*pi)
            path.append(p+perp*r.uniform(-.037,.037))
        path.append(b)
        limb(path,[rad*(1-f/segments)+tip*f/segments for f in range(segments+1)],detail,kind)
        return path
    main=[V(p) for p in [(0,0,-.07),(.003,0,.05),(-.025,.006,.32),(-.06,.03,1.13),
        (-.02,.063,1.94),(.019,.076,2.34),(.11,.05,2.67),(.085,-.025,3.03),
        (.17,-.012,3.46),(.11,.09,3.93),(.018,.114,4.4),(-.031,.235,5.23),(.20,.305,6.25)]]
    limb(main,[.338,.299,.233,.198,.184,.176,.152,.131,.112,.089,.079,.06,.034],22)
    for j in range(7):
        d=direction(T*j/7+r.uniform(-.19,.19))
        curve(main[2]+d*.105,d*r.uniform(.42,.57)-Z*.033,.097,.022,4,8,-.045)
    for j in range(10):
        is_low=j<5
        angle=j*2.401+r.uniform(-.21,.21)
        d=direction(angle)
        if j==9:
            end=V((.045,.18,6.88))
        else:
            end=d*r.uniform(1.18,1.69) + Z*(r.uniform(4.19,4.78) if is_low else r.uniform(5.51,6.24))
        start=main[min(5+int(j*.73),12)] if j<9 else main[-1]
        arm=curve(start,end,.096 if is_low else (.067 if j<9 else .038),.032,6,10,.14)
        for k in range(4):
            b=angle+(k-1.5)*.93+r.uniform(-.19,.19)
            far=end+direction(b)*r.uniform(.57,1.06)+Z*(r.uniform(-.46,.68) if is_low else r.uniform(.13,.83))
            side=curve(arm[3+k],far,.033,.015,4,7,.16)
            for m in range(5):
                c=angle+(m+k*.33)*2.399
                dst=far+direction(c)*r.uniform(.31,.72)+Z*r.uniform(-.53,.61)
                twig=curve(side[min(2+m//2,4)],dst,.014,.005,3,5,.07,'A1_shoot')
                for q in range(4):
                    start=twig[2+q//2]
                    angle2=c+q*1.61+r.uniform(-.34,.34)
                    end2=dst+direction(angle2)*r.uniform(.23,.51)+Z*r.uniform(-.33,.45)
                    mid=(start+end2)*.5+Z*r.uniform(-.02,.12)
                    limb([start,mid,end2],[.0054,.0036,.0016],4,'A1_shoot')
                    for f in range(6):
                        base=(start.lerp(mid,.55+.22*f) if f<2 else mid.lerp(end2,.25*(f-1)))
                        p=angle2+(-1 if f%2 else 1)*r.uniform(.44,1.73)
                        axis=(direction(p)+Z*r.uniform(-.84,.58)).normalized()
                        normal=(Z+direction(p+pi/2)*r.uniform(-1.5,1.5)).normalized()
                        length=r.uniform(.248,.399)
                        shade=round(1.35+(base.z-4.4)*.37+r.uniform(-1.05,1.05))
                        sprays.append((base,axis,normal,length,max(0,min(4,shade))))
    return stems,sprays

def create_assets():
    stems,sprays=scaffold()
    # Keep the highest leaf and crown envelope near the existing tree's design height/diameter.
    radius=max(sqrt(p.x**2+p.y**2)+length for p,_,_,length,_ in sprays)
    height=max(p.z+length*.6 for p,_,_,length,_ in sprays)
    sx=3.252/radius
    sz=8.407/height
    def fit(v):
        return V((v.x*sx,v.y*sx,v.z*sz))
    stats={'seed':SEED,'stems':len(stems),'compound_leaves':len(sprays),'levels':[]}
    objects=[]
    for lod in (1,0):
        mesh=Mesh()
        for pts,rad,n,idx,kind in stems:
            shape=list(map(fit,pts))
            if lod and idx>0 and len(shape)>3:
                shape=shape[:-1:2]+shape[-1:]
                rad=rad[:-1:2]+rad[-1:]
            tube(mesh,shape,rad,n if not lod else max(3,round(.67*n)),idx,kind)
        r=Random(SEED+1)
        for root,t,normal,length,tone in sprays:
            compound(mesh,fit(root),t,normal,length,r,tone,card=lod==1)
        name='A1_Scholar_LOD'+str(lod)
        tree=mesh.create(name)
        data=tree.data
        obj={'mesh':name,'triangles':len(data.loop_triangles),'vertices':len(data.vertices),
              'materials':[m.name for m in data.materials],
              'min_m':[min(v[i] for v in mesh.p) for i in (0,1,2)],
              'max_m':[max(v[i] for v in mesh.p) for i in (0,1,2)]}
        print('STATS',obj,flush=True)
        stats['levels'].append(obj)
        bpy.ops.object.select_all(action='DESELECT')
        tree.select_set(True)
        bpy.context.view_layer.objects.active=tree
        bpy.ops.wm.obj_export(filepath=str(OUT/(name+'.obj')),export_selected_objects=True,
            export_materials=True,forward_axis='Y',up_axis='Z',global_scale=100.0,
            export_normals=True,export_uv=True,export_triangulated_mesh=True)
        tree.hide_render=bool(lod); tree.hide_set(bool(lod))
        objects.append(tree)
    stats['colors']=colors
    (OUT/'model.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')
    return objects


def setup():
    scene.render.film_transparent=False
    scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.cycles.samples=10
    scene.cycles.use_denoising=True
    scene.world=bpy.data.worlds.new('Open daylight')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.665,.795,.96,1)
    bg.inputs[1].default_value=1.04
    bpy.ops.object.light_add(type='SUN',location=(3,-8,8))
    sun=bpy.context.object
    sun.data.energy=5.2
    sun.data.color=(1,.92,.75)
    sun.data.angle=.071
    sun.rotation_euler=V((.41,.71,-.88)).to_track_quat('-Z','Y').to_euler()
    pavement=plain('Display paving','ABA9A4',.83)
    earth=plain('Topsoil','483B2C',.93)
    border=plain('Granite surround','888B86',.81)
    def cube(x,y,z,w,d,h,m,bevel=0):
        bpy.ops.mesh.primitive_cube_add(location=(x,y,z),size=1)
        box=bpy.context.object
        box.dimensions=(w,d,h)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        box.data.materials.append(m)
        if bevel:
            mod=box.modifiers.new('Chamfer','BEVEL')
            mod.width=bevel; mod.segments=2
    cube(0,0,-.075,80,80,.15,pavement)
    cube(0,0,.005,1.32,1.32,.014,earth)
    for a in (-.71,.71):
        cube(a,0,.005,.14,1.56,.06,border,.007)
        cube(0,a,.005,1.28,.14,.06,border,.007)
    bpy.ops.object.camera_add(location=(0,-12,2.1))
    cam=bpy.context.object
    scene.camera=cam
    cam.data.lens=42
    aim(cam,(0,0,4.02))
    scene.render.resolution_x=1060
    scene.render.resolution_y=1200
    return cam


def shot(name):
    scene.render.filepath=str(PREV/(name+'.png'))
    bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    bake_frond()
    mid,near=create_assets()
    cam=setup()
    bpy.ops.object.select_all(action='DESELECT')
    near.select_set(True)
    bpy.context.view_layer.objects.active=near
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:
            image.filepath='//textures/'+Path(image.filepath).name
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'A1_Scholar.blend'),relative_remap=False)
    shot('tree')
    cam.location=(2,-12,2.1)
    aim(cam,(1,0,4.02))
    shot('lateral')
    cam.location=(0,-12,2.1)
    aim(cam,(0,0,4.02))
    near.hide_render=True
    mid.hide_render=False
    shot('mid')
