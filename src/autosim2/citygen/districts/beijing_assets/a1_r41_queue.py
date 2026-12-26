"""An uncut rear-of-queue camera, braking on Rongjing East Street."""
from .a1_r28_approach import smooth
from .roads_streetscape import RJ_BRG, _line_point
from ...ue_scripts import a1_intervals as schedule

START, END = 600,1104
CAR = "R06_Traffic_13"
LEAD = "R06_Traffic_11"
FOV = 69.


def queue_rows(scene):
    obj = next(row for row in scene["r06_traffic"] if row["id"] == CAR)
    origin = next(p for p in scene["props"] if p["id"] == CAR)["position_en_m"]
    assert obj["plan"]["cut"]*24 < START
    rows=[]
    for f in range(1152):
        t=f/24.
        xy=schedule.position(obj,t,origin)[:2]
        x,y=_line_point(xy,RJ_BRG+180.,.87,-.19)
        # Keep the left car fully in frame through braking, with a brief look
        # across the adjacent lane and back to the traffic light at release.
        yaw=RJ_BRG+180.+2.3+9.5*smooth(t,29.3,34.7)-11.4*smooth(t,35.2,39.6)
        pitch=-.93-4.01*smooth(t,29.3,33.48)+3.64*smooth(t,35.5,39.4)+.84*smooth(t,41.,45.2)
        rows.append([f,round(x,6),round(y,6),1.916,round(yaw,6),round(pitch,6)])
    return rows
