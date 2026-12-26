"""Pair of upper lids turning with the head, at the actual corneal centres."""
from math import radians, sin, cos

X = .09155
Z = .14090
SWEEP = 44.


def fraction(w,t):
    # A short closing stroke followed by a slightly longer reopening.
    # Keyed on the shared clip clock; no random calls or frame-rate dependence.
    phase=t%48.
    for at in w["r29_lids"]:
        dt=phase-at
        if 0.<=dt<.243:
            v=min(dt/.087,1.,(.243-dt)/.131)
            return v*v*(3.-2.*v)
    return 0.


def blink(w,t,head):
    e,n,z,pitch,az=head
    p,b=radians(pitch),radians(az)
    advance=(X*cos(p)-Z*sin(p))*w["scale"]
    rise=(Z*cos(p)+X*sin(p))*w["scale"]
    return (e+advance*sin(b),n+advance*cos(b),z+rise,pitch-SWEEP*fraction(w,t),az)
