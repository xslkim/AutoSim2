"""R14 traffic bodies. All positions are local metres, +X forward, +Y left.

The wheel wells clip a continuous height-dependent surface. They do not
rescale the door/fender cross-section. The cabin is open behind the cowl.
"""
from math import exp, sin, cos, pi, sqrt
from pathlib import Path

from .a1_r06_life import BLACK, GREY, STEEL, _Part, MeshBuilder
from .a1_r08_cars import AXLE, TRACK, _radius, GLASS, LED, TAIL
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r12_trim import LENS, PAINT, SATIN, TRIM, _plates, _driver


TINT = "r14_smoke"
SIDE = "r14_side"
PIANO = "r14_piano"
SEAT = "r14_hide"


def _lerp(x, points):
    for (a,y),(b,z) in zip(points,points[1:]):
        if x <= b:
            return y+(z-y)*max(0.,(x-a)/(b-a))
    return points[-1][1]


def _line(b,mat,points,r,n=5):
    for p,q in zip(points,points[1:]):
        b.link(mat,p,q,r,n=n)


class _Surface:
    # Relative height down from the shoulder and inset from maximum width.
    pattern = ((0,.106),(.018,.073),(.046,.041),(.086,.016),(.138,.003),
               (.161,0.),(.175,.003),(.197,.011),(.251,.013),(.36,.014),
               (.49,.022),(.606,.042),(.659,.053),(.687,.054),(.755,.037),
               (.819,.029),(.894,.034),(.955,.047),(1.,.092))

    def __init__(self,mb,suv,style):
        self.mb = mb
        self.b = _Part(mb,(0.,0.),0.,90.)
        self.suv = suv
        self.sport = style==2
        self.h = 1.012 if suv else .906
        self.r = _radius(suv)
        self.arch = self.r+.047
        self.rear = -2.104 if suv else -1.904
        self.front = 1.128

    def deck(self,x):
        a = abs(x)
        return (self.h+.034*exp(-((x+1.49)/.74)**2)
                + .026*exp(-((x-1.34)/.53)**2) - .194*max(0.,x-1.21)**1.45/1.21
                - .107*max(0.,-x-1.79)**1.4 + .009*a*a/4)

    def width(self,x):
        end = 2.35 if x>0 else 2.36
        return (.906 + .033*exp(-((abs(x)-AXLE)/.405)**2)
                - .315*max(0.,(abs(x)-end+.61)/.61)**5.82)

    def bottom(self,x):
        return .167+.114*max(0.,(abs(x)-1.81)/.55)**2

    def wheel_cut(self,x):
        dx = abs(abs(x)-AXLE)
        return self.r+sqrt(max(0.,self.arch**2-dx**2)) if dx<=self.arch+1e-8 else self.bottom(x)

    def skin(self,x,z):
        k = (self.deck(x)-z)/(self.deck(x)-self.bottom(x))
        # A concave swage turns up at the rear door and fades into the arch.
        blend = exp(-((abs(x)-AXLE)/.58)**2)
        scoop = _lerp(k,self.pattern)
        relief = (.015*exp(-((k-.67)/.18)**2)*blend +
                  .013*exp(-((k-.76-.088*x)/.075)**2)*max(0.,1-abs(x)))
        return self.width(x)-scoop+relief

    def cap(self,x,u):
        # u = 1 at the outer edge of the hood, 0 at the centreline.
        z = self.deck(x)
        y = self.width(x)-.106
        growth = max(0.,min(1.,(x-1.05)*3.3))
        rib = .027*exp(-((abs(u)-(.72-.12*growth))/.104)**2)*growth
        return x,y*u,z+.048*(1-u*u)+rib

    def shell(self):
        r,a = self.r,self.arch
        cols = [-2.36,-2.353,-2.337,-2.307,-2.263,-2.205,-2.14,-2.05,-1.977,
                self.rear,-.86,-.714,-.57,-.41,-.24,-.09,.13,.345,.54,.72,.86,
                self.front,1.942,2.02,2.11,2.185,2.252,2.298,2.328,2.344,2.35]
        for xc in (-AXLE,AXLE):
            cols += [xc-a-.009,xc+a+.009]
            cols += [xc-a*cos(pi*i/22) for i in range(23)]
        cols = sorted(set(cols))
        rings = []
        for x in cols:
            z = self.deck(x)
            low = self.wheel_cut(x)
            heights = [max(low,z-(z-self.bottom(x))*k) for k,_ in reversed(self.pattern)]
            side = [(x,self.skin(x,h),h) for h in heights]
            # Follow the inner arch down to the undertray. No painted floor
            # spans the passenger compartment at belt height.
            bottom = [(x,.64,.174),(x,.654,low-.013),(x,self.skin(x,low)-.036,low-.011)]
            rings.append(bottom+side)
        for d in (-1,1):
            self.mb.add_loft([[(x,y*d,z) for x,y,z in row] for row in rings],
                             PAINT,closed_v=False,flip=d<0)
        def hood(x):
            return [self.cap(x,i/10) for i in range(10,-11,-1)]
        for sign in (-1,1):
            sections = [hood(x) for x in cols if (x>=self.front if sign>0 else x<=self.rear)]
            self.mb.add_loft(sections,PAINT,closed_v=False)
            row = rings[-1] if sign>0 else rings[0]
            # Radius the nose and tail around the badge and plate pockets.
            perimeter = row[3:]+hood(row[0][0])[1:-1]+[(x,-y,z) for x,y,z in reversed(row[3:])]
            center = self.h-.374
            end = [[(x+sign*dx,y*f,center+(z-center)*g) for x,y,z in perimeter]
                   for dx,f,g in ((0.,1.,1.),(.005,.982,.962),(.007,.943,.914))]
            self.mb.add_loft(end,PAINT,cap_end=True,flip=sign<0)
        b = self.b
        b.pad(0,0,2.226,.89,.003,BLACK)
        b.box(0,0,.158,4.35,1.326,.36,BLACK)
        b.box(-.368,0,.495,3.037,1.511,self.h-.694,BLACK)
        for d in (-1,1):
            self.wells(d)
            self.doors(d)
            # Tight panel gaps converge toward the grille. Sample the same
            # ridges as the hood, including the rounded nose.
            line = [self.cap(x,d*.8) for x in cols if self.front<=x<=2.307]
            _line(b,GREY,[(x,y,z+.002) for x,y,z in line],.0039)
        _line(b,PIANO,[(x,y,z+.006) for x,y,z in hood(self.front)],.01)

    def wells(self,d):
        b,r,a = self.b,self.r,self.arch
        for xc in (-AXLE,AXLE):
            b.pad(xc,d*TRACK,.187,.124,.005,BLACK)
            def point(t,widen,offset):
                x,z = xc-(a+widen)*cos(t),r+(a+widen)*sin(t)
                return (x,d*(self.skin(x,z)+offset),z)
            rings = []
            for i in range(23):
                t = pi*i/22
                rings.append([point(t,-.008,-.062),point(t,-.009,.003),
                              point(t,.002,.009),point(t,.029 if self.suv else .014,.004)])
            for index in (0,-1):
                ring = [(x,y,.191) for x,y,z in rings[index]]
                rings.insert(0,ring) if index==0 else rings.append(ring)
            self.mb.add_loft(rings,BLACK if self.suv else PAINT,closed_v=False,flip=d<0)

    def doors(self,d):
        b = self.b
        for t in (-1.189,-.191,.927):
            line = []
            for k,_ in self.pattern:
                x = t-.028*sin(pi*k)+(.261*max(0.,k-.26) if t<-1 else 0.)
                z = self.deck(x)*(1-k)+self.bottom(x)*k
                if z<self.wheel_cut(x)-.001:
                    break
                line.append((x,d*(self.skin(x,z)+.003),z))
            _line(b,PIANO,line,.0048,4)
        for x in (-1.013,-.016):
            z = self.deck(x)-.179
            y = self.skin(x,z)
            b.oval(PIANO,x,d*(y+.001),z,.106,.009,.023,10)
            b.oval(PAINT,x,d*(y+.009),z+.006,.094,.019,.016,10)
            b.link(SATIN,(x-.073,d*(y+.024),z+.009),(x+.073,d*(y+.024),z+.009),.005)
        # Tapered rocker panel and brushed sill protector.
        rings = []
        for x in (-.963,-.901,-.43,.05,.62,.924,.962):
            w = self.skin(x,.254)
            rings.append([(x,d*y,z) for y,z in ((.776,.165),(w+.012,.184),
                          (w+.018,.214),(w+.003,.268),(.794,.254))])
        self.mb.add_loft(rings,BLACK if self.suv else PIANO,cap_start=True,cap_end=True,flip=d<0)
        _line(b,SATIN,[(x,d*(self.skin(x,.254)+.017),.215+.017*(x+.1)**2)
                       for x in (-.92,-.44,.04,.54,.926)],.008)
        if d<0:
            pts = []
            for i in range(21):
                t = pi*i/10
                x,z = -1.824+.092*cos(t),self.h-.165+.074*sin(t)
                pts.append((x,d*(self.skin(x,z)+.004),z))
            _line(b,GREY,pts,.0036,4)
        # Floating mirror foot, black lower shell, painted cap and turn repeater.
        b.link(PIANO,(.816,d*.789,self.h+.011),(.785,d*.956,self.h+.079),.034,.026,9)
        b.oval(PIANO,.775,d*.978,self.h+.085,.099,.119,.064,12)
        b.oval(PAINT,.783,d*.978,self.h+.101,.101,.118,.056,12)
        b.oval(LENS,.697,d*.985,self.h+.083,.023,.091,.043,10)
        b.link(SATIN,(.879,d*.942,self.h+.088),(.866,d*1.039,self.h+.091),.007)
        b.link(SATIN,(.866,d*1.039,self.h+.091),(.832,d*1.081,self.h+.088),.007)

    def roof(self):
        b = self.b
        # Glasshouse curvature is independent of wheel cutouts. The tapered
        # rear quarter rises into the hatch, not a rectangular cargo window.
        if self.suv:
            rise = [(self.rear,0.),(-2.014,.145),(-1.887,.312),(-1.765,.441),
                    (-1.648,.514),(-1.54,.551),(-1.423,.57),(-1.253,.584),
                    (-1.187,.59),(-.893,.604),(-.574,.602),(-.329,.597)]
            if self.sport:
                rise = [(x,v*(1-.37*max(0.,min(1.,(-x-.6)/1.28))**1.6)) for x,v in rise]
        else:
            rise = [(self.rear,0.),(-1.774,.062),(-1.57,.162),(-1.373,.258),
                    (-1.251,.315),(-1.13,.371),(-1.,.42),(-.843,.464),
                    (-.676,.493),(-.505,.516),(-.329,.526)]
        rise += [(-.234,.592),(-.163,.586),(.017,.572),(.168,.543),(.296,.508),
                 (.408,.463),(.514,.413),(.636,.342),(.806,.235),(.961,.128),
                 (1.04,.069),(self.front,0.)]
        if not self.suv:
            rise = [(x,z*.887 if x>-.329 else z) for x,z in rise]
        rings = []
        edges = []
        for x,height in rise:
            sill = self.deck(x)
            base = self.width(x)-.106
            narrow = .277*height+.039*max(0.,-x-1.0)*min(1.,height*3)
            width = base-narrow
            crown = .048+.026*min(1.,height*3)
            rings.append([(x,width*i/10,sill+height+crown*(1-(i/10)**2))
                          for i in range(10,-11,-1)])
            edges.append((x,height,sill,base,width))
        rear_cut = -1.648 if self.suv and not self.sport else (-1.253 if self.suv else -.843)
        quarter = -1.765 if self.suv and not self.sport else (-1.423 if self.suv else -1.373)
        for i,((x,h,z,y,w),(u,k,t,v,q)) in enumerate(zip(edges,edges[1:])):
            windshield = x>=.408
            hatch = x<rear_cut
            self.mb.add_loft(rings[i:i+2],GLASS if windshield else TINT if hatch else PAINT,closed_v=False)
            if not windshield and not hatch:
                self.mb.add_loft([[(a,b,c-.019) for a,b,c in row] for row in rings[i:i+2]],
                                 SEAT,closed_v=False,flip=True)
            for d in (-1,1):
                def section(row):
                    a,height,sill,base,width = row
                    lift = (.011+.136*max(0.,-a-.463)**1.6)*(.79 if self.suv else 1.)
                    z0 = min(lift,.91*height)
                    z1 = max(z0,height-.042)
                    def p(dz):
                        f = dz/max(.0001,height)
                        g = (dz-z0)/max(.00001,z1-z0) if z0<dz<=z1 else 0.
                        dx = 0.
                        if a==quarter:
                            dx = (.094 if self.suv else .085)*g
                        elif a in (-.234,-.163):
                            dx = -.044*g
                        elif a in (-1.253,-1.187):
                            dx = .055*g
                        return a+dx,d*(base+(width-base)*f+.012*sin(pi*f)),sill+dz
                    return [p(j) for j in (0.,z0,z0+.48*(z1-z0),z1,height)]
                r,s = section(edges[i]),section(edges[i+1])
                end = x<quarter
                divider = x==-.234 or (self.suv and x==-1.253)
                glass = TINT if x<-.234 else SIDE
                middle = PAINT if end else PIANO if divider else glass
                for j,mat in enumerate((PAINT,middle,middle,PAINT if end else PIANO)):
                    self.mb.add_quad(r[j],s[j],s[j+1],r[j+1],mat,flip=d>0)
                if not end:
                    b.link(SATIN,r[1],s[1],.009,n=5)
                if x==quarter:
                    _line(b,PIANO,r[1:4],.016)
                b.link(PAINT,r[0],s[0],.012,n=5)
                b.link(PAINT,r[-1],s[-1],.025 if windshield else .022,n=7)
                if not end and x<.806:
                    b.link(SATIN,r[3],s[3],.006,n=4)
                if self.suv and not self.sport and -1.54<=x<.168:
                    p,c = rings[i][2],rings[i+1][2]
                    b.link(SATIN,(x,d*p[1],p[2]+.033),(u,d*c[1],c[2]+.033),.014,n=6)
                    if x in (-1.54,-.234,.017):
                        b.link(BLACK,(x,d*p[1],p[2]),(x,d*p[1],p[2]+.033),.022)
        for ix in (0,-1,next(i for i,(x,z) in enumerate(rise) if x==.408),
                   next(i for i,(x,z) in enumerate(rise) if x==rear_cut)):
            _line(b,PIANO,rings[ix],.014,n=5)
        if self.suv:
            j = next(i for i,(x,z) in enumerate(rise) if x==rear_cut)
            edge = rings[j]
            self.mb.add_loft([[(x+dx,y*.974,z+dz) for x,y,z in edge]
                              for dx,dz in ((-.184,.017),(-.144,.041),(.022,.007))],
                             PAINT,closed_v=False)
            b.link(TAIL,(rear_cut-.176,-.207,edge[10][2]+.015),
                   (rear_cut-.176,.207,edge[10][2]+.015),.009)
        for d in (-1,1):
            line = []
            for i in range(6):
                x,y = 1.082-.013*i,.32*d-.31+.121*i
                rise_z = _lerp(x,rise)
                width = self.width(x)-.106-.277*rise_z
                line.append((x,y,self.deck(x)+rise_z+.009+(.048+.078*rise_z)*(1-(y/width)**2)))
            _line(b,BLACK,line,.009)
            b.link(GREY,(1.112,.34*d,self.h+.081),line[3],.008)

    def fascia(self):
        h,b = self.h,self.b
        # Retain the twin projectors and the R12 front and rear light paths.
        for d in (-1,1):
            def p(x,y,z):
                return (x,d*y,z)
            for end,lens,z in ((1,LED,h-.289),(-1,TAIL,h-.156)):
                lamp = [p(end*x,y,z+dz) for x,y,dz in
                        ((2.35,.323,0),(2.343,.594,.007),(2.294,.744,.034),
                         (2.173,.853,.069),(2.022,.904,.103))]
                for j,(a,c) in enumerate(zip(lamp,lamp[1:])):
                    b.link(BLACK if end>0 else TAIL,a,c,.052,.052 if j<3 else .014,9)
                    def strip(q):
                        x,y,t = q
                        return x+.034*end,y+d*.027,t+.032
                    b.link(lens,strip(a),strip(c),.016,.016 if j<3 else .007,6)
            for j in range(2):
                x,y,z = 2.403-.002*j,.414+.09*j,h-.298
                b.link(SATIN,p(x-.014,y,z),p(x+.002,y,z),.039,.036,14)
                b.link(LENS,p(x+.002,y,z),p(x+.006,y,z),.03,.026,14)
                b.oval(LED,x+.005,d*y,z,.007,.016,.014,10)
            _line(b,SATIN,[p(2.397,.349,h-.333),p(2.388,.58,h-.328),
                           p(2.326,.758,h-.293),p(2.191,.877,h-.252)],.006)
            b.link(TAIL,p(-2.336,.517,.329),p(-2.283,.779,.366),.019)
            b.link(STEEL,p(-2.399,.36,h-.169),p(-2.394,.483,h-.167),.012,n=6)
            b.link(BLACK,p(-2.361,0,.29),p(-2.335,.57,.275),.053,.055,10)
            b.link(BLACK,p(-2.335,.57,.275),p(-2.184,.842,.249),.055,.029,10)
            b.link(SATIN,p(-2.304,.625,.252),p(-2.381,.625,.252),.054,.05,14)
            b.link(BLACK,p(-2.378,.625,.252),p(-2.384,.625,.252),.041,n=14)
            # Lower brake ducts follow the taper into the bumper skin.
            duct = [p(2.369,.522,.274),p(2.274,.779,.278),
                    p(2.269,.794,.482),p(2.34,.634,.443)]
            self.mb.add_quad(*duct,BLACK,flip=d<0)
            _line(b,SATIN,duct+[duct[0]],.008)
            for j in range(3):
                b.link(GREY,p(2.356-.007*j,.594+.022*j,.309+.045*j),
                       p(2.294,.772,.307+.047*j),.01)
            b.link(LED,p(2.343,.603,.431),p(2.309,.69,.422),.012)
            chin = [p(2.366,0,.273),p(2.363,.498,.261),
                    p(2.275,.771,.243),p(2.154,.852,.23),p(1.96,.898,.221)]
            _line(b,PIANO,chin,.033,8)
            _line(b,SATIN,[(x+.019,y,z+.026) for x,y,z in chin],.009)
            _line(b,GREY,[p(-2.366,.55,h-.237),p(-2.367,.509,.416),
                         p(-2.366,.449,.39),p(-2.366,0,.39)],.004)
        b.link(TAIL,(-2.372,-.48,h-.156),(-2.372,.48,h-.156),.014)
        b.box(-2.37,0,.612,.018,.371,.028,SATIN)
        b.box(-2.381,0,.615,.013,.144,.015,BLACK)
        # Curved trapezoid grille. Upper pattern varies with the trim package.
        for z0,z1,w0,w1 in ((.292,.518,.532,.438),(.563,h-.223,.273,.375)):
            edge = [(2.36,y,z) for y,z in ((-w0,z0),(w0,z0),(w1,z1),(-w1,z1))]
            self.mb.add_quad(*edge,BLACK)
            _line(b,SATIN if self.suv else PIANO,edge+[edge[0]],.011)
            for j in range(-9,10):
                u = j/10
                x = 2.368+.012*(1-u*u)
                if z0<.5 or self.sport:
                    b.link(GREY,(x,w0*u,z0),(x,w1*u,z1),.006,n=4)
                else:
                    b.link(SATIN,(x,w0*u,z0),(x,w1*u,z1),.008,.005,5)
            count = 3 if z0>.5 else 6
            for j in range(1,count):
                a = j/count
                w = w0*(1-a)+w1*a
                z = z0+(z1-z0)*a
                _line(b,PIANO if self.suv else GREY,
                      [(2.37+.013*(1-k*k),w*k,z) for k in (-1,-.54,0,.54,1)],.008)
        b.oval(BLACK,2.38,0,h-.257,.015,.056,.056,14)
        b.oval(SATIN,2.389,0,h-.257,.011,.049,.048,14)
        b.oval(PIANO,2.396,0,h-.257,.007,.041,.041,14)
        for d in (-1,1):
            b.link(STEEL,(2.405,0,h-.232),(2.405,d*.03,h-.268),.006,n=5)
        for x in (-2.374,2.378):
            b.box(x,0,.402,.031,.475,.167,BLACK)
        _plates(b)

    def cabin(self,style):
        h,b = self.h,self.b
        eye = h-(.002 if self.suv else .042)
        if style is not None:
            _driver(b,eye,style,aligned=True)
        # Twin shell seats with side bolsters, separate neck rests and piping.
        for d in (-1,1):
            y = d*.387
            for x in (.183,-.841):
                z = eye-(.065 if x<0 else 0.)
                b.shell(SEAT,[(z-.16,x+.059,y,.113,.233),(z+.078,x,y,.103,.238),
                              (z+.176,x-.04,y,.093,.219),(z+.235,x-.056,y,.064,.16)],12)
                b.oval(TRIM,x+.052,y,z+.023,.07,.177,.186,10)
                b.oval(SEAT,x-.079,y,z+.318,.069,.128,.093,12)
                b.oval(TRIM,x-.053,y,z+.319,.062,.118,.085,10)
                for k in (-1,1):
                    b.link(SATIN,(x-.059,y+k*.069,z+.22),(x-.077,y+k*.069,z+.289),.007)
                    b.link(SEAT,(x+.1,y+k*.174,z-.077),(x+.022,y+k*.174,z+.152),.049,.036,8)
            b.box(-.447,d*.764,h-.185,2.58,.065,.184,SEAT)
            b.link(PIANO,(.498,.378,eye+.205),(.511,.378+.141*d,eye+.221),.025,.016,8)
        b.box(.826,0,h-.138,.487,1.456,.217,BLACK)
        b.oval(PIANO,.741,.385,h+.074,.183,.218,.089,12)
        b.box(.67,0,h+.079,.036,.283,.128,SEAT)
        b.box(.649,0,h+.088,.009,.26,.11,LENS)
        b.link(GREY,(.632,.378,h+.047),(.512,.378,eye+.202),.035)
        b.oval(PIANO,.501,.378,eye+.206,.039,.071,.061,12)
        _line(b,PIANO,[(.51,.378+.151*cos(i*pi/10),eye+.206+.146*sin(i*pi/10))
                       for i in range(21)],.014)
        z = eye+.466
        b.link(BLACK,(.449,0,z+.059),(.41,0,z-.041),.016)
        b.oval(PIANO,.414,0,z-.044,.029,.126,.045,10)
        b.oval(SATIN,.399,0,z-.044,.019,.114,.037,10)


def _build(mid):
    suv = "_SUV_" in mid
    style = None if mid.endswith("_Park") else int(mid[-1])
    mb = MeshBuilder(mid)
    car = _Surface(mb,suv,style)
    car.shell()
    car.roof()
    car.cabin(style)
    car.fascia()
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def finish_bodywork(scene,folder):
    """Only replace the R12 car shells. Movement tracks and actor IDs are stable."""
    mats = scene["materials"]
    mats[GLASS].update(opacity=.342,metallic=.32,roughness=.088,specular=.83,
                       base_color=[.116,.181,.216])
    mats[SIDE] = dict(mats[GLASS],opacity=.468,roughness=.115,metallic=.395)
    mats[TINT] = dict(mats[SIDE],opacity=.728,base_color=[.085,.13,.156])
    mats[PIANO] = dict(mats[SATIN],base_color=[.061,.072,.079],metallic=.26,roughness=.205)
    mats[SEAT] = dict(mats[TRIM],base_color=[.138,.132,.123],roughness=.63)
    # More neutral lacquer highlights on chalk and pearl paints.
    for key,spec in mats.items():
        if key.startswith("r12_auto_"):
            spec.update(specular=.68,roughness=.183 if "black" not in key else .201)
    mats["r12_auto_white"].update(base_color=[.808,.812,.807],metallic=.37)
    mats["r12_auto_pearl"].update(base_color=[.775,.796,.82],metallic=.443)
    for spec in scene["custom_meshes"]:
        mid = spec["id"]
        if not mid.startswith("R08_Car_") or "_R12_" not in mid:
            continue
        mb = _build(mid)
        missing = set(mb.materials_used)-mats.keys()
        if missing:
            raise ValueError(f"Unknown R14 finishes {missing}")
        spec.update(obj_path=f"meshes/{mid}_r14.obj",materials=mb.materials_used)
        mb.export_obj(Path(folder)/spec["obj_path"])
        for key in ("r14_meshes","r09_import_normals"):
            ids = scene.setdefault(key,[])
            if mid not in ids:
                ids.append(mid)
