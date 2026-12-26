"""On-car view as the Hongda queue starts up. Times use the 48s traffic clock."""
from .a1_r10_hongda import HD_BRG
from .roads_streetscape import _line_point
from ...ue_scripts import a1_intervals

START, END = 552, 1056
FOLLOW = "R12_Queue_02"


def smooth(t, a, b):
    q = min(1.,max(0.,(t-a)/(b-a)))
    return q*q*(3.-2.*q)


def approach_rows(scene):
    vehicle = next(c for c in scene["r06_traffic"] if c["id"]==FOLLOW)
    actor = next(p for p in scene["props"] if p["id"]==FOLLOW)
    if vehicle["plan"]["cut"] <= END/24.:
        raise ValueError("Camera vehicle resets inside shot")
    poses = []
    for i in range(END):
        t = i/24.
        e,n,turn,_=a1_intervals.position(vehicle,t,actor["position_en_m"])
        # Roof clamp on front header, panning independently of steering.
        x,y = _line_point((e,n),HD_BRG+turn,1.11,-.28)
        yaw = (182.2-32.2*smooth(t,22.9,28.26)+12.3*smooth(t,29.1,33.83)
               +68.9*smooth(t,33.59,38.38)+6.8*smooth(t,39.,43.96))
        pitch = (4.98-5.43*smooth(t,23.,27.32)+3.41*smooth(t,28.,33.43)
                 +10.2*smooth(t,33.8,37.54)-3.9*smooth(t,39.2,43.9))
        poses.append([i,round(x,6),round(y,6),1.923,round(yaw,6),round(pitch,6)])
    return poses
