"""Han's Plaza upper floors. One physical grid per elevation, in local metres.

The front is stepped beneath the original LED screen. The station return has
two ribbon windows below a pale, opaque storey. Interior detail is scenic.
"""
from .a1_r09_storefront import _Face, SILVER, STEEL, DARK, SLATE, PALE, WOOD


BACK = "r09_mall_liner"
COOL = "r09_mall_opal"
BLIND = "r09_mall_shade"
SILL = "r09_mall_spandrel"
LAMP = "r09_mall_line"
ALLOY = "r09_mall_mullion"
LEVELS = (5.07, 10.25, 15.43, 20.60)


def finish_upper(scene, folder):
    """Register opaque finishes before the Nanite pass. No extra textures."""
    mats = scene["materials"]
    for key,rgb,rough,metal,light in (
        (BACK, [.26,.34,.40], .73, .01, .135),
        (COOL, [.48,.57,.61], .49, .12, .175),
        (BLIND,[.53,.58,.59], .87, .02, .086),
        (SILL, [.24,.34,.42], .12, .44, .0),
        (LAMP, [.98,.89,.74], .29, .06, 1.18),
        (ALLOY,[.47,.54,.59], .26, .63, .0),
    ):
        mats[key] = dict(mats[STEEL], base_color=rgb, roughness=rough, metallic=metal,
                         emissive_color=rgb, emissive_strength=light)


def _edges(first,*runs):
    """Re-divide each architectural span so both entrance jambs land on mullions."""
    grid = [first]
    for end, count in runs:
        a = grid[-1]
        grid.extend(a+(end-a)*(i+1)/count for i in range(count))
    return grid


def _curtain(face, grid, variant, *, omit_first=False, omit_last=False):
    box = face.box
    a,b = grid[0],grid[-1]
    width = b-a
    c = (a+b)*.5
    # A narrow anodised cover sits proud of the recessed glazing gaskets.
    for j,t in enumerate(grid):
        if (omit_first and j==0) or (omit_last and j==len(grid)-1):
            continue
        box(t,.038,5.07,.056,.129,15.53,DARK)
        box(t,-.033,5.07,.039,.038,15.53,ALLOY)
    for floor,(lo,hi) in enumerate(zip(LEVELS,LEVELS[1:])):
        # Each 5.18 m level has a single continuous backed spandrel and
        # three rows of clear panes sharing the exact same vertical grid.
        lines = (lo+.774, lo+2.205, lo+3.659, hi-.041)
        box(c,.055,lo,width,.074,.784,SILL)
        box(c,-.014,lo+.026,width,.056,.061,ALLOY)
        for z in lines:
            box(c,.047,z-.025,width,.123,.05,DARK)
            box(c,-.023,z-.014,width,.031,.028,STEEL)
        for j,(left,right) in enumerate(zip(grid,grid[1:])):
            for low,high in zip(lines,lines[1:]):
                face.pane(left+.026,right-.026,low+.023,high-.023)
            # Shades fall in pairs or triples and stop short of the sill.
            # This is behind the glazing, so oblique views reveal each return.
            k = (j//3*7+variant*3+floor*4)%11
            if k not in (0,2,5,8) or (variant==0 and 39<right<=53):
                continue
            drop = (1.03,2.01,2.76,3.41)[(k+floor+variant)%4]
            t,w = (left+right)*.5,right-left-.105
            box(t,.492,hi-drop-.19,w,.028,drop,BLIND)
            box(t,.47,hi-drop-.215,w,.069,.045,ALLOY)
            if k==5:
                for i in range(1,int(drop/.135)):
                    box(t,.45,hi-.19-i*.135,w,.059,.021,STEEL,True)


def _gallery(face, groups, depth, *, side=False):
    """Long interior sight lines between piers, with local partitions and rails."""
    box = face.box
    for t in groups:
        face.drum(t,1.63,5.07,.267,.267,15.53,PALE,16)
    for floor,(lo,hi) in enumerate(zip(LEVELS,LEVELS[1:])):
        for index,(a,b) in enumerate(zip(groups,groups[1:])):
            c,w = (a+b)*.5,b-a
            accent = ((index*7+floor*3+int(side))%5)
            # Storefront opening in the inner gallery wall, set well back
            # from the glazing. Shallow reveals break up the long core.
            box(c,depth-.23,lo+.12,w-.055,.37,4.668,BACK)
            box(c,depth-.46,lo+.67,w*.71,.127,2.98,COOL if accent in (0,2) else SLATE)
            for d in (-1,1):
                box(c+d*w*.358,depth-.6,lo+.67,.098,.416,3.06,ALLOY)
            box(c,depth-.55,lo+3.70,w*.761,.52,.145,STEEL,True)
            if accent==3:
                for k in range(9):
                    box(c+(k-4)*w*.07,depth-.61,lo+.73,.061,.176,2.875,WOOD)
            if accent==1:
                box(c-.19*w,depth-.95,lo+.12,.13,1.76,4.63,PALE)
            # Actual ceiling blades and fixtures rather than a light texture.
            box(c,1.64,hi-.46,w-.027,.627,.223,SLATE,True)
            if accent!=4:
                for n in (-1,1):
                    box(c+n*.217*w,1.474,hi-.492,w*.249,.128,.039,LAMP,True)
            if not side:
                box(c,2.15,lo+1.256,w-.028,.071,.068,SILVER)
                for j in range(5):
                    box(a+(j+.5)*w/5,2.15,lo+.055,.047,.063,1.205,ALLOY)


def _return(side):
    """Recessed ribbons in a folded, panelised, station-facing rainscreen."""
    box = side.box
    filled = (4,5,9,10)
    for i in range(12):
        a = 47+i*2.5
        c = a+1.25
        solid = i in filled
        # Fine joints are backed. The dark gaps should never reveal the sky.
        for row in range(12):
            z = LEVELS[0]+row*(15.53/12)
            if not solid and row in (1,2,3,5,6,7):
                continue
            box(c,.151,z,2.50,.11,15.53/12,BACK)
            box(c,-.018,z+.009,2.478,.229,15.53/12-.018,PALE)
        if solid:
            continue
        for floor,(lo,hi) in enumerate(zip(LEVELS[:2],LEVELS[1:3])):
            sill = lo+1.295
            box(c,.024,sill,2.5,.142,.104,ALLOY)
            box(c,.036,hi-.105,2.5,.157,.105,ALLOY)
            # The previous ribbon already supplied the common jamb.
            for j in range(0 if i==0 or i-1 in filled else 1,3):
                box(a+j*1.25,.069,sill,.059,.136,hi-sill,DARK)
            for j in range(2):
                t = a+j*1.25
                side.pane(t+.028,t+1.222,sill+.095,hi-.097,.039)
            for z in (sill+1.258,sill+2.562):
                box(c,-.006,z,2.501,.129,.041,ALLOY)
            if (i+floor)%3==1:
                for k in range(13):
                    box(c,.413,hi-.246-.141*k,2.38,.142,.061,BLIND,True)
    for i in range(1,12):
        box(62.,-.158,5.07+15.53*i/12,30.,.101,.04,SILVER)


def add_upper(mb,xy,bearing):
    """Replace just the upper R07 podium. The original plinth ends at z=5.07."""
    f = _Face(mb,xy,bearing,39.70)
    g = _Face(mb,xy,bearing,41.19)
    side = _Face(mb,xy,bearing,93.,True)
    step = _Face(mb,xy,bearing,59.80,True)
    # Opaque core starts 6.31 m behind the red entrance wing. A single
    # west wall and rear return close the gallery without closing its front.
    box = g.box
    box(58.29,21.06,5.07,58.32,29.50,15.53,BACK)
    box(29.055,17.15,5.07,.11,37.30,15.53,"station_body_grey")
    box(90.20,35.74,5.07,5.60,.14,15.53,BACK)
    f.box(44.4,.383,4.92,30.8,.834,.15,ALLOY,True)
    for z in LEVELS[1:]:
        box(61.,17.953,z-.234,63.81,35.716,.234,PALE,True)
        f.box(44.4,.815,z-.234,30.61,1.54,.234,PALE,True)
    box(61.,17.905,20.60,64.135,35.946,.148,STEEL)
    f.box(44.4,.733,20.60,30.924,1.585,.212,SILVER,True)
    # Both entrance offsets and widths match add_storefront precisely.
    _curtain(f,_edges(29.,(39.,7),(53.,10),(59.8,5)),0)
    _curtain(g,_edges(59.8,(62.2,2),(79.8,12),(93.,9)),1)
    _curtain(step,[39.70,41.19],2,omit_first=True,omit_last=True)
    _curtain(side,_edges(41.19,(47.,4)),3,omit_first=True)
    _return(side)
    _gallery(f,(30.5,39.,46.,53.,59.39),7.8)
    _gallery(g,(62.2,71.,79.8,87.42),6.31)
    _gallery(side,(47.74,55.8,65.7,74.92),5.55,side=True)
    # The glazed corner stays open between the front and the return.
    side.drum(43.06,1.62,5.07,.315,.315,15.53,PALE,16)
    for z in LEVELS[1:]:
        box(89.43,3.39,z-.445,6.44,.62,.214,STEEL,True)
        box(89.43,3.28,z-.475,3.81,.113,.041,LAMP,True)
    # Mounting shoes sit in the gap behind the original screen and sign.
    for t in (32.,38.,44.4,50.8,56.8):
        f.box(t,-.069,15.,.102,.132,4.42,SLATE)
    for z in (17.31,18.10):
        box(83.3,-.371,z,8.53,.038,.049,ALLOY)
        for t in (79.72,83.3,86.88):
            box(t,-.181,z,.076,.36,.052,SLATE)
    for z in (17.1,18.3):
        box(90.1,-.084,z,1.56,.167,.117,SLATE)
