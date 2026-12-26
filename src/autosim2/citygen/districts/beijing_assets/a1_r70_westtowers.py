"""Two separate office buildings beyond the Ronghua crossing.

The southwest road and bridge views agree on the order of the crowns, the
dark plant belts of the taller building and the paired pale blades on the
other one. The lots, heights and rear elevations are estimates. Keep the
existing mall and its occlusion, including from the reverse direction.
"""
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r09_storefront import _Face
from .a1_r13_mall import _xy
from .roads_streetscape import RJ_BRG

_ID = "R70_WestTowers"
# centre s/r, along-street depth, width, levels above the lobby
_LOTS = ((-170.2, 70., 24., 22.4, 28), (-163., 35., 20.4, 21., 23))
_LOBBY = 5.65
_PITCH = 3.94
_FIN = "r13_hans_sheet"
_FOLD = "r59_rebate"
_SILL = "r59_edge"
_LINER = "r13_hans_seam"
_PANES = (("r70_mist", "r70_pewter", "r70_cloud"),
          ("r70_marine", "r70_cobalt", "r70_river"))
_BAND = ("r59_lowiron", "r59_slate")


def _coatings(materials):
    # Reuse procedural IGU normals on a full pane. The two groups use a
    # restrained range of tints so the larger silver fins survive at distance.
    for name, tint, normal, rough in (
        (_PANES[0][0], [.327, .420, .490], "r59_lowiron", .163),
        (_PANES[0][1], [.295, .376, .442], "r59_slate", .172),
        (_PANES[0][2], [.379, .461, .516], "r59_steel_blue", .189),
        (_PANES[1][0], [.242, .374, .485], "r59_steel_blue", .155),
        (_PANES[1][1], [.215, .329, .433], "r59_slate", .173),
        (_PANES[1][2], [.286, .404, .512], "r59_lowiron", .168),
    ):
        linear = [((v+.055)/1.055)**2.4 for v in tint]
        materials[name] = dict(materials[normal], base_color=tint,
                               texture_tint_linear=linear, metallic=.477, roughness=rough)


def _frame(mb, lot, side):
    """Face coordinates increase clockwise, with positive depth inwards."""
    s, r, length, width, _ = lot
    ds, dr = ((1., 0.), (0., 1.), (-1., 0.), (0., -1.))[side]
    span, depth = (length, width) if side % 2 else (width, length)

    def xy(t, d):
        return _xy(s+ds*(depth*.5-d)-dr*t, r+dr*(depth*.5-d)+ds*t)

    return _Face(mb, xy, (RJ_BRG+90.*(side+1)) % 360., 0.), span


def _pane(face, a, b, lo, hi, material):
    points = [(*face.at(t, 0.), z) for t, z in ((a, lo), (b, lo), (b, hi), (a, hi))]
    face.mb.add_quad(*points, material, flip=True, uvs=((0., 0.), (1., 0.),
                                                       (1., 1.), (0., 1.)))


def _lobby(face, span, has_door):
    x = span*.5
    for i in range(10):
        a = -x+span*i/10.
        b = -x+span*(i+1)/10.
        _pane(face, a, b, .23, 4.83, _LINER if has_door and i in (4, 5) else _BAND[0])
        if i:
            face.box(a, -.111, .23, .34 if i % 2 == 0 else .106, .25, 4.60, _FOLD)
    _pane(face, -x, x, 4.83, _LOBBY, _FOLD)
    for k in (-1., 1.):
        face.box(k*(x-.34), -.21, .23, .65, .46, _LOBBY-.23, _SILL)
    if has_door:
        face.box(0., -1.24, 3.91, span*.32, 2.64, .271, _SILL, True)
        face.box(0., -2.48, 4.181, span*.32, .16, .115, _FIN)


def _elevation(face, span, kind, levels, side):
    # The northeast and northwest elevations address the cross streets. Continue
    # the same construction all the way around, with independent room groups.
    _lobby(face, span, side in (0, 3))
    rng = Random(70041+kind*41+side)
    x = span*.5
    pitch = span/12.
    top = _LOBBY+levels*_PITCH
    belts = {levels-4, levels-12, 6} if kind == 0 else {levels-3, 7}
    for i in range(levels):
        z = _LOBBY+_PITCH*i
        end = _LOBBY+_PITCH*(i+1)
        if i in belts:
            _pane(face, -x, x, z, end, _LINER)
            for n in range(6):
                face.box(0., -.091, z+.225+n*.628, span-.24, .21, .131, _FOLD, True)
            continue
        sill = z+(.903 if kind == 0 else .756)
        _pane(face, -x, x, z, sill, _BAND[kind])
        _pane(face, -x, x, sill, sill+.148, _SILL)
        for j in range(12):
            # Variations run over adjacent rooms, not independent squares.
            if j == 0 or rng.random() < .295:
                tone = rng.choice((0, 0, 0, 0, 1, 1, 2))
            _pane(face, -x+pitch*j, -x+pitch*(j+1), sill+.148, end, _PANES[kind][tone])
    # Raised metal caps, alternating double returns on the blue facade.
    # Their depths are real so the two views of the bridge see different edges.
    for k in (-1., 1.):
        face.box(k*(x-.309), -.222, _LOBBY, .604, .48, top-_LOBBY+.47, _FIN, True)
    if kind == 0:
        for j in range(1, 12):
            wide = j % 2 == 0
            w, depth = (.274, .354) if wide else (.088, .131)
            face.box(-x+pitch*j, -.5*depth+.013, _LOBBY, w, depth,
                     top-_LOBBY-3.*_PITCH, _FIN if wide else _SILL, True)
    else:
        for sign in (-1., 1.):
            centre = sign*span/6.
            for offset in (-.943, .943):
                face.box(centre+offset, -.278, _LOBBY, .579, .60, top-_LOBBY+.71,
                         _FIN, True)
            face.box(centre, -.142, _LOBBY, .946, .33, top-_LOBBY+.214, _FOLD, True)
        for j in (2, 6, 10):
            face.box(-x+pitch*j, -.052, _LOBBY, .107, .134, top-_LOBBY, _SILL, True)


def _office(mb, kind, lot):
    s, r, length, width, levels = lot
    top = _LOBBY+levels*_PITCH

    def solid(ds, dr, z, span, w, h, material, bottom=False):
        mb.add_box(*_xy(s+ds, r+dr), z, span, w, h, material,
                   bearing_deg=RJ_BRG, bottom=bottom)

    solid(0., 0., -.06, length+.898, width+.898, .29, _FOLD)
    for side in range(4):
        face, span = _frame(mb, lot, side)
        _elevation(face, span, kind, levels, side)
    solid(0., 0., top, length+.22, width+.22, .547, _FOLD, True)
    solid(0., 0., top+.547, length+.37, width+.37, .199, _FIN, True)
    # A setback screened plant room rather than a flat open crown.
    solid(-1.1, .93, top+.746, length*.53, width*.49, 1.85, _SILL)
    solid(-1.1, .93, top+2.596, length*.54, width*.50, .173, _FOLD, True)
    for j in range(3):
        solid(length*.317, (j-1)*3., top+.746, 2.46, 2.25, 1.25, _FOLD)
    return dict(center_sr_m=[s, r], footprint_m=[length, width], office_levels=levels,
                cornice_height_m=round(top+.746, 3), highest_point_m=round(top+2.769, 3))


def finish_westtowers(scene, folder):
    """Insert the pair as one opaque assembly, preserving all pre-existing lots."""
    if any(spec["id"] == _ID for spec in scene["custom_meshes"]):
        return
    if any(c["id"] == "WestTowers" for c in scene["cameras"]):
        raise ValueError("WestTowers camera already exists")
    mb = MeshBuilder(_ID)
    _coatings(scene["materials"])
    buildings = [_office(mb, kind, lot) for kind, lot in enumerate(_LOTS)]
    if len(mb.materials_used) > 64 or any(scene["materials"][key]["translucent_glass"]
                                         for key in mb.materials_used):
        raise ValueError("Unexpected material routing for southwest offices")
    path = f"meshes/{_ID}.obj"
    mb.export_obj(Path(folder)/path)
    src = next(a for a in scene["buildings"] if a["mesh_id"] == "R18_Skyline")
    scene["custom_meshes"].append(dict(id=_ID, obj_path=path, category="building",
                                       source="generated", materials=mb.materials_used))
    scene["buildings"].append(dict(src, id=_ID, mesh_id=_ID, material_overrides={},
                                   tags=["office", "ronghua", "southwest_skyline"]))
    for key in ("r70_meshes", "nanite_meshes", "r09_import_normals"):
        scene.setdefault(key, []).append(_ID)
    view = next(c for c in scene["cameras"] if c["id"] == "RongjingAxis")
    scene["cameras"].append(dict(view, id="WestTowers", focus_id=_ID,
        position_en_m=[*_xy(32., -9.2), 0.], height_above_surface_m=2.53,
        bearing_deg=221.6, pitch_deg=13.4, hfov_deg=65.5,
        description="Looking along Rongjing toward the two crowns beyond Ronghua Road"))
    scene["r70_westtowers"] = dict(mesh_id=_ID, estimated=True, towers=buildings,
                                   triangles=sum(len(f) for f in mb._faces_by_mat.values()))
