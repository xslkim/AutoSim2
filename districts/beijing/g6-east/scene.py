"""East G6 frontage, winter vehicles, passengers, and clipped boxwood."""
from math import cos, pi, radians, sin, tau
from random import Random

from beijing_assets import traffic
from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree


def _boxwood(scope, rng, shades, width, height, fine):
    # Low dense skirt, irregular dome, grouped outer sprays over the sunward half.
    verts, faces, tones = [], [], []
    n = 10 if fine else 7
    for z, r in ((.0,.63),(.42,1.),(.78,.82),(.97,.45),(.995,.05)):
        for i in range(n):
            a = tau*i/n
            rad = width*r*rng.uniform(.94,1.08)
            j = len(verts)
            verts.append((rad*cos(a),rad*sin(a),height*z))
            if j >= n:
                k = j+1 if i<n-1 else j-n+1
                faces.append((j-n,k-n,k,j))
                tones.append(rng.choice(shades[:2]))
    faces.append(tuple(range(len(verts)-n,len(verts))))
    tones.append(shades[1])
    scope.mesh(verts,faces,tones,smooth=True)
    if fine:
        sprays, leaves, colors = [], [], []
        for i in range(145):
            a = rng.uniform(-1.88,1.88)
            z = rng.uniform(.12,.99)
            r = width*(1.07-max(0.,z-.5)**2*2.27)
            x,y = cos(a)*r,sin(a)*r
            for sign in (-1,1):
                b = a + sign*.57
                k = len(sprays)
                sprays.extend(((x-.15*cos(a),y-.15*sin(a),z*height-.09),
                               (x-.055*sin(b),y+.055*cos(b),z*height),
                               (x+.08*cos(b),y+.08*sin(b),z*height+.042),
                               (x+.055*sin(b),y-.055*cos(b),z*height)))
                leaves.append((k,k+1,k+2,k+3))
                colors.append(rng.choice(shades))
        scope.mesh(sprays,leaves,colors)


def build_greenery(ir,root):
    g=root.child((0.,0.,0.),radians(24.))
    rng=Random(6301)
    bark=ir.mat("G6E_G_Bark","#514337",rough=.9)
    twig=ir.mat("G6E_G_Twig","#695b4a",rough=.91)
    soil=ir.mat("G6E_G_Pit","#40372d",rough=.89)
    lip=ir.mat("G6E_G_Kerb","#938e87",rough=.78)
    shades=[ir.mat(f"G6E_G_Winter{i}",color,kind="leaf",rough=.79)
            for i,color in enumerate(("#273524","#354629","#455730","#525e34"))]
    for s in (32.,41.,56.5,67.5,79.,91.,103.,116.,127.,136.):
        t=g.child((7.53,s,.14))
        t.box((0.,0.,.009),(1.23,1.23,.018),soil)
        for sign in (-1,1):
            t.box((sign*.64,0.,.022),(.07,1.34,.044),lip)
            t.box((0.,sign*.64,.022),(1.20,.07,.044),lip)
        winter_street_tree(t.child((0.,0.,.016),rng.uniform(-2.,2.)),rng,bark,twig,
                           scale=rng.uniform(1.06,1.29),fine_branches=s<72,trunk_sides=13)
    for s in (56.,68.,80.):
        evergreen_cypress(g.child((21.,s,.14)),rng,bark,shades,height=rng.uniform(4.,5.2),radius=1.29)
    hedge_fringe(g.child((22.5,82.,.14),-pi*.5),rng,twig,shades,24.,1.28,.56)
    # Wall toe lies outside the traffic path. Individual bushes, not a continuous wall.
    g.box((-9.75,49.,.06),(1.10,124.,.12),soil)
    g.box((-9.18,49.,.105),(.096,124.,.21),lip)
    for i in range(84):
        s=-12.15+i*1.47
        _boxwood(g.child((-9.74,s,.12)),rng,shades,rng.uniform(.60,.73),
                 rng.uniform(1.14,1.51),-3.<s<66.)


def build_traffic(ir,root):
    g=root.child((0.,0.,0.),radians(24.))
    m=traffic.palette(ir,"G6E_T_")
    rng=Random(603)
    # Turn-in vehicle still on the flat asphalt before the ramp at u=5.55.
    unit=g.child((3.76,16.72,0.),1.28)
    traffic.car(unit,m,m["pearl"],tall=True)
    for side in (-1,1):
        unit.box((-.06,side*.34,1.685),(.14,.079,.051),m["liner"])
    unit.box((-.06,0.,1.745),(.25,1.07,.095),m["alloy"])
    for sign,mat in ((-1,"tail"),(1,"blue")):
        unit.box((-.06,sign*.32,1.812),(.205,.405,.066),m[mat])
    for i,(x,s,tone,tall) in enumerate((
        (15.57,-1.78,"silver_warm",False),(15.64,1.85,"bone",True),
        (15.62,5.27,"pearl",True),(15.45,8.98,"silver_warm",False),
        (15.51,12.76,"red",False),(15.46,16.25,"pearl",True),
        (21.26,34.06,"charcoal_car",False),(21.40,38.66,"champagne",True),
        (21.33,43.06,"pearl",False),(21.28,51.89,"slate",False),
        (14.85,53.26,"silver_warm",True),(15.1,61.49,"pearl",False))):
        angle = (pi if i in (0,3,7,10) else 0.) + rng.uniform(-.034,.034)
        traffic.car(g.child((x,s,.14),angle),m,m[tone],tall=tall)
    for x,s,tone in ((-4.55,9.8,"slate"),(-1.28,26.1,"charcoal_car"),
                     (-7.9,28.8,"pearl"),(-4.8,47.5,"red"),(-1.45,63.8,"bone"),
                     (-7.86,76.1,"slate"),(-4.62,90.,"pearl"),(-1.24,99.,"silver_warm")):
        traffic.car(g.child((x,s,0.),pi*.5),m,m[tone])
    for i,s in enumerate((-.95,.04,.98,1.92,2.78,4.13,5.08,6.23)):
        traffic.cycle(g.child((10.85,s,.14),rng.uniform(-.22,.23)),m,
                      m[("blue","sun","slate","ink")[i%4]],electric=i in (2,4,5))
    for x,s,color in ((2.26,33.8,"ink"),(4.15,58.3,"slate")):
        traffic.cycle(g.child((x,s,0.),pi*.5),m,m["blue"],electric=True,rider=m[color])
    for i,(x,s,az) in enumerate(((10.16,18.74,-1.2),(13.86,23.24,.94),
        (14.61,23.95,.41),(21.85,26.88,-.4),(22.31,28.12,-.38),
        (24.02,37.07,-1.4),(10.08,39.6,1.3),(7.39,45.52,3.2),
        (7.44,46.29,2.8),(7.28,49.21,-2.7),(9.94,53.45,1.7),
        (11.57,32.6,1.87),(10.02,9.6,-1.27))):
        traffic.pedestrian(g.child((x,s,.14),az),m,m[("slate","ink","clay","bone")[i%4]],
                           m["denim" if i%3==1 else "ink"],index=i,winter=True)
