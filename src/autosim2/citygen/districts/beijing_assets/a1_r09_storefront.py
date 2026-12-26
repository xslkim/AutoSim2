"""Ground floor of Han's Plaza in Rongjing street coordinates.

The two portals, pale hoarding at the station corner and dark side elevation
follow the street views. The interior fit-outs are scenic, unbranded infill.
All glazing stays single-sided in the existing arch_glass_clear extraction pass.
"""
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point


SILVER = "metal_silver_clad"
STEEL = "igu_spacer_silver"
DARK = "portal_metal_dark"
STONE = "office_facade_warm"
PALE = "office_facade_light"
WOOD = "warm_wood"
BRASS = "wing_room_kiosk_ochre"
STRIP = "foyer_ceiling_warm"
FROST = "glass_frosted_plenum_transom"
SLATE = "office_facade_dark"
FLOOR = "plaza_granite_light"
RED = "lantern_red"
FRONT = 41.45
SIDE = 92.60


def storefront_lights():
    """Optional downlights. Positions are below the soffit, inside the envelope."""
    return [
        dict(position_en_m=[*_line_point(RJ_ORIGIN, RJ_BRG, s, r), 3.62],
             radius_m=radius, kelvin=kelvin, lumens=flux)
        for s,r,radius,kelvin,flux in (
            (34.,43.35,4.4,3700,490), (46.,44.,5.7,4250,850),
            (57.5,43.7,4.7,3600,570), (71.,43.9,5.8,4000,890),
            (90.4,51.4,4.3,3800,510), (90.4,61.2,4.6,4100,590),
            (90.4,70.2,4.5,3700,540), (21.,46.1,4.6,4100,570))]


class _Face:
    """t along the storefront. d is the depth behind the exterior glazing."""

    def __init__(self, mb, xy, bearing, line, side=False):
        self.mb = mb
        self.xy = xy
        self.bearing = bearing + (90 if side else 0)
        self.line = line
        self.side = side

    def at(self, t, d):
        return self.xy(self.line-d,t) if self.side else self.xy(t,self.line+d)

    def box(self, t,d,z,l,w,h,material, underside=False):
        self.mb.add_box(*self.at(t,d),z,l,w,h,material,bearing_deg=self.bearing,
                        bottom=underside,uv_scale_m=2.)

    def drum(self,t,d,z,r1,r2,h,material,n=12, *, top=True,bottom=True):
        self.mb.add_cylinder(*self.at(t,d),z,r1,r2,h,material,segments=n,
                             cap_top=top,cap_bottom=bottom)

    def pane(self, a,b,lo,hi,depth=0.):
        points=[(*self.at(t,depth),z) for t,z in ((a,lo),(b,lo),(b,hi),(a,hi))]
        self.mb.add_quad(*points,"arch_glass_clear",uvs=((0,0),(1,0),(1,1),(0,1)),flip=True)

    def glazing(self, a,b,count,doors=False,side_light=False):
        """Separate door leaves, header glazing, hardware and manifestation bands."""
        box = self.box
        span = b-a
        c = .5*(a+b)
        top = 3.52 if doors or side_light else 3.81
        split = 2.66 if doors or side_light else 3.16
        step = span/count
        box(c,0,.18,span,.14,.068 if doors else .235,STEEL)
        box(c,0,split-.035,span,.13,.07,DARK)
        box(c,0,top,span,.155,.065,STEEL)
        for i in range(count+1):
            x = a+i*step
            if not side_light or 0 < i < count:
                box(x,.027,.19,.066,.122,top-.19,DARK)
                box(x,-.045,.24,.032,.026,top-.24,STEEL)
            if not i:
                continue
            left,right = x-step+.031,x-.031
            m = .5*(left+right)
            self.pane(left,right,split+.035,top)
            self.pane(left,right,.248 if doors else .415,split-.035)
            if doors:
                box(m,-.019,.25,step-.08,.036,.102,STEEL)
                box(m,-.024,2.531,step-.08,.056,.079,SILVER)
                box(m,-.018,1.292,step-.09,.01,.064,PALE)
                pull = x-.138 if i%2 else x-step+.138
                self.drum(pull,-.121,.785,.022,.022,1.145,SILVER,8)
                for z in (.91,1.77):
                    box(pull,-.064,z,.035,.122,.032,STEEL)
                box(m,-.046,2.5,.285,.078,.075,DARK)
            else:
                box(m,-.012,.403,step-.094,.082,.032,SILVER)

    def bay(self,a,b,depth,style):
        """Contiguous display room with a lit soffit and a recessed back wall."""
        box = self.box
        c = .5*(a+b)
        width = b-a
        box(c,depth-.082,.18,width,.156,3.9,STONE if style==1 else PALE)
        box(c,depth-.18,.18,width,.098,.175,SLATE)
        box(c,depth*.5-.1,3.975,width,depth+.25,.15,STONE,True)
        box(c,-.043,3.813,width,.192,.213,SLATE)
        for t in (a+.135,b-.135):
            box(t,depth*.5,.18,.262,depth,3.83,STONE)
            box(t,-.065,.18,.248,.225,3.85,STEEL)
            box(t,-.19,.18,.268,.045,.312,DARK)
        for z in (.48,3.45):
            box(c,depth-.22,z,width-.54,.14,.05,BRASS)
        for d in (.75,depth-.76):
            box(c,d,3.912,width-.49,.16,.065,DARK,True)
            for s in (-1,1):
                box(c+s*.22*width,d,3.894,width*.29,.067,.022,STRIP,True)
        self.glazing(a+.26,b-.26,max(3,round((width-.52)/1.44)))
        if style==1:
            self.cafe(c,width,depth)
        else:
            self.showcase(c,width,depth,style)

    def cafe(self,c,width,depth):
        """Two-seat tables, pendant lights and a wall banquette."""
        box = self.box
        box(c,depth-.57,.18,width-.68,.68,.44,WOOD)
        box(c,depth-.42,.62,width-.74,.32,.71,"ped_cloth_warm")
        box(c,depth-.73,.62,width-.74,.41,.118,STONE)
        for i in range(3):
            x = c+(i-1)*width*.293
            d = 1.53+.41*(i%2)
            self.drum(x,d,.18,.292,.24,.048,DARK)
            self.drum(x,d,.228,.05,.05,.63,STEEL,8)
            self.drum(x,d,.858,.431,.441,.073,WOOD,16)
            self.drum(x,d,.931,.079,.052,.183,PALE)
            self.drum(x,d,2.779,.012,.012,1.201,DARK,6)
            self.drum(x,d,2.52,.243,.065,.27,BRASS)
            self.drum(x,d,2.5,.202,.202,.023,STRIP)
            for sign in (-1,1):
                seat = x+sign*.61
                self.drum(seat,d,.18,.18,.105,.413,SLATE,8)
                self.drum(seat,d,.593,.228,.22,.091,STONE)
                box(seat+sign*.151,d,.68,.069,.362,.334,WOOD)
            for j in range(-2,3):
                box(x+j*.16,depth-.199,1.36,.049,.067,1.8,WOOD)

    def showcase(self,c,width,depth,style):
        """Recessed shelving behind low islands with three heights of ceramics."""
        box = self.box
        colors = (STONE,"ped_cloth_warm",BRASS,"curtain_wall_silver",PALE,WOOD)
        for k in (-1,1):
            x = c+k*width*.225
            box(x,depth-.27,.36,width*.396,.15,2.88,WOOD if style else SLATE)
            for j in range(4):
                z = .552+j*.619
                box(x,depth-.496,z,width*.396,.43,.056,STEEL if style else WOOD)
                box(x,depth-.697,z-.026,width*.376,.024,.027,STRIP,True)
                for i in range(5):
                    t = x+(i-2)*width*.064
                    h = .17+.09*((i+j*2+k+style)%4)
                    box(t,depth-.509,z+.056,.223+.04*(i%2),.216,h,colors[(i+2*j+k)%6])
        for j in range(3):
            x = c+width*(j-1)*.235
            d = 1.02 if j!=1 else 1.59
            height = (.67,1.11,.846)[(j+style)%3]
            box(x,d,.18,width*.153,.679,.112,DARK)
            box(x,d,.292,width*.158,.73,height,STONE if style else WOOD)
            box(x,d,.292+height,width*.166,.771,.042,SILVER)
            for i in (-1,1):
                t = x+i*.187
                z = .334+height
                h = .218+.07*((i+j)%3)
                m = colors[(i+2*j+style)%6]
                self.drum(t,d,z,.105,.145,.105,m,10,top=False)
                self.drum(t,d,z+.105,.145,.059,h,m,10,top=False,bottom=False)
                self.drum(t,d,z+.105+h,.059,.064,.072,m,10,bottom=False)

    def portal(self, c,width,red=False,r10=False):
        """Two distinct entrances. Canopy supports fall outside the paired leaves."""
        box = self.box
        frame = RED if red else SILVER
        lip = -1.86 if red else -2.61
        offset = width*.5
        half = 5.21 if red else 4.52
        box(c,lip*.5,3.624,width,-lip+.44,.862 if red else .284,frame,True)
        box(c,lip*.5,3.585,width-.65,-lip+.11,.047,DARK,True)
        box(c,lip-.171,3.553,width-1.65,.063,.042,STRIP,True)
        box(c,lip-.215,3.636,width-.026,.028,.037,STEEL)
        box(c,lip-.213,4.433 if red else 3.85,width-.026,.031,.029,STEEL)
        for i in range(1,11):
            t = c+width*(i/11-.5)
            box(t,lip-.222,3.68,.011,.017,.736 if red else .164,SLATE)
            box(t,lip*.5,3.541,.073,-lip*.74,.048,STEEL,True)
        box(c,.059,3.555,width,.179,.565,SLATE)
        box(c,.36,.18,half*2,.98,.021,"stone_paving_flagstone")
        self.glazing(c-half,c+half,8,True)
        for k in (-1,1):
            t = c+k*(offset-.451)
            box(t,lip*.41,.18,.854,-lip+.121,3.451,frame)
            box(t,lip*.41,.18,.876,-lip+.148,.214,STEEL)
            box(t-k*.431,lip*.35,.395,.035,-lip*.7,3.175,SLATE)
            box(c+k*offset,2.73,.18,.16,5.46,3.839,STONE)
            ends = sorted([c+k*half,c+k*(offset-.862)])
            self.glazing(*ends,2,side_light=True)
            box(c+k*(half+.65),.572,.18,.895,.286,2.75,DARK)
            box(c+k*(half+.65),.415,.392,.78,.044,2.39,FROST)
            for d in (1.18,3.93):
                self.drum(c+k*(half-.162),d,.18,.236,.236,3.8,STEEL,14)
                self.drum(c+k*(half-.162),d,.18,.267,.267,.219,SLATE,14)
        if r10:
            from .a1_r10_lobby import add_lobby
            return add_lobby(self,c,width,red)
        # Long sight lines past the outer leaves end in a second set of doors.
        box(c,2.79,3.973,width,5.62,.147,PALE,True)
        box(c,5.422,.18,width,.17,3.8,SLATE)
        box(c,5.29,.18,7.92,.083,2.93,FROST)
        for j in range(-3,4):
            box(c+j*1.282,5.21,.18,.084,.127,2.98,DARK)
        for d in (.56,1.83,3.1,4.37):
            box(c,d,3.91,half*2,.235,.067,SLATE,True)
            box(c,d,3.884,half*1.84,.114,.03,STRIP,True)
        for j in range(-2,3):
            box(c+j*1.53,2.72,.18,.031,5.31,.011,STEEL)
        box(c,1.88,.18,half*1.72,1.19,.031,"stone_paving_flagstone")

    def wrap(self,a,b,door=False):
        """Pale modular temporary lining visible at the station-facing corner."""
        box = self.box
        width = b-a
        c = .5*(a+b)
        box(c,.12,.18,width,.205,3.96,SLATE)
        n = round(width/1.284)
        for i in range(n):
            x = a+(i+.5)*width/n
            gap = door and abs(x-c)<1.38
            base = 2.86 if gap else .31
            box(x,-.009,base,width/n-.017,.087,3.955-base,PALE)
            if gap:
                box(x,-.017,.206,width/n-.074,.06,2.55,"curtain_wall_silver")
                box(x,-.054,.26,.047,.033,2.49,SILVER)
            else:
                for j in range(4):
                    box(x,-.057,.83+j*.78,.222,.012,.058,STEEL)
        box(c,-.069,.18,width,.097,.12,STEEL)
        if door:
            box(c,-.414,2.763,3.09,.841,.112,SLATE,True)
            box(c,-.782,2.746,2.91,.07,.032,STRIP,True)


def add_storefront(mb,xy,bearing,r10=False):
    """Build the replacement first floor. R07 supplies the slabs and forecourt."""
    front = _Face(mb,xy,bearing,FRONT)
    side = _Face(mb,xy,bearing,SIDE,True)
    link = _Face(mb,xy,bearing,43.80)
    box = front.box
    # The opaque core starts behind the showrooms. Keep an apron on each side.
    if r10:
        from .a1_r10_lobby import add_core
        add_core(front)
    else:
        box(58.43,20.275,.02,57.54,29.45,4.603,"station_body_grey")
    box(61.,17.348,.011,63.60,35.91,.169,FLOOR)
    box(29.54,2.75,.18,.22,5.62,3.95,SLATE)
    box(29.255,7.15,.18,.50,9.59,4.14,STEEL)
    box(61.01,-.021,4.118,63.49,.644,.527,SLATE,True)
    box(61.01,-.355,4.501,63.51,.068,.086,SILVER,True)
    for x in (29.53,38.96,53.04,62.20,79.8,92.52):
        box(x,-.118,.18,.233,.425,3.95,STEEL)
        box(x,-.119,.18,.251,.439,.27,DARK)
    front.bay(29.65,39.,5.55,1)
    front.portal(46.,14.,r10=r10)
    front.bay(53.,62.2,5.55,2)
    front.portal(71.,17.6,red=True,r10=r10)
    front.wrap(79.8,SIDE,True)

    side.box(59.08,-.012,4.121,35.62,.652,.521,SLATE,True)
    side.box(59.08,-.351,4.501,35.62,.057,.086,SILVER,True)
    side.wrap(FRONT,47.)
    side.bay(47.,55.8,5.4,0)
    side.bay(55.8,65.7,5.4,1)
    side.bay(65.7,74.9,5.4,2)
    side.wrap(74.9,76.45)
    side.box(76.349,2.71,.18,.2,5.42,4.46,SLATE)
    for i in range(8):
        y = 43.+4.55*i
        side.box(y,-.38,.18,.435,.529,3.96,STEEL)
        side.box(y,-.384,.18,.462,.557,.271,DARK)
        side.box(y,-.652,.45,.213,.035,3.619,SILVER)

    # Recessed continuation under the lower glazed wing to the southwest.
    link.box(20.3,7.1,.022,17.39,4.96,4.30,SLATE)
    link.box(20.3,2.35,.012,17.5,5.16,.168,FLOOR)
    link.box(20.3,.024,4.12,17.42,.33,.182,SLATE,True)
    link.bay(11.60,20.55,4.62,2)
    link.bay(20.55,29.,4.62,1)
    for t in (11.65,28.94):
        link.box(t,2.34,.18,.103,4.72,3.955,SLATE)
