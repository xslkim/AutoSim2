"""Hongda Road showroom. Work behind the forecourt and keep the R11 cars.

S11 gives a long light fascia and a recessed lower salon. Room finishes,
entrance hardware and display lighting are estimates. No names, badges,
billboards, photographic surfaces or additional scene lights are used.
"""
from collections import Counter
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r11_showroom as hall
from .a1_r13_mall import _retain

_ID = "R71_ShowHall"
_BODY = "beijing_etown_buildings"
_SKIN = "r06_glazing_mall"
# t starts on the north side. d is the old gallery grid, glazing is 60 mm in.
_BAYS = ((-112.45, -92.03, -30.91, 12),
         (-92.03, -70.21, -30.06, 12),
         (-70.21, -46.12, -31.91, 14))
_WASH = "r71_display"
_OPAL = "r71_milk"
_HAIRLINE = "r13_hans_seam"
_EDGE = "r59_edge"
_TRIM = "r13_hans_sheet"
_LINER = "r62_depth"
_BONE = "r59_eggshell"
_BASE = "r59_rebate"
_CLEAR, _SHOW, _SMOKE, _HIGH = "r71_entry", "r71_salon", "r71_oxide", "r71_loft"


def _materials(mats):
    # Heat-treated glass uses the original procedural pane normals.
    for key, src, color, alpha, rough, metal in (
        (_CLEAR, "r42_lowiron", [.596, .709, .745], .201, .067, .279),
        (_SHOW, "r62_shop", [.549, .655, .701], .295, .073, .356),
        (_SMOKE, "r62_smoke", [.438, .538, .602], .339, .081, .392),
        (_HIGH, "r42_storm", [.419, .481, .503], .456, .122, .401),
    ):
        mats[key] = dict(mats[src], base_color=color, opacity=alpha, roughness=rough,
                         metallic=metal, specular=.659)
    for key, color, strength in ((_WASH, [.932, .948, .961], 2.36),
                                 (_OPAL, [.914, .883, .795], .433)):
        mats[key] = dict(mats[hall.GLOW], base_color=color, emissive_color=color,
                         emissive_strength=strength)


def _signature(mb):
    pos = [None]+[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in mb._verts]
    return Counter((key, *(pos[v] for v, _, _ in tri))
                   for key, faces in mb._faces_by_mat.items() for tri in faces)


def _units(bay):
    a, b, d, count = bay
    step = (b-a)/count
    for j in range(1, count+1):
        t = a+j*step
        yield j, t-step+.034, t-.034, t-step*.5


def _open(bay_core, glass, root, specs):
    """Match the exact two continuous window sills and 114 R11 lites only."""
    sill, old = hall._Street(MeshBuilder()), hall._Street(MeshBuilder())
    for i, bay in enumerate(_BAYS):
        a, b, d, _ = bay
        if i:
            sill.box((a+b)*.5, d+.153, .182, b-a, .398, .244, hall.SEAM)
        for _, left, right, _ in _units(bay):
            for low, high in ((.424, 3.883), (3.932, 5.369), (6.374, 8.338)):
                old.window(left, right, d-.06, low, high)
    for mb, source, expected in ((bay_core, sill, 20), (glass, old, 228)):
        remove = _signature(source.mb)
        text = (root/specs[mb.name]["obj_path"]).read_text("utf8")
        _retain(mb, text, remove)
        if source.mb.triangle_count != expected or any(remove.values()):
            raise ValueError("Unexpected R11 showroom revision: "+mb.name)


def _entrance(wall, c, step, d):
    # The two threshold openings used to retain a 244 mm window upstand.
    # Continue it only under fixed lites. The old centre stile stays put.
    box = wall.box
    box(c, d+.021, .182, 2*step, .344, .016, _EDGE)
    box(c, d+.168, .198, 2*step, .033, .004, _BASE)
    box(c, d-.067, .198, .067, .181, .143, _BASE)
    for sign in (-1., 1.):
        x = c+sign*step*.5
        box(x, d-.029, .198, step-.07, .088, .053, _BASE)
        box(x, d-.018, .244, step-.069, .107, .191, _TRIM)
        box(x, d-.044, 2.921, step-.066, .124, .152, _HAIRLINE, True)
        box(x, d-.123, 3.018, step-.035, .147, .216, _BASE, True)
        for hand in (-1., 1.):
            # Bridge the existing spaced handles to the door surface.
            t = x+hand*.104
            for z in (1.095, 1.905):
                wall.pipe((t, d-.07, z), (t, d+.08, z), .016, _EDGE)
            box(x+hand*(step*.5-.061), d-.056, .201, .055, .091, 2.728, _BASE)
        # Deep returned jambs flank the existing rod-supported canopy.
        edge = c+sign*3.019
        box(edge, d+.296, .182, .273, .737, 3.658, _BASE)
        box(edge, d+.693, .182, .294, .098, 3.658, _TRIM)
        box(edge, d+.743, .187, .306, .066, .239, _EDGE)
        box(edge-sign*.148, d+.393, .461, .027, .423, 3.291, _BONE)
    box(c, d+.482, 3.701, 5.792, .386, .14, _BASE, True)
    box(c, d+.483, 3.682, 5.60, .105, .023, _WASH, True)
    box(c, d+1.173, 3.804, 5.63, .104, .043, _EDGE, True)
    for sign in (-1., 1.):
        box(c+sign*2.98, d+1.56, 3.777, .088, 1.783, .063, _TRIM, True)


def _glaze(main, wall, glass, index, bay):
    a, b, d, count = bay
    step = (b-a)/count
    c = (a+b)*.5

    def lite(left, right, lo, hi, mat):
        points = [hall._p(t, d-.06, z) for t, z in
                  ((left, lo), (right, lo), (right, hi), (left, hi))]
        glass.add_quad(*points, mat, uvs=hall.UV)

    if index:
        for start, end in ((a, c-step), (c+step, b)):
            main.box((start+end)*.5, d+.153, .182, end-start, .398, .244, hall.SEAM)
        _entrance(wall, c, step, d)
    for j, left, right, mid in _units(bay):
        entry = index and abs(mid-c) < step
        if entry:
            lite(left, right, .228, 2.933, _CLEAR)
            lite(left, right, 3.061, 3.883, _SHOW)
        else:
            lite(left, right, .424, 3.883, _SHOW if index else _SMOKE)
        lite(left, right, 3.932, 5.369, _SMOKE if index != 2 else _SHOW)
        lite(left, right, 6.374, 8.338, _HIGH)
        # Above the retail zone a few adjoining office blinds are partly down.
        # Other units retain the old floor-to-ceiling return or existing blinds.
        if j in ((2, 3, 4, 8), (3, 4, 9, 10), (2, 8, 9, 10, 11))[index]:
            drop = ((.87, 1.21), (.62, 1.47), (1.28, .68))[index][j > 6]
            wall.box(mid, d-.483, 8.324-drop, right-left-.027, .052, drop, "r62_linen")
            wall.box(mid, d-.461, 8.312-drop, right-left-.029, .065, .043, _EDGE, True)


def _cornice(wall, bay, index):
    # Match R23 panel joints at eighths. Keep the continuous folded drip
    # and hold the new porcelain faces just behind the projecting flashings.
    a, b, d, _ = bay
    pitch = (b-a)/8.
    box = wall.box
    for j in range(8):
        x = a+(j+.5)*pitch
        panel = (_BONE, _TRIM, "r59_pearl")[index]
        box(x, d+.327, 5.512, pitch-.048, .057, .778, panel)
        box(x, d+.388, 8.424, pitch-.022, .058, .456, _TRIM if index == 1 else _BONE)
    box((a+b)*.5, d+.401, 5.473, b-a-.109, .062, .037, _BASE, True)
    for t in (a+.179, b-.179):
        box(t, d+.36, .225, .332, .224, 8.66, _BONE)
        box(t, d+.481, .225, .087, .042, 8.66, _EDGE)
        box(t, d+.467, .199, .371, .107, .392, _BASE)


def _light_raft(wall, t, d, w):
    """A suspended open luminaire leaves the old ceiling strips visible."""
    box = wall.box
    for sign in (-1., 1.):
        y = d+sign*1.06
        box(t, y, 4.521, w, .198, .162, _BASE, True)
        box(t, y, 4.496, w-.108, .131, .026, _WASH, True)
        x = t+sign*(w*.5-.099)
        box(x, d, 4.521, .198, 1.924, .162, _BASE, True)
        box(x, d, 4.496, .131, 1.926, .026, _WASH, True)
        for k in (-1., 1.):
            x = t+k*(w*.5-.293)
            wall.pipe((x, y, 4.667), (x, y, 5.363), .012, _EDGE)


def _backdrop(wall, t, d, length, warm):
    """A freestanding panel behind the car, lit from the cove above."""
    box = wall.box
    box(t, d, .182, length, .211, 4.37, _LINER)
    box(t, d+.126, .41, length-.32, .112, 3.848, _OPAL if warm else "r62_partition")
    # Shallow fins grouped on the return rather than across the whole wall.
    for j in range(8):
        x = t+(.5*length-.237-.159*j)*(1. if warm else -1.)
        box(x, d+.242, .411, .062, .149, 3.85, "r62_linen" if warm else _EDGE)
    box(t, d+.243, 4.312, length-.142, .387, .134, _BASE, True)
    box(t, d+.345, 4.291, length-.274, .089, .021, _WASH, True)
    box(t, d+.146, .182, length-.072, .198, .196, _EDGE)


def _interior(wall, index, bay):
    a, b, d, _ = bay
    c = (a+b)*.5
    box = wall.box
    # The south end walls read in perspective even when the car row hides
    # the lower windows. Recess a satin liner between the existing columns.
    for sign in (-1., 1.):
        x = c+sign*((b-a)*.5-.334)
        box(x, d-3.468, .352, .136, 5.224, 4.522, _BASE)
        box(x-sign*.079, d-3.468, .589, .063, 4.923, 4.076,
            "r62_partition" if sign < 0. else "r62_slab")
        for k in range(5):
            y = d-1.291-k*1.084
            box(x-sign*.138, y, .612, .071, .032, 4.034, _EDGE)
        box(x-sign*.14, d-3.468, 4.654, .138, 4.947, .051, _WASH, True)

    # Positions of the two R11 indoor display cars, including wheel clearance.
    if index:
        t = (-88.41, -66.78)[index-1]
        _light_raft(wall, t, d-3.619, 5.641)
        _backdrop(wall, t, d-6.96, 5.616, index == 1)
        # A small specification lectern, no printed decal or branding.
        x, y = t+2.861, d-1.107
        box(x, y, .182, .496, .385, .039, _BASE)
        box(x, y, .221, .067, .074, 1.017, _EDGE)
        box(x, y, .999, .431, .054, .348, _BASE)
        box(x, y+.038, 1.021, .384, .027, .305, "r62_blind")
    else:
        _light_raft(wall, c, d-3.517, 5.36)
    # Partition, finish samples and a narrow strip of light at the desk.
    t = b-3.59
    _backdrop(wall, t, d-6.94, 5.149, index == 2)
    for j, material in enumerate((_TRIM, "r62_linen", "r62_edge", _HAIRLINE)):
        box(t+(j-1.5)*.496, d-6.71, 1.151, .403, .114, 1.924, material)
    # Recessed wall behind reception. The vertical acoustic return and
    # metal sample trays sit above the real countertop, not on its face.
    half = min((b-a)*.121, 2.69)
    box(c, d-7.429, 1.389, half*2., .173, 2.704, _BASE)
    side = -1. if index == 1 else 1.
    for j in range(10):
        x = c+side*(half-.124-j*.149)
        box(x, d-7.293, 1.401, .083, .123, 2.677, "r62_linen" if index else _EDGE)
    for j, mat in enumerate(("r62_slab", "r59_pearl", _TRIM)):
        x = c-side*(half-.767-j*.953)
        box(x, d-7.288, 1.986, .815, .119, 1.386, _HAIRLINE)
        box(x, d-7.216, 2.014, .751, .055, 1.329, mat)
        box(x, d-7.186, 2.024, .756, .102, .041, _EDGE, True)
    box(c, d-7.272, 4.093, half*2., .414, .135, _EDGE, True)
    box(c, d-7.163, 4.072, half*2.-.086, .158, .029, _WASH, True)
    box(c, d-6.466, .245, (b-a)*.262, .06, .896, _BASE)
    box(c, d-6.421, 1.104, (b-a)*.257, .046, .047, _OPAL)
    for sign in (-1., 1.):
        x = c+sign*1.47
        box(x, d-6.643, 1.292, .206, .194, .116, _BASE)
        box(x, d-6.643, 1.373, .536, .058, .311, _EDGE)
        box(x, d-6.604, 1.389, .494, .022, .273, _LINER)



def _workshop(wall):
    # The workshop projects toward Hongda. Keep the original garage openings,
    # wrap the band into its glazed end and stop short of the outside yard.
    for j in range(3):
        x = -41.44+6.24*j
        wall.box(x, -24.716, 4.617, 6.188, .244, 1.068, _BONE)
        wall.box(x, -24.559, 4.647, 6.162, .087, .068, _EDGE, True)
        wall.box(x, -24.716, 7.821, 6.188, .203, .198, "r59_pearl")
        for side in (-1., 1.):
            wall.box(x+side*2.822, -24.668, 5.858, .119, .251, 1.887, _EDGE)
    wall.box(-45.268, -27.911, 4.904, .436, 5.85, .73, _BONE, True)
    wall.box(-45.508, -27.911, 4.893, .071, 5.84, .041, _EDGE, True)


def finish_showglass(scene, folder):
    """Keep both shared mesh IDs and write only new R71 copies."""
    if scene.get("r71_showglass"):
        return
    if any(c["id"] == "ShowGlass" for c in scene["cameras"]):
        raise ValueError("ShowGlass camera already exists")
    root = Path(folder)
    specs = {item["id"]: item for item in scene["custom_meshes"]}
    core, glass, detail = (MeshBuilder(name) for name in (_BODY, _SKIN, _ID))
    _open(core, glass, root, specs)
    _materials(scene["materials"])
    wall, main = hall._Street(detail), hall._Street(core)
    for i, bay in enumerate(_BAYS):
        _glaze(main, wall, glass, i, bay)
        _cornice(wall, bay, i)
        _interior(wall, i, bay)
    _workshop(wall)

    src = next(item for item in scene["buildings"] if item["mesh_id"] == _BODY)
    scene["buildings"].append(dict(src, id=_ID, mesh_id=_ID, source="generated", material_overrides={},
                                   tags=["showroom", "hongda"]))
    specs[_ID] = dict(id=_ID, category="building", source="generated", materials=[])
    scene["custom_meshes"].append(specs[_ID])
    for key in ("nanite_meshes", "r09_import_normals"):
        scene.setdefault(key, []).append(_ID)
    for mb in (core, glass, detail):
        spec = specs[mb.name]
        slots = mb.materials_used
        clear = mb is glass
        if (len(slots) > 64 or slots[:len(spec["materials"])] != spec["materials"]
                or (mb.name in scene["nanite_meshes"]) == clear
                or any(scene["materials"][key]["translucent_glass"] != clear for key in slots)):
            raise ValueError("Showroom mesh routing changed: "+mb.name)
        path = f"meshes/{mb.name}_r71_show.obj"
        mb.export_obj(root/path)
        spec.update(obj_path=path, materials=slots)
        if mb.name not in scene.setdefault("r71_meshes", []):
            scene["r71_meshes"].append(mb.name)

    view = next(camera for camera in scene["cameras"] if camera["id"] == "NorthRoad")
    scene["cameras"].append(dict(view, id="ShowGlass", focus_id=_ID,
        position_en_m=[*hall._xy(-92.38, -22.4), 0.], height_above_surface_m=1.99,
        bearing_deg=102.8, pitch_deg=8.9, hfov_deg=82.4,
        description="From the forecourt entry past the display car into the recessed salon"))
    scene["r71_showglass"] = dict(mesh_id=_ID, fixed_lites=110, door_leaves=4,
        door_transoms=4, thresholds=2, sill_height_m=.016, sill_lip_m=.004, suspended_luminaires=3,
        preserved_display_cars=["R11_Dealer_08", "R11_Dealer_09"],
        new_triangles=detail.triangle_count, fitted_interior=True)
