"""One uncut pedestrian pass from the rear bicycle row to the forecourt.
Keep a fixed game clock through the head turn to the mall and the walk back.
"""
from math import cos,pi,sin,hypot

from .a1_r13_mall import _xy


# t, distance along and across Rongjing, corresponding velocities in m/s.
COURSE = (
    (0.,108.15,26.64,1.574,.006),
    (9.,122.31,26.77,1.568,.028),
    (14.,130.16,26.96,1.58,.118),
    (18.8,137.53,28.54,1.458,.569),
    (22.8,142.94,31.63,1.258,.776),
    (25.,145.84,32.93,1.287,.685),
    (27.76,148.42,35.92,.225,1.469),
    (32.7,148.78,43.56,-.04,1.51),
    (35.95,148.52,47.64,-.251,.407),
    (37.43,147.52,47.92,-1.019,-.087),
    (39.45,145.61,47.32,-.434,-.896),
    (42.5,145.3,43.32,.036,-1.449),
    (48.,145.72,35.56,.086,-1.396),
)


def sample(t):
    for a,b in zip(COURSE,COURSE[1:]):
        if a[0]<=t<=b[0]:
            dt=b[0]-a[0]
            u=(t-a[0])/dt
            v=1-u
            return tuple(v*v*((1+2*u)*a[k]+u*dt*a[k+2])+
                         u*u*((1+2*v)*b[k]-v*dt*b[k+2]) for k in (1,2))
    raise ValueError(t)


def ease(t,lo,hi):
    u=min(max((t-lo)/(hi-lo),0.),1.)
    return u*u*(3.-2.*u)


def forecourt_rows():
    rows=[]
    prev=sample(0.)
    distance=0.
    for i in range(1152):
        t=i/24.
        x,y=sample(t)
        step=hypot(x-prev[0],y-prev[1])
        prev=x,y
        distance+=step
        stride=2*pi*distance/1.517
        # Look up at the station before glancing across the parking racks.
        # On reaching the stairs, shift left in world coordinates, linger on
        # the lights and then turn past the elevated walkway to the crossing.
        def beat(a,b):
            return ease(t,a,b)
        yaw=(81.6+17.3*beat(0.,5.2)-35.32*beat(5.,11.6)+26.84*beat(11.3,17.21)
             +22.*beat(16.92,22.59)+33.96*beat(22.3,28.12)+5.3*beat(28.25,32.2)
             -6.78*beat(32.18,35.24)+98.*beat(35.7,41.9)+89.12*beat(41.76,47.67))
        pitch=(1.05+6.84*beat(0.,4.)-11.14*beat(5.1,10.51)+6.08*beat(10.,15.1)
               +7.58*beat(15.6,21.)-11.27*beat(20.95,25.7)+9.02*beat(25.8,30.7)
               -10.52*beat(30.46,34.9)+10.81*beat(35.9,40.43)-9.43*beat(41.1,46.16))
        b=yaw*pi/180.
        sway=.017*sin(stride)
        e,n=_xy(x,y)
        h=1.79+.01*cos(2*stride+.64)+.0065*sin(stride+.37)
        rows.append([i,round(e+sway*cos(b),6),round(n-sway*sin(b),6),round(h,6),
                     round(yaw+.12*sin(stride),6),round(pitch+.08*sin(stride*2),6)])
    return rows


def finish_forecourt(scene,folder):
    if "r40_forecourt" in scene:
        return
    keys=dict(Promenade=12,TurnIn=351,ByCases=614,ExitStairs=854,FacingMall=987,FacingRoad=1115)
    rows=forecourt_rows()
    base=next(x for x in scene["cameras"] if x["id"]=="A1Walkup")
    for uid,index in keys.items():
        assert not any(c["id"]==uid for c in scene["cameras"])
        _,x,y,z,yaw,pitch=rows[index]
        scene["cameras"].append(dict(base,id=uid,position_en_m=[x,y,0.],
            height_above_surface_m=z,bearing_deg=yaw,pitch_deg=pitch,hfov_deg=78.5,
            description="Walk through bicycle apron and forecourt, frame "+str(index)))
    scene["r40_forecourt"]=keys
