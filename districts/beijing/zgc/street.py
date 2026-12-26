"""Zhongguancun Avenue, a street-level section under the pedestrian bridge."""
from random import Random


def build_street(ir, root):
    rng = Random(711)
    def mat(name, base, rough=.76, metal=0., kind="plain"):
        return ir.mat("ZGC_S_"+name, base, kind, rough, metal)

    tar = mat("Asphalt", "#494c50", .84, kind="asphalt")
    darker = mat("Overlay", "#414549", .81, kind="asphalt")
    edge = mat("Joint", "#25282a")
    white = mat("Paint", "#dbd7c6", .65)
    yellow = mat("BusLine", "#de9344", .61)
    tiles = [mat("Tile"+str(i), tone) for i, tone in enumerate(("#a29e98", "#a3a29f", "#959391"))]
    concrete = mat("Kerb", "#8b8b88")
    steel = mat("Brushed", "#939b9e", .44, .56)
    black = mat("Lamp", "#3b474b", .36, .58)
    roof = mat("Roof", "#4c6469", .33, .6)
    glass = mat("BusGlass", "#729697", .19, kind="glass")
    red = mat("Signal", "#953929", .4)
    blue = mat("Stop", "#225771", .37)

    def box(x,y,z,l,w,h,m):
        root.box((x,y,z),(l,w,h),m)

    box(0,-319,-.401,410,722,.46,tar)
    box(4.5,-246,-.09,31,576,.18,tar)
    # Continuous ground under the far façades. End the road past the visible
    # horizon, without claiming an actual intersection or a shared endpoint.
    box(0,-607,0.,340,146,.30,concrete)
    box(-101,-246,0.,138,576,.30,concrete)
    box(103,-246,0.,134,576,.30,concrete)
    for x,w in ((-21.5,21),(28,16)):
        box(x,-453.25,0.,w,161.50,.30,concrete)
    # Unequal patches and long seams at the curb and bus stopping area.
    for x in (-10.6,-7,-3.5,0,3.5,7,10.5,14,17.5):
        for j in range(21):
            y = 35-j*18
            box(x+.34,y,.0007,.02,17.97,.001,darker)
            if rng.random()<.41:
                box(x+1.54,y,.001,rng.uniform(.41,2.44),rng.uniform(1.,7.42),.001,darker)
    # The darker wheel paths only run over short stretches. Avoid perfectly
    # straight gradients and leave clear gaps in the otherwise long ribbons.
    wear = Random(44)
    polish = mat("Polish", "#45474a", .68, kind="asphalt")
    worn = mat("Sanded", "#535356", .77, kind="asphalt")
    for lane in (-8.8,-5.25,-1.75,1.75,5.25,8.75,12.25,15.75):
        for delta in (-.89,.89):
            for start in (29, -17, -68):
                x=lane+delta+wear.uniform(-.06,.06)
                verts=[]
                for j in range(14):
                    w=wear.uniform(.075,.182) if 0<j<13 else .015
                    x+=wear.uniform(-.03,.03)
                    y=start-3*j+wear.uniform(-.48,.48)
                    verts.extend(((x-w,y,.0019),(x+w,y,.0019)))
                root.mesh(verts, [(k,k+2,k+3,k+1) for k in range(0,26,2)],
                          [wear.choice((polish,polish,worn))]*13)
    for px,py,dx,dy,n in ((-6.66,17,.025,-.48,49),(-7,8,.33,.013,11),
                          (-.38,14,-.023,-.4,26),(-3.6,6,.32,.02,11),
                          (-9.6,4,.23,.02,7),(1.,-15,-.32,-.03,15)):
        for j in range(n):
            qx=px+dx+wear.uniform(-.042,.042)
            qy=py+dy+wear.uniform(-.045,.045)
            root.beam((px,py,.0025),(qx,qy,.0025),wear.uniform(.01,.029),.001,edge)
            px,py=qx,qy
    for x in (-7.,-3.5,0.,7.,10.5,14.,17.5):
        for j in range(44):
            box(x,39-9*j,.003,.148,4.04,.004,white)
    for x in (-10.6,-7.21,3.21,3.79,19.64):
        box(x,-165,.004,.115,410,.004,yellow if x in (-7.21,3.21,3.79) else white)
    # Polished edge stones, a continuous pavement, periodic gully slots.
    for x, side, w in ((-11.,-1,21.),(20.,1,16.)):
        box(x+side*w/2,-165,.065,w,415,.13,concrete)
        for k in range(138):
            y=40.-k*3.
            box(x+side*.105,y,.074,.204,2.986,.152,rng.choice(tiles))
            box(x+side*(w+.21)/2,y,.14,w-.21,2.985,.02,rng.choice(tiles))
            if k%11==0:
                box(x-side*.2,y,.004,.33,.74,.008,black)
                for j in range(12):
                    box(x-side*.2,y-.315+j*.057,.01,.32,.023,.009,steel)
        for y in (23,-42,-102,-162,-222,-282):
            foot=x+side*1.09
            root.cylinder((foot,y,.15),(foot,y,9.9),.135,steel,12,.066)
            root.cylinder((foot,y,.16),(foot,y,1.25),.194,black,12,.151)
            root.beam((foot,y,9.4),(foot-side*3.9,y,10.9),.111,.13,steel)
            box(foot-side*4.,y,10.92,1.04,.39,.119,black)
            box(foot-side*4.,y,10.854,.92,.34,.026,white)

    # Mesh safety median. Do not cover the centre of the driving lanes.
    for k in range(118):
        y = 39.-k*2.8
        box(3.5,y,.068,.354,.293,.136,concrete)
        box(3.5,y,.599,.066,.066,.996,steel)
        for z in (.213,1.031):
            box(3.5,y-1.4,z,.051,2.80,.048,steel)
        for i in range(1,16):
            box(3.5,y-i*.175,.622,.021,.019,.79,steel)
    # The passenger area behind the western bus stop.
    for y in (-38.,-45.,-52.):
        box(-13.17,y,3.42,3.96,6.94,.156,roof)
        box(-11.17,y,3.377,.075,6.94,.202,steel)
        box(-11.119,y,3.406,.036,6.72,.076,red)
        box(-14.63,y,1.663,.048,6.68,2.56,glass)
        for dy in (-3.32,0.,3.32):
            box(-14.55,y+dy,1.76,.128,.13,3.22,steel)
            box(-13.12,y+dy,3.238,3.68,.12,.122,black)
        box(-14.03,y,.638,.59,3.97,.092,steel)
        for dy in (-1.58,1.58):
            box(-14.03,y+dy,.37,.42,.094,.458,black)
        box(-14.47,y,1.94,.126,2.08,1.72,blue)
        for k in range(4):
            box(-14.4,y,2.48-k*.214,.016,1.78-k*.242,.071,white)
    for y in (-19,-71,-129):
        for r,m,z in ((.41,black,.002),(.365,darker,.005),(.226,black,.007)):
            root.cylinder((1.54,y,z),(1.54,y,z+.003),r,m,32)
