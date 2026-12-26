"""R40. Local facial relief and tear-film material on the four R36 close walkers.

Only the static dermis changes shape. All measurements below are millimetres
in R35's central facial chart. Eye poses, pivot positions and blink charts
remain the original R36 actors. No external images are required.
"""
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_surfaces import _normal
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST
from .a1_r35_portraits import _image, _vestibule

_FIELDS = ("texture_id", "normal_texture_id", "roughness_texture_id")
_ROI = (slice(280, 880), slice(672, 1376))


def _folds(y, z, female):
    d = abs(y)
    # Alar rim, groove between the tip and wing, and the short nasolabial
    # fold that fans out below the outer edge of the wing.
    h = z-(104. if female else 100.)
    n = d-(11.9 if female else 13.2)
    wing = np.exp(-(n/3.45)**2-((h+.25)/3.69)**2)
    crease = np.exp(-((n+3.92-.17*h)/1.71)**2-((h-.8)/4.62)**2)
    edge = np.exp(-((n-4.12+.095*h*h)/1.49)**2-(h/4.88)**2)
    g = z-(99. if female else 96.)
    t = d-(16.8 if female else 18.1)+.53*g+.009*g*g
    line = np.exp(-(t/(1.95+.018*abs(g)))**2-((g+7.)/12.6)**2)
    cheek = np.exp(-((t-6.)/5.8)**2-((g+8.)/14.)**2)
    return wing, crease, edge, line, cheek


def _surface(mb, slot, look):
    """Deform the existing quad rings, excluding the sockets and neck.

    Some cached R35 heads predate the recessed lining. Recognise it by the
    reserved chart above the scalp so a rebuilt head never gets two linings.
    """
    female = look == "Companion"
    seam = 76.2 if female else 68.9
    faces = np.array(mb._faces_by_mat[slot])-1
    p = np.array(mb._verts)
    v, tex, norm = faces.transpose(2, 0, 1)
    if not np.array_equal(v[::2, [0, 2]], v[1::2, :2]):
        raise ValueError("Expected the R35 head quad order")
    quads = np.column_stack((v[::2], v[1::2, 2]))
    indices = np.unique(v)
    atlas = np.array(mb._uvs)[tex]
    lining = (atlas[:, :, 1].min(axis=1)>.96) & (p[v, 2].max(axis=1)<.095)
    count = int(lining.sum())
    if count not in (0, 24):
        raise ValueError("Unrecognised lip chart on "+look)
    x, y, z = p[indices].T*1000.
    d = abs(y)
    h = z-seam
    face = _ramp(x, 86., 103.)*_ramp(d, 53., 40.)*_ramp(z, 47., 55.)*_ramp(z, 126., 116.)
    if count:
        face[np.isin(indices, v[lining])] = 0.
    def oval(a, b, w, r):
        return np.exp(-((d-a)/w)**2-((h-b)/r)**2)
    wing, groove, edge, crease, cheek = _folds(y, z, female)
    notch = oval(7.7, 23. if female else 26.8, 3.1, 1.75)
    philtrum = oval(4.1, 13.9, 2.1, 6.8)-.82*oval(0., 14., 2.6, 5.9)
    tip = oval(.0, 28. if female else 33., 6.3, 7.)
    corner = oval(20., 2.7, 6.7, 7.4)
    cupid = oval(5.4, 5., 3.8, 4.1)
    lower = oval(3.6, -5., 11., 4.5)
    tension = (.82 if female else 1.)*(1.+.17*np.tanh(y/8.))
    # Companion's original smile formed a V. Relax the corners and lift
    # the tubercle to leave a broad, slightly asymmetric closed smile.
    # The early cached heads also predate the R35 corner correction.
    rise = .34*np.tanh(y/6.)*corner
    if not count:
        rise -= (3.06 if female else .60)*oval(19., 0., 11., 12.)
    rise += (.94 if female else .29)*oval(0., .0, 8., 6.)
    dx = (1.22*wing-.78*groove-.46*edge-.91*notch-.23*tip+.34*philtrum
          +.39*cupid+.49*lower + tension*(.49*cheek-.54*crease-.59*corner))
    dy = np.tanh(y/4.)*(.67*wing-.18*tip+.31*corner)
    dz = rise+.34*cupid+.31*lower+.35*cheek-.28*wing
    p[indices] += np.column_stack((dx, dy, dz))*(face*.001)[:, None]

    # Retain R35's welded normals outside the changed region, including
    # every point on the eyelids, cap, ears and cut edge of the neck.
    changed = np.zeros(len(p), dtype=bool)
    changed[indices] = face > 0.
    touched = np.unique(quads[changed[quads].any(axis=1)])
    n = np.zeros_like(p)
    a, b, c, e = p[quads].transpose(1,0,2)
    axis = np.cross(c-a, e-b)
    for j in range(4):
        np.add.at(n, quads[:,j], axis)
    to_normal = np.zeros(len(p), dtype=int)
    to_normal[v] = norm
    normals = np.asarray(mb._normals)
    normals[to_normal[touched]] = _unit(n[touched])
    mb._verts[:] = map(tuple,p.tolist())
    mb._normals[:] = map(tuple,normals.tolist())
    if not count:
        _vestibule(mb, slot, .001*seam)


def _brows(rng, style, width, height, offset):
    """Tapered growth in small uneven groups, supersampled for mip filtering."""
    scale = 3
    img = Image.new("L", (width*scale, height*scale))
    draw = ImageDraw.Draw(img)
    t = np.linspace(0.,1.,10)
    for sign in (-1.,1.):
        for _ in range((156,117,174)[style]):
            start = rng.uniform(10.,49.7)
            s = (start-10.)/40.
            base = rng.normal()*1.23
            for k in range(rng.integers(2,5)):
                x = start+rng.normal()*.68
                length = rng.uniform(3.6,8.2)
                u = x+length*t*(.25+.73*_ramp(s,0.,.61))
                arch = 160.8+(3.76 if style==1 else 2.79)*np.sin(.077*(u-13.))
                arch += .66*np.sin(.068*u*sign)+style
                alt = (base+rng.normal()*.49)*(1.-.41*s)
                z = arch + alt + offset*sign
                z += (t-.46)*(1.-s)*length + np.sin(np.pi*t)*(.97-.4*s)
                z -= (t-.5)*s*2.44
                xx = (u*sign*1023./192.+width*.5)*scale
                yy = ((265.-z)*1023./272.-_ROI[0].start)*scale
                radius = rng.uniform(.075,.175)*(1.-.35*s)
                edge = np.sin(np.pi*(t*.89+.109))**.68*radius*scale*1023./272.
                path = list(zip(xx, yy-edge))+list(zip(xx[::-1], (yy+edge)[::-1]))
                draw.polygon(path, fill=int(rng.integers(96,226)))
    return np.asarray(img.resize((width,height),Image.Resampling.LANCZOS),dtype="f")/255.


def _dermis(paths, style, look):
    """Keep R35's scalp and R33's moving eyelid match bit-for-bit."""
    images = []
    for path in paths:
        with Image.open(path) as im:
            images.append(im.convert("RGB"))
    if any(im.size != (2048,1024) for im in images):
        raise ValueError("R40 needs the R35 unwrapped head")
    rgb, n, rough = [np.array(im,dtype="f")[_ROI].copy() for im in images]
    h, w = rgb.shape[:2]
    seed = list(CAST.values()).index(look)
    rng = np.random.default_rng(40071+seed)
    y = (np.arange(w,dtype="f")[None,:]+.5-w/2.)*(192./1023.)
    z = (265.-np.arange(1024,dtype="f")[_ROI[0]]*272./1023.)[:,None]
    d = abs(y)
    def oval(a,b,s,t):
        return np.exp(-((d-a)/s)**2-((z-b)/t)**2)
    # Open up the solid R14/R35 arch before adding separate hairs. Retain
    # skin mottling between hairs rather than drawing more over dark paint.
    arc = 160.+5.3*np.sin(.077*(d-13.))+1.2*np.sin(.068*y)+style
    arch = oval(28.,arc,25.,6.1)*_ramp(d,7.,14.)*_ramp(d,55.,47.)
    strand = _brows(rng, style, w, h, (.13,.39,-.4,-.65)[seed])
    above = np.maximum(np.rint((265.-arc-8.7)*1023./272.-_ROI[0].start).astype(int),0)
    base = rgb[above[0],np.arange(w)][None,:,:]
    grain = rng.standard_normal((h,w), dtype="f")
    rgb += (base-[12.,12.,12.]-rgb+grain[...,None]*2.)*(.61*arch)[...,None]
    rgb += (np.array([41.,31.,28.])-rgb)*(strand*.85)[...,None]
    # A faint broken fold below the eye socket. No added eye-line where
    # the animated lid or its blink crease sample the earlier chart.
    bag = oval(33.,131.-.135*(d-32.)+.013*(d-32.)**2,10.7,.66)
    crease = oval(41.,130.+.24*(d-40.),8.3,.61)
    relief = .235*strand-.12*bag-.08*crease
    rgb -= (8.*bag+5.*crease)[...,None]
    rough += (11.*strand+5.*bag)[...,None]
    if look in ("North","Companion"):
        female = style==1
        wing, groove, edge, fold, cheek = _folds(y,z,female)
        # A subtle warm transition from the nose into the cheek. Retain
        # R35's existing nostril colour but stop it bleeding onto the rim.
        rgb += (wing+.43*cheek)[...,None]*[6.,-1.,-2.]
        rgb -= (6.*groove+11.*edge+6.*fold)[...,None]
        relief += .035*wing-.143*fold-.155*edge-.093*groove
        rough += (12.*edge+7.*groove-4.*wing)[...,None]
        seam = (76.2 if female else 68.9)+2.2*(d/19.)**2-.7*np.cos(.36*y)
        lip = np.exp(-((z-seam)/6.3)**2-(d/19.)**4)
        rim = np.exp(-((z-seam)/1.3)**2-(d/20.)**6)
        ridges = np.sin(4.89*y+.097*(z-seam)+np.sin(y*1.53)+.24*grain)
        rgb += lip[...,None]*[3.,-1.,.6]+(lip*2.9*ridges+4.*rim)[...,None]
        relief += .087*lip*ridges-.11*rim
        rough += (17.*rim-8.*lip+6.*lip*ridges)[...,None]
    # Restrict all edits to a window outside the rotating lids.
    guard = _ramp(abs(z-141.),8.2,11.5)*_ramp(d,63.,54.)
    guard *= _ramp(z,36.,49.)*_ramp(z,188.,178.)
    n[:,:, :2] += _normal(relief,.61)[:,:,:2]-128.
    # The vertex helper normalises axis 1 of an N x 3 array. On this H x W x 3
    # texture each texel needs an independent XYZ unit vector, not a row norm.
    vectors = n - 128.
    length = np.linalg.norm(vectors, axis=-1, keepdims=True)
    n[:] = 128. + 127. * vectors / np.maximum(length, 1.e-10)
    if np.percentile(n[..., 2], 50) < 249.:
        raise ValueError("Invalid tangent-space skin normals")
    for im, tile in zip(images,(rgb,n,rough)):
        a = np.array(im,dtype="f")
        a[_ROI] += guard[...,None]*(tile-a[_ROI])
        if im is images[0]:
            a[:40,960:1088] = [84.,41.,37.]
        im.paste(_image(a))
    return images

def _eyes(style, look):
    """Use the two centred R36 UV charts, retaining their opposite U axes.

    Reflections are driven by UE's specular response. Don't bake sky glints
    or corner ducts onto the moving cornea. Only a low contrast scattering
    tint and radial fibres are painted under the tear film.
    """
    seed = list(CAST.values()).index(look)
    rng = np.random.default_rng(40091+seed)
    axis = (np.arange(512,dtype="f")-255.5)*(34./512.)
    y,z = np.meshgrid(axis,-axis)
    radius = np.hypot(y,z)
    phase = np.arctan2(z,y)
    diffuse, height, masks = [], [], []
    for _ in range(2):
        grain = rng.standard_normal(y.shape,dtype='f')
        radial = phase+.017*np.sin(19*phase-.53*radius)+.003*grain
        grouping = np.sin(32*radial-.51*radius)+.55*np.sin(19*phase+radius*.75)
        fibers = np.sin(125*radial+.4*radius)+.55*np.sin(231*radial-.82*radius)
        edge = radius+.065*grouping+.028*fibers
        iris = _ramp(edge,6.15,5.23)
        pupil = _ramp(radius,2.65,2.06)
        collarette = np.exp(-((radius-3.42-.15*grouping)/.43)**2)
        # A graded limbus, with fine pale vessels only in the periphery.
        fall = _ramp(radius,5.77,11.4)
        vascular = np.zeros_like(radius)
        for k in range(15):
            along = z-rng.uniform(-5.,5.)-.21*np.sin(1.62*y+k)-.07*np.sin(3.9*y+k)
            vascular += np.exp(-(along/.083)**2)
        white = np.array([172.,160.,152.])+(grain*.95-fall*34.)[...,None]
        white -= (fall*vascular)[...,None]*[2.,12.,10.]
        white -= (fall*_ramp(-y,6.,11.))[...,None]*[1.,14.,13.]
        white -= (17.*np.exp(-((edge-5.86)/.85)**2))[...,None]
        brown = np.array(((86.,60.,43.),(92.,66.,49.),(79.,57.,43.))[style])
        pigment = 6.9*grouping+5.3*fibers+grain*1.64+9.*collarette
        color = brown+(pigment+(seed-1.5)*2.2)[...,None]
        color += (_ramp(edge,4.22,5.69)[...,None]*(np.array([39.,32.,30.])-color))
        color += pupil[...,None]*(np.array([28.,24.,23.])-color)
        # Gradual scatter within the stroma beneath the upper lid and the
        # warm lower crescent visible through the convex cornea.
        color += ((1.-pupil)*(.95+.18*grouping)*_ramp(z,.65,-3.2))[...,None]*[13.,8.,3.]
        color -= (_ramp(z,.6,4.)*(1.-pupil))[...,None]*[12.,9.,6.]
        rgb = white+(color-white)*iris[...,None]
        # The material retains the shallow convex R36 surface. The low
        # frequency height gradient softens the geometric corneal edge.
        bump = .54*np.exp(-(radius/4.95)**2)+fall*(.013*grain+.028*vascular)
        rough = 85.-13.*iris+5.*fall+1.18*grain
        diffuse.append(rgb)
        height.append(bump)
        masks.append(rough)
    return _image(np.hstack(diffuse)), _image(_normal(np.hstack(height),.73)), _image(np.hstack(masks))


def finish_faces(scene, folder):
    """Local material overrides only. Other users of R35 skin stay intact."""
    if scene.get("r40_faces"):
        return
    root = Path(folder)
    props = {p["id"]:p for p in scene["props"]}
    meshes = {m["id"]:m for m in scene["custom_meshes"]}
    paths = {t["id"]:root/t["path"] for t in scene["textures"]}
    mats = scene["materials"]
    changed = scene.setdefault("r40_meshes",[])
    people = []

    def bind(name, source, maps, **values):
        if name in mats:
            raise ValueError("Duplicate R40 material "+name)
        spec = dict(mats[source], **values)
        for field, suffix, image in zip(_FIELDS, ("base","n","r"),maps):
            tid = name+"_"+suffix
            if tid in paths:
                raise ValueError("Duplicate R40 map "+tid)
            rel = "textures/"+tid+".png"
            image.save(root/rel,compress_level=2)
            scene["textures"].append(dict(id=tid,path=rel,source="generated",srgb=suffix=="base"))
            spec[field] = tid
        mats[name] = spec

    for w in scene["r08_walkers"]:
        uid = w["id"]
        if uid not in CAST or not w.get("r36_gaze"):
            continue
        look, style = CAST[uid],w["style"]
        head = props[uid+"_head"]
        mid = head["mesh_id"]
        if mid != f"R29_{look}_head":
            raise ValueError("Expected R36's independent head at "+uid)
        slot = "r14_face_"+str(style)
        material = head["material_overrides"][slot]
        source = [paths[mats[material][k]] for k in _FIELDS]
        name = "r40_"+look.lower()
        bind(name+"_skin",material,_dermis(source,style,look))
        head["material_overrides"][slot] = name+"_skin"
        if look in ("North","Companion"):
            mesh = meshes[mid]
            mb = MeshBuilder(mid)
            _retain(mb,(root/mesh["obj_path"]).read_text("utf8"),Counter())
            _surface(mb,slot,look)
            path = f"meshes/{mid}_r40.obj"
            mb.export_obj(root/path)
            mesh.update(obj_path=path,materials=mb.materials_used)
            if mid not in changed:
                changed.append(mid)
        eye = "r29_eyes_"+str(style)
        bind(name+"_cornea",eye,_eyes(style,look),roughness=.30,specular=.322)
        for suffix in ("_eye_l","_eye_r"):
            actor = props[uid+suffix]
            if meshes[actor["mesh_id"]]["materials"] != [eye]:
                raise ValueError("Expected the original R36 eye slot on "+uid)
            actor.setdefault("material_overrides",{})[eye] = name+"_cornea"
        people.append(uid)
    if set(people) != set(CAST):
        raise ValueError("Missing R36 portrait cast")
    scene["r40_faces"] = people
