"""A west-crossing rider. Local X points forward, Y left; world distances in metres."""
from __future__ import annotations

from math import atan2, cos, degrees, hypot, pi, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r16_rider as rig, a1_r17_wheels as wheels
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

WB, RAD = rig.HALF_WB*2., wheels.RADIUS
S0 = 159.63
FPS, HALF = 24, 48
START, TURN = 23., 36.75


def _length(p):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]


def _pass(d,radius,limit):
    """Solve from the rear axle. The wheel in the fork takes the longer arc."""
    x0 = S0 if d==1 else S0+2*radius
    reach = 10.
    step = (158.84 if d==1 else 159.29)-x0
    y = np.linspace(-limit,limit,2001)
    u = np.clip((limit-abs(y))/reach,0.,1.)
    x = x0+step*u**3*(10.-15.*u+6.*u*u)
    slope = -np.sign(y)*step*30.*u*u*(1.-u)**2/reach
    theta = d*(pi/2-np.arctan(slope))
    a = np.linspace(0.,pi,801)[1:]
    theta = np.r_[theta,theta[-1]-a]
    rear = np.column_stack((np.r_[x,S0+radius-d*radius*np.cos(a)],
                            d*np.r_[y,limit+radius*np.sin(a)]))
    front = rear+WB*np.column_stack((np.cos(theta),np.sin(theta)))
    return _length(rear),_length(front),rear,theta


def _tracks():
    # Close both tyre rotations on a whole number of turns. Solve for the
    # U-turn radius and waiting distance jointly, without scaling tyre speed.
    def residual(pair):
        paths = [_pass(d,*pair) for d in (1,-1)]
        return np.array([sum(p[k][-1] for p in paths) for k in (0,1)])-tau*RAD*np.array([55.,57.])
    pair = np.array([1.34,16.7])
    for _ in range(5):
        b = residual(pair)
        jac = np.column_stack([(residual(pair+h)-b)*1.e5 for h in np.eye(2)*1.e-5])
        pair -= np.linalg.solve(jac,b)
    if np.max(abs(residual(pair)))>1.e-7:
        raise ValueError("R73 tread phase mismatch")
    return tuple(_pass(d,*pair) for d in (1,-1)),pair


def _ramp(x,width):
    u = np.clip(x/width,0.,1.)
    return width*u**3*(1.-.5*u)+np.maximum(x-width,0.)


def _route():
    paths,(radius,limit) = _tracks()
    result = []
    b0 = f0 = 0.
    for j,(back,front,xy,theta) in enumerate(paths):
        # Include the final duplicate transform only once, at the 96 s seam.
        t = np.arange(HALF*FPS+j)/FPS
        a,brake,stop = 1.72,2.2,1.55
        slow = 1.02
        peak = (back[2000]-slow*brake*.5)/(TURN-START-.5*(a+brake))
        end = TURN+(back[-1]-back[2000])/slow+stop*.5
        s = (peak*_ramp(t-START,a)+(slow-peak)*_ramp(t-TURN+brake,brake)
             -slow*_ramp(t-end+stop,stop))
        def at(v):
            return np.interp(s,back,v)
        heading = at(theta)
        steering = np.arctan(WB*at(np.gradient(theta,back)))
        opening = np.clip((s-back[2000]+.23)/.42,0.,1.)
        closing = np.clip((back[-1]-s)/.35,0.,1.)
        turn_angle = -atan2(WB,radius)
        zone = s>back[2000]-.23
        steering[s<1.e-8] = 0.
        steering[zone] = turn_angle*(opening*closing)[zone]
        result.append(np.column_stack((at(xy[:,0]),at(xy[:,1]),heading,steering,
                                        s+b0,at(front)+f0,t)))
        b0 += back[-1]
        f0 += front[-1]
    return np.vstack(result)

# The right foot stays on the running board. The other foot sweeps out over
# the edge before lowering. The mitts and bar share a pivot, each elbow is
# solved from the moving wrist, and the fork turns with the front tyre.
PITCH = -13.
AXIS = .363
UPPER, LOWER = .337, .294
NAMES = ("Rider", "Front", "Rear", "Fork", "Bar", "Thigh", "Shin", "Boot",
         "UpperL", "CuffL", "UpperR", "CuffR")


def _bend(root,tip,a,b,hint):
    v = tip-root
    vv = np.dot(v,v)
    depth = (a*a-b*b+vv)/(2*vv)
    h = hint-v*(np.dot(v,hint)/vv)
    return root+depth*v+h*((a*a-vv*depth*depth)/np.dot(h,h))**.5


def _grip(d):
    return .219-.016*d+.0075+.054


def _smooth(u):
    u = min(1.,max(0.,u))
    return u*u*(3.-2.*u)


def _pose(row):
    x,y,theta,steer,back,front,t = row
    # At the intersection the main and side road surfaces differ by 3 mm.
    def ground(r):
        return .018-.003*_smooth((abs(r)-13.96)/.08)
    base = radians(RJ_BRG)
    e = RJ_ORIGIN[0]+x*sin(base)+y*cos(base)
    n = RJ_ORIGIN[1]+x*cos(base)-y*sin(base)
    brg = RJ_BRG+degrees(theta)
    se,cn = sin(base+theta),cos(base+theta)
    zb,zf = ground(y),ground(y+sin(theta)*WB)
    grade = atan2(zf-zb,WB)
    z = (zb+zf)*.5
    ce,cnorth = e+WB*.5*se,n+WB*.5*cn
    def point(p):
        dx,l,h = p
        f = dx*cos(grade)-h*sin(grade)
        return ce+f*se-l*cn,cnorth+f*cn+l*se,z+dx*sin(grade)+h*cos(grade)

    def segment(a,b,sign=1):
        pa,pb = point(a),point(b)
        de,dn,dz = (u-v for u,v in zip(pb,pa))
        u,v = de*se+dn*cn,-de*cn+dn*se
        return [*pa,degrees(atan2(sign*hypot(u,v),-dz)),brg-degrees(atan2(sign*v,sign*u))]

    fw = [e+WB*se,n+WB*cn,zf+RAD]
    swivel = brg+degrees(steer)
    result = [[ce,cnorth,z,degrees(grade),brg],
              [*fw,-degrees(front/RAD),swivel],
              [e,n,zb+RAD,-degrees(back/RAD),brg],
              [*fw,degrees(grade),swivel],
              [*point((AXIS,0.,0.)),degrees(grade),swivel]]
    fold = _smooth((t-START+.06)/.73)*(1.-_smooth((t-41.39)/.79))
    hip = np.array([rig.HIP[0],.094,rig.HIP[2]])
    foot = np.array([-.109+.098*fold,.28-.194*_smooth((fold-.44)/.56),
                     .078+rig.TREAD*_smooth(fold/.67)+.026*sin(pi*fold)])
    knee = _bend(hip,foot,.435,.43,(1.,.12,0.))
    result.extend((segment(hip,knee),segment(knee,foot,-1),
                   [*point(foot),degrees(grade),brg-9.*(1.-fold)]))
    for d in (1,-1):
        shoulder = np.array([rig.HIP[0]-.453*sin(radians(PITCH)),.205*d,
                             rig.HIP[2]+.453*cos(radians(PITCH))])
        f,l = _grip(d)-.075-AXIS,.213*d
        # Undo grade after steering: UE applies component pitch before yaw,
        # so the cuff still meets the mitten on the sloped pavement seam.
        u = f*cos(grade)-1.026*sin(grade)
        v = f*sin(grade)+1.026*cos(grade)
        g = u*cos(steer)+l*sin(steer)
        wrist = np.array([AXIS+g*cos(grade)+v*sin(grade),l*cos(steer)-u*sin(steer),
                          v*cos(grade)-g*sin(grade)])
        elbow = _bend(shoulder,wrist,UPPER,LOWER,(0.,.71*d,-1.))
        result.extend((segment(shoulder,elbow),segment(elbow,wrist)))
    return result

def _hardware():
    """Reuse the R17 tyres and hubs; turn the mudguard and brake with the fork."""
    raw, body, fork, bars = (MeshBuilder() for _ in range(4))
    cycle = rig.cycle
    p = rig._Rolling(raw,(0.,0.),0.,90.)
    cycle._wheels(p,True,2)
    match = wheels._keys()
    def transfer(target,source,face,coords,mat):
        uv = tuple(source._uvs[t-1] for _,t,_ in face)
        target.add_triangle(*coords,rig.BODY if mat==cycle.COAT else mat,uvs=uv)
    for mat,faces in raw._faces_by_mat.items():
        for face in faces:
            coords = [(x+.054*min(1.,max(-1.,(x-.03)/.13)),y,z)
                      for x,y,z in (raw._verts[k-1] for k,_,_ in face)]
            key = mat,tuple(tuple(float(f"{v*100:.3f}") for v in p) for p in coords)
            if match[key]:
                match[key] -= 1
            elif min(v[0] for v in coords)>.25:
                transfer(fork,raw,face,[(x-WB*.5,y,z-RAD) for x,y,z in coords],mat)
            else:
                transfer(body,raw,face,coords,mat)
    if sum(match.values()):
        raise ValueError("Incompatible R17 tyre topology")

    # Short pillion backrest rather than an enclosed delivery trunk. Preserve
    # R16's spacing between the saddle, footboard and mitten contact points.
    raw = MeshBuilder()
    cycle._moped(rig._Rolling(raw,(0.,0.),0.,90.),4)
    controls = MeshBuilder()
    cycle._controls(rig._part(controls),4,.973)
    for mat,faces in raw._faces_by_mat.items():
        count = len(controls._faces_by_mat.get(mat,()))
        for j,face in enumerate(faces):
            coords = [raw._verts[k-1] for k,_,_ in face]
            if j<count or all(x>.1 and z>.84 for x,y,z in coords):
                q = [(x+.054-AXIS,y,z+.013) for x,y,z in coords]
                transfer(bars,raw,face,q,mat)
            else:
                q = [(x+.054*min(1.,max(-1.,(x-.03)/.13)),y,z) for x,y,z in coords]
                transfer(body,raw,face,q,mat)
    p = rig._part(bars)
    for d in (-1,1):
        rig._glove(p,d,_grip(d)-AXIS)
    p = rig._part(body)
    # Rear carrier rails and a reflective marker on the rear rest.
    for d in (-1,1):
        cycle._pipe(p,rig.BODY,[(-.71,d*.127,.688),(-.772,d*.134,.721),
                     (-.87,d*.145,.738),(-.907,d*.138,.703),(-.901,d*.097,.692)],.013,8)
    p.oval(cycle.RED,-.91,0.,.839,.009,.094,.021,12)
    blanket = MeshBuilder()
    rig._apron(rig._part(blanket))
    # On the support side leave a shorter draped skirt around the left knee.
    def hem(x,y,z):
        u = _smooth((y-.155)/.074)*_smooth((.84-z)/.23)
        return x,y+.027*u,z+.115*u
    blanket._verts[:] = [hem(*v) for v in blanket._verts]
    return body, fork, bars, blanket


def _finish(m):
    rig._smooth(m)
    rig.share_smooth_vertices(m)
    return m


def _sleeve(m,scale):
    for key in ("r14_skin_0","r14_nail_0"):
        m._faces_by_mat.pop(key,None)
    m._verts[:] = [(x*1.05,y*1.06,z*scale) for x,y,z in m._verts]
    def normal(x,y,z):
        x,y,z = x/1.05,y/1.06,z/scale
        k = hypot(x,y,z)
        return x/k,y/k,z/k
    m._normals[:] = [normal(*v) for v in m._normals]
    rig.share_smooth_vertices(m)
    return m


def _models():
    pieces = rig.human._parts(0,neck_fit=True)
    body,fork,bars,blanket = _hardware()
    torso,helmet = MeshBuilder(),MeshBuilder()
    rig._helmet(helmet)
    for m,origin,pitch in ((pieces["torso"],rig.HIP,PITCH),(_finish(helmet),rig.HIP,PITCH),
                           (_finish(body),(0.,0.,0.),0.),(_finish(blanket),(0.,0.,0.),0.)):
        rig.human._append(torso,m,origin,pitch)
    hip = rig.HIP[0],-.094,rig.HIP[2]
    knee = .123,-.151,.764
    ankle = -.011,-.086,rig.TREAD+.078
    rig._pose_limb(torso,pieces["thigh_r"],hip,knee,.435)
    rig._pose_limb(torso,pieces["shin_r"],knee,ankle,.43)
    rig.human._append(torso,pieces["shoe_r"],ankle)
    rig.share_smooth_vertices(torso)
    models = [torso,"R17_RiderWheel_F","R17_RiderWheel_B",_finish(fork),_finish(bars),
              pieces["thigh_l"],pieces["shin_l"],pieces["shoe_l"]]
    for side in ("_l","_r"):
        models.extend((_sleeve(pieces["upper"+side],UPPER/.305),
                       _sleeve(pieces["lower"+side],LOWER/.257)))
    return models


def _cloth(m):
    m["r73_tangerine"] = dict(m["r33_r12_parka"],texture_tint_linear=[1.06,.177,.037],
                               roughness=.665)
    m["r73_quilt"] = dict(m["r33_r12_parka"],texture_tint_linear=[.92,.85,.71],
                           roughness=.77,two_sided=True)
    m["r73_ivory"] = dict(m["r13_pearl"],base_color=[.906,.914,.892],roughness=.345)
    m["r73_liner"] = dict(m["r16_helmet"],base_color=[.79,.739,.63],roughness=.412)
    return {rig.NAVY:"r73_tangerine",rig.QUILT:"r73_quilt",rig.BODY:"r73_ivory",
            rig.HAT:"r73_liner"}


def finish_ebike(scene,folder):
    if scene.get("r73_ebike") or not scene.get("r72_crosspair"):
        return
    ids = ["R73_EBike_"+name for name in NAMES]
    route = _route()
    poses = np.asarray([_pose(row) for row in route])
    seam = poses[-1]-poses[0]
    seam[:,3:] = (seam[:,3:]+180.)%360.-180.
    if not np.isfinite(poses).all() or abs(seam).max()>1.e-6:
        raise ValueError("West crossing did not close")
    poses = poses.round(8).tolist()
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    attrs = {a["id"]:a for a in scene["props"]}
    if set(ids)&(specs.keys()|attrs.keys()):
        raise ValueError("West rider already registered")
    cloth = _cloth(scene["materials"])
    for uid,mesh,pose in zip(ids,_models(),poses[0]):
        if isinstance(mesh,str):
            spec = specs[mesh]
        else:
            rel = f"meshes/{uid}.obj"
            mesh.name = uid
            mesh.export_obj(Path(folder)/rel)
            spec = dict(id=uid,obj_path=rel,category="prop",materials=mesh.materials_used,
                        source="generated")
            scene["custom_meshes"].append(spec)
            for field in ("r73_meshes","r09_import_normals"):
                scene.setdefault(field,[]).append(uid)
        slots = spec["materials"]
        if not set(slots)<=scene["materials"].keys():
            raise ValueError("Missing R73 fabric or scooter material on "+uid)
        overrides = {k:cloth[k] for k in slots if k in cloth}
        template = attrs["R16_Commuter_00"]
        scene["props"].append(dict(template,id=uid,mesh_id=spec["id"],material=slots[0],
                                   material_overrides=overrides,position_en_m=pose[:3],
                                   pitch_deg=pose[3],bearing_deg=pose[4],tags=["R73_EBike"]))
    scene["r73_ebike"] = dict(ids=ids,wheels=ids[1:3],period_s=2.*HALF,fps=FPS,poses=poses,
                             wheelbase_m=WB,radius_m=RAD,departure_s=START,
                             turn_s=TURN,estimated=True)
