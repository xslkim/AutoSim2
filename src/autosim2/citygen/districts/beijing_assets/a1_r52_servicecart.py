"""R52. Fit out the existing yellow A1 van, parked beside the R44 cleaner.

The compact white/green machine and blue seat already exist. The closed
shutter, fittings and two low coral stools are scenic interpretations of
the Hongda frontage. The painted motifs are drawn here from scratch. No
photographs are read. Local X points to the crossing, -Y towards Hongda.
"""
from collections import Counter
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_mall import _retain
from .a1_r14_commuters import _append
from .a1_r19_service import ENAMEL, MID, lacquer_normal
from .a1_r26_streetkit import _press
from .a1_r29_portrait import _compact

_VAN = "R52_ServiceCart"
_SEATS = "R52_ServiceStools"
_SHELL = "r52_custard"
_EDGE = "r52_mustard"
_SEAL = "r52_service_seal"
_INOX = "r52_brushed"
_CAP = "r52_service_cap"
_CORAL = "r52_coral"
_ROSE = "r52_rose"


def _paint(scene,root):
    """Common x/z projection for the steel body and the folded side hatch."""
    mats = scene["materials"]
    for key,rgb,rough,metal in (
        (_EDGE,(.804,.411,.038),.343,.202),(_SEAL,(.038,.032,.027),.59,.08),
        (_INOX,(.429,.424,.389),.371,.743),(_CAP,(.207,.174,.124),.386,.47),
        (_CORAL,(.788,.187,.19),.391,.006),(_ROSE,(.876,.28,.275),.432,.008),
    ):
        mats[key] = dict(mats["metal_silver_clad"],base_color=list(rgb),
                         texture_id=None,normal_texture_id=None,roughness_texture_id=None,
                         roughness=rough,metallic=metal,specular=.397)

    mats["r52_optic"] = dict(mats["r12_park_lens"],base_color=[.16,.199,.215],roughness=.115)
    cols,rows = 1536,768
    paint = Image.new("RGB",(2*cols,2*rows),(243,191,28))
    pen = ImageDraw.Draw(paint)
    def uv(x,z):
        return round((x+2.5)*2*cols/5.),round((2.5-z)*2*rows/2.5)
    def line(ink,width,*pts):
        pen.line([uv(x,z) for x,z in pts],fill=ink,width=max(1,round(width*cols*.4)),
                 joint="curve")
    def oval(ink,x,z,w,h):
        pen.ellipse((*uv(x-w,z+h),*uv(x+w,z-h)),fill=ink)
    def fill(ink,*pts):
        pen.polygon([uv(x,z) for x,z in pts],fill=ink)
    rust = (152,70,32)
    gold = (240,166,29)
    pale = (253,236,175)
    cream = (251,246,219)
    tea = (107,61,35)
    leaf = (112,133,75)
    # A stylised bamboo tray and three pleated buns, occupying the small
    # rear half of the shutter. No commercial marks or copied lettering.
    def bun(x,z,k):
        oval(pale,x,z,.125*k,.079*k)
        oval(cream,x-.004*k,z+.016*k,.119*k,.072*k)
        for j in (-2,-1,0,1,2):
            line((230,202,138),.0058*k,(x+.007*k*j,z+.087*k),
                 (x+.028*k*j,z+.062*k),(x+.038*k*j,z+.036*k))
        oval(gold,x,z+.085*k,.021*k,.008*k)
    for x,width in ((-1.51,.268),(-.958,.171)):
        for j in range(3):
            z = 1.352+.052*j
            line(pale,.009,(x+.015*j,z),(x+width+.023*j,z+.006))
    oval(gold,-1.193,1.476,.389,.264)
    oval(pale,-1.193,1.488,.313,.207)
    oval(rust,-1.196,1.395,.345,.098)
    oval(leaf,-1.196,1.404,.306,.079)
    bun(-1.192,1.537,1.13)
    bun(-1.336,1.458,1.03)
    bun(-1.048,1.46,1.07)
    for j in range(3):
        x = -1.295+.103*j
        line(cream,.012, *((x+.021*sin(t*5.9+j),1.647+.096*t)
                          for t in np.linspace(0.,1.,16)))
    for j in range(3):
        z = 1.294+.037*j
        line((192,102,29),.02,(-1.467,z+.036),(-1.337,z),(-1.048,z),(-.914,z+.036))
    # Round, wordless door motif and broken reflective film over the sills.
    for color,r in ((rust,.171),(gold,.159),(pale,.144)):
        oval(color,.751,.706,r,r)
    line(rust,.022,(.64,.688),(.689,.639),(.811,.639),(.865,.688))
    line(tea,.015,(.641,.692),(.866,.692))
    for j in range(3):
        x = .701+j*.052
        line(rust,.014,*((x+.013*sin(t*5.7),.717+.072*t) for t in np.linspace(0.,1.,17)))
    for j in range(6):
        x = -1.978+j*.306
        fill(cream if j%2==0 else rust,(x,.838),(x+.137,.838),(x+.137,.87),(x,.87))
    for d in range(3):
        z = 1.51+.053*d
        line(pale,.017,(-.664,z),(-.364+d*.046,z))
    # Dry wheel spray, streaks below the rain lip, discoloured rocker and
    # slight orange-peel relief. Keep glazing and lamps on the original rig.
    rng = np.random.default_rng(520316)
    def field(w,h):
        a = rng.normal(size=(h,w)).astype("f")
        return np.asarray(Image.fromarray(a).resize((cols,rows),Image.Resampling.BICUBIC))
    x = ((np.arange(cols,dtype="f")+.5)/cols*5.-2.5)[None,:]
    z = (2.5-(np.arange(rows,dtype="f")+.5)/rows*2.5)[:,None]
    grain = field(cols,rows)
    aerosol = np.exp(-np.maximum(0.,z-.166)*4.32)
    arch = np.hypot(abs(x)-1.421,z-.342)
    aerosol = aerosol+.81*np.exp(-((arch-.427)/.127)**2)
    streak = np.maximum(0.,field(283,14)-.6)*np.exp(-abs(z-1.811)*4.64)
    grit = np.maximum(grain-1.21,0.)
    dirt = np.clip(aerosol*(.51+.16*field(100,38)+.12*grain+.58*grit)
                   +.105*streak+.013*grit,0.,1.)
    value = np.asarray(paint.resize((cols,rows),Image.Resampling.LANCZOS),dtype="f")
    rgb = value*(1.-.477*dirt[:,:,None])+dirt[:,:,None]*[10.,12.,15.]
    rgb += (1.91*grain+2.34*field(17,11))[:,:,None]
    rms = 69.+103.*dirt+3.1*grain+3.7*field(22,12)
    rough = np.broadcast_to(rms[:,:,None],rgb.shape)
    normal = lacquer_normal(.012*grain+.119*dirt+.036*field(374,144))
    mat = dict(mats[ENAMEL],roughness=.276,metallic=.185,specular=.506)
    for key,img in (("texture_id",rgb),("roughness_texture_id",rough),
                    ("normal_texture_id",normal)):
        name = _SHELL+"_"+key.removesuffix("_id")
        path = f"textures/{name}.png"
        Image.fromarray(np.clip(img,0.,255.).astype("uint8")).save(root/path,compress_level=2)
        scene["textures"].append(dict(id=name,path=path,srgb=key=="texture_id",source="generated"))
        mat[key] = name
    mats[_SHELL] = mat


def _side(m,x,z,w,h,depth,front,r,key,d=-1,slope=.0):
    """Bevelled X/Z sheet, returned to the double-curved van pressing."""
    rings = []
    lip = min((front-depth)*.28,r*.37,.006)
    for b,t in ((depth,lip),(depth+lip,0.),(front-lip,0.),(front,lip)):
        row = []
        for k,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(5):
                a = (k+j*.25)*tau*.25
                px = x+u*(w*.5-r)+(r-t)*cos(a)
                pz = z+v*(h*.5-r)+(r-t)*sin(a)
                row.append((px,d*(b-slope*(pz-1.49)),pz))
        rings.append(row)
    m.add_loft(rings,key,cap_start=True,cap_end=True,flip=d>0,uv_scale_m=.5)


def _hatch(m,p):
    """Closed rain shutter, recessed gasket, fold-up sill and keyed catches."""
    def panel(*args):
        _side(m,*args,slope=.098)
    panel(-.955,1.494,2.135,.769,.726,.899,.052,_EDGE)
    panel(-.955,1.491,2.094,.727,.896,.905,.042,_SEAL)
    panel(-.955,1.491,2.066,.697,.899,.921,.036,_SHELL)
    # Narrow eave fixed over the hinge line with two pressed returns.
    panel(-.955,1.88,2.19,.045,.765,.952,.014,_EDGE)
    panel(-.955,1.88,2.143,.027,.948,.958,.009,_SHELL)
    for x in (-1.764,-.951,-.196):
        p.link(_INOX,(x-.08,-.898,1.842),(x+.08,-.898,1.842),.014,n=10)
        for dx in (-.062,.062):
            p.box(x+dx,-.887,1.827,.027,.028,.043,_CAP)
    # At the lower edge a stowed counter is carried on slotted cleats.
    _side(m,-.981,1.084,2.16,.054,.82,.981,.015,_CAP)
    _side(m,-.981,1.093,2.146,.026,.948,.991,.011,_INOX)
    _side(m,-.981,1.075,2.071,.009,.972,.989,.004,_SEAL)
    for x in (-1.826,-.234):
        panel(x,1.29,.083,.184,.918,.929,.013,_EDGE)
        panel(x,1.288,.068,.166,.924,.934,.012,_CAP)
        panel(x,1.302,.04,.129,.932,.951,.01,_SEAL)
        p.link(_INOX,(x,-.98,1.236),(x,-.971,1.312),.011,n=9)
        for z in (1.224,1.353):
            y = -.934+.098*(z-1.49)
            p.link(_INOX,(x,y+.002,z),(x,y-.019,z),.008,n=9)
        p.box(x,-.934,1.016,.049,.059,.043,_CAP)
        p.box(x,-.946,1.051,.033,.078,.047,_INOX)
    # Two gentle press lines stop short of the release levers.
    for z in (1.169,1.801):
        panel(-.978,z,1.858,.013,.917,.924,.005,_EDGE)
    for x in (-1.924,.013):
        for z in (1.21,1.49,1.776):
            y = -.914+.098*(z-1.49)
            p.link(_INOX,(x,y,z),(x,y-.01,z),.006,n=8)
    # Rear-quarter ventilation, on the narrow pillar behind the door.
    panel(-2.123,1.483,.143,.368,.695,.854,.021,_EDGE)
    panel(-2.123,1.483,.116,.329,.845,.86,.015,_CAP)
    for z in np.linspace(1.353,1.61,8):
        panel(-2.123,z,.098,.021,.857,.865,.006,_SEAL)
        panel(-2.123,z+.007,.106,.008,.86,.872,.003,_INOX)


def _details(m):
    p = _Part(m,(0.,0.),0.,90.)
    _hatch(m,p)
    # Opposite panel stays a conventional access door. Install narrow
    # scuff protection, amber side repeaters and roof fasteners.
    from .a1_r19_service import _Service
    van = _Service(MeshBuilder(),True,1)
    for d in (-1,1):
        for key,z,r in ((_SEAL,.414,.016),(_EDGE,.435,.008)):
            xs = np.linspace(-.923,.916,13)
            y = d*np.array([van.skin(x,z)+.006 for x in xs])
            for j in range(len(xs)-1):
                p.link(key,(xs[j],y[j],z),(xs[j+1],y[j+1],z),r,n=7)
        for x in (-2.045,2.006):
            z = .616
            y = van.skin(x,z)
            _side(m,x,z,.138,.064,y-.023,y+.019,.024,_SEAL,d)
            _side(m,x,z,.122,.048,y+.017,y+.026,.019,"r19_service_amber",d)
            for dx in (-.045,-.03,-.015,0.,.015,.03,.045):
                p.link(_EDGE,(x+dx,d*(y+.026),z-.016),
                       (x+dx,d*(y+.026),z+.016),.0017,n=5)
        for x in (-1.79,-1.31,-.83,-.35,.13,.61):
            p.link(_CAP,(x,d*.766,1.926),(x,d*.784,1.926),.0058,n=8)
        # Low stainless running board below the step, with three rubber
        # flutes. Both plinths return behind the existing sill.
        for x in (-.644,.505):
            p.box(x,d*.857,.15,.086,.214,.057,_SEAL)
        _press(p,-.061,d*.906,((.174,1.673,.142,.027),(.183,1.69,.15,.032),
                              (.206,1.69,.15,.032),(.211,1.686,.144,.03)),_INOX)
        for y in (.921,.941,.96):
            p.box(-.061,d*y,.21,1.562,.012,.006,_SEAL)

def _lamps(m,detail):
    """Replace only the R19 tubes over the grille with parked lamp clusters."""
    points = np.asarray(m._verts)
    for k,count in (("r12_park_lens",232),("r19_service_amber",40),
                    ("r12_satin",128),("metal_dark",160)):
        faces = m._faces_by_mat[k]
        vertices = points[np.asarray(faces)[:,:,0]-1]
        xyz = vertices.mean(1)
        x,y,z = xyz.T
        mask = (x>2.04)&(z>.64)&(z<.94)&(abs(y)>.413)
        if k=="metal_dark":
            flank = abs(vertices[:,:,1])
            mask = (x>2.04)&(z>.64)&(z<.94)&(abs(y)>.396)&(np.ptp(flank,axis=1)>1.e-6)
        if k=="r12_satin":
            # The inner bezel nearly touches the grille surround.
            mask = (x>2.34)&(x<2.401)&(z>.692)&(z<.827)&(abs(y)>.399)
            mask &= (vertices[:,:,2].max(1)<.83)&(vertices[:,:,2].min(1)>.702)
        if mask.sum()!=2*count:
            raise ValueError(f"R19 lens selection changed {k} {mask.sum()} vs {2*count}")
        m._faces_by_mat[k] = [f for flag,f in zip(mask,faces) if not flag]
    p = _Part(detail,(0.,0.),0.,90.)
    a = np.array([(2.36,.416,.749,.03,.88),(2.357,.455,.75,.063,1.),
                  (2.345,.58,.759,.17,1.),(2.328,.648,.765,.32,.98),
                  (2.297,.715,.774,.52,.93),(2.25,.779,.797,.785,.87),
                  (2.194,.833,.818,1.01,.79),(2.136,.87,.84,1.15,.69),
                  (2.078,.89,.864,1.33,.44)])
    u = np.arange(len(a))
    v = np.linspace(0.,len(a)-1,25)
    cx,cy,cz,b,r = [np.interp(v,u,c) for c in a.T]
    for d in (1,-1):
        def pos(j,h,t):
            return (cx[j]+cos(b[j])*h,d*(cy[j]+sin(b[j])*h),cz[j]+r[j]*t)
        section = ((-.066,-.072),(.041,-.086),(.067,-.081),(.076,-.061),
                   (.079,.051),(.07,.068),(.045,.077),(-.063,.061))
        rings = [[pos(j,h,t) for h,t in section] for j in range(len(v))]
        detail.add_loft(rings,"metal_dark",cap_start=True,cap_end=True,flip=d>0)
        for j in range(len(v)-1):
            for key,z0,z1 in ((_INOX,-.074,-.064),("r12_park_lens",.041,.058),
                              ("r12_satin",.059,.064)):
                detail.add_quad(pos(j,.08,z0),pos(j+1,.08,z0),pos(j+1,.08,z1),
                                pos(j,.08,z1),key,flip=d<0)
            if j>=11:
                key = "r19_service_amber" if j>=17 else "r12_park_lens"
                detail.add_quad(pos(j,.079,-.052),pos(j+1,.079,-.052),pos(j+1,.079,.032),
                                pos(j,.079,.032),key,flip=d<0)
                p.link(_CAP,pos(j,.08,-.052),pos(j,.08,.031),.0023,n=6)
        for j in (4,8):
            for key,h0,h1,r0,r1 in ((_SEAL,.065,.084,.064,.062),
                    ("r12_satin",.084,.091,.058,.052),
                    (_CAP,.091,.092,.047,.045),("r12_park_lens",.092,.098,.039,.034),
                    ("r52_optic",.098,.102,.03,.019)):
                p.link(key,pos(j,h0,-.007),pos(j,h1,-.007),r0,r1,n=24)


def _stool(m,x,y,turn,scale,shade):
    """Low injection-moulded seat with splayed feet and four open arches."""
    p = _Part(m,(x,y),0.,90.+turn,scale)
    for a in (-1,1):
        for b in (-1,1):
            rings = []
            for z,t,w in ((0.,.129,.021),(.008,.129,.023),(.016,.128,.023),
                          (.023,.127,.021),(.151,.105,.022),(.188,.099,.029),
                          (.21,.094,.033)):
                rings.append([p.p(t*a+w*u,t*b+w*v,z) for u,v in
                             ((1.,.71),(.71,1.),(-.71,1.),(-1.,.71),(-1.,-.71),
                              (-.71,-1.),(.71,-1.),(1.,-.71))])
            m.add_loft(rings,shade,cap_start=True,cap_end=True)
    # Small webs taper in to the ribs above each opening.
    for face in range(4):
        a = face*tau/4.
        def pos(u,z,inset):
            v = .113+(.18-z)*.16-inset
            return p.p(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z)
        for j in range(12):
            u = -.099+j*.0165
            v = u+.0165
            def arc(t):
                return .159-(t/.099)**4*.054
            for inset in (0.,.012):
                m.add_quad(pos(u,arc(u),inset),pos(v,arc(v),inset),
                           pos(v,.214,inset),pos(u,.214,inset),shade,flip=inset==0.)
            m.add_quad(pos(u,arc(u),0.),pos(u,arc(u),.012),
                       pos(v,arc(v),.012),pos(v,arc(v),0.),shade,flip=True)
    _press(p,0.,0.,((.188,.258,.258,.025),(.194,.274,.274,.034),
                    (.203,.276,.276,.034),(.215,.269,.269,.033),
                    (.221,.252,.252,.032)),shade)
    _press(p,0.,0.,((.22,.09,.024,.011),(.2215,.084,.021,.01)),_CAP)


def _register(scene,root,m):
    path = f"meshes/{m.name}.obj"
    if len(m.materials_used)>60 or set(m.materials_used)-scene["materials"].keys():
        raise ValueError("R52 service vehicle slots")
    m.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=m.name,obj_path=path,materials=m.materials_used,
                                        category="prop",source="generated"))
    for group in ("r09_import_normals","r52_meshes"):
        scene.setdefault(group,[]).append(m.name)


def finish_servicecart(scene,folder):
    """Preserve the R19 van transform, the R44 cleaner and all circulation."""
    if scene.get("r52_servicecart"):
        return
    root = Path(folder)
    props = {p["id"]:p for p in scene["props"]}
    vehicle = props[MID]
    if vehicle["mesh_id"]!=MID or "R19_Cleaner" not in props:
        raise ValueError("Expected A1 service bay before the R52 fit-out")
    if _SEATS in props or any(c["id"]=="ServiceCart" for c in scene["cameras"]):
        raise ValueError("ServiceCart already installed")
    path = next(spec["obj_path"] for spec in scene["custom_meshes"] if spec["id"]==MID)
    _paint(scene,root)
    m = MeshBuilder(_VAN)
    _retain(m,(root/path).read_text("utf8"),Counter())
    detail = MeshBuilder()
    _details(detail)
    _lamps(m,detail)
    for face in detail._faces_by_mat[_SHELL]:
        for v,t,_ in face:
            x,y,z = detail._verts[v-1]
            detail._uvs[t-1] = (.5+x/5.,z/2.5)
    _smooth(detail)
    # Keep the broad shutter planar; the stamped lip has its own return.
    index = len(detail._normals)+1
    detail._normals.append((0.,-.995232,.097533))
    flat = detail._faces_by_mat[_SHELL]
    for j,face in enumerate(flat):
        v = [detail._verts[x-1] for x,t,n in face]
        if max(q[0] for q in v)-min(q[0] for q in v)>.5:
            if max(abs(q[1]+.921-.098*(q[2]-1.49)) for q in v)<1.e-6:
                flat[j] = tuple((x,t,index) for x,t,n in face)
    share_smooth_vertices(detail)
    _append(m,detail,(0.,0.,0.))
    _compact(m)
    _register(scene,root,m)
    vehicle["mesh_id"] = _VAN
    vehicle["material_overrides"] = dict(vehicle["material_overrides"],**{ENAMEL:_SHELL})

    seats = MeshBuilder(_SEATS)
    _stool(seats,-1.913,-1.285,-8.,.955,_CORAL)
    _stool(seats,-1.276,-1.257,11.,1.,_ROSE)
    _smooth(seats)
    share_smooth_vertices(seats)
    _register(scene,root,seats)
    scene["props"].append(dict(vehicle,id=_SEATS,mesh_id=_SEATS,material=_CORAL,
                               material_overrides={},tags=["R52_Service","A1_Parked"]))
    # Low passenger-side inspection from the cycle strip. Both machines
    # stay at their original coordinates and all motion channels survive.
    ref = next(c for c in scene["cameras"] if c["id"]=="ServiceBay")
    x,y,z = vehicle["position_en_m"]
    p = _Part(m,(x,y),z,vehicle["bearing_deg"])
    e,n,_ = p.p(-.56,-7.45,0.)
    scene["cameras"].append(dict(ref,id="ServiceCart",position_en_m=[e,n,0.],
        height_above_surface_m=1.87,bearing_deg=(vehicle["bearing_deg"]-95.54)%360.,
        pitch_deg=-4.14,hfov_deg=66.4,focus_id=MID,
        description="Hongda side, closed service hatch and cleaning cart"))
    scene["r52_servicecart"] = [_VAN,_SEATS]
