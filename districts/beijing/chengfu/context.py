"""Optional rear campus and Chengfu Road continuation. Never exported as a neighbouring cell."""
from math import pi
from random import Random


def build_context(ir, root):
    dark = ir.mat("CF_X_Dark", "#494d52", rough=.71)
    earth = ir.mat("CF_X_Lawn", "#586738", rough=.81)
    path = ir.mat("CF_X_Path", "#92918b", rough=.79)
    asphalt = ir.mat("CF_X_Asphalt", "#464a50", kind="asphalt", rough=.84)
    walls = [ir.mat("CF_X_Stone%d" % i, c, rough=.67) for i, c in enumerate(
        ("#777e84", "#b5b8b6", "#c8bdaf", "#65696b", "#a39888"))]
    glass = [ir.mat("CF_X_Glass%d" % i, c, kind="facade_glass", rough=.18, metal=.29)
             for i, c in enumerate(("#485968", "#73818a", "#506172", "#86909d"))]
    root.box((20,74.27,.01), (240,79.44,.28), path)
    root.box((242,74.27,.01), (204,79.44,.28), earth)
    root.box((242,4.175,-.09), (204,19.95,.18), asphalt)
    root.box((242,24.35,.01), (204,20.40,.28), path)
    root.box((242,-26.4,.01), (204,41.2,.28), path)
    for x in range(143,342,8):
        for y in (-2.24,4.45,7.7,10.90):
            root.box((x,y,.004),(3.6,.13,.008),walls[1])
    rng = Random(111)

    def wing(x, y, w, d, levels, stone, floor=3.57):
        z = levels*floor
        body = root.child((x,y,.15))
        body.box((0,0,z/2),(w,d,z),walls[stone])
        body.box((0,0,z+.12),(w+.36,d+.36,.24),dark)
        body.box((w*.1,0,z+.85),(w*.43,d*.55,1.26),walls[stone])
        for dx, dy, length, angle in ((-w/2,0,d,-pi/2),(0,-d/2,w,0),(w/2,0,d,pi/2)):
            side = body.child((dx,dy,0.),angle)
            count = max(3,round(length/2.9))
            pitch = (length-.72)/count
            for level in range(levels):
                h = level*floor
                side.box((0,-.068,h+.68),(length-.23,.22,.15),walls[0])
                for j in range(count):
                    center = (j+.5-count*.5)*pitch
                    width = pitch*(.84 if stone == 3 else .74)
                    a,b = center-.5*width,center+.5*width
                    side.quad((a,-.042,h+.75),(b,-.042,h+.75),
                              (b,-.042,h+floor-.44),(a,-.042,h+floor-.44),
                              glass[rng.choice((0,0,1,2,2,3))])

    # Secondary wings stand behind the closed north tile backs. Keep a clear alley
    # between the projected middle tower and the tall Sunshine Insurance return.
    for parcel in (
        (-55,57,63,24,6,1),(-5,53,20,24,5,2),(15,47,14,19,6,3),
        (28,45,9,19,8,3),(58,52,37,26,3,2),(106,58,45,21,4,4),
        (-27,91,44,33,8,1),(12,91,25,25,5,4),(72,91,54,24,4,1),
        (159,35,30,28,4,1),(202,44,42,37,7,0),(256,38,48,40,4,2),
        (170,-27,45,26,5,2),(235,-29,57,33,6,4),
        (317,43,42,47,6,0),(313,-28,43,30,4,2)):
        wing(*parcel)

    # Continue the same street section to the eastern edge without sealing
    # the carriageway behind a single building.
    from beijing_assets.foliage import summer_sophora
    leaves = [ir.mat("CF_X_Leaf%d"%i, c, "leaf", .76) for i,c in enumerate(
        ("#557633", "#67864a", "#476731", "#739048"))]
    for x in range(145, 339, 14):
        for y in (15.5, -7.1):
            summer_sophora(root.child((x+rng.uniform(-2,2), y, .15)), rng, dark, walls[0],
                           leaves, scale=rng.uniform(.82,1.14), distant=True)
