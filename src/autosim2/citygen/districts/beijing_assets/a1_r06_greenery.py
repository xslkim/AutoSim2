"""Street trees and layered planting for the A1 pilot. RJ coordinates are local metres."""
from __future__ import annotations

from math import cos, sin, tau
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import (
    RJ_BRG, RJ_ORIGIN, _add_leaf_sprig_card, _add_tree_pit, _line_point, _stable_seed,
)

_DARK, _LIGHT = "bj_leaf_masked_dark", "bj_leaf_masked_green"


def _point(s, r):
    return _line_point(RJ_ORIGIN, RJ_BRG, s, r)


def _branch(mb, a, b, base, tip, sides=5):
    # Horizontal rings keep the irregular ascending forks connected at their joints.
    ring = [(cos(i*tau/sides), sin(i*tau/sides)) for i in range(sides)]
    mb.add_loft([[(x+u*radius, y+v*radius, z) for u,v in ring]
                 for (x,y,z), radius in ((a,base), (b,tip))], "tree_bark", uv_scale_m=0.75)


def _spray(mb, rng, p, angle, pitch, length, width, shade):
    _add_leaf_sprig_card(mb, *p, angle, pitch, width, length, rng.uniform(.2,.53),
                         _DARK if rng.random() < shade else _LIGHT)


def _evergreen(mb, rng, x, y, z, height, radius):
    """Offset sprays hanging off a slender leader, narrowing towards the tip."""
    mb.add_cylinder(x, y, z-.01, .13, .026, .95*height, "tree_bark", segments=7)
    phase = rng.uniform(0, tau)
    lean = rng.uniform(-.22,.22)
    for level in range(12):
        t = level/12
        width = radius * (.96-.77*t) * (.72 if level == 0 else 1)
        phase += rng.uniform(.64,1.31)
        for i in range(9):
            a = phase + i*tau/9 + rng.uniform(-.19,.19)
            L = width*rng.uniform(.86,1.19)
            h = z+height*(.17+.80*t)+rng.uniform(-.11,.11)
            p = x+t*lean+.48*L*cos(a), y+.48*L*sin(a), h
            _spray(mb, rng, p, a, -.26+.76*t, 1.22*L, .73*L+.23, .91-.31*t)
            _spray(mb, rng, p, a+.28, 1.08, .16*height, .60*L+.12, .86-.28*t)


def add_street_tree(mb: MeshBuilder, tree_id: str, cx: float, cy: float, z0: float,
                    height=8.4, canopy_radius=2.6, style="scholar", with_pit=True,
                    pit_bearing=RJ_BRG) -> None:
    """Drop-in for the previous broadleaf, retaining existing tree IDs and pit locations."""
    rng = Random(_stable_seed(tree_id + ":r06"))
    if with_pit:
        _add_tree_pit(mb, cx, cy, z0, pit_bearing)
    mall = tree_id.startswith("bj:a1:r05:mall:")
    # Replace, rather than duplicate, the small mall-side group by the lift.
    if style == "cypress" or (mall and float(tree_id.split(":")[-1]) in (105.,101.9,96.8,87.6,103.8)):
        _evergreen(mb, rng, cx, cy, z0, height*.88, canopy_radius*.66)
        return

    upright = style == "poplar"
    low = tree_id.startswith("bj:r06:")
    # Per-tree bias in crown depth, aspect and sun-facing lean. The same street retains
    # a consistent clear stem below the first fork; no foliage at pedestrian eye level.
    h = height*rng.uniform(.90,1.09)
    w = canopy_radius*rng.uniform(.87,1.12)*(.72 if upright else 1.05)
    fork_h = max(2.5, h*rng.uniform(.29,.42))
    tr = min(.205, max(.104,.018*h))
    angle = rng.random()*tau
    lean = rng.uniform(.07,.32)
    root = (cx, cy, z0+.28)
    fork = (cx+lean*cos(angle), cy+lean*sin(angle), z0+fork_h)
    mb.add_cylinder(cx, cy, z0-.018, tr*1.46, tr, .30, "tree_bark", segments=7)
    _branch(mb, root, fork, tr, tr*.74, 7)
    # Some avenues use whitewashed lower trunks. Keep a few old trunks unpainted.
    if tree_id.startswith("bj:rongjing:") and rng.random() < .73:
        white = rng.uniform(.92,1.21)
        t = (white-.28)/(fork_h-.28)
        x,y = cx+t*(fork[0]-cx), cy+t*(fork[1]-cy)
        mb.add_cylinder(cx,cy,z0+.028,tr*1.46,tr+.008,.262,"white_plaster_aged",segments=7)
        rings = [[(u+rad*cos(i*tau/7),v+rad*sin(i*tau/7),z) for i in range(7)]
                 for u,v,z,rad in ((*root,tr+.008),(x,y,z0+white,tr*(1-.26*t)+.008))]
        mb.add_loft(rings, "white_plaster_aged", uv_scale_m=.80)

    count = rng.randint(6,8) if low else rng.randint(8,11)
    ellipse = rng.uniform(.75,1.0)
    skew = rng.uniform(-.24,.24)
    for j in range(count):
        a = angle + 2.40*j + rng.uniform(-.21,.21)
        t = (j+rng.random())/count
        spread = w * rng.uniform(.69,1.08) * (1-.76*t**3)
        end_z = z0+fork_h+(h-fork_h)*(.35+.56*t)
        dx = spread*cos(a)+w*skew*t
        dy = spread*sin(a)*ellipse
        knee = (fork[0]+dx*.41, fork[1]+dy*.41, fork[2]+(end_z-fork[2])*.56)
        _branch(mb, fork, knee, tr*.48, tr*.26)
        for side in (-1,1):
            split = rng.uniform(.19,.41)*side*w
            p = (fork[0]+dx-sin(a)*split, fork[1]+dy+cos(a)*split,
                 end_z+rng.uniform(-.32,.28))
            _branch(mb, knee, p, tr*.26, tr*.045, 4)
            n = 5 if low else 7
            for i in range(n):
                b = a+2.4*i+rng.uniform(-.36,.36)
                f = rng.uniform(.05,.34)*w
                pos = (p[0]+cos(b)*f, p[1]+sin(b)*f, p[2]+rng.uniform(-.42,.42))
                size = max(1., w*.56)*rng.uniform(.79,1.16)
                _spray(mb, rng, pos, b, rng.uniform(.38,1.44)*(-1 if i%3 == 1 else 1),
                       size, size*rng.uniform(.70,1.08), .77-.61*t)


def _bed(mb, s, r, length, width, angle, grade=.16):
    """Granite-edged planting with low, overlapping evergreen and groundcover sprays."""
    x,y = _point(s,r)
    rng = Random(_stable_seed(f"bed:{s}:{r}"))
    mb.add_box(x,y,-.08,length,width,grade+.24,"curb_granite",bearing_deg=angle)
    mb.add_box(x,y,grade+.16,length-.21,width-.21,.038,"tree_bark",bearing_deg=angle)
    spacing = .41
    n = max(3,round((length-.60)/spacing))
    for i in range(n):
        u = (i/(n-1)-.5)*(length-.62)
        high = .72+.15*sin(.97*u)+rng.uniform(-.12,.12)
        for off in (-.23, .16):
            px,py = _line_point((x,y), angle, u+rng.uniform(-.1,.1), width*off)
            h = high*(.63 if off<0 else 1)
            for k in range(5):
                yaw = 2.40*k+.7*i
                _spray(mb, rng, (px+.14*cos(yaw),py+.14*sin(yaw),grade+.19+h*.42),
                       yaw, rng.uniform(.46,1.25), h*1.24, rng.uniform(.43,.73), .48 if off<0 else .78)


def add_greenery(mb: MeshBuilder, tree_fn=add_street_tree) -> None:
    """New planting restricted to flank, rear and setback areas, clear of crossing and bike aisles."""
    # The first two beds run behind the west end of parking; leave the lift mouth and aisle open.
    for bed in ((104.9,24.45,3.05,1.82,RJ_BRG+90), (101.9,27.5,3.54,1.9,RJ_BRG+90),
                (89.1,32.66,7.3,2.14,RJ_BRG), (96.9,34.72,4.5,1.94,RJ_BRG+90),
                (102.24,47.85,8.4,1.56,RJ_BRG+90), (100.,55.36,4.9,1.82,RJ_BRG+90),
                (113.9,71.6,9.7,2.08,RJ_BRG+90), (114.05,89.6,9.4,2.12,RJ_BRG+90),
                (114.8,110.,12.,2.30,RJ_BRG+90), (115.2,133.,10.4,2.18,RJ_BRG+90)):
        _bed(mb,*bed)
    # Staggered silhouettes carry the treeline past the station instead of terminating
    # abruptly at the last kerbside tree. The A1 walk follows s >= 122 in these bays.
    for s,r,h,w,style in (
        (104.1,28.45,5.9,1.98,"cypress"), (92.2,32.5,5.12,1.65,"cypress"),
        (114.1,68.5,8.1,2.76,"scholar"), (113.55,75.1,6.48,2.1,"cypress"),
        (114.4,87.7,9.24,2.65,"scholar"), (114.5,93.0,7.8,2.26,"poplar"),
        (114.65,105.1,6.82,2.12,"cypress"), (115.,115.2,8.93,3.02,"scholar"),
        (115.1,130.3,7.65,2.31,"poplar"), (114.75,137.3,6.86,2.4,"cypress"),
        (113.3,146.5,8.7,2.84,"scholar"), (114.4,162.45,9.4,3.26,"scholar"),
        (113.55,171.,6.8,2.19,"poplar"), (114.2,187.2,9.38,3.12,"scholar"),
    ):
        tree_fn(mb, f"bj:r06:south:{s}:{r}", *_point(s,r), .16,
                        h, w, style, with_pit=r>140 or s<110)
    # Offset, discontinuous beds along the far office aprons. Keep the back entries open.
    for s,r in ((60.,-31.),(78.,-32.),(114.,-30.),(130.,-31.),(144.,-29.),
                (197.,-31.),(213.,-33.),(230.,-32.)):
        _bed(mb,s,r,10.6,2.26,RJ_BRG,grade=.03)
        for offset in (-3.2,2.8):
            tree_fn(mb, f"bj:r06:office:{s}:{offset}", *_point(s+offset,r), .03,
                            8.8+sin(s*2+offset), 2.81, "poplar" if s%3 else "scholar", with_pit=False)
