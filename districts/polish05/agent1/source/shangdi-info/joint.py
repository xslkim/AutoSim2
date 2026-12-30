"""Architecture study. Retain original podium outline, infer upper silhouette from SD_01 and N01-SC."""
from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

SHICHUANG_TOWER_OSM = [
    (-13001.47, 14043.45),
    (-12997.12, 14034.56),
    (-12998.03, 14029.76),
    (-12992.89, 14028.74),
    (-12985.43, 14027.25),
    (-12973.30, 14029.76),
    (-12956.12, 14038.20),
    (-12952.91, 14037.52),
    (-12950.17, 14034.78),
    (-12945.81, 14034.78),
    (-12942.01, 14036.49),
    (-12906.65, 14052.33),
    (-12916.95, 14075.37),
    (-12959.78, 14055.75),
    (-12962.99, 14061.92),
    (-12966.66, 14065.34),
    (-12972.38, 14062.83),
    (-12972.61, 14058.72),
    (-13000.10, 14045.95),
]

SHICHUANG_PODIUM_OSM = [
    (-12992.89, 14028.74),
    (-12980.82, 14002.95),
    (-12973.36, 14005.97),
    (-12972.15, 14003.46),
    (-12968.85, 14005.10),
    (-12964.04, 14009.77),
    (-12956.48, 14012.28),
    (-12949.03, 14013.77),
    (-12950.41, 14016.27),
    (-12934.76, 14022.95),
    (-12942.01, 14036.49),
    (-12945.81, 14034.78),
    (-12950.17, 14034.78),
    (-12952.91, 14037.52),
    (-12956.12, 14038.20),
    (-12973.30, 14029.76),
    (-12985.43, 14027.25),
]


def shichuang_palette(ir, prefix: str = "SC_W_") -> dict:
    return {
        "terra_main": ir.mat(f"{prefix}TerraMain", "#bf7966", rough=0.64),
        "terra_dark": ir.mat(f"{prefix}TerraDark", "#8c5142", rough=0.72),
        "terra_trim": ir.mat(f"{prefix}TerraTrim", "#d4aa98", rough=0.58),
        "ribbon_glass": ir.mat(f"{prefix}RibbonGlass", "#536381", kind="facade_glass", rough=0.08, metal=0.20),
        "hinge_glass": ir.mat(f"{prefix}HingeGlass", "#586989", kind="facade_glass", rough=0.07, metal=0.26),
        "mullion_silver": ir.mat(f"{prefix}MullionSilver", "#b8bfc6", kind="metal", rough=0.32, metal=0.58),
        "mullion_dark": ir.mat(f"{prefix}MullionDark", "#282e36", kind="metal", rough=0.38, metal=0.48),
        "podium_white": ir.mat(f"{prefix}PodiumWhite", "#eceee9", rough=0.46),
        "podium_seam": ir.mat(f"{prefix}PodiumSeam", "#c3c7cc", rough=0.54),
        "pilotis_col": ir.mat(f"{prefix}PilotisColumn", "#e2e3df", rough=0.52),
        "podium_glass": ir.mat(f"{prefix}PodiumGlass", "#2c404d", kind="facade_glass", rough=0.08),
        "soffit_warm": ir.mat(f"{prefix}CanopySoffit", "#efe0bf", rough=0.38, emit=0.45),
        "logo_blue": ir.mat(f"{prefix}LogoBlue", "#1c6ab5", kind="paint", rough=0.35),
        "logo_red": ir.mat(f"{prefix}LogoRed", "#c6362c", kind="paint", rough=0.35),
        "monument_stone": ir.mat(f"{prefix}MonumentGranite", "#b79e88", kind="stone", rough=0.68),
        "plinth": ir.mat(f"{prefix}Plinth", "#5a5c60", rough=0.78),
    }


def build(
    ir,
    target_scope,
    *,
    scope_origin_xy: tuple[float, float] = (0.0, 0.0),
    clip_x_max: float | None = None,
    clip_y_max: float | None = None,
) -> dict:

    p = shichuang_palette(ir)
    ox, oy = scope_origin_xy
    x_lim = 1e9 if clip_x_max is None else float(clip_x_max)
    y_lim = 1e9 if clip_y_max is None else float(clip_y_max)
    clip_rect = sbox(-1e6, -1e6, x_lim, y_lim)

    def emit_poly(poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
        c = poly.intersection(clip_rect)
        if c.is_empty:
            return
        loc = translate(c, xoff=-ox, yoff=-oy)
        target_scope.extrude_shapely(loc, z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)

    # The end wall is solid. Slabs cantilever past recessed glazing on its south-east side.
    p['alt']=ir.mat('StudySCAlternatingGlass','#546989',kind='facade_glass',rough=.105,metal=.23)
    p['tile']=ir.mat('StudySCTileJoint','#a36959',rough=.72)
    for key,col,kind,r,m in [
        ('clear','#83929e','glass',.055,.13),('northpane','#304661','facade_glass',.105,.52),
        ('sky','#53697f','facade_glass',.08,.47),('cap','#415066','metal',.36,.42),
        ('bronze','#4c5258','metal',.3,.63),('shadow','#1a232a','paint',.77,.05),
        ('wood','#996948','paint',.62,.03),('frit','#bad5db','paint',.47,.05),
        ('honed','#a49e94','stone',.41,.13),('leaf','#63703b','leaf',.81,.02),
        ('blind','#7f8581','paint',.71,.01),('brass','#b99565','metal',.43,.47)]:
        p[key]=ir.mat('SC_W_Detail_'+key,col,kind=kind,rough=r,metal=m)
    p['light']=ir.mat('SC_W_LobbyLight','#ffdfaa',rough=.32,emit=2.25)
    z0, top, n = 8.32, 44.25, 10
    fh=(top-z0)/n
    curve=[]
    for i in range(29):
        t=i/28
        curve.append(tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c for a,b,c in
                           [(-13009.,-12999.,-12976.),(14030.2,14014.8,14028.4)]))
    # Step the west end back around the frozen neighbour's south-east corner.
    wall=[(-13012.55,14035.1),(-13010.0,14030.7)]
    fold=(-12958.2,14036.1)
    east=(-12906.65,14052.33)
    shell=Polygon(wall+curve+[fold,east]+SHICHUANG_TOWER_OSM[12:18]+[(-13002.4,14045.9),(-13000.12,14039.99)])
    loggia=sbox(-13013.,14022.,-13005.3,14036.)
    end=Polygon(wall+[(-13006.6,14032.45),(-13008.6,14036.58)])
    emit_poly(end.buffer(.09,join_style=2),z0,top+.81,p['terra_main'])
    # Actual inset glazing and the side returns of the balconies.
    glass=shell.buffer(-.48).difference(loggia)
    for i in range(n):
        z=z0+i*fh
        emit_poly(shell,z,z+1.46,p['terra_main'])
        emit_poly(shell.buffer(.02),z+.11,z+.15,p['tile'])
        emit_poly(shell,z+fh-.20,z+fh,p['terra_dark'])
        emit_poly(glass,z+1.46,z+fh-.20,p['ribbon_glass'])
        emit_poly(shell.intersection(loggia),z+1.46,z+1.50,p['terra_trim'])
        for j,(a,b) in enumerate(zip(curve,curve[1:])):
            if a[0]<-13005.15:continue
            angle=math.atan2(b[1]-a[1],b[0]-a[0])
            bay=target_scope.child((a[0]-ox,a[1]-oy,z),angle)
            length=math.dist(a,b)
            bay.box((0.,.39,2.43),(.064,.16,1.92),p['mullion_dark'])
            bay.box((length/2,.39,2.93),(length,.11,.055),p['mullion_dark'])
            if (j*19+i*37)%13 in (1,3,8,9):
                bay.box((length/2,.44,2.43),(length-.08,.022,1.85),p['alt'])
            # Vent lights, transoms, metal drip edges and uneven internal shades.
            bay.box((length/2,.166,1.478),(length,.34,.048),p['bronze'])
            bay.box((length/2,.37,3.31),(length,.074,.06),p['bronze'])
            bay.box((length/2,.32,2.92),(length,.08,.047),p['mullion_silver'])
            bay.box((length/2,.31,3.12),(.045,.09,.39),p['bronze'])
            bay.box((length/2,.283,2.42),(length-.07,.026,1.82),p['clear'])
            bay.box((0.,.249,2.42),(.054,.089,1.84),p['mullion_dark'])
            bay.box((length/2,.243,2.95),(length,.082,.041),p['bronze'])
            if (j//2+i*3)%7 in (1,4):
                shade=.54+.21*((j*13+i*21)%5)
                bay.box((length/2,.409,3.29-shade/2),(length-.11,.027,shade),p['blind'])
                bay.box((length/2,.37,3.29-shade),(length-.11,.046,.036),p['bronze'])
            if j%4==0:
                bay.box((0.,-.01,.78),(.025,.035,1.32),p['tile'])
    # From the end of the ribbon to the connector and along the east wing,
    # masonry surrounds individual punched openings. The common glass plane
    # is set back behind each reveal.
    for a,b,count in ((curve[-1],fold,3),(fold,east,14)):
        yaw=math.atan2(b[1]-a[1],b[0]-a[0])
        face=target_scope.child((a[0]-ox,a[1]-oy,z0),yaw)
        step=math.dist(a,b)/count
        visible=min(math.dist(a,b), (x_lim-.4-a[0])/math.cos(yaw))
        count=max(1,round(visible/step))
        step=visible/count
        for j in range(count):
            at=step*j
            for k in range(n):
                z=fh*k
                for sign in (-1,1):
                    width=(step-1.23)/2
                    face.box((at+step/2+sign*(step-width)/2,.19,z+2.425),
                             (width,.41,1.95),p['terra_main'])
                face.box((at+step/2,.19,z+3.24),(1.23,.41,.32),p['terra_main'])
                face.box((at+step/2,.07,z+1.51),(1.22,.30,.1),p['terra_trim'])
                face.box((at+step/2,.30,z+2.65),(1.23,.12,.06),p['mullion_dark'])
    emit_poly(shell,top,top+.81,p['terra_main'])
    emit_poly(shell.buffer(.055),top+.81,top+.95,p['terra_trim'])
    roof=shell.intersection(sbox(-13009.,14017.,-12974.,14042.))
    emit_poly(roof.buffer(-.55),top+.95,top+2.18,p['terra_main'])
    # A narrow glazed joint and two light-coloured returns.
    hx,hy=fold
    for a,b,w in ((fold,curve[-1],3.0),(fold,east,2.8)):
        yaw=math.atan2(b[1]-a[1],b[0]-a[0])
        face=target_scope.child((hx-ox,hy-oy,z0),yaw)
        face.box((3.08,0.,(top+.92-z0)/2),(w,1.1,top+.92-z0),p['podium_white'])
    target_scope.cylinder((hx-ox,hy-oy,z0),(hx-ox,hy-oy,top+1.12),3.14,p['hinge_glass'],36)
    for k in range(1,n+1):
        h=z0+k*fh
        target_scope.cylinder((hx-ox,hy-oy,h-.05),(hx-ox,hy-oy,h+.05),3.19,p['mullion_silver'],36)
    for k in range(13):
        a=k*math.pi/12+math.pi
        x,y=hx+3.133*math.cos(a)-ox,hy+3.133*math.sin(a)-oy
        target_scope.box((x,y,(z0+top+1.)/2),(.054,.054,top+1.-z0),p['mullion_silver'])

    # Recessed two-level lobby, visible white intermediate slab and exposed supports.
    emit_poly(shell.buffer(-2.36),.15,7.72,p['podium_glass'])
    emit_poly(shell.buffer(-2.00),4.31,7.55,p['frit'])
    emit_poly(shell.buffer(-.65),3.92,4.34,p['podium_white'])
    emit_poly(shell,7.60,z0,p['podium_white'])
    for x,y in [wall[0],wall[1]]+curve[2:23:5]:
        target_scope.cylinder((x-ox,y-oy,.15),(x-ox,y-oy,7.72),.38,p['pilotis_col'],16)

    for j,(a,b) in enumerate(zip(curve[:17],curve[1:18])):
        front=target_scope.child((a[0]-ox,a[1]-oy,.0),math.atan2(b[1]-a[1],b[0]-a[0]))
        width=math.dist(a,b)
        for h in (2.08,5.94):
            front.box((width/2,1.65,h),(width-.02,.037,3.37),p['clear'])
            front.box((0.,1.59,h),(.057,.14,3.48),p['mullion_silver'])
            for k in range(5):
                front.box(((k+.5)*width/5,1.80+.038*(k%2),h),
                          (.20*width,.051,3.34),p['blind' if (k+j)%4==0 else 'frit'])
        front.box((width/2,.12,4.06),(width,.47,.18),p['bronze'])
    # North side of the brick wing, read from N01-SJ-R. The two glazed stairs
    # are distinct from the original south-east hinge. All dimensions are estimates.
    p['north_tile']=ir.mat('SC05_NorthClinker','#77483f',rough=.73)
    p['north_lintel']=ir.mat('SC05_Reveal','#503d3a',rough=.82)
    p['north_joint']=ir.mat('SC05_TileJoint','#85574c',rough=.78)
    p['north_lite']=ir.mat('SC05_Glint','#596773',kind='facade_glass',rough=.19,metal=.22)
    for a,b,count in [((-12972.61,14058.72),(-13002.4,14045.9),9),
                      ((-12926.2,14071.13),(-12959.78,14055.75),10)]:
        frame=target_scope.child((a[0]-ox,a[1]-oy,z0),math.atan2(b[1]-a[1],b[0]-a[0]))
        step=math.dist(a,b)/count
        for j in range(count):
            x=step*(j+.5)
            for k in range(n):
                z=k*fh
                # Full-height brick surrounds. Negative local y points out of the north face.
                color=p['north_tile']
                for d in (-1,1):
                    frame.box((x+d*(step+1.16)/4,-.101,z+fh/2),((step-1.16)/2,.252,fh-.003),color)
                    frame.box((x+d*.564,-.062,z+2.255),(.043,.19,1.42),p['north_lintel'])
                    frame.box((x+d*.538,.003,z+2.255),(.04,.115,1.42),p['mullion_dark'])
                frame.box((x,-.101,z+.77),(1.16,.252,1.54),color)
                frame.box((x,-.101,z+(fh+2.97)/2),(1.16,.252,fh-2.97),color)
                frame.box((x,-.207,z+1.53),(1.24,.155,.073),p['north_lintel'])
                frame.box((x,.083,z+2.255),(1.10,.058,1.44),p['north_lite' if (j+3*k)%7 in (1,2) else 'northpane'])
                frame.box((x,.012,z+2.53),(1.15,.087,.055),p['mullion_silver'])
                frame.box((x+.18,.012,z+2.04),(.041,.083,1.01),p['mullion_silver'])
                frame.box((x+.5*step,-.237,z+fh/2),(.023,.022,fh),p['north_joint'])
    # BN-F/R. The glass stair abuts the punched brick wall. The return
    # behind it is masonry right up to the open south balconies.
    outer=(-13009.11,14035.66)
    upper=(-13003.32,14043.81)
    width=math.dist(outer,upper)
    turn=target_scope.child((outer[0]-ox,outer[1]-oy,0.),math.atan2(upper[1]-outer[1],upper[0]-outer[0]))
    cladding=ir.mat("SC05_EndTile","#a36352",rough=.73)
    grout=ir.mat("SC05_EndJoint","#925747",rough=.78)
    plinth=ir.mat("SC05_EndGranite","#9e958f",rough=.67)
    turn.box((width*.5,-.36,(top+1.32+z0)*.5),(width+.07,1.0,top+1.32-z0),cladding)
    turn.box((width*.48,-.62,4.19),(width+.05,1.45,8.23),plinth)
    for i in range(9):
        turn.box((width*.48,.134,1.06+i*.85),(width+.09,.081,.042),p['honed'])
    for i in range(4):
        turn.box((1.+i*2.09,.14,4.26),(.046,.06,7.96),p['bronze'])
    for i in range(n):
        turn.box((width*.5,.148,z0+i*fh+.03),(width,.036,.028),grout)
    turn.box((width*.49,.11,z0-.07),(width+.13,.53,.22),p['honed'])
    turn.box((width*.5,.09,top+1.34),(width+.07,.24,.128),p['cap'])
    # Split-face granite base with recessed slots on the north return.
    stonebase=target_scope.child((-12972.61-ox,14058.72-oy,0.),math.atan2(-12.82,-29.79))
    for j in range(9):
        x=(j+.5)*3.593
        for t in range(2):
            z=.15+t*3.9
            stonebase.box((x,.285,z+.52),(3.59,1.11,1.04),plinth)
            stonebase.box((x,.285,z+3.36),(3.59,1.11,1.08),plinth)
            stonebase.box((x,.49,z+1.93),(3.58,.38,1.79),p['northpane'])
            for side in (-1,1):
                stonebase.box((x+side*1.43,.285,z+1.93),(.73,1.11,1.79),plinth)
        for t in (0,1,4,5,6,9):
            stonebase.box((x,-.281,.44+.77*t),(3.59,.047,.026),p['bronze'])
    stonebase.box((16.165,-.125,8.13),(32.35,1.53,.376),p['honed'])
    for cx,cy,r in [(-13003.32,14043.81,3.19),(-12970.3,14062.5,4.11)]:
        drum=target_scope.child((cx-ox,cy-oy,0.))
        # The rounded glass starts at the third storey above a stone stair core.
        drum.cylinder((0.,0.,.15),(0.,0.,z0),r+.045,plinth,32)
        for t in range(10):
            drum.cylinder((0.,0.,.49+t*.77),(0.,0.,.528+t*.77),r+.071,p['bronze'],32)
        drum.cylinder((0.,0.,z0-.34),(0.,0.,z0),r+.32,p['honed'],32)
        drum.cylinder((0.,0.,z0),(0.,0.,z0+.071),r+.32,p['cap'],32)
        drum.cylinder((0.,0.,z0),(0.,0.,top+1.4),r-.16,p['ribbon_glass'],32)
        for layer in range(n):
            z=z0+layer*fh
            drum.cylinder((0.,0.,z),(0.,0.,z+.36),r-.07,p['cap'],32)
            for h in (0.,.36,2.78):
                drum.cylinder((0.,0.,z+h),(0.,0.,z+h+.044),r,p['bronze'],32)
            for j in range(16):
                angle=j*math.pi/8
                fin=drum.child((0.,0.,z),angle)
                length=2*r*math.tan(math.pi/16)
                fin.box((r-.047,0.,(fh+.36)/2),(.05,length,fh-.36),
                        p['sky' if (j+2*layer)%7 in (0,2) else 'northpane'])
                fin.box((r-.021,length/2,fh/2),(.092,.045,fh),p['bronze'])
        drum.cylinder((0.,0.,top),(0.,0.,top+1.36),r,p['cap'],32)
        drum.cylinder((0.,0.,top+1.36),(0.,0.,top+1.53),r+.06,p['mullion_silver'],32)
    # Module joints and narrow glazing beads around the entrance connector.
    for j in range(13):
        a=math.pi+j*math.pi/12
        rail=target_scope.child((hx-ox,hy-oy,z0),a)
        for k in range(n):
            rail.box((3.15,0.,k*fh+.39),(.052,.8,.59),p['sky'])
            rail.box((3.17,0.,k*fh+2.73),(.059,.82,.036),p['mullion_silver'])
    # Loggias are open, with a deep soffit, inner lining and metal coping.
    rail=target_scope.child((-13009.-ox,14030.2-oy,z0),math.radians(-44.8))
    for k in range(n):
        rail.box((2.43,.13,k*fh+1.479),(4.81,.16,.071),p['bronze'])
        rail.box((2.43,.14,k*fh+1.59),(4.81,.063,.045),p['mullion_silver'])
        rail.box((2.41,.79,k*fh+3.34),(4.64,1.13,.066),p['terra_dark'])
        for i in range(4):
            rail.box((.25+1.43*i,.15,k*fh+1.54),(.05,.06,.15),p['bronze'])
    # Recessed double lobby. A three metre deep cavity remains behind the outer glass.
    plinth=Polygon(SHICHUANG_PODIUM_OSM)
    emit_poly(plinth,.145,.44,p['plinth'])
    emit_poly(plinth.buffer(-5.64),.44,4.66,p['shadow'])
    emit_poly(plinth,4.66,4.92,p['podium_white'])
    emit_poly(plinth.buffer(-1.96),4.92,9.34,p['shadow'])
    emit_poly(plinth,9.34,9.55,p['podium_seam'])
    west=target_scope.child((-12992.89-ox,14028.74-oy,.0),math.atan2(-25.79,12.07))
    for j in range(21):
        x=1.41*j
        west.box((x,.14,7.1),(.064,.22,4.46),p['mullion_silver'])
        if j%5==0:
            west.box((x,.12,2.54),(.40,.4,4.26),p['pilotis_col'])
            west.box((x,.12,.57),(.46,.46,.35),p['plinth'])
        if j==20:continue
        for z,h in ((5.44,1.02),(6.96,1.95),(8.65,1.33)):
            west.box((x+.705,.29,z),(1.39,.045,h),p['northpane' if (j//4+int(z))%3 else 'sky'])
        west.box((x+.705,1.49,7.18),(1.28,.056,3.4),p['shadow'])
        for z in (5.97,7.954,9.32):
            west.box((x+.705,.19,z),(1.41,.166,.056),p['mullion_silver'])
        if j<2 or j>=19:continue
        west.box((x,2.08,2.5),(.076,.15,4.01),p['bronze'])
        west.box((x+.705,2.12,2.56),(1.36,.033,4.13),p['clear'])
        west.box((x+.705,2.02,3.34),(1.41,.15,.088),p['bronze'])
        west.box((x+.705,2.02,1.27),(1.4,.027,.064),p['frit'])
        if j%3==1:
            west.box((x+.705,3.11,4.45),(1.08,.08,.045),p['light'])
            west.box((x+.705,1.32,4.602),(.94,.066,.035),p['light'])
    west.box((14.,3.28,.445),(25.,4.22,.053),p['honed'])
    west.box((13.3,5.12,1.01),(8.2,.75,1.12),p['wood'])
    west.box((13.3,5.12,1.64),(8.32,.84,.14),p['podium_seam'])
    for j in range(13):
        west.box((9.5+.63*j,5.45,2.9),(.072,.17,3.38),p['wood'])
    for i in range(2):
        west.box((13.85,-.61+i*.39,.23+i*.138),(25.,.49,.16),p['honed'])
    # Projecting entrance faces the road, near the south tip of the podium.
    sign=target_scope.child((-12973.3-ox,14001.48-oy,0.),math.radians(-39.5))
    sign.box((0.,.4,7.52),(18.6,7.50,5.34),p['podium_white'])
    sign.box((0.,-.60,4.70),(19.1,8.26,.32),p['mullion_dark'])
    sign.box((0.,-2.66,4.50),(18.85,4.04,.07),p['soffit_warm'])
    for x in (-8.65,8.65):
        sign.box((x,-2.17,2.43),(.62,.62,4.35),p['pilotis_col'])
    for i in range(1,9):
        sign.box((i*2.06-9.27,-3.365,7.40),(.028,.026,5.06),p['podium_seam'])
    sign.text_3d("实创",(-1.19,-3.44,7.54),1.59,p['logo_red'],local_yaw=0.,bold=True,depth=.08)
    sign.text_3d("STRONG",(-1.19,-3.44,6.20),.54,p['logo_red'],local_yaw=0.,bold=True,depth=.08)
    # Folded blue emblem, read from the supplied local entrance view.
    for sgn in (-1,1):
        pts=[(-5.64+sgn*x,-3.48,7.23+sgn*z) for x,z in
              [(-1.46,.57),(-.53,1.47),(1.28,1.47),(.47,.57)]]
        sign.quad(*pts,p['logo_blue'])
        sign.quad(*[(-5.64+sgn*x,-3.493,7.23+sgn*z) for x,z in
                    [(-1.46,.57),(.47,.57),(1.38,-.43),(-.53,-.43)]],p['logo_blue'])

    # Extend the underside into the vestibule. Outer piers carry the canopy.
    sign.box((0.,-.28,4.43),(18.36,8.7,.105),p['honed'])
    sign.box((0.,-4.71,4.67),(19.26,.18,.20),p['mullion_silver'])
    for j in range(22):
        sign.box((0.,-4.44+.382*j,4.357),(18.18,.027,.054),p['bronze'])
    for x in (-7.8,-5.2,-2.6,0.,2.6,5.2,7.8):
        for y in (-3.55,-.84,2.11):
            sign.cylinder((x,y,4.286),(x,y,4.355),.122,p['bronze'],12)
            sign.cylinder((x,y,4.273),(x,y,4.289),.096,p['light'],12)
    for x in (-8.65,8.65):
        sign.box((x,-2.17,.39),(.78,.78,.54),p['honed'])
        for z in (.68,3.96,4.21):
            sign.box((x,-2.17,z),(.66,.66,.042),p['mullion_silver'])
    sign.box((.46,3.86,.293),(15.71,10.65,.308),p['honed'])
    for j in range(2):
        sign.box((.46,-1.94+.38*j,.22+.126*j),(15.7,.39,.148),p['plinth'])
        sign.box((.46,-2.13+.38*j,.31+.126*j),(15.65,.057,.035),p['mullion_silver'])
    sign.box((.55,5.82,2.38),(15.5,.21,3.93),p['wood'])
    sign.box((.45,5.66,2.64),(4.84,.18,2.38),p['honed'])
    sign.box((.71,4.84,1.07),(4.55,.79,1.21),p['wood'])
    sign.box((.71,4.84,1.69),(4.69,.92,.105),p['podium_white'])
    sign.box((.55,5.56,3.67),(4.9,.15,.043),p['light'])
    for x in (-7.23,8.23):
        sign.box((x,3.4,2.42),(.16,4.83,3.93),p['shadow'])
    for j in range(13):
        x=-7.19+1.28*j
        sign.box((x,.81,2.40),(.086,.14,3.96),p['bronze'])
        if j==12:break
        for z,h in ((1.86,2.75),(3.81,1.05)):
            sign.box((x+.64,.86,z),(1.21,.033,h),p['clear'])
        for z in (.56,3.25,4.29):
            sign.box((x+.64,.8,z),(1.28,.13,.087),p['bronze'])
        for z in (1.28,1.43):
            sign.box((x+.64,.792,z),(1.19,.023,.042),p['frit'])
        if 4<=j<=7:
            sign.box((x+.64,.65,3.34),(1.29,.41,.25),p['mullion_silver'])
            sign.box((x+(.17 if j%2 else 1.11),.66,1.58),(.046,.057,.76),p['mullion_silver'])
    for x in (-5.12,-3.44,-.45):
        sign.cylinder((x,-3.44,.15),(x,-3.44,.98),.085,p['bronze'],12)
        sign.cylinder((x,-3.44,.84),(x,-3.44,.91),.09,p['frit'],12)
    for x in (-8.,):
        sign.box((x,-.17,.82),(.65,.71,1.1),p['plinth'])
        for j in range(7):
            a=2*math.pi*j/7
            sign.cylinder((x,-.17,1.33),(x+.29*math.cos(a),-.17+.28*math.sin(a),1.65+.11*(j%3)),.14,p['leaf'],7,r2=.051)

    for i in range(9):
        sign.box((4.48,-3.394,5.33+.571*i),(7.72,.052,.035),p['podium_seam'])
    # White cladding returns at the cut between the two-storey curtain walls.
    west.box((3.6,.01,7.08),(2.55,.265,4.34),p['podium_white'])
    for i in range(8):
        west.box((3.6,-.131,5.12+i*.567),(2.52,.025,.028),p['podium_seam'])
    # Continuous hung rain hood in front of the western glazed link.
    for j in range(7):
        x=1.91+j*3.43
        west.cylinder((x,.18,6.41),(x,-1.89,4.763),.026,p['mullion_silver'],8)
        west.box((x,-.92,4.68),(.095,2.2,.17),p['bronze'])
        if j<6:
            west.box((x+1.715,-.88,4.79),(3.39,2.1,.065),p['clear'])
    west.box((12.2,-1.98,4.68),(21.08,.12,.22),p['mullion_silver'])
    # Radius wall and hedge below the projecting white fascia in Q01-H01-F.
    for j in range(23):
        t=math.pi*(1.08+.78*j/22)
        x,y=4.17+3.28*math.cos(t),-.02+3.28*math.sin(t)
        sign.box((x,y,2.41),(.39,.115,3.92),p['brass' if j%4 else 'wood'],local_yaw=t+math.pi/2)
        sign.box((x,y,4.22),(.39,.28,.11),p['mullion_silver'],local_yaw=t+math.pi/2)
    sign.box((4.93,-4.53,.50),(9.2,1.24,.71),p['podium_white'])
    sign.box((4.93,-4.53,.89),(9.35,1.37,.105),p['podium_seam'])
    for i in range(6):
        x=.99+1.57*i
        sign.cylinder((x,-4.53,.92),(x,-4.53,1.49),.63,p['leaf'],14,r2=.78)
        sign.cylinder((x,-4.53,1.48),(x,-4.53,1.87),.78,p['leaf'],14,r2=.52)
        sign.cylinder((x,-4.53,1.87),(x,-4.53,2.01),.52,p['leaf'],14,r2=.23)
    for j in range(6):
        sign.box((0.,-3.366,5.09+.95*j),(18.55,.021,.021),p['podium_seam'])
    # Shadow gaps, paired door leaves and soffit ribs under the entrance.
    # Finishes are estimated. The curved return is separate from the sign.
    slate=ir.mat('SC02_FasciaReturn','#333b48',kind='metal',rough=.29,metal=.48)
    pearl=ir.mat('SC02_Coping','#e9e8e1',kind='metal',rough=.32,metal=.31)
    amber=ir.mat('SC02_LowGlow','#ffe7b9',rough=.45,emit=1.38)
    for side in (-1,1):
        skin=sign.child((side*9.315,-3.35,4.87))
        for i in range(5):
            skin.box((0.,.75+1.50*i,2.63),(.07,1.47,5.28),pearl if side<0 else slate)
            for j in range(5):
                skin.box((.042*side,.75+1.50*i,.04+1.04*j),(.037,1.50,.024),p['podium_seam'])
        skin.box((0.,3.65,5.38),(.18,7.81,.14),p['mullion_silver'])
    sign.box((0.,-3.46,10.24),(18.86,.33,.15),pearl)
    sign.box((0.,-3.55,4.95),(18.79,.37,.12),p['mullion_silver'])
    sign.box((0.,-3.77,4.86),(18.92,.058,.06),p['shadow'])
    for j in range(2):
        x=-1.48+2.56*j
        sign.box((x,.43,3.44),(2.53,.59,.24),slate)
        sign.box((x,.084,3.44),(1.96,.045,.092),amber)
        for dx in (-1.18,1.18):
            sign.box((x+dx,.38,1.93),(.089,.18,2.85),pearl)
        for dx in (-.134,.134):
            sign.cylinder((x+dx,.30,1.13),(x+dx,.30,2.16),.026,pearl,9)
            for z in (1.17,2.12):
                sign.cylinder((x+dx,.30,z),(x+dx,.80,z),.02,pearl,8)
    for j in range(8):
        sign.box((-6.48+j*1.91,-1.64,.465),(.021,1.0,.018),p['bronze'])
    # Horizontal mortar beds are carried around the curve at constant height.
    joint=ir.mat('SC02_ClayJoint','#ad6a59',rough=.82)
    for j,(a,b) in enumerate(zip(curve,curve[1:])):
        length=math.dist(a,b)
        bay=target_scope.child((a[0]-ox,a[1]-oy,0.),math.atan2(b[1]-a[1],b[0]-a[0]))
        for k in range(n):
            z=z0+k*fh
            for h in (.36,.72,1.08):
                bay.box((length*.5,-.007,z+h),(length,.018,.012),joint)
            if a[0]>=-13005.15:
                bay.box((length*.5,.151,z+1.54),(length,.39,.064),p['terra_trim'])
                bay.box((length*.5,.117,z+fh-.237),(length,.26,.058),slate)
                if (k*13+j*7)%11 in (0,1,7):
                    bay.box((length*.5,.238,z+3.052),(length-.126,.023,.28),p['sky'])
    # Rounded parapet and its thin inset glazing band.
    for j,(a,b) in enumerate(zip(curve[:23],curve[1:24])):
        bay=target_scope.child((a[0]-ox,a[1]-oy,top),math.atan2(b[1]-a[1],b[0]-a[0]))
        L=math.dist(a,b)
        bay.box((L/2,.042,.746),(L,.28,.23),p['terra_main'])
        bay.box((L/2,.062,.89),(L,.32,.063),p['terra_trim'])
    # Return around the corner in the north-facing view, not a second landmark.
    # The two Q01 views put the inscription inside the H01 core, in env_traffic.

    # Portal reveals at the junction of the glazed gallery and the white fascia.
    for n in range(20):
        x=.705+n*1.41
        west.box((x,-.032,4.796),(1.403,.61,.082),p['podium_seam'])
        west.box((x,-.237,4.703),(1.39,.065,.056),p['shadow'])
        if n%2==0:west.box((x,.09,4.69),(.69,.21,.023),p['light'])
        if n%5==0:
            west.box((x-.705,.17,4.515),(.69,.54,.276),p['pilotis_col'])
            for h in [1.05,2.18,3.31]:
                west.box((x-.705,.112,h),(.408,.406,.025),p['podium_seam'])
    # Mullions, gaskets and corner flashings stop before the entrance doors.
    for j in range(13):
        x=-8.58+j*1.43
        sign.box((x,-3.368,7.46),(.026,.045,4.79),p['podium_seam'])
        sign.box((x,-2.31,4.401),(.027,4.01,.065),p['podium_seam'])
    for j in range(5):
        sign.box((-7.66+j*1.93,-3.781,4.832),(1.81,.094,.066),p['bronze'])
    for n in range(10):
        x=-8.47+n*1.891
        sign.box((x,-2.7,.182),(1.885,3.88,.039),p['honed'])
        sign.box((x,-4.626,.196),(1.878,.041,.023),p['podium_seam'])
    # Dark curved entrance vestibule. Leave two clear passages between the side leaves.
    revolving=sign.child((-.18,-.14,.455))
    revolving.cylinder((0,0,2.972),(0,0,3.19),1.67,slate,36)
    revolving.cylinder((0,0,3.19),(0,0,3.25),1.713,pearl,36)
    revolving.cylinder((0,0,.018),(0,0,2.995),.071,p['mullion_silver'],12)
    for i in range(32):
        if i in (6,7,8,9,22,23,24,25):continue
        panel=revolving.child((0,0,0),math.tau*(i+.5)/32)
        panel.box((1.52,0.,1.495),(.048,.302,2.94),p['podium_glass'])
        panel.box((1.546,-.151,1.497),(.033,.031,2.98),slate)
        for h in (.08,1.186,2.91):panel.box((1.547,0.,h),(.042,.305,.042),pearl)
    for i in range(3):
        leaf=revolving.child((0,0,0),math.tau*i/3+.335)
        leaf.box((.77,0,1.42),(1.385,.037,2.78),p['podium_glass'])
        leaf.box((.78,0.,1.152),(1.436,.094,.047),pearl)
    sign.box((-9.36,.29,2.45),(.51,4.77,4.19),p['honed'])
    # Vertical corner frame on the north glass drum, seen looking south from 4th St.
    for cx,cy,rad in [(-13003.32,14043.81,3.19),(-12970.3,14062.5,4.11)]:
        drum=target_scope.child((cx-ox,cy-oy,0.))
        for j in range(16):
            angle=math.tau*j/16.
            edge=drum.child((0,0,0),angle)
            edge.box((rad+.039,0.,4.22),(.035,.035,7.46),p['bronze'])
            for k in range(10):
                edge.box((rad+.008,0.,z0+(k+.5)*fh),(.074,.068,fh-.10),p['mullion_dark'])
        for k in range(10):
            z=z0+k*fh
            drum.cylinder((0.,0.,z+.36),(0.,0.,z+.398),rad+.012,p['mullion_silver'],32)
        drum.cylinder((0,0,top+1.53),(0,0,top+1.76),rad-.17,p['cap'],32)
    return p
