"""R61. Winter commuters on the lane between the station and the shops.

Two independent 48-second walks, plus a seated visitor on the existing
slatted R56 bench. The slat and paving heights are taken from the built
models. Passenger positions and activities are scenic estimates. Local
pattern dimensions below are mm, world positions in Rongjing s/r metres.
"""
from collections import Counter
from copy import deepcopy
from math import atan2, cos, degrees, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.ue_scripts import a1_motion
from .a1_r13_mall import _retain, _xy
from .a1_r14_commuters import _append
from .a1_r16_ped import _ramp
from .a1_r29_portrait import _compact, EYE_X, EYE_Z, CENTRES
from .a1_r43_outerwear import _cord, _rings
from .a1_r45_waiting import _rotation
from .a1_r49_commuters import _sweep
from .a1_r59_commuters import _finish_portrait
from .roads_streetscape import RJ_BRG


_BENCH = "R61_LaneBench"
_PACK = "R61_LanePack"
_TOTE = "R61_LaneShop"
_BAG = "r61_bag"
_PIPING = "r61_zip"
_STRAP = "r61_handle"
_RIB = "r61_cap"
_EDGE = "r61_hem"


def _colours(mats):
    recipes = (
        ("r61_wine", "r45_Bench_coat", (.313,.061,.043)),
        ("r61_wrist", "r45_Bench_arms", (.292,.054,.041)),
        ("r61_sole", "r33_r12_canvas", (.224,.194,.167)),
        ("r61_cord", "r33_r12_twill", (.165,.169,.188)),
        ("r61_skin", "r40_steps_skin", (.816,.803,.762)),
        ("r61_palm", "r48_Bench_hand", (.903,.812,.789)),
        (_BAG, "r33_r12_canvas", (.095,.163,.164)),
        (_STRAP, "r33_r12_webbing", (.142,.104,.078)),
        (_PIPING, "r33_r12_webbing", (.048,.053,.061)),
        (_RIB, "r33_r18_oat", (.108,.146,.195)),
        (_EDGE, "r33_r18_oat", (.169,.196,.229)),
        ("r61_saffron", "r41_jacket_r33_R14_Walk_01_coat_chest", (.455,.213,.056)),
        ("r61_arm", "r41_sleeve_r33_R14_Walk_01_coat", (.424,.187,.056)),
        ("r61_dark", "r41_jacket_r33_r18_night", (.066,.089,.099)),
        ("r61_yoke", "r41_sleeve_r33_r18_night", (.071,.088,.093)),
        ("r61_jeans", "r41_denim_r33_r16_sand", (.066,.095,.112)),
        ("r61_pack", "r33_r12_denim", (.137,.166,.153)),
        ("r61_tape", "r41_tape_r33_r12_webbing", (.058,.075,.087)),
        ("r61_mask", "r33_r18_mask_veil", (.237,.274,.299)),
        ("r61_wool", "r49_ash", (.14,.19,.243)),
        ("r61_cuff", "r49_sleeve", (.127,.17,.208)),
        ("r61_knit", "r49_scarf", (.545,.236,.161)),
        ("r61_fleece", "r49_hat", (.627,.575,.496)),
        ("r61_ink", "r49_dusk", (.054,.055,.064)),
        ("r61_tote", "r33_r12_canvas", (.513,.401,.245)),
        ("r61_lace", "r33_r12_suede", (.095,.064,.051)),
        ("r61_warm", "r51_companion_skin", (.831,.754,.699)),
    )
    for dest,base,tone in recipes:
        mats[dest] = dict(mats[base],texture_tint_linear=list(tone),
                          specular=min(mats[base]["specular"],.255))
    mats["r61_cup"] = dict(mats["metal_silver_clad"],base_color=[.365,.139,.068],
                            metallic=.38,roughness=.38)
    mats["r61_lock"] = dict(mats["r14_lock_2"],base_color=[.05,.032,.021])
    mats["r61_root"] = dict(mats["r14_root_2"],base_color=[.032,.021,.017])


def _lunch(m):
    """Soft insulated carrier, folded tape handles and a flask in a side sleeve."""
    for key in (_BAG,_PIPING,_STRAP,"r61_cup"):
        m._faces_by_mat.setdefault(key,[])
    # Seat centre is (-24,170) in this actor frame. Keep the carrier
    # behind the seat lip and well clear of the outer armrest at y=863.
    t = np.arange(48)*tau/48.
    def shape(a):
        return np.sign(a)*abs(a)**.473
    c,s = shape(np.cos(t)),shape(np.sin(t))
    rows = []
    for z,a,b in ((458.,106.,115.),(462.,112.,123.),(475.,119.,128.),
                  (538.,122.,131.),(610.,121.,129.),(643.,116.,127.),
                  (649.,115.,125.),(654.,117.,127.),(670.,113.,124.),
                  (676.,103.,117.)):
        give = _ramp(z,458.,492.)*_ramp(z,672.,640.)
        x = -16.+a*c+give*(3.*np.cos(6.*t+z*.041)+2.89*np.sin(11.*t-z*.015))
        y = 519.+b*s+give*2.63*np.cos(8.*t-z*.042)
        h = z+give*3.7*np.sin(5.*t+.01*z)
        rows.append(np.stack((x,y,h),axis=1))
    rows = np.array(rows)
    _rings(m,rows,lambda i:_PIPING if i==5 else _BAG)
    for i in (1,6,8):
        _cord(m,_STRAP if i==1 else _PIPING,np.vstack((rows[i],rows[i,0])),2.15)
    # Paired handles pinched together toward the lid. The roots are
    # stitched into the flexible walls at both ends.
    for side in (-1.,1.):
        path = [(-16.+side*x,519.+y,z) for x,y,z in (
            (111.,-72.,526.),(120.,-70.,584.),(115.,-67.,644.),
            (109.,-65.,671.),(83.,-56.,705.),(61.,-43.,723.),
            (48.,-21.,731.),(45.,21.,734.),(54.,39.,723.),
            (83.,55.,704.),(112.,65.,663.),(116.,68.,628.),
            (119.,69.,588.),(111.,71.,524.))]
        _sweep(m,_STRAP,path,[(10.4,2.1)]*len(path),basis=(0.,1.,0.),steps=10)
    _cord(m,"metal_silver_clad",rows[6,0]+np.array([[0.,0.,0.],[4.5,2.,-3.],
                                                   [10.,4.,-17.],[9.,4.,-23.]]),2.1)
    # Rounded bottle, steel neck and two stepped rings on the screw cap.
    ring = np.arange(28)*tau/28.
    profile = ((469.,29.),(472.,34.),(480.,35.),(663.,35.),(671.,33.),
               (674.,30.),(687.,29.),(688.,33.),(720.,33.),(724.,29.))
    def bottle(z,r,y=680.):
        return np.stack((-18.+r*np.cos(ring),y+r*np.sin(ring),
                         np.full_like(ring,z)),axis=1)
    _rings(m,np.asarray([bottle(z,r) for z,r in profile]),
           lambda i:"metal_silver_clad" if i==5 else (_PIPING if i>=6 else "r61_cup"))
    pocket = np.array([bottle(z,r,y) for z,r,y in ((458.,33.,668.),(463.,40.,670.),
                       (473.,43.,674.),(569.,43.,676.),(580.,41.,678.))])
    _rings(m,pocket,_BAG)
    _cord(m,_STRAP,np.vstack((pocket[-1],pocket[-1,0])),2.3)


def _cap(m):
    # The R48 seated passenger looks at the phone; work in the upright
    # skull frame so the knit follows the original neck and ear position.
    basis = _rotation(*np.radians([-29.4,-1.6]))
    a = np.arange(64)*tau/64.
    rows = []
    for z,x,w,d in ((153.,12.,96.,79.),(155.,12.,102.,84.),(160.,12.,110.,88.),
                    (165.,12.,112.,89.),(193.,13.,113.,91.),(197.,13.,112.,89.),
                    (199.,13.,108.,87.),(201.,13.,107.,86.),(208.,12.,110.,87.),
                    (224.,10.,108.,83.),(239.,8.,102.,78.),(255.,5.,93.,70.),
                    (268.,1.,81.,62.),(279.,-6.,63.,52.),(287.,-13.,40.,36.),
                    (290.,-16.,19.,21.),(289.,-18.,6.,6.)):
        front = _ramp(z,231.,160.)
        lift = 15.*np.cos(a)*front+2.*np.sin(3.*a+.7)
        wear = 1.85*np.sin(5.*a+.043*z)+1.41*np.sin(8.*a-.051*z)
        grid = np.stack((x+(w+wear)*np.cos(a),(d+wear)*np.sin(a),z+lift),axis=1)
        rows.append(grid@basis)
    m._faces_by_mat[_RIB] = []
    m._faces_by_mat[_EDGE] = []
    _rings(m,np.array(rows),lambda i:_EDGE if 2<=i<6 else _RIB)
    _cord(m,_RIB,np.vstack((rows[3],rows[3][0])),1.29)


def _rest(m):
    del m._faces_by_mat["r18_kraft"],m._faces_by_mat["r18_binding"]
    # The brick paving is 162 mm and the seat top is 620 mm. The donor
    # was seated 470 mm above the floor. Keep both sole contacts while
    # bringing the hip, phone, hands and head pivot down by exactly 12 mm.
    v = np.array(m._verts)*1000.
    x,y,z = v.T
    side = np.sign(y)
    w = _ramp(z,475.,151.)
    u = _ramp(z,142.,445.)
    v[:,2] -= 12.*u
    # Follow the contact patch up to the leading edge of the new boards.
    # Pinch the upper collar under the lowered chin while keeping the arm
    # roots, wrists, phone and both shoulder straps in their original fit.
    seat = (x>-95.)&(x<228.)&(v[:,2]>449.)&(v[:,2]<458.)
    v[seat,2] = 458.
    shell = np.unique(np.asarray(m._faces_by_mat["r18_slate"])[:,:,0])-1
    q = v[shell]
    fold = _ramp(q[:,0],118.,188.)*_ramp(q[:,2],992.,1056.)
    v[shell,2] -= 22.*fold
    v[shell,0] -= 3.2*fold
    # Toe out and stagger the two shoes. Apply the yaw to the split
    # normals on the sole, avoiding any resmoothing of those hard edges.
    angle = radians(6.)*w*side
    ax,ay = x-425.,y-side*151.
    v[:,0] += ax*(np.cos(angle)-1.)-ay*np.sin(angle)+w*(28.*side+6.)
    v[:,1] += ax*np.sin(angle)+ay*(np.cos(angle)-1.)+w*side*12.
    refs = np.concatenate([np.asarray(f).reshape(-1,3) for f in m._faces_by_mat.values()])-1
    ids,first = np.unique(refs[:,2],return_index=True)
    a = angle[refs[first,0]]
    n = np.array(m._normals)
    x,y = n[ids,:2].T
    n[ids,0],n[ids,1] = x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a)
    m._normals[:] = map(tuple,n.tolist())
    m._verts[:] = map(tuple,(v*.001).tolist())
    _lunch(m)


def _collar(m,pack):
    # Fold down the front above the catch under a passing glance. Both
    # the zip tape and its welt move with the knit; no new neck joint.
    v = np.asarray(m._verts)
    x,y,z = v.T
    weight = (_ramp(x,.027,.082)*_ramp(z,.436,.536)
              *_ramp(abs(y),.116,.051))
    v[:,2] -= (.014 if pack else .016)*weight
    m._verts[:] = map(tuple,v.tolist())


def _rucksack(m):
    # A broad soft envelope: enlarge the rear pocket while retaining the
    # original shoulder anchors, zipper, seams and buckle. Split one course
    # of the existing pocket into a contrasting canvas band.
    v = np.asarray(m._verts)
    x,y,z = v.T.copy()
    load = _ramp(x,-.151,-.269)*_ramp(z,.012,.075)*_ramp(z,.414,.246)
    v[:,0] -= .018*load
    v[:,1] *= 1.+.042*load
    v[:,2] += .006*load*np.sin(13.*y)
    m._verts[:] = map(tuple,v.tolist())
    fs = m._faces_by_mat["r12_denim"]
    p = v[np.asarray(fs)[:,:,0]-1]
    middle = (p[:,:,0].max(1)<-.195)&(p[:,:,2].mean(1)>.14)&(p[:,:,2].mean(1)<.182)
    if not np.any(middle):
        raise ValueError("Unexpected R43 pocket layout")
    m._faces_by_mat["r61_band"] = [f for f,t in zip(fs,middle) if t]
    m._faces_by_mat["r12_denim"] = [f for f,t in zip(fs,middle) if not t]


def _carry(m):
    # Narrow the old satchel into a light canvas shopper. Keep the finger
    # loops on the grip and give the swinging knee clearance on the return.
    v = np.asarray(m._verts)
    free = _ramp(v[:,2],-.363,-.481)
    v[:,1] -= .031*free
    v[:,0] += (.011-.104*v[:,0])*free
    v[:,2] += .045*free*_ramp(v[:,2],-.437,-.741)
    m._verts[:] = map(tuple,v.tolist())


def _path(pack):
    if pack:
        uid,style,scale,step,offset,phase,look = _PACK,0,1.019,1.096,4.81,.67,25
        start,end = (117.85,64.18),(118.24,90.37)
        lids = [2.28,6.91,10.11,15.37,18.26,18.67,23.43,
                26.12,29.84,34.07,37.18,39.43,44.12,46.65]
    else:
        uid,style,scale,step,offset,phase,look = _TOTE,1,.968,1.033,8.52,.24,26
        start,end = (119.69,92.83),(119.41,66.58)
        lids = [1.16,5.78,8.63,13.18,17.02,20.46,25.72,
                28.69,32.15,35.59,40.91,41.27,44.28,47.23]
    e,n = _xy(*start)
    a,b = _xy(*end)
    distance = float(np.hypot(a-e,b-n))
    # The existing planted half-turn takes 1.30 s and the two eases
    # together consume .66 s. The entire out-and-back is 48 s.
    return dict(id=uid,style=style,scale=scale,period_s=step,offset_s=offset,
                phase=phase,length_m=distance,speed_mps=distance/22.04,
                bearing=degrees(atan2(a-e,b-n))%360.,start_en=[e,n],
                z=.1606,loop_s=48.,r27_stride=True,r23_gaze=look,r29_lids=lids)


def finish_sidelife(scene,folder):
    if scene.get("r61_sidelife"):
        return
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    if "R56_SideBay" not in actors:
        raise ValueError("R61 needs the fitted wooden bench")
    mats = scene["materials"]
    _colours(mats)
    mats["r61_band"] = dict(mats["r33_r12_canvas"],texture_tint_linear=[.317,.315,.287])
    changed,additions = [],[]

    def load(mid):
        m = MeshBuilder(mid)
        _retain(m,(root/specs[mid]["obj_path"]).read_text("utf8"),Counter())
        return m

    def add(source,uid,scale,kind):
        if uid in actors:
            raise ValueError("Duplicate R61 passenger "+uid)
        actor = deepcopy(actors[source])
        actor.update(id=uid,size_m=[scale]*3,tags=[kind,"R61_SideLife"])
        additions.append(actor)
        return actor

    def emit(actor,m):
        _finish_portrait(m)
        _compact(m)
        mid = actor["id"]+("_body" if actor["id"]==_BENCH else "")
        m.name = mid
        path = "meshes/"+mid+".obj"
        m.export_obj(root/path)
        spec = dict(specs[actor["mesh_id"]],id=mid,obj_path=path,materials=m.materials_used)
        actor["mesh_id"] = mid
        specs[mid] = spec
        scene["custom_meshes"].append(spec)
        for key in ("r61_meshes","r09_import_normals"):
            scene.setdefault(key,[]).append(mid)
        changed.append(mid)

    def tint(actor,**tones):
        slots = specs[actor["mesh_id"]]["materials"]
        actor["material_overrides"].update({k:"r61_"+t for k,t in tones.items() if k in slots})

    bearing = (RJ_BRG+180.)%360.
    centre = np.asarray([*_xy(124.916,76.32),.162])
    body = add("R23_Visitor_Bench",_BENCH,1.,"R30_Body")
    body.update(position_en_m=centre.tolist(),bearing_deg=bearing)
    m = load(body["mesh_id"])
    _rest(m)
    emit(body,m)
    tint(body,r18_slate="wine",r45_Bench_arms="wrist",r12_twill="cord",
         r14_skin_2="palm",r12_canvas="sole")

    joint = np.array([.11123,0.,1.08531])
    pivot = centre+joint@_rotation(0.,radians(90.-bearing))
    head = add("R23_Visitor_Bench_head",_BENCH+"_head",1.,"R30_Head")
    head.update(position_en_m=pivot.tolist(),bearing_deg=bearing)
    m = load(head["mesh_id"])
    _cap(m)
    emit(head,m)
    tint(head,r14_face_2="skin",r14_lock_2="lock",r14_root_2="root")
    scene["r30_waiters"].append(dict(id=_BENCH,body_id=_BENCH,head_id=head["id"],
        role="LaneBench",pivot_en_m=pivot.tolist(),pivot_local_m=joint.tolist(),
        scale=1.,bearing_deg=bearing,pitch_deg=0.,roll_deg=0.,
        yaw_range_deg=[-14,15],pitch_range_deg=[-1,9]))

    walks = []
    for pack in (True,False):
        w = _path(pack)
        pose = a1_motion.sample(w,0.)
        base = "R14_Walk_01" if pack else "R49_SideWalk"
        for part in a1_motion.parts(w):
            a = add(base+"_"+part,w["id"]+"_"+part,w["scale"],"R08_Walk")
            e,n,z,pitch,angle = pose[part]
            a.update(position_en_m=[e,n,z],bearing_deg=angle,pitch_deg=pitch)
            if pack:
                if part=="head":
                    m = load(a["mesh_id"])
                    # Use a rigid eye pair in this animated head; R29 lids
                    # remain separate, without consuming the four R36 roles.
                    for side,d in (("l",1),("r",-1)):
                        eye = actors[base+"_eye_"+side]
                        _append(m,load(eye["mesh_id"]),(EYE_X,d*CENTRES[0],EYE_Z),
                                pitch=-1.92,yaw=-.57*d)
                        a["material_overrides"].update(eye["material_overrides"])
                    emit(a,m)
                    tint(a,r18_mask="mask",r14_lock_0="lock",r14_root_0="root")
                elif part=="torso":
                    m = load(a["mesh_id"])
                    _rucksack(m)
                    _collar(m,True)
                    emit(a,m)
                    tint(a,r12_parka="saffron",r18_night="dark",r12_denim="pack",
                         r12_webbing="tape")
                elif part.startswith(("upper_","lower_")):
                    tint(a,r12_parka="arm",r18_night="yoke",r12_webbing="tape")
                else:
                    tint(a,r12_denim="jeans")
            else:
                if part in ("lower_r","torso"):
                    m = load(a["mesh_id"])
                    if part=="lower_r":
                        _carry(m)
                    else:
                        _collar(m,False)
                    emit(a,m)
                if part=="head":
                    tint(a,r18_oat="fleece",r14_face_1="warm")
                else:
                    tint(a,r12_wool="wool" if part=="torso" else "cuff",
                         r49_scarf="knit",r12_knit="knit",r12_twill="ink",
                         r49_satchel="tote",r49_straps="lace",r12_suede="lace")
        scene["r08_walkers"].append(w)
        walks.append(w)
    for a in additions:
        slots = set(specs[a["mesh_id"]]["materials"])
        over = a["material_overrides"]
        if not set(over)<=slots or not (slots|set(over.values()))<=mats.keys():
            raise ValueError("Unbound R61 material on "+a["id"])
    scene["props"].extend(additions)
    scene["r14_promenade"] += len(walks)
    ref = next(c for c in scene["cameras"] if c["id"]=="CycleReturn")
    eye = np.array(_xy(121.87,77.78))
    east,north = np.asarray(_xy(124.68,76.53))-eye
    scene["cameras"].append(dict(ref,id="LanePeople",focus_id=_BENCH,
        position_en_m=[*eye.tolist(),0.],height_above_surface_m=1.477,
        bearing_deg=degrees(atan2(east,north))%360.,pitch_deg=-12.65,hfov_deg=58.2,
        description="Rest on the ash bench by the station cycle return"))
    scene["r61_sidelife"] = dict(bench=_BENCH,walkers=[w["id"] for w in walks],
        distances_m=[w["length_m"] for w in walks],meshes=changed,measured=False)
