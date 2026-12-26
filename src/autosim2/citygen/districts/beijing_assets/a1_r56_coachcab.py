"""R56. Coach driving position and front-row winter passengers.

R27 heads, the R14 seat and rail layout and the R37 glass parent remain
in place. The driver's original eye line clears the wheel: the geometry
that needs refitting here is the articulated sleeves and contact surfaces.
Coordinates are vehicle-local metres, +X forward and +Y left.
"""
from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r14_bus as bus
from . import a1_r27_coach as riders
from .a1_r13_mall import _retain
from .a1_r20_delivery import _band
from .a1_r37_busglass import PANES
from .a1_r49_commuters import _sweep
from .a1_r45_waiting import _rotation

_SEAT = "r56_moquette"
_CUFF = "r56_turnback"
_CANVAS = "r56_satchel"
_EDGE = "r56_leather"
_INK = "r56_display"
_TAPE = "r56_tape"
_GREY = "r56_driver_hair"
_HAT = "r56_woolcap"
_DARK = "ped_cloth_dark"
_NAVY = "r24_navy"


def _materials(mats):
    for key,source,tint in (
            (_SEAT,"r33_r12_canvas",(.103,.245,.316)),
            (_CANVAS,"r33_r12_canvas",(.496,.316,.176)),
            (_EDGE,"r33_r12_suede",(.205,.122,.089)),
            (_HAT,"r33_r18_oat",(.137,.192,.267)),
            (_CUFF,"r33_r12_wool",(.079,.105,.143)),
            (_TAPE,"r33_r12_webbing",(.043,.051,.067))):
        mats[key] = dict(mats[source],texture_tint_linear=list(tint))
    mats[_INK] = dict(mats[bus.LENS],base_color=[.062,.092,.118],roughness=.21,metallic=.057)
    mats[_GREY] = dict(mats["r14_hair_0"],texture_tint_linear=[2.69,3.34,3.57])
    for i,tint in enumerate(((.694,.725,.734),(.73,.767,.789),(.822,.836,.854))):
        mats[f"r56_traveller_{i}"] = dict(mats[f"r14_face_{i}"],
            texture_tint_linear=list(tint),specular=.242)


def _remove():
    """Match just the R27 arm assemblies, driver's old bib and R14 rim."""
    old = MeshBuilder()
    b = riders._part(old)
    for index in (2,3,4,5):
        x,y,z,style,_ = riders._SEATS[index]
        p = bus._Part(old,(x,y),z,90.,riders._POSES[index][2])
        if index==5:
            riders._torso(p,index,_NAVY)
        for d in (-1,1):
            riders._hands(p,d,index,f"r14_skin_{style}",riders._COATS[index])
    # R20 retained the short vestigial neck shell when it swapped heads.
    b.shell("r12_cabin",[(1.482,2.631,.505,.119,.111),
                         (1.557,2.633,.505,.089,.092)],18)
    points = [(2.972+.082*cos(t),.504+.171*sin(t),1.356+.15*cos(t))
              for t in np.arange(18)*tau/18.]
    for i,pt in enumerate(points):
        b.link(bus.BLACK,points[i-1],pt,.018)
        if i%6==0:
            b.link(bus.GREY,(2.971,.504,1.354),pt,.015)
    # This seat originally had a bar buried in its upper edge.
    b.link(bus.GRAB,(1.302-.227,.721-.166,1.107+.541),
           (1.302-.227,.721+.166,1.107+.541),.018)
    cuts = Counter()
    for key,faces in old._faces_by_mat.items():
        for tri in faces:
            xyz = [old._verts[v-1] for v,_,_ in tri]
            cuts[(key,*(f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in xyz))]+=1
    return cuts


def _tube(b,mat,path,radii,axis=(0.,1.,0.),n=12):
    _sweep(b.mb,mat,np.asarray(path)*1000.,np.asarray(radii)*1000.,axis,n)


def _sleeve(b,i,d,elbow,wrist):
    cloth = riders._COATS[i]
    x,y,z,_,_ = riders._SEATS[i]
    scale = riders._POSES[i][2]
    root = np.array([x-.003,y+d*.153*scale,z+.388*scale])
    e,w = np.asarray(elbow),np.asarray(wrist)
    line = e-root
    end = w-e
    # A continuous bent sleeve over the driver's elbow. Round the inside
    # crease to avoid folding the underside back over the forearm.
    upper = line/np.linalg.norm(line)
    lower = end/np.linalg.norm(end)
    turn = np.arccos(np.clip(upper@lower,-1.,1.))
    if .086*np.tan(turn*.5)<.74*min(np.linalg.norm(line),np.linalg.norm(end)):
        radius = .086
        radial = (lower-upper*np.cos(turn))/np.sin(turn)
        distance = radius*np.tan(turn*.5)
        a = e-distance*upper
        c = e+distance*lower
        poles = [root-.027*upper,root,root*.62+a*.38,root*.34+a*.66,a]
        rad = [.039,.064,.074,.077,.073]
        for t in np.arange(1,11)/10.:
            q = a+radius*(upper*sin(t*turn)+radial*(1.-cos(t*turn)))
            poles.append(q)
            rad.append(.067-.009*t+.003*cos(7.*np.pi*t))
        for t,r in ((.22,.057),(.38,.051),(.53,.054),(.69,.047),(.82,.048),(.937,.038)):
            poles.append(c*(1.-t)+w*t)
            rad.append(r)
        _tube(b,cloth,poles,rad,n=18)
        trim = _CUFF if i==5 else _DARK
        b.link(trim,w-.119*end,w,.042,.034,16)
        b.link(cloth,w-.163*end,w-.102*end,.047,.046,16)
        b.link(trim,w-.103*end,w-.091*end,.047,.047,16)
        return
    # Taper into a tight compression fold at the crook. No end ball.
    _tube(b,cloth,[root+t*line for t in (-.14,-.077,.04,.235,.449,.611,.652,
          .705,.821,.891,.966,1.04,1.11)],np.array([
          .038,.063,.081,.077,.071,.067,.063,.068,.063,.059,.063,.061,.048])*scale,n=16)
    _tube(b,cloth,[e+t*end for t in (-.135,-.05,.084,.165,.223,.31,.471,.647,
          .765,.812,.87,.944)],np.array([
          .044,.059,.063,.057,.064,.062,.058,.052,.049,.052,.049,.038])*scale,n=16)
    b.link(_DARK,e+.846*end,w,.044,.037,14)
    b.link(cloth,e+.802*end,e+.878*end,.049,.049,14)


def _grasp(b,mat,centre,forward,outer,along):
    """Metacarpals and five fingers around a bar with a 17–18 mm radius.

    The frame is local to each radial grip, or to the transverse seat rail.
    The axial offsets keep fingertips on the solid part of the bar.
    """
    base = np.asarray(centre)
    def pt(x,y,z):
        return base+x*forward+y*outer+z*along
    wrist = pt(-.077,.011,-.018)
    _tube(b,mat,[wrist,pt(-.064,.016,-.014),pt(-.046,.023,-.009),
                 pt(-.028,.029,-.004),pt(-.008,.031,.001),pt(.006,.03,.001)],
          [( .023,.017),(.027,.017),(.034,.016),(.038,.015),(.034,.013),(.026,.01)],
          along,14)
    for j,t in enumerate((.027,.009,-.009,-.026)):
        p = [pt(f,r,t+w) for f,r,w in ((-.023,.031,-.003),(-.004,.03,0.),
             (.011,.025,.001),(.023,.014,.001),(.026,-.002,0.),
             (.021,-.015,0.),(.013,-.021,-.002))]
        _tube(b,mat,p,np.array([.009,.0097,.009,.0086,.008,.007,.004])*
              (.877 if j==3 else 1.),along,n=8)
    _tube(b,mat,[pt(f,r,w) for f,r,w in ((-.056,.009,-.011),(-.043,-.004,.001),
              (-.032,-.013,.018),(-.023,-.021,.026),(-.007,-.024,.032))],
          [.018,.017,.014,.012,.008],along,n=10)
    return wrist


def _driver(b):
    x,y,z = riders._SEATS[5][:3]
    # Keep the original hip height and neck. A close work jacket covers the
    # R27 legs and reaches the retained R20 neck inside the rolled facing.
    rows = ((-.014,-.015,.15,.164),(.067,.002,.16,.171),(.157,-.004,.142,.173),
            (.192,-.01,.138,.165),(.215,-.008,.142,.175),(.335,-.005,.143,.184),
            (.397,-.011,.138,.193),(.437,-.008,.133,.179),(.469,.008,.101,.144),
            (.488,.022,.083,.104))
    b.shell(_NAVY,[(z+h,x+dx,y,u,v) for h,dx,u,v in rows],22,.753)
    b.shell(_CUFF,[(z+h,x+dx,y,u,v) for h,dx,u,v in (
              (.45,.012,.107,.117),(.477,.014,.108,.119),(.504,.017,.096,.102),
              (.512,.019,.081,.094),(.503,.022,.071,.071))],20)
    _band(b,_CUFF,[(x+dx+u+.002,y,z+h) for h,dx,u,v in rows[1:]],.006)
    for d in (-1,1):
        _tube(b,"r12_cabin",[(x+dx,y+d*dy,z+h) for dx,dy,h in
              ((-.021,.092,.506),(.057,.104,.484),(.108,.064,.461),
               (.124,.039,.423),(.136,.008,.396))],[.008,.012,.016,.012,.006],n=10)
    # Chest tab and webbing, with the shoulder guide attached to the seat.
    b.box(2.733,.419,1.391,.019,.078,.039,"r12_canvas")
    b.box(2.745,.419,1.413,.009,.063,.011,_NAVY)
    b.box(2.382,.669,1.524,.071,.046,.081,_CUFF)
    belt = [(2.396,.664,1.581),(2.504,.674,1.546),(2.604,.666,1.506),
            (2.663,.645,1.498),(2.717,.607,1.447),(2.749,.567,1.396),
            (2.756,.506,1.342),(2.752,.449,1.282),(2.74,.399,1.189),(2.655,.341,1.113)]
    _tube(b,_TAPE,belt,[(.021,.003)]*len(belt),(0.,.6,-.8),n=10)
    hub = np.array([2.972,.504,1.356])
    up = np.array([.082,0.,.15])/.171
    up /= np.linalg.norm(up)
    normal = np.array([up[2],0.,-up[0]])
    axial = np.array([0.,1.,0.])
    rings = []
    for a in np.arange(56)*tau/56.:
        radial = up*cos(a)+axial*sin(a)
        rings.append([tuple(hub+radial*(.171+.017*cos(t))+normal*.016*sin(t))
                      for t in np.arange(12)*tau/12.])
    b.mb.add_loft(rings,bus.BLACK,closed_u=True)
    for d in (-1,1):
        a = radians(19. if d>0 else 26.)
        radial = axial*d*cos(a)+up*sin(a)
        tangent = up*cos(a)-axial*d*sin(a)
        wrist = _grasp(b,"r14_skin_0",hub+.171*radial,normal,radial,tangent)
        _sleeve(b,5,d,(2.729,.505+.213*d,1.233+.016*d),wrist)
        b.link(bus.GREY,hub+axial*.051*d,hub+axial*.163*d-up*.036,.023,.018,10)
    b.link(bus.GREY,hub-up*.024,hub-up*.165,.027,.016,10)

def _window_rider(b):
    """Give the outboard hand a real gripping space above the next seat."""
    channel = [(1.075,.555,1.613),(1.069,.555,1.673),(1.06,.565,1.695),
               (1.052,.584,1.706),(1.05,.612,1.71),(1.05,.842,1.71),
               (1.059,.863,1.705),(1.066,.88,1.691),(1.072,.887,1.672),
               (1.075,.887,1.613)]
    _tube(b,bus.GRAB,channel,[.017]*len(channel),axis=(1.,0.,0.))
    for y in (.555,.887):
        b.link(_TAPE,(1.075,y,1.62),(1.073,y,1.656),.022,n=9)
    wrist = _grasp(b,"r14_skin_1",np.array([1.05,.781,1.71]),
                   np.array([.74,0.,.673]),np.array([-.646,0.,.71]),np.array([0.,-1.,0.]))
    _sleeve(b,3,1,(.781,.89,1.464),wrist)
    # Canvas satchel planted on the knees. The inner hand anchors a strap.
    b.shell(_CANVAS,[(1.077,.774,.705,.064,.13),(1.109,.781,.708,.087,.146),
                     (1.269,.774,.709,.078,.15),(1.304,.772,.709,.062,.145),
                     (1.313,.774,.709,.023,.115)],18,.445)
    for d in (-1,1):
        x = .772+.044*d
        _tube(b,_EDGE,[(x,.614,1.25),(x,.625,1.328),(x,.658,1.361),
                       (x,.736,1.369),(x,.771,1.334),(x,.785,1.254)],
              [.009]*6,axis=(1.,0.,0.),n=8)
    b.box(.851,.707,1.167,.012,.199,.087,_EDGE)
    b.box(.858,.707,1.214,.009,.034,.019,bus.TRIM)
    _sleeve(b,3,-1,(.581,.546,1.173),(.672,.58,1.279))
    _tube(b,"r14_skin_1",[(.665,.576,1.268),(.68,.586,1.29),
          (.708,.602,1.316),(.731,.609,1.321)],
          [(.019,.017),(.024,.021),(.03,.018),(.029,.015)],n=10)
    for k in range(4):
        y = .589+.014*k
        _tube(b,"r14_skin_1",[(.708,y,1.314),(.729,y+.006,1.325),
              (.745,y+.01,1.324),(.754,y+.012,1.309)],
              [.009,.008,.007,.005],axis=(0.,1.,0.),n=7)


def _cap(b):
    """Folded watch cap on the phone passenger, following the R27 head pose."""
    x,y,z,_,_ = riders._SEATS[2]
    yaw,down,_ = riders._POSES[2]
    r = _rotation(radians(-down),radians(yaw))
    origin = np.array([x+.019,y,z+.513])
    rows = []
    for h,dx,rx,ry in (
         (.659,.01,.097,.074),(.655,.011,.117,.084),
         (.662,.012,.127,.091),(.704,.012,.128,.093),(.71,.012,.125,.09),
         (.709,.012,.119,.087),(.744,.008,.124,.085),
         (.777,-.001,.112,.079),(.806,-.012,.092,.063),
         (.828,-.022,.061,.044),(.838,-.024,.027,.022),
         (.84,-.023,.006,.005)):
        row = []
        for t in np.arange(48)*tau/48.:
            wave = .0019*sin(12*t+12*h)+.0011*cos(6*t)
            angle = .048*cos(t)*np.clip((.82-h)/.118,0.,1.)
            row.append(tuple(np.array([dx+(rx+wave)*cos(t),(ry+wave)*sin(t),
                          h+angle-.513])@r+origin))
        rows.append(row)
    b.mb.add_loft(rows,_HAT,cap_end=True,uv_scale_m=.311)
    _band(b,_CUFF,rows[3]+rows[3][:1],.002)


def _reader(b):
    """The rearward of the front two readers cradles an upright phone."""
    x,y,z,_,_ = riders._SEATS[2]
    origin = np.array([x+.351,y-.022,z+.331])
    angle = radians(23.)
    vertical = np.array([sin(angle),0.,cos(angle)])
    lateral = np.array([0.,1.,0.])
    forward = np.cross(lateral,vertical)
    def pt(a,c,t):
        return origin+a*forward+c*lateral+t*vertical
    def block(material,offset,width,height,thick):
        rows = [[tuple(pt(a,d*width,t*height)) for d,t in
                ((-1,-1),(1,-1),(1,1),(-1,1))] for a in (offset,offset+thick)]
        b.mb.add_loft(rows,material,cap_start=True,cap_end=True)
    block(_TAPE,-.007,.038,.076,.014)
    block(_INK,-.009,.034,.069,.003)
    b.link(bus.LENS,pt(.006,-.021,.057),pt(.009,-.021,.057),.009,n=10)
    for d in (-1,1):
        skin = "r14_skin_2"
        rise = -.033 if d<0 else -.013
        def node(a,c,t):
            return pt(a,c*d,t+rise)
        wrist = node(-.034,.077,-.041)
        _sleeve(b,2,d,(x+.084,y+d*.178,z+.168+.009*d),wrist)
        path = [wrist,node(-.024,.071,-.031),node(-.01,.058,-.018),
                node(.001,.055,-.004),node(.009,.048,.006)]
        _tube(b,skin,path,[(.018,.019),(.023,.017),(.029,.017),(.032,.015),
              (.028,.012)],axis=vertical)
        for i in range(4):
            h = .023-.014*i
            _tube(b,skin,[node(.003,.057,h),node(.013,.044,h),
                  node(.017,.033,h+.002),node(.015,.015+.002*i,h+.003)],
                  [.0086,.008,.007,.0045],axis=vertical,n=7)
        _tube(b,skin,[node(-.01,.051,-.014),node(-.019,.04,.006),
              node(-.021,.031,.016),node(-.017,.015,.021)],
              [.012,.011,.009,.007],axis=vertical,n=8)


def _book(b):
    """A folded booklet and relaxed asymmetric grip on the door side."""
    x,y,z,_,_ = riders._SEATS[4]
    paper = "r13_pearl"
    def at(a,t):
        return np.array([x+.334+.127*t-.015*abs(a),y+.128*a,
                         z+.242+.146*t+.026*abs(a)+.002*sin(a*4.)])
    for d in (-1,1):
        sheet = [[tuple(at(a*d,t)) for a in (0.,.21,.45,.81,1.)]
                 for t in (0.,.5,1.)]
        b.mb.add_loft(sheet,paper,closed_v=False,flip=d>0)
        back = [[tuple(np.asarray(p)+[.004,0.,-.004]) for p in row] for row in sheet]
        b.mb.add_loft(back,_CANVAS,closed_v=False,flip=d<0)
        b.mb.add_loft([sheet[-1],back[-1]],paper,closed_v=False,flip=d<0)
        b.mb.add_loft([[r[-1] for r in sheet],[r[-1] for r in back]],paper,
                      closed_v=False,flip=d>0)
        b.mb.add_loft([sheet[0],back[0]],paper,closed_v=False,flip=d>0)
        # A printed heading and short rules follow the fold of the paper.
        for j in range(6):
            t = .545+j*.062
            u = np.array([-.0015,0.,.0015])
            b.link(bus.GREY,at(.14*d,t)+u,at((.85-.09*(j%3))*d,t)+u,.0013,n=5)
        b.link(_INK,at(.14*d,.929)+u,at(.71*d,.929)+u,.003,n=6)
        base = at(.916*d,.214+.061*d)
        wrist = base+[-.081,d*.021,-.071]
        _sleeve(b,4,d,(x+.131,y+d*.174,z+.145+.023*d),wrist)
        def palm(a,c,t):
            return base+[a,c*d,t]
        _tube(b,"r14_skin_0",[wrist,palm(-.05,.018,-.04),palm(-.031,.017,-.031),
              palm(.004,.017,-.019),palm(.015,.011,-.012)],
              [.018,.023,.024,.022,.015],n=10)
        for k in range(4):
            t = .017-k*.014
            _tube(b,"r14_skin_0",[palm(.012,.016,t-.009),palm(.027,.006,t-.002),
                  palm(.029,-.009,t+.007),palm(.023,-.025,t+.013)],
                  [.008,.008,.007,.005],axis=(0.,0.,1.),n=7)
        _tube(b,"r14_skin_0",[palm(-.041,.014,-.03),palm(-.033,.004,-.008),
            palm(-.025,-.011,.002),palm(-.015,-.023,.013)],
            [.012,.012,.01,.007],n=8)

def _fittings(b):
    # A driver's cushion, padded back and head support sit inside the grab
    # handle, on two separate steel posts behind the driver's head.
    b.shell(_SEAT,[(z,x,.505,dx,dy) for z,x,dx,dy in
          ((1.055,2.467,.062,.171),(1.198,2.466,.063,.193),
           (1.409,2.439,.054,.184),(1.557,2.418,.041,.136))],18,.49)
    for d in (-1,1):
        y = .505+d*.084
        b.link(bus.TRIM,(2.392,y,1.547),(2.386,y,1.686),.009,n=10)
    b.shell(_SEAT,[(z,x,.505,u,v) for z,x,u,v in
          ((1.641,2.399,.058,.117),(1.665,2.402,.083,.144),
           (1.719,2.398,.084,.149),(1.774,2.393,.078,.144),
           (1.796,2.391,.057,.12))],20,.49)
    # Recessed instrument hood and controls above the old dash moulding.
    b.shell(bus.BLACK,[(z,x,.508,u,v) for z,x,u,v in
          ((1.33,3.208,.146,.186),(1.365,3.203,.144,.176),
           (1.402,3.214,.121,.145),(1.422,3.221,.081,.104))],18,.62)
    b.box(3.062,.508,1.341,.015,.254,.052,_INK)
    for i in range(4):
        b.box(3.125,.741+i*.027,1.338,.051,.019,.018,bus.GREY)
    # Suspended hand strap ferrules, coloured stop buttons and grip seams.
    for d in (-1,1):
        y = d*.518
        for j in range(8):
            x = -2.39+j*.60
            b.link(_TAPE,(x,y,2.148),(x,y,2.19),.024,n=9)
            b.link(bus.BLACK,(x,y,2.028),(x,y,2.063),.017,n=8)
            b.link(_CUFF,(x-.049,y,1.948),(x+.049,y,1.948),.014,n=10)
        for x in (-1.316,1.382):
            b.link(_TAPE,(x,y,1.259),(x,y,1.367),.026,n=12)
            b.link(bus.AMBER,(x,y-.021*d,1.313),(x,y-.034*d,1.313),.019,n=10)


def _camera(scene):
    actor = next(a for a in scene["props"] if a["id"]==bus.CAR)
    p = actor["position_en_m"]
    t = radians(actor["bearing_deg"])
    f,l = 2.704,2.902
    c = next(a for a in scene["cameras"] if a["id"]=="Shuttle")
    scene["cameras"].append(dict(c,id="CoachCab",focus_id=bus.CAR,
        position_en_m=[p[0]+f*sin(t)-l*cos(t),p[1]+f*cos(t)+l*sin(t),0.],
        height_above_surface_m=1.689,bearing_deg=(actor["bearing_deg"]+91.16)%360.,
        pitch_deg=-3.73,hfov_deg=41.,
        description="Shuttle through the side window, wheel grip, belt and dashboard"))


def finish_coachcab(scene,folder):
    if scene.get("r56_coachcab"):
        return
    if not any(a["parent"]==bus.CAR for a in scene["r37_busglass"]):
        raise ValueError("R56 requires the R37 split coach panes")
    root = Path(folder)
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    spec = specs[bus.BODY]
    body = MeshBuilder(bus.BODY)
    cuts = _remove()
    _retain(body,(root/spec["obj_path"]).read_text("utf8"),cuts)
    if any(cuts.values()):
        raise ValueError("R56 requires R27 occupants and the original driving position")
    _materials(scene["materials"])
    # Use independent cabin tints. Preserve the original head UVs and poses.
    slots = {f"r14_face_{j}":f"r56_traveller_{j}" for j in range(3)}
    for old,new in slots.items():
        body._faces_by_mat[new] = body._faces_by_mat.pop(old)
    hair = body._faces_by_mat["r14_hair_0"]
    sel = [f for f in hair if body._verts[f[0][0]-1][0]>2.]
    body._faces_by_mat[_GREY] = sel
    body._faces_by_mat["r14_hair_0"] = [f for f in hair if body._verts[f[0][0]-1][0]<=2.]
    cab = MeshBuilder()
    b = riders._part(cab)
    _driver(b)
    _window_rider(b)
    _reader(b)
    _cap(b)
    _book(b)
    _fittings(b)
    bus._smooth(cab)
    bus.share_smooth_vertices(cab)
    riders._append(body,cab)
    groups = body._faces_by_mat
    order = [slots.get(k,k) for k in spec["materials"]]
    body._faces_by_mat = {k:groups[k] for k in order+list(groups)}
    p = np.asarray(body._verts)
    if (not np.allclose([p.min(0),p.max(0)],riders.shuttle.EXPECTED,atol=.00001,rtol=0.) or
            len(body.materials_used)>60 or set(body.materials_used)&set(specs[PANES]["materials"]) or
            any(scene["materials"][m]["translucent_glass"] for m in body.materials_used)):
        raise ValueError("R56 opaque coach bounds or materials changed")
    rel = "meshes/R56_Shuttle.obj"
    body.export_obj(root/rel)
    spec.update(obj_path=rel,materials=body.materials_used)
    for key in ("r56_meshes","r09_import_normals"):
        ids = scene.setdefault(key,[])
        if bus.BODY not in ids:
            ids.append(bus.BODY)
    _camera(scene)
    scene["r56_coachcab"] = dict(body=bus.BODY,panes=PANES,occupants=6,
                                   rim_radius_m=.171,handrail_height_m=1.71)
