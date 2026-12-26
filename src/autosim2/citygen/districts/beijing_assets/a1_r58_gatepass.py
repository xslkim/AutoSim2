"""R58. Ticket-gate passenger, keeping the R30 two-piece waiter contract.

The orange cap belongs to Exit. The smaller blue object in his hand is an
86 x 54 mm travel pass, not the Reader's smartphone. Retain its original
angle, wrist twist, neutral pose, head pivot and animated look-around.
"""
from collections import Counter
from math import cos, degrees, radians, sin
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r14_commuters as people
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp
from .a1_r29_portrait import CENTRES, EYE_X, EYE_Z, _compact
from .a1_r35_hands import _Hand, _fit
from .a1_r37_interior import _object

_ID = "R23_Visitor_Exit"
_SKIN = "r14_skin_0"
_NAIL = "r14_nail_0"
_HIP = .078+.865*cos(radians(12.))


def _materials(mats):
    # Keep Exit's olive and waxed black colourway on the revised panels.
    for name,parent,rgb in (
        ("chest","r50_chest",(.136,.163,.111)),
        ("arm","r50_arm",(.143,.167,.117)),
        ("yoke","r50_yoke",(.062,.083,.071)),
        ("shoulder","r50_shoulder",(.063,.087,.071)),
        ("collar","r50_flap",(.136,.157,.108)),
        ("jersey","r50_rib",(.213,.178,.137)),
        ("binding","r50_binding",(.068,.082,.059)),
        ("lining","r50_lining",(.064,.070,.057)),
        ("skin","r51_north_skin",(.943,.915,.891)),
        ("palm","r50_palm",(.969,.999,.979)),
    ):
        mats["r58_exit_"+name] = dict(mats[parent],texture_tint_linear=list(rgb))
    mats["r58_exit_nail"] = dict(mats["r50_nail"],base_color=[.48,.268,.206])
    for name,parent,rgb in (
        ("frame","r14_acetate",(.057,.039,.032)),
        ("roots","r14_root_0",(.032,.025,.021)),
        ("strand","r14_lock_0",(.047,.033,.024)),
    ):
        mats["r58_exit_"+name] = dict(mats[parent],base_color=list(rgb))


def _portrait(load):
    # Use the more recent corneal geometry and orbital margins on the
    # original type-0 face. Bake a very slight binocular convergence with
    # a relaxed downward inclination into the one moving head.
    head = load("R50_North_head")
    for side,d in (("l",1),("r",-1)):
        eye = load("R50_North_eye_"+side)
        people._append(head,eye,(EYE_X,d*CENTRES[0],EYE_Z),pitch=-3.1,yaw=-.87*d)
    # A broader low mandibular angle and shorter chin. Transform normals
    # through the inverse local Jacobian to preserve the original UV seams.
    p = np.asarray(head._verts)
    x,y,z = p.T
    def delta(x,y,z):
        mask = np.exp(-((z-.064)/.035)**2)*np.exp(-((x-.046)/.062)**2)
        jaw = .042*y*mask
        chin = np.exp(-((z-.039)/.026)**2)*np.exp(-((x-.098)/.034)**2)
        chin *= np.exp(-(y/.039)**2)
        return np.column_stack((-.0019*chin,jaw,.0017*chin))
    step = 1.e-5
    jac = np.stack([(delta(*(p+axis).T)-delta(*(p-axis).T))/(2*step)
                     for axis in np.eye(3)*step],axis=2)+np.eye(3)
    n = np.asarray(head._normals)
    transformed = []
    for slot,faces in head._faces_by_mat.items():
        refs = np.asarray(faces)
        pairs,ix = np.unique(refs[:,:,[0,2]].reshape(-1,2),axis=0,return_inverse=True)
        vi,ni = (pairs-1).T
        normal = np.linalg.solve(jac[vi].transpose(0,2,1),n[ni,:,None])[:,:,0]
        normal /= np.linalg.norm(normal,axis=1,keepdims=True)
        refs[:,:,2] = ix.reshape(-1,3)+len(transformed)+1
        transformed.extend(map(tuple,normal.tolist()))
        head._faces_by_mat[slot] = [tuple(map(tuple,f)) for f in refs.tolist()]
    head._normals = transformed
    p += delta(x,y,z)
    # R30 uses the 535 mm neck pivot, R50 the 525 mm walker pivot.
    p[:,2] -= .010
    head._verts = list(map(tuple,p.tolist()))
    # Short, tightly turned temple locks and lip corners on the source
    # mesh can average in a back-facing normal from the adjacent fold.
    # Split shading only at those corners, leaving geometry continuous.
    n = np.asarray(head._normals)
    for slot in ("r14_root_0","r14_lock_0","r14_face_0"):
        faces = head._faces_by_mat[slot]
        refs = np.asarray(faces)-1
        a,b,c = p[refs[:,:,0]].transpose(1,0,2)
        direction = np.cross(b-a,c-a)
        direction /= np.linalg.norm(direction,axis=1,keepdims=True)
        smooth = n[refs[:,:,2]]
        for i in np.flatnonzero((direction*smooth.mean(1)).sum(1)<.09):
            new = direction[i]+.68*smooth[i]
            first = len(head._normals)+1
            head._normals.extend(map(tuple,(new/np.linalg.norm(new,axis=1,keepdims=True)).tolist()))
            faces[i] = tuple((v,t,first+j) for j,(v,t,_) in enumerate(faces[i]))
    return head


def _pinch(lower):
    """Index and middle fingers press against the blue side. The thumb
    reaches around the narrow edge. The two unused fingers curl inward.
    Local dimensions in mm, card spans x=-3..83 and z=-402..-348.
    """
    hand = _Hand("North",-1)
    hand.roll,hand.turn,hand.w = .01,0.,.963
    # R50 already parameterised the skin atlas across the R14 loops.
    # Restore those coordinates after fitting the new phalanges.
    uv = list(lower._uvs)
    palm = hand.palm()
    palm[:,:,1] -= 2.4*_ramp(palm[:,:,2],-285.,-336.)
    index = _fit(lower,_SKIN,0,palm)
    for k,curl in enumerate((1.43,1.20,.63,.53)):
        hand.curl = curl
        finger,nail = hand.finger(k)
        for part in (finger,nail):
            t = _ramp(part[:,:,2],-339.,-388.)
            part[:,:,0] += (0.,-.4,1.4,2.2)[k]*t
            if k<2:
                # Fold the ring finger and pinky clear of the lower edge.
                part[:,:,0] -= (9.3 if k==0 else 8.7)*_ramp(part[:,:,2],-342.,-370.)
            part[:,:,2] += (2.6,2.1,-.9,.8)[k]*t
        if k>=2:
            # Retain volume in each fingertip while bringing both pads
            # to the outer face, without burying the distal knuckles.
            depth = finger[:,:,1].max(1)
            target = np.array([-8.8,-7.8,-6.65,-6.64,-7.1,-9.2,-14.,-17.])
            shift = (target-depth)*np.array([1.,1.,1.,1.,1.,.94,.45,0.])
            finger[:,:,1] += shift[:,None]
            nail[:,:,1] += np.interp(nail[:,:,2],finger[:,:,2].mean(1),shift)
            # Carry the finger pads around the short edge past z=-402,
            # rotating the nail beds with them instead of pulling the tips.
            for part in (finger,nail):
                y,z = part[:,:,1]+6.64,part[:,:,2]+402.
                angle = (.41 if k==2 else .22)*_ramp(z,0.,-14. if k==2 else -9.)
                part[:,:,1] = y*np.cos(angle)-z*np.sin(angle)-6.64
                part[:,:,2] = y*np.sin(angle)+z*np.cos(angle)-402.
        index = _fit(lower,_SKIN,index,finger)
        _fit(lower,_NAIL,80*k,nail)
    hand.curl = .57
    thumb = hand.thumb()
    target = np.array([-.13,3.11,5.24,6.71,-10.,-20.])
    thumb[:,:,1] += (target-thumb[:,:,1].mean(1))[:,None]
    thumb[:,:,1] = np.maximum(thumb[:,:,1],-5.37-28.*_ramp(thumb[:,:,2],-348.,-329.))
    _fit(lower,_SKIN,index,thumb)
    lower._uvs = uv
    _object(lower,False)


def _body(load):
    torso = load("R50_North_torso")
    torso._faces_by_mat["r37_olive_chest"] = torso._faces_by_mat.pop("r12_parka")
    body = MeshBuilder()
    people._append(body,torso,(0.,0.,_HIP))
    for part,d in (("l",1),("r",-1)):
        upper = load("R50_North_upper_"+part)
        lower = load("R50_North_lower_"+part)
        upper._faces_by_mat["r50_shoulder"] = upper._faces_by_mat.pop("r18_night")
        if d<0:
            _pinch(lower)
            twist = -.34
            origin = (.021*d*sin(twist),.021*d*(1.-cos(twist)),0.)
            turned = MeshBuilder()
            people._append(turned,lower,origin,yaw=degrees(twist))
            lower = turned
            pitch,yaw,bend,turn = 11.,-14.,107.,47.
        else:
            pitch,yaw,bend,turn = -11.,-12.,18.,1.
        shoulder = (0.,d*.192,_HIP+.453)
        a,b = radians(pitch),radians(yaw)
        elbow = (.305*sin(a)*cos(b),shoulder[1]+.305*sin(a)*sin(b),
                 shoulder[2]-.305*cos(a))
        people._append(body,upper,shoulder,pitch,yaw)
        people._append(body,lower,elbow,bend,turn)
    # R37 standing pose. Preserve the platform contacts down to the soles.
    pattern = people._parts(0,neck_fit=True)
    knee = .078+.43*cos(radians(12.))
    for side,d in (("_l",1),("_r",-1)):
        y = d*.097
        people._append(body,pattern["thigh"+side],(0.,y,_HIP),12.)
        people._append(body,pattern["shin"+side],(.435*sin(radians(12.)),y,knee),-12.)
        people._append(body,pattern["shoe"+side],(.005*sin(radians(12.)),y,.078),yaw=d*4)
    return body


def _camera(scene,actor):
    ref = next(c for c in scene["cameras"] if c["id"]=="StationHall")
    x,y,h = actor["position_en_m"]
    view = actor["bearing_deg"]+15.
    a = radians(view)
    scene["cameras"].append(dict(ref,id="GateTraveler",focus_id=actor["id"],
        position_en_m=[x+1.97*sin(a),y+1.97*cos(a),0.],
        height_above_surface_m=h+1.607,bearing_deg=(view+180.)%360.,
        pitch_deg=-5.2,hfov_deg=44.,
        description="Exit passenger inside A1, fare card, eyes and jacket opening"))


def finish_gatepass(scene,folder):
    if scene.get("r58_gatepass"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    actors = {a["id"]:a for a in scene["props"]}
    mats = scene["materials"]
    _materials(mats)
    def load(mid):
        mb = MeshBuilder(mid)
        _retain(mb,(root/specs[mid]["obj_path"]).read_text("utf8"),Counter())
        return mb
    remap = {
        "r14_face_0":"r58_exit_skin","r29_eyes_0":"r50_north_film",
        "r14_acetate":"r58_exit_frame","r14_root_0":"r58_exit_roots",
        "r14_lock_0":"r58_exit_strand","r12_webbing":"r41_tape_r33_r12_webbing",
        "r37_olive_chest":"r58_exit_chest","r12_parka":"r58_exit_arm",
        "r18_night":"r58_exit_yoke","r50_shoulder":"r58_exit_shoulder",
        "r50_rib":"r58_exit_jersey","r50_binding":"r58_exit_binding",
        "r50_lining":"r58_exit_lining","r50_flap":"r58_exit_collar",
        _SKIN:"r58_exit_palm",_NAIL:"r58_exit_nail",
    }
    changed = []
    for part,build in (("head",_portrait),("body",_body)):
        actor = actors[_ID+("_head" if part=="head" else "")]
        original = specs[actor["mesh_id"]]
        mid = "R58_Exit_"+part
        if original["id"]!="R37_Exit_"+part or mid in specs:
            raise ValueError("Unexpected gate passenger: "+original["id"])
        mesh = build(load)
        _compact(mesh)
        mesh.name = mid
        slots = mesh.materials_used
        mapped = dict(actor["material_overrides"])
        mapped.update({key:value for key,value in remap.items() if key in slots})
        if not (set(mapped)<=set(slots) and (set(mapped.values())|set(slots))<=mats.keys()):
            raise ValueError("Invalid R58 passenger material: "+mid)
        rel = "meshes/"+mid+".obj"
        mesh.export_obj(root/rel)
        scene["custom_meshes"].append(dict(original,id=mid,obj_path=rel,materials=slots))
        actor.update(mesh_id=mid,material_overrides=mapped)
        for key in ("r58_meshes","r09_import_normals"):
            scene.setdefault(key,[]).append(mid)
        changed.append(mid)
    _camera(scene,actors[_ID])
    scene["r58_gatepass"] = changed
