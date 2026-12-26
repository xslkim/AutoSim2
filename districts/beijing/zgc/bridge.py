"""Zhongguancun Avenue footbridge. Distances are metres in the street frame.

Dimensions are visual estimates. The deck and its stair openings share the
same station list so the sloping rails always meet a post, never a glass pane.
"""

from math import pi


_DECK = 6.48
_PAVING = 0.15
_POSTS = (-28.84, -24.65, -20.60, -16.50, -12.50, -8.30, -4.10,
          0.10, 4.30, 8.50, 12.70, 16.90, 21.10, 25.10, 28.84)
_STAIRS = {3: 1, 12: -1}


def build_bridge(ir, root):
    """Append the bridge in the supplied TransformScope, without a world offset."""
    def metal(name, rgb, rough, amount):
        return ir.mat("ZGC_B_" + name, rgb, kind="metal", rough=rough, metal=amount)

    steel = metal("Steel", "#667589", .43, .43)
    edge = metal("Edge", "#455161", .49, .42)
    joint = metal("Seams", "#303945", .52, .25)
    zinc = metal("Uprights", "#909ca4", .39, .57)
    inox = metal("Handrail", "#b7bbc0", .25, .79)
    soffit = (metal("Lining", "#9e9e9c", .28, .64),
              metal("LiningCool", "#9a9ea2", .31, .61))
    stone = ir.mat("ZGC_B_Granite", "#888883", rough=.77)
    lamp = ir.mat("ZGC_B_Frost", "#f4deb1", rough=.43, emit=.26)
    glass = ir.mat("ZGC_B_Skylight", "#c1d6db", kind="glass", rough=.18)
    wind = ir.mat("ZGC_B_WindScreen", "#819fa9", kind="glass", rough=.13)

    # A plated box girder. Keep the dark steel behind the narrow reveals on
    # the soffit: viewed from the road, the joints read in reflected light.
    root.box((0, 0, 5.785), (58, 4.20, 1.21), joint)
    root.box((0, 0, 6.435), (58, 4.40, .09), stone)
    for row in range(6):
        for i in range(20):
            root.box(((i-9.5)*2.90, (row-2.5)*.70, 5.166),
                     (2.886, .688, .032), soffit[(i + 3*row) % 7 == 0])
    for s in (-1, 1):
        root.box((0, s*2.136, 5.20), (58, .128, .10), edge)
        root.box((0, s*2.135, 6.36), (58, .13, .085), edge)
        for i in range(56):
            x = (i-27.5)*58/56
            root.box((x, s*2.120, 5.78), (58/56-.008, .060, 1.12), steel)
            root.box((x+58/112-.018, s*2.159, 5.784), (.036, .048, 1.10), edge)

    # Chamfered pier jackets, head plates and recessed dark bearing pads.
    # The ends of the deck sit outside the road on the two pavement pairs.
    for x in (-16.5, -12.5, 21.1, 25.1):
        root.box((x, 0, .243), (1.08, 1.27, .186), edge)
        rim = [(-.36, -.56), (.36, -.56), (.45, -.47), (.45, .47),
               (.36, .56), (-.36, .56), (-.45, .47), (-.45, -.47)]
        vertices = [(x+u, v, z) for z in (.316, 4.76) for u, v in rim]
        faces = [(i, (i+1)%8, (i+1)%8+8, i+8) for i in range(8)]
        root.mesh(vertices, faces, [zinc, steel, zinc, steel]*2)
        root.box((x, 0, 4.80), (1.02, 1.36, .12), edge)
        root.box((x, 0, 4.942), (.86, 1.13, .164), joint)
        root.box((x, 0, 5.09), (1.26, 2.06, .14), steel)
        for s in (-1, 1):
            root.box((x, s*.565, 2.88), (.90, .024, .035), edge)

    # Narrow vertical lanterns extend above the eaves. Paired weathering
    # cheeks face the road, with stainless discs proud of the painted faces.
    for x in _POSTS:
        root.box((x, 0, 8.905), (.195, 4.18, .19), edge)
        for s in (-1, 1):
            root.box((x, 2.035*s, 7.827), (.27, .31, 2.72), steel)
            root.box((x, 2.19*s, 7.827), (.13, .020, 2.69), zinc)
            root.box((x, 2.035*s, 9.175), (.309, .33, .095), joint)
            root.box((x, 2.035*s, 9.333), (.282, .318, .224), lamp)
            root.box((x, 2.035*s, 9.454), (.30, .33, .022), zinc)
            for sign in (-1, 1):
                u = x + sign*.212
                if abs(u) >= 28.95:
                    continue
                root.box((u, s*2.01, 7.71), (.174, .155, 2.46), zinc)
                for z in (6.79, 7.25, 7.71, 8.17, 8.63):
                    root.cylinder((u, s*2.083, z), (u, s*2.108, z), .051, edge, 8)
                    root.cylinder((u, s*2.104, z), (u, s*2.119, z), .031, inox, 8)

    for s in (-1, 1):
        root.box((0, s*2.045, 9.003), (57.74, .202, .235), edge)
        root.box((0, s*2.144, 8.92), (57.74, .043, .051), joint)
        root.box((0, s*1.37, 8.968), (57.74, .076, .107), steel)
        # Close the ends of the horizontal walkway.
        for z in (6.57, 6.81, 7.05, 7.29, 7.53):
            root.cylinder((s*28.84, -2.03, z), (s*28.84, 2.03, z),
                          .036 if z == 7.53 else .021, inox, 8)
        for y in (-1.01, 0, 1.01):
            root.box((s*28.84, y, 7.01), (.054, .054, 1.08), edge)

    for i, (a, b) in enumerate(zip(_POSTS, _POSTS[1:])):
        cx, length = (a+b)/2, b-a
        # Glazed middle strip with opaque narrow rain gutters along the edges.
        for j in range(3):
            u = a + length*(j+.5)/3
            root.box((u, 0, 9.023), (length/3-.031, 2.774, .026), glass)
            if j:
                root.box((u-length/6, 0, 8.982), (.089, 4.00, .129), edge)
            for s in (-1, 1):
                root.box((u, s*1.687, 9.024), (length/3-.014, .60, .060), zinc)
        for s in (-1, 1):
            root.box((cx, s*1.719, 8.942), (length*.75, .14, .109), joint)
            root.box((cx, s*1.719, 8.878), (length*.735, .112, .022), lamp)
            if _STAIRS.get(i) == s:
                _stair(root.child((cx, 0, 0), pi if s < 0 else 0),
                       stone, steel, zinc, edge, inox)
                continue
            # Terminate each rail inside its supporting posts. This keeps
            # neighbouring bays from sharing coincident end caps.
            root.box((cx, s*2.01, 6.559), (length-.16, .151, .165), edge)
            root.cylinder((a+.08, s*2.018, 7.54), (b-.08, s*2.018, 7.54), .042, inox, 10)
            for z in (6.78, 7.17, 7.43):
                root.box((cx, s*2.079, z), (length-.16, .041, .034), edge)
            for j in range(3):
                u = a + length*(j+.5)/3
                root.box((u, s*2.019, 7.047), (length/3-.044, .017, .892), wind)
                if j:
                    root.box((u-length/6, s*2.023, 7.033), (.058, .106, 1.01), edge)
                    for z in (6.78, 7.43):
                        root.cylinder((u-length/6, s*2.094, z), (u-length/6, s*2.121, z),
                                      .036, inox, 8)


def _stair(scope, stone, steel, zinc, edge, inox):
    """Three flights with intermediate landings. Local +Y points downhill."""
    rise = (_DECK-_PAVING)/36
    run = .294
    y, z = 2.20, _DECK
    for side in (-1, 1):
        scope.box((side*1.785, 2.12, z+.53), (.083, .20, 1.075), zinc)
        scope.beam((side*1.785, 2.20, z+1.052), (side*1.94, 2.04, z+1.06),
                   .112, .102, zinc)
    for flight in range(3):
        y1, z1 = y+12*run, z-12*rise
        for j in range(12):
            toe = y+(j+1)*run
            top = z-j*rise
            depth = min(.316, top-_PAVING)
            scope.box((0, toe-run/2, top-depth/2), (3.50, run, depth), stone)
            scope.box((0, toe-.024, top+.002), (3.46, .047, .006), edge)
        # Continuous inclined steel stringers, clipped to pavement datum.
        for x, width, low, high, material in (
            (0, 3.49, -.354, -.106, edge),
            (-1.785, .13, -.405, .109, steel),
            (1.785, .13, -.405, .109, steel),
        ):
            # Split at ground intersections so the last steps sit on the
            # actual paving rather than a ramp with a protruding lower end.
            end = min(y1, y+(z+high-_PAVING)/(rise/run))
            cut = min(end, y+(z+low-_PAVING)/(rise/run))
            profile = [(y, z+low), (cut, z+low-(cut-y)*rise/run)]
            if end > cut+1e-5:
                profile.append((end, _PAVING))
            end_z = z+high-(end-y)*rise/run
            if end_z > _PAVING+1e-5:
                profile.append((end, end_z))
            profile.append((y, z+high))
            n = len(profile)
            points = [(x+w, v, h) for w in (-width/2, width/2) for v, h in profile]
            faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
            faces.extend((i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n))
            scope.mesh(points, faces, material)
        landing = 1.45 if flight < 2 else .30
        if flight < 2:
            scope.box((0, y1+landing/2, z1-.179), (3.5, landing, .358), stone)
            scope.box((0, y1+landing/2, (z1-.35+_PAVING)/2),
                      (.60, .665, z1-.35-_PAVING), steel)
            scope.box((0, y1+landing/2, z1-.436), (3.48, .64, .17), edge)
        for side in (-1, 1):
            x = side*1.785
            if flight < 2:
                scope.box((x, y1+landing/2, z1-.148), (.14, landing+.012, .518), steel)
            for offset in (.29, .47, .65, .83, 1.052):
                size = (.115, .102) if offset > 1 else (.035, .038)
                mat = zinc if offset > 1 else inox
                scope.beam((x, y, z+offset), (x, y1, z1+offset), *size, mat)
                scope.beam((x, y1, z1+offset), (x, y1+landing, z1+offset), *size, mat)
            for j in (0, 4, 8, 12):
                scope.box((x, y+j*run, z-j*rise+.539), (.077, .082, 1.077), zinc)
            if flight == 2:
                scope.box((x, y1+landing, z1+.54), (.081, .079, 1.08), zinc)
        y, z = y1+landing, z1
