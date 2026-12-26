"""Six passenger-car silhouettes on the R08 chassis in local metres.

The existing paint assignments, paired demonstration plates, actor transforms,
contact radii and axle tracks stay with the original vehicles. The two vans
and the shuttle are separate assets, outside this passenger-car pass.
"""
from __future__ import annotations

from math import cos, exp, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r08_cars as wheels
from . import a1_r14_bodywork as old
from .a1_r12_trim import PLATE, _driver
from .a1_r13_cycles import _pipe
from . import a1_r14_commuters as human
from .a1_r14_bodywork import (
    AXLE, BLACK, GLASS, GREY, LED, LENS, PAINT, PIANO, SATIN, SEAT, SIDE,
    STEEL, TAIL, TINT, MeshBuilder, _Part, _plates, _smooth, share_smooth_vertices,
)


_LACQUER="r22_clearcoat"
_DARK="r22_satin_black"
_SMOKE="r22_canopy"
_SPOKE="r22_machined"
_VENT="r22_grille"


def _finish_maps():
    """Dirty rocker panels, swept wheel spray and a much cleaner upper body."""
    rng=np.random.default_rng(220419)
    w,h=1024,512
    def noise(nx,ny):
        data=Image.fromarray(rng.standard_normal((ny,nx),dtype=np.float32))
        return np.asarray(data.resize((w,h),Image.Resampling.BICUBIC))
    def clamp(t):
        return np.clip(t,0.,1.)
    x=np.linspace(-3.,3.,w,dtype=np.float32)[None,:]
    z=np.linspace(2.,0.,h,dtype=np.float32)[:,None]
    clouds=noise(31,13)
    grain=noise(w,h)
    wipe=noise(320,7)
    wash=noise(118,29)
    wheel=0.
    for u in (-AXLE,AXLE):
        distance=np.hypot(x-u,.352-z)
        wheel+=np.exp(-((distance-.439)/.103)**2)*clamp(.53+u-x)
        wheel+=.68*np.exp(-((x-u+.612)/.237)**2-((z-.31)/.232)**2)
    area=clamp(.027+(.617-z)*.66+.362*wheel+.046*clouds)
    spots=clamp((grain+wash*.51-1.471)*1.42)*clamp(.14+wheel+.549-z)
    film=clamp(area*(.67+.21*clouds+.115*wipe+.14*grain)+spots*.21)
    # A shared neutral base can be tinted per actor in linear light.
    clear=248.+1.24*clouds+1.13*grain-87.*film
    rgb=np.stack((clear+9.*film,clear,clear-9.*film),axis=-1)
    rough=clamp(.178+.405*film+.012*clouds+.014*grain+.012*wipe+.244*spots)
    relief=.046*film+.004*grain+.016*clouds+.002*wipe+.135*spots
    gy,gx=np.gradient(relief)
    normal=np.stack((-gx,gy,np.ones_like(gy)),axis=-1)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    def image(a):
        return Image.fromarray(np.rint(np.clip(a,0.,255.)).astype(np.uint8))
    return image(rgb),image(127.5+127.5*normal),image(255.*rough)


def _materials(scene,folder):
    mats=scene["materials"]
    for suffix,im in zip(("","_n","_r"),_finish_maps()):
        key=_LACQUER+suffix
        rel=f"textures/{key}.png"
        im.save(folder/rel,compress_level=2)
        scene["textures"].append(dict(id=key,path=rel,source="generated",srgb=not suffix))
    for key,rgb,metal,rough in (
        (_DARK,(.13,.139,.147),.393,.319),(_SPOKE,(.689,.724,.729),.767,.224),
        (_VENT,(.079,.096,.107),.184,.421)):
        mats[key]=dict(mats[SATIN],base_color=list(rgb),metallic=metal,roughness=rough)
    mats[_SMOKE]=dict(mats[TINT],base_color=[.111,.166,.2],opacity=.797)
    def linear(v):
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    for key,material in list(mats.items()):
        if not key.startswith("r12_auto_"):
            continue
        rgb=material["base_color"]
        tint=[linear(c)*1.057 for c in rgb]
        mats["r22_"+key]=dict(material,texture_id=_LACQUER,normal_texture_id=_LACQUER+"_n",
                              roughness_texture_id=_LACQUER+"_r",texture_tint_linear=tint,
                              metallic=.413 if max(rgb)<.717 else .316,specular=.621)


def _paint_uv(mb):
    """Metric flank coordinates plus the hood and rear deck in the upper atlas."""
    def coord(x,y,z):
        end=max(0.,min(1.,(abs(x)-1.95)/.31))
        x+=(1. if x>0 else -1.)*end*.47*max(0.,.968-abs(y))
        z+=max(0.,.81-abs(y))*.22*min(1.,max(0.,(z-.61)*4.))
        return .5+x/6.,min(.997,z*.5)
    for face in mb._faces_by_mat[PAINT]:
        for v,t,_ in face:
            mb._uvs[t-1]=coord(*mb._verts[v-1])


# Distance along the car and elevation above the shoulder. A notchback,
# panoramic fastback and long estate share the sedan axles. The taller chassis
# carries a utility, a two-tone crossover and a sloping sports hatch.
_ROOFS=(
    ((-1.542,0.),(-1.445,.075),(-1.316,.209),(-1.211,.318),(-1.09,.405),
     (-.954,.476),(-.839,.514),(-.733,.526),(-.532,.54),(-.264,.546),
     (-.185,.544),(.063,.531),(.317,.496),(.489,.431),(.635,.35),
     (.802,.238),(.988,.092),(1.123,0.)),
    ((-2.047,0.),(-1.914,.05),(-1.748,.104),(-1.581,.169),(-1.346,.267),
     (-1.164,.343),(-.946,.418),(-.808,.453),(-.672,.478),(-.511,.495),
     (-.264,.506),(-.185,.501),(.017,.48),(.224,.447),(.396,.401),
     (.583,.335),(.762,.246),(.97,.125),(1.201,0.)),
    ((-2.193,0.),(-2.166,.108),(-2.093,.238),(-2.018,.365),(-1.918,.473),
     (-1.829,.521),(-1.751,.539),(-1.513,.554),(-1.368,.558),(-1.307,.563),
     (-.948,.574),(-.649,.576),(-.264,.572),(-.185,.568),(.061,.551),
     (.291,.519),(.426,.471),(.564,.399),(.703,.302),(.902,.156),(1.116,0.)),
    ((-2.228,0.),(-2.213,.12),(-2.178,.288),(-2.141,.436),(-2.074,.558),
     (-1.966,.624),(-1.811,.646),(-1.591,.651),(-1.368,.653),(-1.307,.655),
     (-.958,.662),(-.626,.666),(-.264,.661),(-.185,.659),(.034,.65),
     (.298,.623),(.454,.562),(.592,.449),(.723,.308),(.909,.109),(1.039,0.)),
    ((-2.083,0.),(-2.007,.124),(-1.913,.266),(-1.804,.388),(-1.694,.47),
     (-1.574,.519),(-1.381,.563),(-1.309,.574),(-1.248,.581),(-.914,.613),
     (-.691,.621),(-.264,.623),(-.185,.62),(.055,.595),(.29,.561),
     (.479,.497),(.64,.414),(.821,.273),(1.027,.117),(1.181,0.)),
    ((-2.094,0.),(-1.942,.086),(-1.712,.2),(-1.482,.316),(-1.302,.416),
     (-1.125,.479),(-.976,.521),(-.836,.555),(-.667,.583),(-.458,.606),
     (-.264,.611),(-.185,.609),(.028,.591),(.212,.554),(.398,.502),
     (.575,.421),(.786,.288),(.994,.137),(1.193,0.)),
)
_GLAZING=(
    # rear screen header, tail quarter start, front screen header, divider
    (-.954,-1.211,.489,None),(-.946,-1.346,.396,None),
    (-1.829,-1.918,.426,-1.368),(-1.966,-2.074,.454,-1.368),
    (-1.574,-1.694,.479,-1.309),(-1.125,-1.482,.398,None))


class _Car(old._Surface):
    def __init__(self,mb,family):
        super().__init__(mb,family>=3,family%3)
        self.family=family
        self.rise=_ROOFS[family]
        self.front=self.rise[-1][0]
        self.rear=self.rise[0][0]
        self.h=(.92,.891,.929,1.047,.997,1.018)[family]

    def deck(self,x):
        base=super().deck(x)
        # The deck lid projects separately from the C pillar on the three-box
        # model. The utility gets a much flatter, squared-off bonnet.
        return base+(.046,.017,.019,.063,.024,.049)[self.family]*max(0.,x-1.2)**2 \
                   +(.042,.013,.037,.063,.041,.012)[self.family]*max(0.,-x-1.51)**2

    def skin(self,x,z):
        w=super().skin(x,z)
        k=(self.deck(x)-z)/(self.deck(x)-self.bottom(x))
        inside=exp(-(x/.85)**4)
        relief=(.008,.022,.013,.019,.024,.028)[self.family]
        swage=.58+.129*x if self.family in (1,4,5) else .37-.031*x
        return w-relief*inside*exp(-((k-swage)/.137)**2)

    def roof_point(self,x,a):
        rise=old._lerp(x,self.rise)
        narrow=(.267,.325,.232,.159,.22,.3)[self.family]
        w=self.width(x)-.106-narrow*rise
        crown=.048+(.029 if self.family!=3 else .012)*min(1.,rise*3)
        return x,w*a,self.deck(x)+rise+crown*(1-a*a)

    def roof(self):
        family=self.family
        mb,b=self.mb,self.b
        header,quarter,screen,divider=_GLAZING[family]
        dark=family in (1,4,5)
        rail=family in (2,3)
        cap=PIANO if dark else PAINT
        rows=[]
        # Subdivide the longitudinal runs to give the pillars and weatherstrips
        # exactly the same supporting geometry as each pane.
        for (x,_),(u,_) in zip(self.rise,self.rise[1:]):
            rows.append(x)
            if u-x>.193:
                rows.append((x+u)*.5)
        rows.append(self.front)
        roof=[[self.roof_point(x,j/12.) for j in range(12,-13,-1)] for x in rows]
        def section(x,sign):
            _,ys,zt=self.roof_point(x,1.)
            y0=self.width(x)-.106
            shoulder=self.deck(x)
            h=zt-shoulder
            sweep=(.054,.113,.031,.023,.117,.159)[family]
            lift=min(.013+sweep*max(0.,-x-.47)**1.6,.874*h)
            edge=max(lift,h-.043)
            def level(k,t):
                r=k/max(h,.001)
                dx=(.041 if x==quarter else -.034 if x in (-.264,-.185) else 0.)*t
                return x+dx,sign*(y0+(ys-y0)*r+.014*sin(pi*r)),shoulder+k
            return [level(0.,0.),level(lift,0.),level(lift+.49*(edge-lift),.49),
                    level(edge,1.),level(h,0.)]
        for i,(x,u) in enumerate(zip(rows,rows[1:])):
            hatch=x<header
            front=x>=screen
            left,right=roof[i:i+2]
            mat=GLASS if front else TINT if hatch else cap
            mb.add_loft([left,right],mat,closed_v=False)
            if not (hatch or front):
                mb.add_loft([[(a,c,z-.019) for a,c,z in pts] for pts in (left,right)],
                            SEAT,closed_v=False,flip=True)
            for d in (-1,1):
                l,r=section(x,d),section(u,d)
                post= x==-.264 or x==divider
                side=PIANO if post else (_SMOKE if dark else TINT) if x<-.264 else SIDE
                if x<quarter:
                    side=cap if dark and family!=5 else PAINT
                for j,m in enumerate((PAINT,side,side,cap if x<quarter else PIANO)):
                    mb.add_quad(l[j],r[j],r[j+1],l[j+1],m,flip=d>0)
                if x>=quarter:
                    b.link(PIANO if dark else SATIN,l[1],r[1],.01,n=6)
                    if x<screen:
                        b.link(_DARK if dark else SATIN,l[3],r[3],.006,n=5)
                if x==quarter:
                    _pipe(b,PIANO,l[1:4],.016)
                b.link(PAINT,l[0],r[0],.011,n=6)
                b.link(PAINT if front else cap,l[-1],r[-1],.026 if front else .019,n=8)
        for x in (self.rear,header,screen,self.front):
            _pipe(b,PIANO,roof[rows.index(x)],.013,7)
        if rail:
            for d in (-1,1):
                line=[self.roof_point(x,.793*d) for x in rows if header<=x<=.298]
                railpts=[(x,y,z+.056) for x,y,z in line]
                _pipe(b,SATIN if family==2 else _DARK,railpts,.021,8)
                for j in (0,len(line)//2,-1):
                    b.link(PIANO,line[j],railpts[j],.035,.027,8)
            if family==3:
                for x in (-1.461,-.116):
                    points=[self.roof_point(x,j*.066) for j in range(-12,13)]
                    _pipe(b,_DARK,[(a,c,t+.077) for a,c,t in points],.021,8)
        if family in (2,3,4):
            edge=roof[rows.index(header)]
            mb.add_loft([[(a+dx,.984*c,z+dz) for a,c,z in edge]
                         for dx,dz in ((-.17,.009),(-.158,.033),(-.031,.027),(.025,-.003))],
                         cap,closed_v=False)
            b.link(TAIL,(header-.164,-.232,edge[12][2]+.012),
                   (header-.164,.232,edge[12][2]+.012),.011)
        else:
            x=-2.262
            line=[self.cap(x,j*.077) for j in range(-12,13)]
            _pipe(b,PIANO if family==5 else PAINT,[(a,c,z+.012) for a,c,z in line],.021,8)
            for d in (-1,1):
                _pipe(b,GREY,[self.cap(x,d*.89) for x in (self.rear,-2.14,-2.28)],.004)
        x,y,z=self.roof_point((header-.15)*.65,0.)
        b.shell(cap,[(z-.007,x,0.,.091,.034),(z+.019,x,0.,.071,.027),
                     (z+.067,x-.036,0.,.017,.012)],12)
        for d in (-1,1):
            points=[]
            for j in range(7):
                x=self.front-.042-.015*j
                y=d*.321-.319+.103*j
                _,w,_=self.roof_point(x,1.)
                a,c,z=self.roof_point(x,y/w)
                points.append((a,c,z+.012))
            _pipe(b,BLACK,points,.008,6)
            b.link(GREY,(self.front-.021,.341*d,self.h+.071),points[3],.008)

    def doors(self,d):
        super().doors(d)
        if self.family not in (3,4,5):
            return
        # Deep cladding on the upright version. On the two crossovers the
        # sill follows a thin upward kick before the rear wheel opening.
        rows=[]
        for j in range(21):
            x=-.91+.091*j
            z=(.367 if self.family==3 else .27+.066*max(0.,-x)**2)
            rows.append([(x,d*(self.skin(x,k)+h),k) for k,h in
                        ((.193,.011),(.236,.027),(z-.013,.014),(z,.002))])
        self.mb.add_loft(rows,_DARK,closed_v=False,flip=d<0)
        _pipe(self.b,SATIN,[ring[-2] for ring in rows],.007,6)

    def wells(self,d):
        super().wells(d)
        for centre in (-AXLE,AXLE):
            r=self.r
            arc=self.arch-.019
            section=[(centre-arc*cos(t),r+arc*sin(t)) for t in (j*pi/27 for j in range(28))]
            section=[(centre-arc,.191),*section,(centre+arc,.191)]
            for (x,z),(a,b) in zip(section,section[1:]):
                self.mb.add_quad((x,.659*d,z),(a,.659*d,b),(a,.659*d,.175),
                                 (x,.659*d,.175),BLACK,flip=d<0)
                self.mb.add_quad((x,d*(self.skin(x,z)-.011),z),
                                 (a,d*(self.skin(a,b)-.011),b),(a,.659*d,b),
                                 (x,.659*d,z),BLACK,flip=d<0)
            if self.family in (2,3):
                self.b.box(centre-self.arch-.024,d*.789,.138,.013,.232,.201,BLACK)

    def cabin(self,style):
        super().cabin(None)
        if style is None:
            return
        # Use the existing CC0 face at the old wheel and sight line. Retain
        # the original seated jacket, belt, arms and their two hand locations.
        eye=self.h-(.002 if self.suv else .042)
        z=eye+(.036 if eye>1. else 0.)-.012*style
        driver=MeshBuilder()
        _driver(_Part(driver,(0.,0.),0.,90.),eye,style,aligned=True)
        for key,faces in driver._faces_by_mat.items():
            for face in faces:
                points=[driver._verts[i-1] for i,_,_ in face]
                if key not in ("r12_jacket","r12_cabin") and all(
                    .154<x<.47 and .253<y<.503 and k>=z+.154 for x,y,k in points):
                    continue
                self.mb.add_triangle(*points,key)
        head=MeshBuilder()
        human._head(_Part(head,(0.,0.),0.,90.),style,neck_fit=True)
        seat=_Part(self.mb,(.285,.378),z-.327,(90.,85.,95.)[style])
        for key,faces in head._faces_by_mat.items():
            if key.startswith(("r14_lock_","r14_root_")):
                continue
            for face in faces:
                self.mb.add_triangle(*(seat.p(*head._verts[v-1]) for v,_,_ in face),key,
                                     uvs=tuple(head._uvs[t-1] for _,t,_ in face))

    def _lamp(self,d,front):
        b,f=self.b,self.family
        sign=1 if front else -1
        z=self.h-(.274 if front else .182)
        h=(.059,.027,.052,.077,.035,.042)[f]
        colour=LED if front else TAIL
        start=(.343,.182,.383,.458,.303,.236)[f]
        rings=[]
        for x,y,dz in ((2.366,start,0.),(2.364,.581,.009),(2.321,.728,.036),
                       (2.269,.809,.061),(2.157,.877,.087),(2.031,.913,.116)):
            edge=max(.0,(y-.626)*3.1)
            k=h*(1.-.641*edge)
            depth=.034*(1.-.713*edge)
            x+=.001 if not front else 0.
            mid=z+dz+.026*edge*(1 if f%2==0 else -1)
            rings.append([(sign*(x+u*depth),d*(y+u*.018*edge),mid+v*k)
                          for u,v in ((-.72,-.89),(.48,-.87),(.839,-.51),(.903,.46),
                                      (.504,.921),(-.725,.963))])
        self.mb.add_loft(rings,PIANO if front else "r12_park_red",cap_start=True,
                         cap_end=True,flip=d*sign>0)
        _pipe(b,colour,[r[3] for r in rings],.011 if front else .014,7)
        if f in (1,4,5) or not front:
            _pipe(b,colour,[r[2] for r in rings[1:]],.007,6)
        if f in (3,4) or not front and f==2:
            a,c,t=rings[2][3]
            stem=[(a,c,t),(a-.004*sign,c,t-.078),(a-.026*sign,c+.012*d,t-.155)]
            _pipe(b,PIANO if front else "r12_park_red",
                  [(x-.016*sign,y,z) for x,y,z in stem],.029,8)
            _pipe(b,colour,[(x+.012*sign,y,z) for x,y,z in stem],.009,7)
        if not front:
            if f in (0,2,3):
                a,c,t=rings[2][2]
                _pipe(b,SATIN,[rings[0][2],rings[1][2],(a,c,t)],.006)
            return
        for i in range(2 if f in (0,2) else 1):
            y=(.521-i*.096)*d
            level=z-.008 if f not in (1,4) else z-.118
            r=.042 if f!=3 else .054
            b.link(_DARK,(2.343,y,level),(2.394,y,level),r*1.11,r,14)
            b.link(STEEL,(2.392,y,level),(2.397,y,level),r,.83*r,14)
            b.link(LENS,(2.396,y,level),(2.403,y,level),r*.82,.73*r,14)
            b.oval(LED,2.402,y,level,.006,.016,.012,10)
        if f in (0,3):
            _pipe(b,LED,[rings[0][2],rings[0][3],rings[1][3]],.012,7)

    def _grille(self,lo,hi,w0,w1,vertical):
        b=self.b
        corners=[(2.362,y,t)for y,t in ((-w0,lo),(w0,lo),(w1,hi),(-w1,hi))]
        self.mb.add_quad(*corners,_VENT)
        _pipe(b,SATIN if vertical else PIANO,corners+[corners[0]],.009,6)
        if vertical:
            count=9 if self.family==0 else 6
            for j in range(-count,count+1):
                u=j/(count+1.)
                x=2.369+.009*(1.-u*u)
                b.link(SATIN if self.family==0 else _DARK,(x,u*w0,lo+.012),
                       (x,u*w1,hi-.012),.006 if self.family==0 else .018,n=6)
                if self.family==3:
                    b.link(SATIN,(x+.018,u*w0,lo+.015),(x+.018,u*w1,hi-.015),.005,n=5)
        else:
            n=max(2,round((hi-lo)/.044))
            for j in range(1,n):
                z=lo+(hi-lo)*j/n
                w=w0+(w1-w0)*j/n
                _pipe(b,SATIN if self.family==2 else _DARK,[(2.368+.012*(1-a*a),a*w,z)
                     for a in (-.981,-.7,-.32,0.,.32,.7,.981)],.007,5)

    def fascia(self):
        f,h,b=self.family,self.h,self.b
        # No simulated manufacturer badge or new registration. The original
        # demonstration plate and all four fixing screws retain their transforms.
        for x in (-2.374,2.378):
            b.box(x,0.,.402,.031,.475,.167,BLACK)
        _plates(b)
        if f in (0,2,3):
            width=(.305,0.,.354,.433)[f]
            self._grille(.572,h-.174,width-.054,width,f!=2)
        else:
            b.link(PIANO,(2.371,-.464,h-.262),(2.371,.464,h-.262),.027,n=10)
            b.link(LED,(2.396,-.452,h-.258),(2.396,.452,h-.258),.008,n=7)
        self._grille(.293,.493 if f in (1,4,5) else .389,
                     .474 if f!=3 else .53,.414 if f!=3 else .481,False)
        for d in (-1,1):
            self._lamp(d,True)
            self._lamp(d,False)
            skew=.083 if f in (1,2,5) else .0
            vent=[[(2.366,d*.51,.294),(2.363,d*.608,.301),(2.335,d*.716,.307),
                   (2.287,d*.788,.31)],[(2.365,d*(.51+skew),.449+skew),
                   (2.362,d*.645,.46+skew),(2.338,d*.722,.483+skew),
                   (2.287,d*.789,.491+skew)]]
            self.mb.add_loft(vent,_VENT,closed_v=False,flip=d<0)
            _pipe(b,_DARK if f!=2 else SATIN,vent[0]+vent[1][::-1]+vent[0][:1],.01,6)
            if f in (1,4):
                _pipe(b,LED,[(2.334,d*.752,.324),(2.333,d*.755,.431),
                             (2.351,d*.719,.454)],.008,6)
            else:
                for j in range(3):
                    _pipe(b,SATIN if f==3 else GREY,[(2.374,d*.587,.32+.041*j),
                          (2.352,d*.715,.327+.042*j),(2.314,d*.762,.332+.042*j)],.008,5)
            foot=[(2.366,0.,.27),(2.357,d*.529,.258),(2.263,d*.796,.237),
                  (2.143,d*.862,.225),(1.982,d*.9,.21)]
            _pipe(b,_DARK if f==3 else PIANO,foot,.037 if f==3 else .025,8)
            _pipe(b,SATIN if f in (0,3,4) else PAINT,[(x+.018,y,z+.021) for x,y,z in foot],.009)
            _pipe(b,GREY,[(-2.369,d*.511,h-.24),(-2.371,d*.496,.438),
                           (-2.371,d*.433,.384),(-2.371,0.,.384)],.004)
            _pipe(b,_DARK,[(-2.37,0.,.278),(-2.344,d*.576,.261),
                           (-2.259,d*.782,.258),(-2.123,d*.869,.221)],.038,8)
            b.link(TAIL,(-2.357,d*.509,.361),(-2.29,d*.761,.374),.013,n=8)
            if f in (0,2,3):
                b.link(SATIN,(-2.298,d*.608,.244),(-2.379,d*.608,.244),.046,.053,14)
                b.link(BLACK,(-2.38,d*.608,.244),(-2.384,d*.608,.244),.039,n=14)
        if f in (1,4,5):
            b.link(PIANO,(-2.377,-.558,h-.178),(-2.377,.558,h-.178),.029,n=8)
            b.link(TAIL,(-2.404,-.495,h-.173),(-2.404,.495,h-.173),.009,n=8)
        else:
            b.link(SATIN,(-2.377,-.406,.612),(-2.377,.406,.612),.013,n=7)
        if f==3:
            b.box(2.382,0.,.247,.032,.891,.046,SATIN)
            b.box(-2.388,0.,.225,.028,.888,.057,SATIN)
            for j in range(-3,4):
                b.box(-2.406,j*.104,.231,.007,.038,.044,_DARK)


def _body(mid,family,park):
    mesh=MeshBuilder(mid)
    car=_Car(mesh,family)
    car.shell()
    car.roof()
    car.cabin(None if park else family%3)
    car.fascia()
    _smooth(mesh)
    share_smooth_vertices(mesh)
    _paint_uv(mesh)
    return mesh


def _rim(mid,suv,side,pack):
    """Keep the exact R08 tyre mesh and axis. Change only the metal insert."""
    r=wheels._radius(suv)
    rim=.674*r
    tyre=MeshBuilder()
    wheels._wheel(tyre,r,side)
    mb=MeshBuilder(mid)
    for face in tyre._faces_by_mat[BLACK]:
        mb.add_triangle(*(tyre._verts[v-1] for v,_,_ in face),BLACK)
    b=_Part(mb,(0.,0.),0.,90.)
    def pt(t,d,u):
        return u*cos(t),d*side,-u*sin(t)
    def hoop(prof,mat):
        rings=[[pt(tau*k/36,d,u) for k in range(36)] for d,u in prof]
        mb.add_loft(rings,mat,flip=side<0)
    hoop([(.075,rim-.016),(.098,rim+.002),(.11,rim-.003),(.112,rim-.014)],_SPOKE)
    hoop([(-.074,rim-.003),(.071,rim-.004),(.088,rim-.017)],_DARK)
    b.link(_DARK,(0.,-.081*side,0.),(0.,.05*side,0.),rim-.009,n=32)
    b.link(SATIN,(0.,.049*side,0.),(0.,.064*side,0.),rim*.773,n=32)
    b.link(_VENT,(0.,.064*side,0.),(0.,.087*side,0.),rim*.38,n=18)
    for j in range(5):
        t=tau*j/5
        b.link(_DARK,pt(t,.104,.049),pt(t,.114,.049),.009,n=6)
        if pack==1:
            profile=((.042,-.38,.47),(.096,-.324,.445),(.159,-.214,.46),
                     (rim-.019,.022,.573),(rim-.005,.09,.593))
            for step,mat in ((0,_DARK),(1,_SPOKE)):
                sections=[]
                for k,lo,hi in profile:
                    a,c=(lo,hi) if not step else (lo,lo+.136)
                    h=.106+.004*step
                    sections.append([pt(t+a,.077,k),pt(t+c,.077,k),
                                     pt(t+c,h,k),pt(t+a,h,k)])
                mb.add_loft(sections,mat,flip=side<0,cap_start=True,cap_end=True)
        else:
            for d in (-1,1):
                _pipe(b,_SPOKE,[pt(t,.095,.055),pt(t+d*.051,.093,.106),
                                 pt(t+d*.269,.096,rim-.011)],.014,6)
            _pipe(b,_DARK,[pt(t+.623,.095,.059),pt(t+.565,.088,.127),
                            pt(t+.569,.097,rim-.009)],.012,5)
    b.link(_SPOKE,(0.,.074*side,0.),(0.,.108*side,0.),.072,.061,18)
    b.link(_DARK,(0.,.107*side,0.),(0.,.116*side,0.),.033,n=14)
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def finish_traffic(scene,folder):
    """Retain every instance, plate, tyre radius and motion binding in place."""
    folder=Path(folder)
    if _LACQUER+"_n" in {t["id"] for t in scene["textures"]}:
        return
    _materials(scene,folder)
    specs={m["id"]:m for m in scene["custom_meshes"]}
    actors={a["id"]:a for a in scene["props"]}
    registered=set()
    def register(mid,build,*args):
        if mid in registered:
            return
        mb=build(mid,*args)
        missing=set(mb.materials_used)-scene["materials"].keys()
        if missing:
            raise ValueError(f"Missing R22 materials in {mid}: {missing}")
        path=f"meshes/R22_{mid}.obj"
        mb.export_obj(folder/path)
        if mid not in specs:
            specs[mid]=dict(id=mid,category="prop",source="generated")
            scene["custom_meshes"].append(specs[mid])
        specs[mid].update(obj_path=path,materials=mb.materials_used)
        registered.add(mid)
        for key in ("r22_meshes","r09_import_normals"):
            ids=scene.setdefault(key,[])
            if mid not in ids:
                ids.append(mid)
    # The original R12 assignments put the same SUV in all three near lanes
    # at TwinCrown. Separate these and the StationLink vehicles deliberately.
    focus={2:1,4:1,6:0,9:0,11:2,13:2,14:0,15:1,16:1,20:2,23:2}
    for car in scene["props"]:
        source=car.get("mesh_id","")
        if not source.startswith(("R08_Car_Sedan_R12_","R08_Car_SUV_R12_")):
            continue
        suv="_SUV_" in source
        kind="SUV" if suv else "Sedan"
        suffix=int(car["id"].rsplit("_",1)[1])
        park=source.endswith("_Park")
        variant=suffix%3 if park else int(source[-1])
        if car["id"].startswith("R06_Traffic_"):
            variant=focus.get(suffix,variant)
        elif car["id"].startswith("R12_Queue_"):
            variant=(suffix+suffix//3)%3
        end=("Park" if not variant else f"Park_{variant}") if park else f"Drive{variant}"
        mid=f"R08_Car_{kind}_R12_{end}"
        register(mid,_body,variant+3*int(suv),park)
        overrides=car["material_overrides"]
        if PLATE not in overrides or not overrides[PLATE].startswith("r12_sample_"):
            raise ValueError(f"Expected original demonstration plate on {car['id']}")
        paint="r22_"+overrides[PAINT]
        if paint not in scene["materials"]:
            raise ValueError(f"Missing original paint for {car['id']}")
        overrides[PAINT]=paint
        car["mesh_id"]=mid
        if not set(overrides)<=set(specs[mid]["materials"]):
            raise ValueError(f"R22 unbound overrides on {car['id']}")
        if not variant:
            continue
        prefix=car["id"].replace("R06_Traffic_","R08_Wheel_")
        for code in ("FL","BL","FR","BR"):
            actor=actors[prefix+"_"+code]
            if actor["mesh_id"]!=f"R08_Rim_{kind}_{code[1]}":
                raise ValueError(f"Unexpected wheel for {car['id']}")
            rim=f"R22_Rim_{kind}_{variant}_{code[1]}"
            register(rim,_rim,suv,1 if code[1]=="L" else -1,variant)
            actor["mesh_id"]=rim
