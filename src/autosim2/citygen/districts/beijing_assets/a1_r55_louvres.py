"""Keep the two upper A1 wing screens legible from across Rongjing.

P02a, P03b and P04a distinguish the dense upper screen from the lower
glazed openings. Retain the centres, nose dimensions and cuts of R36,
but put the short, folded units on their own conventional shadow caster.
The depth and widths of the concealed returns are visual estimates.
"""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r15_rail import _xy
from .a1_r15_station import BACK, PANES, RECESS, SHELL, WINDOW
from .a1_r17_portal import _check
from .a1_r36_fins import _COAT
from .a1_r41_galleria import _station_obj, _triangles
from .a1_r45_stationfinish import _BOTTOM, _HEIGHT, _LANES

_SCREEN = "R55_StationScreen"
_FOLD = "r55_pressed_clay"
_HEEL = "r55_oxide_return"
_TRAY = "r55_wing_cassette"
_PANE = "r55_screened_glass"


def _finishes(mats):
    # Preserve R49's rolled highlights and rain tracks. The folded cheeks
    # reflect less sky than the exposed nose. No change to the name band.
    mats[_FOLD] = dict(mats[_COAT], texture_tint_linear=[1.12, .987, .983],
                       specular=.352, metallic=.145)
    mats[_HEEL] = dict(mats[BACK], texture_tint_linear=[1.23, 1.066, 1.051],
                       specular=.364, metallic=.123)
    # Use the original insulated glass normals. This treatment is specific
    # to the recessed wings, never the clear ground floor or the transom.
    mats[_PANE] = dict(mats[WINDOW], base_color=[.366, .353, .346],
                       specular=.546, metallic=.145, roughness=.224, opacity=.324)
    mats[_TRAY] = dict(mats[RECESS], base_color=[.272, .239, .224],
                       specular=.34, metallic=.067, roughness=.61,
                       emissive_color=[0., 0., 0.], emissive_strength=0.)


def _write(root, spec, head, groups):
    if len(groups) > 64 or not all(s.strip() for s in groups.values()):
        raise ValueError("Unexpected R55 station section count on "+spec["id"])
    text = head+"".join("\nusemtl "+k+"\n"+rows.rstrip() for k, rows in groups.items())
    rel = f"meshes/{spec['id']}_r55_louvres.obj"
    (root/rel).write_text(text+"\n", encoding="utf8", newline="\n")
    spec.update(obj_path=rel, materials=list(groups))


def _extract(root, spec, screen):
    """Work on the latest OBJ. Keep unrelated data byte-for-byte, including
    the per-corner UVs, the R49 signage and the R34/R52 daylight opening.
    The station's d coordinate in _station_obj is positive toward Hongda.
    """
    head, groups, positions = _station_obj(root, spec)
    positions = positions.round(4)

    def split(key, select, count):
        rows, tri = _triangles(groups[key], positions)
        mask = select(tri)
        if np.count_nonzero(mask) != count:
            raise ValueError(f"Unexpected number of {key} faces on the A1 wings")
        groups[key] = "\n".join(row for row, take in zip(rows, mask) if not take)
        return tri[mask], "\n".join(row for row, take in zip(rows, mask) if take)

    if spec["id"] == PANES:
        _, groups[_PANE] = split(WINDOW, lambda p:
            ((p[:, :, 0] == -60.57) & (abs(p[:, :, 1]) > 5.24)
             & (p[:, :, 2] >= 4.35)).all(1), 60)
        _write(root, spec, head, groups)
        return

    # The shell is already at its section limit. Move both backing boxes
    # intact onto the new actor rather than binding another opaque section.
    trays, _ = split(RECESS, lambda p:
        (np.isin(p[:, :, 0], (-59.944, -59.858))
         & (abs(p[:, :, 1]) >= 5.237) & (p[:, :, 2] >= 4.332)).all(1), 20)
    for face in trays:
        screen.add_triangle(*[(*_xy(x, -d), z) for x, d, z in face], _TRAY)
    # Remove only the 47 old inner baffles. These butted against the back
    # of the folded nose, leaving coincident end faces.
    split(BACK, lambda p:
        (np.isin(p[:, :, 0], (-60.796, -60.738)) & (p[:, :, 1] > 5.24)
         & np.isin(p[:, :, 2], (.76, 12.45))).all(1), 47*10)
    fins, _ = split(_COAT, lambda p:
        ((p[:, :, 0] >= -60.844) & (p[:, :, 2] <= 12.45)).all(1), 101*16)
    # The 28 mm heel is a pair of triangles for each original span.
    heels = fins[(fins[:, :, 0] == -60.796).all(1)]
    panels, hits = np.unique(np.column_stack((
        .5*(heels[:, :, 1].min(1)+heels[:, :, 1].max(1)),
        heels[:, :, 2].min(1), heels[:, :, 2].max(1))).round(4),
        axis=0, return_counts=True)
    if (len(panels) != 101 or len(np.unique(panels[:, 0])) != 94
            or not (hits == 2).all() or not np.allclose(np.ptp(heels[:, :, 1], axis=1), .028)):
        raise ValueError("Incompatible wing openings")
    _write(root, spec, head, groups)
    return panels


def _blade(mesh, d, low, high, band):
    # Local (x,d) is right handed. Preserve the 28 mm folded nose.
    # The 6 mm horizontal joints are on existing R15 tie centres.
    if band:
        half = (.0, .029, .032, .038)[band]
        web = [(-60.800, .014), (-60.766, half), (-60.724, half)]
    elif d > 0.:
        # The 22 mm deep-set return stays behind the street-level notices.
        web = [(-60.800, .014), (-60.738, .011)]
    else:
        web = [(-60.800, .014), (-60.796, .014)]
    plan = [(-60.844, 0.)]+[(x, -y) for x, y in web]+web[::-1]
    section = round(d*6.25)
    lane = (section*11+int(np.floor(d*.54))*7+round(low)) % _LANES

    def point(k, level):
        x, y = plan[k]
        return (*_xy(x, -d-y), level)

    for i in range(len(plan)):
        j = (i+1) % len(plan)
        nose = not i or not j
        if nose:
            u0, u1 = (lane+.105)/_LANES, (lane+.895)/_LANES
            if j == 0:
                u0, u1 = u1, u0
        else:
            # Keep even the 4 mm lower web distinct in half-float UVs.
            u0 = ((d+.137)/7.031) % 1.
            u1 = u0+max(.0015, np.hypot(*np.subtract(plan[i], plan[j]))/7.031)
        a, b = (low-_BOTTOM)/_HEIGHT, (high-_BOTTOM)/_HEIGHT
        mesh.add_quad(point(i, low), point(j, low), point(j, high), point(i, high),
                      _FOLD if nose else _HEEL, uvs=((u0, a), (u1, a), (u1, b), (u0, b)))
    # Triangulate across the middle, not from the narrow nose. The folded
    # shoulders are slightly re-entrant. The central point sees all edges.
    for level, flip in ((low, True), (high, False)):
        centre = (*_xy(-60.798, -d), level)
        for i in range(len(plan)):
            mesh.add_triangle(centre, point(i, level), point((i+1) % len(plan), level),
                              _HEEL, flip=flip)


def _camera(scene, station):
    ref = next(c for c in scene["cameras"] if c["id"] == "StationCut")
    eye = np.asarray(_xy(-102., -21.5))
    dx, dy = np.asarray(_xy(-60.844, 0.))-eye
    e, n = eye+station["position_en_m"][:2]
    scene["cameras"].append(dict(ref, id="StationScreen", focus_id=SHELL,
        position_en_m=[float(e), float(n), 0.], height_above_surface_m=2.462,
        bearing_deg=degrees(atan2(dx, dy)) % 360.,
        pitch_deg=degrees(atan2(8.04-2.462, hypot(dx, dy))), hfov_deg=39.,
        description="A1 front screens and wing glazing from the Hongda crossing"))


def finish_louvres(scene, folder):
    """Rebuild just the A1 wing units in the original shifted station frame."""
    if scene.get("r55_louvres"):
        return
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _SCREEN in specs or any(c["id"] == "StationScreen" for c in scene["cameras"]):
        raise ValueError("Duplicate R55 screen or camera")
    station = next(a for a in scene["landmarks"] if a["mesh_id"] == SHELL)
    root = Path(folder)
    _finishes(scene["materials"])
    screen = MeshBuilder(_SCREEN)
    spans = _extract(root, specs[SHELL], screen)
    _extract(root, specs[PANES], screen)
    tiers = (.760, 4.295, 6.2675, 9.2275, 12.45)
    units = 0
    for d, sill, head in spans:
        for j, (a, b) in enumerate(zip(tiers, tiers[1:])):
            lo = max(sill, a+.003 if j else a)
            hi = min(head, b-.003 if j < 3 else b)
            if hi > lo:
                _blade(screen, d, lo, hi, j)
                units += 1
    if units != 94*4+7:
        raise ValueError("A1 stepped vents or window cuts changed")
    _check(screen)
    path = f"meshes/{_SCREEN}.obj"
    screen.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=_SCREEN, obj_path=path, category="prop",
        materials=screen.materials_used, source="generated"))
    scene["props"].append(dict(station, id=_SCREEN, mesh_id=_SCREEN, category="props",
        material=_FOLD, material_overrides={}, cast_shadow=True, source="generated",
        tags=["A1_wing_screen"]))
    # Keep the thin folded edges out of the large station's cluster reduction.
    # The rest of the station retains its original Nanite settings.
    scene["r09_import_normals"].append(_SCREEN)
    scene.setdefault("r55_meshes", []).extend([SHELL, PANES, _SCREEN])
    _camera(scene, station)
    scene["r55_louvres"] = dict(blades=94, pitch_mm=122, units=units,
        upper_glass=30, stepped_vents=7, screen_triangles=screen.triangle_count,
        measured=False)
