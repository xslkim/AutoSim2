"""Scenic, unbranded mall interiors. Dimensions are not surveyed.

Use the R09 frontage's (t,d,z) frame, with d=0 at the outer glass. Keep
the existing shop bays, structural columns, canopy and entrance hardware.
"""
from __future__ import annotations

from .a1_r09_storefront import (
    BRASS, DARK, FRONT, PALE, SILVER, SLATE, STEEL, STONE, STRIP, WOOD,
)
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point
from .station_viaduct import _add_3d_channel_text

INK="foyer_gunmetal_dark"
OAK="dark_wood"
LINEN="office_facade_warm"
BURNT="foyer_booth_burgundy"
GLOW="r09_mall_line"
TILE="foyer_floor_granite_shaded"


def add_core(face):
    """Cut two full-height lobby volumes out of the former solid podium."""
    for a,b,d in ((29.66,39.,5.55),(39.,53.,14.65),(53.,62.20,5.55),
                  (62.20,79.80,17.45),(79.80,87.20,5.55)):
        face.box((a+b)/2,(35.+d)/2,.02,b-a,35.-d,4.603,"station_body_grey")


def lobby_lights():
    """Downward area lights. Keep the two R09 sources at the front vestibules."""
    specs=[]
    for c,back in ((46.,14.65),(71.,17.45)):
        for offset,d,z,radius,temp,lm in (
            (-3.4,5.95,3.4,4.6,3600,560),(3.6,6.20,3.38,4.5,3850,530),
            (1.46,9.28,3.39,5.1,3750,875),(-2.63,back-2.04,3.49,4.62,3400,660),
            (3.13,back-2.26,3.49,4.84,3500,710)):
            specs.append(dict(position_en_m=[*_line_point(RJ_ORIGIN,RJ_BRG,c+offset,FRONT+d),z],
                              radius_m=radius,kelvin=temp,lumens=lm))
    return specs


def _sign(face,x,d,z,caption,tint):
    """Suspended wayfinding blade, floor number, arrow and raised light letters."""
    box=face.box
    for side in (-1,1):
        face.drum(x+side*1.65,d,z+.25,.012,.012,3.98-z-.25,STEEL,6)
    box(x,d,z-.26,4.12,.174,.52,INK,True)
    box(x,d-.093,z-.25,4.03,.022,.033,BRASS,True)
    box(x+1.64,d-.096,z-.218,.678,.032,.432,tint)
    # Seen from the street, larger t is to the viewer's left.
    for a in (1.76,1.53):
        box(x+a,d-.126,z-.14,.041,.027,.28,STRIP)
    for s,h in ((.158,.12),(.13,0.)):
        box(x+1.53-s*.5,d-.127,z+h-.018,s,.029,.036,STRIP)
    box(x+1.796,d-.127,z+.061,.078,.029,.035,STRIP)
    _add_3d_channel_text(face.mb,*face.at(x+.082,d-.083),z+.015,face.bearing-90.,
                         caption,2.74,.395,.016,STRIP,STEEL,INK)
    # An upward arrow on the end of the sign, facing into the lobby.
    t=x-1.53
    box(t,d-.108,z-.143,.051,.029,.277,STRIP)
    points=[(*face.at(t+off,d-.127),z+h)
            for off,h in ((-.135,.016),(0,.154),(.135,.016))]
    face.mb.add_triangle(*points,STRIP)


def _inner_entry(face,c,half,red):
    """Sliding panels parked behind their sidelights leave a real central passage."""
    box=face.box
    d=3.42
    # Dark floor mat, brushed transitions and narrow channels for the sliders.
    box(c,2.10,.183,half*1.85,2.31,.022,"stone_paving_flagstone")
    for i in range(-8,9):
        box(c,2.10+i*.126,.205,half*1.81,.017,.004,"foyer_stainless_interior")
    box(c,d,.188,half*1.86,.172,.032,STEEL)
    end=half-.52
    box(c,d,2.981,end*2+.22,.33,.154,INK,True)
    box(c,d-.176,3.034,end*2,.04,.037,GLOW,True)
    box(c,d,3.85,end*2,.29,.12,SILVER,True)
    for j in range(-3,4):
        box(c+j*end/3,d,3.126,.05,.095,.731,STEEL)
    face.pane(c-end,c+end,3.135,3.85,d)
    for k in (-1,1):
        # Fixed sidelights and the retracted moving leaf are on distinct tracks.
        for a,b,depth,moving in ((1.63,end,d,False),(1.40,2.98,d+.112,True)):
            left,right=sorted((c+k*a,c+k*b))
            mid=(left+right)*.5
            for x in (left,right):
                box(x,depth,.226,.055,.069,2.76,SILVER)
            box(mid,depth,.224,b-a,.078,.111,STEEL)
            box(mid,depth,2.894,b-a,.071,.084,DARK)
            face.pane(left+.029,right-.029,.335,2.894,depth)
            if moving:
                box(c+k*1.46,depth-.06,.811,.029,.078,1.09,SILVER)
            else:
                for j in range(6):
                    x=left+(j+.5)*(right-left)/6
                    box(x,depth-.04,1.062,(right-left)/8,.012,.057,BRASS)
        # Illuminated abstract directory on each existing vestibule sign pier.
        x=c+k*(half+.65)
        box(x,.387,.985,.643,.016,1.231,INK)
        for i,length in enumerate((.42,.32,.45,.24,.39)):
            box(x+.226-length/2,.369,1.76-.143*i,length,.018,.025,GLOW)
            box(x-.251,.368,1.75-.143*i,.067,.019,.048,BRASS)
        box(x,.368,1.92,.552,.015,.061,"lantern_red" if red else BRASS)
    # Read above the outer transom rather than directly behind its steel rail.
    _sign(face,c+.10,3.172,3.424,"服务台",BURNT if red else DARK)


def _cabinet(face,x,d,w,style):
    """Lit wood-and-brass wall unit with grouped bottles, cartons and book stacks."""
    box=face.box
    box(x,d,.197,w,.19,3.12,OAK)
    box(x,d-.24,.195,w,.52,.336,WOOD)
    for s in (-1,1):
        box(x+s*(w*.5-.068),d-.227,.524,.09,.432,2.80,BRASS)
    palette=(LINEN,BRASS,"curtain_wall_silver","ped_cloth_warm",BURNT,PALE)
    for i in range(5):
        z=.532+.643*i
        box(x,d-.307,z,w-.091,.525,.052,WOOD)
        box(x,d-.543,z-.029,w-.20,.031,.026,GLOW,True)
        if i==4:
            continue
        for j in range(5):
            t=x+(j-2)*w*.163
            h=.172+.071*((j+3*i+style)%4)
            m=palette[(j+2*i+style)%len(palette)]
            if (i+j+style)%4==2:
                face.drum(t,d-.318,z+.052,.079,.091,h,m,9)
                face.drum(t,d-.318,z+.052+h,.047,.037,.081,STEEL,9)
            elif (i+j)%3:
                box(t,d-.348,z+.052,w*.089,.225,h,m)
                box(t,d-.467,z+.089,w*.077,.017,.042,PALE)
            else:
                for k in range(3):
                    box(t+(k%2)*.029,d-.353,z+.052+k*.065,w*.125,.218,.064,
                        palette[(k+j+style)%len(palette)])


def _counter(face,x,d,red):
    box=face.box
    mat=BURNT if red else OAK
    box(x,d,.192,3.13,.861,.133,INK)
    box(x,d,.325,3.21,.895,.812,mat)
    box(x,d,1.137,3.32,.981,.074,LINEN)
    box(x,d-.459,1.083,3.14,.019,.032,STRIP)
    for j in range(-14,15):
        box(x+.107*j,d-.45,.385,.037,.045,.654,WOOD)
    for sign in (-1,1):
        t=x+.79*sign
        box(t,d,1.211,.238,.21,.024,STEEL)
        box(t,d,1.235,.063,.064,.19,DARK)
        box(t,d,1.374,.436,.077,.286,INK)
        box(t,d-.041,1.396,.396,.016,.233,"r09_mall_liner")
        box(t+.36,d-.11,1.211,.135,.12,.26,BRASS)
        face.drum(t,d+.99,.193,.177,.185,.064,STEEL)
        face.drum(t,d+.99,.257,.045,.045,.48,DARK)
        face.drum(t,d+.99,.737,.232,.229,.077,mat)


def add_lobby(face,c,width,red=False):
    """Continue _Face.portal after its front glazing, canopy, piers and columns."""
    box=face.box
    back=17.45 if red else 14.65
    half=5.21 if red else 4.52
    _inner_entry(face,c,half,red)
    # A continuous light ceiling and a darker central reveal, visible in perspective.
    box(c,back/2,3.968,width,back,.151,STONE,True)
    box(c,back/2,3.893,half*1.56,back-.24,.08,INK,True)
    for k in (-1,1):
        box(c+k*(width/2-.085),(back+5.46)/2,.18,.17,back-5.46,3.82,LINEN)
        box(c+k*(half*.78),back/2,3.853,.084,back-.33,.042,GLOW,True)
        box(c+k*2.63,(back+3.65)/2,.187,.095,back-3.75,.015,BRASS)
        for depth in (7.06,back-2.79):
            x=c+k*(half-.27)
            face.drum(x,depth,.18,.394,.394,3.78,"foyer_column_beige_shaded",18)
            for z,r,h,mat in ((.18,.42,.22,INK),(3.48,.427,.058,BRASS),
                              (3.54,.421,.053,STRIP),(3.59,.455,.317,WOOD)):
                face.drum(x,depth,z,r,r,h,mat,18)
    box(c,(back+3.54)/2,.181,width-.37,back-3.54,.012,TILE)
    for i,d in enumerate((.62,1.72,2.83,4.35,5.87,7.40,8.93,10.46,11.99,13.52,15.05)):
        if d>back-.2:
            break
        box(c,d,3.853,half*1.47,.154,.052,DARK,True)
        box(c,d,3.831,half*(1.27 if i%2 else 1.42),.067,.027,STRIP,True)
    # Offset the desk from the secondary doorway. The corridor continues on
    # its far side to a feature wall and two separated illuminated retail bays.
    _counter(face,c+1.49,9.28,red)
    for k in (-1,1):
        x=c+k*3.46
        _cabinet(face,x,back-.245,4.38 if red else 3.95,k+1)
        for i in range(3):
            t=x+.68*(i-1)
            d=back-2.35-.26*(i%2)
            face.drum(t,d,3.076,.011,.011,.876,DARK,6)
            face.drum(t,d,2.91,.217,.069,.166,BRASS,12)
            face.drum(t,d,2.887,.192,.192,.024,STRIP)
        # Display islands just behind the inner door line frame the passage.
        t=c+k*3.412
        box(t,5.672,.197,1.16,.762,.139,INK)
        box(t,5.672,.336,1.22,.80,.65,WOOD)
        box(t,5.672,.986,1.31,.87,.054,PALE)
        for i,mat in enumerate((BRASS,LINEN,"curtain_wall_silver")):
            a=t+(i-1)*.348
            face.drum(a,5.67,1.04,.088,.126,.13,mat)
            h=.128+.073*((i+k)%3)
            face.drum(a,5.67,1.17,.126,.052,h,mat)
            face.drum(a,5.67,1.17+h,.052,.065,.063,mat)
    box(c,back-.151,.184,2.292,.28,3.78,BURNT if red else OAK)
    for j in range(-6,7):
        box(c+j*.156,back-.317,.18,.042,.074,3.70,BRASS)
    for k in (-1,1):
        box(c+k*1.11,back-.34,.414,.04,.074,3.136,STRIP)
