"""Preview-only approach to the west tile cut. No surveyed B02 junction."""
from math import radians,cos,sin
from random import Random

from shapely.geometry import Polygon
from beijing_assets.foliage import winter_street_tree
from road import CLIP_BOX


def build_context(ir,root):
    c=root.child((0.,0.,0.),radians(24.))
    concrete=ir.mat("G6E_X_concrete","#797d80",rough=.81)
    asphalt=ir.mat("G6E_X_asphalt","#464a50",kind="asphalt",rough=.81)
    pavement=ir.mat("G6E_X_paver","#948e84",rough=.69)
    mark=ir.mat("G6E_X_WhiteLine","#c8c6be",rough=.52)
    stone=ir.mat("G6E_X_clad","#b9a998",rough=.68)
    dark=ir.mat("G6E_X_dark","#454547",rough=.71)
    glass=ir.mat("G6E_X_glass","#5b7483",kind="facade_glass",rough=.21,metal=.21)
    bark=ir.mat("G6E_X_bark","#55483b",rough=.87)
    twig=ir.mat("G6E_X_twig","#645748",rough=.88)
    def clipped(u0,u1,s0,s1,height,mat):
        corners=((u0,s0),(u1,s0),(u1,s1),(u0,s1))
        a=radians(24.)
        poly=Polygon([(u*cos(a)-s*sin(a),u*sin(a)+s*cos(a)) for u,s in corners]).difference(CLIP_BOX)
        for part in getattr(poly,"geoms",[poly]):
            if part.area>.01:
                root.extrude_shapely(part,-.28,height,wall_mat=mat,top_mat=mat)

    clipped(-10.50,6.55,-30.,302.,0.,asphalt)
    clipped(6.55,27.5,105.,195.,.14,pavement)
    c.box((26.5,248.5,.025),(39.9,107.,.23),pavement)
    c.box((35.,171.5,-.005),(15.,47.,.24),pavement)
    for k in range(115,296,5):
        c.box((-12.91,k+2.5,2.145),(4.6,5.,4.59),concrete)
        c.box((-10.47,k+2.5,4.56),(.45,5.,.22),pavement)
        c.box((-10.54,k+2.5,2.155),(.27,5.,4.55),concrete)
    for s in range(150,296,10):
        for u in (-6.5,-3.):
            c.box((u,s,.002),(.13,3.6,.004),mark)
    rng=Random(208)
    for s in range(148,280,15):
        winter_street_tree(c.child((8.27,s,.14)),rng,bark,twig,scale=rng.uniform(.84,1.08))
    # Staggered low offices behind the continuation of the service lane.
    for s,length,x,levels in ((155,23,22,3),(182,19,25,4),(218,31,21,7),
                              (250,23,17,4),(278,26,24,10)):
        h=levels*3.32
        c.box((x+7.,s,.14+.5*h),(14.,length,h),stone)
        c.box((x+7.,s,.22+h),(14.34,length+.28,.17),dark)
        for j in range(levels):
            z=j*3.32+1.64
            c.box((x-.034,s,z),(.10,length-.72,1.88),glass)
            c.box((x+7.,s-.5*length-.027,z),(12.96,.085,1.88),glass)
        for i in range(1,int(length/3.6)+1):
            c.box((x-.083,s-.5*length+i*3.54,h*.5+.14),(.15,.39,h),stone)
