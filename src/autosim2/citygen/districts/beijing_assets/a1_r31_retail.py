"""Looking back over the mall from a westbound SUV. No edit at its rig change."""
from .roads_streetscape import RJ_BRG,_line_point
from .a1_r28_approach import smooth
from ...ue_scripts import a1_intervals, a1_r27_traffic

START,END=432,936
FOLLOW="R06_Traffic_28"


def mount(scene):
    p={v["id"]:v for v in scene["props"]}
    vehicle=next(c for c in scene["r06_traffic"] if c["id"]==FOLLOW)
    rig=next(v for v in scene["r27_extensions"] if v["source"]==FOLLOW)
    handoff=round(vehicle["plan"]["cut"]*24)
    assert vehicle["sign"]==-1 and START<handoff<END
    def position(i):
        if i<handoff:
            return a1_intervals.position(vehicle,i/24.,p[FOLLOW]["position_en_m"])[:2]
        state=a1_r27_traffic.state(vehicle,rig,i)
        assert state[1]
        x,y,_,_=a1_r27_traffic.transform(vehicle,rig["parts"][0],p,state)
        return x/100.,-y/100.
    return position


def retail_rows(scene):
    sample=mount(scene)
    rows=[]
    for i in range(END):
        # Heading relative to north. Hold the sign and display in the frame
        # through the centre of the block before panning back to both bridges.
        t=i/24.
        x,y=_line_point(sample(i),RJ_BRG,.76,.42)
        yaw=173.2-35.6*smooth(t,17.7,25.6)-48.9*smooth(t,25.64,36.45)-14.8*smooth(t,35.62,39.31)
        pitch=5.69-2.97*smooth(t,18.,25.3)+.69*smooth(t,26.,32.)-2.0*smooth(t,33.97,38.76)
        rows.append([i,round(x,6),round(y,6),2.44,round(yaw,6),round(pitch,6)])
    return rows
