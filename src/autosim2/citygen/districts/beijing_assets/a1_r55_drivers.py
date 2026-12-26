"""R55. Re-seat the drivers in the six R22 interiors and the R25 taxi.

All coordinates are local metres, +X forward, +Y left. Keep the original
glass, paint, lamps, rear seats and wheel actors. Only the front seats, occupant
and steering column are replaced, with no change in traffic.
"""
from collections import Counter
from copy import deepcopy
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r22_traffic as fleet
from .a1_r06_life import _Part
from .a1_r12_trim import COAT, TRIM
from .a1_r13_mall import _retain
from .a1_r20_delivery import _band
from .a1_r27_coach import _append
from .a1_r29_portrait import _compact
from .a1_r45_waiting import _rotation
from .a1_r49_commuters import _sweep

_Y = .378
_MODELS = tuple("R08_Car_"+kind+"_R12_Drive"+str(i)
                for kind in ("Sedan","SUV") for i in range(3)) + (
                "R08_Car_Sedan_R12_Cab_Drive1",)
# Hair joint X, pupil level above the shoulder line, head scale and yaw,
# wheel centre X and height, left and right grip arc above 9 and 3 o'clock.
_POSES = (
    (.124,.327,.925, 2.,.478,.024, 24.,-12.),
    (.118,.287,.913,-3.,.471,.005, -7., 18.),
    (.149,.352,.978,-1.,.495,.044, 14., 26.),
    (.155,.415,.996,-4.,.498,.089,  4., -9.),
    (.123,.368,.952, 1.,.489,.061, 22.,  1.),
    (.14, .381,.965, 5.,.485,.077,-10., 25.),
    (.115,.296,.911, 3.,.493,.003,  8.,-15.),
)


def _remove(car):
    """Subtract matching R14 seat/wheel and R12 garment triangles, never by
    cutting a box through a completed car body.
    """
    cuts = Counter()
    def add(key,points):
        cuts[(key,*(f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in points))] += 1
    fleet.old._Surface.cabin(car,None)
    cabin = car.mb
    for key,faces in cabin._faces_by_mat.items():
        for face in faces:
            pts = [cabin._verts[i-1] for i,_,_ in face]
            seat = key in (fleet.SEAT,fleet.SATIN,TRIM) and all(
                -.021<x<.407 and .1<abs(y)<.69 for x,y,_ in pts)
            steering = key==fleet.GREY or (key==fleet.PIANO and all(
                .44<x<.548 and .178<y<.586 for x,y,_ in pts))
            if seat or steering:
                add(key,pts)
    old = MeshBuilder()
    h = car.h-(.002 if car.suv else .042)
    style = car.family%3
    z = h+(.036 if h>1 else 0.)-.012*style
    fleet._driver(_Part(old,(0.,0.),0.,90.),h,style,aligned=True)
    for key,faces in old._faces_by_mat.items():
        for face in faces:
            pts = [old._verts[i-1] for i,_,_ in face]
            if key not in (COAT,TRIM) and all(
                    .154<x<.47 and .253<y<.503 and k>=z+.154 for x,y,k in pts):
                continue
            add(key,pts)
    return cuts


def _strip(spec,root,car):
    cuts = _remove(car)
    m = MeshBuilder(spec["id"])
    _retain(m,(root/spec["obj_path"]).read_text("utf8"),cuts)
    if any(cuts.values()):
        raise ValueError("Unexpected R22 driver position on "+m.name)
    # Material overrides stay valid, even though the jacket and hands were
    # completely removed. Restore the previous slot ordering on export.
    return m

def _tube(b,slot,path,radii,axis=(0.,1.,0.),n=12):
    _sweep(b.mb,slot,np.asarray(path)*1000.,np.asarray(radii)*1000.,axis,n)


def _head(m):
    """Lift the complete head, including its existing corneas and eyewear."""
    result = MeshBuilder()
    for key in list(m._faces_by_mat):
        if key.startswith(("r14_face_","r14_eyes_","r14_hair_","r14_acetate")):
            result._faces_by_mat[key] = m._faces_by_mat.pop(key)
    for name in ("_verts","_normals","_uvs"):
        setattr(result,name,list(getattr(m,name)))
    _compact(result)
    return result


def _pose_head(m,car,i,source):
    x,e,scale,yaw = _POSES[i][:4]
    f = source%3
    eye = np.asarray(m._faces_by_mat[f"r14_eyes_{f}"])[:,:,0]-1
    p = np.asarray(m._verts)
    old = p[eye]
    centre = .5*(old.min((0,1))+old.max((0,1)))
    src = np.array([.285,_Y,centre[2]])
    turn = _rotation(0.,-radians((0,5,-5)[f]))@_rotation(
        radians((-2,1,-1.5,-2.5,-1,1.5,-2)[i]),radians(yaw))
    q = (p-src)*scale@turn+[x,_Y,car.h+e]
    m._verts = list(map(tuple,q.tolist()))
    m._normals = list(map(tuple,(np.asarray(m._normals)@turn).tolist()))
    m._faces_by_mat[f"r55_driver_{i}"] = m._faces_by_mat.pop(f"r14_face_{f}")
    if i==6:
        m._faces_by_mat["r55_pewter"] = m._faces_by_mat.pop("r14_hair_0")
    return round(float(centre[2]),4), round(float(q[eye][:,:,2].mean()),4)


def _materials(scene,i,source):
    mats = scene["materials"]
    # These are copies of the existing local skin charts. Control the
    # excessive front-lit scattering through car glass separately from
    # pedestrians standing in the sun.
    tone = ((.62,.657,.685),(.55,.57,.598),(.737,.758,.748),(.675,.676,.64),
            (.635,.651,.631),(.679,.695,.713),(.545,.598,.615))[i]
    if i==6:
        mats["r55_pewter"] = dict(mats["r14_hair_0"],texture_tint_linear=[2.14,2.96,3.05])
    mats[f"r55_driver_{i}"] = dict(mats[f"r14_face_{source%3}"],
        texture_tint_linear=list(tone),specular=.245)
    palm = ((.538,.385,.316),(.564,.428,.368),(.469,.337,.253))[source%3]
    mats[f"r55_hand_{i}"] = dict(mats[f"r14_skin_{source%3}"],
        base_color=list(palm),roughness=.69,specular=.21)
    pigment = ((.111,.181,.231),(.26,.105,.079),(.155,.184,.12),
               (.225,.197,.149),(.13,.112,.173),(.091,.143,.159),(.092,.138,.209))[i]
    mats[f"r55_coat_{i}"] = dict(mats[COAT],base_color=list(pigment))
    shade = ((.125,.127,.134),(.171,.125,.104),(.194,.179,.119),
             (.117,.127,.144),(.137,.147,.159),(.164,.13,.101),(.212,.209,.192))[i]
    mats[f"r55_seat_{i}"] = dict(mats[fleet.SEAT],base_color=list(shade))


def _seat(b,i,side):
    x,e = _POSES[i][:2]
    # Top of head restraint follows the crown, not the steering wheel.
    a = x-.16 if side==1 else x-.131
    centre = _Y*side
    e -= .016 if side<0 else 0.
    shade = f"r55_seat_{i}"
    b.shell(shade,[(e+z,a+dx,centre,rx,ry) for z,dx,rx,ry in (
            (-.663,.067,.104,.207),(-.539,.046,.099,.238),
            (-.353,.006,.083,.234),(-.231,-.016,.076,.216),
            (-.167,-.032,.062,.163),(-.154,-.033,.04,.101))],18,.49)
    for d in (-1,1):
        b.link(fleet.SATIN,(a-.048,centre+d*.071,e-.179),(a-.066,centre+d*.071,e-.064),.007,n=8)
        _tube(b,fleet.SEAT,[(a+dx,centre+d*dy,e+z) for dx,dy,z in
             ((.134,.162,-.556),(.109,.182,-.474),(.064,.178,-.331),(.029,.162,-.249),
              (.006,.147,-.203))],[.035,.053,.046,.039,.023])
    b.shell(shade,[(e+z,a-.054-.17*z,centre,rx,ry) for z,rx,ry in
             ((-.102,.044,.093),(-.094,.063,.124),(-.066,.073,.144),
              (.039,.069,.147),(.073,.064,.138),(.091,.056,.109),(.094,.032,.078))],20,.49)
    b.shell(shade,[(e+z,x+.086,centre,rx,.227) for z,rx in
             ((-.693,.197),(-.641,.225),(-.593,.189))],16,.38)


def _coat(b,i):
    x,e,s = _POSES[i][:3]
    coat = f"r55_coat_{i}"
    collar = (TRIM,COAT,TRIM,COAT,TRIM,fleet.BLACK,coat)[i]
    pts = ((-.599,.049,.131,.173),(-.524,.018,.13,.159),(-.409,.003,.125,.174),
           (-.393,.001,.119,.172),(-.318,-.004,.128,.18),(-.247,-.009,.124,.201),
           (-.201,-.015,.117,.193),(-.175,-.018,.094,.154),(-.153,-.009,.081,.091))
    b.shell(coat,[(e+z*s,x+dx,_Y,u*s,v*s) for z,dx,u,v in pts],22,.77)
    # Folded knit stand, dipping under the chin on the opening side.
    rows = []
    for z,u,v in ((-.2,.11,.116),(-.176,.112,.109),(-.158,.099,.094),
                  (-.151,.101,.099),(-.127,.09,.087),(-.122,.08,.079),
                  (-.131,.069,.07)):
        row = []
        for a in np.arange(28)*tau/28.:
            fold = (.018 if i in (2,3,4,6) else .008)*cos(a)+.004*sin(3.*a)
            row.append((x-.011+u*s*cos(a),_Y+v*s*sin(a),e+(z-fold)*s))
        rows.append(row)
    b.mb.add_loft(rows,collar)
    for d in (-1,1):
        _tube(b,COAT,[(x+dx,_Y+d*dy*s,e+dz*s) for dx,dy,dz in (
            (-.049,.093,-.128),(.025,.097,-.151),(.081,.062,-.175),
            (.105,.027,-.203),(.119,.01,-.247))],
            [.009,.017,.018,.011,.005],n=10)
    # Rolled collar and storm flap sit clear of the rim, even in profile.
    _band(b,COAT,[(x+dx+.002+u*s,_Y,e+z*s) for z,dx,u,v in pts[:-1]],.005)
    belt = [(x+dx,_Y+dy*s,e+dz*s) for dx,dy,dz in
        ((-.225-x,.303,-.052),(-.184,.236,-.094),(-.08,.183,-.138),
         (-.043,.169,-.145),(-.019,.158,-.147),(.018,.152,-.153),
         (.054,.141,-.175),(.083,.12,-.206),(.109,.084,-.25),
         (.126,.031,-.308),(.121,-.041,-.381),(.118,-.096,-.443),(.09,-.151,-.531))]
    b.box(-.226,belt[0][1],belt[0][2]-.049,.062,.057,.083,fleet.BLACK)
    _tube(b,fleet.BLACK,belt,[(.022,.0026)]*len(belt),(0.,.62,-.781),n=10)


def _grip(b,i,d,origin,unit,normal,angle):
    """Grip coordinates follow the tilted torus, tangent through the fingers."""
    x,e,scale = _POSES[i][:3]
    coat = f"r55_coat_{i}"
    skin = f"r55_hand_{i}"
    a = radians(angle)
    axis = np.array([0.,d,0.])
    radial = axis*cos(a)+unit*sin(a)
    tangent = unit*cos(a)-axis*sin(a)
    rim = origin+.166*radial
    def hand(rx,y,z):
        return rim+normal*rx+radial*y+tangent*z
    wrist = hand(-.072,.008,-.031)
    upper = np.array([x-.012,_Y+d*.165*scale,e-.225*scale])
    elbow = np.array([x+.103+.023*d,_Y+d*.231*scale,e-.405*scale])
    q = elbow-upper
    _tube(b,coat,[upper-.123*q,upper,upper+.235*q,upper+.571*q,upper+.77*q,
          upper+.833*q,upper+.941*q,elbow,elbow+.105*q],
          [.045,.071,.076,.07,.066,.061,.064,.056,.045],n=16)
    q = wrist-elbow
    _tube(b,coat,[elbow-.071*q,elbow,elbow+.29*q,elbow+.59*q,elbow+.73*q,
          elbow+.78*q,elbow+.826*q,elbow+.88*q,wrist],
          [.046,.058,.056,.049,.044,.048,.044,.044,.036],n=16)
    b.link(COAT,wrist-.099*q,wrist+.088*q,.044,.036,14)
    b.link(coat,wrist-.143*q,wrist-.071*q,.043,.045,14)
    # Thumb reaches behind the rim. Each finger wraps across the outer
    # edge to a rounded fingertip on the forward side.
    _tube(b,skin,[hand(*p) for p in ((-.081,.007,-.034),(-.060,.015,-.023),
          (-.043,.022,-.013),(-.026,.027,-.004),(-.008,.027,.002),
          (.003,.028,.002))],[(.021,.016),(.028,.018),(.035,.017),(.038,.015),
          (.034,.014),(.025,.011)],tangent)
    for j in range(4):
        h = (.027,.009,-.009,-.026)[j]
        k = (.019,.021,.018,.011)[j]
        path = [hand(f,r,h+t) for f,r,t in (
             (-.019,.027,-.003),(-.001,.029,0.),(.013,.022,.001),
             (.022,.009,.001),(.023,-.004,.001),(k,-.014,0.),(k-.005,-.017,-.001))]
        _tube(b,skin,path,np.array([.0094,.0097,.009,.0084,.0078,.0068,.0045])*
              (.87 if j==3 else 1.),tangent,n=8)
    _tube(b,skin,[hand(*p) for p in ((-.049,.007,-.019),(-.041,-.003,-.008),
          (-.033,-.011,.005),(-.026,-.019,.021),(-.014,-.021,.028),
          (-.005,-.019,.03))],[.016,.016,.014,.012,.01,.007],tangent,n=10)


def _controls(b,i):
    x,z,left,right = _POSES[i][4:]
    tilt = radians(24. if 3<=i<=5 else 19.)
    up = np.array([sin(tilt),0.,cos(tilt)])
    normal = np.array([cos(tilt),0.,-sin(tilt)])
    hub = np.array([x,_Y,z])
    # Continuous angled rim. The upper edge leans towards the front glass.
    axial = np.array([0.,1.,0.])
    rows = []
    for angle in tau*np.arange(48)/48.:
        n = cos(angle)*axial+sin(angle)*up
        rows.append([tuple(hub+n*(.166+.015*cos(t))+normal*.014*sin(t))
                     for t in tau*np.arange(10)/10.])
    b.mb.add_loft(rows,fleet.PIANO,closed_u=True,flip=True)
    b.link(fleet.BLACK,hub+normal*.008,hub+normal*.176,.041,.036,12)
    b.link(fleet.PIANO,hub-normal*.024,hub+normal*.038,.067,.059,18)
    for d in (-1,1):
        b.link(fleet.PIANO,hub+axial*d*.048,hub+axial*d*.158-up*.031,.024,.015,10)
        b.link(fleet.GREY,hub+axial*d*.066,hub+axial*d*.131-up*.021,.01,.008,8)
        _grip(b,i,d,hub,up,normal,left if d==1 else right)
    b.link(fleet.BLACK,hub-up*.043,hub-up*.16,.026,.015,10)

def _camera(scene):
    car = next(a for a in scene["props"] if a["id"]=="R06_Traffic_31")
    pos = car["position_en_m"]
    a = radians(car["bearing_deg"])
    forward,left = .835,2.468
    dx,dy = forward*sin(a)-left*cos(a),forward*cos(a)+left*sin(a)
    view = next(c for c in scene["cameras"] if c["id"]=="ParcelShelf")
    scene["cameras"].append(dict(view,id="DriversView",focus_id=car["id"],
        position_en_m=[pos[0]+dx,pos[1]+dy,0.],height_above_surface_m=1.183,
        bearing_deg=(car["bearing_deg"]+104.62)%360.,pitch_deg=-3.3,hfov_deg=40.,
        description="Taxi through the side window, steering rim, gaze and grip"))


def finish_drivers(scene,folder):
    if scene.get("r55_drivers"):
        return
    root = Path(folder)
    specs = {a["id"]:a for a in scene["custom_meshes"]}
    changes = {}
    for i,mid in enumerate(_MODELS):
        spec = specs[mid]
        source = i if i<6 else 0
        car = fleet._Car(MeshBuilder(),i if i<6 else 1)
        body = _strip(spec,root,car)
        pts = np.asarray(body._verts)
        extents = np.array([pts.min(0),pts.max(0)])
        head = _head(body)
        if i==0:
            # The taxi and fastback share the same original face. Give the
            # taxi the spectacle-wearing head with a grey hair tint.
            taxi = deepcopy(head)
        elif i==6:
            old_eye = np.asarray(head._faces_by_mat['r14_eyes_1'])[:,:,0]-1
            original_height = np.asarray(head._verts)[old_eye][:,:,2].mean()
            head = taxi
        _materials(scene,i,source)
        before,after = _pose_head(head,car,i,source)
        if i==6:
            before = round(float(original_height),4)
        parts = MeshBuilder()
        b = _Part(parts,(0.,0.),0.,90.)
        for d in (1,-1):
            _seat(b,i,d)
        _coat(b,i)
        _controls(b,i)
        parts._verts = [(x,y,z+car.h) for x,y,z in parts._verts]
        fleet._smooth(parts)
        fleet.share_smooth_vertices(parts)
        _compact(body)
        _append(body,head)
        _append(body,parts)
        # Keep existing section order for the shell, optics, plate and glass.
        remap = {"ped_cloth_warm":f"r55_hand_{i}",f"r14_face_{int(mid[-1])}":f"r55_driver_{i}"}
        if i==6:
            remap.update(r14_hair_1="r55_pewter",r14_eyes_1="r14_eyes_0")
        order = [remap.get(k,k) for k in spec["materials"]]
        groups = body._faces_by_mat
        body._faces_by_mat = {k:groups[k] for k in order+list(groups)}
        pts = np.asarray(body._verts)
        if (not np.array_equal(extents,[pts.min(0),pts.max(0)]) or
                set(body.materials_used)-scene["materials"].keys() or len(body.materials_used)>60):
            raise ValueError("R55 unexpected vehicle bounds or slot: "+mid)
        for actor in scene["props"]:
            if actor.get("mesh_id")==mid and set(actor.get("material_overrides",{}))-groups.keys():
                raise ValueError("R55 unbound material override on "+actor["id"])
        rel = "meshes/R55_"+mid+".obj"
        body.export_obj(root/rel)
        spec.update(obj_path=rel,materials=body.materials_used)
        for group in ("r55_meshes","r09_import_normals"):
            mids = scene.setdefault(group,[])
            if mid not in mids:
                mids.append(mid)
        changes[mid] = dict(former_eye_m=before,eye_m=after,
                            steering_hub_m=round(car.h+_POSES[i][5],4))
    _camera(scene)
    scene["r55_drivers"] = changes
