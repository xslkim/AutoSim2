"""Build the local-coordinate Rongjing commuter bike. Run with Blender 4.2 in background."""
from pathlib import Path
from math import cos, sin, pi, radians
import json
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'assets/street/A1-cycle-v01'
PREV = ROOT/'outputs/v3/r02/cycle'
OUT.mkdir(exist_ok=True, parents=True)
PREV.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
SCENE = bpy.context.scene
SCENE.unit_settings.system = 'METRIC'
V = Vector
T = 2*pi
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))

# Material slots shared by both levels of detail. No baked shadows or image decals.
spec = {
    'cycle_frame': ('FFB40F', .28, .26), 'cycle_charcoal': ('27313B', .43, .3),
    'cycle_tire': ('181D22', .01, .67), 'cycle_metal': ('BAC2C5', .89, .27),
    'cycle_trim': ('F4EEDA', .28, .31), 'cycle_amber': ('FF7704', .18, .24),
    'cycle_lens': ('DD241C', .18, .18),
}
paint, dark, rubber, silver, white, amber, red = list(spec)


def linear(c):
    return tuple((float(int(c[i:i+2],16))/255/12.92 if int(c[i:i+2],16)<11 else
                  ((int(c[i:i+2],16)/255+.055)/1.055)**2.4) for i in (0,2,4))


def material(name, col, met, rough):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*linear(col),1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=met
    if name=='cycle_frame':
        p.inputs['Coat Weight'].default_value=.32
    return m


mats={k:material(k,*v) for k,v in spec.items()}


def add(v,f,m,smooth=True):
    ix=len(verts)
    verts.extend(tuple(q) for q in v)
    faces.extend(tuple(ix+j for j in q) for q in f)
    slots.extend([list(mats).index(m)]*len(f))
    shading.extend([smooth]*len(f))


def loft(rings,m,closed=False,smooth=True):
    n=len(rings[0])
    a=n*len(rings)
    f=[(j+i,j+(i+1)%n,(j+n+(i+1)%n)%a,(j+n+i)%a)
       for j in range(0,a if closed else a-n,n) for i in range(n)]
    if not closed:
        f.extend([tuple(reversed(range(n))),tuple(range(a-n,a))])
    add([p for ring in rings for p in ring],f,m,smooth)
    if not closed:
        shading[-2:]=[False,False]


def tube(pts,rad,m,n=8,closed=False):
    pts=list(map(V,pts))
    n=n if fine else max(4,n//2)
    rings=[]
    guide=None
    for i,p in enumerate(pts):
        tangent=(pts[(i+1)%len(pts) if closed else min(i+1,len(pts)-1)]-
                 pts[i-1 if closed else max(i-1,0)]).normalized()
        if guide is None:
            guide=Y if abs(tangent.y)<.94 else Z
        side=tangent.cross(guide).normalized()
        guide=side.cross(tangent).normalized()
        r=rad[i] if isinstance(rad,(tuple,list)) else rad
        rings.append([p+r*(guide*cos(T*j/n)+side*sin(T*j/n)) for j in range(n)])
    loft(rings,m,closed)


def rod(a,b,r,m,n=8):
    tube([a,b],r,m,n)


def arcpath(a,b,c,d,steps=10):
    a,b,c,d=map(V,(a,b,c,d))
    steps=steps if fine else max(3,steps//2)
    return [a*(1-t)**3+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
            for t in [i/steps for i in range(steps+1)]]


def rect(center,w,h,r,k=4,axes=(X,Y)):
    a,b=axes
    k=k if fine else 1
    return [V(center)+(v*(w/2-r)+r*cos(t))*a+(u*(h/2-r)+r*sin(t))*b
            for i,(v,u) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
            for t in [(i+j/k)*pi/2 for j in range(k+1)]]


def block(c,dim,m,r=.0018,rot=0):
    a,b,h=dim
    r=min(r,a*.46,b*.46,h*.46)
    mat=Matrix.Rotation(rot,3,'Y')
    rings=[]
    rows=[(-h/2,.8*r),(-h/2+r,0),(h/2-r,0),(h/2,.8*r)] if fine else [(-h/2,0),(h/2,0)]
    for z,e in rows:
        rings.append([V(c)+mat@p for p in rect((0,0,z),a-2*e,b-2*e,r-e,2)])
    loft(rings,m,smooth=False)


def tire(x,profile,m,n):
    rings=[]
    for i in range(n):
        t=i*T/n
        rings.append([(x+r*cos(t),y,.31+r*sin(t)) for r,y in profile])
    loft(rings,m,True)


def fender(x,start,stop):
    rings=[]
    for i in range(25 if fine else 13):
        t=radians(start+(stop-start)*i/(24 if fine else 12))
        rings.append([(x+r*cos(t),y,.31+r*sin(t)) for r,y in
                      [(.315,-.033),(.328,-.031),(.337,-.022),(.34,0),(.337,.022),
                       (.328,.031),(.315,.033),(.314,.029),(.331,0),(.314,-.029)]])
    loft(rings,dark)
    if fine:
        for side in [-1,1]:
            t=radians(start+6 if x>0 else stop-6)
            rod((x,.052*side,.31),(x+.327*cos(t),.031*side,.31+.327*sin(t)),.0027,silver,6)


def wheel(x):
    n=64 if fine else 28
    profile=[(.258,-.016),(.278,-.024),(.295,-.023),(.306,-.015),
             (.31,-.006),(.31,.006),(.306,.015),(.295,.023),(.278,.024),(.258,.016)]
    tire(x,profile if fine else [(.26,-.019),(.294,-.023),(.31,0),(.294,.023),(.26,.019)],rubber,n)
    tire(x,[(.243,-.011),(.251,-.017),(.265,-.017),(.265,.017),(.251,.017),(.243,.011)],paint,n)
    if fine:
        for s in [-1,1]:
            tire(x,[(.27,s*.020),(.273,s*.0214),(.274,s*.0185),(.269,s*.017)],white,n)
            tire(x,[(.245,s*.012),(.25,s*.0176),(.253,s*.0176),(.25,s*.012)],silver,n)
    for y0,y1,r,m in [(-.046,.046,.029,silver),(-.08,.08,.011,dark),(-.043,-.028,.043,dark),
                      (.028,.043,.043,dark)]:
        rod((x,y0,.31),(x,y1,.31),r,m,20)
    count=32 if fine else 12
    for i in range(count):
        t=T*i/count
        p=t+(.46 if i%4<2 else -.46)
        side=1 if i%2 else -1
        rod((x+.036*cos(p),.035*side,.31+.036*sin(p)),(x+.25*cos(t),0,.31+.25*sin(t)),
            .00135 if fine else .002,silver,5)
    for side in [-1,1]:
        rod((x,side*.061,.31),(x,side*.072,.31),.017,silver,6)
    t=.48 if x>0 else 2.87
    block((x+.202*cos(t),0,.31+.202*sin(t)),(.03,.012,.085),amber,.004,-t)
    if fine:
        for i in range(72):
            t=i*T/72
            for s in [-1,1]:
                # Fine shoulder tread broken up at the centre line.
                rod((x+.309*cos(t),s*.005,.31+.309*sin(t)),
                    (x+.298*cos(t+.017),s*.019,.31+.298*sin(t+.017)),.0013,rubber,4)
    fender(x,53 if x>0 else 21,162 if x>0 else 184)


def frame():
    # Bent low-step aluminium tube, paired stays and a telescopic seat post.
    bb=(-.08,0,.305)
    tube(arcpath(bb,(.19,0,.33),(.22,0,.53),(.356,0,.707)),.041,paint,14)
    tube(arcpath((-.144,0,.491),(.045,0,.454),(.16,0,.528),(.337,0,.756)),.017,paint,10)
    rod(bb,(-.232,0,.703),.031,paint,14)
    rod((-.232,0,.703),(-.286,0,.852),.017,silver,12)
    rod((-.222,0,.673),(-.232,0,.705),.037,dark,14)
    block((-.263,0,.689),(.042,.04,.025),dark,.006)
    rod((-.167,0,.533),(-.187,0,.585),.0318,white,14)
    rod((-.168,0,.535),(-.17,0,.541),.0322,dark,14)
    for s in [-1,1]:
        tube([(-.54,s*.055,.31),(-.35,s*.059,.557),(-.221,s*.02,.664)],.0135,paint,10)
        rod((-.54,s*.055,.31),(-.08,s*.035,.305),.016,paint,10)
        rod((-.54,s*.046,.31),(-.54,s*.06,.31),.029,paint,14)
        tube(arcpath((.54,s*.055,.31),(.46,s*.052,.372),(.447,s*.045,.572),(.368,s*.025,.662)),
             .019,paint,10)
        rod((.54,s*.045,.31),(.54,s*.061,.31),.027,paint,14)
    rod((.38,0,.623),(.32,0,.819),.037,paint,16)
    rod((.371,0,.648),(.366,0,.665),.039,dark,16)
    rod((.33,0,.788),(.32,0,.82),.038,white,14)
    rod((.32,0,.82),(.278,0,.958),.019,dark,12)
    rod((.318,0,.825),(.312,0,.845),.026,silver,12)
    # Moulded urban saddle, rails and rear LED.
    for s in [-1,1]:
        tube([(-.372,s*.054,.853),(-.289,s*.023,.831),(-.217,s*.014,.853)],.005,silver,8)
    rings=[]
    for x,w,h,z in [(-.408,.043,.014,.887),(-.393,.081,.031,.884),(-.356,.096,.033,.879),
                    (-.311,.088,.029,.873),(-.254,.047,.022,.87),(-.18,.032,.021,.872),
                    (-.154,.018,.014,.876),(-.148,.005,.004,.876)]:
        rings.append([(x,w*cos(a),z+h*sin(a)) for a in [j*T/16 for j in range(16)]])
    loft(rings,rubber)
    block((-.392,0,.85),(.048,.103,.029),dark,.009)
    block((-.417,0,.85),(.009,.079,.018),red,.004)
    # Curved lock body, clasp and the rear mudguard reflector.
    tube([(-.352,-.055,.536),(-.395,-.051,.595),(-.415,-.039,.626),
          (-.419,0,.637),(-.415,.039,.626),(-.395,.051,.595),(-.352,.055,.536)],.023,dark,12)
    for s in [-1,1]:
        block((-.374,.06*s,.562),(.095,.038,.112),dark,.015,-.48)
        block((-.38,.08*s,.567),(.053,.005,.046),paint,.002,-.48)
        block((-.39,.084*s,.575),(.026,.005,.005),white,.001,-.48)
    block((-.874,0,.364),(.022,.061,.04),dark,.007,.16)
    block((-.884,0,.367),(.009,.048,.028),red,.004,.16)
    tube([(-.292,.052,.307),(-.306,.108,.274),(-.374,.181,.016)],.009,dark)
    block((-.375,.182,.009),(.06,.032,.018),rubber,.007)

def drive():
    # Enclosed chain case tangent to rear hub and front chainring.
    aa=[(-.08+.103*cos(t),.305+.103*sin(t)) for t in [pi/2-i*pi/18 for i in range(19)]]
    aa += [(-.54+.052*cos(t),.31+.052*sin(t)) for t in [-pi/2-i*pi/10 for i in range(11)]]
    loft([[(x,y,z) for x,z in aa] for y in [-.079,-.054]],dark)
    tube([(x,-.081,z) for x,z in aa],.0038,paint,6,True)
    rod((-.08,-.086,.305),(-.08,.063,.305),.077,dark,24)
    rod((-.08,-.09,.305),(-.08,-.086,.305),.061,paint,24)
    rod((-.08,-.094,.305),(-.08,-.09,.305),.041,dark,24)
    if fine:
        for i in range(5):
            a=T*i/5
            x,z=-.08+.05*cos(a),.305+.05*sin(a)
            rod((x,-.094,z),(x,-.084,z),.005,silver,6)
    for s in [-1,1]:
        x,z=-.08-.123*s,.305+.094*s
        y=s*.099
        rod((-.08,y,.305),(x,y,z),.0155,silver,10)
        rod((-.08,y*.55,.305),(-.08,y*1.16,.305),.021,silver,14)
        rod((-.08,y*1.16,.305),(-.08,y*1.18,.305),.011,dark,8)
        rod((x,y*.9,z),(x,s*.204,z),.008,silver,8)
        for u in [-1,1]:
            block((x+u*.036,s*.16,z),(.017,.092,.024),rubber,.003)
            block((x+u*.045,s*.16,z),(.004,.074,.012),amber,.001)
            block((x,s*(.16+.042*u),z),(.081,.012,.024),dark,.005)


def cockpit():
    rod((.273,-.038,.961),(.273,.038,.961),.031,dark,16)
    for s in [-1,1]:
        tube([(.273,0,.96),(.272,.089*s,.967),(.262,.133*s,.995),
              (.246,.169*s,1.006),(.199,.293*s,1.01)],.012,dark,12)
        rod((.242,.177*s,1.006),(.197,.296*s,1.01),.018,rubber,14)
        rod((.249,.161*s,1.006),(.242,.18*s,1.006),.018,silver,10)
        rod((.2,.29*s,1.01),(.195,.299*s,1.01),.018,dark,14)
        if fine:
            for j in range(8):
                xx=.236-.0046*j
                y=(.193+.012*j)*s
                rod((xx,y,1.006+.0004*j),(xx-.001,y+s*.003,1.006+.0004*j),.0187,rubber,12)
        tube([(.249,.162*s,1.006),(.29,.177*s,1.003),(.28,.221*s,.983),
              (.257,.267*s,.977)],.0065,silver,7)
        tube(arcpath((.29,.175*s,1.002),(.345,.19*s,.88),
                     (.222,.076*s,.822),(.336,.022*s,.74)),.0035,rubber,6)
    rod((.26,-.13,.988),(.26,-.13,1.04),.009,silver)
    tube([(.26,-.13,1.017),(.26,-.13,1.035),(.26,-.13,1.044)],
         [.027,.022,.01],dark,14)
    rod((.276,0,.968),(.263,0,1.008),.018,dark)
    block((.257,0,1.015),(.069,.098,.019),dark,.008,-.36)
    block((.254,0,1.025),(.052,.082,.005),white,.002,-.36)
    block((.251,0,1.028),(.039,.063,.005),dark,.002,-.36)


def basket():
    def rim(z):
        t=(z-.702)/.226
        return rect((.557+.008*t,0,z),.244+.057*t,.315+.078*t,.032+.011*t)
    for s in [-1,1]:
        tube([(.356,s*.02,.714),(.449,s*.097,.683),(.654,s*.089,.698)],.009,dark)
        tube([(.54,.063*s,.31),(.585,.076*s,.53),(.641,s*.096,.698)],.006,silver,7)
    for z in [.705,.809,.916,.927]:
        tube(rim(z),.006 if z>.9 else .004,dark,8,True)
    a,b=rim(.705),rim(.916)
    for i,(p,q) in enumerate(zip(a,b)):
        tube([p,q],.0035,dark,6)
        j=(i+1)%len(a)
        span=(a[j]-p).length
        if span<.03:continue
        count=int(span/(.021 if fine else .052))+1
        for k in range(1,count):
            t=k/count
            rod(p.lerp(a[j],t),q.lerp(b[j],t),.00215 if fine else .003,dark,5)
    for i in range(11 if fine else 5):
        y=(i/(10 if fine else 4)-.5)*.258
        rod((.438,y,.706),(.679,y,.706),.003,dark,6)
    # Recessed front plate with a pair of original directional stripes.
    block((.71,0,.854),(.014,.199,.093),dark,.005,.166)
    block((.718,0,.854),(.004,.179,.073),paint,.001,.166)
    for i in range(2):
        for s in [-1,1]:
            rod((.723,(-.04+.046*i),.855),
                (.723+s*.0036,-.012+.046*i,.855+s*.022),.005,dark,6)
    rod((.635,0,.686),(.716,0,.686),.033,dark,18)
    rod((.715,0,.686),(.723,0,.686),.028,silver,18)
    rod((.722,0,.686),(.726,0,.686),.021,white,18)


def create(lod):
    global verts, faces, slots, shading, fine
    fine=lod==0
    verts,faces,slots,shading=[],[],[],[]
    for x in [-.54,.54]:
        wheel(x)
    frame()
    drive()
    cockpit()
    basket()
    name='A1_Cycle_LOD'+str(lod)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in mats.values():mesh.materials.append(m)
    for i,p in enumerate(mesh.polygons):
        p.material_index=slots[i]
        p.use_smooth=shading[i]
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    nonmanifold=sum(not e.is_manifold for e in bm.edges)
    zero=sum(f.calc_area()<1e-11 for f in bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    SCENE.collection.objects.link(obj)
    # Material colours only. Keep one UV set for the CityIR static-mesh path.
    uv=mesh.uv_layers.new(name='UVMap')
    for f in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        for i in f.loop_indices:
            p=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=(p[(axis+1)%3],p[(axis+2)%3])
    lo=[min(v[i] for v in verts) for i in range(3)]
    hi=[max(v[i] for v in verts) for i in range(3)]
    info={'mesh':name,'triangles':len(mesh.polygons),'vertices':len(mesh.vertices),
          'min_m':lo,'max_m':hi,'nonmanifold_edges':nonmanifold,'zero_area':zero}
    print('CHECK',info,flush=True)
    assert zero==nonmanifold==0 and abs(lo[2])<1e-6
    return obj,info

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj


def export(obj):
    select(obj)
    name=obj.name
    # CityGen OBJ stores ENU world coordinates in centimetres, no axis swap.
    bpy.ops.wm.obj_export(filepath=str(OUT/(name+'.obj')),export_selected_objects=True,
        export_materials=True,forward_axis='Y',up_axis='Z',global_scale=100.0,export_normals=True,
        export_uv=True,export_triangulated_mesh=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',
                             use_selection=True,export_cameras=False,export_lights=False)
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},
        axis_forward='-Y',axis_up='Z',bake_anim=False,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE')


def studio(obj):
    scene=SCENE
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=4
    scene.render.threads_mode='FIXED'
    scene.render.threads=6
    scene.render.resolution_x=1440
    scene.render.resolution_y=960
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Softbox sky')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.43,.53,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.43
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.0001))
    floor=bpy.context.object
    floor.name='Preview floor'
    floor.data.materials.append(material('Concrete sample','9AA6A7',.025,.76))
    def aim(o,target=(0,0,.54)):
        o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
    for xyz,energy,dim,col in [((1,-2.2,3.9),310,2.65,(1,.92,.82)),
                             ((-2.4,1.9,3.6),460,2.1,(.78,.88,1)),
                             ((3,2,2.6),150,2.2,(1,.88,.78))]:
        bpy.ops.object.light_add(type='AREA',location=xyz)
        l=bpy.context.object
        l.data.energy=energy
        l.data.shape='DISK'
        l.data.size=dim
        l.data.color=col
        aim(l)
    bpy.ops.object.camera_add(location=(1.95,-3.75,1.71))
    cam=bpy.context.object
    scene.camera=cam
    cam.data.lens=75
    aim(cam,(0,0,.512))
    select(obj)
    scene.render.filepath=str(PREV/'cycle.png')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'A1_Cycle.blend'))
    bpy.ops.render.render(write_still=True)
    cam.location=(-2.18,3.43,1.39)
    cam.data.lens=72
    aim(cam,(0,0,.5))
    scene.render.filepath=str(PREV/'rear.png')
    scene.render.resolution_percentage=75
    bpy.ops.render.render(write_still=True)


info={'units':'metre, OBJ centimetre','front':'+X','up':'+Z','wheelbase_m':1.08,
      'wheel_radius_m':.31,'lod':[],'materials':{}}
for key,(c,m,r) in spec.items():
    info['materials'][key]=dict(base_color=[round(int(c[i:i+2],16)/255,5) for i in (0,2,4)],metallic=m,roughness=r)
objects=[]
for level in (0,1):
    item,report=create(level)
    objects.append(item)
    info['lod'].append(report)
    export(item)
objects[1].hide_render=True
objects[1].hide_set(True)
(OUT/'model.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
studio(objects[0])
