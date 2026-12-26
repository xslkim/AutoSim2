"""Approach A1 from the public square. Local distances in metres.

The route follows the five actual R20 granite treads, then stops before the
ticket gates. A small lateral and vertical gait component uses distance along
the route so the stride shortens on the stairs. It does not alter scene time.
"""
from math import pi, sin, cos
from .roads_streetscape import RJ_BRG,RJ_ORIGIN,_line_point


def _ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def _speed_change(t,start,duration):
    # Exact integral of a cubic smoothstep speed change.
    a=max(0.,t-start)
    u=min(1.,a/duration)
    return max(0.,a-duration)+duration*(u**3-.5*u**4)


def _travel(t):
    a=_speed_change(t,11.0,1.13)
    b=_speed_change(t,14.36,.87)
    c=_speed_change(t,18.14,2.4)
    return 1.447*t-.716*a+.422*b-1.122*c


def plaza_rows():
    out=[]
    for i in range(504):
        t=i/24.
        d=_travel(t)
        r=31.37+d
        steps=sum(_ease((r-48.62-j*.36)/.54) for j in range(5))
        cadence=d/1.47+steps*.25
        cycle=cadence*2.*pi
        weight=1.-.881*_ease((t-18.)/2.4)
        s=148.91-.49*_ease((d-1.2)/9.4)+.24*_ease((d-12.)/4.)-.369*_ease((d-18.)/5.)
        s+=.022*weight*sin(cycle)
        z=1.782+.12*steps+.012*weight*cos(2.*cycle+.47)
        # A glance left towards the notices before looking into the hall.
        glance=_ease((d-10.1)/4.2)-_ease((d-15.9)/3.4)
        read=_ease((d-15.1)/4.8)-_ease((d-19.95)/3.4)
        bearing=149.8+3.2*_ease(d/5.8)-6.52*glance-19.8*read-6.72*_ease((d-20.)/4.7)
        pitch=7.6+4.7*_ease(d/5.9)-14.6*_ease((d-6.2)/7.1)-4.3*glance
        pitch+=8.18*_ease((d-15.)/4.3)-6.60*_ease((d-20.3)/3.7)
        en=_line_point(RJ_ORIGIN,RJ_BRG,s,r)
        out.append([i,round(en[0],6),round(en[1],6),round(z,6),
                    round(bearing+.14*weight*sin(cycle),6),round(pitch+.1*weight*sin(2*cycle),6)])
    return out


def register_plaza_views(scene):
    """Fixed roadside angle estimates and three samples of the entrance path."""
    template=next(c for c in scene["cameras"] if c["id"]=="A1Walkup")
    ids={c["id"] for c in scene["cameras"]}
    def add(name,position,z,bearing,pitch,hfov,label):
        if name not in ids:
            scene["cameras"].append(dict(template,id=name,position_en_m=[*position,0.],
                height_above_surface_m=z,bearing_deg=bearing,pitch_deg=pitch,
                hfov_deg=hfov,description=label))
    add("CycleBridge",_line_point(RJ_ORIGIN,RJ_BRG,93.24,13.41),
        2.35,60.6,2.4,73.4,"S03 estimated approach along curb lane")
    add("MallAcross",_line_point(RJ_ORIGIN,RJ_BRG,32.16,-12.67),
        2.44,148.8,4.9,87.9,"S06 estimated across the road")
    rows=plaza_rows()
    for name,f in (("PlazaSteps",293),("Threshold",400),("Concourse",485)):
        _,e,n,z,b,pitch=rows[f]
        add(name,(e,n),z,b,pitch,72.,"A1 entry path at frame "+str(f))
