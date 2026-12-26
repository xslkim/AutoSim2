"""Zhongguancun Avenue, southbound. Local metres, south-facing camera.

The avenue view guides the street profile and the sequence of masses.
The ribbed southwest volume is a visual interpretation of the second
reference, not a surveyed address. No imagery is loaded or projected.
"""
from math import pi, sin
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=.58, metal=0., emit=0.):
        return ir.mat("ZGC_W_"+name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    p = {
        "granite": make("plinth", "#595955", rough=.77),
        "sand": make("sandstone", "#b3a797", rough=.72),
        "ivory": make("cut_stone", "#ccc6b8", rough=.67),
        "concrete": make("cast", "#999894", rough=.78),
        "alloy": make("anodized", "#a1a5a3", "metal", .35, .62),
        "cap": make("bright_edge", "#c6c9c8", "metal", .29, .59),
        "iron": make("anthracite", "#3e4246", "metal", .43, .44),
        "bronze": make("bronze", "#826350", "metal", .39, .58),
        "soffit": make("shadow_joint", "#262932", rough=.73),
        "shop": make("show_window", "#92b2b9", "glass", .13, .08),
        "deep": make("dark_return", "#2a363e", "facade_glass", .24, .32),
        "green": make("jade", "#14776c", "metal", .43, .12),
        "red": make("enamel", "#922e31", "metal", .47, .18),
        "navy": make("midnight", "#223b59", "metal", .43, .15),
        "gold": make("gold_leaf", "#ebc372", "metal", .32, .48),
        "opal": make("opal", "#f4f0d8", rough=.35, emit=.23),
        "lamp": make("cove", "#fbe8bc", rough=.35, emit=1.2),
        "linen": make("blind", "#9e9a8e", rough=.79),
    }
    for key, colors in (
        ("ocean", ("#506879", "#607b8d", "#577387", "#526d7f")),
        ("slate", ("#45535e", "#46535b", "#4f5a62", "#465560")),
        ("jade", ("#496568", "#526f72", "#526b69", "#476366")),
    ):
        p[key] = [make(key+str(i), tone, "facade_glass", .18+.018*i, .31)
                  for i, tone in enumerate(colors)]
    return p


def _pane(w, x, y, z, width, height, mat):
    """Single outward face. The wall behind provides the reveal."""
    a, b = x-width*.5, x+width*.5
    w.quad((a, y, z), (b, y, z), (b, y, z+height), (a, y, z+height), mat)


def _office(root, p, x, y, width, depth, floors, skin, *, base=.15,
            stone=None, step=3.88, coarse=False, seed=0):
    """Closed mass, continuous perimeter returns and recessed roof plant."""
    rng = Random(seed)
    h = floors*step
    block = root.child((x, y, base))
    body = p[stone or "iron"]
    block.box((0, 0, h/2), (width, depth, h), body)
    sides = ((0, -depth/2, width), (width/2, 0, depth),
             (0, depth/2, width), (-width/2, 0, depth))
    for face, (dx, dy, span) in enumerate(sides):
        side = block.child((dx, dy, 0.), face*pi/2)
        outward = face in (2, 1 if x < 0 else 3)
        fine = outward and not coarse
        n = max(4, round(span/(3.55 if stone else (1.73 if fine else 3.16))))
        module = span/n
        window = module*(.54 if stone else .955)
        z0, size = (.96, step-1.82) if stone else (.28, step-.92)
        reveal = .138 if stone else .081
        for j in range(n):
            u = (j+.5)*module-span/2
            if fine and not stone:
                side.box((u-module/2, -.092, h*.5), (.063, .207, h),
                         p["alloy"] if j % 4 else p["cap"])
            if fine and stone and j % 3 == 0:
                side.box((u-.45*module, -.014, h*.5), (.024, .034, h), p["granite"])
            tint = rng.randrange(4)
            for i in range(floors):
                if rng.random() < .19:
                    tint = rng.randrange(4)
                z = i*step+z0
                _pane(side, u, -.035, z, window, size, p[skin][tint])
                if fine and stone:
                    side.box((u, -.083, z-.047), (window+.162, .22, .117), p["alloy"])
                    side.box((u, -.044, z+.5*size), (.049, .092, size), p["iron"])
                if fine and rng.random() < .135:
                    drop = size*rng.uniform(.11, .53)
                    _pane(side, u, -.044, z+size-drop, window-.045, drop, p["linen"])
        for i in range(floors):
            z = step*(i+1)
            if not stone or i % 4 == 3:
                side.box((0, -.053, z-.124), (span-.024, reveal+.081, .151),
                         p["alloy"] if not stone else p["ivory"])
            if fine and not stone and i % 5 == 4:
                side.box((0, -.144, z-.247), (span-.1, .39, .096), p["bronze"])
        if fine and stone:
            for j in (-1, 1):
                side.box((j*(span/2-.37), -.05, h*.5), (.58, .23, h), p["ivory"])
    block.box((0, 0, h+.18), (width+.46, depth+.46, .36), p["alloy"])
    block.box((0, 0, h+.68), (width-.32, depth-.32, .65), body)
    roof = 2.25+.37*(seed % 5)
    block.box((.07*width, -.07*depth, h+1.+roof*.5),
              (width*.57, depth*.52, roof), p["concrete"])
    for j in range(3):
        block.box(((j-1)*width*.116, depth*.3, h+1.56),
                  (width*.091, 2.54, 1.2), p["iron"])
    for j in range(5):
        block.box((width*.07, depth*.191, h+1.39+j*.31),
                  (width*.47, .16, .092), p["iron"])


def _shop(w, p, pitch, j, label, sign):
    """A setback entry between two fixed windows, beneath a sign cassette."""
    half = pitch*.5
    w.box((0., 2.84, 2.17), (pitch-.064, .15, 4.04), p["soffit"])
    w.box((0., 1.32, 4.081), (pitch-.04, 3.21, .19), p["alloy"])
    w.box((0., .712, 3.934), (pitch*.67, .19, .116), p["lamp"])
    for side in (-1, 1):
        u = side*(half-.152)
        w.box((u, 1.125, 2.125), (.29, 3.03, 3.95), p["granite" if j % 3 else "iron"])
        w.box((u, -.399, 2.162), (.27, .031, 3.873), p["alloy"])
        w.box((u, -.408, .417), (.292, .09, .533), p["granite"])
        u = side*(half*.5+.429)
        width = half-1.244
        w.box((u, .114, .407), (width, .444, .514), p["granite"])
        w.box((u, -.028, .692), (width+.016, .234, .064), p["alloy"])
        _pane(w, u, .059, .714, width, 3.237, p["shop"])
        w.box((u, .028, 2.334), (.054, .12, 3.22), p["iron"])
        for t in (.29, .84):
            w.box((side*.99, t, 2.08), (.071, .598, 3.86), p["iron"])
        # A pair of glazed leaves, with a high light and handles.
        _pane(w, side*.48, .874, .172, .93, 2.69, p["shop"])
        w.box((side*.035, .835, 1.51), (.046, .081, 2.698), p["alloy"])
        w.box((side*.143, .766, 1.366), (.044, .064, .684), p["cap"])
        for k in range(3):
            z = .763+k*.713
            w.box((u, 1.917, z), (width-.21, .42, .07), p["linen"])
            w.box((u+side*.159, 1.952, z+.193), (width*.45, .23, .311),
                  p[("iron", "linen", "bronze")[(k+j)%3]])
    _pane(w, 0., .053, 2.9, 1.956, 1.045, p["shop"])
    w.box((0., .429, 2.878), (1.996, .93, .094), p["alloy"])
    w.box((0., -.237, 4.676), (pitch-.067, .541, 1.103), p["iron"])
    w.box((0., -.523, 4.679), (pitch-.101, .067, 1.034), p[sign])
    for z in (4.152, 5.201):
        w.box((0., -.535, z), (pitch-.058, .143, .044), p["cap"])
    if label:
        w.text_3d(label, (0., -.562, 4.673), .574, p["gold" if j % 3 == 1 else "opal"],
                  max_width=pitch*.79, depth=.036)


def _retail(root, p, x, y, pitch, names, depth, *, west=True, marquee=False):
    """Storefronts, a metal-faced cornice and upper showroom lights."""
    scope = root.child((x, y, 0.), pi/2 if west else -pi/2)
    span = pitch*len(names)
    h = 11.14 if marquee else 9.26
    scope.box((0., .5*(depth+2.8), .5*(h+.15)), (span, depth-2.8, h-.15), p["granite"])
    scope.box((0., 1.385, .5*(h+5.22)), (span, 2.864, h-5.22), p["iron"])
    scope.box((0., .5*depth-.26, h+.152), (span+.33, depth+.88, .304), p["alloy"])
    for i, name in enumerate(names):
        u = (i+.5)*pitch-.5*span
        bay = scope.child((u, 0., 0.))
        _shop(bay, p, pitch, i, name, ("navy", "green", "iron", "red", "bronze")[i % 5])
        for j in range(4):
            dx = (j-1.5)*pitch/4
            _pane(bay, dx, -.097, 5.698, pitch/4-.044, 3.02, p["slate"][(i+j//2)%4])
            bay.box((dx-pitch/8, -.129, 7.213), (.056, .187, 3.163), p["alloy"])
        bay.box((0., -.614, 5.376), (pitch-.025, 1.48, .262), p["concrete"])
        bay.box((0., -1.371, 5.485), (pitch-.034, .097, .128), p["cap"])
        bay.box((0., -.212, 8.88), (pitch-.034, .519, .304), p["alloy"])
        # Tapered brackets cast short, separate shadows beneath the gallery.
        for j in (-1., 1.):
            q = j*pitch*.25
            bay.beam((q, -.285, 5.11), (q, -1.189, 5.349), .094, .149, p["iron"])
            bay.box((q, -.591, 5.584), (.062, .934, .172), p["cap"])
        if marquee:
            bay.box((0., -.143, 9.96), (pitch-.03, .238, 1.863), p["green"])
            for z in (9.097, 10.837):
                bay.box((0., -.282, z), (pitch-.033, .072, .043), p["gold"])
    if marquee:
        for j, title in ((-.256, "中关村电子商城"), (.249, "数码  ·  智能  ·  创新")):
            scope.text_3d(title, (j*span, -.282, 9.953), 1.09,
                          p["gold"], max_width=span*.403, depth=.068)
    # Thin return signs are visible in perspective looking down the avenue.
    for i in range(2, len(names), 4):
        u = (i+.04)*pitch-.5*span
        blade = scope.child((u, -1.071, 0.), pi/2 if west else -pi/2)
        blade.box((0., 0., 4.122), (1.248, .16, 1.856), p["iron"])
        blade.box((0., -.083, 4.122), (1.164, .043, 1.718),
                  p["navy" if i % 3 else "red"])
        for j, glyph in enumerate(names[i][:2]):
            blade.text_3d(glyph, (0., -.115, 4.497-j*.75), .516,
                          p["opal"], max_width=.805, depth=.024)
        for z in (3.61, 4.63):
            scope.box((u, -.238, z), (.084, .553, .066), p["iron"])
    # Return the cladding around the ends where the street turns.
    for end in (-1, 1):
        endwall = scope.child((end*span*.5, depth*.5, 0.), end*pi/2)
        endwall.box((0., -.015, h*.5+.075), (depth, .184, h-.15), p["concrete"])
        for k in range(2):
            z = .685+4.772*k
            _pane(endwall, 0., -.153, z, depth-2.336, 3.263, p["slate"][k+1])
            for j in range(1, round(depth/2)):
                endwall.box(((j/round(depth/2)-.5)*depth, -.172, z+1.635),
                            (.093, .162, 3.27), p["cap"])
        endwall.box((0., -.194, 4.829), (depth+.117, .344, .257), p["alloy"])
    return h+.304


def _southwest(root, p):
    """A recessed glass atrium under a broad hood and a bowed ribbed fascia."""
    wall = root.child((-34., -141., 0.), pi/2)
    wall.box((0., 19.62, 14.475), (64., 33.88, 28.65), p["iron"])
    wall.box((.0, 1.84, 5.257), (63.78, 2.38, 10.213), p["deep"])
    # A transparent north light with a projecting roof and a bronze end blade.
    atrium = wall.child((32., 18.6, .15), pi/2)
    atrium.box((0., -2.5, 24.963), (37.54, 10.644, .782), p["iron"])
    atrium.box((0., -7.847, 24.981), (37.63, .098, .648), p["cap"])
    atrium.box((0., -.171, 11.733), (31.01, .49, 23.466), p["deep"])
    for i in range(17):
        xx = (i-8)*1.855
        for k in range(6):
            _pane(atrium, xx, -.48, .19+k*3.838, 1.8, 3.801,
                  p["jade"][(i//4+k//3)%4])
        atrium.box((xx-.926, -.508, 11.78), (.064, .19, 23.51), p["iron"])
    for sx in (-1, 1):
        atrium.box((sx*15.957, -.447, 12.342), (.472, 1.148, 24.684), p["alloy"])
    atrium.box((0., -.62, .339), (32., .377, .678), p["granite"])
    # Build an actual curving apron by lofting the upper and lower returns.
    xs = [-32.+2.*i for i in range(33)]
    toe = [6.72+1.07*sin((x+8.)*.103)-.38*sin(x*.188) for x in xs]
    crown = [29.15+1.19*sin(x*.084+.73) for x in xs]
    for i in range(32):
        a, b = xs[i:i+2]
        lo, hi = toe[i:i+2]
        ta, tb = crown[i:i+2]
        wall.quad((a, -.134, lo), (b, -.134, hi), (b, -.134, tb),
                  (a, -.134, ta), p["iron"])
        wall.quad((a, -.134, ta), (b, -.134, tb), (b, 3., tb),
                  (a, 3., ta), p["alloy"])
        wall.quad((a, -.134, lo), (a, .89, lo), (b, .89, hi),
                  (b, -.134, hi), p["soffit"])
        for dz, d, thick, mat in ((.12, -.22, .27, "alloy"), (.47, -.19, .082, "cap"),
                                  (1.41, -.193, .14, "cap")):
            wall.beam((a, d, lo+dz), (b, d, hi+dz), .129, thick, p[mat])
        if i % 3 == 1:
            wall.box((a, .852, lo*.5+.09), (.536, .852, lo-.12), p["concrete"])
        if i < 4 or i >= 26:
            for j in range(43):
                z = 9.14+j*.433
                wall.box((a+1., -.218, z), (1.978, .21, .062), p["iron"])
    # Lined returns close the ends of the folded apron before it meets the atrium.
    for j in (0, -1):
        x, lo, hi = xs[j], toe[j], crown[j]
        wall.box((x+(.052 if j == 0 else -.052), 1.33, .5*(lo+hi)),
                 (.104, 2.91, hi-lo), p["iron"])
        for k in range(44):
            wall.box((x+(-.044 if j == 0 else .044), 1.32, 9.14+k*.433),
                     (.121, 2.87, .061), p["iron"])
    # Recessed screen and individually framed metal cassettes.
    for j in range(22):
        x = -23.+2.*j
        wall.box((x, -.221, 17.32), (1.966, .11, 14.015),
                 p["slate"][0] if j >= 12 else p["concrete"])
        if j>=12:
            for dx in (-.731, -.243, .243, .731):
                wall.box((x+dx, -.312, 17.301), (.081, .247, 13.977), p["iron"])
    for z in (10.187, 24.446):
        wall.box((-2., -.328, z), (44.415, .657, .276), p["alloy"])
    for x in (-24., 0., 20.):
        wall.box((x, -.309, 17.326), (.275, .579, 14.08), p["cap"])
    wall.text_3d("鼎好", (-12., -.281, 17.53), 3.065, p["iron"], depth=.124)
    wall.text_3d("中关村", (-12., -.281, 14.304), 1.094, p["iron"], depth=.094)


def build_blocks(ir, root):
    """Assemble the avenue in the caller's transform. No absolute tile offsets."""
    p = _palette(ir)
    # Leave the covered bridge and both approach stairs free.
    z = _retail(root, p, -31.6, -50., 8.4, (
        "办公设备", "电脑维修", "数码影像", "书店", "手机配件",
        "中关村", "咖啡", "影像器材", "通信", "科技服务"), 41., marquee=True)
    _office(root, p, -51.2, -28., 32., 31., 10, "slate", base=z, seed=5)
    _office(root, p, -53.5, -69., 34., 36., 14, "ocean", base=z, seed=8)
    z = _retail(root, p, -31., 24., 8., ("果饮", "图文", "零售", "药房"), 33.)
    _office(root, p, -46.6, 24., 26., 27., 9, "jade", base=z, seed=7)
    _retail(root, p, 34.5, -19., 9., (
        "文具", "便利店", "快印", "图书", "餐饮", "配件", "相机",
        "维修", "眼镜", "面馆", "超市", "药店", "花店"), 25., west=False)
    # The pale eastern slab, then a recessed dark ribbon and a taller return.
    _office(root, p, 52., -103.6, 36., 39., 11, "slate", stone="sand", seed=3)
    _office(root, p, 56., -147., 40., 38., 8, "jade", seed=6)
    _office(root, p, 51., -189., 34., 35., 15, "ocean", stone="ivory", seed=2)
    _office(root, p, 58., -228., 38., 32., 7, "slate", stone="concrete", seed=4)
    _southwest(root, p)
    _office(root, p, -52., -198., 35., 36., 17, "ocean", seed=14)
    _office(root, p, -48., -237., 28., 31., 11, "slate", seed=16)
    # Stepped and offset background masses, with narrower joints at distance.
    for j, (x, y, width, depth, count, skin, stone) in enumerate((
        (-90., -117., 31., 41., 16, "jade", None),
        (-92., -161., 31., 36., 15, "ocean", None),
        (98., -106., 34., 34., 15, "slate", "ivory"),
        (102., -156., 34., 44., 18, "ocean", None),
        (55., -276., 39., 47., 10, "slate", "sand"),
        (-57., -282., 34., 44., 14, "jade", None),
        (68., -335., 62., 47., 8, "ocean", "concrete"),
        (-61., -336., 49., 48., 9, "slate", "ivory"),
        (-112., -291., 43., 33., 17, "slate", None),
        (113., -254., 42., 46., 12, "jade", "ivory"),
        # Beyond the next junction the avenue narrows in perspective.
        # Offset the two frontages by a bay and leave the full road clear.
        (-56., -410., 49., 39., 11, "slate", "sand"),
        (65., -416., 60., 46., 6, "jade", "concrete"),
        (-68., -470., 73., 43., 6, "ocean", "concrete"),
        (56., -471., 43., 40., 14, "ocean", None),
        (-45., -526., 37., 39., 15, "jade", None),
        (55., -522., 43., 41., 8, "slate", "ivory"),
        # The avenue turns behind a low cross-street frontage. Three
        # separate depths close the horizon from both camera positions.
        (-72., -575., 52., 44., 10, "ocean", "ivory"),
        (2., -585., 70., 42., 5, "slate", "sand"),
        (69., -581., 49., 48., 12, "slate", None),
        (-41., -641., 42., 51., 17, "ocean", None),
        (-1., -634., 29., 41., 8, "jade", "concrete"),
        (40., -643., 39., 44., 11, "slate", "ivory"),
    )):
        _office(root, p, x, y, width, depth, count, skin, stone=stone, coarse=True,
                seed=j+20)
