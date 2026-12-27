"""BJ05 cross-cell field trial. Assemble only the northern addition; load the frozen southern core separately."""
from math import pi
from pathlib import Path
import json
import random
import sqlite3
import sys
import shapely

import beijing_pack
import beijing_queue as q
from beijing_assets import foliage,traffic
from ir_model import DistrictIR

ROOT=Path(__file__).resolve().parents[1]
SOUTH=ROOT/"outputs/beijing_local/versions/bj04-c-final/wj-huacai"
DEST=ROOT/"outputs/beijing_city/huacai"
DRIVE_X=408.55


def landscape(ir,b):
    def rect(x1,x2,y1,y2,z,mat):
        b.quad((x1,y1,z),(x2,y1,z),(x2,y2,z),(x1,y2,z),mat)
    plaza=ir.mat("HC05_Pavement","#888680",rough=.84)
    bark=ir.mat("HC05_Elm","#54433b",rough=.9)
    twig=ir.mat("HC05_ElmTwigs","#493c32",rough=.96)
    white=ir.mat("HC05_Lime","#c1bfb0")
    treepit=ir.mat("HC05_Pit","#4b4236",rough=.96)
    steel=ir.mat("HC05_LampPole","#989898",metal=.38)
    grey=ir.mat("HC05_LampShoe","#595c5f",metal=.27)
    evergreen=[ir.mat("HC05_Conifer"+str(i),s) for i,s in enumerate(("#3b4f38","#293f35","#496146"))]
    for lo,hi in ((243.,379.2),(434.8,610.)):
        for a,c in ((10997.9,11054.4),(11097.6,11370.)):
            rect(lo,hi,a,c,.12,plaza)
    rng=random.Random(15890)
    for x,ys in [(384.9,[11010,11022,11034,11046,*range(11105,11284,11)]),
                  (421.6,[11004,11016,11030,11041,*range(11108,11288,12)]),
                  (432.5,[11008,11021,11037,*range(11116,11252,14)])]:
        for i,y in enumerate(ys):
            y+=rng.uniform(-1.25,1.25)
            rect(x-.63,x+.63,y-.67,y+.67,.154,treepit)
            foliage.winter_street_tree(b.child((x,y,.154),rng.random()*pi*2),rng,bark,twig,
                         rng.uniform(.84,1.31),fine_branches=i%3==0,trunk_sides=8,lime=white)
    for x in (381.,433.3):
        for y in (11029.,11166.,11181.,11203.,11230.,11269.):
            foliage.evergreen_cypress(b.child((x,y,.15)),rng,bark,evergreen,height=rng.uniform(4.,7.),radius=1.15)
    for y in range(11112,11293,14):
        foliage.winter_street_tree(b.child((405.36,y,.2)),rng,bark,twig,rng.uniform(.65,.99),lime=white)
    for i,(x,y) in enumerate([(383.,11050.),(431.,11103.),(431.,11107.),(439.,11098.),(437.,11101.)]):
        foliage.evergreen_cypress(b.child((x,y,.15)),rng,bark,evergreen,height=3.9+.47*i,radius=1.24)
    for x in (293.,307.,318.,333.,347.,362.,371.,443.,454.,468.,481.,493.,511.,527.):
        for y in (11056.4,11095.5):
            foliage.winter_street_tree(b.child((x,y,.15)),rng,bark,twig,rng.uniform(.88,1.20),lime=white)
    for x,sign in ((386.1,1),(420.95,-1)):
        for y in (11003,11040,11113,11151,11189,11227,11265,11303):
            b.cylinder((x,y,.15),(x,y,.65),.18,grey,10)
            b.cylinder((x,y,.64),(x,y,10.1),.115,steel,10,r2=.068)
            b.cylinder((x,y,9.9),(x+sign*1.16,y,10.68),.066,steel,8)
            b.cylinder((x+sign*1.16,y,10.68),(x+sign*2.92,y,10.82),.057,steel,8)
            b.box((x+sign*3.,y,10.82),(.99,.39,.15),grey)
            b.box((x+sign*3.,y,10.74),(.87,.32,.04),white)


def life(ir,b):
    m=traffic.palette(ir,"HC05T_")
    rng=random.Random(491)
    paints=("slate","charcoal_car","pearl","bone","silver_warm","blue","champagne","maroon")
    # Keep the westernmost northbound lane clear. These subjects are static.
    for x,ys,sign in ((389.3,[11028,11119,11137,11155,11260],-1),
            (393.,[11006,11038,11109,11123,11130,11158,11184],-1),
            (396.7,[11029,11113,11121,11203,11214],-1),(400.4,[11009,11119,11152],-1),
            (412.,[11022,11137,11186,11220],1),(415.4,[11039,11161,11183,11209],1),
            (418.7,[11012,11114,11157,11164,11180],1),(426.6,[11018,11029,11115,11123,11131,11142,11168],1)):
        for i,y in enumerate(ys):
            paint="pearl" if x>417. and i%2==0 else rng.choice(paints)
            traffic.car(b.child((x+rng.uniform(-.14,.14),y,0),sign*pi/2),m,m[paint],tall=i%3==1)
    for x,y,ang in [(365.,11070.,0),(358.,11070.,0),(369.,11064.,0),(452.,11087.,pi),(463.,11086.,pi)]:
        traffic.car(b.child((x,y,0),ang),m,m[rng.choice(paints)])
    traffic.bus(b.child((361.,11082.,0),pi),m,m["navy_bus"],m["bone"],m["blue"])
    for i,(x,y) in enumerate(((419.1,11104),(415.4,11122),(412.,11114),(425.,11110),(424.9,11024),(426.,11159))):
        traffic.cycle(b.child((x,y,0),pi/2),m,m[rng.choice(paints)],electric=i%3!=1,rider=m["ink"])
    for i in range(48):
        x=rng.choice([381.6,383.05,430.,431.1])+rng.uniform(-.25,.25)
        y=rng.choice([11011.,11039.,11108.,11123.,11138.,11150.,11168.,11185.])+rng.uniform(-5,5)
        traffic.pedestrian(b.child((x,y,.154),rng.choice([1.45,-1.49])),m,
            m[rng.choice(("ink","sage","clay","denim","sand"))],m["ink"],i,stride=rng.uniform(.04,.19),winter=True)


def distance_study():
    """Separate horizon only. A gap in the footprint inventory is never a road connection."""
    ir=DistrictIR("BJ05_Background")
    ir.stats.update(preview_only=True,source="© OpenStreetMap contributors · ODbL")
    b=ir.batch("HC05_Background")
    color=[ir.mat("Horizon"+str(i),col) for i,col in enumerate(
        ("#a69c90","#8f969a","#b09f90","#a29e95","#b8afa1"))]
    window=ir.mat("HorizonGlass","#65757d",kind="facade_glass")
    rng=random.Random(7430)
    db=sqlite3.connect((DEST.parent/"source.sqlite").as_uri()+"?mode=ro",uri=True)
    rows=db.execute("""SELECT osm,geom,tags FROM spatial JOIN features USING(id)
        WHERE kind='building' AND x0>80 AND x1<740 AND y0>11370 AND y1<12350 ORDER BY id""")
    for ident,raw,tags in rows:
        g=shapely.from_wkb(raw)
        x0,y0,x1,y1=g.bounds
        if g.area<140:
            continue
        h=rng.choice([6,9,12,14,16,18])*3.1
        wall=rng.choice(color)
        b.extrude_shapely(g,0,h,wall,top_mat=wall)
        if g.area>.7*(x1-x0)*(y1-y0):
            for i in range(1,int(h/3.1)):
                b.box(((x0+x1)/2,y0,i*3.1),(.92*(x1-x0),.12,1.43),window)
    db.close()
    grey=ir.mat("FarField","#666b65")
    green=ir.mat("FarTree","#45584a")
    b.box((401.,11870.,-.27),(750.,1000.,.46),grey)
    for sign in (-1,1):
        for y in range(11372,11854,9):
            x=404.-.035*(y-11370)+sign*rng.uniform(17,25)
            b.cylinder((x,y,0),(x,y,7.4),.22,grey,6)
            b.cylinder((x,y,3.5),(x,y,rng.uniform(7.9,11.)),rng.uniform(2.8,4.),green,7,r2=.9)
    ir.write_section(DEST/"horizon")


def build():
    import beijing_huacai_frontage
    import beijing_huacai_road
    if q.digest(SOUTH,q.files(SOUTH))!=q.read(SOUTH/"receipt.json")["release"]:
        raise ValueError("Frozen source changed")
    ir=DistrictIR("BJ05_Huacai_North")
    for name,fn in [("Road",beijing_huacai_road.build),("Frontage",beijing_huacai_frontage.build),
                    ("Landscape",landscape),("Traffic",life)]:
        scope=ir.batch("HC05_"+name)
        fn(ir,scope)
        print(name,scope.buf.num_faces)
    ir.stats.update(source="© OpenStreetMap contributors · ODbL", trial=True,
                    survey=False, north_extension_y=[10997.9,11370])
    print(ir.write_section(DEST/"north"))
    distance_study()
    ref=next(r.copy() for r in q.read(ROOT/"refs/BJ/baidu_streetview/manifest.json")["images"] if r["id"]=="WJ_03_axis")
    ref["file"]="refs/BJ/baidu_streetview/"+ref["file"]
    views=list(beijing_pack.reference_cameras({"reference_views":[ref]},ref["streetview_cam_height_m"],match_frame=True))
    for name,y in (("Approach",10962.),("Seam",10994.),("ApproachSignal",11036.),("Exit",11101.)):
        views.append(dict(id=name,eye=[DRIVE_X,y,1.65],target=[DRIVE_X,y+55,3.45],hfov=84))
    views.append(dict(id="Return",eye=[400.5,11022.,1.72],target=[427.,10950.,7.6],hfov=85))
    q.save(DEST/"views.json",views)
    q.save(DEST/"trial.json",dict(source=q.read(SOUTH/"receipt.json")["release"],load_south_context=False,
        registered=ref["file"],credit="© OpenStreetMap contributors · ODbL",drive_x=DRIVE_X,
        route_y=[10962.,11110.],static_traffic=True,ue_verified=False))


if __name__=="__main__":
    build()
