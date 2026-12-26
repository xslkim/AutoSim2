"""R44 resting facial expression in the R29 head frame.

Four local skins only. The two open faces have relaxed lip contact; masked
walkers keep their original lower face. The optical axes, glasses, head
sockets, blinking lids, eye spheres and every motion channel are retained.
All distances in the pattern are in millimetres and precede actor scale.
"""
from collections import Counter
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST
from .a1_r29_portrait import CENTRES, EYE_X, EYE_Z

# Per-performer controls: opening angle, outer canthus, cheek, brow.
_FIT = {
    "North":     (.028, .077, 1.31, 1.01),
    "Companion": (.035, .018, .93, .61),
    "Commuter":  (.034, .059,  .94,  .91),
    "Steps":     (.027, .027, 1.39, .83),
}


def _contact(y,female):
    # Centre of the existing gap measured at 4 mm intervals in frontal
    # sections of the R40 mouth. Keep its handedness and corner asymmetry.
    profile = ([.89,1.1,1.32,1.5,1.52,1.37,1.58,1.74,2.04,2.62,3.08] if female
               else [-1.22,-.80,-.45,-.17,-.27,-.41,-.19,.06,.26,.70,.97])
    return (76.2 if female else 68.9)+np.interp(y,np.arange(-20.,21.,4.),profile)


def _mouth(x,y,z,female):
    d = abs(y)
    t = z-_contact(y,female)
    guard = _ramp(x,84.,98.)*_ramp(d,33.,23.)*_ramp(abs(t),17.,10.)
    lip = _ramp(d,24.,18.)
    corner = np.exp(-((d-19.)/5.4)**2)
    # Bring forward the recessed roll at contact. Preserve a very narrow
    # gap to the R35 oral lining, avoiding interpenetrating surfaces.
    scale = np.exp(-(t/4.6)**2)
    contact = (.648 if female else .612)+.09*corner
    roll = np.exp(-(t/2.49)**2)
    lower = np.exp(-((t+4.1)/3.65)**2)
    upper = np.exp(-((t-5.7)/3.78)**2)
    bow = np.exp(-((d-5.)/3.58)**2)
    taper = np.exp(-(d/17.8)**4)
    # Lower lip volume, paired lip peaks and a shorter upper projection.
    dx = ((2.05*roll+.67*lower-.83*upper+.42*bow*upper)*taper
          +.79*roll*corner+.32*corner*np.exp(-((t+1.4)/6.6)**2))
    dz = -contact*t*scale*_ramp(d,24.,21.)
    dz += (.32*bow-.13*np.exp(-(d/3.)**2))*np.exp(-(t/5.2)**2)
    # The corners stay closed but are no longer at the bottom of a notch.
    dz += (.32 if female else .27)*corner*np.exp(-(t/6.3)**2)
    dy = np.tanh(y/6.)*(.52 if female else .83)*lip*np.exp(-(t/8.6)**2)
    return np.column_stack((dx,dy,dz))*guard[:,None]


def _orbit(x,y,z,style,look):
    """Shape the upper and lower margins about the original corneal pivot.

    Rotate in two planes. Distance to the eye centre remains constant even
    under a changed aperture. Don't move or rescale the animated eyes.
    """
    close,widen,_,_ = _FIT[look]
    side = np.sign(y)
    h = z-EYE_Z*1000.
    a = x-EYE_X*1000.
    b = abs(y)-CENTRES[style]*1000.
    area = _ramp(a,3.,9.)*_ramp(abs(b),16.,11.)*_ramp(abs(h),11.,5.)
    # Ease out the lateral peaks. Less movement toward the tear duct.
    yaw = widen*area*np.tanh(b/5.5)*(.77+.23*np.tanh(b/4.))
    l = a*np.cos(yaw)-b*np.sin(yaw)
    r = a*np.sin(yaw)+b*np.cos(yaw)
    upper = _ramp(h,-.6,2.75)*(.94+.12*side)
    lower = _ramp(h,-.4,-3.3)
    pitch = area*(-close*upper+.011*lower+.009*np.sin(.28*b-.7*side))
    u = l*np.cos(pitch)-h*np.sin(pitch)
    v = l*np.sin(pitch)+h*np.cos(pitch)
    return np.column_stack((u-a,side*(r-b),v-h))


def _planes(x,y,z,look):
    """Brow ridge, upper cheek, jaw angle and transition below the lips."""
    _,_,malar,brow = _FIT[look]
    d = abs(y)
    front = _ramp(x,34.,86.)*_ramp(d,68.,54.)*_ramp(z,23.,39.)*_ramp(z,180.,165.)
    def oval(a,b,w,h):
        return np.exp(-((d-a)/w)**2-((z-b)/h)**2)
    arch = oval(26.,158.+.051*d,19.7,7.4)
    cheek = oval(39.,113.+.18*d,18.3,12.)
    trough = oval(28.,123.+.17*d,13.4,3.5)
    flank = oval(49.,90.,12.,20.)
    dx = brow*arch+malar*cheek-.245*trough-.81*flank
    dy = .61*cheek+.24*arch-.47*flank
    dz = .44*cheek+.41*arch*np.tanh(.073*y)
    if look in ("North","Companion"):
        female = look=="Companion"
        jaw = oval(44.,56.,17.,21.)
        chin = oval(0.,41. if female else 35.,21.,10.)
        labial = oval(0.,61. if female else 52.,12.,4.8)
        plane = oval(24.,81.,11.,17.)
        dx += (1.16 if female else 1.74)*chin-.75*labial-.49*jaw+.57*plane
        dy += (-1.17 if female else .85)*jaw-.8*plane
        dz += (.77 if female else .34)*plane
    else:
        # Keep the fit of the two respirators across the nose and cheeks.
        front *= _ramp(z,112.,126.)
    # Leave the entire socket clear for the angular adjustment above.
    front *= _ramp(abs(z-EYE_Z*1000.),10.,14.)
    return front[:,None]*np.column_stack((dx,dy*np.tanh(.17*y),dz))


def _shape(mb,slot,style,look):
    refs = np.asarray(mb._faces_by_mat[slot])-1
    v,t,n = refs.transpose(2,0,1)
    if not np.array_equal(v[::2,[0,2]],v[1::2,:2]):
        raise ValueError("R44 requires R29 quads for "+look)
    q = np.column_stack((v[::2],v[1::2,2]))
    p = np.asarray(mb._verts)*1000.
    ids = np.unique(v)
    x,y,z = p[ids].T
    delta = _orbit(x,y,z,style,look)+_planes(x,y,z,look)
    if look in ("North","Companion"):
        delta += _mouth(x,y,z,style==1)
        lining = (np.asarray(mb._uvs)[t,1].min(axis=1)>.96)&(p[v,2].max(axis=1)<95.)
        if lining.sum()!=24:
            raise ValueError("Expected the R35 oral lining")
        delta[np.isin(ids,v[lining])] = 0.
    p[ids] += delta
    moved = np.zeros(len(p),dtype=bool)
    moved[ids] = np.linalg.norm(delta,axis=1)>.0001
    touched = np.unique(q[moved[q].any(axis=1)])
    normals = np.asarray(mb._normals)
    mapping = np.zeros(len(p),dtype=int)
    mapping[v] = n
    sums = np.zeros_like(p)
    a,b,c,d = p[q].transpose(1,0,2)
    area = np.cross(c-a,d-b)
    for j in range(4):
        np.add.at(sums,q[:,j],area)
    normals[mapping[touched]] = _unit(sums[touched])
    mb._verts[:] = map(tuple,(p*.001).tolist())
    mb._normals[:] = map(tuple,normals.tolist())

def _maps(paths,style,look):
    """Rebalance the R40 atlas, retaining pore colour and the scalp chart."""
    roi = (640,255,1408,925)
    w,h = roi[2]-roi[0],roi[3]-roi[1]
    y = (np.arange(w,dtype="f")[None,:]+.5-w*.5)*(384./2048.)
    z = (265.-(np.arange(h,dtype="f")[:,None]+roi[1])*272./1023.)
    d = abs(y)
    blend = (_ramp(d,68.,50.)*_ramp(z,35.,53.)*_ramp(z,193.,174.))[...,None]
    # The two static margins use the face chart. The mobile blink lid
    # remains separate; no painted pupil, baked reflection or lash cards.
    upper = ([.1,2.,3.3,3.7,3.9,3.7,2.9,1.8,.85] if style==1 else
             [-2.,.1,1.98,2.72,2.94,2.85,2.1,1.36,.65])
    lower = [-2.2,-3.35,-3.54,-3.48,-3.55,-3.48,-2.46,-.16,.81]
    where = np.arange(18.,43.,3.)
    outer = _ramp(d,18.,23.)*_ramp(d,41.6 if style else 39.,35.)
    lash = np.exp(-((z-141.35-np.interp(d,where,upper))/.74)**2)*outer
    wet = np.exp(-((z-140.52-np.interp(d,where,lower))/.57)**2)*outer
    t = z-(76.2 if style==1 else 68.9)
    lip = np.exp(-(d/21.)**6-(t/5.6)**2) if look in ("North","Companion") else 0.
    for i,path in enumerate(paths):
        with Image.open(path) as src:
            if src.size!=(2048,1024):
                raise ValueError("R44 needs the R40 skin chart")
            im = src.convert("RGB")
        tile = im.crop(roi)
        a = np.asarray(tile,dtype="f")
        mean = np.asarray(tile.filter(ImageFilter.GaussianBlur(1.6)),dtype="f")
        if i==0:
            fine = a-mean
            out = a-.19*fine
            out -= lash[...,None]*[45.,39.,35.]
            out += wet[...,None]*[9.,-4.,-4.]
            if look in ("North","Companion"):
                # Replace the old wider stripe with a soft vermilion roll.
                # The actual junction is shaded by its recessed geometry.
                crease = np.exp(-((t-(.2 if style==1 else -.5))/.83)**2)
                tone = ([187.,109.,97.] if style==1 else [163.,96.,83.])
                tint = tone+.61*fine-crease[...,None]*[31.,24.,18.]
                out += (tint-out)*(.73*lip[...,None])
        elif i==1:
            # The inherited high-frequency bump was visible as a diagonal
            # grain under direct light. Soften short wavelengths only.
            q = mean-128.+.24*(a-mean)
            q[:,:,:2] *= .72
            out = 128.+127.*q/np.maximum(np.linalg.norm(q,axis=2,keepdims=True),.01)
        else:
            out = mean+.43*(a-mean)-(21.*wet+13.*lip)[...,None]
        tile = np.uint8(np.clip(a+(out-a)*blend+.5,0.,255.))
        im.paste(Image.fromarray(tile),roi)
        yield im


def _bind(scene,actors,root,paths,mats,uid,look,style,slot):
    overrides = actors[uid+"_head"]["material_overrides"]
    origin = overrides[slot]
    if origin!="r40_"+look.lower()+"_skin":
        raise ValueError("R40 skin required for "+look)
    key = "r44_"+look.lower()+"_skin"
    mat = dict(mats[origin])
    fields = ("texture_id","normal_texture_id","roughness_texture_id")
    images = _maps([paths[mat[f]] for f in fields],style,look)
    for field,suffix,im in zip(fields,("base","n","r"),images):
        tid = key+"_"+suffix
        path = f"textures/{tid}.png"
        im.save(root/path,compress_level=2)
        scene["textures"].append(dict(id=tid,path=path,source="generated",srgb=suffix=="base"))
        mat[field] = tid
    mats[key] = mat
    overrides[slot] = key


def finish_expression(scene,folder):
    if scene.get("r44_expression"):
        return
    root = Path(folder)
    actors = {p["id"]:p for p in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    paths = {m["id"]:root/m["path"] for m in scene["textures"]}
    changed = []
    for w in scene["r08_walkers"]:
        uid = w["id"]
        if uid not in CAST:
            continue
        look,style = CAST[uid],w["style"]
        actor = actors[uid+"_head"]
        if actor["mesh_id"]!="R29_"+look+"_head" or not w.get("r36_gaze"):
            raise ValueError("R44 requires the independent R36 eyes on "+uid)
        src = specs[actor["mesh_id"]]
        slot = "r14_face_"+str(style)
        mid = "R44_"+look+"_head"
        mb = MeshBuilder(mid)
        _retain(mb,(root/src["obj_path"]).read_text("utf8"),Counter())
        _shape(mb,slot,style,look)
        rel = f"meshes/{mid}.obj"
        mb.export_obj(root/rel)
        scene["custom_meshes"].append(dict(src,id=mid,obj_path=rel))
        actor["mesh_id"] = mid
        for group in ("r44_meshes","r09_import_normals"):
            scene.setdefault(group,[]).append(mid)
        _bind(scene,actors,root,paths,mats,uid,look,style,slot)
        changed.append(uid)
        if look=="North":
            target = actor
    if set(changed)!=set(CAST):
        raise ValueError("Missing one of the four R40 expressions")
    seed = next(c for c in scene["cameras"] if c["id"]=="HeadStudy")
    e,n,h = target["position_en_m"]
    direction = target["bearing_deg"]-61.
    r = radians(direction)
    b = radians(target["bearing_deg"])
    # Aim just forward of the head pivot at eye/cheek level.
    e += .064*sin(b)+1.86*sin(r)
    n += .064*cos(b)+1.86*cos(r)
    scene["cameras"].append(dict(seed,id="ProfileFace",focus_id=target["id"],
        position_en_m=[e,n,0.],height_above_surface_m=h+.148,
        bearing_deg=(direction+180.)%360.,pitch_deg=-.9,hfov_deg=23.5,
        description="Resting jaw, spectacles and canthus in the opening pose"))
    scene["r44_expression"] = changed
