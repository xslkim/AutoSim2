"""April street life, Datun eastbound. B07-F also informs the curbside spaces."""
from math import pi
from random import Random

from beijing_assets import traffic
from beijing_assets.foliage import summer_sophora, winter_street_tree, hedge_fringe


def build_greenery(ir,root):
    rng=Random(307)
    bark=ir.mat("DT_G_bark","#564737",rough=.86)
    twig=ir.mat("DT_G_twig","#745e4b",rough=.8)
    soil=ir.mat("DT_G_pit","#534638",rough=.85)
    leaf=[ir.mat(f"DT_G_leaf{i}",tone,kind="leaf",rough=.86)
          for i,tone in enumerate(("#4e672e","#658137","#79913f","#34492a"))]
    rows=((-16.89,(-5.,8.,22.8,32.,44.,56.27,66.)),
          (-23.12,(14.,27.,38.,59.)),
          (29.32,(18.96,23.82,31.85)),
          (-19.23,(172.,183.,200.,218.,229.,249.)),
          (22.96,(151.,165.,178.,191.,207.,222.)),
          (34.,(50.,59.,66.)))
    for y,positions in rows:
        for x in positions:
            size=1.39 if x==22.8 else rng.uniform(.94,1.21)
            tree=root.child((x,y,.15),rng.uniform(-3.1,3.1))
            tree.cylinder((0.,0.,0.),(0.,0.,.013),.59,soil,10)
            if y==29.32 or x in (44.,59.,191.,229.):
                winter_street_tree(tree,rng,bark,twig,scale=size,fine_branches=x<40)
            else:
                summer_sophora(tree,rng,bark,twig,leaf,scale=size,distant=x not in (22.8,32.,56.27))
    for x,y,l in ((13.,-21.9,26.),(51.,-20.8,15.),(175.,-23.,20.)):
        bed=root.child((x+l,y,.15),pi)
        bed.box((l*.5,0.,.28),(l-.15,.96,.56),leaf[3])
        hedge_fringe(bed,rng,twig,leaf,l,1.14,.61)


def _box_truck(scope,m):
    # Two rear door panels, bolt rails and a step at the lower sill.
    for ax in (-1.9,1.75):
        for s in (-1,1):
            scope.cylinder((ax,s*.83,.38),(ax,s*1.05,.38),.38,m["rubber"],16)
            scope.cylinder((ax,s*1.05,.38),(ax,s*1.065,.38),.219,m["alloy"],12)
    scope.box((1.65,0.,1.15),(1.55,2.02,1.55),m["pearl"])
    scope.box((2.38,0.,1.42),(.12,1.84,.68),m["glass"])
    scope.box((-.78,0.,1.82),(3.45,2.16,2.45),m["bone"])
    scope.box((-.79,0.,.52),(3.86,2.22,.18),m["liner"])
    for side in (-1,1):
        scope.box((-2.51,side*.53,1.86),(.038,.995,2.27),m["pearl"])
        scope.box((-2.56,side*.33,1.81),(.056,.052,2.24),m["bright"])
        scope.box((-2.56,side*.73,.56),(.08,.34,.146),m["tail"])
        for h in (1.21,2.54):
            scope.box((-2.56,side*.93,h),(.059,.24,.078),m["alloy"])
    scope.box((-2.57,0.,.54),(.06,.44,.14),m["plate_yel"])


def build_traffic(ir,root):
    m=traffic.palette(ir,"DT_T_")
    east,west=0.,pi
    for x,y,yaw,tone,tall in (
        (23.4,-.35,east,"pearl",False),(55.7,-3.86,east,"bone",True),
        (60.8,-10.89,east,"charcoal_car",True),(-7.2,17.6,west,"charcoal_car",True),
        (44.5,14.2,west,"champagne",True),(8.61,18.75,west-.17,"pearl",False),
        (32.7,18.56,west,"pearl",False),(99.,-4.2,east,"charcoal_car",False),
        (131.,6.7,west,"red",False),(165.,10.8,west,"slate",True),
        (144.,-3.9,east,"bone",False),(170.,-7.36,east,"champagne",False),
        (117.,11.36,west,"bone",True),(55.,17.65,west,"slate",False)):
        traffic.car(root.child((x,y,0.),yaw),m,m[tone],tall=tall)
    _box_truck(root.child((49.5,-.28,0.)),m)
    blue=ir.mat("DT_T_busBlue","#458dc0",kind="paint",rough=.28,metal=.13)
    traffic.bus(root.child((62.31,-7.43,0.),east),m,blue,m["bone"],m["pearl"])
    for i,tone in enumerate(("slate","red","pearl","maroon","charcoal_car")):
        traffic.car(root.child((128.5+3.*i,17.74,0.),-pi*.5),m,m[tone],tall=i==3)
    for i,(x,y,yaw,z) in enumerate((
        (.45,16.49,west,0.),(41.06,9.8,.34,0.),(42.71,11.32,.23,0.),
        (54.27,-13.62,east,0.),(37.52,17.25,west,0.),(62.08,-13.93,east,0.),
        (34.55,21.95,1.47,.15),(35.3,21.89,1.52,.15),(36.17,21.94,1.64,.15),
        (38.2,21.9,1.33,.15),(39.05,21.94,1.41,.15),(39.98,21.75,1.72,.15))):
        traffic.cycle(root.child((x,y,z),yaw),m,m[("blue","slate","bone","honey")[i%4]],
                      electric=i in (0,1,2,4,7,8),rider=m["clay" if i==2 else "ink"] if z==0. else None)
    for i,(x,y,yaw) in enumerate((
        (9.51,22.68,1.32),(11.2,22.16,-1.06),(13.1,21.82,-.21),(17.19,22.74,.65),
        (33.96,21.37,-1.51),(35.29,23.52,-.43),(36.45,24.96,2.74),(37.41,25.35,2.91),
        (40.82,21.46,1.48),(43.12,22.64,.35),(55.93,-15.87,1.45),
        (64.32,-16.1,.31),(64.18,-16.95,.64),(48.23,-17.11,.57),(33.,-17.51,2.72))):
        traffic.pedestrian(root.child((x,y,.15),yaw),m,
                           m[("clay","ink","cotton","denim","sky_shirt")[i%5]],
                           m["ink" if i%3 else "denim"],index=i)
