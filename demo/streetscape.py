"""Procedural stone, foliage, pots and loose objects for the Pingjiang pilot.
No pixels from the reference photographs are part of the meshes or materials.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.districts.gusu_assets.architecture import add_wupeng_boat
from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import generate_normal_from_height


def foliage_card(path, willow=False):
    rng = random.Random(144 + willow)
    im = Image.new("RGBA", (512, 512), (62, 85, 32, 0))
    pen = ImageDraw.Draw(im)

    def leaf(x, y, dx, dy, width, shade):
        L = math.hypot(dx, dy)
        u, v = -dy * width / L, dx * width / L
        pts = [
            (x, y),
            (x + dx * 0.3 + u * 0.8, y + dy * 0.3 + v * 0.8),
            (x + dx * 0.55 + u, y + dy * 0.55 + v),
            (x + dx * 0.79 + u * 0.55, y + dy * 0.79 + v * 0.55),
            (x + dx, y + dy),
            (x + dx * 0.58 - u * 0.88, y + dy * 0.58 - v * 0.88),
            (x + dx * 0.3 - u * 0.62, y + dy * 0.3 - v * 0.62),
        ]
        c = (int(shade * 0.78), shade, int(shade * 0.32), 255)
        pen.polygon(pts, fill=c)
        pen.line((x, y, x + 0.77 * dx, y + 0.77 * dy), fill=(shade, shade + 12, 42, 255), width=1)

    if willow:
        for j in range(9):
            x0 = 256 + rng.uniform(-9, 9)
            off = (j - 4) * 49
            size = rng.uniform(320, 471)
            bend = rng.uniform(-32, 32)

            def strand(t):
                return x0 + off * (1 - (1 - t) ** 4) + bend * math.sin(5 * t), 2 + size * t

            pen.line([strand(i / 40) for i in range(41)], fill=(86, 88, 36, 255), width=3)
            for i in range(37):
                t = (i + rng.random()) / 38
                x, y = strand(t)
                side = 1 if i % 2 else -1
                leaf(
                    x,
                    y,
                    side * rng.uniform(9, 31) + off * 0.2 * (1 - t) ** 4,
                    rng.uniform(23, 56),
                    rng.uniform(3, 7),
                    rng.randint(84, 174),
                )
    else:

        def twig(x, y, angle, size, depth):
            end = (x + math.cos(angle) * size, y + math.sin(angle) * size)
            pen.line((x, y, *end), fill=(81, 71, 34, 255), width=depth + 2)
            if depth > 0:
                for s in (-1, 0, 1):
                    twig(
                        *end, angle + s * rng.uniform(0.28, 0.88), size * rng.uniform(0.57, 0.78), depth - 1
                    )
            if depth < 2:
                for i in range(7):
                    t = rng.random()
                    a = angle + rng.uniform(-1.9, 1.9)
                    leaf(
                        x + (end[0] - x) * t,
                        y + (end[1] - y) * t,
                        math.cos(a) * rng.uniform(29, 57),
                        math.sin(a) * rng.uniform(28, 59),
                        rng.uniform(8, 18),
                        rng.randint(75, 154),
                    )

        twig(256, 510, -1.57, 137, 4)
    im.save(path)


def textures(scene, d):
    td = d / "textures"
    mats = scene["materials"]
    mats["boat_canopy_bamboo"].update(two_sided=True, base_color=[0.165, 0.168, 0.157])

    def tex(key, normal=False):
        scene["textures"].append(
            dict(id=key, path="textures/" + key + ".png", srgb=not normal, source="generated")
        )
        return td / (key + ".png")

    for key in ("willow_fronds", "garden_spray"):
        foliage_card(tex(key), key == "willow_fronds")
        mats[key] = dict(
            texture_id=key,
            masked=True,
            two_sided=True,
            roughness=0.78,
            emissive_color=[0.28, 0.39, 0.08],
            emissive_strength=0.065,
        )
    for name, rgb in [
        ("clay", [0.52, 0.25, 0.16]),
        ("cream", [0.93, 0.81, 0.61]),
        ("jade", [0.12, 0.35, 0.32]),
        ("bark", [0.235, 0.174, 0.12]),
        ("moss", [0.19, 0.26, 0.09]),
        ("soil", [0.14, 0.09, 0.045]),
        ("pink", [0.94, 0.33, 0.41]),
        ("gold", [0.86, 0.63, 0.16]),
        ("aged", [0.31, 0.3, 0.26]),
    ]:
        mats["demo_" + name] = dict(base_color=rgb, roughness=0.73)
    mats["demo_amber"] = dict(
        base_color=[1, 0.74, 0.49], emissive_color=[1, 0.69, 0.37], emissive_strength=4.5
    )
    mats["window_dark_glass"].update(
        base_color=[0.21, 0.235, 0.213],
        roughness=0.22,
        metallic=0.33,
        emissive_color=[0.50, 0.31, 0.16],
        emissive_strength=0.15,
    )
    mats["lantern_red"].update(emissive_color=[0.95, 0.16, 0.018], emissive_strength=0.65)
    rng = np.random.default_rng(710)
    S = 1024
    y, x = np.indices((S, S))

    def noise(nx, ny=None):
        return np.array(
            Image.fromarray(rng.normal(size=(ny or nx, nx)).astype("float32")).resize(
                (S, S), Image.Resampling.BICUBIC
            )
        )

    grain = noise(S)
    cloud = noise(16) * 0.52 + noise(42) * 0.33 + noise(112) * 0.18 + noise(324) * 0.16
    bark = noise(155, 13) + noise(48, 5) + noise(280, 49) * 0.8 + 0.8 * cloud
    bv = np.clip(57 + 12 * bark + grain * 7, 18, 145)
    Image.fromarray(np.uint8(np.stack([bv * 1.15, bv, bv * 0.86], axis=2))).save(tex("demo_bark_diff"))
    generate_normal_from_height(0.075 * bark, tex("demo_bark_n", True), strength=3.3)
    mats["demo_bark"].update(
        texture_id="demo_bark_diff", normal_texture_id="demo_bark_n", uv_scale=[1.0, 0.75]
    )
    for stone in ["stone_embankment", "stone_embankment_wet"]:
        mats[stone].update(uv_scale=[1.15, 1.01])
    from PIL import ImageFont

    font = ImageFont.truetype("C:/Windows/Fonts/simkai.ttf", 182)
    for i, chars in enumerate(("茶舍", "书坊", "苏绣", "评弹")):
        banner = Image.new("RGB", (256, 512), (220, 193, 144) if i % 2 == 0 else (65, 48, 36))
        pen = ImageDraw.Draw(banner)
        ink = (74, 36, 22) if i % 2 == 0 else (233, 201, 151)
        pen.rectangle((8, 8, 247, 503), outline=ink, width=4)
        for k, ch in enumerate(chars):
            pen.text((128, 125 + k * 188), ch, font=font, fill=ink, anchor="mm")
        pen.rectangle((115, 429, 150, 463), fill=(168, 43, 30))
        key = "demo_sign_" + str(i)
        banner.save(tex(key))
        mats[key] = dict(
            texture_id=key, roughness=0.76, emissive_color=[0.45, 0.31, 0.14], emissive_strength=0.14
        )
    # Unevenly cut, staggered courses. U runs along the street.
    xx = x + 0.83 * cloud + noise(250) * 0.52
    yy = y + noise(58) * 0.64 + noise(220) * 0.52
    cours = np.floor(xx / 64).astype(int) % 16
    along = yy + rng.uniform(0, 245, 16)[cours]
    tile = np.floor(along / 256).astype(int) % 4
    step = np.minimum(np.abs((xx + 32) % 64 - 32), np.abs((along + 128) % 256 - 128))
    edge = np.clip(step / 3.0, 0, 1)
    tone = rng.normal(0, 12, (16, 4))[cours, tile]
    v = 98 + tone + 10 * cloud + grain * 5 + noise(340) * 2.7 + noise(6) * 4 - 53 * (1 - edge)
    rgb = np.stack([v + 3 + tone * 0.19, v + 1, v - tone * 0.2], axis=2)
    Image.fromarray(np.uint8(np.clip(rgb, 5, 244))).save(tex("demo_limestone"))
    generate_normal_from_height(
        0.12 * edge + 0.013 * cloud + grain * 0.005, tex("demo_limestone_n", True), strength=4.1
    )
    mats["stone_paving_flagstone"].update(
        texture_id="demo_limestone",
        normal_texture_id="demo_limestone_n",
        uv_scale=[0.71, 0.71],
        roughness=0.64,
    )
    h = noise(95, 33) * 0.31 + noise(202, 106) * 0.14 + noise(34, 14) * 0.4 + noise(356, 135) * 0.04
    generate_normal_from_height(h, tex("demo_ripples_n", True), strength=0.53)
    mats["water_canal"].update(
        normal_texture_id="demo_ripples_n",
        uv_scale=[1.2, 1.2],
        roughness=0.10,
        metallic=0.17,
        specular=0.73,
    )
    for i, key in enumerate(["white_plaster", "white_plaster_aged"]):
        stains = noise(50, 8) + cloud + noise(180, 45) * 0.3
        v = 207 - 17 * i + cloud * 7 + grain * 5 + noise(384) * 3 - np.clip(stains - 1, 0, 4) * (14 + 9 * i)
        rgb = np.stack([v + 2, v, v - 6 - 3 * i], axis=2)
        Image.fromarray(np.uint8(np.clip(rgb, 20, 245))).save(tex("demo_" + key))
        mats[key].update(texture_id="demo_" + key, uv_scale=[0.69, 0.69])
        if i == 0:
            generate_normal_from_height(
                0.015 * cloud + 0.006 * grain, tex("demo_lime_n", True), strength=2.7
            )
        mats[key]["normal_texture_id"] = "demo_lime_n"


def branch(m, p, q, r, rt):
    # Tapered beam with end rings perpendicular to its own axis.
    dx, dy, dz = [q[i] - p[i] for i in range(3)]
    xy = math.hypot(dx, dy) or 1e-6
    size = math.hypot(xy, dz)
    u = (-dy / xy, dx / xy, 0)
    v = (-dx * dz / (xy * size), -dy * dz / (xy * size), xy / size)
    if dx == dy == 0:
        u, v = (1, 0, 0), (0, 1, 0)

    def ring(c, r):
        return [
            tuple(c[i] + r * (math.cos(a) * u[i] + math.sin(a) * v[i]) for i in range(3))
            for a in [j * math.pi / 4 for j in range(8)]
        ]

    a, b = ring(p, r), ring(q, rt)
    for i in range(8):
        m.add_quad(a[i - 1], a[i], b[i], b[i - 1], "demo_bark")


def spray(m, p, yaw, w, h, tilt=0, down=False):
    x, y, z = p
    dx, dy = w * 0.5 * math.cos(yaw), w * 0.5 * math.sin(yaw)
    u, v = -math.sin(yaw) * tilt, math.cos(yaw) * tilt
    mat = "willow_fronds" if down else "garden_spray"
    a, b = (x - dx, y - dy, z), (x + dx, y + dy, z)
    c, d = (x + dx + u, y + dy + v, z + h), (x - dx + u, y - dy + v, z + h)
    m.add_quad(
        a,
        b,
        c,
        d,
        mat,
        uvs=((0, 0), (1, 0), (1, 1), (0, 1)) if not down else ((0, 1), (1, 1), (1, 0), (0, 0)),
    )


def willow(m, x, y, S, seed):
    r = random.Random(seed)
    t = [
        (x, y, 1.32),
        (x - 0.12 * S, y + 0.12, 1.35 + 1.18 * S),
        (x - 0.37 * S, y + 0.15, 1.35 + 2.15 * S),
        (x - 0.48 * S, y, 1.35 + 3.2 * S),
    ]
    for i in range(3):
        branch(m, t[i], t[i + 1], (0.25 - 0.048 * i) * S, (0.21 - 0.048 * i) * S)
        radius = (0.219 - 0.048 * i) * S
        m._add_ellipsoid(*t[i + 1], radius, radius, radius, "demo_bark", lat_segs=6, lon_segs=10)
    for i in range(10):
        a = i * 0.62832 + r.uniform(-0.19, 0.19)

        def offset(p, a, d, h):
            return p[0] + S * math.cos(a) * d, p[1] + S * math.sin(a) * d, p[2] + S * h

        p = t[2 + i % 2]
        q = offset(p, a, r.uniform(0.55, 1.34), r.uniform(0.77, 1.59))
        branch(m, p, q, 0.105 * S, 0.065 * S)
        for j in range(4):
            b = a + r.uniform(-0.95, 0.95)
            end = offset(q, b, r.uniform(0.54, 1.36), r.uniform(0.25, 1.6))
            branch(m, q, end, 0.049 * S, 0.013 * S)
            for k in range(6):
                ang = r.uniform(-3.14, 3.14)
                leaf = offset(end, ang, r.uniform(0.26, 0.99), r.uniform(-0.27, 0.45))
                if k % 2 == 0:
                    branch(m, end, leaf, 0.014 * S, 0.005 * S)
                spray(
                    m,
                    leaf,
                    ang,
                    r.uniform(0.5, 0.89) * S,
                    r.uniform(-2.34, -0.92) * S,
                    r.uniform(-0.45, 0.31) * S,
                    True,
                )
                spray(m, leaf, ang + 1.6, 1.16 * S, r.uniform(0.48, 1.02) * S, r.uniform(-0.91, 0.91) * S)


def garden(m, x, y, z, s, r, flowers=False):
    for i in range(19):
        a = i * 2.399
        spray(m, (x, y, z), a, 0.8 * s, r.uniform(0.35, 1.18) * s, r.uniform(-0.22, 0.95) * s)
    if flowers:
        for i in range(9):
            m._add_ellipsoid(
                x + r.uniform(-0.27, 0.27) * s,
                y + r.uniform(-0.27, 0.27) * s,
                z + s * r.uniform(0.63, 1.03),
                0.048 * s,
                0.047 * s,
                0.04 * s,
                r.choice(["demo_pink", "demo_gold", "demo_cream"]),
                lat_segs=3,
                lon_segs=5,
            )


def streets(m, cfg):
    r = random.Random(51)

    def easting(path, n, off):
        return float(np.interp(n, [p[1] for p in path], [p[0] for p in path])) + off

    water = cfg["waterways"]["pingjiang_river"]["centerline_en_m"]
    road = cfg["roads"]["pingjiang_road"]["path_en_m"]
    add_wupeng_boat(m, easting(water, -56.7, -1.18), -56.7, 0.10, 352.5, length_m=5.8, beam_m=1.52)
    for i, (n, s) in enumerate(
        [(-75.82, 1.07), (-35.6, 1.17), (-16.0, 0.86), (8.0, 1.04), (29.0, 0.85), (65.0, 1)]
    ):
        x = easting(water, n, 4.56)
        m.add_cylinder(x, n, 1.354, 0.64, 0.64, 0.044, "demo_aged", segments=20)
        m.add_cylinder(x, n, 1.395, 0.54, 0.54, 0.012, "demo_soil", segments=20)
        willow(m, x, n, s, 320 + i)
        for j in range(5):
            a = j * math.tau / 5
            garden(m, x + 0.4 * math.sin(a), n + 0.4 * math.cos(a), 1.39, r.uniform(0.22, 0.48), r)
    # A broken strip of bank vegetation and creepers on the west side.
    for y in (-78, -70.4, -64, -55.9, -50.1, -39.2, -32, -24):
        for j in range(11):
            n = y + r.uniform(-1.65, 1.65)
            garden(m, easting(water, n, -3.43), n, r.choice([0.35, 1.22]), r.uniform(0.18, 0.64), r)
    for n in (-76, -71.5, -65.5, -57.1, -50.4, -44, -34, -29, -21):
        for j in range(r.randint(2, 5)):
            y = n + j * 0.45
            x = easting(road, y, 1.28 + r.uniform(-0.20, 0.24))
            h = r.uniform(0.14, 0.41)
            rad = r.uniform(0.132, 0.21)
            mat = r.choice(["demo_clay", "demo_jade", "demo_cream"])
            m.add_cylinder(x, y, 1.35, rad * 0.62, rad, h, mat, segments=16)
            m.add_cylinder(x, y, 1.35 + h, rad * 1.05, rad * 1.07, 0.04, mat, segments=16)
            m.add_cylinder(x, y, 1.39 + h, rad * 0.9, rad * 0.9, 0.005, "demo_soil", segments=16)
            garden(m, x, y, 1.39 + h, r.uniform(0.27, 0.67), r, j == 0)
    for i in range(1150):
        n = r.uniform(-81, -39)
        x = easting(road, n, r.choice([r.uniform(-1.9, 1.2), r.uniform(-3.3, -2.65), r.uniform(1.0, 1.58)]))
        if x < easting(water, n, 3.94):
            continue
        a = r.uniform(-3.14, 3.14)
        dx, dy = 0.036 * math.cos(a), 0.036 * math.sin(a)
        z = 1.355 + r.uniform(0, 0.004)
        m.add_quad(
            (x - dx, y - dy, z),
            (x + dy * 0.28, y - dx * 0.28, z + 0.006),
            (x + dx, y + dy, z),
            (x - dy * 0.28, y + dx * 0.28, z),
            r.choice(["demo_moss", "demo_aged", "demo_clay", "demo_gold"]),
        )


def enhance(scene, cfg, directory):
    textures(scene, directory)
    m = MeshBuilder("demo_gardens")
    streets(m, cfg)
    m.export_obj(directory / "meshes/demo_gardens.obj")
    for spec in scene["custom_meshes"]:
        if spec["id"] == "gusu_willows_hero":
            spec.update(id="demo_gardens", obj_path="meshes/demo_gardens.obj", materials=m.materials_used)
    for actor in scene["vegetation"]:
        if actor["id"] == "gusu_willows_hero":
            actor.update(id="demo_gardens", mesh_id="demo_gardens")
    scene["references"].append(
        dict(
            name="Visual reference only: Jiangnan street, foliage, stone, shop windows",
            credits="outputs/demo/references/credits.csv",
            commons_page_ids=[55870178, 144986638, 31690099, 31690103, 31690114, 60631504],
        )
    )
