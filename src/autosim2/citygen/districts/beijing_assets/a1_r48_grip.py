"""R48. Refit the phone grips and attention of two bus shelter passengers.

Lengths in mm in the R45 body frame. Keep the R30 neck pivots, attention
beats, wrist roots and all transforms. No external assets or new actors.
"""
from collections import Counter
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp
from .a1_r29_portrait import _compact, CENTRES, EYE_X, EYE_Z
from .a1_r45_waiting import _rotation, _sweep, _normals, _arms, _ROLES


def _pose(bench):
    """Pivot the display slightly across the grip and angle it to the eye."""
    centre = np.array([479.,0.,922.] if bench else [344.,60.,1325.])
    before = _rotation(*np.radians([-25.,0.] if bench else [-23.,9.]))
    a = radians(-4. if bench else 8.)
    roll = np.array([[1.,0.,0.],[0.,cos(a),sin(a)],[0.,-sin(a),cos(a)]])
    after = roll@_rotation(*np.radians([-31.,-3.] if bench else [-29.,12.]))
    return centre,before,after


def _section(m,skin,points,radii,axis,steps,finger):
    """Unwrap curved rings in one of two bands on the hand chart."""
    begin = len(m._uvs)
    _sweep(m,skin,points,radii,axis,steps)
    lo,hi = (.41,.758) if finger else (.046,.352)
    n = (steps+1)*len(points)
    uv = np.asarray(m._uvs[begin:])
    uv[:n,1] = lo+(hi-lo)*uv[:n,1]
    # The root and tip caps emitted by _sweep have their own planar UVs.
    uv[n:] = np.mod(uv[n:],1.)*[.41,.028]+[.12,.874]
    m._uvs[begin:] = map(tuple,uv.tolist())


def _digit(m,skin,nail,knots,sizes,axis):
    """Knuckle and intermediate creases, flattened pulp and a flush nail.

    The nail occupies a subset of the terminal surface. It cannot detach
    from the distal phalanx in a profile view. The axis faces the nail.
    """
    start = len(m._faces_by_mat[skin])
    steps = 16
    _section(m,skin,knots,sizes,axis,steps,True)
    faces = m._faces_by_mat[skin]
    sections = len(knots)-1
    outer = []
    for i in range(sections-5,sections-1):
        spread = 1 if i in (sections-5,sections-2) else 2
        for j in range(-spread,spread):
            k = start+2*(i*steps+j%steps)
            outer.extend((k,k+1))
    m._faces_by_mat[nail].extend(faces[k] for k in outer)
    for k in sorted(outer,reverse=True):
        del faces[k]


def _hand(m,skin,nail,root,bench,side):
    centre,_,axes = _pose(bench)
    width = 38. if bench else 35.5
    lift = (-14. if side>0 else 5.) if bench else -8.5
    size = 1. if bench else .94

    def grip(points):
        q = np.array(points,dtype=float)
        q[:,1] *= side
        q[:,2] += lift
        return q@axes+centre

    # Wrist crease, palmar heel and the raised metacarpals. Start in the
    # existing knit cuff. Preserve the oblique roll of the two-handed grip.
    start = (root-centre)@axes.T
    start[1] *= side
    start[2] -= lift
    end = np.array([-.7,width+24.,-51.])
    path = grip([start,start*.76+end*.24,start*.46+end*.54,start*.23+end*.77,
                 end,[.3,width+23.,-39.],[1.,width+21.7,-27.],
                 [3.5,width+20.5,-14.],[5.,width+20.,-4.],
                 [5.9,width+19.2,3.],[6.3,width+18.7,7.2],[6.,width+18.,9.4]])
    radii = [(18.7,26.3),(17.3,24.4),(15.6,20.9),(14.5,19.35),(15.8,19.7),
             (17.2,20.1),(17.1,19.9),(15.4,18.3),(14.1,16.5),
             (11.7,13.4),(8.8,9.5),(4.3,5.4)]
    path[4:] -= (1.74 if bench else 2.92)*side*axes[1]
    _section(m,skin,path,np.array(radii)*size,axes[0],20,False)

    # Independent offset and reach for each finger. The seated reader's
    # opposite fingertips stop on their own side. The single-handed reader
    # uses a long index brace and the little finger low on the case.
    for k in range(4):
        z = (2.6,-14.5,-30.8,-45.7)[k]
        tip = ((8.2,7.9,11.6,15.) if bench else (-8.5,-14.5,-7.,7.))[k]
        bend = ((13.1,9.1,5.4,-1.2) if bench else (17.6,11.3,6.1,-3.3))[k]
        bend += (.75 if side>0 else -1.2)
        radius = (7.74,8.,7.46,6.45)[k]*size
        length = width-tip
        # The distal pad flattens on the 5 mm back plate. The two slight
        # expansions either side of a crease describe each hinge.
        edge = 5.+.78*radius
        nodes = [(3.8,width+20.,z-4.),(9.7,width+14.,z),
                 (14.3,width+10.,z+.15*bend),(15.6,width+4.,z+.25*bend),
                 (16.3,width+.3,z+.33*bend),(16.,width-2.,z+.39*bend),
                 (15.2,width-.26*length,z+.54*bend),
                 (14.6,width-.45*length,z+.71*bend),
                 (13.5,width-.56*length,z+.79*bend),
                 (13.,tip+.33*length,z+.88*bend),
                 (edge+.43,tip+.24*length,z+.96*bend),
                 (edge,tip+.14*length,z+bend),
                 (edge-.27,tip+.067*length,z+bend+.011*bend),
                 (edge-.49,tip,z+bend+.02*bend)]
        radii = [(.91,.98),(1.13,1.13),(.98,1.),(.94,.96),(1.,1.),
                 (.97,.92),(.86,.9),(.9,.89),(.84,.84),(.82,.86),
                 (.8,.85),(.78,.77),(.56,.6),(.13,.13)]
        _digit(m,skin,nail,grip(nodes),np.array(radii)*radius,axes[0])

    # Thumb reaches from the thenar eminence across the screen edge.
    high = 4. if side>0 else 15.
    end_y = width-(25. if bench else 32.)
    p = [(-6.,width+23.,-37.),(-10.,width+18.,-30.),
         (-14.6,width+12.,-22.),(-16.6,width+6.,-15.),
         (-17.3,width,-10.),(-17.1,width-4.,-6.),
         (-16.7,width-9.,-2.),(-16.,end_y+11.,.46*high),
         (-15.,end_y+7.,.78*high),(-13.5,end_y+4.,high),
         (-12.7,end_y+1.,high+.93),(-12.3,end_y-.72,high+1.68)]
    radii = [(12.,15.),(13.,14.4),(12.,12.6),(10.7,11.6),
             (10.2,10.6),(9.5,9.6),(9.,9.4),(9.1,9.55),
             (8.4,9.4),(7.67,8.73),(5.84,6.22),(1.2,1.5)]
    thumb = grip(p)
    press = (.68 if side>0 else .58) if bench else 1.11
    thumb[7:] += axes[0]*press
    _digit(m,skin,nail,thumb,np.array(radii)*size,-axes[0])


def _grip(m,style,bench):
    skin,nail = f"r14_skin_{style}",f"r14_nail_{style}"
    palms = m._faces_by_mat[skin]
    nails = m._faces_by_mat[nail]
    count = 2 if bench else 1
    start = 0 if bench else 1000
    if len(palms)!=start+1092*count or len(nails)!=(0 if bench else 320)+192*count:
        raise ValueError("R48 requires the R45 passenger grips")
    pts = np.asarray(m._verts)*1000.
    roots = []
    for j in range(count):
        k = start+1092*j
        ring = np.array(palms[k:k+36:2])[:,0,0]-1
        roots.append(pts[ring].mean(0))
    del palms[start:]
    del nails[0 if bench else 320:]
    if not bench:
        # Keep the chart of the hanging hand in a neutral skin band.
        refs = np.asarray(palms)
        indices,inverse = np.unique(refs[:,:,1]-1,return_inverse=True)
        uv = np.asarray(m._uvs)[indices]
        uv[:,1] = .875+.083*np.sin(uv[:,1])
        refs[:,:,1] = len(m._uvs)+1+inverse.reshape(-1,3)
        m._uvs.extend(map(tuple,uv.tolist()))
        palms[:] = [tuple(map(tuple,f)) for f in refs.tolist()]
    centre,before,after = _pose(bench)
    # R45 appended both camera bezels and the display after the sole
    # and clothing. Move only those clusters, retaining their UV charts.
    normals = np.asarray(m._normals)
    for slot,num in (("r14_screen",192),("metal_silver_clad",168),("r12_outsole",80)):
        refs = np.array(m._faces_by_mat[slot][-num:])-1
        ids = np.unique(refs[:,:,0])
        v = (pts[ids]-centre)@before.T
        if np.any(abs(v)>[7.2,38.1,74.1]):
            raise ValueError("Unexpected R45 phone range on "+slot)
        pts[ids] = v@after+centre
        idx = np.unique(refs[:,:,2])
        normals[idx] = normals[idx]@before.T@after
    m._normals[:] = map(tuple,normals.tolist())
    # Draw the elastic and the outer fabric together towards the palm.
    # Stop before the heel and leave the elbow end of the sleeve fixed.
    cuff = "r12_canvas" if bench else "r12_suede"
    arms = "r45_Bench_arms" if bench else "r45_Wait_14_arms"
    hip = 574. if bench else 78.+865.*cos(radians(12.))
    axes = list(_arms(bench,style,hip,radians(-12.) if bench else 0.))
    for slot in (arms,cuff):
        ids = np.unique(np.asarray(m._faces_by_mat[slot])[:,:,0]-1)
        for j,root in enumerate(roots):
            goal = np.array([0.,60.*(1.-2.*j),-56.])@after+centre
            shift = goal-root
            q = pts[ids]-root
            r = np.linalg.norm(q,axis=1)
            if slot==cuff:
                axis = -axes[2*j+1][1][2]
                height = q@axis
                radial = q-height[:,None]*axis
                edge = _ramp(height,-12.,11.)*_ramp(r,82.,56.)
                pts[ids] -= radial*(.087*_ramp(r,82.,56.)+.083*edge)[:,None]
                pts[ids] += axis*(4.2*_ramp(r,82.,56.))[:,None]
            pts[ids] += (_ramp(r,136.,49.)[:,None]*shift
                         *(13. if bench else 20.)/np.linalg.norm(shift))
        _normals(m,pts,slot)
    m._verts[:] = map(tuple,(pts*.001).tolist())
    for j,root in enumerate(roots):
        _hand(m,skin,nail,root,bench,1.-2.*j)


def _fabric(m,role,bench):
    """Rest the loaded shoulder lower; remove the symmetric sleeve humps."""
    key = "r45_"+role+"_arms"
    pts = np.array(m._verts)*1000.
    v = np.unique(np.asarray(m._faces_by_mat[key])[:,:,0]-1)
    x,y,z = pts[v].T
    d = abs(y)
    side = np.sign(y)
    top = 1057. if bench else 1417.
    ox = 94. if bench else 0.
    cap = _ramp(z,top-196.,top-44.)*_ramp(d,137.,213.)
    outside = _ramp(d,184.,259.)
    # Blend the crown into the torso. Shift only the free outer sleeve;
    # the shoulder sockets, bag, elbow joints and cuff roots stay fixed.
    pts[v,2] += cap*((-4. if bench else -3.)+(2.7 if bench else 5.3)*side)
    pts[v,1] -= side*outside*cap*(7. if bench else 9.)
    pts[v,0] += cap*(.08*(ox-x)+3.7*side)
    upper = np.exp(-((z-top+172.)/66.)**2)*outside
    pts[v,1] += side*upper*(2.8*np.sin(.091*z+.038*x)-4.5)
    _normals(m,pts,key)
    if bench:
        # R11 slats at 470 above the passenger origin. The foremost slat
        # ends at 216, whereas the old compression continued to 270.
        cloth = "r12_twill"
        ids = np.unique(np.asarray(m._faces_by_mat[cloth])[:,:,0]-1)
        x,y,z = pts[ids].T
        cushion = _ramp(z,497.,476.)*_ramp(z,447.,464.)
        seat = _ramp(x,-80.,-14.)*_ramp(x,226.,203.)
        drop = _ramp(x,215.,258.)*_ramp(x,286.,264.)
        pts[ids,2] += cushion*(.87*(470.01-z)*seat-7.1*drop)
        _normals(m,pts,cloth)
    m._verts[:] = map(tuple,(pts*.001).tolist())


def _gaze(m,w,style,bench):
    """Undo the R45 baked nod and aim both corneal charts at the display."""
    old = _rotation(-.33-radians(15.7 if bench else 6.3))
    new = _rotation(*np.radians([-29.4,-1.6] if bench else [-29.,8.]))
    centre,_,axes = _pose(bench)
    look = np.array([-5.55,0.,46. if bench else 34.])@axes+centre
    target = (look*.001-w["pivot_local_m"])@new.T
    local = np.array(m._verts)@old.T
    slot = "r29_eyes_"+str(style)
    refs = np.array(m._faces_by_mat[slot])-1
    # R29's projection shares UV indices between front and rear hemispheres.
    # A tilted gaze requires one independent coordinate per ocular vertex.
    slots = m._faces_by_mat[slot]
    ids,inverse = np.unique(refs[:,:,0],return_inverse=True)
    uv = np.empty((len(ids),2))
    for side in (-1.,1.):
        which = local[ids,1]*side>0.
        centre = np.array([EYE_X,side*CENTRES[style],EYE_Z-.010])
        axis = target-centre
        axis /= np.linalg.norm(axis)
        left = np.cross([0.,0.,1.],axis)
        left /= np.linalg.norm(left)
        p = local[ids[which]]-centre
        uv[which,0] = .5-.25*side+side*(p@left)/.068
        uv[which,1] = .5+p@np.cross(axis,left)/.034
    refs[:,:,1] = len(m._uvs)+inverse.reshape(-1,3)
    slots[:] = [tuple(map(tuple,f)) for f in (refs+1).tolist()]
    m._uvs.extend(map(tuple,uv.tolist()))
    m._verts[:] = map(tuple,(local@new).tolist())
    m._normals[:] = map(tuple,(np.asarray(m._normals)@old.T@new).tolist())


def _dermis(scene,actor,root,role,style):
    """Use the passengers' cheek palette with warmth at flexion creases."""
    tone = np.array([174.,111.,88.] if style==2 else [203.,142.,119.])
    angle = np.linspace(-np.pi,np.pi,128)[None,:]
    v = np.linspace(1.,0.,512)[:,None]
    f = (v-.41)/.348
    wrist = (v-.046)/.306
    bent = np.cos(2.*angle+.18)
    lines = np.zeros((512,128))
    redness = np.zeros_like(lines)
    for joint in (.308,.626):
        t = f-joint+.006*bent
        lines += np.exp(-(t/.0085)**2)+.57*np.exp(-((t-.022)/.007)**2)
        redness += np.exp(-(t/.081)**2)
    wristband = wrist-.328-.023*np.sin(angle)
    lines += .7*np.exp(-(wristband/.014)**2)
    redness += .86*np.exp(-((f-.917)/.105)**2)
    rng = np.random.default_rng(4819+style)
    grain = rng.standard_normal(lines.shape)*1.85
    tissue = Image.fromarray(rng.standard_normal((38,17)).astype("f"))
    variation = np.asarray(tissue.resize((128,512),Image.Resampling.BICUBIC))
    shade = -.5+2.5*variation+grain-10.5*lines
    image = tone+shade[...,None]+redness[...,None]*[5.,-4.,-4.5]
    # A rounded, slightly translucent-looking nail bed straddles the
    # cylindrical seam. Its colour falls off within the roughness slot.
    theta = angle/np.pi
    bed = ((1.-abs(theta))/.209)**2+((f-.833)/.129)**2
    mask = _ramp(bed,1.12,.69)
    rim = np.exp(-((f-.938)/.022)**2)*mask
    image += mask[...,None]*[9.,13.,13.]+rim[...,None]*[7.,10.,10.]
    skin = "r48_"+role+"_hand"
    path = "textures/"+skin+".png"
    Image.fromarray(np.uint8(np.clip(image+.5,0.,255.))).save(root/path)
    scene["textures"].append(dict(id=skin,path=path,source="generated",srgb=True))
    mats = scene["materials"]
    old = "r14_skin_"+str(style)
    mats[skin] = dict(mats[old],texture_id=skin,base_color=[1.,1.,1.],roughness=.61)
    actor["material_overrides"][old] = skin
    nail = skin+"_nail"
    old = "r14_nail_"+str(style)
    mats[nail] = dict(mats[old],texture_id=skin,base_color=[1.,1.,1.],roughness=.39)
    actor["material_overrides"][old] = nail


def finish_grip(scene,folder):
    """Replace only the two passengers with phones at the R11 shelter."""
    if scene.get("r48_grip"):
        return
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    updated = []
    for w in scene["r30_waiters"]:
        role = w["role"]
        if role not in ("Bench","Wait_14"):
            continue
        bench = role=="Bench"
        style = _ROLES[role][0]
        for part in ("body","head"):
            actor = actors[w[part+"_id"]]
            source = specs[actor["mesh_id"]]
            if source["id"]!="R45_"+role+"_"+part:
                raise ValueError("R48 grip needs R45 passengers on "+role)
            mid = "R48_"+role+"_"+part
            m = MeshBuilder(mid)
            _retain(m,(root/source["obj_path"]).read_text("utf8"),Counter())
            if part=="body":
                _fabric(m,role,bench)
                _grip(m,style,bench)
                _dermis(scene,actor,root,role,style)
            else:
                _gaze(m,w,style,bench)
                if not bench:
                    stood = actor
            _compact(m)
            if source["materials"]!=m.materials_used:
                raise ValueError("R48 grip changed slots on "+role)
            rel = f"meshes/{mid}.obj"
            m.export_obj(root/rel)
            scene["custom_meshes"].append(dict(source,id=mid,obj_path=rel))
            actor["mesh_id"] = mid
            for group in ("r48_meshes","r09_import_normals"):
                scene.setdefault(group,[]).append(mid)
            updated.append(mid)
    if len(updated)!=4:
        raise ValueError("R48 requires both R45 readers")
    ref = next(c for c in scene["cameras"] if c["id"]=="ShelterLife")
    if any(c["id"]=="PhoneGrip" for c in scene["cameras"]):
        raise ValueError("PhoneGrip already in use")
    e,n,h = stood["position_en_m"]
    b = radians(stood["bearing_deg"])
    view = stood["bearing_deg"]-31.
    a = radians(view)
    e += .23*sin(b)-.04*cos(b)+1.75*sin(a)
    n += .23*cos(b)+.04*sin(b)+1.75*cos(a)
    scene["cameras"].append(dict(ref,id="PhoneGrip",focus_id=stood["id"],
        position_en_m=[e,n,0.],height_above_surface_m=h+.011,
        bearing_deg=(view+180.)%360.,pitch_deg=-1.61,hfov_deg=40.6,
        description="Read the right edge of the phone and the opposing thumb"))
    scene["r48_grip"] = updated
