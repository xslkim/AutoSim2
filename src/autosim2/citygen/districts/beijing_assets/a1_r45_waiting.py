"""R45. The three stationary passengers at the Rongjing bus shelter.

Preserve the baked R30 head axes, actor identifiers, seat, feet, and motion
tables. Only the meshes belonging to the three shelter roles are replaced.
Millimetres in actor space unless stated otherwise. No external artwork.
"""
from collections import Counter
from math import atan2, cos, hypot, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r29_portrait import _compact, _skin, _hair, _eyes, CENTRES, EYE_X, EYE_Z
from .a1_r35_portraits import _profile
from .a1_r40_faces import _surface

_SCREEN = "r14_screen"
_CASE = "r12_outsole"
_METAL = "metal_silver_clad"
_ROLES = {"Bench":(2,"Steps"),"Wait_14":(1,"Companion"),"Wait_15":(0,"North")}


def _rotation(pitch, yaw=0.):
    c,s = cos(pitch),sin(pitch)
    a,b = cos(yaw),sin(yaw)
    return np.array([[c*a,c*b,s],[-b,a,0.],[-s*a,-s*b,c]])


def _sweep(m, slot, points, radii, basis=(1.,0.,0.), steps=12):
    """Oval cross-sections normal to the curved centre of a joint."""
    points = np.asarray(points,float)
    direction = _unit(np.gradient(points,axis=0))
    x = np.asarray(basis)
    a = tau*np.arange(steps)/steps
    rings = []
    for p,t,r in zip(points,direction,radii):
        x = x-t*(t@x)
        x /= np.linalg.norm(x)
        y = np.cross(t,x)
        u,v = (r,r) if np.isscalar(r) else r
        rings.append(p+u*np.cos(a)[:,None]*x+v*np.sin(a)[:,None]*y)
    grid = np.asarray(rings)
    n = _unit(np.cross(np.roll(grid,-1,1)-np.roll(grid,1,1),
                       np.gradient(grid,axis=0)).reshape(-1,3))
    vi,ni,ti = len(m._verts)+1,len(m._normals)+1,len(m._uvs)+1
    m._verts.extend(map(tuple,(grid.reshape(-1,3)*.001).tolist()))
    m._normals.extend(map(tuple,n.tolist()))
    m._uvs.extend((j/steps,i/(len(grid)-1))
                  for i in range(len(grid)) for j in range(steps+1))
    def at(i,j):
        k = steps*i+j%steps
        return vi+k,ti+(steps+1)*i+j,ni+k
    for i in range(len(grid)-1):
        for j in range(steps):
            a,b,c,d = at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)
            m._faces_by_mat[slot].extend(((a,b,c),(a,c,d)))
    for i in (0,-1):
        for j in range(steps):
            m.add_triangle(*(tuple(p*.001) for p in (points[i],grid[i,j-1],grid[i,j])),
                           slot,flip=i==0,uv_scale_m=.11)


def _device(m, role, style):
    """Keep the cuff sockets; replace relaxed hanging fingers with a grip."""
    bench = role=="Bench"
    hands = 2 if bench else 1
    skin, nail = f"r14_skin_{style}", f"r14_nail_{style}"
    palm = m._faces_by_mat[skin]
    if len(palm)!=2000 or len(m._faces_by_mat[nail])!=640:
        raise ValueError("R45 requires two R14 hands")
    wrist = np.asarray([m._verts[palm[1000*i+198][0][0]-1] for i in range(hands)])*1000.
    del palm[:1000*hands]
    del m._faces_by_mat[nail][:320*hands]
    # Replace precisely the phone box, never the near shoe rubber.
    first = 348 if bench else 1404
    case = m._faces_by_mat[_CASE]
    ids = np.unique(np.asarray(case[first:first+12])[:,:,0])-1
    old = np.asarray(m._verts)[ids]*1000.
    if len(m._faces_by_mat[_SCREEN])!=12 or np.ptp(old[:,2])<120.:
        raise ValueError("Changed device ordering in "+role)
    del case[first:first+12]
    m._faces_by_mat[_SCREEN].clear()

    centre = np.array([479.,0.,922.] if bench else [344.,60.,1325.])
    mat = _rotation(radians(-25. if bench else -23.),radians(0. if bench else 9.))
    def world(p):
        return np.asarray(p)@mat+centre
    # Screen toward wearer, rounded dark bumper, camera glass to the street.
    width = 38. if bench else 35.5
    def slab(x0,x1,w,h,r,key):
        rings = []
        for x in (x0,x1):
            ring = []
            for i,(y,z) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for a in np.linspace(i*tau/4.,(i+1)*tau/4.,5):
                    ring.append(tuple(world((x,y*(w-r)+r*cos(a),z*(h-r)+r*sin(a)))*.001))
            rings.append(ring)
        m.add_loft(rings,key,cap_start=True,cap_end=True)
    slab(-5.,5.,width,74.,7.4,_CASE)
    slab(-5.55,-4.8,width-2.4,70.,5.8,_SCREEN)
    for y in (width-11.,width-23.):
        path = world([[4.,y,61.],[6.4,y,61.],[6.9,y,61.]])
        _sweep(m,_METAL,path,[5.6,5.5,4.9],mat[1],14)
        _sweep(m,_SCREEN,world([[6.74,y,61.],[7.1,y,61.]]),[4.1,4.],mat[1],14)

    for j,root in enumerate(wrist):
        side = 1 if j==0 else -1
        # Use the two hands at different heights on the larger handset.
        lift = (-14. if side>0 else 6.) if bench else -10.
        def grip(points):
            return world([(x,side*y,z+lift) for x,y,z in points])
        heel = grip([(-1.,width+30.,-55.)])[0]
        web = grip([(1.,width+26.,-30.),(5.,width+24.,-12.),
                    (6.,width+22.,2.),(7.,width+20.,10.)])
        path = np.vstack((root,root*.45+heel*.55,heel,web))
        _sweep(m,skin,path,[(23.,26.),(20.,25.),(19.,26.),(18.,23.),
                            (17.,22.),(15.,18.),(11.,13.)],mat[0],18)
        # The fingertips curl over the case back; each pad bears on the
        # case without entering the screen. Opposed fingers stop short.
        for k in range(4):
            z = 4.-k*15.1
            tip = ((9.,8.,12.,19.) if bench else (-8.,-12.,-8.,2.))[k]
            rise = (12.,8.6,6.7,4.4)[k]*(1. if bench else 1.52)
            r = (8.05,8.15,7.37,6.61)[k]
            paths = [(7.,width+23.,z-1.),(10.,width+13.,z+1.),
                     (15.,width+6.,z+3.),(15.8,width-2.,z+rise*.46),
                     (14.8,(width+tip)*.5,z+rise*.84),(12.65,tip+4.,z+rise),(9.98,tip,z+rise-.9)]
            fingers = grip(paths)
            z += rise
            _sweep(m,skin,fingers,[r*1.12,r,r*.98,r*.93,r*.9,6.49,3.1],mat[0])
            edge = grip([(17.3,tip+3.,z-.85),(19.1,tip+6.,z),(20.,tip+10.,z-1.1)])
            _sweep(m,nail,edge,[(.56,2.8),(.83,4.1),(.51,3.6)],mat[0],8)
        touch = 1. if side>0 else 5.
        thumb = grip([(-6.,width+25.,-32.),(-14.,width+16.,-25.),
                      (-16.,width+6.,-14.),(-16.,width-4.,-7.),
                      (-14.4,width-14.,touch),(-12.6,width-20.,touch+4.)])
        _sweep(m,skin,thumb,[14.,13.,10.,9.5,8.72,6.],mat[0],14)
    # Aim at the upper part of the actual display.
    return world((-5.5,0.,42.))


def _portrait(m,record,style,look,target):
    """Refine each original face in its untilted local frame, then restore it."""
    role = record["role"]
    a = {"Bench":-.33-radians(12.),"Wait_14":-.33,"Wait_15":0.}[role]
    turn = _rotation(a)
    nod = radians({"Bench":-3.7,"Wait_14":-6.3,"Wait_15":0.}[role])
    final = _rotation(a+nod)
    # R30's neck pivot is 10 mm higher in the cage than R29's walking rig.
    shift = np.array([0.,0.,.010])
    m._verts[:] = map(tuple,(np.asarray(m._verts)@turn.T+shift).tolist())
    m._normals[:] = map(tuple,(np.asarray(m._normals)@turn.T).tolist())
    key = "r14_face_"+str(style)
    cage = _skin(m,style,look)
    _hair(m,style,look,cage)
    _profile(m,style,look)
    if style!=2:
        _surface(m,key,look)
    eye = f"r29_eyes_{style}"
    _eyes(m,style,look)
    # Fit each iris independently to the real screen in the rest pose.
    # All four original R36 eye actors and the R30 head channels are intact.
    if target is not None:
        target = (target*.001-record["pivot_local_m"])@final.T+shift
    for face in m._faces_by_mat[eye]:
        for vi,ti,_ in face:
            x,y,z = m._verts[vi-1]
            side = np.sign(y)
            centre = np.array([EYE_X,side*CENTRES[style],EYE_Z])
            gaze = (target-centre) if target is not None else np.array([1.,-.080,-.045])
            fwd = gaze/np.linalg.norm(gaze)
            left = np.cross([0.,0.,1.],fwd)
            left /= np.linalg.norm(left)
            p = np.array([x,y,z])-centre
            m._uvs[ti-1] = (.5-.25*side+side*(p@left)/.068,
                            .5+p@np.cross(fwd,left)/.034)
    _compact(m)
    # Lower the static lid margin a little for the downward fixation.
    pts = np.asarray(m._verts)
    f = np.asarray(m._faces_by_mat[key])[:,:,0]-1
    ids = np.unique(f)
    x,y,z = pts[ids].T
    if target is not None:
        spread = np.exp(-((abs(y)-CENTRES[style])/.0108)**4)
        lift = _ramp(x,.096,.105)*np.exp(-((z-EYE_Z-.0036)/.0045)**2)*spread
        pts[ids,2] -= .00084*lift
    # A relaxed cheek and narrow lip roll distinguish the three passengers.
    d = abs(y)
    plane = np.exp(-((d-.038)/.016)**2-((z-.112)/.014)**2)
    cheek = _ramp(x,.064,.094)*plane
    pts[ids,0] += (.0012,.0016,.00075)[style]*cheek
    seam = (.0689,.0779,.0691)[style]
    pts[ids,2] -= (z-seam)*.43*np.exp(-((z-seam)/.0043)**2)*_ramp(x,.087,.101)*_ramp(d,.026,.018)
    _normals(m,pts,key)
    m._verts[:] = map(tuple,((pts-shift)@final).tolist())
    m._normals[:] = map(tuple,(np.asarray(m._normals)@final).tolist())
    return eye


def _normals(m,pts,slot):
    refs = np.asarray(m._faces_by_mat[slot])-1
    ids,inv = np.unique(refs[:,:,0],return_inverse=True)
    indices = inv.reshape(-1,3)
    a,b,c = pts[refs[:,:,0]].transpose(1,0,2)
    areas = np.cross(b-a,c-a)
    avg = np.zeros((len(ids),3))
    for i in range(3):
        np.add.at(avg,indices[:,i],areas)
    normals = _unit(avg)
    normals[np.linalg.norm(normals,axis=1)<.5] = [0.,0.,1.]
    refs[:,:,2] = len(m._normals)+indices
    m._normals.extend(map(tuple,normals.tolist()))
    m._faces_by_mat[slot] = [tuple(map(tuple,g)) for g in (refs+1).tolist()]


def _arms(bench,style,hip,pitch):
    for d in (1,-1):
        shoulder = np.array([-453.*sin(pitch),d*207.,hip+453.*cos(pitch)])
        if bench:
            elbow = np.array([223.,203.*d,748.-12.*d])
            wrist = np.array([466.,42.*d,855.-15.*d])
            def span(a,b,length):
                x,y,z = b-a
                return a,_rotation(atan2(hypot(x,y),-z),atan2(y,x)),length/np.linalg.norm(b-a)
            yield span(shoulder,elbow,305.)
            yield span(elbow,wrist,324.)
        else:
            a,b,c = ((15,119,-25) if d==1 and style==1 else
                     (-8,141,23) if d==-1 and style==0 else (-5,7,0))
            matrix = _rotation(radians(a))
            yield shoulder,matrix,1.
            yield shoulder+np.array([0.,0.,-305.])@matrix,_rotation(radians(b),radians(c)),1.


def _coat(m,actor,role,style,mats):
    """Unpose each sleeve for cylindrical cutting, retaining its exact sockets."""
    bench = role=="Bench"
    pitch = radians(-12.) if bench else 0.
    hip = 574. if bench else 78.+865.*cos(radians(12.))
    positions = [(np.array([0.,0.,hip]),_rotation(pitch),1.)]
    positions.extend(_arms(bench,style,hip,pitch))
    old = ("r12_parka","r12_wool","r18_slate")[style]
    tint = np.asarray(mats[actor["material_overrides"][old]]["texture_tint_linear"])
    keys = ["r45_"+role+"_"+s for s in ("coat","arms")]
    for i,key in enumerate(keys):
        fabric = (("r41_wool_r33_R14_Walk_00_coat","r41_overcoat_r33_R14_Walk_00_coat")
                  if style==1 else ("r41_jacket_r33_r12_parka_chest","r41_sleeve_r33_r12_parka"))
        mats[key] = dict(mats[fabric[i]],texture_tint_linear=list(tint*(1.-i*.097)))
    faces = m._faces_by_mat[old]
    size = (4672,4832,4800)[style]
    if len(faces)!=size+7952:
        raise ValueError("R45 sleeve order changed in "+role)
    actor["material_overrides"][old] = keys[0]
    pts = np.asarray(m._verts)*1000.
    pieces = (size,2240,1736,2240,1736)
    out = []
    off = 0
    for i,(origin,axes,dist) in enumerate(positions):
        refs = np.asarray(faces[off:off+pieces[i]])-1
        off += pieces[i]
        ids,inv = np.unique(refs[:,:,0],return_inverse=True)
        local = (pts[ids]-origin)@axes.T
        x,y,z = local.T
        if i:
            h = z*dist-(305. if i%2==0 else 0.)
            side = 1. if i<3 else -1.
            angle = np.arctan2(y-side*(37.-32.*_ramp(h,-218.,-43.)),x)
            v = (h+620.)/702.
            free = _ramp(h,-537.,-471.)*_ramp(h,-48.,-109.)*_ramp(abs(h+305.),31.,62.)
            fold = np.sin(angle*3.1+.061*h+side)
            r = (2.8*fold+1.7*np.sin(angle*4.-.119*h))*free*_ramp(side*y,20.,54.)
        else:
            angle = np.arctan2(y,x)
            v = (z+72.)/668.
            free = _ramp(z,20.,63.)*_ramp(z,420.,342.)*_ramp(abs(y),20.,73.)
            crease = z-268.+.41*abs(y)+6.*np.sin(y*.051)
            r = (3.4*np.sin(.028*z+angle*7.)-5.6*np.exp(-(crease/12.)**2))*free
            if style!=1:
                t = (z-16.+15.*np.sin(angle)**2+3.*np.sin(3.*angle+.029*z)+38.)%76.-38.
                r += (2.24-8.35*np.exp(-(t/10.)**2))*free
        local[:,0] += r*np.cos(angle)
        local[:,1] += r*np.sin(angle)
        pts[ids] = local@axes+origin
        xyz = local[inv.reshape(-1,3)]
        u = (.5+angle/tau)[inv.reshape(-1,3)]
        u += (np.ptp(u,axis=1)>.5)[:,None]&(u<.5)
        uv = np.stack((u,v[inv.reshape(-1,3)]),axis=2)
        flat = np.ptp(uv[:,:,1],axis=1)<.00001
        uv[flat] += .00053*xyz[flat,:,:2]
        chart,index = np.unique(uv.reshape(-1,2).round(6),axis=0,return_inverse=True)
        refs[:,:,1] = len(m._uvs)+index.reshape(-1,3)
        m._uvs.extend(map(tuple,chart.tolist()))
        out.extend(tuple(map(tuple,g)) for g in (refs+1).tolist())
    m._faces_by_mat[old] = out[:size]
    m._faces_by_mat[keys[1]] = out[size:]
    m._verts[:] = map(tuple,(pts*.001).tolist())
    _normals(m,pts,old)
    _normals(m,pts,keys[1])


def finish_waiting(scene,folder):
    if scene.get("r45_waiting"):
        return
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    mats = scene["materials"]
    updated = []
    for w in scene["r30_waiters"]:
        role = w["role"]
        if role not in _ROLES:
            continue
        style,look = _ROLES[role]
        target = None
        for part in ("body","head"):
            actor = actors[w[part+"_id"]]
            source = specs[actor["mesh_id"]]
            if source["id"]!="R30_"+role+"_"+part:
                raise ValueError("Unexpected passenger source on "+role)
            mid = "R45_"+role+"_"+part
            m = MeshBuilder(mid)
            _retain(m,(root/source["obj_path"]).read_text("utf8"),Counter())
            overrides = actor["material_overrides"]
            if part=="body":
                _coat(m,actor,role,style,mats)
                if role!="Wait_15":
                    target = _device(m,role,style)
            else:
                eye = _portrait(m,w,style,look,target)
                overrides["r14_face_"+str(style)] = "r40_"+look.lower()+"_skin"
                overrides[eye] = "r40_"+look.lower()+"_cornea"
                overrides["r14_hair_"+str(style)] = ("r35_r16_alt_hair_1" if style==1 else "r35_r14_hair_"+str(style))
            _compact(m)
            if (not set(m.materials_used)<=mats.keys() or not set(overrides)<=set(m.materials_used)
                    or not set(overrides.values())<=mats.keys()):
                raise ValueError("Passenger material binding failed: "+role)
            rel = f"meshes/{mid}.obj"
            m.export_obj(root/rel)
            scene["custom_meshes"].append(dict(source,id=mid,obj_path=rel,materials=m.materials_used))
            actor["mesh_id"] = mid
            for group in ("r45_meshes","r09_import_normals"):
                scene.setdefault(group,[]).append(mid)
            updated.append(mid)
    if len(updated)!=6:
        raise ValueError("Expected the original three R30 passengers")
    cam = next(c for c in scene["cameras"] if c["id"]=="BusStop")
    if any(c["id"]=="ShelterLife" for c in scene["cameras"]):
        raise ValueError("ShelterLife is reserved for the R45 passenger pair")
    scene["cameras"].append(dict(cam,id="ShelterLife",
        position_en_m=[1.53,-6.14,0.],height_above_surface_m=1.58,
        bearing_deg=146.5,pitch_deg=-3.4,hfov_deg=37.8,
        description="Passenger grips and attention at the shelter, rest pose"))
    scene["r45_waiting"] = updated
