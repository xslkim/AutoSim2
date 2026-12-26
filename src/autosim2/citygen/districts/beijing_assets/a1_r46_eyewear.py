"""R46 head-local optics for the four R44 walkers.

The R36 pupil centres and the R29 moving lid axes remain authoritative.
Replace each of the original eye surfaces once; do not add a covering lens
or a second sphere. Otherwise geometry coordinates here are millimetres.
"""
from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST
from .a1_r29_portrait import _compact, _patch, _scalp_depth, CENTRES, EYE_X, EYE_Z

_FRAME = "r14_acetate"
_PIN = "metal_silver_clad"


def _cornea(mid,slot,side):
    # Sample the forward cap more densely for the curved specular lobe.
    # The R29 upper lid has a 15.55 mm radius over the pole. Restrict the
    # apex to 15.32 mm. The broadest possible rotation still fits.
    mb = MeshBuilder(mid)
    forward = np.linspace(-.75,.75,37)
    az = np.r_[np.linspace(-np.pi,-.75,15)[:-1],forward,
               np.linspace(.75,np.pi,15)[1:-1]]
    alt = np.r_[np.linspace(-1.55,-.75,8)[:-1],forward,
                np.linspace(.75,1.55,8)[1:]]
    u,v = np.meshgrid(az,alt)
    x = np.cos(v)*np.cos(u)
    y = 15.*np.cos(v)*np.sin(u)
    z = 15.*np.sin(v)
    r = np.hypot(y,z)
    cap = _ramp(x,.52,.86)*np.exp(-(r/5.61)**2)
    x = 15.075*x+.245*cap
    points = np.stack((x,y,z),axis=2).reshape(-1,3)
    grid = np.arange(len(points)).reshape(x.shape)
    right = np.roll(grid,-1,axis=1)
    quads = np.stack((grid[:-1],right[:-1],right[1:],grid[1:]),axis=2).reshape(-1,4)
    atlas = np.stack((.5-.25*side+side*y/68.,.5+z/34.),axis=2).reshape(-1,2)
    _patch(mb,slot,points*.001,quads,atlas[quads])
    # Optical normals approximate a steeper corneal radius without
    # allowing the rigid bulge to emerge above the moving eyelid.
    normal = points.copy()
    normal[:,1:] *= 1.+.49*cap.reshape(-1,1)
    mb._normals[:] = map(tuple,_unit(normal).tolist())
    return mb


def _optics(scene,root,look,style):
    key = "r46_"+look.lower()+"_cornea"
    if key in scene["materials"]:
        raise ValueError("R46 corneal material already present")
    # The inherited R40 micro-normal map is kept for the sclera. UE drives
    # the tear film response from light and view direction. No painted dots.
    material = dict(scene["materials"]["r40_"+look.lower()+"_cornea"],
                    specular=.47,roughness=.175)
    axis = (np.arange(512,dtype="f")-255.5)*(34./512.)
    u,z = np.meshgrid(axis,-axis)
    r = np.hypot(u,z)
    a = np.arctan2(z,u)
    seed = list(CAST.values()).index(look)
    rng = np.random.default_rng(4612+seed)
    diffuse,roughness = [],[]
    for side in (1,-1):
        grain = rng.standard_normal(r.shape,dtype="f")
        weave = np.sin(a*18.+1.46*np.cos(a*9.)+.78*r)
        flow = a+.013*np.sin(13.*a-.43*r)+.009*np.sin(8.*a+.53*r)
        rays = np.sin(97.*flow+r*.42)+.62*np.sin(51.*flow-r*1.7)
        border = r+.054*weave+.019*grain
        pupil = _ramp(border,2.41-.07*seed,1.83-.07*seed)
        collarette = np.exp(-((r-3.28-.15*weave)/.33)**2)
        light = _ramp(z,3.5,-3.)*(1.-pupil)
        pigment = np.array(((98.,68.,48.),(102.,70.,49.),(92.,67.,48.))[style])
        pigment = pigment+(6.*rays+8.*weave+8.*collarette+1.6*grain)[...,None]
        pigment += light[...,None]*[19.,15.,10.]
        pigment += (np.array([52.,43.,40.])-pigment)*_ramp(border,4.04,5.63)[...,None]
        pigment += (np.array([25.,21.,20.])-pigment)*pupil[...,None]
        # Iris width is anatomical. The limbal transition and the warmer
        # corners remain legible after texture filtering in a walking shot.
        edge = _ramp(r,5.,12.)
        duct = _ramp(-u,6.3,11.7)
        vessel = np.zeros_like(u)
        for i in range(12):
            vein = z-rng.uniform(-6.,6.)-.14*np.sin(u*2.3+i)-.38*np.sin(u*.71+i)
            vessel += np.exp(-(vein/.096)**2)*edge
        white = np.array([186.,176.,166.])+(grain-26.*edge)[...,None]
        white -= duct[...,None]*[1.,27.,22.]+vessel[...,None]*[1.,9.,8.]
        iris = _ramp(border,6.08,5.25)
        rgb = white+(pigment-white)*iris[...,None]
        micro = 44.+18.*edge+grain*1.3+2.1*vessel
        diffuse.append(rgb)
        roughness.append(np.repeat(micro[...,None],3,axis=2))
    for field,tag,maps in (("texture_id","base",diffuse),("roughness_texture_id","r",roughness)):
        name = key+"_"+tag
        path = f"textures/{name}.png"
        Image.fromarray(np.uint8(np.clip(np.hstack(maps)+.5,0.,255.))).save(root/path,compress_level=2)
        scene["textures"].append(dict(id=name,path=path,source="generated",srgb=tag=="base"))
        material[field] = name
    scene["materials"][key] = material
    return key


def _tube(m,key,path,sizes,axis=(1.,0.,0.),loop=False):
    """Rounded acetate sweep with soft, continuous bevel normals."""
    p = np.asarray(path,float)
    n = len(p)
    sides = 10
    if loop:
        tangent = _unit(np.roll(p,-1,0)-np.roll(p,1,0))
    else:
        tangent = _unit(np.gradient(p,axis=0))
    u = np.broadcast_to(axis,p.shape)
    u = _unit(u-tangent*np.sum(u*tangent,axis=1,keepdims=True))
    v = np.cross(tangent,u)
    sx,sy = np.broadcast_to(sizes,(n,2)).T
    t = tau*np.arange(sides)/sides
    q = p[:,None,:]+(sx[:,None]*np.cos(t))[:,:,None]*u[:,None,:]
    q += (sy[:,None]*np.sin(t))[:,:,None]*v[:,None,:]
    normal = (np.cos(t)/sx[:,None])[:,:,None]*u[:,None,:]
    normal += (np.sin(t)/sy[:,None])[:,:,None]*v[:,None,:]
    a,b,c = len(m._verts)+1,len(m._uvs)+1,len(m._normals)+1
    m._verts.extend(map(tuple,(q.reshape(-1,3)*.001).tolist()))
    m._uvs.extend((i/n,j/sides) for i in range(n+1) for j in range(sides+1))
    m._normals.extend(map(tuple,_unit(normal.reshape(-1,3)).tolist()))
    def ix(i,j):
        k = i%n*sides+j%sides
        return a+k,b+i*(sides+1)+j,c+k
    for i in range(n if loop else n-1):
        for j in range(sides):
            l,r,w,y = ix(i,j),ix(i,j+1),ix(i+1,j+1),ix(i+1,j)
            m._faces_by_mat[key].extend(((l,r,w),(l,w,y)))
    if not loop:
        for i in (0,-1):
            for j in range(sides):
                m.add_triangle(*(tuple(x*.001) for x in (p[i],q[i,j-1],q[i,j])),
                               key,flip=i==0,uv_scale_m=.04)


def _frames(m,look):
    if len(m._faces_by_mat[_FRAME])!=1072 or len(m._faces_by_mat[_PIN])!=48:
        raise ValueError("R27 eyewear layout changed for "+look)
    m._faces_by_mat[_FRAME].clear()
    m._faces_by_mat[_PIN].clear()
    t = tau*np.arange(72)/72.
    a,b = np.cos(t),np.sin(t)
    arch = 13.36 if look=="North" else 12.8
    for side in (-1.,1.):
        def curve(slot,points,sizes,axis=(0.,1.,0.)):
            _tube(m,slot,np.asarray(points)*[1.,side,1.],sizes,axis)
        x = 116.6-8.3*a
        y = side*(32.+26.*a)
        z = 142.2+arch*b+.58*np.cos(t*2.)
        size = np.stack((1.23+.12*b,1.04+.27*b),axis=1)
        _tube(m,_FRAME,np.stack((x,y,z),axis=1),size,loop=True)
        # Hinge block, pin and the long temple. Sweep up and over the
        # auricle before curling inward behind the ear, clear of the helix.
        curve(_FRAME,[(109.,57.4,142.7),(107.4,58.2,142.8),(104.,58.9,142.9),
                      (101.,59.7,143.2)],[(1.,1.5),(1.61,2.22),(1.56,2.21),(1.,1.41)])
        curve(_PIN,[(104.9,58.87,140.58),(104.9,58.87,145.24)],(.80,.80))
        curve(_FRAME,[(102.,59.4,143.2),(93.,61.9,143.9),(81.,64.,144.7),
                      (68.,66.9,145.5),(56.,69.8,146.6),(43.,72.1,147.9),
                      (32.,73.8,149.4),(24.,74.8,150.6),(15.,75.,150.9),
                      (8.,74.68,150.2),(3.,74.,148.7),(-2.,73.,145.8),
                      (-7.,71.78,141.3),(-12.,69.85,134.4),(-17.,67.8,128.7),
                      (-20.,66.3,126.9),(-21.,65.9,126.2)],
                      [(1.08,1.66),(1.,1.52),(.94,1.41),(.92,1.29),(.97,1.32),
                       (1.01,1.4),(1.,1.51),(1.2,1.63),(1.35,1.73),(1.47,1.82),
                       (1.49,1.92),(1.55,2.1),(1.55,2.2),(1.66,2.43),(1.65,2.31),
                       (1.47,1.86),(.78,.94)])
        # The nose pads meet the R44 nasal bridge below the rim. Two
        # little returns connect to the rim rather than ending in mid-air.
        curve(_FRAME,[(124.6,6.17,141.6),(121.,6.54,141.5),(117.,7.1,140.8),
                      (113.4,8.1,139.4),(110.3,8.57,138.8)],(1.05,1.06))
        curve(_FRAME,[(110.7,6.72,143.),(110.32,7.1,142.),(109.92,8.2,139.4),
                      (109.59,9.4,136.8),(109.37,10.27,134.6),(109.44,10.5,134.1)],
                      [(.61,.72),(1.12,1.68),(1.48,2.1),(1.52,2.11),(1.14,1.47),(.56,.84)],
                      (1.,0.,0.))
    _tube(m,_FRAME,[(124.77,-6.,142.9),(125.17,-5.,143.85),(125.6,-3.,144.92),
                    (125.8,0.,145.34),(125.6,3.,144.92),(125.17,5.,143.85),
                    (124.77,6.,142.9)],(1.22,1.08))

def _fit_beanie(m,slot,look):
    """Seat only the inside of the rolled hem against the actual scalp."""
    fabric = "r18_rust" if look=="North" else "r18_oat"
    v = np.asarray(m._verts)
    faces = np.asarray(m._faces_by_mat[fabric])[:,:,0]-1
    if len(faces)!=5920:
        raise ValueError("R27 beanie changed on "+look)
    idx = faces[:320:2,0]
    inner = v[idx]
    radius = np.linalg.norm(inner[:,:2]-[.014,0.],axis=1)
    ray = _unit(inner[:,:2]-[.014,0.])
    ff = np.asarray(m._faces_by_mat[slot])[:,:,0]-1
    quads = np.column_stack((ff[::2],ff[1::2,2]))
    skin = _scalp_depth(v[quads],ray,inner[:,2])
    if np.min(skin)<.04:
        raise ValueError("Missed the R44 scalp on "+look)
    seam = np.minimum(radius,skin-.0017)
    fitted = inner.copy()
    fitted[:,:2] = [.014,0.]+ray*seam[:,None]
    # The turn-up is split at the UV seam. Keep both copies coincident.
    edits = {tuple(p):tuple(q) for p,q in zip(inner,fitted)}
    m._verts[:] = [edits.get(p,p) for p in m._verts]
    if look=="North":
        # Close the original 2 mm offset between the tab and the rib knit
        # on all four perimeter edges, retaining the two stitch lines.
        trim = "r12_suede"
        patch = np.asarray(m._faces_by_mat[trim])[:,:,0]-1
        border = Counter()
        for tri in patch:
            for i in range(3):
                a,b = (tuple(v[j]) for j in (tri[i-1],tri[i]))
                border[(a,b)] += 1
        for (a,b),count in border.items():
            if border[(b,a)]:
                continue
            def sink(point):
                p = np.array(point)
                t = (p[:2]-[.013,0.])/[.118,.09]
                p[:2] -= .00275*t/np.linalg.norm(t)
                return tuple(p)
            m.add_quad(b,a,sink(a),sink(b),trim,uv_scale_m=.045)


def _margins(m,slot,style):
    """A curved lower rim and a softer inner corner, at constant eye radius."""
    f = np.asarray(m._faces_by_mat[slot])-1
    vi,_,ni = f.transpose(2,0,1)
    quads = np.column_stack((vi[::2],vi[1::2,2]))
    ids = np.unique(vi)
    v = np.asarray(m._verts)
    x,y,z = v[ids].T
    b = (abs(y)-CENTRES[style])*1000.
    a = (x-EYE_X)*1000.
    h = (z-EYE_Z)*1000.
    # Keep changes away from the tear duct and the outer canthus.
    gate = _ramp(a,5.,11.)*_ramp(abs(b),11.,7.)*_ramp(abs(h),8.,5.)
    upper = np.exp(-((h-3.75)/2.21)**2)
    lower = np.exp(-((h+3.49)/2.39)**2)
    roll = .017*upper*np.exp(-((b-.7)/6.)**2)
    roll += lower*(.015-.043*np.exp(-((b-1.)/5.8)**2))
    tilt = gate*roll
    v[ids,0] = EYE_X+.001*(a*np.cos(tilt)-h*np.sin(tilt))
    v[ids,2] = EYE_Z+.001*(a*np.sin(tilt)+h*np.cos(tilt))
    moved = np.zeros(len(v),dtype=bool)
    moved[ids] = abs(tilt)>.00001
    affected = np.unique(quads[moved[quads].any(axis=1)])
    normal = np.asarray(m._normals)
    n = np.zeros_like(v)
    a,b,c,d = v[quads].transpose(1,0,2)
    tri = np.cross(c-a,d-b)
    for i in range(4):
        np.add.at(n,quads[:,i],tri)
    mapping = np.zeros(len(v),dtype=int)
    mapping[vi] = ni
    normal[mapping[affected]] = _unit(n[affected])
    m._normals[:] = map(tuple,normal.tolist())
    m._verts[:] = map(tuple,v.tolist())




def _lash(root,scene,mesh,actor,look,style):
    """Give the moving R29 lid its own eyelash margin and closing crease.

    The old chart spanned only 18 texels over the entire 63 degree sweep.
    Rechart it along the existing ten segments. The vertex positions, blink
    timings and the surfaces underneath the leading edge never change.
    """
    uv = np.asarray(mesh._uvs)
    t = (uv[:,1]*.272-.157)/.0048
    if len(np.unique(uv[:,1]))!=11 or np.max(abs(t*10.-np.rint(t*10.)))>.01:
        raise ValueError("Unrecognised moving eyelid "+look)
    u = .5+(uv[:,0]-.5)*2.
    mesh._uvs[:] = map(tuple,np.column_stack((u,.07+.86*t)).tolist())
    y = (np.arange(512,dtype="f")[None,:]+.5-256.)*96./512.
    v = (1.-(np.arange(256,dtype="f")[:,None]+.5)/256.-.07)/.86
    d = abs(y)-CENTRES[style]*1000.
    f = np.clip(d/11.5,-1.,1.)
    # Fit the relaxed margin near the lower lid in full closure, turning up
    # at each outer canthus. It travels with the authentic R29 blink arc.
    path = .209+.032*f+.078*f**2+.007*np.sin(1.35*d)
    height = (v-path)*16.4
    seed = list(CAST.values()).index(look)
    rng = np.random.default_rng(46174+seed)
    pores = rng.standard_normal(height.shape,dtype="f")
    edge = np.exp(-((height-.017*pores)/.44)**2)
    feather = (.48+.42*np.cos(8.24*d+height*(2.5+f)))**2
    lashes = feather*np.exp(-((height+.43)/.82)**2)
    fold = np.exp(-((height-4.3-.35*f)/.59)**2)
    warm = np.exp(-(height/2.25)**2)
    brow = np.array(((175.,126.,101.),(198.,146.,121.),(162.,111.,87.))[style])
    color = brow+(pores*2.6-9.*f**2-6.*fold)[...,None]
    color -= warm[...,None]*[4.,9.,8.]
    strength = np.clip(.78*edge+.36*lashes,0.,.91)
    color += (np.array([52.,34.,28.])-color)*strength[...,None]
    key = "r46_"+look.lower()+"_lash"
    rel = "textures/"+key+".png"
    Image.fromarray(np.uint8(np.clip(color+.5,0.,255.))).save(root/rel)
    scene["textures"].append(dict(id=key,path=rel,srgb=True,source="generated"))
    slot = "r14_face_"+str(style)
    material = scene["materials"][actor["material_overrides"][slot]]
    scene["materials"][key] = dict(material,texture_id=key,normal_texture_id=None,
                                    roughness_texture_id=None,roughness=.52,specular=.33)
    actor["material_overrides"][slot] = key


def finish_eyewear(scene,folder):
    """Rebind the existing head and two ocular surfaces on each principal."""
    if scene.get("r46_eyewear"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    actors = {a["id"]:a for a in scene["props"]}
    changed = []

    def register(mesh,actor,source):
        rel = f"meshes/{mesh.name}.obj"
        if source["materials"]!=mesh.materials_used:
            raise ValueError("R46 slot order changed on "+mesh.name)
        mesh.export_obj(root/rel)
        scene["custom_meshes"].append(dict(source,id=mesh.name,obj_path=rel))
        for group in ("r09_import_normals","r46_meshes"):
            scene.setdefault(group,[]).append(mesh.name)
        changed.append(mesh.name)
        actor["mesh_id"] = mesh.name

    for w in scene["r08_walkers"]:
        uid = w["id"]
        if uid not in CAST:
            continue
        look,style = CAST[uid],w["style"]
        actor = actors[uid+"_head"]
        source = specs[actor["mesh_id"]]
        if source["id"]!="R44_"+look+"_head" or not w.get("r36_gaze"):
            raise ValueError("R46 requires the R44 principals and R36 eyes")
        mesh = MeshBuilder("R46_"+look+"_head")
        _retain(mesh,(root/source["obj_path"]).read_text("utf8"),Counter())
        skin = "r14_face_"+str(style)
        _margins(mesh,skin,style)
        if look in ("North","Companion"):
            _fit_beanie(mesh,skin,look)
        if look in ("North","Commuter"):
            _frames(mesh,look)
        _compact(mesh)
        register(mesh,actor,source)
        lid = actors[uid+"_lids"]
        src = specs[lid["mesh_id"]]
        moving = MeshBuilder("R46_"+look+"_Lids")
        _retain(moving,(root/src["obj_path"]).read_text("utf8"),Counter())
        _lash(root,scene,moving,lid,look,style)
        register(moving,lid,src)
        key = _optics(scene,root,look,style)
        slot = "r29_eyes_"+str(style)
        for part,side in (("_eye_l",1),("_eye_r",-1)):
            eye = actors[uid+part]
            src = specs[eye["mesh_id"]]
            if src["id"]!="R36_"+look+part:
                raise ValueError("Unexpected R36 eye "+src["id"])
            register(_cornea("R46_"+look+part,slot,side),eye,src)
            eye["material_overrides"][slot] = key
        if look=="North":
            north = actor
    if len(changed)!=16:
        raise ValueError("Expected four heads, four paired lids and eight eyes")
    ref = next(c for c in scene["cameras"] if c["id"]=="HeadStudy")
    if any(c["id"]=="EyeLine" for c in scene["cameras"]):
        raise ValueError("EyeLine camera already in use")
    e,n,h = north["position_en_m"]
    b = radians(north["bearing_deg"])
    view = north["bearing_deg"]-5.
    a = radians(view)
    e += .097*sin(b)+1.52*sin(a)
    n += .097*cos(b)+1.52*cos(a)
    scene["cameras"].append(dict(ref,id="EyeLine",focus_id=north["id"],
        position_en_m=[e,n,0.],height_above_surface_m=h+.148,
        bearing_deg=(view+180.)%360.,pitch_deg=-1.26,hfov_deg=20.8,
        description="North rest gaze and spectacle bridge from five degrees off centre"))
    scene["r46_eyewear"] = changed
