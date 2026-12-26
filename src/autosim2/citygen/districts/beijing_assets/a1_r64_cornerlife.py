"""Third waiting rider, estimated from the P01 and S02 cycle margin.

No photo assets. The new scooter has an ivory helmet, a covered grocery
basket, a lockable top box and a different lamp. The left foot braces the
rider. The turning head uses the same neck-space contract as R30.
"""
from collections import Counter
from math import atan2, degrees
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r10_hongda as hd
from . import a1_r13_cycles as cycle
from . import a1_r16_rider as rig
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_mall import _retain
from .a1_r14_commuters import _append
from .a1_r16_ped import _ramp, _unit
from .a1_r29_portrait import _compact

_ID = "R64_CornerRider"
_T = 20.21
_INSET = 1.875
_BEARING = 333.6
_HEIGHT = .015
_SHIFT = np.array([.036,.014,-.021])


def _materials(mats):
    for key,src,tint in (
        ("cassis","r51_smoke",(.229,.103,.173)),
        ("sleeve","r51_indigo",(.211,.085,.141)),
        ("yoke","r51_ink",(.294,.275,.302)),
        ("collar","r51_funnel",(.188,.126,.151)),
        ("quilt","r51_graphite",(.241,.096,.174)),
        ("mitten","r51_glove",(.064,.056,.082)),
        ("mask","r51_storm",(.587,.598,.546)),
        ("cord","r51_edge",(.105,.094,.098)),
    ):
        mats["r64_rider_"+key] = dict(mats[src],texture_tint_linear=list(tint))
    for key,src,rgb,rough in (
        ("enamel","r13_moss",(.044,.208,.212),.337),
        ("ivory","r51_amber",(.725,.704,.614),.397),
        ("trim","r13_graphite",(.064,.078,.084),.413),
        ("tape","r51_flash",(.477,.553,.524),.39),
        ("apron","r13_saddle",(.165,.134,.106),.68),
        ("beam","r13_optic",(.703,.76,.719),.254),
        ("saddle","r13_saddle",(.091,.075,.072),.56),
        ("boot","r12_canvas",(.124,.093,.087),.693),
    ):
        mats["r64_rider_"+key] = dict(mats[src],base_color=list(rgb),roughness=rough)


def _mirror(m):
    """Reverse the bracing side, brake levers, slotted grips and blanket."""
    for array in (m._verts,m._normals):
        array[:] = [(x,-y,z) for x,y,z in array]
    for faces in m._faces_by_mat.values():
        faces[:] = [(a,c,b) for a,b,c in faces]


def _carry(m):
    """Lean from the lower chest, keeping hips, both boots and wrists fixed."""
    p = np.array(m._verts)
    n = np.array(m._normals)
    def weight(x,y,z):
        return _ramp(z,.934,1.237)*_ramp(x,.145,.01)
    # This shear displaces front and back of the coat, harness, and sleeve
    # equally. Transport split normals by the inverse transpose.
    step = .00002
    gradient = np.column_stack([(weight(*(p+d).T)-weight(*(p-d).T))/(2.*step)
                                for d in np.eye(3)*step])
    transformed = []
    for key,faces in m._faces_by_mat.items():
        refs = np.asarray(faces)
        pairs,ix = np.unique(refs[:,:,[0,2]].reshape(-1,2),axis=0,return_inverse=True)
        vi,ni = (pairs-1).T
        g = gradient[vi]
        normal = n[ni]-g*((n[ni]@_SHIFT)/(1.+g@_SHIFT))[:,None]
        refs[:,:,2] = ix.reshape(-1,3)+len(transformed)+1
        transformed.extend(map(tuple,_unit(normal).tolist()))
        m._faces_by_mat[key] = [tuple(map(tuple,f)) for f in refs.tolist()]
    m._normals = transformed
    p += weight(*p.T)[:,None]*_SHIFT
    m._verts = list(map(tuple,p.tolist()))
    # Replace selected bands on the continuous R51 baffle loops. No decals
    # suspended above the cloth. A separate narrow band borders the cuff.
    source = m._faces_by_mat["r51_indigo"]
    uv = np.asarray(m._uvs)[np.asarray(source)[:,:,1]-1,1]
    q = (uv.max(1)+uv.min(1))*.5
    stripe = ((q>.592)&(q<.635))|((q>.167)&(q<.183))
    if np.sum(stripe)<180:
        raise ValueError("R51 sleeve spacing changed")
    m._faces_by_mat["r64_rider_tape"] = [f for f,u in zip(source,stripe) if u]
    m._faces_by_mat["r51_indigo"] = [f for f,u in zip(source,stripe) if not u]


def _head(m,face):
    """The R51 ear pads and face wrap remain rigid under the new visor."""
    for slot in ("r14_eyes_0","r14_face_0","r14_acetate"):
        del m._faces_by_mat[slot]
    # R63 and R51 both use a 535 mm neck socket. The shell and balaclava
    # already have the pitch and yaw below baked in before mirroring.
    face._faces_by_mat = {k:face._faces_by_mat[k] for k in ("r14_face_0","r29_eyes_0")}
    _compact(face)
    _append(m,face,(0.,0.,0.),-1.5,7.5)
    _mirror(m)
    # OBJ stores centimetres to three decimals. At a corneal pole two
    # close samples may collapse when the tilted cap is re-quantised.
    eye = m._faces_by_mat["r29_eyes_0"]
    p = np.round(np.asarray(m._verts)*100000.)
    a,b,c = p[np.asarray(eye)[:,:,0]-1].transpose(1,0,2)
    good = np.any(np.cross(b-a,c-a)!=0.,axis=1)
    m._faces_by_mat["r29_eyes_0"] = [f for f,k in zip(eye,good) if k]
    _compact(m)


def _kit(m):
    """Alter the R51 nose, luggage rack and basket without moving controls."""
    v = np.asarray(m._verts)
    for key in ("r13_graphite","r13_optic","r13_alloy","r13_saddle"):
        faces = m._faces_by_mat[key]
        xyz = v[np.asarray(faces)[:,:,0]-1]
        x,y,z = xyz.mean(1).T
        # Remove the original side-by-side optical insert and pillion rest.
        old = ((x>.455)&(z>.883)&(abs(y)<.15))|((x<-.675)&(z>.714))
        m._faces_by_mat[key] = [f for f,use in zip(faces,old) if not use]
    extra = MeshBuilder()
    p = rig._part(extra)
    trim,alloy = "r64_rider_trim","r13_alloy"
    body,tape = "r64_rider_enamel","r64_rider_tape"
    # A single oval projector with a rubber weather seal in a shallow cowl.
    p.oval(trim,.496,0.,.955,.048,.118,.064,24)
    p.oval(alloy,.522,0.,.955,.028,.092,.053,24)
    p.oval(trim,.533,0.,.955,.021,.086,.048,24)
    p.oval("r64_rider_beam",.54,0.,.955,.019,.078,.041,24)
    for d in (-1.,1.):
        p.oval("r13_honey",.524,.099*d,.953,.012,.014,.027,12)
    # Retain the original rack and bolt a hinged hard case to its plate.
    p.box(-.799,0.,.701,.198,.213,.022,trim)
    def box(slot,rows):
        p.shell(slot,[(z,-.799,0.,a,b) for z,a,b in rows],24,.63)
    box(trim,[(.715,.101,.11),(.733,.126,.144),(.82,.162,.186),(.89,.173,.195)])
    box(body,[(.886,.173,.195),(.902,.176,.197),(.96,.162,.19),
              (.992,.133,.163),(1.009,.093,.117),(1.012,.026,.055)])
    box(tape,[(.813,.162,.186),(.828,.166,.19)])
    box("r13_tire",[(.884,.175,.198),(.901,.177,.2)])
    p.box(-.974,0.,.837,.016,.064,.058,trim)
    p.link(alloy,(-.983,0.,.866),(-.987,0.,.866),.009,n=10)
    for d in (-1.,1.):
        cycle._pipe(p,"r13_rear",[(-.968,d*.04,.879),(-.963,d*.092,.879),
                                  (-.945,d*.13,.879),(-.909,d*.17,.879)],.012,8)
    # Canvas shopping bag and folded top. The base bears on the wire rack.
    cloth = "r64_rider_apron"
    p.shell(cloth,[(.563,.736,0.,.072,.122),(.59,.737,0.,.089,.131),
                   (.736,.732,.004,.094,.134),(.783,.739,.008,.089,.127),
                   (.795,.718,.004,.066,.119)],20,.51)
    p.shell("r64_rider_cord",[(.777,.732,.008,.099,.132),(.798,.729,.007,.096,.135),
                             (.812,.726,.006,.083,.123)],20,.54)
    for d in (-1.,1.):
        x = .728+.054*d
        cycle._pipe(p,trim,[(x,-.081,.804),(x-.016*d,-.066,.84),(x-.028*d,-.035,.853),
                            (x-.027*d,.031,.853),(x-.016*d,.071,.841),(x,.086,.804)],.006,8)
    _smooth(extra)
    share_smooth_vertices(extra)
    _append(m,extra,(0.,0.,0.))
    _mirror(m)
    _compact(m)


def finish_cornerlife(scene,folder):
    if scene.get("r64_cornerlife"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    actors = {a["id"]:a for a in scene["props"]}
    if _ID in actors or "R63_Exit_head" not in specs:
        raise ValueError("Expected R63 before CornerRider")
    _materials(scene["materials"])
    def read(key):
        m = MeshBuilder()
        _retain(m,(root/specs[key]["obj_path"]).read_text("utf8"),Counter())
        return m
    pair = next(w for w in scene["r33_scooters"] if w["role"]=="ScooterStop")
    bike,body,head = [read(actors[pair[k+"_id"]]["mesh_id"]) for k in ("scooter","body","head")]
    _kit(bike)
    _mirror(body)
    _carry(body)
    _head(head,read("R63_Exit_head"))
    point = hd.street_edge(_T,1.,-_INSET)
    origin = [*point,_HEIGHT]
    joint = (np.array(pair["pivot_local_m"])+_SHIFT).tolist()
    pivot = list(_Part(head,point,_HEIGHT,_BEARING).p(*joint))

    def emit(mesh,suffix,anchor,remap):
        name = _ID+suffix
        mesh.name = name
        slots = mesh.materials_used
        mapping = {k:("r64_rider_"+v if not v.startswith("r63_") else v) for k,v in remap.items()}
        if not (set(mapping)<=set(slots) and (set(slots)|set(mapping.values()))<=scene["materials"].keys()):
            raise ValueError("Missing rider slot: "+name)
        rel = "meshes/"+name+".obj"
        mesh.export_obj(root/rel)
        scene["custom_meshes"].append(dict(id=name,obj_path=rel,materials=slots,
                                          category="prop",source="generated"))
        scene["props"].append(dict(id=name,category="props",kind="mesh",mesh_id=name,
            position_en_m=anchor,bearing_deg=_BEARING,pitch_deg=0.,roll_deg=0.,size_m=[1.,1.,1.],
            material=slots[0],material_overrides=mapping,cast_shadow=True,
            tags=["R64_CornerLife"],source="generated"))
        for key in ("r09_import_normals","r64_meshes"):
            scene.setdefault(key,[]).append(name)
    emit(bike,"_bike",origin,dict(r13_garnet="enamel",r16_quilt="quilt",
        r13_saddle="saddle",r13_graphite="trim",r16_piping="tape"))
    emit(body,"",origin,dict(r51_indigo="sleeve",r51_ink="yoke",r12_parka="cassis",
        r51_funnel="collar",r16_mitten="mitten",r51_glove="mitten",r12_canvas="boot"))
    emit(head,"_head",pivot,dict(r33_cider="ivory",r13_garnet="enamel",r51_storm="mask",
        r14_face_0="r63_exit_skin",r29_eyes_0="r63_exit_cornea"))
    w = dict(id=_ID,body_id=_ID,head_id=_ID+"_head",role="CornerRider",
        pivot_en_m=pivot,pivot_local_m=joint,scale=1.,bearing_deg=_BEARING,
        pitch_deg=0.,roll_deg=0.,pitch_range_deg=[-5.,6.],yaw_range_deg=[-13.,13.])
    scene["r30_waiters"].append(w)
    scene["r64_cornerlife"] = dict(**w,scooter_id=_ID+"_bike",support="left",
                                    hd_m=[_T,sum(hd.cross(_T))-_INSET],estimated=True)
    ref = next(c for c in scene["cameras"] if c["id"]=="JunctionRiders")
    eye = hd.street_edge(16.24,1.,.443)
    target = hd.street_edge(_T,1.,-1.56)
    yaw = degrees(atan2(target[0]-eye[0],target[1]-eye[1]))%360.
    scene["cameras"].append(dict(ref,id="CornerRider",focus_id=_ID,position_en_m=[*eye,0.],
        height_above_surface_m=1.18,bearing_deg=yaw,pitch_deg=-4.67,hfov_deg=55.1,
        description="Waiting at the Hongda cycle line, left foot braced and hands on both grips"))
