"""Walking backwards in the clear passage between the parked bicycle banks."""
from math import atan2, degrees, hypot, sin, tau
from .a1_r13_mall import _xy
from .roads_streetscape import _along_s, RJ_ORIGIN, RJ_BRG
from ...ue_scripts import a1_motion


def smooth(a,b,t):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3.-2.*u)


def portrait_rows(scene):
    w=next(q for q in scene["r08_walkers"] if q["id"]=="R08_Walk_00")
    out=[]
    for i in range(504):
        t=i/24.
        # A stable aim at the travel line, independent of footfall and head tilt.
        pose=a1_motion.sample(w,t)["torso"]
        s=_along_s(pose[:2],RJ_ORIGIN,RJ_BRG)
        settle=smooth(0.,6.4,t)
        release=smooth(10.1,19.65,t)
        advance=2.038-1.046*settle+2.392*release
        lateral=-.524+.89*smooth(0.,11.2,t)-.654*smooth(11.2,20.92,t)
        e,n=_xy(s+advance,21.64+lateral)
        eye=1.598+.206*settle-.26*release+.006*sin(t*tau*1.64)
        yaw=RJ_BRG+180.+degrees(atan2(lateral,advance-.07))
        pitch=degrees(atan2(1.486+.266*settle-.48*release-eye,hypot(lateral,advance-.07)))
        out.append([i,round(e,6),round(n,6),round(eye,6),round(yaw,6),round(pitch,6)])
    return out
