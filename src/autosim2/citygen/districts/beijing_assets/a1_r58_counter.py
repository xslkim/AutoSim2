"""A1 service booth fit-out. Inferred interior furnishings, not surveyed equipment.

Build behind the existing public-side intercom and glazing. Coordinates here
follow the R26 station frame, including its later registered world shift.
"""
from math import cos, pi, sin
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r26_concourse import ST_BRG, _Hall, _p, _GUN, _INOX, _STEEL, _GLOW

_PLASTIC = "r58_counter_abs"
_INK = "r58_counter_key"
_PAGE = "r58_counter_paper"
_FILE = "r58_counter_file"
_BINDER = "r58_counter_folder"
_SEAT = "r58_counter_seat"


def _equipment(h):
    b, t = h.box, h.tube
    # R02 console occupies x 6.64..7.02 and y -.16.. .30. Retain
    # that solid and model the vented shell and bindings around it.
    b(6.63, .07, 1.791, .023, .454, .325, _PLASTIC)
    b(6.83, .07, 2.131, .388, .465, .014, _PLASTIC)
    for y in (-.166, .306):
        b(6.821, y, 1.783, .39, .014, .344, _PLASTIC)
        for x in (6.667, 6.838, 6.991):
            b(x, y, 1.785, .006, .017, .335, _GUN)
    b(6.616, .07, 2.058, .008, .431, .008, _INK)
    for i in range(8):
        b(6.616, .013, 1.913 + i*.014, .009, .216, .006, _GUN)
    for j in (0, 1):
        for y in (-.128, .258):
            t((6.61, y, 1.828+j*.258), (6.619, y, 1.828+j*.258), .006, _STEEL)
    b(6.615, .204, 1.935, .009, .078, .044, _PAGE)
    for j in range(7):
        b(6.609, .18+j*.007, 1.945, .003, .002+j%3*.001, .018, _GUN)
    # Wrapped cable with a relaxed bend at the service loop.
    for y in (.055, .11):
        chain = [(6.609, y, 1.874), (6.56, y, 1.874), (6.544, y, 1.83),
                 (6.548, y+.015, 1.777), (6.596, y+.073, 1.773), (6.64, y+.11, 1.759)]
        for a, d in zip(chain, chain[1:]):
            t(a, d, .005, _INK)
        b(6.604, y, 1.859, .031, .032, .029, _GUN)
    # Suspended working surface. The right edge holds a roll printer
    # and a cup of pens. Leave the aperture above the customer screen.
    b(6.738, .55, 1.668, .536, 1.466, .039, _PLASTIC)
    b(6.56, 1.198, .762, .062, .068, .906, _STEEL)
    b(6.682, 1.115, 1.706, .231, .212, .157, _GUN)
    b(6.688, 1.115, 1.847, .244, .225, .066, _PLASTIC)
    b(6.782, 1.115, 1.91, .037, .162, .007, _INK)
    b(6.777, 1.115, 1.917, .004, .093, .074, _PAGE)
    for i in range(4):
        b(6.774, 1.115, 1.93+i*.011, .002, .071-i*.006, .003, _INOX)
    for i in range(5):
        b(6.561, 1.115, 1.78+.011*i, .012, .127, .005, _INK)
    x, y = 6.571, .896
    h.mb.add_cylinder(*_p(x, y, 1.706), .043, .049, .143, _FILE, segments=16)
    for n, mat in enumerate((_BINDER, _GUN, _STEEL, _INK, _PAGE)):
        t((x, y, 1.716), (x+.061*sin(2*n), y+.056*cos(2*n), 1.911+.014*(n%3)), .0055, mat)
    for n in range(4):
        b(6.733+n*.006, .531-n*.006, 1.707+n*.011, .303, .215, .011, (_FILE, _PAGE)[n%2])


def _office(h):
    b, t = h.box, h.tube
    # Half-width cabinet against the left return. Keep the right-hand
    # line of sight open past the stool to the existing escalator light.
    b(7.68, .172, .762, .332, .771, 1.649, _GUN)
    for z in (1.708, 2.103, 2.389):
        b(7.49, .17, z, .054, .776, .024, _PLASTIC)
    for y in (-.196, .535):
        b(7.492, y, .88, .06, .042, 1.518, _PLASTIC)
    for i, y in enumerate((-.125, -.052, .04, .113, .19, .3, .36)):
        z = 2.127 if i>=5 else 1.732
        ht = .224 if i>=5 else .303+.027*(i%3)
        b(7.479, y, z, .073, .058, ht, (_BINDER, _FILE, _PLASTIC)[i%3])
        b(7.44, y, z+.097, .006, .041, .107, _PAGE)
        b(7.436, y, z+.173, .005, .034, .012, _GUN)
        t((7.432, y, z+.049), (7.444, y, z+.049), .011, _INK)
    for j in range(4):
        b(7.449, .412, 1.732+j*.042, .133, .185, .037, (_PLASTIC, _FILE)[j%2])
        b(7.381, .412, 1.742+j*.042, .007, .075, .015, _PAGE)
    for j in range(2):
        b(7.471, .021, 2.129+j*.114, .117, .337, .109, _PLASTIC)
        b(7.409, .021, 2.174+j*.114, .009, .09, .025, _GUN)
    # Vinyl swivel seat with a tubular backrest frame.
    x, y = 7.28, .861
    for a in range(5):
        xx, yy = x+.233*cos(a*.4*pi), y+.233*sin(a*.4*pi)
        t((x, y, .908), (xx, yy, .84), .021, _GUN)
        t((xx, yy-.016, .806), (xx, yy+.016, .806), .034, _INK)
    t((x, y, .886), (x, y, 1.385), .035, _STEEL)
    h.mb.add_cylinder(*_p(x, y, 1.35), .21, .228, .083, _SEAT, segments=32)
    for dy in (-.148, .148):
        t((x, y+dy, 1.348), (x+.244, y+dy, 1.348), .015, _INOX)
        t((x+.244, y+dy, 1.348), (x+.285, y+dy, 1.981), .015, _INOX)
    for i in range(13):
        dy = (i-6)*.033
        dx = .26-.78*dy*dy
        b(x+dx, y+dy, 1.687, .069, .034, .308-.65*dy*dy, _SEAT)
    b(7.179, .56, 2.561, 1.366, 1.61, .071, _GUN)
    b(7.094, .557, 2.543, .661, .383, .02, _INOX)
    b(7.094, .557, 2.535, .576, .304, .009, _GLOW)


def finish_counter(scene, folder):
    if scene.get("r58_counter"):
        return
    booth = "R58_ServiceDesk"
    ref = next(a for a in scene["props"] if a["id"] == "R26_Concourse")
    mats = scene["materials"]
    for key, color, rough in (
        (_PLASTIC, [.42, .44, .443], .44), (_INK, [.024, .031, .037], .54),
        (_PAGE, [.825, .798, .745], .76), (_FILE, [.026, .144, .245], .59),
        (_BINDER, [.295, .042, .061], .58), (_SEAT, [.017, .055, .073], .57),
    ):
        mats[key] = dict(mats[_GUN], base_color=color, metallic=0., roughness=rough,
                         texture_id=None, normal_texture_id=None, roughness_texture_id=None)
    mb = MeshBuilder(booth)
    h = _Hall(mb, None)
    _equipment(h)
    _office(h)
    assert set(mb.materials_used) <= mats.keys()
    rel = f"meshes/{booth}.obj"
    mb.export_obj(Path(folder)/rel)
    scene["custom_meshes"].append(dict(id=booth, obj_path=rel, category="prop",
                                       materials=mb.materials_used, source="generated"))
    scene["props"].append(dict(ref, id=booth, mesh_id=booth, material=_GUN,
                               material_overrides={}, tags=[booth]))
    for key in ("r58_meshes", "nanite_meshes", "r09_import_normals"):
        scene.setdefault(key, []).append(booth)

    def world(x, y, z):
        return [round(a+b, 6) for a, b in zip(_p(x, y, z), ref["position_en_m"])]

    scene["r09_local_lights"].append(dict(position_en_m=world(7.07, .52, 2.414),
                                         radius_m=1.54, kelvin=4570, lumens=83))
    scene["cameras"].append(dict(
        id="ServiceWindow", kind="detail", position_en_m=world(3.874, .133, 0.),
        height_above_surface_m=2.185, bearing_deg=ST_BRG+8.9, pitch_deg=-1.68,
        roll_deg=0., hfov_deg=49.5, focus_id="rongjing_station",
        description="Passenger side, A1 service counter and return window"))
    scene["r58_counter"] = dict(interior="inferred", light_count=1, mesh=booth)
