"""Refit the A1 Steps walker from the loose neck return to the zipper pull.

All measurements here are in the existing torso's local millimetres. Only
the torso is replaced. The existing hood, sling, bag, jacket hem and sleeve
joints are retained. Nothing is keyed in world or camera space.
"""
from collections import Counter
from math import tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r29_portrait import _compact
from .a1_r45_waiting import _normals
from .a1_r46_eyewear import _tube
from .a1_r50_coat import _roll

_ID = "R08_Walk_03_torso"
_SHELL = "r65_storm_shell"
_HEM = "r65_storm_binding"
_RIB = "r65_storm_rib"
_LINER = "r65_storm_inner"
_CORD = "r65_storm_cord"
_METAL = "r65_storm_nickel"
_CLIP = "r65_storm_resin"
_TEETH = "r65_storm_coil"


def _materials(mats):
    for name,parent,tone in (
        (_SHELL,"r50_flap",(.244,.292,.299)),
        (_HEM,"r50_binding",(.095,.127,.152)),
        (_RIB,"r50_rib",(.234,.214,.189)),
        (_LINER,"r50_lining",(.077,.091,.108)),
        (_CORD,"r33_r12_canvas",(.572,.582,.526)),
    ):
        mats[name] = dict(mats[parent],texture_tint_linear=list(tone))
    for name,tone,metal,rough in (
        (_METAL,(.342,.354,.344),.704,.37),
        (_CLIP,(.037,.048,.054),.04,.57),
        (_TEETH,(.104,.124,.126),.09,.45),
    ):
        mats[name] = dict(mats["r13_graphite"],base_color=list(tone),
                          metallic=metal,roughness=rough)


def _unpick(m):
    # Each range is an entire old part, not a cut through the fabric.
    face = m._faces_by_mat
    spec = {"r12_canvas":912,"r12_outsole":1704,"metal_silver_clad":660,
            "r18_slate":4808,"r12_webbing":5562}
    if any(len(face[k])!=count for k,count in spec.items()):
        raise ValueError("Expected the R43 Steps torso")
    teeth = np.asarray(face["metal_silver_clad"][:576])[:,:,0]-1
    line = np.asarray(m._verts)[teeth].reshape(48,-1,3).mean(1)*1000.
    if np.diff(line[:,2]).min()<=0.:
        raise ValueError("R43 zipper chart changed")
    del face["metal_silver_clad"][:612]
    del face["r12_canvas"][816:]
    del face["r12_outsole"][:48]
    del face["r18_slate"][1240:2008]
    del face["r12_webbing"][760:1778]
    for key in (_SHELL,_HEM,_RIB,_LINER,_CORD,_METAL,_CLIP,_TEETH):
        face[key] = []
    # Tuck the old shoulder return and facing under the open collar.
    p = np.asarray(m._verts)
    ids = np.unique(np.asarray(face["r18_slate"][:1240])[:,:,0])-1
    fall = _ramp(p[ids,2],.427,.487)
    near = _ramp(abs(p[ids,1]),.109,.052)
    p[ids,0] *= 1.-.23*fall*near
    p[ids,1] *= 1.-.18*fall*near
    p[ids,2] -= .009*fall*near
    for slot in ("r12_canvas","ped_cloth_dark"):
        ids = np.unique(np.asarray(face[slot])[:,:,0])-1
        fall = _ramp(p[ids,2],.432,.487)
        p[ids,0] -= .036*fall
        p[ids,2] -= .019*fall
    _normals(m,p,"r18_slate")
    m._verts = list(map(tuple,p.tolist()))
    return line


def _collar(m):
    """A curved shoulder return, folded edge and separate inner jersey."""
    a = np.arange(112)*tau/112.
    x,y = np.cos(a),np.sin(a)
    f = np.maximum(x,0.)
    high = 529.-22.*x-21.*f**5+7.5*y+4.6*np.sin(3.*a+.61)
    high += 3.1*np.sin(6.*a-.42)+2.*np.cos(11.*a+.73)
    throat = np.exp(-(y/.32)**2)*f
    high -= 8.*throat
    base = 432.+3.*x-4.*y
    rows = []
    for q,rx,ry in (
        (0.,100.,103.),(.08,111.,108.),(.19,118.,110.),(.28,120.,112.),
        (.35,118.,112.),(.46,120.,115.),(.56,119.,113.),(.63,116.,112.),
        (.69,115.,108.),(.78,116.,108.),(.88,115.,102.),(.95,111.,98.),
        (.984,106.,96.),(1.,101.,92.),(.98,95.,89.),(.91,90.,87.),
        (.79,86.,84.),(.61,83.,82.),(.37,79.,77.),(.17,74.,69.),
    ):
        # Gathering at the drawstring channel, compressed toward one shoulder.
        fold = 2.34*np.sin(4.*a+6.4*q)+1.72*np.cos(7.*a-3.4*q)
        fold += 1.16*np.sin(15.*a+1.6*q)+.66*np.sin(26.*a+2.*q)
        crease = np.exp(-((abs(y)-.47-.043*np.sin(6.*q))/.044)**2)
        fold -= 3.2*crease*f**2
        fold += 3.8*y*np.sin(4.*q)+3.*f**5
        height = base+(high-base)*q+1.61*y*np.sin(9.*a+3.11*q)
        rows.append(np.stack(((rx+fold)*x-4.+2.4*y,(ry+fold)*y,height),axis=1))
    grid = np.asarray(rows)
    _roll(m,grid,[_SHELL]*12+[_HEM]*2+[_LINER]*5,2.4)
    _tube(m,_HEM,grid[12],(1.27,1.31),axis=(0.,0.,1.),loop=True)
    # A separate rib-knit underlayer covers the neck opening at the base.
    neck = []
    for z,rx,ry in (
        (456.,88.,83.),(474.,93.,84.),(486.,89.,82.),(491.,91.,83.),
        (497.,93.,85.),(502.,91.,84.),(507.,84.,79.),(511.,83.,77.),
        (515.,84.,76.),(522.,80.,72.),(526.,76.,69.),(528.,69.,63.),
        (524.,63.,59.),(516.,59.,55.),(505.,57.,52.),(487.,45.,42.),
    ):
        t = _ramp(z,467.,525.)
        ripple = 1.7*np.cos(6.*a-.15*z)+1.2*np.sin(3.*a-.07*z)
        dip = -13.*f**3+4.*np.sin(2.*a+.49)+2.4*y
        neck.append(np.stack(((rx+ripple)*x,(ry+ripple)*y,z+t*dip),axis=1))
    _roll(m,np.asarray(neck),[_RIB]*(len(neck)-1),1.7)
    return grid


def _curve(points,steps=7):
    """Interpolate through support points with a continuous first derivative."""
    pts = np.asarray(points,float)
    deriv = np.gradient(pts,axis=0)
    t = np.arange(steps)[None,:,None]/steps
    q = t*t*(3.-2.*t)
    a,b = pts[:-1,None],pts[1:,None]
    v,w = deriv[:-1,None],deriv[1:,None]
    c = a+(b-a)*q+v*t*(1.-t)**2-w*t*t*(1.-t)
    return np.vstack((c.reshape(-1,3),pts[-1]))


def _cords(m,grid):
    for d in (-1,1):
        station = d*8
        anchor = grid[8,station]
        normal = np.array([.90,d*.436,0.])
        eye = anchor+normal*1.35
        # Stitch a fabric foot under a crimped eyelet. Carry both laces
        # forward, riding over the diagonal sling only on the left side.
        _tube(m,_HEM,[eye-normal*3.,eye,eye+normal*1.1],
              [(9.3,8.7),(10.,9.4),(9.1,8.9)],axis=(0.,0.,1.))
        _tube(m,_METAL,[eye+.55*normal,eye+2.*normal,eye+2.74*normal],
              [(6.,6.),(6.8,6.8),(6.2,6.2)],axis=(0.,0.,1.))
        _tube(m,_CLIP,[eye+2.5*normal,eye+3.07*normal],(4.61,4.61),axis=(0.,0.,1.))
        if d<0:
            guide = [(133.,-57.,425.),(136.,-59.,393.),(142.8,-58.,365.),
                     (144.3,-55.,341.),(144.,-56.,320.),(145.,-54.,305.)]
        else:
            guide = [(136.,58.,430.),(142.,56.,407.),(150.5,52.,381.),
                     (157.,49.,360.),(157.9,46.,348.),(156.3,46.,334.)]
        points = np.asarray([eye+normal*2.3,eye+normal*12.+[0.,0.,-4.],*guide])
        for _ in range(3):
            q = .75*points[:-1]+.25*points[1:]
            r = .25*points[:-1]+.75*points[1:]
            points = np.vstack((points[0],np.stack((q,r),axis=1).reshape(-1,3),points[-1]))
        _tube(m,_CORD,points,(3.12,3.12),axis=(0.,1.,0.))
        tip = points[-1]
        v = _unit((tip-points[-3])[None])[0]
        _tube(m,_CLIP,[tip+v*u for u in (-5.,-3.6,3.,9.,12.,13.5)],
              [(3.7,3.7),(4.,4.),(4.1,4.1),(4.,4.),(3.6,3.6),(2.7,2.7)],axis=(0.,1.,0.))
        _tube(m,_METAL,[tip+v*u for u in (-1.,.63)],(4.18,4.18),axis=(0.,1.,0.))


def _zip(m,line):
    # The old slider was embedded behind the collar. Move it to the high
    # point of the exposed facing. Stagger the interlocking nylon coils.
    centre = _curve(line[:43],5)
    for side in (-1.,1.):
        path = centre+np.array([.46,1.79*side,0.])
        path[:,1] += .35*np.sin(path[:,2]*tau/6.4)
        _tube(m,_TEETH,path,(1.12,1.44))
    path = [(130.,2.,414.),(132.,2.,417.),(132.,2.,430.),(129.,2.,433.)]
    _tube(m,_METAL,path,[(2.,5.),(4.,7.),(4.3,6.4),(2.,5.)])
    arc = _curve([(133.,2.,429.),(138.,2.,427.),(139.,2.,420.),(134.,2.,416.)],4)
    _tube(m,_CLIP,arc,(1.82,1.82),axis=(0.,1.,0.))
    t = np.arange(32)*tau/32.
    loop = np.stack((140.-2.1*np.cos(t),5.6*np.sin(t),413.+9.6*np.cos(t)),axis=1)
    _tube(m,_METAL,loop,(1.59,1.5),loop=True)
    _tube(m,_HEM,_curve([(142.,-1.,405.),(143.,-1.,400.),(144.,-5.,382.),
                         (145.,-6.,374.)]),(1.86,4.27))


def _slider(m):
    """Form the ladder lock around the diagonal tape, including its twist."""
    refs = np.asarray(m._faces_by_mat["r12_webbing"][:752:2])[:,0,0]-1
    tape = np.asarray(m._verts)[refs].reshape(-1,4,3)*1000.
    c = tape.mean(1)
    centre = int(np.argmin(np.linalg.norm(c-[145.,-49.,262.],axis=1)))
    station = np.r_[0.,np.linalg.norm(np.diff(c,axis=0),axis=1).cumsum()]
    station -= station[centre]
    # Average the two plies on each long edge. The high side follows the
    # chest under both ends of the slider without cutting into the sling.
    lhs = (tape[:,0]+tape[:,3])*.5
    rhs = (tape[:,1]+tape[:,2])*.5
    width = np.linalg.norm(rhs[centre]-lhs[centre])
    if not 23.<width<48.:
        raise ValueError("Unexpected Steps strap width")
    def on(u,v,lift):
        def sample(path):
            return np.column_stack([np.interp(v,station,col) for col in path.T])
        edge = _unit(sample(rhs)-sample(lhs))
        tangent = _unit(sample(np.gradient(c,axis=0)))
        n = _unit(np.cross(tangent,edge))
        n *= np.sign(n[:,:1])
        return sample(c)+u[:,None]*edge+lift*n
    t = tau*np.arange(56)/56.
    x,y = np.cos(t),np.sin(t)
    r = (abs(x)**3.87+abs(y)**3.87)**(-1./3.87)
    a,b = x*r*(width*.5+2.7),y*r*15.7
    _tube(m,_CLIP,on(a,b,4.8),(2.45,2.67),loop=True)
    u = np.linspace(-width*.5-2.3,width*.5+2.3,13)
    _tube(m,_METAL,on(u,.09*u,4.9),(2.29,2.35))
    _tube(m,_CLIP,on(.61*u,.055*u,4.9),(2.92,2.95))


def _hood_normals(m):
    """Separate the corner normal at the old hood's tight return."""
    faces = m._faces_by_mat["r12_webbing"]
    ids,_,normals = (np.asarray(faces)-1).transpose(2,0,1)
    a,b,c = np.asarray(m._verts)[ids].transpose(1,0,2)
    surface = _unit(np.cross(b-a,c-a))
    n = np.asarray(m._normals)[normals]
    for i in np.flatnonzero((surface*n.mean(1)).sum(1)<.04):
        first = len(m._normals)+1
        m._normals.extend(map(tuple,_unit(surface[i]+.61*n[i]).tolist()))
        faces[i] = tuple((v,t,first+j) for j,(v,t,_) in enumerate(faces[i]))


def finish_crowdclose(scene,folder):
    if scene.get("r65_crowdclose"):
        return
    root = Path(folder)
    actor = next(a for a in scene["props"] if a["id"]==_ID)
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    src = specs[actor["mesh_id"]]
    key = "R65_Steps_torso"
    if src["id"]!="R43_Steps_torso" or key in specs:
        raise ValueError("R65 expects the original R43 parka")
    _materials(scene["materials"])
    m = MeshBuilder(key)
    _retain(m,(root/src["obj_path"]).read_text("utf8"),Counter())
    line = _unpick(m)
    _cords(m,_collar(m))
    _zip(m,line)
    _slider(m)
    _hood_normals(m)
    _compact(m)
    slots = m.materials_used
    mapping = actor["material_overrides"]
    if not (set(mapping)<=set(slots) and (set(slots)|set(mapping.values()))<=scene["materials"].keys()):
        raise ValueError("R65 parka materials")
    rel = "meshes/"+key+".obj"
    m.export_obj(root/rel)
    scene["custom_meshes"].append(dict(src,id=key,obj_path=rel,materials=slots))
    actor["mesh_id"] = key
    for group in ("r65_meshes","r09_import_normals"):
        scene.setdefault(group,[]).append(key)
    ref = next(c for c in scene["cameras"] if c["id"]=="StepsFace")
    e,n,z = actor["position_en_m"]
    yaw = actor["bearing_deg"]-18.
    angle = np.deg2rad(yaw)
    scene["cameras"].append(dict(ref,id="CrowdDetail",focus_id=actor["id"],
        position_en_m=[float(e+1.46*np.sin(angle)),float(n+1.46*np.cos(angle)),0.],
        bearing_deg=(yaw+180.)%360.,pitch_deg=-5.1,hfov_deg=37.,
        height_above_surface_m=z+.49,description="Light parka, collar, drawcords and diagonal bag strap"))
    scene["r65_crowdclose"] = [key]
