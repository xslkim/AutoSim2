"""Rongjing / Hongda crossing details in RJ metres, inferred from S09 and S11."""
from __future__ import annotations

from math import cos, radians, sin, tau

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import HD_BRG, INT_HONGDA_S, RJ_BRG, RJ_ORIGIN, _line_point
from .street_life import _add_tube_3d


def add_intersection(mb: MeshBuilder, dynamic: bool = False, refuge: bool = False) -> None:
    """Keep the existing green through signals, zebra stripes and stop lines.

    At Hongda only, omit the old approach median rails, crossing posts and
    plastic bollards. The two bike divider rails now terminate 18.9 m out.
    All s values below are relative to the centre of the intersection.
    """
    dark, steel = "metal_dark", "metal_silver_clad"
    white, yellow = "guardrail_white", "bike_yellow"
    red, blue = "lantern_red", "sign_blue"
    black, glow = "portal_metal_dark", "traffic_light_red"

    def xy(s, r):
        return _line_point(RJ_ORIGIN, RJ_BRG, INT_HONGDA_S+s, r)

    def box(s, r, z, length, width, height, mat, turn=0.):
        mb.add_box(*xy(s, r), z, length, width, height, mat,
                   bearing_deg=RJ_BRG+turn, bottom=True)

    def cyl(s, r, z, a, b, h, mat, n=12):
        mb.add_cylinder(*xy(s, r), z, a, b, h, mat, segments=n)

    def tube(start, end, radius, mat, sides=8):
        _add_tube_3d(mb, (*xy(*start[:2]), start[2]),
                     (*xy(*end[:2]), end[2]), radius, mat, sides=sides)

    def disk(s, r, z, radius, depth, mat, axis="r"):
        # A closed, short horizontal cylinder with circular end caps.
        rings = []
        for d in (-depth*.5, depth*.5):
            ring = []
            for j in range(24):
                a = tau*j/24.
                q = radius*cos(a)
                pos = xy(s+q, r+d) if axis == "r" else xy(s+d, r-q)
                ring.append((*pos, z+radius*sin(a)))
            rings.append(ring)
        mb.add_loft(rings, mat, cap_start=True, cap_end=True)

    # Existing crossings occupy |s|=10.4..14.8. Rounded noses begin beyond
    # them, and the wide end meets the original planted separator at 24.2 m.
    for direction in ((1,) if refuge else (-1, 1)):
        for inset, top, mat in ((0., .176, "curb_granite"),
                                (.115, .193, "sidewalk_paver")):
            edge = [(24.195, 1.56-inset), (17.66, 1.42-inset)]
            for j in range(13):
                a = tau*j/24.
                edge.append((16.06-(.99-inset)*sin(a), (.99-inset)*cos(a)))
            edge.extend([(17.66, -1.42+inset), (24.195, -1.56+inset)])
            mb.add_extruded_polygon([xy(direction*s, r) for s, r in edge],
                                    .018 if not inset else .176, top, mat, uv_scale_m=2.4)
        # Joint lines, contrasting nose markers and low rail along the axis.
        for k in range(6):
            box(direction*(17.86+1.14*k), 0., .193, .019, 2.57, .004, "concrete_dark")
        for sign in (-1, 1):
            for k in range(4):
                box(direction*(16.22+k*.53), sign*(1.036+.121*k), .084,
                    .222, .052, .069, "road_marking_yellow", direction*sign*13.)
        for j in range(4):
            pos = direction*(18.24+1.81*j)
            box(pos, 0., .193, .255, .294, .082, "concrete_dark")
            box(pos, 0., .275, .071, .071, .646, "r05_road_fence")
            box(pos, 0., .921, .094, .094, .034, steel)
        for z in (.37, .84):
            box(direction*20.955, 0., z, 5.51, .057, .054, "r05_road_fence")
        for k in range(33):
            if k % 11:
                box(direction*(18.24+1.81*k/11.), 0., .419, .026, .029, .425,
                    "r05_road_fence")

    # S09 shows a blue keep-right disc on the far island. The near island
    # stays low so the bridge and both stop lines remain visible together.
    if not refuge:
        cyl(-16.43, 0., .193, .215, .18, .097, "concrete_dark")
        cyl(-16.43, 0., .29, .073, .062, 2.39, steel)
        for i in range(5):
            cyl(-16.43, 0., .31+.17*i, .076, .076, .16, red if i % 2 == 0 else white)
        for z in (2.23, 2.6):
            box(-16.4, 0., z, .152, .368, .052, steel)
        disk(-16.294, 0., 2.447, .442, .075, white, "s")
        disk(-16.242, 0., 2.447, .409, .031, blue, "s")
        for y, z in ((.205, 2.652), (.051, 2.252), (-.194, 2.499)):
            tube((-16.214, y, z), (-16.214, -.197, 2.247), .046, white)
    for pos in (16.3, 17.43):
        cyl(pos, 0., .193, .105, .105, .07, black)
        cyl(pos, 0., .263, .062, .054, .632, yellow)
        for z in (.44, .69):
            cyl(pos, 0., z, .065, .064, .083, black)

    # A row of four red delineators at the cycle divider, not on the zebra.
    # Leave the stop bar at 15.6, and keep all bases outside moving car bodies.
    for s in (15.117, 16.238, 17.366, 18.476):
        r = 10.516
        cyl(s, r, .018, .163, .147, .045, black)
        cyl(s, r, .063, .115, .081, .092, red)
        cyl(s, r, .155, .071, .059, .716, red)
        for z in (.273, .515, .728):
            cyl(s, r, z, .073, .072, .082, white)
        cyl(s, r, .871, .059, .049, .025, red)
        for j in range(3):
            a = tau*j/3.
            cyl(s+.126*cos(a), r+.126*sin(a), .061, .012, .013, .017, steel, 6)

    # A water-filled striped impact drum with a recessed lid and bung.
    for s, r in ((16.435, -10.87), (-16.43, -10.87)):
        cyl(s, r, .018, .391, .392, .064, black, 24)
        cyl(s, r, .082, .362, .383, .783, yellow, 24)
        for z in (.125, .352, .649, .82):
            cyl(s, r, z, .393, .392, .042, "cycle_amber", 24)
        for z in (.193, .473):
            cyl(s, r, z, .38, .381, .10, white, 24)
        cyl(s, r, .865, .396, .376, .061, yellow, 24)
        cyl(s, r, .926, .301, .309, .014, "cycle_amber", 24)
        cyl(s+.186, r, .94, .055, .055, .028, black)
        for i in range(12):
            a = tau*i/12
            box(s+.384*cos(a), r+.384*sin(a), .486, .021, .084, .079, red, 30.*i+16.)
    # Protective end caps on the remaining approach rails.
    for sign in (-1, 1):
        for side in (-1, 1):
            s, r = sign*18.47, side*10.42
            if side > 0 and sign > 0:
                continue
            for dz in (.147, .449):
                box(s, r, dz, .84, .065, .058, "r05_road_fence")
            cyl(s-sign*.393, r, .018, .12, .12, .082, "concrete_dark")
            cyl(s-sign*.393, r, .1, .069, .069, .462, yellow)
            cyl(s-sign*.393, r, .283, .073, .073, .14, black)

    def standing_signal(s, r, face):
        # Cross-Rongjing walking phase is red while through traffic moves.
        cyl(s, r, .159, .164, .139, .184, dark)
        cyl(s, r, .343, .071, .061, 2.962, dark)
        box(s, r+face*.088, 1.045, .161, .135, .25, steel)
        disk(s, r+face*.165, 1.169, .045, .036, yellow)
        box(s, r+face*.157, 2.432, .396, .227, .808, black)
        for z in (2.64, 3.025):
            disk(s, r+face*.278, z, .155, .034, dark)
            box(s, r+face*.337, z+.163, .341, .179, .033, black)
        if dynamic:
            return
        disk(s, r+face*.304, 3.105, .033, .024, glow)
        box(s, r+face*.305, 2.988, .065, .024, .083, glow)
        for d in (-1, 1):
            box(s+d*.019, r+face*.305, 2.916, .019, .027, .075, glow)
            box(s+d*.053, r+face*.305, 2.988, .019, .027, .08, glow)
        box(s, r+face*.305, 3.051, .116, .026, .032, glow)

    for edge in (-1, 1):
        for side in (-1, 1):
            # The old rounded corner meshes stop short of two straight runs.
            # Anchor the full plinth on paving beyond the 15.2 m seam.
            standing_signal(edge*15.48, side*14.96, -side)

    # Hongda motor signals on the far side of each stop line. At this angle
    # the mast bases are in the verge, away from the tactile path and viaduct.
    for side in (-1, 1):
        r = side*20.64
        s = r*sin(radians(RJ_BRG+90.-HD_BRG))-side*10.91
        box(s, r, .159, .482, .482, .216, "concrete_dark")
        cyl(s, r, .375, .198, .174, .22, steel)
        cyl(s, r, .595, .139, .095, 6.075, steel)
        for dx in (-.163, .163):
            for dy in (-.163, .163):
                cyl(s+dx, r+dy, .375, .021, .021, .036, dark, 6)
        box(s, r+side*.176, 1.314, .36, .22, .61, "concrete_medium")
        box(s, r+side*.293, 1.34, .325, .023, .556, steel)
        box(s+side*4.56, r, 6.312, 9.15, .161, .182, steel)
        tube((s, r, 5.76), (s+side*2.18, r, 6.327), .058, steel)
        for u in (5.48, 8.84):
            t = s+side*u
            box(t, r, 5.218, .486, .285, 1.18, black)
            for i, mat in enumerate((dark, "traffic_light_amber_off", glow)):
                z = 5.444+i*.349
                disk(t, r-side*.154, z, .154, .042, dark if dynamic else mat)
                box(t, r-side*.201, z+.157, .349, .239, .029, black)
                for d in (-1, 1):
                    box(t+d*.166, r-side*.193, z+.044, .02, .167, .208, black)
        for dx in (2.18, 3.58):
            box(s+dx*side, r, 6.037, .053, .067, .313, steel)
        box(s+2.88*side, r, 5.52, 1.985, .143, .548, blue)
        box(s+2.88*side, r, 5.52, 1.985, .149, .037, white)
        for dx in (2.24, 2.88, 3.52):
            t = s+side*dx
            box(t, r-side*.071, 5.637, .042, .024, .312, white)
            for d in (-1, 1):
                tube((t, r-side*.084, 5.962),
                     (t+d*.112, r-side*.084, 5.854), .026, white)
