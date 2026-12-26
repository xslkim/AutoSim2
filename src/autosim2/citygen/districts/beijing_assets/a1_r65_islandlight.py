"""Working Rongjing repeater at the station-side refuge.

P05b shows the green aspect above the taper. The back-only placeholder from
the opposite side is replaced with a rotated version of the pedestrian-corner
upper assembly. All three illuminated lenses use the existing RJ channels.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r36_divider as d
from . import a1_r49_crosshead as corner
from .a1_r13_mall import _retain, _xy
from .a1_r18_signals import COLOURS
from .a1_r27_coach import _append
from .a1_r44_docks import _signatures

_ISLAND = "R36_Divider"
_FOOT = (129.88, 8.12)


def _old_shell():
    mb = MeshBuilder(_ISLAND)
    s, r = _FOOT
    d._drum(mb, s, r, .178, .207, .15, .19, d._ALLOY)
    d._drum(mb, s, r, .368, .073, .056, 3.36, d._STEEL)
    d._box(mb, s, r-.128, 2.62, .335, .185, .939, d._GRAPHITE, True)
    d._box(mb, s, r-.232, 2.65, .289, .031, .88, d._DARK, True)
    for z in (2.677, 3.462):
        d._box(mb, s, r-.055, z, .244, .292, .048, d._ALLOY, True)
    return _signatures(mb)


def _repeater():
    unit = MeshBuilder(_ISLAND)
    lamps = {"HD_"+c: MeshBuilder(c) for c in COLOURS}
    corner._assembly(unit, lamps)
    # Clockwise quarter turn in ENU. New footing starts at the paving top.
    pivot = np.asarray(_xy(*corner._FOOT))
    for part in (unit, *lamps.values()):
        xyz = np.array(part._verts)
        dx, dy = (xyz[:, :2] - pivot).T
        xyz[:, :2] = np.column_stack((dy, -dx)) + _xy(*_FOOT)
        xyz[:, 2] += .017
        part._verts = xyz.tolist()
        part._normals = [(y, -x, z) for x, y, z in part._normals]
    unit.add_cylinder(*_xy(*_FOOT), .201, .076, .06, 3.096, d._STEEL, segments=24)
    # The corner module uses HD channel names, but _optic only selects
    # material by colour. The geometry now joins each switchable RJ actor.
    return unit, {"RJ_"+c: lamps["HD_"+c] for c in COLOURS}


def finish_islandlight(scene, folder):
    if scene.get("r65_islandlight") or not scene.get("r64_refugerows"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    housing, lamps = _repeater()
    parts = {_ISLAND: housing, **{scene["r18_signals"][k]: v for k, v in lamps.items()}}
    for mid, addition in parts.items():
        mb = MeshBuilder(mid)
        drop = _old_shell() if mid == _ISLAND else Counter()
        spec = specs[mid]
        _retain(mb, (root / spec["obj_path"]).read_text("utf8"), drop)
        if any(drop.values()):
            raise ValueError("Unexpected R36 signal shell")
        _append(mb, addition)
        rel = f"meshes/R65_{mid}.obj"
        mb.export_obj(root / rel)
        spec.update(obj_path=rel, materials=mb.materials_used)
        scene.setdefault("r65_meshes", []).append(mid)
    scene["r65_islandlight"] = dict(foot_sr_m=list(_FOOT), repeaters=list(lamps),
                                    facing="RJ+", estimated=True,
                                    lenses={k: v.triangle_count for k, v in lamps.items()})
    ref = next(c for c in scene["cameras"] if c["id"] == "RefugeWest")
    scene["cameras"].append(dict(ref, id="RefugeLens", focus_id=_ISLAND,
        position_en_m=[*_xy(137.63, 4.31), 0.], height_above_surface_m=1.69,
        bearing_deg=209.4, pitch_deg=8.34, hfov_deg=54.5,
        description="Rongjing repeater with the separate bridge landing beyond"))
