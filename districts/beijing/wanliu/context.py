"""Estimated, preview-only surroundings for two separate Wanliu views.

The core stops at u=155 on Bagou and y=152 on Wanliu Middle Road. The
continuations here are for depth cues only, never for road stitching.
"""
from math import pi, radians
from random import Random

from beijing_assets.foliage import summer_sophora, winter_street_tree


def _palette(ir):
    def mat(name, color, kind="plain", rough=.78):
        return ir.mat("WL_Far_"+name,color,kind=kind,rough=rough)
    return dict(
        walls=[mat(f"wall{i}",rgb) for i,rgb in enumerate(
            ("#b7b5a7","#b6a39b","#c7bfae","#a6b0b6","#9aabb3"))],
        windows=[mat(f"pane{i}",rgb,"facade_glass",.19) for i,rgb in enumerate(
            ("#647888","#495c6a","#79919f","#54616b","#6f777a"))],
        crown=[mat(f"leaf{i}",rgb,"leaf") for i,rgb in enumerate(
            ("#294023","#3e5b2c","#527339","#648341"))],
        paving=mat("pavers","#97968b"), soil=mat("earth","#6c7054"),
        road=mat("asphalt","#51555a","asphalt"), steel=mat("metal","#737676","metal",.44),
        line=mat("line","#cdcac1","paint"), amber=mat("amber","#c7a25c","paint"),
        trim=mat("rail","#c4bfad"), roof=mat("coping","#535960"),
        bark=mat("bark","#534c40"), twig=mat("wood","#514839"),
        blue=mat("blue","#37718a","paint",.42))


def _slab(scope, p, rng, width, depth, floors, finish):
    """Distant apartment slab with parapet, service head and recessed window rhythm."""
    h = floors*3.13
    facade = p["walls"][finish]
    scope.box((0,0,(h-.04)/2),(width,depth,h+.04),facade)
    scope.box((0,0,h+.23),(width+.25,depth+.24,.46),p["trim"])
    scope.box((width*.18,0,h+1.27),(width*.26,depth*.52,2.21),p["walls"][3])
    scope.box((width*.18,0,h+2.43),(width*.28,depth*.54,.16),p["roof"])
    # Front faces the camera. Both returns remain visible at the oblique views.
    for angle, length, half in ((0,width,depth*.5),(-pi/2,depth,width*.5),(pi/2,depth,width*.5)):
        side = scope.child((0,0,0),angle)
        count = max(3, round(length/3.75))
        pitch = length/count
        for j in range(count):
            x = (j+.5)*pitch-length/2
            bay = angle == 0 and j%4 in (0,1) and finish != 4
            relief = .56 if bay else .08
            if bay:
                side.box((x,-half-.23,h*.48),(pitch*.95,.55,h*.96),p["trim"])
            for level in range(floors):
                z = level*3.13+.81
                s = pitch*(.433 if bay or finish == 4 else .277)
                y = -half-relief
                side.quad((x-s,y,z),(x+s,y,z),(x+s,y,z+1.83),(x-s,y,z+1.83),
                          rng.choice(p["windows"]))
                if bay and level%2 == 0:
                    side.box((x,y-.023,z-.135),(pitch*.98,.29,.20),facade)
            if bay:
                side.box((x,-half-.60,h*.48),(.11,.11,h*.96),p["trim"])
        if finish == 4:
            for floor in range(1,floors):
                side.box((0,-half-.01,floor*3.13),(length,.21,.45),p["roof"])


def _continue(road,p,start,end,left,right,divider):
    """Local +Y points forward. Only new verge and centreline beyond the core."""
    length, mid = end-start,(end+start)*.5
    road.box(((right+left)*.5,mid,-.02),(right-left,length,.04),p["road"])
    for sign,edge in ((-1,left),(1,right)):
        road.box((edge+sign*2,mid,.055),(4,length,.19),p["paving"])
        road.box((edge-sign*.28,mid,.002),(.13,length,.004),p["line"])
        for y in range(start+9,end-5,31):
            x = edge+sign*.77
            road.cylinder((x,y,.15),(x,y,8.8),.095,p["steel"],7,r2=.056)
            road.beam((x,y,8.68),(x-2.25*sign,y,9.2),.089,.11,p["steel"])
            road.box((x-2.43*sign,y,9.2),(.73,.29,.14),p["roof"])
    for y in range(start+3,end-4,9):
        road.box((divider,y,.002),(.13,4.2,.004),p["amber"])
    # A cross street and low fence separate the apparent end from the next block.
    road.box((0,end+6.0,-.02),(74,12,.04),p["road"])
    road.box((0,end+14,.055),(70,4,.19),p["paving"])
    for y in (end+1.4,end+10.6):
        road.box((0,y,.002),(72,.16,.004),p["line"])
    for x in range(-30,31,4):
        road.box((x,end+12.7,.66),(.085,.10,1.03),p["steel"])
    road.box((0,end+12.7,1.14),(60,.11,.09),p["trim"])


def _bagou(root,p):
    rng = Random(16037)
    axis = root.child((0,0,0),radians(-2.43))
    _continue(axis.child((0,0,0),-pi/2),p,155,318,-7,7,0)
    for u,v,w,d,n,finish in (
        (173,92,34,25,9,4), (218,111,39,24,11,1), (238,69,28,19,7,2),
        (183,35,26,17,4,0), (212,29,21,18,3,2), (270,38,38,19,6,3),
        (164,-48,42,17,5,0), (221,-56,51,19,7,2), (273,-33,27,21,6,1),
        (312,-60,39,22,8,3), (350,-19,46,18,6,2), (358,23,32,16,9,0),
        (371,6,30,6,4,1)):
        _slab(axis.child((u,v,0),-pi/2),p,rng,w,d,n,finish)

    # Set the small kiosk off the pavement. Keep the line to the existing
    # square stone pavilion clear from the two approach cameras.
    kiosk = axis.child((73,-17.95,-.04),-.27)
    kiosk.box((0,0,1.59),(5.6,3.46,3.18),p["walls"][2])
    kiosk.box((0,0,3.38),(6.13,3.92,.42),p["blue"])
    for x in (-1.6,0.,1.6):
        kiosk.box((x,1.75,1.84),(1.42,.08,1.47),p["windows"][1])
    kiosk.box((-2.82,0,1.84),(.08,2.86,1.47),p["windows"][2])
    kiosk.box((0,1.92,1.08),(5.77,.57,.09),p["trim"])
    # Layered deciduous belt beyond the open mall forecourt. No trees in
    # the traffic lanes or the white-fenced parking strip.
    groups = ((-43,74,145,10),(-28,83,155,9),(-17,92,146,12),
              (-14,161,307,13),(14,162,309,12),(20,53,144,10),(-53,62,129,9))
    for v,start,end,step in groups:
        for u in range(start,end,step):
            x,y = u+rng.uniform(-2.6,2.6),v+rng.uniform(-1.7,1.7)
            tree = axis.child((x,y,-.04))
            summer_sophora(tree,rng,p["bark"],p["twig"],p["crown"],
                           scale=rng.uniform(1.04,1.41),distant=True)
    for v in range(-25,28,9):
        summer_sophora(axis.child((331.,v,.15)),rng,p["bark"],p["twig"],p["crown"],
                       scale=rng.uniform(.96,1.21),distant=True)


def _middle_road(root,p):
    rng = Random(40592)
    road = root.child((111.7,-358.5,0), radians(-7.43))
    _continue(road,p,152,229,-10.5,11.5,1.35)
    for x,y,w,d,n,k in ((-41,169,38,16,6,1),(46,170,50,16,7,1),
                        (-34,213,32,17,4,0),(39,206,36,16,5,2),
                        (-26,260,38,19,7,3),(18,253,34,14,4,2),(-7,279,21,9,4,0)):
        _slab(road.child((x,y,0)),p,rng,w,d,n,k)
    # The oblique facade view sees through the entrance court. Keep these
    # estimated residential wings behind the core apron, which ends at x=83.
    for x,y,w,d,n in ((96.,12.,43.,15.,6),(91.,62.,41.,14.,7)):
        _slab(road.child((x,y,0),-pi/2),p,rng,w,d,n,1)
    for x,y in ((72.,1.),(77.,9.),(73.,14.5),(75.,28.),(72.,42.)):
        winter_street_tree(road.child((x,y,.15)),rng,p["bark"],p["twig"],scale=1.11)
    for x in (-12.6,13.5):
        for y in (159,176,192,207,222):
            winter_street_tree(road.child((x,y,.15)),rng,p["bark"],p["twig"],
                               scale=rng.uniform(.87,1.01))
    for x in (-20.,-9.,4.,18.):
        winter_street_tree(road.child((x,243,.15)),rng,p["bark"],p["twig"],scale=.91)


def build_context(ir, root):
    """Add only the two street continuations and surrounding low-detail blocks."""
    p = _palette(ir)
    # Existing unrotated core apron ends at X=233.5, Y=57.5. Adjacent
    # collars meet only at the edge, with the same top at Z=-.04.
    root.box((305.25,-60.25,-.12),(143.5,235.5,.16),p["soil"])
    root.box((214.,101.75,-.12),(326.,88.5,.16),p["soil"])
    _bagou(root,p)
    _middle_road(root,p)
