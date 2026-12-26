"""Parked, compact white/green cleaning machine at the Hongda plaza edge.

P02b supplies silhouette and colour blocking only. The sensor cowl, pickup,
brush hardware and non-verbal leaf artwork are original scenic details.
Local metres, +X toward Rongjing East Street, +Y toward the yellow van.
"""
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r14_bodywork import _lerp, _line
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, HD_BRG, _line_point


MID = "R19_Cleaner"
S,R,Z = 156.57,33.38,.16
# At this chainage the Hongda walk has a nine-degree taper. Follow the
# paving edge rather than the carriageway centre to keep both tyres on it.
AZ = (HD_BRG+180.-9.4)%360.
WHITE = "r19_clean_shell"
GREEN = "r19_clean_skirt"
IVORY = "r19_clean_pearl"
FELT = "r19_clean_brush"
LIME = "r19_clean_lime"
BLACK = "r05_rubber"
GRAPHITE = "r14_piano"
STEEL = "r12_satin"
GLAZE = "r12_lens"
LAMP = "r12_park_lens"
TAIL = "r12_park_red"
RADIUS = .238
AXLE = .712
TRACK = .414
ARCH = .268


def _bind(scene,root):
    m = scene["materials"]
    for name,colour,rgh,metal in (
        (GREEN,[.062,.349,.184],.306,.23),(IVORY,[.812,.833,.801],.343,.184),
        (LIME,[.535,.735,.173],.39,.146),(FELT,[.131,.138,.112],.82,.02)):
        m[name] = dict(m["r12_auto_white"],base_color=colour,roughness=rgh,
                       metallic=metal,specular=.47)
    # Projected onto the curved side pressings. No company name, lettering,
    # phone number or extracted lettering from the panorama.
    w,h = 1536,1024
    im = Image.new("RGB",(w,h),(223,229,222))
    pen = ImageDraw.Draw(im)
    def xy(x,z):
        return round((x+1.2)*w/2.4),round((1.6-z)*h/1.6)
    def oval(x,z,a,b,c):
        pen.ellipse([xy(x-a,z+b),xy(x+a,z-b)],fill=c)
    fern,sea,light,ivory = (45,135,85),(87,175,129),(169,203,74),(231,238,226)
    # An arcing hill, a pair of leaves, and small floating seeds.
    oval(-.069,.501,.785,.148,sea)
    oval(.245,.536,.408,.165,fern)
    for x,z,length,angle,tone in ((.056,.644,.52,.52,sea),
                                  (.014,.65,.383,2.25,fern),(.206,.761,.32,1.124,light)):
        points=[]
        for j in range(49):
            phase = tau*j/49.
            u,v = .5*length*(1+cos(phase)),.198*length*sin(phase)*abs(sin(phase))
            points.append(xy(x+u*cos(angle)-v*sin(angle),z+u*sin(angle)+v*cos(angle)))
        pen.polygon(points,fill=tone)
        pen.line((xy(x,z),xy(x+length*.796*cos(angle),z+length*.796*sin(angle))),
                 fill=ivory,width=7)
    for x,z,r,colour in ((-.493,.741,.054,fern),(-.586,.894,.035,sea),
                         (-.498,1.023,.024,light),(.565,.93,.04,sea),
                         (.5,1.018,.021,light),(-.355,.947,.016,sea)):
        oval(x,z,r,r,colour)
        if r>.03:
            oval(x,z,r*.72,r*.72,ivory)
    # Subtle dust at the seam, rubber scuffs and a fine moulded texture.
    rng = np.random.default_rng(190422)
    x = (np.arange(w,dtype="f")[None,:]+.5)/w*2.4-1.2
    z = 1.6-(np.arange(h,dtype="f")[:,None]+.5)/h*1.6
    def field(a,b):
        src = Image.fromarray(rng.normal(size=(b,a)).astype("f"))
        return np.asarray(src.resize((w,h),Image.Resampling.BICUBIC))
    speck = field(w,h)
    base = np.exp(-np.maximum(z-.576,0.)*11.)
    dirt = base*(.65+.17*field(37,15)+.21*speck+.33*field(215,47))
    rain = np.maximum(0.,field(299,11)-.72)*np.exp(-np.abs(z-1.07)*10.)
    marks = np.maximum(0.,field(32,657)-1.71)*np.exp(-np.abs(z-.681)*8.)
    wear = 22.*dirt+6.*rain+15.*marks+1.5*speck
    colour = np.asarray(im,dtype="f")-wear[...,None]
    rough = 83.+1.45*wear+3.7*field(9,10)
    from .a1_r19_service import lacquer_normal
    m[WHITE] = dict(m[IVORY],base_color=[1.,1.,1.],uv_scale=[1.,1.],
                    texture_tint_linear=[1.,1.,1.])
    for suffix,slot,array,rgb in (
        ("_albedo","texture_id",colour,True),
        ("_n","normal_texture_id",lacquer_normal(.014*speck+.0021*wear),False),
        ("_rough","roughness_texture_id",np.repeat(rough[...,None],3,2),False)):
        key = WHITE+suffix
        path = "textures/"+key+".png"
        Image.fromarray(np.clip(array,0,255).astype("uint8")).save(root/path,compress_level=2)
        scene["textures"].append(dict(id=key,path=path,srgb=rgb,source="generated"))
        m[WHITE][slot] = key


# Height, rear, front, half breadth, moulded corner radius.
ROWS = (
    (.548,-1.048,1.046,.49,.153),(.565,-1.051,1.05,.497,.151),
    (.646,-1.045,1.037,.498,.15),(.735,-1.037,1.023,.494,.147),
    (.91,-1.016,.973,.48,.153),(1.048,-.986,.921,.463,.16),
    (1.134,-.953,.881,.445,.176),(1.179,-.915,.834,.421,.169),
    (1.213,-.844,.767,.379,.158),(1.231,-.736,.693,.31,.134),
    (1.238,-.612,.56,.252,.136))


def _ring(z,a,b,w,r):
    points = []
    for i,(x,y) in enumerate(((b-r,w-r),(a+r,w-r),(a+r,r-w),(b-r,r-w))):
        for j in range(7):
            t = .5*pi*(i+j/6.)
            points.append((x+r*cos(t),y+r*sin(t),z))
    return points


def _outer(mb,rows,mat):
    mb.add_loft([_ring(*r) for r in rows],mat,cap_start=True,cap_end=True)


def _side(z):
    return _lerp(z,[(r[0],r[3]) for r in ROWS])


def _shroud(b):
    m = b.mb
    _outer(m,ROWS,WHITE)
    _outer(m,[(.509,-1.05,1.052,.494,.155),(.524,-1.059,1.058,.508,.157),
              (.547,-1.056,1.055,.505,.158),(.553,-1.046,1.046,.496,.149)],GREEN)
    _outer(m,[(.542,-1.058,1.057,.507,.158),(.552,-1.057,1.056,.504,.158)],BLACK)
    # A perforated cooling panel, recessed handle and access cover seams.
    for side in (-1,1):
        def p(x,z,off=.002):
            return x,side*(_side(z)+off),z
        for x in (-.763,.659):
            pts = [p(x,z) for z in (.566,.646,.735,.91,1.048,1.116)]
            _line(b,GRAPHITE,pts,.0035)
        for x in (-.717,-.619,.59):
            for z in (.592,1.092):
                b.link(STEEL,p(x,z),p(x,z,.008),.009,n=6)
        b.link(IVORY,p(-.16,1.082,.002),p(.157,1.082,.002),.03,n=8)
        b.link(GRAPHITE,p(-.117,1.08,.031),p(.117,1.08,.031),.017,n=7)
        for i in range(14):
            z = .722+i*.021
            b.link(BLACK,p(-.841,z),p(-.78,z),.006,n=5)
            b.link(STEEL,p(-.852,z+.006),p(-.773,z+.006),.003,n=4)
        for x in (-.21,0.,.21):
            b.oval(LIME,x,side*.505,.391,.065,.009,.062,12)
            b.oval(GREEN,x,side*.514,.391,.051,.006,.048,12)
    # Slightly curved dark instrument face and inset lamp strip.
    def fascia(d,z,f=.008):
        x = _lerp(z,[(r[0],r[2]) for r in ROWS])
        return x+f+.009*(1.-(d/.298)**2),d,z
    rings = []
    for z,w in ((.562,.274),(.583,.304),(.646,.315),(.735,.313),(.91,.292),
                (1.048,.275),(1.134,.231),(1.171,.179)):
        rings.append([fascia(w*i/6,z) for i in range(-6,7)])
    m.add_loft(rings,GRAPHITE,closed_v=False)
    for i in (0,-1):
        _line(b,BLACK,[ring[i] for ring in rings],.013,7)
    for d in (-1,1):
        b.link(GRAPHITE,fascia(.21*d,.807),fascia(.21*d,.807,.035),.047,n=14)
        b.link(GLAZE,fascia(.21*d,.807,.035),fascia(.21*d,.807,.042),.038,n=14)
        _line(b,LAMP,[fascia(y*d,.656,.025) for y in (.029,.117,.209,.274)],.018,8)
        for j in range(4):
            b.link(STEEL,fascia(.137*d,.91+.024*j,.018),
                   fascia(.227*d,.91+.024*j,.018),.004,n=5)
        b.link(TAIL,(-1.041,.264*d,.735),(-1.012,.264*d,.916),.029,n=12)
        b.link(LAMP,(-1.032,.264*d,.834),(-1.029,.264*d,.867),.03,n=12)
    for j in range(9):
        z = .714+j*.031
        x = _lerp(z,[(r[0],r[1]) for r in ROWS])
        b.link(BLACK,(x-.007,-.184,z),(x-.007,.184,z),.009)
        b.link(IVORY,(x-.011,-.196,z+.006),(x-.011,.196,z+.006),.006)
    b.box(1.032,0.,.334,.055,.458,.143,BLACK)
    b.box(1.061,0.,.365,.009,.371,.079,LAMP)


def _running(b):
    """Real cut-outs around all four tyres, with exposed centre brush sill."""
    m = b.mb
    b.box(0.,0.,.123,1.792,.645,.409,BLACK)
    b.pad(0.,0.,1.025,.446,.002,BLACK)
    xs = [-1.051,-1.038,-1.012,-.991,-.985,-.338,-.22,0.,.22,.338,.985,.991,1.012,1.038,1.051]
    for sign in (-1,1):
        xc = sign*AXLE
        xs.extend([xc-ARCH-.005,xc+ARCH+.005])
        xs.extend(xc-ARCH*cos(pi*i/24) for i in range(25))
    def width(x):
        return .504-.135*max(0.,(abs(x)-.916)/.135)**2.18
    for side in (-1,1):
        rows=[]
        for x in sorted(set(xs)):
            dx = abs(abs(x)-AXLE)
            low = (RADIUS+max(0.,ARCH*ARCH-dx*dx)**.5 if dx<=ARCH+1e-7 else .134)
            w=width(x)
            rows.append([(x,side*y,z) for y,z in
                         ((.327,low), (w-.04,low), (w-.018,low+.008),
                          (w-.006,low+.022), (w,low+.024), (w,.526))])
        m.add_loft(rows,GREEN,closed_v=False,flip=side<0)
        for end in (-1,1):
            x = end*AXLE
            for r,mat in ((ARCH-.002,BLACK),(ARCH+.009,GREEN)):
                pts=[]
                for j in range(25):
                    t = pi*j/24.
                    u = x-r*cos(t)
                    pts.append((u,side*(width(u)+.002),RADIUS+r*sin(t)))
                _line(b,mat,pts,.009)
            _tyre(b,x,side)
        b.box(0.,side*.496,.139,.798,.038,.062,BLACK)
        b.box(0.,side*.518,.202,.734,.01,.019,STEEL)
    for e in (-1,1):
        b.box(e*.989,0.,.131,.132,.748,.39,GREEN)
        b.link(BLACK,(e*1.05,-.365,.222),(e*1.05,.365,.222),.031,n=8)
        for d in (-1,1):
            b.link(BLACK,(e*1.05,d*.365,.222),(e*1.014,d*.45,.222),.031,n=8)
            b.link(STEEL,(e*1.062,d*.282,.266),(e*1.062,d*.394,.266),.012,n=7)


def _tyre(b,x,d):
    m = b.mb
    def point(t,r,a):
        return x+r*cos(t),d*(TRACK+a),RADIUS-r*sin(t)
    def turn(mat,profile):
        m.add_loft([[point(i*tau/32,r,a) for i in range(32)] for a,r in profile],
                   mat,flip=d<0)
    turn(BLACK,[(-.057,.167),(-.069,.206),(-.062,.226),(-.046,.238),
                (-.022,.238),(-.018,.231),(-.014,.238),(.014,.238),
                (.018,.231),(.022,.238),(.046,.238),(.062,.226),
                (.069,.206),(.059,.167)])
    turn(GRAPHITE,[(.059,.169),(.064,.165),(.062,.153),(.039,.149)])
    turn(STEEL,[(.065,.163),(.065,.159)])
    b.link(GRAPHITE,point(0.,0.,-.075),point(0.,0.,.033),.161,n=24)
    b.link(BLACK,point(0.,0.,.033),point(0.,0.,.038),.148,n=24)
    b.link(GRAPHITE,point(0.,0.,.036),point(0.,0.,.074),.066,.052,n=16)
    for j in range(6):
        t = tau*j/6
        b.link(GRAPHITE,point(t,.053,.051),point(t+.266,.156,.048),.031,.022,7)
        b.link(STEEL,point(t,.037,.074),point(t,.037,.081),.007,n=6)
    b.pad(x,d*TRACK,.104,.065,.003,BLACK)


def _pickup(b):
    """Two splayed bristle skirts tuck below the bumper in parked position."""
    m = b.mb
    for d in (-1,1):
        x,y = .983,d*.282
        b.link(STEEL,(.646,d*.228,.123),(x,y,.105),.022,n=8)
        m.add_cylinder(x,y,.086,.123,.107,.037,BLACK,segments=24)
        m.add_cylinder(x,y,.071,.134,.131,.018,STEEL,segments=24)
        m.add_cylinder(x,y,.065,.141,.138,.012,GREEN,segments=24)
        # Bundles fan out and bend back slightly at the tips. The daylight
        # gaps turn the brush into a collection of bristles, not a solid disk.
        for j in range(56):
            t=tau*j/56
            radius=.211+.007*sin(j*2.7)
            def brush(a,r,z):
                return x+r*cos(a),y+r*sin(a),z
            for k in (-1,1):
                b.link(FELT if (j+k)%3==0 else BLACK,
                       brush(t+k*.014,.126,.073),
                       brush(t+.053*d+k*.021,radius,.013+.003*cos(t*3.)),.007,.005,4)
        b.pad(x,y,.186,.193,.002,BLACK)
    # Suction shoe, rubber blade and the two small trailing rollers.
    b.box(-.03,0.,.063,.274,.736,.085,GRAPHITE)
    b.box(.103,0.,.027,.046,.773,.06,BLACK)
    b.box(-.141,0.,.024,.026,.751,.054,FELT)
    for d in (-1,1):
        b.link(STEEL,(-.003,d*.327,.056),(-.105,d*.437,.142),.012,n=6)
        b.link(BLACK,(-.004,d*.333,.046),(-.004,d*.381,.046),.045,n=12)


def _equipment(b):
    """Moulded access dome, lift handle and forward sensor rail."""
    m = b.mb
    _outer(m,[(1.218,-.401,.174,.322,.065),(1.249,-.398,.168,.317,.07)],GRAPHITE)
    _outer(m,[(1.249,-.391,.16,.312,.064),(1.268,-.358,.15,.304,.066)],IVORY)
    # The white half-hoop on top is visible even behind the green road sign.
    def arch(x):
        return [(x-.026,.157*cos(i*pi/16),1.258+.186*sin(i*pi/16))
                for i in range(17)]
    m.add_loft([arch(x) for x in (-.256,-.092)],IVORY,closed_v=False)
    for x in (-.256,-.092):
        _line(b,GRAPHITE,arch(x),.012,6)
        b.link(IVORY,(x-.026,-.163,1.274),(x-.026,.163,1.274),.023,n=8)
    b.box(.453,0.,1.225,.077,.549,.066,BLACK)
    b.box(.452,0.,1.293,.087,.571,.047,IVORY)
    for d in (-1,1):
        b.link(GRAPHITE,(.422,d*.231,1.304),(.514,d*.231,1.304),.044,n=12)
        b.link(GLAZE,(.513,d*.231,1.304),(.526,d*.231,1.304),.032,.028,12)
    m.add_cylinder(.106,0.,1.268,.098,.081,.043,BLACK,segments=20)
    m.add_cylinder(.106,0.,1.311,.081,.081,.062,GLAZE,segments=20)
    m.add_cylinder(.106,0.,1.373,.084,.069,.015,IVORY,segments=20)
    for k in range(6):
        x=-.694+.036*k
        b.link(GRAPHITE,(x,-.182,1.235),(x,.182,1.235),.007,n=5)


def _build():
    mesh = MeshBuilder(MID)
    b = _Part(mesh,(0.,0.),0.,90.)
    _shroud(b)
    _running(b)
    _pickup(b)
    _equipment(b)
    for face in mesh._faces_by_mat[WHITE]:
        for v,t,_ in face:
            x,y,z=mesh._verts[v-1]
            mesh._uvs[t-1]=(.5+x/2.4,z/1.6)
    _smooth(mesh)
    share_smooth_vertices(mesh)
    return mesh


def finish_cleaner(scene,folder):
    """Register one static actor on the level brick field west of the tactile band."""
    if any(spec["id"]==MID for spec in scene["custom_meshes"]):
        return
    root = Path(folder)
    _bind(scene,root)
    mesh = _build()
    missing = set(mesh.materials_used)-scene["materials"].keys()
    if missing or len(mesh.materials_used)>60:
        raise ValueError(f"Invalid cleaner finishes {missing}")
    path = f"meshes/{MID}.obj"
    mesh.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=MID,obj_path=path,category="prop",
                                      materials=mesh.materials_used,source="generated"))
    en = _line_point(RJ_ORIGIN,RJ_BRG,S,R)
    scene["props"].append(dict(id=MID,mesh_id=MID,kind="mesh",category="props",
        material=IVORY,material_overrides={},size_m=[1.,1.,1.],position_en_m=[*en,Z],
        bearing_deg=AZ,pitch_deg=0.,roll_deg=0.,cast_shadow=True,source="generated",
        tags=["R19_Cleaner","A1_Parked"]))
    for key in ("r19_meshes","r09_import_normals"):
        scene.setdefault(key,[]).append(MID)
