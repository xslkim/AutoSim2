"""A1 shuttle body. Metres in the original R14_Shuttle local frame.

All panels use the same cross sections. Glazing fills apertures in the
surround, with rolled edges, frit, rubber and distinct inner reveal surfaces.
Keep the four separately animated wheels and their original centres.
"""
from __future__ import annotations

from bisect import bisect_right
from functools import lru_cache
from math import cos, hypot, pi, sin, sqrt, tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r14_bus as bus
from . import a1_r14_commuters as people
from .a1_r13_cycles import _pipe

PAINT="r20_transit_coat"
FRIT="r20_transit_frit"
BLUE="r20_transit_blue"
GLASS="r20_transit_screen"
TINT="r20_transit_side"
RIM="r20_transit_bright"
RUBBER="r20_transit_rubber"
WHITE=bus.WHITE
INK=bus.BLACK
SATIN=bus.TRIM
LED=bus.LED
LENS=bus.LENS
X=3.205
HALF=8.91
BASE=.254
BELT=1.136
TOP=2.777
EXPECTED=((-3.5995,-1.174,.195),(3.625,1.174,3.115))


def _finish():
    """One continuous unwrap from the centre of the tail to the nose.

    The livery, road film, run-off and micro-scratches share the same metric
    coordinates, including across the curved bumper returns. No photo inputs.
    """
    # Keep both axes power-of-two for the streaming mip chain.
    w,h=4096,512
    rng=np.random.default_rng(200414)
    def noise(x,y):
        a=Image.fromarray(rng.standard_normal((y,x),dtype=np.float32))
        return np.asarray(a.resize((w,h),Image.Resampling.BICUBIC))
    def sat(a):
        return np.clip(a,0.,1.)
    u=np.linspace(0,HALF,w,dtype=np.float32)[None,:]
    z=np.linspace(1.20,0.,h,dtype=np.float32)[:,None]
    x=u-HALF*.5
    # The lower rocker rises gently behind each axle. Green and turquoise
    # stripes part at the rear quarter and meet again at the nose.
    arc=.491+.198*np.exp(-((x+3.04)/1.4)**2)+.049*np.cos(x*1.06)
    broad=.161+.087*np.cos(x*1.12+2.14)
    top=arc+broad
    stripe=top+.044+.036*(np.cos(x*1.51)+1.)
    def band(pic,edge,color):
        t=sat(.5+223*(edge-z))[...,None]
        return pic*(1.-t)+np.array(color,np.float32)*t
    c=band(0.,np.full_like(u,2.),(239,240,234))
    c=band(c,stripe,(85,180,116))
    c=band(c,stripe-.041,(230,239,230))
    c=band(c,top,(20,142,169))
    c=band(c,arc,(22,92,151))
    c=band(c,.318+.016*np.sin(x),(23,78,123))
    # Deposits concentrate behind the wheel wells, thinning out above the belt.
    mud=0.
    for a in (-bus.AXLE,bus.AXLE):
        mud+=np.exp(-((x-a+.523)/.605)**2-((z-.301)/.285)**2)
    grain=noise(w,h)
    cloud=noise(45,12)
    trail=noise(470,7)
    dust=sat((.573-z)*.79+.36*mud+.038)
    film=sat(dust*(.51+.19*cloud+.119*trail+.098*grain))
    dots=sat((noise(1360,204)+.46*grain-1.86)*.69)*sat(.16+mud+(1.-z)*.62)
    runs=sat(trail-1.64)*.104*sat(.25+.62*cloud)
    c=c*(1-film[...,None])+np.array((143,126,105))*film[...,None]
    c=c*(1.-.53*dots[...,None]-runs[...,None])
    c+=np.expand_dims(1.45*cloud+1.26*grain+.64*trail,2)
    rough=sat(.226+.487*film+.176*dots+.174*runs+.019*cloud+.015*grain)
    ripple=.036*cloud+.023*trail+.022*noise(163,31)+.06*film+.176*dots
    dy,dx=np.gradient(ripple)
    normal=np.stack((-dx,dy,np.ones_like(dy)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    for a in (c,rough,normal):
        # Keep the sampler from bleeding across the end faces under minification.
        a[:,:3]=a[:,3:4]
        a[:,-3:]=a[:,-4:-3]
    def img(a):
        return Image.fromarray(np.rint(np.clip(a,0,255)).astype(np.uint8))
    return img(c),img(normal*127.5+127.5),img(rough*255.)


def _materials(scene,folder):
    mats=scene["materials"]
    for key,colour,metal,rough in (
        (FRIT,(.082,.119,.143),.269,.152),(BLUE,(.075,.346,.562),.28,.247),
        (RIM,(.722,.753,.754),.825,.181),(RUBBER,(.081,.088,.094),.04,.63)):
        mats[key]=dict(mats[WHITE],base_color=list(colour),metallic=metal,
                       roughness=rough,specular=.52)
    for key,colour,opacity in ((GLASS,(.205,.298,.35),.422),(TINT,(.165,.266,.31),.534)):
        mats[key]=dict(mats[bus.GLASS],base_color=list(colour),opacity=opacity,
                       roughness=.067,specular=.83)
    mats[PAINT]=dict(mats[WHITE],texture_id=PAINT,normal_texture_id=PAINT+"_n",
                     roughness_texture_id=PAINT+"_r",metallic=.237,specular=.57)
    for suf,im in zip(("","_n","_r"),_finish()):
        key=PAINT+suf
        path=f"textures/{key}.png"
        im.save(folder/path,compress_level=2)
        scene["textures"][:]=[t for t in scene["textures"] if t["id"]!=key]
        scene["textures"].append(dict(id=key,path=path,source="generated",srgb=not suf))


# Cross sections at a small number of manufacturing breaks. The front glass
# curves in both directions and slopes inwards as it approaches the header.
ROWS=(
    # height, half width, nose, tail
    (.254,.967,3.485,3.491),(.285,.991,3.532,3.535),
    (.338,1.002,3.55,3.549),(.454,1.01,3.558,3.551),
    (.553,1.014,3.55,3.542),(.616,1.016,3.544,3.538),
    (.798,1.019,3.544,3.529),(.946,1.019,3.54,3.523),
    (1.036,1.017,3.531,3.522),(BELT,1.016,3.531,3.518),
    (1.531,1.015,3.523,3.508),(1.867,1.012,3.502,3.495),
    (2.176,1.006,3.473,3.483),(2.463,.998,3.44,3.47),
    (2.587,.993,3.422,3.464),(TOP,.985,3.394,3.454),
    (2.804,.98,3.387,3.448),(2.853,.961,3.368,3.43),
    (2.893,.916,3.333,3.401),(2.922,.826,3.319,3.355))
Z=tuple(r[0] for r in ROWS)


@lru_cache(maxsize=4096)
def _section(z):
    k=min(len(ROWS)-2,max(0,bisect_right(Z,z)-1))
    a,b=ROWS[k],ROWS[k+1]
    t=(z-a[0])/(b[0]-a[0])
    return tuple(u+(v-u)*t for u,v in zip(a[1:],b[1:]))


def _end(sign,u,z,h=0.):
    w,f,b=_section(z)
    x=(f if sign>0 else b)-(.075*u*u+.038*u**6)*(1. if sign>0 else .711)
    return sign*(x+h),sign*(w-.114)*u,z


def _corner(sign,d,t,z,h=0.):
    """Cubic transition from the wrap-around screen to the side tangent."""
    x,y,_=_end(sign,1.,z)
    a=1.-t
    xx=abs(x)
    dx=xx-X
    x=xx-dx*t*t*(3.-2.*t)-min(dx*.43,.032)*3*a*a*t
    y=abs(y)+.114*t*t*(3.-2.*t)+.068*3*a*a*t
    return sign*(x+h*a),d*(y+h*t),z


def _side(d,x,z,h=0.):
    return x,d*(_section(z)[0]+h),z


def _levels(a,b):
    return [a]+[z for z in Z if a<z<b]+[b]


def _range(a,b,n):
    return [a+(b-a)*j/n for j in range(n+1)]


class _Panel:
    """Surface-local coordinates for a glazed bay, skirt, door or bumper."""
    def __init__(self,p,point,arc,flip=False):
        self.p,self.mb,self.pt,self.arc,self.flip=p,p.mb,point,arc,flip

    def strip(self,a,b,c,d,z,t,mat,h=0.,n=1,uv=None):
        for j in range(n):
            lo,hi=j/n,(j+1)/n
            coords=((a+(b-a)*lo,z),(a+(b-a)*hi,z),(c+(d-c)*hi,t),(c+(d-c)*lo,t))
            chart=None
            if mat==PAINT:
                chart=tuple((.002+.996*self.arc(x)/HALF,z0/1.20) for x,z0 in coords)
            elif uv is not None:
                v0,v1=uv
                chart=((lo,v0),(hi,v0),(hi,v1),(lo,v1))
            self.mb.add_quad(*(self.pt(x,y,h) for x,y in coords),mat,uvs=chart,flip=self.flip)

    def band(self,a,b,z,t,mat,h=0.,n=1):
        levels=_levels(z,t)
        for low,high in zip(levels,levels[1:]):
            self.strip(a,b,a,b,low,high,mat,h,n,((low-z)/(t-z),(high-z)/(t-z)))

    def wire(self,path,mat=RUBBER,r=.004,h=.007,n=6):
        _pipe(self.p,mat,[self.pt(x,y,h) for x,y in path],r,n)

    def trace(self,a,b,z,t,rad,mat=RUBBER,r=.006,h=.006,reveal=False):
        points=[]
        for j,(u,v) in enumerate(((b-rad,t-rad),(a+rad,t-rad),(a+rad,z+rad),(b-rad,z+rad))):
            ang=_range(j*pi/2,(j+1)*pi/2,5 if rad>.04 else 3)
            points.extend((u+cos(f)*rad,v+sin(f)*rad) for f in ang)
        path=[]
        for start,end in zip(points,points[1:]+points[:1]):
            length=hypot(end[0]-start[0],end[1]-start[1])
            n=max(1,int(length/(.079 if abs(start[0]-end[0])>1.53 else .195)))
            path.extend(tuple(u+(v-u)*k/n for u,v in zip(start,end)) for k in range(n))
        self.wire(path+[path[0]],mat,r,h,5 if r>.005 else 4)
        if reveal:
            for s,e in zip(path,path[1:]+path[:1]):
                self.mb.add_quad(self.pt(*s,h),self.pt(*e,h),self.pt(*e,h-.031),
                                 self.pt(*s,h-.031),INK,flip=self.flip)

    def round(self,a,b,z,t,rad,mat,h=0.,n=4,cell=None):
        """Build either a thin applique or a true cut-out in the dark surround."""
        levels=_levels(z+rad,t-rad)
        levels+=([z+rad-rad*cos(j*pi/12.) for j in range(6)]+
                 [t-rad+rad*cos(j*pi/12.) for j in range(6)])
        levels=sorted(set(levels))
        def gap(k):
            v=max(0.,z+rad-k,k-t+rad)
            return rad-sqrt(max(0.,rad*rad-v*v))
        for low,high in zip(levels,levels[1:]):
            l,r=gap(low),gap(high)
            self.strip(a+l,b-l,a+r,b-r,low,high,mat,h,n)
            if cell:
                c,d,_,_=cell
                self.strip(c,a+l,c,a+r,low,high,FRIT,h,3)
                self.strip(b-l,d,b-r,d,low,high,FRIT,h,3)
        if cell:
            c,d,y,w=cell
            self.band(c,d,y,z,FRIT,h,n)
            self.band(c,d,t,w,FRIT,h,n)
            self.trace(a,b,z,t,rad,RUBBER,.009,h+.003,True)


def _underbody(p,r):
    p.box(0.,0.,.195,6.666,1.417,.338,bus.GREY)
    p.box(0.,0.,.492,6.733,1.429,.056,"r12_cabin")
    for a,b in ((-3.365,-2.535),(-1.505,1.505),(2.535,3.365)):
        for d in (-1,1):
            p.box((a+b)*.5,d*.851,.492,b-a,.273,.056,"r12_cabin")
    for x in (-bus.AXLE,bus.AXLE):
        p.box(x,0.,.473,1.039,1.37,.13,bus.GREY)
        p.link(bus.GREY,(x,-.846,r),(x,.846,r),.095,n=12)
        for d in (-1,1):
            p.box(x,d*.848,.855,1.031,.307,.03,INK)


def _skirt(v,d,r):
    arc=r+.063
    holes=((-1.401,-.324),(2.498,X)) if d<0 else ()
    edges=[(-X,BASE)]
    for x in (-bus.AXLE,bus.AXLE):
        arch=[(x-arc-.012,BASE)]
        arch.extend((x-arc*cos(a),r+arc*sin(a)) for a in _range(0.,pi,36))
        arch.append((x+arc+.012,BASE))
        edges.extend(arch)
        # Full rolled wheel lip and a dark return to the floor.
        v.wire(arch,INK,.016,.006,8)
        v.wire([(x-(arc+.023)*cos(a),r+(arc+.023)*sin(a))
                for a in _range(0.,pi,36)],SATIN,.004,.004)
        for (a,z),(b,t) in zip(arch,arch[1:]):
            q=(v.pt(a,z),v.pt(b,t),(b,d*.724,t),(a,d*.724,z))
            v.mb.add_quad(*q,INK,flip=d<0)
            v.mb.add_quad((a,d*.724,z),(b,d*.724,t),(b,d*.724,.217),
                          (a,d*.724,.217),INK,flip=d<0)
    for a,b in holes:
        edges.append((a,BASE))
        if b<X:
            edges.append((b,BASE))
    edges.append((X,BASE))
    edges.sort()
    for (a,z),(b,t) in zip(edges,edges[1:]):
        if any(c<(a+b)/2<e for c,e in holes):
            continue
        # Split the panel along the same height breaks on every station,
        # including at the shoulder of the wheel arch.
        for low,high in zip(Z,Z[1:]):
            if low>=BELT or high<=min(z,t):
                continue
            def left(y):
                if z>y:
                    return a+(b-a)*(z-y)/(z-t)
                return a
            def right(y):
                if t>y:
                    return a+(b-a)*(y-z)/(t-z)
                return b
            if abs(z-t)<1.e-8 or low>=max(z,t):
                v.band(a,b,max(low,z),high,PAINT)
            else:
                # Clip the lower edge against the tyre cut-out.
                levels=sorted({max(low,min(z,t)),high,min(high,max(z,t))})
                for m,n in zip(levels,levels[1:]):
                    v.strip(left(m),right(m),left(n),right(n),m,n,PAINT)
    for a,b in ((-X,-2.501),(-1.529,1.529),(2.502,X)):
        if d<0 and a>2:
            continue
        if d<0 and a<0<b:
            a=-.324
        v.band(a,b,.254,.288,INK,.005)
        v.band(a,b,.288,.302,SATIN,.005)
    for a,b in [(-3.154,-2.536),(-.276,.531),(.548,1.489)]+(
            [(-1.501,-.29),(2.534,3.146)] if d>0 else []):
        v.trace(a,b,.33,.861,.031,RUBBER,.004,.003)
        mid=(a+b)*.5
        v.round(mid-.058,mid+.058,.774,.808,.012,INK,.007)
        v.round(mid-.044,mid+.044,.787,.802,.006,SATIN,.01)
    v.round(-3.113,-2.593,.416,.707,.039,INK,.006)
    for k in range(8):
        v.band(-3.091,-2.613,.435+k*.034,.448+k*.034,SATIN,.011)
    for x in (-3.11,-1.473,1.451,3.113):
        if any(a<x<b for a,b in holes):
            continue
        v.round(x-.058,x+.058,.347,.396,.019,INK,.008)
        v.round(x-.046,x+.046,.354,.389,.012,bus.AMBER,.013)


def _door(v,a,b):
    mid=(a+b)*.5
    p=v.p
    for l,r in ((a,mid),(mid,b)):
        # Narrow, independently rubber-mounted lower panes and a bright step.
        v.round(l+.037,r-.037,.369,.904,.049,TINT,.004,2,(l,r,BASE,.954))
        v.round(l+.037,r-.037,1.018,2.385,.067,TINT,.004,2,(l,r,.954,2.463))
        v.round(l+.027,r-.027,.94,.963,.006,bus.GRAB,.012)
        v.band(l,r,.263,.283,SATIN,.014)
        for z in (.299,2.412):
            v.round(l+.029,r-.029,z,z+.022,.008,SATIN,.009)
        for k in range(4):
            x=l+(k+1)*(r-l)/5.
            v.round(x-.018,x+.018,.976,.994,.008,WHITE,.012)
    v.band(mid-.014,mid+.014,BASE,2.463,RUBBER,.021)
    for x in (a+.017,b-.017):
        v.band(x-.012,x+.012,BASE,2.463,RUBBER,.012)
        for z in (.462,1.851):
            v.round(x-.017,x+.017,z,z+.116,.009,SATIN,.017)
        _pipe(p,bus.GRAB,[(x,-.972,.673),(x,-.879,.713),
                          (x,-.865,1.682),(x,-.947,1.729)],.016,8)
    for x in (a,b):
        v.band(x-.006,x+.006,BASE,2.463,RUBBER,.005)
    p.box(mid,-.937,.289,b-a,.152,.04,INK)
    p.box(mid,-.952,.329,b-a,.137,.011,bus.GRAB)
    p.box(mid,-.823,.366,b-a,.147,.048,INK)
    p.box(mid,-.823,.414,b-a,.147,.012,bus.GRAB)


def _flank(p,d,r):
    v=_Panel(p,lambda x,z,h=0.:_side(d,x,z,h),lambda x:HALF*.5+x,d>0)
    _skirt(v,d,r)
    cuts=(-X,-2.505,-1.401,-.324,.758,1.644,2.498,X)
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        if d<0 and i in (2,6):
            _door(v,a,b)
            continue
        mid=(a+b)*.5
        z=1.18 if i<6 else 1.165
        v.round(a+.034,b-.034,z,2.409,.086,TINT if i<5 else GLASS,0.,2,
                (a,b,BELT,2.463))
        if i in (1,3,4,6):
            v.band(a+.023,b-.023,2.091,2.125,RUBBER,.01)
            v.band(a+.023,b-.023,2.119,2.126,SATIN,.014)
            v.band(mid-.011,mid+.011,2.111,2.427,INK,.012)
            v.round(mid-.091,mid-.02,2.153,2.182,.012,RIM,.017)
    v.band(-X,X,2.463,TOP,FRIT)
    v.band(-X,X,TOP,2.922,WHITE)
    v.band(-X,X,2.72,2.754,BLUE,.005)
    v.band(-X,X,2.758,2.772,RUBBER,.008)
    v.band(-X,X,2.796,2.807,SATIN,.006)
    for x in (-3.054,3.056):
        v.round(x-.078,x+.078,2.604,2.663,.024,INK,.007)
        v.round(x-.06,x+.06,2.611,2.653,.019,bus.AMBER,.013)
    def graphic(x,w,z,t,mat,h):
        # The outward-viewing text must reverse its X order on the left.
        a,b=x+d*w/2,x-d*w/2
        p.mb.add_quad(v.pt(a,z,h),v.pt(b,z,h),v.pt(b,t,h),v.pt(a,t,h),mat,uvs=bus.UV)
    graphic(.541 if d<0 else -.178,1.027,.944,1.105,bus.BADGE,.005)
    v.round(.437,2.406,2.47,2.736,.044,INK,.013)
    graphic(1.423,1.856,2.491,2.716,bus.SIGN,.021)


def _returns(p):
    for sign in (-1,1):
        for d in (-1,1):
            v=_Panel(p,lambda u,z,h=0.:_corner(sign,d,u,z,h),
                     lambda u:HALF*.5+sign*(X+.345*(1.-u)),sign*d<0)
            for z,t,mat in ((BASE,BELT,PAINT),(BELT,TOP,FRIT),(TOP,2.922,WHITE)):
                v.band(0.,1.,z,t,mat,0.,12)
            v.band(0.,1.,2.72,2.754,BLUE,.005,12)
            v.band(.81,.839,.297,2.784,RUBBER,.004)
            v.band(.24,.265,.304,1.125,SATIN,.004)
            if not (sign>0 and d<0):
                v.band(0.,1.,BASE,.288,INK,.005,12)
                v.band(0.,1.,.288,.302,SATIN,.005,12)


def _projector(v,x,z,r,h,source):
    # An annular chrome reflector, recessed smoked lens and bright inner core.
    def ring(k,l):
        return [v.pt(x+r*k*cos(t),z+.849*r*k*sin(t),h+l)
                for t in _range(0.,tau,28)[:-1]]
    for a,b,mat in (((1.,.0),(.969,.012),INK),((.969,.012),(.901,.018),RIM),
                    ((.901,.018),(.81,.013),SATIN),((.81,.013),(.692,.016),LENS),
                    ((.692,.016),(.577,.019),source),((.577,.019),(.35,.021),LENS),
                    ((.35,.021),(.147,.022),source)):
        v.mb.add_loft([ring(*a),ring(*b)],mat,cap_end=b[0]<.16)


def _wing(v,d):
    # The DRL follows the outer shoulder of each recessed lamp housing.
    def pt(u,z,h=0.):
        return v.pt(u*d,z,h)
    a=_Panel(v.p,pt,v.arc,d<0)
    for j in range(26):
        t=j/26
        u=(j+1)/26
        def edge(k):
            x=.425+.531*k
            return x,.594+.073*k*k-.037*sin(pi*k),.721+.165*k+.063*sin(pi*k)
        x,l,h=edge(t)
        y,m,n=edge(u)
        v.mb.add_quad(pt(x,l,.013),pt(y,m,.013),pt(y,n,.013),pt(x,h,.013),
                      FRIT,flip=d<0)
    a.wire([edge(t)[::2] for t in _range(.0,1.,26)],RIM,.009,.02,8)
    a.wire([(x,z+.012) for x,z,_ in (edge(t) for t in _range(.02,.973,24))],
           LED,.008,.024,8)
    a.wire([(.942,.675),(.944,.766),(.94,.84),(.916,.873)],LED,.007,.024,8)
    for x,z,r in ((.544,.665,.079),(.73,.717,.098)):
        _projector(v,x*d,z,r,.021,LED)
    for k in range(5):
        x=.824+.018*k
        a.band(x,x+.013,.78+.006*k,.812+.006*k,bus.AMBER,.027)
    a.round(.563,.904,.327,.509,.071,INK,.017,12)
    a.trace(.563,.904,.327,.509,.071,SATIN,.006,.021)
    _projector(v,.759*d,.417,.068,.021,LENS)
    for k in range(3):
        a.band(.589,.671,.373+k*.034,.387+k*.034,SATIN,.025)


def _front(v):
    # Painted centre bar tapers into the lamp brows. No marque is asserted.
    for d in (-1,1):
        _wing(v,d)
        for z,mat,r in ((.703,BLUE,.024),(.731,RIM,.0065)):
            v.wire([(d*x,z+.073*x*x) for x in _range(.043,.468,13)],mat,r,.009)
        v.wire([(d*u,.929+.059*u*u) for u in _range(0.,1.,16)],RUBBER,.0035,.004)
        v.wire([(d*u,.532-.023*u) for u in _range(.373,1.,15)],INK,.003,.003)
    v.round(-.577,.577,.301,.509,.091,INK,.009,28)
    for k in range(5):
        v.band(-.499,.499,.326+k*.035,.338+k*.035,SATIN,.017,14)
    v.trace(-.577,.577,.301,.509,.091,FRIT,.013,.016)
    # Small enamel insert with two polished fins in the colours of the livery.
    v.round(-.098,.098,.653,.784,.06,FRIT,.038,8)
    v.trace(-.098,.098,.653,.784,.06,RIM,.007,.042)
    v.wire([(-.059,.716),(-.011,.688),(.058,.747)],RIM,.009,.049,8)
    v.wire([(-.059,.748),(-.011,.721),(.011,.741)],bus.MINT,.006,.049,8)
    v.round(-.585,.585,.999,1.102,.047,FRIT,.006,24)
    for i in range(29):
        x=(i-14)*.037
        v.band(x,x+.011,1.017,1.077,SATIN,.013)
    # Independent rubber blades on swept pantograph arms. The articulated
    # links follow the screen curvature, including the depressed wiper park.
    for x in (-.702,.067):
        for k in (-.017,.017):
            v.wire([(x+k+.255*t,1.098+.272*t) for t in _range(0.,1.,7)],INK,.009,.031,8)
        v.wire([(x-.082+.71*t,1.315+.118*t) for t in _range(0.,1.,15)],
               RUBBER,.011,.026,8)
        v.wire([(x+.05,1.341),(x+.124,1.391),(x+.302,1.405),(x+.483,1.409),
                (x+.532,1.417)],INK,.008,.037)
        v.p.link(INK,v.pt(x,1.106,.001),v.pt(x,1.106,.047),.027,n=14)
        v.p.link(SATIN,v.pt(x,1.106,.048),v.pt(x,1.106,.053),.012,n=10)


def _tail(v):
    v.round(-.655,.655,.653,1.047,.06,FRIT,.011,28)
    for i in range(9):
        z=.687+i*.038
        v.band(-.602,.602,z,z+.017,SATIN,.021,21)
    v.trace(-.682,.682,.548,1.075,.074,RUBBER,.005,.004)
    for d in (-1,1):
        x=.791*d
        v.round(x-.103,x+.103,.466,1.101,.089,FRIT,.009)
        for j,mat in enumerate((bus.TAIL,LED,bus.AMBER,bus.TAIL)):
            z=.566+j*.144
            _projector(v,x,z,.078,.018,mat)
        v.round(x-.111,x+.111,.336,.392,.024,bus.TAIL,.016)
    v.round(-.369,.369,2.379,2.426,.017,bus.TAIL,.009,16)


def _ends(p,plate):
    for sign in (1,-1):
        def face(u,z,h=0.):
            return _end(sign,u,z,h)
        v=_Panel(p,face,lambda u:HALF*.5+sign*(HALF*.5-.905*abs(u)))
        v.band(-1.,1.,BASE,BELT,PAINT,0.,38)
        v.band(-1.,1.,2.463,TOP,FRIT,0.,38)
        v.band(-1.,1.,TOP,2.922,WHITE,0.,38)
        v.round(-.969,.969,1.177 if sign>0 else 1.321,2.438,.135,
                GLASS if sign>0 else TINT,0.,38,(-1.,1.,BELT,2.463))
        v.round(-.936,.936,2.466,2.752,.082,INK,.004,32)
        v.band(-.881,.881,2.496,2.708,bus.SIGN,.01,36)
        for d in (-1,1):
            x=.951*d
            v.round(x-.041,x+.041,2.661,2.713,.021,bus.AMBER if sign>0 else bus.TAIL,.013)
        v.band(-1.,1.,BASE,.288,INK,.005,24)
        v.band(-1.,1.,.288,.302,SATIN,.005,24)
        if sign>0:
            _front(v)
        else:
            _tail(v)
        # Keep the R14 fictitious sample plate, aspect ratio and station LEDs.
        fx=3.615 if sign>0 else 3.5995
        p.box(sign*(fx-.036),0.,.344,.069,.475,.171,INK)
        p.mb.add_quad((sign*fx,-sign*.22,.359),(sign*fx,sign*.22,.359),
                      (sign*fx,sign*.22,.501),(sign*fx,-sign*.22,.501),plate,uvs=bus.UV)


def _mirrors(p):
    for d in (-1,1):
        y=d*1.1
        p.oval(RUBBER,3.138,.999*d,2.355,.098,.041,.078,18)
        _pipe(p,FRIT,[(3.138,1.003*d,2.352),(3.211,1.079*d,2.383),
                       (3.296,y,2.404),(3.478,y,2.404),(3.53,y,2.389),
                       (3.562,y,2.351),(3.567,y,2.251)],.024,12)
        p.link(SATIN,(3.564,y,2.297),(3.567,y,2.264),.029,n=12)
        p.link(INK,(3.567,y,2.265),(3.567,y,2.211),.034,n=12)
        p.shell(FRIT,[(1.834,3.563,y,.031,.043),(1.855,3.563,y,.054,.065),
                      (1.901,3.562,y,.059,.074),(2.153,3.562,y,.059,.074),
                      (2.201,3.566,y,.051,.069),(2.224,3.569,y,.029,.047)],24,.63)
        p.shell(WHITE,[(1.979,3.595,y,.021,.062),(2.008,3.595,y,.03,.073),
                       (2.146,3.595,y,.03,.073),(2.193,3.591,y,.026,.066),
                       (2.213,3.587,y,.012,.042)],24,.74)
        p.oval(bus.AMBER,3.62,y,1.939,.004,.061,.016,16)
        def face(u,z,h=0.):
            return 3.5-h,y-u,z
        mirror=_Panel(p,face,lambda u:0.)
        for lo,hi in ((1.862,1.962),(1.979,2.191)):
            mirror.round(-.066,.066,lo,hi,.02,INK)
            mirror.round(-.059,.059,lo+.005,hi-.005,.018,LENS,.004)
        p.link(RUBBER,(3.506,y,1.91),(3.558,y,1.91),.037,n=12)
        p.link(RUBBER,(3.505,y,2.051),(3.559,y,2.051),.047,n=12)


def _roof(p):
    # Close the tapered top using exactly the same perimeter as the wall panels.
    points=[]
    for sign in (1,-1):
        points.extend(_end(sign,u,2.922) for u in _range(-1.,1.,38))
        points.extend(_corner(sign,sign,u,2.922) for u in _range(0.,1.,12)[1:])
        points.extend(_corner(-sign,sign,u,2.922) for u in _range(1.,0.,12)[:-1])
    for i,pt in enumerate(points):
        p.mb.add_triangle((0.,0.,2.922),points[i-1],pt,WHITE)
    for d in (-1,1):
        p.box(0.,.824*d,2.905,6.203,.017,.021,SATIN)
        p.box(-.09,.73*d,2.922,6.15,.028,.008,WHITE)
        for j in range(8):
            p.box(-1.739+.288*j,.702*d,2.986,.208,.108,.034,INK)
    p.shell(WHITE,[(2.922,-.671,0.,1.689,.772),(2.952,-.671,0.,1.674,.773),
                  (3.009,-.694,0.,1.626,.747),(3.056,-.722,0.,1.572,.722),
                  (3.08,-.752,0.,1.489,.68)],48,.302)
    for x in (-1.512,-.626):
        p.mb.add_cylinder(x,0.,3.08,.373,.373,.007,FRIT,segments=48)
        p.mb.add_cylinder(x,0.,3.087,.071,.06,.023,SATIN,segments=28)
        for i in range(7):
            a=tau*i/7
            def fan(k,t):
                return x+k*cos(a+t),k*sin(a+t),3.093
            p.mb.add_quad(fan(.062,0.),fan(.337,.086),fan(.353,.409),fan(.11,.75),SATIN)
        for j in range(7):
            r=.103+.043*j
            _pipe(p,SATIN,[(x+r*cos(t),r*sin(t),3.101) for t in _range(0.,tau,44)],.004,5)
        for k in range(4):
            a=k*pi/2
            p.link(INK,(x,0.,3.109),(x+.36*cos(a),.36*sin(a),3.109),.006,n=8)
    for j in range(13):
        p.box(-.082+.052*j,0.,3.08,.036,1.047,.011,FRIT)
    p.shell(WHITE,[(2.921,1.851,0.,.491,.463),(2.945,1.851,0.,.465,.441),
                  (2.96,1.851,0.,.421,.401)],24,.4)
    p.shell(LENS,[(2.956,1.851,0.,.397,.365),(2.977,1.851,0.,.368,.334)],24,.39)
    for y in (-.512,.512):
        p.oval(SATIN,2.711,y,2.922,.132,.07,.045,20)


def _interior(p):
    # Keep passengers and rails, recess the original square dashboard behind
    # the new screen and add a roll at its leading edge.
    cabin=MeshBuilder()
    bus._salon(bus._Part(cabin,(0.,0.),0.,90.))
    points=[(x-.45*max(0.,x-3.13),y,z) for x,y,z in cabin._verts]
    for key,faces in cabin._faces_by_mat.items():
        for face in faces:
            xyz=[points[v-1] for v,_,_ in face]
            # Replace only the old driver's head, from the neck into the hair.
            if all(2.485<x<2.795 and .381<y<.629 and 1.522<z<1.895 for x,y,z in xyz):
                continue
            p.mb.add_triangle(*xyz,key,
                              uvs=tuple(cabin._uvs[t-1] for _,t,_ in face))
    head=MeshBuilder()
    people._head(bus._Part(head,(0.,0.),0.,90.),0,neck_fit=True)
    for key,faces in head._faces_by_mat.items():
        if key.startswith(("r14_lock","r14_root")):
            continue
        for face in faces:
            xyz=[head._verts[v-1] for v,_,_ in face]
            p.mb.add_triangle(*[(x+2.642,y+.505,z+1.046) for x,y,z in xyz],key,
                              uvs=tuple(head._uvs[t-1] for _,t,_ in face))
    p.shell("r12_cabin",[(1.482,2.631,.505,.119,.111),
                         (1.557,2.633,.505,.089,.092)],18)
    p.shell(INK,[(1.244,3.25,.164,.127,.674),(1.269,3.249,.171,.157,.684),
                 (1.309,3.242,.168,.138,.622)],24,.483)
    p.box(.0,.0,2.536,6.512,1.911,.041,"r12_cabin")
    for d in (-1,1):
        p.box(0.,d*.633,2.511,6.261,.154,.027,SATIN)
        for k in range(5):
            p.box(-2.469+k*1.24,d*.633,2.503,1.163,.065,.011,"r13_pearl")
        p.box(0.,d*.979,1.115,6.412,.026,.04,INK)
        p.box(0.,d*.925,2.435,6.403,.067,.058,INK)
    # Interior rear-view mirror and the cashless reader on its own post.
    p.link(INK,(3.09,.137,2.524),(3.102,.112,2.248),.014)
    p.oval(INK,3.102,.112,2.231,.026,.144,.058,14)
    p.link(bus.GRAB,(2.667,-.299,.548),(2.667,-.299,1.295),.018,n=10)
    p.oval(FRIT,2.667,-.302,1.328,.106,.063,.117,16)
    p.oval(LENS,2.667,-.353,1.336,.082,.019,.073,16)


def _build(radius,plate):
    mesh=MeshBuilder(bus.BODY)
    p=bus._Part(mesh,(0.,0.),0.,90.)
    _underbody(p,radius)
    _interior(p)
    for d in (-1,1):
        _flank(p,d,radius)
    _returns(p)
    _ends(p,plate)
    _mirrors(p)
    _roof(p)
    bus._smooth(mesh)
    bus.share_smooth_vertices(mesh)
    return mesh


def finish_shuttle(scene,folder):
    """Rebind the existing R14 body in place. No new actor or wheel edits."""
    model=next(m for m in scene["custom_meshes"] if m["id"]==bus.BODY)
    rel="meshes/R20_Shuttle.obj"
    if model["obj_path"]==rel:
        return
    info=scene["r14_bus"]
    if (info["id"]!=bus.CAR or info["wheelbase_m"]!=bus.AXLE*2.
            or info["track_width_m"]!=bus.TRACK*2.):
        raise ValueError("R20 requires the original R14 shuttle rig")
    plate=next(k for k in model["materials"] if k.startswith("r12_sample_"))
    mesh=_build(info["radius_m"],plate)
    xyz=np.asarray(mesh._verts)
    if not np.allclose([xyz.min(0),xyz.max(0)],EXPECTED,atol=1.e-5,rtol=0.):
        raise ValueError("Shuttle must retain the R14 exterior bounds")
    folder=Path(folder)
    _materials(scene,folder)
    missing=set(mesh.materials_used)-scene["materials"].keys()
    if missing:
        raise ValueError(f"Missing R20 shuttle materials {missing}")
    mesh.export_obj(folder/rel)
    model.update(obj_path=rel,materials=mesh.materials_used)
    for key in ("r20_meshes","r09_import_normals"):
        ids=scene.setdefault(key,[])
        if bus.BODY not in ids:
            ids.append(bus.BODY)
