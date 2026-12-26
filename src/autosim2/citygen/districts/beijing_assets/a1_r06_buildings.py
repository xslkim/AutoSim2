"""Street-facing shop windows and low-rise context in Rongjing-local metres.

The distant parcels are scenic infill, not surveyed footprints. Keep an open
street corridor along r=0 and across the two junctions at s=-128 and s=169.
"""
from __future__ import annotations
from collections.abc import Callable

from autosim2.citygen.mesh_builder import MeshBuilder, Vec2


def add_a1_r06_buildings(mb: MeshBuilder, xy: Callable[[float, float], Vec2],
                         bearing: float, r09=False, r11=False) -> None:
    dark = "portal_metal_dark"
    silver = "igu_spacer_silver"
    cool = "bj_office_window_glass"
    light = "foyer_ceiling_warm"
    warm = "wing_room_kiosk_ochre"
    stone = "white_plaster_aged"

    def box(s, r, z, l, w, h, mat, underside=False, uv=3.6):
        mb.add_box(*xy(s, r), z, l, w, h, mat, bearing_deg=bearing,
                   bottom=underside, uv_scale_m=uv)

    def storefront(front, a, b, idx, entry=False):
        # Positive depth faces the pedestrian. The recessed rear of the
        # display case meets the opaque mall core at s=91.10 or r=42.90.
        def pos(t, d):
            return (91.10+d, t) if front else (t, 42.90-d)

        def part(t, d, z, length, depth, height, mat, underside=False):
            l, w = (depth, length) if front else (length, depth)
            box(*pos(t,d),z,l,w,height,mat,underside)

        span = b-a
        c = .5*(a+b)
        div = 4 if entry else 3
        face = 1.06 if entry else 1.47
        part(c,.80,-.05,span,1.63,.22,"curb_granite")
        part(c,.81,4.04,span,1.64,.61,"foyer_gunmetal_dark",True)
        part(c,.98,3.94,span-.08,1.26,.10,"warm_wood",True)
        part(c,1.30,3.91,span-.20,.07,.035,light,True)
        for t in (a+.065,b-.065):
            part(t,.76,.17,.13,1.53,3.85,"office_facade_warm")
        if entry:
            # Two inset entrance leaves, perimeter kick plates, door pulls,
            # central overlight, and a suspended illuminated canopy.
            part(c,1.77,3.66,span+.67,2.1,.215,"metal_silver_clad",True)
            part(c,2.61,3.62,span+.46,.06,.05,light,True)
            part(c,face,2.84,span,.14,.115,aluminium)
            for side in (-1,1):
                part(c+side*.16,face+.091,.91,.043,.047,1.02,silver)
                for z in (1.,1.83):
                    part(c+side*.16,face+.045,z,.043,.10,.04,silver)
        else:
            # Real shelves behind the glass, with a few staggered boxes,
            # oak or ochre wall liners, and short warm ceiling lights.
            rear = ("warm_wood", "foyer_column_beige_shaded", warm, "foyer_booth_burgundy")[idx%4]
            part(c,.125,.17,span-.16,.19,3.77,rear)
            part(c,face,.17,span,.12,.32,aluminium)
            part(c,.84,.49,span*.79,.75,.38,"foyer_plinth_kickplate")
            for j in range(3):
                t = c+(j-1)*span*.225
                h = .37+((idx+3*j)%5)*.176
                part(t,.85,.87,span*.14,.41,h,(stone,warm,"warm_wood")[(j+idx)%3])
                part(t,.77,3.86,span*.15,.22,.085,light,True)
            for t in (a+.28,b-.28):
                part(t,.36,.46,.048,.055,3.12,light)
        # Separate panes and physical mullions prevent an unbroken black
        # strip on the station-side ground floor. Both axes are left-handed.
        for j in range(div+1):
            t = a + j*span/div
            part(t,face,.17,.07,.108,3.80,dark)
            if j:
                v = [(*xy(*pos(x,face)),z) for x,z in (
                    (t-span/div,.18),(t,.18),(t,3.93),(t-span/div,3.93))]
                mb.add_quad(*v,"arch_glass_clear",uvs=((0,0),(1,0),(1,1),(0,1)),flip=True)
        part(c,face,3.13,span,.13,.08,dark)

    aluminium = "metal_silver_clad"
    if not r09:
        for i in range(7):
            storefront(True,43.+4.55*i+.26,43.+4.55*(i+1)-.26,i,entry=i in (1,5))
        # Existing pavilion spans s=65.72..79.32. Stop the shop bays at its
        # returns, avoiding the projecting arch and the two existing pillars.
        for i in range(7):
            a = 30.92 + (60.16/7)*i + .425
            b = a + (60.16/7) - .85
            if a < 79.32 and b > 65.72:
                continue
            storefront(False,a,b,i+2,entry=i==2)
        for x1,x2 in ((29.60,31.345),(64.87,65.75),(79.29,82.94),(90.65,92.48)):
            box((x1+x2)*.5,42.20,.01,x2-x1,1.5,4.61,"bj_podium_terracotta_brown")
        for y1,y2 in ((42.95,43.27),(74.56,76.41)):
            box(91.81,(y1+y2)*.5,.01,1.46,y2-y1,4.60,"station_body_grey")

    def campus(s,r,l,w,floors,kind):
        # Small industrial campuses with continuous ribbon windows, concrete
        # sill courses and recessed, unbranded entrance pavilions.
        tint = (stone,"office_facade_light","office_facade_warm")[kind%3]
        z = 4.5
        box(s,r,-.06,l+3,w+3,.22,"curb_granite")
        box(s,r,.16,l-.94,w-.94,z-.16,"concrete_medium")
        box(s,r,z,l,w,.40,tint)
        z += .40
        for _ in range(floors-1):
            box(s,r,z,l-.34,w-.34,2.24,cool,uv=3.)
            box(s,r,z+2.24,l,w,1.64,tint)
            box(s,r,z+2.24,l+.07,w+.07,.115,"metal_silver_clad")
            z += 3.88
        box(s,r,z,l+.4,w+.4,.36,"office_facade_light")
        box(s-.19*l,r+.05*w,z+.36,l*.37,w*.55,2.48,"concrete_light")
        for i in range(3):
            box(s+l*.12+i*2.2,r-w*.19,z+.36,1.63,2.70,1.21,"metal_dark")
        for sign in (-1,1):
            for j in range(1+round(l/6.)):
                sx = s + l*(j/round(l/6.)-.5)
                box(sx,r+sign*(w*.5-.20),.16,.37,.55,z-.16,tint)
            for j in range(1,round(w/6.)):
                rx = r + w*(j/round(w/6.)-.5)
                box(s+sign*(l*.5-.20),rx,.16,.55,.37,z-.16,tint)
        face = -1 if r>0 else 1
        y = r+face*(w*.5)
        box(s,y,.17,9.65,1.30,3.47,"window_dark_glass")
        box(s,y+face*.69,3.61,11.1,2.70,.37,tint,True)
        for j in range(-3,4):
            box(s+j*1.46,y+face*.68,.17,.092,.12,3.44,aluminium)

    for i, lot in enumerate((
        (219,51,48,24,3), (271,47,34,27,4), (216,98,54,26,4),
        (290,148,48,24,5), (212,220,44,28,3), (221,-98,46,16,4),
        (195,-164,22,40,3), (46,153,47,26,4), (86,184,32,26,3),
        (127,265,43,28,4), (50,289,48,33,5), (-57,180,35,32,4),
        (-34,-117,45,24,5), (72,-114,42,27,3),
    )):
        if r11 and lot[:2]==(221,-98):
            continue
        campus(*lot,i)

    # Low planted boundaries with openings facing the industrial compounds.
    def edging(s,r,n,vertical=False):
        def edge(offset, across, z, l, w, h, mat):
            if vertical:
                box(s+across,r+offset,z,w,l,h,mat)
            else:
                box(s+offset,r+across,z,l,w,h,mat)
        edge(0,0,-.06,n,.83,.45,"concrete_medium")
        edge(0,0,.39,n,.94,.085,stone)
        for i in range(round(n/3.)):
            step = n/round(n/3.)
            offset = -.5*n + (i+.5)*step
            edge(offset,0,.475,step-.017,.77,.65+.08*(i%3),
                 "foliage_green" if i%4 else "foliage_dark")
            if i%2 == 0:
                edge(offset,-.47,.14,.38,.29,1.23,"concrete_light")
    for s,r,n in ((201,28,26),(239,28,35),(279,27,30),(85,159,29),
                  (58,133,31),(43,-93,28),(94,-88,32)):
        edging(s,r,n)
    for s,r,n in ((189,56,36),(189,107,44),(107,135,24),(109,178,18)):
        edging(s,r,n,True)

    # Background broken into unequal strips with a second, taller layer
    # behind. Leave gaps between buildings, keep the arterial axes clear.
    distant = (
        (-290,-67,60,39,34),(-206,-141,45,33,29),(-77,-202,66,45,38),
        (9,-234,61,36,64),(73,-172,47,27,44),(117,-125,29,27,21),
        (205,-237,46,34,59),(300,-167,36,42,31),(364,-136,53,48,53),
        (403,-55,37,53,40),(396,87,34,45,26),(350,170,47,42,56),
        (317,228,39,39,32),(316,315,47,45,51),(219,373,53,30,56),
        (148,366,47,34,34),(99,309,43,28,57),(34,358,63,29,42),
        (-37,271,54,32,47),(-90,228,32,46,37),(-182,173,47,50,44),
        (-39,98,29,21,24),(14,119,30,24,28),
        (202,-29,28,12,11),(54,-44,16,31,12),(4,169,21,24,20),
    )
    walls = ("bj_tower_grid_grey","bj_office_stone_glass","bj_curtain_wall_blue")
    for i,(s,r,l,w,h) in enumerate(distant):
        if r11 and (s,r)==(202,-29):
            continue
        box(s,r,-.065,l+1,w+1,4.6,"concrete_medium")
        box(s,r,4.535,l,w,h-4.535,walls[i%3],uv=4.1)
        box(s,r,h,l+.36,w+.36,.79,"office_facade_light")
        box(s+.14*l,r,h+.79,l*.48,w*.54,2.4,"concrete_medium")
