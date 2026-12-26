"""R47. Alar cartilage, philtrum, chin and orbital relief in the original face.

Distances are millimetres in the R46 head frame (forward, lateral, height).
The unmasked performers have dense quads under the nose. Use their depth,
rather than their heavily compressed v coordinates, for the nasal vestibule.
The two masks, the oral cavity, lids, optical axes and all accessories stay put.
"""
from collections import Counter
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST

# Height of the underside, lateral centre of the naris, tip projection,
# depth of the labiomental fold and strength of the brow on the four heads.
_FACE = {
    "North": (96.7, 8.74, 1.44, 1.27, 1.04),
    "Companion": (101.4, 8.23, .72, .91, .63),
    "Steps": (None, None, None, None, .72),
    "Commuter": (None, None, None, None, .93),
}


def _profile(x,y,z,look):
    base,centre,tip,fold,_ = _FACE[look]
    female = look=="Companion"
    d = abs(y)
    side = np.tanh(y/4.)
    t = z-base
    seam = 77.8 if female else 68.6
    h = z-seam

    def oval(a,b,w,r):
        return np.exp(-((d-a)/w)**2-((t-b)/r)**2)

    # At the nasal sill many rows share the same height. Excavate along
    # +Z under the alar dome, with a rounded rim and a low central septum.
    k = d-centre-.16*side
    u = x-(116.3 if female else 117.1)+.37*k
    radius = (k/(3.76 if female else 4.18))**2+(u/3.56)**2
    underside = _ramp(t,-6.,-1.4)*_ramp(t,8.5,2.)
    recess = np.exp(-radius**1.56)*underside
    rim = np.exp(-((radius-1.63)/.85)**2)*underside
    wing = oval(centre+4.96,.58,3.48,4.9)
    cleft = oval(centre+.81+.24*t,5.3,1.93,4.65)
    sidewall = oval(centre+8.7-.065*(t-3.)**2,3.,2.1,5.5)
    columella = oval(.0,-.96,3.6,4.86)
    dome = oval(2.85,6.25,5.2,6.9)
    bridge = oval(.0,16.,6.65,9.6)
    nasal = _ramp(x,95.,108.)*_ramp(z,126.,118.)
    dx = tip*dome+.65*bridge+.81*wing-.57*cleft-.62*sidewall
    dy = .55*wing-.28*cleft+.22*sidewall
    dz = (3.25 if female else 3.56)*recess-.41*rim-.68*columella-.65*wing
    dx,dy,dz = dx*nasal,dy*nasal,dz*nasal

    # A shallow central furrow between two diverging ridges that run
    # from the septum to the vermilion. Do not widen the R44 lip seam.
    a = _ramp(h,3.,8.)*_ramp(t,1.,-4.)
    column = np.exp(-((d-3.1+.090*(t+8.))/2.17)**2)
    channel = np.exp(-(d/2.46)**2)
    dx += a*(.55*column-.82*channel)*np.exp(-((h-14.)/8.)**2)
    # Muscle around the nose joins the cheek along a shallow curved fold.
    arc = d-centre-10.+.56*t+.009*t*t
    smile = np.exp(-((t+13.)/15.)**2)*(1.+.13*side)
    dx += smile*(.9*np.exp(-((arc-6.7)/6.5)**2)-.65*np.exp(-(arc/2.67)**2))

    # Keep the bottom lip full, then tuck into the chin. The lower jaw
    # has two broad mental bosses, with a hint of central flattening.
    fold_z = -14.45-.009*d*d+.32*side
    groove = np.exp(-((h-fold_z)/3.45)**2-(d/13.8)**4)
    cushion = np.exp(-((h+6.6)/3.8)**2-(d/13.6)**4)
    chin = np.exp(-((h+26.)/9.2)**2-(d/17.6)**4)
    notch = np.exp(-((h+27.8)/5.)**2-(d/3.9)**2)
    jaw = np.exp(-((h+22.)/18.)**2-((d-29.)/15.)**2)
    lower = _ramp(h,-2.8,-6.)
    dx += lower*(.64*cushion-fold*groove+1.57*chin-.51*notch-.81*jaw)
    dy += lower*((.47 if female else 1.44)*chin+.58*jaw)
    dz -= lower*(.75*chin+.42*cushion)
    front = _ramp(x,63.,92.)*_ramp(d,58.,42.)*_ramp(z,24.,37.)*_ramp(z,126.,118.)
    return np.column_stack((dx,dy*side,dz))*front[:,None]


def _orbit(x,y,z,look):
    """Vary the superciliary arches and temples above the fixed sockets."""
    strength = _FACE[look][-1]
    d = abs(y)
    side = np.tanh(y/7.)
    h = z-161.-.16*(d-20.)+.011*(d-30.)**2-1.35*side
    arch = np.exp(-(h/5.8)**2-((d-25.)/20.)**2)
    pad = np.exp(-((h+5.)/3.26)**2-((d-30.)/15.6)**2)
    temple = np.exp(-((z-155.)/12.1)**2-((d-52.)/9.2)**2)
    front = _ramp(x,43.,87.)*_ramp(z,152.,157.)*_ramp(z,177.,169.)*_ramp(d,64.,54.)
    dx = (1.-.16*side)*arch-.55*pad-.73*temple
    return strength*front[:,None]*np.column_stack((dx,.27*side*arch,.38*side*arch))


def _underside(mb,v,t,p,look):
    """Rotate the underside chart towards the forward axis.

    A frontal chart stacks the sill and the recess onto the same texels,
    leaving the pigment on the upper lip on the shorter nose. Relax the
    transition back into the surrounding R44 chart over the side wall.
    """
    atlas = np.asarray(mb._uvs)
    ids,first = np.unique(t.ravel(),return_index=True)
    x,y,z = p[v.ravel()[first]].T
    base = _FACE[look][0]
    mid = 116.3 if look=="Companion" else 117.1
    h = z-base
    blend = _ramp(h,-10.,-2.6)*_ramp(h,11.,2.)*_ramp(abs(y),16.,11.5)*_ramp(x,107.,111.)
    u = (atlas[ids,0]-.5)*384.
    w = (atlas[ids,1]-.5)*272.+129.
    atlas[ids,0] += (y-u)*blend/384.
    atlas[ids,1] += (.70*(x-mid)-.71*(w-base))*blend/272.
    mb._uvs[:] = map(tuple,atlas.tolist())


def _shape(mb,slot,look):
    refs = np.asarray(mb._faces_by_mat[slot])-1
    v,t,n = refs.transpose(2,0,1)
    if not np.array_equal(v[::2,[0,2]],v[1::2,:2]):
        raise ValueError("R47 requires R46 quads for "+look)
    q = np.column_stack((v[::2],v[1::2,2]))
    p = np.asarray(mb._verts)*1000.
    ids = np.unique(v)
    x,y,z = p[ids].T
    delta = _orbit(x,y,z,look)
    if look in ("North","Companion"):
        delta += _profile(x,y,z,look)
        lining = (np.asarray(mb._uvs)[t,1].min(axis=1)>.96)&(p[v,2].max(axis=1)<95.)
        if lining.sum()!=24:
            raise ValueError("Expected the R35 oral lining")
        delta[np.isin(ids,v[lining])] = 0.
        _underside(mb,v,t,p,look)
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


def _maps(paths,look):
    """Aligned pore colour, tangent slopes and roughness on the R44 chart."""
    box = (672,300,1376,883)
    width,height = box[2]-box[0],box[3]-box[1]
    y = (np.arange(width,dtype="f")[None,:]+.5-width*.5)*(192./1023.)
    z = 265.-(np.arange(height,dtype="f")[:,None]+box[1])*(272./1023.)
    d = abs(y)
    def oval(a,b,w,h):
        return np.exp(-((d-a)/w)**2-((z-b)/h)**2)
    base,centre,_,_,_ = _FACE[look]
    guard = _ramp(d,61.,49.)*_ramp(abs(z-141.),8.4,12.)
    guard *= _ramp(z,36.,48.)*_ramp(z,180.,172.)
    if base is None:
        guard *= _ramp(z,125.,131.)
    rng = np.random.default_rng(47037+list(_FACE).index(look))

    def noise(w,h):
        im = Image.fromarray(rng.standard_normal((h,w),dtype=np.float32))
        return np.asarray(im.resize((width,height),Image.Resampling.BICUBIC))

    # Separate broad capillary variation from visible pores on the oily
    # T-zone. Slopes derive from the same pits that hold the darker pigment.
    perfusion = noise(21,23)+.6*noise(57,47)
    pores = _ramp(noise(423,432),.62,2.08)
    brow = oval(22.,166.,25.,12.)
    cheek = oval(36.,109.,25.,16.)
    bag = oval(27.,128.+.19*(d-27.),13.,4.9)
    oily = .39*brow
    warm = .67*cheek
    pit = pores*(.35+.47*cheek+.51*brow)
    relief = -.064*pit
    stain = 2.*bag
    if base is not None:
        female = look=="Companion"
        seam = 76.2 if female else 68.9
        lips = oval(5.,seam,14.6,6.3)
        nose = oval(4.3,base+7.,12.9,10.4)
        chin = oval(6.,seam-26.,14.3,10.)
        oily += .86*nose+.39*chin+.57*lips
        warm += .92*nose+.65*lips+.44*chin
        pit += pores*(.68*nose+.47*chin)
        relief -= .061*pores*(.68*nose+.47*chin)
        # The new oblique chart expands about 6 mm of the underside
        # over 14 texels. Follow the same offset and tilt as the recess.
        k = d-centre-.16*np.tanh(y/4.)
        u = z-base+.26*k-(.26 if female else 0.)
        core = np.exp(-((k/3.84)**2+(u/2.93)**2)**1.55)
        # The inherited spot is centred at z=95 on BOTH charts, around
        # six millimetres below the actual sill on Companion.
        clean = oval(10.4,95.,6.52,4.43)
        furrow = oval(.0,seam+14.5,2.21,5.41)
        line = oval(0.,seam-14.3-.009*d*d,12.,2.48)
        stain += 4.6*furrow+5.*line
        relief -= .067*line+.058*furrow
    slope_y,slope_x = np.gradient(relief)
    for i,path in enumerate(paths):
        with Image.open(path) as src:
            if src.size!=(2048,1024):
                raise ValueError("R47 needs the R44 face chart")
            im = src.convert("RGB")
        a = np.asarray(im.crop(box),dtype="f")
        if i==0:
            out = a-(stain+9.*pit)[...,None]
            if base is not None:
                # Restore the existing skin tone from above the wing and
                # tint only the part of the surface turning into mucosa.
                pigment = np.roll(a,49,axis=0)
                weight = _ramp(clean,.08,.60)
                out += .965*weight[...,None]*(pigment-a)
                out += .86*core[...,None]*([66.,31.,27.]-out)
            out += (warm+.36*perfusion)[...,None]*[6.,-1.8,-2.9]
            out -= bag[...,None]*[4.,5.,1.]
        elif i==1:
            n = a-128.
            n[:,:,0] -= 177.*slope_x
            n[:,:,1] -= 131.*slope_y
            out = 128.+127.*n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),.1)
        else:
            out = a+(15.*pit-20.*oily+3.*perfusion)[...,None]
        tile = np.uint8(np.clip(a+guard[...,None]*(out-a)+.5,0.,255.))
        im.paste(Image.fromarray(tile),box)
        yield im


def _bind(scene,root,paths,actor,slot,look):
    overrides = actor["material_overrides"]
    old = overrides[slot]
    if old!="r44_"+look.lower()+"_skin":
        raise ValueError("Expected R44 skin on "+look)
    key = "r47_"+look.lower()+"_skin"
    mat = dict(scene["materials"][old])
    fields = ("texture_id","normal_texture_id","roughness_texture_id")
    images = _maps([paths[mat[f]] for f in fields],look)
    for field,suffix,im in zip(fields,("base","n","r"),images):
        tid = key+"_"+suffix
        rel = f"textures/{tid}.png"
        im.save(root/rel,compress_level=2)
        scene["textures"].append(dict(id=tid,path=rel,source="generated",srgb=suffix=="base"))
        mat[field] = tid
    scene["materials"][key] = mat
    overrides[slot] = key


def finish_features(scene,folder):
    """Rebind four heads, preserving all children, pivots and motion data."""
    if scene.get("r47_features"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    actors = {a["id"]:a for a in scene["props"]}
    paths = {v["id"]:root/v["path"] for v in scene["textures"]}
    changed = []
    for w in scene["r08_walkers"]:
        uid = w["id"]
        if uid not in CAST:
            continue
        look = CAST[uid]
        actor = actors[uid+"_head"]
        source = specs[actor["mesh_id"]]
        if source["id"]!="R46_"+look+"_head":
            raise ValueError("R47 requires R46 head on "+look)
        mesh = MeshBuilder("R47_"+look+"_head")
        _retain(mesh,(root/source["obj_path"]).read_text("utf8"),Counter())
        slot = "r14_face_"+str(w["style"])
        _shape(mesh,slot,look)
        if source["materials"]!=mesh.materials_used:
            raise ValueError("R47 changed slots on "+look)
        _bind(scene,root,paths,actor,slot,look)
        rel = f"meshes/{mesh.name}.obj"
        mesh.export_obj(root/rel)
        scene["custom_meshes"].append(dict(source,id=mesh.name,obj_path=rel))
        for group in ("r09_import_normals","r47_meshes"):
            scene.setdefault(group,[]).append(mesh.name)
        changed.append(mesh.name)
        actor["mesh_id"] = mesh.name
        if look=="North":
            north = actor
    if len(changed)!=4:
        raise ValueError("Expected all four principal walkers")
    ref = next(c for c in scene["cameras"] if c["id"]=="HeadStudy")
    if any(c["id"]=="NoseStudy" for c in scene["cameras"]):
        raise ValueError("NoseStudy camera already in use")
    e,n,h = north["position_en_m"]
    b = radians(north["bearing_deg"])
    view = north["bearing_deg"]-36.
    a = radians(view)
    e += .090*sin(b)+1.52*sin(a)
    n += .090*cos(b)+1.52*cos(a)
    scene["cameras"].append(dict(ref,id="NoseStudy",focus_id=north["id"],
        position_en_m=[e,n,0.],height_above_surface_m=h+.096,
        bearing_deg=(view+180.)%360.,pitch_deg=.40,hfov_deg=20.6,
        description="North at three quarters from below the alar rim"))
    scene["r47_features"] = changed
