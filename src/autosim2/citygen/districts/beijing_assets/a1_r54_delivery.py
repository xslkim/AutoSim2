"""R54. A small parcel body in the first commercial parking bay at A1.

P03b and P04b suggest light-coloured and yellow cargo boxes beyond the
two-wheelers. Their dimensions, chassis type and exact stop are uncertain.
One anonymous rigid van interprets those cues in the occupied R22 end bay.
It reuses the high-floor R20 front end, R22 parked wheels and sample plate.
All finishes below are generated here. No image reference is loaded.
"""
from math import atan2, cos, degrees, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from autosim2.citygen.texture_gen import load_cjk_font
from . import a1_r20_delivery as van
from .a1_r06_surfaces import _normal
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r29_portrait import _compact

_BAY = "R22_Park_00"
_BODY = "R54_ParcelVan"
_FLANK = "r54_parcel_panel"
_AMBER = "r54_honey"
_WHITE = "r54_porcelain"
_LACQUER = "r22_r12_auto_white"
_FRAME = "r54_sill"
_RED = "r54_conspicuity"


def _markings():
    """One right-reading chart on either side, in printed sheet coordinates."""
    w,h = 1024,640
    white,ink,gold = (225,227,217),(33,58,87),(228,167,31)
    art = Image.new("RGB",(w,h),white)
    draw = ImageDraw.Draw(art)
    draw.polygon([(0,0),(297,0),(169,h),(0,h)],gold)
    draw.polygon([(315,0),(339,0),(211,h),(187,h)],gold)
    draw.polygon([(892,0),(w,0),(w,h),(764,h)],gold)
    draw.polygon([(0,504),(w,504),(w,h),(0,h)],gold)
    draw.rectangle((0,517,w,542),fill=ink)
    # An original open carton with a folded lid and a pair of speed lines.
    draw.ellipse((76,134,376,434),fill=white)
    draw.ellipse((87,145,365,423),fill=ink)
    draw.polygon([(150,235),(236,199),(321,235),(236,271)],white)
    draw.polygon([(150,247),(230,281),(230,368),(150,334)],white)
    draw.polygon([(243,281),(321,247),(321,334),(243,368)],gold)
    draw.polygon([(190,215),(211,206),(292,242),(271,252)],ink)
    for x,y in ((113,273),(122,299)):
        draw.rectangle((x,y,178,y+10),fill=ink)
        draw.rectangle((x-3,y,137,y+10),fill=white)
    face = load_cjk_font(104)
    if getattr(face,"path",None):
        draw.text((390,279),"同城配送",anchor="lm",font=face,fill=ink)
    else:
        try:
            face = ImageFont.truetype("DejaVuSans-Bold.ttf",85)
        except OSError:
            face = ImageFont.load_default(size=85)
        draw.text((390,279),"LOCAL",anchor="lm",font=face,fill=ink)
    for x in range(402,795,52):
        draw.polygon([(x,360),(x+37,360),(x+29,382),(x-8,382)],ink)
    rng = np.random.default_rng(540310)
    def noise(nx,ny):
        small = Image.fromarray(rng.standard_normal((ny,nx)).astype("f"))
        return np.asarray(small.resize((w,h),Image.Resampling.BICUBIC))
    u = (np.arange(w,dtype="f")[None,:]+.5)/w
    v = (np.arange(h,dtype="f")[:,None]+.5)/h
    grain = noise(w,h)
    # Rain streaks under the upper extrusion and dust above the lower rail.
    weather = .31*np.exp(-v*23.)+.56*np.exp(-(1.-v)*8.3)
    weather = weather+.23*np.exp(-np.minimum(u,1-u)*31.)
    dirt = weather*(.81+.21*noise(22,14)+.105*grain)
    dirt += .091*np.maximum(noise(184,4)-.61,0.)*np.exp(-v*2.2)
    dirt = np.clip(dirt,0.,1.)
    albedo = np.array(art,dtype="f")
    albedo += (2.8*noise(11,7)+1.65*grain)[...,None]
    albedo += (np.array([87.,78.,65.],dtype="f")-albedo)*(.63*dirt[...,None])
    rough = 77.+88.*dirt+3.5*grain+4.7*noise(37,19)
    # Low sheet waviness and shallow enamel texture. A complete normal
    # channel selects the textured roughness path in the UE importer.
    depth = .17*noise(16,5)+.023*noise(113,61)+.009*grain+.036*dirt
    normal = np.rint(_normal(depth,.45)).astype("uint8")
    return np.clip(albedo,0,255).astype("uint8"),np.clip(rough,0,255).astype("uint8"),normal


def _materials(scene,root):
    mats = scene["materials"]
    for key,col,rough,metal in (
        (_WHITE,[.814,.836,.817],.292,.266),
        (_FRAME,[.492,.527,.543],.345,.678),
        (_AMBER,[.896,.657,.122],.324,.173),
        (_RED,[.737,.089,.057],.307,.316),
    ):
        mats[key] = dict(mats[van.PAINT],base_color=col,metallic=metal,
                         roughness=rough,specular=.51)
    albedo,rough,normal = _markings()
    for name,array,srgb in ((_FLANK,albedo,True),(_FLANK+"_r",rough,False),(_FLANK+"_n",normal,False)):
        rel = "textures/"+name+".png"
        # Preserve the metre-space chart while allowing UE to build the full
        # power-of-two mip chain for distant, grazing side views.
        texture = Image.fromarray(array).resize((1024,512),Image.Resampling.LANCZOS)
        texture.save(root/rel,compress_level=3)
        scene["textures"].append(dict(id=name,path=rel,srgb=srgb,source="generated"))
    mats[_FLANK] = dict(mats[_WHITE],texture_id=_FLANK,roughness_texture_id=_FLANK+"_r",
                         normal_texture_id=_FLANK+"_n",texture_tint_linear=[1.,1.,1.],metallic=.135)


class _Parcel(van._Van):
    """Share the R20 wheel wells and cab, replace the rear stamped enclosure."""

    def _front(self,build,*args):
        # The .11 m sheet joint is a station on R20's enclosure loft.
        # Keep the cabin and the original arch returns beneath the new body.
        m = self.mb
        sizes = {key:len(fs) for key,fs in m._faces_by_mat.items()}
        build(*args)
        for key,faces in list(m._faces_by_mat.items()):
            n = sizes.get(key,0)
            faces[n:] = [f for f in faces[n:]
                         if min(m._verts[v-1][0] for v,_,_ in f) >= .10999]
            if not faces:
                del m._faces_by_mat[key]

    def doorwork(self,d):
        self._front(super().doorwork,d)
        b = self.b
        # Rubber rub rail, fuel hatch, sidemarker and a short amber cab dash.
        for x1,x2,z in ((-2.254,-1.857,.409),(-.91,.087,.413)):
            van._band(b,van.RIB,[self.flank(x,z,d,.006)
                      for x in van._steps(x1,x2,10)],.033)
        if d>0:
            b.box(-.514,.908,.516,.243,.014,.164,van.BLACK)
            b.box(-.514,.916,.522,.231,.009,.152,_WHITE)
            b.oval(van.RIB,-.431,.922,.598,.014,.004,.023,12)
            b.link(van.SATIN,(-.433,.922,.596),(-.433,.929,.596),.008,n=9)
        for x in (-2.051,-.165):
            b.oval(van.BLACK,*self.flank(x,.614,d,.004),.081,.015,.033,12)
            b.oval(van.AMBER,*self.flank(x,.614,d,.013),.073,.018,.023,12)
        for slope,width,z in ((.10,.052,.556),(.10,.016,.635)):
            cols = []
            for x in van._steps(.175,.948,13):
                z0 = z+slope*(x-.17)
                cols.append([self.flank(x,z0,d,.003),self.flank(x,z0+width,d,.003)])
            self.mb.add_loft(cols,_AMBER,closed_v=False,flip=d<0)

    def driver(self,*args):
        # The unoccupied cab has a soft bag in the passenger footwell.
        self.b.shell(van.TRIM,[(.76,1.132,-.411,.106,.131),
                               (.897,1.134,-.411,.123,.142),
                               (.982,1.141,-.423,.105,.125)],12,.52)

    def cabin(self):
        super().cabin()
        b = self.b
        # Two headrest slipcovers with separate welts, belt guides and slack
        # webbing by the B pillars. Let light reach the seat bolsters.
        for d in (-1,1):
            y = d*.388
            b.shell(van.SEAT,[(1.402,.634,y,.056,.117),
                               (1.416,.634,y,.08,.144),
                               (1.453,.629,y,.091,.159),
                               (1.565,.607,y,.092,.159),
                               (1.609,.604,y,.083,.145),
                               (1.63,.605,y,.06,.119),
                               (1.635,.605,y,.047,.086)],24,.44)
            for k in (-1,1):
                van._band(b,van.TRIM,[(x,y+k*.093,z) for x,z in
                          ((.717,1.448),(.716,1.482),(.706,1.539),(.692,1.599),
                           (.674,1.619),(.641,1.631),(.603,1.635))],.0035)
            b.box(.215,d*.754,1.498,.13,.085,.106,van.BLACK)
            web = [(.261,.732,1.566),(.324,.696,1.491),(.381,.684,1.106),
                   (.547,.657,.965),(.674,.629,.82)]
            self.mb.add_loft([[(x+off,y1*d+off*d*.27+t,z)
                               for off,t in ((-.024,.002),(.024,.002),(.024,-.002),(-.024,-.002))]
                              for x,y1,z in web],van.RIB,cap_start=True,cap_end=True)
            b.box(.426,d*.759,.967,.38,.077,.059,van.BLACK)
            for y1 in (.236,.467,.608):
                b.box(.164,d*y1,.902,.018,.037,.876,van.RIB)
        # A low clipboard with carbon-copy slips stays below the sight line.
        b.box(1.477,-.364,1.116,.207,.33,.014,van.TRIM)
        for j in range(3):
            b.box(1.469+j*.004,-.364-.005*j,1.13+.003*j,.181,.296,.003,
                  _WHITE if j!=1 else _AMBER)
        b.box(1.474,-.5,1.139,.081,.042,.007,van.GREY)
        b.link(van.BLACK,(1.42,-.432,1.143),(1.454,-.304,1.143),.005,n=8)
        # Parked phone cradle attached to a short flexible dash stalk.
        b.link(van.BLACK,(1.52,.114,1.116),(1.52,.114,1.144),.039,n=12)
        b.link(van.RIB,(1.52,.114,1.142),(1.444,.114,1.209),.012,n=9)
        b.box(1.427,.114,1.148,.028,.084,.137,van.BLACK)
        b.box(1.411,.114,1.157,.007,.076,.121,van.LENS)
        for d in (-1,1):
            b.box(1.418,.114+d*.044,1.184,.045,.011,.042,van.RIB)

    def _sheet(self,d):
        # A shallow, tensioned skin spanning the front and rear corner posts.
        # Avoid a second surface directly under it. Both charts read L to R.
        m,b = self.mb,self.b
        def point(u,v):
            curl = .0045*sin(3.14159*v)*sin(3.14159*u)
            return -2.324+2.405*u,d*(.946+curl),.853+1.477*v
        for i in range(16):
            for j in range(6):
                uv = [(i/16.,j/6.),((i+1)/16.,j/6.),
                      ((i+1)/16.,(j+1)/6.),(i/16.,(j+1)/6.)]
                m.add_quad(*(point(u,v) for u,v in uv),_FLANK,
                           uvs=[(u if d<0 else 1.-u,v) for u,v in uv],flip=d>0)
        for x in (-2.307,.069):
            b.box(x,d*.931,.83,.062,.047,1.537,_FRAME)
            b.link(van.SATIN,(x,d*.956,.866),(x,d*.956,2.335),.008,n=8)
            for z in (.94,1.174,1.694,2.241):
                b.link(van.GREY,(x,d*.951,z),(x,d*.967,z),.008,n=8)
        for z,height in ((.81,.082),(2.307,.052)):
            b.box(-1.117,d*.936,z,2.45,.043,height,_FRAME)
            b.box(-1.117,d*.959,z+.004,2.438,.006,.008,van.GREY)
            b.link(van.SATIN,(-2.325,d*.959,z+height-.007),
                   (.081,d*.959,z+height-.007),.008,n=8)
        for i in range(11):
            x = -2.176+.211*i
            b.box(x,d*.960,.828,.195,.012,.041,_RED if i%2==0 else _WHITE)
            b.link(van.GREY,(x,d*.962,.842),(x,d*.968,.842),.0045,n=7)
        for x in (-2.184,-.065):
            b.box(x,d*.961,2.313,.118,.017,.035,van.BLACK)
            b.oval(van.AMBER,x,d*.971,2.331,.046,.012,.013,12)

    def _rear(self):
        """Insulated swing doors, stops, cam levers and a loading step."""
        b = self.b
        b.box(-2.319,0.,.826,.086,1.885,1.517,van.BLACK)
        b.box(-2.335,0.,.793,.094,1.888,.083,_FRAME)
        b.box(-2.291,0.,.352,.156,1.841,.464,van.RIB)
        b.box(-2.335,0.,2.297,.094,1.888,.059,_FRAME)
        b.box(-2.387,0.,2.317,.021,.367,.031,van.TAIL)
        b.box(-2.327,0.,.303,.076,1.614,.321,van.RIB)
        b.box(-2.325,0.,.219,.167,1.742,.109,van.GREY)
        b.box(-2.358,0.,.327,.094,1.583,.023,_FRAME)
        b.box(-2.371,0.,.573,.028,.424,.039,van.BLACK)
        for i in range(-9,10):
            b.box(-2.36,i*.081,.348,.078,.027,.006,van.RIB)
        for d in (-1,1):
            b.box(-2.342,d*.906,.843,.063,.055,1.464,_FRAME)
            b.box(-2.357,d*.442,.878,.031,.859,1.409,_WHITE)
            b.box(-2.369,d*.442,.893,.013,.826,.175,_AMBER)
            b.box(-2.376,d*.831,1.116,.006,.027,1.162,_RED)
            # Three independent strap hinges clamp around the outer post.
            for z in (1.047,1.535,2.101):
                b.box(-2.381,d*.784,z,.021,.241,.047,_FRAME)
                b.link(van.SATIN,(-2.385,d*.9,z-.016),(-2.385,d*.9,z+.063),.019,n=12)
                for y in (.696,.734,.818):
                    b.link(van.GREY,(-2.395,d*y,z+.024),(-2.39,d*y,z+.024),.008,n=7)
            y = d*.227
            b.link(van.SATIN,(-2.39,y,.857),(-2.39,y,2.318),.013,n=10)
            for z in (.856,1.179,1.787,2.207,2.289):
                b.box(-2.386,y,z,.034,.082,.039,van.GREY)
                b.box(-2.397,y,z+.009,.019,.073,.02,_FRAME)
            b.box(-2.382,d*.111,1.245,.019,.085,.119,van.BLACK)
            b.link(_FRAME,(-2.396,y,1.342),(-2.396,d*.08,1.301),.014,n=8)
            b.box(-2.37,d*.899,.554,.068,.069,.226,van.RIB)
            for z,mat in ((.578,van.TAIL),(.637,van.LAMP),(.696,van.AMBER)):
                b.box(-2.403,d*.899,z,.022,.057,.05,mat)
            b.box(-2.374,d*.55,.397,.029,.45,.167,van.BLACK)
            for k,mat in enumerate((van.LAMP,van.TAIL,van.TAIL,van.AMBER)):
                b.box(-2.396,d*(.382+k*.11),.411,.027,.099,.139,mat)
                for z in (.436,.461,.486,.511):
                    b.box(-2.411,d*(.382+k*.11),z,.007,.096,.005,mat)
            b.box(-2.373,d*.591,.665,.039,.539,.059,_RED)
            b.box(-2.394,d*.591,.665,.007,.191,.059,_WHITE)

    def _cap(self):
        """Rounded bolt-on fairing between the cab roof and the parcel box."""
        sections = ((.097,2.344,.863),(.146,2.343,.859),(.23,2.333,.84),
                    (.34,2.313,.814),(.46,2.273,.792),(.63,2.203,.749),
                    (.771,2.134,.71),(.883,2.074,.664),(.9,2.056,.638))
        rings = []
        for x,z,w in sections:
            profile = [(.99,2.004),(1.,z-.065),(.993,z-.044),
                       (.981,z-.031),(.964,z-.022),(.9,z-.012),(.74,z-.006)]
            rings.append([(x,w*u,h) for u,h in profile]+[(x,0.,z)]+
                         [(x,-w*u,h) for u,h in reversed(profile)])
        self.mb.add_loft(rings,_WHITE,closed_v=False,cap_end=True)
        b = self.b
        b.box(.475,0.,1.935,.806,1.268,.083,van.BLACK)
        for d in (-1,1):
            van._band(self.b,van.BLACK,[(x,d*w*.991,2.012) for x,_,w in sections],.009)

    def _unwrap(self):
        """Bind the existing R35 clearcoat, grit and wheel-arch spray in metres."""
        m = self.mb
        for face in m._faces_by_mat[van.PAINT]:
            # Use the dominant plane per triangle, before smoothing the loft.
            nx,ny,nz = map(abs,m._normals[face[0][2]-1])
            for v,t,_ in face:
                x,y,z = m._verts[v-1]
                if nz>max(nx,ny):
                    u,vv = .5+x/6.,.819+y/7.
                else:
                    u = .5+(x if ny>=nx else y)/6.
                    vv = .5*z-.115*max(0.,z-1.44)
                m._uvs[t-1] = (u,vv)

    def build(self):
        self.mb.name = _BODY
        self.base()
        self._front(super().enclosure)
        self.fascia()
        self.cabin()
        m,b = self.mb,self.b
        # The old rear mudflap was only one millimetre above the rubber stop.
        # Shorten its lower lip, retaining both attachment points.
        q = np.asarray(m._verts)
        # Shorten only the sheetwork ahead of the front well by 39 mm.
        # The entire bumper then sits inside the inner edge of the bay paint.
        q[:,0] -= .039*np.clip((q[:,0]-1.826)/.465,0.,1.)
        q[(q[:,0]<-1.8)&(q[:,0]>-1.9)&(abs(q[:,2]-.118)<.0001),2] += .043
        m._verts = list(map(tuple,q.tolist()))
        b.box(-1.106,0.,.815,2.448,1.881,.069,_FRAME)
        b.box(-1.105,0.,2.306,2.448,1.889,.058,_WHITE)
        b.box(.075,0.,.867,.089,1.891,1.462,_WHITE)
        for i in range(-3,4):
            b.link(_FRAME,(-2.26,i*.25,2.361),(.061,i*.25,2.361),.012,n=8)
        for d in (-1,1):
            self._sheet(d)
        self._rear()
        self._cap()
        self._unwrap()
        _compact(m)
        _smooth(m)
        share_smooth_vertices(m)
        return m


def _camera(scene,actor):
    pos = actor["position_en_m"]
    a = radians(actor["bearing_deg"])
    x,y = 4.95,6.11
    dx,dy = x*sin(a)-y*cos(a),x*cos(a)+y*sin(a)
    base = next(c for c in scene["cameras"] if c["id"]=="SideCourt")
    scene["cameras"].append(dict(base,id="ParcelVan",focus_id=_BAY,
        position_en_m=[pos[0]+dx,pos[1]+dy,0.],height_above_surface_m=1.684,
        bearing_deg=degrees(atan2(-dx,-dy))%360.,pitch_deg=-3.95,hfov_deg=48.,
        description="Commercial court, parcel box and front corner of the first bay"))


def finish_delivery(scene,folder):
    """Change just the first parked SUV actor's body and paint override."""
    if scene.get("r54_delivery"):
        return
    actors = {a["id"]:a for a in scene["props"]}
    actor = actors[_BAY]
    if actor["mesh_id"]!="R08_Car_SUV_R12_Park" or "R22_Parking" not in actor["tags"]:
        raise ValueError("R54 expects the end bay of the R22 row")
    for suffix in ("FL","FR","BL","BR"):
        wheel = actors[_BAY+"_"+suffix]
        if (wheel["mesh_id"]!="R08_Rim_SUV_"+suffix[1] or
                abs(wheel["position_en_m"][2]-actor["position_en_m"][2]-van._radius(True))>.001):
            raise ValueError("R54 wheel or parking surface changed")
    if (any(m["id"]==_BODY for m in scene["custom_meshes"]) or
            any(c["id"]=="ParcelVan" for c in scene["cameras"])):
        raise ValueError("Duplicate R54 parcel body or view")
    root = Path(folder)
    (root/"textures").mkdir(parents=True,exist_ok=True)
    _materials(scene,root)
    m = _Parcel(True).build()
    overrides = dict(actor["material_overrides"])
    overrides[van.PAINT] = _LACQUER
    if (not set(overrides)<=set(m.materials_used) or
            (set(m.materials_used)|set(overrides.values()))-scene["materials"].keys()):
        raise ValueError("R54 parcel material or plate mismatch")
    path = "meshes/"+_BODY+".obj"
    m.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=_BODY,obj_path=path,category="prop",
                                       source="generated",materials=m.materials_used))
    actor.update(mesh_id=_BODY,material_overrides=overrides)
    for key in ("r54_meshes","r09_import_normals"):
        scene.setdefault(key,[]).append(_BODY)
    _camera(scene,actor)
    scene["r54_delivery"] = dict(actor=_BAY,mesh=_BODY,plate=overrides[van.PLATE])
