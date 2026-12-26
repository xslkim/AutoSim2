"""Gaze targets for the A1 sequence and deterministic scene captures.

Each head is pivoted at the neck inside its coat. Positive bearing turns
clockwise from north. All angles remain unwrapped for Sequencer. A walking
pair must hand off exactly the same posture when exchanging endpoints.
"""
from math import sin, cos, radians, tau

PIVOT=.525


def _ease(x):
    k=min(1.,max(0.,x))
    return k*k*(3.-2.*k)


def _look(t,at,hold,turn=.48):
    return _ease((t-at)/turn)-_ease((t-at-hold-turn)/turn)


def face(w,t,root):
    e,n,z,pitch,yaw=root
    time=t%48.
    idx=w['r23_gaze']
    phase=tau*time/48.
    if w.get("r21_cross"):
        # At the near kerb turn left before stepping off. As the walker
        # approaches the median, check approaching traffic on the right.
        # The first and last seconds have the same neutral pose for both
        # actors of the paired handoff. Their clothes are also identical.
        stop=w["green_at"]
        group=idx//2
        blink=(idx%2)*.48
        q=phase+group*.77
        turn=2.4*sin(5.*q)+1.2*cos(8.*q)
        nod=-1.32+1.31*cos(9.*q)
        turn+=16.*_look(time,10.2+blink+group,1.41,.64)
        turn-=24.*_look(time,stop-3.56-blink,1.49,.56)
        turn+=10.*_look(time,stop-1.03,.53)
        turn-=26.*_look(time,stop+.77,1.07,.68)
        turn+=24.*_look(time,stop+7.78,1.36,.76)
        nod+=4.9*_look(time,stop-5.6,.83)
        nod-=5.8*(_look(time,stop-.12,.65)+_look(time,stop+16.55,.82))
    else:
        # Stagger glances along the promenade. Integer periods prevent a
        # repeated twitch at the 48 s boundary. No lookup depends on FPS.
        q=idx*1.384
        turn=2.42*cos(6*phase+q)+1.51*sin(9*phase-1.65*q)
        nod=1.08*sin(12*phase+.81*q)-1.+.84*cos(7*phase-q)
        for j in range(4):
            at=(time+3.981*idx-j*12.0)%48.
            weight=_look(at,1.91+j*.415,1.04+.28*((idx+j)%4),.51+.082*((idx+2*j)%3))
            if (j+idx)%4==2:
                nod-=6.8*weight
                turn-=4.7*weight
            else:
                turn+=(-1 if (j+idx)%3==0 else 1)*(10.5+2.82*((j+idx)%5))*weight
                nod+=(3.55 if j==1 else 1.4)*weight
        # Initiate the about-turn with the eyes, before the shoulders pivot.
        duration=w["length_m"]/w["speed_mps"]+.66
        lead=_look((t+w["offset_s"])%48.,duration-.55,.29,.43)
        turn+=16.*lead
    tilt=radians(pitch)
    bearing=radians(yaw)
    rise=w["scale"]*PIVOT
    f=-rise*sin(tilt)
    return (e+f*sin(bearing),n+f*cos(bearing),z+rise*cos(tilt),
            .48*pitch+nod,yaw+turn)
