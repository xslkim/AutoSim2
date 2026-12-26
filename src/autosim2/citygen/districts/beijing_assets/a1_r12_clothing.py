"""Winter commuter clothes. Local joint frames match a1_r08_walkers exactly."""
from __future__ import annotations

from math import ceil, cos, exp, sin, sqrt, tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r08_walkers as rig
from .a1_r06_life import _Part, INK, SKIN, STEEL

NAVY, CAMEL, SNOW = "r12_parka", "r12_wool", "r12_fleece"
DENIM, JEANS = "r12_denim", "r12_twill"
WEB, TAN, RED, BONE, SOLE = ("r12_webbing", "r12_suede", "r12_knit",
                             "r12_canvas", "r12_outsole")


def _weave(kind):
    """One periodic 24 cm sample per weave. Surface normals in UE tangent space."""
    rng = np.random.default_rng(1208+kind)
    y, x = np.mgrid[:512, :512] * (tau/512)
    slub = np.sin(35*y+2*np.sin(3*x)) * .38 + np.cos(73*x+np.sin(4*y)) * .24
    # Broken twill, brushed wool and shell fabric read differently in raking light.
    if kind == 0:
        yarn = .52*np.sin(96*x)*np.sin(96*y) + .22*(np.cos(20*x)+np.cos(20*y))
    elif kind == 1:
        yarn = .45*np.sin(78*x+2*np.sin(62*y))+.31*np.cos(94*y-27*x)
    else:
        yarn = .62*np.cos(73*(x+y)+.23*np.cos(74*y))+.32*np.sin(134*x)
    fleck = rng.normal(size=x.shape)
    mottling = np.zeros_like(x)
    for i in range(26):
        a,b = rng.integers(1,16,2)
        mottling += np.sin(a*x+(-1)**i*b*y+rng.uniform(0,tau))*.27
    h = (.85,1.24,1.)[kind]*(.19*yarn+.07*slub+.051*fleck)+.16*mottling
    dx = (np.roll(h,1,1)-np.roll(h,-1,1))*.5
    dy = (np.roll(h,1,0)-np.roll(h,-1,0))*.5
    normal = np.stack((dx,dy,np.ones_like(h)),axis=-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    rough = np.clip((201.,224.,216.)[kind]+fleck*6+yarn*10+4*mottling,178,249)
    luma = 1+.027*mottling+.079*yarn+.044*fleck+.041*slub
    return luma, 127.5*(1+normal), rough


def finish_clothing(scene, folder):
    """Register before add_walkers. Shared normal/roughness maps across colourways."""
    folder = Path(folder)
    (folder/"textures").mkdir(exist_ok=True, parents=True)
    mats = scene["materials"]
    textures = {tex["id"]:tex for tex in scene["textures"]}

    def store(key, array, srgb=False):
        path = f"textures/{key}.png"
        Image.fromarray(np.clip(array+.5,0,255).astype(np.uint8)).save(folder/path)
        textures[key] = dict(id=key,path=path,source="generated",srgb=srgb)

    for i, colours in enumerate((
            {NAVY:(58,81,109), WEB:(43,48,55)},
            {CAMEL:(181,148,111), SNOW:(209,211,206), RED:(135,47,56)},
            {DENIM:(42,48,59), JEANS:(58,71,86)})):
        luma, normal, rough = _weave(i)
        norm_id, rough_id = f"r12_fabric_{i}_n", f"r12_fabric_{i}_r"
        store(norm_id,normal)
        store(rough_id,rough)
        for key, rgb in colours.items():
            store(key,luma[...,None]*rgb,True)
            mats[key] = dict(mats[INK],texture_id=key,normal_texture_id=norm_id,
                             roughness_texture_id=rough_id,metallic=0.,specular=.2,
                             roughness=(.79,.88,.85)[i],base_color=[1.]*3,
                             texture_tint_linear=[1.]*3,uv_scale=[1.,1.])
    for key, color in ((TAN,[.145,.078,.040]),(BONE,[.65,.634,.577]),
                       (SOLE,[.023,.024,.026])):
        mats[key] = dict(mats[INK],base_color=color,metallic=0.,roughness=.77,specular=.23)
    scene["textures"][:] = textures.values()


# Each local compression fold has a crest, a shorter trough and a changing
# diagonal bias around the limb. Leave the crown of each joint relatively calm.
_FOLDS = {
    "torso": ((.036,.007,.016),(.106,.009,.018),(.18,.006,.013),
              (.233,.008,.017),(.32,.006,.021),(.405,.004,.017)),
    "upper": ((-.294,.007,.012),(-.243,.008,.013),(-.177,.005,.015),(-.082,.005,.017)),
    "lower": ((-.212,.006,.011),(-.173,.006,.013),(-.075,.005,.012),(-.033,.008,.012)),
    "thigh": ((-.416,.008,.014),(-.369,.009,.014),(-.289,.006,.019),
              (-.155,.007,.021),(-.084,.008,.014)),
    "shin": ((-.388,.008,.012),(-.35,.008,.012),(-.318,.006,.011),
             (-.247,.004,.016),(-.068,.006,.016),(-.023,.008,.013))
}


def _fold(kind,t,z,phase):
    body = kind == "torso"
    drape = .0026*sin(7*t+9*z+phase) + .0015*cos(11*t-15*z)
    for i,(center,size,span) in enumerate(_FOLDS.get(kind,())):
        if abs(z-center) > .11:
            continue
        a = t+phase+i*2.47
        bias = (.043 if body else .02)*sin(a)+.007*cos(2*t-.87*i)
        u = (z-center-bias)/span
        drape += size*(.57+.43*cos(a*2+.48))*(exp(-u*u)-.65*exp(-1.6*(u-1.28)**2))
    if body:
        # Keep centre front flat below the zipper. Shoulder slope flattens out.
        drape *= (1-max(0.,cos(t))**24)*max(0.,min(1.,(.488-z)/.08))
    return drape


def _cloth(p,mat,rows,kind="",side=1,n=24,power=.87):
    """Continuous UVs, with the wrap seam on the back of each piece."""
    def q(a):
        return (-1 if a<0 else 1)*abs(a)**power
    dense = []
    for lo,hi in zip(rows,rows[1:]):
        count = ceil((hi[0]-lo[0])/.0115) if kind else 1
        for j in range(count):
            dense.append(tuple(a+(b-a)*j/count for a,b in zip(lo,hi)))
    dense.append(rows[-1])
    rings = []
    phase = side*.53 + (0 if mat in (NAVY,DENIM) else 1.22)
    for z,x,y,rx,ry in dense:
        ring = []
        for j in range(n):
            t = tau*(j/n-.5)
            wr = _fold(kind,t,z,phase) if kind else 0.
            if kind:
                wr *= min(1.,(z-rows[0][0])/.025,(rows[-1][0]-z)/.025)
            ring.append((x+(rx+wr)*q(cos(t)),y+(ry+wr)*q(sin(t)),z))
        rings.append(ring)
    repeats = max(1,round(tau*max((r[3]+r[4])/2 for r in rows)/.24))
    v0 = 0.
    for lo,hi in zip(rings,rings[1:]):
        v1 = v0+sum(sqrt(sum((a-b)**2 for a,b in zip(l,h))) for l,h in zip(lo,hi))/(n*.24)
        for j in range(n):
            k = (j+1)%n
            a,b = j*repeats/n,(j+1)*repeats/n
            p.mb.add_quad(lo[j],lo[k],hi[k],hi[j],mat,
                          uvs=((a,v0),(b,v0),(b,v1),(a,v1)))
        v0 = v1
    for end in (0,-1):
        z,x,y,_,_ = rows[end]
        for j in range(n):
            p.mb.add_triangle((x,y,z),rings[end][j-1],rings[end][j],mat,
                              flip=end==0,uv_scale_m=.24)
    return rings


def _front(shell,y,z):
    """Interpolate over the deformed chest, including the local cloth ridges."""
    for lo,hi in zip(shell,shell[1:]):
        if lo[0][2]<=z<=hi[0][2]:
            t=(z-lo[0][2])/(hi[0][2]-lo[0][2])
            def front(row):
                xs,ys,_=zip(*row[10:31])
                return float(np.interp(y,ys,xs))
            return front(lo)*(1-t)+front(hi)*t
    return 0.


def _band(p,mat,path,width,thick=.002,shell=None):
    """Sweep flat tape, parallel transporting its wide axis around the shoulder."""
    xyz = np.asarray(path,float)
    if shell is not None:
        samples = []
        for a,b in zip(xyz,xyz[1:]):
            n=ceil(np.linalg.norm(a-b)/.014)
            samples.extend(a+(b-a)*j/n for j in range(n))
        xyz = np.asarray(samples+[xyz[-1]])
    t = np.gradient(xyz,axis=0)
    t /= np.linalg.norm(t,axis=1,keepdims=True)
    u = np.array([0.,1.,0.])
    rings=[]
    for pos,forward in zip(xyz,t):
        u = u-forward*np.dot(forward,u)
        u /= np.linalg.norm(u)
        v = np.cross(forward,u)
        ring=[]
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
            edge=pos+u*(a*width*.5)
            if shell is not None and edge[0]>.042:
                edge[0]=max(edge[0],_front(shell,edge[1],edge[2])+thick+.0025)
            ring.append(tuple((edge+v*(b*thick)).tolist()))
        rings.append(ring)
    p.mb.add_loft(rings,mat,cap_start=True,cap_end=True,uv_scale_m=.24)


def _jacket(p,style,coat,width):
    bottom = (-.047,-.071,-.022)[style]
    rows = [(z,x,0.,r*width,w*width) for z,x,r,w in (
        (bottom,-.002,.149,.193),(bottom+.012,-.002,.152,.197),
        (.062,-.004,.142,.192),(.162,.002,.117,.154),
        (.197,.003,.119,.154),(.293,.011,.127,.174),
        (.364,.010,.133,.184),(.431,.004,.123,.201),
        (.471,-.002,.098,.197),(.497,0,.085,.144),(.514,0,.074,.083))]
    rings = _cloth(p,coat,rows,"torso",n=40,power=.79)
    trim = (WEB,TAN,BONE)[style]
    _cloth(p,trim,[(bottom-.002,-.002,0.,.148*width,.192*width),
                   (bottom+.007,-.002,0.,.154*width,.198*width),
                   (bottom+.012,-.002,0.,.154*width,.198*width)],n=40,power=.79)
    # Continuous facing, raised zipper track, slider and narrow edge stitching.
    line = [(r[20][0]+.002,0.,r[20][2]) for r in rings if r[20][2]<.48]
    _band(p,trim,line,.022 if style!=1 else .011)
    if style!=1:
        _band(p,INK,[(x+.0025,y,z) for x,y,z in line],.004,.0009)
        for x,y,z in line[1:-1]:
            p.box(x+.0034,y,z,.001,.0048,.0022,STEEL)
        x,_,z=line[-3]
        p.box(x+.006,0,z-.005,.011,.012,.016,STEEL)
        p.link(STEEL,(x+.012,0,z),(x+.028,-.006,z-.028),.003,.004)
    for side in (-1,1):
        # Welt pockets follow the same deformed rings as the shell.
        welt=[]
        for ring in rings:
            z=ring[20][2]
            if .015<z<.135:
                a=3.8+(.135-z)*22
                k=int(a)
                x,y,_=[u+(v-u)*(a-k) for u,v in zip(ring[20+side*k],ring[20+side*(k+1)])]
                welt.append((x+.003,y+side*.003,z))
        _band(p,trim,welt,.014,.0025)
    _cloth(p,coat,[(.463,0,0,.109,.119),(.486,.003,0,.112,.115),
                   (.514,.007,0,.096,.102),(.536,.009,0,.086,.091)])
    return rings


def _gear(p,style,width,shell):
    if style==0:
        _cloth(p,WEB,[(.034,-.176,0,.052,.105),(.056,-.185,0,.072,.145),
                      (.294,-.17,0,.079,.15),(.397,-.153,0,.071,.133),
                      (.443,-.143,0,.044,.094)],power=.58)
        _cloth(p,DENIM,[(.063,-.238,0,.031,.111),(.09,-.248,0,.04,.127),
                        (.211,-.241,0,.03,.124),(.225,-.232,0,.019,.104)],power=.53)
        p.box(-.278,0,.194,.007,.184,.008,WEB)
        p.box(-.289,.076,.173,.006,.011,.028,STEEL)
        for d in (-1,1):
            path=[(-.167,.104,.377),(-.093,.118,.466),(-.055,.124,.492),
                  (-.02,.125,.503),(.022,.125,.503),(.062,.122,.489),
                  (.096,.118,.455),(.116,.106,.413),(.127,.096,.353),
                  (.113,.094,.282),(.101,.093,.244),(.09,.104,.198),
                  (.068,.147,.129),(-.032,.177,.126),(-.178,.129,.089)]
            _band(p,WEB,[(x,d*y,z) for x,y,z in path],.045,.005,shell)
            p.box(.123,d*.094,.249,.021,.051,.017,SOLE)
            p.box(.134,d*.094,.255,.003,.037,.005,INK)
        return
    if style==1:
        _cloth(p,RED,[(.452,.018,0,.107,.121),(.478,.014,0,.122,.13),
                      (.49,.014,0,.117,.125),(.508,.019,0,.119,.121),
                      (.525,.018,0,.109,.113),(.537,.01,0,.095,.105),
                      (.556,.015,0,.079,.084)])
        _cloth(p,TAN,[(.136,.003,0,.121,.158),(.167,.003,0,.117,.154)],power=.76)
        p.box(.125,0,.138,.008,.054,.026,STEEL)
        p.box(.129,0,.143,.005,.04,.016,TAN)
        for k in range(4):
            p.oval(TAN,.116+k*.006,.032,.212+k*.052,.007,.01,.01)
    else:
        _cloth(p,SNOW,[(.32,-.111,0,.037,.066),(.351,-.113,0,.062,.113),
                       (.416,-.104,0,.084,.141),(.47,-.085,0,.087,.147),
                       (.499,-.067,0,.073,.136),(.527,-.054,0,.034,.091)])
        for d in (-1,1):
            p.link(BONE,(.104,d*.052,.475),(.153,d*.055,.411),.0038)
            p.link(BONE,(.153,d*.055,.411),(.158,d*.057,.33),.0038)
            p.link(SOLE,(.158,d*.057,.33),(.158,d*.057,.31),.004)
    mat=TAN if style==1 else WEB
    _cloth(p,mat,[(.037,-.137,-.05,.032,.095),(.051,-.149,-.05,.047,.116),
                  (.177,-.142,-.05,.047,.115),(.193,-.133,-.05,.03,.109)],power=.54)
    strap=[(-.154,.031,.17),(-.128,.09,.353),(-.13,.093,.431),(-.083,.11,.49),
           (-.012,.112,.514),(.039,.113,.508),(.096,.105,.474),(.132,.081,.409),
           (.152,.026,.345),(.139,-.035,.278),(.115,-.084,.217),(.079,-.139,.147),
           (.012,-.177,.129),(-.084,-.159,.117),(-.15,-.128,.11)]
    _band(p,mat,[(x*width,y*width,z) for x,y,z in strap],.031,.003,shell)
    p.box(-.196,-.05,.142,.006,.192,.008,SOLE)


class _SleeveOrLeg(_Part):
    """Retain R08 limb origins and hand geometry, recut only the textile layers."""
    def __init__(self,mb,kind,side,style):
        super().__init__(mb,(0.,0.),0.,90.)
        self.kind,self.side,self.style=kind,side,style

    def shell(self,m,rows,n=8,power=.82):
        if m==SKIN:
            return super().shell(m,rows,n,power)
        d=self.side
        if self.kind=="lower" and m==INK:
            _cloth(self,(WEB,TAN,BONE)[self.style],
                   [(-.263,.002,d*.021,.038,.036),(-.259,.002,d*.021,.042,.039),
                    (-.243,.002,d*.022,.045,.043),(-.235,.002,d*.022,.044,.043)],n=20)
            return
        if self.kind=="upper":
            # Bring the sleeve head inward under the yoke, with the crown
            # extending into it even as the arm swings forwards.
            w=(1.,.93,1.055)[self.style]
            rows=rows[:6]+[(z,x,d*y,rx*w,ry*w) for z,x,y,rx,ry in (
                (-.111,.001,.014,.078,.069),(-.054,0,.005,.084,.074),
                (-.01,-.003,-.004,.085,.074),(.016,-.004,-.014,.078,.071),
                (.032,-.009,-.026,.063,.061),(.043,-.009,-.044,.039,.051),
                (.046,-.007,-.062,.018,.021))]
        if self.kind=="shin":
            z,x,y,rx,ry=rows[0]
            _cloth(self,m,[(z-.002,x,y,rx-.001,ry-.001),(z+.001,x,y,rx+.002,ry+.002),
                           (z+.011,x,y,rx+.003,ry+.003)],n=24)
        _cloth(self,m,rows,self.kind,d,n=24,power=.89)


def _shoe(p,d,style):
    upper=(BONE,TAN,WEB)[style]
    sole=SOLE if style==1 else BONE
    lace=(WEB,SOLE,BONE)[style]
    _cloth(p,SOLE,[(-.078,.05,0,.114,.049),(-.074,.054,0,.122,.054),
                   (-.069,.058,0,.126,.056)],power=.66)
    _cloth(p,sole,[(-.071,.058,0,.126,.056),(-.063,.061,d*.002,.129,.057),
                   (-.053,.061,d*.002,.129,.057),(-.049,.058,0,.126,.055)],power=.65)
    _cloth(p,upper,[(-.052,.06,0,.125,.055),(-.033,.059,0,.121,.054),
                    (-.023,.045,0,.113,.051),(-.013,.027,0,.092,.048),
                    (.024,.005,0,.066,.048),(.037,-.002,0,.054,.045)],power=.74)
    _cloth(p,DENIM,[(.024,0,0,.044,.039),(.086,0,0,.041,.038)],n=16)
    # Instep tongue and heel counter occupy the exact same envelope as R08.
    _band(p,upper,[(.039,0,.051),(.059,0,.034),(.077,0,.021),
                   (.096,0,.005),(.119,0,-.012)],.049,.003)
    _band(p,lace,[(-.066,0,-.048),(-.063,0,.003),(-.054,0,.033),
                  (-.048,0,.044)],.014,.0018)
    for s in (-1,1):
        for i in range(4):
            x=.059+i*.014
            z=.036-i*.0115
            a=(x,s*.022,z-.004)
            b=(x+.007,0.,z+.0008)
            c=(x+.014,-s*.022,z-.016)
            p.link(lace,a,b,.0021)
            p.link(lace,b,c,.0021)
            p.oval(sole,*a,.0034,.0034,.0032)
        p.link(upper,(-.023,s*.047,-.031),(.044,s*.054,-.036),.0025)
        p.link(upper,(.044,s*.054,-.036),(.099,s*.041,-.018),.0025)


def build_parts(style:int,detailed=True)->dict[str,MeshBuilder]:
    """Eleven unposed parts, identical pivots, skin and head to the R11 rig."""
    if style not in (0,1,2):
        raise ValueError("Walker style must be 0, 1, or 2")
    coat,pants,width=((NAVY,DENIM,1.),(CAMEL,JEANS,.93),(SNOW,JEANS,1.055))[style]
    meshes={}

    def part(kind,side="",d=1):
        name=kind+side
        meshes[name]=mb=MeshBuilder(f"a1_walker_{style}_{name}")
        if kind in ("shoe","torso"):
            return _Part(mb,(0.,0.),0.,90.)
        return _SleeveOrLeg(mb,kind,d,style)

    body=part("torso")
    shell=_jacket(body,style,coat,width)
    _gear(body,style,width,shell)
    rig._head(body,style,detailed)
    for side,d in (("_l",1),("_r",-1)):
        rig._arm(part("upper",side,d),part("lower",side,d),d,coat,width)
        # R08 emits the trousers and old footwear together, isolate the latter.
        unused=_Part(MeshBuilder(),(0.,0.),0.,90.)
        rig._leg(part("thigh",side,d),part("shin",side,d),unused,d,pants,width,style)
        _shoe(part("shoe",side,d),d,style)
    for mb in meshes.values():
        if detailed and SKIN in mb._faces_by_mat:
            mb._faces_by_mat["r11_skin"]=mb._faces_by_mat.pop(SKIN)
        rig._smooth(mb)
    return meshes
