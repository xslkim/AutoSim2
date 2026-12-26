"""R49. Two independent commuters on the Hongda side of Rongjing station.

The landing and the parking apron are at different heights. Read the baked
station translation for the first and the R42 kerb basis for the second.
S10 constrains their silhouettes at rest, not identities or a surveyed path.
No panorama pixels enter the assets. Scene positions in m, pattern in mm.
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
from .a1_r15_station import ST_CENTER, FWD, RIGHT, ST_BRG, SHELL
from .a1_r16_ped import _ramp, _unit
from .a1_r29_portrait import _compact, EYE_X, EYE_Z, CENTRES
from .a1_r35_hands import _Hand, _fit
from .a1_r42_sidewalk import _xy
from .a1_r45_waiting import _sweep as _tube, _rotation, _normals

_WALK = "R49_SideWalk"
_WAIT = "R49_SideWait"
_SOURCE = "R14_Walk_00"
_TOTE = "r49_satchel"
_TAPE = "r49_straps"
_EDGE = "r49_welt"
_SCARF = "r49_scarf"


def _sweep(m,slot,*args,**kwargs):
    m._faces_by_mat.setdefault(slot,[])
    _tube(m,slot,*args,**kwargs)


def _cloth(mats):
    # Keep the original thread pitch, directional normals and roughness.
    mats["r49_palm"] = dict(mats["r14_skin_1"],base_color=[.592,.351,.266])
    mats["r49_nails"] = dict(mats["r14_nail_1"],base_color=[.67,.429,.33])
    cuts = (
        ("r49_ash", "r41_wool_r33_R14_Walk_00_coat", (.291,.348,.409)),
        ("r49_sleeve", "r41_overcoat_r33_R14_Walk_00_coat", (.268,.328,.395)),
        ("r49_dusk", "r41_denim_r33_r16_graphite", (.052,.068,.087)),
        ("r49_hat", "r33_r18_oat", (.123,.17,.218)),
        ("r49_charcoal", "r37_olive_chest", (.057,.063,.077)),
        ("r49_parka", "r37_olive_arm", (.055,.065,.082)),
        ("r49_yoke", "r37_yoke", (.026,.033,.045)),
        ("r49_graphite", "r33_r18_night", (.047,.058,.073)),
        ("r49_muffler", "r33_r16_plum", (.122,.158,.194)),
        (_SCARF,"r33_r16_plum", (.271,.442,.656)),
        (_TOTE,"r33_r12_canvas", (.033,.045,.061)),
        (_TAPE,"r33_r12_webbing", (.079,.061,.046)),
        (_EDGE,"r33_r12_suede", (.221,.147,.083)),
    )
    for key,origin,tone in cuts:
        mats[key] = dict(mats[origin],texture_tint_linear=list(tone))


def _satchel(m):
    """Finger loops cradle two close-set handles. No separate free prop."""
    hand = _Hand("Companion",-1)
    hand.roll,hand.turn,hand.curl = .27,.01,1.92
    skin = "r14_skin_1"
    first = _fit(m,skin,0,hand.palm())
    for k in range(4):
        finger,nail = hand.finger(k)
        first = _fit(m,skin,first,finger)
        _fit(m,"r14_nail_1",k*80,nail)
    _fit(m,skin,first,hand.thumb())

    # The hand's local forward swing centres around 11 degrees. Offset
    # the pattern there and let the gait solve the rest on the forearm.
    pivot = np.array([4.,-21.,-350.])
    axes = _rotation(radians(-11.))
    def put(p):
        return np.asarray(p)@axes+pivot

    # The lower gusset sits outboard of the trouser leg. Vary the folds
    # along the tall faces, with two turned-in ends and a pinched mouth.
    shell = []
    theta = tau*np.arange(36)/36.
    xx = np.sign(np.cos(theta))*np.abs(np.cos(theta))**.43
    yy = np.sign(np.sin(theta))*np.abs(np.sin(theta))**.51
    for z,w,d,y in ((-357,142,46,-72),(-353,150,54,-72),(-342,154,58,-72),
                    (-310,157,59,-72),(-243,159,57,-71),(-179,162,51,-69),
                    (-143,165,47,-68),(-128,164,44,-66),(-122,163,43,-66)):
        x = w*xx-9.
        fold = .058*np.cos(.067*x+.021*z)+.024*np.sin(.076*x-.033*z)
        side = y+yy*d*(1.+fold)
        lift = z+.035*x+3.8*np.sin(theta*3.7+1.)*_ramp(z,-274.,-128.)
        pts = put(np.column_stack((x,side,lift)))
        shell.append(pts)
    m.add_loft([[tuple(p*.001) for p in row] for row in shell],_TOTE,
               cap_start=True,cap_end=True,uv_scale_m=.32)
    for row in (shell[1],shell[-1]):
        p = np.vstack((row,row[:1]))
        _sweep(m,_TAPE,p,[2.2]*len(p),axes[2],7)
    for face in (-1.,1.):
        y = -66.+face*43.
        # Fine piping and a pressed welt at the base of the side pocket.
        for sign in (-1.,1.):
            x = sign*87.-9.
            q = [(x,y+face*3.,-180.),(x,y+face*2.,-138.),
                 (x*.96,y*.93,-115.),(x*.84,y*.68,-71.),
                 (x*.69,y*.32,-26.),(x*.56,face*3.1,-6.),
                 (x*.28,face*3.1,0.),(0.,face*3.1,0.)]
            _sweep(m,_TAPE,put(q),[(6.9,2.6),(7.,2.8),(6.2,2.6),(5.8,2.3),
                                    (5.,2.6),(4.,2.7),(3.7,2.54),(3.7,2.54)],axes[0],10)
            rivet = put([(x,y,-152.),(x,y+face*6.,-152.),(x,y+face*7.,-152.)])
            _sweep(m,"metal_silver_clad",rivet,[3.,3.3,2.6],axes[0],9)
        p = put([(-133.,y+face*7.,-203.),(-78.,y+face*8.,-206.),
                 (8.,y+face*8.,-205.),(74.,y+face*6.,-201.),(117.,y+face*4.,-197.)])
        _sweep(m,_EDGE,p,[1.65]*len(p),axes[2],7)


def _scarf(m):
    """Drape the end of the knit over the existing belt and lapels."""
    path = [(103.,-32.,528.),(125.,-32.,492.),(140.,-37.,458.),
            (151.,-44.,424.),(154.,-49.,388.),(151.,-55.,345.),
            (149.,-61.,296.),(144.,-70.,250.),(142.,-80.,212.),
            (142.,-85.,170.),(143.,-83.,145.)]
    sizes = [(19.,47.),(17.,48.),(13.,43.),(10.,42.),(11.,44.),
             (10.,43.),(10.,42.),(9.,43.),(8.,44.),(9.,45.),(7.,45.)]
    _sweep(m,_SCARF,path,sizes,steps=22)
    for j in range(9):
        y = -83.+8.84*(j-4)
        q = [(143.,y,147.),(142.+sin(j),y-1.,136.),
             (144.+2.*cos(j),y-.5,118.+4.*cos(j*4.))]
        _sweep(m,_SCARF,q,[2.1,2.,1.52],steps=6)


def _stance(m):
    """Stagger the two shoes without tipping either sole off the landing."""
    p = np.array(m._verts)*1000.
    def displace(q):
        x,y,z = q.T
        side = np.sign(y)
        load = _ramp(z,642.,133.)
        angle = np.deg2rad(6.4)*side*load
        a,b = np.cos(angle),np.sin(angle)
        foot = y-97.*side
        return np.column_stack((x*a-foot*b+(72.*side+15.)*load,
                                foot*a+x*b+side*(97.+21.*load),z))
    refs = np.concatenate([np.asarray(m._faces_by_mat[k]).reshape(-1,3)
                           for k in ("r12_denim","r12_webbing","r12_outsole","r12_canvas")])-1
    normal = np.asarray(m._normals)
    idx,first = np.unique(refs[:,2],return_index=True)
    xyz = p[refs[first,0]]
    # Carry split tangents on the hard edges of each sole through the
    # smooth change of direction at the shin.
    j = np.stack([displace(xyz+r)-displace(xyz-r) for r in np.eye(3)],axis=1)
    normal[idx] = _unit(np.linalg.solve(j,normal[idx,:,None])[:,:,0])
    m._normals[:] = map(tuple,normal.tolist())
    m._verts[:] = map(tuple,(displace(p)*.001).tolist())


def _jacket(m):
    """Short quilted shell worn by the person holding a travel card."""
    _stance(m)
    p = np.array(m._verts)*1000.
    key = "r37_olive_chest"
    ids = np.unique(np.array(m._faces_by_mat[key])[:,:,0])-1
    x,y,z = p[ids].T
    angle = np.arctan2(y,x)
    h = z+13.*np.sin(2.*angle)+5.3*np.sin(5.*angle+.013*z)
    seam = (h+44.)%81.-40.5
    keep = _ramp(z,905.,953.)*_ramp(z,1268.,1226.)*_ramp(abs(y),17.,51.)
    radius = (2.14-8.1*np.exp(-(seam/9.7)**2)+1.9*np.sin(.029*z+7.*angle))*keep
    p[ids,0] += radius*np.cos(angle)
    p[ids,1] += radius*np.sin(angle)
    _normals(m,p,key)
    m._verts[:] = map(tuple,(p*.001).tolist())
    # Soft loop touches the collar without standing up through the chin.
    a = np.linspace(0.,tau,43)
    v = np.column_stack((92.*np.cos(a)+3.,94.*np.sin(a),1441.+11.*np.sin(2.*a)))
    _sweep(m,"r49_muffler",v,[(36.,28.)]*len(v),(0.,0.,1.),16)


def _route():
    """A 48-second round trip through the gap ahead of the dark saloon."""
    a = np.array(_xy(76.28,4.90))
    b = np.array(_xy(62.35,4.75))
    east,north = b-a
    span = float(np.linalg.norm(b-a))
    # Reserve 1.30 s for the planted turn, .66 s for the two eased ends.
    # The half-cycle stays exactly 24 s; no short repeated reversals.
    return dict(id=_WALK,style=1,scale=.974,speed_mps=span/22.04,period_s=1.275,
        offset_s=2.492,phase=.22,length_m=span,z=.158,loop_s=48.,
        bearing=degrees(atan2(east,north))%360.,start_en=a.tolist(),
        r27_stride=True,r23_gaze=20,
        r29_lids=[1.25,4.75,8.46,11.17,15.22,17.39,20.32,24.88,
                  29.19,33.03,36.42,40.74,44.55,47.21])


def finish_commuters(scene,folder):
    """Register conventional R08 and R30 actors without editing their donors."""
    if scene.get("r49_commuters"):
        return
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    shell = next(a for a in scene["landmarks"] if a["id"]==SHELL)
    if shell["bearing_deg"]!=90. or shell["size_m"]!=[1.,1.,1.]:
        raise ValueError("Unexpected Hongda station transform")
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    _cloth(mats)
    additions = []
    changed = []

    def read(key,mid=""):
        mesh = MeshBuilder(mid)
        _retain(mesh,(root/specs[key]["obj_path"]).read_text("utf8"),Counter())
        return mesh

    def write(m,actor):
        old = specs[actor["mesh_id"]]
        _compact(m)
        rel = f"meshes/{m.name}.obj"
        m.export_obj(root/rel)
        scene["custom_meshes"].append(dict(old,id=m.name,obj_path=rel,materials=m.materials_used))
        actor["mesh_id"] = m.name
        for group in ("r49_meshes","r09_import_normals"):
            scene.setdefault(group,[]).append(m.name)
        changed.append(m.name)

    def person(source,uid,scale,tag):
        if uid in actors:
            raise ValueError("R49 role in use: "+uid)
        a = deepcopy(actors[source])
        a.update(id=uid,size_m=[scale]*3,tags=[tag,"R49_Commuters"])
        additions.append(a)
        return a

    # The waiting passenger is inside the top landing, against the jamb.
    # R47 authored the door in station space; the actor is also translated.
    origin = np.asarray(ST_CENTER)+np.asarray(shell["position_en_m"][:2])
    xy = origin-37.47*np.asarray(FWD)-11.56*np.asarray(RIGHT)
    bearing = (ST_BRG-124.)%360.
    scale = 1.017
    level = .765+shell["position_en_m"][2]
    waiter = person("R23_Visitor_Exit",_WAIT,scale,"R30_Body")
    waiter.update(position_en_m=[*xy.tolist(),level],bearing_deg=bearing)
    jacket = read(waiter["mesh_id"],_WAIT+"_body")
    _jacket(jacket)
    waiter["material_overrides"].update(r37_olive_chest="r49_charcoal",
        r12_parka="r49_parka",r18_night="r49_yoke",r12_denim="r49_dusk")
    write(jacket,waiter)
    pivot = [*xy.tolist(),level+scale*1.4591]
    head = person("R14_Wait_15_head",_WAIT+"_head",scale,"R30_Head")
    head.update(position_en_m=pivot,bearing_deg=bearing)
    head["material_overrides"]["r18_night"] = "r49_graphite"
    portrait = MeshBuilder(_WAIT+"_head")
    _append(portrait,read(head["mesh_id"]),(0.,0.,0.),pitch=-7.3)
    write(portrait,head)
    scene["r30_waiters"].append(dict(id=_WAIT,role="SideWait",body_id=_WAIT,
        head_id=head["id"],pivot_en_m=pivot,pivot_local_m=[0.,0.,1.4591],
        scale=scale,bearing_deg=bearing,pitch_deg=0.,roll_deg=0.,
        yaw_range_deg=[-17,15],pitch_range_deg=[-6,7]))

    # Independent joints, blink timing and gaze. The R46 eyes are fitted
    # to this head, because R36's four named gaze tracks remain exclusive
    # to the principals. The R29 upper lids retain their corneal pivots.
    w = _route()
    pose = a1_motion.sample(w,0.)
    for part in a1_motion.parts(w):
        a = person(_SOURCE+"_"+part,_WALK+"_"+part,w["scale"],"R08_Walk")
        e,n,z,pitch,yaw = pose[part]
        a.update(position_en_m=[e,n,z],bearing_deg=yaw,pitch_deg=pitch)
        over = a["material_overrides"]
        if "r12_wool" in over:
            over["r12_wool"] = "r49_ash" if part=="torso" else "r49_sleeve"
        if "r12_twill" in over:
            over["r12_twill"] = "r49_dusk"
        if "r12_suede" in over:
            over["r12_suede"] = _TAPE
        if part in ("lower_r","lower_l"):
            over.update(r14_skin_1="r49_palm",r14_nail_1="r49_nails")
        if part not in ("lower_r","head","torso"):
            continue
        m = read(a["mesh_id"],a["id"])
        if part=="head":
            for eye,sign in (("eye_l",1.),("eye_r",-1.)):
                child = actors[_SOURCE+"_"+eye]
                sphere = read(child["mesh_id"])
                _append(m,sphere,(EYE_X,sign*CENTRES[1],EYE_Z),pitch=-1.6,yaw=-sign*.41)
                over.update(child["material_overrides"])
            over["r18_oat"] = "r49_hat"
        elif part=="torso":
            _scarf(m)
            over["r12_knit"] = _SCARF
        else:
            _satchel(m)
        write(m,a)
    all_slots = {i["id"]:i["materials"] for i in scene["custom_meshes"]}
    for a in additions:
        keys = set(all_slots[a["mesh_id"]])
        over = a["material_overrides"]
        if not (set(over)<=keys and set(over.values())<=mats.keys() and keys<=mats.keys()):
            raise ValueError("Unbound commuter materials on "+a["id"])
    scene["props"].extend(additions)
    scene["r08_walkers"].append(w)
    scene["r14_promenade"] += 1
    ref = next(c for c in scene["cameras"] if c["id"]=="FlankFront")
    if any(c["id"]=="SideCommuters" for c in scene["cameras"]):
        raise ValueError("SideCommuters camera already in use")
    eye = np.array(_xy(77.12,-1.44))
    target = .55*xy+.45*np.array(pose["torso"][:2])
    east,north = target-eye
    scene["cameras"].append(dict(ref,id="SideCommuters",focus_id=_WAIT,
        position_en_m=[*eye.tolist(),0.],height_above_surface_m=1.694,
        bearing_deg=degrees(atan2(east,north))%360.,pitch_deg=-1.64,hfov_deg=48.5,
        description="Hongda side landing and a shopper passing the dark saloon"))
    scene["r49_commuters"] = dict(walker=_WALK,waiter=_WAIT,meshes=changed,
        landing_z=level,apron_z=w["z"],route_m=w["length_m"],measured=False)
