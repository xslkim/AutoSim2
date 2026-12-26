"""Walking across Rongjing, on the two Hongda zebras.

Each far-side actor has a matched partner with the same mesh/appearance.
After a 48 s cycle they exchange endpoints, facing the next crossing. No
actor is interpolated back through the traffic lanes. Feet follow the
curved road edges, computed in the same road frame as the painted lines.
"""
from math import cos, sin, radians, pi, sqrt

A=radians(58.3)
FORWARD=(sin(A),cos(A))
RIGHT=(cos(A),-sin(A))
E,N=-43.9,-17.3
HOME=18.71
KERB=16.34


def en(s,r,z):
    return (E+s*FORWARD[0]+r*RIGHT[0],N+s*FORWARD[1]+r*RIGHT[1],z)


def local(e,n):
    return ((e-E)*FORWARD[0]+(n-N)*FORWARD[1],(e-E)*RIGHT[0]+(n-N)*RIGHT[1])


def _ease(t):
    x=min(max(t,0.),1.)
    return x*x*(3.-2.*x)


def _surface(s,r):
    # The corner curve is built in the signed offset coordinates of
    # both roads. Approximate its 8-segment arc for the ankle transition.
    d=abs((169.-s)*cos(radians(.5))+r*sin(radians(.5)))
    depth=19.-sqrt(max(0.,25.-max(0.,15.-d)**2))
    return .025+.139*_ease((abs(r)-depth+.21)/.345)


def crossing_pose(w,t,standard):
    side=w["side"]
    lane=w["station"]
    walk=dict(w)
    walk.pop("r21_cross")
    away=w["green_at"]
    h=HOME
    if t<away:
        start=h
        end=KERB
        speed=1.01
        time=t-w["approach_at"]
    else:
        start=KERB
        end=-h
        speed=w["pace"]
        time=t-away
    walk.update(start_en=en(lane,side*start,0.)[:2],z=0.,length_m=start-end,
                offset_s=0.,speed_mps=speed,bearing=238.3+90.*side,
                period_s=min(1.1,1.27*w["scale"]/speed))
    # The standard gait is parameterised by fixed travel speed; pause
    # before the kerb and do the five-step about-turn only at the far end.
    travel=(start-end)/speed+.66
    run=max(0.,min(time,travel+(1.3 if t>=away else 0.)))
    pose=standard(walk,run)
    try:
        from .a1_r21_gesture import _leg,_joint
    except ImportError:
        from a1_r21_gesture import _leg,_joint
    def lane_offset(y):
        return (side*.877*_ease((12.-abs(y))/9.8)
                + w.get("r72_setback",0.)*_ease((abs(y)-10.9)/5.1))
    def map_point(pt):
        x,y=local(*pt[:2])
        u=x+lane_offset(y)
        return (*en(u,y,pt[2]+_surface(u,y)),*pt[3:])
    for suffix in ("_l","_r"):
        pose["shoe"+suffix]=map_point(pose["shoe"+suffix])
    e,n,z,pitch,yaw=map_point(pose["torso"])
    # Use the same absolute idle clock on both sides at the handoff.
    scale=w["scale"]
    z+=scale*(.003*cos(t*pi*.5)-.003*cos(run*pi*.5))
    a=radians(yaw)
    # Ease out of the walking crouch during the two waits. The feet
    # stay planted. Resume the old stride before moving onto the kerb.
    rest = 0.
    if w.get("r72_upright"):
        if t < away:
            rest = max(_ease(-time/.56),
                       _ease((time-travel)/.55)*_ease((away-t)/.60))
        else:
            rest = _ease((time-travel-1.3)/.55)
        z += rest*scale*(.0335-.0025*cos(t*pi*.5))
    reach = .856 + .006*rest
    axes={}
    for sign,suffix in ((1,"_l"),(-1,"_r")):
        ankle=pose["shoe"+suffix]
        x,y,_=_joint((e,n,z,pitch,yaw),0.,.097*sign,scale)
        q=(ankle[0]-x)/scale
        r=(ankle[1]-y)/scale
        z=min(z,ankle[2]+scale*sqrt(max(.01,reach**2-q*q-r*r)))
        axes[suffix]=(x,y,q*sin(a)+r*cos(a),-q*cos(a)+r*sin(a))
    pose["torso"]=(e,n,z,pitch,yaw)
    for sign,suffix in ((1,"_l"),(-1,"_r")):
        x,y,dx,dy=axes[suffix]
        _leg(pose,suffix,(x,y,z),dx,dy,(z-pose["shoe"+suffix][2])/scale,yaw,scale)
        upper=pose["upper"+suffix]
        elbow=pose["lower"+suffix]
        arm=(*_joint(pose["torso"],-.453,.207*sign,scale),*upper[3:])
        pose["upper"+suffix]=arm
        pose["lower"+suffix]=(*_joint(arm,.305,0.,scale),*elbow[3:])
    return pose
