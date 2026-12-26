"""R62. Short winter cut and gathered cloth on the A1 steps passer.

The moving head, eyelid and eye transforms are unchanged. Fit an opaque
scalp and tapered swept locks in the existing head frame. Shape the mask
between the fitted R60 bindings, preserving all four ear-loop attachments.
Local measurements in millimetres. No external photographs or hair cards.
"""
from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp
from .a1_r29_portrait import _compact, _patch
from .a1_r45_waiting import _normals
from .a1_r59_commuters import _finish_portrait
from .a1_r60_passers import _outer


_HAIR = "r14_hair_2"
_SKIN = "r14_face_2"
_DARK = "r14_root_2"
_LIGHT = "r14_lock_2"
_SHELL = "r18_night"
_WHO = "R08_Walk_03_head"


def _unit(p):
    return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1.e-10)


def _finish(scene,folder):
    # The root shadow and the swept, warmer outer lengths share a texture.
    # Tonal families are broad enough to remain legible as mips stream out.
    rng = np.random.default_rng(62010)
    h,w = 512,1024
    u = np.arange(w)[None,:]/w
    v = np.linspace(1.,0.,h)[:,None]
    flow = u+.069*v+.011*np.sin(6.*v+tau*4.*u)+.0036*np.sin(11.*v+tau*7.*u)
    def streaks(n):
        a = rng.standard_normal(n)
        f = flow*n
        j = np.floor(f).astype(np.int32)
        return a[j%n]+(f-j)*(a[(j+1)%n]-a[j%n])
    tuft,line,fiber = (streaks(n) for n in (59,182,514))
    grain = rng.standard_normal((h,w))
    rough = 181.+6.7*tuft+10.2*line-6.5*fiber+3.5*grain
    ridge = .227*tuft+.17*line+.069*fiber+.024*grain
    dy,dx = np.gradient(ridge)
    n = _unit(np.stack((-dx,dy,np.ones_like(dx)),axis=2))
    light = 3.74*tuft+3.14*line+3.89*fiber+1.97*grain
    light += 4.*np.sin(7.*v+.7*tuft)
    rgb = np.array([43.,36.,32.])+light[:,:,None]
    ids = {}
    for name,slot,data in (("base","texture_id",rgb),("n","normal_texture_id",127.5*(1.+n)),
                           ("r","roughness_texture_id",np.repeat(rough[:,:,None],3,axis=2))):
        uid = "r62_brush_"+name
        rel = "textures/"+uid+".png"
        Image.fromarray(np.clip(data,0,255).astype("uint8")).save(folder/rel,compress_level=3)
        scene["textures"].append(dict(id=uid,path=rel,source="generated",srgb=name=="base"))
        ids[slot] = uid
    mats = scene["materials"]
    for name,tint,spec in (("scalp",(.811,.776,.755),.153),
                           ("under",(.965,.949,.908),.161),
                           ("sweep",(1.283,1.205,1.178),.179)):
        mats["r62_"+name] = dict(mats["r35_r14_hair_2"],**ids,
                                 texture_tint_linear=list(tint),roughness=.72,specular=spec)
    mats["r62_poplin"] = dict(mats["r60_shell"],texture_tint_linear=[.145,.197,.235],
                               uv_scale=[2.12,2.04],specular=.153)
    mats["r62_fold"] = dict(mats["r62_poplin"],texture_tint_linear=[.104,.143,.168])
    mats["r62_hem"] = dict(mats["r60_piping"],texture_tint_linear=[.115,.147,.167])
    return list(ids.values())


def _crown(m):
    """Retain the original fitted hairline. Reshape the temple and crown."""
    refs = np.asarray(m._faces_by_mat[_HAIR]).reshape(-1,3)-1
    uv = np.asarray(m._uvs)[refs[:,1]]
    levels,i = np.unique(uv[:,1],return_inverse=True)
    cols = 96
    if len(levels)!=18 or len(m._faces_by_mat[_DARK])!=7200:
        raise ValueError("R62 requires the fitted R60 scalp")
    ring = np.empty((len(levels),cols,3))
    ring[i.ravel(),np.rint(uv[:,0]*cols).astype(int)%cols] = np.asarray(m._verts)[refs[:,0]]*1000.
    for _ in range(2):
        avg = (.52*ring+.24*np.roll(ring,-1,1)+.24*np.roll(ring,1,1))
        avg[1:-1] = .66*avg[1:-1]+.17*(avg[:-2]+avg[2:])
        ring[3:] = avg[3:]
    x,y,z = ring.transpose(2,0,1).copy()
    height = levels[:,None]
    temple = _ramp(x,22.,48.)*_ramp(x,86.,63.)*_ramp(z,203.,144.)
    brow = _ramp(x,49.,90.)*_ramp(z,241.,208.)
    # Slip the bottom courses under the skin, then project the outer
    # sweep forward. The centre part breaks toward the left temple.
    zone = _ramp(height,.005,.29)
    part = np.exp(-((y+26.+.36*(z-201.))/12.)**2)*_ramp(x,-15.,54.)
    ring[:,:,0] += brow*(zone*4.54-1.85*(1.-zone))
    ring[:,:,1] -= 1.36*temple*np.sign(y)*(1.-zone)
    ring[:,:,2] += _ramp(z,199.,252.)*(5.5+2.8*np.sin(.061*x+.033*y)-4.91*part)
    ring[:,:,2] += 1.84*brow*np.sin(.155*y+.15*height)
    # Retain the chart seam at the nape and close the tiny top whorl
    # with the same UV field as the last course.
    indices = np.arange(len(levels)*cols).reshape(-1,cols)
    q = np.stack((indices[:-1],np.roll(indices[:-1],-1,1),
                  np.roll(indices[1:],-1,1),indices[1:]),axis=2).reshape(-1,4)
    chart = np.stack(np.meshgrid(np.linspace(0.,1.,cols+1),levels),axis=2)
    charts = np.stack((chart[:-1,:-1],chart[:-1,1:],
                       chart[1:,1:],chart[1:,:-1]),axis=2).reshape(-1,4,2)
    _patch(m,_HAIR,ring.reshape(-1,3)*.001,q,charts)
    cap = ring[-1].mean(0)+[0.,0.,.55]
    for j in range(cols):
        m.add_triangle(tuple(cap*.001),tuple(ring[-1,j-1]*.001),
                       tuple(ring[-1,j]*.001),_HAIR,uv_scale_m=.084)
    return ring,levels


def _surface(ring,levels,u,v):
    j = np.clip(np.searchsorted(levels,v)-1,0,len(levels)-2)
    f = ((v-levels[j])/(levels[j+1]-levels[j]))[:,:,None]
    t = np.floor(u).astype(int)
    a = (u-t)[:,:,None]
    def sample(row):
        return ring[row,t%96]*(1.-a)+ring[row,(t+1)%96]*a
    return sample(j)*(1.-f)+sample(j+1)*f


def _locks(m,ring,levels):
    """Crown, tapered sides, swept forelock, short wisps and sideburns.

    Each flattened clump follows the surface from a buried root to a slim
    tip. Hair shading is opaque, with a transported, non-billboard section.
    """
    rng = np.random.default_rng(62138)
    batches = {_DARK:[],_LIGHT:[]}
    for region,count,steps,sides in (("crown",106,11,6),("sides",88,9,5),
                                      ("front",53,10,6),("wisps",67,8,5),
                                      ("temple",26,8,5)):
        u = rng.uniform
        def anyval(lo,hi):
            return u(lo,hi,(count,1))
        progress = np.linspace(0.,1.,steps)[None,:]
        arc = np.sin(np.pi*progress)
        if region=="crown":
            col = np.arange(count)[:,None]*96./count+anyval(-.4,.4)
            start = anyval(.81,.977)
            end = anyval(.16,.53)
            travel = anyval(3.1,6.)
            width = anyval(3.45,6.32)
            lift = anyval(1.51,4.83)
            drop = anyval(.4,2.3)
        elif region=="sides":
            col = np.arange(count)[:,None]*96./count+anyval(-.19,.19)
            start = anyval(.38,.68)
            end = anyval(.009,.073)
            travel = anyval(1.5,4.3)*np.where(col<42.,-1.,1.)
            width = anyval(2.11,4.01)
            lift = anyval(1.38,2.87)
            drop = anyval(1.2,4.3)
        elif region=="front":
            col = np.linspace(32.,64.,count)[:,None]+anyval(-.31,.31)
            start = anyval(.36,.76)
            end = anyval(.06,.19)
            travel = np.where(col<42.,-1.,1.)*anyval(4.3,8.4)
            width = anyval(2.04,4.26)
            lift = anyval(2.81,6.75)
            drop = anyval(5.4,11.8)+3.2*np.cos(.526*col)
        elif region=="temple":
            flank = np.linspace(26.6,30.85,count//2)[:,None]
            col = np.concatenate((flank,96.-flank))+anyval(-.23,.23)
            start = anyval(.18,.34)
            end = anyval(.012,.044)
            travel = np.where(col<48.,1.,-1.)*anyval(.14,.83)
            width = anyval(1.35,2.13)
            lift = anyval(.64,1.58)
            drop = anyval(6.1,13.1)*np.exp(-((abs(col-48.)-19.3)/1.97)**2)
        else:
            col = np.linspace(26.,70.,count)[:,None]+anyval(-.37,.37)
            start = anyval(.14,.34)
            end = anyval(.024,.108)
            travel = np.where(col<42.,-1.,1.)*anyval(1.3,3.6)
            width = anyval(.94,2.18)
            lift = anyval(1.31,3.05)
            drop = anyval(2.41,7.98)
        v = start+(end-start)*progress
        u0 = col-travel*(1.-progress)**1.03+arc*anyval(-.61,.73)
        p = _surface(ring,levels,u0,v)
        across = _surface(ring,levels,u0+.21,v)-_surface(ring,levels,u0-.21,v)
        up = _surface(ring,levels,u0,v+.005)-_surface(ring,levels,u0,v-.005)
        normal = _unit(np.cross(across,up))
        radial = _unit(p-[14.,0.,151.])
        normal = _unit(.47*normal+.53*radial)
        tail = _ramp(progress,.59,1.)
        p += normal*((-2.8*(1.-progress)**5+lift*arc+.84*tail)[:,:,None])
        p[:,:,2] -= tail*drop
        if region in ("front","wisps"):
            p[:,:,0] += _ramp(p[:,:,0],56.,97.)*tail*drop*.513
            p[:,:,1] += .313*tail*travel
        elif region=="temple":
            p[:,:,0] += tail*3.41
            p[:,:,1] -= np.sign(p[:,:,1])*tail*1.35
        path = _unit(np.gradient(p,axis=1))
        tangent = _unit(np.cross(path,normal))
        radial = _unit(np.cross(tangent,path))
        radius = width*(.121+.841*arc**.68+.215*(1.-progress))
        theta = np.arange(sides)*tau/sides
        # tangent x (-radial) points down the lock, defining its winding.
        shape = (np.cos(theta)[:,None]*tangent[:,:,None,:]
                 -.426*np.sin(theta)[:,None]*radial[:,:,None,:])
        strands = p[:,:,None,:]+radius[:,:,None,None]*shape
        for slot,choice in ((_DARK,np.arange(count)%3!=1),(_LIGHT,np.arange(count)%3==1)):
            points = strands[choice].reshape(-1,3)
            index = np.arange(len(points)).reshape(-1,steps,sides)
            q = np.stack((index[:,:-1],np.roll(index[:,:-1],-1,2),
                          np.roll(index[:,1:],-1,2),index[:,1:]),axis=3)
            q = q.reshape(-1,4)
            # Set the texture fibres along the length of each lock.
            j = np.arange(sides+1)[None,None,:]
            x = u0[choice,:,None]/96.+(j/sides-.5)*width[choice,:,None]*.009
            y = v[choice,:,None]+0.*j
            chart = np.stack((x,y),axis=3)
            uv = np.stack((chart[:,:-1,:-1],chart[:,:-1,1:],
                           chart[:,1:,1:],chart[:,1:,:-1]),axis=3)
            batches[slot].append((points,q,uv.reshape(-1,4,2)))
    for slot,pieces in batches.items():
        q = []
        n = 0
        for xyz,faces,_ in pieces:
            q.append(faces+n)
            n += len(xyz)
        _patch(m,slot,np.vstack([p[0] for p in pieces])*.001,np.vstack(q),
               np.vstack([p[2] for p in pieces]))


def _pleats(m):
    # Find the continuous 53 by 39 cloth chart via its ordered triangles.
    # Export and import have split indices at material boundaries.
    slots = ("r60_piping","r60_bridge",_SHELL)
    fabric = np.full((39,53),-1,dtype=int)
    src = {k:np.asarray(m._faces_by_mat[k])[:,:,0]-1 for k in slots}
    cur = {k:0 for k in slots}
    for i in range(38):
        for j in range(52):
            if j in (0,1,50,51) or i in (0,37):
                key = slots[0]
            elif i>=35 and abs(j-25.5)<12:
                key = slots[1]
            else:
                key = _SHELL
            a,b = src[key][cur[key]:cur[key]+2]
            cur[key] += 2
            fabric[i:i+2,j:j+2] = [[a[0],a[1]],[b[2],a[2]]]
    if np.unique(fabric).size!=fabric.size or cur[_SHELL]!=len(src[_SHELL]):
        raise ValueError("R62 requires the R60 cloth layout")
    v = np.asarray(m._verts)
    grid = v[fabric]*1000.
    x,y,z = grid.transpose(2,0,1)
    az = np.arctan2(y,x-14.)
    radius = np.hypot(x-14.,y)
    tri = v[np.asarray(m._faces_by_mat[_SKIN])[:,:,0]-1]*1000.-[14.,0.,0.]
    skin = _outer(tri,az,z)
    t,h = np.meshgrid(np.linspace(-1.,1.,53),np.linspace(0.,1.,39))
    u = abs(t)
    # Darts arrive at different heights on the left and right cheek.
    # A tight inward return immediately below each fold gives a soft ledge.
    field = radius.copy()
    for _ in range(4):
        field[1:-1,1:-1] += .198*(
            np.diff(field[:,1:-1],n=2,axis=0)+np.diff(field[1:-1],n=2,axis=1))
    relief = np.zeros_like(field)
    valley = np.zeros_like(field)
    for i,at in enumerate((.263,.469,.691)):
        line = at+(.018-.016*i)*t+.033*np.sin(3.8*t+1.75*i)+(.066-.063*i)*u*u
        k = (h-line)*np.clip(1.24-.36*u,.8,1.24)
        trough = np.exp(-((k+.026)/.029)**2)
        relief += (2.83+.62*np.sin(t*4.51+2.3*i))*(np.exp(-((k-.023)/.041)**2)-trough)
        valley += trough
    relief *= .52+.27*u
    pinch = _ramp(u,.41,.91)
    crease = 1.21*np.sin(35.*h+8.3*t)+.82*np.sin(47.*h-9.3*t)
    relief += pinch*crease
    weight = _ramp(u,.995,.766)*_ramp(h,.022,.167)*_ramp(h,.972,.835)
    desired = field+relief-5.12*np.exp(-((h-.346)/.25)**2)*(1.-u**2)
    desired -= 2.85*np.exp(-((h-.687)/.11)**2)*_ramp(u,.76,.2)
    desired -= 2.06*pinch*(.5+.5*np.cos(5.*h+7.*t))
    # Follow the lips without acquiring a second outline at the binding.
    r = radius+weight*(np.maximum(skin+1.32,desired)-radius)
    # Relax the abrupt tip at the nose while keeping the cheek gathers.
    soften = _ramp(u[1:-1],.44,.13)*_ramp(h[1:-1],.18,.37)
    r[1:-1] += .176*soften*np.diff(r,n=2,axis=0)
    r = np.maximum(r,np.minimum(radius,skin+1.18))
    grid[:,:,0] = 14.+r*np.cos(az)
    grid[:,:,1] = r*np.sin(az)
    v[fabric] = grid*.001
    m._verts[:] = map(tuple,v.tolist())
    _normals(m,v,_SHELL)
    # The valley shares its vertices with the original shell. Tint the
    # single inward course for a trace of cloth occlusion on sunny days.
    score = np.zeros(len(v))
    score[fabric] = valley*weight
    dark = np.mean(score[src[_SHELL]],axis=1)>.731
    fs = m._faces_by_mat[_SHELL]
    m._faces_by_mat["r62_fold"] = [f for f,d in zip(fs,dark) if d]
    m._faces_by_mat[_SHELL] = [f for f,d in zip(fs,dark) if not d]


def _ears(m):
    # A shallow concha inside the helix, with a slightly fuller lower
    # rim. Preserve the over-ear elastic and both pre-existing eye orbits.
    v = np.asarray(m._verts)
    ids = np.unique(np.asarray(m._faces_by_mat[_SKIN])[:,:,0])-1
    x,y,z = v[ids].T*1000.
    a = _ramp(abs(y),69.25,77.5)*_ramp(z,93.,104.)*_ramp(z,158.,143.)
    helix = np.hypot((x-13.+.216*(z-120.))/15.4,(z-121.)/22.2)
    fold = 1.38*np.exp(-((helix-.795)/.186)**2)-1.69*np.exp(-(helix/.53)**2)
    v[ids,1] += .001*a*fold*np.sign(y)
    original = m._faces_by_mat[_SKIN]
    _normals(m,v,_SKIN)
    active = np.zeros(len(v),dtype=bool)
    active[ids] = abs(a*fold)>.015
    refit = m._faces_by_mat[_SKIN]
    for j in np.flatnonzero(~active[np.asarray(original)[:,:,0]-1].any(1)):
        refit[j] = original[j]
    m._verts[:] = map(tuple,v.tolist())


def finish_windhair(scene,folder):
    if scene.get("r62_windhair"):
        return
    root = Path(folder)
    actor = next(a for a in scene["props"] if a["id"]==_WHO)
    old = next(s for s in scene["custom_meshes"] if s["id"]==actor["mesh_id"])
    if old["id"]!="R60_Steps_head":
        raise ValueError("R62 requires the StepsFace head")
    m = MeshBuilder("R62_Steps_head")
    _retain(m,(root/old["obj_path"]).read_text("utf8"),Counter())
    _ears(m)
    _pleats(m)
    ring,levels = _crown(m)
    _locks(m,ring,levels)
    _finish_portrait(m)
    _compact(m)
    textures = _finish(scene,root)
    actor["material_overrides"].update(r14_hair_2="r62_scalp",r14_root_2="r62_under",
        r14_lock_2="r62_sweep",r18_night="r62_poplin",r60_piping="r62_hem")
    over = actor["material_overrides"]
    slots = set(m.materials_used)
    if not set(over)<=slots or not (slots|set(over.values()))<=scene["materials"].keys():
        raise ValueError("R62 head material binding")
    rel = "meshes/"+m.name+".obj"
    m.export_obj(root/rel)
    actor["mesh_id"] = m.name
    scene["custom_meshes"].append(dict(old,id=m.name,obj_path=rel,materials=m.materials_used))
    for key in ("r62_meshes","r09_import_normals"):
        scene.setdefault(key,[]).append(m.name)
    ref = next(c for c in scene["cameras"] if c["id"]=="StepsFace")
    e,n,h = actor["position_en_m"]
    look = actor["bearing_deg"]+39.
    a = radians(look)
    scene["cameras"].append(dict(ref,id="WindHair",focus_id=_WHO,
        position_en_m=[e+1.03*sin(a),n+1.03*cos(a),0.],height_above_surface_m=h+.151,
        bearing_deg=(look+180.)%360.,pitch_deg=-2.22,hfov_deg=43.7,
        description="White jacket, swept temple, mask binding and ear"))
    scene["r62_windhair"] = dict(actor=_WHO,meshes=[m.name],textures=textures)
