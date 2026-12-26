"""Static commuter vignettes and traffic for the Rongjing A1 day scene.

Actor coordinates are in metres, X forward, Y left, Z up. Positions in the
layout are estimates. None of these figures depicts an actual individual.
"""
from __future__ import annotations

from math import cos, sin, tau, radians, sqrt
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder

from .roads_streetscape import RJ_ORIGIN, RJ_BRG, HD_BRG, RH_BRG, _line_point

BLACK = "r05_rubber"
HAIR = "foyer_booth_burgundy"
GREY = "metal_dark"
STEEL = "metal_silver_clad"
IVORY = "ped_cloth_light"
INK = "ped_cloth_dark"
SKIN = "ped_cloth_warm"
NAVY = "r05_dock"
RED = "lantern_red"


def _road(s, r):
    return _line_point(RJ_ORIGIN, RJ_BRG, s, r)


class _Part:
    def __init__(self, mb, point, z, bearing, scale=1.0):
        self.mb, self.origin, self.z, self.az = mb, point, z, bearing
        self.s, self.c, self.scale = sin(radians(bearing))*scale, cos(radians(bearing))*scale, scale

    def p(self, x, y, z):
        return (self.origin[0]+self.s*x-self.c*y, self.origin[1]+self.c*x+self.s*y, self.z+z*self.scale)

    def box(self, x, y, z, l, w, h, m):
        a = self.scale
        self.mb.add_box(*self.p(x,y,z), l*a,w*a,h*a,m,bearing_deg=self.az,bottom=True)

    def shell(self, m, rows, n=8, power=.82):
        """Stack horizontal oval or rounded rectangle sections, bottom to top."""
        def q(v):
            return abs(v)**power * (-1 if v < 0 else 1)
        profile=[(q(cos(i*tau/n)),q(sin(i*tau/n))) for i in range(n)]
        rings=[[self.p(x+u*dx,y+v*dy,z) for u,v in profile] for z,x,y,dx,dy in rows]
        self.mb.add_loft(rings,m,cap_start=True,cap_end=True)

    def oval(self, m, x,y,z, dx,dy,dz,n=8):
        self.shell(m,[(z+dz*h,x,y,dx*k,dy*k) for h,k in
                      ((-.95,.32),(-.52,.86),(.18,1),(.76,.67),(.98,.22))],n,1)

    def link(self, m, start,end,r1,r2=None,n=6):
        """Circular tapered section perpendicular to the segment."""
        x,y,z = [b-a for a,b in zip(start,end)]
        length=sqrt(x*x+y*y+z*z)
        x,y,z=x/length,y/length,z/length
        d=sqrt(x*x+y*y)
        u,v=(y/d,-x/d) if d>1e-7 else (1.,0.)
        a,b,c=-v*z,u*z,x*v-y*u
        rings=[]
        for (px,py,pz),r in ((start,r1),(end,r2 or r1)):
            rings.append([self.p(px+r*(u*cos(t)+a*sin(t)),py+r*(v*cos(t)+b*sin(t)),pz+r*c*sin(t))
                          for t in (tau*i/n for i in range(n))])
        self.mb.add_loft(rings,m,cap_start=True,cap_end=True)

    def pad(self, x,y,l,w,h,m):
        ring=[self.p(x+l*cos(i*tau/12),y+w*sin(i*tau/12),h) for i in range(12)]
        for i in range(12):
            self.mb.add_triangle(self.p(x,y,h),ring[i-1],ring[i],m)


def _car(mb, xy, bearing, color, suv=False, near=False, z_ground=.018, opaque=False):
    """Lofted body with true arch cut-outs, tyre beads and a glazed cabin."""
    b=_Part(mb,xy,z_ground,bearing)
    p=b.p
    paint="car_paint_"+color
    lift=.105 if suv else 0.
    h=.915+lift
    b.pad(0,0,2.36,.95,.003,BLACK)
    b.box(0,0,.186,4.32,1.39,.19,GREY)
    # Each transverse section has a changing lower sill to reveal the wheels.
    rows=[(-2.32,.742,.28),(-2.235,.85,.21),(-2.04,.896,.19)]
    for x in (-1.385,1.385):
        rows.extend((x+i,.92,z) for i,z in
                    ((-.418,.181),(-.383,.416),(-.341,.564),(-.248,.667),
                     (-.116,.724),(0,.739),(.116,.724),(.248,.667),(.341,.564),
                     (.383,.416),(.418,.181)))
    rows += [(2.015,.896,.19),(2.235,.842,.203),(2.335,.711,.26)]
    rings=[]
    for x,w,base in rows:
        top=h-.074*max(0.,-x-1.78)-.145*max(0.,x-1.58)
        side=[(w-.071,base),(w-.013,base+.018),(w,base+.060),
              (w-.009,top-.067),(w-.035,top-.025),(w-.109,top+.007)]
        section=side+[(0,top+.032)]+[(-y,z) for y,z in reversed(side)]
        rings.append([p(x,y,z) for y,z in section])
    mb.add_loft(rings,paint,cap_start=True,cap_end=True)

    # Cabin in side elevation. The sloped end panes and side windows are
    # separate, with a visible belt rail, pillars, dashboard and headrests.
    rear=-2.045 if suv else -1.814
    roof=-1.818 if suv else -1.016
    crown=h+(.655 if suv else .556)
    cabin=[(rear,.808,h), (roof,.695,crown-.054),(-.54,.714,crown-.009),
           (.084,.713,crown),(.434,.688,crown-.024),(1.19,.815,h)]
    glass="window_dark_glass" if opaque else "arch_glass_clear"
    for i,((x0,w0,z0),(x1,w1,z1)) in enumerate(zip(cabin,cabin[1:])):
        mat=glass if i in (0,4) else paint
        mb.add_quad(p(x0,-w0,z0),p(x1,-w1,z1),p(x1,w1,z1),p(x0,w0,z0),mat)
    b.box(0,0,h-.073,2.71,1.53,.114,BLACK)
    b.box(.879,0,h+.02,.453,1.49,.068,GREY)
    for d in (-1,1):
        def pt(x,y,z):
            return (x,d*y,z)
        for i,((x0,w0,z0),(x1,w1,z1)) in enumerate(zip(cabin,cabin[1:])):
            bottom0=.81 if i==0 else .829
            bottom1=.815 if i==4 else .829
            mb.add_quad(p(x0,d*bottom0,h),p(x1,d*bottom1,h),
                        p(x1,d*w1,z1),p(x0,d*w0,z0),glass,flip=d==1)
            b.link(STEEL,pt(x0,bottom0,h),pt(x1,bottom1,h),.016)
            b.link(paint,pt(x0,w0,z0),pt(x1,w1,z1),.059 if i==0 else .034)
        b.link(BLACK,pt(-.232,.828,h),pt(-.338,.712,crown),.055)
        b.link(paint,pt(-1.25,.83,h),pt(roof,.695,crown-.054),.067)
        for x in (-.94,.242):
            b.box(x,d*.394,h,.14,.46,.283,INK)
            b.oval(BLACK,x-.031,d*.394,h+.324,.086,.163,.087,6)
        # Concave flashes along the lower sills, handles, door seams and mirrors.
        b.box(0,d*.89,.173,1.935,.048,.061,BLACK)
        for x in (-1.21,-.225,.929):
            z=min(h-.09,.728) if x< -1 else .25
            b.link(GREY,pt(x,.917,z),pt(x,.914,h-.083),.007)
            b.link(GREY,pt(x,.914,h-.083),pt(x,.839,h+.003),.007)
        for x in (-1.006,-.05):
            b.box(x,d*.914,h-.122,.161,.03,.023,STEEL)
        b.link(BLACK,pt(.875,.816,h),pt(.836,.994,h+.069),.029)
        b.oval(paint,.828,d*1.001,h+.083,.079,.113,.056)
        b.box(.755,d*1.001,h+.055,.011,.152,.062,STEEL)
        if suv:
            b.link(STEEL,pt(roof+.18,.573,crown+.035),pt(.264,.573,crown+.055),.023)

        for x in (-1.385,1.385):
            n=20 if near else 12
            def axis(y): return pt(x,y,.342)
            b.link(BLACK,axis(.676),axis(.858),.342,n=n)
            b.link(BLACK,axis(.857),axis(.889),.342,.309,n)
            b.link(STEEL,axis(.888),axis(.898),.232,.228,n)
            b.link(GREY,axis(.897),axis(.901),.203,n=n)
            b.link(STEEL,axis(.899),axis(.915),.073,n=8)
            for j in range(6):
                t=tau*j/6+.18
                b.link(STEEL,pt(x,.909,.342),pt(x+.209*cos(t),.909,.342+.209*sin(t)),.022,.032,4)
            b.pad(x,d*.78,.219,.132,.006,BLACK)
        # Wraparound lenses, amber indicators and stacked reverse lamps.
        for x,w,z,col in ((2.25,.78,h-.187,"white_plaster"),(-2.25,.792,h-.148,RED)):
            tx=2.342 if x>0 else -2.331
            b.link(col,pt(tx,.352,z),pt(x,w,z+.043),.056,.071,8)
            b.link(col,pt(x,w,z+.043),pt(.898*x,.887,z+.059),.068,.022)
            b.link("road_marking_yellow",pt(x,.791,z+.01),pt(x,.84,z+.017),.025)
        if near:
            b.link(GREY,pt(.41,.394,h+.046),pt(.599,.394,h+.16),.03)
    b.box(2.327,0,.307,.027,1.139,.218,BLACK)
    b.box(-2.322,0,.23,.025,1.317,.101,GREY)
    for x in (-2.34,2.35):
        b.box(x,0,.442,.019,.444,.136,"sign_blue")
        b.box(x+.012*(1 if x>0 else -1),0,.49,.008,.321,.021,IVORY)
    b.box(2.342,0,h-.191,.02,.724,.102,BLACK)
    for i in range(3):
        b.box(2.356,0,h-.18+i*.034,.014,.692,.008,STEEL)
    if near:
        b.oval(HAIR,.28,.39,h+.319,.095,.084,.116)
        b.box(.293,.39,h+.045,.19,.387,.19,INK)


def _commuter(mb, s,r, facing, height, coat, style, stride, female):
    """Layered clothes over an articulated stance. Stride is signed half-step in m."""
    a=_Part(mb,_road(s,r),.166,facing,height/1.725)
    hips=.097 if female else .101
    shoulder=.164 if female else .187
    lean=.042 if stride else .006
    phone=style=="phone"
    pack=style=="pack"
    pants=INK if coat in (BLACK,NAVY,HAIR) else BLACK
    shoes=BLACK if coat in (IVORY,SKIN) else IVORY
    for d in (-1,1):
        x=stride*d
        y=hips*d
        # Turn both feet very slightly out. Rear heel is lifted during swing.
        heel=max(0.,-x)*.26
        a.pad(x+.05,y,.171,.075,.002,GREY)
        a.pad(x+.093,y,.099,.058,.003,BLACK)
        a.shell(shoes,[(.006,x+.079+heel,y,.124-heel*.63,.053),
                       (.033,x+.063+heel*.53,y,.137-heel*.46,.058),
                       (.071+heel*.5,x+.045,y,.115,.054),
                       (.112+heel,x+.001,y,.073,.047)],8,.74)
        a.link(pants,(x,y,.069+heel),(x,y,.186+heel),.041)
        knee=.081+x*.42
        a.shell(pants,[(.146+heel,x,y,.067,.058),
                       (.195+heel,x+.007,y,.056,.052),
                       (.347,knee*.54+x*.46-.026,y,.071,.063),
                       (.485,knee,y,.069,.063),
                       (.557,knee-.002,y,.078,.069),
                       (.767,knee*.36,y,.098,.083),
                       (.893,.002,y*.96,.116,.094)])
    hem=.605 if style=="long" else .801
    a.shell(coat,[(hem,-.006,0,.153,.216 if style=="long" else .192),
                  (.886,0,0,.138,.19),(.985,.01,0,.131,.17),
                  (1.13,lean,0,.128,shoulder+.003),
                  (1.285,lean,0,.143,shoulder+.029),
                  (1.393,lean,0,.121,shoulder+.016),
                  (1.448,lean,0,.094,.086)],10)
    # Neck, collar, jacket placket and lapels.
    a.link(SKIN,(lean,0,1.391),(lean+.014,0,1.537),.065,.054)
    collar=INK if coat!=INK else GREY
    a.shell(collar,[(1.409,lean,0,.129,.137),(1.446,lean,0,.121,.113),
                    (1.47,lean,0,.084,.091)])
    a.link(collar,(lean+.147,0,1.286),(.149,0,.88),.009,n=4)
    for d in (-1,1):
        a.link(collar,(lean+.076,d*.089,1.438),(lean+.149,0,1.266),.018,.009)
        shoulder_pt=(lean,d*shoulder,1.342)
        elbow=(lean-.054+stride*d*.33,d*(shoulder+.061),1.073)
        hand=(lean+.047+stride*d*.68,d*(shoulder+.052),.807)
        if phone and d==1:
            elbow=(lean+.08,.227,1.067)
            hand=(lean+.345,.092,1.185)
        if pack and d==-1:
            elbow=(lean+.041,-.238,1.087)
            hand=(lean+.173,-.153,1.291)
        a.oval(coat,*shoulder_pt,.079,.075,.092)
        a.link(coat,shoulder_pt,elbow,.077,.062,8)
        a.oval(coat,*elbow,.062,.061,.067,6)
        cuff=tuple(u*.133+v*.867 for u,v in zip(elbow,hand))
        a.link(coat,elbow,cuff,.063,.049,8)
        a.link(collar,cuff,hand,.047,.039)
        a.oval(SKIN,*hand,.044,.033,.065,6)
        if phone and d==1:
            hx,hy,hz=hand
            a.link(BLACK,(hx-.023,hy,hz-.014),(hx+.018,hy,hz+.116),.038,n=4)
            a.box(hx-.023,hy,hz+.023,.006,.056,.075,NAVY)
        if style=="tote" and d==-1:
            hx,hy,hz=hand
            hy-=.056
            a.shell(IVORY,[(hz-.523,hx,hy,.162,.056),(hz-.468,hx,hy,.18,.07),
                           (hz-.174,hx,hy,.171,.052)],8,.45)
            for side in (-1,1):
                a.link(IVORY,hand,(hx+side*.099,hy,hz-.165),.012)
        if pack:
            for p0,p1 in [((lean-.171,d*.113,1.257),(lean,d*.142,1.442)),
                          ((lean,d*.142,1.442),(lean+.137,d*.107,1.276)),
                          ((lean+.137,d*.107,1.276),(.094,d*.139,1.047)),
                          ((.094,d*.139,1.047),(-.159,d*.151,.974))]:
                a.link(BLACK,p0,p1,.022)
    if pack:
        a.shell(BLACK,[(.868,-.195,0,.054,.117),(.923,-.212,0,.105,.173),
                       (1.213,-.186,0,.096,.158),(1.31,-.149,0,.076,.123),
                       (1.348,-.132,0,.04,.088)],10,.71)
        a.box(-.307,0,.954,.036,.26,.124,INK)
        a.box(-.327,0,1.071,.006,.244,.009,STEEL)
        a.box(-.286,0,1.19,.012,.058,.037,SKIN)
    # Dark hair with a tapered fringe, ears, brow and a small projecting nose.
    fx=lean+(.091 if phone else .033)
    dz=-.036 if phone else 0.
    a.shell(SKIN,[(1.498+dz,fx+.034,0,.054,.041),(1.536+dz,fx+.016,0,.085,.068),
                  (1.601+dz,fx,0,.109,.084),(1.672+dz,fx,0,.099,.078),
                  (1.697+dz,fx-.016,0,.068,.054)],10,1)
    for d in (-1,1):
        a.oval(SKIN,fx-.016,.082*d,1.585+dz,.018,.014,.028,5)
        a.link(HAIR,(fx+.107,.017*d,1.605+dz),(fx+.094,.049*d,1.605+dz),.0045,n=4)
    a.link(SKIN,(fx+.114,0,1.569+dz),(fx+.102,0,1.603+dz),.016,.006)
    a.shell(HAIR,[(1.538+dz,fx-.084,0,.039,.064),(1.619+dz,fx-.044,0,.086,.095),
                  (1.649+dz,fx,0,.12,.098),(1.706+dz,fx-.012,0,.089,.083),
                  (1.731+dz,fx-.023,0,.039,.048)],10,1)
    if female:
        if style in ("tote","long"):
            a.oval(HAIR,fx-.091,0,1.533+dz,.071,.103,.144)
        else:
            a.oval(HAIR,fx-.133,0,1.603+dz,.065,.058,.066)
            a.link(HAIR,(fx-.139,0,1.621+dz),(fx-.182,0,1.416+dz),.038,.021)


# Curbs, island barriers and the trajectory at RJ r=11.85 remain clear.
TRAFFIC=(
    (-86,3.28,"black",0),(-52,3.28,"silver",1),(-90,-6.13,"white",1),
    (-62,-3.28,"blue",0),(38,3.28,"black",0),(84,-6.13,"white",0),
    (106,8.98,"silver",1),(123,6.13,"white",0),(141,3.28,"black",1),
    (136,8.98,"blue",0),(24,-6.13,"silver",0),(104,-3.28,"blue",1),
    (127,-8.98,"silver",0),(150,-3.28,"white",0),(196,6.13,"silver",1),
)

# Road s,r, compass bearing, height, jacket, accessory/coat type, half-step,
# figure variant. The gaps in R05's cycle enclosure are at s=120.7 and 134.5.
PEOPLE=(
    (120.82,16.36,137,1.715,IVORY,"pack",.162,False),
    (129.55,17.96,220,1.631,NAVY,"phone",0,True),
    (135.37,20.37,314,1.794,INK,"pack",-.185,False),
    (140.3,22.01,62,1.678,SKIN,"tote",-.138,True),
    (138.56,21.92,66,1.778,BLACK,"long",.187,False),
    (118.2,21.85,252,1.648,HAIR,"long",.145,True),
    (111.9,26.37,238,1.745,NAVY,"pack",-.19,False),
    (146.61,42.33,146,1.767,IVORY,"pack",.21,False),
    (152.2,35.67,323,1.663,INK,"phone",0,True),
    (142.08,59.33,155,1.728,HAIR,"pack",-.175,False),
    (151.28,57.74,317,1.659,IVORY,"tote",.166,True),
    (138.39,47.32,239,1.75,SKIN,"long",.195,False),
    (141.0,46.86,248,1.623,NAVY,"pack",-.155,True),
    (128.48,69.3,322,1.776,NAVY,"phone",0,False),
    (45.2,17.55,327,1.692,SKIN,"phone",0,True),
    (47.5,17.58,316,1.75,INK,"pack",0,False),
    (-106.6,16.4,334,1.66,IVORY,"long",.168,True),
)


def add_life(mb,r08=False,r14=False):
    """Only static side-street vehicles and commuters belong in the street mesh."""
    _car(mb,_line_point(_road(-128,0),RH_BRG,-28.,5.2),RH_BRG,"white",True,z_ground=.015,opaque=True)
    _car(mb,_line_point(_road(169,0),HD_BRG,38.,-3.7),HD_BRG+180,"silver",False,z_ground=.015,opaque=True)
    if r14:
        return
    for record in PEOPLE:
        if r08 and record[6] != 0:
            continue
        _commuter(mb,*record)


def add_traffic_assets(scene, folder, r08=False, r09=False):
    """Append local +X-forward bodies and a 21s, constant speed lane plan.

    Geometry is in UE centimetres on disk. Translation and velocity are ENU
    metres and metres per second in the IR. Never recenter the shared bodies.
    """
    prototypes = {}
    motions = []
    meshes = scene["custom_meshes"]
    props = scene["props"]
    meshes[:] = [m for m in meshes if not m["id"].startswith(("R06_Car_", "R08_Car_", "R08_Rim_"))]
    props[:] = [a for a in props if not a["id"].startswith(("R06_Traffic_", "R08_Wheel_"))]
    scene.pop("r08_wheels", None)
    if r08:
        from . import a1_r08_cars as cars
        cars.add_materials(scene)
    fleet=TRAFFIC
    if scene.get("r12_loop_s"):
        from . import a1_r12_traffic
        fleet=a1_r12_traffic.TRAFFIC
    for index, (s,r,color,suv) in enumerate(fleet):
        family = "SUV" if suv else "Sedan"
        mesh_id = f"{'R08' if r08 else 'R06'}_Car_{family}_{color}"
        if mesh_id not in prototypes:
            path = f"meshes/{mesh_id}.obj"
            mb = MeshBuilder(mesh_id)
            if r08:
                cars.build_body(mb, color, bool(suv), r09=r09)
            else:
                _car(mb, (0.,0.), 90., color, bool(suv), near=True, z_ground=0.)
            if r09:
                from .a1_r09_environment import share_smooth_vertices
                share_smooth_vertices(mb)
            mb.export_obj(Path(folder)/path)
            meshes.append(dict(id=mesh_id, obj_path=path, category="prop",
                               materials=mb.materials_used, source="generated"))
            prototypes[mesh_id] = path
        actor = f"R06_Traffic_{index:02d}"
        heading = RJ_BRG if r > 0 else RJ_BRG + 180.
        speed = {3.28:7.6, 6.13:6.8, 8.98:5.9}[abs(r)]
        if scene.get("r12_loop_s"):
            speed=a1_r12_traffic.LANES[r][2]
        phi = radians(heading)
        props.append(dict(id=actor, category="props", kind="mesh",
                          position_en_m=[*_road(s,r),.018], size_m=[1.,1.,1.],
                          bearing_deg=heading, pitch_deg=0., roll_deg=0., mesh_id=mesh_id,
                          material="car_paint_"+color, material_overrides={},
                          cast_shadow=True, source="generated", tags=["R06_Traffic"]))
        motions.append(dict(id=actor,velocity_en_mps=[speed*sin(phi),speed*cos(phi)]))
        if scene.get("r12_loop_s"):
            motions[-1]["wrap_s"]=a1_r12_traffic.WRAPS[index][0]
            motions[-1]["lane"]=r
            motions[-1]["start_s"]=s
    scene["r06_traffic"] = motions
    if r08:
        cars.add_wheels(scene, folder, r09=r09)
