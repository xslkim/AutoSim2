"""Rongjing footbridge west of Exit A1. Dimensions are visual estimates in metres."""
from __future__ import annotations

from autosim2.citygen.mesh_builder import MeshBuilder


def add_a1_r05_bridge(mb: MeshBuilder, r07: bool = False) -> None:
    """Cross the avenue independently of the elevated railway. RJ s runs NE, r runs SE."""
    from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

    def xy(s: float, r: float):
        return _line_point(RJ_ORIGIN, RJ_BRG, s, r)

    def box(s, r, z, length, width, height, material, *, underside=False):
        mb.add_box(*xy(s, r), z, length, width, height, material,
                   bearing_deg=RJ_BRG, bottom=underside)

    def rake(s0, s1, r, z0, z1, width, height, material):
        # The (s,r,z) basis is left-handed. Sweep in increasing s with outward normals.
        sections = [
            [(*xy(s, r + y), z + dz) for y, dz in (
                (width/2, 0), (-width/2, 0), (-width/2, height), (width/2, height))]
            for s, z in ((s0, z0), (s1, z1))
        ]
        mb.add_loft(sections, material, cap_start=True, cap_end=True)

    steel = "metal_silver_clad"
    rib = "metal_dark"
    girder = "foyer_gunmetal_dark"
    fascia = "office_facade_dark"
    dark_glass = "window_dark_glass"
    shaft_glass = "curtain_wall_blue"
    masonry = "concrete_medium"
    s_mid, half = 99.0, 1.70
    ground, deck = 0.16, 6.208
    # The NW stair sits further back, avoiding the existing row of curbside trees.
    south, north = 19.0, -21.0
    stair_w = 2.30
    r0, r1 = north - 1.30, south + 1.30
    mid_r, span = (r0+r1)/2, r1-r0
    girder_z = 5.35

    # Steel box with recessed soffit, cross-frames and two continuous drip edges.
    box(s_mid, mid_r, girder_z+0.10, 3.12, span, 0.61, girder, underside=True)
    box(s_mid, mid_r, deck-0.16, 2*half, span, 0.16, masonry, underside=True)
    # S03 shows uninterrupted metal blades running across the soffit. The folds turn
    # up the two vertical fascias. Keep their pitch aligned at each outer corner.
    folds = 284 if r07 else 194
    if r07:
        from math import cos, pi, sin
        from random import Random
        from .roads_streetscape import _add_leaf_sprig_card

        for j in range(folds):
            box(s_mid, r0+(j+.5)*span/folds, girder_z-.026, 3.27, .046, .143,
                rib, underside=True)
        # S05: two protected piers at the cycle lane boundaries, clear centre span.
        for rp in (-10.92, 10.92):
            axis = xy(s_mid, rp)
            box(s_mid, rp, .018, 6.10, 1.38, .182, masonry)
            for z, a, b, h, mat in ((.20,.535,.535,.215,"concrete_dark"),(.41,.459,.45,4.43,rib),
                                    (.41,.49,.49,.08,steel),(4.78,.49,.49,.09,steel)):
                mb.add_cylinder(*axis,z,a,b,h,mat,segments=28)
            for i in range(1,13):
                rad = .469-i*.0007
                mb.add_cylinder(*axis,.43+i*.343,rad,rad,.016,girder,segments=24)
            box(s_mid,rp,4.855,3.03,1.04,.372,fascia,underside=True)
            for side in (-1,1):
                # Half-round island noses and crash rails terminate short of the bollards.
                mb.add_cylinder(*xy(s_mid+side*3.05,rp), .018, .69, .69, .180, masonry, segments=32)
                box(s_mid+side*1.07,rp,5.22,.65,.83,.26,girder,underside=True)
                box(s_mid,rp+side*.599,.41,6.1,.09,.325,steel,underside=True)
                for k in (-2.64,-1.35,0.,1.35,2.64):
                    box(s_mid+k,rp+side*.53,.2,.11,.12,.52,rib)
                arc = []
                for j in range(15):
                    a = pi*(j/14-.5)
                    arc.append(xy(s_mid+side*(3.05+.599*cos(a)),rp+.599*sin(a)))
                mb.add_ribbon_strip(arc,.09,.41,.735, material=steel)
                box(s_mid+side*3.56,rp,.198,.12,.12,.47,rib)

        # S04: station-side planter, tapered at the approach. Dark enamel uses an
        # existing opaque blue-green finish, without any source imagery.
        green = "water_canal"
        for a,b,w0,w1 in ((82.8,84.55,.24,.67),(84.55,95.96,.67,.67),(95.96,97.18,.67,.48)):
            rings = [[(*xy(s,15.32+dr),z) for dr,z in
                      ((w,.14),(-w,.14),(-w,.851),(w,.851))] for s,w in ((a,w0),(b,w1))]
            mb.add_loft(rings,green,cap_start=a==82.8,cap_end=b==97.18)
        box(90.24,15.32,.851,11.48,1.22,.07,"tree_bark")
        rng = Random(705)
        for j in range(68):
            s = 83.22+.199*j
            width = min(.43,.12+(s-83.22)*.20)
            for dr in (-width,0.,width):
                for k in range(3):
                    _add_leaf_sprig_card(mb,*xy(s+rng.uniform(-.08,.08),15.32+dr),
                                         rng.uniform(.895,1.016),rng.random()*2*pi,
                                         rng.uniform(.46,1.37),rng.uniform(.33,.48),
                                         rng.uniform(.41,.64),.33,
                                         "bj_leaf_masked_dark" if k else "bj_leaf_masked_green")
        # Red directory oriented towards the roadway; leave the tactile strip open.
        box(96.22,15.30,.85,1.10,.30,1.74,girder)
        box(96.22,15.30,2.59,1.18,.42,.073,rib,underside=True)
        for sign in (-1,1):
            box(96.22,15.30+sign*.159,1.01,1.01,.026,1.50,"r05_moped_wine")
            box(96.22,15.30+sign*.18,1.19,.90,.021,1.28,"lantern_red")
            for i in range(5):
                box(96.22,15.30+sign*.196,2.20-.071*i,.71-(i%2)*.14,.016,
                    .025 if i else .055,"white_plaster_aged")
            box(96.22,15.30+sign*.196,1.33,.255,.016,.255,"white_plaster_aged")
    else:
        for j in range(22):
            box(s_mid, r0 + (j+0.5)*span/22, girder_z+0.036, 3.16, 0.092, 0.072,
                rib, underside=True)
    for edge in (-1, 1):
        s = s_mid + edge*(half-0.07)
        box(s, mid_r, girder_z, 0.14, span, deck-girder_z-0.10, rib, underside=True)
        box(s, mid_r, deck-0.23, 0.20, span, 0.064, steel, underside=True)
        box(s, mid_r, girder_z-0.018, 0.185, span, 0.06, girder, underside=True)
        # P04b: vertically folded dark metal below, open silver pickets above.
        for i in range(folds):
            box(s + edge*0.079, r0+(i+0.5)*span/folds, girder_z+(-.024 if r07 else .04),
                .062 if r07 else .026, .049 if r07 else .044, .659 if r07 else .574, fascia)
        parapet_l = south - north - 2.48
        rail_s = s_mid + edge*1.614
        for z, w, h in ((0.12, 0.066, 0.062), (1.054, 0.056, 0.046), (1.175, 0.088, 0.066)):
            box(rail_s, mid_r, deck+z, w, parapet_l, h, steel, underside=True)
        for j in range(241):
            main = j % 10 == 0
            d = 0.066 if main else 0.027
            box(rail_s, mid_r-parapet_l/2+j*parapet_l/240, deck+(0 if main else 0.16),
                d, d, 1.18 if main else 0.91, steel)

    # Paving extension behind the NW sidewalk. Existing paving ends at r=-19.60.
    box(94.00, -21.40, 0.0, 22.60, 3.60, ground, "sidewalk_paver")
    for r in (north, south):
        side = 1 if r > 0 else -1
        if not r07:
            # Edge bearings sit clear of both 14 m road edges and tactile stripes at 16.65 m.
            rp = side*15.39
            box(s_mid, rp, 0.10, 1.42, 1.09, 0.39, "concrete_dark")
            mb.add_cylinder(*xy(s_mid, rp), 0.48, 0.404, 0.372, 4.45, rib, segments=16)
            for z, radius, h in ((0.48, 0.485, 0.10), (4.83, 0.437, 0.10)):
                mb.add_cylinder(*xy(s_mid, rp), z, radius, radius, h, girder, segments=16)
            box(s_mid, rp, 4.92, 2.94, 0.76, 0.35, rib, underside=True)
            for sign in (-1, 1):
                box(s_mid+sign*1.05, rp, 5.26, 0.48, 0.52, 0.21, girder)
        box(s_mid, r+side*1.218, deck, 3.42, 0.076, 0.109, rib)
        for z in (0.15, 1.06, 1.178):
            box(s_mid, r+side*1.218, deck+z, 3.36, 0.074, 0.058, steel, underside=True)
        for j in range(23):
            box(s_mid-1.65+j*0.15, r+side*1.218, deck, 0.041, 0.041, 1.19, steel)

        # Lift shaft with uninterrupted glass corners, dark spandrels and a raised metal cap.
        # Entry at grade faces NE and the elevated doors open SW onto the bridge landing.
        lift = s_mid+half+1.33
        box(lift, r, 0.10, 2.79, 2.82, 0.30, "concrete_dark")
        box(lift, r, 0.40, 2.64, 2.64, 9.05, dark_glass)
        for tier in range(6):
            z = 0.405 + tier*1.515
            box(lift, r, z, 2.685, 2.685, 0.124, girder)
            for sign in (-1, 1):
                for j in range(3):
                    offset = (j-1)*0.88
                    mat = shaft_glass if (tier+j) % 4 else dark_glass
                    box(lift+offset, r+sign*1.323, z+0.124, 0.865, 0.022, 1.374, mat)
                    box(lift+sign*1.323, r+offset, z+0.124, 0.022, 0.865, 1.374, mat)
        for sign in (-1, 1):
            for i in range(4):
                d = (i-1.5)*0.88
                box(lift+d, r+sign*1.354, 0.40, 0.049, 0.055, 9.13, rib)
                box(lift+sign*1.354, r+d, 0.40, 0.055, 0.049, 9.13, rib)
        box(lift, r, 9.49, 2.845, 2.845, 0.235, girder, underside=True)
        box(lift, r, 9.725, 2.905, 2.905, 0.066, steel, underside=True)
        for sign, z in ((1, ground), (-1, deck)):
            box(lift+sign*1.389, r, z, 0.066, 1.78, 2.42, girder)
            for leaf in (-1, 1):
                box(lift+sign*1.435, r+leaf*0.344, z+0.035, 0.052, 0.670, 2.15, steel)
                box(lift+sign*1.468, r+leaf*0.344, z+0.64, 0.020, 0.50, 1.44, dark_glass)
            box(lift+sign*1.45, r, z+2.238, 0.07, 0.40, 0.115, dark_glass)
            box(lift+sign*1.454, r+0.817, z+1.06, 0.078, 0.091, 0.20, steel)

        # Two open flights with a resting landing. Real treads sit on a sloped soffit
        # so daylight and sight lines continue underneath rather than hitting a solid wall.
        run, count, rest = 0.30, 18, 1.56
        rise = (deck-ground)/(count*2)
        top = s_mid-half
        bottom = top-2*count*run-rest
        landing = bottom+count*run+rest/2
        half_z = (ground+deck)/2
        box(landing, r, half_z-0.30, rest, stair_w, 0.30, masonry, underside=True)
        box(landing, r, ground, 0.49, 0.76, half_z-ground-0.30, "concrete_dark")
        for flight in (0, 1):
            start = bottom+flight*(count*run+rest)
            stop = start+count*run
            z = ground+flight*count*rise
            end_z = z+count*rise
            rake(start, stop, r, z-0.278, end_z-0.278, stair_w-0.014, 0.275, fascia)
            for i in range(count):
                edge_s = start+i*run
                box(edge_s+run/2, r, z+i*rise-0.012, run, stair_w, rise+0.012, "warm_wood" if r07 else masonry)
                box(edge_s+0.017, r, z+(i+1)*rise, 0.034, stair_w-0.16, 0.006, "concrete_dark")
            if r07:
                rake(start, stop, r, z+.97, end_z+.97, .062, .054, steel)
                for i in range(0, count+1, 3):
                    box(start+i*run, r, z+i*rise-.03, .054, .054, 1.02, steel)
                if not flight:
                    box(landing, r, half_z+.97, rest, .062, .054, steel, underside=True)
                    box(landing, r, half_z-.50, .63, stair_w+.14, .2, fascia, underside=True)
            for sign in (-1, 1):
                stringer = r+sign*stair_w/2
                rail = stringer-sign*0.028
                rake(start, stop, stringer, z-0.32, end_z-0.32, 0.118, 0.54, rib)
                if r07:
                    rake(start, stop, stringer, z-.294, end_z-.294, .145, .052, steel)
                    rake(start, stop, rail-sign*.04, z+.87, end_z+.87, .076, .057, steel)
                    if not flight:
                        box(landing, rail-sign*.04, half_z+.87, rest, .076, .057, steel, underside=True)
                        for seam in (stop, stop+rest):
                            box(seam, stringer, half_z-.34, .21, .161, .62, fascia, underside=True)
                            for dz in (-.21, .12):
                                box(seam, stringer+sign*.087, half_z+dz, .093, .02, .048, steel)
                for dz in (0.28, 1.15):
                    rake(start, stop, rail, z+dz, end_z+dz, 0.067, 0.065, steel)
                    if not flight:
                        box(landing, rail, half_z+dz, rest, 0.067, 0.065, steel, underside=True)
                for j in range(2*count+1):
                    d = 0.052 if j % 6 == 0 else 0.029
                    box(start+j*run/2, rail, z+j*rise/2+0.18, d, d, 0.998, steel)
                if not flight:
                    box(landing, stringer, half_z-0.32, rest, 0.118, 0.54, rib, underside=True)
                    for j in range(1, 10):
                        box(stop+rest*j/10, rail, half_z+0.18, 0.033, 0.033, 0.998, steel)
