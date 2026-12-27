"""Traffic, passengers and early spring trees. All ground levels are local metres."""
from math import pi
from random import Random

from beijing_assets import traffic
from beijing_assets.foliage import summer_sophora, winter_street_tree, hedge_fringe


def build_greenery(ir, root):
    rng=Random(306)
    bark=ir.mat("AN_G_bark","#57473b",rough=.87)
    twig=ir.mat("AN_G_twig","#685b4e",rough=.83)
    soil=ir.mat("AN_G_soil","#463a2c",rough=.87)
    leaf=[ir.mat(f"AN_G_leaf{i}",tone,kind="leaf",rough=.83)
          for i,tone in enumerate(("#52672d","#718636","#829846","#485832"))]
    # Open tree crowns keep sightlines through to the recessed shops.
    rows = (
        (-21.6,.15,(-63,-51,-33,-22,-10,1,14,26,37,49,62,78,96,113,125,137,152,169,188)),
        (22.55,.15,(-74,-54,-38,-26,-12,0,8,27,43,57,72,87,103,123,150,171)),
        (16.58,.16,(32,44,53,66,79,95,106,117,129,141,157,170,193,216,246)),
    )
    for x,z,positions in rows:
        for i,y in enumerate(positions):
            t=root.child((x,y,z),rng.uniform(-3.,3.))
            t.cylinder((0.,0.,0.),(0.,0.,.015),.53,soil,9)
            size=rng.uniform(.90,1.23)
            if abs(y)<34 or (x<0 and i%3==0):
                winter_street_tree(t,rng,bark,twig,scale=size,fine_branches=abs(y)<22)
            else:
                summer_sophora(t,rng,bark,twig,leaf,scale=size*.91,distant=True)
    for y in (30,46,64,91,117):
        bed=root.child((16.60,y+11.,.16),-pi/2)
        bed.box((5.5,0.,.222),(10.8,.91,.444),leaf[3])
        hedge_fringe(bed,rng,twig,leaf,11.,1.13,.52)


def build_traffic(ir, root):
    m=traffic.palette(ir,"AN_T_")
    south,north=-pi/2,pi/2
    taxi=ir.mat("AN_T_taxi","#3195c2",kind="paint",rough=.29,metal=.25)
    for x,y,tone,tall in (
        (.37,15.54,"champagne",True),(-3.38,23.5,"slate",False),
        (3.61,34.9,"charcoal_car",False),(-.34,41.2,"pearl",False),
        (.08,70.2,"bone",True),(-3.47,57.4,"slate",False),
        (-.04,-20.3,"slate",False),(3.67,-30.8,"pearl",True),
        (-16.81,-21.2,"charcoal_car",False),(-16.53,4.3,"silver_warm",True),
        (-17.98,24.6,"pearl",False),(-12.64,47.7,"champagne",True),
        (8.05,19.28,"taxi",False),(11.67,22.6,"charcoal_car",False),
        (14.32,20.43,"pearl",False),(8.36,46.3,"slate",True),
        (11.41,62.66,"bone",False),(14.29,-28.3,"silver_warm",False),
        (8.15,-9.9,"slate",False),(11.46,-17.3,"bone",False)):
        traffic.car(root.child((x,y,0.),south if x<5.55 else north),m,
                    taxi if tone=="taxi" else m[tone],tall=tall,
                    taxi_gold=m["honey"] if tone=="taxi" else None)
    for x,y in ((-3.53,111.),(-12.67,76.)):
        traffic.bus(root.child((x,y,0.),south),m,m["navy_bus"],m["bone"],m["pearl"])
    for i,y in enumerate((-32.,-24.,-14.,-7.,.4,5.8,16.5,24.3,37.4,43.6)):
        traffic.car(root.child((-24.86,y,.15),north if i%3==1 else south),m,
                    m[("charcoal_car","slate","pearl","champagne")[i%4]],tall=i in (1,4,7))
    for i,y in enumerate((-28.5,-27.4,-26.4,-19,-17.8,-17,4.,4.91,5.72,6.91,15.2,16.1)):
        traffic.cycle(root.child((-21.85,y,.15),.34-.13*(i%4)),m,
                      m[("slate","blue","sun")[i%3]],electric=i%3==0)
    for i,(x,y,z,yaw) in enumerate((
        (-7.02,3.96,.36,-.27),(-7.74,7.88,.36,-.64),(-8.02,11.45,.36,.2),
        (-7.17,18.81,.36,-1.2),(-7.32,24.12,.36,.48),(-7.78,44.4,.36,-.58),
        (-8.83,-21.4,.36,-1.51),(-6.67,-18.4,.36,.32),
        (-26.64,-17.42,.15,1.7),(-26.35,-29.04,.15,2.69),(-26.59,6.06,.15,-1.47),
        (-26.89,9.42,.15,-1.88),(-22.68,19.12,.15,1.49),(-22.94,31.5,.15,-1.64),
        (22.55,14.3,.15,3.34),(22.43,18.54,.15,-2.74),(22.1,20.9,.15,-1.66))):
        traffic.pedestrian(root.child((x,y,z),yaw),m,
                           m[("ink","bone","ink","clay","sage","sky_shirt")[i%6]],
                           m["denim" if i%3 else "ink"],index=i,stride=.042 if z>.3 else .11)
