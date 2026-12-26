"""Parked yellow service van beside the A1 forecourt cycle row.

P01 and P06 show the nose facing the crossing. P02a shows the right flank
from Hongda. Position, panel stampings and the anonymous graphics are scenic
estimates. No photographs are loaded into the model or its materials.
"""
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .a1_r08_cars import _wheel, AXLE, TRACK
from .a1_r12_trim import _plates, _draw_sample, PLATE
from .a1_r18_van import _Delivery, _line, PAINT, SATIN, PIANO, BLACK, GREY, MeshBuilder
from .roads_streetscape import _line_point, RJ_ORIGIN, RJ_BRG, HD_BRG

MID = "R19_Service"
ENAMEL = "r19_service_lemon"
SAMPLE = "r19_service_sample"
FLASH = "r19_service_amber"
LAMP = "r12_park_lens"
RED = "r12_park_red"
S,R,Z = 153.27,29.27,.16
AZ = (HD_BRG+180.)%360.


def lacquer_normal(height):
    """Tangent-space normal for fine paint texture, height in texels."""
    dy,dx=np.gradient(height)
    n=np.stack((-dx,-dy,np.ones_like(dx)),axis=2)
    return np.rint(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))


def _materials(scene,root):
    """Faded yellow enamel, a white parcel graphic, road dust and spray."""
    m = scene["materials"]
    def add(key,img,srgb):
        path = "textures/"+key+".png"
        img.save(root/path,compress_level=2)
        scene["textures"].append(dict(id=key,path=path,srgb=srgb,source="generated"))
        return key
    # Keep the existing non-registration prefix without recycling a traffic ID.
    m[SAMPLE] = dict(m[PLATE],texture_id=add(SAMPLE,_draw_sample(63),True))
    m[FLASH] = dict(m[LAMP],base_color=[.884,.334,.036],roughness=.194)
    w,h = 1536,768
    rng = np.random.default_rng(190330)
    paint = Image.new("RGB",(w,h),(242,199,22))
    pen = ImageDraw.Draw(paint)
    white,orange,burgundy = (244,240,211),(219,154,18),(132,62,52)
    # A small, wordless stylized delivery parcel and dashed route marks.
    # The chart is in local metres, common to the two pressings.
    def uv(x,z):
        return round((x+2.5)*w/5.),round((2.5-z)*h/2.5)
    def poly(colour,*coords):
        pen.polygon([uv(*p) for p in coords],fill=colour)
    poly(white,(-1.994,1.636),(-1.704,1.788),(-1.442,1.64),(-1.716,1.505))
    poly(white,(-1.997,1.60),(-1.738,1.471),(-1.738,1.18),(-1.997,1.314))
    poly(white,(-1.698,1.47),(-1.443,1.6),(-1.446,1.31),(-1.698,1.184))
    poly(orange,(-1.879,1.697),(-1.81,1.732),(-1.554,1.59),(-1.608,1.56))
    for j in range(3):
        a = 1.27+j*.076
        poly(white,(-1.328,a),(-1.235+j*.079,a),(-1.205+j*.079,a+.035),(-1.30,a+.035))
    for j,c in enumerate((burgundy,white)):
        z = 1.226-j*.048
        poly(c,(-.921,z),(-.271,z),(-.207,z+.041),(-.857,z+.041))
    for j in range(5):
        x = -1.86+.365*j
        poly(white if j%2==0 else burgundy,(x,.829),(x+.17,.829),(x+.17,.865),(x,.865))
    x = (np.arange(w,dtype="f")[None,:]+.5)/w*5.-2.5
    z = (1.-(np.arange(h,dtype="f")[:,None]+.5)/h)*2.5
    def grain(a,b):
        return np.asarray(Image.fromarray(rng.normal(size=(b,a)).astype("f")).resize(
            (w,h),Image.Resampling.BICUBIC))
    speckle = grain(w,h)
    splash = np.exp(-np.maximum(z-.136,0.)*5.1)
    arch = np.hypot(abs(x)-AXLE,z-.361)
    splash = splash+.67*np.exp(-((arch-.409)/.135)**2)*(z<1.02)
    wash = np.maximum(grain(390,18)-.87,0.)*np.exp(-np.abs(z-1.012)*4.8)
    dirt = np.clip(splash*(.65+.15*grain(86,32)+.18*speckle
                   +.64*np.maximum(speckle-1.6,0.))+.098*wash,0.,1.)
    rgb = (np.asarray(paint,dtype="f")*(1.-.328*dirt[...,None])
           +dirt[...,None]*np.array([7.,8.,22.],dtype="f")
           +(1.61*speckle+2.4*grain(13,8))[...,None])
    rough = 66.+96.*dirt+3.3*speckle+3.7*grain(21,12)
    def image(a):
        return Image.fromarray(np.clip(a,0,255).astype("uint8"))
    m[ENAMEL] = dict(m["r12_auto_white"],base_color=[1.,1.,1.],metallic=.222,
        roughness=.269,specular=.59,uv_scale=[1.,1.],texture_tint_linear=[1.,1.,1.],
        texture_id=add(ENAMEL+"_rgb",image(rgb),True),
        normal_texture_id=add(ENAMEL+"_n",image(lacquer_normal(.009*speckle+.102*dirt)),False),
        roughness_texture_id=add(ENAMEL+"_rough",image(np.repeat(rough[...,None],3,2)),False))


class _Service(_Delivery):
    """Short-nose, high-roof, unoccupied city work van with pressed steel hubs."""
    def upper(self):
        first = len(self.mb._verts)
        super().upper()
        # Bring the screen and upper pillars forward together. This leaves a
        # short cowl and room for the raised, radiused over-cab moulding.
        for i in range(first,len(self.mb._verts)):
            x,y,z = self.mb._verts[i]
            factor = min(1.,max(0.,(z-1.22)/.754))*min(1.,max(0.,(x-.14)/.776))
            self.mb._verts[i] = (x+.299*factor,y,z)
        b = self.b
        # Cross-sectional radii decrease at both end returns. The lower
        # edge overlaps the cantrail, well above the side-glass aperture.
        b.shell(PAINT,[(1.896,-.462,0.,1.767,.691),(1.924,-.455,0.,1.798,.756),
                        (1.954,-.458,0.,1.805,.762),(2.045,-.483,0.,1.78,.758),
                        (2.214,-.544,0.,1.711,.747),(2.288,-.583,0.,1.662,.723),
                        (2.338,-.611,0.,1.615,.684),(2.36,-.611,0.,1.555,.611),
                        (2.371,-.611,0.,1.476,.467)],48,.201)
        for d in (-1,1):
            # Raised roof seam, sliding guide, finger catch and hinge stops.
            pts = [(-2.201,d*.643,1.908),(-2.148,d*.739,1.923),
                   (-1.921,d*.763,1.926),(.874,d*.763,1.926),
                   (1.128,d*.738,1.919),(1.294,d*.601,1.916)]
            _line(b,PAINT,pts,.017,8)
            for z,mat,rad in ((.952,GREY,.019),(.984,PAINT,.023)):
                _line(b,mat,[(x,d*(self.skin(x,z)+.021),z)
                              for x in (-2.071,-1.929,-1.708,-1.428,-1.21,-.94)],rad,7)
            y = self.skin(.012,.951)
            b.link(BLACK,(.006,d*(y+.026),.911),(.006,d*(y+.026),1.034),.017)
            for x in (-1.932,-1.51):
                b.box(x,d*(self.skin(x,.91)+.039),.898,.057,.028,.078,SATIN)

    def fascia(self):
        b = self.b
        # Compact slatted grille and brushed upper strip, no central emblem.
        for z,h,w in ((.33,.218,.96),(.646,.195,.831)):
            b.box(2.363,0.,z,.017,w,h,PIANO)
            for i in range(4):
                b.box(2.377,0.,z+.016+.044*i,.016,w-.016,.016,GREY)
            for d in (-1,1):
                b.link(SATIN,(2.384,d*w*.495,z+h),(2.378,d*w*.499,z),.008)
        b.box(2.386,0.,.813,.022,.849,.041,SATIN)
        b.box(2.387,0.,.814,.025,.812,.012,BLACK)
        for d in (-1,1):
            def v(x,y,z):
                return x,d*y,z
            contour = [v(2.356,.409,.748),v(2.34,.581,.752),v(2.289,.734,.777),
                       v(2.187,.851,.832),v(2.099,.891,.859)]
            for j,(p,q) in enumerate(zip(contour,contour[1:])):
                b.link(GREY,p,q,.093-.011*j,.082-.011*j,10)
                def inset(point):
                    x,y,z = point
                    return x+.034,y+.036*d,z+.009
                b.link(LAMP if j<3 else FLASH,inset(p),inset(q),.065-.01*j,.055-.01*j,10)
            for j in range(2):
                x,y,z = 2.395-.009*j,.455+.105*j,.768
                b.link(SATIN,v(x-.032,y,z),v(x+.004,y,z),.055,.05,16)
                b.link(LAMP,v(x+.003,y,z),v(x+.008,y,z),.039,.037,14)
            # The rub strips curl into the wing. Fog lenses sit in dark pockets.
            for side in (-1,1):
                line = [v(side*x,y,.302+dz) for x,y,dz in
                        ((2.349,0.,0.),(2.345,.524,0.),(2.309,.706,.012),
                         (2.224,.822,.031),(2.078,.873,.028),(1.906,.89,.017))]
                _line(b,BLACK,line,.063,9)
                _line(b,SATIN,[(x,y,z+.059) for x,y,z in line],.009,6)
            b.oval(BLACK,2.318,d*.651,.452,.058,.096,.068,10)
            b.link(LAMP,v(2.357,.651,.451),v(2.383,.651,.451),.039,.037,12)
            b.link(RED,v(-2.336,.546,.373),v(-2.286,.749,.39),.026)
            b.link(RED,v(-2.337,.62,.795),v(-2.331,.631,1.146),.059,n=10)
            b.link(FLASH,v(-2.346,.632,1.052),v(-2.341,.632,1.129),.059,n=10)
        for x in (-2.374,2.378):
            b.box(x,0.,.402,.031,.475,.167,BLACK)
        _plates(b)

    def _wheel(self,x,d):
        b = self.b
        mark = len(self.mb._verts)
        _wheel(self.mb,self.r,d)
        for i in range(mark,len(self.mb._verts)):
            u,v,z = self.mb._verts[i]
            self.mb._verts[i] = (x+u,d*TRACK+v,self.r+z)
        # Pressed centre, small ventilation holes and six separate nuts.
        def point(t,r,depth):
            return x+r*cos(t),d*(TRACK+depth),self.r+r*sin(t)
        b.link(SATIN,point(0.,0.,.098),point(0.,0.,.119),.191,.17,24)
        b.link(GREY,point(0.,0.,.119),point(0.,0.,.134),.061,.051,12)
        for j in range(12):
            t = j*tau/12
            b.link(BLACK,point(t,.137,.118),point(t,.137,.122),.021,.018,8)
            if j%2==0:
                b.link(SATIN,point(t,.077,.119),point(t,.077,.135),.012,n=6)

    def fitout(self,style):
        super().fitout(None)
        self.b.link(PIANO,(.877,0.,1.924),(1.121,0.,1.938),.014)
        for x in (-AXLE,AXLE):
            for side in (-1,1):
                self._wheel(x,side)


def finish_service(scene,folder):
    """Add one parked, self-contained assembly with no traffic bindings."""
    if any(spec["id"]==MID for spec in scene["custom_meshes"]):
        return
    root = Path(folder)
    _materials(scene,root)
    mb = MeshBuilder(MID)
    _Service(mb,True,1).build(None)
    for face in mb._faces_by_mat[PAINT]:
        for v,t,_ in face:
            x,y,z = mb._verts[v-1]
            mb._uvs[t-1] = (.5+x/5.,z/2.5)
    for old,new in ((PAINT,ENAMEL),(PLATE,SAMPLE),("r08_auto_tail",RED)):
        mb._faces_by_mat.setdefault(new,[]).extend(mb._faces_by_mat.pop(old))
    if set(mb.materials_used)-scene["materials"].keys() or len(mb.materials_used)>60:
        raise ValueError("Invalid A1 service van material slots")
    path = f"meshes/{MID}.obj"
    mb.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=MID,obj_path=path,category="prop",
                                      materials=mb.materials_used,source="generated"))
    en = _line_point(RJ_ORIGIN,RJ_BRG,S,R)
    scene["props"].append(dict(id=MID,mesh_id=MID,kind="mesh",category="props",
        material=ENAMEL,material_overrides={},size_m=[1.,1.,1.],position_en_m=[*en,Z],
        bearing_deg=AZ,pitch_deg=0.,roll_deg=0.,cast_shadow=True,source="generated",
        tags=["R19_Service","A1_Parked"]))
    for key in ("r19_meshes","r09_import_normals"):
        scene.setdefault(key,[]).append(MID)
