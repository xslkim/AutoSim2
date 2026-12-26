"""R51. Two waiting Hongda riders, fitted in the existing R33 local frames.

Clothing, helmet trim and mask designs are estimates, not a reconstruction
of individual people. Dimensions are millimetres before export. Nothing is
placed on the road; all six original actors and both head pivots stay put.
"""
from collections import Counter
from math import atan2, cos, degrees, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r14_commuters import _append
from .a1_r16_ped import _ramp
from .a1_r29_portrait import _compact
from .a1_r41_tailoring import _chart
from .a1_r43_outerwear import _cord
from .a1_r45_waiting import _normals
from .a1_r50_coat import _panel, _roll

_CHEST = ("r12_parka","r12_wool")
_ARM = ("r51_indigo","r51_sienna")
_UPPER = ("r51_ink","r51_tobacco")
_TRIM = "r51_edge"
_GRIP = "r51_glove"
_TAPE = "r51_flash"
_CAP = "r51_peak"
_MASK = "r51_storm"
_NECK = ("r51_funnel","r51_claret")


def _materials(mats):
    for name,key,rgb in (
        (_ARM[0],"r41_sleeve_r33_r12_parka",(.091,.144,.211)),
        (_UPPER[0],"r41_sleeve_r33_r18_night",(.063,.092,.119)),
        (_ARM[1],"r41_sleeve_r33_r12_fleece",(.345,.214,.121)),
        (_UPPER[1],"r41_sleeve_r33_r18_slate",(.196,.109,.067)),
        ("r51_smoke","r41_jacket_r33_r12_parka_chest",(.083,.14,.20)),
        ("r51_ochre","r41_jacket_r33_r12_fleece_chest",(.349,.205,.115)),
        (_NECK[0],"r33_r16_plum",(.12,.145,.152)),
        (_NECK[1],"r33_r16_plum",(.32,.067,.077)),
        (_TRIM,"r33_r12_webbing",(.052,.067,.081)),
        (_GRIP,"r33_r12_suede",(.106,.118,.122)),
        (_MASK,"r33_r12_knit",(.209,.227,.213)),
        ("r51_merlot","r33_wine",(.37,.10,.089)),
        ("r51_graphite","r16_quilt",(.106,.154,.183)),
    ):
        mats[name] = dict(mats[key],texture_tint_linear=list(rgb))
    for key,src,color,smooth in (
        (_TAPE,"r16_piping",(.516,.526,.451),.46),
        (_CAP,"r13_graphite",(.052,.057,.062),.41),
        ("r51_amber","r33_cider",(.645,.341,.085),.35),
        ("r51_jet","r13_ink",(.048,.079,.091),.29),
    ):
        mats[key] = dict(mats[src],base_color=list(color),roughness=smooth)


def _chest(m,i):
    """Reshape padded baffles in the seated torso's untilted chart."""
    main = _CHEST[i]
    cutoff = (4672,4832)[i]
    if len(m._faces_by_mat[main])!=cutoff+7952:
        raise ValueError("R33 scooter coat pattern changed")
    del m._faces_by_mat[main][cutoff-232:]
    # Remove the two old rigid cuff rings. The grip and brake hardware do
    # not belong to the rings and must stay on their original sockets.
    tape = m._faces_by_mat["r12_suede" if i else "r12_webbing"]
    cuff = 2628 if i else 2886
    del tape[-160:]
    del tape[cuff:cuff+160]
    p = np.asarray(m._verts)*1000.
    a = radians((-7.,-10.)[i])
    rot = np.array([[cos(a),0.,sin(a)],[0.,1.,0.],[-sin(a),0.,cos(a)]])
    hip = np.array([-291.,0.,823.])
    local = (p-hip)@rot.T
    x,y,z = local.T
    ang = np.arctan2(y,x)
    # Apply the same displacement under bag straps, buckles and zipper tape.
    q = z+8.*np.sin(2.*ang+.27*i)+4.*np.cos(3.*ang-.011*z)
    gap = (q+18.+i*23.)%78.-39.
    cloth = 3.6-7.9*np.exp(-(gap/7.6)**2)+1.7*np.sin(7.*ang+.021*z)
    cloth += 2.4*np.sin(.056*q+3.*ang)
    cloth *= _ramp(z,28.,109.)*_ramp(z,468.,382.)*_ramp(np.hypot(x,y),261.,174.)
    cloth *= _ramp(abs(y),4.,36.)*(1.-.38*i)
    # Distinct limbs may touch the coat and stay rigid at the grips.
    movable = np.zeros(len(p),bool)
    for key in (main,"r12_suede" if i else "r12_webbing","ped_cloth_dark","metal_silver_clad"):
        if key in m._faces_by_mat:
            refs = np.asarray(m._faces_by_mat[key])[:,:,0]
            movable[refs.reshape(-1)-1] = True
    cloth *= movable
    local[:,0] += cloth*np.cos(ang)
    local[:,1] += cloth*np.sin(ang)
    # The cylindrical chart is expressed in this local frame. Restore the
    # original normal basis after charting the cloth only.
    m._verts = list(map(tuple,(local*.001).tolist()))
    normals = np.asarray(m._normals)
    m._normals = list(map(tuple,(normals@rot.T).tolist()))
    _chart(m,main,"torso","jacket")
    m._normals = list(map(tuple,(np.asarray(m._normals)@rot).tolist()))
    m._verts = list(map(tuple,((local@rot+hip)*.001).tolist()))


def _sleeve(m,i,d):
    """A single continuous bent sleeve, tapering into the fixed R33 mitt."""
    # Stations from inside the yoke to the existing wrist, including the
    # rolled cuff. Tilt angles use local X forward, Z up, measured from X.
    phone = i and d<0
    x0 = -212 if i else -236
    rows = [(x0-40,112,1287,-28,19,23),(x0-23,145,1279,-32,46,54),
            (x0,182,1259,-40,68,71)]
    if phone:
        rows += [(-185,202,1224,-59,71,76),(-160,226,1165,-75,68,69),
                 (-151,238,1113,-72,61,64),(-139,243,1079,-54,57,58),
                 (-123,244,1061,-27,53,56),(-100,241,1057,8,52,55),
                 (-74,225,1069,31,51,54),(-39,191,1110,46,49,52),
                 (2,157,1158,48,47,49),(19,141,1178,48,49,49),
                 (26,136,1186,48,44,44),(33,131,1194,48,38,39)]
    else:
        gx = 280.5+d*(33. if i else -16.)
        h = 32. if i else -13.
        rows += [(x0+43,221,1211,-52,74,77),(x0+89,244,1149,-52,69,68),
                 (-83,254,1084+.43*h,-43,65,66),(-46,258,1053+.62*h,-28,64,61),
                 (2,257,1034+.79*h,-11,62,61),(56,253,1027+.94*h,-3,60,57),
                 (gx-128,235,1025+h,-2,53,54),(gx-102,231,1026+h,0,53,52),
                 (gx-89,230,1026+h,0,49,50),(gx-81,231,1026+h,0,43,45)]
    p = np.asarray(rows)
    param = np.r_[0.,np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1).cumsum()]
    n = 36
    s = np.linspace(0.,param[-1],68)[:,None]
    x,y,z,b,rx,ry = [np.interp(s,param,c) for c in p.T]
    b = np.radians(b)
    a = np.linspace(-np.pi,np.pi,n+1)[None,:-1]
    ca,sa = np.cos(a),np.sin(a)
    q = s+10.*np.sin(2.*a+.01*s)+3.*np.cos(5.*a+.013*s)
    gap = (q+4.*d+11.*i)%71.-35.5
    r = 2.-6.2*np.exp(-(gap/7.1)**2)+1.63*np.cos(3.*a+.024*s)
    for j,t in enumerate((95.,169.,209.,264.,301.,354.,418.,478.)):
        e = s-t+25.*np.sin(a+d*j*1.37)
        r += (3.2+1.7*np.cos(a+j))*(np.exp(-(e/7.8)**2)-.72*np.exp(-((e+8.)/6.6)**2))
    r *= _ramp(s,50.,109.)*_ramp(s,param[-1]-16.,param[-1]-53.)
    # Compress the cloth on the inside of the tight phone elbow, where
    # full-radius sections would double back through the elbow.
    if phone:
        inner = np.maximum(0.,-ca)*np.exp(-((s-param[7])/75.)**2)
        rx = rx-31.*inner
        r *= 1.-.74*inner
    radial = (rx+r)*ca
    grid = np.stack((x+np.sin(b)*radial,d*y+(ry+r)*sa,z-np.cos(b)*radial),axis=2)
    groups = [_TRIM if u>param[-1]-17. else _UPPER[i] if u<146. else _ARM[i]
              for u in s[:-1,0]]
    uv = np.stack(np.meshgrid(np.linspace(0.,1.,n+1),(.91-s[:,0]/702.)),axis=2)
    _panel(m,grid,groups,uv,True)


def _glove(m,i,d):
    """Padded knuckles around the occupied grips; leave the phone exposed."""
    if i and d<0:
        # R33 gloved phone hand in its original tilted case coordinates.
        part = MeshBuilder()
        part._faces_by_mat[_TRIM] = []
        for k in range(4):
            z = -56.+18.*k
            _cord(part,_TRIM,[(18.,-43.,z+6.),(25.,-30.,z+8.),
                               (26.,-21.,z+10.),(20.,-10.+2.*k,z+12.)],1.27)
        _append(m,part,(.114,-.098,1.244),-29.,-19.)
        return
    gx = 280.5+d*(33. if i else -16.)
    h = 32. if i else -13.
    a = np.arange(32)*tau/32.
    c,s = np.cos(a),np.sin(a)
    grid = []
    for x,z,rz,ry in ((-104,1028,43,43),(-98,1027,48,47),(-89,1027,49,48),
                       (-80,1026,45,44),(-67,1026,44,41),(-54,1028,44,44),
                       (-42,1029,45,48),(-21,1028,47,51),(-9,1026,47,52),
                       (5,1022,46,51),(16,1018,44,48),(29,1012,39,44),
                       (40,1007,31,39),(47,1005,21,33),(49,1002,7,22)):
        shift = 1.8*np.sin(a*7.+x*.018)+1.3*np.sin(a*4.)
        grid.append(np.column_stack((gx+x+d*3.2*s,233.*d+(ry+shift)*s,z+h-(rz+shift)*c)))
    grid = np.asarray(grid)
    groups = [_TRIM]*4+[_GRIP]*10
    uv = np.stack(np.meshgrid(np.linspace(0.,1.,33),np.linspace(0.,.82,len(grid))),axis=2)
    _panel(m,grid,groups,uv,True)
    for j in (14,16,18):
        path = grid[7:14,j].copy()
        path[:,2] += 1.2
        _cord(m,_TRIM,path,1.38)
    m._faces_by_mat.setdefault(_TAPE,[])
    _cord(m,_TAPE,grid[5,13:20]+[0.,0.,1.6],1.84)


def _scarf(m,i,pivot):
    """Cowl gathered behind the helmet, dipping clear of the turning chin."""
    a = np.arange(68)*tau/68.
    c,s = np.cos(a),np.sin(a)
    front = np.maximum(0.,c)
    if i:
        # The R33 scarf reaches too far forward into the tilted jaw.
        m._faces_by_mat.pop("r12_knit")
    rows = []
    profile = ((-96,109,114),(-86,128,129),(-72,133,134),(-62,132,136),
               (-54,128,128),(-49,125,123),(-41,133,131),(-28,137,132),
               (-18,133,128),(-11,125,123),(-5,122,121),(1,125,123),
               (11,122,118),(18,118,112),(23,113,107),(25,105,99),
               (23,98,91),(15,88,83),(1,79,74),(-16,62,63),(-35,47,49))
    for z,rx,ry in profile:
        high = np.clip((z+148.)/170.,0.,1.) if i else _ramp(z,-96.,20.)
        r = 3.8*np.cos(a*3.-z*.023)+2.3*np.sin(7.*a+z*.056)+1.8*np.cos(10.*a+.29*i)
        h = z+3.9*np.sin(3.*a+.025*z)+7.6*s+3.7*np.cos(2.*a-.074*z)
        h += high*(11.-(30.+34.*i)*front**2.2+6.*np.sin(2.*a+i))
        h -= high*(17.-8.*i)*front**1.25
        x = -5.+(rx+r)*c
        rows.append(np.column_stack((x,(ry+r)*s,h)))
    grid = np.array(rows)+np.array(pivot)*1000.
    _roll(m,grid,[_NECK[i]]*(len(rows)-1),2.8)
    _cord(m,_NECK[i],np.vstack((grid[14],grid[14,:1])),1.65)
    if i:
        # The phone user's forward-leaning neck exposes the inside of
        # the cowl on a side glance. A soft insert closes the rear.
        lining = []
        for r,z in ((95,-117),(91,-94),(78,-51),(71,-24),(63,-10),
                    (54,-6),(44,-8),(36,-15),(19,-20),(6,-24)):
            lining.append(np.column_stack((-8.+r*c,r*s,z-17.*front+3.*s)))
        _roll(m,np.array(lining)+np.asarray(pivot)*1000.,[_NECK[i]]*9,1.6)


def _dome(m,part,i):
    """Round over the hard-shell crown, retaining the visor and trim datum."""
    slot = "r13_ink" if i else "r33_cider"
    if len(m._faces_by_mat[slot])!=440:
        raise ValueError("Helmet shell changed")
    m._faces_by_mat[slot].clear()
    p = np.array([(222,12,129,111,113),(238,12,133,115,104),
                  (250,12,134,115,87),(266,11,130,112,65),
                  (281,11,120,106,47),(296,10,108,96,31),
                  (310,8,91,82,18),(320,7,70,64,9),
                  (326,6,45,41,4),(329,6,24,22,1),(330,6,5,5,0)])
    u = np.arange(len(p)-1)
    tangent = np.gradient(p,axis=0)
    t = np.tile([0.,.5],len(u))[:,None]
    u = np.repeat(u,2)
    values = (1.-t)**2*((1.+2.*t)*p[u]+t*tangent[u])
    values += t*t*((3.-2.*t)*p[u+1]-(1.-t)*tangent[u+1])
    z,x,rx,ry,drop = [v[:,None] for v in np.vstack((values,p[-1])).T]
    a = tau*np.arange(80)[None,:]/80.
    c,s = np.cos(a),np.sin(a)
    z = z-drop*((1.-c)*.5)**.67
    grid = np.stack((x+rx*c,ry*s,z),axis=2)
    _roll(part,grid,[slot]*(len(grid)-1),2.)
    rim = grid[-1]*.001
    centre = tuple(rim.mean(0))
    for a,b in zip(rim,np.roll(rim,-1,axis=0)):
        part.add_triangle(centre,tuple(a),tuple(b),slot,uv_scale_m=.16)
    # Recessed ventilation slots and enamel ribs follow the same meridians.
    for d in (1,-1):
        for row in (9,11):
            vent = grid[row,d*np.arange(16,26)]
            _cord(part,_CAP,vent,2.05)
        ridge = grid[6:15,d*(11 if i else 7)]
        _cord(part,slot,ridge,1.51)


def _helmet(m,i):
    """Details co-rotate with the R33 head using its authored initial pose."""
    part = MeshBuilder()
    part._faces_by_mat = {_CAP:[],_TAPE:[],_TRIM:[]}
    _dome(m,part,i)
    # Fill the gap from hard-shell rubber to the hairline with a foam
    # return. This stays above the spectacle hinges on the amber helmet.
    a = tau*np.arange(56)/56.
    c,s = np.cos(a),np.sin(a)
    pad = []
    for z,x,rx,ry in ((227,10,65,59),(212,10,90,78),(208,10,104,90),
                      (207,11,116,98),(213,12,121,104),(224,12,125,110)):
        h = z-106.*((1.-c)*.5)**.67
        pad.append(np.column_stack((x+rx*c,ry*s,h)))
    _roll(part,np.array(pad),[_TRIM]*5,1.7)
    # Roll a rubber lip over the visor edge. Place the weather strip along
    # the existing red / white forehead band, following the crown's slope.
    a = np.linspace(-.91,.91,27)
    peak = np.column_stack((20.+129.*np.cos(a)+47.*np.cos(a*1.59),
                            111.*np.sin(a),211.+1.35*np.cos(a*1.56)))
    _cord(part,_CAP,peak,4.1 if i==0 else 3.6)
    for side in (-1.,1.):
        a = side*np.linspace(1.18 if i else .78,2.45,28)
        band = np.column_stack((12.+135.*np.cos(a),116.*np.sin(a),
                               238.-106.*((1.-np.cos(a))*.5)**.67))
        _cord(part,_TAPE,band,2.16)
        # Ear cushions under the hard shell, with the original pivot stud
        # and chin webbing left exposed.
        b = np.arange(28)*tau/28.
        pad = []
        for z,x,rx,ry in ((57,4,9,6),(63,0,24,12),(82,-9,33,16),
                          (103,-19,43,20),(121,-25,45,21),(145,-25,41,17),
                          (163,-23,34,14),(177,-23,21,11),(180,-22,11,6)):
            pad.append(np.column_stack((x+rx*np.cos(b),side*84.+ry*np.sin(b),
                                        z+2.*np.cos(2.*b))))
        _roll(part,np.array(pad),[_TRIM]*8,.83)
        _cord(part,_CAP,[(-32.,side*102.,133.),(-20.,side*104.,99.),
                          (2.,side*97.,72.),(17.,side*92.,68.)],2.3)
    if i==0:
        # Soft thermal face cover, cut under the lens rims. The original
        # face, spectacles and all fastenings remain in the head mesh.
        a = np.arange(72)*tau/72.
        c,s = np.cos(a),np.sin(a)
        nose = np.maximum(0.,c)
        cover = []
        for z,rx,ry,drop in ((13.,70.,51.,-18.),(12.,84.,61.,-19.),
                             (18.,100.,68.,-16.),(27.,109.,73.,-12.),
                             (36.,113.,77.,-9.),(49.,117.,80.,-5.),
                             (59.,116.,82.,-2.),(63.,120.,83.,-1.),
                             (74.,121.,84.,3.),(82.,119.,84.,7.),
                             (91.,121.,84.,12.),(97.,119.,83.,14.),
                             (103.,116.,82.,17.),(105.,112.,81.,18.)):
            pleat = 2.1*np.cos(10.*a+z*.059)+1.9*np.sin(5.*a-z*.095)
            x = 17.+(rx+pleat)*np.sign(c)*abs(c)**.77
            x += _ramp(z,69.,101.)*3.2*nose**18
            h = z-drop*(1.-nose**6)+2.*np.sin(3.*a+z*.02)
            cover.append(np.column_stack((x,(ry+pleat*.33)*s,h)))
        cover = np.asarray(cover)
        # Keep the rear-facing portion tucked into the ear pads and neck.
        cover[:,:,0] += 42.*np.maximum(0.,-c)
        cover[:,:,1] *= 1.-.52*np.maximum(0.,-c)
        _roll(part,cover,[_MASK]*13,1.6)
        _cord(part,_TRIM,np.vstack((cover[-1,-18:],cover[-1,:19])),1.66)
        _cord(part,_MASK,cover[2:,0]+[1.,0.,0.],1.63)
    _append(m,part,(0.,0.,0.),-32. if i else -1.5,-18. if i else 7.5)


def _blanket(m,i):
    """Drape only the R33 knee cover, edge binding and reflective piping."""
    slot = "r33_wine" if i else "r16_quilt"
    cloth = (slot,"r12_webbing","r16_piping")
    p = np.asarray(m._verts)*1000.
    ids = np.unique(np.concatenate([np.asarray(m._faces_by_mat[k])[:,:,0]
                                    .reshape(-1) for k in cloth]))-1
    if p[ids,2].min()<362. or abs(p[ids,0]).max()>319.:
        raise ValueError("Knee cover no longer isolated from the bike")
    x,y,z = p[ids].T
    fall = _ramp(abs(y),153.,238.)
    end = _ramp(x,-228.,-144.)*_ramp(x,282.,177.)
    billow = np.sin(.041*x+.009*y-.009*z)
    draw = 3.6*np.cos(.065*x+.014*z)+2.2*np.sin(.017*y+.026*x)
    # Side fullness is directed across the knees rather than toward the
    # fork. Both raised hems keep the original bracing-leg cutaways.
    p[ids,1] += np.sign(y)*fall*end*(4.1+4.6*billow+draw)
    p[ids,2] += end*((1.-fall)*(8.+4.*billow+draw)+fall*(5.4*billow-3.4))
    _normals(m,p,slot)
    m._verts = list(map(tuple,(p*.001).tolist()))


def _replace(scene,root,actor,old,kind,i,w):
    key = "R51_"+actor["id"][4:]
    m = MeshBuilder(key)
    _retain(m,(root/old["obj_path"]).read_text("utf8"),Counter())
    overrides = actor["material_overrides"]
    if kind=="body":
        _chest(m,i)
        for d in (1,-1):
            _sleeve(m,i,d)
            _glove(m,i,d)
        _scarf(m,i,w["pivot_local_m"])
        overrides[_CHEST[i]] = ("r51_smoke","r51_ochre")[i]
        overrides["r16_mitten"] = _GRIP
    elif kind=="head":
        _helmet(m,i)
        overrides["r13_ink" if i else "r33_cider"] = "r51_jet" if i else "r51_amber"
    else:
        _blanket(m,i)
        overrides["r33_wine" if i else "r16_quilt"] = "r51_merlot" if i else "r51_graphite"
    _compact(m)
    slots = set(m.materials_used)
    mats = scene["materials"]
    if not (slots<=mats.keys() and overrides.keys()<=slots and
            set(overrides.values())<=mats.keys() and actor["material"] in slots):
        raise ValueError("Unexpected R51 slots on "+key)
    path = f"meshes/{key}.obj"
    m.export_obj(root/path)
    actor["mesh_id"] = key
    scene["custom_meshes"].append(dict(old,id=key,obj_path=path,materials=m.materials_used))
    scene.setdefault("r09_import_normals",[]).append(key)
    scene.setdefault("r51_meshes",[]).append(key)
    return key


def finish_courier(scene,folder):
    """Retain each R33 body, scooter and animated helmet actor identity."""
    if scene.get("r51_courier"):
        return
    root = Path(folder)
    props = {a["id"]:a for a in scene["props"]}
    specs = {x["id"]:x for x in scene["custom_meshes"]}
    records = {w["role"]:w for w in scene["r33_scooters"]}
    _materials(scene["materials"])
    changed = []
    for i,role in enumerate(("ScooterStop","ScooterPhone")):
        w = records[role]
        for kind in ("body","head","scooter"):
            actor = props[w[kind+"_id"]]
            old = specs[actor["mesh_id"]]
            if actor["id"]!=old["id"] or not actor["id"].startswith("R33_"+role):
                raise ValueError("R51 expects original R33 riders")
            changed.append(_replace(scene,root,actor,old,kind,i,w))
    cam = next(c for c in scene["cameras"] if c["id"]=="ScooterStop")
    if any(c["id"]=="JunctionRiders" for c in scene["cameras"]):
        raise ValueError("JunctionRiders already exists")
    # Keep both helmets visible from the curb, clear of the R49 signal pole.
    origin = np.array([99.65,51.25])
    aim = np.array([104.10,48.10])
    bearing = degrees(atan2(*(aim-origin)))%360.
    scene["cameras"].append(dict(cam,id="JunctionRiders",focus_id=records["ScooterStop"]["id"],
        position_en_m=[*origin.tolist(),0.],height_above_surface_m=1.55,
        bearing_deg=bearing,pitch_deg=-10.65,hfov_deg=54.75,
        description="Station-side cycle lane, two winter commuters at the signal"))
    scene["r51_courier"] = changed
