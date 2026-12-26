"""A1 gait finishing pass, shared by the generator and Unreal's Python.

The R08 rig has one rigid pelvis/chest/head, no roll and no separate neck.
Turn that unit around its existing route centre, then close both legs onto
the unmodified, world-space R08 shoe transforms. No frame-to-frame state.
"""
from math import atan2, cos, degrees, hypot, radians, sin, sqrt, tau


# Shoulder swing, resting elbow flexion, chest rotation, forward carriage,
# favoured arm. Use a short, restrained swing for a pack or heavy wool coat.
_STYLE = {
    "R08_Walk_00": (15.1, 18.4, 3.32, 4.6, -1),
    "R08_Walk_01": (16.4, 21.3, 3.68, 3.0,  1),
    "R08_Walk_02": (14.4, 16.6, 3.53, 2.4, -1),
    "R08_Walk_03": (18.7, 18.9, 4.47, 3.8, -1),
    "R08_Walk_04": (14.6, 22.4, 3.91, 4.3,  1),
    "R08_Walk_05": (12.5, 17.6, 3.04, 2.7,  1),
    "R14_Walk_00": (13.4, 21.7, 3.05, 2.1, -1),
    "R14_Walk_01": (15.8, 17.0, 3.67, 4.5,  1),
    "R14_Walk_02": (17.6, 23.3, 4.14, 3.7,  1),
    "R14_Walk_03": (13.1, 20.7, 3.42, 4.2, -1),
    "R14_Walk_04": (18.2, 18.2, 4.66, 3.5,  1),
    "R14_Walk_05": (15.1, 17.5, 3.61, 3.1, -1),
    "R14_Walk_06": (17.8, 21.7, 4.23, 3.6, -1),
    "R14_Walk_07": (14.2, 22.6, 3.25, 4.9,  1),
    "R14_Walk_08": (15.4, 19.1, 3.76, 2.3,  1),
    "R14_Walk_09": (13.3, 17.1, 3.22, 3.2, -1),
}


def _ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)


def _pulse(t,at,width,loop):
    """Smooth brief attention shift across an arbitrary animation seam."""
    u=((t-at+loop*.5)%loop-loop*.5)/width
    return (.5+.5*cos(tau*.5*u))**2 if abs(u)<1. else 0.


def _limit(h,ceiling):
    # Compress a few mm before full extension. A hard min gives the knee
    # a visible change in angular speed at each end of double support.
    return min(h,ceiling)-max(0.,.016-abs(h-ceiling))**2/.064


def _joint(part,down,left,scale):
    e,n,z,pitch,yaw=part
    a,b=radians(pitch),radians(yaw)
    f=down*sin(a)
    return (e+scale*(f*sin(b)-left*cos(b)),
            n+scale*(f*cos(b)+left*sin(b)),z-scale*down*cos(a))


def _angles(x,y,down,bearing):
    """Represent a downward vector by pitch and a *continuous* local yaw.

    A shin can pass vertical at heel strike. Keep the segment facing forwards
    even on the trailing side of the knee instead of switching yaw by 180°.
    """
    sign=1. if x>=0. else -1.
    pitch=degrees(atan2(sign*hypot(x,y),down))
    extra=degrees(atan2(y*sign,abs(x))) if abs(x)>1.e-9 else 0.
    return pitch,bearing-extra


def _leg(pose,suffix,hip,x,y,down,bearing,scale):
    """Close a fixed-length thigh and calf onto a planted or swinging ankle.

    Work in the direction of travel, not the twisted chest frame. Allocate the
    small cross-track correction to whichever segment has the most horizontal
    reach. This prevents a yaw flip as either segment crosses vertical.
    """
    u,l=.435,.430
    d2=x*x+down*down
    ky=.5*y
    for _ in range(4):
        a=u*u-ky*ky
        b=l*l-(y-ky)**2
        along=(d2+a-b)/(2.*d2)
        bend=sqrt(max(0.,a/d2-along*along))
        kx=along*x+bend*down
        kz=along*down-bend*x
        ky=y*kx*kx/max(1.e-10,kx*kx+(x-kx)**2)
    thigh=(*hip,*_angles(kx,ky,kz,bearing))
    knee=_joint(thigh,u,0.,scale)
    pose["thigh"+suffix]=thigh
    pose["shin"+suffix]=(*knee,*_angles(x-kx,y-ky,down-kz,bearing))


def gesture(w,seconds,pose):
    """Polish a sampled R08 pose. Preserve its shoes, route and 11-part ABI."""
    style=_STYLE.get(w.get("id"))
    if not style or not w.get("r21_gesture"):
        return pose
    amplitude,flex,twist,lean,hand=style
    scale=w["scale"]
    duration=w["length_m"]/w["speed_mps"]+.66
    half=duration+1.30
    loop=w.get("loop_s",2.*half)
    t=seconds+w["offset_s"]
    leg=int(t//half)
    elapsed=t-leg*half
    # Match the contact clock, including the half-step quantisation in R08.
    period=2.*duration/round(2.*duration/w["period_s"])
    phase=elapsed/period+(.5 if w["phase"]>.5 else 0.)+.035
    a=tau*(phase-.025)
    cruise=_ease(elapsed/.64)*_ease((duration-elapsed)/.69)
    seed=tau*w["phase"]
    rhythm=tau*seconds/loop
    breath=sin((11+int(w["phase"]*4))*rhythm+seed)
    energy=.97+.063*cos(4*rhythm+seed)+.032*sin(7*rhythm-2*seed)
    # The chest begins a return just ahead of the five shuffling steps.
    turn=61.*(_ease((elapsed-duration+.101)/1.30)-_ease((elapsed-duration)/1.30))
    glance=hand*3.41*_pulse(seconds,.157*loop+2.43*w["offset_s"],2.26,loop)
    glance-=hand*4.64*_pulse(seconds,.573*loop+1.32*w["offset_s"],2.52,loop)
    # The two walkers near the viaduct acknowledge one another at slightly
    # different moments. Once heading back, the other walker is on the far side.
    if w["id"]=="R14_Walk_00":
        glance+=7.1*_pulse(seconds,-.22,2.35,loop)-6.4*_pulse(seconds,half+1.06,2.19,loop)
    elif w["id"]=="R14_Walk_01":
        glance-=6.7*_pulse(seconds,.38,2.23,loop)-5.1*_pulse(seconds,half+.47,2.03,loop)
    elif w["id"]=="R08_Walk_00":
        glance+=4.15*_pulse(seconds,-.42,2.36,loop)

    e,n,_,_,heading=pose["torso"]
    yaw=heading+turn+glance+cruise*(.47*breath-twist*energy*cos(a+.126))
    pitch=-1.61+cruise*(1.61-lean+.62*sin(2.*a+.27)+.24*hand*sin(a))
    pitch+=.39*breath-.081*abs(glance)-.075*turn
    # The root remains on the exact route. The higher mid-stance is absorbed
    # by the knees and settles into a quiet two-foot stance during the turn.
    height=.913-cruise*(.008+.019*cos(2.*a-.146)+.0017*hand*cos(a))
    height+=.0017*breath-.00051*turn
    forward=sin(radians(heading)),cos(radians(heading))
    legs=[]
    for suffix,sign in (("_l",1),("_r",-1)):
        foot=pose["shoe"+suffix]
        he,hn,_=_joint((e,n,0.,pitch,yaw),0.,.097*sign,scale)
        de,dn=(foot[0]-he)/scale,(foot[1]-hn)/scale
        x=de*forward[0]+dn*forward[1]
        y=-de*forward[1]+dn*forward[0]
        z=(foot[2]-w["z"])/scale
        height=_limit(height,z+sqrt(max(.01,.859**2-x*x-y*y)))
        legs.append((suffix,sign,he,hn,x,y,z))
    out=pose.copy()
    root_z=w["z"]+height*scale
    out["torso"]=(e,n,root_z,pitch,yaw)
    for suffix,sign,he,hn,x,y,z in legs:
        _leg(out,suffix,(he,hn,root_z),x,y,height-z,heading,scale)
        shoulder=_joint(out["torso"],-.453,.207*sign,scale)
        # A relaxed elbow lags the upper arm. Favoured and load-bearing sides
        # differ slightly in reach, without locking either arm to the torso.
        bias=hand*sign
        lag=.068*sign+.06*sin(seed)+.046*sin(5.*rhythm+seed)
        wave=-sign*(.93*cos(a+lag)+.07*cos(3.*a-.27))
        swing=amplitude*energy*wave*(1.+.064*bias)
        upper=-6.4+.68*bias+.42*breath+cruise*(swing+.86*sin(2.*a-.43))
        upper+=turn*.225*sign
        bend=15.6+cruise*(flex-15.6-5.45*sign*cos(a-.354+lag)+1.54*bias)
        bend+=.95*breath+.35*turn+(.55 if bias<0 else .19)*abs(glance)
        lower=upper+bend
        # The upper arm opens away from the side seam, then the hand swings
        # a little towards the midline as it clears the front of the jacket.
        arm_yaw=yaw-sign*(3.72*sin(radians(upper*3.1))+.32*breath)
        fore_yaw=yaw+sign*(5.33*sin(radians(lower*2.05))-.86)
        out["upper"+suffix]=(*shoulder,upper,arm_yaw)
        elbow=_joint(out["upper"+suffix],.305,0.,scale)
        out["lower"+suffix]=(*elbow,lower,fore_yaw)
    return out
