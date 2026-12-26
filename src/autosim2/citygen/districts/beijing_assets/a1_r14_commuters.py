"""R14 commuters. Existing CC0 heads and eleven local joint frames, in metres."""
from __future__ import annotations

from math import cos, exp, pi, radians, sin, sqrt, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.ue_scripts import a1_motion
from . import a1_r06_life as life
from . import a1_r08_walkers as rig
from . import a1_r11_faces as faces
from . import a1_r12_clothing as cut
from .a1_r09_environment import share_smooth_vertices

SKIN=((185,136,111),(207,157,131),(170,119,92))
HAIR=((35,30,29),(61,40,32),(29,26,25))
FRAME="r14_acetate"
PHONE="r14_screen"


def _face_map(style):
    """Paint shadows in the local face UV chart, aligned with the eyelid and lip loops."""
    rng=np.random.default_rng(1421+style)
    y,z=np.meshgrid(np.linspace(-.096,.096,1024),np.linspace(.79,.518,1024))
    d=np.abs(y)
    rgb=np.full((*y.shape,3),SKIN[style],float)
    def oval(u,v,w,h):
        return np.exp(-((d-u)/w)**2-((z-v)/h)**2)
    def paint(mask,color,alpha):
        rgb[:]+=(np.array(color)-rgb)*(alpha*mask)[...,None]
    paint(oval(.054,.637,.026,.027),[175,73,57],.25)
    paint(oval(.029,.662,.023,.014),[116,65,47],.37)
    paint(oval(.029,.657,.017,.003),[123,72,63],.24)
    paint(oval(.031,.672,.017,.006),[105,55,49],.44)
    paint(oval(.028,.67+.002*np.cos(142*(d-.029)),.015,.0012),[61,36,32],.8)
    paint(oval(.029,.693,.024,.009),[234,177,143],.17)
    paint(oval(.015,.643,.005,.018),[128,76,56],.22)
    paint(oval(.01,.62,.005,.0027),[57,28,22],.79)
    paint(oval(.018,.609,.006,.017),[124,72,54],.21)
    paint(oval(.001,.63,.011,.008),[201,108,90],.24)
    # Each head has a different mouth height in the source geometry.
    seam=(.5939,.6012,.5941)[style]+.0022*(d/.019)**2-.0007*np.cos(360*y)
    lips=np.exp(-((z-seam)/.0062)**2-(d/.019)**4)
    paint(lips,([150,72,67],[165,69,64],[135,63,59])[style],.68)
    paint(oval(.003,seam-.005,.013,.0021),[206,119,105],.42)
    paint(oval(.003,seam,.018,.00135),[58,27,26],.88)
    paint(oval(.021,seam,.0025,.0023),[62,34,28],.65)
    paint(oval(.003,seam-.013,.016,.0047),[126,70,59],.33)
    # The brow tail narrows and has a fine directional breakup at its edge.
    brow=.685+.0053*np.sin((d-.013)*77)+.0012*np.sin(68*y)+.001*style
    t=np.clip((d-.009)/.044,0,1)
    edge=np.clip((d-.008)/.005,0,1)*np.clip((.055-d)/.012,0,1)
    hair=.5+.5*np.cos(6350*d-(800+2400*t)*z+1.1*np.sin(2704*d))
    width=(.0041,.0034,.0045)[style]*(1.13-.54*t)
    arch=np.exp(-((z-brow)/width)**2)*edge
    paint(arch,[70,47,36],.71)
    paint(arch*(.68+.32*hair),HAIR[style],.89)
    grain=rng.normal(size=z.shape)
    if style!=1:
        stubble=oval(.014,.572,.046,.024)+.51*oval(.01,.607,.015,.004)
        paint(stubble,[73,65,60],.19 if style==0 else .28)
        rgb+=np.minimum(grain,0.)[...,None]*stubble[...,None]*9
    paint(oval(.081,.652,.012,.08),[125,63,51],.22)
    paint(oval(.012,.748,.07,.017),[89,51,42],.24)
    rgb+=(grain*2.6+.84*np.cos(1302*y+17*np.sin(118*z)))[...,None]
    return rgb


def _eye_map(style):
    y,z=np.meshgrid(np.linspace(-.017,.017,256),np.linspace(.017,-.017,256))
    r=np.hypot(y,z)
    a=np.arctan2(z,y)
    rgb=np.full((*y.shape,3),[203.,189.,174.])
    iris=np.clip((.00595-r)/.0005,0,1)
    fiber=np.sin(78*a+4200*r)+np.cos(37*a+8*np.sin(18*a))
    brown=np.array(((69,44,26),(77,53,37),(56,39,26))[style])
    iris_color=(brown+fiber[...,None]*6)*np.clip((.006-r)*2000,.39,1)[...,None]
    rgb+=(iris_color-rgb)*iris[...,None]
    rgb+=(np.array([21,16,15])-rgb)*np.clip((.00295-r)/.00045,0,1)[...,None]
    rgb*=np.clip(1-z*59,.46,1.)[...,None]
    rgb+=205*np.exp(-((y-.0017)/.00076)**2-((z-.00155)/.0008)**2)[...,None]
    return rgb


def _hair_map(style):
    y,x=np.mgrid[0:512,0:1024]
    u=x*tau/1024
    v=y/512
    comb=u+.018*np.sin(u*9+v*8)+.016*np.sin(7*v+3*u)
    tone=.95+.115*np.cos(23*comb)+.062*np.sin(56*comb)
    tone+=.12*np.sin(302*comb+1.3*np.sin(79*u))+.1*np.sin(174*comb)
    tone+=.08*np.sin(4*u+11*v)+.095*np.sin(v*pi)
    return tone[...,None]*HAIR[style]


def _materials(scene,folder):
    m=scene["materials"]
    tex={x["id"]:x for x in scene["textures"]}
    def solid(key,rgb,rough,spec):
        m[key]=dict(m["ped_cloth_light"],base_color=[x/255 for x in rgb],
                    roughness=rough,specular=spec,metallic=0.)
    def paint(key,arr,rough,spec):
        path=f"textures/{key}.png"
        Image.fromarray(np.clip(arr+.5,0,255).astype(np.uint8)).save(folder/path)
        tex[key]=dict(id=key,path=path,source="generated",srgb=True)
        solid(key,(255,255,255),rough,spec)
        m[key].update(texture_id=key,texture_tint_linear=[1.]*3,uv_scale=[1.,1.])
    solid(FRAME,(44,34,31),.34,.4)
    solid(PHONE,(52,69,83),.23,.44)
    for i in range(3):
        paint(f"r14_face_{i}",_face_map(i),.61,.295)
        paint(f"r14_eyes_{i}",_eye_map(i),.285,.37)
        paint(f"r14_hair_{i}",_hair_map(i),.69,.28)
        solid(f"r14_lock_{i}",tuple(c*1.14 for c in HAIR[i]),.66,.275)
        solid(f"r14_root_{i}",tuple(c*.88 for c in HAIR[i]),.71,.22)
        solid(f"r14_skin_{i}",tuple(c*.95 for c in SKIN[i]),.64,.27)
        solid(f"r14_nail_{i}",tuple(c+v for c,v in zip(SKIN[i],(9,11,15))),.55,.28)
    scene["textures"][:]=tex.values()


def _eyes(p,style,eye):
    # The pupil, limbal ring and catchlight share the corneal surface. Keep its
    # pole facing upwards so no UV pinch occurs in the centre of the iris.
    for d in (-1,1):
        x,y,z=map(float,eye)
        x,y,z=x+.00055,d*y,z-.0011
        rings=[]
        for j in range(15):
            a=pi*(j/14-.5)*.98
            rings.append([(x+.0151*cos(a)*cos(t),y+.015*cos(a)*sin(t),z+.015*sin(a))
                          for t in (tau*k/26 for k in range(26))])
        for lo,hi in zip(rings,rings[1:]):
            for j in range(26):
                xyz=(lo[j-1],lo[j],hi[j],hi[j-1])
                p.mb.add_quad(*xyz,f"r14_eyes_{style}",
                              uvs=tuple((.5+(b-y)/.034,.5+(c-z)/.034) for a,b,c in xyz))
        if style==0:
            rim=[(.119-.009*cos(t),d*(.032+.026*cos(t)),.667+.016*sin(t))
                 for t in (tau*k/22 for k in range(22))]
            for a,b in zip(rim,rim[1:]+rim[:1]):
                p.link(FRAME,a,b,.00117,n=5)
            p.link(FRAME,rim[0],(.014,d*.075,.671),.00147)
            p.link(FRAME,(.014,d*.075,.671),(-.007,d*.076,.655),.0015)
            p.link(FRAME,rim[11],(.129,0,.67),.00125)


def _lock(p,mat,path,w,h):
    """Tapered, flattened hair clump following the comb direction."""
    pts=np.array(path)
    direct=np.gradient(pts,axis=0)
    direct/=np.linalg.norm(direct,axis=1,keepdims=True)
    normal=pts-[.014,0.,.683]
    side=np.cross(normal,direct)
    side/=np.linalg.norm(side,axis=1,keepdims=True)
    normal=np.cross(direct,side)
    rings=[]
    for j,(pt,u,v) in enumerate(zip(pts,side,normal)):
        s=j/(len(path)-1)
        k=.09+.81*sin((.18+.82*s)*pi)**.73
        rings.append([tuple((pt+k*(u*w*cos(a)+v*h*sin(a))).tolist())
                      for a in (tau*i/6 for i in range(6))])
    p.mb.add_loft(rings,mat,cap_start=True,cap_end=True)


def _hair(p,style):
    # Fitted skull envelopes differ between CC0 heads, notably at the nape.
    rng=Random(146+style)
    long=style==1
    height=(.811,.804,.8)[style]
    rows=[(.558,-.001,.067,.056),(.614,.004,.079,.065),
          (.65,.009,.097,.071),(.689,.014,.109,.076),
          (.718,.016,.11,.077),(.735,.016,.107,.075),
          (.758,.014,.099,.069),(.778,.012,.085,.06),
          (.79,.012,.066,.05),(height-.005,.011,.042,.032),
          (height,.012,.005,.004)]
    def scalp(t,u):
        c,s=cos(t),sin(t)
        # A receding temple with a short sideburn, raised clear of the ear.
        front=(.733+.013*sin(3*t+.7),.744-.018*abs(s),.711+.005*sin(5*t))[style]
        line=.609+.059*max(0.,c+1.)**2
        if long:
            line=.567+.081*(c+1.)
        line=min(line,.678)
        z0=line+(front-line)*min(1.,max(0.,(c-.31)/.39))
        z0-=.023*exp(-((c-.31)/.096)**2)
        z0+=.0011*sin(26*t+.8)+.0009*cos(19*t)
        z=z0+(height-z0)*u
        for a,b in zip(rows,rows[1:]):
            if z<=b[0]+1e-8:
                f=(z-a[0])/(b[0]-a[0])
                x,rx,ry=[v+f*(w-v) for v,w in zip(a[1:],b[1:])]
                break
        wave=(.0016*sin(19*t+5*u)+.0011*cos(33*t-4*u))*(1-u)
        if long:
            x+=.007
            rx-=.007
            ry+=.005
        if style==2:
            rx-=.002
            ry-=.002
        sweep=(.007,.005,.003)[style]*sin(t*3+u*2)*u*(1-u)
        # Tuck the base into the scalp, taper the tips and open the side part.
        k=1-.11*exp(-u*77)
        return x+c*(k*rx+wave),s*(k*ry+wave)+sweep,z
    rings=[]
    n=96
    us=[0.,.017,.04,.09,.15,.24,.33,.43,.52,.61,.7,.78,.85,.91,.95,.974,.99,1.]
    for u in us:
        rings.append([scalp(tau*(k/n-.5),u) for k in range(n)])
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(n):
            k=(j+1)%n
            u,v=j/n,(j+1)/n
            p.mb.add_quad(a[j],a[k],b[k],b[j],f"r14_hair_{style}",
                          uvs=((u,us[i]),(v,us[i]),(v,us[i+1]),(u,us[i+1])))
    root=f"r14_root_{style}"
    light=f"r14_lock_{style}"
    for j in range(n):
        p.mb.add_triangle((.019 if long else .012,0.,height+.001),rings[-1][j-1],rings[-1][j],root)
    # Short wisps and broader swept locks overlap the contour at different depths.
    for k in range(78):
        t=tau*(k/78-.5)+rng.uniform(-.024,.024)
        fringe=cos(t)>.53
        bend=(.7 if style==0 else -.16 if style==2 else (.55 if t<0 else -.55))
        rise=rng.uniform(.47,.92)
        fall=rng.uniform(.002,.009) if fringe else rng.uniform(.002,.007)
        if long:
            fall*=.42
        path=[]
        for j in range(8):
            f=j/7
            a=t+bend*(1-f)**1.2
            x,y,z=scalp(a,.022+rise*(1-f))
            lift=.0006+.002*sin(f*pi)
            path.append((x+lift*cos(a),y+lift*sin(a),z-fall*f**5))
        _lock(p,light if k%5 in (0,3) else root,path,rng.uniform(.0014,.0036),.0013)
    if long:
        # Loose low ponytail with temple strands instead of a rigid hair block.
        p.oval(root,-.069,0,.632,.045,.051,.047,15)
        p.shell(root,[(.466,-.122,.014,.026,.025),(.514,-.116,.01,.038,.046),
                      (.581,-.089,0,.043,.051),(.64,-.071,0,.027,.041)],18)
        for d in (-1,1):
            for k in range(8):
                x=.035+.004*k
                _lock(p,root if k%2 else light,
                      [(x,.071*d,.729),(x-.01,.079*d,.689),(.041,.079*d,.643),
                       (.047,.071*d,.593),(.037,.083*d,.556+k*.005)],.005,.002)


def _head(p,style,neck_fit=False):
    with np.load(faces.BASE/f"head_{style}.npz",allow_pickle=False) as data:
        # The cropped CC0 neck includes a few triangles from the shoulders.
        # Tuck its open lower edge inside the collar without altering the jaw.
        def neckline(x,y,z):
            t=min(1.,max(0.,(.555-z)/.017))
            if neck_fit:
                return x*(1-.22*t),y*(1-.42*t),z-.036*t
            return x*(1-.22*t),y*(1-.51*t),z-.022*t
        pts=[neckline(*a) for a in data["xyz"].astype(float).tolist()]
        uv=[(.5+y/.192,(z-.518)/.272) if x>.032 else (.962 if y>0 else .038,(z-.518)/.272)
            for x,y,z in pts]
        if neck_fit:
            uv=[(u,max(.018,v)) for u,v in uv]
        for face in data["face"]:
            # Never interpolate through the facial atlas across the nape.
            if max(pts[j][0] for j in face)<.032:
                chart=tuple((.039+pts[j][1]*.25,.071+(pts[j][2]-.49)*2.62) for j in face)
            else:
                chart=tuple(uv[j] for j in face)
            p.mb.add_quad(*(pts[j] for j in face),f"r14_face_{style}",
                          uvs=chart)
        _eyes(p,style,data["eye"])
    if not neck_fit:
        p.shell(f"r14_skin_{style}",[(.47,0.,0.,.055,.052),(.526,0.,0.,.046,.045),
                                  (.573,.012,0.,.043,.046)],20)
    _hair(p,style)


def _hand(p,style,d):
    """Relaxed palm. Stagger distal joints and curl the fingers towards the leg."""
    skin=f"r14_skin_{style}"
    nail=f"r14_nail_{style}"
    w=(1.,.93,1.02)[style]
    p.shell(skin,[(z,x,d*y,w*rx,w*ry) for z,x,y,rx,ry in (
        (-.351,.006,.023,.031,.012),(-.34,.006,.025,.039,.014),
        (-.325,.006,.025,.042,.017),(-.303,.004,.024,.038,.02),
        (-.279,.002,.021,.029,.019),(-.25,0,.021,.031,.024))],18)
    for k,(length,r) in enumerate(((.054,.0081),(.069,.0095),(.077,.0099),(.069,.0093))):
        x=.006+(k-1.5)*.019*w
        offset=.006*(3-k)
        z=-.331+(k-1.5)**2*.0017
        p.shell(skin,[(z-f*length*w,x+dx,d*(y-f*offset),r*w*s,r*w*s)
                      for f,dx,y,s in ((1.,.004,.004,.44),(.95,.003,.006,.79),
                         (.78,.002,.012,.855),(.68,.002,.017,.95),
                         (.47,.001,.021,.91),(.42,.001,.022,1.),(.17,0,.024,1.03),
                         (0.,0,.025,1.08))],10)
        p.oval(nail,x+.002,d*(.016-.85*offset),z-.873*length*w,.0051,.0015,.0065,8)
    p.shell(skin,[(z,x,d*y,rx*w,ry*w) for z,x,y,rx,ry in (
        (-.361,.048,-.011,.006,.006),(-.356,.049,-.01,.01,.008),
        (-.34,.05,-.002,.011,.011),(-.33,.047,.005,.013,.013),
        (-.313,.039,.014,.017,.015),(-.295,.026,.02,.012,.013))],12)


def _sleeves(upper,lower,style,d,coat,w):
    def sleeve(p,kind,rows):
        # The gait solver has 207 mm shoulder pivots. Tuck the cap into the
        # yoke, but let the elbows hang clear of the belt and the backpack.
        def inset(z):
            return .015*min(1.,max(0.,(z+.187)/.145)) if kind=="upper" else 0.
        cut._cloth(p,coat,[(z,x,d*(y-inset(z)),rx*w,ry*w) for z,x,y,rx,ry in rows],
                   kind,d,n=28,power=.96)
    # The sleeve head falls outward from the shoulder seam, leaving the pivot
    # inside both layers during arm swing. A half-overlap covers the elbow bend.
    sleeve(upper,"upper",[
        (-.344,.003,.004,.021,.023),(-.324,.002,.007,.047,.043),
        (-.302,-.002,.009,.055,.051),(-.278,0,.011,.057,.052),
        (-.227,.003,.012,.058,.054),(-.15,0,.012,.062,.056),
        (-.091,.002,.006,.069,.062),(-.053,0,-.001,.075,.064),
        (-.027,-.002,-.007,.076,.064),(-.007,-.005,-.016,.071,.06),
        (.012,-.005,-.033,.061,.055),(.027,-.009,-.051,.046,.046),
        (.038,-.008,-.071,.024,.026)])
    sleeve(lower,"lower",[
        (-.251,.003,.022,.041,.038),(-.231,.002,.023,.047,.043),
        (-.204,.004,.023,.049,.046),(-.165,.002,.02,.051,.046),
        (-.108,.003,.017,.055,.05),(-.061,.001,.013,.057,.053),
        (-.03,.001,.011,.056,.051),(-.009,-.002,.009,.054,.05),
        (.013,-.002,.008,.049,.046),(.031,0,.006,.036,.034),
        (.043,0,.006,.017,.016)])
    cut._cloth(lower,(cut.WEB,cut.TAN,cut.BONE)[style],
               [(-.264,.002,d*.021,.037,.035),(-.26,.002,d*.021,.04,.038),
                (-.243,.002,d*.022,.044,.04),(-.239,.002,d*.022,.046,.042)],n=20)
    _hand(lower,style,d)


def _parts(style,neck_fit=False):
    coat,pants,width=((cut.NAVY,cut.DENIM,.99),(cut.CAMEL,cut.JEANS,.927),
                      (cut.SNOW,cut.JEANS,1.02))[style]
    parts={}
    def part(kind,side="",d=1):
        name=kind+side
        parts[name]=mb=MeshBuilder(f"R08_Figure_{style}_{name}")
        if kind in ("thigh","shin"):
            return cut._SleeveOrLeg(mb,kind,d,style)
        return life._Part(mb,(0.,0.),0.,90.)
    body=part("torso")
    shell=cut._jacket(body,style,coat,width)
    cut._gear(body,style,width,shell)
    # Shape the yoke, the backpack webbing and their seams in a single pass.
    def shape(v):
        x,y,z=v
        u=min(1.,max(0.,(z-.262)/.202))
        fall=max(0.,abs(y)-.076)
        # Keep a small amount of ease at the hem for the advancing thigh.
        hem=min(1.,max(0.,(.073-z)/.105))
        return x*(1.+.109*hem),y*(1.-.05*u+.025*hem),z-fall*.29*u+(.02,.031,.009)[style]*hem
    body.mb._verts[:]=map(shape,body.mb._verts)
    # Recompute the affected face normals before smoothing across the yoke.
    for faceset in body.mb._faces_by_mat.values():
        for f in faceset:
            (a,_,n),(b,_,_),(c,_,_)=f
            x,y,z=body.mb._verts[a-1]
            x1,y1,z1=body.mb._verts[b-1]
            x2,y2,z2=body.mb._verts[c-1]
            u=(y1-y)*(z2-z)-(z1-z)*(y2-y)
            v=(z1-z)*(x2-x)-(x1-x)*(z2-z)
            w=(x1-x)*(y2-y)-(y1-y)*(x2-x)
            mag=sqrt(u*u+v*v+w*w)
            if mag>1e-12:
                body.mb._normals[n-1]=(u/mag,v/mag,w/mag)
    _head(body,style,neck_fit)
    for side,d in (("_l",1),("_r",-1)):
        _sleeves(part("upper",side),part("lower",side),style,d,coat,width)
        scratch=life._Part(MeshBuilder(),(0.,0.),0.,90.)
        rig._leg(part("thigh",side,d),part("shin",side,d),scratch,d,pants,width,style)
        cut._shoe(part("shoe",side),d,style)
    assert set(parts)==set(a1_motion.PARTS)
    for mb in parts.values():
        rig._smooth(mb)
        share_smooth_vertices(mb)
    return parts


def _append(out,mb,origin,pitch=0.,yaw=0.,look_down=False):
    """Bake a static pose from the same meshes without changing the walk rig."""
    iv,it,inn=len(out._verts),len(out._uvs),len(out._normals)
    x0,y0,z0=origin
    sa,ca=sin(radians(pitch)),cos(radians(pitch))
    sb,cb=sin(radians(yaw)),cos(radians(yaw))
    head_v,head_n=set(),set()
    for mat,faceset in mb._faces_by_mat.items():
        target=out._faces_by_mat.setdefault(mat,[])
        if look_down and mat.startswith("r14_"):
            for face in faceset:
                for v,_,n in face:
                    head_v.add(v)
                    head_n.add(n)
        target.extend(tuple((v+iv,t+it,n+inn) for v,t,n in f) for f in faceset)
    def rotate(x,y,z):
        u=x*ca-z*sa
        return u*cb-y*sb,u*sb+y*cb,x*sa+z*ca
    def tilt(x,y,z,base):
        s,c=sin(-.33),cos(-.33)
        return x*c-(z-base)*s,y,x*s+(z-base)*c+base
    for idx,pt in enumerate(mb._verts,1):
        x,y,z=rotate(*(tilt(*pt,.535) if idx in head_v else pt))
        out._verts.append((x+x0,y+y0,z+z0))
    out._normals.extend(rotate(*(tilt(*n,0.) if idx in head_n else n))
                        for idx,n in enumerate(mb._normals,1))
    out._uvs.extend(mb._uvs)


def _standing(parts,phone):
    out=MeshBuilder("R14_waiting")
    pitch=12.
    hip=.078+.865*cos(radians(pitch))
    _append(out,parts["torso"],(0,0,hip),look_down=phone)
    for side,d in (("_l",1),("_r",-1)):
        x=.435*sin(radians(pitch))
        knee=.078+.43*cos(radians(pitch))
        _append(out,parts["thigh"+side],(0,d*.097,hip),pitch)
        _append(out,parts["shin"+side],(x,d*.097,knee),-pitch)
        _append(out,parts["shoe"+side],(.005*sin(radians(pitch)),d*.097,.078),yaw=d*4)
        hold=phone and d==1
        strap=not phone and d==-1
        a,b,c=(15,119,-25) if hold else (-8,141,23) if strap else (-5,7,0)
        _append(out,parts["upper"+side],(0,d*.207,hip+.453),a)
        ex,ey,ez=.305*sin(radians(a)),d*.207,hip+.453-.305*cos(radians(a))
        _append(out,parts["lower"+side],(ex,ey,ez),b,c)
        if hold:
            # Phone is supported at the inner edge of the curled left fingers.
            sx=.32*sin(radians(b))
            hand=(ex+sx*cos(radians(c)),ey+sx*sin(radians(c))-.024,ez-.32*cos(radians(b)))
            device=MeshBuilder()
            p=life._Part(device,(0.,0.),0.,90.)
            p.box(0,0,-.038,.011,.071,.145,cut.SOLE)
            p.box(-.0059,0,-.031,.0015,.064,.13,PHONE)
            _append(out,device,hand,17,-14)
    return out


def finish_commuters(scene,folder,neck_fit=False):
    """R14 after finish_scene. Preserve the R08 mesh IDs and all animation bindings."""
    root=Path(folder)
    _materials(scene,root)
    actors,meshes=scene["props"],scene["custom_meshes"]
    actors[:]=[p for p in actors if not p["id"].startswith("R14_Wait_")]
    meshes[:]=[m for m in meshes if not m["id"].startswith("R14_WaitModel_")]
    by_id={m["id"]:m for m in meshes}
    built=[]
    def register(mid,mb):
        rel=f"meshes/{mid}.obj"
        mb.export_obj(root/rel)
        if mid not in by_id:
            by_id[mid]=dict(id=mid,category="prop",source="generated")
            meshes.append(by_id[mid])
        by_id[mid].update(obj_path=rel,materials=mb.materials_used)
        built.append(mid)
    bodies={}
    for i in range(3):
        bodies[i]=_parts(i,neck_fit)
        for name,mb in bodies[i].items():
            register(f"R08_Figure_{i}_{name}",mb)
    if scene.get("r14_static_commuters"):
        heights={}
        for i,(s,r,facing,height,coat,accessory,stride,female) in enumerate(life.PEOPLE):
            if stride:
                continue
            phone=accessory=="phone"
            style=(1 if female else 2) if phone else 0
            mid=f"R14_WaitModel_{style}"
            if mid not in heights:
                pose=_standing(bodies[style],phone)
                register(mid,pose)
                heights[mid]=max(z for x,y,z in pose._verts)
            scale=height/heights[mid]
            actors.append(dict(id=f"R14_Wait_{i:02d}",category="props",kind="mesh",
                               mesh_id=mid,position_en_m=[*life._road(s,r),.166],
                               size_m=[scale]*3,bearing_deg=facing,pitch_deg=0.,roll_deg=0.,
                               material=life.INK,material_overrides={},cast_shadow=True,
                               source="generated",tags=["R14_Wait"]))
    for key in ("r14_meshes","r09_import_normals"):
        keys=scene.setdefault(key,[])
        keys[:]=[k for k in keys if not k.startswith(("R08_Figure_","R14_WaitModel_"))]+built
