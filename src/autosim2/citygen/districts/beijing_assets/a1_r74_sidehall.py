"""Shallow glazed return below A1's projecting Hongda-side window.

The corner view distinguishes a lower glazed bay from the upper volume.
Its full depth and any connection to a flight are uncertain. Fit just the
fixed lights in front of the existing recessed window, clear of the two
service entrances, steps, parked SUV and the separate R10 stair. All
dimensions are estimates in the station frame, d positive towards Hongda.
"""
from pathlib import Path

from ...mesh_builder import MeshBuilder
from . import a1_r41_galleria as gallery
from . import a1_r47_flank as flank
from . import a1_r49_stationlight as light
from .a1_r10_side import RISER, STONE, UV, _Elevation
from .a1_r15_station import DARK, FRAME, FWD, NICKEL, RIGHT, SHELL, ST_BRG, ST_CENTER

_CASE = "r74_hongda_sill"
_LITES = "r74_hongda_igu"
_A, _B = -48.335, -45.035
_FRONT = 11.676
_BACK = 10.878
_ROWS = (.803, 1.636, 3.194, 4.018)


def _light(glass, pts, cell, mat, flip):
    """Use a single pressure profile per pane, including both edge seals."""
    pad = light._PAD
    chart = tuple(((cell % 4 + pad + u*(1.-2.*pad))*.25,
                   (3 - cell//4 + pad + v*(1.-2.*pad))*.25) for u, v in UV)
    glass.add_quad(*pts, mat, uvs=chart, flip=flip)


def _glazing(w, glass, axes):
    """Mount the panes in the rebate. Turn both corners at full depth."""
    p, d = w.p, _FRONT
    for j, (a, b) in enumerate(zip(axes, axes[1:])):
        for i, (lo, hi) in enumerate(zip(_ROWS, _ROWS[1:])):
            pts = [p(x, d, z) for x, z in (
                (a+.012, lo+.01), (b-.012, lo+.01), (b-.012, hi-.01), (a+.012, hi-.01))]
            _light(glass, pts, (5*j+4*i) % 16,
                   (gallery._TOE, flank._PANE, gallery._CAP)[i], True)
    for j, x in enumerate((_A, _B)):
        for i, (lo, hi) in enumerate(zip(_ROWS, _ROWS[1:])):
            left, right = _BACK+.018, d-.015
            pts = [p(x, t, z) for t, z in (
                (left, lo+.01), (right, lo+.01), (right, hi-.01), (left, hi-.01))]
            _light(glass, pts, (3+7*j+5*i) % 16,
                   gallery._END if i == 1 else light._CORNER, j == 0)


def _case(w, axes):
    box, a, b, d = w.box, _A, _B, _FRONT
    # Thin joints in the exposed granite face. The existing side steps and
    # handrail lie beyond a=-48.514; leave the entire stair width in place.
    box(a-.012, b+.012, 10.755, d-.016, .146, .707, RISER)
    for x, y in zip(axes, axes[1:]):
        box(x+.003, y-.003, d-.019, d+.005, .196, .701, RISER)
    box(a-.041, b+.041, 10.77, d+.047, .707, .763, STONE)
    box(a-.022, b+.022, _BACK-.071, d+.023, .763, .825, FRAME)
    # Folded head tray, recessed soffit and a stainless drip lip.
    box(a-.031, b+.031, 10.765, d+.038, 3.992, 4.08, FRAME, True)
    box(a-.014, b+.014, d+.038, d+.044, 4.037, 4.07, NICKEL, True)
    box(a+.069, b-.069, 10.915, d-.099, 3.974, 3.992, NICKEL, True)
    for x in axes:
        box(x-.023, x+.023, d-.091, d+.012, .816, 4.002, FRAME)
        box(x-.014, x+.014, d+.012, d+.021, .821, 3.998, DARK)
    for x in (a, b):
        box(x-.034, x+.034, _BACK-.081, _BACK+.042, .817, 4.009, FRAME)
        box(x-.019, x+.019, _BACK+.039, d-.084, 3.936, 4.003, DARK)
    for h in _ROWS[1:-1]:
        for x, y in zip(axes, axes[1:]):
            box(x+.022, y-.022, d-.076, d+.008, h-.019, h+.019, FRAME)
        for x in (a, b):
            box(x-.012, x+.012, _BACK+.041, d-.088, h-.021, h+.021, FRAME)
    # A short internal guard behind the sill glass. The old recessed blinds
    # remain visible through both skins; no painted backing or light source.
    for x in axes[::2]:
        box(x-.018, x+.018, d-.226, d-.189, .762, 1.732, FRAME)
        box(x-.047, x+.047, d-.249, d-.165, .763, .799, NICKEL)
    for z, radius in ((1.273, .017), (1.734, .029)):
        w.tube((a+.012, d-.208, z), (b-.012, d-.208, z), radius, NICKEL)


def finish_sidehall(scene, folder):
    """Two station-local actors. Do not rewrite any earlier geometry."""
    if scene.get("r74_sidehall"):
        return
    if any(v["id"] == "SideHall" for v in scene["cameras"]):
        raise ValueError("Duplicate SideHall camera")
    host = next(v for v in scene["landmarks"] if v.get("mesh_id") == SHELL)
    case, glass = MeshBuilder(_CASE), MeshBuilder(_LITES)
    wall = _Elevation(case, *ST_CENTER, ST_BRG, FWD, RIGHT)
    axes = [_A+(_B-_A)*j/4. for j in range(5)]
    _case(wall, axes)
    _glazing(wall, glass, axes)
    for mb in (case, glass):
        if any(item["id"] == mb.name for item in scene["custom_meshes"]):
            raise ValueError("Duplicate Hongda bay "+mb.name)
        slots = mb.materials_used
        if any(scene["materials"][key]["translucent_glass"] != (mb is glass)
               for key in slots):
            raise ValueError("Unexpected Hongda bay material "+mb.name)
        path = f"meshes/{mb.name}.obj"
        mb.export_obj(Path(folder)/path)
        scene["custom_meshes"].append(dict(id=mb.name, category="prop", source="generated",
            obj_path=path, materials=slots))
        scene["props"].append(dict(host, id=mb.name, category="props", mesh_id=mb.name,
            material=slots[0], material_overrides={}, cast_shadow=mb is case, source="generated",
            tags=["R74", "Hongda", "sidehall"]))
        scene.setdefault("r74_meshes", []).append(mb.name)
        scene.setdefault("r09_import_normals", []).append(mb.name)
    scene.setdefault("nanite_meshes", []).append(_CASE)
    view = next(v for v in scene["cameras"] if v["id"] == "GateMatch")
    eye = wall.p(-63.57, 30., 0.)
    pos = [eye[i]+host["position_en_m"][i] for i in range(3)]
    scene["cameras"].append(dict(view, id="SideHall", position_en_m=pos,
        height_above_surface_m=2.64, bearing_deg=194.5, pitch_deg=8.6, hfov_deg=62.8,
        focus_id=_CASE, description="Hongda fixed lights below the separate upper glazed bay"))
    scene["r74_sidehall"] = dict(meshes=[_CASE, _LITES], front_lights=12, end_lights=6,
        sill_span_u_m=[_A-.041, _B+.041], sill_front_d_m=_FRONT+.047,
        triangles=case.triangle_count+glass.triangle_count,
        retained_treads=44, estimated=True)
