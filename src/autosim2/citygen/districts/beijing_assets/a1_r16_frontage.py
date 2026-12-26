"""Street-side office fit-out in Rongjing coordinates.

Accessories follow the existing column spacings in a1_r06_buildings and
the terracotta podium in buildings. No edits to the road or original plots.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point


STONE = "r16_limestone"
TILE = "r16_clay"
SILL = "r16_basalt"
PANE = "r16_office_igu"
SMOKE = "r16_office_coat"
SEAM = "portal_metal_dark"
EDGE = "igu_spacer_silver"
ALU = "metal_silver_clad"
LIGHT = "r09_mall_line"
LINER = "r09_mall_liner"
BLIND = "r09_mall_shade"
STEEL = "foyer_stainless_interior"


def _materials(scene,root):
    """Generate a 4.8 x 4.4 m rainscreen sheet. Dirt gathers under the joints."""
    m = scene["materials"]
    rng = np.random.default_rng(1633)
    def field(x,y):
        p = rng.normal(size=(y,x)).astype("float32")
        return np.asarray(Image.fromarray(p).resize((1024,1024),Image.Resampling.BICUBIC))
    y,x = np.mgrid[0:1024,0:1024].astype("float32")/1024
    u,v = x*4,y*7
    vertical = np.minimum(u%1,1-u%1)
    horizontal = np.minimum(v%1,1-v%1)
    dist = np.minimum(vertical*1.2,horizontal*.62857)
    bevel = np.clip(1.-dist/.011,0.,1.)
    joint = np.clip(1.-dist/.006,0.,1.)
    rand = rng.normal(size=(7,4))[v.astype(int),u.astype(int)]
    fine = field(1024,1024)
    drips = np.maximum(field(292,13)-.63,0.)*np.exp(-3.1*(v%1))
    splash = np.exp(-16*(1-y))*np.clip(1+.43*field(128,83),.1,2.)
    value = 4*rand+2.7*field(18,14)+3.8*fine-11.*drips-28.*splash
    rgb = (np.array([189,184,173])+value[...,None])*(1-.61*joint[...,None])
    dy,dx = np.gradient(-16*bevel+.73*fine)
    norm = np.stack((127.5-2.3*dx,127.5+2.3*dy,255.-.021*(dx*dx+dy*dy)),axis=2)
    def store(key,data,srgb):
        path = f"textures/{key}.png"
        Image.fromarray(np.clip(data,0,255).astype('uint8')).save(root/path,compress_level=2)
        scene["textures"].append(dict(id=key,path=path,source="generated",srgb=srgb))
        return key
    m[STONE] = dict(m[ALU],texture_id=store(STONE+"_rgb",rgb,True),
                    normal_texture_id=store(STONE+"_nrm",norm,False),
                    uv_scale=[1.,1.],metallic=.046,roughness=.703,specular=.29)
    m[TILE] = dict(m[STONE],texture_tint_linear=[.682,.319,.221],roughness=.58)
    m[SILL] = dict(m[STONE],texture_tint_linear=[.225,.248,.273],roughness=.52)
    m[PANE] = dict(m["arch_glass_clear"],base_color=[.314,.449,.497],roughness=.087,
                   opacity=.427,metallic=.411,specular=.79)
    m[SMOKE] = dict(m[ALU],base_color=[.197,.305,.353],metallic=.46,roughness=.141)


class _Front:
    """t follows the elevation. Positive d is towards the street."""
    def __init__(self,parts,s,r,face):
        self.m,self.glass = parts
        self.s,self.r,self.face = s,r,face

    def p(self,t,d,z):
        s,r = (self.s-d,self.r+t) if self.face=="west" else (
                self.s+t,self.r+(d if self.face=="north" else -d))
        return (*_line_point(RJ_ORIGIN,RJ_BRG,s,r),z)

    def box(self,t,d,z,l,w,h,mat,underside=False):
        self.m.add_box(*self.p(t,d,z),l,w,h,mat,bearing_deg=RJ_BRG+(90 if self.face=="west" else 0),
                       bottom=underside,uv_scale_m=1.8)

    def pane(self,a,b,d,lo,hi,mat=PANE):
        m = self.glass if mat==PANE else self.m
        uv = ((0,0),(1,0),(1,1),(0,1))
        if mat in (STONE,SILL,TILE):
            uv = tuple((x/4.8,(z-.154)/4.4) for x,z in ((a,lo),(b,lo),(b,hi),(a,hi)))
        m.add_quad(self.p(a,d,lo),self.p(b,d,lo),self.p(b,d,hi),self.p(a,d,hi),
                   mat,uvs=uv,flip=self.face=="front")

    def window(self,a,b,k,high=False,service=False):
        """A layered shallow reveal between two existing structural piers."""
        c,w = .5*(a+b),b-a
        box = self.box
        lo = 1.45 if high else (.618 if k%4==1 else .884)
        if not high:
            self.pane(a,b,-.027,.166,.456,SILL)
            self.pane(a,b,-.023,.456,lo,STONE)
        box(c,-.208,lo-.083,w,.641,.105,EDGE,True)
        box(c,-.19,3.818,w,.555,.615,SILL,True)
        self.pane(a,b,.096,3.823,4.434,STONE if k%5 else TILE)
        box(c,.096,4.418,w,.141,.053,ALU,True)
        for x in (a+.073,b-.073):
            box(x,-.2,lo,.145,.512,3.853-lo,EDGE,True)
        if service:
            self.pane(a+.132,b-.132,-.227,lo,3.819,SEAM)
            for j in range(19):
                box(c,-.143,lo+.067+(3.694-lo)*j/19,w-.314,.112,.042,EDGE,True)
            for x in (-.25,0,.25):
                box(c+w*x,-.085,lo,.042,.097,3.815-lo,SEAM)
            return
        n = max(2,round(w/1.38))
        for i in range(n):
            x = a+.15+(w-.3)*i/n
            y = a+.15+(w-.3)*(i+1)/n
            t = .5*(x+y)
            if i:
                box(x,-.095,lo,.06,.198,3.82-lo,SEAM)
                box(x,.007,lo,.03,.016,3.82-lo,ALU)
            self.pane(x,y,-.402,lo,3.814,LINER if (k+i)%4 else SMOKE)
            if (k*3+i//2)%5 in (0,1,2):
                drop = min((1.1,.537,1.84,1.395)[(k+i//2)%4],2.89-lo)
                box(t,-.275,3.043-drop,y-x-.058,.029,drop,BLIND)
                box(t,-.247,3.031-drop,y-x-.058,.049,.043,EDGE)
                if k%2:
                    for j in range(1,int(drop/.15)):
                        box(t,-.248,3.043-.15*j,y-x-.077,.039,.013,STEEL)
            elif i%2==0:
                box(t,-.312,3.428,y-x-.28,.096,.039,LIGHT,True)
            self.pane(x+.021,y-.021,-.091,lo+.032,3.02)
            self.pane(x+.021,y-.021,-.091,3.084,3.774)
        for z in (lo,3.022,3.769):
            box(c,-.086,z,w-.21,.152,.059,SEAM)
        if k%3==1:
            box(c,.064,3.706,w-.067,.521,.081,ALU,True)
            box(c,.331,3.702,w-.061,.049,.089,EDGE)

    def entrance(self,street,clay=False):
        """Two pairs of sliding leaves, transom, push strips and brushed canopy returns."""
        box = self.box
        # Behind the existing screen of structural posts, the R06 concrete
        # frontage is at -.47. The central entrance projects to +.65.
        d = .802 if not clay else .364
        w = 1.46 if not clay else 1.531
        for j in range(-3,4):
            box(j*w,d,.171,.081,.153,3.401,SEAM)
            box(j*w,d+.084,.188,.037,.026,3.369,ALU)
        for j in range(-3,3):
            a,b = j*w+.042,(j+1)*w-.042
            c = .5*(a+b)
            depth = d+.046 if j in (-1,0) else d
            self.pane(a,b,depth,.232,2.698)
            self.pane(a,b,d,2.77,3.524)
            box(c,depth+.026,.179,b-a,.075,.159,EDGE)
            box(c,depth+.018,1.375,b-a,.018,.053,STEEL)
            if j in (-1,0):
                x = (b-.121) if j<0 else (a+.121)
                box(x,depth+.105,.878,.041,.052,.952,ALU)
                for z in (.976,1.735):
                    box(x,depth+.064,z,.035,.114,.026,STEEL)
            elif j in (-2,1):
                box(c,depth+.04,1.511,.324,.032,.417,BLIND)
                box(c,depth+.058,1.846,.321,.011,.085,SMOKE)
        for z in (2.69,3.526):
            box(0,d,z,6*w+.086,.169,.081,EDGE)
        box(0,d+.056,2.57,.504,.152,.102,SEAM)
        for side in (-1,1):
            x = side*(3*w+.188)
            box(x,d-.063,.17,.268,.337,3.437,SILL,True)
            box(x,d+.112,1.209,.171,.069,.383,SEAM)
            box(x,d+.161,1.433,.14,.031,.119,SMOKE)
            box(x,d+.159,1.246,.108,.018,.025,LIGHT)
            box(side*2.122,d+.467,3.506,3.47,.186,.081,SEAM,True)
            box(side*2.122,d+.467,3.489,3.202,.089,.022,LIGHT,True)
        if clay:
            box(0,.926,3.609,11.2,1.983,.21,SEAM,True)
            box(0,1.919,3.651,11.23,.081,.128,ALU)
        else:
            box(0,2.051,3.629,11.15,.051,.226,EDGE)
            box(0,2.064,3.862,11.17,.061,.086,ALU)
            for x in (-4.91,4.91):
                box(x,1.785,.166,.164,.216,3.463,EDGE)
                box(x,1.785,.164,.265,.34,.409,SILL)
        if street:
            for j in range(7):
                box(-4.6+j*1.531,d+.445,3.56,.043,1.336,.052,EDGE,True)


def _office(parts,s,r,l,w,floors,kind,side=True):
    """Original plinths are recessed 470 mm. Retain their column grid."""
    f = _Front(parts,s,r-w*.5,"front")
    f.entrance(True)
    for edge,span,across in ((f,l,False),(_Front(parts,s-l*.5,r,"west"),w,True)):
        if across and not side:
            continue
        # The 189 m planting wall sits immediately against the W return.
        high = across and s==216
        n = round(span/6.)
        for i in range(n):
            a,b = span*(i/n-.5)+.196,span*((i+1)/n-.5)-.196
            if across:
                a,b = max(a,-span*.5+.55),min(b,span*.5-.55)
            else:
                if a<0:
                    b = min(b,-4.902)
                if b>0:
                    a = max(a,4.902)
            if b-a<.73:
                continue
            k = i+kind
            edge.window(a,b,k,high,across and i==n-2 and kind%2==0)
        # Rainwater heads and collector pipes sit on the outer face of piers.
        for j in (1,n-1):
            t = span*(j/n-.5)
            if abs(t)<4.92 and not across:
                continue
            edge.box(t,.124,1.41 if high else .17,.097,.094,3.07 if high else 4.307,EDGE)
            for z in (1.618,3.981):
                edge.box(t,.133,z,.135,.14,.039,ALU)
        for j in range(floors-1):
            z = 4.9+3.88*j
            edge.box(0,.048,z-.093,span+.073,.163,.074,EDGE,True)
            for i in range(n):
                t = span*((i+.5)/n-.5)
                edge.box(t,-.129,z,.058,.112,2.243,EDGE)
                # Panel joints stop at the ribbon windows and do not cover
                # the R15 glass maps. The shade alternates across buildings.
                edge.box(t,.015,z+2.361,.026,.033,1.411,EDGE)
            if (j+kind)%2==1:
                edge.box(0,.018,z+2.798,span-.09,.059,.038,ALU)


def _terracotta(parts,s,r,sign):
    # R06 atrium width is 18 m at +/-14.64. Its street face is 18.2 m
    # from the footprint centre. The opaque granite bays flank that glass.
    atrium = _Front(parts,s+sign*14.64,r+18.2,"north")
    atrium.entrance(False,True)
    for i in range(-6,7):
        x = 1.482*i
        z = 3.829 if abs(i)<=3 else .168
        atrium.box(x,.042,z,.081,.101,16.029-z,EDGE)
    for z in (4.447,8.41,12.376):
        atrium.box(0,.079,z,17.98,.202,.116,ALU,True)
    for d in (-1,1):
        for j in range(3):
            t = d*(5.302+1.477*j)
            atrium.pane(t-.687,t+.687,.06,.42,3.983)
    f = _Front(parts,s,r+15.7,"north")
    span = 48.8*.96
    for i in range(7):
        a,b = span*(i/7-.5)+.594,span*((i+1)/7-.5)-.594
        if sign>0:
            b=min(b,5.586)
        else:
            a=max(a,-5.586)
        if b-a<1.:
            continue
        c,w=(a+b)*.5,b-a
        f.box(c,.29,.161,w,.602,.386,SILL)
        f.box(c,.302,3.759,w,.711,.763,SEAM,True)
        f.pane(a,b,.668,3.78,4.522,TILE)
        for j in range(4):
            t=a+w*(j+.5)/4
            f.pane(t-w/8+.028,t+w/8-.028,.284,.55,3.734)
            f.box(t-w/8,.284,.54,.062,.172,3.219,EDGE)
            if (j+i)%3==1:
                f.box(t,.076,1.162,w*.194,.113,1.975,LINER)
        f.box(c,.312,2.909,w,.155,.062,EDGE)
        f.box(c,.381,3.642,w-.17,.105,.047,LIGHT,True)
        # Aligned upper openings break up the tall uninterrupted ceramic wall.
        for z in (5.771,9.453,14.01):
            h = 1.77 if z>13 else 2.274
            f.pane(a+.173,b-.173,.549,z,z+h,SMOKE)
            for j in range(5):
                f.box(a+.174+(w-.348)*j/4,.582,z,.073,.165,h,EDGE)
            f.box(c,.627,z-.084,w-.205,.275,.096,ALU,True)
            f.box(c,.618,z+h,w-.217,.19,.104,SEAM,True)


def finish_frontage(scene,folder):
    """Append the two local meshes with no changes to existing actor bindings."""
    root = Path(folder)
    opaque = MeshBuilder("R16_Campus")
    glass = MeshBuilder("R16_Campus_Glass")
    if any(m["id"]==opaque.name for m in scene["custom_meshes"]):
        return
    parts = opaque,glass
    _office(parts,216.,98.,54.,26.,4,1)
    _office(parts,219.,51.,48.,24.,3,2)
    _office(parts,271.,47.,34.,27.,4,3,False)
    _office(parts,290.,148.,48.,24.,5,4,False)
    _terracotta(parts,94.,-62.,1)
    _terracotta(parts,-48.,-60.,-1)
    _materials(scene,root)
    for mb in parts:
        if len(mb.materials_used)>60 or set(mb.materials_used)-scene["materials"].keys():
            raise ValueError(f"Invalid frontage material slots for {mb.name}")
        path = f"meshes/{mb.name}.obj"
        mb.export_obj(root/path)
        scene["custom_meshes"].append(dict(id=mb.name,obj_path=path,category="building",
                                          materials=mb.materials_used,source="generated"))
        scene["props"].append(dict(id=mb.name,mesh_id=mb.name,kind="mesh",category="props",
                                   bearing_deg=90.,position_en_m=[0.,0.,0.],source="generated",
                                   cast_shadow=mb is opaque))
        scene.setdefault("r16_meshes",[]).append(mb.name)
    scene.setdefault("nanite_meshes",[]).append(opaque.name)
