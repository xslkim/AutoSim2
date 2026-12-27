"""WJ_03_axis extension north of Wangjing North Rd, project XY metres.

East corner follows the chamfer of OSM way 332374051, with the office landings
approximated from ways 1350856830/35/34 and 727682543. © OpenStreetMap
contributors, ODbL. The west-side apartments, shop types, building heights and
setbacks are visual estimates. No change to the earlier C08 review or camera.
"""
from math import atan2, hypot, pi
from random import Random

from shapely.geometry import Polygon
from beijing_assets.storefront import display


def _palette(ir):
    colors = dict(sand="#d9c8af", warm="#b68d77", brick="#ac6651", buff="#e5dcd0",
                  grey="#a39f96", smoke="#626467", dark="#393e42", blue="#475b70",
                  cement="#8e8982", chalk="#eceae1", brown="#774236", red="#a13b34",
                  teal="#25625d", gold="#cd9b59", dull="#757071")
    p = {k:ir.mat("north_"+k, c, rough=.71) for k,c in colors.items()}
    p["silver"] = ir.mat("north_silver","#a4a7ae",kind="metal",rough=.33,metal=.51)
    p["lit"] = ir.mat("north_light","#ffe1bc",emit=.33)
    p["clear"] = ir.mat("north_shop","#b0c0cc",kind="clear_glass",rough=.08)
    p["glass"] = [ir.mat("north_glass"+str(i), c, kind="facade_glass",metal=.29,rough=.12)
                  for i,c in enumerate(("#435263","#55657a","#72879a","#879599",
                                        "#646a6c","#9d9586","#64839b","#69869a"))]
    return p


def _wall(scope, a, b):
    # Walk anticlockwise around the footprint. Local -Y always faces the street.
    dx,dy = b[0]-a[0], b[1]-a[1]
    return scope.child((*a,0.), atan2(dy,dx)), hypot(dx,dy)


def _pane(w, left, right, bottom, top, mat, offset=.024):
    w.quad((left,-offset,bottom),(right,-offset,bottom),
           (right,-offset,top),(left,-offset,top),mat)


def _edge_trim(w, width, z, mat, projection=.3, height=.19):
    w.box((width*.5,-projection*.47,z),(width,projection,height),mat)


def _office(root,p,poly,height,floors,seed,style=0):
    """Chamfered masonry/curtain walls. Horizontal spandrels continue around corners."""
    rng=Random(seed)
    h=height/floors
    wall = (p["grey"],p["smoke"],p["buff"],p["dark"])[style]
    ring=Polygon(poly)
    root.extrude_shapely(ring,.10,height,wall,top_mat=p["cement"])
    center=ring.representative_point()
    root.box((center.x,center.y,height+.79),(10.,7.,1.58),p["grey"])
    for i,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
        w,L=_wall(root,a,b)
        _edge_trim(w,L,height,p["silver"],.46,.31)
        _edge_trim(w,L,height-.33,p["dark"],.19,.12)
        _edge_trim(w,L,.45,p["smoke"],.15,.68)
        # The blank stone return facing the intersection carries a deep entrance.
        if seed==51 and i==0:
            for k in range(1, int(height/.82)):
                _pane(w,.03,L-.03,k*.82,k*.82+.023,p["dull"])
            for n in range(1,8):
                x=L*n/8
                _pane(w,x,x+.022,.8,height-.6,p["dull"],.029)
            _pane(w,.55,8.7,.6,7.1,p["glass"][0],.056)
            for x in (.55,2.32,4.1,5.87,7.63,8.7):
                w.box((x,-.104,3.85),(.125,.16,6.6),p["silver"])
            w.box((4.7,-1.15,7.01),(9.4,2.45,.29),p["dark"])
            w.box((4.7,-1.15,6.89),(9.36,2.3,.12),p["silver"])
            for k in range(4):
                w.box((4.7,-.45-.74*k,.35-.036*k),(9.7,.75,.5-.072*k),p["grey"])
            for x in (.38,8.97):
                w.box((x,-1.93,3.64),(.27,.27,6.6),p["smoke"])
            # Glazed vestibule with paired doors, transoms, canopy ribs and a backlit fascia.
            for x in (.71,1.91,3.11,4.31,5.51,6.71,7.91):
                _pane(w,x,x+1.14,.61,3.54,p["glass"][1 if 2<x<7 else 3],1.02)
                w.box((x,-1.065,2.1),(.078,.095,3.08),p["silver"])
                if 2<x<7:
                    w.box((x+.97,-1.16,1.81),(.06,.073,1.11),p["silver"])
            w.box((4.67,-.63,3.62),(8.62,1.21,.21),p["dark"])
            for x in (.78,8.71):
                w.box((x,-.53,2.03),(.29,1.16,3.),p["smoke"])
            for z in (4.21,6.14):
                w.box((4.63,-.17,z),(8.35,.19,.083),p["silver"])
            for x in (1.19,3.18,5.18,7.18):
                w.box((x,-1.16,6.73),(.1,2.3,.12),p["dark"])
                w.box((x+.45,-1.24,6.76),(.37,.54,.085),p["lit"])
            w.box((4.69,-2.38,6.91),(9.56,.26,.74),p["smoke"])
            w.text_3d("叶青大厦",(4.7,-2.53,6.9),.54,p["lit"],max_width=5.,depth=.054)
            for col in range(3):
                left=10.65+col*4.26
                for level in range(6):
                    bot=1.28+level*h
                    _pane(w,left,left+2.86,bot,bot+2.93,p["dark"],.091)
                    _pane(w,left+.13,left+2.73,bot+.11,bot+2.8,p["glass"][col+1],.114)
                    w.box((left+1.42,-.17,bot+1.45),(.082,.17,2.92),p["silver"])
                    w.box((left+1.42,-.21,bot),(3.05,.42,.15),p["buff"])
                w.box((left-.54,-.17,13.49),(.32,.36,26.94),p["grey"])
            w.box((16.58,-.26,.54),(13.05,.49,.9),p["smoke"])
            w.box((16.58,-.36,5.19),(13.05,.88,.195),p["silver"])
            w.box((16.58,-.14,27.37),(13.05,.37,.22),p["smoke"])
            # The high blue glazing enters the frame from the west side of the bevel.
            start,end=.52,8.9
            first=2
        else:
            start,end=.43,L-.43
            first=0
        n=max(2,round((end-start)/(2.05 if seed==51 else 2.73)))
        bay=(end-start)/n
        stone=style==0 or style==2
        for col in range(n):
            x=start+bay*col
            for level in range(first,floors):
                bottom=level*h+(.70 if stone else .22)
                top=(level+1)*h-(.42 if stone else .33)
                tone = rng.choice((1,2,6,6,7,7)) if style==0 else rng.choice((0,1,1,2,3))
                _pane(w,x+.023,x+bay-.023,bottom,top,p["glass"][tone],.066)
                if seed==51 and (col+level*3)%9==3:
                    _pane(w,x+.05,x+bay-.05,top-.82,top-.08,p["glass"][3],.073)
            if seed in (51,30,35,59):
                broad=stone and col%3==0
                w.box((x,-.108,(height+first*h)*.5),
                      (.32 if broad else .063,.32 if broad else .105,height-first*h-.4),
                      wall if broad else p["silver"])
        for j in range(first+1,floors):
            _edge_trim(w,L,j*h,p["silver"] if stone else p["smoke"],.14,.09)


def _shops(root,p):
    """Six small independent shop reveals in the west corner's retail plinth."""
    base=root.child((374.5,11105.,.15),pi/2)
    base.box((21.08,13.3,2.5),(37.84,22.2,5.),p["warm"])
    # Carry the rear apartment wall and its projecting bays through to the plinth.
    base.box((20.,13.3,5.055),(40.,22.2,.11),p["cement"])
    base.box((20.,.55,.024),(40.,3.55,.048),p["smoke"])
    base.box((20.,1.04,4.52),(40.,2.55,1.06),p["brick"])
    base.box((20.,-.49,5.12),(40.35,1.23,.21),p["buff"])
    base.box((20.,1.9,-.046),(40.5,10.1,.092),p["grey"])
    for i,txt in enumerate(("便利店","家常菜","药房","茶饮","烘焙","生活超市")):
        pitch=40./6
        scope=base.child(((i+.5)*pitch,0.,.05))
        color=(p["red"],p["brown"],p["teal"],p["smoke"],p["blue"],p["red"])[i]
        scope.box((0,-.32,4.47),(pitch-.14,.24,.95),color)
        scope.text_3d(txt,(0,-.46,4.46),.57,p["lit"],max_width=4.8,depth=.045)
        scope.box((0.,-.65,3.89),(pitch-.05,1.33,.095),p["silver"])
        for x in (-.5*pitch,.5*pitch):
            if x>0 and i<5:
                continue
            scope.box((x,.95,1.98),(.28,2.53,4.),p["grey"])
        scope.box((0.,-.01,1.85),(pitch-.29,.04,3.68),p["clear"])
        for x in (-1.42,1.42,2.27):
            scope.box((x,-.063,1.86),(.06,.095,3.7),p["dark"])
        for z in (.08,2.76,3.66):
            scope.box((0.,-.075,z),(pitch-.2,.09,.08),p["dark"])
        display(scope,5.55,120+i,p["dark"],p["lit"],p["brown"],
                [p["red"],p["gold"],p["buff"],p["teal"]],clear_depth=2.20)
    # Four bays return down the cross street; setback is real, with a recessed door and steps.
    wing=root.child((350.1,11105.,.15))
    for i,txt in enumerate(("便利店","便民服务","咖啡","鲜花")):
        bay=wing.child((2.775+i*5.55,0.,0.))
        recess=(.29,1.21,.58,.26)[i]
        bay.box((0.,1.02,.052),(5.55,2.38,.104),p["smoke"])
        bay.box((0.,.85,4.45),(5.55,2.58,1.1),p["cement"])
        bay.box((0.,-.53,4.43),(5.46,.23,.9),
                (p["brown"],p["blue"],p["dark"],p["teal"])[i])
        bay.text_3d(txt,(0.,-.674,4.45),.51,p["lit"],max_width=3.2,depth=.043)
        bay.box((-2.62,1.,2.),(.34,2.38,3.94),p["grey"])
        bay.box((0.,recess,1.93),(5.34,.048,3.64),p["clear"])
        bay.box((0.,2.03,1.93),(5.26,.08,3.65),p["dark"])
        bay.box((0.,1.64,3.32),(3.67,.19,.1),p["lit"])
        for x in (-1.38,0.,1.38,2.55):
            bay.box((x,recess-.07,1.94),(.088,.12,3.64),p["dark"])
        bay.box((0.,1.65,.74),(4.5,.52,1.18),p["dull"])
        for z in (.24,2.77,3.66):
            bay.box((0.,recess-.061,z),(5.24,.12,.1),p["dark"])
        for x in (-.13,.13):
            bay.box((x,recess-.17,1.41),(.047,.05,.61),p["silver"])
        bay.box((0.,-.57,3.85),(5.47,1.39,.12),p["silver"])
        if i%2:
            bay.box((-1.91,-.88,.76),(.86,.48,1.22),p["smoke"])
            _pane(bay,-2.27,-1.56,.33,1.27,p["gold"],1.14)
    base.box((20.,.71,5.145),(40.7,3.45,.11),p["smoke"])


def _residence(root,p,x,y,width,depth,floors,seed,z=.12,detail=True):
    """Stepped warm apartments with recessed casements and enclosed corner balconies."""
    rng=Random(seed)
    h=3.04
    top=z+floors*h
    mat=p["sand"] if seed%2 else p["buff"]
    poly=[(x,y),(x+width,y),(x+width,y+depth),(x,y+depth)]
    root.box((x+width*.5,y+depth*.5,(z+top)*.5),(width,depth,top-z),mat)
    root.box((x+width*.5,y+depth*.5,top+.76),(width+.52,depth+.52,1.52),p["brick"])
    root.box((x+width*.5,y+depth*.5,top+1.57),(width+.91,depth+.91,.19),p["buff"])
    for d in (.23,.76):
        root.box((x+width*d,y+depth*.51,top+2.53),(width*.29,depth*.54,1.92),p["warm"])
        root.box((x+width*d,y+depth*.51,top+3.53),(width*.31,depth*.56,.18),p["cement"])
    for k,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
        w,L=_wall(root,a,b)
        n=max(3,round(L/3.34))
        step=L/n
        for col in range(n):
            x0=col*step
            is_bay=col%4==1 or col==n-1
            extrude=is_bay and k in (0,1) and detail
            projection=.68 if extrude else .05
            if extrude:
                w.box((x0+step*.5,-.32,(z+top)*.5),(step-.08,.66,top-z),
                      p["warm"] if col%3 else p["brick"])
                w.box((x0+step*.5,-.37,top+.65),(step+.29,.98,1.3),p["brick"])
                w.box((x0+step*.5,-.37,top+1.38),(step+.38,1.15,.16),p["buff"])
            elif is_bay:
                _pane(w,x0+.03,x0+step-.03,z,top,p["warm"])
            for j in range(floors):
                floor=z+j*h
                lo,hi=floor+.82,floor+2.52
                margin=.22 if is_bay else .71
                l,r=x0+margin,x0+step-margin
                tone=rng.choice((0,1,1,2,2,2,3,4,5))
                _pane(w,l,r,lo,hi,p["glass"][tone],projection)
                if detail and k in (0,1):
                    _pane(w,l-.08,r+.08,lo-.13,lo,p["buff"],projection+.014)
                    mid=(l+r)*.5
                    _pane(w,mid-.038,mid+.038,lo,hi,p["buff"],projection+.021)
                    _pane(w,l,r,hi-.45,hi-.39,p["buff"],projection+.019)
                    if extrude:
                        w.box((mid,-.42,lo-.35),(step-.05,.95,.19),p["buff"])
                    elif rng.random()<.38:
                        w.box((l+.36,-.225,lo-.39),(.78,.51,.52),p["grey"])
                        _pane(w,l+.16,l+.54,lo-.59,lo-.21,p["dull"],.491)
        if detail:
            _edge_trim(w,L,top-2.9,p["brick"],.2,.47)
            _edge_trim(w,L,top,p["buff"],.46,.28)


def build(ir,root):
    """Append only buildings into the unrotated ENU scope. Ground and roads are separate."""
    p=_palette(ir)
    _shops(root,p)
    # West: compact near corner, then a break and two overlapping high-rise profiles.
    _residence(root,p,351.,11106.,21.,37.,5,10,z=5.26)
    _residence(root,p,316.,11105.,26.,18.,7,11)
    _residence(root,p,344.,11152.,20.,15.,6,12)
    _residence(root,p,328.,11219.,28.,19.,16,13)
    _residence(root,p,354.,11254.,20.,22.,20,14)
    _residence(root,p,293.,11247.,26.,19.,17,15,detail=False)
    _residence(root,p,316.,11292.,33.,23.,15,16,detail=False)
    _residence(root,p,354.,11309.,20.,18.,9,17,detail=False)
    _residence(root,p,340.,11338.,31.,18.,8,18,detail=False)
    # NE chamfer w332374051. A shorter wing lines the far end of the west elevation.
    _office(root,p,[(442.6,11131.1),(460.7,11116.3),(519.4,11116.4),(519.1,11140.3),
                    (491.,11140.),(487.,11144.),(442.5,11144.)],31.,7,51)
    _office(root,p,[(442.5,11144.05),(486.95,11144.05),(475.1,11156.8),
                    (442.4,11156.6)],24.,6,59)
    for x,y,width,depth,h,floors,seed,style in (
        (450.,11174.,30.,26.,32.,8,30,2),(480.1,11174.,36.,26.,46.,11,31,1),
        (449.,11221.,46.,17.,22.,5,35,3),(478.,11204.,25.,16.,59.,14,41,1),
        (436.8,11266.,74.,27.,23.,6,34,3),(436.3,11310.,59.,41.,32.,8,43,2),
        (514.,11265.,39.,77.,52.,13,33,1),(539.,11111.,61.,14.,26.,6,27,2),
        (539.,11139.,59.,15.,34.,8,28,0),
        (466.,11002.,51.,21.,16.,4,44,1),(321.,11008.,46.,29.,19.,5,45,3)):
        _office(root,p,[(x,y),(x+width,y),(x+width,y+depth),(x,y+depth)],h,floors,seed,style)
