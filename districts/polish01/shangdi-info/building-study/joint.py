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
        "terra_main": ir.mat(f"{prefix}TerraMain", "#c5806b", rough=0.64),
        "terra_dark": ir.mat(f"{prefix}TerraDark", "#8c5142", rough=0.72),
        "terra_trim": ir.mat(f"{prefix}TerraTrim", "#d4aa98", rough=0.58),
        "ribbon_glass": ir.mat(f"{prefix}RibbonGlass", "#49526d", kind="facade_glass", rough=0.08, metal=0.20),
        "hinge_glass": ir.mat(f"{prefix}HingeGlass", "#8291ac", kind="facade_glass", rough=0.07, metal=0.26),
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
    p['alt']=ir.mat('StudySCAlternatingGlass','#4e5d78',kind='facade_glass',rough=.105,metal=.23)
    p['tile']=ir.mat('StudySCTileJoint','#a36959',rough=.72)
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
    emit_poly(shell.buffer(-1.97),4.31,6.83,p['podium_white'])
    emit_poly(shell.buffer(-.65),3.92,4.34,p['podium_white'])
    emit_poly(shell,7.60,z0,p['podium_white'])
    for x,y in [wall[0],wall[1]]+curve[2:23:5]:
        target_scope.cylinder((x-ox,y-oy,.15),(x-ox,y-oy,7.72),.38,p['pilotis_col'],16)

    plinth=Polygon(SHICHUANG_PODIUM_OSM)
    emit_poly(plinth,.145,.44,p['plinth'])
    emit_poly(plinth.buffer(-2.15),.44,4.66,p['podium_glass'])
    emit_poly(plinth,4.66,4.92,p['podium_white'])
    emit_poly(plinth.buffer(-.34),4.92,9.34,p['podium_glass'])
    emit_poly(plinth,9.34,9.55,p['podium_seam'])
    west=target_scope.child((-12992.89-ox,14028.74-oy,.0),math.atan2(-25.79,12.07))
    for j in range(21):
        west.box((1.41*j,.26,7.1),(.054,.15,4.4),p['mullion_silver'])
        if j%5==0:
            west.box((1.41*j,.12,2.54),(.40,.4,4.26),p['pilotis_col'])
    west.box((14.1,.18,7.98),(28.2,.23,.062),p['mullion_silver'])
    # Projecting entrance faces the road, near the south tip of the podium.
    sign=target_scope.child((-12973.3-ox,14001.48-oy,0.),math.radians(-39.5))
    sign.box((0.,.4,7.52),(18.6,7.50,5.34),p['podium_white'])
    sign.box((0.,-.60,4.70),(19.1,8.26,.32),p['mullion_dark'])
    sign.box((0.,-2.66,4.50),(18.85,4.04,.07),p['soffit_warm'])
    for x in (-8.65,8.65):
        sign.box((x,-2.17,2.43),(.62,.62,4.35),p['pilotis_col'])
    for i in range(1,9):
        sign.box((i*2.06-9.27,-3.365,7.40),(.028,.026,5.06),p['podium_seam'])
    sign.text_3d("实创",(-1.45,-3.44,7.54),1.38,p['logo_red'],local_yaw=0.,bold=True,depth=.08)
    sign.text_3d("STRONG",(-1.45,-3.44,6.35),.48,p['logo_red'],local_yaw=0.,bold=True,depth=.08)
    sign.text_3d("S",(-5.64,-3.44,7.20),3.12,p['logo_blue'],local_yaw=0.,bold=True,depth=.08)

    if -12988.0 <= x_lim - 3.0 and 14001.5 <= y_lim - 2.0:
        m_sc = target_scope.child((-12988.0 - ox, 14001.5 - oy, 0.14), math.radians(-22.0))
        m_sc.box((0.0, 0.0, 0.16), (6.0, 0.85, 0.32), p["plinth"])
        m_sc.box((0.0, 0.0, 0.82), (5.4, 0.58, 1.32), p["monument_stone"])
        for fi_p in (-2.0, 0.0, 2.0):
            m_sc.cylinder((fi_p, 1.6, 0.0), (fi_p, 1.6, 10.5), 0.045, p["mullion_silver"], 8)

    return p
