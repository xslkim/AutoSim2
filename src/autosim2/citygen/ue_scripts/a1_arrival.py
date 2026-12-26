"""One approach and platform dwell, with a concealed reset in the 48 s shot.

Position is in metres along the elevated line (station centre = 0). The
velocity has a raised-cosine braking phase, making acceleration continuous
both at the brake point and at standstill. No UE dependencies.
"""
from math import sin, cos, pi


def sample(spec, seconds):
    seconds=(seconds+spec["phase_s"])%spec["period_s"]
    start=spec["start_u"]
    distance=spec["stop_u"]-start
    approach=spec["cruise_s"]
    braking=spec["brake_s"]
    speed=distance/(approach+braking*.5)
    if seconds<=approach:
        return start+max(0.,seconds)*speed,speed,0.
    if seconds>=approach+braking:
        return spec["stop_u"],0.,0.
    t=seconds-approach
    phase=t*pi/braking
    delta=.5*speed*(t+sin(phase)*braking/pi)
    return (start+speed*approach+delta, .5*speed*(1.+cos(phase)),
            -.5*speed*pi*sin(phase)/braking)


def relative_cm(spec, seconds):
    u=sample(spec,seconds)[0]
    e,n=spec["forward_en"]
    origin=sample(spec,0.)[0]
    return (u-origin)*100.*e, -(u-origin)*100.*n
