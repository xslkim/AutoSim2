"""An independent, human-height crossing take at the Hongda intersection.

The usable interval is seconds 22 to 43. Walk in the free strip just east
of the inner edge of the zebra, holding the leading walker to camera left.
"""
from math import cos, pi, sin

from autosim2.citygen.ue_scripts.a1_r21_crossing import _surface, en


def _ease(t):
    u=min(1.,max(0.,t))
    return u*u*(3.-2.*u)


def crossing_rows():
    out=[]
    for i in range(1152):
        t=i/24.
        run=min(21.,max(0.,t-22.))
        gait=run/1.041
        sway=sin(gait*2*pi)
        s=180.037+.112*cos(run*.35)+.014*sway
        r=-18.54+1.728*run
        z=1.656+_surface(s,r)+.011*cos(gait*4*pi+.2)
        # Begin at the pedestrian signal, pan past the oncoming figures
        # to A1 under the railway, then lift toward the station lettering.
        pan=_ease((run-3.2)/4.95)-_ease((run-8.2)/4.12)
        bearing=151.1+21.2*pan+39.5*_ease((run-13.22)/7.39)
        pitch=-1.9+3.3*pan+5.91*_ease((run-13.3)/7.24)
        e,n,_=en(s,r,z)
        out.append([i,round(e,6),round(n,6),round(z,6),
                    round(bearing+.13*sway,6),round(pitch,6)])
    return out

def register_detail_views(scene):
    from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point
    cam=next(c for c in scene["cameras"] if c["id"]=="BridgeEast")
    existing={c["id"] for c in scene["cameras"]}
    for name,x,y,h,az,pitch,fov in (
            ("LiftCourt",87.,30.,1.83,9.,11.5,81.),
            ("LiftStreet",93.,28.,1.74,0.,14.,83.),
            ("Visitors",66.45,34.,1.67,129.,.4,78.),
            ("CafeTable",31.68,40.8,1.52,96.5,-4.,70.),
            ("StationHall",147.7,49.22,1.71,150.,1.2,72.)):
        if name in existing:
            continue
        scene["cameras"].append(dict(cam,id=name,position_en_m=[*_line_point(RJ_ORIGIN,RJ_BRG,x,y),0.],
            height_above_surface_m=h,bearing_deg=az,pitch_deg=pitch,hfov_deg=fov,
            description="Pedestrian inspection of "+name))
