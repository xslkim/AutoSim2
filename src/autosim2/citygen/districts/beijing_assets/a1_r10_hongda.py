"""R10 Hongda station frontage, approximate cross section from the side view.

Keep the existing alignment at the junction. Between the station and the
opposite campus the road tapers to two general lanes and a cycle lane per
direction, leaving a separate parking apron and outer sidewalk.
"""
from .roads_streetscape import (
    _line_point, _st_point, _along_s, _signed_right_offset,
    HD_BRG, RJ_ORIGIN, RJ_BRG, INT_HONGDA_S, ST_CENTER, ST_BRG,
)

ORIGIN = _line_point(RJ_ORIGIN, RJ_BRG, INT_HONGDA_S)
T0 = _along_s(ST_CENTER,ORIGIN,HD_BRG)
WALL = _signed_right_offset(ST_CENTER,ORIGIN,HD_BRG)
PITS = (73.,88.,97.5,112.,128.,143.,159.,174.,188.)


def _ease(x):
    a=max(0.,min(1.,x))
    return (3-2*a)*a*a


def cross(t):
    f=_ease((t-21.)/54.)*_ease((249.-t)/59.)
    return -6.1*f,10.-2.38*f


def street_edge(t,side,offset):
    center,half = cross(t)
    return _line_point(ORIGIN,HD_BRG,t,center+side*(half+offset))


def add_carriageway(mb):
    # Build strips with a shared cross section at each chainage. UVs are metric
    # and continuous through the two eased tapers; every top normal faces up.
    def station(t,d,h):
        return (*_line_point(ORIGIN,HD_BRG,t,d),h)
    def band(lo,hi,offset,height,material,uv=5.,bottom=None):
        steps=[lo]+[float(k) for k in range(int(lo)+1,int(hi)+1) if k%3==0 and lo<k<hi]+[hi]
        for a,b in zip(steps,steps[1:]):
            l,r=offset(a)
            ll,rr=offset(b)
            corners=[station(a,r,height),station(b,rr,height),
                     station(b,ll,height),station(a,l,height)]
            mb.add_quad(*corners,material,uvs=((a/uv,0.),(b/uv,0.),
                        (b/uv,(rr-ll)/uv),(a/uv,(r-l)/uv)))
            if bottom is not None:
                for i,j in [(0,1),(2,3)]:
                    p,q=corners[i],corners[j]
                    mb.add_quad((*p[:2],bottom),(*q[:2],bottom),q,p,"curb_granite")
    def axis(t):
        c,h=cross(t)
        return c-h,c+h
    band(0.,280.,axis,.015,"asphalt_road")
    for side in (-1.,1.):
        def edge(t,offset):
            c,h=cross(t)
            return c+side*(h+offset)
        def width(t,start,end):
            return sorted((edge(t,start),edge(t,end)))
        band(19.2,280.,lambda t:width(t,0.,.32),.18,"curb_granite",1.6,0.)
        surface="sidewalk_brick_herringbone" if side>0 else "sidewalk_paver"
        band(19.2,280.,lambda t:width(t,.32,4.52),.16,surface,1.8,.0)
        band(19.2,280.,lambda t:width(t,2.73,3.15),.1655,"tactile_paving_yellow",.8)
        def marking(t,frac,w):
            c,h=cross(t)
            off=c+side*frac*h
            return off-w*.5,off+w*.5
        band(19.2,280.,lambda t:marking(t,.028,.105),.021,"road_marking_yellow")
        band(19.2,280.,lambda t:marking(t,.747,.128),.021,"road_marking_white")
        for i in range(24):
            a=23.2+i*10.5
            band(a,a+4.,lambda t:marking(t,.375,.126),.022,"road_marking_white")
    # An uninterrupted apron beneath the doors, between street tree pits
    # and station wall. Overlap the inner sidewalk slightly below its surface.
    band(58.,195.,lambda t:(cross(t)[0]+cross(t)[1]+4.45, WALL-10.45),
         .158,"plaza_granite_light",2.1,.0)

    # Marked bike bays sit between the pits and the tactile strip.
    for a,b in zip(PITS,PITS[1:]):
        lo,hi=a+1.07,b-1.07
        for d in (.49,2.32):
            band(lo,hi,lambda t: (sum(cross(t))+d,sum(cross(t))+d+.062),.167,"road_marking_white")
        for t in (lo,hi):
            mb.add_box(*street_edge(t,1.,1.43),.162,.07,1.89,.005,"road_marking_white",bearing_deg=HD_BRG)
        for j in range(1,int((hi-lo)/.85)):
            mb.add_box(*street_edge(lo+.85*j,1.,.91),.162,.074,.225,.004,"sign_channel_blue",bearing_deg=HD_BRG)
    for t in range(68,188,2):
        if any(abs(t-T0-door)<1.9 for door in (-56.,-52.3,-38.65,17.,49.)):
            continue
        center=street_edge(t,1.,4.08)
        mb.add_cylinder(*center,.16,.145,.144,.074,"metal_dark",segments=12)
        for z,h,mat in ((.234,.15,"metal_dark"),(.384,.087,"road_marking_yellow"),
                        (.471,.175,"metal_dark"),(.646,.102,"road_marking_yellow"),(.748,.079,"metal_dark")):
            mb.add_cylinder(*center,z,.084,.084,h,mat,segments=12)
        mb.add_cylinder(*center,.827,.084,.073,.024,"metal_silver_clad",segments=12)


def add_parked(scene):
    """Share R08 bodies and wheels. Parked cars have no track bindings."""
    props=scene["props"]
    by_id={p["id"]:p for p in props}
    for i,(u,d,brg,model) in enumerate((
        (-44.7,13.4,0.,8),(-33.15,13.15,180.,0),(-28.3,13.9,90.,5),
        (-25.4,13.9,92.,2),(-22.5,13.9,88.,13),
    )):
        origin=_st_point(u,-d)
        source=by_id[f"R06_Traffic_{model:02d}"]
        angle=ST_BRG+brg
        aid=f"R10_Park_{i:02d}"
        props.append(dict(source,id=aid,bearing_deg=angle,
                          position_en_m=[*origin,.159],tags=["R10_Parking"]))
        # Front and rear wheel offsets are expressed relative to local forward.
        from .a1_r08_cars import AXLE,TRACK
        for side in ("L","R"):
            for end in ("F","B"):
                rim=by_id[f"R08_Wheel_{model:02d}_{end}{side}"]
                xy=_line_point(origin,angle,AXLE if end=="F" else -AXLE,-TRACK if side=="L" else TRACK)
                z=.159+rim["position_en_m"][2]-source["position_en_m"][2]
                props.append(dict(rim,id=aid+"_"+end+side,bearing_deg=angle,
                                  position_en_m=[*xy,z],tags=["R10_Parking"]))
