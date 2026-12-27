"""Static Beijing street assets for DistrictIR, in metres.

Public builders face local +X and accept the ground contact as their origin.
The original ZGC lofts use -Y forward, and the compatibility entry points
keep that convention so existing transforms and material indices are unchanged.
"""

from math import cos, pi, sin, sqrt, tau


def palette(ir, prefix="ZGC_T_"):
    palette = {}
    for name, rgb, rough, metal, kind in (
        # Automotive clearcoat paints (avoiding pure black/white)
        ("bone", "eae7de", 0.27, 0.12, "paint"),
        ("pearl", "e4e6e8", 0.25, 0.16, "paint"),
        ("sun", "eab023", 0.28, 0.15, "paint"),
        ("honey", "d68f1a", 0.32, 0.14, "paint"),
        ("maroon", "862128", 0.27, 0.18, "paint"),
        ("red", "a63136", 0.26, 0.20, "paint"),
        ("navy_bus", "264f7d", 0.29, 0.22, "paint"),
        ("blue", "336682", 0.29, 0.32, "paint"),
        ("silver_warm", "b9b8b0", 0.27, 0.46, "paint"),
        ("champagne", "aba89e", 0.29, 0.50, "paint"),
        ("slate", "435664", 0.26, 0.44, "paint"),
        ("charcoal_car", "2d343c", 0.27, 0.38, "paint"),
        # Metals, rubber, trims, lamps
        ("bright", "bcc5cb", 0.21, 0.76, "metal"),
        ("alloy", "7c8287", 0.35, 0.68, "metal"),
        ("rubber", "202225", 0.78, 0.02, "plain"),
        ("liner", "1a1f26", 0.46, 0.06, "plain"),
        ("cabin", "232931", 0.68, 0.03, "plain"),
        ("bellow", "282c32", 0.68, 0.04, "plain"),
        ("bellow_groove", "1b1e23", 0.78, 0.02, "plain"),
        ("ash", "47494d", 0.56, 0.16, "plain"),
        ("tail", "bf2722", 0.19, 0.12, "plain"),
        ("amber", "e07622", 0.22, 0.16, "plain"),
        ("lamp", "d6e0e2", 0.14, 0.40, "plain"),
        ("plate", "274d88", 0.34, 0.14, "paint"),
        ("plate_yel", "d89c21", 0.35, 0.12, "paint"),
        ("seat", "345863", 0.64, 0.04, "plain"),
        # Pedestrian skin, hair, clothing & soft-pink/lavender umbrella
        ("skin", "bf8867", 0.63, 0.0, "plain"),
        ("hair", "2a2220", 0.58, 0.0, "plain"),
        ("ink", "232a37", 0.80, 0.0, "plain"),
        ("cotton", "d4d2cc", 0.82, 0.0, "plain"),
        ("sky_shirt", "bacad6", 0.79, 0.0, "plain"),
        ("sage", "647d72", 0.77, 0.0, "plain"),
        ("olive", "747238", 0.78, 0.0, "plain"),
        ("clay", "95493d", 0.73, 0.0, "plain"),
        ("denim", "3d495b", 0.80, 0.0, "plain"),
        ("sand", "a98668", 0.75, 0.0, "plain"),
        ("sole", "2b2d31", 0.76, 0.0, "plain"),
        ("lavender_umb", "caaCC7", 0.60, 0.02, "plain"),
        ("lavender_in", "987f96", 0.72, 0.0, "plain"),
    ):
        palette[name] = ir.mat(
            prefix + name, "#" + rgb.lower(), kind=kind, rough=rough, metal=metal
        )
    palette["glass"] = ir.mat(prefix + "glass", "#243943", kind="glass", rough=0.085, metal=0.08)
    palette["windshield"] = ir.mat(
        prefix + "windshield", "#2a414c", kind="glass", rough=0.072, metal=0.08
    )
    palette["display"] = ir.mat(prefix + "display", "#ff9e36", rough=0.35, emit=0.88)
    palette["drl"] = ir.mat(prefix + "drl", "#e8ece6", rough=0.22, emit=0.45)
    palette["tail_led"] = ir.mat(prefix + "tail_led", "#cc2922", rough=0.24, emit=0.38)
    return palette


def _shell(b, mat, rows, corners=4):
    """Lofted rounded-plan sections: (z, half_width, front_y, rear_y, corner_r)."""
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, w, front, rear, r) in enumerate(rows):
        rc = min(r, max(0.005, w - 0.005), max(0.005, 0.5 * (rear - front) - 0.005))
        for j, (x, y) in enumerate((
            (w - rc, rear - rc),
            (rc - w, rear - rc),
            (rc - w, front + rc),
            (w - rc, front + rc),
        )):
            for k in range(corners + 1):
                phi = (j + k / corners) * pi * 0.5
                points.append((x + rc * cos(phi), y + rc * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    b.mesh(points, faces, mat, smooth=smooth + [False, False])


def _wheels(b, m, axles, w, r, bus):
    """Grounded tire with compressed Z=0.000m contact patch, rim, hub & lug nuts."""
    n_base = 32 if bus else 24
    angles = sorted([tau * i / n_base for i in range(n_base)] + [1.5 * pi - 0.125, 1.5 * pi + 0.125])
    n = len(angles)
    depth = 0.252 if bus else 0.208
    for y in axles:
        for d in (-1, 1):
            outside = w - 0.028

            def pt(a, rho, recess):
                return d * (outside - recess), y + rho * cos(a), max(0.0, r - 0.005 + rho * sin(a))

            def band(mat, profile):
                points = [pt(a, r * rr, gap * depth) for rr, gap in profile for a in angles]
                faces = []
                for j in range(len(profile) - 1):
                    for k in range(n):
                        a = j * n + k
                        c = j * n + (k + 1) % n
                        f = (a, c, c + n, a + n)
                        faces.append(f if d > 0 else f[::-1])
                b.mesh(points, faces, mat, smooth=True)

            band(
                m["rubber"],
                (
                    (0.63, 1.0),
                    (0.88, 1.04),
                    (0.975, 0.93),
                    (1.0, 0.80),
                    (1.0, 0.21),
                    (0.977, 0.10),
                    (0.896, 0.018),
                    (0.76, 0.0),
                    (0.646, 0.024),
                ),
            )
            band(m["bright"], ((0.65, 0.04), (0.62, 0.008), (0.586, 0.008), (0.55, 0.068)))
            b.cylinder(pt(0.0, 0.0, depth), pt(0.0, 0.0, 0.015), r * 0.561, m["alloy"], n)
            b.cylinder(
                pt(0.0, 0.0, 0.016), pt(0.0, 0.0, -0.009), r * 0.257, m["bright"], 16, r2=r * 0.206
            )
            spokes = 10 if bus else 6
            for i in range(spokes):
                a = i * tau / spokes + 0.23 * y
                b.cylinder(pt(a, r * 0.426, 0.016), pt(a, r * 0.426, 0.011), r * 0.081, m["liner"], 7)
                if bus:
                    b.cylinder(pt(a, r * 0.17, -0.008), pt(a, r * 0.17, -0.016), 0.014, m["alloy"], 6)
                else:
                    b.beam(
                        pt(a + 0.29, r * 0.22, 0.002),
                        pt(a + 0.36, r * 0.60, 0.006),
                        0.038,
                        0.023,
                        m["bright"],
                    )


def _skirt(b, m, lower_mat, waist_mat, ends, w, axles, r, height, bus, split_z=0.72, arch=None):
    """Continuous outer body skin around open wheel wells with two-tone lower/waist split."""
    front, rear = ends
    cut = r + 0.048
    bottom = 0.246 if bus else 0.154
    knots = [front, front + 0.038, front + 0.118, front + 0.21, rear - 0.21, rear - 0.118, rear - 0.038, rear]
    for y in axles:
        knots.extend(y + cut * cos(pi * j / 20.0) for j in range(21))
        knots.extend((y - cut - 0.015, y + cut + 0.015))
    stations = sorted(knots)
    inset = 0.316 if bus else 0.246
    # Dark inner wheelhouse / chassis underbody box
    b.box(
        (0.0, (front + rear) * 0.5, 0.5 * (bottom + height)),
        (2.0 * (w - inset), rear - front - 0.01, height - bottom),
        m["liner"],
    )
    for d in (-1, 1):
        verts, faces, f_mats = [], [], []
        for i, y in enumerate(stations):
            distance = min(abs(y - v) for v in axles) if axles else 99.0
            z = r - 0.005 + sqrt(max(0.0, cut * cut - distance ** 2)) if distance <= cut + 0.0001 else bottom
            z_mid = min(height - 0.035, max(z + 0.048, split_z))
            taper = max(0.0, 1.0 - min(max(0.0, y - front), max(0.0, rear - y)) / 0.211) ** 2.84
            outer = w - 0.159 * taper
            verts.extend(
                (d * x, y, h)
                for x, h in (
                    (w - inset - 0.008, z),
                    (outer - 0.039, z),
                    (outer - 0.012, z + 0.015),
                    (outer, z + 0.043),
                    (outer, z_mid),
                    (outer, height - 0.020),
                    (outer - 0.011, height),
                )
            )
            if i:
                for j in range(6):
                    k = (i - 1) * 7 + j
                    face = (k, k + 7, k + 8, k + 1)
                    faces.append(face if d > 0 else face[::-1])
                    f_mats.append(lower_mat if j < 4 else waist_mat)
        b.mesh(verts, faces, f_mats, smooth=True)
        for axle in axles:
            edge = [
                (d * (w - 0.007), axle + cut * cos(j * pi / 20.0), r - 0.005 + cut * sin(j * pi / 20.0))
                for j in range(21)
            ]
            for a, c in zip(edge, edge[1:]):
                rim = arch if arch is not None else (m["ash"] if bus else lower_mat)
                b.cylinder(a, c, 0.016 if bus else 0.011, rim, 6)
            if axle + cut + 0.04 < rear:
                b.box((d * (w - 0.14), axle + cut + 0.018, bottom + 0.023), (0.219, 0.032, 0.208), m["rubber"])
    _wheels(b, m, axles, w, r, bus)


def _display(b, m, y, z, d, pattern, width=1.68):
    """Recessed destination LED housing with amber 7-segment route digits."""
    b.box((0.0, y - d * 0.058, z + 0.045), (width + 0.14, 0.14, 0.30), m["liner"])
    b.box((0.0, y, z), (width, 0.044, 0.256), m["liner"])
    count = len(pattern)
    for j, bits in enumerate(pattern):
        cx = (j - 0.5 * (count - 1)) * 0.142
        for i, (x, h) in enumerate((
            (0.0, 1.0),
            (1.0, 0.5),
            (1.0, -0.5),
            (0.0, -1.0),
            (-1.0, -0.5),
            (-1.0, 0.5),
            (0.0, 0.0),
        )):
            if bits & (1 << i):
                dims = (0.080, 0.009, 0.018) if x == 0.0 else (0.018, 0.009, 0.066)
                b.box((cx + x * 0.043, y + d * 0.025, z + h * 0.084), dims, m["display"])


def _bus_front_face(b, m, front_y, lower_mat, mask_mat, crown_mat, pattern):
    """Detailed front fascia, headlamps, wipers, cab dashboard & transit mirrors."""
    # Front bumper skirt & chin spoiler
    b.box((0.0, front_y + 0.042, 0.395), (2.26, 0.115, 0.22), lower_mat)
    b.box((0.0, front_y - 0.018, 0.515), (2.28, 0.058, 0.046), m["alloy"])
    # Front mask panel below windshield (Z = 0.54..1.25m)
    b.box((0.0, front_y + 0.030, 0.89), (2.24, 0.095, 0.68), mask_mat)
    b.box((0.0, front_y - 0.022, 0.78), (1.16, 0.032, 0.26), m["liner"])
    for k in range(3):
        b.box((0.0, front_y - 0.036, 0.70 + k * 0.075), (1.06 - k * 0.06, 0.014, 0.018), m["bright"])
    # Blue commercial/bus front registration plate
    b.box((0.0, front_y - 0.028, 0.48), (0.46, 0.028, 0.145), m["plate"])
    b.box((0.0, front_y - 0.043, 0.48), (0.36, 0.008, 0.042), m["bone"])
    # Driver cab dashboard & steering wheel behind windshield
    b.box((0.48, front_y + 0.52, 1.16), (0.98, 0.62, 0.42), m["cabin"])
    b.box((-0.44, front_y + 0.54, 1.02), (0.84, 0.52, 0.32), m["cabin"])
    b.cylinder((0.56, front_y + 0.66, 1.32), (0.56, front_y + 0.78, 1.48), 0.028, m["liner"], 8)
    b.cylinder((0.56, front_y + 0.78, 1.48), (0.56, front_y + 0.81, 1.50), 0.21, m["liner"], 14)
    # Farebox stanchion near front entry
    b.box((-0.62, front_y + 0.92, 0.86), (0.24, 0.26, 0.88), m["alloy"])
    for d in (-1, 1):
        # Dual headlamp & amber turn-signal housings
        b.box((d * 0.86, front_y - 0.014, 0.72), (0.44, 0.072, 0.24), m["liner"])
        for i in range(2):
            lx = d * (0.76 + 0.16 * i)
            b.cylinder((lx, front_y - 0.040, 0.73), (lx, front_y - 0.062, 0.73), 0.068, m["lamp"], 12)
        b.box((d * 1.02, front_y - 0.032, 0.81), (0.09, 0.026, 0.065), m["amber"])
        b.box((d * 0.85, front_y - 0.036, 0.625), (0.34, 0.016, 0.024), m["drl"])
        # Pantograph windshield wipers
        b.beam((d * 0.72, front_y - 0.042, 1.29), (d * 0.46, front_y - 0.056, 1.75), 0.022, 0.030, m["liner"])
        b.beam((d * 0.12, front_y - 0.056, 1.69), (d * 0.88, front_y - 0.050, 1.83), 0.032, 0.022, m["liner"])
        # Cantilevered transit mirrors
        b.cylinder((d * 1.11, front_y + 0.38, 2.63), (d * 1.43, front_y - 0.30, 2.72), 0.030, m["liner"], 8)
        b.cylinder((d * 1.15, front_y + 0.22, 2.26), (d * 1.41, front_y - 0.28, 2.30), 0.022, m["liner"], 6)
        b.box((d * 1.42, front_y - 0.285, 2.49), (0.142, 0.175, 0.48), m["liner"])
        b.box((d * 1.42, front_y - 0.192, 2.49), (0.124, 0.012, 0.42), m["alloy"])
    # Upper destination header brow
    b.box((0.0, front_y + 0.055, 2.98), (2.22, 0.12, 0.22), crown_mat)
    _display(b, m, front_y + 0.012, 2.72, -1, pattern)


def _bus_rear_face(b, m, rear_y, lower_mat, waist_mat, crown_mat, pattern):
    """Detailed rear engine bulkhead, cooling grille, vertical tail-lamps & route box."""
    # Rear lower bumper in fleet skirt colour (e.g. transit blue on yellow Beijing buses!)
    b.box((0.0, rear_y - 0.020, 0.41), (2.34, 0.13, 0.25), lower_mat)
    b.box((0.0, rear_y + 0.050, 0.53), (2.18, 0.028, 0.038), m["alloy"])
    # Yellow commercial bus rear license plate & dark recess
    b.box((0.0, rear_y + 0.048, 0.45), (0.54, 0.026, 0.18), m["liner"])
    b.box((0.0, rear_y + 0.064, 0.45), (0.45, 0.018, 0.145), m["plate_yel"])
    b.box((0.0, rear_y + 0.076, 0.45), (0.35, 0.008, 0.046), m["liner"])
    # Mid-rear engine access door & cooling louver grille
    b.box((0.0, rear_y + 0.024, 1.32), (2.24, 0.082, 1.16), waist_mat)
    b.box((0.0, rear_y + 0.046, 0.96), (1.58, 0.056, 0.42), m["liner"])
    for j in range(6):
        b.box((0.0, rear_y + 0.076, 0.79 + j * 0.064), (1.52, 0.024, 0.028), m["ash"])
    # High-mounted brake light bar & crown header
    b.box((0.0, rear_y - 0.032, 2.95), (2.18, 0.11, 0.24), crown_mat)
    b.box((0.0, rear_y + 0.032, 2.96), (0.68, 0.024, 0.042), m["tail_led"])
    for d in (-1, 1):
        b.box((d * 0.99, rear_y + 0.036, 1.21), (0.175, 0.056, 1.56), m["liner"])
        for j, k in enumerate(("tail_led", "amber", "lamp", "tail")):
            b.box((d * 0.99, rear_y + 0.072, 0.62 + j * 0.215), (0.132, 0.034, 0.172), m[k])
        # High corner marker lights
        b.box((d * 0.98, rear_y + 0.030, 2.94), (0.11, 0.024, 0.048), m["tail_led"])
    _display(b, m, rear_y + 0.010, 2.71, 1, pattern, width=1.42)


def _bus_interior_and_trim(b, m, front_y, rear_y, waist_mat, doors_y, has_engine_louvers=True):
    """Interior floor slab, passenger seats, yellow grab rails, pillars & curbside doors."""
    length = rear_y - front_y
    mid_y = 0.5 * (front_y + rear_y)
    # Continuous dark interior floor deck so glass never reveals bare road underneath
    b.box((0.0, mid_y, 0.37), (2.30, length - 0.34, 0.08), m["cabin"])
    b.box((0.0, mid_y, 2.92), (2.18, length - 0.48, 0.05), m["cabin"])
    n_pillars = max(4, int(round(length / 1.42)))
    for d in (-1, 1):
        # Crisp waist accent moulding and window-frame rails
        b.box((d * 1.248, mid_y, 1.19), (0.014, length - 0.34, 0.068), waist_mat)
        b.box((d * 1.243, mid_y, 1.29), (0.018, length - 0.35, 0.046), m["liner"])
        b.box((d * 1.230, mid_y, 2.58), (0.022, length - 0.48, 0.034), m["liner"])
        b.box((d * 1.224, mid_y, 2.87), (0.034, length - 0.50, 0.056), m["liner"])
        for i in range(n_pillars + 1):
            y = front_y + 0.22 + (length - 0.44) * i / n_pillars
            if d < 0 and any(abs(y - dy) < 0.58 for dy in doors_y):
                continue
            end_p = i in (0, n_pillars)
            b.beam(
                (d * 1.227, y, 1.275),
                (d * 1.209, y, 2.905),
                0.064 if end_p else 0.044,
                0.095 if end_p else 0.066,
                m["liner"],
            )
        # Amber side marker reflectors along lower body
        n_mark = max(3, int(round(length / 2.4)))
        for k in range(n_mark):
            ym = front_y + 0.58 + (length - 1.16) * k / max(1, n_mark - 1)
            b.box((d * 1.250, ym, 0.61), (0.010, 0.115, 0.048), m["amber"])
        # Passenger seats & bright yellow Beijing transit handrails
        y_cursor = front_y + 1.85
        idx = 0
        while y_cursor < rear_y - 0.72:
            if not (d < 0 and any(abs(y_cursor - dy) < 0.82 for dy in doors_y)):
                b.box((d * 0.89, y_cursor, 0.86), (0.44, 0.42, 0.12), m["seat"])
                b.box((d * 0.90, y_cursor + 0.16, 1.22), (0.42, 0.10, 0.56), m["seat"])
                if idx % 2 == 0:
                    b.cylinder((d * 0.66, y_cursor, 0.41), (d * 0.66, y_cursor, 2.84), 0.019, m["sun"], 7)
            y_cursor += 0.82
            idx += 1
        b.cylinder((d * 0.72, front_y + 0.38, 2.63), (d * 0.72, rear_y - 0.38, 2.63), 0.022, m["sun"], 7)
        if has_engine_louvers:
            b.box((d * 1.242, rear_y - 1.28, 1.84), (0.024, 0.98, 1.02), waist_mat)
            for j in range(7):
                b.box((d * 1.257, rear_y - 1.28, 1.56 + 0.074 * j), (0.022, 0.78, 0.034), m["ash"])
    # Double glazed curbside boarding doors on local -X (right side of travel direction)
    for dy in doors_y:
        b.box((-1.258, dy, 1.52), (0.028, 1.32, 2.40), m["liner"])
        for s in (-1, 1):
            b.box((-1.276, dy + 0.318 * s, 1.60), (0.018, 0.565, 1.92), m["glass"])
            b.box((-1.288, dy + 0.318 * s, 0.70), (0.011, 0.575, 0.080), waist_mat)
            b.box((-1.288, dy + 0.318 * s, 1.46), (0.011, 0.575, 0.044), m["bright"])
        b.box((-1.282, dy, 0.33), (0.060, 1.35, 0.082), m["alloy"])


def _bus(b, m, lower_mat, waist_mat, crown_mat, length, pattern):
    """12m low-floor Beijing city bus with 3-tier BPT livery and grounded axles."""
    h = length * 0.5
    w = 1.248
    axles = (-h + 2.55, h - 3.05)
    _skirt(b, m, lower_mat, waist_mat, (-h, h), w, axles, 0.495, 1.115, True, split_z=0.72)
    _shell(
        b,
        waist_mat,
        (
            (1.108, 1.235, -h + 0.008, h - 0.008, 0.19),
            (1.140, 1.247, -h - 0.006, h + 0.006, 0.19),
            (1.284, 1.248, -h - 0.024, h + 0.020, 0.186),
        ),
    )
    _shell(
        b,
        m["windshield"],
        (
            (1.279, 1.241, -h - 0.018, h + 0.014, 0.192),
            (1.830, 1.239, -h - 0.036, h + 0.012, 0.208),
            (2.620, 1.223, -h + 0.058, h - 0.016, 0.216),
            (2.915, 1.215, -h + 0.126, h - 0.052, 0.216),
        ),
    )
    _shell(
        b,
        crown_mat,
        (
            (2.878, 1.222, -h + 0.104, h - 0.035, 0.206),
            (2.986, 1.236, -h + 0.130, h - 0.066, 0.202),
            (3.070, 1.188, -h + 0.188, h - 0.110, 0.212),
            (3.116, 1.076, -h + 0.308, h - 0.224, 0.246),
        ),
    )
    # Roof AC / battery / CNG shroud pods
    _shell(
        b,
        m["bone"],
        (
            (3.108, 0.91, -2.35, 2.85, 0.16),
            (3.260, 0.84, -2.22, 2.72, 0.16),
            (3.298, 0.76, -2.02, 2.58, 0.17),
        ),
    )
    for vent in (-1.35, 0.15, 1.65):
        b.cylinder((0.0, vent, 3.290), (0.0, vent, 3.312), 0.43, m["ash"], 16)
        for k in range(-3, 4):
            b.box((0.0, vent + k * 0.098, 3.316), (0.80 - abs(k) * 0.06, 0.036, 0.012), m["alloy"])
    _bus_interior_and_trim(b, m, -h, h, waist_mat, (-h + 1.06, 0.18), has_engine_louvers=True)
    _bus_front_face(b, m, -h, lower_mat, waist_mat, crown_mat, pattern)
    _bus_rear_face(b, m, h, lower_mat, waist_mat, crown_mat, pattern)


def _accordion_bellow(b, m, y0, y1, bend_yaw=0.024, pleats=10):
    """Dark ribbed 3D accordion bellow joint (铰接风挡) with C1 curve into trailer."""
    steps = pleats * 2
    ds = (y1 - y0) / steps
    # Trace centerline stations from (0, y0) with tangent angle interpolating 0 -> bend_yaw
    stations = []
    cx, cy = 0.0, y0
    for s in range(steps + 1):
        th = bend_yaw * (s / steps)
        stations.append((cx, cy, th, s % 2 == 1))
        if s < steps:
            th_mid = bend_yaw * ((s + 0.5) / steps)
            cx -= ds * sin(th_mid)
            cy += ds * cos(th_mid)

    # Inverted-U portal profile in local (lx, lz) from bottom-right -> roof -> bottom-left
    corners = 4
    verts = []
    for cx_s, cy_s, th, is_ridge in stations:
        wx = 1.206 if is_ridge else 1.132
        zt = 3.048 if is_ridge else 2.976
        zb = 0.355 if is_ridge else 0.382
        rc = 0.165 if is_ridge else 0.145
        c, sn = cos(th), sin(th)
        prof = [(wx, zb), (wx, 1.65)]
        for k in range(corners + 1):
            phi = k * (pi * 0.5) / corners
            prof.append((wx - rc + rc * cos(phi), zt - rc + rc * sin(phi)))
        for k in range(corners + 1):
            phi = 0.5 * pi + k * (pi * 0.5) / corners
            prof.append((-wx + rc + rc * cos(phi), zt - rc + rc * sin(phi)))
        prof.extend(((-wx, 1.65), (-wx, zb)))
        for lx, lz in prof:
            verts.append((cx_s + c * lx, cy_s + sn * lx, lz))

    m_pts = len(verts) // (steps + 1)
    faces, f_mats, smooth = [], [], []
    for s in range(steps):
        mat_use = m["bellow"] if (s % 2 == 0) else m["bellow_groove"]
        for q in range(m_pts - 1):
            a = s * m_pts + q
            b_idx = (s + 1) * m_pts + q
            faces.append((a, b_idx, b_idx + 1, a + 1))
            f_mats.append(mat_use)
            smooth.append(False)
    b.mesh(verts, faces, f_mats, smooth=smooth)

    # Recessed dark clamping rings at each valley + turntable chassis bogie skirt underneath
    mid_cx, mid_cy, mid_th, _ = stations[steps // 2]
    g_scope = b.child((mid_cx, mid_cy, 0.0), mid_th)
    span = y1 - y0
    g_scope.box((0.0, 0.0, 0.34), (2.16, span + 0.06, 0.15), m["ash"])
    g_scope.box((0.0, 0.0, 1.64), (2.06, span + 0.04, 2.52), m["liner"])
    g_scope.cylinder((-0.96, 0.0, 0.30), (0.96, 0.0, 0.30), 0.11, m["liner"], 10)

    end_cx, end_cy, end_th, _ = stations[-1]
    return (end_cx, end_cy, 0.0), end_th


def _articulated_bus(b, m, pattern=(79, 109, 91)):
    """18m 3-axle Beijing articulated city bus in golden-yellow & warm-silver livery."""
    w = 1.250
    # 1. Front Coach (9.34 m: y in [-9.00, +0.34], axles at -6.42 and -0.88)
    f0, f1 = -9.00, 0.34
    _skirt(
        b,
        m,
        m["silver_warm"],
        m["sun"],
        (f0, f1),
        w,
        (-6.42, -0.88),
        0.495,
        1.118,
        True,
        split_z=0.70,
    )
    _shell(
        b,
        m["sun"],
        (
            (1.108, 1.238, f0 + 0.010, f1 - 0.005, 0.18),
            (1.142, 1.249, f0 - 0.006, f1, 0.18),
            (1.286, 1.250, f0 - 0.022, f1, 0.175),
        ),
    )
    _shell(
        b,
        m["windshield"],
        (
            (1.280, 1.242, f0 - 0.016, f1 - 0.01, 0.18),
            (1.840, 1.240, f0 - 0.035, f1 - 0.01, 0.195),
            (2.630, 1.224, f0 + 0.056, f1 - 0.01, 0.205),
            (2.920, 1.216, f0 + 0.124, f1 - 0.02, 0.205),
        ),
    )
    _shell(
        b,
        m["sun"],
        (
            (2.880, 1.224, f0 + 0.102, f1 - 0.01, 0.195),
            (2.990, 1.238, f0 + 0.128, f1 - 0.02, 0.192),
            (3.074, 1.190, f0 + 0.186, f1 - 0.04, 0.202),
            (3.120, 1.078, f0 + 0.304, f1 - 0.08, 0.232),
        ),
    )
    # Streamlined warm-silver/bone front roof CNG & AC fairing pod
    _shell(
        b,
        m["bone"],
        (
            (3.112, 0.92, -6.55, -0.45, 0.16),
            (3.275, 0.85, -6.38, -0.58, 0.16),
            (3.320, 0.77, -6.12, -0.75, 0.17),
        ),
    )
    for vent in (-5.10, -3.45, -1.80):
        b.cylinder((0.0, vent, 3.312), (0.0, vent, 3.334), 0.43, m["ash"], 16)
        for k in range(-3, 4):
            b.box((0.0, vent + k * 0.098, 3.338), (0.80 - abs(k) * 0.06, 0.036, 0.012), m["alloy"])
    # Warm-silver lower flank panel accent matching ZGC_detail_01
    for d in (-1, 1):
        b.box((d * 1.251, -3.65, 0.62), (0.010, 3.92, 0.38), m["silver_warm"])
    _bus_interior_and_trim(b, m, f0, f1, m["sun"], (-7.82, -3.55), has_engine_louvers=False)
    # Front coach face: golden-yellow header brow, warm-silver mask panel, yellow lower chin
    _bus_front_face(b, m, f0, m["sun"], m["silver_warm"], m["sun"], pattern)
    # End bulkhead collar meeting front of accordion bellow
    b.box((0.0, f1 - 0.03, 1.72), (2.38, 0.07, 2.72), m["liner"])

    # 2. Dark Ribbed Accordion Bellow Joint (铰接风挡: y in [+0.34, +1.68])
    trailer_origin, trailer_yaw = _accordion_bellow(b, m, 0.34, 1.68, bend_yaw=0.022, pleats=10)

    # 3. Rear Trailer (7.32 m: local y in [0.00, +7.32], 3rd axle at +3.82)
    tr = b.child(trailer_origin, trailer_yaw)
    t0, t1 = 0.00, 7.32
    _skirt(
        tr,
        m,
        m["silver_warm"],
        m["sun"],
        (t0, t1),
        w,
        (3.82,),
        0.495,
        1.118,
        True,
        split_z=0.70,
    )
    _shell(
        tr,
        m["sun"],
        (
            (1.108, 1.238, t0 + 0.005, t1 - 0.010, 0.18),
            (1.142, 1.249, t0, t1 + 0.006, 0.18),
            (1.286, 1.250, t0, t1 + 0.020, 0.175),
        ),
    )
    _shell(
        tr,
        m["glass"],
        (
            (1.280, 1.242, t0 + 0.01, t1 + 0.014, 0.18),
            (1.840, 1.240, t0 + 0.01, t1 + 0.012, 0.195),
            (2.630, 1.224, t0 + 0.01, t1 - 0.016, 0.205),
            (2.920, 1.216, t0 + 0.02, t1 - 0.052, 0.205),
        ),
    )
    _shell(
        tr,
        m["sun"],
        (
            (2.880, 1.224, t0 + 0.01, t1 - 0.035, 0.195),
            (2.990, 1.238, t0 + 0.02, t1 - 0.066, 0.192),
            (3.074, 1.190, t0 + 0.04, t1 - 0.110, 0.202),
            (3.120, 1.078, t0 + 0.08, t1 - 0.224, 0.232),
        ),
    )
    # Rear trailer roof AC pod
    _shell(
        tr,
        m["bone"],
        (
            (3.112, 0.89, 1.15, 5.45, 0.16),
            (3.262, 0.82, 1.30, 5.30, 0.16),
            (3.302, 0.74, 1.50, 5.12, 0.17),
        ),
    )
    for vent in (2.35, 4.05):
        tr.cylinder((0.0, vent, 3.294), (0.0, vent, 3.316), 0.42, m["ash"], 16)
    for d in (-1, 1):
        tr.box((d * 1.251, 1.82, 0.62), (0.010, 2.65, 0.38), m["silver_warm"])
    tr.box((0.0, t0 + 0.03, 1.72), (2.38, 0.07, 2.72), m["liner"])
    _bus_interior_and_trim(tr, m, t0, t1, m["sun"], (1.78,), has_engine_louvers=True)
    _bus_rear_face(tr, m, t1, m["navy_bus"], m["sun"], m["sun"], pattern)


def _saloon(b, m, paint, tall=False, *, taxi_gold=None, closeup=False):
    """Grounded sedan / SUV crossover with opaque interior cabin tub & clearcoat body."""
    w = 0.935 if tall else 0.905
    half = 2.35 if tall else 2.27
    h = 0.940 if tall else 0.842
    r = 0.352 if tall else 0.324
    fore = -1.405 if tall else -1.352
    back = 1.342 if tall else 1.316
    lower = taxi_gold if taxi_gold is not None else (m["liner"] if tall else paint)
    _skirt(b, m, lower, paint, (-half, half), w, (fore, back), r, h, False,
           split_z=.675 if taxi_gold is not None else (.25 if tall else .19),
           arch=m["rubber"] if closeup else None)
    _shell(
        b,
        paint,
        (
            (h - 0.047, w - 0.006, -half + 0.028, half - 0.023, 0.16),
            (h + 0.022, w - 0.020, -half + 0.149, half - 0.074, 0.204),
            (h + 0.079, w - 0.065, -1.307, half - 0.225, 0.195),
            (h + 0.093, w - 0.083, -1.140, 1.813, 0.17),
        ),
    )
    rear_top = 1.695 if tall else 0.948
    top = 1.685 if tall else 1.462
    # Opaque dark cabin floor, dashboard cowl, and rear parcel shelf inside glass
    b.box((0.0, 0.24, 0.54), (2.0 * (w - 0.18), 2.46, 0.44), m["cabin"])
    b.box((0.0, -0.84, h + 0.06), (2.0 * (w - 0.16), 0.54, 0.22), m["cabin"])
    b.box((0.0, 1.32, h + 0.05), (2.0 * (w - 0.17), 0.68, 0.18), m["cabin"])
    _shell(
        b,
        m["windshield"],
        (
            (h + 0.089, w - 0.088, -1.198, 1.811, 0.154),
            (top - 0.191, w - 0.132, -0.708, (rear_top + 1.811) * 0.5, 0.183),
            (top - 0.067, w - 0.192, -0.398, rear_top, 0.178),
        ),
    )
    _shell(
        b,
        paint,
        (
            (top - 0.087, w - 0.178, -0.433, rear_top + 0.025, 0.183),
            (top - 0.042, w - 0.196, -0.368, rear_top - 0.020, 0.189),
            (top - 0.009, w - 0.256, -0.298, rear_top - 0.126, 0.165),
            (top, w - 0.362, -0.219, rear_top - 0.229, 0.111),
        ),
    )
    for d in (-1, 1):
        waist = d * (w - 0.080)
        roof = d * (w - 0.187)
        if closeup:
            _window_surround(b, d, w, h, top, rear_top, paint, m["liner"])
        else:
            b.beam((waist, -1.152, h + 0.098), (roof, -0.429, top - 0.059), 0.081, 0.077, paint)
            b.beam((waist, 0.347, h + 0.088), (roof, 0.319, top - 0.062), 0.109, 0.068, m["liner"])
            b.beam((waist, 1.651, h + 0.094), (roof, rear_top - 0.063, top - 0.057), 0.128, 0.119, paint)
        b.beam((waist, -1.151, h + 0.089), (waist, 1.667, h + 0.089), 0.021, 0.017, m["bright"])
        if tall:
            b.beam((roof, -0.34, top + 0.016), (roof, rear_top - 0.14, top + 0.016), 0.032, 0.036, m["alloy"])
        b.beam((d * (w - 0.044), -0.98, h + 0.093), (d * (w + 0.103), -0.969, h + 0.177), 0.048, 0.047, m["liner"])
        b.cylinder(
            (d * (w - 0.016), -0.976, h + 0.186),
            (d * (w + 0.158), -0.994, h + 0.191),
            0.057,
            paint,
            10,
            0.046,
        )
        for y in (0.173, 1.103):
            b.box((d * w, y, h - 0.093), (0.023, 0.153, 0.027), m["bright"])
        b.box((d * (w - 0.021), 0.367, 0.5 * h + 0.092), (0.049, 0.012, h - 0.224), m["ash"])
        b.box((d * w, -0.04, 0.207), (0.024, 1.734, 0.045), lower)
        for y in (-0.076, 0.948):
            b.box((d * 0.394, y, h + 0.139), (0.398, 0.113, 0.381), m["ash"])
            b.box((d * 0.394, y - 0.017, h + 0.35), (0.228, 0.093, 0.144), m["liner"])
        for end, lamp in ((-1, "lamp"), (1, "tail")):
            z = h - 0.165 if end < 0 else h - 0.104
            b.beam(
                (d * 0.391, end * (half + 0.016), z),
                (d * (w - 0.17), end * (half + 0.014), z + 0.012),
                0.083,
                0.122,
                m[lamp],
            )
            b.beam(
                (d * (w - 0.17), end * (half + 0.014), z + 0.012),
                (d * (w - 0.013), end * (half - 0.133), z + 0.034),
                0.075,
                0.122,
                m[lamp],
            )
            b.beam(
                (d * (w - 0.013), end * (half - 0.133), z + 0.034),
                (d * w, end * (half - 0.399), z + 0.055),
                0.041,
                0.099,
                m[lamp],
            )
        b.box((d * 0.61, -half - 0.017, 0.352), (0.192, 0.064, 0.094), m["liner"])
        b.box((d * 0.602, -half - 0.051, 0.366), (0.144, 0.008, 0.034), m["drl"])
        b.box((0.0, d * (half + 0.027), 0.496), (0.465, 0.062, 0.154), m["plate"])
        if closeup:
            # Abstract broken strokes, deliberately no legible or real registration.
            for i in range(7):
                u = (i-3)*.052 + (.014 if i > 1 else 0.)
                b.box((u, d*(half+.061), .496), (.024, .012, .068), m["bone"])
                b.box((u, d*(half+.068), .51-.021*(i%3)), (.013, .005, .014), m["plate"])
        else:
            b.box((0.0, d * (half + 0.061), 0.496), (0.361, 0.013, 0.038), m["bone"])
    b.box((0.0, -half - 0.009, h - 0.211), (0.82, 0.048, 0.23), m["liner"])
    for k in range(4):
        b.box((0.0, -half - 0.036, h - 0.281 + k * 0.049), (0.80, 0.012, 0.014), m["bright"])
    b.box((0.0, -half - 0.014, 0.284), (1.08, 0.044, 0.106), m["liner"])
    b.box((0.0, half + 0.016, h - 0.121), (0.92, 0.046, 0.037), m["bright"])


def _umbrella_dome(b, m, grip_pos, scale):
    """Open soft-pink/lavender 10-rib dome umbrella matching ZGC_02_axis west pier."""
    gx, gy, gz = (u * scale for u in grip_pos)
    top_x, top_y = gx - 0.035 * scale, gy + 0.045 * scale
    top_z = 1.88 * scale
    # Curved J-handle and slender chrome shaft
    b.cylinder((gx, gy, gz - 0.07 * scale), (gx, gy, gz + 0.04 * scale), 0.013 * scale, m["ink"], 8)
    b.cylinder((gx, gy, gz + 0.03 * scale), (top_x, top_y, top_z), 0.0065 * scale, m["bright"], 8)
    b.cylinder((top_x, top_y, top_z), (top_x, top_y, top_z + 0.055 * scale), 0.009 * scale, m["bright"], 8, r2=0.003 * scale)

    n_ribs = 10
    rings_spec = (
        (0.014, 0.000),
        (0.195, -0.028),
        (0.365, -0.092),
        (0.505, -0.198),
    )
    outer_v, inner_v = [], []
    for rad, dz in rings_spec:
        rr = rad * scale
        zzo = top_z + dz * scale
        zzi = zzo - 0.005 * scale
        for k in range(n_ribs):
            phi = tau * k / n_ribs
            dx, dy = rr * cos(phi), rr * sin(phi)
            outer_v.append((top_x + dx, top_y + dy, zzo))
            inner_v.append((top_x + dx * 0.992, top_y + dy * 0.992, zzi))

    outer_f, inner_f = [], []
    for r_i in range(len(rings_spec) - 1):
        for k in range(n_ribs):
            kn = (k + 1) % n_ribs
            p0 = r_i * n_ribs + k
            p1 = (r_i + 1) * n_ribs + k
            p2 = (r_i + 1) * n_ribs + kn
            p3 = r_i * n_ribs + kn
            # Outward/upward normal for top fabric; downward/inward for shaded underside
            outer_f.append((p0, p1, p2, p3))
            inner_f.append((p0, p3, p2, p1))
    b.mesh(outer_v, outer_f, m["lavender_umb"], smooth=True)
    b.mesh(inner_v, inner_f, m["lavender_in"], smooth=False)

    # Radial umbrella ribs, stretcher struts and rim tips
    runner = (top_x, top_y, top_z - 0.24 * scale)
    b.cylinder((top_x, top_y, top_z - 0.26 * scale), (top_x, top_y, top_z - 0.22 * scale), 0.014 * scale, m["ink"], 8)
    for k in range(n_ribs):
        mid_pt = inner_v[2 * n_ribs + k]
        rim_pt = outer_v[3 * n_ribs + k]
        b.beam(runner, mid_pt, 0.005 * scale, 0.005 * scale, m["alloy"])
        b.beam((top_x, top_y, top_z - 0.008 * scale), rim_pt, 0.006 * scale, 0.005 * scale, m["ash"])
        b.cylinder(
            rim_pt,
            (rim_pt[0] + (rim_pt[0] - top_x) * 0.035, rim_pt[1] + (rim_pt[1] - top_y) * 0.035, rim_pt[2] - 0.01 * scale),
            0.005 * scale,
            m["bright"],
            6,
        )


def _passenger(b, m, index, scale, coat, umbrella=False, *, trousers=None, step=None, winter=False):
    """Grounded sidewalk pedestrian (Z_local=0.000m sole contact) with optional umbrella."""
    def link(a, z, r, s, cloth, n=8):
        b.cylinder(
            tuple(q * scale for q in a),
            tuple(q * scale for q in z),
            r * scale,
            cloth,
            n,
            r2=s * scale,
        )

    def shell(mat, rows):
        _shell(b, mat, [tuple(scale * u for u in row) for row in rows], 3)

    lead = 1 if index % 2 else -1
    trouser = m["cotton" if umbrella else ("denim" if index % 3 else "ink")]
    if trousers is not None:
        trouser = trousers
    shoe_mat = m["cotton" if index % 4 == 2 else ("ash" if index % 2 else "ink")]
    for d in (-1, 1):
        stride = 0.042 if umbrella else (0.052 + 0.022 * (index % 3))
        y = d * lead * (step if step is not None else stride)
        hip = (d * 0.089, 0.0, 0.871)
        knee = (d * 0.091, y * 0.51 - 0.050, 0.475)
        ankle = (d * 0.112, y, 0.092)
        link(hip, knee, 0.098, 0.074, trouser)
        link(knee, ankle, 0.077, 0.053, trouser)
        if step is not None:
            foot = b.child((scale * d * .112, scale * y, 0))
            _shoe(foot, m, scale, shoe_mat)
        else:
            # Two-layer shoe grounded flush at Z_local = 0.000 m (Z_world = +0.150 m)
            b.box(
                (scale * d * 0.112, scale * (y - 0.056), scale * 0.009),
                (scale * 0.118, scale * 0.256, scale * 0.018),
                m["sole"],
            )
            b.box(
                (scale * d * 0.112, scale * (y - 0.052), scale * 0.054),
                (scale * 0.112, scale * 0.244, scale * 0.072),
                shoe_mat,
            )
        shoulder = (d * 0.175, -0.024, 1.360)
        if umbrella and d == 1:
            elbow = (0.215, -0.145, 1.115)
            hand = (0.145, -0.275, 1.185)
            link(shoulder, elbow, 0.078, 0.054, coat)
            link(elbow, hand, 0.052, 0.036, m["skin"])
            _umbrella_dome(b, m, hand, scale)
            continue
        elbow = (d * 0.228, 0.024 if d == lead else -0.070, 1.108)
        phone = d == lead and (index % 5 in (1, 4))
        if step is not None and not phone:
            # Counter-swing the arm as the same-side foot swings back.
            elbow = (d * .231, -.025 - y * .68, 1.108)
        if phone:
            hand = (d * 0.082, -0.275, 1.275)
            b.box(
                tuple(scale * u for u in (hand[0], hand[1] - 0.01, hand[2] + 0.040)),
                (0.076, 0.016, 0.132),
                m["ink"],
            )
        else:
            hand = (d * 0.236, -0.045 if d == lead else -0.155, 0.855 + 0.014 * (index % 4))
            if step is not None:
                hand = (d * .235, -.104 - y * 1.57, .87 + .016 * (index % 4))
        link(shoulder, elbow, 0.082, 0.056, coat)
        link(elbow, hand, 0.053, 0.034, m["skin"] if index % 2 and not winter else coat)
        link(hand, (hand[0], hand[1] - 0.022, hand[2] - 0.075), 0.038, 0.031, m["skin"])

    shell(
        coat,
        (
            (0.778, 0.193, -0.126, 0.122, 0.08),
            (0.919, 0.173, -0.132, 0.112, 0.07),
            (1.197, 0.181, -0.167, 0.113, 0.096),
            (1.349, 0.217, -0.163, 0.094, 0.091),
            (1.408, 0.164, -0.117, 0.073, 0.081),
            (1.440, 0.077, -0.094, 0.037, 0.053),
        ),
    )
    link((0.0, -0.030, 1.380), (0.0, -0.055, 1.550), 0.056, 0.058, m["skin"])
    shell(
        m["skin"],
        (
            (1.482, 0.050, -0.157, -0.019, 0.041),
            (1.545, 0.088, -0.172, 0.038, 0.068),
            (1.637, 0.084, -0.161, 0.037, 0.073),
            (1.679, 0.058, -0.134, 0.006, 0.048),
        ),
    )
    shell(
        m["hair"],
        (
            (1.585, 0.095, -0.058, 0.056, 0.042),
            (1.643, 0.097, -0.175, 0.052, 0.074),
            (1.701, 0.083, -0.141, 0.024, 0.073),
            (1.724, 0.053, -0.114, 0.003, 0.051),
        ),
    )
    if not umbrella and index % 3 == 0:
        b.box((0.0, 0.152 * scale, 1.137 * scale), (0.278 * scale, 0.138 * scale, 0.386 * scale), m["ink"])
        for d in (-1, 1):
            link((d * 0.134, 0.178, 1.288), (d * 0.142, -0.052, 1.416), 0.018, 0.020, m["ink"])
            link((d * 0.142, -0.052, 1.416), (d * 0.134, -0.136, 1.292), 0.019, 0.016, m["ink"])
    elif umbrella or index % 4 == 1:
        # Compact shoulder tote bag
        b.box((-0.235 * scale, 0.02 * scale, 0.96 * scale), (0.085 * scale, 0.24 * scale, 0.23 * scale), m["sand"])
        link((-0.185, -0.04, 1.36), (-0.225, -0.06, 1.07), 0.012, 0.012, m["sand"])
        link((-0.185, 0.04, 1.36), (-0.225, 0.09, 1.07), 0.012, 0.012, m["sand"])


def _forward(scope):
    return scope.child((0., 0., 0.), pi / 2)


def bus(scope, m, lower, waist, crown, length=11.72, pattern=(109, 63, 111)):
    """Three-colour low-floor bus. The destination uses segment masks."""
    _bus(_forward(scope), m, lower, waist, crown, length, pattern)


def _window_surround(b, side, w, h, top, rear, paint, seal):
    """Follow the actual curved windscreen corners from cowl to canopy."""
    rings = ((h+.087, w-.088, -1.198, 1.811, .154),
             (top-.191, w-.132, -.708, (rear+1.811)*.5, .183),
             (top-.067, w-.192, -.398, rear, .178))
    for sign in (-1, 1):
        verts, faces = [], []
        for i, (z, half, front, back, r) in enumerate(rings):
            y = front if sign < 0 else back
            for j in range(5):
                a = (j + 1) * pi / 16
                verts.append((side*(half-r+(r+.007)*cos(a)), y+sign*((r+.007)*sin(a)-r), z))
                if i and j:
                    k = len(verts)-1
                    quad = (k-6, k-5, k, k-1)
                    faces.append(quad if side*sign > 0 else quad[::-1])
        b.mesh(verts, faces, paint, smooth=True)
        for j in (0, 4):
            for i in (j, j+5):
                b.cylinder(verts[i], verts[i+5], .009, seal, 6)
    mid = [(side*(half+.005), .333, z) for z, half, *_ in rings]
    for a, c in zip(mid, mid[1:]):
        b.beam(a, c, .091, .021, seal)


def car(scope, m, paint, *, tall=False, taxi_gold=None):
    """Saloon, crossover or two-tone cab with a separate roof light."""
    b = _forward(scope)
    _saloon(b, m, paint, tall, taxi_gold=taxi_gold, closeup=True)
    half, w = (2.35, .935) if tall else (2.27, .905)
    lower = taxi_gold if taxi_gold is not None else paint
    # Wrap the body colour around both ends under the lamp cutouts.
    for d in (-1, 1):
        end = b.child((0., d * half, 0.), pi if d > 0 else 0.)
        _shell(end, lower, (
            (.181, w - .158, -.004, .094, .035),
            (.265, w - .084, -.020, .109, .062),
            (.406, w - .032, -.026, .105, .060),
            (.566, w - .060, -.020, .102, .046),
            (.666, w - .133, -.006, .112, .034),
        ), 3)
        if d > 0:
            z = .836 if tall else .738
            end.box((0., -.035, .246), (1.26, .019, .06), m["liner"])
            end.box((0., -.029, .628), (.32, .025, .018), m["bright"])
            for side in (-1, 1):
                end.box((side * .615, -.026, .308), (.181, .016, .031), m["tail"])
                end.box((side*.558, -.06, z+.027), (.29, .012, .021), m["tail_led"])
                end.box((side*.49, -.061, z-.022), (.15, .011, .027), m["lamp"])
            if tall:
                end.box((0., -.014, .835), (.841, .036, .04), m["tail_led"])
        b.beam((d * w, -.85, .29), (d * w, -.822, .804), .008, .011, m["ash"])
    if taxi_gold is not None:
        dome = b.child((0, .077, 1.685 if tall else 1.462))
        _shell(dome, m["liner"], ((-.013, .345, -.127, .127, .062),
                                   (.019, .339, -.118, .118, .066)))
        _shell(dome, m["lamp"], ((.016, .322, -.098, .098, .043),
                                  (.108, .299, -.081, .081, .053),
                                  (.146, .245, -.055, .055, .041)))
        for sign in (-1, 1):
            dome.box((0, sign * .092, .058), (.234, .018, .076), m["plate"])


def _shoe(b, m, scale, upper):
    def sole(mat, rows):
        _shell(b, mat, [tuple(v * scale for v in row) for row in rows], 3)
    sole(m["sole"], ((0., .052, -.171, .061, .037),
                     (.023, .058, -.18, .065, .043)))
    sole(upper, ((.021, .057, -.179, .063, .04),
                 (.059, .054, -.161, .055, .046),
                 (.108, .050, -.062, .047, .036)))


def pedestrian(scope, m, coat, trousers, index=0, stride=.10, winter=False):
    """Grounded walker. Vary the lead foot, arm load, gait and stature by index."""
    b = _forward(scope)
    scale = (.968, 1.04, .932, 1.011, .993, 1.058, .948)[index % 7]
    _passenger(b, m, index, scale, coat, trousers=trousers, step=stride, winter=winter)
    if winter:
        # Scarf folded down over the collar, knit cap on alternate pedestrians.
        def cloth(mat, rows):
            _shell(b, mat, [tuple(v * scale for v in row) for row in rows], 3)
        cloth(m[("denim", "sand", "ink", "clay")[index % 4]], (
            (1.367, .116, -.152, .094, .081), (1.407, .142, -.170, .084, .077),
            (1.463, .126, -.152, .060, .070), (1.487, .106, -.115, .050, .065)))
        if index % 3 == 2:
            cloth(m["ink"], ((1.618, .103, -.166, .060, .091),
                             (1.670, .108, -.179, .066, .090),
                             (1.724, .092, -.153, .037, .081),
                             (1.757, .035, -.088, -.016, .028)))


def _cycle_wheel(b, m, y, radius, thickness, electric):
    # 20 segments include the vertical extrema and the ground contact.
    n = 20
    points, faces = [], []
    for j in range(8):
        phase = j * tau / 8
        x, r = thickness * sin(phase), radius - thickness * (1 - cos(phase))
        for i in range(n):
            a = i * tau / n
            points.append((x, y + r * cos(a), radius + r * sin(a)))
            c, d = j * n + i, j * n + (i + 1) % n
            faces.append((c, d, (d+n) % (8*n), (c+n) % (8*n)))
    b.mesh(points, faces, m["rubber"], smooth=True)
    hub = .076 if electric else .034
    b.cylinder((-.058, y, radius), (.058, y, radius), hub, m["alloy"], 10)
    spokes = 5 if electric else 10
    rim = radius - 1.9 * thickness

    def pt(a):
        return 0., y + rim * cos(a), radius + rim * sin(a)

    for i in range(n):
        b.cylinder(pt(i * tau / n), pt((i+1) * tau / n),
                   .018 if electric else .009, m["alloy"], 5, caps=False)
    for j in range(spokes):
        b.cylinder((.026 * (-1)**j, y, radius), pt(j * tau / spokes),
                   .025 if electric else .0035, m["bright"], 5, r2=.013 if electric else .003)


def _rider(b, m, coat, electric, summer, seat, grip, feet):
    """Rider limbs end at the saddle, handlebar and pedal coordinates."""
    sy, sz = seat
    body = b.child((0., sy, sz))
    lean = .082 if electric else .165
    _shell(body, coat, ((-.01, .156, -.127, .088, .074),
                         (.10, .184, -.168, .126, .090),
                         (.31, .159, -.157 - lean * .52, .107 - lean * .52, .088),
                         (.505, .206, -.137 - lean, .104 - lean, .088),
                         (.565, .155, -.124 - lean, .068 - lean, .073),
                         (.596, .077, -.105 - lean, .033 - lean, .054)))
    for d, foot in zip((-1, 1), feet):
        hip = (d * .088, sy, sz + .084)
        knee = (d * .156, foot[1] - .09, (foot[2] + sz) * .5 + .13)
        ankle = (foot[0], foot[1] + .057, foot[2] + .091)
        b.cylinder(hip, knee, .098, m["denim"], 9, .073)
        b.cylinder(knee, ankle, .076, m["denim"], 9, .047)
        _shoe(b.child((foot[0], ankle[1], foot[2])), m, 1., m["ink"])
        shoulder = (d * .166, sy - lean, sz + .48)
        elbow = (d * .237, sy - lean - .151, sz + .265)
        hand = (d * grip[0], grip[1], grip[2])
        b.cylinder(shoulder, elbow, .076, coat, 9, .054)
        b.cylinder(elbow, hand, .058, m["skin"] if summer else coat, 9, .035)
        b.cylinder((hand[0], hand[1]+.026, hand[2]), (hand[0], hand[1]-.05, hand[2]),
                   .042, m["skin" if summer else "ink"], 9, .033)
    head = body.child((0., -lean-.051, .564))
    head.cylinder((0., .036, -.022), (0., 0., .136), .054, m["skin"], 9)
    _shell(head, m["skin"], ((.080, .052, -.112, .021, .038),
                             (.169, .091, -.124, .069, .067),
                             (.251, .082, -.107, .063, .063)))
    _shell(head, m["hair"], ((.137, .087, -.018, .095, .049),
                             (.214, .096, -.122, .092, .076),
                             (.289, .058, -.064, .054, .054)))
    if summer:
        head.cylinder((0., -.017, .211), (0., -.017, .222), .177, m["cotton"], 18)
        head.cylinder((0., -.012, .218), (0., -.012, .308), .112, m["bone"], 16, .088)
    else:
        _shell(head, m["pearl" if electric else "slate"], (
            (.190, .104, -.136, .114, .094), (.222, .125, -.163, .124, .114),
            (.293, .091, -.119, .088, .081), (.321, .043, -.059, .025, .038)))


def cycle(scope, m, paint, *, electric=False, rider=None, summer=False, basket=True):
    """Step-through shared bicycle or seated e-bike, including parked variants."""
    b = _forward(scope)
    radius, thickness = (.236, .051) if electric else (.315, .023)
    seat = (.158, .733) if electric else (.145, .824)
    grip = (.249, -.321, .998) if electric else (.213, -.351, 1.034)
    seat_y, seat_z = seat
    for y in (.51, -.54):
        _cycle_wheel(b, m, y, radius, thickness, electric)
        for d in (-1, 1):
            axle = (d * (.069 if electric else .042), y, radius)
            if y > 0:
                b.cylinder(axle, (d*.043, 0., .31), .017, paint, 7)
                b.cylinder(axle, (d*.042, seat_y, seat_z-.065), .013, paint, 7)
            else:
                b.cylinder(axle, (d*.022, -.421, .713), .020, m["alloy"], 7)
    b.cylinder((0., -.421, .702), (0., grip[1], grip[2]), .021, m["alloy"], 9)
    b.cylinder((-grip[0], *grip[1:]), grip, .014, m["bright"], 9)
    for d in (-1, 1):
        b.cylinder((d*(grip[0]-.063), *grip[1:]), (d*(grip[0]+.057), *grip[1:]), .022, m["rubber"], 9)
    if electric:
        _shell(b, paint, ((.178, .155, -.285, .224, .055), (.251, .186, -.289, .254, .064),
                          (.263, .183, -.289, .255, .072)))
        _shell(b, paint, ((.21, .126, -.022, .237, .051), (.368, .14, -.018, .270, .052),
                          (.548, .159, -.008, .355, .102),
                          (.636, .165, -.074, .582, .093), (.676, .155, -.064, .582, .082)))
        _shell(b, m["cabin"], ((.672, .161, -.084, .526, .106), (.715, .157, -.063, .518, .116),
                               (.737, .126, -.039, .478, .096)))
        _shell(b, paint, ((.246, .148, -.286, -.208, .031), (.362, .154, -.31, -.211, .043),
                          (.478, .162, -.395, -.271, .056), (.595, .186, -.487, -.344, .051),
                          (.849, .177, -.476, -.341, .061), (.978, .123, -.457, -.317, .059)))
        b.cylinder((0., -.419, .896), (0., -.500, .896), .071, m["lamp"], 12, .063)
        b.box((0., .583, .592), (.193, .024, .047), m["tail"])
        feet = [(d * .107, -.128, .263) for d in (-1, 1)]
    else:
        b.cylinder((0., 0., .312), (0., -.421, .709), .039, paint, 8)
        b.cylinder((0., 0., .312), (0., seat_y, seat_z-.021), .027, paint, 8)
        _shell(b, m["cabin"], ((seat_z-.056, .067, .035, .211, .046),
                               (seat_z-.017, .094, .012, .253, .051), (seat_z, .089, .021, .243, .061)))
        feet = []
        for d in (-1, 1):
            pedal = (d * .128, d * .113, .318 + d * .096)
            b.cylinder((0., 0., .312), pedal, .015, m["alloy"], 7)
            b.box(pedal, (.109, .072, .022), m["ink"])
            feet.append((*pedal[:2], pedal[2]+.011))
        if basket:
            for z in (.721, .819, .916):
                b.box((0., -.72, z), (.339, .011, .012), m["liner"])
                for d in (-1, 1):
                    b.box((d*.164, -.577, z), (.012, .29, .011), m["liner"])
            for x in (-.164, -.08, 0, .08, .164):
                b.box((x, -.72, .816), (.009, .009, .20), m["liner"])
            b.box((0., -.571, .719), (.335, .325, .012), m["cabin"])
    if rider is not None:
        _rider(b, m, rider, electric, summer, seat, grip, feet)
    else:
        b.cylinder((-.04, .081, .311), (-.163, .197, .006), .009, m["ash"], 6)
