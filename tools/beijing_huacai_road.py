"""C08 northbound study, in project metres. Keep the three baked pavement
ports at 10997.90. The two OSM intersection nodes inform the transverse
alignment; lane counts, signals and paving are a visual approximation.
"""
from math import pi, cos, sin
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks


def _median(scope, y0, y1, greens, rng):
    """Continuous tapered shrub canopy with small folded shoots on exposed faces."""
    verts, faces, slots = [], [], []
    count = 30
    y = y0
    previous = None
    while True:
        near = y < 172.
        center = 405.32+.028*sin(y*1.52)
        half = min(1.,.48+min(y-y0,y1-y)*.85)
        top = .99+.046*sin(y*.93)+.027*cos(4.7*y)
        idx = len(verts)
        for i in range(count):
            theta=2*pi*i/count
            c,s=cos(theta),sin(theta)
            x=center+half*(1 if c>=0 else -1)*abs(c)**.54*(.98+rng.uniform(-.068,.07))
            z=.58+((top-.58) if s>=0 else -.451)*abs(s)**.55+rng.uniform(-.052,.046)
            verts.append((x,y,z))
        if previous is not None:
            for i in range(count):
                j=(i+1)%count
                a,b,c,d=previous+i,idx+i,idx+j,previous+j
                faces.extend(((a,b,c),(a,c,d)))
                high=verts[a][2]>.76
                slots.extend((rng.choice(greens[high:]),rng.choice(greens[:3])))
        # Folded tufts break up the edge both at grazing angles and from above.
        if near:
            for i in range(-4,17):
                x,_,z=verts[idx+i%count]
                for _ in range(2 if (y<11. or 33.<y<56. or 96.<y<119.) and i<10 else 1):
                    theta=2*pi*i/count+rng.uniform(-.38,.38)
                    dx,dz=cos(theta),sin(theta)
                    h=rng.uniform(.055,.128)
                    w=rng.uniform(.018,.056)
                    yy=y+rng.uniform(-.04,.04)
                    off=rng.uniform(-.078,.078)
                    k=len(verts)
                    verts.extend(((x-.036*dx,yy-.033,z-.042*dz),
                                  (x+h*.61*dx-w*dz,yy+off*.4-w,z+h*.61*dz+w*dx),
                                  (x+h*dx,yy+off,z+h*dz),
                                  (x+h*.38*dx+w*dz,yy+off*.47+w,z+h*.38*dz-w*dx)))
                    faces.extend(((k,k+1,k+2),(k,k+2,k+3)))
                    slots.extend((rng.choice(greens),rng.choice(greens[1:])))
        if previous is None or y==y1:
            middle=len(verts)
            verts.append((center,y,.62))
            for i in range(count):
                a,b=idx+i,idx+(i+1)%count
                faces.append((middle,a,b) if previous is None else (middle,b,a))
                slots.append(rng.choice(greens[:3]))
        previous=idx
        if y==y1:
            break
        step=rng.uniform(.099,.149) if near else rng.uniform(.6,1.1)
        y=y1 if y1-y < step+.04 else y+step
    scope.mesh(verts,faces,slots)


def build(ir, root):
    # Local ordinates are metres north of the kilometre boundary.
    r = root.child((0., 11000., 0.))
    rng = Random(805)

    def mat(name, color, **kw):
        return ir.mat("C08N_"+name, color, **kw)

    asphalt = mat("Asphalt", "#4d5055", kind="asphalt", rough=.83)
    service = mat("Service", "#53565b", kind="asphalt", rough=.82)
    repair = mat("Patch", "#46494e", kind="asphalt", rough=.85)
    polish = mat("Wear", "#43464c", kind="asphalt", rough=.72)
    seal = mat("SealedCrack", "#303237", rough=.58)
    inset = mat("Groove", "#1f2226", rough=.8)
    iron = mat("Iron", "#545453", metal=.53, rough=.67)
    white = mat("White", "#d6d4ca", kind="paint", rough=.69)
    old = mat("Weathered", "#b4b4ac", kind="paint", rough=.74)
    gold = mat("BusDivider", "#d6a434", kind="paint", rough=.66)
    stone = mat("Curb", "#a29e94", rough=.81)
    ash = mat("CurbAlt", "#8d8a82", rough=.85)
    paving = mat("Paving", "#94918b", rough=.89)
    tactile = mat("Tactile", "#b79c65", rough=.87)
    wall = mat("MedianWall", "#263e47", rough=.74)
    soil = mat("Soil", "#4f4739", rough=.89)
    green = [mat("Hedge"+str(i), c, kind="leaf", rough=.8)
             for i,c in enumerate(("#364126", "#414b2b", "#4d5030", "#535633", "#615e39"))]
    pole = mat("Zinc", "#adb3b4", rough=.46, metal=.57)
    grey = mat("Bracket", "#616c72", rough=.57, metal=.61)
    black = mat("Housing", "#202830", rough=.53)
    red = mat("RedLED", "#ff3624", emit=4.5)
    go = mat("GreenLED", "#09efaa", emit=4.8)
    blue = mat("Sign", "#1961aa", rough=.49)
    enamel = mat("Letters", "#f3f5eb", rough=.54)

    def rect(x0,x1,y0,y1,m,z=.0035):
        r.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),m)

    def box(x0,x1,y0,y1,z0,z1,m):
        r.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),
              (x1-x0,y1-y0,z1-z0),m)

    # The central node is one uninterrupted asphalt plane. Carriageways and
    # service lane meet it edge-to-edge; no inherited C08 preview slab.
    approaches = ((-2.10,58.),(94.,370.))
    for a,b in approaches:
        for x0,x1,m in ((387.2,403.6,asphalt),(406.8,420.4,asphalt),(423.2,428.8,service)):
            rect(x0,x1,a,b,m,0.)
        box(403.6,404.12,a,b,-.012,.46,wall)
        box(403.57,404.16,a,b,.46,.505,grey)
        box(404.12,406.54,a,b,-.012,.195,soil)
        box(406.54,406.8,a,b,-.012,.22,stone)
        for x0,x1,m in ((420.4,420.66,stone),(420.66,421.32,paving),
                        (421.32,422.94,soil),(422.94,423.2,stone)):
            box(x0,x1,a,b,-.012,.15,m)
        # Round the tips back into the soil bed, clear of the lights and curbs.
        start,end = a+(2.25 if a>80 else .2),b-(2.2 if b<80 else .25)
        _median(r,start,end,green,Random(529+int(a)))
        # Curb / inlet details and alternating joints.
        y = a+.3
        while y+1.5 < min(b,165.):
            for x in (406.54,420.4,422.94):
                rect(x,x+.26,y,y+.018,ash,.223 if x<410 else .153)
            y += 1.50
    rect(387.2,428.8,58.,94.,asphalt,0.)

    # Four returns. A circular curb arcs from the through sidewalk to
    # the cross-street paving; collinear outer edges match the plaza fills.
    radius = 5.
    for x,side,out in ((387.2,-1,379.2),(428.8,1,434.8)):
        for a,b in ((-2.1,55.4),(96.6,370.)):
            p,q = sorted((out,x+.22*side))
            box(p,q,a,b,-.012,.15,paving)
            box(*sorted((x,x+.22*side)),a,b,-.012,.156,stone)
            rect(*sorted((x+side*1.3,x+side*1.67)),a,b,tactile,.152)
            y = a+.6
            while y < min(b,175.)-.02:
                rect(p,q,y,y+.014,ash,.153)
                y += 1.55
        for yy,sy in ((60.4,-1),(91.6,1)):
            cx,cy = x+side*radius,yy+sy*radius
            ri = radius-.22
            def point(ang,rad,z):
                return (cx-side*rad*cos(ang),cy-sy*rad*sin(ang),z)
            # Every corner subtends a 5x5 m square. Use a fan for the
            # paving and non-overlapping trapezoids for the exposed asphalt.
            for i in range(12):
                a,b = i*pi/24,(i+1)*pi/24
                A,B = point(a,radius,0),point(b,radius,0)
                C,D = point(a,radius,.156),point(b,radius,.156)
                E,F = point(a,ri,.156),point(b,ri,.156)
                rev = side*sy < 0
                def surface(points,m,flip=False):
                    pts = points[::-1] if flip else points
                    r.mesh(pts,[tuple(range(len(pts)))],m)
                surface([(cx,cy,.15),point(a,ri,.15),point(b,ri,.15)],paving,rev)
                surface([C,D,F,E],stone if i%3 else ash,rev)
                surface([A,B,D,C],stone,rev)
                # Fan from the inner roadway corner covers complement of arc.
                surface([(x,yy,0),B,A],asphalt,rev)
            # Strips beyond the square up to the external lots.
            box(*sorted((cx,out)),*sorted((cy,yy+.22*sy)),-.012,.15,paving)
            box(*sorted((cx,out)),*sorted((yy,yy+.22*sy)),-.012,.156,stone)
            box(*sorted((out,x)),*sorted((cy,yy+6*sy)),-.012,.15,paving)
        rect(*sorted((x,out)),60.4,91.6,asphalt,0.)

    for a,b in ((243.,379.2),(434.8,563.)):
        rect(a,b,60.4,91.6,asphalt,0.)
        for y0,y1 in ((54.4,60.16),(91.84,97.6)):
            box(a,b,y0,y1,-.012,.15,paving)
            rect(a,b,y0+2.,y0+2.34,tactile,.152)
        for y in (60.16,91.6):
            box(a,b,y,y+.24,-.012,.156,stone)
        for y in (60.7,75.75,76.25,91.3):
            rect(a,b,y-.075,y+.075,gold if 75<y<77 else white)
        for y in (64.4,68.,71.7,80.3,84.,87.6):
            x = a+1.7
            while x < b-3.8:
                rect(x,x+3.8,y-.075,y+.075,old if rng.random()<.25 else white)
                x += 9.4
        worn_tracks(r,a+.2,b-.2,(62.5,66.2,69.8,73.4,78.6,82.1,85.7,89.5),polish,seed=int(a))

    # Lane divisions are driven by the actual end material strips of C08.
    for a,b in ((-2.1,53.),(99.,370.)):
        for x in (387.48,403.32,407.08,420.125):
            rect(x-.075,x+.075,a,b,white)
        rect(426.02,426.14,a,b,old)
        for x in (391.2,394.8,398.4,410.4,413.7,416.95):
            bus = x>416.
            lo,hi = a,b
            m = gold if bus else white
            if x>406 and b<80:
                hi=b-22.
                rect(x-.075,x+.075,hi,b,m)
            if x<406 and a>80:
                lo=a+22.
                rect(x-.075,x+.075,a,lo,m)
            y=lo+2.4
            while y<hi-3.8:
                rect(x-.075,x+.075,y,y+(3.6 if bus else 3.8),m)
                y+=7.6 if bus else 9.4
    for ax,by in ((387.6,403.35),(406.98,420.07),(423.28,428.72)):
        y = 98.2 if ax<404 else 53.4
        rect(ax,by,y-.2,y+.2,white)
    for x,y in ((377.5,60.6),(438.,76.4)):
        rect(x-.18,x+.18,y,y+15.,white)
    # WJ_03_axis looks towards the far transverse zebra and stop lamps.
    for y in (58.8,89.25):
        for i in range(36):
            x=387.7+1.14*i
            rect(x,x+.57,y,y+3.85,white if i%4 else old,.0038)
    for x in (380.3,430.1):
        for i in range(26):
            y=61.15+1.15*i
            rect(x,x+3.65,y,y+.56,old if i%3 else white,.0039)

    # Small non-coplanar surface variations and drainage details.
    north = r.child((0,0,0),pi/2)
    for start,end in ((-1.,58.),(60.,93.),(95.,365.)):
        worn_tracks(north,start,end,(-389.4,-393.,-396.6,-400.6,-408.7,-412.,-415.35,-418.65),
                    polish,seed=int(start)+100)
    for i in range(37):
        x,y=rng.choice((389.,397.,402.,408.,412.,418.)),rng.uniform(1.,210.)
        rect(x-.55,x+.83,y,y+rng.uniform(.3,2.8),repair,.0006)
    crack_seals(r,((407.,35.,413.4,37.1),(414.8,82.,417.,88.),(398.,83.,404.,82.3),
                   (408.5,109.,412.5,117.),(413.,126.,418.,123.)),seal,seed=805)
    for x,y in ((417.85,31.),(397.1,102.),(414.9,86.5),(419.2,132.),(384.,78.)):
        iron_cover(r,x,y,iron,inset)
    for y in (13.,43.,106.,136.,166.):
        for x in (387.68,420.03):
            rect(x-.14,x+.14,y,y+.64,iron,.005)
            for k in range(10):
                rect(x-.11,x+.11,y+.025+.062*k,y+.054+.062*k,inset,.006)

    def lights(x,y,yaw,length,name,active):
        arm=r.child((x,y,0.),yaw)
        arm.cylinder((0,0,.16),(0,0,7.14),.16,pole,16,r2=.081)
        arm.cylinder((0,0,.02),(0,0,.67),.217,grey,16)
        for z in (6.18,6.95):
            arm.cylinder((0,0,z),(-length,0,6.34),.065,pole,10,r2=.043)
        for k in range(1,6):
            t=k/6.
            arm.cylinder((-length*t,0,6.18+.16*t),(-length*t,0,6.95-.61*t),.023,grey,8)
        for loc in (-length+.36,-length+3.74):
            arm.box((loc,-.13,6.24),(.44,.28,1.28),black)
            arm.box((loc,-.28,6.24),(.51,.045,1.34),inset)
            for j in range(3):
                z=6.66-.42*j
                lit=go if active and j==2 else red if not active and j==0 else black
                arm.cylinder((loc,-.3,z),(loc,-.35,z),.161,grey,16)
                arm.cylinder((loc,-.35,z),(loc,-.365,z),.139,lit,16)
                arm.box((loc,-.435,z+.159),(.32,.23,.032),black)
        arm.box((-2.10,-.1,6.14),(3.54,.14,.89),enamel)
        arm.box((-2.10,-.18,6.14),(3.46,.03,.81),blue)
        arm.text_3d(name,(-2.10,-.21,6.16),.42,enamel,max_width=3.,depth=.011)
    lights(422.,94.8,0.,14.5,"望京北路",True)
    lights(385.8,57.2,pi,14.6,"望京北路",True)
    lights(431.1,59.,-pi/2,13.8,"广顺北大街",False)
    lights(384.8,93.,pi/2,13.8,"广顺北大街",False)
    for x,y,yaw in ((404.92,95.,0.),(405.,56.85,pi)):
        sign = r.child((x,y,0),yaw)
        sign.cylinder((0,0,.15),(0,0,4.9),.065,pole,10)
        sign.box((0,-.09,3.42),(1.02,.10,1.87),enamel)
        sign.box((0,-.151,3.42),(.96,.035,1.81),blue)
        sign.text_3d("直行",(0,-.18,3.99),.28,enamel,max_width=.8,depth=.01)
        sign.box((0,-.18,3.14),(.084,.016,.67),enamel)
        for direction in (-1.,1.):
            sign.cylinder((0,-.187,3.51),(.18*direction,-.187,3.3),.043,enamel,8)
