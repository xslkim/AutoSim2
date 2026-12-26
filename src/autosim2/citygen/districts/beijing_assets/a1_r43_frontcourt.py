"""Han's Plaza forecourt along Rongjing East Street, in estimated RJ metres.

Use the existing winter plant palette. Leave the bus boarding strip, the
tactile turns, pedestrian paths, shop thresholds and cycle docks open.
"""
from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r11_shelter import _text
from .a1_r12_trim import PLATE, _draw_sample
from . import a1_r17_evergreen as garden
from . import a1_r21_street_trees as avenue
from .a1_r38_curbcars import _parked
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _along_s
from .street_life import _add_tube_3d

# Perimeter runs fitted to the existing 1.5 m tree pits. The middle pair
# bends back from the street to leave the full boarding and turning space.
_BEDS = (
    (31.49, 33.13, 14.966, .691),
    (39.7, 40.63, 14.966, .668),
    (41.8, 49.86, 19.968, .812),
    (53.47, 60.74, 19.992, .753),
    (62.88, 64.99, 14.966, .691),
    (72.12, 73.087, 14.966, .683),
    (74.84, 75.71, 14.966, .699),
)
# The two deeper stone beds already contain ground cover up to 0.72 m.
_TREES = (
    (27.88, 14.99, .341, 8.29, 3.13, -.19, "upright"),
    (29.46, 29.34, .48, 10.53, 4.71, -.31, "spreading"),
    (34.77, 28.79, .48, 11.74, 4.04, .21, "upright"),
    (40.23, 29.33, .48, 9.88, 5.25, .34, "pruned"),
    (54.58, 20., .341, 8.25, 3.87, .22, "upright"),
    (56.34, 30.87, .48, 10.22, 4.66, -.18, "spreading"),
    (61.75, 31.37, .48, 11.48, 3.91, .26, "upright"),
    (67.2, 30.65, .48, 9.23, 4.06, -.26, "pruned"),
    (69.05, 14.99, .341, 8.78, 3.22, .19, "upright"),
)
_BAYS = (
    (28.95, 23.05, "R22_Park_01", "pearl", .55),
    (37.21, 22.99, "R11_Dealer_00", "black", -.93),
    (54.05, 23.23, "R22_Park_01", "slate", 1.12),
    (61.12, 23.24, "R11_Dealer_00", "white", -.25),
)


def _box(mb, s, r, z, length, width, h, mat):
    mb.add_box(*_point(s, r), z, length, width, h, mat, bearing_deg=RJ_BRG,
               uv_scale_m=1., bottom=z > .17)


def _publish(scene, root, mb, vegetation=False):
    if not mb.triangle_count or set(mb.materials_used) - scene["materials"].keys():
        raise ValueError(f"Missing geometry or material for {mb.name}")
    share_smooth_vertices(mb)
    rel = f"meshes/{mb.name}.obj"
    mb.export_obj(root / rel)
    category = "vegetation" if vegetation else "props"
    scene["custom_meshes"].append(dict(id=mb.name, category="vegetation" if vegetation else "prop",
        obj_path=rel, materials=mb.materials_used, source="generated"))
    scene[category].append(dict(id=mb.name, mesh_id=mb.name, category=category, kind="mesh",
        position_en_m=[0., 0., 0.], size_m=[1., 1., 1.], bearing_deg=90., pitch_deg=0.,
        roll_deg=0., material=mb.materials_used[0], cast_shadow=True, source="generated",
        tags=["R43_RetailCourt"]))
    for tag in ("r43_meshes", "r09_import_normals"):
        scene.setdefault(tag, []).append(mb.name)
    return mb.triangle_count


def _bed(mb, rng, start, end, r, height):
    u = rng.uniform
    n = max(1, round((end-start)/1.17))
    step = (end-start)/n
    for j in range(n):
        x = start+(j+.5)*step
        _box(mb, x, r, .16, step-.006, .841, .169, "r25_kerbstone")
    _box(mb, (start+end)/2, r, .328, end-start-.156, .713, .013, "r10_soil")
    garden._guard(mb, rng, start, end, r-.43, .165, height)
    # Recessed metal button and the top of each steel stake.
    n = round((end-start)/1.73)
    for j in range(n+1):
        x = start+j*(end-start)/n
        for z in (.22, height-.061):
            _box(mb, x, r-.431, z, .049, .038, .032, "r15_frame")
        mb.add_cylinder(*_point(x, r-.413), height+.046, .022, .019, .025, "r15_satin", segments=7)
    for j in range(round((end-start)*2.8)):
        x = u(start+.22, end-.22)
        if abs(x-54.58) < .105:
            x += .19
        garden._scrub(mb, rng, (*_point(x, r+u(-.07, .075)), .339), u(.39, .61))
        garden._tussock(mb, rng, (*_point(x, r+u(.15, .27)), .339), u(.195, .51))


def _windbreak(idx, runs):
    mb = MeshBuilder(f"R43_Windbreak_{idx}")
    rng = Random(43417+idx)
    for record in runs:
        _bed(mb, rng, *record)
    mats = mb._faces_by_mat
    mats["r25_spindle"] = mats.pop(garden._FAN)
    mats["r25_winter_cloth"] = mats.pop(garden._NET)
    mats["r25_edge_tape"] = mats.pop(garden._SEAM)
    for face in mats["r25_winter_cloth"]:
        for i, j, _ in face:
            v = mb._verts[i-1]
            x = _along_s(v, RJ_ORIGIN, RJ_BRG)
            mb._uvs[j-1] = (x/3.2, .036+.928*(v[2]-.162)/.55)
    return mb


def _tree(idx, spec):
    x, y, z, h, width, lean, habit = spec
    pit = avenue._Pit(_point(x, y), RJ_BRG, h, width, lean, habit)
    mb = MeshBuilder(f"R43_CourtTree_{idx}")
    avenue._stem(mb, Random(431087+idx*137), pit)
    avenue._clearance(mb, 0, pit)
    # The trees in the 840 mm verge strips are young. Taper their flares
    # inside the rim, fading to the full crown at the first fork.
    ax, ay = pit.xy
    for i, (px, py, pz) in enumerate(mb._verts):
        scale = 1.-(.34 if z < .4 else .14)*max(0., min(1., (3.-pz)*.66))
        mb._verts[i] = ax+scale*(px-ax), ay+scale*(py-ay), pz+z-.16
    mats = mb._faces_by_mat
    mats["r22_thin_twigs"] = mats.pop("r15_bare")
    return mb

def _lamp(mb, x):
    """Tapered outreach pole with a curved arm and a shallow sealed light tray."""
    metal = "r19_galvanised"
    def pt(r, z):
        return (*_point(x, r), z)
    r = 14.995
    _box(mb, x, r, .339, .433, .45, .159, "r25_kerbstone")
    for dx in (-.145, .145):
        for dy in (-.14, .14):
            mb.add_cylinder(*_point(x+dx, r+dy), .493, .029, .029, .051, "r15_satin", segments=6)
    for z, a, b, h in ((.494, .213, .16, .36), (.854, .16, .15, 1.17),
                       (2.024, .15, .083, 12.6), (1.99, .162, .153, .082)):
        mb.add_cylinder(*_point(x, r), z, a, b, h, metal, segments=16)
    _box(mb, x, r+.149, 1.036, .126, .016, .51, "r15_frame")
    _box(mb, x, r+.161, 1.05, .107, .014, .483, "r15_satin")
    last = pt(r, 14.62)
    for j in range(1, 19):
        a = j*pi/36.
        q = pt(r-3.3*(1.-cos(a)), 14.62+2.81*sin(a))
        _add_tube_3d(mb, last, q, .086-.028*j/18, metal, sides=10)
        last = q
    rings = []
    for y, halfwidth, radius in ((11.74, .064, .06), (11.56, .211, .119),
                                 (11.11, .3, .156), (10.66, .234, .114), (10.49, .022, .018)):
        rings.append([(*_point(x+halfwidth*cos(j*pi/6), y), 17.43+radius*sin(j*pi/6)) for j in range(12)])
    mb.add_loft(rings, metal, cap_start=True, cap_end=True)
    _box(mb, x, 11.09, 17.263, .348, .711, .059, "r42_shelf_lamp")


def _sign(scene, root):
    name = "r43_pickup"
    plate = Image.new("RGB", (640, 768), "#163948")
    ink = "#e9e9da"
    d = ImageDraw.Draw(plate)
    d.rounded_rectangle((15, 15, 625, 753), 30, width=8, outline=ink)
    d.rounded_rectangle((54, 48, 236, 237), 15, fill="#28688a")
    _text(d, (144, 133), "P", 149, ink, "mm")
    _text(d, (421, 135), "临停", 124, ink, "mm")
    d.rectangle((49, 275, 591, 281), fill=ink)
    _text(d, (320, 378), "接送区", 137, ink, "mm")
    _text(d, (320, 510), "PICK UP", 66, ink, "mm")
    d.rounded_rectangle((49, 593, 591, 716), 8, fill="#ecbc59")
    _text(d, (320, 646), "即 停 即 走", 73, "#222733", "mm")
    rel = f"textures/{name}.png"
    plate.save(root / rel, compress_level=3)
    scene["textures"].append(dict(id=name, path=rel, srgb=True, source="generated"))
    scene["materials"][name] = dict(scene["materials"]["r11_stop_guide"], texture_id=name,
                                    emissive_textured=False, emissive_strength=0., roughness=.59)
    return name


def _pullup(scene, root):
    mb = MeshBuilder("R43_Pickup")
    mark = _sign(scene, root)
    for x in (25.17, 66.29):
        r = 21.848
        for z, a, b, h, mat in ((.161, .213, .19, .108, "r05_rubber"),
                                (.263, .081, .067, .154, "r15_frame"),
                                (.416, .039, .037, 1.49, "r15_satin")):
            mb.add_cylinder(*_point(x, r), z, a, b, h, mat, segments=12)
        for z in (1.436, 1.769):
            _box(mb, x, r, z, .101, .343, .05, "r15_frame")
        for side in (-1, 1):
            mb.add_textured_panel(*_point(x+side*.061, r), 1.627, .619, .743,
                                  (RJ_BRG+(180. if side < 0 else 0.))%360., mark, "r15_frame", .027)

    actors = {a["id"]: a for a in scene["props"]}
    placed = []
    for i, (s, r, master, paint, yaw) in enumerate(_BAYS):
        for sx in (-1, 1):
            for sy in (-1, 1):
                for dx, dy, w, d in ((.22, 0., .48, .062), (0., .236, .062, .39)):
                    _box(mb, s+sx*(2.925-dx), r+sy*(1.218-dy), .163, w, d, .004, "r11_worn_paint")
        plate = f"r43_sample_{i}"
        rel = f"textures/{plate}.png"
        _draw_sample(430+i).save(root / rel)
        scene["textures"].append(dict(id=plate, path=rel, srgb=True, source="generated"))
        scene["materials"][plate] = dict(scene["materials"][PLATE], texture_id=plate)
        name = f"R43_Ride_{i:02d}"
        parts = _parked(actors, master, name, _point(s, r), RJ_BRG+yaw,
                        "r22_r12_auto_"+paint, plate)
        dz = .162-parts[0]["position_en_m"][2]
        for part in parts:
            part["tags"] = ["R43_RetailCourt", "A1_Parked"]
            part["position_en_m"][2] += dz
        placed.append(name)
        scene["props"].extend(parts)
    return _publish(scene, root, mb), placed


def finish_frontcourt(scene, folder):
    if scene.get("r43_frontcourt"):
        return
    root = Path(folder)
    (root / "meshes").mkdir(exist_ok=True, parents=True)
    (root / "textures").mkdir(exist_ok=True, parents=True)
    hard, cars = _pullup(scene, root)
    screens, trees = 0, 0
    if "r25_spindle" in scene["materials"] and "r22_thin_twigs" in scene["materials"]:
        for i, runs in enumerate((_BEDS[:2], _BEDS[2:3], _BEDS[3:5], _BEDS[5:])):
            screens += _publish(scene, root, _windbreak(i, runs), True)
        for i, spec in enumerate(_TREES):
            trees += _publish(scene, root, _tree(i, spec), True)
        lamp = MeshBuilder("R43_CourtLamp")
        _lamp(lamp, 37.28)
        hard += _publish(scene, root, lamp)
    template = next(c for c in scene["cameras"] if c["id"] == "MallAcross")
    for key, x, y, z, bearing, pitch, fov, label in (
        ("MallSurvey", 47.775, -7.733, 2.643, 146.874, -1.141, 109.292,
         "S06 street projection fitted to the red entrance and screen corners"),
        ("Pickup", 42.03, 20.95, 1.655, 122.3, 2.8, 84.,
         "Pedestrian shoulder by the pickup bays, looking towards the red gate"),
    ):
        scene["cameras"].append(dict(template, id=key, position_en_m=[*_point(x, y), 0.],
            height_above_surface_m=z, bearing_deg=bearing, pitch_deg=pitch,
            hfov_deg=fov, description=label))
    scene["r43_frontcourt"] = dict(estimated=True, trees=trees, screens=screens,
                                  fixtures=hard, parked=cars)
