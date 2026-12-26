"""Summer street trees behind the pedestrian bridge, in avenue-local metres."""

from math import cos, sin, tanh, tau
from random import Random


# Distances south of the crossing. Leave the two lamp lines at 42 and 102
# clear of tree pits as well as the larger lateral branches.
_ROWS = (
    (-18.0, (23.1, 35.3, 50.7, 65.3, 81.0, 94.9, 109.1, 126.3, 141.0, 156.4, 168.2, 182.7)),
    (22.2, (29.6, 47.5, 61.6, 77.5, 91.5, 108.2, 120.3, 136.8, 150.7, 164.2, 180.8)),
)


def _spray(tree, centre, radius, az, rng, colours, bend):
    """An open fan of shoots. The crown has no underlying hull."""
    x, y, z = centre
    verts, faces, tones = [], [], []
    phase = rng.random()*tau
    for i in range(16):
        # Asymmetric shoots, stratified between the shaded skirt and new growth.
        a = phase + i*2.40 + rng.uniform(-.33, .33)
        u, v = cos(a), sin(a)
        reach = radius*rng.uniform(.49, 1.06)
        dx = reach*u + .13*radius*cos(az)
        dy = reach*v + .13*radius*sin(az)
        dz = radius*((i%4)*.32 + rng.uniform(-.51, -.20))
        k = len(verts)
        # Two intersecting tapered twig fins. Interpolate AFTER the verge
        # warp so each blade base lies directly on its supporting twig.
        bx, ex = bend(x), bend(x+dx)
        verts.extend(((bx-.011*v,y+.011*u,z), (bx+.011*v,y-.011*u,z),
                      (bx,y,z-.012), (bx,y,z+.012), (ex,y+dy,z+dz)))
        faces.extend(((k,k+1,k+4), (k+2,k+3,k+4)))
        tones.extend((colours[0],colours[0]))
        for j in range(7):
            t = (j+rng.uniform(.16,.98))/7
            px, py, pz = bx+(ex-bx)*t, y+dy*t, z+dz*t
            b = a + (-1 if j%2 else 1)*rng.uniform(.38, 1.48)
            span = radius*rng.uniform(.30,.53)
            slope = max(rng.uniform(-.97,.84), (3.30-pz)/span+.20)
            tilt = rng.uniform(-.76,.76)
            exx = bend(x+dx*t+span*cos(b))-bend(x+dx*t)
            eyy = span*sin(b)
            wx, wy = -.32*span*sin(b), .32*span*cos(b)
            k = len(verts)
            # Each folded pentagon represents a small terminal leaf spray.
            for f, w, sag in ((0,0,0),(.36,-.91,.08),(.53,.92,.11),
                              (.76,-.56,.12),(1.,.06,-.16)):
                verts.append((px+exx*f+wx*w, py+eyy*f+wy*w,
                              pz+span*(slope*f+tilt*w*.32+sag)))
            faces.extend(((k,k+1,k+2), (k+1,k+3,k+2), (k+2,k+3,k+4)))
            hue = rng.choice((0,1,1,2) if i%4==0 else (1,2,2,3))
            tones.extend((colours[hue],colours[hue],colours[min(3,hue+1)]))
    tree.mesh(verts, faces, tones, smooth=False)


def _tree(tree, east, rng, bark, wood, soil, lip, colours):
    # On the narrow east verge, bias the crown away from the bus lane. A
    # continuous warp applied to both wood and foliage avoids a flat clipping plane.
    def bend(x):
        return 1.67*tanh(x/2.55) if east and x < 0 else x

    def branch(a, b, r0, r1, material, sides=6):
        tree.cylinder((bend(a[0]), *a[1:]), (bend(b[0]), *b[1:]),
                      r0, material, sides, r2=r1)

    tree.box((0,0,.157), (1.34,1.49,.014), soil)
    for side in (-1,1):
        tree.box((side*.72,0,.178), (.108,1.70,.056), lip)
        tree.box((0,side*.795,.178), (1.33,.112,.056), lip)

    scale = rng.uniform(.83,1.18)
    az = rng.random()*tau
    foot = (0,0,.162)
    lean = (.096*cos(az), .096*sin(az), .63)
    crotch = (rng.uniform(-.16,.16), rng.uniform(-.17,.17), rng.uniform(2.86,3.48))
    branch(foot,(0,0,.30),.248*scale,.208*scale,bark,10)
    branch((0,0,.277),lean,.216*scale,.155*scale,bark,10)
    branch(lean,crotch,.159*scale,.116*scale,bark,9)
    for i in range(5):
        a = az+tau*i/5
        branch((.52*cos(a),.52*sin(a),.183),(.04,.02,.354),.019,.087,bark,5)
    # Stagger bifurcations along a living leader, with successively shorter
    # high limbs so every tree has an individual, asymmetric skyline.
    last = crotch
    for i in range(8):
        a = az+2.40*i+rng.uniform(-.25,.25)
        h = (i+.5)/8
        joint = (.25*cos(a*.35),.22*sin(a*.35),crotch[2]+scale*(.19+3.55*h))
        branch(last,joint,(.12-.083*h)*scale,(.115-.084*h)*scale,bark)
        last = joint
        radius = scale*(1.78-.85*h)*rng.uniform(.86,1.09)
        fork = (joint[0]+radius*cos(a),joint[1]+radius*sin(a),
                joint[2]+scale*rng.uniform(.56,1.28))
        branch(joint,fork,(.088-.039*h)*scale,.038*scale,wood)
        _spray(tree,fork,rng.uniform(.82,1.17)*scale,a,rng,colours,bend)
        for side in (-1,1):
            b = a+side*rng.uniform(.39,1.16)
            reach = rng.uniform(.84,1.48)*scale*(1-.36*h)
            tip = (fork[0]+reach*cos(b),fork[1]+reach*sin(b),
                   fork[2]+rng.uniform(.04,.98)*scale)
            branch(fork,tip,.042*scale,.013*scale,wood,5)
            _spray(tree,tip,rng.uniform(.79,1.18)*scale,b,rng,colours,bend)


def build_trees(ir, root):
    """Append both rows to the caller's transformed scope."""
    bark = ir.mat("ZGC_G_Bark", "#554b40", rough=.91)
    wood = ir.mat("ZGC_G_Limbs", "#655c4c", rough=.85)
    soil = ir.mat("ZGC_G_Pit", "#483f31", rough=.95)
    lip = ir.mat("ZGC_G_Kerb", "#99988e", rough=.76)
    leaves = [ir.mat("ZGC_G_Leaf_%02d" % i, colour, kind="leaf", rough=.69)
              for i,colour in enumerate(("#213a21","#304a25","#405e29","#517130",
                                         "#65803b","#26412d","#395a34","#54783d"))]
    for row, (x, stations) in enumerate(_ROWS):
        for index, station in enumerate(stations):
            rng = Random(509000+row*100+index)
            palette = rng.choice(((0,1,2,3), (1,2,3,4), (0,5,6,7)))
            _tree(root.child((x,-station,0)), x>0, rng, bark, wood, soil, lip,
                  [leaves[i] for i in palette])
