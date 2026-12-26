"""Stop at the east crossing, follow the passers-by, then enter on green."""
from .a1_r28_approach import smooth
from .roads_streetscape import RJ_BRG, _line_point
from ...ue_scripts import a1_intervals as schedule

START,END=648,1152
FOLLOW="R06_Traffic_11"


def stop_rows(scene):
    car=next(c for c in scene["r06_traffic"] if c['id']==FOLLOW)
    body=next(p for p in scene["props"] if p["id"]==FOLLOW)
    assert car["plan"]["cut"]<START/24.
    rows=[]
    for f in range(END):
        t=f/24.
        xy=schedule.position(car,t,body["position_en_m"])[:2]
        x,y=_line_point(xy,RJ_BRG+180,1.183,-.164)
        # Slow pan follows the two people crossing from left, then recover
        # the road centre before the car pulls away beneath the viaduct.
        yaw=(223.2+25.1*smooth(t,27.3,31.2)-19.4*smooth(t,31.1,35.62)
             +10.26*smooth(t,35.4,39.96)-19.2*smooth(t,42.4,47.96))
        pitch=(1.93-5.63*smooth(t,27.,29.74)+6.07*smooth(t,31.,35.7)
               -1.82*smooth(t,37.2,41.)+4.83*smooth(t,43.,47.8))
        rows.append([f,round(x,6),round(y,6),2.047,round(yaw,6),round(pitch,6)])
    return rows
