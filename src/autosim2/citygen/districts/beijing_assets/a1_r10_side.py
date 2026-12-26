"""Hongda Middle Road elevation of Rongjing station, estimated from S10.

u increases towards the SE end. d = -r points out towards Hongda Middle Rd.
The original station deck, both portal ends and the SW frontage stay in place.
All panels use the existing single-sided glazing extraction pass.
"""

from .street_life import _add_tube_3d


ALU = "portal_metal_dark"
TRIM = "igu_spacer_silver"
STEEL = "foyer_stainless_gate"
SATIN = "foyer_stainless_interior"
GLASS = "arch_glass_clear"
GREY = "office_facade_light"
BLUE = "curtain_wall_silver"
LAMP = "foyer_ceiling_warm"
LOUVER = "station_louver_red_clean"
BAFFLE = "station_louver_red_baffle"
STONE = "a1_step_granite_m2"
RISER = "a1_step_riser_worn_m2"
NOSING = "a1_step_nosing_m2"
UV = ((0.,0.),(1.,0.),(1.,1.),(0.,1.))


class _Elevation:
    def __init__(self,mb,e,n,bearing,fwd,right):
        self.mesh = mb
        self.e,self.n = e,n
        self.bearing = bearing
        self.fwd,self.right = fwd,right

    def p(self,u,d,z):
        return (self.e+self.fwd[0]*u-self.right[0]*d,
                self.n+self.fwd[1]*u-self.right[1]*d,z)

    def box(self,a,b,near,far,lo,hi,mat,bottom=False):
        e,n,z = self.p(.5*(a+b),.5*(near+far),lo)
        self.mesh.add_box(e,n,z,b-a,far-near,hi-lo,mat,
                          bearing_deg=self.bearing,bottom=bottom,uv_scale_m=2.)

    def band(self,points,inner,outer,offset,h,mat):
        """Continuous folded extrusion, including the slope and both flats."""
        rings = []
        for u,z in points:
            z += offset
            rings.append([self.p(u,d,t) for d,t in (
                (inner,z),(outer,z),(outer,z+h),(inner,z+h))])
        self.mesh.add_loft(rings,mat,cap_start=True,cap_end=True,uv_scale_m=1.6)

    def tube(self,a,b,r=.025,mat=STEEL):
        _add_tube_3d(self.mesh,self.p(*a),self.p(*b),r,mat,sides=8)

    def pane(self,a,b,d,za,zb,lo,hi):
        p = self.p
        self.mesh.add_quad(p(a,d,za+lo),p(b,d,zb+lo),
                           p(b,d,zb+hi),p(a,d,za+hi),
                           GLASS,uvs=UV,flip=True)

    def room(self,a,b,z,top,door=False):
        """Recessed assembly behind the slats. The second surface is opaque."""
        box = self.box
        c = (a+b)*.5
        count = 2 if b-a<3.3 else 3
        w = (b-a)/count
        head = z+2.31 if door else z+(top-z)*.51
        box(a,b,8.92,9.01,z,top,GREY if door else BLUE)
        box(a,b,9.,10.71,top-.11,top,ALU,True)
        box(a,b,9.,10.71,z,z+.066,TRIM)
        box(a+.16,b-.16,9.53,9.634,top-.181,top-.105,LAMP,True)
        for j in range(count+1):
            t = a+w*j
            if j in (0,count):
                box(t-.051,t+.051,8.99,10.743,z,top,SATIN)
            else:
                box(t-.035,t+.035,10.442,10.681,z+.042,top-.068,ALU)
            if j:
                x,y = t-w+.034,t-.034
                self.pane(x,y,10.56,z,z,.055,head-z-.016)
                self.pane(x,y,10.56,z,z,head-z+.016,top-z-.082)
        box(a,b,10.441,10.708,head-.033,head+.033,TRIM if door else ALU)
        if door:
            box(a+.06,b-.06,10.519,10.60,z+.071,z+.212,STEEL)
            for t in (c-.128,c+.128):
                self.tube((t,10.773,z+.7),(t,10.773,z+1.59),.021)
                for h in (.82,1.47):
                    box(t-.016,t+.016,10.55,10.784,z+h,z+h+.03,TRIM)
            # One leaf is partly backed by the open lobby, the other by a
            # brushed service cabinet set deeper in the room.
            box(a+.107,c-.061,9.31,9.48,z+.095,z+2.212,SATIN)
            box(c+.19,c+.542,10.601,10.63,z+1.59,z+1.78,"white_plaster_aged")
        elif z<2.:
            # Horizontal blinds are behind the glass and can be seen obliquely.
            for k in range(14):
                h = top-.24-.119*k
                box(a+.081,b-.081,10.056,10.161,h,h+.034,STEEL,True)
            box(a+.153,b-.131,9.61,9.975,z+.18,z+.93,SATIN)
        else:
            box(c-.062,c+.062,9.02,9.81,z+.09,top-.2,STEEL)

    def screen(self,a,b,z,top,openings):
        """Fit the terracotta skin between real openings, with fine blade returns."""
        def span(x,y):
            if y-x<.018:
                return
            if x>=3.:
                self.box(x,y,10.47,10.804,z,top,"station_louver_red_far")
                return
            self.box(x,y,10.445,10.713,z,top,BAFFLE)
            count = max(1,round((y-x)/.161))
            for j in range(count):
                t = x+(y-x)*(j+.5)/count
                self.box(t-.022,t+.022,10.708,10.858,z,top,LOUVER)
            for h in (z+.072,top-.109):
                self.box(x,y,10.719,10.766,h,h+.036,ALU)
        u = a
        for x,y,door in openings:
            span(u,x)
            self.room(x,y,z,top,door)
            u = y
        span(u,b)

    def hanging(self,run,h):
        """A continuous glass gallery hanging from the upper station floor."""
        box,p = self.box,self.p
        path = [(a,z) for a,z,_ in run]
        self.band(path,10.66,13.62,0,.168,ALU)
        self.band(path,10.66,13.64,h-.147,.147,ALU)
        self.band(path,13.566,13.682,.063,.061,TRIM)
        self.band(path,13.553,13.689,h-.074,.046,TRIM)
        self.band(path,10.941,11.016,.168,h-.315,BLUE)
        self.band(path,11.051,13.406,.168,.078,SATIN)
        self.band(path,11.024,13.459,h-.237,.089,GREY)
        # Fine glass pressure plates instead of thick continuous black frames.
        cuts = (.174,1.368,h-1.28,h-.147)
        for dz in cuts:
            self.band(path,13.431,13.619,dz-.021,.042,ALU)
            self.band(path,13.619,13.642,dz-.01,.02,TRIM)
        for j,((a,za,count),(b,zb,_)) in enumerate(zip(run,run[1:])):
            step = (b-a)/count
            rise = (zb-za)/count
            for i in range(count+1):
                u,z = a+i*step,za+i*rise
                if i or not j:
                    box(u-.032,u+.032,13.366,13.621,z+.136,z+h-.111,ALU)
                    box(u-.017,u+.017,13.621,13.637,z+.157,z+h-.13,STEEL)
                if not i:
                    continue
                for z0,z1 in zip(cuts,cuts[1:]):
                    self.pane(u-step,u,13.578,z-rise,z,z0+.016,z1-.016)
                mid = u-.5*step
                level = z-rise*.5
                # Interior pilasters and fluorescent trays reflect through the
                # front panes. Roof battens and shadow gaps read from below.
                if i%3==1:
                    box(mid-.079,mid+.079,11.011,11.251,level+.15,level+h-.161,TRIM)
                if i%3==2:
                    self.band([(u-.87*step,z-.87*rise),(u-.13*step,z-.13*rise)],
                              11.86,12.044,h-.274,.043,LAMP)
                box(u-.021,u+.021,10.911,13.558,z-.033,z+.029,SATIN,True)
        for idx in (0,-1):
            u,z = path[idx]
            for t in (10.99,12.264):
                box(u-.041,u+.041,t-.039,t+.039,z+.125,z+h-.113,ALU)
            for dz in cuts:
                box(u-.045,u+.045,10.915,13.546,z+dz-.026,z+dz+.026,ALU)
            for r,s in ((11.015,12.264),(12.264,13.581)):
                for z0,z1 in zip(cuts,cuts[1:]):
                    self.mesh.add_quad(p(u,r,z+z0),p(u,s,z+z0),
                        p(u,s,z+z1),p(u,r,z+z1),GLASS,uvs=UV,flip=idx==0)
        for d in (11.475,12.985):
            self.band(path,d-.049,d+.049,.245,.696,SATIN)
            self.band(path,d-.023,d+.023,.941,.285,TRIM)
            self.band(path,d-.057,d+.057,1.223,.074,ALU)

    def flank(self):
        box = self.box
        box(-61.,61.,10.475,10.875,.007,.76,"curb_granite")
        box(-61.,61.,10.437,10.877,.664,.765,RISER)
        box(-61.,61.,10.299,10.841,15.624,15.797,BAFFLE)
        # Cut out the glazing instead of placing glass in front of an
        # unbroken wall. Mains, louvre panels and secondary doors alternate.
        self.screen(-61.,61.,.765,4.076,[
            (-57.37,-55.81,True),(-53.467,-51.15,True),
            (-47.83,-45.54,False),(-39.72,-37.56,True),
            (-36.99,-35.67,False),(-33.32,-31.18,False),
            (-30.57,-28.52,False),(-27.02,-25.035,False),
            (-23.45,-21.23,False),(-19.42,-16.98,False),
            (-5.54,-2.27,False),(3.17,6.41,False),
            (17.9,21.2,False),(32.77,36.18,False)])
        self.screen(-61.,61.,4.076,8.8,[])
        self.screen(-61.,61.,8.8,15.624,[
            (-59.31,-57.21,False),(-46.21,-44.32,False),
            (-43.84,-42.39,False),(-6.07,-4.23,False),(-3.62,-2.21,False),
            (5.4,7.32,False),(17.45,19.2,False),(20.33,21.95,False),
            (32.24,34.07,False),(35.19,36.65,False),(51.32,53.08,False)])
        for z in (4.062,6.407,8.771,15.581):
            box(-60.97,60.97,10.711,10.79,z,z+.035,ALU)
        # Vent slots in the red fin field, clearly visible between the doors.
        for u in (-44.40,-39.98,-38.45,-26.48,-22.14):
            box(u-.502,u+.502,10.735,10.825,4.148,6.344,ALU)
            for j in range(18):
                box(u-.488,u+.488,10.829,10.868,4.203+j*.117,4.24+j*.117,BAFFLE)

        # The two projecting volumes have separate soffit levels. On this
        # elevation the flight descends to the left of the vehicular view.
        self.hanging([(-55.66,8.853,8),(-47.21,8.853,0)],5.569)
        self.hanging([(-40.63,8.37,13),(-26.11,8.37,12),
                      (-13.49,.824,4),(-9.14,.824,0)],5.617)
        # Tread tips follow the actual raking envelope, with a second dark
        # skirt below the inner flight instead of a painted diagonal.
        pitch = 12.62/44
        rise = 7.546/44
        for i in range(44):
            a = -26.11+i*pitch
            z = 8.37-i*rise+.247
            box(a,a+pitch,11.549,12.906,z-rise-.012,z,SATIN)
            box(a+pitch-.035,a+pitch,11.553,12.904,z,z+.013,STEEL)
        box(-13.49,-9.14,10.89,13.565,.015,.824,RISER)

    def handrail(self,nodes):
        for u,d,z in nodes:
            self.tube((u,d,z),(u,d,z+.92),.025)
            self.tube((u,d,z),(u,d,z+.057),.064,SATIN)
        # Continuous inclined rails have one pair of end caps for the full run.
        turns = [nodes[0]]
        for a,b,c in zip(nodes,nodes[1:],nodes[2:]):
            if any(abs((b[i]-a[i])*(c[2]-b[2])-(c[i]-b[i])*(b[2]-a[2]))>1e-7
                   for i in (0,1)):
                turns.append(b)
        turns.append(nodes[-1])
        for a,b in zip(turns,turns[1:]):
            for dz,radius in ((.66,.017),(.92,.028)):
                self.tube((a[0],a[1],a[2]+dz),(b[0],b[1],b[2]+dz),radius)

    def steps(self,a,b,edge):
        box = self.box
        box(a,b,10.548,edge,.132,.727,RISER)
        box(a,b,10.556,edge,.727,.765,STONE)
        for i in range(4):
            d = edge+i*.346
            top = .765-(i+1)*.12
            box(a,b,d,d+.346,.145,top-.03,RISER)
            box(a,b,d,d+.35,top-.03,top,STONE)
            box(a,b,d+.302,d+.342,top,top+.004,NOSING)
        for u in (a+.092,b-.092):
            self.handrail([(u,10.965,.765),(u,edge-.106,.765),
                           (u,edge+.545,.525),(u,edge+1.244,.285)])

    def entries(self):
        box = self.box
        self.steps(-40.98,-36.34,12.25)
        self.steps(-51.322,-48.57,12.43)
        # Accessible bridge to the red awning. The inclined surface returns
        # parallel to the building without passing through a parking bay.
        box(-60.914,-51.322,10.543,12.43,.149,.722,RISER)
        box(-60.914,-51.322,10.547,12.43,.722,.765,STONE)
        ramp = [(-60.673,.167),(-53.319,.765),(-51.322,.765)]
        self.band(ramp,12.439,13.994,-.078,.078,STONE)
        for d in (12.484,13.934):
            self.band(ramp,d-.045,d+.045,0,.064,NOSING)
            pts = [(ramp[0][0]+7.354*k/6,d,.167+.598*k/6) for k in range(7)]
            if d>13:
                pts.append((-51.417,d,.765))
            self.handrail(pts)
        self.mesh.add_loft([[self.p(u,d,h) for d,h in
                            ((12.466,.064),(13.96,.064),(13.96,z-.078),(12.466,z-.078))]
                            for u,z in ramp],RISER,cap_start=True,cap_end=True)
        # Hood over the near doorway with folded textile edging and brackets.
        canopy = "r05_moped_wine"
        box(-53.611,-51.041,10.695,11.968,4.136,4.372,canopy,True)
        box(-53.616,-51.035,11.963,12.021,4.015,4.362,canopy,True)
        for j in range(16):
            u = -53.562+j*.16
            box(u,u+.069,11.957,12.035,3.984,4.056,"brick_red_trim")
        for u in (-53.472,-51.166):
            self.tube((u,10.788,3.776),(u,11.812,4.149),.029,SATIN)
        box(-53.124,-51.589,11.058,11.142,4.102,4.14,LAMP,True)


def add_side(mb,st_e,st_n,st_bearing,st_fwd,st_right,r20=False):
    """Replace the NE zone 3 flank and only the NE parts of the R05 facade."""
    model = _Elevation
    if r20:
        from .a1_r20_gate import GateElevation
        model = GateElevation
    facade = model(mb,st_e,st_n,st_bearing,st_fwd,st_right)
    facade.flank()
    facade.entries()
