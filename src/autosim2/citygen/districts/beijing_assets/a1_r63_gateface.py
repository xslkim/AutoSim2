"""A1 Exit passenger at the ticket gates, in his original R30 head frame.

All offsets here are in unscaled millimetres. The cap, temples, ear hooks,
hand and transit pass keep the R58 fit. No changes to the waiting sequence.
"""
from collections import Counter
from copy import deepcopy
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r29_portrait import CENTRES, EYE_X, EYE_Z, _compact
from .a1_r46_eyewear import _tube

_FACE = "r14_face_0"
_EYES = "r29_eyes_0"
_RIM = "r14_acetate"
_PIN = "metal_silver_clad"
_PAD = "r63_exit_pad"
_SPREAD = 1.69


def _sculpt(x,y,z):
    """A longer chin, leaner jaw, softer lip seal and less hooded sockets."""
    d = abs(y)
    side = np.tanh(y/5.)
    front = _ramp(x,26.,64.)*_ramp(d,74.,61.)*_ramp(z,-5.,26.)*_ramp(z,161.,147.)

    def patch(a,b,w,h):
        return np.exp(-((d-a)/w)**2-((z-b)/h)**2)

    cheek = patch(46.,103.+.13*(d-46.),16.,14.)
    hollow = patch(49.,80.,17.,17.)
    jaw = patch(52.,60.,23.,23.)
    chin = patch(7.,34.,17.,15.)
    turn = patch(0.,42.,12.,5.)
    bow = patch(21.,40.,11.,13.)
    dx = 1.38*cheek-2.05*hollow-.96*jaw+3.10*chin+.8*turn+.94*bow
    dy = .46*cheek-1.86*hollow-3.85*jaw+.92*bow+.54*chin
    dz = 1.66*cheek-2.56*jaw-4.33*patch(3.,32.,33.,18.)+.52*side*hollow

    # Soften the two sharp rolls around the inherited mouth. Translate the
    # lining as part of the same field as the lip edges, preserving closure.
    oral = _ramp(x,84.,100.)
    h = z-58.84-.04*y
    lip = np.exp(-(d/18.9)**4)
    upper = np.exp(-((h-6.)/4.28)**2)
    lower = np.exp(-((h+5.)/4.3)**2)
    seam = np.exp(-(h/2.22)**2)
    corner = np.exp(-((d-21.)/6.8)**2-(h/8.8)**2)
    dx += oral*(lip*(.53*seam-1.08*upper-.94*lower)-.76*corner)
    dy += oral*(1.23*patch(16.,60.,10.4,8.9))
    dz += oral*(1.49*lip*np.exp(-(h/12.7)**2)+(2.42-.36*side)*corner)
    dz -= oral*.25*lip*h*np.exp(-(h/1.84)**2)
    dz += oral*.29*patch(5.,59.,3.62,4.3)

    # Less pronounced philtrum and a rounder, slightly asymmetric nasal tip.
    tip = patch(2.,94.,8.1,8.4)
    wing = patch(13.,91.,6.8,7.9)
    plane = patch(22.-.36*(z-79.),78.,4.1,14.4)
    bridge = patch(1.,106.,8.,11.)
    dx += oral*(1.05*plane-.45*patch(29.,79.,6.3,10.5)-.8*tip+.52*wing+.83*bridge)
    dx += oral*(.61*patch(0.,73.1,2.81,6.)-.46*patch(3.7,73.,2.2,6.))
    dy += oral*(1.44*wing+.69*tip)
    dz -= oral*(1.28*tip+.53*wing)

    # R58 has fused eyes, not the separate articulated North eyeballs.
    # Shift both the sockets and the eyeballs out, preserving their axes.
    a = x-EYE_X*1000.
    b = d-CENTRES[0]*1000.
    h = z-EYE_Z*1000.+10.
    socket = _ramp(abs(b),24.,14.)*_ramp(abs(h),21.,11.)*_ramp(x,67.,84.)
    dy += _SPREAD*socket
    # Rotate the upper margin about the eye, then soften only the fleshy
    # overhang. The inner edge and cornea must not move through one another.
    lid = _ramp(abs(b),13.,8.)*_ramp(abs(h),10.,5.)*_ramp(a,5.,11.)
    widen = .141*np.tanh(b/5.9)*_ramp(abs(b),18.,10.)*_ramp(abs(h),10.,5.)*_ramp(a,3.,8.)
    lead = a*np.cos(widen)-b*np.sin(widen)
    dy += a*np.sin(widen)+b*np.cos(widen)-b
    lift = (.014+.009*side)*_ramp(h,-.5,2.7)*lid
    lift -= .029*lid*_ramp(h,-.5,-2.6)*np.exp(-((b-1.1)/4.6)**2)
    dx += lead*np.cos(lift)-h*np.sin(lift)-a
    dz += lead*np.sin(lift)+h*np.cos(lift)-h
    upper = np.exp(-((h-4.8)/4.04)**2-((b-.23)/13.)**4)
    dx -= 2.43*upper*_ramp(x,105.68,112.7)
    dx -= .61*patch(31.,141.1,14.,2.6)
    dx += .59*patch(31.,123.+.13*b,13.,3.4)-.55*patch(30.,119.+.16*b,14.,3.9)
    dz += .58*side*patch(26.,148.,20.,7.5)
    skew = .55*tip-.38*chin+.34*patch(7.,60.,24.,9.)
    return front[:,None]*np.column_stack((dx,side*dy+skew,dz))


def _shape(m):
    """Transport each normal, including the split corners at both lips."""
    pos = np.asarray(m._verts)*1000.
    normals = np.asarray(m._normals)
    refs = np.asarray(m._faces_by_mat[_FACE])
    pairs,order = np.unique(refs[:,:,[0,2]].reshape(-1,2),axis=0,return_inverse=True)
    v,n = (pairs-1).T
    pts = pos[v]
    step = .005
    jac = np.stack([(_sculpt(*(pts+e).T)-_sculpt(*(pts-e).T))/(2.*step)
                    for e in np.eye(3)*step],axis=2)+np.eye(3)
    if np.linalg.det(jac).min()<=.08:
        raise ValueError("Fold in the R63 face deformation")
    new = np.linalg.solve(jac.transpose(0,2,1),normals[n,:,None])[:,:,0]
    refs[:,:,2] = len(m._normals)+1+order.reshape(-1,3)
    pos[v] = pts+_sculpt(*pts.T)
    normal = _unit(new)
    m._normals.extend(map(tuple,normal.tolist()))
    # Split only corners on the tight lip and inner-lid folds where smooth
    # shading would point through the local surface after the transport.
    a,b,c = pos[refs[:,:,0]-1].transpose(1,0,2)
    plane = _unit(np.cross(b-a,c-a))
    smooth = normal[order.reshape(-1,3)]
    for i in np.flatnonzero((plane*smooth.mean(1)).sum(1)<.09):
        refs[i,:,2] = len(m._normals)+np.arange(1,4)
        m._normals.extend(map(tuple,_unit(plane[i]+.58*smooth[i]).tolist()))
    m._faces_by_mat[_FACE] = [tuple(map(tuple,f)) for f in refs.tolist()]
    eyes = np.unique(np.asarray(m._faces_by_mat[_EYES])[:,:,0])-1
    pos[eyes,1] += np.sign(pos[eyes,1])*_SPREAD
    m._verts[:] = map(tuple,(pos*.001).tolist())


def _outline():
    t = tau*np.arange(88)/88.
    a,b = np.cos(t),np.sin(t)
    radius = (abs(a)**3.24+abs(b)**3.24)**(-1./3.24)
    return a*radius,b*radius


def _rim(a,b):
    return (115.22-6.24*a+.83*b-.39*a*a,
            32.88+(25.81+.87*b)*a,
            131.45+15.04*b+1.22*a+.51*b*b)


def _lenses():
    """Prescription fronts with the same outline and a shallow central sag.

    Single-sided, one sheet per eye. The edges finish inside the rim.
    The R50 child contract keeps the translucent mesh out of shadow passes.
    """
    m = MeshBuilder("R63_Exit_Spectacles")
    a,b = _outline()
    rings = 7
    count = len(a)
    rho = np.arange(1,rings+1)[:,None]*(.991/rings)
    u = np.r_[0.,(rho*a).ravel()]
    v = np.r_[0.,(rho*b).ravel()]
    r = (abs(u)**3.24+abs(v)**3.24)**(1./3.24)
    x,y,z = _rim(u,v)
    x += 1.07*(1.-r*r)
    curvature = -2.14*np.maximum(r,.01)**(-1.24)
    dxdu = -6.24-.78*u+curvature*u*abs(u)**1.24
    dxdv = .83+curvature*v*abs(v)**1.24
    du = np.column_stack((dxdu,25.81+.87*v,np.full_like(u,1.22)))
    dv = np.column_stack((dxdv,.87*u,15.04+1.02*v))
    normal = _unit(np.cross(du,dv))
    faces = m._faces_by_mat.setdefault("r50_prescription",[])
    for side in (1.,-1.):
        first = len(m._verts)+1
        m._verts.extend(map(tuple,(np.column_stack((x,side*y,z))*.001).tolist()))
        m._normals.extend(map(tuple,(normal*[1.,side,1.]).tolist()))
        m._uvs.extend(map(tuple,np.column_stack((.5+.5*side*u,.5+.5*v)).tolist()))
        def tri(i,j,k):
            points = (i,j,k) if side>0. else (i,k,j)
            faces.append(tuple((idx,idx,idx) for idx in points))
        for i in range(count):
            j,k = first+i+1,first+1+(i+1)%count
            tri(first,j,k)
            for _ in range(rings-1):
                tri(j,j+count,k+count)
                tri(j,k+count,k)
                j += count
                k += count
    return m


def _spectacles(m):
    """Keep the ear fit. Replace the oval rims and long black pad arms."""
    source = m._faces_by_mat[_RIM]
    if len(source)!=4300 or len(m._faces_by_mat[_PIN])!=80:
        raise ValueError("Expected R58 Exit spectacles")
    # On each side 1440 rim, 80 hinge, 340 temple and 220 pad triangles.
    m._faces_by_mat[_RIM] = source[1440:1860]+source[3520:3940]
    m._faces_by_mat[_PAD] = []
    a,b = _outline()
    x,y,z = _rim(a,b)
    width = np.column_stack((1.09+.12*b,.97+.32*b))
    for side in (-1.,1.):
        def line(mat,pts,sizes,axis=(0.,1.,0.)):
            _tube(m,mat,np.asarray(pts)*[1.,side,1.],sizes,axis)
        _tube(m,_RIM,np.column_stack((x,side*y,z)),width,loop=True)
        line(_RIM,[(108.75,58.42,132.85),(107.59,58.31,132.9),(106.73,58.56,132.94)],
             [(1.,1.46),(1.14,1.87),(.98,1.70)])
        # Brushed wire returns and pale polymer pads follow the curve of
        # the nasal bridge. Aim for a small compression against the skin.
        line(_PIN,[(120.82,7.43,129.23),(118.31,7.92,128.71),
                   (115.16,8.52,128.06),(112.38,8.89,127.93),(109.65,8.89,128.)],
             (.50,.57))
        line(_PAD,[(110.1,7.2,132.3),(109.96,7.36,131.9),(109.7,7.98,130.48),
                   (109.22,8.94,128.),(108.94,10.31,125.23),
                   (108.88,10.88,124.1),(108.89,11.03,123.86)],
             [(.35,.54),(.92,1.26),(1.29,1.56),(1.37,1.7),(1.14,1.57),
              (.81,1.15),(.31,.48)],(1.,0.,0.))
    _tube(m,_RIM,[(121.22,-7.12,135.37),(121.66,-5.93,136.22),
                  (122.15,-3.7,137.17),(122.29,0.,137.59),(122.15,3.7,137.17),
                  (121.66,5.93,136.22),(121.22,7.12,135.37)],(1.09,.92))

def _skin(source):
    """Neutralise the warm gate light, soften the crease and retain pores.

    UVs are still the R51 chart, with its pre-transfer 10 mm vertical offset.
    The high-frequency pit and follicle signals vary the reflectance as
    well as the albedo. No new floating surfaces or baked highlights.
    """
    crop = (612,272,1436,941)
    w,h = crop[2]-crop[0],crop[3]-crop[1]
    y = (np.arange(w,dtype="f")[None,:]+.5-.5*w)*384./2048.
    z = 265.-(np.arange(h,dtype="f")[:,None]+crop[1])*272./1023.
    d = abs(y)
    rng = np.random.default_rng(630611)
    def texture(nx,ny):
        a = rng.standard_normal((ny,nx),dtype=np.float32)
        return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
    def patch(a,b,w,h):
        return np.exp(-((d-a)/w)**2-((z-b)/h)**2)
    weight = _ramp(d,74.,58.)*_ramp(z,21.,35.)*_ramp(z,191.,174.)
    cheek = patch(42.,112.,19.,17.)
    brow = patch(28.,160.,29.,6.)
    bags = patch(29.,126.+.18*(d-31.),15.,4.5)
    lid = patch(29.,147.-.024*(d-30.)**2,19.,2.05)
    lip = patch(4.,68.6,15.,6.6)
    seam = patch(1.,68.6,19.,1.3)
    wing = patch(9.5,96.,6.,4.)
    zone = patch(3.,106.,12.,13.)+.72*patch(7.,168.,15.,15.)
    shave = _ramp(z,73.+.21*d,54.+.22*d)*_ramp(z,26.+.13*d,37.+.19*d)
    shave *= _ramp(d,59.,42.)*(1.-_ramp(lip,.04,.22))
    shave += .83*patch(10.,81.,10.,3.3)
    stubble = _ramp(texture(720,640),1.4,2.67)*shave
    mottled = texture(49,47)+.61*texture(132,125)
    pit = _ramp(texture(680,576),.76,2.16)*(.32+cheek+.56*zone)
    # Short, shallow creases tapering out from the lateral canthi.
    strip = _ramp(d,39.,43.)*_ramp(d,54.,46.)
    tracks = np.zeros_like(mottled)
    for k in (-.38,-.12,.16):
        arc = 141.6+k*(d-37.)+.41*np.sin(.33*y+3.1*k)+.12*mottled
        tracks += np.exp(-((z-arc)/.376)**2)*strip
    relief = -.049*pit-.043*tracks+.029*stubble
    sy,sx = np.gradient(relief)
    for i,path in enumerate(source):
        with Image.open(path) as src:
            if src.size!=(2048,1024):
                raise ValueError("R63 expects the R51 face atlas")
            im = src.convert("RGB")
        tile = im.crop(crop)
        # Reshape the brows on all channels, with the outer tail a little
        # lower on the right. Stop before the upper lid margin.
        shift = (.81-.046*(d-28.)+.57*np.sin(.07*y))*_ramp(z,151.,156.)*_ramp(z,174.,167.)
        shift *= _ramp(d,61.,47.)
        row = np.clip(np.arange(h)[:,None]+shift*1023./272.,0.,h-1.001)
        index = row.astype(int)
        def sample(img):
            pixels = np.asarray(img,dtype="f")
            x = np.arange(w)[None,:]
            return pixels[index,x]+(row-index)[...,None]*(pixels[index+1,x]-pixels[index,x])
        a = sample(tile)
        if i==0:
            mean = sample(tile.filter(ImageFilter.GaussianBlur(3.7)))
            tint = np.array([176.,125.,105.],dtype="f")
            suppress = .15+.22*cheek+.20*lip+.33*lid+.14*seam
            suppress *= 1.-.92*_ramp(wing,.09,.42)
            out = a+(tint-mean)*suppress[...,None]-.23*(a-mean)
            out += (1.66*mottled-5.3*pit-4.14*tracks-26.*stubble)[...,None]
            out -= shave[...,None]*[8.6,3.7,1.6]
            out -= bags[...,None]*[3.4,4.1,1.2]
            out -= brow[...,None]*[2.6,1.7,1.4]
            out -= lip[...,None]*[1.2,2.7,2.6]
        elif i==1:
            n = a-128.
            n[:,:,0] = .87*n[:,:,0]-135.*sx
            n[:,:,1] = .87*n[:,:,1]-116.*sy
            out = 128.+127.*n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),.01)
        else:
            target = 150.-13.*zone-14.*lip+8.*pit+3.7*shave+13.*stubble+2.8*mottled
            out = .39*a+.61*target[...,None]
        raw = np.asarray(tile,dtype="f")
        cooked = raw+weight[...,None]*(out-raw)
        im.paste(Image.fromarray(np.uint8(np.clip(cooked+.5,0.,255.))),crop)
        yield im


def _eyes(scene,root,tex,slots):
    """A darker limbus and a warmer nasal corner in the R50 eye chart.

    Both UV islands run from nasal to temporal and are already aligned
    with their corneal poles. Keep the pupil centres and tear film intact.
    """
    materials = scene["materials"]
    source = materials[slots[_EYES]]
    with Image.open(tex[source["texture_id"]]) as im:
        if im.size!=(1024,512):
            raise ValueError("Expected R50 paired eye UVs")
        chart = np.asarray(im.convert("RGB"),dtype="f")
    y = ((np.arange(1024,dtype="f")%512.)[None,:]-255.5)*(34./512.)
    z = (255.5-np.arange(512,dtype="f")[:,None])*(34./512.)
    r = np.hypot(y,z)
    iris = _ramp(r,6.1,5.46)
    fibres = iris*_ramp(r,1.95,2.49)
    tone = chart*(1.-fibres[...,None]*[.24,.19,.12])
    # The original high-contrast ivory extended all the way into both
    # canthi. Ease it into the conjunctiva, especially at the tear duct.
    corner = _ramp(-y,7.9,11.7)*np.exp(-((z+1.)/3.3)**2)
    edge = _ramp(abs(y),6.1,12.)*(1.-iris)
    tone -= edge[...,None]*[12.,17.,18.]
    tone += (np.array([131.,74.,66.])-tone)*(.79*corner[...,None])
    key = "r63_exit_cornea"
    rel = "textures/"+key+".png"
    Image.fromarray(np.uint8(np.clip(tone+.5,0.,255.))).save(root/rel,compress_level=2)
    scene["textures"].append(dict(id=key,path=rel,source="generated",srgb=True))
    materials[key] = dict(source,texture_id=key)
    slots[_EYES] = key


def _bind(scene,root,actor):
    slots = actor["material_overrides"]
    materials = scene["materials"]
    mat = dict(materials[slots[_FACE]],specular=.289,roughness=.59,
               texture_tint_linear=[.815,.864,.931])
    tex = {t["id"]:root/t["path"] for t in scene["textures"]}
    _eyes(scene,root,tex,slots)
    fields = ("texture_id","normal_texture_id","roughness_texture_id")
    charts = _skin([tex[mat[k]] for k in fields])
    for image,suffix,key in zip(charts,("base","normal","rough"),fields):
        name = "r63_exit_skin_"+suffix
        rel = "textures/"+name+".png"
        image.save(root/rel,compress_level=2)
        scene["textures"].append(dict(id=name,path=rel,source="generated",srgb=suffix=="base"))
        mat[key] = name
    materials["r63_exit_skin"] = mat
    frame = materials[slots[_RIM]]
    materials["r63_exit_rim"] = dict(frame,base_color=[.084,.054,.037],roughness=.381,specular=.36)
    materials[_PAD] = dict(frame,base_color=[.237,.136,.081],roughness=.47,specular=.263)
    slots.update({_FACE:"r63_exit_skin",_RIM:"r63_exit_rim"})


def _camera(scene,actor):
    ref = next(c for c in scene["cameras"] if c["id"]=="GateTraveler")
    e,n,h = actor["position_en_m"]
    view = actor["bearing_deg"]-16.5
    b,a = radians(actor["bearing_deg"]),radians(view)
    e += .105*sin(b)+1.47*sin(a)
    n += .105*cos(b)+1.47*cos(a)
    scene["cameras"].append(dict(ref,id="TicketFace",focus_id=actor["id"],
        position_en_m=[e,n,0.],height_above_surface_m=h+.108,
        pitch_deg=.23,bearing_deg=(view+180.)%360.,hfov_deg=23.4,
        description="Ticket gate passenger, eyelids, lip line and bridge contact"))


def finish_gateface(scene,folder):
    """Replace only the R58 Exit head on the existing waiting actor."""
    if scene.get("r63_gateface"):
        return
    root = Path(folder)
    actor = next(a for a in scene["props"] if a["id"]=="R23_Visitor_Exit_head")
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    source = specs[actor["mesh_id"]]
    name = "R63_Exit_head"
    if source["id"]!="R58_Exit_head" or name in specs:
        raise ValueError("Expected the R58 ticket-gate passenger")
    mesh = MeshBuilder(name)
    _retain(mesh,(root/source["obj_path"]).read_text("utf8"),Counter())
    _shape(mesh)
    _spectacles(mesh)
    _compact(mesh)
    _bind(scene,root,actor)
    slots = mesh.materials_used
    mapping = actor["material_overrides"]
    if not (set(mapping)<=set(slots) and (set(mapping.values())|set(slots))<=scene["materials"].keys()):
        raise ValueError("Unresolved R63 gate passenger material")
    lenses = _lenses()
    if lenses.name in specs or not scene["materials"]["r50_prescription"]["translucent_glass"]:
        raise ValueError("Expected the R50 prescription lens material")
    for piece in (mesh,lenses):
        rel = "meshes/"+piece.name+".obj"
        piece.export_obj(root/rel)
        scene["custom_meshes"].append(dict(source,id=piece.name,obj_path=rel,materials=piece.materials_used))
        for key in ("r63_meshes","r09_import_normals"):
            scene.setdefault(key,[]).append(piece.name)
    actor["mesh_id"] = name
    child = deepcopy(actor)
    child.update(id=lenses.name,mesh_id=lenses.name,material="r50_prescription",
                 material_overrides={},cast_shadow=False,tags=["R50_Optics"])
    scene["props"].append(child)
    scene["r50_eyefilm"]["spectacles"].append(dict(id=child["id"],parent=actor["id"]))
    _camera(scene,actor)
    scene["r63_gateface"] = [name,lenses.name]
