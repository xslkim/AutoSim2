"""Winter planting in the passage between the station and retail return."""
from math import sin, cos, tau
from random import Random

from .a1_r06_greenery import _bed, _evergreen, _point
from .roads_streetscape import RJ_BRG


def add_winter_strip(mb):
    rng=Random(130218)
    # Seen beyond the bike racks, the taxi apron stays open at its north end.
    # Loose clusters and gaps for the side paths; positions are visual estimates.
    for s,r,length,span,trees in (
        (108.1,54.6,8.15,3.10,[(-2.51,5.6,1.72),(1.32,7.3,2.45)]),
        (110.6,66.6,9.3,3.15,[(-2.47,10.4,2.93),(.84,7.7,2.),(3.45,5.15,1.65)]),
        (108.4,84.8,12.2,3.2,[(-4.6,6.05,1.78),(-1.,8.94,2.75),(3.52,9.8,3.28)]),
        (110.1,105.4,14.9,3.9,[(-4.7,10.2,3.5),(-.9,7.8,2.02),(3.4,11.3,3.5)]),
        (109.1,126.3,14.,3.74,[(-4.6,6.7,2.2),(-1.2,9.3,2.83),(3.1,8.7,3.17)])):
        _bed(mb,s,r,length,span,RJ_BRG+90)
        for off,h,rad in trees:
            _evergreen(mb,rng,*_point(s+rng.uniform(-.6,.6),r+off),.353,h,rad)
    # Windblown leaves gather in discrete patches outside the walk line.
    for s,r,count in ((90.,34.,25),(97.97,34.7,22),(102.5,25.7,24),(106.6,23.9,35),
                      (105.6,28.85,42),(102.35,30.,17),(108.,49.98,24),
                      (110.,59.24,19),(114.8,65.7,12),(113.,70.4,23)):
        for i in range(count):
            x,y=_point(s+rng.gauss(0,.86),r+rng.gauss(0,.43))
            a=rng.random()*tau
            l=rng.uniform(.034,.064)
            width=l*rng.uniform(.36,.61)
            def p(u,v,z):
                return x+cos(a)*u*l-sin(a)*v*width,y+sin(a)*u*l+cos(a)*v*width,.164+z
            mat=rng.choice(("warm_wood","tree_bark","wing_room_kiosk_ochre","tree_bark"))
            tip=p(1,0,.001)
            heel=p(-1,0,.006)
            vein=p(.03,0,.011)
            for d in (1,-1):
                mb.add_triangle(heel,vein,p(-.12,d,.002),mat,flip=d<0)
                mb.add_triangle(vein,tip,p(-.12,d,.002),mat,flip=d<0)
