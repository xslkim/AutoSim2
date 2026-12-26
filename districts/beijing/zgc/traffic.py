"""Road users beyond the south side of the Zhongguancun footbridge.

Lengths in metres. All local vehicle frames face -Y. The two yellow rears,
white saloon and opposing city buses are compositional estimates for the
ZGC_02 avenue view; signs and registrations are anonymous. Static geometry.
"""

from math import cos, pi, sin, sqrt, tau


def _palette(ir):
    palette = {}
    for name, rgb, rough, metal in (
        ("bone", "efece2", .27, .18), ("sun", "f7bd29", .29, .17),
        ("honey", "d99418", .34, .14), ("red", "a63136", .26, .21),
        ("slate", "415563", .23, .47), ("champagne", "aba9a1", .29, .55),
        ("blue", "336682", .29, .36), ("rubber", "202123", .76, .015),
        ("liner", "151a21", .43, .065), ("bright", "b9c3c9", .21, .73),
        ("alloy", "797f83", .36, .67), ("ash", "46474a", .55, .18),
        ("tail", "bb2520", .18, .12), ("amber", "df7321", .22, .18),
        ("lamp", "d3dedf", .12, .44), ("plate", "284e8a", .32, .16),
        ("seat", "355962", .64, .04), ("skin", "be8765", .63, 0.),
        ("ink", "222938", .81, 0.), ("cotton", "cccac4", .84, 0.),
        ("sage", "657e73", .77, 0.), ("clay", "94483c", .72, 0.),
        ("denim", "3e4859", .8, 0.), ("sand", "a88466", .74, 0.),
        ("hair", "2c2321", .58, 0.),
    ):
        palette[name] = ir.mat("ZGC_T_"+name, "#"+rgb, rough=rough, metal=metal)
    palette["glass"] = ir.mat("ZGC_T_glass", "#253b45", kind="glass", rough=.088, metal=.1)
    palette["display"] = ir.mat("ZGC_T_display", "#ff9e36", rough=.36, emit=.86)
    return palette


def _shell(b, mat, rows, corners=4):
    """Rounded plan sections (height, half breadth, front, rear, corner radius)."""
    points, faces, smooth = [], [], []
    n = (corners+1)*4
    for i,(z,w,front,rear,r) in enumerate(rows):
        for j,(x,y) in enumerate(((w-r,rear-r),(r-w,rear-r),
                                  (r-w,front+r),(w-r,front+r))):
            for k in range(corners+1):
                phi = (j+k/corners)*pi/2
                points.append((x+r*cos(phi),y+r*sin(phi),z))
        if i:
            for j in range(n):
                a = (i-1)*n+j
                c = (i-1)*n+(j+1)%n
                faces.append((a,c,c+n,a+n))
                smooth.append(True)
    faces += [tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))]
    b.mesh(points, faces, mat, smooth=smooth+[False,False])


def _wheels(b,m,axles,w,r,bus):
    """Compressed contact patch, rounded shoulder, steel rim and a dished hub."""
    n = 32 if bus else 24
    # Two extra sections bear the load on either shoulder of the tyre.
    angles = sorted([tau*i/n for i in range(n)]+[1.5*pi-.122,1.5*pi+.122])
    n = len(angles)
    depth = .245 if bus else .206
    for y in axles:
        for d in (-1,1):
            outside = w-.029
            def pt(a,rho,recess):
                return d*(outside-recess), y+rho*cos(a), max(0.,r-.005+rho*sin(a))
            def band(mat,profile):
                points = [pt(a,r*rr,gap*depth) for rr,gap in profile for a in angles]
                faces = []
                for j in range(len(profile)-1):
                    for k in range(n):
                        a = j*n+k
                        c = j*n+(k+1)%n
                        f = (a,c,c+n,a+n)
                        faces.append(f if d>0 else f[::-1])
                b.mesh(points,faces,mat,smooth=True)
            band(m["rubber"],((.63,1.),(.88,1.04),(.975,.93),(1.,.8),
                              (1.,.21),(.977,.1),(.896,.018),(.76,0.),(.646,.024)))
            band(m["bright"],((.65,.04),(.62,.008),(.586,.008),(.55,.068)))
            b.cylinder(pt(0.,0.,depth),pt(0.,0.,.015),r*.561,m["alloy"],n)
            b.cylinder(pt(0.,0.,.016),pt(0.,0.,-.009),r*.257,m["bright"],16,r2=r*.206)
            for i in range(10 if bus else 6):
                a = i*tau/(10 if bus else 6) + .23*y
                b.cylinder(pt(a,r*.426,.016),pt(a,r*.426,.011),r*.081,m["liner"],7)
                if bus:
                    b.cylinder(pt(a,r*.17,-.008),pt(a,r*.17,-.016),.014,m["alloy"],6)
                else:
                    b.beam(pt(a+.29,r*.22,.002),pt(a+.36,r*.6,.006),.038,.023,m["bright"])


def _skirt(b,m,paint,ends,w,axles,r,height,bus):
    """Continuous outer skin around real open wheel wells, with sill returns."""
    front,rear = ends
    cut = r+.048
    bottom = .249 if bus else .156
    knots = [front,front+.038,front+.118,front+.21,rear-.21,rear-.118,rear-.038,rear]
    for y in axles:
        knots.extend(y+cut*cos(pi*j/20.) for j in range(21))
        knots.extend((y-cut-.015,y+cut+.015))
    stations = sorted(knots)
    inset = .316 if bus else .246
    b.box((0.,(front+rear)*.5,.5*(bottom+height)),
          (2*(w-inset),rear-front-.01,height-bottom),m["liner"])
    for d in (-1,1):
        verts, faces = [], []
        for i,y in enumerate(stations):
            distance = min(abs(y-v) for v in axles)
            z = r-.005+sqrt(max(0.,cut*cut-distance**2)) if distance<=cut+.0001 else bottom
            outer = w-.159*max(0.,1.-min(y-front,rear-y)/.211)**2.84
            verts.extend((d*x,y,h) for x,h in (
                (w-inset-.008,z),(outer-.039,z),(outer-.012,z+.014),
                (outer,z+.043),(outer,height-.021),(outer-.012,height)))
            if i:
                for j in range(5):
                    k = (i-1)*6+j
                    face = (k,k+6,k+7,k+1)
                    faces.append(face if d>0 else face[::-1])
        b.mesh(verts,faces,paint,smooth=True)
        for axle in axles:
            edge = [(d*(w-.007),axle+cut*cos(j*pi/20.),r-.005+cut*sin(j*pi/20.))
                    for j in range(21)]
            for a,c in zip(edge,edge[1:]):
                b.cylinder(a,c,.016 if bus else .011,m["ash"] if bus else paint,6)
            b.box((d*(w-.14),axle+cut+.018,bottom+.023),(.219,.032,.208),m["rubber"])
    for end,sign in ((front,-1),(rear,1)):
        b.box((0.,end-sign*.046,.5*(bottom+height)),(2*w-.295,.096,height-bottom),paint)
    _wheels(b,m,axles,w,r,bus)


def _display(b,m,y,z,d,pattern):
    """Opaque route housing with independent, inset amber LED segments."""
    b.box((0.,y-d*.065,z+.056),(1.817,.151,.314),m["liner"])
    b.box((0.,y,z),(1.68,.047,.274),m["liner"])
    for j,bits in enumerate(pattern):
        for i,(x,h) in enumerate(((0.,1.),(1.,.5),(1.,-.5),(0.,-1.),
                                   (-1.,-.5),(-1.,.5),(0.,0.))):
            if bits & (1<<i):
                dims = (.081,.009,.018) if x==0 else (.018,.009,.067)
                b.box(((j-1)*.139+x*.043,y+d*.026,z+h*.087),dims,m["display"])


def _bus(b,m,body,stripe,length,pattern):
    h = length/2.
    w = 1.249
    axles = (-h+2.56,h-3.08)
    _skirt(b,m,body,(-h,h),w,axles,.495,1.117,True)
    _shell(b,body,((1.109,1.235,-h+.008,h-.008,.193),
                   (1.136,1.247,-h-.006,h+.006,.19),(1.285,1.249,-h-.025,h+.021,.187)))
    _shell(b,m["glass"],((1.279,1.242,-h-.018,h+.015,.193),
                          (1.827,1.24,-h-.037,h+.013,.21),
                          (2.622,1.224,-h+.06,h-.016,.218),
                          (2.922,1.216,-h+.129,h-.054,.218)))
    _shell(b,stripe,((2.879,1.222,-h+.105,h-.036,.208),
                     (2.985,1.238,-h+.131,h-.068,.203),(3.068,1.19,-h+.19,h-.11,.213),
                     (3.114,1.079,-h+.31,h-.225,.248)))
    _shell(b,m["cotton"],((3.107,.899,-1.416,2.674,.156),(3.255,.831,-1.327,2.573,.158),
                          (3.291,.749,-1.152,2.48,.172)))
    for vent in (-.684,.548,1.777):
        b.cylinder((0.,vent,3.283),(0.,vent,3.304),.438,m["ash"],16)
        for k in range(-3,4):
            b.box((0.,vent+k*.1,3.308),(.83-abs(k)*.06,.038,.012),m["alloy"])
    # Dark return inside each pillar, continuous waist rail and handholds.
    for d in (-1,1):
        b.box((d*1.247,0.,1.175),(.014,length-.349,.074),stripe)
        b.box((d*1.243,0.,1.29),(.018,length-.352,.048),m["liner"])
        b.box((d*1.23,.024,2.58),(.022,length-.56,.034),m["liner"])
        b.box((d*1.225,.006,2.88),(.035,length-.57,.058),m["liner"])
        for i in range(9):
            y = -h+.232+(length-.46)*i/8
            b.beam((d*1.227,y,1.275),(d*1.209,y,2.918),.065 if i in (0,8) else .045,
                   .098 if i in (0,8) else .068,m["liner"])
        for y in (-h+.578, -h+1.914, .25,h-1.51,h-.642):
            b.box((d*1.249,y,.611),(.01,.115,.054),m["amber"])
        for j in range(10):
            y = -h+2.05+.79*j
            if d<0 and abs(y-.21)<.84:
                continue
            b.box((d*.911,y,1.531),(.421,.115,.547),m["seat"])
            if j%2==0:
                b.cylinder((d*.676,y,1.284),(d*.676,y,2.849),.019,m["sun"],7)
        b.cylinder((d*.741,-h+.26,2.632),(d*.741,h-.29,2.632),.023,m["sun"],7)
        b.box((d*1.243,h-1.327,1.858),(.024,1.018,1.048),body)
        for j in range(8):
            b.box((d*1.258,h-1.318,1.57+.073*j),(.024,.815,.035),m["ash"])
    # Two glazed curbside double doors on the right of the direction of travel.
    for y in (-h+1.023,.135):
        b.box((-1.26,y,1.527),(.028,1.336,2.411),m["liner"])
        for d in (-1,1):
            b.box((-1.278,y+.321*d,1.609),(.018,.572,1.926),m["glass"])
            b.box((-1.29,y+.321*d,.704),(.011,.58,.081),stripe)
            b.box((-1.29,y+.321*d,1.476),(.011,.58,.047),m["bright"])
        b.box((-1.285,y,.332),(.061,1.36,.083),m["alloy"])
    # Rear cooling intake, bumper wrap, fleet ID plate and upright rear lamps.
    b.box((0.,h+.034,1.562),(2.149,.073,.586),body)
    b.box((0.,h+.032,.96),(1.57,.078,.389),m["liner"])
    for j in range(6):
        b.box((0.,h+.078,.805+j*.062),(1.571,.041,.031),m["ash"])
    for d in (-1,1):
        b.box((d*.98,h+.04,1.225),(.17,.056,1.608),m["liner"])
        for j,k in enumerate(("tail","lamp","tail","amber")):
            b.box((d*.98,h+.077,.59+j*.217),(.129,.039,.175),m[k])
        b.box((d*.869,-h-.036,.733),(.411,.086,.254),m["liner"])
        for i in range(2):
            b.cylinder((d*(.784+.169*i),-h-.074,.741),
                       (d*(.784+.169*i),-h-.098,.741),.075,m["lamp"],12)
        b.cylinder((d*1.118,-h+.41,2.624),(d*1.442,-h-.31,2.724),.032,m["liner"],8)
        b.box((d*1.431,-h-.296,2.486),(.148,.189,.497),m["liner"])
        b.box((d*1.431,-h-.196,2.486),(.131,.012,.428),m["alloy"])
        b.beam((d*.737,-h-.049,1.308),(d*.491,-h-.065,1.766),.024,.032,m["liner"])
        b.beam((d*.131,-h-.064,1.701),(d*.902,-h-.058,1.843),.035,.024,m["liner"])
        b.box((0.,d*(h+.011),.403),(2.257,.115,.191),stripe)
        b.box((0.,d*(h+.074),.519),(2.121,.031,.041),m["alloy"])
        b.box((0.,d*(h+.081),.519),(.471,.036,.158),m["honey"])
        b.box((0.,d*(h+.101),.519),(.358,.012,.049),m["liner"])
    _display(b,m,h+.012,2.711,1,pattern)
    _display(b,m,-h+.011,2.712,-1,pattern)


def _saloon(b,m,paint,tall=False):
    """Rounded shoulders over the four wells; short estate and saloon roofs."""
    w = .932 if tall else .903
    half = 2.345 if tall else 2.268
    h = .936 if tall else .839
    r = .351 if tall else .323
    fore = -1.405 if tall else -1.35
    back = 1.341 if tall else 1.315
    _skirt(b,m,paint,(-half,half),w,(fore,back),r,h,False)
    _shell(b,paint,((h-.047,w-.006,-half+.028,half-.023,.16),
                    (h+.022,w-.02,-half+.149,half-.074,.204),
                    (h+.079,w-.065,-1.307,half-.225,.195),
                    (h+.093,w-.083,-1.14,1.813,.17)))
    rear_top = 1.691 if tall else .944
    top = 1.682 if tall else 1.459
    _shell(b,m["glass"],((h+.089,w-.088,-1.198,1.811,.154),
                         (top-.191,w-.132,-.708,(rear_top+1.811)*.5,.183),
                         (top-.067,w-.192,-.398,rear_top,.178)))
    _shell(b,paint,((top-.087,w-.178,-.433,rear_top+.025,.183),
                    (top-.042,w-.196,-.368,rear_top-.02,.189),
                    (top-.009,w-.256,-.298,rear_top-.126,.165),
                    (top,w-.362,-.219,rear_top-.229,.111)))
    for d in (-1,1):
        waist = d*(w-.08)
        roof = d*(w-.187)
        b.beam((waist,-1.152,h+.098),(roof,-.429,top-.059),.081,.077,paint)
        b.beam((waist,.347,h+.088),(roof,.319,top-.062),.109,.068,m["liner"])
        b.beam((waist,1.651,h+.094),(roof,rear_top-.063,top-.057),.128,.119,paint)
        b.beam((waist,-1.151,h+.089),(waist,1.667,h+.089),.021,.017,m["bright"])
        b.beam((d*(w-.044),-.98,h+.093),(d*(w+.103),-.969,h+.177),.048,.047,m["liner"])
        b.cylinder((d*(w-.016),-.976,h+.186),(d*(w+.158),-.994,h+.191),
                   .057,paint,10,.046)
        for y in (.173,1.103):
            b.box((d*w,y,h-.093),(.023,.153,.027),m["bright"])
        b.box((d*(w-.021),.367,.5*h+.092),(.049,.012,h-.224),m["ash"])
        b.box((d*w,-.04,.207),(.024,1.734,.045),m["liner"] if tall else paint)
        for y in (-.076,.948):
            b.box((d*.394,y,h+.139),(.398,.113,.381),m["ash"])
            b.box((d*.394,y-.017,h+.35),(.228,.093,.144),m["liner"])
        # The two curved clusters wrap around the fender instead of staying
        # on a flat end plate. Reverse traffic shows the front faces.
        for end,lamp in ((-1,"lamp"),(1,"tail")):
            z = h-.165 if end<0 else h-.104
            b.beam((d*.391,end*(half+.016),z),
                   (d*(w-.17),end*(half+.014),z+.012),.083,.122,m[lamp])
            b.beam((d*(w-.17),end*(half+.014),z+.012),
                   (d*(w-.013),end*(half-.133),z+.034),.075,.122,m[lamp])
            b.beam((d*(w-.013),end*(half-.133),z+.034),
                   (d*w,end*(half-.399),z+.055),.041,.099,m[lamp])
        b.box((d*.61,-half-.017,.352),(.192,.064,.094),m["liner"])
        b.box((d*.602,-half-.051,.366),(.144,.008,.034),m["lamp"])
        b.box((0.,d*(half+.027),.496),(.465,.062,.154),m["plate"])
        b.box((0.,d*(half+.061),.496),(.361,.013,.038),m["cotton"])
    b.box((0.,-half-.009,h-.211),(.796,.048,.221),m["liner"])
    for k in range(4):
        b.box((0.,-half-.036,h-.281+k*.049),(.792,.012,.013),m["bright"])
    b.box((0.,-half-.014,.284),(1.069,.043,.106),m["liner"])
    b.box((0.,half+.016,h-.121),(.917,.046,.037),m["bright"])


def _passenger(b,m,index,scale,coat):
    """Summer layers, two planted feet, asymmetric arm poses and shoulder bags."""
    def link(a,z,r,s,cloth,n=8):
        b.cylinder(tuple(q*scale for q in a),tuple(q*scale for q in z),
                   r*scale,cloth,n,r2=s*scale)

    def shell(mat,rows):
        _shell(b,mat,[tuple(scale*u for u in row) for row in rows],3)

    lead = (1 if index%2 else -1)
    trouser = m["denim" if index%3 else "ink"]
    for d in (-1,1):
        y = d*lead*(.053+.024*(index%3))
        hip = (d*.089,.0,.871)
        knee = (d*.091,y*.51-.052,.475)
        ankle = (d*.114,y,.093)
        link(hip,knee,.099,.074,trouser)
        link(knee,ankle,.078,.054,trouser)
        b.box((scale*d*.114,scale*(y-.057),scale*.047),
              (scale*.116,scale*.252,scale*.094),m["ash" if index%2 else "ink"])
        shoulder = (d*.176,-.024,1.361)
        elbow = (d*.229,.026 if d==lead else -.071,1.109)
        if d==lead and index in (1,4):
            hand = (d*.078,-.283,1.289)
            b.box(tuple(scale*u for u in (hand[0],hand[1],hand[2]+.042)),
                  (.078,.017,.134),m["ink"])
        else:
            hand = (d*.239,-.047 if d==lead else -.162,.846+.018*index)
        link(shoulder,elbow,.083,.057,coat)
        link(elbow,hand,.054,.034,m["skin"] if index%2 else coat)
        link(hand,(hand[0],hand[1]-.023,hand[2]-.078),.039,.032,m["skin"])
    shell(coat,((.778,.193,-.126,.122,.08),(.919,.173,-.132,.112,.07),
                (1.197,.181,-.167,.113,.096),(1.349,.217,-.163,.094,.091),
                (1.408,.164,-.117,.073,.081),(1.44,.077,-.094,.037,.053)))
    link((0.,-.03,1.38),(0.,-.055,1.55),.057,.059,m["skin"])
    shell(m["skin"],((1.482,.05,-.157,-.019,.041),(1.545,.088,-.172,.038,.068),
                     (1.637,.084,-.161,.037,.073),(1.679,.058,-.134,.006,.048)))
    shell(m["hair"],((1.589,.094,-.06,.054,.042),(1.643,.097,-.175,.052,.074),
                     (1.701,.083,-.141,.024,.073),(1.722,.053,-.114,.003,.051)))
    if index%3!=1:
        b.box((0.,.152*scale,1.137*scale),(.284*scale,.143*scale,.394*scale),m["ink"])
        for d in (-1,1):
            link((d*.134,.179,1.289),(d*.143,-.054,1.417),.019,.021,m["ink"])
            link((d*.143,-.054,1.417),(d*.134,-.137,1.293),.02,.017,m["ink"])


# Centres behind the bridge. Reserve both the shadow and the full first
# eighteen metres of the southern approach. Yaw pi turns the local nose north.
_BUSES = (
    (-8.80,-43.45,0., "sun","sun",11.63,(79,109,91)),
    (-5.25,-39.25,0., "bone","sun",11.12,(79,91,63)),
    ( 8.75,-34.80,pi, "bone","sun",11.84,(79,79,91)),
    (15.75,-25.10,pi, "bone","red",11.52,(109,63,111)),
    (12.25,-69.52,pi, "blue","bone",11.91,(102,111,125)),
)
_CARS = (
    ( 5.25,-24.08,pi,"bone",False),
    ( 8.75,-60.51,pi,"champagne",True),
    (12.25,-47.84,pi,"slate",False),
    (15.75,-80.66,pi,"bone",True),
    (-1.75,-71.43,0.,"champagne",False),
    ( 1.75,-85.25,0.,"slate",True),
    (-5.25,-97.82,0.,"bone",False),
)
_WAIT = (
    (-11.92, 1.54,.68,1.04,"sage"),
    (-13.68, -.99,1.32,.99,"clay"),
    (-11.63,-3.81,2.3,.93,"cotton"),
    (-12.28,-36.67,.98,.98,"cotton"),
    (-12.63,-38.21,1.24,.94,"sage"),
    (-12.18,-41.17,2.20,1.03,"sand"),
    (-12.44,-44.38,1.66,1.00,"ink"),
    (-11.97,-46.46,.98,.95,"clay"),
    (-12.55,-49.83,1.23,1.01,"cotton"),
    (-12.13,-52.56,2.72,.97,"blue"),
)


def build_traffic(ir, root):
    """Append original static vehicles and commuters in the supplied street frame."""
    palette = _palette(ir)
    for x,y,angle,body,belt,length,display in _BUSES:
        _bus(root.child((x,y,0.),angle),palette,palette[body],palette[belt],length,display)
    for x,y,angle,paint,tall in _CARS:
        _saloon(root.child((x,y,0.),angle),palette,palette[paint],tall)
    for i,(x,y,angle,scale,coat) in enumerate(_WAIT):
        _passenger(root.child((x,y,.15),angle),palette,i,scale,palette[coat])
