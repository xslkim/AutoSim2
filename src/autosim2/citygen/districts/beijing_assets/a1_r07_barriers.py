"""Street-type separation for the Rongjing commercial corridor, in local metres."""
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point


def barrier(mb, start, end, r, z=.019, high=False):
    """Painted straight pickets on ballast feet. White loops are confined to parking."""
    if end <= start+.5:
        return
    n=max(1,round((end-start)/3.09))
    width=(end-start)/n
    mat='r05_road_fence'
    height=.905 if high else .51
    def block(s,z0,l,w,h,m=mat):
        mb.add_box(*_line_point(RJ_ORIGIN,RJ_BRG,s,r),z+z0,l,w,h,m,bearing_deg=RJ_BRG)
    for h in (.116,height-.041):
        block((start+end)/2,h,end-start,.051,.042)
    for i in range(n+1):
        x=start+i*width
        block(x,.002,.30,.482,.067,'concrete_medium')
        block(x,.069,.16,.207,.046)
        block(x,.115,.109,.108,height-.025)
        block(x,height+.087,.135,.139,.039)
        block(x,height+.126,.084,.084,.023)
        if i<n:
            for j in range(1,17):
                block(x+j*width/17,.157,.024,.025,height-.19)
