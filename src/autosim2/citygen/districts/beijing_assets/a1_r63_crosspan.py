"""One stationary, elevated view in a through lane, facing two directions.

P01 and P05b share the same panoramic capture position. These are artistic
fits using the refuge end, flexible posts, signal head and rail parapet.
There is no measured camera calibration. Older single views remain available.
"""
from .a1_r13_mall import _xy

_ORIGIN = (153.662, -6.241, 2.32)
_ANGLES = (
    ("SharedPier",157.74,-4.07,64.31,"P01 facing the A1 pier on the southeast corner"),
    ("SharedWest",213.224,-3.37,80.744,"P05b back along the crossing toward the footbridge"),
)


def sweep_rows():
    """A camera boom above traffic, never a pedestrian route in the road."""
    x,y=_xy(*_ORIGIN[:2])
    rows=[]
    for i in range(216):
        t=min(1.,max(0.,(i-31.)/145.))
        a=t**3*(10.+t*(-15.+6.*t))
        yaw,pitch=(round(_ANGLES[0][k]*(1.-a)+_ANGLES[1][k]*a,6) for k in (1,2))
        rows.append([i,round(x,6),round(y,6),_ORIGIN[2],yaw,pitch])
    return rows


def finish_crosspan(scene,folder):
    if scene.get("r63_crosspan") or not scene.get("r61_sidelife"):
        return
    template=next(c for c in scene["cameras"] if c["id"]=="PierFront")
    for name,yaw,pitch,fov,desc in _ANGLES:
        scene["cameras"].append(dict(template,id=name,
            position_en_m=[*_xy(*_ORIGIN[:2]),0.],height_above_surface_m=_ORIGIN[2],
            bearing_deg=yaw,pitch_deg=pitch,hfov_deg=fov,description=desc))
    scene["r63_crosspan"]=dict(estimated=True,frames=216,references=["P01","P05b"],
        views=[v[0] for v in _ANGLES],eye_sr_m=list(_ORIGIN),sweep_hfov_deg=72.)
