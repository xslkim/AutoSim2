"""Two small, anonymous urban delivery vans on the existing R08 wheel rigs.

The sill pan, wheel wells, projector optics and upholstery share parts with
the R14 fleet. The changing sections above the belt are van-specific.
"""
from math import pi, radians, sin, cos
from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r12_trim import PLATE, COAT
from .a1_r14_bodywork import (
    BLACK, GREY, STEEL, PAINT, TAIL, SATIN, SEAT, PIANO, GLASS, SIDE, LENS,
    AXLE, TRACK, MeshBuilder, _Surface, _lerp, _line, _radius, _smooth,
    share_smooth_vertices,
)


def _livery(scene,root,high):
    """Paint chart in x/z metres. The graphic crosses the sliding-door joint."""
    key = "r18_chalk" if high else "r18_harbour"
    rng = np.random.default_rng(1819 if high else 1829)
    w,h = 1024,512
    def noise(a,b):
        field = rng.normal(size=(b,a)).astype("f")
        return np.asarray(Image.fromarray(field).resize((w,h),Image.Resampling.BICUBIC))
    x = ((np.arange(w,dtype="f")[None,:]+.5)/w-.5)*5.
    z = (1.-(np.arange(h,dtype="f")[:,None]+.5)/h)*2.25
    base,strong,accent = (([222,222,214],[26,109,125],[240,159,47]) if high else
                          ([108,136,156],[226,219,199],[54,76,89]))
    # The two liveries have different break points, one at the B pillar,
    # the other a pair of parallel tapered bands over the rear wheel.
    wave = np.clip((-x-(.32 if high else .73))*1.33,0,1)
    run = z-.808-(.564 if high else .406)*wave*wave*(3.-2.*wave)
    colour = np.zeros((h,w,3),dtype="f")+np.array(base,dtype="f")
    mask = (x> -2.078)&(x<1.03)
    colour[mask&(run>-.019)&(run<.087+.096*wave)] = strong
    colour[mask&(run>-.075)&(run<-.046)] = accent
    if not high:
        colour[mask&(run>.127+.096*wave)&(run<.166+.096*wave)] = strong
    # Slush dries above the rocker. Speckling follows the tyre spray and
    # remains subdued near the door waist to preserve the clear-coat highlight.
    arch = np.sqrt((np.abs(x)-AXLE)**2+(z-_radius(high))**2)
    mud = np.exp(-np.maximum(z-.175,0.)*6.)+.52*np.exp(-((arch-.407)/.099)**2)
    fine = noise(w,h)
    dirt = np.clip((.52+.17*noise(91,23)+.09*noise(517,11)+
                    .16*fine+.59*np.maximum(fine-1.23,0.))*mud,0.,1.)
    rgb = colour*(1.-.239*dirt[...,None]) + 1.34*fine[...,None]
    gloss = np.clip(.239+.012*fine+.313*dirt,.19,.61)
    # The pbr parent binds roughness only together with a tangent-space
    # normal. Slight orange peel above the sill, rougher dried splash below.
    dy, dx = np.gradient(.014*noise(340,192)+.006*fine+.094*dirt)
    normal = np.stack((-dx, -dy, np.ones_like(dx)),axis=2)
    normal = 127.5 + 127.5*normal/np.linalg.norm(normal,axis=2,keepdims=True)
    mat = scene["materials"][key] = dict(scene["materials"]["r12_auto_white"],
        metallic=.242 if high else .407,roughness=.25,specular=.63,
        base_color=[1.,1.,1.],texture_tint_linear=[1.,1.,1.],uv_scale=[1.,1.])
    for suffix,slot,data in (("_rgb","texture_id",rgb),
                             ("_n","normal_texture_id",np.rint(normal)),
                             ("_rough","roughness_texture_id",np.repeat(
                                 (255.*gloss)[...,None],3,axis=2))):
        tex = key+suffix
        path = "textures/"+tex+".png"
        Image.fromarray(np.clip(data,0,255).astype("uint8")).save(root/path,compress_level=2)
        scene["textures"].append(dict(id=tex,path=path,srgb=suffix=="_rgb",source="generated"))
        mat[slot] = tex
    return key


class _Delivery(_Surface):
    def __init__(self,mb,high,style):
        super().__init__(mb,high,style)
        self.h = 1.122 if high else 1.098
        self.front,self.rear = 1.627,-2.337
        self.profile = (
            (self.rear,0.),(-2.321,.413),(-2.299,.662),(-2.28,.729),
            (-2.241,.781),(-2.19,.82),(-2.106,.839),(-1.978,.85),
            (-1.872,.853),(-1.799,.854),(-1.57,.857),(-1.43,.862),
            (-1.4,.864),(-1.352,.866),(-1.049,.869),(-.688,.87),
            (-.366,.87),(-.119,.869),(.045,.864),(.082,.863),
            (.151,.861),(.215,.859),(.281,.857),(.482,.849),
            (.646,.836),(.775,.821),(.871,.794),(.936,.751),
            (1.014,.686),(1.096,.612),(1.185,.516),(1.295,.386),
            (1.376,.292),(1.472,.181),(1.548,.091),(self.front,0.))
        if not high:
            self.profile = tuple((x,h*.922) for x,h in self.profile)

    def deck(self,x):
        return (self.h-.038*max(0.,-x-1.86)**1.36
                -.228*max(0.,x-1.466)**1.62+.003*x*x)

    def rail(self,x,t,d):
        # Outer pressing: gently bowed shoulder, inset rectangular stampings,
        # folded eaves and a small break at the sliding door.
        h = _lerp(x,self.profile)
        c = min(1.,h*3.)
        y = (self.width(x)-.106 + c*(.048*sin(pi*t)-.076*t*t)
             -.021*min(1.,max(0.,(t-.94)/.06))*c)
        if self.rear<x<.15:
            margin = min(x+2.052,.112-x,abs(x+1.4)-.009)
            inset = min(1.,max(0.,margin/.061),max(0.,(t-.108)/.056),
                        max(0.,(.87-t)/.053))
            y -= .021*inset
        return x,d*y,self.deck(x)+t*h

    def crown(self,x,u):
        h = _lerp(x,self.profile)
        _,y,z = self.rail(x,1,1)
        _,_,z0 = self.cap(x,u)
        return x,y*u,z+z0-self.deck(x)+.018*min(1.,h*3.)*(1.-u*u)

    def doors(self,d):
        b = self.b
        # The front door runs up behind the wheel. Sliding door front and
        # aft vertical edges line up across the shoulder and upper skin.
        for t in (-1.4,.151,1.456):
            seam = []
            for f,_ in self.pattern:
                x = t + (.181*f if t<0 else -.215*f if t>1 else .012*f)
                z = self.deck(x)*(1-f)+self.bottom(x)*f
                if z<self.wheel_cut(x):
                    break
                seam.append((x,d*(self.skin(x,z)+.003),z))
            _line(b,PIANO,seam,.0056,5)
        for x in (-.034,.378):
            z = self.h-.142
            y = self.skin(x,z)
            b.oval(PIANO,x,d*y,z,.115,.018,.032,12)
            b.oval(GREY,x,d*(y+.021),z+.007,.094,.022,.021,10)
            b.link(SATIN,(x-.061,d*(y+.04),z+.01),(x+.063,d*(y+.04),z+.01),.005)
        for z,xs,r,m in ((.222,(-.958,-.78,-.39,.06,.515,.784,.946),.031,BLACK),
                         (.29,(-.943,-.48,0.,.643,.939),.011,SATIN),
                         (.947,(-2.075,-1.91,-1.71,-1.49,-1.36),.023,GREY)):
            pts = [(x,d*(self.skin(x,z)+.006),z) for x in xs]
            _line(b,m,pts,r,7)
        # Folding mirrors with indicator lenses, tall enough for the cargo view.
        b.link(PIANO,(1.367,d*.787,self.h+.026),(1.312,d*.96,self.h+.107),.046,.031,9)
        b.oval(PIANO,1.306,d*.993,self.h+.149,.076,.104,.119,12)
        b.oval(PAINT,1.327,d*.993,self.h+.171,.066,.101,.096,10)
        b.oval(LENS,1.247,d*.996,self.h+.147,.021,.087,.102,12)
        b.link(SATIN,(1.398,d*.956,self.h+.13),(1.381,d*1.058,self.h+.13),.008)
        # Rear wheel mud flap.
        b.box(-AXLE-self.arch-.027,d*.798,.11,.034,.202,.212,BLACK)

    def upper(self):
        b = self.b
        xs = [p[0] for p in self.profile]
        cuts = (0.,.057,.108,.164,.29,.55,.817,.87,.925,.94,.979,1.)
        def roof(x):
            return [self.crown(x,u/10) for u in range(10,-11,-1)]
        for x,y in zip(xs,xs[1:]):
            screen = x>=.936
            pair = [roof(x),roof(y)]
            self.mb.add_loft(pair,GLASS if screen else PAINT,closed_v=False)
            if not screen:
                self.mb.add_loft([[(a,c,z-.021) for a,c,z in row] for row in pair],
                                 SEAT,closed_v=False,flip=True)
            for d in (-1,1):
                window = .281<=x<1.548
                for lo,hi in zip(cuts,cuts[1:]):
                    mat = PAINT
                    if window:
                        mat = SIDE if .057<=lo<.925 else PIANO
                    if x==.215 and .057<=lo<.94:
                        mat = PIANO
                    self.mb.add_quad(self.rail(x,lo,d),self.rail(y,lo,d),self.rail(y,hi,d),
                                     self.rail(x,hi,d),mat,flip=d>0)
                b.link(PAINT,self.rail(x,1,d),self.rail(y,1,d),.033 if screen else .022,n=7)
                if window:
                    b.link(PIANO,self.rail(x,.058,d),self.rail(y,.058,d),.014,n=5)
                if x in (-1.4,.151,.281):
                    _line(b,PIANO,[self.rail(x,t,d) for t in cuts],.012 if x==.281 else .006)
        # Twin split cargo doors, upper brake repeater and ribbed roof.
        for u in (-.74,-.42,0.,.42,.74):
            line = [(x,y,z+.005) for x,y,z in
                    (self.crown(x,u) for x in xs if -2.106<=x<=.646)]
            _line(b,PAINT,line,.014,6)
        _line(b,PIANO,[self.crown(x,0.) for x in xs if x<=-2.241],.008)
        _line(b,TAIL,[self.crown(-2.279,u/10.) for u in range(-3,4)],.022,7)
        b.link(PIANO,(-2.364,0.,.631),(-2.364,0.,self.deck(-2.36)+.049),.007)
        b.box(-2.374,.117,.717,.032,.19,.056,PIANO)
        for d in (-1,1):
            line = [self.crown(x,d*.938) for x in xs if x<=-2.241]
            _line(b,PIANO,line,.007)
            for z in (.653,1.405):
                b.box(-2.33,d*.594,z,.065,.106,.049,SATIN)
            line = [self.rail(x,t,d) for x,t in
                    ((-2.327,0.),(-2.317,.424),(-2.305,.712),(-2.292,.872))]
            _line(b,TAIL,line,.041,9)
            _line(b,SATIN,line[1:3],.043,8)
        for x in (.936,self.front):
            _line(b,PIANO,roof(x),.015)
        for d in (-1,1):
            pts = [self.crown(1.59-.013*i,d*.425-.363+.136*i) for i in range(6)]
            pts = [(x+.009,y,z+.014) for x,y,z in pts]
            _line(b,BLACK,pts,.011)
            b.link(GREY,(1.656,.38*d,self.deck(1.656)+.059),pts[3],.011)

    def fitout(self,style):
        # Shift the R14 seats, driver, steering column and instrument cluster
        # together to suit the forward control seating. A cargo bulkhead
        # separates the cab and hides the rear bench from the glass.
        first = len(self.mb._verts)
        self.cabin(style)
        lift = .088 if self.suv else .104
        for i in range(first,len(self.mb._verts)):
            x,y,z = self.mb._verts[i]
            self.mb._verts[i] = (x+.401,y,z+lift)
        self.b.box(.097,0.,.734,.046,1.49,1.113,SEAT)
        self.b.link(PIANO,(.85,0.,self.h+.521+lift),(.878,0.,self.h+.811),.014)
        for d in (-1,1):
            self.b.box(1.397,d*.764,.936,.354,.086,.159,SEAT)
            self.b.link(SATIN,(1.294,d*.712,1.053),(1.428,d*.712,1.064),.012)

    def build(self,style):
        self.shell()
        # The inherited rear footwell box projects into the inside shoulder
        # of the tyre at the original sedan depth. Narrow that box only.
        for i,(x,y,z) in enumerate(self.mb._verts):
            if abs(abs(y)-.7555)<1e-6 and (abs(x-1.1505)<1e-6 or abs(x+1.8865)<1e-6):
                self.mb._verts[i] = (x,y*.872,z)
        self.upper()
        self.fascia()
        self.fitout(style)
        # Project the same enamel map continuously across the panels.
        m = self.mb
        for face in m._faces_by_mat[PAINT]:
            for v,t,_ in face:
                x,y,z = m._verts[v-1]
                m._uvs[t-1] = (.5+x*.2,z/2.25)
        _smooth(m)
        share_smooth_vertices(m)


def finish_van(scene,folder):
    """Swap only actor body bindings, retaining the wheel pivots and motion."""
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    for index,high,style in ((19,True,1),(29,False,2)):
        actor = actors[f"R06_Traffic_{index}"]
        name = f"R18_Delivery_{index}"
        if actor["mesh_id"]==name:
            continue
        wheels = [w for w in scene["r08_wheels"] if w["car"]==actor["id"]]
        if len(wheels)!=4 or any(abs(w["radius_m"]-_radius(high))>.0001 for w in wheels):
            raise ValueError(f"Delivery van {index} wheel rig changed")
        az = radians(actor["bearing_deg"])
        for w in wheels:
            delta = np.subtract(actors[w["id"]]["position_en_m"],actor["position_en_m"])
            u = delta[0]*sin(az)+delta[1]*cos(az)
            d = -delta[0]*cos(az)+delta[1]*sin(az)
            if not np.allclose((abs(u),abs(d),delta[2]),(AXLE,TRACK,w["radius_m"]),atol=.001):
                raise ValueError(f"Unexpected wheel pivot for {w['id']}")
        mb = MeshBuilder(name)
        _Delivery(mb,high,style).build(style)
        if set(mb.materials_used)-scene["materials"].keys() or not (
                {PAINT,PLATE,COAT}<=set(mb.materials_used)):
            raise ValueError(f"Delivery van {index} has invalid material slots")
        path = f"meshes/{name}.obj"
        mb.export_obj(root/path)
        finish = _livery(scene,root,high)
        scene["custom_meshes"].append(dict(id=name,obj_path=path,category="prop",
                                          materials=mb.materials_used,source="generated"))
        actor["mesh_id"] = name
        actor["material_overrides"] = {**actor["material_overrides"],PAINT:finish}
        for k in ("r18_meshes","r09_import_normals"):
            scene.setdefault(k,[]).append(name)
