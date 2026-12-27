"""Estimated local-review surroundings. +Y follows the rotated street frame.

The package owns the station, the tracks, the cable mast, and the first 252
metres of asphalt. The street continuation is visual context only.
"""
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from blocks import _apartment_or_office_slab, _palette


def _centre(y):
    return -max(0., y-252.)**2*.00072


def _road(root, p):
    # Continue both sides of the existing 14.60 m carriageway through the
    # shallow turn, with a cross street at the far end.
    def strip(y0,y1,left,right,z,mat):
        a,b = _centre(y0),_centre(y1)
        root.quad((a+left,y0,z),(a+right,y0,z),(b+right,y1,z),(b+left,y1,z),mat)

    for y in range(252,432,9):
        strip(y,y+9,-7.3,7.3,0.,p["asphalt"])
        strip(y,y+9,-.061,.061,.004,p["gold"])
        for s in (-1,1):
            strip(y,y+9,s*4-.06,s*4+.06,.004,p["line"])
            strip(y,y+9,s*9.3-2,s*9.3+2,.146,p["granite_pad"])
            a,b = _centre(y)+s*7.3,_centre(y+9)+s*7.3
            root.beam((a,y,.067),(b,y+9,.067),.19,.158,p["jiayuan_grey"])
        if y%27==9 and y>252:
            x = _centre(y)+8.32
            root.cylinder((x,y,.146),(x,y,8.42),.095,p["alloy"],8,r2=.055)
            root.beam((x,y,8.36),(x-2.13,y,9.13),.09,.10,p["alloy"])
            root.box((x-2.35,y,9.11),(.66,.27,.16),p["rail_steel"])
    root.box((-21.,439.,-.025),(132.,14.,.05),p["asphalt"])
    root.box((-21.,448.,.048),(132.,4.,.196),p["granite_pad"])


def _backdrop(root,p):
    # Retain daylight around the two tall existing masts. Window returns use
    # the same geometry and facade palette as the west street frontage.
    settings = (
        (-38,291,31,44,7,"it_beige"),(-54,354,43,28,9,"it_silver"),
        (-61,406,43,34,7,"jiayuan_grey"),(34,293,32,39,4,"it_beige"),
        (26,351,34,32,7,"it_silver"),(11,401,29,35,6,"horizon_cream"),
        (-54,468,49,21,6,"jiayuan_white"),(-3,476,38,26,8,"it_beige"),
        (-27,511,39,27,10,"it_silver"),(42,465,33,24,7,"it_silver"),
        (73,330,41,28,8,"it_beige"),(78,246,52,25,5,"it_beige"),
        (89,192,31,38,4,"it_silver"),(79,112,33,34,5,"it_beige"),
        (91,44,29,49,4,"it_silver"),(-94,154,45,30,9,"jiayuan_grey"),
    )
    for i,(x,y,w,d,levels,skin) in enumerate(settings):
        base = -.05
        if 70<x<90 and y<260:
            base = .15
            root.box((x,y,.05),(w+.4,d+.4,.20),p["granite_pad"])
        _apartment_or_office_slab(root,p,x,y,w,d,levels,skin,
                                  "it_blue" if skin=="it_silver" else "res_win",
                                  base=base,step=3.17,curtain_wall=skin=="it_silver",
                                  seed=1506+i)
        root.box((x+2.,y,base+levels*3.17+1.05),(w*.33,d*.38,2.10),p["acoustic_grey"])


def build_context(ir,root):
    p = _palette(ir)
    p["asphalt"] = ir.mat("SD_Far_Street","#43474a",kind="asphalt",rough=.82)
    p["gold"] = ir.mat("SD_Far_Gold","#cb9f55",rough=.72)
    p["line"] = ir.mat("SD_Far_Line","#cccac4",rough=.6)
    bark = ir.mat("SD_Far_Bark","#52483e",rough=.85)
    twig = ir.mat("SD_Far_Twig","#695849",rough=.90)
    leaves = [ir.mat(f"SD_Far_Pine_{i}",color,kind="leaf",rough=.78)
              for i,color in enumerate(("#22392c","#2c4030","#394f30"))]
    # Meet the core pad edge at Y=275 only. The parent TransformScope
    # applies the 16.42 degree rotation and the global origin exactly once.
    root.box((-22.5,430,-.21),(275.,310.,.32),p["ballast_stone"])
    _road(root,p)
    _backdrop(root,p)
    rng = Random(1013)
    for side in (-1,1):
        for y in range(265,424,16):
            yy = y+rng.uniform(-3.2,3.2)
            x = _centre(yy)+side*10.23
            winter_street_tree(root.child((x,yy,.146)),rng,bark,twig,rng.uniform(.83,1.18))
    # Behind the railway wall and beside the abutment. Keep the overhead
    # wiring at x<=35 and the traffic side at x<=10.2 entirely clear.
    for i in range(19):
        y = 61.+9.42*i+rng.uniform(-1.8,1.8)
        x = rng.uniform(43.9,49.7)
        tree = root.child((x,y,.14))
        if i%4==1:
            evergreen_cypress(tree,rng,bark,leaves,rng.uniform(5.8,8.4),2.1)
        else:
            winter_street_tree(tree,rng,bark,twig,rng.uniform(.96,1.41))
    for i in range(10):
        y = 162.+9.78*i+rng.uniform(-1.8,1.8)
        winter_street_tree(root.child((12.9,y,.14)),rng,bark,twig,rng.uniform(.79,1.06))
    for i in range(12):
        y = 92.+12.4*i+rng.uniform(-1.95,1.95)
        winter_street_tree(root.child((-14.52,y,.15)),rng,bark,twig,rng.uniform(.76,.98))
