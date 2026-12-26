"""Two stationary Hongda service vehicles in their existing local frames.

P02a/b guide the colour blocking and proportions. The roof pressings, cab
trim, access details and weathering are estimates. No reference image input.
"""
from collections import Counter
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r19_cleaner as sweeper, a1_r19_service as service
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_cycles import _pipe
from .a1_r13_mall import _retain
from .a1_r14_commuters import _append
from .a1_r26_streetkit import _press
from .a1_r29_portrait import _compact

VAN = "R52_ServiceCart"
MACHINE = sweeper.MID
CROWN, SHADE, RIM, MUD = "r74_lemon", "r74_weatherstrip", "r74_zinc", "r74_rubber"
SKIRT = "r74_skirt"


def _materials(scene, root):
    mats = scene["materials"]
    for key, rgb, rough, metal in (
        (CROWN, (.946, .738, .105), .34, .183),
        (SHADE, (.076, .069, .058), .55, .055),
        (RIM, (.571, .562, .518), .34, .644),
        (MUD, (.146, .141, .129), .72, .016),
    ):
        mats[key] = dict(mats["metal_dark"], base_color=list(rgb),
                         roughness=rough, metallic=metal)
    # Preserve the original two graphics. This small chart only covers the
    # lower green moulding, in an unbroken side elevation across both arches.
    w, h = 896, 256
    rng = np.random.default_rng(7403)
    x = (np.arange(w, dtype="f")[None, :]+.5)*2.4/w-1.2
    z = .6-(np.arange(h, dtype="f")[:, None]+.5)*.6/h
    def field(a, b):
        noise = Image.fromarray(rng.normal(size=(b,a)).astype("f"))
        return np.asarray(noise.resize((w,h), Image.Resampling.BICUBIC))
    dist = np.hypot(abs(x)-sweeper.AXLE, z-sweeper.RADIUS)
    fine = field(w,h)
    # Low dust on the rocker, salt flecks around the wheel return and a few
    # horizontal rubs through the dirt by the trailing rubber edge.
    mist = .78*np.exp(-np.maximum(0., z-.112)*10.)
    mist = mist+.56*np.exp(-((dist-.269)/.058)**2)
    smear = np.maximum(0., field(24,196)-1.18)*np.exp(-abs(z-.239)*14.)
    dirt = np.clip(mist*(.69+.18*field(57,16)+.19*fine+
                         .65*np.maximum(fine-1.33,0.)**2)+smear*.27, 0., 1.)
    rgb = (np.array([23.,101.,58.])+dirt[...,None]*[89.,11.,26.]
           +(fine*1.8+2.6*field(10,7))[...,None])
    rough = np.repeat((83.+104.*dirt+5.*fine)[...,None],3,axis=2)
    normal = service.lacquer_normal(.016*fine+.127*dirt)
    material = dict(mats[sweeper.GREEN], base_color=[1.,1.,1.], metallic=.136,
                    texture_tint_linear=[1.,1.,1.], uv_scale=[1.,1.])
    for slot, values in (("texture_id",rgb),("normal_texture_id",normal),
                         ("roughness_texture_id",rough)):
        key = SKIRT+"_"+slot
        rel = f"textures/{key}.png"
        Image.fromarray(np.clip(values,0,255).astype("uint8")).save(root/rel,compress_level=2)
        scene["textures"].append(dict(id=key,path=rel,srgb=slot=="texture_id",source="generated"))
        material[slot] = key
    mats[SKIRT] = material


def _crown(original,p):
    """Replace only the nine original cap sections above the intact stock roof."""
    levels = (1.896,1.924,1.954,2.045,2.214,2.288,2.338,2.36,2.371)
    faces = original._faces_by_mat[service.ENAMEL]
    height = np.asarray(original._verts)[:,2]
    old = np.isin(height.round(5),levels)[np.asarray(faces)[:,:,0]-1].all(1)
    if old.sum()!=864:
        raise ValueError("R19 service roof changed")
    original._faces_by_mat[service.ENAMEL] = [f for f,drop in zip(faces,old) if not drop]

    # Taller over the shutter than over the cab. A rolled return, narrow
    # shadow rebate and two long shallow stampings break up the side highlight.
    rows = ((1.903,-2.215,1.283,.714,.123),(1.924,-2.245,1.298,.757,.133),
            (1.941,-2.249,1.286,.764,.13),(1.957,-2.248,1.265,.764,.129),
            (1.969,-2.247,1.249,.749,.129),(1.981,-2.244,1.228,.748,.128),
            (1.998,-2.243,1.196,.752,.131),(2.029,-2.238,1.113,.75,.136),
            (2.088,-2.229,.94,.743,.14),(2.175,-2.211,.688,.73,.141),
            (2.224,-2.193,.538,.721,.148),(2.25,-2.167,.431,.692,.154),
            (2.265,-2.132,.336,.631,.162),(2.273,-2.058,.257,.548,.152))
    sweeper._outer(p.mb, rows, CROWN)
    for d in (-1,1):
        _pipe(p, "r52_mustard", [(-2.162,d*.75,1.969),(-2.088,d*.755,1.969),
                                  (1.093,d*.755,1.969),(1.18,d*.738,1.969)],.006,7)
        for z,w,end in ((2.05,.747,.88),(2.143,.734,.596)):
            _pipe(p, CROWN, [(-2.059,d*(w-.009),z),(-1.997,d*(w+.002),z),
                              (end-.058,d*(w+.002),z),(end,d*(w-.009),z)],.011,9)
    for y in (-.421,-.208,0.,.208,.421):
        _pipe(p, CROWN, [(-2.068,y,2.262),(-2.022,y,2.274),(.185,y,2.274),
                         (.257,y,2.263)],.012,8)


def _cab(p):
    """Welded side opening over the original glass and an inner ceiling return."""
    van = service._Service(MeshBuilder(),True,1)

    def forward(x,z):
        return x+.299*min(1.,max(0.,(z-1.22)/.754))*min(1.,max(0.,(x-.14)/.776))

    for d in (-1,1):
        def panel(x,t,off):
            x,y,z = van.rail(x,t,d)
            return forward(x,z),y+d*off,z

        # Trace the same nested rounded corner contours for the painted
        # flange, rubber extrusion, and its inner lip against the glazing.
        def ring(u, off):
            row = []
            for k,(sx,st) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                rx = .016+u*.076
                rt = .017+u*.087
                x = (1.554-.146*u if sx>0 else .229+.182*u)-sx*rx
                t = (.952-.142*u if st>0 else .022+.082*u)-st*rt
                for j in range(7):
                    a = pi*.5*(k+j/6)
                    row.append((x+rx*cos(a),t+rt*sin(a)))
            dense = []
            for i,pt in enumerate(row):
                x,t = pt
                xb,tb = row[(i+1)%len(row)]
                steps = (25 if i in (6,20) else 14) if i%7==6 else 1
                for f in range(steps):
                    dense.append(panel(x+(xb-x)*f/steps,t+(tb-t)*f/steps,off))
            return dense

        for mat, profile in (
            (CROWN, ((0.,-.02),(0.,.018),(.09,.026),(.69,.027),(.78,.018))),
            (SHADE, ((.78,.018),(.821,.024),(.971,.022),(1.,.016),(1.,-.032))),
            ("r14_hide", ((1.,-.032),(.96,-.052),(.51,-.063),(0.,-.054),(0.,-.02))),
        ):
            p.mb.add_loft([ring(u,off) for u,off in profile],mat,flip=d>0)
        # Divider of the fixed front quarter-light and the mirror base shoe.
        _pipe(p, SHADE, [panel(1.203-.13*t,t,.006)
                         for t in np.linspace(.078,.846,19)],.017,9)
        _pipe(p, "r14_hide", [panel(1.203-.13*t,t,-.007)
                                for t in np.linspace(.078,.846,19)],.017,9)
        p.oval(SHADE,1.364,d*.836,1.189,.095,.047,.073,16)
        # Dark visor and a webbing return inside the B pillar.
        _press(p,1.075,d*.361,((1.788,.075,.468,.017),(1.812,.098,.504,.023),
                              (1.887,.104,.521,.028),(1.902,.082,.493,.022)),"r14_hide")
        _pipe(p,"r12_webbing",[(.119,d*.661,1.775),(.26,d*.653,1.603),
                                (.334,d*.609,1.407),(.571,d*.576,1.163)],.018,8)
    _press(p,.682,0.,((1.871,.944,1.258,.066),(1.892,1.043,1.326,.063),
                       (1.967,1.054,1.396,.084)), "r14_hide")

def _tread(original,p,large):
    """At rest each tyre has a short flattened footprint, no floating black disc."""
    car = service if large else sweeper
    track,axle = car.TRACK,car.AXLE
    radius = service._Service(MeshBuilder(),True,1).r if large else car.RADIUS
    rubber = sweeper.BLACK
    vs = np.asarray(original._verts)
    group = original._faces_by_mat[rubber]
    idx = np.asarray(group)[:,:,0]-1
    tri = vs[idx]
    # Only remove the old flat contact decals immediately beneath the tyres.
    contact = (np.ptp(tri[:,:,2],axis=1)<1.e-7)&(tri[:,0,2]<.006)
    contact &= (abs(abs(tri[:,:,0].mean(1))-axle)<.122)
    contact &= (abs(abs(tri[:,:,1].mean(1))-track)<.092)
    original._faces_by_mat[rubber] = [f for f,drop in zip(group,contact) if not drop]
    x,y,z = vs.T
    band = .115 if large else .072
    affected = (abs(abs(y)-track)<band)&(abs(abs(x)-axle)<.145)&(z<.061)
    # Do not move any wheel trim, brake, undertray or brush vertices.
    tyre = np.hypot(abs(x)-axle,z-radius)
    affected &= (tyre>radius-.026)&(tyre<radius+.0001)
    mask = np.zeros(len(vs),dtype=bool)
    mask[idx[~contact]] = True
    affected &= mask
    for i in np.flatnonzero(affected):
        height = z[i]
        u = min(1.,max(0.,1.-height/.043))
        seat = u*u*(3.-2.*u)
        side = 1 if y[i]>0. else -1
        edge = (abs(y[i])-track)/band
        original._verts[i] = (x[i],y[i]+side*.004*edge*seat,
                              max(0.,height-seat*(.0081 if large else .0055)))

    # The exposed sidewall shoulders and a raised bead get angled highlights.
    for end in (-1,1):
        for d in (-1,1):
            def point(t,r,a):
                return end*axle+r*cos(t),d*(track+a),radius-r*sin(t)
            def lathe(mat,profile):
                rings = [[point(tau*j/64,r,a) for j in range(64)] for r,a in profile]
                p.mb.add_loft(rings,mat,flip=d<0,closed_v=True)
            if large:
                lathe(MUD,((.315,.108),(.312,.113),(.307,.115),(.303,.113),(.301,.109)))
                lathe(RIM,((.234,.103),(.231,.113),(.227,.113),(.217,.105),(.204,.094)))
                lathe(RIM,((.171,.114),(.17,.122),(.165,.124),(.161,.117)))
                # Dished hub cap, pressed retaining ring, axle plug and lugs.
                p.link(RIM,point(0.,0.,.131),point(0.,0.,.143),.051,.044,24)
                p.link(SHADE,point(0.,0.,.142),point(0.,0.,.144),.027,n=20)
                for j in range(6):
                    t = j*tau/6
                    p.link(RIM,point(t,.077,.13),point(t,.077,.141),.011,.009,6)
            else:
                lathe(MUD,((.188,.063),(.188,.07),(.186,.071),(.181,.067),(.18,.061)))
            # Only mould shallow transverse shoulder ribs. The tread patch
            # at the bottom remains continuous and fully on the pavement.
            for k in range(52 if large else 40):
                t = tau*k/(52 if large else 40)+end*.037
                if sin(t)>.87:
                    continue
                a,b = ((.102,.073) if large else (.058,.04))
                r = radius-(.015 if large else .009)
                p.link(MUD,point(t,r,a),point(t+.042,radius-.001,b),.0031,.0027,5)


def _machine(original,p):
    # The original leaf motif and smoked instrument hood are retained.
    # Anchor the bins, strengthen the lower guard and thicken the rear grille.
    material = original._faces_by_mat[sweeper.GREEN]
    # OBJ readers may share texels with other materials. Give the skirt its
    # own projected coordinates without re-charting any adjacent surface.
    coords = {}
    mapped = []
    for face in material:
        tri = []
        for v,_,n in face:
            if v not in coords:
                x,y,z = original._verts[v-1]
                coords[v] = original._add_vt((.5+x/2.4,z/.6))
            tri.append((v,coords[v],n))
        mapped.append(tuple(tri))
    original._faces_by_mat = {(SKIRT if k==sweeper.GREEN else k):
                              (mapped if k==sweeper.GREEN else f)
                              for k,f in original._faces_by_mat.items()}
    for d in (-1,1):
        def edge(x,z,q):
            return x,d*(sweeper._side(z)+q),z
        for x in (-.685,.577):
            # Rubber-backed latch escutcheons, cast returns and release lip.
            for z in (.788,.868):
                p.link("r44_ash_gasket",edge(x,z,-.005),edge(x,z,.012),.026,.022,10)
            p.link(RIM,edge(x,.81,.019),edge(x,.863,.019),.013,.011,9)
        # Wheel-guard rub strip, two exposed end blocks and a broad skid lip.
        for x in (-.312,.312):
            p.link("r44_ash_gasket",(x,d*.504,.231),(x,d*.524,.231),.024,n=9)
            p.link(RIM,(x,d*.524,.231),(x,d*.529,.231),.009,n=6)
        _pipe(p,MUD,[(-.371,d*.501,.162),(-.345,d*.517,.162),
                     (.345,d*.517,.162),(.371,d*.501,.162)],.013,8)
        for z in (.597,1.104):
            q = .011 if z<1. else .009
            _pipe(p,"r44_ash_gasket",[edge(-.689,z,.001),edge(-.646,z,q),
                                       edge(-.601,z,q),edge(-.567,z,.001)],.004,6)
        # Rear intake louvers are separated by darker channels. Follow the
        # shoulder taper rather than embedding the grille in a vertical box.
        for j in range(13):
            z = .727+j*.023
            _pipe(p,"r44_ash_gasket",[edge(-.851,z,-.012),edge(-.833,z,.011),
                                       edge(-.786,z,.012),edge(-.779,z,.003)],.006,7)
        # A shallow amber marker under each end of the sensor bar.
        p.link(SHADE,(.455,d*.276,1.311),(.455,d*.29,1.311),.023,n=14)
        p.link(service.FLASH,(.455,d*.29,1.311),(.455,d*.295,1.311),.017,.015,14)
    # Moulded bumper blade sits immediately above the bristle collars.
    _pipe(p,MUD,[(1.046,-.331,.157),(1.066,-.297,.157),(1.077,-.131,.157),
                 (1.077,.131,.157),(1.066,.297,.157),(1.046,.331,.157)],.015,9)
    p.link("r44_ash_gasket",(1.067,-.229,.333),(1.067,.229,.333),.008,n=9)


def finish_servicefleet(scene,folder):
    if scene.get("r74_servicefleet") or not scene.get("r54_shadowcast"):
        return
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    actors = {a["id"]:a for a in scene["props"]}
    van = actors[service.MID]
    if van["mesh_id"]!=VAN or actors[MACHINE]["mesh_id"]!=MACHINE:
        raise ValueError("Service bay bindings changed")
    _materials(scene,root)
    changes = {}
    for key in (VAN,MACHINE):
        spec = specs[key]
        src = root/spec["obj_path"]
        m = MeshBuilder(key)
        _retain(m,src.read_text("utf8"),Counter())
        before = m.triangle_count
        detail = MeshBuilder()
        p = _Part(detail,(0.,0.),0.,90.)
        if key==VAN:
            _crown(m,p)
            _cab(p)
        else:
            _machine(m,p)
        _tread(m,p,key==VAN)
        _smooth(detail)
        share_smooth_vertices(detail)
        _append(m,detail,(0.,0.,0.))
        _compact(m)
        if any(scene["materials"][slot].get("translucent_glass") for slot in m.materials_used):
            raise ValueError("Opaque body acquired a glass slot")
        path = f"meshes/{key}_r74_fleet.obj"
        m.export_obj(root/path)
        changes[key] = dict(before=before,triangles=m.triangle_count,source_obj=spec["obj_path"])
        spec.update(obj_path=path,materials=m.materials_used)
        scene.setdefault("r74_meshes",[]).append(key)

    # At the original sensor cart position, the outer half of the front
    # left tread and one brush sat over the gap at the taper in the paving.
    # Keep the bodies rigidly paired and place both on the brick field.
    old = scene["r44_sweeper"]
    station = 156.278
    shift = station-old["s"]
    position = sweeper._line_point(sweeper.RJ_ORIGIN,sweeper.RJ_BRG,station,old["r"])
    for uid in (MACHINE,"R44_CleanerLens"):
        actors[uid]["position_en_m"] = [*position,sweeper.Z]
    old["s"] = station

    camera = next(c for c in scene["cameras"] if c["id"]=="ServiceCart")
    frame = _Part(MeshBuilder(),van["position_en_m"][:2],0.,van["bearing_deg"])
    eye = frame.p(-1.26,-7.73,0.)
    scene["cameras"].append(dict(camera,id="ServiceFleet",position_en_m=list(eye),
                                 height_above_surface_m=1.95,bearing_deg=236.18,
                                 hfov_deg=67.,pitch_deg=-8.8,
                                 description="Hongda service van and parked street sweeper"))
    scene["r74_servicefleet"] = dict(estimated=True,models=changes,cleaner_shift_m=shift)
