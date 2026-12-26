"""R59. Two travellers check a route just short of the A1 stairs.
A third, independent passenger comes up the clear lane from the cycle racks.

All offsets are estimated in the Rongjing road frame. New R30 joints keep
the shared phone, grip and tote rigidly on their owner. The R08 walker
retains the existing planted turn and blink channels.
"""
from collections import Counter
from copy import deepcopy
from math import atan2, cos, degrees, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.ue_scripts import a1_motion
from .a1_r13_mall import _retain
from .a1_r14_commuters import _append
from .a1_r16_ped import _ramp
from .a1_r29_portrait import _compact, EYE_X, EYE_Z, CENTRES
from .a1_r35_hands import _Hand, _fit
from .a1_r45_waiting import _rotation, _normals
from .a1_r49_commuters import _sweep
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point


# Stationary occupants fit between the two opposing walking lanes. Leave
# both sides of the principal 21 s approach shot open to the gate.
_PAIR = (("RouteShow",141.45,46.12,15.,.957),
         ("RouteListen",141.365,45.43,44.,1.032))
_WALK = "R59_FromRacks"
_HIP = .078+.865*cos(radians(12.))


def _sr(s,r):
    return _line_point(RJ_ORIGIN,RJ_BRG,s,r)


def _cloth(mats):
    for name,base,tint in (
        ("wine","r45_Wait_14_coat",(.341,.073,.052)),
        ("wrist","r45_Wait_14_arms",(.321,.068,.047)),
        ("sand","r33_r12_knit",(.593,.438,.305)),
        ("tweed","r33_r12_twill",(.079,.064,.058)),
        ("market","r33_r12_canvas",(.25,.331,.216)),
        ("welt","r33_r12_webbing",(.062,.09,.065)),
        ("umber","r33_r18_oat",(.154,.081,.062)),
        ("cool","r51_companion_skin",(.928,.944,.959)),
        ("ink","r50_chest",(.051,.124,.136)),
        ("sleeve","r50_arm",(.057,.135,.141)),
        ("collar","r50_flap",(.044,.115,.119)),
        ("cable","r50_rib",(.309,.194,.116)),
        ("yoke","r50_yoke",(.04,.069,.073)),
        ("jeans","r41_denim_r33_r12_denim",(.082,.098,.121)),
        ("tan","r51_north_skin",(.824,.765,.696)),
        ("hands","r50_palm",(.872,.918,.877)),
        ("chalk","r41_jacket_r33_r12_fleece_chest",(.502,.431,.321)),
        ("saddle","r41_sleeve_r33_r12_fleece",(.439,.375,.284)),
        ("hood","r41_jacket_r33_r18_slate",(.242,.155,.092)),
        ("shoulder","r41_sleeve_r33_r18_slate",(.236,.154,.09)),
        ("cuff","r33_r12_suede",(.108,.082,.061)),
        ("blue","r41_denim_r33_r12_twill",(.073,.104,.149)),
        ("veil","r33_r18_night_veil",(.161,.195,.193)),
    ):
        mats["r59_group_"+name] = dict(mats[base],texture_tint_linear=list(tint))
    for name,base,rgb in (
        ("locks","r14_lock_0",(.086,.076,.069)),
        ("roots","r14_root_0",(.048,.041,.038)),
        ("temple","r14_acetate",(.055,.039,.025)),
    ):
        mats["r59_group_"+name] = dict(mats[base],base_color=list(rgb))


def _tote(m):
    """Re-cut the existing paper bag as a gusseted canvas shopper.

    Keep both binding loops attached at the fingertips. Fit new returned
    fabric and split end folds around the original top and bottom bindings.
    """
    m._faces_by_mat["r18_kraft"].clear()
    # Only the upper arcs of the old handles remain. The fixed box-shaped
    # brim and bottom label belonged to the old paper carrier.
    fs = m._faces_by_mat["r18_binding"]
    m._faces_by_mat["r18_binding"] = [f for f in fs if
        min(m._verts[j-1][2] for j,_,_ in f)>.57 and
        max(abs(m._verts[j-1][0]-.026) for j,_,_ in f)<.115]
    a = np.arange(56)*tau/56.
    u,v = np.cos(a),np.sin(a)
    xx,yy = np.sign(u)*abs(u)**.47,np.sign(v)*abs(v)**.58
    rings = []
    for z,rx,ry in ((346.,136.,41.),(350.,154.,61.),(362.,163.,68.),
                    (395.,165.,68.),(467.,167.,64.),(536.,164.,60.),
                    (581.,161.,55.),(609.,159.,51.),(625.,161.,51.),
                    (629.,160.,51.),(627.,157.,48.),(591.,156.,47.),
                    (535.,159.,53.),(388.,155.,58.),(365.,141.,46.)):
        top = _ramp(z,395.,617.)
        crease = 1.-.088*np.exp(-((np.abs(xx)-.51)/.126)**2)*top
        load = 3.*np.sin(a*7.+z*.031)+2.5*np.cos(a*3.-z*.023)
        x = 26.+xx*rx-16.*top*u**13+2.2*np.sin(a*7.+z*.03)
        y = -225.+(ry*crease+load)*yy
        h = z+top*(4.7*np.sin(3.*a+.3)-2.5*np.cos(2.*a))+2.8*xx
        rings.append(np.column_stack((x,y,h)))
    m.add_loft([[tuple(pt*.001) for pt in ring] for ring in rings],"r18_kraft",
               cap_start=True,cap_end=True,uv_scale_m=.28)
    for row in (rings[2],rings[8]):
        edge = np.vstack((row,row[:1]))
        _sweep(m,"r18_binding",edge,[2.1]*len(edge),(0.,0.,1.),7)
    for face in (-1,1):
        for d in (-1,1):
            x = 26.+d*83.
            path = [(x,-225.+face*r,h) for r,h in
                    ((58.,539.),(57.,561.),(52.,591.),(50.,611.),(48.,620.))]
            _sweep(m,"r18_binding",path,[(7.,3.)]*5,(1.,0.,0.),9)
    _normals(m,np.asarray(m._verts),"r18_kraft")


def _show(load):
    m = load("R48_Wait_14_body")
    _tote(m)
    # Set the planted left boot a little forward. There is no rotation or
    # displacement at the wrist, handles or screen. Both soles stay flat.
    p = np.asarray(m._verts)
    ids = np.unique(np.concatenate([np.asarray(m._faces_by_mat[k])[:,:,0].ravel()
        for k in ("r12_twill","r12_denim","r12_suede","r12_outsole")]))-1
    scarf = np.unique(np.asarray(m._faces_by_mat["r12_knit"])[:,:,0])-1
    p[scarf,2] -= .014*_ramp(p[scarf,0],.0,.10)*_ramp(p[scarf,2],1.397,1.472)
    take = ids[(p[ids,2]<.64)&(p[ids,1]>0.)]
    gain = _ramp(p[take,2],.64,.14)
    p[take,0] += .084*gain
    p[take,1] += .018*gain
    m._verts = list(map(tuple,p.tolist()))
    return m


def _point(m):
    """A loose indication just to the side of the phone. Refitting in
    hand space keeps the R50 watch, sleeve and knuckle chart together.
    """
    hand = _Hand("North",-1)
    hand.roll,hand.turn,hand.w = .126,-.017,.967
    uv = list(m._uvs)
    first = _fit(m,"r14_skin_0",0,hand.palm())
    for k,curl in enumerate((1.48,1.36,1.11,.17)):
        hand.curl = curl
        finger,nail = hand.finger(k)
        first = _fit(m,"r14_skin_0",first,finger)
        _fit(m,"r14_nail_0",80*k,nail)
    hand.curl = .68
    _fit(m,"r14_skin_0",first,hand.thumb())
    m._uvs = uv


def _listen(load):
    """The second traveller leans in, carrying his pack on both shoulders."""
    body = MeshBuilder()
    trunk = load("R50_North_torso")
    _append(body,trunk,(0.,0.,_HIP),pitch=-5.)
    knee = .078+.430*cos(radians(12.))
    for d,side in ((1,"l"),(-1,"r")):
        y = .103*d
        # Cross the leg angles without lowering either boot through the paving.
        thigh = load("R41_North_thigh_"+side)
        shin = load("R41_North_shin_"+side)
        shoe = load("R41_North_shoe_"+side)
        _append(body,thigh,(0.,y,_HIP),pitch=12.)
        _append(body,shin,(.435*sin(radians(12.)),y,knee),pitch=-12.)
        _append(body,shoe,(.005*sin(radians(12.)),y,.078),yaw=7.*d)
        pitch,bend,turn = (-9.,22.,16.) if d==1 else (57.,93.,0.)
        shoulder = (.453*sin(radians(5.)),d*.199,_HIP+.453*cos(radians(5.)))
        yaw = 27. if d<0 else 0.
        elbow = np.asarray(shoulder)+np.array([0.,0.,-.305])@_rotation(radians(pitch),radians(yaw))
        _append(body,load("R50_North_upper_"+side),shoulder,pitch,yaw)
        lower = load("R50_North_lower_"+side)
        if d<0:
            _point(lower)
        _append(body,lower,elbow,bend,turn)
    p = np.asarray(body._verts)
    weight = _ramp(p[:,2],.66,.15)*np.sign(p[:,1])
    p[:,0] -= .062*weight
    p[:,1] += .023*weight
    body._verts = list(map(tuple,p.tolist()))
    return body


def _head(load,show,screen):
    """One-piece head for R30. Use the existing R50 curved corneas and
    converge on the handset in the participant's own tilted head frame.
    """
    look,style = ("Companion",1) if show else ("North",0)
    face = load("R50_"+look+"_head")
    if not show:
        # Under the old knit hat the scalp could protrude at the crown.
        # Fit it inside the hair volume without moving the brow line.
        v = np.asarray(face._verts)
        ids = np.unique(np.asarray(face._faces_by_mat["r14_face_0"])[:,:,0])-1
        x,y,z = v[ids].T
        t = _ramp(z,.159,.202)*_ramp(abs(y),.023,.058)
        v[ids,1] *= 1.-.119*t
        v[ids,2] -= .005*t
        face._verts = list(map(tuple,v.tolist()))
        for key in ("r18_rust","r12_suede","r18_oat"):
            del face._faces_by_mat[key]
    pitch,yaw = (-24.,9.) if show else (-14.,-6.)
    axes = _rotation(radians(pitch),radians(yaw))
    for side,d in (("l",1),("r",-1)):
        centre = np.array([EYE_X,d*CENTRES[style],EYE_Z])
        aim = screen@axes.T-centre
        h = degrees(atan2(aim[2],np.linalg.norm(aim[:2])))
        b = degrees(atan2(aim[1],aim[0]))
        eye = load("R50_"+look+"_eye_"+side)
        _append(face,eye,centre,float(np.clip(h,-16.,8.)),float(np.clip(b,-9.,9.)))
    m = MeshBuilder()
    _append(m,face,(0.,0.,0.),pitch,yaw)
    return m


def _finish_portrait(m):
    # A second OBJ round trip after rotating the eye poles can collapse
    # adjacent 10-micron vertices. Cull those faces at final precision.
    points = np.round(np.asarray(m._verts),5)
    m._verts = list(map(tuple,points.tolist()))
    normal = np.asarray(m._normals)
    for key,faces in m._faces_by_mat.items():
        refs = np.asarray(faces)-1
        a,b,c = points[refs[:,:,0]].transpose(1,0,2)
        raw = np.cross(b-a,c-a)
        size = np.linalg.norm(raw,axis=1)
        direction = raw/np.maximum(size[:,None],1.e-13)
        smooth = normal[refs[:,:,2]]
        # Pinched lip and temple folds can inherit back-facing shading
        # from the opposite side. Break the normal only at these folds.
        fix = (direction*smooth.mean(1)).sum(1)<.08
        for i in np.flatnonzero(fix & (size>1.e-12)):
            new = direction[i]+.68*smooth[i]
            first = len(m._normals)+1
            m._normals.extend(map(tuple,(new/np.linalg.norm(new,axis=1,keepdims=True)).tolist()))
            faces[i] = tuple((v,t,first+j) for j,(v,t,_) in enumerate(faces[i]))
        if np.any(size<=1.e-12):
            m._faces_by_mat[key] = [f for f,h in zip(faces,size) if h>1.e-12]


def _path():
    # A complete traverse, including eased ends and a planted 1.30 s turn,
    # takes 24 s. No synchronisation with the pair of existing walkers.
    a = np.array(_sr(139.69,28.37))
    east,north = np.array(_sr(140.22,47.07))-a
    span = float(np.hypot(east,north))
    return dict(id=_WALK,style=2,scale=.989,speed_mps=span/22.04,period_s=1.21,
        offset_s=4.421,phase=.63,length_m=span,z=.1636,loop_s=48.,
        bearing=degrees(atan2(east,north))%360.,start_en=a.tolist(),
        r27_stride=True,r23_gaze=23,
        r29_lids=[1.81,3.64,7.27,11.43,14.48,14.85,17.9,22.5,25.38,
                  29.65,32.53,35.44,37.68,40.77,44.63,46.09])


def _axes(bearing):
    a = radians(bearing)
    return np.array([[sin(a),cos(a),0.],[-cos(a),sin(a),0.],[0.,0.,1.]])


def finish_commuters(scene,folder):
    if scene.get("r59_commuters"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    actors = {a["id"]:a for a in scene["props"]}
    mats = scene["materials"]
    _cloth(mats)
    additions,changed,waiters = [],[],[]

    def load(mid):
        mesh = MeshBuilder(mid)
        _retain(mesh,(root/specs[mid]["obj_path"]).read_text("utf8"),Counter())
        return mesh

    def new(source,uid,scale,tag):
        if uid in actors:
            raise ValueError("Duplicate R59 commuter "+uid)
        p = deepcopy(actors[source])
        p.update(id=uid,size_m=[scale]*3,tags=[tag,"R59_Commuters"])
        additions.append(p)
        return p

    def emit(m,mid,p):
        if mid.endswith("_head"):
            _finish_portrait(m)
        _compact(m)
        m.name = mid
        rel = "meshes/"+mid+".obj"
        m.export_obj(root/rel)
        spec = dict(specs[p["mesh_id"]],id=mid,obj_path=rel,materials=m.materials_used)
        p["mesh_id"] = mid
        specs[mid] = spec
        scene["custom_meshes"].append(spec)
        for key in ("r59_meshes","r09_import_normals"):
            scene.setdefault(key,[]).append(mid)
        changed.append(mid)

    def dye(p,**changes):
        slots = specs[p["mesh_id"]]["materials"]
        p["material_overrides"].update({k:"r59_group_"+v for k,v in changes.items() if k in slots})

    for role,s,r,angle,scale in _PAIR:
        show = role=="RouteShow"
        uid = "R59_"+role
        bearing = (RJ_BRG+angle)%360.
        origin = np.array([*_sr(s,r),.162])
        basis = _axes(bearing)
        body = new("R14_Wait_14" if show else "R08_Walk_00_torso",uid,scale,"R30_Body")
        body.update(position_en_m=origin.tolist(),bearing_deg=bearing,pitch_deg=0.)
        m = _show(load) if show else _listen(load)
        emit(m,uid+"_body",body)
        if show:
            dye(body,r12_wool="wine",r45_Wait_14_arms="wrist",r12_knit="sand",
                r12_twill="tweed",r18_kraft="market",r18_binding="welt")
            screen = origin+scale*np.array([.344,.060,1.358])@basis
            joint = np.array([0.,0.,1.4591])
        else:
            body["material_overrides"].update(r14_nail_0="r50_nail",
                r12_canvas="r33_r12_canvas",r14_skin_0="r59_group_hands")
            dye(body,r12_parka="ink",r18_night="yoke",r50_rib="cable",
                r50_flap="collar",r12_denim="jeans")
            joint = np.array([0.,0.,_HIP])+np.array([0.,0.,.525])@_rotation(radians(-5.))
        joint[2] += .012 if show else .007
        pivot = origin+scale*joint@basis
        head = new(("R14_Walk_00" if show else "R08_Walk_00")+"_head",uid+"_head",
                   scale,"R30_Head")
        head.update(position_en_m=pivot.tolist(),bearing_deg=bearing,pitch_deg=0.)
        m = _head(load,show,(screen-pivot)@basis.T/scale)
        emit(m,head["id"],head)
        over = head["material_overrides"]
        for name in list(over):
            if name not in m.materials_used:
                del over[name]
        over["r29_eyes_1" if show else "r29_eyes_0"] = (
            "r50_companion_film" if show else "r50_north_film")
        dye(head,r14_face_1="cool",r14_face_0="tan",r18_oat="umber",
            r14_acetate="temple",r14_root_0="roots",r14_lock_0="locks")
        scene["r30_waiters"].append(dict(id=uid,role=role,body_id=uid,head_id=head["id"],
            pivot_en_m=pivot.tolist(),pivot_local_m=joint.tolist(),scale=scale,
            bearing_deg=bearing,pitch_deg=0.,roll_deg=0.,
            yaw_range_deg=[-16,16],pitch_range_deg=[-8,9]))
        waiters.append(uid)

    w = _path()
    pose = a1_motion.sample(w,0.)
    for part in a1_motion.parts(w):
        p = new("R08_Walk_03_"+part,_WALK+"_"+part,w["scale"],"R08_Walk")
        x,y,z,pitch,yaw = pose[part]
        p.update(position_en_m=[x,y,z],pitch_deg=pitch,bearing_deg=yaw)
        if part=="head":
            head = load(p["mesh_id"])
            for eye,d in (("l",1),("r",-1)):
                child = actors["R08_Walk_03_eye_"+eye]
                _append(head,load(child["mesh_id"]),(EYE_X,d*CENTRES[2],EYE_Z),
                        pitch=-1.7,yaw=-d*.52)
                p["material_overrides"].update(child["material_overrides"])
            emit(head,p["id"],p)
        dye(p,r12_fleece="chalk" if part=="torso" else "saddle",
            r18_slate="hood" if part=="torso" else "shoulder",
            r12_suede="cuff",r12_twill="blue",r18_night="veil")
    for p in additions:
        slots = set(specs[p["mesh_id"]]["materials"])
        over = p["material_overrides"]
        if not set(over)<=slots or not (slots|set(over.values()))<=mats.keys():
            raise ValueError("R59 unbound materials on "+p["id"])
    scene["props"].extend(additions)
    scene["r08_walkers"].append(w)
    scene["r14_promenade"] += 1
    ref = next(c for c in scene["cameras"] if c["id"]=="StationCut")
    eye = np.array(_sr(144.47,45.84))
    e,n = np.array(_sr(141.39,45.70))-eye
    scene["cameras"].append(dict(ref,id="MorningGroup",focus_id=waiters[0],
        position_en_m=[*eye.tolist(),0.],height_above_surface_m=1.587,
        bearing_deg=degrees(atan2(e,n))%360.,pitch_deg=-7.3,hfov_deg=49.,
        description="Morning transfer, checking a phone short of A1 steps"))
    scene["r59_commuters"] = dict(waiters=waiters,walker=_WALK,meshes=changed,
        screen_en_m=screen.tolist(),route_m=w["length_m"],measured=False)
