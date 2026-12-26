"""A1 west rail. Rebuild the R05 parking rows in nine separately culled bays.

The R04/05 panoramas inform the mix of scooters, racks and luggage only.
All vehicles are original swept geometry in metres, +X forward and +Y left.
"""
from __future__ import annotations

from math import cos, pi, radians, sin, sqrt, tau
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r05_forecourt as yard
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices

TIRE, VINYL, GRAPHITE = "r13_tire", "r13_saddle", "r13_graphite"
ALLOY, LENS, RED, HONEY = "r13_alloy", "r13_optic", "r13_rear", "r13_honey"
COAT = "r13_enamel"
FLEET = ("r13_taxi","r13_sea","r13_taxi","r13_azure","r13_sea","r13_chalk","r13_ink")
PRIVATE = ("r13_garnet","r13_ink","r13_pearl","r13_silver","r13_ink","r13_indigo",
           "r13_garnet","r13_moss","r13_ink","r13_pearl")
ROWS = (
    (16.10,((107.9,119),(122.45,131.9),(137,150.8))),
    (19.45,((108.1,119),(122.8,131.9),(137.3,150.65))),
    (24.00,((110.2,117),(121.3,131.7),(137.3,143.2))),
)


def _slots():
    """Same PRNG and draw order as R05, including the empty parking spaces."""
    rng=Random(510023)
    for row,(r,ranges) in enumerate(ROWS):
        for bay,(a,b) in enumerate(ranges):
            group=[]
            for i in range(1+int((b-a)/.81)):
                if rng.random()<.113:
                    continue
                s=a+i*.81+rng.uniform(-.052,.052)
                scooter=rng.random()<(.125 if row==0 else .586)
                brg=yard.RJ_BRG+(90 if row!=1 else -90)+rng.uniform(-11,11)
                if rng.random()<.12:
                    brg+=180
                offset=r+rng.uniform(-.13,.13)
                seed=rng.randrange(10**7)
                variant=Random(seed)
                color=variant.choice(PRIVATE if scooter else FLEET)
                style=variant.choice((2,2,3,4) if scooter else (0,0,1))
                group.append((s,offset,brg,style,color))
            yield f"R13_Bay_{row}_{bay}",yard.xy((a+b)*.5,r),group


def add_forecourt(mb,r07=False,offset=0.):
    """R05 fixed furniture only. The separate R13 meshes supply the vehicles."""
    for a,b in ((107.2,119.65),(121.85,132.55),(136.35,151.45)):
        yard._fence(mb,a,b,14.75)
        for edge in (a,b):
            yard.box(mb,edge,17.92,.164,.064,5.96,.004,"road_marking_white")
        yard.box(mb,(a+b)*.5,20.9,.164,b-a,.061,.004,"road_marking_white")
    for a,b in ((108.15,118.8),(122.45,131.9),(137,150.8)):
        for i in range(round((b-a)/.81)):
            s=a+i*.81
            yard.box(mb,s,17.29,.16,.20,.28,.073,"metal_dark")
            yard.box(mb,s,17.29,.20,.139,.175,.64,"r05_dock")
            yard.box(mb,s,17.29,.84,.15,.18,.067,"metal_silver_clad")
            yard.box(mb,s,17.197,.664,.098,.012,.106,"guardrail_white")
    if r07:
        yard._fence(mb,104.15,107.13,14.75)
    yard._power(mb,r07)
    yard._plaza(mb,offset)


def _materials(m):
    base=m["metal_dark"]
    for key,rgb,rough,metal in (
            (TIRE,(.091,.099,.107),.78,.01),(VINYL,(.142,.151,.166),.56,.02),
            (GRAPHITE,(.171,.192,.213),.41,.42),(ALLOY,(.674,.695,.717),.31,.79),
            (RED,(.72,.074,.048),.22,.16),(LENS,(.666,.739,.771),.17,.52),
            (HONEY,(.93,.466,.061),.27,.26)):
        m[key]=dict(base,base_color=list(rgb),roughness=rough,metallic=metal,
                    specular=.32 if key in (TIRE,VINYL) else .48)
    for key,rgb in (
            ("r13_taxi",(.931,.656,.099)),("r13_azure",(.166,.493,.703)),
            ("r13_sea",(.066,.595,.629)),("r13_chalk",(.725,.761,.733)),
            ("r13_garnet",(.465,.11,.124)),("r13_moss",(.26,.366,.34)),
            ("r13_ink",(.115,.139,.166)),("r13_indigo",(.142,.24,.344)),
            ("r13_pearl",(.86,.859,.814)),("r13_silver",(.539,.569,.585))):
        m[key]=dict(base,base_color=list(rgb),roughness=.38 if key in FLEET else .315,
                    metallic=.19 if key in FLEET else .29,specular=.46)


def _pipe(p,mat,path,r,n=5):
    """Continuous open-ended tube, terminating in a joint or another surface."""
    rings=[]
    u=None
    for i,(x,y,z) in enumerate(path):
        a,b=path[max(i-1,0)],path[min(i+1,len(path)-1)]
        dx,dy,dz=(v-w for v,w in zip(b,a))
        mag=sqrt(dx*dx+dy*dy+dz*dz)
        dx,dy,dz=dx/mag,dy/mag,dz/mag
        if u is None:
            u=(0,1,0) if abs(dy)<.88 else (0,0,1)
        dot=u[0]*dx+u[1]*dy+u[2]*dz
        norm=sqrt(1.-dot*dot)
        u=ux,uy,uz=((u[0]-dot*dx)/norm,(u[1]-dot*dy)/norm,(u[2]-dot*dz)/norm)
        vx,vy,vz=dy*uz-dz*uy,dz*ux-dx*uz,dx*uy-dy*ux
        rings.append([(x+r*(ux*cos(t)+vx*sin(t)),y+r*(uy*cos(t)+vy*sin(t)),
                       z+r*(uz*cos(t)+vz*sin(t))) for t in (tau*j/n for j in range(n))])
    p.mb.add_loft(rings,mat)


def _hoop(p,x,h,profile,mat,n=28,arc=None):
    """Sweep a cross-section around the axle. The top of the tyre is at pi/2."""
    t,span=arc if arc else (0.,tau)
    rings=[]
    for k in range(n+int(arc is not None)):
        a=t+span*k/n
        rings.append([(x+r*cos(a),y,max(0.,h+r*sin(a))) for r,y in profile])
    p.mb.add_loft(rings,mat,closed_u=arc is None,cap_start=bool(arc),cap_end=bool(arc))


def _wheels(p,motor,variant):
    h,w,depth=(.222,.045,.057) if motor else (.303,.023,.039)
    rim=h-depth
    for x in (-.535,.535):
        _hoop(p,x,h,[(h-.013,-w*.88),(h-.003,-w*.54),(h,0),
                     (h-.003,w*.54),(h-.013,w*.88),(rim,w),(rim,-w)],TIRE)
        _hoop(p,x,h,[(rim+.003,-w),(rim+.003,w),(rim-.01,w*.93),
                     (rim-.016,w*.66),(rim-.016,-w*.66),(rim-.01,-w*.93)],
              ALLOY if motor or variant else COAT)
        hub=.092 if motor and x<0 else .047 if motor else .026
        p.link(GRAPHITE,(x,-.046,h),(x,.046,h),hub,n=14)
        p.link(ALLOY,(x,-.069,h),(x,.069,h),.018 if motor else .012,n=8)
        # Laced wire bicycle spokes alternate sides. A scooter has cast blades.
        count=6 if motor else 24
        for j in range(count):
            t=tau*j/count+.236
            d=(-1)**j
            a=t+(.26 if motor else .73*d)
            start=(x+hub*.76*cos(a),0 if motor else d*.024,h+hub*.76*sin(a))
            end=(x+(rim-.008)*cos(t),0,h+(rim-.008)*sin(t))
            _pipe(p,GRAPHITE if motor else ALLOY,[start,end],
                  .015 if motor else .00155,n=5 if motor else 3)
            if not motor and j in (3,15):
                p.link(HONEY,(x+.14*cos(t),0,h+.14*sin(t)),
                       (x+.207*cos(t),0,h+.207*sin(t)),.009,n=6)
        if motor and x>0:
            _hoop(p,x,h,[(.095,.039),(.095,.045),(.059,.045),(.059,.039)],ALLOY,16)
            p.link(GRAPHITE,(x-.062,.05,h+.052),(x-.084,.05,h+.007),.024)
        r=h+.018
        a=w+.014
        arc=(.56,2.99) if x>0 else (-.24,3.33)
        _hoop(p,x,h,[(r-.012,-a),(r+.002,-a*.71),(r+.006,a*.54),
                     (r-.009,a),(r-.016,a),(r-.003,0),(r-.017,-a)],
              COAT if motor and x>0 else GRAPHITE,14,arc)
        for d in (-1,1):
            if x>0:
                _pipe(p,ALLOY if motor else COAT,[(x,.061*d,h),(.499,.059*d,h+.105),
                      (.426,.047*d,.506),(.385,.019*d,.653)],.018 if motor else .014,7)
                if motor:
                    p.link(GRAPHITE,(x,.061*d,h),(.491,.059*d,h+.122),.026,n=7)
            else:
                _pipe(p,GRAPHITE if motor else COAT,[(x,.059*d,h),
                      (-.324,.062*d,.272),(-.093,.032*d,.292)],.023 if motor else .012)
                if motor:
                    p.link(ALLOY,(x,.073*d,h),(-.45,.119*d,.515),.016)
                    p.link(GRAPHITE,(-.506,.089*d,.314),(-.457,.116*d,.487),.028)
                else:
                    _pipe(p,COAT,[(x,.051*d,h),(-.434,.052*d,.488),
                                 (-.239,.015*d,.676)],.012)
    p.link(GRAPHITE,(-.147,0,.289),(-.215,.175,.015),.012)
    p.box(-.215,.175,0,.057,.031,.017,TIRE)


def _basket(p,x,z,wide):
    """Tapered open mesh basket with rolled rim, flat floor and rigid back plate."""
    a,b=(.139,.178) if wide else (.122,.16)
    h=.193 if wide else .208
    p.box(x,0,z,a*1.62,b*1.66,.013,GRAPHITE)
    for i in range(3):
        f=(0.,.51,1.)[i]
        u,v=a*(.82+.18*f),b*(.84+.16*f)
        level=z+h*f
        pts=[(x+u*s,v*d,level) for s,d in ((1,1),(-1,1),(-1,-1),(1,-1),(1,1))]
        _pipe(p,GRAPHITE,pts,.007 if i==2 else .004)
    for d in (-1,1):
        for j in range(-5,6):
            y=b*j/5
            _pipe(p,GRAPHITE,[(x+a*.82*d,y*.84,z),(x+a*d,y,z+h)],.0033,4)
        for j in range(-3,4):
            u=a*j/4
            _pipe(p,GRAPHITE,[(x+u*.82,b*.84*d,z),(x+u,b*d,z+h)],.0033,4)
        _pipe(p,GRAPHITE,[(.373,d*.055,z+.097),(x-a*.9,d*.055,z+.103),
                           (x-.062,d*.055,z-.014),(x+.088,d*.055,z-.009)],.009)
    p.box(x+a*.969,0,z+.081,.018,.164,.098,GRAPHITE)
    p.box(x+a*1.047,0,z+.09,.006,.143,.08,COAT)
    for k in (-1,0,1):
        p.link(ALLOY,(x+a*1.083,.026*k-.011,z+.115),(x+a*1.083,.026*k+.011,z+.144),.004)


def _controls(p,style,h):
    motor=style>=2
    p.link(ALLOY,(.369,0,.652),(.308,0,h),.025 if motor else .018,n=9)
    for d in (-1,1):
        x=.219+(d*.033 if style in (1,3) else -.016*d)
        _pipe(p,GRAPHITE if motor else ALLOY,[(.305,0,h-.025),(.311,d*.098,h-.018),
              (x+.044,d*.168,h+.021),(x-.02,d*.28,h+.027)],.015,7)
        p.link(TIRE,(x+.035,.18*d,h+.022),(x-.02,.288*d,h+.028),.021,n=8)
        p.link(GRAPHITE,(x+.04,.164*d,h+.022),(x+.029,.191*d,h+.024),.026)
        _pipe(p,ALLOY,[(x+.035,d*.179,h+.025),(x+.075,d*.204,h+.003),
                      (x+.042,d*.275,h-.002)],.006)
        _pipe(p,TIRE,[(x+.055,d*.183,h+.009),(.375,d*.175,h-.071),
                      (.429,d*.127,h-.154),(.398,d*.058,h-.241),
                      (.354,d*.034,h-.278)],.004,4)
        if motor:
            _pipe(p,ALLOY,[(x+.028,d*.173,h+.027),(x+.054,d*.193,h+.128),
                  (x+.042,d*.247,h+.215)],.007,6)
            p.link(GRAPHITE,(x+.031,.176*d,h+.025),(x+.045,.183*d,h+.078),.013)
            p.oval(GRAPHITE,x+.044,d*.25,h+.225,.024,.062,.043,10)
            p.oval(LENS,x+.026,d*.25,h+.226,.009,.055,.037,10)


def _pedal_cycle(p,style):
    h=1.021 if style else .974
    _controls(p,style,h)
    p.link(COAT,(.396,0,.616),(.338,0,.843),.033,n=9)
    p.link(COAT,(-.093,0,.288),(-.23,0,.714),.027,n=9)
    if style:
        _pipe(p,COAT,[(-.093,0,.282),(.134,0,.405),(.365,0,.731)],.032,8)
        _pipe(p,COAT,[(-.182,0,.533),(.093,0,.552),(.366,0,.773)],.02,8)
    else:
        _pipe(p,COAT,[(-.107,0,.284),(.014,0,.306),(.105,0,.338),(.179,0,.391),
              (.257,0,.525),(.36,0,.755)],.045,9)
        _pipe(p,COAT,[(-.177,0,.492),(-.031,0,.427),(.043,0,.424),
                       (.135,0,.447),(.234,0,.509)],.018,7)
    p.link(ALLOY,(-.218,0,.657),(-.269,0,.861+.043*style),.018)
    p.link(GRAPHITE,(-.22,0,.672),(-.232,0,.717),.034)
    z=.851+.043*style
    p.shell(VINYL,[(z-.032,-.264,0,.095,.05),(z,-.278,0,.129,.085),
                   (z+.026,-.29,0,.117,.083),(z+.034,-.302,0,.088,.067)],12)
    _basket(p,.531,.677,False)
    p.link(GRAPHITE,(.56,0,.65),(.637,0,.65),.035,n=10)
    p.link(LENS,(.634,0,.65),(.641,0,.65),.027,n=10)
    _pipe(p,GRAPHITE,[(-.24,0,.678),(-.412,0,.671),(-.494,0,.631)],.015)
    p.oval(RED,-.719,0,.561,.02,.037,.026)
    # Chaincase, cranks, pedal platforms, rear immobiliser and reflector bands.
    p.link(GRAPHITE,(-.096,-.068,.293),(-.096,-.043,.293),.096,n=14)
    p.link(COAT,(-.096,-.072,.293),(-.096,-.066,.293),.068,n=14)
    for sign in (-1,1):
        p.link(GRAPHITE,(-.535,-.055,.302+sign*.043),(-.096,-.055,.293+sign*.087),.008)
        x,z=-.096+sign*.111,.293+sign*(.07 if style else -.082)
        p.link(ALLOY,(-.096,sign*.078,.293),(x,sign*.083,z),.012)
        p.box(x,sign*.125,z-.011,.079,.1,.022,TIRE)
        p.box(x+.04,sign*.127,z-.006,.004,.063,.012,HONEY)
        p.link(GRAPHITE,(-.4,sign*.046,.583),(-.364,sign*.042,.48),.025)
    p.link(ALLOY,(-.096,-.084,.293),(-.096,.084,.293),.017)
    p.link(ALLOY,(-.185,0,.578),(-.196,0,.61),.028)


def _moped(p,style):
    retro=style==3
    h=(.986,1.018,.973)[style-2]
    _controls(p,style,h)
    # Horizontal sections of the battery enclosure rise behind the step-through.
    def skin(mat,rows,n=16,power=.76):
        if rows[0][0]>.49:
            p.shell(mat,[(z,x,0,rx,ry) for z,x,rx,ry in rows],n,power)
            return
        # Recess both aprons around the tyres and mudguards while keeping
        # the wider outboard cheeks. Extra sections keep the arch concave.
        def q(v):
            return abs(v)**power * (1 if v>=0 else -1)
        rings=[]
        for z,x,rx,ry in rows:
            limit=.535-sqrt(.268**2-(z-.222)**2) if z<.49 else 1.
            ring=[]
            for j in range(n):
                a=tau*j/n
                u=x+rx*q(cos(a))
                y=ry*q(sin(a))
                relief=max(0.,min(1.,(.159-abs(y))/.061))
                u+=(min(limit,max(-limit,u))-u)*relief
                ring.append((u,y,z))
            rings.append(ring)
        p.mb.add_loft(rings,mat,cap_start=True,cap_end=True)
    skin(GRAPHITE,[(.189,.012,.246,.117),(.209,.005,.255,.147),
                  (.258,.004,.261,.164),(.275,.004,.261,.163)],power=.42)
    skin(TIRE,[(.269,.008,.255,.161),(.285,.001,.257,.158)],12,.37)
    for d in (-1,1):
        for i in range(3):
            p.link(VINYL,(-.107,d*(.064+.033*i),.286),(.189,d*(.064+.033*i),.286),.004)
    stretch=.026 if retro else 0.
    skin(COAT,[(.226,-.214,.16,.124),(.312,-.232,.196,.153),
               (.416,-.268,.238,.179),(.47,-.311,.286,.19),(.489,-.327,.305,.192),
               (.508,-.355,.349,.199+stretch),(.571,-.372,.349,.194+stretch),
               (.612,-.371,.333,.18+stretch),(.652,-.365,.286,.155),
               (.669,-.361,.256,.145)],20,.91 if retro else .69)
    # Padded saddle with a separately swept edge welt and raised passenger pad.
    skin(GRAPHITE,[(.627,-.357,.293,.16),(.652,-.352,.306,.168),
                   (.662,-.348,.303,.167)])
    skin(VINYL,[(.654,-.35,.302,.167),(.682,-.35,.309,.173),
                (.713,-.362,.299,.169),(.733,-.381,.268,.154),
                (.743,-.406,.209,.128),(.746,-.421,.139,.092)],20,.69)
    skin(TIRE,[(.677,-.351,.31,.174),(.684,-.351,.31,.174)],20,.69)
    if not retro:
        skin(VINYL,[(.711,-.524,.128,.145),(.752,-.52,.119,.137),
                    (.765,-.518,.087,.107)],12,.71)
    # Layered front leg shield and recessed knee panel. The opening below the
    # headlight is intentional, revealing the steering stem and cable housing.
    skin(GRAPHITE,[(.262,.236,.066,.136),(.323,.251,.068,.155),
                   (.414,.281,.066,.167),(.547,.32,.064,.181),(.695,.343,.065,.162),
                   (.791,.326,.051,.115)],16,.7)
    skin(COAT,[(.223,.275,.079,.124),(.254,.275,.097,.146),
               (.315,.302,.108,.165),(.409,.353,.106,.184),
               (.462,.379,.106,.192),(.485,.389,.106,.194),
               (.526,.399,.104,.197),(.599,.417,.112,.201+stretch),
               (.674,.408,.111,.196+stretch),(.733,.384,.093,.165),
               (.81,.352,.073,.139),(.827,.344,.062,.104)],20,.89 if retro else .67)
    skin(GRAPHITE,[(.802,.34,.078,.113),(.819,.34,.073,.119),(.837,.339,.061,.089)])
    if not retro:
        # A recessed central vent, inset reflector and a narrow lower grille.
        p.oval(GRAPHITE,.516,0,.601,.018,.058,.073,10)
        p.oval(ALLOY,.531,0,.628,.006,.024,.017)
        for k in range(3):
            p.link(ALLOY,(.531,-.032,.571+k*.013),(.531,.032,.571+k*.013),.003)
    for d in (-1,1):
        # Side protective trim, footrest, signal lenses and lower reflector.
        _pipe(p,GRAPHITE,[(-.645,.115*d,.512),(-.537,(.182+stretch*.5)*d,.509),
             (-.364,(.204+stretch)*d,.525),(-.244,(.199+stretch*.7)*d,.543),
             (-.161,(.188+stretch*.25)*d,.551),(-.098,.155*d,.556)],.009)
        p.link(ALLOY,(-.282,.15*d,.365),(-.129,.18*d,.353),.017)
        p.link(TIRE,(-.208,.165*d,.359),(-.121,.181*d,.352),.019)
        p.oval(GRAPHITE,.483,.136*d,.673,.021,.034,.046,8)
        p.oval(HONEY,.495,.136*d,.673,.016,.028,.039,8)
        p.oval(RED,-.658,.127*d,.55,.028,.031,.023,8)
        _pipe(p,ALLOY,[(-.532,.136*d,.525),(-.664,.132*d,.673),
                        (-.756,.137*d,.695),(-.826,.114*d,.695)],.012,6)
    p.link(GRAPHITE,(-.682,0,.554),(-.724,0,.554),.064,n=10)
    p.oval(RED,-.722,0,.551,.024,.112,.049,12)
    p.oval(LENS,-.722,0,.506,.014,.049,.011,8)
    p.box(-.723,0,.411,.019,.161,.085,GRAPHITE)
    p.box(-.735,0,.422,.007,.139,.063,ALLOY)
    # Round retro nacelle or broad modern housing with a sealed optical unit.
    if retro:
        p.link(COAT,(.252,0,h),(.382,0,h),.111,.105,18)
        p.link(ALLOY,(.379,0,h),(.407,0,h),.109,.106,18)
        p.link(GRAPHITE,(.403,0,h),(.411,0,h),.094,n=18)
        p.oval(LENS,.409,0,h,.019,.089,.089,14)
        p.link(ALLOY,(.429,-.076,h-.009),(.429,.076,h-.009),.006)
    else:
        skin(COAT,[(h-.106,.32,.061,.082),(h-.072,.331,.092,.116),
                   (h-.03,.348,.116,.152),(h+.02,.344,.107,.149),
                   (h+.055,.327,.089,.135),(h+.068,.318,.067,.089)])
        p.oval(GRAPHITE,.444,0,h-.014,.033,.124,.061,12)
        p.oval(LENS,.462,0,h-.012,.022,.105,.047,12)
        for d in (-1,1):
            p.oval(ALLOY,.48,d*.046,h-.014,.009,.032,.027)
            p.link(LENS,(.483,d*.005,h+.011),(.469,d*.092,h+.019),.006)
    p.oval(GRAPHITE,.255,0,h+.051,.054,.083,.027)
    p.oval(LENS,.239,0,h+.068,.039,.062,.011)
    p.box(-.747,0,.681,.212,.241,.03,GRAPHITE)
    if style==2:
        skin(GRAPHITE,[(.695,-.745,.107,.13),(.73,-.751,.139,.162),
                       (.781,-.757,.158,.184),(.843,-.754,.165,.191)],16,.58)
        skin(TIRE,[(.839,-.755,.167,.192),(.853,-.755,.167,.192)],16,.58)
        skin(COAT,[(.852,-.755,.166,.191),(.9,-.757,.153,.175),
                   (.925,-.754,.126,.139),(.932,-.75,.073,.092)],16,.62)
        p.oval(RED,-.916,0,.832,.017,.141,.023,10)
        p.box(-.925,0,.805,.013,.047,.06,GRAPHITE)
    elif retro:
        _basket(p,.617,.585,True)
    else:
        for d in (-1,1):
            _pipe(p,ALLOY,[(-.744,.098*d,.705),(-.798,.098*d,.766),
                           (-.809,.098*d,.882)],.011)
        skin(VINYL,[(.783,-.801,.026,.093),(.802,-.808,.039,.131),
                     (.874,-.812,.046,.139),(.904,-.814,.033,.115)],12,.55)


def _vehicle(style):
    mb=MeshBuilder(f"r13_template_{style}")
    p=_Part(mb,(0.,0.),0.,90.)
    _wheels(p,style>=2,style)
    if style<2:
        _pedal_cycle(p,style)
    else:
        _moped(p,style)
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def _place(out,source,origin,s,r,brg,color):
    """Transform shared prototype vertices and normals, keeping each UV chart."""
    e,n=yard.xy(s,r)
    e,n=e-origin[0],n-origin[1]
    angle=radians(brg)
    a,b=sin(angle),cos(angle)
    iv,it,inn=len(out._verts),len(out._uvs),len(out._normals)
    out._verts.extend((e+a*x-b*y,n+b*x+a*y,z) for x,y,z in source._verts)
    out._uvs.extend(source._uvs)
    out._normals.extend((a*x-b*y,b*x+a*y,z) for x,y,z in source._normals)
    for mat,faces in source._faces_by_mat.items():
        slot=out._faces_by_mat.setdefault(color if mat==COAT else mat,[])
        slot.extend(tuple((v+iv,t+it,k+inn) for v,t,k in face) for face in faces)


def upgrade_cycles(scene,folder):
    """Call after select_normals. R13 replaces only the R05 baked-in vehicles."""
    mats=scene["materials"]
    _materials(mats)
    meshes,props=scene["custom_meshes"],scene["props"]
    meshes[:]=[m for m in meshes if not m["id"].startswith("R13_Bay_")]
    props[:]=[a for a in props if not a["id"].startswith("R13_Bay_")]
    # Keep the detailed Blender station rack, its own LODs and all stop positions.
    for actor in props:
        if "A1_Cycle" in actor.get("tags",[]):
            override=actor.setdefault("material_overrides",{})
            original=override.get("cycle_frame","cycle_frame")
            override["cycle_frame"]={"cycle_frame":"r13_taxi","cycle_teal":"r13_sea",
                                     "cycle_slate":"r13_ink"}.get(original,original)
            override.update(cycle_tire=TIRE,cycle_charcoal=GRAPHITE,cycle_metal=ALLOY)
    templates=[_vehicle(i) for i in range(5)]
    built=[]
    for mid,origin,group in _slots():
        mb=MeshBuilder(mid)
        for s,r,brg,style,color in group:
            _place(mb,templates[style],origin,s,r,brg,color)
        path=f"meshes/{mid}.obj"
        mb.export_obj(Path(folder)/path)
        meshes.append(dict(id=mid,obj_path=path,category="prop",source="generated",
                           materials=mb.materials_used))
        props.append(dict(id=mid,category="props",kind="mesh",position_en_m=[*origin,.16],
                          size_m=[1.,1.,1.],bearing_deg=90.,pitch_deg=0.,roll_deg=0.,
                          mesh_id=mid,material=GRAPHITE,material_overrides={},
                          cast_shadow=True,source="generated",tags=["R13_Cycles"]))
        built.append(mid)
    for key in ("r09_import_normals","r13_meshes"):
        ids=scene.setdefault(key,[])
        ids[:]=[n for n in ids if not n.startswith("R13_Bay_")]+built
