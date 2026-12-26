"""R60. Two close passes on the way into Rongjing A1.

Fit the white jacket's mask to its own cheek and bridge. Set the sleeve
bends in elbow space, leaving the R08 animation, soles and sockets intact.
The green walker's one-piece head has its own sight line, as his original
rig has no separate eye or lid joints. Dimensions in local mm unless noted.
"""
from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r14_commuters import _append
from .a1_r16_ped import _ramp, _unit
from .a1_r29_portrait import _compact, EYE_X, EYE_Z, CENTRES
from .a1_r43_outerwear import _cord
from .a1_r45_waiting import _rotation, _sweep, _normals
from .a1_r50_coat import _roll
from .a1_r59_commuters import _finish_portrait


_WHITE = "R08_Walk_03"
_GREEN = "R14_Walk_03"
_NORTH = "R08_Walk_00"


def _make_colours(mats):
    for label,base,tint in (
        ("bridge","r33_r18_night_veil",(.159,.192,.216)),
        ("shell","r33_r18_night_veil",(.092,.122,.148)),
        ("piping","r33_r12_webbing",(.071,.092,.120)),
        ("ivory","r41_jacket_r33_r12_fleece_chest",(.795,.814,.785)),
        ("sleeve","r41_sleeve_r33_r12_fleece",(.802,.829,.790)),
        ("cuff","r33_r12_webbing",(.331,.344,.317)),
        ("skin","r47_steps_skin",(.714,.681,.649)),
        ("palm","r50_palm",(.944,1.008,1.042)),
        ("trim","r41_shoe_r33_r12_webbing",(.121,.138,.153)),
        ("fir","r50_chest",(.071,.167,.163)),
        ("moss","r50_arm",(.074,.175,.168)),
        ("saddle","r50_yoke",(.047,.061,.061)),
        ("flap","r50_shoulder",(.045,.057,.060)),
        ("merino","r50_rib",(.12,.127,.121)),
        ("slate","r33_r12_denim",(.121,.146,.162)),
        ("mist","r51_north_skin",(.837,.839,.807)),
        ("frame","r35_r14_hair_0",(.19,.096,.052)),
        ("canvas","r41_shoe_r33_r12_canvas",(.553,.527,.457)),
    ):
        mats["r60_"+label] = dict(mats[base],texture_tint_linear=list(tint),
                                   specular=min(mats[base]["specular"],.243))
    for label,key,tint in (("root","r14_root_2",(.032,.024,.022)),
                           ("lock","r14_lock_2",(.051,.036,.031)),
                           ("nail","r50_nail",(.593,.343,.264))):
        mats["r60_"+label] = dict(mats[key],base_color=list(tint),specular=.217)
    mats["r60_ear"] = dict(mats["r18_elastic"],base_color=[.215,.238,.243],
                            roughness=.77,specular=.18)


def _outer(tri,a,z):
    """Radial hit on the external skin. Discard the mouth's internal walls."""
    lo,hi = tri[:,:,2].min(1),tri[:,:,2].max(1)
    radii = []
    for angle,h in zip(a.ravel(),z.ravel()):
        x,y = cos(angle),sin(angle)
        t = tri[(lo<=h)&(hi>=h)]
        u = x*t[:,:,1]-y*t[:,:,0]
        v = t[:,:,2]-h
        w = u*np.roll(v,-1,1)-v*np.roll(u,-1,1)
        ok = ((w.min(1)>=-1.e-8)|(w.max(1)<=1.e-8))&(abs(w.sum(1))>1.e-8)
        weights = np.roll(w[ok],-1,1)
        r = x*t[ok,:,0]+y*t[ok,:,1]
        radii.append(np.max((r*weights).sum(1)/weights.sum(1),initial=0.))
    return np.asarray(radii).reshape(a.shape)


def _mask(m):
    # Angular pattern measured from 14 mm in front of the head pivot. The
    # pleats open at the nose and gather toward the cheek attachments.
    del m._faces_by_mat["r18_elastic"],m._faces_by_mat["r18_night"]
    face = np.asarray(m._faces_by_mat["r14_face_2"])[:,:,0]-1
    tri = np.asarray(m._verts)[face]*1000.-[14.,0.,0.]
    t,v = np.meshgrid(np.linspace(-1.,1.,53),np.linspace(0.,1.,39))
    u = abs(t)
    a = t*np.deg2rad(62.-4.*v)
    bottom = 18.5+46.*u**1.68
    top = 113.5+12.3*np.exp(-(u/.267)**2)-3.*u**2
    z = bottom+(top-bottom)*v
    skin = _outer(tri,a,z)
    # An open mouth seam can let a ray pass through the entire head.
    # Span this tiny interruption with the neighbouring lip sections.
    for row in skin:
        miss = np.where(row<36.)[0]
        good = np.where(row>=36.)[0]
        if 0<len(miss)<5:
            row[miss] = np.interp(miss,good,row[good])
    if skin.min()<36.:
        raise ValueError("R60 missing facial surface")
    # Ease the pattern over the nose and chin without embossing the lips.
    centre = np.interp(v,[0.,.06,.18,.37,.58,.76,.88,1.],
                  [78.,96.,108.,115.,120.,121.,116.,104.])
    structure = centre-(21.+7.*v)*u**1.34
    pleat = (np.sin(6.*np.pi*v+.4*t)+.35*np.sin(12.*np.pi*v+.3*t))
    crease = (1.59+3.26*u)*pleat+1.46*np.sin(18.*v+22.*t)*u
    pull = _ramp(u,1.,.53)*_ramp(v,0.,.125)*_ramp(v,1.,.819)
    # At the mouth each pleat bridges the full width of the cheeks.
    fold = _ramp(v,.11,.37)*_ramp(v,.85,.59)
    brace = 3.2*fold+3.4*np.exp(-((v-.25)/.19)**2)
    r = skin+1.36+pull*np.maximum(2.,structure+brace-skin+crease)
    for axis in (0,1,0,1):
        pad = np.pad(r,((1,1),(0,0)) if axis==0 else ((0,0),(1,1)),mode="edge")
        r = np.maximum(skin+1.22,r+np.diff(pad,n=2,axis=axis)*.23)
    grid = np.stack((14.+r*np.cos(a),r*np.sin(a),z),axis=-1)
    k = len(m._verts)+1
    h = len(m._normals)+1
    tex = len(m._uvs)+1
    surf = _unit(np.cross(np.gradient(grid,axis=1),
                          np.gradient(grid,axis=0)).reshape(-1,3))
    m._verts.extend(map(tuple,(grid.reshape(-1,3)*.001).tolist()))
    m._normals.extend(map(tuple,surf.tolist()))
    uv = np.stack((.5+.395*t,z/264.),axis=2)
    m._uvs.extend(map(tuple,uv.reshape(-1,2).tolist()))

    def ref(i,j):
        offset = i*t.shape[1]+j
        return (k+offset,tex+offset,h+offset)
    for i in range(t.shape[0]-1):
        for j in range(t.shape[1]-1):
            key = "r18_night"
            if j in (0,1,50,51) or i in (0,37):
                key = "r60_piping"
            elif i>=35 and abs(j-25.5)<12:
                key = "r60_bridge"
            p,q,b,c = ref(i,j),ref(i,j+1),ref(i+1,j+1),ref(i+1,j)
            m._faces_by_mat.setdefault(key,[]).extend(((p,q,b),(p,b,c)))
    _cord(m,"r60_bridge",grid[-1],1.28)
    _cord(m,"r60_piping",grid[0],1.24)
    m._faces_by_mat["r60_ear"] = []
    for j,d in ((0,-1),(-1,1)):
        # The ear hides the middle of the elastic. Both tips terminate
        # inside the cheek binding rather than in the air behind it.
        _cord(m,"r60_piping",grid[:,j],1.36)
        top,bottom = grid[-3,j],grid[3,j]
        points = [(43.,76.,118.),(32.,74.3,127.),(26.,75.8,137.),
                  (20.,76.4,145.),(12.,74.5,148.),(5.,73.4,145.),
                  (0.,71.9,140.),(-2.,71.,130.),(-2.,68.6,121.),
                  (1.,66.1,111.),(6.,64.7,103.),(13.,64.1,96.),
                  (24.,64.1,85.),(37.,64.7,76.)]
        path = np.vstack((top,np.asarray(points)*[1.,d,1.],bottom))
        _sweep(m,"r60_ear",path,[(1.16,1.64)]*len(path),
               basis=(0.,0.,1.),steps=8)


def _groom(m,style):
    # Relax the compressed beanie crown on the green passer, and tuck
    # the angular pompadour of the white jacket at its two temples.
    v = np.array(m._verts)
    for layer in ("hair","root","lock"):
        key = f"r14_{layer}_{style}"
        ids = np.unique(np.asarray(m._faces_by_mat[key])[:,:,0])-1
        x,y,z = v[ids].T
        taper = _ramp(z,.152,.227)
        if style==0:
            v[ids,1] *= 1.+.077*taper
            v[ids,2] -= .010*_ramp(z,.214,.272)
            v[ids,0] -= .0032*_ramp(x,.048,.089)*_ramp(z,.241,.212)
        else:
            v[ids,0] -= .007*_ramp(x,.066,.119)*taper
            v[ids,2] += (.0021*np.sin(y*65.+x*15.)-.003)*taper
        if layer=="hair":
            _normals(m,v,key)
    m._verts = list(map(tuple,v.tolist()))


def _traveller(load):
    """Keep the dark hair, frames and green coat of the second passer."""
    m = load("R50_North_head")
    for k in ("r18_rust","r18_oat","r12_suede"):
        del m._faces_by_mat[k]
    v = np.asarray(m._verts)
    ids = np.unique(np.asarray(m._faces_by_mat["r14_face_0"])[:,:,0])-1
    x,y,z = v[ids].T
    temple = _ramp(z,.159,.202)*_ramp(abs(y),.023,.058)
    v[ids,1] *= 1.-.128*temple+.055*_ramp(z,.112,.051)*_ramp(z,.007,.037)
    v[ids,2] -= .006*temple
    v[ids,0] += .0036*_ramp(x,.069,.096)*np.exp(-((z-.041)/.021)**2)
    _normals(m,v,"r14_face_0")
    m._verts = list(map(tuple,v.tolist()))
    for side,d in (("l",1),("r",-1)):
        globe = load("R50_North_eye_"+side)
        _append(m,globe,(EYE_X,d*CENTRES[0],EYE_Z),-3.2,2.55-.42*d)
    return m


def _bend(m,d):
    """A relaxed hand, carried slightly ahead of the elbow on one side."""
    # The top of the piece rotates about its seam centre, not the rig's
    # inboard shoulder offset. Both moving halves keep their overlap.
    a = _rotation(radians(9.8 if d>0 else 4.7),radians(-2.2*d))
    centre = np.array([0.,.038*d,0.])
    v = np.asarray(m._verts)
    n = np.asarray(m._normals)
    # Flex the long fingers at slightly staggered proximal joints. The
    # nail beds use the same pivot and follow the fingertip without sliding.
    for digit in range(4):
        start = 216+160*digit
        slot = m._faces_by_mat["r14_skin_0"]
        bed = m._faces_by_mat["r14_nail_0"]
        palm = np.asarray(slot[start:start+160])-1
        pivot = v[palm[79,2,0]]
        flex = (.296,.317,.309,.255)[digit]*(1. if d>0 else 1.27)
        for group in (palm,np.asarray(bed[80*digit:80*(digit+1)])-1):
            ids = np.unique(group[:,:,0])
            x,y,z = (v[ids]-pivot).T
            t = _ramp(np.hypot(y,z)*np.sign(-z-y*d),-.009,.019)
            u,w = np.cos(t*flex),-d*np.sin(t*flex)
            v[ids] = np.stack((x-.0019*(digit-1.5)*t,
                               u*y-w*z,w*y+u*z),axis=1)+pivot
    # Gradual pronation through the distal cuff with a slight knuckle fan.
    for key in ("r14_skin_0","r14_nail_0"):
        refs = np.asarray(m._faces_by_mat[key])-1
        ids = np.unique(refs[:,:,0])
        hand = v[ids]-[.002,d*.024,-.284]
        x,y,z = hand.T
        t = _ramp(z,-.004,-.073)
        turn = t*d*(-.395 if d>0 else -.22)
        u,w = np.cos(turn),np.sin(turn)
        points = np.stack((u*x-w*y+.003*t,
                           w*x+u*y+d*.011*t,
                           z+.0035*t*np.sin(71.*x)),axis=1)
        v[ids] = points+[.002,d*.024,-.284]
        j = np.unique(refs[:,:,2])
        n[j] = n[j]@_rotation(0.,d*(-.331 if d>0 else -.194))
    m._verts = list(map(tuple,((v-centre)@a+centre).tolist()))
    m._normals = list(map(tuple,(n@a).tolist()))


def _ankle(m,d):
    # Leave every point in the measured sole and toe box unchanged.
    # Replace only the straight denim plug above the laces.
    # The old heel seam crossed open air at the notch in the outsole.
    # Run both welts along sampled rows of the original upper instead.
    v = np.asarray(m._verts)
    for key,cut,back,count in (("r12_outsole",-.05,0.,112),
                               ("r12_canvas",-.049,-.044,32)):
        faces = m._faces_by_mat[key]
        tri = v[np.asarray(faces)[:,:,0]-1]
        remove = (tri[:,:,2].min(1)>cut)&(tri[:,:,0].max(1)<back)
        if remove.sum()!=count:
            raise ValueError("Unexpected R41 heel section")
        m._faces_by_mat[key] = [f for i,f in enumerate(faces) if not remove[i]]
    for side in (-1,1):
        seam = np.array([[-60.8,20.,-50.],[-59.,19.8,-33.],
                         [-65.14,18.8,-23.],[-62.7,17.6,-13.],
                         [-58.8,17.5,24.],[-53.8,16.6,35.]])
        _cord(m,"r12_outsole",seam*[1.,side,1.],1.13)
    strip = [(-63.,0.,-50.),(-62.1,0.,-33.),(-67.9,0.,-23.),
             (-64.8,0.,-13.),(-60.7,0.,24.),(-55.4,0.,37.)]
    m._faces_by_mat["r60_trim"] = []
    _sweep(m,"r60_trim",strip,[(6.7,1.7)]*len(strip),basis=(0.,1.,0.))
    m._faces_by_mat["r12_denim"].clear()
    a = np.arange(32)*tau/32.
    grid = []
    for z,x,rx,ry in ((14.,-3.,49.,42.),(22.,-4.,53.,45.),(29.,-4.,54.,46.),
                      (34.,-4.,51.,44.),(36.,-4.,49.,41.),(37.,-3.,43.,38.),
                      (52.,-1.,42.,37.),(80.,0.,43.,38.)):
        edge = np.exp(-((z-30.)/13.)**2)
        h = z+edge*(6.*np.cos(a)+1.4*np.sin(3.*a+d))
        grid.append(np.stack((x+rx*np.cos(a),d*.8+ry*np.sin(a),h),axis=-1))
    _roll(m,np.asarray(grid),["r60_trim"]*5+["r12_denim"]*2,1.)
    _cord(m,"r60_piping",np.vstack((grid[1],grid[1][0])),.79)


def finish_passers(scene,folder):
    if scene.get("r60_passers"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    props = {p["id"]:p for p in scene["props"]}
    mats = scene["materials"]
    _make_colours(mats)
    changed = []
    actors = []

    def load(mid):
        m = MeshBuilder(mid)
        _retain(m,(root/specs[mid]["obj_path"]).read_text("utf8"),Counter())
        return m

    def emit(actor,m,part):
        mid = "R60_"+("Steps_" if actor["id"].startswith(_WHITE) else "Plaza_")+part
        if mid in specs:
            raise ValueError("Unexpected duplicate "+mid)
        if part=="head" or part.startswith("lower"):
            _finish_portrait(m)
        _compact(m)
        m.name = mid
        rel = "meshes/"+mid+".obj"
        m.export_obj(root/rel)
        spec = dict(specs[actor["mesh_id"]],id=mid,obj_path=rel,materials=m.materials_used)
        actor["mesh_id"] = mid
        specs[mid] = spec
        scene["custom_meshes"].append(spec)
        scene.setdefault("r09_import_normals",[]).append(mid)
        changed.append(mid)

    for person in (_WHITE,_GREEN):
        white = person==_WHITE
        for part in ("head","torso","upper_l","upper_r","lower_l","lower_r",
                     "shoe_l","shoe_r","thigh_l","thigh_r","shin_l","shin_r"):
            actor = props[person+"_"+part]
            # North is the same original R08 joint layout. No additional
            # actor, animation key, shoe scale or root offset is required.
            if not white or part.startswith(("upper","lower")):
                source = props[_NORTH+"_"+part]
                actor.update(mesh_id=source["mesh_id"],
                             material_overrides=dict(source["material_overrides"]))
            over = actor["material_overrides"]
            d = 1 if part.endswith("_l") else -1
            if part=="head":
                if white:
                    m = load(actor["mesh_id"])
                    _mask(m)
                    over.update(r14_face_2="r60_skin",r18_night="r60_shell")
                else:
                    m = _traveller(load)
                    over.update(r14_face_0="r60_mist",r29_eyes_0="r50_north_film",
                                r14_acetate="r60_frame")
                style = 2 if white else 0
                _groom(m,style)
                over[f"r14_root_{style}"] = "r60_root"
                over[f"r14_lock_{style}"] = "r60_lock"
                emit(actor,m,part)
            elif white:
                if part=="torso":
                    over.update(r12_fleece="r60_ivory")
                elif part.startswith("upper"):
                    over.update(r12_parka="r60_sleeve",r18_night="r41_sleeve_r33_r18_slate")
                elif part.startswith("lower"):
                    m = load(actor["mesh_id"])
                    _bend(m,d)
                    emit(actor,m,part)
                    over.update(r12_parka="r60_sleeve",r12_webbing="r60_cuff",
                                r14_skin_0="r60_palm",r14_nail_0="r60_nail")
                elif part.startswith("shoe"):
                    m = load(actor["mesh_id"])
                    _ankle(m,d)
                    emit(actor,m,part)
                else:
                    continue
            else:
                if part=="torso":
                    over.update(r12_parka="r60_fir",r18_night="r60_saddle",
                                r50_flap="r60_flap",r50_rib="r60_merino")
                elif part.startswith(("upper","lower")):
                    over.update(r12_parka="r60_moss",r18_night="r60_flap")
                elif part.startswith("shoe"):
                    over.update(r12_canvas="r60_canvas")
                else:
                    over.update(r12_denim="r60_slate")
            slots = set(specs[actor["mesh_id"]]["materials"])
            actor["material_overrides"] = {k:v for k,v in over.items() if k in slots}
            if not (slots | set(actor["material_overrides"].values()))<=mats.keys():
                raise ValueError("Unbound R60 materials "+actor["id"])
            actors.append(actor["id"])

    head = props[_WHITE+"_head"]
    e,n,z = head["position_en_m"]
    angle = head["bearing_deg"]+32.
    a = radians(angle)
    e += 1.88*sin(a)
    n += 1.88*cos(a)
    ref = next(c for c in scene["cameras"] if c["id"]=="StepsNear")
    scene["cameras"].append(dict(ref,id="StepsFace",focus_id=head["id"],
        position_en_m=[e,n,0.],height_above_surface_m=z+.126,
        bearing_deg=(angle+180.)%360.,pitch_deg=-12.2,hfov_deg=62.5,
        description="A1 approach, fitted mask and winter sleeves"))
    scene.setdefault("r60_meshes", []).extend(changed)
    scene["r60_passers"] = dict(walkers=[_WHITE,_GREEN],parts=actors,meshes=changed)
