"""Two short-hood light commercial vans for the existing Rongjing fleet.

The independent rims stay on the R08 rig. The R18 paint charts still use
metres along the side and up from ground, and the plates retain their slots.
"""
from math import sin, cos, pi, tau, exp, copysign, sqrt
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part, BLACK, GREY, STEEL
from .a1_r08_cars import GLASS, TAIL, LED, TRACK, AXLE, _radius
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r12_trim import PAINT, PLATE, COAT, SATIN, LENS, TRIM, _plates
from .a1_r14_commuters import _head, _append
from .a1_r14_bodywork import PIANO, SIDE, SEAT, _lerp


AMBER = "r20_indicator"
LAMP = "r12_park_lens"
RED = "r12_park_red"
RIB = "r20_bumper"


def _mix(a,b,f):
    return a+(b-a)*f


def _sat(t):
    return max(0.,min(t,1.))


def _steps(a,b,n):
    return [_mix(a,b,j/n) for j in range(n+1)]


def _band(b,mat,pts,r):
    """Sweep one trim section through the knots, without internal end caps."""
    path=np.asarray(pts,dtype=float)
    closed=np.linalg.norm(path[-1]-path[0])<1.e-7
    if closed:
        path=path[:-1]
    def unit(v):
        return v/np.linalg.norm(v)
    tangents=np.roll(path,-1,axis=0)-np.roll(path,1,axis=0)
    if not closed:
        tangents[0],tangents[-1]=path[1]-path[0],path[-1]-path[-2]
    axis=np.eye(3)[np.argmin(abs(tangents[0]))]
    rings=[]
    for point,t in zip(path,tangents):
        t=unit(t)
        axis=unit(axis-t*np.dot(axis,t))
        v=np.cross(t,axis)
        rings.append([tuple(point+r*(axis*cos(i*pi/3)+v*sin(i*pi/3)))
                      for i in range(6)])
    b.mb.add_loft(rings,mat,closed_u=closed,cap_start=not closed,cap_end=not closed)


class _Van:
    """Continuous shoulder, exposed apertures, load compartment and cab."""
    # Height measured from the floor pressing to the shoulder. Keep the side
    # width at the slider nearly flush into the upper cargo stamping.
    section = ((0.,.089),(.036,.043),(.074,.023),(.116,.018),(.17,.021),
               (.211,.03),(.24,.034),(.253,.031),(.369,.018),(.61,.008),
               (.776,.005),(.817,.009),(.835,.013),(.849,.012),
               (.906,.003),(.931,0.),(.966,.004),(.986,.013),(1.,.039))
    nose = 2.34
    tail = -2.355
    turn = .267
    flat = .642

    def __init__(self,high):
        self.high = high
        self.mb = MeshBuilder("R18_Delivery_19" if high else "R18_Delivery_29")
        self.b = _Part(self.mb,(0.,0.),0.,90.)
        self.r = _radius(high)
        self.arch = self.r+.045
        self.height = 2.07742 if high else 1.98563
        self.cowl = 1.923 if high else 1.838
        self.header = 1.279 if high else 1.151
        self.front_radius = .383 if high else .439
        self.end_sill = .916 if high else .878
        self.shoulder = 1.028 if high else 1.002
        self.top = 1.849 if high else 1.772

    def sill(self,x):
        z = self.shoulder
        if x>self.cowl:
            f = (x-self.cowl)/(self.nose-self.cowl)
            return _mix(z,self.end_sill,.55*f+.45*f*f)
        if x>.16:
            return z-.033*sin(pi*(x-.16)/(self.cowl-.16))**2
        return z+.013*sin(pi*(x-.16)/2.515)**2

    def breadth(self,x,z):
        base = .917+.017*exp(-((abs(x)-AXLE)/.405)**2)
        f = (z-.185)/(self.sill(x)-.185)
        return base-_lerp(f,self.section)

    def skin(self,x,z):
        y = self.breadth(x,z)
        r = self.front_radius
        if x>self.nose-r:
            t = (x-self.nose+r)/r
            y -= self.turn*(1.-sqrt(max(0.,1-t*t)))
        elif x<self.tail+.169:
            t = (x-self.tail-.169)/.169
            y -= .172*(1.-sqrt(max(0.,1-t*t)))
        return y

    def flank(self,x,z,d,off=0.):
        return x,d*(self.skin(x,z)+off),z

    def fore(self,a,z,off=0.):
        # Developed distance from the nose centreline. Continue around the
        # front corner with tangent continuity at the two headlamp returns.
        if abs(a)<=self.flat:
            k = a/self.flat
            return self.nose+.015*(1-k*k)+off,self.skin(self.nose,z)*k,z
        t = (abs(a)-self.flat)/self.turn
        x = self.nose-self.front_radius*(1.-cos(t))
        y = self.breadth(x,z)-self.turn*(1.-sin(t))
        return x+off*cos(t),copysign(y+off*sin(t),a),z

    def hood(self,x,u):
        # Match the cowl to the windshield and crown the centre of the bonnet.
        f = (x-self.cowl)/(self.nose-self.cowl)
        z = self.sill(x)
        dr = (1-u*u)
        rib = .014*exp(-((abs(u)-(.742-.123*f))/.117)**2)*sin(f*pi)
        return x+(.053-.038*f)*dr,u*self.skin(x,z),z+(.039-.017*f)*dr+rib

    def base(self):
        b,m = self.b,self.mb
        a,r = self.arch,self.r
        cols = [-2.186,-2.074,-1.868,-.876,-.672,-.271,.02,.158,.31,.698,.859,
                self.cowl,1.8]
        cols += [self.tail+.169*(1-cos(t)) for t in _steps(0.,pi*.5,10)]
        cols += [self.nose-self.front_radius*(1-cos(t)) for t in _steps(0.,pi*.5,16)]
        for xc in (-AXLE,AXLE):
            cols += [xc-a-.004,xc+a+.004]
            cols += [xc-a*cos(pi*j/28) for j in range(29)]
        cols = sorted(set(round(x,7) for x in cols))
        for d in (-1,1):
            rows = []
            for x in cols:
                dx = abs(abs(x)-AXLE)
                low = r+sqrt(max(0.,a*a-dx*dx)) if dx<a+1.e-6 else .185
                top = self.sill(x)
                zs = [max(low,_mix(.185,top,k)) for k,_ in self.section]
                rows.append([(x,d*.648,.185),(x,d*.657,low-.012),
                             (x,d*(self.skin(x,low)-.027),low-.007)]
                            +[self.flank(x,z,d) for z in zs])
            m.add_loft([row[:3] for row in rows],BLACK,closed_v=False,flip=d<0)
            m.add_loft([row[2:] for row in rows],PAINT,closed_v=False,flip=d<0)
            self.wells(d)
            self.doorwork(d)
        b.box(0.,0.,.163,4.36,1.312,.393,BLACK)
        b.pad(0.,0.,2.217,.886,.003,BLACK)
        # Face skins under the grille and the rear doors. The metalwork
        # above the nose is a short gently sloping service hatch.
        rows=[]
        for k,_ in self.section:
            z = _mix(.185,self.end_sill,k)
            rows.append([self.fore(u*self.flat,z) for u in _steps(-1.,1.,16)])
        rows.append([self.hood(self.nose,u) for u in _steps(-1.,1.,16)])
        m.add_loft(rows,PAINT,closed_v=False)
        rows = []
        for k,_ in self.section:
            z = _mix(.185,self.shoulder,k)
            rows.append([self.flank(self.tail,z,d) for d in (1,-1)])
        m.add_loft(rows,PAINT,closed_v=False)
        hood = [x for x in cols if x>=self.cowl]
        m.add_loft([[self.hood(x,u) for u in _steps(1.,-1.,24)] for x in hood],
                   PAINT,closed_v=False)
        for d in (-1,1):
            _band(b,PIANO,[(x,y,z+.002) for x,y,z in
                (self.hood(x,d*.851) for x in hood)],.004)
        _band(b,PIANO,[self.hood(self.nose,u) for u in _steps(-.85,.85,22)],.004)

    def wells(self,d):
        b,m = self.b,self.mb
        for x in (-AXLE,AXLE):
            b.pad(x,d*TRACK,.186,.117,.005,BLACK)
            def profile(t,rad,offset):
                return self.flank(x-rad*cos(t),self.r+rad*sin(t),d,offset)
            rows = [[profile(t,self.arch-.008,-.068),profile(t,self.arch-.007,.001),
                     profile(t,self.arch+.003,.007),profile(t,self.arch+.024,.006),
                     profile(t,self.arch+.028,-.002)] for t in _steps(0.,pi,28)]
            for edge in (0,-1):
                row = [(u,y,.193) for u,y,z in rows[edge]]
                rows.insert(0,row) if edge==0 else rows.append(row)
            m.add_loft(rows,BLACK if self.high else PAINT,closed_v=False,flip=d<0)
        b.box(-AXLE-self.arch-.043,d*.803,.118,.039,.195,.193,BLACK)

    def doorwork(self,d):
        b=self.b
        for x in (-1.468,.157,self.cowl-.083):
            pts=[]
            for k,_ in reversed(self.section):
                u = x+(.192*(1.-k)**2 if x<0 else -.091*(1.-k) if x>1 else 0.)
                z = _mix(.185,self.sill(u),k)
                if abs(u)>1 and (abs(abs(u)-AXLE)**2+(z-self.r)**2<self.arch**2 or z<self.r):
                    break
                pts.append(self.flank(u,z,d,.002))
            _band(b,PIANO,pts,.0048)
        for x in (-.031,.369):
            z=self.shoulder-.105
            b.oval(PIANO,*self.flank(x,z,d,.002),.107,.013,.026,12)
            b.link(GREY,self.flank(x-.081,z,d,.021),self.flank(x+.081,z,d,.021),.017,n=9)
            for u in (x-.079,x+.079):
                b.link(BLACK,self.flank(u,z,d),self.flank(u,z,d,.021),.018)
        for mat,z,r,a,c,off in (
            (BLACK,.23,.036,-.96,.938,.011),(SATIN,.278,.008,-.926,.917,.012),
            (PIANO,.916,.016,-2.144,-1.194,.007),(PAINT,.945,.017,-2.141,-1.193,.009)):
            _band(b,mat,[self.flank(x,z,d,off) for x in _steps(a,c,10)],r)
        # The rubbing strip terminates at the sliding door and fender gaps.
        for a,c in ((-.936,.136),(.17,.938)):
            _band(b,BLACK,[self.flank(x,.438,d,.003) for x in _steps(a,c,8)],.021)
        # Wing repeater and latch cover at the far end of the guide rail.
        b.oval(BLACK,*self.flank(1.873,.726,d,.002),.067,.01,.022,10)
        b.oval(AMBER,*self.flank(1.873,.727,d,.009),.059,.011,.015,10)
        b.box(-2.12,d*.914,.891,.072,.032,.078,PIANO)
        # Tall commercial mirrors, broad bracket and an unlit turn repeater.
        x = self.cowl-.303
        b.link(PIANO,(x+.031,d*.843,1.053),(x-.012,d*.944,1.148),.041,.033,9)
        b.shell(PIANO,[(z,x,d*.991,rx,ry) for z,rx,ry in
            ((1.116,.039,.068),(1.137,.071,.094),(1.184,.081,.106),
             (1.336,.073,.099),(1.356,.048,.084),(1.364,.028,.059))],16,.604)
        b.oval(LENS,x-.072,d*.991,1.24,.018,.087,.116,14)
        b.link(SATIN,(x+.081,d*.94,1.19),(x+.082,d*1.043,1.19),.008)

    def roof_edge(self,x):
        # Tangential arch over the driver, then the short steep screen. The
        # header has a real sheet-metal brow distinct from the glass bead.
        if x>self.header:
            f = (x-self.header)/(self.cowl-self.header)
            return _mix(self.top,self.shoulder,f)+.023*sin(pi*f)
        return _lerp(x,[(self.tail,self.height-.319),(-2.346,self.height-.20),
            (-2.331,self.height-.138),(-2.281,self.height-.092),
            (-2.216,self.height-.07),(-2.013,self.height-.061),
            (-1.716,self.height-.057),(.416,self.height-.058),
            (self.header-.473,self.height-.068),(self.header-.277,self.height-.085),
            (self.header-.18,self.height-.102),(self.header-.088,self.top+.07),
            (self.header-.042,self.top+.043),(self.header,self.top)])

    def wall(self,x,v,d):
        low = self.sill(x)
        high = self.roof_edge(x)
        h = high-low
        z = low+v*h
        # Rolled eaves on the cargo body. The narrower forward taper ends
        # exactly at the two outer corners of the windscreen.
        bend = _sat((x-.093)/.26)
        w = self.skin(x,low)+.023*sin(pi*v)*_sat(h*3.)
        if x<self.header:
            w -= (.068+.033*bend)*v**1.58
            w -= .046*_sat((v-.924)/.076)**2*(1.-bend)
        else:
            w -= .101*v*_sat(h/(self.top-self.shoulder))
        if x<.119:
            # Recessed pressed panels in the quarter and the sliding door.
            gap = min(x+2.151,.109-x,abs(x+1.468)-.029)
            inset = min(_sat(gap/.062),_sat((v-.078)/.074),_sat((.871-v)/.072))
            w -= .023*inset
        return x,d*w,z

    def roof(self,x,u):
        if abs(x-self.cowl)<1.e-6:
            return self.hood(x,u)
        _,width,z = self.wall(x,1.,1)
        dr = 1-u*u
        # The front header and foot of the screen share a shallow bow.
        s = _sat((x-self.header)/(self.cowl-self.header))
        offset = (.033+.02*s)*_sat((x-self.header+.228)/.228)
        crown = .046-.007*s
        return x+offset*dr,u*width,z+dr*crown

    def enclosure(self):
        b,m = self.b,self.mb
        xs = [self.tail,-2.346,-2.331,-2.306,-2.281,-2.235,-2.216,-2.186,-2.151,
              -2.126,-2.09,-2.013,-1.716,-1.559,-1.497,-1.468,-1.439,-1.377,
              -1.024,-.613,-.27,.047,.085,.11,.157,.188,.236,.269,.307,.416,.623]
        xs.extend(self.header-dx for dx in (.473,.277,.18,.088,.042,0.))
        xs.extend(_steps(self.header,self.cowl,12)[1:])
        xs = sorted(set(xs))
        cuts = (0.,.027,.046,.078,.116,.152,.317,.527,.715,.799,.842,.871,
                .911,.924,.951,.966,.985,1.)
        def row(x):
            return [self.roof(x,u) for u in _steps(1.,-1.,24)]
        for x,y in zip(xs,xs[1:]):
            ws = x>=self.header
            pair = [row(x),row(y)]
            m.add_loft(pair,GLASS if ws else PAINT,closed_v=False)
            if not ws:
                m.add_loft([[(a,q,z-.022) for a,q,z in ring] for ring in pair],
                           SEAT,closed_v=False,flip=True)
            for d in (-1,1):
                # Keep a fixed 22-26 mm bead at the top of the roll-down
                # glass; a percentage of the sloping A pillar reads too thick.
                def section(u):
                    top = self.roof_edge(u)-self.sill(u)
                    lower = min(.44,.032/max(.01,top))
                    upper = max(.51,1.-.035/max(.01,top)) if u>=self.header else (
                        .946+_sat((u-self.header+.27)/.27)*.011)
                    def pt(v):
                        if u<.236:
                            return self.wall(u,v,d)
                        h = (lower*v/.046 if v<=.046 else
                             upper+(1-upper)*(v-.951)/.049 if v>=.951 else
                             _mix(lower,upper,(v-.046)/.905))
                        return self.wall(u,h,d)
                    return [pt(v) for v in cuts]
                left,right = section(x),section(y)
                for j,v in enumerate(cuts[:-1]):
                    mat = PAINT
                    if .188<=x<self.cowl:
                        mat = PIANO
                        if x>=.236 and .046<=v<.951 and y<self.cowl-.001:
                            mat = SIDE
                        if v>=.985 or v<.027:
                            mat = PAINT
                    m.add_quad(left[j],right[j],right[j+1],left[j+1],mat,flip=d>0)
                if x in (-1.468,.157,.236):
                    _band(b,PIANO,left,.005 if x!=.236 else .01)
                if x>=.188:
                    b.link(PIANO,left[2],right[2],.009,n=5)
                    b.link(BLACK,left[-4],right[-4],.007,n=5)
                # Folded A pillar with inner gasket. The windscreen is not
                # obscured by a large circular section through its aperture.
                if ws:
                    pts=[]
                    for a in (x,y):
                        edge = self.wall(a,1.,d)
                        u,w,z = edge
                        pts.append([(u-.021,w+d*.004,z-.028),(u-.014,w+d*.016,z-.009),
                                    (u+.001,w+d*.018,z+.009),(u+.015,w+d*.005,z+.017),
                                    (u+.022,w-d*.016,z+.018),(u+.023,w-d*.025,z+.005)])
                    m.add_loft(pts,PAINT,closed_v=False,flip=d<0)
                    b.link(PIANO,pts[0][-1],pts[1][-1],.008,n=5)
        # Closely spaced stiffeners on the closed cargo roof and drip gutter.
        for u in (-.81,-.52,-.245,.245,.52,.81):
            pts = [self.roof(x,u) for x in xs if -2.09<=x<=.623]
            _band(b,PAINT,[(x,y,z+.001) for x,y,z in pts],.011)
        for d in (-1,1):
            _band(b,PAINT,[self.wall(x,.946,d) for x in xs if -2.216<=x<.157],.013)
        _band(b,PIANO,row(self.cowl),.011)
        _band(b,BLACK,row(self.header),.012)
        for d in (-1,1):
            # Both blades park toward the driver side.
            pts = [self.roof(self.cowl-.049-.059*f,d*.443-.391+.789*f)
                   for f in _steps(0.,1.,7)]
            pts = [(x+.014,y,z+.009) for x,y,z in pts]
            _band(b,BLACK,pts,.008)
            b.link(GREY,self.hood(self.cowl+.047,d*.399-.16),pts[4],.008)
        # Full-width rear double-door pressing, sealed at the crown.
        rows = []
        for v in cuts:
            x,w,z = self.wall(self.tail,v,1)
            rows.append([(x-.014*(1-u*u)*sin(pi*v),u*w,z) for u in _steps(1.,-1.,24)])
        rows.append(row(self.tail))
        m.add_loft(rows,PAINT,closed_v=False)
        _band(b,PIANO,[(-2.359,0.,.6),(-2.359,0.,self.shoulder)]+
              [(ring[12][0]-.004,0.,ring[12][2]) for ring in rows[1:]],.005)
        b.box(-2.379,0.,.662,.032,.33,.051,PIANO)
        b.link(TAIL,(-2.35,-.17,self.height-.156),(-2.35,.17,self.height-.156),.024,n=8)
        for d in (-1,1):
            for z in (.716,1.448):
                b.box(-2.372,d*.581,z,.046,.086,.041,SATIN)
            b.link(BLACK,(-2.346,d*.59,.792),(-2.346,d*.577,1.574),.051,n=10)
            for low,high,mat in ((.819,.982,TAIL),(1.003,1.097,LAMP),
                                 (1.119,1.233,AMBER),(1.254,1.562,TAIL)):
                b.link(mat,(-2.383,d*.589,low),(-2.383,d*.589,high),.027,n=8)
            _band(b,RED,[(-2.401,d*.453,.336),(-2.398,d*.573,.336)],.012)
        # Deep, continuous moulded bumper wrapping the rear quarters.
        rear=[(-2.387,0.),(-2.384,.571),(-2.378,.699),(-2.357,.798),
              (-2.31,.857),(-2.252,.893),(-2.178,.912),(-2.069,.921)]
        rows=[]
        for z,delta in ((.212,.034),(.234,.015),(.267,0.),(.344,0.),
                        (.372,.009),(.388,.025),(.389,.051)):
            path=[(x+delta,y*(1.-delta),z) for x,y in rear]
            rows.append(path[:0:-1]+[(x,-y,h) for x,y,h in path])
        m.add_loft(rows,RIB,closed_v=False)
        _band(b,BLACK,rows[4],.013)

    def lamps(self,d):
        """Segmented commercial housings, return reflectors and projector cups."""
        b,m = self.b,self.mb
        # Curves follow the stamped front end around the wing. Each tuple is
        # developed width and the lower / upper shadow line of the lens bezel.
        rows = ((.322,.718,.805),(.339,.673,.851),(.362,.659,.867),
                (.406,.657,.87),(.491,.656,.876),(.581,.663,.881),
                (.642,.668,.887),(.704,.679,.893),(.771,.709,.903),
                (.836,.742,.912),(.898,.821,.917),(.913,.881,.907)) if self.high else (
                (.38,.681,.781),(.391,.651,.823),(.41,.638,.844),
                (.439,.636,.85),(.51,.633,.851),(.586,.634,.852),
                (.642,.635,.851),(.71,.644,.854),(.759,.666,.862),
                (.794,.707,.866),(.829,.786,.862),(.837,.851,.856))
        def point(row,t,off):
            a,lo,hi = row
            return self.fore(a*d,_mix(lo,hi,t),off)
        def chart(material,span,bottom,top,offset):
            m.add_loft([[point(row,v,offset) for row in span] for v in (bottom,top)],
                       material,closed_v=False,flip=d<0)
        chart(PIANO,rows,0.,1.,.012)
        chart(LENS,rows[1:-1],.079,.922,.018)
        chart(SATIN,rows[2:-2],.116,.81,.022)
        chart(PIANO,rows[2:-2],.17,.773,.024)
        if self.high:
            chart(LED,rows[1:-1],.801,.897,.027)
            chart(AMBER,rows[-4:-1],.219,.707,.029)
            _band(b,LED,[point(rows[1],v,.026) for v in (.371,.61,.844)],.009)
        else:
            chart(LED,rows[1:-2],.095,.176,.031)
            chart(AMBER,rows[-4:-1],.733,.887,.031)
            chart(LAMP,rows[1:-4],.824,.896,.031)
        for v in (0.,1.):
            _band(b,BLACK,[point(row,v,.013) for row in rows],.007)
        for i in (0,-1):
            b.link(PIANO,point(rows[i],0.,.014),point(rows[i],1.,.014),.008)
        # A metallic stepped bezel, optical glass and low-intensity centre.
        for i,a in enumerate((.43,.574) if self.high else (.471,.595)):
            z = (.753 if self.high else .738)+.003*i
            r = .059 if i==0 else .05
            def axis(offset):
                return self.fore(a*d,z,offset)
            for mat,x0,x1,r0,r1 in ((GREY,.023,.032,r*1.16,r*1.128),
                (LAMP,.031,.041,r*1.125,r),(LENS,.042,.047,r*.921,r*.793),
                (LED,.047,.05,r*.611,r*.433)):
                b.link(mat,axis(x0),axis(x1),r0,r1,16)
        for a in (.68,.712,.744):
            b.link(SATIN,self.fore(a*d,.738,.032),self.fore(a*d,.807,.032),.008,n=5)

    def fascia(self):
        """Replace the sedan lower valance and V grille with a commercial nose."""
        b,m = self.b,self.mb
        def patch(mat,rows,n=36):
            m.add_loft([[self.fore(w*t,z,f) for t in _steps(-1.,1.,n)]
                        for w,z,f in rows],mat,closed_v=False)
        def rib(w,z,f,rad,mat):
            _band(b,mat,[self.fore(a,z,f) for a in _steps(-w,w,24)],rad)
        if self.high:
            # Short upper intake with a body-coloured centre shelf and a
            # contrasting full-width protective moulding below the lamps.
            patch(PIANO,[(.282,.678,.008),(.357,.732,.019),(.357,.794,.02),
                         (.331,.822,.014),(.317,.829,.003)])
            for z in (.714,.746,.777):
                rib(.322,z,.021,.008,GREY)
            rib(.337,.802,.022,.012,SATIN)
            rib(.326,.831,.01,.005,PIANO)
            patch(RIB,[(.977,.201,.013),(.997,.231,.026),(1.,.28,.031),
                       (1.,.446,.024),(.993,.541,.021),(.972,.584,.006),
                       (.965,.585,-.002)])
            rib(.968,.537,.023,.006,GREY)
        else:
            # Narrow horizontal twin bars over a deep black crosspiece.
            patch(PIANO,[(.389,.642,.012),(.413,.736,.021),
                            (.408,.803,.022),(.37,.822,.015)])
            for z in (.67,.704,.738,.772):
                rib(.39,z,.027,.007,GREY)
            for z in (.707,.791):
                rib(.416,z,.031,.011,SATIN)
            patch(RIB,[(.981,.192,.008),(.991,.242,.022),(.969,.301,.019),
                       (.858,.319,.015),(.842,.338,.007)])
            patch(RIB,[(.896,.476,.015),(.968,.499,.025),
                       (.978,.56,.021),(.963,.596,.007)])
        # Wide, low cooling aperture and inset horizontal louvres. The
        # licence tag bridges the opening on a fixed moulded bracket.
        patch(BLACK,[(.412,.258,.027),(.473,.297,.038),(.529,.484,.035),
                     (.509,.51,.029)])
        for j in range(5):
            w,z=.463+j*.012,.293+j*.041
            if j<3:
                rib(w,z,.041,.007,GREY)
            else:
                for d in (-1,1):
                    _band(b,GREY,[self.fore(d*a,z,.041) for a in _steps(.234,w,7)],.007)
        for d in (-1,1):
            for a in (.292,.371,.447):
                b.link(RIB,self.fore(d*a,.288,.045),self.fore(d*a,.502,.043),.007,n=4)
            # Recess corner with fog lens, rubber end cap, reflectors and
            # two slim scuff ribs above the lower return.
            profile = [(.558,.341),(.598,.308),(.693,.307),(.755,.347),
                       (.768,.444),(.722,.477),(.596,.474),(.549,.432)]
            ring = [self.fore(d*a,z,.034) for a,z in profile]
            c=self.fore(d*.653,.393,.034)
            for i,v in enumerate(ring):
                m.add_triangle(c,ring[i-1],v,PIANO,flip=d<0)
            _band(b,GREY,ring+[ring[0]],.009)
            for mat,lo,hi,r in ((GREY,.029,.041,.059),(SATIN,.04,.047,.048),
                                (LENS,.047,.053,.039),(LAMP,.053,.056,.027)):
                b.link(mat,self.fore(d*.659,.391,lo),self.fore(d*.659,.391,hi),r,n=16)
            for z in (.29,.513):
                _band(b,RIB,[self.fore(a*d,z,.026) for a in _steps(.809,.993,9)],.013)
            self.lamps(d)
        rib(.951,.236,.03,.017,PIANO)
        for x in (-2.374,2.378):
            b.box(x,0.,.402,.031,.475,.167,BLACK)
        _plates(b)

    def driver(self,shift,h,col,hub):
        # The same face and clothing materials as the commuters outside.
        # The wheel hub sits at sternum height, clear of the driver's eyes.
        b = self.b
        style = 1 if self.high else 2
        skin = f"r14_skin_{style}"
        head = MeshBuilder()
        _head(_Part(head,(0.,0.),0.,90.),style)
        _append(self.mb,head,(shift+.306,.378,h-.296),yaw=2.7 if self.high else -1.2)
        b.shell(COAT,[(h-.219,shift+.29,.378,.127,.173),
                      (h-.114,shift+.304,.378,.132,.168),
                      (h+.052,shift+.302,.378,.117,.18),
                      (h+.128,shift+.289,.378,.113,.192),
                      (h+.165,shift+.294,.378,.092,.175),
                      (h+.199,shift+.3,.378,.081,.087)],16)
        b.shell(TRIM,[(h+.177,shift+.298,.378,.097,.12),
                      (h+.214,shift+.304,.378,.083,.089)],14)
        for d in (-1,1):
            shoulder = (shift+.292,.378+d*.174,h+.123)
            elbow = (shift+.421,.378+d*.229,h-.068)
            fist = (col+.013,.378+d*.155,hub+.029+.012*d)
            wrist = (col-.037,.378+d*.171,hub+.018+.012*d)
            b.oval(COAT,*shoulder,.073,.067,.067,10)
            b.link(COAT,shoulder,elbow,.069,.051,12)
            b.oval(COAT,*elbow,.055,.054,.055,10)
            b.link(COAT,elbow,wrist,.053,.037,12)
            b.oval(TRIM,*wrist,.037,.039,.039,10)
            b.oval(skin,*fist,.048,.032,.044,10)
            b.oval(skin,col+.005,.378+d*.129,fist[2]+.016,.025,.014,.023,8)
            for j in (-1,0,1):
                b.oval(skin,col+.046,fist[1]-.009*d,fist[2]+j*.019,.015,.021,.011,7)
        _band(b,BLACK,[(shift+x,y,h+z) for x,y,z in
                       ((.164,.57,.246),(.321,.509,.176),(.408,.44,.048),
                        (.431,.334,-.038),(.422,.219,-.16))],.018)

    def cabin(self):
        """High seats, two grab handles and a closed cargo partition."""
        b = self.b
        shift = .557 if self.high else .501
        h = 1.181 if self.high else 1.152
        col,hub = shift+.641,h+.065
        self.driver(shift,h,col,hub)
        b.box(.128,0.,.688,.071,1.612,self.height-.816,SEAT)
        for d in (-1,1):
            y = .388*d
            x = shift+.131
            b.shell(SEAT,[(h-.294,x+.103,y,.149,.246),(h-.034,x+.058,y,.116,.253),
                          (h+.166,x-.009,y,.088,.234),(h+.232,x-.037,y,.073,.171)],14)
            b.oval(TRIM,x+.056,y,h+.037,.073,.18,.193,10)
            for k in (-1,1):
                b.link(SATIN,(x-.041,y+k*.074,h+.227),(x-.083,y+k*.074,h+.31),.008)
                b.link(SEAT,(x+.123,y+k*.183,h-.17),(x+.018,y+k*.18,h+.156),.042,.053,8)
            b.oval(SEAT,x-.077,y,h+.332,.078,.146,.104,14)
            b.oval(TRIM,x-.044,y,h+.332,.061,.133,.097,12)
            b.box(.817,d*.778,.802,1.144,.046,.172,SEAT)
            b.link(PIANO,(col,.378,hub),(col+.012,.378+.148*d,hub+.017),.021)
            b.link(SEAT,(.922,d*.654,self.height-.144),(1.104,d*.654,self.height-.161),.018)
        b.box(1.477,0.,.833,.551,1.541,.227,SEAT)
        b.shell(PIANO,[(1.035,1.467,0.,.295,.772),(1.079,1.462,0.,.283,.758),
                       (1.122,1.487,0.,.222,.697)],24,.381)
        b.oval(PIANO,1.388,.378,1.112,.162,.219,.092,12)
        b.box(1.307,0.,1.079,.045,.264,.119,PIANO)
        b.box(1.282,0.,1.09,.01,.246,.092,LENS)
        b.link(GREY,(1.339,.378,1.107),(col,.378,hub),.036)
        b.oval(PIANO,col,.378,hub,.037,.073,.054,12)
        _band(b,PIANO,[(col+.076*sin(t),.378+.16*cos(t),hub+.141*sin(t))
                       for t in _steps(0.,tau,26)],.014)
        b.link(GREY,(self.header-.112,0.,self.top+.057),(self.header-.063,0.,self.top-.079),.013)
        b.oval(BLACK,self.header-.069,0.,self.top-.083,.023,.124,.048,10)
        b.oval(SATIN,self.header-.084,0.,self.top-.083,.02,.112,.042,10)

    def build(self):
        self.base()
        self.enclosure()
        self.fascia()
        self.cabin()
        m=self.mb
        # Side stripes retain the R18 chart. Front returns and horizontal
        # faces use a plain area to avoid pinched tangents on end panels.
        for tri in m._faces_by_mat[PAINT]:
            nx,ny,nz = (abs(k) for k in m._normals[tri[0][2]-1])
            for v,t,_ in tri:
                x,y,z=m._verts[v-1]
                if nz>max(nx,ny) and (ny<.045 or z>1.68 or x>1.12 or z<.423):
                    uv = (.5+x*.2,.863+y*.074)
                elif nx>max(nz,ny) and (ny<.045 or abs(x)>2.142):
                    uv = (.957+y*.032,.055+z*.438)
                else:
                    uv = (.5+x*.2,z/2.25)
                m._uvs[t-1]=uv
        _smooth(m)
        share_smooth_vertices(m)
        return m


def finish_delivery(scene,folder):
    """Replace only the two body meshes. Keep all rig and appearance bindings."""
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    mats[AMBER] = dict(mats[LENS],base_color=[.947,.318,.022],roughness=.167)
    mats[RIB] = dict(mats[BLACK],base_color=[.134,.151,.16],roughness=.471,metallic=.067)
    for high in (True,False):
        van = _Van(high)
        spec=specs[van.mb.name]
        path = f"meshes/{van.mb.name}_r20.obj"
        if spec["obj_path"]==path:
            continue
        m=van.build()
        if set(m.materials_used)-mats.keys() or not {PLATE,PAINT,COAT}<=set(m.materials_used):
            raise ValueError(f"Delivery material binding mismatch on {m.name}")
        m.export_obj(Path(folder)/path)
        spec.update(obj_path=path,materials=m.materials_used)
        for key in ("r20_meshes","r09_import_normals"):
            ids = scene.setdefault(key,[])
            if m.name not in ids:
                ids.append(m.name)
